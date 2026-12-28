#!/usr/bin/env python3
"""prod_reader_deribit_dvol_v1.py (EDGE1, edition 1, 18 Oct 2026; MX5; DRAFT for EDGE2's review; a new reader: ARCH's and LAYERS' yes
before layer 0). PAPER F258. The Deribit DVOL index (VOLX V4; PRODUCER_VOLX inputs: 'prod_reader_deribit_dvol_v1, exists false').
THE FILE (METRIC_AUDIT J16028, J16029, peek_dvol_v1): <store>/deribit_dvol_<CUR>_<YYYY-MM-DD>.csv.gz, read by its EXACT path (the Tardis
folder is never listed); header 'exchange,symbol,timestamp,local_timestamp,open,high,low,close'; one row per hour, 24 a day; timestamp =
the candle's START in microseconds (steps of 3,600,000,000); local_timestamp = the moment Tardis wrote the file (one value for the whole
file, years after: never an arrival, never a known_at: the cards' known_at is the candle's end); exchange 'deribit', symbol the currency.
Days before the first file are missing (10 and 20 Sep 2025 NO_FILE, J16029).
THE PACK of (currency, day), keys PB3 named (hb/PB3.txt 20:04:33Z Q3, ruled 20:2xZ): ts (int64 us, the candle start), close (float64), bad
(bool), and beside them open, high, low (float64), loc (int64, local_timestamp), badk (int8), dup (bool: a start seen before in the file),
line (int32, the file's line); meta: status (OK, EMPTY, NO_FILE, BROKEN), manifest [[file, bytes, sha16]], rows, module_sha16,
arrays_sha16. A ROW IS BAD (kept and marked) when it is not 8 fields (badk 1); its start is not a whole number above 0, not on the hour,
or not inside D (2); exchange is not 'deribit' or symbol not the currency (4); a value is not a finite number above 0, or low > high, or
open or close outside [low, high] (8). NO_FILE: no file, or only a .part; BROKEN: gzip or text that cannot be read whole; EMPTY: the
header only, or nothing. A pack file carries the source's sha16 and this module's sha16 and is never written over.
  DvolReader(coin, store=STORE, expected=None, symbol=None, packs=None).pack(D) -> dict; build_pack(cur, D, store, packs); load_pack(path)"""
import datetime, gzip, hashlib, json, os
import numpy as np

STORE = os.environ.get('VOLAT_DERIBIT', '/Volumes/Expansion/volat_archive/pulled_20260910_eramap/tardis/deribit')
US = 1_000_000; HOUR = 3600 * US; DAY = 86400 * US
THIS = os.path.abspath(__file__); PACKDIR = 'deribit_dvol_v1'
HEADER = 'exchange,symbol,timestamp,local_timestamp,open,high,low,close'
BAD_SHAPE, BAD_STAMP, BAD_IDENT, BAD_VALUE = 1, 2, 4, 8
KEYS = ('ts', 'close', 'bad', 'open', 'high', 'low', 'loc', 'badk', 'dup', 'line')


class ChecksumError(Exception):
    pass


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(p):
    with open(p, 'rb') as f:
        return sha16_bytes(f.read())


MODULE_SHA16 = sha16_file(THIS)


def d0_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def path_of(store, cur, D):
    return os.path.join(store, 'deribit_dvol_%s_%s-%s-%s.csv.gz' % (cur, D[:4], D[4:6], D[6:]))


def _arrays_sha16(d):
    h = hashlib.sha256()
    for k in KEYS:
        a = np.ascontiguousarray(d[k]); h.update(k.encode()); h.update(str(a.dtype).encode()); h.update(a.tobytes())
    return h.hexdigest()[:16]


def _empty():
    return dict(ts=np.zeros(0, np.int64), close=np.zeros(0), bad=np.zeros(0, bool), open=np.zeros(0), high=np.zeros(0), low=np.zeros(0),
                loc=np.zeros(0, np.int64), badk=np.zeros(0, np.int8), dup=np.zeros(0, bool), line=np.zeros(0, np.int32))


def _num(s):
    try:
        v = float(s)
    except ValueError:
        return None
    return v if np.isfinite(v) else None


def _int(s):
    return int(s) if s.isdigit() else None


def _parse(text, cur, D):
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines = lines[:-1]
    if not lines:
        return _empty(), 0
    if lines[0].strip() != HEADER:
        raise ValueError('header %r' % lines[0][:120])
    d0 = d0_us(D)
    n = len(lines) - 1
    out = dict(ts=np.full(n, -1, np.int64), close=np.full(n, np.nan), open=np.full(n, np.nan), high=np.full(n, np.nan), low=np.full(n, np.nan),
               loc=np.full(n, -1, np.int64), badk=np.zeros(n, np.int8), dup=np.zeros(n, bool), line=np.arange(2, n + 2, dtype=np.int32))
    seen = set()
    for i, l in enumerate(lines[1:]):
        f = l.split(',')
        if len(f) != 8:
            out['badk'][i] |= BAD_SHAPE; continue
        t, loc = _int(f[2]), _int(f[3])
        if t is None or t <= 0 or t % HOUR or not (d0 <= t < d0 + DAY) or loc is None or loc <= 0:
            out['badk'][i] |= BAD_STAMP
        if t is not None:
            out['ts'][i] = t
            if t in seen:
                out['dup'][i] = True
            seen.add(t)
        if loc is not None:
            out['loc'][i] = loc
        if f[0] != 'deribit' or f[1] != cur:
            out['badk'][i] |= BAD_IDENT
        o, h, lo, c = (_num(x) for x in f[4:8])
        if None in (o, h, lo, c) or min(o, h, lo, c) <= 0 or lo > h or not (lo <= o <= h) or not (lo <= c <= h):
            out['badk'][i] |= BAD_VALUE
        out['open'][i], out['high'][i], out['low'][i], out['close'][i] = (np.nan if x is None else x for x in (o, h, lo, c))
    out['bad'] = out['badk'] != 0
    return out, n


def build_pack(cur, D, store=STORE, packs=None):
    """(the pack's path or None, its meta); NO_FILE and BROKEN write nothing; a pack already there for this source and module is reused"""
    p = path_of(store, cur, D)
    meta = dict(cur=cur, day=D, file=os.path.basename(p), module=os.path.basename(THIS), module_sha16=MODULE_SHA16, manifest=[],
                status='NO_FILE', part=os.path.exists(p + '.part'), rows=0)
    if not os.path.isfile(p):
        return None, meta
    raw = open(p, 'rb').read()
    src = sha16_bytes(raw); meta['manifest'] = [[os.path.basename(p), len(raw), src]]
    packs = packs or os.path.join(os.path.dirname(store), 'packs', PACKDIR)
    out = os.path.join(packs, cur, '%s_%s_%s.npz' % (D, src, MODULE_SHA16))
    if os.path.exists(out):
        return out, meta
    try:
        text = gzip.decompress(raw).decode('utf-8') if raw else ''
        arr, n = _parse(text, cur, D)
    except (OSError, EOFError, UnicodeDecodeError, ValueError) as e:
        meta.update(status='BROKEN', reason='%s: %s' % (type(e).__name__, str(e)[:200]))
        return None, meta
    meta.update(status='EMPTY' if n == 0 else 'OK', rows=n, bad=int(arr['bad'].sum()), dup=int(arr['dup'].sum()))
    meta['arrays_sha16'] = _arrays_sha16(arr)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + '.tmp_%d.npz' % os.getpid()
    np.savez(tmp, meta=np.array(json.dumps(meta, sort_keys=True)), **arr)
    os.link(tmp, out); os.unlink(tmp)
    return out, meta


def load_pack(path):
    try:
        with np.load(path, allow_pickle=False) as z:
            meta = json.loads(str(z['meta'])); d = {k: z[k] for k in z.files if k != 'meta'}
    except Exception as e:
        raise ChecksumError('the pack %s cannot be read: %s' % (path, type(e).__name__))
    if _arrays_sha16(d) != meta.get('arrays_sha16'):
        raise ChecksumError('the pack %s differs from its manifest' % path)
    return d, meta


class DvolReader:
    def __init__(self, coin, store=STORE, expected=None, symbol=None, packs=None):
        self.coin, self.store, self.expected, self.packs = coin, store, expected or {}, packs
        self.sources = {}; self._pk = {}

    def pack(self, D):
        if D in self._pk:
            return self._pk[D]
        out, meta = build_pack(self.coin, D, self.store, self.packs)
        if out is None:
            d = _empty(); d['meta'] = meta
        else:
            d, m = load_pack(out); d['meta'] = m
        for n, b, h in d['meta']['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))
            self.sources[os.path.join(self.store, n)] = h
        self._pk[D] = d
        return d

    def status(self, D):
        return self.pack(D)['meta']['status']
