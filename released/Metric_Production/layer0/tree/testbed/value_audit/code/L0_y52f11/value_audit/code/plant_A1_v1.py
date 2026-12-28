#!/usr/bin/env python3
"""plant_A1_v1.py (the JUDGE, 4 Oct 2026, step 3 of A1). PAPER F258. Edition 1 = plant_liq_minute_v3.py (ad265670b43ce228) with the plant trades:<COIN>:gap:<from>:<to> (no trade stamped between from and to seconds of m, one a second otherwise), which case E52 needs (S07 and the owner's B). plant_liq_minute_v3.py (the JUDGE, 4 Oct 2026, workflow step 10). PAPER F258. Edition 3 = edition 2 (f48c8796d84111ee) with the plant
trades:<COIN>:lagD:<s>: the coin trades 200 a minute on D-2 and D-1 (a base of 200) and one a second on D, each received s seconds after
its stamp, so that its minute counts on D (the trades received within their minute) fall while it stays visible (the break R12 of
prove_liq_minute_v1.py, the counts taken by the stamp alone, was caught by no case). Edition 2 = edition 1 (e29098c74bebd920) with two
changes the breaks of the checker asked for (breaks_liq_minute_v1.py: B21 and B22 were caught by no case, B4 had no plant): a coin with
trades:<COIN>:ratios trades 200 a minute on D-2 and D-1 (a base of 200, so 1 trade is 0.5%) and 60 a minute on D, its ratio minutes
round(r x 200) trades each; and trades:<COIN>:lag:<s>, every trade of the coin, one a second on D-2, D-1 and D, received s seconds after
its stamp. THE PLANTER of the liq_minute edge cases: turns the
plant of one case of registers/EDGES_liq_minute_V<n>.tsv (the grammar of edges_check_v3.py, read here by its own parser) into real files in
a new scratch folder outside every connected folder: a store with Tardis CSV.gz files (liquidations_<base><USDT|USDC>_<YYYY-MM-DD>.csv.gz,
trades_<base>USDT_<YYYY-MM-DD>.csv.gz) and a forensics folder with knowledge/roster/ROSTER_<monday>.csv; it returns the store, the folder,
the day, m, the fire and the expected list (file name -> sha16 of every file written, taken before a 'changed' file is changed). It computes
no answer: the answers stay in the EDGES file. Day D = 2026-08-21 (a Friday, roster week 2026-08-17); m = 12:00 unless m:HH:MM.
Background, per roster coin: trades one a second all day on D-2, D-1 and D, each received 50 ms after its stamp (60 a minute: a base of
60), the same file hard-linked into every case; USDT liquidation files on D-1 and D with the header and no row; with usdc:<COIN>:expected,
USDC files on D-2, D-1 and D, also empty. Planted rows go into the file of their contract and of the day of their exchange time, in the
order planted. trades:<COIN>:stop:<t> keeps the trades up to m + t; :thin empties the 10 minutes before m but for one trade at m - 20 s;
:ratios:<r,..> gives the minutes ending at m round(r x 60) trades each; :none:<D|D-1> writes no file. file:..:none writes no file,
:empty20 a 20-byte empty gzip, :changed one more row after the expected list is taken. gzip headers carry mtime 0: the same plant gives
the same bytes."""
import csv, datetime, gzip, hashlib, io, os
from decimal import Decimal
US = 1_000_000; MIN = 60 * US
DAY = '20260821'
HDR = ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount']


def d0_of(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_of(us):
    return datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def name(stream, base, q, D):
    return '%s_%s%s_%s-%s-%s.csv.gz' % (stream, base, q, D[:4], D[4:6], D[6:])


def parse(plant):
    P = dict(roster=None, m='12:00', liq=[], trades={}, files={}, usdc=set(), full=False)
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        if f[0] == 'roster':
            P['roster'] = [] if f[1] == 'none' else f[1].split(',')
        elif f[0] == 'm':
            P['m'] = f[1] + ':' + f[2]
        elif f[0] == 'liq':
            P['liq'].append(dict(coin=f[2], q=f[3], t=f[4], side=f[5], price=f[6], amount=f[7], arr=f[8] if len(f) > 8 and f[8] != '' else f[4]))
        elif f[0] == 'cascade':
            n = int(f[3])
            for k in range(n):
                t = repr(-1.0 - k * (58.0 / max(n - 1, 1)))
                P['liq'].append(dict(coin=f[1], q=f[2], t=t, side=f[4], price=f[5], amount=f[6], arr=t))
        elif f[0] == 'trades':
            P['trades'][f[1]] = (f[2], ':'.join(f[3:]))
        elif f[0] == 'file':
            P['files'][(f[1], f[2], f[3])] = f[4]
        elif f[0] == 'usdc':
            P['usdc'].add(f[1])
        elif f[0] == 'day':
            P['full'] = True
        else:
            raise ValueError('cannot plant %r' % it)
    return P


def write(p, rows):
    with open(p, 'xb') as raw:
        with gzip.GzipFile(fileobj=raw, mode='wb', mtime=0, filename='') as gz:
            with io.TextIOWrapper(gz, newline='') as f:
                w = csv.writer(f); w.writerow(HDR); w.writerows(rows)


def trade_rows(sym, times, lag=50_000):
    return [('binance-futures', sym, t, t + lag, '', 'buy', '100', '1') for t in times]


def per_second(D, rate=60):
    """rate trades a minute all day, evenly spread (60: one a second)"""
    d0 = d0_of(D)
    return [d0 + k * MIN + (MIN * j) // rate for k in range(1440) for j in range(rate)]


def background(cache, sym, D, rate=60, lag=50_000):
    """the trades file of (sym, D) at rate trades a minute, each received lag microseconds late, made once in the cache"""
    os.makedirs(cache, exist_ok=True)
    p = os.path.join(cache, name('trades', sym[:-4], 'USDT', D)[:-7] + '_r%d_l%d.csv.gz' % (rate, lag))
    if not os.path.exists(p):
        write(p, trade_rows(sym, per_second(D, rate), lag))
    return p


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def plant(case, root, cache=None):
    """one EDGES row (a dict) -> files under root/<case>; returns where they are, the points to read and the expected list"""
    P = parse(case['plant']); cid = case['case']
    cache = cache or os.path.join(os.path.dirname(os.path.abspath(root)), 'plant_cache')
    home = os.path.join(root, cid); store = os.path.join(home, 'store'); fo = os.path.join(home, 'forensics')
    os.makedirs(store); os.makedirs(fo)                        # a new folder per case: refuses an old one
    D = DAY; d0 = d0_of(D); Dp, Dpp = shift(D, -1), shift(D, -2)
    hh, mm = P['m'].split(':'); m = d0 + (int(hh) * 60 + int(mm)) * MIN
    at = (case.get('at') or 'm').strip()
    fire = m + int((Decimal(at[5:]) * US).to_integral_value()) if at.startswith('fire+') else None
    us = lambda s: m + int((Decimal(s) * US).to_integral_value())
    ro = P['roster'] or []
    if ro:
        rd = os.path.join(fo, 'knowledge', 'roster'); os.makedirs(rd)
        with open(os.path.join(rd, 'ROSTER_%s.csv' % monday(D)), 'x') as f:
            f.write('# planted by plant_liq_minute_v1.py for case %s\nrank,coin,binance_symbol\n' % cid)
            for i, c in enumerate(ro):
                f.write('%d,%s,%sUSDT\n' % (i + 1, c, c))
    QQ = {'T': 'USDT', 'C': 'USDC'}
    liq = {}
    for c in ro:
        for d in (Dp, D):
            liq[(c, 'USDT', d)] = []
        if c in P['usdc']:
            for d in (Dpp, Dp, D):
                liq[(c, 'USDC', d)] = []
    for r in P['liq']:
        t, a = us(r['t']), us(r['arr']); q = QQ[r['q']]
        liq.setdefault((r['coin'], q, day_of(t)), []).append(('binance-futures', r['coin'] + q, t, a, '', r['side'], r['price'], r['amount']))
    empty20, changed = set(), set()
    for (c, q, d), how in P['files'].items():
        key = (c, QQ[q], D if d == 'D' else Dp)
        if how == 'none':
            liq.pop(key, None)
        elif how == 'empty20':
            empty20.add(key); liq.setdefault(key, [])
        else:
            changed.add(key); liq.setdefault(key, [])
    for (c, q, d), rows in liq.items():
        p = os.path.join(store, name('liquidations', c, q, d))
        if (c, q, d) in empty20:
            with open(p, 'xb') as f:
                f.write(gzip.compress(b'', mtime=0))
        else:
            write(p, rows)
    for c in ro:
        sym = c + 'USDT'; how = P['trades'].get(c, ('', ''))
        for d in (Dpp, Dp, D):
            p = os.path.join(store, name('trades', c, 'USDT', d))
            if how[0] == 'none' and d == {'D': D, 'D-1': Dp}[how[1]]:
                continue
            times = None; rate = 60; lag = 50_000
            if how[0] == 'stop':
                times = [x for x in per_second(d) if x <= us(how[1])]
            elif how[0] == 'thin':
                times = [x for x in per_second(d) if not (m - 600 * US <= x < m)] + ([m - 20 * US] if day_of(m - 20 * US) == d else [])
            elif how[0] == 'ratios':
                rs = [float(x) for x in how[1].split(',')]; n = len(rs); rate = 200 if d in (Dpp, Dp) else 60
                times = [x for x in per_second(d, rate) if not (m - n * MIN <= x < m)]
                if not any(day_of(m - (n - i) * MIN) == d for i in range(n)):
                    times = None
                for i, r in enumerate(rs if times is not None else []):
                    start = m - (n - i) * MIN; k = round(r * 200)
                    times += [start + (MIN * j) // k for j in range(k) if day_of(start) == d]
            elif how[0] == 'gap':
                g0, g1 = [us(x) for x in how[1].split(':')]
                times = [x for x in per_second(d) if not (g0 < x < g1)]
            elif how[0] == 'lag':
                lag = int((Decimal(how[1]) * US).to_integral_value())
            elif how[0] == 'lagD':
                rate, lag = (60, int((Decimal(how[1]) * US).to_integral_value())) if d == D else (200, 50_000)
            if times is None:
                os.link(background(cache, sym, d, rate, lag), p)
            else:
                write(p, trade_rows(sym, sorted(times)))
    expected = {f: sha16(os.path.join(store, f)) for f in sorted(os.listdir(store))}
    for (c, q, d) in changed:
        with open(os.path.join(store, name('liquidations', c, q, d)), 'ab') as f:
            f.write(gzip.compress(('binance-futures,%s%s,%d,%d,,sell,1,1\n' % (c, q, d0 + US, d0 + US)).encode(), mtime=0))
    return dict(case=cid, store=store, forensics=fo, D=D, d0=d0, m=m, fire=fire, points=[m] + ([fire] if fire else []),
                expected=expected, full=P['full'], roster=ro)


def cases(path):
    """the rows of an EDGES file"""
    return list(csv.DictReader(io.StringIO(''.join(l for l in open(path) if not l.startswith('#'))), delimiter='\t'))
