#!/usr/bin/env python3
"""converter_v2_1.py (LAYERS, 27 Oct 2026) = converter_v2 (5039534626b76e79, untouched) with ONE READ PER STREAM for the whole hour.
Every rule of v2 is kept (mapping, hour guard, refusals, carry, writes); what changes:
- READS: read_hour(root, H, stream, coins=None, columns=<the stream's columns + symbol>, mode='MODELLED') ONCE per stream for the hour
  (all coins); the table is then split in memory by symbol: pyarrow filter (pc.equal on symbol) once per coin on the already-read table
  (a non-pyarrow table, as the unit tests' fake reader gives, is split through to_pydict). Order: trade, openInterest, markPrice
  (trades, derivative_ticker and the carry per coin), then bookTicker, then forceOrder, each released after its coins are done.
  85 coins cost about one read of each stream. Rows of symbols not converted are never mapped (and not checked by the hour guard).
- CARRY FORWARD: a coin present in the --carry file is carried even when it has no row in the hour or is not converted: its carry is
  recomputed from the carried entries plus its rows of the hour (none -> the carried newest OI and last trade, unchanged; a carried OI
  that was pending at H-1's end and received by H's end is now the newest one). Carry lines: the converted coins in order, then the
  carry-only coins sorted.
DELIBERATE DIFFERENCE FROM v1 (kept from v2): last_price ties at the same trade time T are broken by the trade id: the trade with the
  HIGHER id is the last (v1 sorted by (T, price text), so at equal T it took the lexically greatest price). Test U21.

One sealed feed hour H (UTC, label YYYYMMDDHH) written as the Seller-shaped files the layer 0 producers read, into a NEW output root:
  <out>/binance-futures/<kind>_<SYMBOL>_<YYYY-MM-DD>_<HH>.csv.gz   (Seller' header and column order, exact decimals as text)
  <out>/CARRY_<H>.tsv     the per-symbol state at the hour end, the --carry input of hour H+1
  <out>/CONVERT_<H>.tsv   per file: sha16, rows, dropped rows; the sources (the hour's MANIFEST rows and their sha16, this module's
                          sha16, the reader's sha16, the carry file's sha16)
  python3 -B converter_v2_1.py <H YYYYMMDDHH> --root <feed_v2 root> --out <new root> [--coins A,B] [--kinds trades,...] [--carry <CARRY_<H-1>.tsv>]

READER: ONLY team/FEED/release_v17_3_1/feed_v17_3_1_read.read_hour (mode MODELLED: every sealed row of the hour: main, late and refill
  parts; no availability clock needed). Its folder is put FIRST on sys.path (env CONV2_READER_DIR overrides it: the unit tests plant a
  fake reader there). This module never opens a parquet itself.
KINDS (v1's mapping, measured 22 Oct BTCUSDT recorder vs Seller):
  trades            <- trade: id t, side buy when m is false else sell, price p, amount q, timestamp T x 1000, local_timestamp
                       recv_wall_ns / 1000; sorted (T, id). A row with price 0 AND amount 0 (X NA or INSURANCE_FUND: not a trade) is
                       DROPPED and counted in 'dropped'; price 0 with an amount is kept.
  book_ticker       <- bookTicker: ask_amount A, ask_price a, bid_price b, bid_amount B, timestamp T x 1000; sorted (T, u)
  liquidations      <- forceOrder: id empty, side S lower case, price p (o.p, not ap), amount q (o.q), timestamp T (o.T) x 1000; sorted (T, E)
  derivative_ticker <- markPrice, one row per event, sorted by E: timestamp E x 1000, funding_timestamp T_next_funding x 1000,
                       funding_rate r, predicted_funding_rate empty, index_price i, mark_price p, and
                       open_interest = the newest openInterest RECEIVED (recv_wall_ns) by the row's own recv_wall_ns, among the carried
                         OI entries (--carry, hour H-1) and the OI rows of hour H; ties of receipt by (time, value)
                       last_price = the price of the newest KEPT trade (by (T, id): see the deliberate difference above) with T <= E,
                         among the carried one and those of H (empty when none).
THE HOUR: every row of a converted (or carried) coin must have its exchange time in [H start, H end) (trade T, bookTicker T,
  forceOrder T, markPrice E, openInterest time: the sealer's own hour rule). One row outside -> REFUSED ROW_OUTSIDE_HOUR, exit 2,
  NOTHING written (the row is not silently excluded: it would mean the feed broke its hour rule).
CARRY (the only input from before the hour; nothing is ever read from after it): --carry must be CARRY_<H-1>.tsv whose first line is
  '# CARRY <H-1> ...' (else REFUSED CARRY_NOT_PREVIOUS_HOUR). Without --carry the first rows have empty open_interest/last_price (v1).
  Per coin, from the carried entries plus hour H: OI = the newest received by the hour end (recv <= H end) and every OI received after
  the hour end (pending: used next hour only once received); PX = the newest kept trade (T, id, price).
REFUSALS (print 'REFUSED <CODE> <detail>', exit 2, nothing written): BAD_HOUR, BAD_KINDS, BAD_COINS, OUTPUT_EXISTS (CONVERT_<H>.tsv is
  already in out), CARRY_NOT_PREVIOUS_HOUR, CARRY_UNREADABLE, MANIFEST_UNREADABLE, NO_COINS, READER_<code> (a Typed answer:
  NOT_SEALED, MISSING_COLUMN, ...), FEED_INTEGRITY (the reader's FeedIntegrityError), ROW_OUTSIDE_HOUR.
WRITES: every row is mapped and every file gzipped in memory FIRST; only then are files written, each whole (tmp + fsync + os.replace),
  gzip mtime 0 and no name (the same input gives the same bytes), CARRY next, CONVERT last (its presence = the hour is complete).
  A coin-kind with no rows: no file, a NO_ROWS line. trade and openInterest are always read (the carry needs them).
  --coins absent: the symbols of the hour's trade MANIFEST row (ids). Exit 0 done, 2 refused."""
import argparse, calendar, csv, gzip, hashlib, importlib, io, json, os, re, sys, time
from decimal import Decimal

READER_DIR = os.environ.get('CONV2_READER_DIR', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/FEED/release_v17_3_1')
READER = 'feed_v17_3_1_read'
HEADERS = {
    'trades': ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount'],
    'book_ticker': ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'ask_amount', 'ask_price', 'bid_price', 'bid_amount'],
    'liquidations': ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount'],
    'derivative_ticker': ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'funding_timestamp', 'funding_rate', 'predicted_funding_rate',
                          'open_interest', 'last_price', 'index_price', 'mark_price'],
}
KINDS = list(HEADERS)
EX = 'binance-futures'
STREAM_OF = {'trades': 'trade', 'book_ticker': 'bookTicker', 'liquidations': 'forceOrder', 'derivative_ticker': 'markPrice'}
EXCH_TIME = {'trade': 'T', 'bookTicker': 'T', 'forceOrder': 'T', 'markPrice': 'E', 'openInterest': 'time'}
COLS = {
    'trade': ['t', 'p_m', 'p_e', 'q_m', 'q_e', 'T', 'm', 'recv_wall_ns'],
    'bookTicker': ['u', 'b_m', 'b_e', 'B_m', 'B_e', 'a_m', 'a_e', 'A_m', 'A_e', 'T', 'recv_wall_ns'],
    'forceOrder': ['S', 'p_m', 'p_e', 'q_m', 'q_e', 'T', 'E', 'recv_wall_ns'],
    'markPrice': ['p_m', 'p_e', 'i_m', 'i_e', 'r_m', 'r_e', 'T_next_funding', 'E', 'recv_wall_ns'],
    'openInterest': ['oi_m', 'oi_e', 'time', 'recv_wall_ns'],
}
CARRY_HEAD = 'kind\tsymbol\ta\tb\tc'


class Refusal(Exception):
    def __init__(self, code, detail=''):
        Exception.__init__(self, code, detail); self.code = code; self.detail = detail


def s16b(b):
    return hashlib.sha256(b).hexdigest()[:16]


def num(m, e):
    """an exact decimal from the recorder's mantissa and power of ten, as Seller writes it: no exponent, no trailing zeros, no '.0'"""
    if m is None or e is None:
        return ''
    d = Decimal(int(m)).scaleb(int(e))
    t = format(d, 'f')
    if '.' in t:
        t = t.rstrip('0').rstrip('.')
    return '0' if t in ('', '-0') else t


def us_of_ms(x):
    return '' if x is None else str(int(x) * 1000)


def us_of_ns(x):
    return '' if x is None else str(int(x) // 1000)


def hour_bounds(H):
    if not (isinstance(H, str) and len(H) == 10 and H.isdigit()):
        raise Refusal('BAD_HOUR', repr(H))
    try:
        h0 = calendar.timegm(time.strptime(H, '%Y%m%d%H')) * 1000
    except ValueError:
        raise Refusal('BAD_HOUR', H)
    return h0, h0 + 3600 * 1000


def hour_label(ms):
    return time.strftime('%Y%m%d%H', time.gmtime(ms // 1000))


def reader():
    if READER_DIR in sys.path:
        sys.path.remove(READER_DIR)
    sys.path.insert(0, READER_DIR)
    return importlib.import_module(READER)


def read_all(R, root, H, stream):
    """ONE read of a stream for the whole hour (all coins, symbol column included), MODELLED -> table or None.
    A Typed answer or FeedIntegrityError becomes a Refusal."""
    try:
        got = R.read_hour(root, H, stream, coins=None, columns=COLS[stream] + ['symbol'], mode='MODELLED')
    except R.FeedIntegrityError as e:
        raise Refusal('FEED_INTEGRITY', '%s %s' % (stream, e))
    if isinstance(got, R.Typed):
        raise Refusal('READER_%s' % got.code, ('%s %s' % (stream, got.detail)).strip())
    t = got[1]
    return None if t is None or t.num_rows == 0 else t


def _arrow():
    try:
        import pyarrow as pa, pyarrow.compute as pc
        return pa, pc
    except ImportError:
        return None, None


def sub(t, sym, stream):
    """the rows of one symbol of an already-read table -> {column: list} (row order kept)"""
    cols = COLS[stream]
    if t is None:
        return {c: [] for c in cols}
    pa, pc = _arrow()
    if pa is not None and isinstance(t, pa.Table):
        return t.filter(pc.equal(t.column('symbol'), sym)).select(cols).to_pydict()
    d = t.to_pydict(); keep = [i for i, s in enumerate(d['symbol']) if s == sym]
    return {c: [d[c][i] for i in keep] for c in cols}


def check_hour(c, stream, sym, h0, h1):
    col = c[EXCH_TIME[stream]]
    bad = [x for x in col if x is None or not (h0 <= int(x) < h1)]
    if bad:
        raise Refusal('ROW_OUTSIDE_HOUR', '%s %s: %d row(s) with %s outside %s, first %s' % (stream, sym, len(bad), EXCH_TIME[stream], hour_label(h0), bad[0]))


def rows_trades(c, sym):
    """-> (rows, dropped, kept [(T ms, id, price text)] sorted)"""
    out = []; drop = 0
    for k in range(len(c['t'])):
        if c['p_m'][k] == 0 and c['q_m'][k] == 0:
            drop += 1; continue                                     # price 0 AND amount 0 is not a trade
        out.append((int(c['T'][k]), int(c['t'][k]), [EX, sym, us_of_ms(c['T'][k]), us_of_ns(c['recv_wall_ns'][k]), str(c['t'][k]),
                                                     'sell' if c['m'][k] else 'buy', num(c['p_m'][k], c['p_e'][k]), num(c['q_m'][k], c['q_e'][k])]))
    out.sort(key=lambda x: (x[0], x[1]))
    return [x[2] for x in out], drop, [(x[0], x[1], x[2][6]) for x in out]


def rows_book_ticker(c, sym):
    idx = sorted(range(len(c['u'])), key=lambda k: (int(c['T'][k]), int(c['u'][k])))
    return [[EX, sym, us_of_ms(c['T'][k]), us_of_ns(c['recv_wall_ns'][k]), num(c['A_m'][k], c['A_e'][k]), num(c['a_m'][k], c['a_e'][k]),
             num(c['b_m'][k], c['b_e'][k]), num(c['B_m'][k], c['B_e'][k])] for k in idx]


def rows_liquidations(c, sym):
    idx = sorted(range(len(c['T'])), key=lambda k: (int(c['T'][k]), int(c['E'][k])))
    return [[EX, sym, us_of_ms(c['T'][k]), us_of_ns(c['recv_wall_ns'][k]), '', str(c['S'][k]).lower(), num(c['p_m'][k], c['p_e'][k]),
             num(c['q_m'][k], c['q_e'][k])] for k in idx]


def oi_rows(c):
    return [(int(c['recv_wall_ns'][k]), int(c['time'][k]), num(c['oi_m'][k], c['oi_e'][k])) for k in range(len(c['time']))]


def rows_derivative_ticker(c, sym, oi, tr):
    """oi: [(recv ns, time ms, value)] sorted (carried + hour); tr: [(T ms, id, price)] sorted (carried + kept trades of the hour)"""
    idx = sorted(range(len(c['E'])), key=lambda k: int(c['E'][k])); out = []; j = q = 0; cur_oi = cur_px = ''
    for k in idx:
        e_ms = int(c['E'][k]); rc = int(c['recv_wall_ns'][k])
        while j < len(oi) and oi[j][0] <= rc:
            cur_oi = oi[j][2]; j += 1                                     # the newest OI RECEIVED by this row's receipt
        while q < len(tr) and tr[q][0] <= e_ms:
            cur_px = tr[q][2]; q += 1                                     # the newest kept trade by the event time
        out.append([EX, sym, str(e_ms * 1000), us_of_ns(rc), us_of_ms(c['T_next_funding'][k]), num(c['r_m'][k], c['r_e'][k]), '', cur_oi, cur_px,
                    num(c['i_m'][k], c['i_e'][k]), num(c['p_m'][k], c['p_e'][k])])
    return out


def carry_out(sym, oi_all, px_all, h1):
    end_ns = h1 * 10**6
    le = [x for x in oi_all if x[0] <= end_ns]
    oi = ([le[-1]] if le else []) + [x for x in oi_all if x[0] > end_ns]
    return [['OI', sym, str(a), str(b), v] for a, b, v in oi] + [['PX', sym, str(a), str(b), v] for a, b, v in px_all[-1:]]


def read_carry(path, h0):
    if path is None:
        return {}, 'NONE', 'NONE'
    want = hour_label(h0 - 3600 * 1000)
    try:
        b = open(path, 'rb').read(); lines = b.decode('utf-8').splitlines()
    except (OSError, UnicodeDecodeError) as e:
        raise Refusal('CARRY_UNREADABLE', '%s: %s' % (path, e))
    if not lines or lines[0].split(' ')[:3] != ['#', 'CARRY', want]:
        raise Refusal('CARRY_NOT_PREVIOUS_HOUR', '%s: wants %s, first line %r' % (path, want, lines[0][:60] if lines else ''))
    if len(lines) < 2 or lines[1] != CARRY_HEAD:
        raise Refusal('CARRY_UNREADABLE', '%s: no header line' % path)
    out = {}
    for l in lines[2:]:
        v = l.split('\t')
        try:
            if len(v) != 5 or v[0] not in ('OI', 'PX'):
                raise ValueError(l)
            out.setdefault(v[1], {}).setdefault(v[0], []).append((int(v[2]), int(v[3]), v[4]))
        except ValueError:
            raise Refusal('CARRY_UNREADABLE', '%s: line %r' % (path, l[:80]))
    return out, os.path.basename(path), s16b(b)


def manifest_rows(root, H, streams):
    """the MANIFEST lines of hour H for these streams, by the reader's own rule (file day=<D>/<stream>/hour=<HH>.*; days D, and D+1 for
    hours 22 and 23) -> [dict]"""
    D = H[:8]; days = [D]
    if H[8:] in ('22', '23'):
        days.append(time.strftime('%Y%m%d', time.gmtime(calendar.timegm(time.strptime(D, '%Y%m%d')) + 86400)))
    rows = []; seen = set()
    for day in days:
        p = os.path.join(root, 'sealed', 'day=%s' % day, 'MANIFEST.tsv')
        if not os.path.isfile(p):
            continue
        with open(p) as f:
            head = f.readline().rstrip('\n').split('\t')
            for line in f:
                v = line.rstrip('\n').split('\t')
                if len(v) != len(head):
                    raise Refusal('MANIFEST_UNREADABLE', 'a line of %d fields in %s' % (len(v), p))
                r = dict(zip(head, v))
                if r.get('stream') in streams and r['file'].startswith('day=%s/%s/' % (D, r['stream'])) \
                        and r['file'].split('/')[-1].startswith('hour=%s.' % H[8:]) and r['file'] not in seen:
                    seen.add(r['file']); rows.append(r)
    return rows


def gz_bytes(header, rows):
    """gzip mtime 0 and no file name: the same rows give the same bytes"""
    buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n'); w.writerow(header); w.writerows(rows)
    raw = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as g:
        g.write(buf.getvalue().encode('utf-8'))
    return raw.getvalue()


def write_whole(path, b):
    tmp = path + '.tmp_%d' % os.getpid()
    with open(tmp, 'xb') as f:
        f.write(b); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)


def convert(H, root, out, coins, kinds, carry_path):
    h0, h1 = hour_bounds(H)
    cp = os.path.join(out, 'CONVERT_%s.tsv' % H)
    if os.path.exists(cp):
        raise Refusal('OUTPUT_EXISTS', cp)
    carry, carry_name, carry_sha = read_carry(carry_path, h0)
    streams = ['trade', 'openInterest'] + [STREAM_OF[k] for k in kinds if STREAM_OF[k] != 'trade']
    src = manifest_rows(root, H, streams)
    if coins is None:
        ids = [r for r in src if r['stream'] == 'trade' and r.get('kind') == 'main']
        try:
            coins = sorted(json.loads(ids[0]['ids'])) if ids else []
        except (ValueError, KeyError):
            raise Refusal('MANIFEST_UNREADABLE', 'ids of the trade row of %s' % H)
        if not coins:
            raise Refusal('NO_COINS', 'no --coins and no trade MANIFEST row ids for %s' % H)
    R = reader()
    dd = '%s-%s-%s' % (H[:4], H[4:6], H[6:8]); done = {}; carry_lines = []

    def put(k, sym, rows, drop):
        if not rows:
            done[(k, sym)] = ([k, sym, '-', '0', str(drop), 'NO_ROWS'], None); return
        name = '%s_%s_%s_%s.csv.gz' % (k, sym, dd, H[8:]); b = gz_bytes(HEADERS[k], rows)
        done[(k, sym)] = ([k, sym, s16b(b), str(len(rows)), str(drop), name], (name, b))

    carry_coins = list(coins) + sorted(s for s in carry if s not in coins)
    tt = read_all(R, root, H, 'trade'); ot = read_all(R, root, H, 'openInterest')
    mt = read_all(R, root, H, 'markPrice') if 'derivative_ticker' in kinds else None
    for sym in carry_coins:
        tc = sub(tt, sym, 'trade'); check_hour(tc, 'trade', sym, h0, h1)
        oc = sub(ot, sym, 'openInterest'); check_hour(oc, 'openInterest', sym, h0, h1)
        tr_rows, tr_drop, kept = rows_trades(tc, sym); del tc
        ci = carry.get(sym, {}); oi_hour = oi_rows(oc)
        oi_all = sorted(ci.get('OI', []) + oi_hour)
        px_all = sorted(ci.get('PX', []) + kept)
        if sym in coins:
            if 'trades' in kinds:
                put('trades', sym, tr_rows, tr_drop)
            if mt is not None:
                c = sub(mt, sym, 'markPrice'); check_hour(c, 'markPrice', sym, h0, h1)
                put('derivative_ticker', sym, rows_derivative_ticker(c, sym, oi_all, px_all), 0); del c
        del tr_rows, kept
        carry_lines += carry_out(sym, oi_all, px_all, h1)
    del tt, ot, mt
    for k in ('book_ticker', 'liquidations'):
        if k not in kinds:
            continue
        s = STREAM_OF[k]; t = read_all(R, root, H, s)
        for sym in coins:
            c = sub(t, sym, s); check_hour(c, s, sym, h0, h1)
            put(k, sym, rows_book_ticker(c, sym) if k == 'book_ticker' else rows_liquidations(c, sym), 0); del c
        del t
    man = [done[(k, sym)][0] for sym in coins for k in kinds]
    files = [done[(k, sym)][1] for sym in coins for k in kinds if done[(k, sym)][1] is not None]
    me = s16b(open(os.path.abspath(__file__), 'rb').read()); rsha = s16b(open(R.__file__, 'rb').read())
    cy = ('# CARRY %s by converter_v2_1 %s: per symbol, OI = the newest received by the hour end + those received after it; PX = the last kept trade\n'
          % (H, me) + CARRY_HEAD + '\n' + ''.join('\t'.join(r) + '\n' for r in carry_lines)).encode('utf-8')
    srcl = ''.join('%s\t%s\t%s\t%s\n' % (r['stream'], r.get('kind', ''), r['file'], r['sha16']) for r in src)
    mt = ('# CONVERT %s by converter_v2_1 %s; reader %s %s mode MODELLED; kinds %s; coins %s\n' % (H, me, READER, rsha, ','.join(kinds), ','.join(coins))
          + '# CARRY_IN %s %s\n' % (carry_name, carry_sha)
          + '# SOURCES the hour MANIFEST rows of %s: %d rows, sha16 %s\n' % (','.join(streams), len(src), s16b(srcl.encode('utf-8')))
          + ''.join('# SOURCE\t' + l + '\n' for l in srcl.splitlines())
          + 'kind\tsymbol\tsha16\trows\tdropped\tfile\n' + ''.join('\t'.join(r) + '\n' for r in man)
          + 'carry\t-\t%s\t%d\t0\tCARRY_%s.tsv\n' % (s16b(cy), len(carry_lines), H))
    os.makedirs(os.path.join(out, EX), exist_ok=True)                      # nothing is written before this line
    for name, b in files:
        write_whole(os.path.join(out, EX, name), b)
    write_whole(os.path.join(out, 'CARRY_%s.tsv' % H), cy)
    write_whole(cp, mt.encode('utf-8'))
    return man, len(carry_lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description='converter_v2_1: one sealed feed hour as Seller-shaped files (LAYERS)')
    ap.add_argument('H'); ap.add_argument('--root', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--coins', default=None, help='comma list of Binance symbols (default: the hour trade MANIFEST row)')
    ap.add_argument('--kinds', default=','.join(KINDS)); ap.add_argument('--carry', default=None, help='CARRY_<H-1>.tsv')
    a = ap.parse_args(argv); t0 = time.time()
    try:
        ks = [k for k in a.kinds.split(',') if k]
        if not ks or [k for k in ks if k not in KINDS]:
            raise Refusal('BAD_KINDS', '%s (kinds are %s)' % (a.kinds, ','.join(KINDS)))
        ks = [k for k in KINDS if k in ks]
        coins = None
        if a.coins is not None:
            coins = list(dict.fromkeys(x for x in a.coins.split(',') if x))
            if not coins or [x for x in coins if not re.match(r'^[A-Z0-9]{2,30}$', x)]:
                raise Refusal('BAD_COINS', a.coins)
        man, nc = convert(a.H, a.root, a.out, coins, ks, a.carry)
    except Refusal as e:
        print('REFUSED %s %s' % (e.code, e.detail)); sys.stdout.flush()
        return 2
    print('CONVERT %s: %d files, %d rows, %d dropped (price 0 and amount 0), %d kind-coins with no rows, %d carry lines, %.1f s' % (
        a.H, sum(1 for r in man if r[2] != '-'), sum(int(r[3]) for r in man), sum(int(r[4]) for r in man), sum(1 for r in man if r[2] == '-'),
        nc, time.time() - t0))
    for r in man:
        print('\t'.join(r))
    return 0


if __name__ == '__main__':
    sys.exit(main())
