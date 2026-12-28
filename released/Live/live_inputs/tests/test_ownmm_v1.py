"""test_ownmm_v1.py (Live/live_inputs V0_14_14, LIVE4 4 Dec 2026: Memory Used closer to 30 GB, 14:26Z: until everything is fixed).
On V0_14_13 the context's own past days (CtxLive.pday) were held in each process's own memory (980 MB in main by 4 Dec, J20276717; again
in coin and ctxm). V0_14_14: ll_ctx_live_v4.map_day makes their v and e arrays read-only memory maps of the same bytes in MM_DIR.
O1 map_day exists and exported() (sealed and export days) and roll_day() use it (fails on V0_14_13)
O2 planted day: every v and e array comes back a memory map, same dtype, shape and bytes (NaN included), read-only; rv and re the same objects
O3 equal bytes give one file (two calls, a second process's call: no new file, no part file left); other bytes a new file
O4 MM_DIR None: the day is returned as it is
O5 a mapped day pickled the way day_part does (_pk) holds no array bytes and comes back as the same maps (put_day_part's _mm_back)
python3 -B test_ownmm_v1.py <home> [scratch]"""
import os, pickle, shutil, sys, tempfile
HOME = os.path.abspath(sys.argv[1]); sys.path.insert(0, os.path.join(HOME, 'code'))
import numpy as np
import ll_ctx_live_v4 as CL
fails = []
src = open(os.path.join(HOME, 'code', 'll_ctx_live_v4.py')).read()
for need in ("self.pday[d] = map_day(x, d)", "self.pday[d] = map_day((v, e, rv, re), d)", "self.pday[old] = map_day((self.v, self.e, self.rv, self.re), old)"):
    if need not in src:
        fails.append('O1 not used: %s' % need)
if not hasattr(CL, 'map_day'):
    fails.append('O1 no map_day (V0_14_13 holds own days in memory)')
else:
    d = sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp(prefix='ownmm_'); own = len(sys.argv) <= 2
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    try:
        g = np.random.default_rng(11)
        v = {c: g.normal(size=(7, 1440)) for c in ('C1.S13', 'E1.S01')}; v['C1.S13'][2, 5] = np.nan
        e = {c: g.integers(0, 2, size=(7, 1440)).astype(np.int64) for c in v}
        rv = {('C1.S18', 'BTC'): g.normal(size=1440)}; re = {('C1.S18', 'BTC'): np.ones(1440, np.int64)}
        keep = ({c: a.copy() for c, a in v.items()}, {c: a.copy() for c, a in e.items()})
        CL.MM_DIR = None
        x = (v, e, rv, re)
        if CL.map_day(x, 20261203) is not x:
            fails.append('O4 MM_DIR None changes the day')
        CL.MM_DIR = d
        mv, me, mrv, mre = CL.map_day(x, 20261203)
        for name, got, want in (('v', mv, keep[0]), ('e', me, keep[1])):
            for c in want:
                a = got[c]
                if not isinstance(a, np.memmap) or a.dtype != want[c].dtype or a.shape != want[c].shape or not np.array_equal(np.asarray(a), want[c], equal_nan=True):
                    fails.append('O2 %s %s not the same bytes as a map' % (name, c))
                try:
                    a[0, 0] = 1; fails.append('O2 %s %s is writable' % (name, c))
                except ValueError:
                    pass
        if mrv is not rv or mre is not re:
            fails.append('O2 rv/re changed')
        files = sorted(os.listdir(os.path.join(d, 'day=20261203')))
        CL.map_day(({c: a.copy() for c, a in keep[0].items()}, {c: a.copy() for c, a in keep[1].items()}, rv, re), 20261203)
        if sorted(os.listdir(os.path.join(d, 'day=20261203'))) != files or len(files) != 4 or any('.part' in f for f in files):
            fails.append('O3 equal bytes made another file: %s' % files)
        v2 = {c: a + 1 for c, a in keep[0].items()}
        CL.map_day((v2, keep[1], rv, re), 20261203)
        if len(os.listdir(os.path.join(d, 'day=20261203'))) != 6:
            fails.append('O3 other bytes did not make new files')
        blob = CL._pk((mv, me, mrv, mre))
        if len(blob) > 200_000:
            fails.append('O5 the pickled day holds the array bytes (%d bytes)' % len(blob))
        back = pickle.loads(blob)
        if not all(isinstance(back[0][c], np.memmap) and np.array_equal(np.asarray(back[0][c]), keep[0][c], equal_nan=True) for c in keep[0]):
            fails.append('O5 the pickled day does not come back as the same maps')
    finally:
        if own:
            shutil.rmtree(d, ignore_errors=True)
print('OWNMM TESTS %s %s' % ('PASS' if not fails else 'FAIL', fails)); sys.exit(1 if fails else 0)
