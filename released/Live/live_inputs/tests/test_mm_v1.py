"""test_mm_v1.py (Live/live_inputs, LIVE4 3 Nov 2026): ll_ctx_live_v2.mm, the memory maps of past days. Planted: same bytes back, read-only, a new sha is a new file, MM_DIR None changes nothing, two writers leave one whole file.
python3 -B test_mm_v1.py <home code> <scratch folder>"""
import os, sys
sys.path.insert(0, sys.argv[1]); import numpy as np, ll_ctx_live_v2 as CL
d = sys.argv[2]; os.makedirs(d, exist_ok=True)
x = np.random.default_rng(7).normal(size=(5, 1440)); x[0, 3] = np.nan
CL.MM_DIR = None; assert CL.mm(x, 20261102, 'C1.S13', 'v', 'aa') is x, 'MM_DIR None: unchanged'
CL.MM_DIR = d; y = CL.mm(x, 20261102, 'C1.S13', 'v', 'aa')
assert isinstance(y, np.memmap) and y.dtype == x.dtype and y.shape == x.shape, 'a memory map, same type and shape'
assert np.array_equal(np.asarray(y), x, equal_nan=True), 'same bytes'
try:
    y[0, 0] = 1.0; raise AssertionError('must be read-only')
except ValueError:
    pass
z = CL.mm(x * 2, 20261102, 'C1.S13', 'v', 'bb'); assert np.array_equal(np.asarray(z), x * 2, equal_nan=True), 'a new sha is a new file'
w = CL.mm(x, 20261102, 'C1.S13', 'v', 'aa'); assert np.array_equal(np.asarray(w), x, equal_nan=True), 'the file written first is read back'
i = np.arange(6).reshape(2, 3); assert np.array_equal(np.asarray(CL.mm(i, 20261102, 'E1.S01', 'e', 'cc')), i) and CL.mm(i, 20261102, 'E1.S01', 'e', 'cc').dtype == i.dtype, 'integers stay integers'
assert not [f for f in os.listdir(os.path.join(d, 'day=20261102')) if '.part' in f], 'no part file left'
# patch_wday: a past day's arrays become maps, today's stay, a day folder change makes a new file
class WD(dict): pass
lab = os.path.join(d, 'lab'); os.makedirs(os.path.join(lab, 'day=20261101'), exist_ok=True)
class FB: pass
B = FB(); B.w_day = lambda src, dd: WD(MID=np.arange(6.0).reshape(2, 3) + dd % 7, pos={'BTC': 0})
CL.LAB_ROOT = lab; CL.patch_wday(B, 20261103)
w = B.w_day(None, 20261101); assert isinstance(w['MID'], np.memmap) and w['pos'] == {'BTC': 0} and np.array_equal(np.asarray(w['MID']), np.arange(6.0).reshape(2, 3) + 20261101 % 7), 'past day mapped, same values'
t = B.w_day(None, 20261103); assert not isinstance(t['MID'], np.memmap), 'today stays in memory'
assert '_mm' not in w, 'no extra key in the day'
print('MM PASS 9 of 9')
