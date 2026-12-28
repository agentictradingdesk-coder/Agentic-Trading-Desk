"""plant_E_v4.py (the JUDGE lane, 5 Oct 2026, step 3 of A7 oi_since_wave and the E producers). PAPER F258. EDITION 4 = edition 3
(plant_E_v3.py ca26dab3d666ddd0, every item and every byte of its files kept) with A4's item spread, which oracle_A1_v1 reads and
A7's too-little-history case needs:
 spread:<COIN>:<T|C>:<from>:<to>:<every>:<side>:<price>:<amount>   a liquidation row at m + from, m + from + every, ... up to m + to,
                                  each received at its stamp (as many rows as liq items)
Edition 3's docstring follows whole.
plant_E_v3.py (the JUDGE lane, 5 Oct 2026, step 3 of A6 liq_ladder and the E producers). PAPER F258. EDITION 3 = edition 2 (plant_E_v2.py
511b40627f83843a, every item and every byte of its files kept) with the trade PRICE that A6's ladder reads:
 tpx:<COIN>:<from>:<to>:<price>   the coin's trades stamped in [m + from, m + to) (the background ones and those an A1 trades item keeps)
                                  carry that price instead of 100; the coin's trades files of that day are then written whole (not
                                  hard-linked); several tpx items of a coin may be given, the first that holds a stamp wins.
Edition 2's docstring follows whole.
plant_E_v2.py (the JUDGE lane, 5 Oct 2026, step 3 of E1, E2, E3, Z3, A6, A7). PAPER F258. EDITION 2 = edition 1 (plant_E_v1.py 591d44a3c34cd58e, every item
and every byte of its files kept) with the Hyperliquid HISTORY that E1 S07 (a z against 504 clock hours) and S08 need:
 hlbase:<v1>,<v2>,..   for every roster coin, a Hyperliquid file on each day D-22 to D-2 with a row every 60 s (received and stamped at
                       00:00:00 + 60 s x k, k = 0 to 1439), funding_rate 0.0000125 + v_j, j = the index of the row's clock hour counted
                       from 00:00 of D-22 (the list repeated), open_interest 1000, index_price and mark_price 100 (the other fields
                       empty, as the background); and a roster file for each earlier week those days touch, with the roster's coins
 hlhole:<k>            with hlbase: no Hyperliquid file of D-k for any coin (2 <= k <= 22)
Without hlbase no file is written before D-1 (as edition 1). Edition 1's docstring follows whole.
#!/usr/bin/env python3
plant_E_v1.py (the JUDGE lane, 4 Oct 2026, step 3 of E1, E2, E3, Z3, A6, A7). PAPER F258. Edition 1 = plant_A1_v1.py (every item of its
grammar, word for word: liquidations, trades, files, roster) with the DERIVATIVE TICKER rows of Binance and Hyperliquid, written in the
readers' file forms (code/prod_reader_derivative_ticker_v2.py, code/prod_reader_hl_derivative_ticker_v1.py): the 11 columns exchange,
symbol, timestamp, local_timestamp, funding_timestamp, funding_rate, predicted_funding_rate, open_interest, last_price, index_price,
mark_price; Binance files derivative_ticker_<SYM>_<YYYY-MM-DD>.csv.gz in the store (beside the liquidations and trades), exchange
binance-futures, symbol SYM; Hyperliquid files derivative_ticker_<NAME>_<YYYY-MM-DD>.csv.gz in the store_hl folder, NAME the coin and
k<coin> for a 1000x symbol (1000PEPEUSDT is kPEPE), exchange hyperliquid, symbol NAME in capitals. A ticker row goes into the file of the
day of its ARRIVAL (a day's file holds the rows that arrived in that UTC day). It computes no answer: the answers stay in the EDGES file.
THE TICKER BACKGROUND, per roster coin, on D-1 and D: Binance: a row stamped at every whole second (00:00:00 to 23:59:59), received
0.05 s later; Hyperliquid: a row received at 00:00:01 and every 3 s after (to 23:59:58), its timestamp its arrival. Each row carries the
coin's state at its arrival: Binance open_interest 1000, funding_rate 0.0001, last, index and mark 100, funding_timestamp the next settle
(every 8 h from 00:00 UTC, every 4 h with fund4h: the first settle strictly after the row's stamp less 1 s, so it moves 1 s after a
settle); Hyperliquid open_interest 1000, funding_rate 0.0000125, index and mark 100 (funding_timestamp, predicted_funding_rate and
last_price empty); predicted_funding_rate always empty. The state carries from D-1 into D.
THE TICKER ITEMS (times in seconds relative to the minute end m, as A1's; f=v lists use the names oi, fr, fts, mark, index, last; fts is
given in seconds relative to m):
 bn:<COIN>:<t>:<f=v,..>[:<arrival>]   a Binance message stamped m + t, received at m + arrival (m + t when not given): from it on the state
                                      holds the fields; its row is written (a planted fts holds until another message changes it)
 hl:<COIN>:<t>:<f=v,..>               a Hyperliquid message received (and stamped) at m + t, fields oi, fr, mark, index
 tbg:<COIN>:<B|H>:<f=v,..>            the coin's background state from the start of D-1
 restart:<COIN>:<B|H>:<t>:<f,..>      Tardis's state re-created at m + t: from the first row received at or after m + t the fields are
                                      empty until a later message sets them
 tgap:<COIN>:<B|H>:<from>:<to>        no background row received strictly between m + from and m + to
 tstop:<COIN>:<B|H>:<t>               no background row received after m + t
 bad:<COIN>:<B|H>:<t>:<kind>          one bad row placed at m + t, the state unchanged: negoi (open_interest -1), short (10 fields: the last
                                      dropped), noarr (local_timestamp empty)
 dup:<COIN>:<B|H>:<t>                 the last row received by m + t (of any kind) written twice
 tfile:<COIN>:<B|H>:<D|D-1>:<how>     none (no file), part (only a .part file), header (the header alone), empty20 (a 20-byte empty gzip),
                                      broken (bytes that are not a gzip), changed (one more row after the expected list is taken)
 fund4h:<COIN>                        the coin's Binance settles every 4 h
Rows of a file are in arrival order; at one arrival the background row first, then the planted rows in plant order, a dup copy right
after its row. A planted row of a file planted none, part, header, empty20 or broken is not written (its message still changes the
state). A coin off the roster gets no background: a file only of its planted rows. Unchanged background files are made once in the
cache and hard-linked. gzip headers carry mtime 0: the same plant gives the same bytes.
A1's GRAMMAR AND DOCSTRING (plant_A1_v1.py fb6b84d03c5897af), kept whole:
plant_A1_v1.py (the JUDGE, 4 Oct 2026, step 3 of A1). PAPER F258. Edition 1 = plant_liq_minute_v3.py (ad265670b43ce228) with the plant trades:<COIN>:gap:<from>:<to> (no trade stamped between from and to seconds of m, one a second otherwise), which case E52 needs (S07 and the owner's B). plant_liq_minute_v3.py (the JUDGE, 4 Oct 2026, workflow step 10). PAPER F258. Edition 3 = edition 2 (f48c8796d84111ee) with the plant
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
        elif f[0] == 'spread':
            a, b, ev = Decimal(f[3]), Decimal(f[4]), Decimal(f[5]); k = 0; t = a                # edition 4
            if ev <= 0 or a > b:
                raise ValueError('cannot plant %r' % it)
            while t <= b:
                P['liq'].append(dict(coin=f[1], q=f[2], t=str(t), side=f[6], price=f[7], amount=f[8], arr=str(t))); k += 1; t = a + k * ev
        elif f[0] == 'trades':
            P['trades'][f[1]] = (f[2], ':'.join(f[3:]))
        elif f[0] == 'file':
            P['files'][(f[1], f[2], f[3])] = f[4]
        elif f[0] == 'usdc':
            P['usdc'].add(f[1])
        elif f[0] == 'day':
            P['full'] = True
        elif tick_item(P, f, it):
            pass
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


TK_HDR = ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'funding_timestamp', 'funding_rate', 'predicted_funding_rate',
          'open_interest', 'last_price', 'index_price', 'mark_price']
TK_F = {'B': ('oi', 'fr', 'fts', 'mark', 'index', 'last'), 'H': ('oi', 'fr', 'mark', 'index')}
TK_BASE = {'B': dict(oi='1000', fr='0.0001', mark='100', index='100', last='100'), 'H': dict(oi='1000', fr='0.0000125', mark='100', index='100')}
TK_LAG = 50_000


def hl_name(sym):
    b = sym[:-4]
    return 'k' + b[4:] if b.startswith('1000') else b


def tick_us(s):
    return int((Decimal(s) * US).to_integral_value())


def tick_fields(s, v):
    out = {}
    for kv in s.split(','):
        k, _, x = kv.partition('=')
        if k not in TK_F[v] or x == '':
            raise ValueError('cannot plant the field %r' % kv)
        Decimal(x); out[k] = x
    return out


def tick_item(P, f, it):
    """a ticker item of the grammar into P['tk']; False when the item is not one"""
    T = P.setdefault('tk', dict(msgs=[], bads=[], dups=[], restarts=[], gaps=[], stops=[], bg={}, files={}, f4h=set(), n=0))
    T['n'] += 1; seq = T['n']
    if f[0] in ('bn', 'hl'):
        v = 'B' if f[0] == 'bn' else 'H'; t = tick_us(f[2])
        a = tick_us(f[4]) if v == 'B' and len(f) > 4 and f[4] != '' else t
        T['msgs'].append(dict(coin=f[1], v=v, t=t, a=a, seq=seq, set=tick_fields(f[3], v)))
    elif f[0] == 'bad':
        if f[2] not in ('B', 'H') or f[4] not in ('negoi', 'short', 'noarr'):
            raise ValueError('cannot plant %r' % it)
        T['bads'].append(dict(coin=f[1], v=f[2], t=tick_us(f[3]), seq=seq, kind=f[4]))
    elif f[0] == 'dup':
        T['dups'].append(dict(coin=f[1], v=f[2], t=tick_us(f[3])))
    elif f[0] == 'restart':
        T['restarts'].append(dict(coin=f[1], v=f[2], r=tick_us(f[3]), fields=f[4].split(',')))
    elif f[0] == 'tgap':
        T['gaps'].append((f[1], f[2], tick_us(f[3]), tick_us(f[4])))
    elif f[0] == 'tstop':
        T['stops'].append((f[1], f[2], tick_us(f[3])))
    elif f[0] == 'tbg':
        T['bg'].setdefault((f[1], f[2]), {}).update(tick_fields(f[3], f[2]))
    elif f[0] == 'tfile':
        if f[2] not in ('B', 'H') or f[3] not in ('D', 'D-1') or f[4] not in ('none', 'part', 'header', 'empty20', 'broken', 'changed'):
            raise ValueError('cannot plant %r' % it)
        T['files'][(f[1], f[2], f[3])] = f[4]
    elif f[0] == 'tpx':
        T.setdefault('tpx', []).append((f[1], tick_us(f[2]), tick_us(f[3]), f[4])); Decimal(f[4])
    elif f[0] == 'hlbase':
        T['hlbase'] = [x for x in f[1].split(',')]
        [Decimal(x) for x in T['hlbase']]
    elif f[0] == 'hlhole':
        k = int(f[1])
        if not 2 <= k <= 22:
            raise ValueError('cannot plant %r' % it)
        T.setdefault('hlholes', set()).add(k)
    elif f[0] == 'fund4h':
        T['f4h'].add(f[1])
    else:
        T['n'] -= 1
        return False
    return True


def tick_touched(T, c, v):
    return any(x['coin'] == c and x['v'] == v for x in T['msgs'] + T['bads'] + T['dups'] + T['restarts']) or \
        any(g[0] == c and g[1] == v for g in T['gaps'] + T['stops']) or (c, v) in T['bg'] or \
        any(k[0] == c and k[1] == v for k in T['files']) or (v == 'B' and c in T['f4h'])


def tick_rows(T, c, v, sym, days, m, background):
    """{day: [(arrival, seq, line fields)]} of one coin and venue over the days (D-1, D), in file order"""
    period = (4 if c in T['f4h'] else 8) * 3600 * US
    ev = []
    for d in (days if background else []):
        d0 = d0_of(d)
        arrs = [d0 + k * US + TK_LAG for k in range(86400)] if v == 'B' else [d0 + US + 3 * US * k for k in range(28800)]
        for a in arrs:
            if any(g[0] == c and g[1] == v and m + g[2] < a < m + g[3] for g in T['gaps']) or \
                    any(s[0] == c and s[1] == v and a > m + s[2] for s in T['stops']):
                continue
            ev.append((a, 0, 'bg', a - TK_LAG if v == 'B' else a, None))
    ev += [(m + x['a'], x['seq'], 'msg', m + x['t'], x) for x in T['msgs'] if x['coin'] == c and x['v'] == v]
    ev += [(m + x['t'], x['seq'], 'bad', m + x['t'], x) for x in T['bads'] if x['coin'] == c and x['v'] == v]
    ev.sort(key=lambda e: (e[0], e[1]))
    rs = sorted([x for x in T['restarts'] if x['coin'] == c and x['v'] == v], key=lambda x: x['r']); ri = 0
    st = dict(TK_BASE[v]); st.update(T['bg'].get((c, v), {})); fts = None; absent = set()
    ex, symf = ('binance-futures', sym) if v == 'B' else ('hyperliquid', hl_name(sym).upper())
    out = {d: [] for d in days}
    for a, seq, kind, ts, x in ev:
        while ri < len(rs) and m + rs[ri]['r'] <= a:
            absent |= set(rs[ri]['fields']); ri += 1
        if kind == 'msg':
            for f, val in x['set'].items():
                if f == 'fts':
                    fts = m + tick_us(val)
                else:
                    st[f] = val
                absent.discard(f)
        g = lambda f: '' if f in absent else st[f]
        if v == 'B':
            fv = '' if 'fts' in absent else str(fts if fts is not None else ((ts - US) // period + 1) * period)
            vals = [fv, g('fr'), '', g('oi'), g('last'), g('index'), g('mark')]
        else:
            vals = ['', g('fr'), '', g('oi'), '', g('index'), g('mark')]
        line = [ex, symf, str(ts), str(a)] + vals
        if kind == 'bad':
            if x['kind'] == 'negoi':
                line[7] = '-1'
            elif x['kind'] == 'short':
                line = line[:10]
            else:
                line[3] = ''
        d = day_of(a)
        if d in out:
            out[d].append((a, seq, line))
    for x in [y for y in T['dups'] if y['coin'] == c and y['v'] == v]:
        d = day_of(m + x['t']); rows = out.get(d, [])
        k = max([i for i, r in enumerate(rows) if r[0] <= m + x['t']], default=None)
        if k is not None:
            rows.insert(k + 1, rows[k])
    return out


def tick_write(p, rows):
    text = ','.join(TK_HDR) + '\n' + ''.join(','.join(r[2]) + '\n' for r in rows)
    with open(p, 'xb') as f:
        f.write(gzip.compress(text.encode(), compresslevel=6, mtime=0))


def tick_empty():
    return dict(msgs=[], bads=[], dups=[], restarts=[], gaps=[], stops=[], bg={}, files={}, f4h=set(), n=0)


def tick_background(cache, c, v, sym, d):
    """the background ticker file of (coin, venue, day), made once in the cache"""
    os.makedirs(cache, exist_ok=True)
    p = os.path.join(cache, 'tk_%s_%s_%s.csv.gz' % (v, sym, d))
    if not os.path.exists(p):
        tick_write(p, tick_rows(tick_empty(), c, v, sym, [d], 0, True)[d])
    return p


def tick_name(v, sym, d):
    return 'derivative_ticker_%s_%s-%s-%s.csv.gz' % (sym if v == 'B' else hl_name(sym), d[:4], d[4:6], d[6:])


def write_tickers(P, ro, store, store_hl, cache, D, m):
    """the derivative ticker files of every roster coin, and of every coin with a planted row, on D-1 and D; returns the files to change"""
    T = P.get('tk') or tick_empty(); days = [shift(D, -1), D]; changed = []
    coins = list(ro) + sorted({x['coin'] for x in T['msgs'] + T['bads']} - set(ro))
    for c in coins:
        sym = c + 'USDT'
        for v in ('B', 'H'):
            folder = store if v == 'B' else store_hl
            if c not in ro and not any(x['coin'] == c and x['v'] == v for x in T['msgs'] + T['bads']):
                continue
            if c in ro and not tick_touched(T, c, v):
                for d in days:
                    os.link(tick_background(cache, c, v, sym, d), os.path.join(folder, tick_name(v, sym, d)))
                continue
            rows = tick_rows(T, c, v, sym, days, m, c in ro)
            for d in days:
                how = T['files'].get((c, v, 'D' if d == D else 'D-1'), 'ok'); p = os.path.join(folder, tick_name(v, sym, d))
                if how == 'none' or (c not in ro and not rows[d]):
                    continue
                if how == 'part':
                    tick_write(p + '.part', rows[d])
                elif how == 'header':
                    tick_write(p, [])
                elif how == 'empty20':
                    with open(p, 'xb') as f:
                        f.write(gzip.compress(b'', mtime=0))
                elif how == 'broken':
                    with open(p, 'xb') as f:
                        f.write(b'this is not a gzip file\n')
                else:
                    tick_write(p, rows[d])
                    if how == 'changed':
                        changed.append((p, v, sym, d))
    return changed


def tick_change(changed):
    """one more row on each changed ticker file, after the expected list is taken"""
    for p, v, sym, d in changed:
        t = d0_of(d) + US
        line = ('binance-futures,%s,%d,%d,,0.0001,,1,1,1,1\n' % (sym, t, t)) if v == 'B' else ('hyperliquid,%s,%d,%d,,0.0000125,,1,,1,1\n' % (hl_name(sym).upper(), t, t))
        with open(p, 'ab') as f:
            f.write(gzip.compress(line.encode(), mtime=0))



def write_hlbase(P, ro, store_hl, fo, D):
    """edition 2: the Hyperliquid history of hlbase (D-22 to D-2, a row every 60 s) and the rosters of the earlier weeks"""
    T = P.get('tk') or {}; vals = T.get('hlbase')
    if not vals or not ro:
        return
    holes = T.get('hlholes', set()); h0 = d0_of(shift(D, -22)); HOUR = 3600 * US
    for k in range(22, 1, -1):
        d = shift(D, -k)
        if k in holes:
            continue
        ds = d0_of(d)
        for c in ro:
            sym = c + 'USDT'; rows = []
            for j in range(1440):
                a = ds + j * MIN; fr = Decimal('0.0000125') + Decimal(vals[((a - h0) // HOUR) % len(vals)])
                rows.append((a, 0, ['hyperliquid', hl_name(sym).upper(), str(a), str(a), '', format(fr, 'f'), '', '1000', '', '100', '100']))
            tick_write(os.path.join(store_hl, tick_name('H', sym, d)), rows)
    rd = os.path.join(fo, 'knowledge', 'roster')
    for mo in sorted({monday(shift(D, -k)) for k in range(22, 1, -1)} - {monday(D)}):
        with open(os.path.join(rd, 'ROSTER_%s.csv' % mo), 'x') as f:
            f.write('# planted by plant_E_v2.py (hlbase): the roster of the week of D\nrank,coin,binance_symbol\n')
            for i, c in enumerate(ro):
                f.write('%d,%s,%sUSDT\n' % (i + 1, c, c))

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
            tp = [x for x in ((P.get('tk') or {}).get('tpx') or []) if x[0] == c]                # edition 3: the trade prices
            if tp:
                tt = sorted(times) if times is not None else per_second(d, rate)
                if any(m + a <= t < m + b for t in tt for _, a, b, px in tp):
                    write(p, [('binance-futures', sym, t, t + lag, '', 'buy', next((px for _, a, b, px in tp if m + a <= t < m + b), '100'), '1') for t in tt])
                    continue
            if times is None:
                os.link(background(cache, sym, d, rate, lag), p)
            else:
                write(p, trade_rows(sym, sorted(times)))
    store_hl = os.path.join(home, 'store_hl'); os.makedirs(store_hl)
    tk_changed = write_tickers(P, ro, store, store_hl, cache, D, m)
    write_hlbase(P, ro, store_hl, fo, D)
    expected = {f: sha16(os.path.join(store, f)) for f in sorted(os.listdir(store))}
    expected.update({f: sha16(os.path.join(store_hl, f)) for f in sorted(os.listdir(store_hl))})
    tick_change(tk_changed)
    for (c, q, d) in changed:
        with open(os.path.join(store, name('liquidations', c, q, d)), 'ab') as f:
            f.write(gzip.compress(('binance-futures,%s%s,%d,%d,,sell,1,1\n' % (c, q, d0 + US, d0 + US)).encode(), mtime=0))
    return dict(case=cid, store=store, store_hl=store_hl, forensics=fo, D=D, d0=d0, m=m, fire=fire, points=[m] + ([fire] if fire else []),
                expected=expected, full=P['full'], roster=ro)


def cases(path):
    """the rows of an EDGES file"""
    return list(csv.DictReader(io.StringIO(''.join(l for l in open(path) if not l.startswith('#'))), delimiter='\t'))
