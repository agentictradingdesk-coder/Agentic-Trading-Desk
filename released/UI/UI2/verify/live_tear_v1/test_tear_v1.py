#!/usr/bin/env python3
"""test_tear_v1.py (UI, 31 Oct 2026): ONE SAVE, ONE VIEW (UI2 V2.16, the tear fix). J20265026 / J20265031: u2_livesnap.py wrote its data
files first and latest.json 3.6-6.6 s later each minute, so a page asked in between showed rows of the new save under the old heading
(C0 of HYPE: 1570 rows on one server, 1567 on the other, same heading). Planted cache in a temp folder, the real code loaded from <code>,
smallest first:
 (1) next_open_file: no latest.json -> slot a; latest names a -> b; names b -> a; a broken latest.json -> a
 (2) save_files: every *.bin of the open days (the day of each time and the day before), sizes as on disk; other days and other files out
 (3) save_rows: an open-day file reads only the bytes the save names (rows appended after the save unseen)
 (4) an open-day file the save does not name: no row yet; (5) a closed day: the whole file; (6) a snapshot made before V2.16 (no files):
     the whole file; (7) a missing file: None; (8) open_hours_file: the named slot, else alarms_open.npz
 (9) THE J20265026 CASE through the real readers: the save names slot a (1567 C0 rows of HYPE), slot b already holds 1570 (the next run
     half way): u2_livechart.alarm_points and livelayer._alarm_series both give 1567; when latest.json names b, both give 1570
 (10) PRICE through the real readers: /livelayerseries/ (liveseries) and u2_livechart.points give the save's rows, not the half-way ones
 (11) WRITER + READER IN THE REAL ORDER: rows appended, save_files, latest.json; then the next run appends and writes its slot (half way):
     the page shows save 1 exactly; after the next latest.json, save 2 exactly
 (12) V2.19 (LIVE4's item): an open-day file SHORTER than the bytes its save names: the rows it holds are read (as before) and the
     server log (stderr) says SHORT FILE once for that file and size, not again on the next read
 then TEETH: 6 planted mutants of the fix, each must fail at least one check.
USE: python3 -B test_tear_v1.py <code folder of UI2>   (exit 0 = all pass)"""
import calendar, contextlib, importlib, io, json, os, sys, tempfile

import numpy as np

CODE = os.path.abspath(sys.argv[1])
TMP = tempfile.mkdtemp(prefix='tear_'); CACHE = os.path.join(TMP, 'cache_live'); os.makedirs(CACHE)
os.environ.update(U2_LIVE_CACHE=CACHE, U2_LIVE_KEEP_S='0', U2_LIVE_STATE=os.path.join(TMP, 'state'), U2_LIVE_DIR=TMP)
sys.path.insert(0, CODE)
import u2_livesnap as W          # noqa: E402  the writer
import u2_faces.livelayer as R   # noqa: E402  the Live layer tab's reader (and the helpers)
import u2_livechart as LC        # noqa: E402  the Live tab's reader
assert W.CACHE == CACHE and R.CACHE == CACHE, (W.CACHE, R.CACHE)

US = 1_000_000
T = calendar.timegm((2026, 10, 31, 0, 0, 30, 0, 0, 0))          # 30 s after midnight: open days 20261030 and 20261031
D, D0 = '20261031', '20261030'
CHECKS = []


def check(f):
    CHECKS.append(f)
    return f


def px_rows(n, t0=0):
    a = np.zeros(n, dtype=R.PX)
    a['t'] = (calendar.timegm((2026, 10, 31, 0, 0, 0, 0, 0, 0)) + np.arange(t0, t0 + n) * 3) * US; a['px'] = 100 + np.arange(t0, t0 + n)
    a['kn'] = a['t'] + 1; return a


def put(rel, a, mode='wb'):
    p = os.path.join(CACHE, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, mode) as f:
        f.write(a.tobytes())
    return p


def write_latest(snap):
    with open(os.path.join(CACHE, 'latest.json'), 'w') as f:
        json.dump(snap, f)


def npz_c0(path, n):
    t = (calendar.timegm((2026, 10, 31, 0, 0, 0, 0, 0, 0)) + np.arange(n)) * US
    np.savez(path, code=np.zeros(n, 'i4'), coin=np.zeros(n, 'i4'), side=np.zeros(n, 'i4'), v=np.arange(n, dtype='f8'), as_of_us=t,
             known_at_us=t + 1, stale=np.zeros(n, 'u1'), x_sigma=np.ones(n))


def reset():
    """a fresh empty cache folder for the check (nothing is ever deleted): the readers and the writer pointed at it"""
    global CACHE
    CACHE = tempfile.mkdtemp(prefix='cache_', dir=TMP)
    R.CACHE = W.CACHE = CACHE
    LC._HOUR.clear()


@check
def c1_next_open_file():
    reset()
    assert W.next_open_file(CACHE) == 'alarms_open_a.npz'
    write_latest({'alarms': {'open_file': 'alarms_open_a.npz'}}); assert W.next_open_file(CACHE) == 'alarms_open_b.npz'
    write_latest({'alarms': {'open_file': 'alarms_open_b.npz'}}); assert W.next_open_file(CACHE) == 'alarms_open_a.npz'
    with open(os.path.join(CACHE, 'latest.json'), 'w') as f:
        f.write('{broken')
    assert W.next_open_file(CACHE) == 'alarms_open_a.npz'


@check
def c2_save_files():
    reset()
    put(D + '/px/BTC.bin', px_rows(4)); put(D0 + '/a1/ETH.bin', np.zeros(3, R.A1)); put('20261029/px/BTC.bin', px_rows(2))
    put(D + '/ml.bin', np.zeros(5, R.ML)); put(D + '/px/notes.txt', px_rows(1))
    fs = W.save_files(CACHE, [T])
    assert fs['open_days'] == [D0, D], fs['open_days']
    want = {os.path.join(D, 'px', 'BTC.bin'): 4 * R.PX.itemsize, os.path.join(D0, 'a1', 'ETH.bin'): 3 * R.A1.itemsize,
            os.path.join(D, 'ml.bin'): 5 * R.ML.itemsize}
    assert fs['bytes'] == want, fs['bytes']


@check
def c3_to_c7_save_rows():
    reset()
    p = put(D + '/px/BTC.bin', px_rows(10))
    snap = {'files': {'open_days': [D0, D], 'bytes': {os.path.join(D, 'px', 'BTC.bin'): 6 * R.PX.itemsize}}}
    a = R.save_rows(snap, p, R.PX); assert len(a) == 6 and a['px'].tolist() == list(range(100, 106)), len(a)        # (3)
    q = put(D + '/px/ETH.bin', px_rows(5)); assert len(R.save_rows(snap, q, R.PX)) == 0                               # (4)
    old = put('20261029/px/BTC.bin', px_rows(7)); assert len(R.save_rows(snap, old, R.PX)) == 7                        # (5)
    assert len(R.save_rows({}, p, R.PX)) == 10 and len(R.save_rows(None, p, R.PX)) == 10                              # (6)
    assert R.save_rows(snap, os.path.join(CACHE, D, 'px', 'SOL.bin'), R.PX) is None                                    # (7)


@check
def c8_open_hours_file():
    reset()
    assert R.open_hours_file({'alarms': {'open_file': 'alarms_open_b.npz'}}) == os.path.join(CACHE, 'alarms_open_b.npz')
    assert R.open_hours_file({'alarms': {}}) == os.path.join(CACHE, 'alarms_open.npz')
    assert R.open_hours_file(None) == os.path.join(CACHE, 'alarms_open.npz')


@check
def c9_j20265026_case():
    reset()
    npz_c0(os.path.join(CACHE, 'alarms_open_a.npz'), 1567); npz_c0(os.path.join(CACHE, 'alarms_open_b.npz'), 1570)
    al = {'codes': ['C0'], 'coins': ['HYPE'], 'spilled': [], 'open_file': 'alarms_open_a.npz'}
    d0 = calendar.timegm((2026, 10, 31, 0, 0, 0, 0, 0, 0)) * US; d1 = d0 + 86_400 * US
    s = {'alarms': al}
    got, _ = LC.alarm_points(s, 'HYPE', 'C0', d0, d1); pts, _ = R._alarm_series(s, 'HYPE', 'C0', d0, d1, 0)
    assert len(got[0]) == 1567 and len(pts) == 1567, (len(got[0]), len(pts))
    s = {'alarms': dict(al, open_file='alarms_open_b.npz')}
    got, _ = LC.alarm_points(s, 'HYPE', 'C0', d0, d1); pts, _ = R._alarm_series(s, 'HYPE', 'C0', d0, d1, 0)
    assert len(got[0]) == 1570 and len(pts) == 1570, (len(got[0]), len(pts))


@check
def c10_price_through_the_routes():
    reset()
    put(D + '/px/HYPE.bin', px_rows(9))
    snap = {'snap_id': '1', 'files': {'open_days': [D0, D], 'bytes': {os.path.join(D, 'px', 'HYPE.bin'): 6 * R.PX.itemsize}}}
    write_latest(snap)
    out = R.liveseries({'c': 'HYPE', 'm': 'PRICE.px', 'd': D})
    assert len(out['points']) == 6, len(out['points'])
    got, _ = LC.points(snap, 'HYPE', 'PRICE.px', D)
    assert len(got[0]) == 6, len(got[0])


@check
def c11_writer_and_reader_in_the_real_order():
    reset()
    put(D + '/px/HYPE.bin', px_rows(5))                                          # run 1 appends
    s1 = {'snap_id': '1', 'files': W.save_files(CACHE, [T]), 'alarms': {'open_file': W.next_open_file(CACHE)}}
    write_latest(s1)                                                             # run 1's latest.json
    put(D + '/px/HYPE.bin', px_rows(3, 5), mode='ab')                            # run 2 half way: appended, its latest.json not yet
    put(D + '/px/SOL.bin', px_rows(2))                                           # and a coin new in run 2
    slot2 = W.next_open_file(CACHE); assert slot2 != s1['alarms']['open_file'], slot2
    assert len(R.liveseries({'c': 'HYPE', 'm': 'PRICE.px', 'd': D})['points']) == 5
    assert len(R.liveseries({'c': 'SOL', 'm': 'PRICE.px', 'd': D})['points']) == 0
    s2 = {'snap_id': '2', 'files': W.save_files(CACHE, [T]), 'alarms': {'open_file': slot2}}
    write_latest(s2)                                                             # run 2's latest.json
    assert len(R.liveseries({'c': 'HYPE', 'm': 'PRICE.px', 'd': D})['points']) == 8
    assert len(R.liveseries({'c': 'SOL', 'm': 'PRICE.px', 'd': D})['points']) == 2


@check
def c12_short_file_is_flagged():
    reset(); getattr(R, '_SHORT', set()).clear()                                # each run of the checks starts with no file flagged
    p = put(D + '/px/ZEC.bin', px_rows(4))
    snap = {'files': {'open_days': [D0, D], 'bytes': {os.path.join(D, 'px', 'ZEC.bin'): 6 * R.PX.itemsize}}}
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        a = R.save_rows(snap, p, R.PX); b = R.save_rows(snap, p, R.PX)
    assert len(a) == 4 and len(b) == 4 and a['px'].tolist() == list(range(100, 104)), (len(a), len(b))
    lines = [x for x in err.getvalue().splitlines() if x.startswith('SHORT FILE')]
    assert len(lines) == 1 and os.path.join(D, 'px', 'ZEC.bin') in lines[0] and '%d bytes' % (6 * R.PX.itemsize) in lines[0], lines
    err = io.StringIO()
    q = put(D + '/px/ZEC2.bin', px_rows(6))
    with contextlib.redirect_stderr(err):
        R.save_rows({'files': {'open_days': [D0, D], 'bytes': {os.path.join(D, 'px', 'ZEC2.bin'): 6 * R.PX.itemsize}}}, q, R.PX)
    assert 'SHORT FILE' not in err.getvalue(), err.getvalue()


def run(quiet=False):
    bad = 0
    for f in CHECKS:
        try:
            f()
            if not quiet:
                print('ok   %s' % f.__name__)
        except AssertionError as e:
            bad += 1
            if not quiet:
                print('FAIL %s: %s' % (f.__name__, e))
    return bad


def m_save_rows_whole(snap, path, dtype):
    return None if not os.path.isfile(path) else np.fromfile(path, dtype=dtype)


def m_save_rows_unnamed_whole(snap, path, dtype):
    fs = (snap or {}).get('files')
    if not os.path.isfile(path):
        return None
    n = ((fs or {}).get('bytes') or {}).get(os.path.relpath(path, CACHE)) if isinstance(fs, dict) else None
    return np.fromfile(path, dtype=dtype) if n is None else np.fromfile(path, dtype=dtype, count=n // dtype.itemsize)


def m_save_files_today_only(cache, times_s):
    days = sorted({__import__('time').strftime('%Y%m%d', __import__('time').gmtime(t)) for t in times_s if t})
    out = {}
    for d in days:
        for dp, dn, fn in os.walk(os.path.join(cache, d)):
            for f in fn:
                if f.endswith('.bin'):
                    out[os.path.relpath(os.path.join(dp, f), cache)] = os.path.getsize(os.path.join(dp, f))
    return {'open_days': days, 'bytes': out}


MUTANTS = [
    ('save_rows reads the whole file', R, 'save_rows', m_save_rows_whole),
    ('save_rows reads an unnamed open-day file whole', R, 'save_rows', m_save_rows_unnamed_whole),
    ('open_hours_file ignores the named slot', R, 'open_hours_file', lambda snap: os.path.join(CACHE, 'alarms_open_b.npz')),
    ('next_open_file always slot a', W, 'next_open_file', lambda cache: 'alarms_open_a.npz'),
    ('save_files only the day of the time', W, 'save_files', m_save_files_today_only),
    ('a short file is read silently', R, '_short', lambda rel, n, have: None),
]


if __name__ == '__main__':
    bad = run()
    alive = 0
    for name, mod, attr, mut in MUTANTS:
        orig = getattr(mod, attr); setattr(mod, attr, mut)
        try:
            caught = run(quiet=True) > 0
        finally:
            setattr(mod, attr, orig)
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name)); alive += not caught
    print('TEAR %s: checks %d of %d, mutants caught %d of %d' % ('PASS' if not bad and not alive else 'FAIL', len(CHECKS) - bad, len(CHECKS),
                                                                len(MUTANTS) - alive, len(MUTANTS)))
    sys.exit(1 if bad or alive else 0)
