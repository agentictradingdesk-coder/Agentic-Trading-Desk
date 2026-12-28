#!/usr/bin/env python3
"""prod_reader_hl_derivative_ticker_v3.py (LIVE4, 9 Oct 2026, the owner's choice (a) of 05:3xZ and the JUDGE's rule of 05:36:49Z).
EDITION 3 = prod_reader_hl_derivative_ticker_v1.py 34d0d2cc7ddbcab5 with ONE change (M:exact_units_v3): a value that its column's exact
scale cannot hold (past 2^62 units at the column's scale = the field's largest decimals in the file, as in v1) is a broken value: its
row is BAD (badk 8), kept and marked, as a value that is not a number already is; v1 raised ValueError there (9 Oct 05:23:05Z: STRK's
open interest 462416075.1999999881 at 10^-10 stopped the live driver; 462459754.0 at the same scale would have too). A file where every
value fits gives the same arrays, scales and counts as v1 (the pack name and module sha16 differ). Everything else is v1's word for
word. (Edition 2, work of the same morning, only covered a value past the limit at its own decimals; withdrawn unused.)
EDITION 1 FOLLOWS.
prod_reader_hl_derivative_ticker_v1.py (JUDGE lane R3, 4 Oct 2026, the Hyperliquid derivative ticker stream; owner ruling 3 Oct:
one reader per stream). PAPER F258. Made from prod_reader_derivative_ticker_v2.py (eff8ca4dd522a81c) with the Hyperliquid store, names and levels:
every rule of a row, a pack and a lookup is that reader's, word for word.
THE HYPERLIQUID DERIVATIVE TICKER READER: every row of a coin's Hyperliquid perpetual derivative_ticker file for a day (funding, open
interest, oracle price in index_price, mark), read ONCE from the raw Tardis file (the store's parent tardis/hyperliquid) into a pack
(packs/hl_derivative_ticker_v1) that every producer then loads in milliseconds.
What a row is (SOURCE_SPEC_hl_derivative_ticker_V1.md): the whole state of the perpetual as Tardis held it when one of the four values
of Hyperliquid's activeAssetCtx changed (Q-D1, Q-M2, Q-M4); timestamp = local_timestamp = Tardis's arrival (the message has no time,
Q-M4; F2); funding_timestamp, predicted_funding_rate and last_price are never set (F3); the symbol inside is the coin in capitals.
NAMES: the caller gives the roster's coin and Binance symbol; a Binance 1000x contract is k<coin> here (1000PEPEUSDT is kPEPE, F11).
EXACT VALUES: each value field is an integer x 10^scale, scale = the field's largest number of decimals in the file, plain decimals and
exponent forms (4e-8, F11) both read from their strings (no float); funding_timestamp in microseconds. A value that cannot be held exactly
raises ValueError (M:exact_units).
A ROW IS BAD (kept and marked, never dropped) when it is not 11 fields (badk 1), a stamp is missing or not a whole number above 0 (2),
exchange or symbol is not the file's (4), a present value is not a finite number, a price is not above 0, an open interest is below 0 or a
funding time is not a whole number above 0 (8), or it holds no value at all (16); badk is the sum of its kinds.
THE PACK of (symbol, day): t, arr (us); for each value field f of VF: f (int64, the value x 10^scale_f, 0 when not there) and has_f (present
and valid on a good row); bad, badk, dup (the whole line seen before in the file), same (no value changed from the row before), fresh (a
value known on the row before is empty on this row: a restart), line (the file's line); and the meta: the manifest (file, bytes, sha16),
this module's sha16, status, scales, counts and arrays_sha16 (the digest of the arrays). The pack's file name carries the source's sha16 and
this module's sha16: a changed source or module makes a new pack and never writes over one. A pack that cannot be read, or whose arrays
differ from its manifest's digest, raises ChecksumError; so does a source whose sha16 differs from the caller's expected list.
A missing file, or only a .part file (an unfinished download, never read), is NO_FILE; a file that cannot be read whole (gzip, text or
header) is BROKEN; neither writes a pack. A file with only its header, or no line at all, is an EMPTY pack (a file, no rows).
THE APPLIED CHOICES (OPEN in the spec, for the JUDGE): O1 silences: one coin longer than SILENCE_S, every coin at once longer than
COMMON_SILENCE_S (F6, F7); O2 a row with no value changed is kept and marked same; O3 the value at tau is the field on the last row
received by tau that carries it, back into the day before's file at the start of a day. It never decides a value: the producers do."""
import datetime, gzip, hashlib, io, json, os, re, zipfile
from decimal import Decimal, InvalidOperation
import numpy as np
import paths_v1 as PT

STORE = os.path.join(os.path.dirname(PT.STORE), 'hyperliquid'); US = 1_000_000; MIN = 60 * US; DAY = 86400 * US
THIS = os.path.abspath(__file__); EXCHANGE = 'hyperliquid'; PACKDIR = 'hl_derivative_ticker_v3'
COLS = ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'funding_timestamp', 'funding_rate', 'predicted_funding_rate',
        'open_interest', 'last_price', 'index_price', 'mark_price']
VF = ['fts', 'fr', 'pfr', 'oi', 'last', 'index', 'mark']                      # the value fields: the file's columns 5 to 11
RULE = dict(fts='int', fr='any', pfr='any', oi='ge0', last='gt0', index='gt0', mark='gt0')
SILENCE_S = 261.3        # F6: the longest silence of one coin on the 6 days, none with an outage (BONK, 18 Aug 21:47:10 to 21:51:31)
COMMON_SILENCE_S = 4.0   # F7: the longest silence of every coin at once on the 6 days (27 Jul 03:18:17 to 03:18:21)
BAD_SHAPE, BAD_STAMP, BAD_IDENT, BAD_VALUE, BAD_EMPTY = 1, 2, 4, 8, 16
PLAIN = re.compile(r'-?[0-9]+(\.[0-9]+)?'); WHOLE = re.compile(r'[0-9]+'); LIMIT = 2 ** 62


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = sha16_file(THIS)


class ChecksumError(Exception):
    pass


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def day_before(D):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(days=1)).strftime('%Y%m%d')


def d0_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def path_of(store, symbol, D):
    return '%s/derivative_ticker_%s_%s.csv.gz' % (store, symbol, ymd(D))


def hl_name(binance_symbol):
    """the Hyperliquid file name of a roster symbol: the coin, a Binance 1000x contract k<coin> (1000PEPEUSDT is kPEPE)"""
    b = binance_symbol[:-4]
    return 'k' + b[4:] if b.startswith('1000') else b


def _value(s, rule):
    """one present value string -> (mantissa, decimals) exactly, or None when it breaks its rule"""
    if rule == 'int':
        return (int(s), 0) if WHOLE.fullmatch(s) and int(s) > 0 else None
    if PLAIN.fullmatch(s):
        neg = s[0] == '-'; ip, _, fp = (s[1:] if neg else s).partition('.')
        m, e = int(ip + fp) * (-1 if neg else 1), len(fp)
    else:
        try:
            d = Decimal(s)                                                            # M:exponent_form (4e-8)
        except (InvalidOperation, ValueError):
            return None
        if not d.is_finite():
            return None
        sg, dg, ex = d.as_tuple(); m = int(''.join(map(str, dg)) or '0') * (-1 if sg else 1)
        m, e = (m * 10 ** ex, 0) if ex >= 0 else (m, -ex)
    if (rule == 'gt0' and m <= 0) or (rule == 'ge0' and m < 0):
        return None
    return m, e


def _column(strs, rule):
    """the strings of one value column -> (int64 values at the column's scale, valid, present, scale)"""
    n = len(strs); pres = np.array([s != '' for s in strs], dtype=bool); ok = np.zeros(n, bool); got = {}; sc = 0
    for i in np.where(pres)[0]:
        v = _value(strs[i], rule)
        if v is not None:
            ok[i] = True; got[i] = v; sc = max(sc, v[1])
    out = np.zeros(n, np.int64)
    for i, (m, e) in got.items():
        x = m * 10 ** (sc - e)
        if abs(x) >= LIMIT:
            ok[i] = False                                                              # M:exact_units_v3: a broken value, its row BAD
            continue
        out[i] = x
    return out, ok, pres, sc


def _c(a):
    """the array as it is (a 0-d array stays 0-d), C-ordered"""
    a = np.asarray(a)
    return a if a.flags.c_contiguous else a.copy(order='C')


def _arrays_sha16(d):
    h = hashlib.sha256()
    for k in sorted(d):
        a = _c(d[k]); h.update(('%s|%s|%s|' % (k, a.dtype.str, a.shape)).encode()); h.update(a.tobytes())
    return h.hexdigest()[:16]


def _write_npz(path, arrays):
    """a pack whose bytes depend only on its arrays (fixed zip times, sorted names); the file is new, never written over"""
    tmp = '%s.tmp%d' % (path, os.getpid())
    with open(tmp, 'xb') as fh:
        with zipfile.ZipFile(fh, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
            for k in sorted(arrays):
                zi = zipfile.ZipInfo(k + '.npy', date_time=(1980, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
                b = io.BytesIO(); np.lib.format.write_array(b, _c(arrays[k]), allow_pickle=False); zf.writestr(zi, b.getvalue())
    os.replace(tmp, path)


def _parse(raw, symbol):
    """the file's bytes -> (arrays, scales, counts) or raises _Broken"""
    try:
        lines = gzip.decompress(raw).decode('utf-8').split('\n')
    except Exception as e:
        raise _Broken('%s: %s' % (type(e).__name__, e))
    if lines and lines[-1] == '':
        lines.pop()
    if lines and lines[0] != ','.join(COLS):
        raise _Broken('header: %r' % lines[0][:200])
    body = lines[1:]; n = len(body)
    seen = set(); dup = np.zeros(n, bool)
    for i, l in enumerate(body):
        if l in seen:
            dup[i] = True                                                             # M:dup
        else:
            seen.add(l)
    sp = [l.split(',') for l in body]; shape = np.array([len(r) == 11 for r in sp], dtype=bool)
    sp = [r if len(r) == 11 else (r + [''] * 11)[:11] for r in sp]
    C = list(zip(*sp)) if n else [()] * 11
    ts = [s if WHOLE.fullmatch(s) else '' for s in C[2]]; ls = [s if WHOLE.fullmatch(s) else '' for s in C[3]]
    t = np.array([int(s) if s else -1 for s in ts], dtype=np.int64); a = np.array([int(s) if s else -1 for s in ls], dtype=np.int64)
    bstamp = (t <= 0) | (a <= 0)
    bident = np.array([x != EXCHANGE or y != symbol.upper() for x, y in zip(C[0], C[1])], dtype=bool)
    cols = {}; anyv = np.zeros(n, bool); badv = np.zeros(n, bool); scales = {}
    for k, f in enumerate(VF):
        v, ok, pr, sc = _column(list(C[4 + k]), RULE[f]); cols[f] = v; cols['ok_' + f] = ok; scales[f] = sc
        anyv |= pr; badv |= pr & ~ok; cols['pr_' + f] = pr
    badk = (np.where(~shape, BAD_SHAPE, 0) + np.where(bstamp, BAD_STAMP, 0) + np.where(bident, BAD_IDENT, 0)
            + np.where(badv, BAD_VALUE, 0) + np.where(~anyv, BAD_EMPTY, 0)).astype(np.int8)
    bad = badk > 0                                                                    # M:bad_row
    vals = [','.join(r[4:]) for r in sp]
    same = np.array([i > 0 and vals[i] == vals[i - 1] for i in range(n)], dtype=bool)               # M:same
    P = np.array([cols['pr_' + f] for f in VF]).reshape(len(VF), n)
    fresh = np.r_[False, np.any(P[:, :-1] & ~P[:, 1:], axis=0)] if n else np.zeros(0, bool)      # M:fresh
    out = dict(t=t, arr=a, bad=bad, badk=badk, dup=dup, same=same, fresh=fresh, line=np.arange(2, n + 2, dtype=np.int32))
    for f in VF:
        h = cols['ok_' + f] & ~bad; out[f] = np.where(h, cols[f], 0).astype(np.int64); out['has_' + f] = h
    counts = dict(rows=n, bad=int(bad.sum()), dup=int(dup.sum()), same=int(same.sum()), fresh=int(fresh.sum()),
                  **{'bad_k%d' % b: int(((badk & b) > 0).sum()) for b in (1, 2, 4, 8, 16)})
    return out, scales, counts


class _Broken(Exception):
    pass


def _meta0(symbol, D, p):
    return dict(symbol=symbol, day=D, file=os.path.basename(p), module=os.path.basename(THIS), module_sha16=MODULE_SHA16, manifest=[],
                status='NO_FILE', part=os.path.exists(p + '.part'), rows=0, scales={f: 0 for f in VF})


def build_pack(symbol, D, store=STORE, packs=None):
    """(the pack's path or None, its meta): NO_FILE and BROKEN write nothing; a pack already there for this source and module is reused"""
    packs = packs or os.path.join(PT.PACKS, PACKDIR); p = path_of(store, symbol, D); meta = _meta0(symbol, D, p)
    if not os.path.exists(p):
        return None, meta                                                             # M:no_file (a .part alone is never opened)
    with open(p, 'rb') as fh:
        raw = fh.read()
    src = sha16_bytes(raw); meta['manifest'] = [[os.path.basename(p), len(raw), src]]
    out = os.path.join(packs, symbol, '%s_%s_%s.npz' % (D, src, MODULE_SHA16))
    if os.path.exists(out):
        return out, meta
    try:
        arr, scales, counts = _parse(raw, symbol)
    except _Broken as e:
        meta.update(status='BROKEN', reason=str(e)[:300])                              # M:broken_file
        return None, meta
    meta.update(status='EMPTY' if counts['rows'] == 0 else 'OK', scales=scales, **counts)        # M:empty_file
    meta['arrays_sha16'] = _arrays_sha16(arr); arr['meta'] = np.array(json.dumps(meta, sort_keys=True))
    os.makedirs(os.path.dirname(out), exist_ok=True); _write_npz(out, arr)
    return out, meta


def load_pack(path):
    """the arrays and meta of a pack; ChecksumError when it cannot be read or its arrays differ from its manifest's digest"""
    try:
        with np.load(path, allow_pickle=False) as z:
            meta = json.loads(str(z['meta'])); d = {k: z[k] for k in z.files if k != 'meta'}
    except Exception as e:
        raise ChecksumError('the pack %s cannot be read: %s' % (path, type(e).__name__))                # M:checksum
    if _arrays_sha16(d) != meta.get('arrays_sha16'):
        raise ChecksumError('the pack %s differs from its manifest' % path)                            # M:checksum
    return d, meta


def _empty(meta):
    d = dict(t=np.zeros(0, np.int64), arr=np.zeros(0, np.int64), bad=np.zeros(0, bool), badk=np.zeros(0, np.int8),
             dup=np.zeros(0, bool), same=np.zeros(0, bool), fresh=np.zeros(0, bool), line=np.zeros(0, np.int32))
    for f in VF:
        d[f] = np.zeros(0, np.int64); d['has_' + f] = np.zeros(0, bool)
    d['meta'] = meta
    return d


def _silences(t, d0, longer_than_s):
    o = np.sort(t[(t >= d0) & (t < d0 + DAY)]); e = np.concatenate([[d0], o, [d0 + DAY]]); g = np.diff(e)
    k = np.where(g > longer_than_s * US)[0]
    return [(int(e[i]), int(e[i + 1])) for i in k]


def common_silences(readers, D, longer_than_s=COMMON_SILENCE_S):
    """the windows longer than the level in which no coin of the readers had a good row (an outage): [(from_us, to_us)]"""
    d0 = d0_us(D); ts = [r.pack(D)['t'][~r.pack(D)['bad']] for r in readers]
    return _silences(np.concatenate(ts) if ts else np.zeros(0, np.int64), d0, longer_than_s)


class HlDerivativeTickerReader:
    def __init__(self, coin, store=STORE, expected=None, symbol=None, packs=None):
        """coin as the roster names it; symbol = the roster's Binance symbol (coin + USDT when not given); the file is hl_name(symbol)"""
        self.coin, self.store, self.expected = coin, store, expected or {}
        self.packs = packs or os.path.join(PT.PACKS, PACKDIR)
        self.symbol = symbol or coin + 'USDT'
        if not self.symbol.endswith('USDT'):
            raise ValueError('a USDT symbol of the roster is expected: %s' % self.symbol)
        self.name = hl_name(self.symbol); self.sources = {}; self._pk = {}

    def pack(self, D):
        """the day's rows {t, arr, f and has_f of each value field, bad, badk, dup, same, fresh, line, meta}; its file becomes a source,
        checked against the expected list"""
        if D in self._pk:
            return self._pk[D]
        out, meta = build_pack(self.name, D, self.store, self.packs)
        if out is None:
            d = _empty(meta)
        else:
            d, m = load_pack(out); d['meta'] = m
        for n, b, h in d['meta']['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))               # M:checksum
            self.sources[os.path.join(self.store, n)] = h
        self._pk[D] = d
        return d

    def status(self, D):
        """OK, EMPTY (a file with no rows), NO_FILE (no file, or only a .part) or BROKEN"""
        return self.pack(D)['meta']['status']

    def has(self, D):
        return self.status(D) in ('OK', 'EMPTY')

    def scale(self, D, f):
        """10^scale: the units of 1 in field f of the day's pack"""
        return 10 ** self.pack(D)['meta']['scales'][f]

    def silences(self, D, longer_than_s=SILENCE_S):
        """O1: the coin's silences longer than the level, in arrival time (the one clock here), the day's edges included: [(from_us, to_us)]; a day with no
        good row is one silence"""
        d = self.pack(D)
        return _silences(d['t'][~d['bad']], d0_us(D), longer_than_s)

    def at(self, D, f, taus, carry=True):
        """O1 to O3: for each moment tau (us), field f on the last good row RECEIVED by tau (arr <= tau) that carries it; when the day's
        file has none yet and carry is true, the last such row of the day before's file. Returns {found, value (int64, x 10^scale),
        scale, arr and t of that row, day (the day of its file)}"""
        taus = np.asarray(taus, dtype=np.int64); n = len(taus); found = np.zeros(n, bool); parts = []
        for DD in ([D, day_before(D)] if carry else [D]):
            need = np.where(~found)[0]
            if len(need) == 0:
                break
            d = self.pack(DD); ix = np.where(d['has_' + f])[0]
            if len(ix) == 0:
                continue
            a = d['arr'][ix]; o = np.argsort(a, kind='stable'); ix, a = ix[o], a[o]
            j = np.searchsorted(a, taus[need], 'right') - 1; w = j >= 0
            sel, rows = need[w], ix[j[w]]; found[sel] = True
            parts.append((DD, sel, d, rows, d['meta']['scales'][f]))
        S = max([p[4] for p in parts], default=0)
        res = dict(found=found, value=np.zeros(n, np.int64), scale=S, arr=np.full(n, -1, np.int64), t=np.full(n, -1, np.int64),
                   day=np.full(n, '', dtype='<U8'))
        for DD, sel, d, rows, sc in parts:
            v = d[f][rows]
            if sc < S:
                if len(v) and int(np.abs(v).max()) >= LIMIT // 10 ** (S - sc):
                    raise ValueError('a value that cannot be held exactly at 10^-%d' % S)            # M:exact_units
                v = v * 10 ** (S - sc)
            res['value'][sel] = v; res['arr'][sel] = d['arr'][rows]; res['t'][sel] = d['t'][rows]; res['day'][sel] = DD
        return res


if __name__ == '__main__':
    import sys, time
    t0 = time.time(); r = HlDerivativeTickerReader(sys.argv[1], symbol=(sys.argv[3] if len(sys.argv) > 3 else None),
                                                   packs=os.environ.get('VOLAT_HL_DT_PACKS')); d = r.pack(sys.argv[2]); m = d['meta']
    print(r.name, sys.argv[2], m['status'], 'rows', m['rows'], 'bad', m.get('bad', 0), 'dup', m.get('dup', 0), 'same', m.get('same', 0),
          'fresh', m.get('fresh', 0), 'scales', m['scales'], 'silences over %.1f s: %d' % (SILENCE_S, len(r.silences(sys.argv[2]))),
          '%.1f s' % (time.time() - t0))
