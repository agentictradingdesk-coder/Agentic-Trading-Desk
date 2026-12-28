#!/usr/bin/env python3
"""year_manifests_v1.py (ARCH, 10 Oct 2026, PAPER F258; the owner 07:5xZ: "All 52 coins need to have the full year of history and
also we have the data gaps that SRC named ... download the other exchanges history regarding liquidations and other streams ... We
need to prepare jobs to do that"). READ ONLY, but for its own output files (opened 'x', never written over). NO DOWNLOAD.
Builds seller_pull_v5 manifests (CSV: day,exchange,stream,symbol,coin,why) for the year roster (ROSTER_YEAR_V1, 52 coins), from
--a to --b inclusive, each row inside its symbol's Seller window (the exchange details' availableSince .. availableTo; a symbol not
listed there: NO_SYMBOL, no rows), oldest day first:
  Y1  binance-futures (the coin's binance_symbol: trades, quotes, book_ticker, book_snapshot_25, derivative_ticker, liquidations; the
      USDC liquidations symbol when the --template manifest names one for the coin) and hyperliquid derivative_ticker (hl_symbol):
      ONLY the files the store lacks (<store>/<exchange>/<stream>_<SYMBOL>_<YYYY-MM-DD>.csv.gz missing or 0 bytes) and the ledger
      does not mark NOSUCH (Seller has no such file). A FAIL row of the ledger is asked again.
  Y2  bybit and okex-swap liquidations; Y3 bybit and okex-swap derivative_ticker (the symbol from SRC's COVERAGE_V1.tsv; a coin it
      lacks: the rule <COIN>USDT / <COIN>-USDT-SWAP, basis 'rule'); files already on the store left out.
Sizes: per row the mean bytes of the ledger's OK rows of the same (exchange, stream, symbol), else of the same (exchange, stream),
else the binance-futures mean of the same stream and coin (basis 'proxy'), else unknown (0, basis 'none').
Out (in --out): MANIFEST_Y1_<tag>.csv, MANIFEST_Y2_<tag>.csv, MANIFEST_Y3_<tag>.csv, SUMMARY_<tag>.tsv (manifest, coin, exchange,
stream, symbol, rows, first_day, last_day, est_bytes, basis, note) and one stdout line per manifest. rc 0, or 2 on a bad input.
Usage: year_manifests_v1.py --year-roster Y --coverage C --details-dir D --template M --store S --ledger LG --a YYYY-MM-DD
       --b YYYY-MM-DD --out DIR --tag TAG"""
import argparse, csv, datetime, json, os, sys

BF = ('trades', 'quotes', 'book_ticker', 'book_snapshot_25', 'derivative_ticker', 'liquidations')
VENUES = ('bybit', 'okex-swap')
RULE = {'bybit': lambda c: c + 'USDT', 'okex-swap': lambda c: c + '-USDT-SWAP'}
HEAD = 'day,exchange,stream,symbol,coin,why\n'


def d(s):
    return datetime.date(int(s[:4]), int(s[5:7]), int(s[8:10]))


def days(a, b):
    out, x = [], a
    while x <= b:
        out.append(x); x += datetime.timedelta(days=1)
    return out


def rows_tsv(p):
    return list(csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t'))


def details(dirp, ex):
    """{SYMBOL_UPPER: (id, first_day, last_day or None)} from D_<ex>.json"""
    p = os.path.join(dirp, 'D_%s.json' % ex)
    if not os.path.exists(p):
        return {}
    out = {}
    for s in json.load(open(p)).get('availableSymbols') or []:
        sid = s.get('id') or ''
        since = (s.get('availableSince') or '')[:10]
        to = s.get('availableTo') or ''
        last = None
        if to:
            t = datetime.datetime.strptime(to[:19], '%Y-%m-%dT%H:%M:%S')
            last = (t - datetime.timedelta(microseconds=1)).date()
        out[sid.upper()] = (sid, d(since) if since else None, last)
    return out


def ledger(p):
    """(nosuch set, ok bytes {(ex, st, SYM): [bytes]})"""
    nos, okb = set(), {}
    if p and os.path.exists(p):
        for r in csv.DictReader(open(p)):
            k = ((r.get('day') or '').strip(), (r.get('exchange') or '').strip(), (r.get('stream') or '').strip(), (r.get('symbol') or '').strip().upper())
            st = (r.get('status') or '').strip().upper()
            if st == 'NOSUCH':
                nos.add(k)
            elif st == 'OK':
                try:
                    okb.setdefault(k[1:], []).append(int(r.get('bytes') or 0))
                except ValueError:
                    pass
    return nos, okb


def template_usdc(p):
    """{coin: USDC liquidations symbol} from a pull manifest (the second liquidations symbol of a coin)"""
    out = {}
    if not p or not os.path.exists(p):
        return out
    for r in csv.DictReader(l for l in open(p) if not l.startswith('#')):
        if r.get('exchange') == 'binance-futures' and r.get('stream') == 'liquidations' and (r.get('symbol') or '').upper().endswith('USDC'):
            out[r.get('coin')] = r['symbol'].upper()
    return out


def mean(v):
    return sum(v) / len(v) if v else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ('year-roster', 'coverage', 'details-dir', 'template', 'store', 'ledger', 'a', 'b', 'out', 'tag'):
        ap.add_argument('--' + k, required=True)
    a = ap.parse_args(argv)
    A, B = d(a.a), d(a.b)
    if B < A:
        print('BAD RANGE', a.a, a.b); return 2
    Y = rows_tsv(a.year_roster)
    if not Y or 'coin' not in Y[0] or 'binance_symbol' not in Y[0]:
        print('BAD YEAR ROSTER', a.year_roster); return 2
    cov = {}
    for r in rows_tsv(a.coverage):
        cov[(r.get('coin'), r.get('venue'))] = (r.get('symbol') or '').strip()
    DT = {ex: details(a.details_dir, ex) for ex in ('binance-futures', 'hyperliquid') + VENUES}
    NOS, OKB = ledger(a.ledger)
    USDC = template_usdc(a.template)
    os.makedirs(a.out, exist_ok=True)
    man = {m: [] for m in ('Y1', 'Y2', 'Y3')}
    summ = []

    def want(m, coin, ex, st, sym, check_store):
        """rows of one (coin, exchange, stream, symbol) inside its Seller window"""
        info = DT[ex].get(sym.upper())
        if info is None:
            summ.append((m, coin, ex, st, sym, 0, '', '', 0, 'none', 'NO_SYMBOL on Seller (exchange details)')); return
        sid, since, last = info
        osym = sid.upper() if ex == 'binance-futures' else sid   # our store's names: binance upper case, the others as Seller lists them
        lo = max(A, since) if since else A
        hi = min(B, last) if last else B
        n, first, lastd, nos_n, have_n = 0, '', '', 0, 0
        for x in days(lo, hi):
            ds = x.isoformat()
            if (ds, ex, st, osym.upper()) in NOS:
                nos_n += 1; continue
            p = os.path.join(a.store, ex, '%s_%s_%s.csv.gz' % (st, osym, ds))
            if check_store:
                try:
                    if os.path.getsize(p) > 0:
                        have_n += 1; continue
                except OSError:
                    pass
            man[m].append((ds, ex, st, osym, coin, '%s year' % m)); n += 1
            first = first or ds; lastd = ds
        mb = OKB.get((ex, st, osym.upper()))
        basis = 'symbol'
        if not mb:
            mb = [v for (e2, s2, _), vv in OKB.items() if e2 == ex and s2 == st for v in vv]; basis = 'stream'
        if not mb:
            bsym = (YB.get(coin) or '').upper()
            mb = OKB.get(('binance-futures', st, bsym)); basis = 'proxy'
        if not mb:
            mb = []; basis = 'none'
        note = 'window %s..%s; on store %d; NOSUCH %d%s' % (lo, hi, have_n, nos_n, '' if lo <= hi else ' (window outside the range)')
        summ.append((m, coin, ex, st, osym, n, first, lastd, int(mean(mb) * n), basis, note))

    YB = {r['coin']: r.get('binance_symbol') or '' for r in Y}
    for r in Y:
        coin = r['coin']; bs = (r.get('binance_symbol') or '').strip(); hs = (r.get('hl_symbol') or '').strip()
        if bs:
            for st in BF:
                want('Y1', coin, 'binance-futures', st, bs, True)
            if coin in USDC:
                want('Y1', coin, 'binance-futures', 'liquidations', USDC[coin], True)
        if hs:
            want('Y1', coin, 'hyperliquid', 'derivative_ticker', hs, True)
        for ex in VENUES:
            s = cov.get((coin, ex))
            if s is None:
                s = RULE[ex](coin); src = 'rule'
            else:
                src = 'coverage'
            if not s:
                for m, st in (('Y2', 'liquidations'), ('Y3', 'derivative_ticker')):
                    summ.append((m, coin, ex, st, '', 0, '', '', 0, 'none', 'NO_SYMBOL in SRC coverage (%s)' % src))
                continue
            for m, st in (('Y2', 'liquidations'), ('Y3', 'derivative_ticker')):
                k = len(summ); want(m, coin, ex, st, s, True)
                if src == 'rule' and len(summ) > k:
                    x = summ[k]; summ[k] = x[:10] + (x[10] + '; symbol by rule',)
    tot = {}
    for m, rows in man.items():
        rows.sort()
        p = os.path.join(a.out, 'MANIFEST_%s_%s.csv' % (m, a.tag))
        with open(p, 'x') as f:
            f.write('# MANIFEST %s %s (year_manifests_v1.py, ARCH): %s to %s, the year roster %s; NOTHING DOWNLOADED; a pull needs the owner\'s yes\n'
                    % (m, a.tag, A, B, os.path.basename(a.year_roster)))
            f.write(HEAD)
            for x in rows:
                f.write(','.join(x) + '\n')
        tot[m] = (len(rows), len({x[4] for x in rows}), sum(s[8] for s in summ if s[0] == m))
    with open(os.path.join(a.out, 'SUMMARY_%s.tsv' % a.tag), 'x') as f:
        f.write('manifest\tcoin\texchange\tstream\tsymbol\trows\tfirst_day\tlast_day\test_bytes\tbasis\tnote\n')
        for s in summ:
            f.write('\t'.join(str(v) for v in s) + '\n')
    for m in ('Y1', 'Y2', 'Y3'):
        n, c, b = tot[m]
        nosym = sum(1 for s in summ if s[0] == m and s[10].startswith('NO_SYMBOL'))
        print('MANIFEST %s %s: %d rows, %d coins, est %.2f GB, NO_SYMBOL %d' % (m, a.tag, n, c, b / 1e9, nosym), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
