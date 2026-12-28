#!/usr/bin/env python3
"""prod_reader_agg_trades_v3.py (EDGE1, 20 Oct 2026; EDITION 3 for EDGE2's and BED's review; kanban P2, ARCH 14.14 note (c); the owner
09:32 Berlin: "add those files for FLOWX"). EDITION 3 = edition 2 (prod_reader_agg_trades_v2.py, V2_SHA16 below) + ONE CHANGE, the
ROOTS: the store may be several folders, in order (a list or tuple, or a string split on os.pathsep: VOLAT_AGGTRADES='<root 1>:<root 2>',
e.g. the Expansion's aggtrades_um, then SEAGATE8's aggtrades_um_dl_20261020 where the downloads land, the owner 08:56 Berlin). A file
name is looked for in each root in order: the DAILY zip in any root first, else the MONTHLY zip (edition 2's daily-first rule over all
roots); the first root holding the name is read; the same name in two roots with other bytes is BROKEN, named (never a silent choice);
a root that is not a folder raises RootMissing, named (a drive not mounted is never NO_FILE). meta gains root (the root read). Packs
default to <the first root's parent>/packs/agg_trades_v3 (one root: edition 2's place, the new folder name). Every array, pp, qp,
status and manifest row is edition 2's for the same zip (tests/test_prod_reader_agg_trades_v3.py T5). EDITION 2's TEXT:
prod_reader_agg_trades_v2.py (EDGE1, 19 Oct 2026; EDITION 2 for EDGE2's and BED's review). EDITION 2 = edition 1
(prod_reader_agg_trades_v1.py, V1_SHA16 below) + ONE CHANGE, in _units: a price or quantity written in E notation ('1.1145694E7',
'1.5e7', '2.5E+7', '1.23E-5', '1E7') is read EXACTLY, no longer bad. Binance's archive writes a quantity of 10^7 or more so;
edition 1 marked those rows bad 1 and FLOWX's agg_tape passed over them: the biggest aggTrades of the low-priced coins (the ed4
fork's J23886; EDGE2 20:17:43Z saw PUMP 19715834 '1.1145694E7'; probes J23888, J23895: PUMP 20250915 835 rows, all quantities in
E notation, SHIB 21; counted, they give LAB3's 634 at 00:02:05 and EDGE2's J20260379 F10 at every point: PUMP 5,450 points, 10,018
in all; SHIB 212). THE RULE, prices and quantities alike: after edition 1's trim, mantissa digits M, its written decimals f, the
exponent e (_SCI, no sign): the value M x 10^(e - f); its written decimals max(0, f - e) count in the column's k as a plain row's
decimals do ('1.12345678E7' = 11234567.8 has one; '1.5E-5' has six); its units M x 10^(k - f + e), an integer since k >= f - e;
string and integer arithmetic only, never a float. So a day with an E row may get a larger pp or qp than edition 1 gave it, every
array of that column rescaled with it, and p x q stays exact at 10^(pp + qp). A ROW stays bad (BAD_VALUE), its day kept (EDGE2's N1,
20:5xZ: one odd row never empties a coin-day): |e| > MAXEXP; written decimals above MAXDEC; written decimals the plain rows could not
take (their longest integer part + those decimals above 18 digits: no int64); 2^63 units or more; 0 ('0E0'). Still bad as in edition 1:
a sign, 'E7', '1.2E', '1.2E7.5', '1.2EE7', '1.2.3', 'nan', 'inf'. A PLAIN row with more than MAXDEC decimals still breaks the
day (edition 1's rule, unchanged). Every other row, and every array of a day with no E row, is edition 1's
(tests/test_prod_reader_agg_trades_v2.py). Packs go to agg_trades_v2 (the module sha16 is in every pack name, as before).
EDITION 1's TEXT:
prod_reader_agg_trades_v1.py (EDGE1, edition 1, 18 Oct 2026; MX5; DRAFT for EDGE2's review; a new reader: ARCH's and LAYERS' yes before
layer 0). PAPER F258. Binance USD-M aggTrades from the data.binance.vision archive (FLOWX, LIQX; PRODUCER_FLOWX inputs:
'prod_reader_agg_trades_v1, exists false').
THE FILES (J16045 to J16049): /Volumes/Expansion/volat_archive/aggtrades_um/<SYM>-aggTrades-<YYYY-MM>.zip (MONTHLY: every month of B) or
<SYM>-aggTrades-<YYYY-MM-DD>.zip (daily: from July 2026 only); one CSV member, header
'agg_trade_id,price,quantity,first_trade_id,last_trade_id,transact_time,is_buyer_maker'; transact_time in MILLISECONDS (exchange time;
there is no arrival stamp in this archive: the cards say what known_at is); price and quantity written decimals ('0.0096434', '449707.0').
THE PACK of (symbol, day), keys PB4 named (hb/PB4.txt 20:12:58Z (3), ruled 20:2xZ): agg_id (int64), T (int64 microseconds = ms x 1000),
px, qty (int64 at 10^pp and 10^qp: the day's largest written decimals of each column, exact, never through a float), first_id, last_id
(int64), maker (bool, is_buyer_maker); beside them bad (bool) and badk (int8): 1 a price or quantity not a plain positive decimal, 2
first_id > last_id, 4 agg_id not above the row before (a repeat or a step back), 8 T below the row before; line (int64, the member's line).
A row of the day before that comes late (one day of lag) joins that day's pack in file order; a row two or more days back is BROKEN.
meta: status (OK, EMPTY, NO_FILE, BROKEN), pp, qp, rows, bad, source ('monthly' or 'daily'), manifest [[file, bytes, sha16]] (the zip),
module_sha16, arrays_sha16. A MONTHLY zip is split ONCE into every day's pack in one streamed pass (split_month; the day job runs it once
per coin-month before the days, and a day asked for alone triggers it); packs carry the zip's sha16 and this module's, are written by
temp then os.link, never over a pack: two processes splitting one month write the same bytes and the second simply finds them there.
  AggTradesReader(coin, store=STORE, expected=None, symbol=None, packs=None).pack(D); build_pack(symbol, D, store, packs); load_pack(p);
  split_month(symbol, ym, store, packs) -> {D: path}"""
import calendar, datetime, hashlib, json, os, re, zipfile
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pcsv

STORE = os.environ.get('VOLAT_AGGTRADES', '/Volumes/Expansion/volat_archive/aggtrades_um')
US = 1_000_000; DAY = 86400 * US
THIS = os.path.abspath(__file__); PACKDIR = 'agg_trades_v3'           # edition 3: its own pack folder
HEADER = ['agg_trade_id', 'price', 'quantity', 'first_trade_id', 'last_trade_id', 'transact_time', 'is_buyer_maker']
KEYS = ('agg_id', 'T', 'px', 'qty', 'first_id', 'last_id', 'maker', 'bad', 'badk', 'line')
BAD_VALUE, BAD_IDS, BAD_ORDER, BAD_TIME = 1, 2, 4, 8
MAXDEC = 12
V1_SHA16 = 'c6b21eb11e258a5f'                    # edition 2: edition 1's sha16 (this file = edition 1 + the E rule)
V2_SHA16 = '01c3a5424829dbcc'                    # edition 3: edition 2's sha16 (this file = edition 2 + the roots)
MAXEXP = 30                                       # edition 2: an exponent beyond this is no price or quantity of the archive: bad
_SCI = r'^[0-9]+(\.[0-9]+)?[eE][+-]?[0-9]+$'     # edition 2: a decimal in E notation (no sign: a quantity or price is above 0)


class ChecksumError(Exception):
    pass


class _Broken(Exception):
    pass


class RootMissing(Exception):
    """edition 3: a root of the store that is not a folder (a drive not mounted): never read as NO_FILE"""
    pass


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = sha16_file(THIS)
_SRC = {}


def _src_sha(p):
    st = os.stat(p); k = (p, st.st_size, st.st_mtime)
    if k not in _SRC:
        _SRC[k] = sha16_file(p)
    return _SRC[k]


def d0_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def day_of_us(t):
    return datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d')


def roots(store):
    """edition 3: the store as a tuple of roots in order: a list or tuple as given, a string split on os.pathsep; every root must be a
    folder, else RootMissing, named"""
    rs = tuple(store) if isinstance(store, (list, tuple)) else tuple(x for x in str(store).split(os.pathsep) if x)
    if not rs:
        raise RootMissing('no aggTrades root given')
    for r in rs:
        if not os.path.isdir(r):
            raise RootMissing('the aggTrades root %s is not a folder (a drive not mounted?)' % r)
    return rs


def default_packs(store):
    """edition 3: the packs folder when none is given: beside the FIRST root (one root: edition 2's place)"""
    return os.path.join(os.path.dirname(roots(store)[0]), 'packs', PACKDIR)


def _find(store, name):
    """edition 3: (root, path) of the first root holding the file name, or None; the name in two roots with other bytes is _Broken"""
    hits = [(r, os.path.join(r, name)) for r in roots(store) if os.path.isfile(os.path.join(r, name))]
    if len(hits) > 1 and len({_src_sha(p) for _, p in hits}) > 1:
        raise _Broken('%s differs between the roots %s' % (name, ', '.join(r for r, _ in hits)))
    return hits[0] if hits else None


def daily_path(store, sym, D):
    return os.path.join(store, '%s-aggTrades-%s-%s-%s.zip' % (sym, D[:4], D[4:6], D[6:]))


def monthly_path(store, sym, ym):
    return os.path.join(store, '%s-aggTrades-%s-%s.zip' % (sym, ym[:4], ym[4:6]))


def _arrays_sha16(d):
    h = hashlib.sha256()
    for k in KEYS:
        a = np.ascontiguousarray(d[k]); h.update(k.encode()); h.update(str(a.dtype).encode()); h.update(a.tobytes())
    return h.hexdigest()[:16]


def _empty():
    z = np.zeros(0, np.int64)
    return dict(agg_id=z, T=z, px=z, qty=z, first_id=z, last_id=z, maker=np.zeros(0, bool), bad=np.zeros(0, bool), badk=np.zeros(0, np.int8), line=z)


def _sci_parts(x):
    """edition 2: '1.1145694E7' -> (the mantissa's digits as an int, its written decimals, the exponent): strings and ints only"""
    m, e = re.split('[eE]', x)
    ip, _, fp = m.partition('.')
    return int(ip + fp), len(fp), int(e)


def _units(s):
    """a pyarrow string array of plain decimals -> (int64 units at the column's largest written decimals k, k, a bad mask). Edition 2:
    a decimal in E notation too (M, f, e of _sci_parts: written decimals max(0, f - e), units M x 10^(k - f + e)), exactly; an E row
    that cannot be held (the module text: N1 and the int64 room) is that row bad, never the day"""
    s = pc.utf8_trim_whitespace(s)
    plain = pc.match_substring_regex(s, r'^[0-9]+(\.[0-9]+)?$')
    plain = pc.fill_null(plain, False)
    pos = pc.find_substring(s, '.')
    ln = pc.utf8_length(s)
    frac = pc.if_else(pc.greater_equal(pos, 0), pc.subtract(pc.subtract(ln, pos), 1), 0)
    fr = np.asarray(frac.to_numpy(zero_copy_only=False), np.int64)
    ok = np.asarray(plain.to_numpy(zero_copy_only=False), bool)
    k = int(fr[ok].max()) if ok.any() else 0
    if k > MAXDEC:
        raise _Broken('more than %d decimals' % MAXDEC)
    sci = np.asarray(pc.fill_null(pc.match_substring_regex(s, _SCI), False).to_numpy(zero_copy_only=False), bool)   # edition 2
    parts = {}
    if sci.any():                                                              # edition 2: the E rows (few), one by one, exactly
        il = np.asarray(pc.if_else(pc.greater_equal(pos, 0), pos, ln).to_numpy(zero_copy_only=False), np.int64)
        room = max(k, 18 - (int(il[ok].max()) if ok.any() else 0))           # the plain rows' units stay below 10^18 up to room decimals
        for i in np.flatnonzero(sci).tolist():
            M, f, e = _sci_parts(s[i].as_py())
            if abs(e) <= MAXEXP and max(0, f - e) <= min(MAXDEC, room):        # else that ROW bad, the day kept (EDGE2's N1)
                parts[i] = (M, f, e)
        if parts:
            k = max(k, max(max(0, f - e) for M, f, e in parts.values()))     # an E row's written decimals count in k
    nodot = pc.replace_substring(pc.if_else(plain, s, pa.scalar('0')), '.', '')
    out = np.zeros(len(s), np.int64)
    for f in np.unique(fr[ok]) if ok.any() else []:
        sel = ok & (fr == f)
        idx = np.flatnonzero(sel)
        part = pc.take(nodot, pa.array(idx))
        if k - f:
            part = pc.binary_join_element_wise(part, pa.scalar('0' * int(k - f)), '')
        out[idx] = pc.cast(part, pa.int64()).to_numpy(zero_copy_only=False)
    oke = ok.copy()
    for i, (M, f, e) in parts.items():                                         # edition 2: k >= f - e, so an integer
        v = M * 10 ** (k - f + e)
        if v < (1 << 63):
            out[i] = v; oke[i] = True
    bad = ~oke | (out <= 0)
    return out, k, bad


def _finish(rows, D):
    """the day's batches (pyarrow tables) -> the pack's arrays and counts"""
    if not rows:
        return _empty(), 0, 0, 0
    t = pa.concat_tables(rows)
    n = t.num_rows
    px, pp, bpx = _units(t.column('price').combine_chunks())
    qty, qp, bq = _units(t.column('quantity').combine_chunks())
    agg = t.column('agg_trade_id').to_numpy()
    fi, la = t.column('first_trade_id').to_numpy(), t.column('last_trade_id').to_numpy()
    T = t.column('transact_time').to_numpy().astype(np.int64) * 1000
    mk = t.column('is_buyer_maker').to_numpy(zero_copy_only=False).astype(bool)
    badk = np.zeros(n, np.int8)
    badk[bpx | bq] |= BAD_VALUE
    badk[fi > la] |= BAD_IDS
    if n > 1:
        badk[1:][agg[1:] <= agg[:-1]] |= BAD_ORDER
        badk[1:][T[1:] < T[:-1]] |= BAD_TIME
    d = dict(agg_id=agg.astype(np.int64), T=T, px=px, qty=qty, first_id=fi.astype(np.int64), last_id=la.astype(np.int64), maker=mk,
             bad=badk != 0, badk=badk, line=t.column('line').to_numpy().astype(np.int64))
    return d, n, pp, qp


def _write_pack(packs, sym, D, src_sha, d, meta):
    out = os.path.join(packs, sym, '%s_%s_%s.npz' % (D, src_sha, MODULE_SHA16))
    if os.path.exists(out):
        return out
    meta['arrays_sha16'] = _arrays_sha16(d)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + '.tmp_%d.npz' % os.getpid()
    np.savez(tmp, meta=np.array(json.dumps(meta, sort_keys=True)), **d)
    try:
        os.link(tmp, out)
    except FileExistsError:
        pass                                                  # another process wrote the same pack (same source, same module)
    os.unlink(tmp)
    return out


def _stream(zpath):
    """yields pyarrow tables of the zip's CSV member with a 'line' column (the member's line numbers, header = 1)"""
    try:
        z = zipfile.ZipFile(zpath)
        members = [i for i in z.infolist() if not i.is_dir()]
        if len(members) != 1:
            raise _Broken('%d members' % len(members))
        f = z.open(members[0])
        types = {'agg_trade_id': pa.int64(), 'price': pa.string(), 'quantity': pa.string(), 'first_trade_id': pa.int64(),
                 'last_trade_id': pa.int64(), 'transact_time': pa.int64(), 'is_buyer_maker': pa.bool_()}
        r = pcsv.open_csv(f, read_options=pcsv.ReadOptions(block_size=1 << 24),
                          convert_options=pcsv.ConvertOptions(column_types=types, include_columns=HEADER))
    except (zipfile.BadZipFile, OSError, pa.ArrowException, KeyError) as e:
        raise _Broken('%s: %s' % (type(e).__name__, str(e)[:200]))
    if [x.name for x in r.schema] != HEADER:
        raise _Broken('header %s' % [x.name for x in r.schema])
    line = 2
    try:
        for b in r:
            tb = pa.Table.from_batches([b])
            tb = tb.append_column('line', pa.array(np.arange(line, line + tb.num_rows, dtype=np.int64)))
            line += tb.num_rows
            yield tb
    except (pa.ArrowException, OSError, zipfile.BadZipFile, EOFError) as e:
        raise _Broken('%s: %s' % (type(e).__name__, str(e)[:200]))


def _meta0(sym, D, p, source, store=None, root=None):
    """edition 3: part looks for <name>.part in every root of the store (one root: edition 2's test); root: the root read, if any"""
    rs = roots(store) if store is not None else (os.path.dirname(p),)
    m = dict(symbol=sym, day=D, file=os.path.basename(p), source=source, module=os.path.basename(THIS), module_sha16=MODULE_SHA16,
             manifest=[], status='NO_FILE', part=any(os.path.exists(os.path.join(r, os.path.basename(p)) + '.part') for r in rs), rows=0,
             pp=0, qp=0, bad=0)
    if root is not None:
        m['root'] = root
    return m


def split_month(sym, ym, store=STORE, packs=None):
    """one streamed pass over the monthly zip: every day's pack of that month; {D: path}; {} when the zip is missing; raises _Broken"""
    packs = packs or default_packs(store)
    hit = _find(store, os.path.basename(monthly_path('', sym, ym)))      # edition 3: the roots in order (_Broken when they differ)
    if not hit:
        return {}
    root, p = hit
    src = _src_sha(p); size = os.path.getsize(p)
    ndays = calendar.monthrange(int(ym[:4]), int(ym[4:6]))[1]
    days = ['%s%02d' % (ym, k) for k in range(1, ndays + 1)]
    want = {D: os.path.join(packs, sym, '%s_%s_%s.npz' % (D, src, MODULE_SHA16)) for D in days}
    if all(os.path.exists(v) for v in want.values()):
        return want
    bufs, out, top = {}, {}, -1
    bounds = [d0_us(D) for D in days] + [d0_us(days[-1]) + DAY]

    def flush(D, rows):
        d, n, pp, qp = _finish(rows, D)
        meta = _meta0(sym, D, p, 'monthly', store, root); meta['manifest'] = [[os.path.basename(p), size, src]]
        meta.update(status='EMPTY' if n == 0 else 'OK', rows=n, pp=pp, qp=qp, bad=int(d['bad'].sum()))
        out[D] = _write_pack(packs, sym, D, src, d, meta)

    for tb in _stream(p):
        T = tb.column('transact_time').to_numpy().astype(np.int64) * 1000
        k = np.searchsorted(bounds, T, side='right') - 1           # the day index of every row (-1 or ndays: outside the month)
        inside = (k >= 0) & (k < ndays)
        if not inside.any():
            continue
        ks = k[inside]
        prev = np.maximum.accumulate(np.concatenate([[top], ks]))[:-1]  # the latest day seen before each row (this batch included)
        if (ks < prev - 1).any() or any(days[i] in out for i in np.unique(ks)):
            raise _Broken('a row of %s after rows of %s: the month is not in time order' % (days[int(ks.min())], days[top]))
        for di in np.unique(ks):                                    # file order kept inside each day
            bufs.setdefault(int(di), []).append(tb.take(pa.array(np.flatnonzero(k == di))))
        top = max(top, int(ks.max()))
        for di in sorted(i for i in bufs if i < top - 1):           # one day of lag: a day is written once rows two days later are seen
            flush(days[di], bufs.pop(di))
    for di in sorted(bufs):
        flush(days[di], bufs.pop(di))
    for D in days:
        if D not in out:                                            # a day of the month with no row: an EMPTY pack
            flush(D, [])
    return out


def build_pack(sym, D, store=STORE, packs=None):
    """(the pack's path or None, meta): the daily zip when a root has one (the roots in order), else the monthly zip's day (split once);
    edition 3: meta['root'] is the root read; a name that differs between two roots is BROKEN, named"""
    packs = packs or default_packs(store)
    dname, mname = os.path.basename(daily_path('', sym, D)), os.path.basename(monthly_path('', sym, D[:6]))
    try:
        hit = _find(store, dname)
    except _Broken as e:
        meta = _meta0(sym, D, os.path.join(roots(store)[0], dname), 'daily', store); meta.update(status='BROKEN', reason=str(e))
        return None, meta
    if hit:
        root, dp = hit
        src = _src_sha(dp)
        out = os.path.join(packs, sym, '%s_%s_%s.npz' % (D, src, MODULE_SHA16))
        meta = _meta0(sym, D, dp, 'daily', store, root); meta['manifest'] = [[os.path.basename(dp), os.path.getsize(dp), src]]
        if os.path.exists(out):
            return out, meta
        try:
            rows = []
            d0 = d0_us(D)
            for tb in _stream(dp):
                T = tb.column('transact_time').to_numpy().astype(np.int64) * 1000
                sel = np.flatnonzero((T >= d0) & (T < d0 + DAY))
                rows.append(tb.take(pa.array(sel)))
            d, n, pp, qp = _finish(rows, D)
        except _Broken as e:
            meta.update(status='BROKEN', reason=str(e)); return None, meta
        meta.update(status='EMPTY' if n == 0 else 'OK', rows=n, pp=pp, qp=qp, bad=int(d['bad'].sum()))
        return _write_pack(packs, sym, D, src, d, meta), meta
    try:
        hit = _find(store, mname)
    except _Broken as e:
        meta = _meta0(sym, D, os.path.join(roots(store)[0], mname), 'monthly', store); meta.update(status='BROKEN', reason=str(e))
        return None, meta
    if not hit:
        meta = _meta0(sym, D, os.path.join(roots(store)[0], mname), 'monthly', store)
        meta['file'] = dname + ' | ' + mname
        return None, meta
    root, mp = hit
    meta = _meta0(sym, D, mp, 'monthly', store, root)
    try:
        out = split_month(sym, D[:6], root, packs)
    except _Broken as e:
        meta.update(status='BROKEN', reason=str(e)); return None, meta
    meta['manifest'] = [[os.path.basename(mp), os.path.getsize(mp), _src_sha(mp)]]
    return out[D], meta


def load_pack(path):
    try:
        with np.load(path, allow_pickle=False) as z:
            meta = json.loads(str(z['meta'])); d = {k: z[k] for k in z.files if k != 'meta'}
    except Exception as e:
        raise ChecksumError('the pack %s cannot be read: %s' % (path, type(e).__name__))
    if _arrays_sha16(d) != meta.get('arrays_sha16'):
        raise ChecksumError('the pack %s differs from its manifest' % path)
    return d, meta


class AggTradesReader:
    def __init__(self, coin, store=STORE, expected=None, symbol=None, packs=None):
        self.coin, self.store, self.expected, self.packs = coin, store, expected or {}, packs
        self.symbol = symbol or coin + 'USDT'
        self.sources = {}; self._pk = {}

    def pack(self, D):
        if D in self._pk:
            return self._pk[D]
        out, meta = build_pack(self.symbol, D, self.store, self.packs)
        if out is None:
            d = _empty(); d['meta'] = meta
        else:
            d, m = load_pack(out); d['meta'] = m
        for n, b, h in d['meta']['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))
            self.sources[os.path.join(d['meta'].get('root') or roots(self.store)[0], n)] = h     # edition 3: the root read
        self._pk[D] = d
        return d

    def status(self, D):
        return self.pack(D)['meta']['status']
