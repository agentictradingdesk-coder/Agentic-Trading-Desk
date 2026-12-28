#!/usr/bin/env python3
"""pool_fp_v1.py (LAYERS, 12 Oct 2026, PAPER F258): THE POOL'S FOOTPRINT ADMISSION, by the measure of ARCH's engine (l05_day_v70_arch
070996c9a82a0ba8, mac_fp and _FP, v52 T20, 'as the JUDGE's memwatch3'), for ARCH 21:36:19Z: 'the day-build pool admits by its own
available (vm_stat), which counts the file cache as free, so it kept admitting' (11284: the jobs at 51,000 to 56,000 MB, 280 GB of pages
compressed, 277 GB of files paged in again, the CPU 13% system): 'the pool admits by the same measure as the engine'.
  THE MEASURE (mac_fp, line for line ARCH's): the runner jobs' footprint = the sum of top's MEM (resident plus compressed; top -l 1 -o mem
  -n 400 -stats pid,mem) of every process whose ancestor (ps) runs a runner RUN/<id>.job.sh; the rest of the Mac = the sum of the others;
  the swap used (sysctl vm.swapusage). Read at most every DB2_FP_EVERY_S seconds (15, as the engine).
  THE RULE (over): a member of MB megabytes is held while jobs + fresh + MB > min(DB2_FP_CEIL_MB (60000, the engine's --mem-mb), 65536 -
  rest - 5000); fresh = the rows of the pool's members started in the last 60 s (top does not see them yet), as the engine's 'just
  started'. The pool's own rules stay (its budget, the heavy count, the cores, the Mac's available); this one is added (day_build_v58's
  line 2359 in the home L0_v5e, DB2_FOOTPRINT=1). Each held member is said once ('WAIT FOOTPRINT').
  DB2_FP_READER=<command> (tests): a command printing 'jobs rest swap' in MB, read in place of top.
  python3 pool_fp_v1.py --selftest"""
import os, re, subprocess, sys, time

CEIL = int(os.environ.get('DB2_FP_CEIL_MB', '60000')); TOTAL = int(os.environ.get('DB2_FP_TOTAL_MB', '65536'))
MARGIN = int(os.environ.get('DB2_FP_MARGIN_MB', '5000')); EVERY = float(os.environ.get('DB2_FP_EVERY_S', '15'))
READER = os.environ.get('DB2_FP_READER')
_last = [None, 0.0]; _said = set()
JOB_RE = re.compile(r'RUN/\d+_[A-Za-z0-9_.-]+\.job\.sh')


def mb_of(v):
    """top's MEM field in MB ('1234M', '2.5G', '512K', '100B', '1234M+')"""
    v = v.rstrip('+-'); u = v[-1:]; n = float(re.sub(r'[^0-9.]', '', v) or 0)
    return n * 1024 if u == 'G' else n / 1024 if u == 'K' else n / 1048576 if u == 'B' else n


def split_fp(ps_text, top_text):
    """(jobs MB, rest MB) from ps -axo pid=,ppid=,command= and top -l 1 -o mem -stats pid,mem texts (ARCH's mac_fp, line for line)"""
    par, job = {}, set()
    for l in ps_text.splitlines():
        c = l.split(None, 2)
        if len(c) < 2:
            continue
        par[c[0]] = c[1]
        if len(c) > 2 and JOB_RE.search(c[2]):
            job.add(c[0])
    def is_job(p):
        d = 0
        while p in par and d < 40:
            if p in job:
                return True
            p = par[p]; d += 1
        return False
    jt = ot = 0.0; f = False
    for l in top_text.splitlines():
        if l.startswith('PID'):
            f = True; continue
        c = l.split()
        if not f or len(c) < 2:
            continue
        if is_job(c[0]):
            jt += mb_of(c[1])
        else:
            ot += mb_of(c[1])
    return jt, ot


def mac_fp():
    if READER:
        v = subprocess.run(READER, shell=True, capture_output=True, text=True).stdout.split()
        return tuple(float(x) for x in v[:3])
    ps = subprocess.run(['ps', '-axo', 'pid=,ppid=,command='], capture_output=True, text=True).stdout
    top = subprocess.run(['top', '-l', '1', '-o', 'mem', '-n', '400', '-stats', 'pid,mem'], capture_output=True, text=True).stdout
    jt, ot = split_fp(ps, top)
    sw = subprocess.run(['sysctl', '-n', 'vm.swapusage'], capture_output=True, text=True).stdout
    m = re.search(r'used = ([0-9.]+)M', sw)
    return jt, ot, float(m.group(1)) if m else 0.0


def read():
    now = time.time()
    if _last[0] is None or now - _last[1] >= EVERY:
        _last[0] = mac_fp(); _last[1] = now
    return _last[0]


def over(mb, fresh, name=None):
    """None when a member of mb MB may start, else why (said once per name)"""
    j, o, s = read(); cap = min(CEIL, TOTAL - o - MARGIN)
    if j + fresh + mb <= cap:
        if name in _said:
            _said.discard(name); print('MEMBER %s FOOTPRINT GO %s: the jobs %.0f MB + just started %.0f + its %d within the cap %.0f' % (
                name, time.strftime('%H:%M:%S'), j, fresh, mb, cap), flush=True)
        return None
    why = 'the jobs %.0f MB + just started %.0f + its %d over the cap %.0f (min(%d, %d - the rest of the Mac %.0f - %d))' % (j, fresh, mb, cap, CEIL, TOTAL, o, MARGIN)
    if name is not None and name not in _said:
        _said.add(name); print('MEMBER %s WAIT FOOTPRINT %s: %s' % (name, time.strftime('%H:%M:%S'), why), flush=True)
    return why


def selftest():
    ok = []
    ok.append(('mb_of: M, G, K, B, a sign', [round(mb_of(x), 3) for x in ('1234M', '2.5G', '512K', '1048576B', '100M+', '7M-')] == [1234.0, 2560.0, 0.5, 1.0, 100.0, 7.0]))
    ps = ('1 0 /sbin/launchd\n10 1 /bin/bash /x/runner/Q_V1/RUN/11301_judge_LAYERS_overlap7_20261007.job.sh\n11 10 python3 run_day_v14.py\n'
          '12 11 python3 day_build_v58.py poolrun\n13 12 python3 day_build_v58.py run FIFTHS\n20 1 /Applications/Safari\n21 20 Safari helper\n'
          '30 1 /bin/bash /x/runner/Q_V3/RUN/11290_judge_BED_q1fidfilm_v3.job.sh\n31 30 gzip\n')
    top = 'Processes: 9 total\nLoad Avg: 1\n\nPID  MEM\n13   20G\n12   300M\n11   100M\n10   1M\n21   2048M\n20   1G\n31   512K\n1    10M\n'
    j, o = split_fp(ps, top)
    ok.append(('split_fp: the jobs are every process under a RUN/<id>.job.sh (FIFTHS, the pool, the one command, the job shell, BED\'s gzip); '
               'the rest the others (Safari and its helper, launchd)', abs(j - (20480 + 300 + 100 + 1 + 0.5)) < 1e-6 and abs(o - (2048 + 1024 + 10)) < 1e-6))
    ok.append(('split_fp: lines before top\'s PID header are not read', split_fp('5 1 x\n', '5 9G\nPID MEM\n') == (0.0, 0.0)))
    global READER, EVERY
    READER, EVERY = 'echo 30000 16000 3000', 0.0; _last[0] = None
    ok.append(('over: the jobs 30000 + fresh 5000 + 9000 <= min(60000, 65536 - 16000 - 5000) = 44536: may start', over(9000, 5000, 'X') is None))
    ok.append(('over: the jobs 30000 + fresh 5000 + 9600 > 44536: held, said once', over(9600, 5000, 'Y') is not None and 'Y' in _said))
    READER = 'echo 10000 100 0'; _last[0] = None
    ok.append(('over: the ceiling 60000 binds when the rest is small (min(60000, 60436)): 10000 + 50001 held, 10000 + 50000 may start', over(50001, 0) is not None and over(50000, 0) is None))
    READER = 'echo 1000 16000 0'; _last[0] = None
    ok.append(('over: Y now fits: may start, said GO once', over(9600, 5000, 'Y') is None and 'Y' not in _said))
    READER, EVERY = 'echo 1000 16000 0', 3600.0; _last[0] = None; over(1, 0)
    READER = 'echo 99999 16000 0'
    ok.append(('read: at most every DB2_FP_EVERY_S seconds (the cached value is used within it)', over(1, 0) is None))
    for n_, v in ok:
        print('PASS' if v else 'FAIL', n_)
    print('SELFTEST pool_fp_v1: %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
    return 0 if all(v for _, v in ok) else 1


if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(selftest())
    print(__doc__); print('NOW: jobs %.0f MB, the rest %.0f MB, swap %.0f MB' % mac_fp())
