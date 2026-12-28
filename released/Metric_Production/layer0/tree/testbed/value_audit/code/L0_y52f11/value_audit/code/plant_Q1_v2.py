#!/usr/bin/env python3
"""plant_Q1_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (516e6af50d095646) with the items px and band of
oracle_C13_v3.py (a level and a band of the background trades over a span: see the grammar); nothing else changed. Edition 1: plant_Q1_v1.py (step 3 of C13 minute_price and of the producers built on it). A copy of
plant_A1_v1.py (the A1 planter) that writes the price streams instead of the liquidations: trades, book_ticker and quotes, in the readers'
file forms. THE PLANTER of the edge cases of registers/EDGES_C13_V<n>.tsv: turns the plant of one case into real Tardis files in a new
folder per case (on the SSD scratch, outside every connected folder): a store with trades_<SYM>_<YYYY-MM-DD>.csv.gz (exchange, symbol,
timestamp, local_timestamp, id, side, price, amount), book_ticker_<SYM>_<YYYY-MM-DD>.csv.gz and quotes_<SYM>_<YYYY-MM-DD>.csv.gz
(exchange, symbol, timestamp, local_timestamp, ask_amount, ask_price, bid_price, bid_amount), and a forensics folder with
knowledge/roster/ROSTER_<monday>.csv; it returns the store, the folder, the day, m, the fire and the expected list (file name -> sha16 of
every file written, taken before a 'changed' file is changed). It computes no answer: the answers stay in the EDGES file, the reading in
code/oracle_C13_v<n>.py, which generates the same rows from the same grammar, apart from this file.
THE GRAMMAR, items separated by ';', times in seconds relative to the minute end m, a planted row's arrival = its stamp when not given:
 roster:A,B | roster:none | m:HH:MM                      (D = 2026-08-21, a Friday, roster week 2026-08-17; m = 12:00 unless m:HH:MM)
 | trades:<COIN>:stop:<t>        the coin's trades kept up to m + t
 | trades:<COIN>:gap:<from>:<to> no trade stamped strictly between m + from and m + to
 | trades:<COIN>:thin            the 10 minutes before m emptied but for one trade at m - 20 s
 | trades:<COIN>:ratios:<r,..>   the minutes ending at m: round(r x 200) trades each, evenly spread; D-2 and D-1 at 200 a minute
 | trades:<COIN>:lag:<s> | trades:<COIN>:lagD:<s>   (as plant_A1_v1: every trade received s late; on D only, D-1 and D-2 at 200)
 | trades:<COIN>:none:<D|D-1|D-2>  no trades file that day
 | trade:<id>:<COIN>:<t>:<side>:<price>:<amount>[:<arrival>]   one trade row (id may be empty)
 | book:<id>:<COIN>:<t>:<bid>:<ask>[:<arrival>]  one book_ticker row (amounts 1) | quote:<id>:<COIN>:<t>:<bid>:<ask>[:<arrival>] the same
   in the quotes file
 | px:<COIN>:<from>:<to>:<price>  the coin's background trades stamped in [m + from, m + to] at that price (the last px wins)
 | band:<COIN>:<from>:<to>:<lo>:<hi>  in [m + from, m + to] the background trade at second s of its minute at lo when s mod 3
   is 0, at hi when 1, at its level when 2 (a band minute: high hi, low lo, the close its second 59's level)
 | bookfeed:<COIN>:stop:<t>      the coin's background book_ticker rows kept up to m + t
 | file:<COIN>:<TR|BT|QU>:<D|D-1|D-2>:<none|empty20|changed>  TR trades, BT book_ticker, QU quotes: no file, a 20-byte empty gzip, or
   one more row appended after the expected list is taken
 | day:full                      (a structure case: the whole day is read)
 at (the EDGES column): m, or fire+<s> (a fire s seconds after m, s under 60).
THE BACKGROUND, per roster coin: trades one every whole second of D-2, D-1 and D (60 a minute) at price 100, amount 1, side buy, no id,
each received 50 ms after its stamp; book_ticker and quotes rows one every whole second of D-1 and D, bid 99.95, ask 100.05, amounts 1,
each received 2 ms after its stamp. A trades file holds the rows STAMPED in its day, in stamp order, a background row before a planted
row of the same stamp, planted rows in the order planted; a book_ticker or quotes file holds the rows RECEIVED in its day (Tardis's book
files read as cut by arrival, SOURCE_SPEC_book_ticker_V2 F4), in arrival order, then stamp, a background row before a planted row,
planted rows in the order planted. gzip headers carry mtime 0 and background files are made once in a cache and hard-linked: the same
plant gives the same bytes. Usage: import plant_Q1_v1 as PL; PL.plant(case_row, root, cache) (prove_<P>_v<n>.py)."""
import csv, datetime, gzip, hashlib, io, os
from decimal import Decimal
US = 1_000_000; MIN = 60 * US; DAYUS = 86_400 * US
DAY = '20260821'
TR_HDR = ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount']
BK_HDR = ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'ask_amount', 'ask_price', 'bid_price', 'bid_amount']
KIND = {'TR': 'trades', 'BT': 'book_ticker', 'QU': 'quotes'}


def d0_of(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def name(stream, sym, D):
    return '%s_%s_%s-%s-%s.csv.gz' % (stream, sym, D[:4], D[4:6], D[6:])


def sec(s):
    return int((Decimal(s) * US).to_integral_value())


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def write(p, hdr, rows):
    with open(p, 'xb') as raw:
        with gzip.GzipFile(fileobj=raw, mode='wb', mtime=0, filename='') as gz:
            with io.TextIOWrapper(gz, newline='') as f:
                w = csv.writer(f); w.writerow(hdr); w.writerows(rows)


def parse(plant):
    P = dict(roster=None, m='12:00', trades={}, trade=[], book=[], quote=[], bookfeed={}, files={}, full=False, px=[], band=[])
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        if f[0] == 'roster':
            P['roster'] = [] if f[1] == 'none' else f[1].split(',')
        elif f[0] == 'm':
            P['m'] = f[1] + ':' + f[2]
        elif f[0] == 'trades':
            P['trades'][f[1]] = (f[2], ':'.join(f[3:]))
        elif f[0] == 'trade':
            P['trade'].append(dict(id=f[1], coin=f[2], t=f[3], side=f[4], price=f[5], amount=f[6], arr=f[7] if len(f) > 7 and f[7] != '' else f[3]))
        elif f[0] in ('book', 'quote'):
            P[f[0]].append(dict(id=f[1], coin=f[2], t=f[3], bid=f[4], ask=f[5], arr=f[6] if len(f) > 6 and f[6] != '' else f[3]))
        elif f[0] == 'px':
            P['px'].append((f[1], f[2], f[3], f[4]))
        elif f[0] == 'band':
            P['band'].append((f[1], f[2], f[3], f[4], f[5]))
        elif f[0] == 'bookfeed':
            P['bookfeed'][f[1]] = f[3]
        elif f[0] == 'file':
            P['files'][(f[1], f[2], f[3])] = f[4]
        elif f[0] == 'day':
            P['full'] = True
        else:
            raise ValueError('cannot plant %r' % it)
    return P


def trade_times(P, c, d, m):
    """the background stamps of (c, d) as the grammar says, their rate a minute and lag, and whether the plant changed them"""
    how = P['trades'].get(c, ('', '')); a0 = d0_of(d); us = lambda s: m + sec(s)
    rate, lag = 60, 50_000
    if how[0] == 'ratios' and d != DAY:
        rate = 200
    if how[0] == 'lag':
        lag = sec(how[1])
    if how[0] == 'lagD':
        rate, lag = (60, sec(how[1])) if d == DAY else (200, 50_000)
    times = [a0 + k * MIN + (MIN * j) // rate for k in range(1440) for j in range(rate)]; changed = False
    if how[0] == 'stop':
        times = [x for x in times if x <= us(how[1])]; changed = True
    elif how[0] == 'thin':
        times = [x for x in times if not (m - 600 * US <= x < m)] + ([m - 20 * US] if a0 <= m - 20 * US < a0 + DAYUS else []); changed = True
    elif how[0] == 'ratios':
        rs = [float(x) for x in how[1].split(',')]; n = len(rs)
        if any(a0 <= m - (n - i) * MIN < a0 + DAYUS for i in range(n)):
            times = [x for x in times if not (m - n * MIN <= x < m)]; changed = True
            for i, r in enumerate(rs):
                start = m - (n - i) * MIN; k = round(r * 200)
                if a0 <= start < a0 + DAYUS:
                    times += [start + (MIN * j) // k for j in range(k)]
    elif how[0] == 'gap':
        g0, g1 = us(how[1].split(':')[0]), us(how[1].split(':')[1])
        times = [x for x in times if not (g0 < x < g1)]; changed = True
    return sorted(times), rate, lag, changed


def cached(cache, fname, hdr, make):
    """a background file made once in the cache"""
    os.makedirs(cache, exist_ok=True); p = os.path.join(cache, fname)
    if not os.path.exists(p):
        write(p, hdr, make())
    return p


def plant(case, root, cache=None):
    """one EDGES row (a dict) -> files under root/<case>; returns where they are, the points to read and the expected list"""
    P = parse(case['plant']); cid = case['case']
    cache = cache or os.path.join(os.path.dirname(os.path.abspath(root)), 'plant_cache_Q1')
    home = os.path.join(root, cid); store = os.path.join(home, 'store'); fo = os.path.join(home, 'forensics')
    os.makedirs(store); os.makedirs(fo)                                    # a new folder per case: refuses an old one
    D = DAY; d0 = d0_of(D); Dp, Dpp = shift(D, -1), shift(D, -2); dn = {D: 'D', Dp: 'D-1', Dpp: 'D-2'}
    hh, mm = P['m'].split(':'); m = d0 + (int(hh) * 60 + int(mm)) * MIN
    at = (case.get('at') or 'm').strip()
    fire = m + sec(at[5:]) if at.startswith('fire+') else None
    ro = P['roster'] or []
    if ro:
        rd = os.path.join(fo, 'knowledge', 'roster'); os.makedirs(rd)
        with open(os.path.join(rd, 'ROSTER_%s.csv' % monday(D)), 'x') as f:
            f.write('# planted by plant_Q1_v1.py for case %s\nrank,coin,binance_symbol\n' % cid)
            for i, c in enumerate(ro):
                f.write('%d,%s,%sUSDT\n' % (i + 1, c, c))
    changed = []
    coins = list(ro) + [c for c in dict.fromkeys(r['coin'] for r in P['trade'] + P['book'] + P['quote']) if c not in ro]
    for c in coins:
        sym = c + 'USDT'; on = c in ro
        for d in (Dpp, Dp, D):                                             # trades: cut by stamp
            p = os.path.join(store, name('trades', sym, d)); fs = P['files'].get((c, 'TR', dn[d])); how = P['trades'].get(c, ('', ''))
            pl = [r for r in P['trade'] if r['coin'] == c and d0_of(d) <= m + sec(r['t']) < d0_of(d) + DAYUS]
            if fs == 'none' or (how[0] == 'none' and how[1] == dn[d]) or (not on and not pl):
                continue
            if fs == 'empty20':
                with open(p, 'xb') as f:
                    f.write(gzip.compress(b'', mtime=0))
                continue
            times, rate, lag, ch = trade_times(P, c, d, m) if on else ([], 60, 50_000, True)
            pxr = [(m + sec(a), m + sec(b), pr) for cc, a, b, pr in P['px'] if cc == c]
            bdr = [(m + sec(a), m + sec(b), lo, hi) for cc, a, b, lo, hi in P['band'] if cc == c]

            def price_at(x):
                p_ = '100'
                for a, b, pr in pxr:
                    if a <= x <= b:
                        p_ = pr
                for a, b, lo, hi in bdr:
                    if a <= x <= b and (x // US) % 60 % 3 < 2:
                        p_ = (lo, hi)[(x // US) % 60 % 3]
                return p_
            bg = [('binance-futures', sym, x, x + lag, '', 'buy', price_at(x) if (pxr or bdr) else '100', '1') for x in times]
            if not pl and not ch and fs != 'changed' and not (pxr or bdr):
                os.link(cached(cache, 'trades_%s_%s_r%d_l%d.csv.gz' % (sym, d, rate, lag), TR_HDR, lambda: bg), p)
            else:
                rows = bg + [('binance-futures', sym, m + sec(r['t']), m + sec(r['arr']), r['id'], r['side'], r['price'], r['amount']) for r in pl]
                write(p, TR_HDR, sorted(rows, key=lambda r: r[2]))           # stable: the background first at one stamp
            if fs == 'changed':
                changed.append((p, 'binance-futures,%s,%d,%d,,buy,1,1\n' % (sym, d0 + US, d0 + US)))
        for kind in ('BT', 'QU'):                                          # book_ticker and quotes: cut by arrival
            for d in (Dp, D):
                st = KIND[kind]; p = os.path.join(store, name(st, sym, d)); fs = P['files'].get((c, kind, dn[d])); a0 = d0_of(d)
                stop = m + sec(P['bookfeed'][c]) if kind == 'BT' and c in P['bookfeed'] else None
                pl = [(m + sec(r['arr']), m + sec(r['t']), 1, i, r['bid'], r['ask']) for i, r in enumerate(P['book' if kind == 'BT' else 'quote'])
                      if r['coin'] == c and a0 <= m + sec(r['arr']) < a0 + DAYUS]
                if fs == 'none' or (not on and not pl):
                    continue
                if fs == 'empty20':
                    with open(p, 'xb') as f:
                        f.write(gzip.compress(b'', mtime=0))
                    continue
                bg = [(x + 2000, x, 0, 0, '99.95', '100.05') for x in range(a0, a0 + DAYUS, US) if stop is None or x <= stop] if on else []
                if not pl and stop is None and on and fs != 'changed':
                    os.link(cached(cache, '%s_%s_%s.csv.gz' % (st, sym, d), BK_HDR,
                                   lambda: [('binance-futures', sym, t, a, '1', k, b, '1') for a, t, _, _, b, k in bg]), p)
                else:
                    write(p, BK_HDR, [('binance-futures', sym, t, a, '1', k, b, '1') for a, t, _, _, b, k in sorted(bg + pl, key=lambda r: r[:4])])
                if fs == 'changed':
                    changed.append((p, 'binance-futures,%s,%d,%d,1,100.05,99.95,1\n' % (sym, d0 + US, d0 + US + 2000)))
    expected = {f: sha16(os.path.join(store, f)) for f in sorted(os.listdir(store))}
    for p, line in changed:
        with open(p, 'ab') as f:
            f.write(gzip.compress(line.encode(), mtime=0))
    return dict(case=cid, store=store, forensics=fo, D=D, d0=d0, m=m, fire=fire, points=[m] + ([fire] if fire else []),
                expected=expected, full=P['full'], roster=ro)


def cases(path):
    """the rows of an EDGES file"""
    return list(csv.DictReader(io.StringIO(''.join(l for l in open(path) if not l.startswith('#'))), delimiter='\t'))
