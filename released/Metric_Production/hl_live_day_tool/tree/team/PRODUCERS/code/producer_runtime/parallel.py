"""Bounded spawn execution: the caller plus at most three children, never fork.

Inputs are prepared by the caller. Jobs must own disjoint outputs and return
small receipts. No raw reader or nested worker pool belongs in a job.
"""
import multiprocessing as mp
import os
from pathlib import Path
import signal
import time
import traceback


def _guard(gate, deadline):
    if Path(gate).read_text().splitlines()[0] != 'RUN':
        raise RuntimeError('gate PAUSE')
    if time.monotonic() >= deadline:
        raise TimeoutError('parallel build budget exhausted')


def _child(send, fn, jobs, gate, deadline):
    # spawn starts a fresh interpreter; constrain libraries before importing them.
    for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
        os.environ[name] = '1'
    import pyarrow as pa
    pa.set_cpu_count(1); pa.set_io_thread_count(1)
    def check(*_): _guard(gate, deadline)
    signal.signal(signal.SIGALRM, check)
    signal.setitimer(signal.ITIMER_REAL, .25, .25)
    try:
        results=[]
        for index, args in jobs:
            check(); results.append((index, fn(*args)))
        check(); send.send(('ok', results))
    except BaseException:
        signal.setitimer(signal.ITIMER_REAL, 0)
        send.send(('error', traceback.format_exc()))
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0); send.close()


def run_jobs(fn, jobs, *, workers=1, weights=None, gate, deadline):
    """Ordered results; caller/children partition by declared work size.

    The child is joined on success and terminated/joined on every failure. Raw
    tables are not shipped to output jobs. Spawn serialization is measured as
    part of runtime, not hidden as preparation outside the benchmark.
    """
    if workers not in (1, 2, 3, 4): raise ValueError('workers must be 1..4')
    jobs=list(jobs); weights=list(weights) if weights is not None else [1]*len(jobs)
    if len(weights)!=len(jobs) or any(w<0 for w in weights): raise ValueError('invalid job weights')
    _guard(gate, deadline)
    if workers==1 or len(jobs)<2:
        result=[]
        for args in jobs:
            _guard(gate, deadline); result.append(fn(*args))
        _guard(gate, deadline); return result
    count=min(workers,len(jobs));bins=[[] for _ in range(count)]; loads=[0]*count
    for i in sorted(range(len(jobs)),key=lambda i:(-weights[i],i)):
        side=min(range(count),key=lambda side:(loads[side],side))
        bins[side].append((i,jobs[i])); loads[side]+=weights[i]
    ctx=mp.get_context('spawn'); children=[];result=[None]*len(jobs)
    def drain(block=False):
        while True:
            pending=False
            for child,recv,send in children:
                if recv.closed:continue
                if recv.poll(.02 if block else 0):
                    try:status,value=recv.recv()
                    except EOFError as exc:raise RuntimeError('worker exited without a receipt') from exc
                    if status!='ok':raise RuntimeError('worker failed:\n'+value)
                    for j,v in value:result[j]=v
                    recv.close()
                else:
                    pending=True
                    if not child.is_alive():raise RuntimeError('worker exited without a receipt')
            _guard(gate,deadline)
            if not block or not pending:return
    try:
        for partition in bins[1:]:
            recv,send=ctx.Pipe(duplex=False)
            child=ctx.Process(target=_child,args=(send,fn,partition,str(gate),deadline))
            children.append((child,recv,send));child.start();send.close()
        for i,args in bins[0]:
            _guard(gate,deadline)
            drain()
            result[i]=fn(*args)
        drain(block=True)
        _guard(gate,deadline)
        for child,_,_ in children:
            child.join(timeout=1)
            if child.is_alive():raise RuntimeError('worker did not exit after receipt')
            if child.exitcode!=0:raise RuntimeError('worker exit '+str(child.exitcode))
        return result
    finally:
        for child,recv,send in children:
            recv.close();send.close()
            if child.pid is not None and child.is_alive():child.terminate()
        for child,_,_ in children:
            if child.pid is not None:
                child.join(timeout=2)
                if child.is_alive():child.kill();child.join()
