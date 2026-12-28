"""guard_v9g.py V1_3 (DAY_GUARD_V9G_V1_3, guard_compact_log, lab owner ask 09 Dec 2026 23:59Z, rulings testlab/rulings/guard_compact_log_1.md
and _2.md) = V1_2 with only what a log line holds and where it goes changed: one file LOGD/<program>_<YYYYMMDDTHH>.jsonl shared by every
process of a program, the hour from the line's own t; compact JSON lines of four kinds (h header once per process, o the first allowed open
of each (store, coin, day, via) in this process, x every refused open, f footer once per process by flush()); each line one os.write on an
O_WRONLY|O_APPEND|O_CREAT descriptor before the call returns, at most 1,000 bytes with its newline (a longer refusal reason is cut to fit).
Everything else is byte for byte V1_2 (guard_v8.py and ALLOWED_DAYS.parquet copied unchanged). The V1_2 text follows.
guard_v9g.py V1_2 (DAY_GUARD_V9G_V1_2, guard_hourly_log, lab owner ask 09 Dec 2026 17:30Z, ruling testlab/rulings/guard_hourly_log_1.md) = V1_1 with
only how a log row is written changed: _log appends the row at once, as one JSON line (json.dumps, V1_1 keys and order), to
LOGD/<program>_<YYYYMMDDTHH>_<pid>.jsonl, the hour taken from the row's own utc text (no second clock read), with one os.write on an O_APPEND
descriptor before _log returns (a killed pool worker loses no row). No parquet file is written per row; flush() writes nothing and returns the
path of the process's current file, or None. ROWS stays defined and empty. Everything else is byte for byte V1_1 (guard_v8.py copied unchanged).
The V1_1 text follows.
guard_v9g.py = guard_v9f.py (sha16 635ec12197524ce6, stamped E5V9F_20261207T134509Z, frozen) with the names changed (guard_v9f->guard_v9g, gate_v3e->gate_v3f); items added before the first stamp are listed in the text below.
guard_v9g.py = guard_v9e.py (sha16 3f86a4197cf92d4f, stamped E5V9E_20261207T133937Z, frozen) with the names changed (guard_v9e->guard_v9g, gate_v3d->gate_v3f); fixes added before the first stamp are listed in the text below.
guard_v9g.py = guard_v9d.py (sha16 5368ead2aca0c5c3, frozen, never edited again) with only the names changed (guard_v9d->guard_v9g, gate_v3c->gate_v3f, receipts V9D->V9E / V3C->V3D): the coordinator's rule, a stamped program is never edited in place.
guard_v9g.py - lane E5 (7 Dec). TWIN of guard_v9c (339c8e34af8a7fe2, untouched). NOT the program of record (the seat's word).
Why: a lane read numbers/SIZESPEED_V0_11/KINDS_<coin> (kind and reason metadata, no minute rows) directly, outside the guard. Coordinator ruling: the guard's
next version opens metadata files of the numbers store under the guard; the gate refuses any direct open under numbers/. Plus the gate self-test alert (lane E2):
every open-log row now carries the RUN ID of its run, so a read-back selects its own rows, never by time window.
Changes against guard_v9c: see V1_1 (DAY_GUARD_V9G_V1_1/src/guard_v9g.py) for items 1 to 9, unchanged here.
Everything else = guard_v9c."""
import os, sys, re, time, atexit, hashlib, threading, builtins, io, json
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
CURRENT = None                                               # the path of the current .jsonl file (flush returns it)
ONE = os.path.dirname(NUM) + '/'                             # V1_3: the store is the folder relative to ONE_PLACE (ask Job point 2)
MAX_LINE = 1000                                              # V1_3: bytes of one line with its newline (ask Job point 1)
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
class _Proc:
    """V1_3: what this process has logged; a process whose pid differs (a forked child) starts a new one (ruling 2 point 2)"""
    def __init__(self):
        self.pid = os.getpid(); self.prog = ''; self.head = False; self.foot = False; self.n = 0
        self.seen: set[tuple[str, str, str, str]] = set(); self.files: set[str] = set(); self.cd: set[tuple[str, str]] = set()
_PROC = _Proc()
def _mine():
    global _PROC
    if _PROC.pid != os.getpid(): _PROC = _Proc()
    return _PROC
def _now(): return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
def _store(p):
    """V1_3: the opened file's folder relative to ONE_PLACE without its coin=/day= parts; under numbers/ its first two parts; outside
    ONE_PLACE its folder as stored (ask Job point 2, ruling 2 point 3)"""
    folder = os.path.dirname(p)
    if not (folder + '/').startswith(ONE): return folder
    parts = [x for x in folder[len(ONE):].split('/') if x and not x.startswith(('coin=', 'day='))]
    if parts[:1] == ['numbers']: parts = parts[:2]
    return '/'.join(parts)
def _line(o):
    """V1_3: compact JSON, keys in the ask's order; a refusal's why is cut until the line with its newline fits MAX_LINE bytes"""
    b = json.dumps(o, separators=(',', ':')).encode('utf-8')
    while len(b) + 1 > MAX_LINE and o.get('why'):
        o['why'] = o['why'][:max(0, len(o['why']) - (len(b) + 1 - MAX_LINE))]
        b = json.dumps(o, separators=(',', ':')).encode('utf-8')
    return b + b'\n'
def _head(P=None, t=None):
    """V1_3: the header line, once per process, before its first other line"""
    P = P or _mine()
    if P.head: return
    P.head = True; nm, s = _prog(); P.prog = nm; t = t or _now()
    _append(_line(dict(k='h', t=t, p=P.pid, r=os.environ.get('GUARD_V9_RUNID', RUN_ID), g='guard_v9g', prog=nm, sha=s)), t, P)
def _log(p, coin, day, ok, reason, via):
    allowed = bool(ok); shown = p if allowed else RX_TAB.sub(lambda m: f'/ONE_PLACE/TABLE/coin={m.group(1)}/day=<not allowed>', p)
    if not allowed: shown, reason = RX_DATE.sub('<date>', shown), RX_DATE.sub('<date>', reason)   # seat ruling: no date in a refused row
    t = _now(); P = _mine(); _head(P, t)                     # V1_3: one clock read per line; the file hour comes from this t
    c, d = coin or '', (day if allowed else ('not allowed' if day else ''))
    P.n += 1; P.files.add(shown); P.cd.add((c, d)); s = _store(shown)
    if not allowed:
        _append(_line(dict(k='x', t=t, p=P.pid, s=s, c=c, d=d, v=via, why=reason)), t, P); return
    key = (s, c, d, via)
    if key in P.seen: return
    P.seen.add(key)
    _append(_line(dict(k='o', t=t, p=P.pid, s=s, c=c, d=d, v=via)), t, P)
def _hour(utc):
    """YYYYMMDDTHH from the line's own utc text (its first 13 characters, '-' removed); the clock is never read a second time"""
    return utc[:13].replace('-', '')
def _logpath(prog, t):
    """V1_3: LOGD/<program>_<YYYYMMDDTHH>.jsonl, one file for every process of the program (program = base name without extension)"""
    return f"{LOGD}/{os.path.splitext(prog)[0]}_{_hour(t)}.jsonl"
def _append(line, t, P):
    """one os.write of the whole line on an O_WRONLY|O_APPEND|O_CREAT descriptor, closed before return (nothing left in a buffer)"""
    global CURRENT
    out = _logpath(P.prog, t)
    d = getattr(_tl, 'd', 0); _tl.d = d + 1                     # the log write itself is not a protected read
    try:
        os.makedirs(LOGD, exist_ok=True)
        fd = os.open(out, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try: os.write(fd, line)
        finally: os.close(fd)
    finally: _tl.d = d
    CURRENT = out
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
    _head()                                                            # V1_3: the header line; a run that opens nothing is still a hooked run
def flush():
    """V1_3: writes the footer once per process (the header first if none was written), stays callable from atexit and multiprocessing
    Finalize, and returns the path of the current .jsonl file"""
    P = _mine()
    if not P.foot:
        t = _now(); _head(P, t); P.foot = True
        _append(_line(dict(k='f', t=t, p=P.pid, n=P.n, files=len(P.files), cd=len(P.cd))), t, P)
    return CURRENT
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
