"""sitecustomize.py of tests/fa/child_clock (Live/feed V1.7, LIVE4 helper 31 Oct 2026): the planted wall clock of the HOURLY SEAL CHILD in
FEED-A's replay (tests/fa/equality_scenario_v1.py). The recorder spawns `nice -n 10 <python> -B <signed>/feed_v2_main.py seal ...` as a
real process; its only wall-clock byte is the time in SEALED_<H>.ok. The scenario puts this folder first on PYTHONPATH for its children
and sets FA_CHILD_NOW_NS to its planted clock before each main-loop step, so the child writes the planted time: the marker is then the
same bytes on both sides (no masking rule). Monotonic time is not touched. Without FA_CHILD_NOW_NS nothing is planted.
It then runs the next sitecustomize.py on sys.path, if any (in feed.sh runs: the home kit's isolation hook, bin/isolation), so the
child is watched for isolation as before."""
import os
import sys
import time

_NS = os.environ.get('FA_CHILD_NOW_NS')
if _NS:
    _N = int(_NS); _GM = time.gmtime
    time.time_ns = lambda: _N
    time.time = lambda: _N / 1e9
    time.gmtime = lambda *a: _GM(*a) if a and a[0] is not None else _GM(_N // 10**9)

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in list(sys.path):
    _f = os.path.join(_p or '.', 'sitecustomize.py')
    if _p and os.path.abspath(_p) != _HERE and os.path.isfile(_f):
        with open(_f, encoding='utf-8') as _fh:
            exec(compile(_fh.read(), _f, 'exec'), {'__name__': 'sitecustomize_next', '__file__': _f})
        break
