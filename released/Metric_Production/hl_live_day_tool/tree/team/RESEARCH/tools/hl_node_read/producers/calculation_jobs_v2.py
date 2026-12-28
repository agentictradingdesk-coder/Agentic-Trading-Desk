"""Coin-partitioned calculation using existing kernels and parent-prepared sources.

No archive reads or writers in jobs. Admission remains a whole-input parent
operation, including cross-coin trade-id checks. Global snapshot clocks and
account ordering are retained in shared prepared state.
"""
import datetime as dt
import os,resource,time
import numpy as np
import pyarrow as pa
import run_hl_producers_v2 as R
from metric_runtime import PreparedInputs, column, dictionary
from metric_runtime.parallel import run_jobs

def calculate(day,coins,needed,ft,pt,pf,pp,m,pm,position_state=None,previous_position_state=None):
    d0=R.PX.day0_us(day)
    prev=(dt.datetime.strptime(day,'%Y%m%d')-dt.timedelta(days=1)).strftime('%Y%m%d')
    prev_built=pf is not None
    coin_map={c:c for c in coins}
    ph=pm['hole_hours'] if pm else [];pct=pm['tail_complete'] if pm else False
    tail=dict(own_complete=m['tail_complete'],own_last_block_us=m['own_last_block_time_us'],prev_last_block_us=pm['own_last_block_time_us'] if pm else None)
    spans=[]
    for x,d in [(m,d0),(pm,d0-86_400_000_000)]:
        if x and not x['tail_complete']:
            last=x['own_last_block_time_us'];spans.append((d if last is None else int(last)+1,d+86_400_000_000))
    kernel_times={}
    def timed(label,fn,*args,**kwargs):
        began=time.monotonic();value=fn(*args,**kwargs);kernel_times[label]=time.monotonic()-began;return value
    price=timed('HLPX',R.PX.compute_day,day,ft,pf,m['hole_hours'],ph,coin_map,prev_built,prev_tail_complete=pct,tail=tail) if 'HLPX' in needed else {}
    # Consumer-local lifetime: no liquidation arrays retained across other
    # kernels. Immutable columns still reuse the bounded preparation cache.
    forced=timed('HLLIQX',R.LIQ.compute_day,day,R.arrays(ft),R.arrays(pf) if pf is not None else None,m,pm,coin_map) if 'HLLIQX' in needed else {}
    flow=timed('HLFLOWX',R.FLOW.compute_day,day,ft,pf,m['hole_hours'],ph,coin_map,prev_built,pct,tail) if 'HLFLOWX' in needed else {}
    previous={}
    if prev_built:
        ptail=dict(own_complete=pct,own_last_block_us=pm['own_last_block_time_us'],prev_last_block_us=None)
        if 'HLPX' in needed:previous['HLPX']=timed('previous.HLPX',R.PX.compute_day,prev,pf,None,ph,[],coin_map,False,tail=ptail)
        if 'HLLIQX' in needed:previous['HLLIQX']=timed('previous.HLLIQX',R.LIQ.compute_day,prev,R.arrays(pf),None,pm,None,coin_map)
        if 'HLFLOWX' in needed:previous['HLFLOWX']=timed('previous.HLFLOWX',R.FLOW.compute_day,prev,pf,None,ph,[],coin_map,False,tail=ptail)
    def dependencies(current,before,names):
        result={}
        for c,v in current.items():
            def get(o):return dict(u_us=o['u_us'],reason=o['empty_reason']['S01'],**{n:o[n] for n in names})
            now=get(v);old=get(before[c]) if before and c in before else None
            result[c]={k:np.concatenate([old[k],x]) if old is not None else x for k,x in now.items()}
        return result
    px=dependencies(price,previous.get('HLPX'),['S01'])
    liq=dependencies(forced,previous.get('HLLIQX'),['S01','S02'])
    carry=None
    if 'HLPOSM' in needed and position_state is None:
        position_state=timed('prepare.positions',R.PM._tables,[pp if prev_built and pp is not None else None,pt],[pf if prev_built else None,ft],sorted(coin_map))
    if prev_built and pp is not None:
        if 'HLPOSM' in needed:
            if previous_position_state is None:previous_position_state=timed('prepare.previous_positions',R.PM._tables,[None,pp],[None,pf],sorted(coin_map))
            previous['HLPOSM']=timed('previous.HLPOSM',R.PM.compute_day,prev,pp,None,pf,None,ph,[],coin_map,px,liq,prev_built=False,missing_spans=spans,prepared_positions=previous_position_state)
            carry=R.PM.carry_out(previous['HLPOSM'])
        if 'HLPOSX' in needed:previous['HLPOSX']=timed('previous.HLPOSX',R.POS.compute_day,prev,pp,None,coin_map,px,prev_built=False,prepared_positions=previous_position_state)
    minute=timed('HLPOSM',R.PM.compute_day,day,pt,pp,ft,pf,m['hole_hours'],ph,coin_map,px,liq,prev_built=prev_built and pp is not None,missing_spans=spans,carry_in=carry,prepared_positions=position_state) if 'HLPOSM' in needed else {}
    hourly=timed('HLPOSX',R.POS.compute_day,day,pt,pp,coin_map,px,prev_built=pp is not None,prepared_positions=position_state if prev_built==(pp is not None) else None) if 'HLPOSX' in needed else {}
    outputs={f:v for f,v in dict(HLPX=price,HLLIQX=forced,HLFLOWX=flow,HLPOSM=minute,HLPOSX=hourly).items() if f in needed}
    return outputs,previous,kernel_times,position_state

def _job(*args):
    began=time.monotonic()
    with PreparedInputs():outputs,previous,kernels,_=calculate(*args)
    # Carry computations above consumed full history. The canonical writer
    # already keeps only this boundary; avoid transporting discarded arrays.
    from write_hl_v2 import previous_boundary
    previous={f:{c:previous_boundary(o) for c,o in part.items()} for f,part in previous.items()}
    return outputs,previous,dict(coins=args[1],seconds=time.monotonic()-began,
        pid=os.getpid(),peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,kernel_seconds=kernels)

def compute(day,coins,needed,ft,pt,pf,pp,m,pm,*,workers,gate,deadline):
    began=time.monotonic();times={};state=None;old_state=None
    if 'HLPOSM' in needed:
        t=time.monotonic()
        state=R.PM._tables([pp if pf is not None else None,pt],[pf,ft],sorted(coins))
        times['prepare.positions']=time.monotonic()-t
        if pf is not None and pp is not None:
            t=time.monotonic();old_state=R.PM._tables([None,pp],[None,pf],sorted(coins))
            times['prepare.previous_positions']=time.monotonic()-t
    count=min(workers,len(coins));bins=[[] for _ in range(count)];load=[0.]*count
    # Count once; retain source order within each coin group. Preparation itself
    # runs in the measured phase, not outside the benchmark.
    if ft is not None:
        codes,names=dictionary(ft,'coin');sizes=dict(zip(names,np.bincount(codes,minlength=len(names))))
    else:sizes={}
    weights={c:float(sizes.get(c,0))+(1000*max((len(a) for a,_ in state[2].get(c,())),default=0) if state is not None else 0) for c in coins}
    for c in sorted(coins,key=lambda c:(-weights[c],c)):
        side=min(range(count),key=lambda i:(load[i],len(bins[i]),i));bins[side].append(c);load[side]+=max(1,weights[c])
    def partitions(table,positions=False):
        if table is None:return [None]*count
        codes,names=dictionary(table,'coin')
        owners={c:i for i,group in enumerate(bins) for c in group}
        owner=np.asarray([owners.get(str(c),-1) for c in names],np.int32)[codes]
        representatives=np.zeros(table.num_rows,bool)
        if positions:
            native=column(table,'coin_kind')=='PERP';ix=np.flatnonzero(native)
            b=column(table,'block_number')[ix]
            t=np.maximum(column(table,'funding_time_us')[ix],column(table,'block_time_us')[ix])
            first=np.r_[True,(b[1:]!=b[:-1])|(t[1:]!=t[:-1])] if len(ix) else np.zeros(0,bool)
            representatives[ix[first]]=True;owner=np.where(native,owner,-1)
        return [table.filter(pa.array((owner==i)|representatives)) for i in range(count)]
    def state_subset(value,group):
        if value is None:return None
        tk,bk,snaps,fil,names=value
        return tk,bk,{c:snaps[c] for c in group if c in snaps},{c:fil[c] for c in group if c in fil},names
    fs,ps,prev_fs,prev_ps=partitions(ft),partitions(pt,True),partitions(pf),partitions(pp,True)
    jobs=[]
    for i,group in enumerate(bins):
        # Representatives preserve snapshot clocks when only HLPOSX is selected,
        # or when its available history differs from the minute producer's.
        jobs.append((day,group,needed,fs[i],ps[i],prev_fs[i],prev_ps[i],m,pm,state_subset(state,group),state_subset(old_state,group)))
    times['prepare.partitions']=time.monotonic()-began-sum(times.values())
    completed=run_jobs(_job,jobs,workers=workers,weights=load,gate=gate,deadline=deadline)
    outputs={f:{} for f in needed};previous={};receipts=[]
    for out,before,receipt in completed:
        for family,part in out.items():
            if outputs[family].keys()&part.keys():raise RuntimeError('duplicate coin partition')
            outputs[family].update(part)
        for family,part in before.items():previous.setdefault(family,{}).update(part)
        receipts.append(receipt)
    for family,out in outputs.items():
        if set(out)!=set(coins):raise RuntimeError('missing coin partition '+family)
        outputs[family]={c:out[c] for c in sorted(coins)}
    times['partitioned.calculate']=time.monotonic()-began-sum(times.values())
    return outputs,previous,state,receipts,times
