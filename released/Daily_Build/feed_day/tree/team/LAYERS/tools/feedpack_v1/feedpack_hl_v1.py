#!/usr/bin/env python3
"""feedpack_hl_v1.py (LAYERS, 27 Oct 2026; the owner: the daily build from OUR feed). TEST.
The Hyperliquid derivative ticker of day D from the feed's sealed hl_ctx hours (activeAssetCtx), as the Seller file the home reader
prod_reader_hl_derivative_ticker_v1 reads (SOURCE_SPEC_hl_derivative_ticker_V1: one row each time one of the four values changes: funding,
open interest, oracle (index_price), mark; timestamp = local_timestamp = the arrival (the message has no time); funding_timestamp,
predicted_funding_rate and last_price empty; the symbol inside = the file's coin in capitals), then THE READER'S OWN build_pack makes the pack
(so every rule of a row is the reader's). The day is the day BY ARRIVAL (a Seller day file): D-1's hour 23 rows received in D, D's hour 23
rows received after D left out; rows in receipt order (recv_wall_ns, then arrival_seq: arrival_seq restarts with the recorder).
Numbers: the shortest decimal of the feed's value as a double (dec_hl: the recorder kept some Hyperliquid values as a double's full
expansion, 728887421.6000000238), plain, no trailing zeros.
  python3 -B feedpack_hl_v1.py <D> --feed <feed_v2 root> --out <folder> --home-code <L0 home code dir> [--coins AAVE,kPEPE]
  -> <out>/hl_store/derivative_ticker_<COIN>_<YYYY-MM-DD>.csv.gz and <out>/hl_derivative_ticker_v1/<COIN>/<D>_<src>_<module>.npz"""
import argparse, calendar, datetime, gzip, hashlib, importlib.util, os, sys, time
import numpy as np

THIS = os.path.abspath(__file__)
MODULE_SHA16 = hashlib.sha256(open(THIS, 'rb').read()).hexdigest()[:16]
HEADER = 'exchange,symbol,timestamp,local_timestamp,funding_timestamp,funding_rate,predicted_funding_rate,open_interest,last_price,index_price,mark_price'
VALS = (('funding_m', 'funding_e'), ('oi_m', 'oi_e'), ('oracle_m', 'oracle_e'), ('mark_m', 'mark_e'))
COLS = ['symbol', 'funding_m', 'funding_e', 'oi_m', 'oi_e', 'oracle_m', 'oracle_e', 'mark_m', 'mark_e', 'recv_wall_ns', 'arrival_seq']


def reader(code):
    p = os.path.join(code, 'prod_reader_hl_derivative_ticker_v1.py')
    if code not in sys.path:
        sys.path.insert(0, code)
    s = importlib.util.spec_from_file_location('prod_reader_hl_derivative_ticker_v1', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m, hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def dec(m, e):
    """the exact plain decimal text of m x 10^e, no trailing zeros ('' for a missing value)"""
    if m is None or e is None:
        return ''
    m, e = int(m), int(e)
    if e >= 0:
        return str(m * 10 ** e)
    neg = m < 0; s = str(abs(m)).rjust(-e + 1, '0'); ip, fp = s[:e], s[e:]
    fp = fp.rstrip('0'); t = ip + ('.' + fp if fp else '')
    return ('-' if neg and t.strip('0.') else '') + t


def dec_hl(m, e):
    """the value as Hyperliquid sent it: the shortest decimal that gives the same double (the recorder kept some values as the double's
    full expansion, e.g. STRK open interest 728887421.6000000238 for 728887421.6, which no Seller file holds and the reader refuses)"""
    if m is None or e is None:
        return ''
    from decimal import Decimal
    f = float(Decimal(int(m)).scaleb(int(e)))
    t = np.format_float_positional(f, unique=True, trim='-')
    return '0' if t in ('-0', '0') else t


NH = 24   # part day (--upto HH): hours 00..HH-1, rows received before D + HH h


def arrival_hours(feed, D, stream='hl_ctx'):
    """[(path, lo_ns or None, hi_ns or None)]: D-1's hour 23 (rows received in D) if sealed, D's 24 hours (hour 23 without rows received after D)"""
    d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 10 ** 9; d1 = d0 + 86400 * 10 ** 9
    P = (datetime.datetime.strptime(D, '%Y%m%d') - datetime.timedelta(days=1)).strftime('%Y%m%d')

    def sealed(d, H):
        mp = os.path.join(feed, 'sealed', 'day=%s' % d, 'MANIFEST.tsv'); rel = 'day=%s/%s/hour=%02d.parquet' % (d, stream, H); p = os.path.join(feed, 'sealed', rel)
        if not (os.path.exists(mp) and os.path.exists(p)):
            return None
        return p if any(l.split('\t')[:1] == [stream] and l.split('\t')[3] == rel for l in open(mp).read().splitlines()[1:]) else None
    out = []; p = sealed(P, 23)
    if p:
        out.append((p, d0, None))
    else:
        print('NOTE: day=%s/%s/hour=23 not sealed: the rows of D-1 received in D are not added' % (P, stream), flush=True)
    if NH != 24:
        d1 = d0 + NH * 3600 * 10 ** 9
    for H in range(NH):
        p = sealed(D, H)
        if not p:
            raise SystemExit('REFUSED: no sealed %s hour %s %02d' % (stream, D, H))
        out.append((p, None, d1 if H == NH - 1 else None))
    return out


def read_day(feed, D, coins=None):
    """{coin: dict of numpy columns in receipt order}"""
    import pyarrow.parquet as pq
    parts = {}
    for p, lo, hi in arrival_hours(feed, D):
        t = pq.read_table(p, columns=COLS); c = {k: t.column(k).to_numpy(zero_copy_only=False) for k in COLS}; del t
        r = c['recv_wall_ns'].astype(np.int64); keep = np.ones(len(r), bool)
        if lo is not None:
            keep &= r >= lo
        if hi is not None:
            keep &= r < hi
        sym = c['symbol'][keep]
        for s in np.unique(sym):
            if coins and s not in coins:
                continue
            m = keep.copy(); m[keep] = sym == s
            parts.setdefault(s, []).append({k: v[m] for k, v in c.items() if k != 'symbol'})
    out = {}
    for s, ps in parts.items():
        d = {k: np.concatenate([q[k] for q in ps]) for k in ps[0]}
        o = np.lexsort((np.nan_to_num(d['arrival_seq'].astype(np.float64), nan=-1.0), d['recv_wall_ns'].astype(np.int64)))
        out[s] = {k: v[o] for k, v in d.items()}
    return out


def rows_of(coin, d):
    """the Seller rows of one coin: a row each time (funding, open interest, oracle, mark) changes, the first row of the day always"""
    n = len(d['recv_wall_ns']); out = []; last = None
    if n == 0:
        return out
    ch = np.zeros(n, bool); ch[0] = True                                               # candidates: a raw (mantissa, power) changed
    for m, e in VALS:
        for k in (m, e):
            x = np.nan_to_num(d[k].astype(np.float64), nan=-1e300); ch[1:] |= x[1:] != x[:-1]
    for i in np.flatnonzero(ch):                                                       # the rule on the exact values (one value, two spellings: no row)
        v = tuple(dec_hl(None if _na(d[m][i]) else d[m][i], None if _na(d[e][i]) else d[e][i]) for m, e in VALS)
        if v == last:
            continue
        last = v; a = int(d['recv_wall_ns'][i]) // 1000
        out.append('hyperliquid,%s,%d,%d,,%s,,%s,,%s,%s' % (coin.upper(), a, a, v[0], v[1], v[2], v[3]))
    return out


def _na(x):
    return x is None or (isinstance(x, float) and x != x)


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('D'); ap.add_argument('--feed', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--home-code', required=True); ap.add_argument('--coins', default=None); ap.add_argument('--upto', type=int); a = ap.parse_args(argv)
    global NH
    if a.upto is not None:
        if not 1 <= a.upto <= 23:
            raise SystemExit('REFUSED: --upto must be 1..23')
        NH = a.upto
    R, rsha = reader(a.home_code); t0 = time.time()
    coins = set(a.coins.split(',')) if a.coins else None
    day = read_day(a.feed, a.D, coins); t1 = time.time()
    store = os.path.join(a.out, 'hl_store'); packs = os.path.join(a.out, R.PACKDIR); os.makedirs(store, exist_ok=True)
    ymd = '%s-%s-%s' % (a.D[:4], a.D[4:6], a.D[6:]); n_rows = 0
    for coin in sorted(day):
        rows = rows_of(coin, day[coin]); n_rows += len(rows)
        p = R.path_of(store, coin, a.D)
        if os.path.exists(p):
            raise SystemExit('REFUSED: %s is there (never written over)' % p)
        with open(p + '.tmp', 'xb') as f:
            f.write(gzip.compress(('\n'.join([HEADER] + rows) + '\n').encode(), compresslevel=1, mtime=0))
        os.rename(p + '.tmp', p)
        out, meta = R.build_pack(coin, a.D, store, packs)
        if out is None:
            raise SystemExit('REFUSED: the reader made no pack of %s (%s)' % (coin, meta.get('status')))
        if coins:
            print('PACK %s %s rows %d status %s bad %d same %d' % (coin, a.D, meta['rows'], meta['status'], meta.get('bad', 0), meta.get('same', 0)))
    print('FEEDPACK hl %s: %d coins, %d rows; read %.1f s, total %.1f s; module %s reader %s' % (a.D, len(day), n_rows, t1 - t0, time.time() - t0, MODULE_SHA16, rsha))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
