#!/usr/bin/env python3
"""feedunion_v2.py (LAYERS, 27 Oct 2026, evening; the owner: the daily that reads OUR feed and builds the day for all producers) = feedunion_v1.py
(e5f304410ac0c4ad) with ONE addition, --roster <ROSTER_<monday>.csv>: a roster coin our feed did not record that day gets the Seller HEADER-ONLY
file of every Binance kind (trades, book_ticker, liquidations USDT, derivative_ticker, book_snapshot_25, quotes): the day's files are all there
(the raw roll and its check), the readers see an EMPTY day for it (no data, honestly), and NOT_RECORDED_<D>.tsv names each. v1 follows.
feedunion_v1.py (LAYERS, 27 Oct 2026; the owner 18:4xZ: choice B, measured 7.1 s for the busiest hour). TEST.
OUR FEED AS A SELLER ROOT: the sealed Parquet hours of day D written as the Seller day files every reader already reads (layer 0's home
readers, X1's own readers, the raw roll), so the day command runs unchanged with its Seller root pointed here. Nothing is shimmed.
  <out>/binance-futures/<kind>_<SYMBOL>_<YYYY-MM-DD>.csv.gz   kind: trades, book_ticker, liquidations (this tool, hour by hour),
       derivative_ticker (feedpack_derivative_ticker_v1's day text), book_snapshot_25 and quotes (feedbook_v1's csv, --book dirs)
  <out>/hyperliquid/derivative_ticker_<COIN>_<YYYY-MM-DD>.csv.gz  (feedpack_hl_v1's text, --hl dir)
  <out>/UNION_<D>_<D>.tsv   the receipt (venue, name, root, bytes, mtime_ns), written LAST (its presence = the day is complete)
THE HOUR CHUNKS (the hourly build's unit): chunk H of D = the rows RECEIVED in hour H (recv_wall_ns in [H, H+1)): those of the sealed hour
  H-1 (D-1's 23 for H 00) received in H, and those of hour H received before H+1 ends; so the day = the rows received in D (a Seller day
  file is by arrival), and D's hour-23 rows received after D are D+1's. Rows in receipt order (recv_wall_ns, then arrival_seq: arrival_seq
  restarts with the recorder). A chunk is one gzip member per symbol (no header): <out>/chunks/<D>/<HH>/<kind>_<SYMBOL>.gz (v2: per day). THE DAY FILE =
  a header member + the chunks 00..23 in order (gzip members concatenated: one valid gzip file, read whole by every reader).
TEXT (Seller' columns; numbers as Seller writes them: the exact decimal, no trailing zeros, no '.' for a whole number):
  trades       timestamp T x 1000, local_timestamp recv_wall_ns // 1000, id t, side 'sell' when m (buyer is maker) else 'buy', price p,
               amount q; a row with price 0 AND amount 0 (not a trade) is dropped.
  book_ticker  timestamp E x 1000 (the reader's spec Q-N1), ask_amount A, ask_price a, bid_price b, bid_amount B.
  liquidations timestamp T x 1000, id empty, side S lower case, price p, amount q; the coins' USDT and USDC contracts only; every coin's
               USDT file is written (a header alone when no row, as Seller), a USDC file only when it has a row.
COINS: the USDT symbols of D's trade hours (the recorder's coins). --union <real Seller union root>: a file of D there whose symbol our feed
  did not record is LINKED (HYBRID, listed in HYBRID_<D>.txt).
  python3 -B feedunion_v1.py <D> --feed <feed_v2 root> --out <new folder> [--workers 4] [--book <feedbook out>[,<more>]] [--hl <feedpack_hl out>]
          [--derivative --home-code <L0 home code>] [--union <root>] [--coins BTC,ETH] [--hours 00-23]"""
import argparse, calendar, datetime, gzip, hashlib, os, shutil, sys, time, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np

THIS = os.path.abspath(__file__)
MODULE_SHA16 = hashlib.sha256(open(THIS, 'rb').read()).hexdigest()[:16]
EX = 'binance-futures'; HOUR = 3600 * 10 ** 9
HEAD = {'trades': 'exchange,symbol,timestamp,local_timestamp,id,side,price,amount',
        'book_ticker': 'exchange,symbol,timestamp,local_timestamp,ask_amount,ask_price,bid_price,bid_amount',
        'liquidations': 'exchange,symbol,timestamp,local_timestamp,id,side,price,amount',
        'derivative_ticker': 'exchange,symbol,timestamp,local_timestamp,funding_timestamp,funding_rate,predicted_funding_rate,open_interest,last_price,index_price,mark_price',
        'quotes': 'exchange,symbol,timestamp,local_timestamp,ask_amount,ask_price,bid_price,bid_amount'}
ROSTER_KINDS = ('trades', 'book_ticker', 'liquidations', 'derivative_ticker', 'book_snapshot_25', 'quotes')


def book25_header():
    """Seller' book_snapshot_25 header: exchange, symbol, timestamp, local_timestamp, then per level i: asks[i].price, asks[i].amount,
    bids[i].price, bids[i].amount (checked against Seller' BTCUSDT 26 Oct file)"""
    return ','.join(['exchange', 'symbol', 'timestamp', 'local_timestamp'] + ['%s[%d].%s' % (sd, i, f) for i in range(25) for sd in ('asks', 'bids') for f in ('price', 'amount')])


def roster_symbols(path):
    """the binance_symbol column of a ROSTER csv ('#' lines skipped)"""
    import csv
    rows = [l for l in open(path).read().splitlines() if l and not l.startswith('#')]
    return [r['binance_symbol'] for r in csv.DictReader(rows)]
STREAM = {'trades': 'trade', 'book_ticker': 'bookTicker', 'liquidations': 'forceOrder'}
COLS = {'trades': ['t', 'p_m', 'p_e', 'q_m', 'q_e', 'T', 'm'], 'book_ticker': ['A_m', 'A_e', 'a_m', 'a_e', 'b_m', 'b_e', 'B_m', 'B_e', 'E'],
        'liquidations': ['S', 'p_m', 'p_e', 'q_m', 'q_e', 'T']}


def d0_ns(D):
    return calendar.timegm(time.strptime(D, '%Y%m%d')) * 10 ** 9


def prev_day(D):
    return (datetime.datetime.strptime(D, '%Y%m%d') - datetime.timedelta(days=1)).strftime('%Y%m%d')


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def sealed(feed, D, stream, H):
    """the path of a sealed hour (in its day's MANIFEST), else None"""
    mp = os.path.join(feed, 'sealed', 'day=%s' % D, 'MANIFEST.tsv'); rel = 'day=%s/%s/hour=%02d.parquet' % (D, stream, H)
    p = os.path.join(feed, 'sealed', rel)
    if not (os.path.exists(mp) and os.path.exists(p)):
        return None
    for l in open(mp).read().splitlines()[1:]:
        c = l.split('\t')
        if len(c) > 3 and c[0] == stream and c[3] == rel:
            return p
    return None


def num_txt(m, e):
    """exact decimal text of m x 10^e per row (pyarrow int arrays), as Seller writes it: no trailing zeros, no '.' for a whole number"""
    import pyarrow as pa, pyarrow.compute as pc
    m = m.cast(pa.int64()); e = e.cast(pa.int64())
    if len(m) == 0:
        return pa.array([], pa.string())
    s = max(-int(pc.min(e).as_py()), 0)                                                # the finest scale of the column
    mm = pc.multiply(m, pc.power(pa.scalar(10, pa.int64()), pc.add(e, s)))           # m x 10^(e + s): the value x 10^s, exact
    if s == 0:
        return mm.cast(pa.string())
    q = 10 ** s; neg = pc.less(mm, 0); a = pc.abs(mm); ip = pc.divide(a, q); fp = pc.subtract(a, pc.multiply(ip, q))
    frac = pc.utf8_rtrim(pc.utf8_lpad(fp.cast(pa.string()), s, '0'), '0')
    t = pc.if_else(pc.equal(fp, 0), ip.cast(pa.string()), pc.binary_join_element_wise(ip.cast(pa.string()), frac, '.'))
    if pc.any(neg).as_py():
        t = pc.if_else(neg, pc.binary_join_element_wise(pa.scalar('-'), t, ''), t)
    return t


def read_window(path, sym, cols, lo, hi):
    """the rows of one symbol of a sealed hour file received in [lo, hi) (lo/hi None: open)"""
    import pyarrow.parquet as pq, pyarrow.compute as pc
    t = pq.read_table(path, columns=cols + ['recv_wall_ns', 'arrival_seq'], filters=[('symbol', '=', sym)])
    r = t.column('recv_wall_ns'); k = None
    if lo is not None:
        k = pc.greater_equal(r, lo)
    if hi is not None:
        k2 = pc.less(r, hi); k = k2 if k is None else pc.and_(k, k2)
    return t if k is None else t.filter(k)


def chunk_table(kind, t, sym):
    """the Seller rows (an arrow table, Seller' columns) of one kind's rows, in receipt order"""
    import pyarrow as pa, pyarrow.compute as pc
    seq = t.column('arrival_seq').fill_null(-1)
    o = np.lexsort((seq.to_numpy(zero_copy_only=False), t.column('recv_wall_ns').to_numpy())); t = t.take(pa.array(o))
    if kind == 'trades':                                                               # price 0 AND amount 0: not a trade
        t = t.filter(pc.invert(pc.and_(pc.equal(t.column('p_m'), 0), pc.equal(t.column('q_m'), 0))))
    n = t.num_rows; loc = pc.divide(t.column('recv_wall_ns'), 1000)
    ex = pa.array([EX] * n); sy = pa.array([sym] * n)
    if kind == 'trades':
        return pa.table({'exchange': ex, 'symbol': sy, 'timestamp': pc.multiply(t.column('T'), 1000), 'local_timestamp': loc, 'id': t.column('t'),
                         'side': pc.if_else(t.column('m'), 'sell', 'buy'), 'price': num_txt(t.column('p_m'), t.column('p_e')),
                         'amount': num_txt(t.column('q_m'), t.column('q_e'))})
    if kind == 'book_ticker':
        return pa.table({'exchange': ex, 'symbol': sy, 'timestamp': pc.multiply(t.column('E'), 1000), 'local_timestamp': loc,
                         'ask_amount': num_txt(t.column('A_m'), t.column('A_e')), 'ask_price': num_txt(t.column('a_m'), t.column('a_e')),
                         'bid_price': num_txt(t.column('b_m'), t.column('b_e')), 'bid_amount': num_txt(t.column('B_m'), t.column('B_e'))})
    return pa.table({'exchange': ex, 'symbol': sy, 'timestamp': pc.multiply(t.column('T'), 1000), 'local_timestamp': loc,
                     'id': pa.array([''] * n), 'side': pc.utf8_lower(t.column('S')),
                     'price': num_txt(t.column('p_m'), t.column('p_e')), 'amount': num_txt(t.column('q_m'), t.column('q_e'))})


def csv_member(tab, header=None):
    """one gzip member of the table's rows as Seller text (no quotes; the header line only when given)"""
    import pyarrow as pa, pyarrow.csv as pcsv
    buf = pa.BufferOutputStream()
    if tab is not None and tab.num_rows:
        pcsv.write_csv(tab, buf, pcsv.WriteOptions(include_header=False, quoting_style='none'))
    raw = ((header + '\n').encode() if header else b'') + buf.getvalue().to_pybytes()
    z = zlib.compressobj(1, zlib.DEFLATED, 31)
    return z.compress(raw) + z.flush()


def one_chunk(a):
    """(kind, D, H, sym, feed, out) -> (kind, H, sym, rows): chunk H of one symbol, written to <out>/chunks/<HH>/<kind>_<sym>.gz"""
    import pyarrow as pa
    kind, D, H, sym, feed, out = a; st = STREAM[kind]; d0 = d0_ns(D); hs = d0 + H * HOUR; he = hs + HOUR
    src = [(sealed(feed, prev_day(D), st, 23) if H == 0 else sealed(feed, D, st, H - 1), hs, None), (sealed(feed, D, st, H), None, he)]
    if src[1][0] is None:
        raise SystemExit('REFUSED: %s hour %s %02d is not sealed' % (st, D, H))
    parts = [read_window(p, sym, COLS[kind], lo, hi) for p, lo, hi in src if p]
    t = pa.concat_tables(parts); tab = chunk_table(kind, t, sym)
    if tab.num_rows == 0:
        return kind, H, sym, 0
    p = os.path.join(out, 'chunks', D, '%02d' % H, '%s_%s.gz' % (kind, sym)); os.makedirs(os.path.dirname(p), exist_ok=True)   # v2: per day (a root that keeps many days)
    with open(p + '.tmp', 'xb') as f:
        f.write(csv_member(tab))
    os.rename(p + '.tmp', p)
    return kind, H, sym, tab.num_rows


NH = 24   # part day (--upto HH): only the hours 00..HH-1 (rows received before D + HH h); 24 = the whole day (the nightly)


def coins_of(feed, D):
    import pyarrow.parquet as pq
    s = set()
    for H in range(NH):
        p = sealed(feed, D, 'trade', H)
        if p:
            s |= set(pq.read_table(p, columns=['symbol']).column(0).to_pylist())
    return sorted(x for x in s if x.endswith('USDT'))


def liq_symbols(feed, D, usdt):
    """our coins' USDT and USDC contracts that have a forceOrder row in D (and D-1's hour 23)"""
    import pyarrow.parquet as pq
    want = set(usdt) | set(x[:-4] + 'USDC' for x in usdt); s = set()
    for p in [sealed(feed, prev_day(D), 'forceOrder', 23)] + [sealed(feed, D, 'forceOrder', H) for H in range(NH)]:
        if p:
            s |= set(pq.read_table(p, columns=['symbol']).column(0).to_pylist()) & want
    return sorted(s)


def join_day(out, D, kind, sym, hours, header_only=False):
    """header member + the chunks of the hours in order -> <out>/binance-futures/<kind>_<sym>_<YYYY-MM-DD>.csv.gz (new file); rows not counted"""
    p = os.path.join(out, EX, '%s_%s_%s.csv.gz' % (kind, sym, ymd(D)))
    if os.path.exists(p):
        raise SystemExit('REFUSED: %s is there (never written over)' % p)
    with open(p + '.tmp', 'xb') as f:
        f.write(csv_member(None, HEAD[kind]))
        for H in hours:
            c = os.path.join(out, 'chunks', D, '%02d' % H, '%s_%s.gz' % (kind, sym))
            if os.path.exists(c):
                with open(c, 'rb') as g:
                    shutil.copyfileobj(g, f)
    os.rename(p + '.tmp', p)
    return p


def place(src, dst):
    """a file made by another tool into the root: a hard link when it can, else a copy (never over a file)"""
    if os.path.exists(dst):
        raise SystemExit('REFUSED: %s is there' % dst)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--feed', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=4); ap.add_argument('--book', default=''); ap.add_argument('--hl'); ap.add_argument('--derivative', action='store_true')
    ap.add_argument('--home-code'); ap.add_argument('--union'); ap.add_argument('--coins'); ap.add_argument('--hours', default='00-23'); ap.add_argument('--roster'); ap.add_argument('--upto', type=int); a = ap.parse_args(argv)
    global NH
    if a.upto is not None:                                                             # part day: hours 00..upto-1, its own receipt
        if not 1 <= a.upto <= 23 or a.hours != '00-23':
            raise SystemExit('REFUSED: --upto must be 1..23 and is not used with --hours')
        NH = a.upto; a.hours = '00-%02d' % (NH - 1)
        if os.path.exists(os.path.join(a.out, 'PART_UNION_%s_H%02d.tsv' % (a.D, NH))):
            raise SystemExit('REFUSED: the part day %s H%02d is already in %s' % (a.D, NH, a.out))
    D = a.D; t0 = time.time(); h1, h2 = (int(x) for x in a.hours.split('-')); hours = list(range(h1, h2 + 1))
    if os.path.exists(os.path.join(a.out, 'UNION_%s_%s.tsv' % (D, D))):
        raise SystemExit('REFUSED: the day is already complete in %s' % a.out)
    os.makedirs(os.path.join(a.out, EX), exist_ok=True)
    usdt = coins_of(a.feed, D)
    if a.coins:
        usdt = [s for s in usdt if s[:-4] in set(a.coins.split(','))]
    lsy = liq_symbols(a.feed, D, usdt)
    if sealed(a.feed, prev_day(D), 'trade', 23) is None:
        print('NOTE: %s hour 23 not sealed: the rows of D-1 received in D are not in chunk 00' % prev_day(D), flush=True)
    jobs = [(k, D, H, s, a.feed, a.out) for H in hours for k, syms in (('trades', usdt), ('book_ticker', usdt), ('liquidations', lsy)) for s in syms]
    rows = {}
    with ProcessPoolExecutor(a.workers) as ex:
        for k, H, s, n in ex.map(one_chunk, jobs, chunksize=4):
            rows[(k, s)] = rows.get((k, s), 0) + n
    t1 = time.time(); print('CHUNKS %s hours %s: %d jobs, %d rows, %.1f s with %d workers' % (D, a.hours, len(jobs), sum(rows.values()), t1 - t0, a.workers), flush=True)
    if hours != list(range(NH)):
        print('PARTIAL: hours %s only; no day files, no receipt' % a.hours); return 0
    files = 0
    for k, syms in (('trades', usdt), ('book_ticker', usdt)):
        for s in syms:
            join_day(a.out, D, k, s, hours); files += 1
    for s in sorted(set(usdt) | set(lsy)):
        if s.endswith('USDT') or rows.get(('liquidations', s), 0):
            join_day(a.out, D, 'liquidations', s, hours); files += 1
    for d in [x for x in a.book.split(',') if x]:                                     # book_snapshot_25 and quotes: feedbook's csv
        for n in sorted(os.listdir(os.path.join(d, 'csv'))):
            if n.endswith('_%s.csv.gz' % ymd(D)):
                place(os.path.join(d, 'csv', n), os.path.join(a.out, EX, n)); files += 1
    if a.derivative:                                                                   # derivative_ticker: feedpack_derivative_ticker_v1's day text
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(THIS)), 'feedpack_v1')); import feedpack_derivative_ticker_v1 as FD
        FD.NH = NH; CV = FD.converter(); text, _ml, _un = FD.read_day(CV, a.feed, D, set(s[:-4] for s in usdt))
        for s in sorted(text):
            raw, _ = text.pop(s).done(); p = os.path.join(a.out, EX, 'derivative_ticker_%s_%s.csv.gz' % (s, ymd(D)))
            with open(p + '.tmp', 'xb') as f:
                f.write(raw)
            os.rename(p + '.tmp', p); files += 1
    if a.hl:
        os.makedirs(os.path.join(a.out, 'hyperliquid'), exist_ok=True)
        for n in sorted(os.listdir(os.path.join(a.hl, 'hl_store'))):
            if n.endswith('_%s.csv.gz' % ymd(D)):
                place(os.path.join(a.hl, 'hl_store', n), os.path.join(a.out, 'hyperliquid', n)); files += 1
    nr = []
    if a.roster:                                                                       # v2: a roster coin our feed did not record: header-only files
        for s in roster_symbols(a.roster):
            if s in usdt:
                continue
            for k in ROSTER_KINDS:
                p = os.path.join(a.out, EX, '%s_%s_%s.csv.gz' % (k, s, ymd(D)))
                if os.path.exists(p):
                    continue
                with open(p + '.tmp', 'xb') as f:
                    f.write(csv_member(None, book25_header() if k == 'book_snapshot_25' else HEAD[k]))
                os.rename(p + '.tmp', p); nr.append((s, k)); files += 1
        with open(os.path.join(a.out, 'NOT_RECORDED_%s.tsv' % D), 'x') as f:
            f.write('symbol\tkind\tfile\n' + ''.join('%s\t%s\theader only (not recorded by our feed)\n' % x for x in nr))
    hyb = []
    if a.union:                                                                        # HYBRID: D's files of symbols our feed did not record
        rec = set(usdt) | set(lsy) | set(s[:-4] + 'USDC' for s in usdt)
        for v in (EX, 'hyperliquid'):
            vd = os.path.join(a.union, v)
            for n in sorted(os.listdir(vd)) if os.path.isdir(vd) else []:
                if not n.endswith('_%s.csv.gz' % ymd(D)) or os.path.exists(os.path.join(a.out, v, n)):
                    continue
                sym = n[:-len('_%s.csv.gz' % ymd(D))].rsplit('_', 1)[-1]
                if v == EX and sym in rec:
                    continue
                if v == 'hyperliquid' and a.hl is None:
                    continue
                os.makedirs(os.path.join(a.out, v), exist_ok=True); os.symlink(os.path.realpath(os.path.join(vd, n)), os.path.join(a.out, v, n)); hyb.append('%s/%s' % (v, n))
        with open(os.path.join(a.out, 'HYBRID_%s.txt' % D), 'x') as f:
            f.write(''.join(x + '\n' for x in hyb))
    lines = ['venue\tname\troot\tbytes\tmtime_ns']
    for v in (EX, 'hyperliquid'):
        vd = os.path.join(a.out, v)
        for n in sorted(os.listdir(vd)) if os.path.isdir(vd) else []:
            if n.endswith('_%s.csv.gz' % ymd(D)):
                st = os.stat(os.path.join(vd, n)); lines.append('%s\t%s\tfeed\t%d\t%d' % (v, n, st.st_size, st.st_mtime_ns))
    with open(os.path.join(a.out, ('UNION_%s_%s.tsv' % (D, D)) if NH == 24 else ('PART_UNION_%s_H%02d.tsv' % (D, NH))), 'x') as f:
        f.write('\n'.join(lines) + '\n')
    print('FEEDUNION %s: %d files made or placed, %d hybrid links, %d header-only files of %d roster coins not recorded (%s), %d receipt rows; %.1f s; module %s' % (
        D, files, len(hyb), len(nr), len(set(x[0] for x in nr)), ','.join(sorted(set(x[0] for x in nr))) or '-', len(lines) - 1, time.time() - t0, MODULE_SHA16))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
