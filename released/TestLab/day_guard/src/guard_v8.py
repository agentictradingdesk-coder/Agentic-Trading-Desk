"""guard_v8.py - F1 (seat ruling, 7 Dec, lane E). guard_v7 (827806bd72178705) rebuilt on ONE list file, plus guarded reads of all-days files.
 - The allowed list comes ONLY from tool_v4/ALLOWED_DAYS.parquet (coin, day; 580 rows). Before anything else its sha256 is compared with the stamped value
   (stamp F1, 2026-12-07T12:30:41Z block f0dc478d, sha16 8e1dfb3b42cdd117); any difference raises ListChanged and nothing is opened. events_v5 is NOT imported.
 - check / path / open_table / metadata_rows / open_cache: as guard_v7 (allowed coin-day first, then pyarrow; superseded stores EV5/, EV85F/, PQ5/ refused).
 - open_numbers(path, coin, day, columns): an ALL-DAYS numbers file (rows keyed by t): the day is checked first, then only rows t in (d0, d0 + 86400] are read.
 - prices(coin, t_from, t_to): the 3-second price file PX_<coin>.npy (ALL DAYS). Index i is the bin ending at G0 + 3 (i + 1) (outcome_v1.py L24). Every
   bin end in (t_from, t_to] must lie in an allowed coin-day (a bin ending at x belongs to the day of x - 1 s, so 24:00 belongs to the day it ends);
   any bin outside raises NotAllowedDay BEFORE the file is touched. Returns (bin end times, prices).
 No bypass flag. CLI: guard_v8.py test"""
import os, sys, inspect, re, hashlib, numpy as np, pandas as pd, pyarrow.parquet as pq
V4 = os.path.dirname(os.path.abspath(__file__))
LIST = V4 + '/ALLOWED_DAYS.parquet'; LIST_SHA = '8e1dfb3b42cdd117'    # stamp F1 block f0dc478d
TAB = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE'; PXD = '${DATA_DRIVE}/LAB_DATA/models/block2_trigger/2A_situation/v3/out'; G0 = 1757462400
class NotAllowedDay(Exception): pass
class ListChanged(Exception): pass
class Superseded(Exception): pass
def _load(p=LIST, want=LIST_SHA):
    b = open(p, 'rb').read(); s = hashlib.sha256(b).hexdigest()
    if not s.startswith(want): raise ListChanged(f'REFUSED: {os.path.basename(p)} sha16 {s[:16]} differs from the stamped {want}')
    L = pd.read_parquet(p); return frozenset(zip(L.coin.astype(str), L.day.astype(str))), frozenset(L.day.astype(str))
ALLOWED_CD, ALLOWED = _load()
def _day(d):
    d = str(d); return f'{d[:4]}-{d[4:6]}-{d[6:8]}' if re.fullmatch(r'\d{8}', d) else d
def _caller():
    return next((f'{os.path.basename(f.filename)}:{f.lineno} {f.function}' for f in inspect.stack()[2:] if f.function not in ('check', 'path', 'open_table', 'metadata_rows', 'open_cache', 'open_numbers', 'prices')), '?')
def check(d, what='', coin=None):
    dd = _day(d)
    if (dd not in ALLOWED) or (coin is not None and (coin, dd) not in ALLOWED_CD):
        raise NotAllowedDay(f'REFUSED: a day that is not one of the {len(ALLOWED)} allowed days ({what}); caller {_caller()}')
    return dd
def path(c, d, layer='SIZESPEED', root=None):
    dd = check(d, f'{layer} {c}', c); return f'{root or TAB}/coin={c}/day={dd.replace("-", "")}/{layer}.parquet'
def open_table(c, d, layer='SIZESPEED', columns=None, filters=None, root=None):
    return pq.read_table(path(c, d, layer, root), columns=columns, filters=filters).to_pandas()
def metadata_rows(c, d, layer='SIZESPEED', root=None):
    return pq.ParquetFile(path(c, d, layer, root)).metadata.num_rows
SUPERSEDED = tuple(V4 + '/' + x + '/' for x in ('EV5', 'EV85F', 'PQ5'))
def open_cache(p, d, coin=None, **kw):
    ap = os.path.abspath(p)
    if ap.startswith(SUPERSEDED): raise Superseded(f'REFUSED: {ap.replace(V4 + "/", "")} is in a superseded store (order 93)')
    check(d, f'cache {os.path.basename(p)}', coin); return pd.read_parquet(p, **kw)
def open_numbers(p, coin, d, columns=None):
    dd = check(d, f'numbers {os.path.basename(p)}', coin); d0 = int(pd.Timestamp(dd, tz='UTC').timestamp())
    cols = None if columns is None else (['t'] + [c for c in columns if c != 't'])
    return pq.read_table(p, columns=cols, filters=[('t', '>', d0), ('t', '<=', d0 + 86400)]).to_pandas()
def prices(coin, t_from, t_to, pxd=PXD):
    t_from, t_to = int(t_from), int(t_to); i0 = (t_from - G0) // 3; i1 = (t_to - G0) // 3 - 1     # bins ending in (t_from, t_to]
    ends = G0 + 3 * (np.arange(i0, i1 + 1) + 1)
    days = set(pd.to_datetime(np.unique((ends - 1) // 86400) * 86400, unit='s').strftime('%Y-%m-%d'))
    bad = [d for d in days if (coin, d) not in ALLOWED_CD]
    if bad: raise NotAllowedDay(f'REFUSED: the price range reaches {len(bad)} day(s) that are not allowed; caller {_caller()}')
    P = np.load(f'{pxd}/PX_{coin}.npy', mmap_mode='r'); return ends, np.asarray(P[i0:i1 + 1], float)
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'test':
    import tempfile, shutil, pyarrow as pa
    res = []
    def t(nm, f, exc):
        try: f(); res.append((nm, exc is None, 'no refusal'))
        except Exception as e: res.append((nm, exc is not None and isinstance(e, exc), type(e).__name__ + ': ' + str(e)[:110]))
    al = sorted(ALLOWED)
    t('list has 580 coin-days and 116 days', lambda: (_ for _ in ()).throw(AssertionError()) if (len(ALLOWED_CD), len(ALLOWED)) != (580, 116) else None, None)
    t('allowed day opens (BTC 2025-10-24)', lambda: open_table('BTC', '2025-10-24', columns=['minute_t'], filters=[('part', '==', 'INTO')]), None)
    root = tempfile.mkdtemp(dir=os.environ.get('TMPDIR')); dp = f'{root}/coin=BTC/day=19990101'; os.makedirs(dp)
    pq.write_table(pa.table({'minute_t': np.array([1], np.int64)}), dp + '/SIZESPEED.parquet')
    t('dummy far-past day refused before opening', lambda: open_table('BTC', '1999-01-01', root=root), NotAllowedDay)
    t('compact date refused', lambda: check('19990101'), NotAllowedDay)
    t('superseded store refused on an allowed day', lambda: open_cache(V4 + '/EV5/SIZESPEED_CL2_2of3_R5/BTC_2025-10-24.parquet', '2025-10-24'), Superseded)
    bad = tempfile.mkdtemp(dir=os.environ.get('TMPDIR')) + '/ALLOWED_DAYS.parquet'; L = pd.read_parquet(LIST); L.iloc[:-1].to_parquet(bad, index=False)
    t('a changed list file (one row dropped) refused', lambda: _load(bad), ListChanged)
    # prices: an allowed day whose next day is not allowed (chosen from the list itself, never printed)
    d = next(x for x in al if (pd.Timestamp(x) + pd.Timedelta(days=1)).strftime('%Y-%m-%d') not in ALLOWED); d0 = int(pd.Timestamp(d, tz='UTC').timestamp())
    t('price range inside an allowed day returns bins', lambda: (lambda r: (_ for _ in ()).throw(AssertionError()) if len(r[0]) != 200 or not np.isfinite(r[1]).any() else None)(prices('BTC', d0 + 3600, d0 + 4200)), None)
    t('price range ending exactly at 24:00 of an allowed day passes', lambda: prices('BTC', d0 + 86400 - 600, d0 + 86400), None)
    t('PLANTED: price range crossing into a non-allowed next day refused', lambda: prices('BTC', d0 + 86400 - 600, d0 + 86400 + 600), NotAllowedDay)
    t('PLANTED: one 3-second bin past 24:00 refused', lambda: prices('BTC', d0 + 86400 - 3, d0 + 86400 + 3), NotAllowedDay)
    nf = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/NUM_BTC_dim6_forced.parquet'
    t('numbers file, allowed day: rows only inside the day', lambda: (lambda X: (_ for _ in ()).throw(AssertionError()) if len(X) == 0 or X.t.min() <= d0 or X.t.max() > d0 + 86400 else None)(open_numbers(nf, 'BTC', d, ['bn_l.v1'])), None)
    t('numbers file, far-past day refused', lambda: open_numbers(nf, 'BTC', '1999-01-01', ['bn_l.v1']), NotAllowedDay)
    shutil.rmtree(root)
    for nm, ok, msg in res: print(f'{"PASS" if ok else "FAIL"} {nm}: {msg}')
    print('GUARD V8 TEST', 'PASS' if all(r[1] for r in res) else 'FAIL', f'{sum(r[1] for r in res)} of {len(res)}')
