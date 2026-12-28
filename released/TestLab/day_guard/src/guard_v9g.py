"""guard_v9g.py = guard_v9f.py (sha16 635ec12197524ce6, stamped E5V9F_20261207T134509Z, frozen) with the names changed (guard_v9f->guard_v9g, gate_v3e->gate_v3f); items added before the first stamp are listed in the text below.
guard_v9g.py = guard_v9e.py (sha16 3f86a4197cf92d4f, stamped E5V9E_20261207T133937Z, frozen) with the names changed (guard_v9e->guard_v9g, gate_v3d->gate_v3f); fixes added before the first stamp are listed in the text below.
guard_v9g.py = guard_v9d.py (sha16 5368ead2aca0c5c3, frozen, never edited again) with only the names changed (guard_v9d->guard_v9g, gate_v3c->gate_v3f, receipts V9D->V9E / V3C->V3D): the coordinator's rule, a stamped program is never edited in place.
guard_v9g.py - lane E5 (7 Dec). TWIN of guard_v9c (339c8e34af8a7fe2, untouched). NOT the program of record (the seat's word).
Why: a lane read numbers/SIZESPEED_V0_11/KINDS_<coin> (kind and reason metadata, no minute rows) directly, outside the guard. Coordinator ruling: the guard's
next version opens metadata files of the numbers store under the guard; the gate refuses any direct open under numbers/. Plus the gate self-test alert (lane E2):
every open-log row now carries the RUN ID of its run, so a read-back selects its own rows, never by time window.
Changes against guard_v9c:
 1. open_numbers_meta(store, coin, root=None) -> DataFrame. The ONLY allowed metadata files: META = {'SIZESPEED_V0_11': 'KINDS_<coin>'} (file KINDS_<coin>.parquet,
    or KINDS_<coin> without extension) under the numbers store ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers (the root of guard_v8 / guard_v9c), coin one of the
    5 coins of ALLOWED_DAYS.parquet. Checked in this order; each refusal is logged, then NotMetadata is raised:
      root named 'numbers'; store in META (so no '/', '..'); coin in the 5 coins; the file exists, is ONE plain file (a folder = day partitions: refused) and its real
      path is the expected one (no link out); from the parquet footer only: no time-like column (name t, ts, time, timestamp, datetime, date, day, minute, minute_t,
      utc, or ending _t _ts _time _day _date _minute _utc; or a timestamp / date / time / duration type, nested included) and at most 50000 rows; then the rows are
      read and DROPPED (never returned) if any number is a unix time (1.5e9..2.0e9 s or 1.5e12..2.0e12 ms) or any text or column name holds a date (19xx / 20xx,
      YYYY-MM-DD or YYYYMMDD). One open-log row per open, reason 'numbers metadata file read through the guard (KINDS)'.
 2. Hook: each path is judged as given, as its absolute path and as its real path (v9c judged only the text as given: a relative 'numbers/...' opened from inside
    ONE_PLACE was not caught); the numbers root itself (no trailing slash, e.g. os.listdir) is protected; os.listdir()/os.scandir() with no argument judge '.';
    the log shows the absolute path. A raw numbers read names open_numbers / open_numbers_meta.
 3. Every log row carries run_id = env GUARD_V9_RUNID (set by gate_v3f run); without it the process makes one (pid + ns) and puts it in its environment, so its
    children and pool workers share it.
 5. RUN HEADER (seat item g): at import each process writes one row via='header' (run id, program sha16, pid, reason 'run header ... 0 protected opens so far',
    allowed, not refused). It is not an open: read-backs count opens as rows with via != 'header'.
 6. (guard_v9g, seat ruling) a refusal never carries a date: every exception raised through the guard functions has any date (19xx / 20xx, YYYY-MM-DD or
    YYYYMMDD) replaced by '<date>' (original exception suppressed), and every REFUSED log row has dates masked in file and reason (guard_v8 style, not guard_v7 L15).
 4. One guard per process: importing guard_v9g after guard_v9c's hook is on raises ImportError; guard_v9c imported after v9d does not hook again.
 7. (guard_v9g, seat 13:37Z) pyarrow.dataset.dataset is hooked (a list of paths is judged item by item), so pq.ParquetDataset and pq.read_pandas are judged too;
    pq.read_pandas is also wrapped itself.
 8. (guard_v9g) pq.ParquetDataset is wrapped itself (as pq.ParquetFile in v9c): for ONE file pyarrow builds the dataset without ds.dataset (core.py L1461-1468),
    so guard_v9e did not judge it (its base test (i) FAIL, 13:40Z). Code that does isinstance(x, pq.ParquetDataset) breaks, as for ParquetFile since v9.
 9. (guard_v9g, seat 13:44Z ruling, census design SECTION_MANIFEST_CENSUS_V1) metadata_cache(p, d, coin) -> num_rows of ONE file of the V4 cache stores
    EV9 / EV9P17 / NONUM_WORDS_V8 / NONUM_V7_WORDS: the coin-day is checked first, then the store, then the name <coin>_<day>.parquet; only the parquet footer
    is read; each call writes one open-log row (allowed, or refused with no date). Raw reads of these stores are NOT judged by the hook (they are not TABLE or
    numbers paths); gate_v3f R6 refuses polars / duckdb / pyarrow.dataset reads that name them.
 Not covered by the hook: os.open, io.FileIO, pyarrow.fs / pa.OSFile / pa.memory_map / pa.ipc / feather, pandas read_csv / read_feather / read_pickle / HDFStore,
 numpy memmap / fromfile / loadtxt, mmap, a subprocess (cat, a shell).
Everything else = guard_v9c."""
import os, sys, re, time, atexit, hashlib, threading, builtins, io
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
V4 = os.path.dirname(os.path.abspath(__file__))
if V4 not in sys.path: sys.path.insert(0, V4)
if getattr(builtins, '_guard_v9_on', False) and not getattr(builtins, '_guard_v9g_on', False):
    raise ImportError('REFUSED: another guard hook (guard_v9 / v9b / v9c) is already on in this process; use guard_v9g alone')
import guard_v8 as G8
from guard_v8 import NotAllowedDay, Superseded, ListChanged, ALLOWED, ALLOWED_CD
class RawAllDays(Exception): pass
class NotMetadata(Exception): pass
LOGD = V4 + '/OPENLOG_V9'
NUM = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers'
META = {'SIZESPEED_V0_11': 'KINDS_{coin}'}
COINS = frozenset(c for c, _ in ALLOWED_CD)
MAX_META_ROWS = 50000
RX_TAB = re.compile(r'/ONE_PLACE/TABLE/coin=([A-Za-z0-9]+)/day=(\d{8})')
RX_TABLIST = re.compile(r'/ONE_PLACE/TABLE(/coin=[A-Za-z0-9]+)?/?$')
RX_ALLDAYS = re.compile(r'/ONE_PLACE/numbers(/|$)|/PX_[A-Za-z0-9]+\.npy$')
RX_WITHDRAWN = re.compile(r'(?<![A-Za-z0-9])(EV5|EV85F|PQ5|PQ4B)(?![0-9])|OUTCOME_V1(?!_NOTALLOWED)|SHAPE_WORDS|SHAPE_STARTS|CHAIN_(COUNTS|RARE|C4|C5)|DIRECTION_SIZESPEED|'
                          r'GROUPMAP_SIZESPEED(?!_V6)|ALLOWED_MINUTES_ALLMIN')
RX_TIMECOL = re.compile(r'^(t|ts|time|timestamp|datetime|date|day|minute|minute_t|utc)$|_(t|ts|time|day|date|minute|utc)$')
RX_DATE = re.compile(r'(?<!\d)(19|20)\d{2}-?(0[1-9]|1[0-2])-?(0[1-9]|[12]\d|3[01])(?!\d)')
if not os.environ.get('GUARD_V9_RUNID'): os.environ['GUARD_V9_RUNID'] = f'p{os.getpid()}_{time.time_ns()}'
RUN_ID = os.environ['GUARD_V9_RUNID']
_tl = threading.local(); ROWS = []
def _depth(): return getattr(_tl, 'd', 0)
def _inguard(): return getattr(_tl, 'g', 0) > 0
_main = os.path.abspath(getattr(sys.modules.get('__main__'), '__file__', '') or (sys.argv[0] if sys.argv and sys.argv[0] else '?'))
def _prog():
    m = os.environ.get('GUARD_V9_PROG') or os.path.abspath(getattr(sys.modules.get('__main__'), '__file__', '') or _main)   # set by gate_v3f run
    try:
        d = _depth(); _tl.d = d + 1
        try: s = hashlib.sha256(open(m, 'rb').read()).hexdigest()[:16] if os.path.isfile(m) else ''
        finally: _tl.d = d
    except Exception: s = ''
    return os.path.basename(m), s
def _log(p, coin, day, ok, reason, via):
    allowed = bool(ok); shown = p if allowed else RX_TAB.sub(lambda m: f'/ONE_PLACE/TABLE/coin={m.group(1)}/day=<not allowed>', p)
    if not allowed: shown, reason = RX_DATE.sub('<date>', shown), RX_DATE.sub('<date>', reason)   # seat ruling: no date in a refused row
    nm, s = _prog()
    ROWS.append(dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), program=nm, program_sha16=s, pid=os.getpid(), file=shown, coin=coin or '',
                     day=(day if allowed else ('not allowed' if day else '')), allowed=allowed, refused=not allowed, reason=reason, via=via,
                     run_id=os.environ.get('GUARD_V9_RUNID', RUN_ID), guard='guard_v9g'))
    flush()                                                  # every row written at once (pool workers can be terminated)
def _forms(p):
    ap = os.path.abspath(p)
    try: rp = os.path.realpath(p)
    except Exception: rp = ap
    return list(dict.fromkeys((p, ap, rp))), ap
def _judge(p):
    """-> None (not protected) or raises / logs"""
    if isinstance(p, (list, tuple)):                                   # ds.dataset / ParquetDataset take a list of paths: judge each
        for x in p: _judge(x)
        return
    if not isinstance(p, (str, bytes, os.PathLike)): return
    p = os.fsdecode(os.fspath(p)); via = 'guard' if _inguard() else 'raw'
    F, ap = _forms(p)
    if any(RX_WITHDRAWN.search(x) for x in F):
        _log(ap, None, None, False, 'withdrawn store', via); raise Superseded('REFUSED: a withdrawn store (gate_v3 R3 list)')
    m = next((mm for mm in (RX_TAB.search(x) for x in F) if mm), None)
    if m:
        c, d = m.group(1), f'{m.group(2)[:4]}-{m.group(2)[4:6]}-{m.group(2)[6:]}'
        if (c, d) in ALLOWED_CD: _log(ap, c, d, True, 'allowed coin-day', via); return
        _log(ap, c, d, False, 'coin-day not allowed', via); raise NotAllowedDay(f'REFUSED: a TABLE coin-day that is not one of the {len(ALLOWED)} allowed days (open-log hook)')
    if any(RX_TABLIST.search(x.rstrip('/') + '/') or RX_TABLIST.search(x) for x in F):
        _log(ap, None, None, False, 'listing of TABLE days', via); raise NotAllowedDay('REFUSED: listing the TABLE days (open-log hook)')
    if any(RX_ALLDAYS.search(x) for x in F):
        if _inguard(): _log(ap, getattr(_tl, 'coin', ''), getattr(_tl, 'day', ''), True, 'all-days file read through the guard', via); return
        _log(ap, None, None, False, 'all-days file read without the guard', via)
        raise RawAllDays('REFUSED: a file of the numbers store or PX_ read without the guard; use guard_v9g.open_numbers / open_numbers_meta / prices')
def _wrap(f, readmode=None, default=None):
    def w(*a, **k):
        if _depth() == 0:
            p = a[0] if a else k.get('source', k.get('path', k.get('file', k.get('where'))))
            if p is None and default is not None: p = default
            if readmode is None or readmode(a, k): _judge(p)
        _tl.d = _depth() + 1
        try: return f(*a, **k)
        finally: _tl.d -= 1
    w.__wrapped_v9__ = f; return w
def _rmode(a, k):
    m = a[1] if len(a) > 1 else k.get('mode', 'r'); return not any(x in str(m) for x in 'wax+')
def _install():
    if getattr(builtins, '_guard_v9g_on', False): return
    pq.read_table = _wrap(pq.read_table); pq.ParquetFile = _wrap(pq.ParquetFile); pq.read_schema = _wrap(pq.read_schema); pq.read_metadata = _wrap(pq.read_metadata)
    pd.read_parquet = _wrap(pd.read_parquet); np.load = _wrap(np.load); builtins.open = _wrap(builtins.open, _rmode); io.open = builtins.open
    os.listdir = _wrap(os.listdir, default='.'); os.scandir = _wrap(os.scandir, default='.'); builtins._guard_v9_on = True; builtins._guard_v9g_on = True
    import pyarrow.dataset as _ds                                      # seat 13:37Z: ds.dataset was not hooked; pq.ParquetDataset and the inner read of
    _ds.dataset = _wrap(_ds.dataset); pq.read_pandas = _wrap(pq.read_pandas)
    pq.ParquetDataset = _wrap(pq.ParquetDataset)                       # guard_v9g: a single file skips ds.dataset (pyarrow 25 core.py L1461-1468); v9e test (i) FAIL   # pq.read_pandas reach it by module attribute (pyarrow 25 core.py L1395, L1475)
    atexit.register(flush)
    import multiprocessing.util as MU; MU.Finalize(None, flush, exitpriority=100)     # pool workers exit through multiprocessing, not atexit
    _log('', None, '', True, 'run header: hooked run started, 0 protected opens so far', 'header')   # item (g): a run that opens nothing is still a hooked run
def flush():
    if not ROWS: return None
    os.makedirs(LOGD, exist_ok=True); nm, _ = _prog()
    out = f'{LOGD}/{os.path.splitext(nm)[0]}_{time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())}_{os.getpid()}_{time.time_ns()}_{len(ROWS)}.parquet'
    d = getattr(_tl, 'd', 0); _tl.d = d + 1                     # the log write itself is not a protected read
    try: pd.DataFrame(ROWS).to_parquet(out, index=False)
    finally: _tl.d = d
    ROWS.clear(); return out
class _guard:
    def __init__(self, coin='', day=''): self.c, self.d = coin, day
    def __enter__(self): _tl.g = getattr(_tl, 'g', 0) + 1; _tl.coin, _tl.day = self.c, self.d
    def __exit__(self, *e): _tl.g -= 1
def _g(fn, coin, day, *a, **k):
    """run a guard_v8 function under the guard flag; a refusal by guard_v8 itself is logged too"""
    with _guard(coin or '', '' if day is None else str(day)):
        try: return fn(*a, **k)
        except (NotAllowedDay, Superseded) as e:
            if not str(e).endswith('(open-log hook)') and 'gate_v3 R3' not in str(e): _log('', coin, str(day), False, 'refused by guard_v8: ' + type(e).__name__, 'guard')
            raise type(e)(RX_DATE.sub('<date>', str(e))) from None          # seat ruling: the refusal text never holds a date (as guard_v8, not guard_v7)
def check(d, what='', coin=None): return _g(G8.check, coin, d, d, what, coin)
def path(c, d, layer='SIZESPEED', root=None): return _g(G8.path, c, d, c, d, layer, root)
def open_table(c, d, layer='SIZESPEED', columns=None, filters=None, root=None): return _g(G8.open_table, c, d, c, d, layer, columns, filters, root)
def metadata_rows(c, d, layer='SIZESPEED', root=None): return _g(G8.metadata_rows, c, d, c, d, layer, root)
def open_cache(p, d, coin=None, **kw):
    if RX_WITHDRAWN.search(os.path.abspath(p)): _log(p, coin, None, False, 'withdrawn store', 'guard'); raise Superseded('REFUSED: a withdrawn store (gate_v3 R3 list)')
    return _g(G8.open_cache, coin, d, p, d, coin, **kw)
def open_numbers(p, coin, d, columns=None): return _g(G8.open_numbers, coin, d, p, coin, d, columns)
def prices(coin, t_from, t_to, pxd=G8.PXD): return _g(G8.prices, coin, None, coin, t_from, t_to, pxd)
# ---------------- numbers metadata ----------------
def meta_files(root=None):
    """the metadata files open_numbers_meta allows (names only; nothing is opened)"""
    return [f'{root or NUM}/{s}/{n.format(coin=c)}[.parquet]' for s, n in sorted(META.items()) for c in sorted(COINS)]
def _meta_no(p, coin, why):
    _log(p, coin, None, False, 'numbers metadata refused: ' + why, 'guard'); raise NotMetadata('REFUSED: ' + why + ' (guard_v9g.open_numbers_meta)')
def _timelike_type(t): return any(k in str(t) for k in ('timestamp', 'date32', 'date64', 'time32', 'time64', 'duration'))
def open_numbers_meta(store, coin, root=None):
    store, coin = str(store), str(coin); root = NUM if root is None else os.path.abspath(str(root))
    shown = f'{root}/{store}/KINDS_{coin}'
    if os.path.basename(root) != 'numbers': _meta_no(shown, coin, 'the root is not a numbers store')
    if store not in META: _meta_no(shown, coin, 'not a named metadata file of the numbers store (allowed: ' + ', '.join(f'{s}/{n}' for s, n in META.items()) + ')')
    if coin not in COINS: _meta_no(shown, coin, f'coin not one of the {len(COINS)} coins of the allowed list')
    base = f'{root}/{store}/{META[store].format(coin=coin)}'
    p = next((x for x in (base + '.parquet', base) if os.path.lexists(x)), None)
    if p is None: _meta_no(base, coin, 'no such metadata file')
    if os.path.isdir(p): _meta_no(p, coin, 'a folder (day partitions), not one metadata file')
    if not os.path.isfile(p) or os.path.realpath(p) != os.path.join(os.path.realpath(root), store, os.path.basename(p)): _meta_no(p, coin, 'the file links outside its place')
    with _guard(coin, ''):
        d = _depth(); _tl.d = d + 1                         # the reads below are judged here, not by the hook
        try:
            pf = pq.ParquetFile(p); sch = pf.schema_arrow; n = pf.metadata.num_rows
            bad = [f.name for f in sch if RX_TIMECOL.search(f.name.lower()) or _timelike_type(f.type) or RX_DATE.search(f.name)]
            if bad: _meta_no(p, coin, 'holds time-like columns (minute rows): ' + ', '.join(bad[:5]))
            if n > MAX_META_ROWS: _meta_no(p, coin, f'{n} rows: more than {MAX_META_ROWS}, not a metadata file')
            X = pf.read().to_pandas()
        finally: _tl.d = d
    for c in X.columns:
        s = X[c]
        if pd.api.types.is_bool_dtype(s): continue
        if pd.api.types.is_numeric_dtype(s):
            v = pd.to_numeric(s, errors='coerce').abs()
            if (((v >= 1.5e9) & (v <= 2.0e9)) | ((v >= 1.5e12) & (v <= 2.0e12))).any(): del X; _meta_no(p, coin, f'holds unix times in its values (column {c})')
        elif s.dropna().astype(str).str.contains(RX_DATE).any(): del X; _meta_no(p, coin, f'holds a date in its values (column {c})')
    _log(p, coin, '', True, 'numbers metadata file read through the guard (KINDS)', 'guard')
    return X
# ---------------- cache metadata (guard_v9g, seat 13:44Z ruling on the census design) ----------------
CACHE_STORES = ('EV9', 'EV9P17', 'NONUM_WORDS_V8', 'NONUM_V7_WORDS')        # tool_v4/<store>/<COIN>_<YYYY-MM-DD>.parquet
RX_CACHEF = re.compile(r'^([A-Za-z0-9]+)_(\d{4}-\d{2}-\d{2})\.parquet$')
def _cache_no(p, coin, why, exc):
    _log(p, coin, 'x' if exc is NotAllowedDay else '', False, 'cache metadata refused: ' + why, 'guard'); raise exc(RX_DATE.sub('<date>', 'REFUSED: ' + why + ' (guard_v9g.metadata_cache)'))
def metadata_cache(p, d, coin):
    """-> num_rows from the parquet footer of ONE file of the cache stores EV9 / EV9P17 / NONUM_WORDS_V8 / NONUM_V7_WORDS (tool_v4). Order of checks, each
    refusal logged then raised, no date in the text or the row: 1) the coin-day (coin, d) is one of the allowed coin-days (checked FIRST, before the file is
    looked at); 2) the file's real path is tool_v4/<store>/<name> with <store> in CACHE_STORES; 3) its name is <coin>_<d>.parquet for exactly this coin and day;
    4) it is one plain file. Then the footer only is read (no rows) and one allowed open-log row is written."""
    coin = str(coin); dd = G8._day(d); ap = os.path.abspath(str(p))
    if (coin, dd) not in ALLOWED_CD:
        _cache_no(ap, coin, f'a coin-day that is not one of the {len(ALLOWED)} allowed days (cache metadata)', NotAllowedDay)
    rp = os.path.realpath(ap); store = os.path.basename(os.path.dirname(rp))
    if store not in CACHE_STORES or os.path.dirname(rp) != os.path.join(os.path.realpath(V4), store):
        _cache_no(ap, coin, 'not a file of the cache stores (' + ', '.join(CACHE_STORES) + ')', NotMetadata)
    m = RX_CACHEF.match(os.path.basename(rp))
    if not m or m.group(1) != coin or m.group(2) != dd: _cache_no(ap, coin, 'the file name is not <coin>_<day>.parquet of the coin-day asked', NotAllowedDay)
    if not os.path.isfile(rp): _cache_no(ap, coin, 'no such cache file (or not one plain file)', NotMetadata)
    with _guard(coin, dd):
        k = _depth(); _tl.d = k + 1                          # judged here, not by the hook
        try: n = pq.read_metadata(rp).num_rows
        finally: _tl.d = k
    _log(rp, coin, dd, True, f'cache metadata (num_rows) read through the guard ({store})', 'guard')
    return n
_install()
