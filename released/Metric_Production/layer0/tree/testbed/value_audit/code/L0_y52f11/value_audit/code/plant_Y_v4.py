#!/usr/bin/env python3
"""plant_Y_v4.py (the JUDGE lane FL, 5 Oct 2026, step 3 of Y3 edition 3). PAPER F258. EDITION 4 = edition 3 (plant_Y_v3.py, every item and
file of it unchanged) + a bad row of the engine: bad:<id>:<COIN>:<t>:<nodir|nomode|nocoin|notime>[:<R|E>] (R, the replay, unless said; E: a
layer2_fires line with dir, mode or coin empty, or t "x", fid BAD_<id>, trigger_type CUSUM, in the file of t's day). EDITION 3's docstring:
plant_Y_v3.py (the JUDGE lane F, 5 Oct 2026, step 3 of Y1). PAPER F258. EDITION 3 = edition 2 (plant_Y_v2.py 5942e43273f8c709, every
item and file of it unchanged) + the item resolved:<id>:<t>, the card <id>'s resolved_t at m + t (1 decimal; edition 2 always wrote t + hold_s):
on the ledger resolved_t = round(rt, 1) and hold_s = round(rt - entry_t) (spec Q-C1), so the two differ by up to 0.5 s (575 of the 646
cards of 17 Sep). EDITION 2 = edition 1 (plant_Y_v1.py 63fb71e4e7a2432d,
every item and file of it unchanged) + the positions (the cards of rows_<day>.jsonl), the top of the book (book_ticker and quotes files)
and the roster's symbols, the new items below. Edition 1 = plant_A1_v1.py (its every item and
file, unchanged) and the files of the fire list and the news stream, in the forms their readers read (prod_reader_fire_list_v1.py,
prod_reader_news_v1.py; the forms of their proofs prove_reader_fire_list_v1.py and prove_reader_news_v1.py): under the case's folder home,
FOR = home/forensics and VA = home, as on the Mac. It computes no answer: the answers stay in the EDGES files.
THE NEW ITEMS (times in seconds relative to the minute end m, exact decimals; day D = 2026-08-21 as A1's):
 THE FIRE LIST
 fire:<id>:<COIN>:<t>:<up|down>[:<EXH|IGN>[:<base|w30|w40>[:<R|E>]]]  a trigger: R = the replay (FIRES_<day>.tsv of the chain's index, fid
   <COIN>_<int t>[_w30|_w40], t_full = repr of the float), E = the engine (layer2_fires_<day>.jsonl, trigger_type CUSUM, CUSUM_W30 or
   CUSUM_W40 by the stream); up = dir LONG, down = SHORT; IGN, base and R unless said
 v2:<COIN>:<t>[:<TYPE>]  an engine row of a V2 type (COIL unless said), mode V2
 bad:<id>:<COIN>:<t>:<nodir|nomode|nocoin|notime>  a bad replay row (dir, mode or coin empty; notime: t_full 'x', in the file of t's day)
 dup:<id>  the fire <id> written twice, the copy next to it | nofill:<R|E>:<from>:<to>  no filler row in [m + from, m + to]
 file:<R|E>:<D|D-1>:<none|empty|changed>  none: no file (the replay: no index row); empty: the header only (the engine: 0 bytes);
   changed: one row more after the index's fires_sha16 and the expected list were taken
 the filler, always: the replay holds ZZZ up (IGNITION, base) at m + 450 + 900 k on D-1 and D; the engine a V2 row (COIL) of ZZZ at
   m + 369.5 + 739 k on D-1 and D; the index RECEIPTS.tsv names the replay days written (job 9999)
 THE CALENDAR (FOR/knowledge/MACROCAL_V2.csv, the reader's 12 columns)
 print:<KIND>:<t>[:<CONFIDENCE>]  a scheduled event at m + t (whole seconds), CONFIRMED unless said
 badprint:<KIND>  a REFUSED row with no date, time or utc_ts | calfile:<none|changed>
 cover:<D-3..D+3>:<none|23>  the day's FUNDING_RESET_1H rows: 24 a day (and FUNDING_RESET_8H at 00:00, 08:00, 16:00) on D-3 to D+3 unless
   none (no funding row that day) or 23 (the 05:00 row missing); no other day holds a row
 GDELT (VA/volat_archive/pulled_20260807/gdelt_raw: gdelt_gkg_filtered_<day>.csv, 27 tab-separated fields, and SOURCE_MANIFEST.csv)
 every stamp of D-2, D-1 and D holds 10 rows when its index in the day (0 to 95) is even, 11 when odd, tone 1, no ECON_BITCOIN, OK in the
   manifest with kept = its rows, unless:
 gkgn:<s>:<n>[:<crypto>]  the stamp at m + s holds n rows, the first <crypto> with the theme ECON_BITCOIN
 gkg:<s>:<tone,tone,..>[:<crypto>]  the stamp holds one row per tone (the first value of V1.5TONE as written)
 manifest:<s>:<OK|MISSING|BADZIP|ABSENT>  the stamp's manifest line (MISSING and BADZIP: the stamp holds no row; ABSENT: no line)
 gbad:<s>:<notone|fields>  one more row in the stamp, its tone not a number, or 26 fields | gdup:<s>  the stamp's first row written twice
 gfile:<D-2|D-1|D>:<none|empty|changed>  the day file missing, 0 bytes, or one row more after the expected list was taken
 EDITION 2's ITEMS (times in seconds relative to the minute end m, exact decimals)
 THE POSITIONS (FOR/struct1_20260902/work/rows_<day>.jsonl, one card a line, in the file of the day it resolved; rows_D and rows_D+1
 are always written, empty when no card)
 pos:<id>:<COIN>:<t>:<LONG|SHORT>[:<net>:<peak>:<mae>:<hold_s>:<outcome>[:<exit_sys>]]  a card of mode EXHAUSTION at m + t (t with
   1 decimal, as the ledger writes it), trade_dir as said, fire_dir its opposite, resolved_t = t + hold_s (unless resolved: says); net 0.25, peak 0.5, mae 0.3,
   hold_s 3600, TRAIL_EXIT and exit_sys SL3_2h unless said; gross = net + 0.1, written as exact decimals
 THE TOP OF THE BOOK (store/book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz and store/quotes_<SYMBOL>_<YYYY-MM-DD>.csv.gz, Tardis's 8 columns,
 of D-1, D and D+1, for every coin a pos, fire, level, bookgap or bookfile item names)
 every 10 s on the UTC grid from 00:00 of D-1 to 23:59:50 of D+1 a row at the coin's mid (100 until a level item moves it), bid = mid
   - 0.01, ask = mid + 0.01, amounts 1, received 5 ms after its stamp; and a row at the moment of each level item
 level:<COIN>:<t>:<mid>[:<B|Q>]  from m + t on (a row stamped at m + t holds it) the mid is <mid>; B only book_ticker, Q only quotes,
   both unless said
 bookgap:<COIN>:<from>:<to>[:<B|Q>]  no row stamped in the open span (m + from, m + to)
 bookfile:<COIN>:<D-1|D|D+1>:<none|changed>[:<B|Q>]  no file; or one row more after the expected list was taken
 sym:<COIN>:<SYMBOL>  the roster's binance_symbol of the coin (else <COIN>USDT); a roster item writes the roster with it
 EDITION 3's ITEM
 resolved:<id>:<t>  the card <id>'s resolved_t at m + t (1 decimal), in place of t + hold_s; its rows file is the day of that resolved_t
It returns A1's dict and home, packs (home/packs, the readers' pack folder) and expected (every file written: its name -> sha16)."""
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
    P = dict(roster=None, m='12:00', liq=[], trades={}, files={}, usdc=set(), full=False); P.update(y_init())
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        if f[0] in TARDIS_ITEMS or (f[0] == 'file' and len(f) == 5):
            P['tardis'] = True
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
        elif f[0] == 'file' and len(f) == 5:
            P['files'][(f[1], f[2], f[3])] = f[4]
        elif f[0] == 'usdc':
            P['usdc'].add(f[1])
        elif f[0] == 'day':
            P['full'] = True
        elif not parse_y(f, P):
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
            f.write('# planted by plant_Y_v3.py for case %s\nrank,coin,binance_symbol\n' % cid)
            for i, c in enumerate(ro):
                f.write('%d,%s,%s\n' % (i + 1, c, P['sym'].get(c, c + 'USDT')))
    QQ = {'T': 'USDT', 'C': 'USDC'}
    liq = {}
    for c in (ro if P['tardis'] else []):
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
    for c in (ro if P['tardis'] else []):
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
    yexp, ylater = write_y(P, home, fo, D, m)
    expected = {f: sha16(os.path.join(store, f)) for f in sorted(os.listdir(store))}
    for (c, q, d) in changed:
        with open(os.path.join(store, name('liquidations', c, q, d)), 'ab') as f:
            f.write(gzip.compress(('binance-futures,%s%s,%d,%d,,sell,1,1\n' % (c, q, d0 + US, d0 + US)).encode(), mtime=0))
    for fn in ylater:
        fn()
    expected.update(yexp)
    return dict(case=cid, store=store, forensics=fo, D=D, d0=d0, m=m, fire=fire, points=[m] + ([fire] if fire is not None else []),
                expected=expected, full=P['full'], roster=ro, home=home, packs=os.path.join(home, 'packs'))


def cases(path):
    """the rows of an EDGES file"""
    return list(csv.DictReader(io.StringIO(''.join(l for l in open(path) if not l.startswith('#'))), delimiter='\t'))


# ---------------- edition 1 of plant_Y: the fire list, the calendar, GDELT ----------------
import json
from decimal import Decimal as _D
TARDIS_ITEMS = ('liq', 'cascade', 'spread', 'trades', 'trade', 'usdc', 'tardis')
REP_COLS = ['stream', 'trigger_type', 'coin', 't', 't_full', 'utc', 'dir', 'mode', 'k', 'px', 'Sp', 'Sn', 'sigma_gate', 'h_gate', 'h_ign_gate',
            'last_move_pct', 'n', 'fid', 'stale_resume']                     # prod_reader_fire_list_v1.REP_COLS (replay_fires_v3.py:262)
INDEX_REL = 'judge1_20260906/work/_replayprep_lane/vm_tests/finish_chain_20250929_20260920/RECEIPTS.tsv'
CAL_COLS = ['utc_ts', 'date', 'time_utc', 'event_type', 'event_name', 'region', 'source_method', 'confidence', 'notes', 'local_tz',
            'local_time', 'utc_offset_hours']                               # prod_reader_news_v1.CAL_COLS
TTYPE = {'base': 'CUSUM', 'w30': 'CUSUM_W30', 'w40': 'CUSUM_W40'}
MODE = {'EXH': 'EXHAUSTION', 'IGN': 'IGNITION'}
DAYS7 = ('D-3', 'D-2', 'D-1', 'D', 'D+1', 'D+2', 'D+3')


def y_init():
    return dict(fires=[], v2=[], bads=[], dups=[], nofill=[], lists={}, prints=[], badprints=[], cover={}, calfile='', gkg={}, manifest={},
                gbad=[], gdup=[], gfile={}, tardis=False, pos=[], levels=[], bookgaps=[], bookfiles={}, sym={})


def parse_y(f, P):
    """the items of edition 1 (the docstring); True when f is one of them"""
    k = f[0]
    if k == 'fire':
        mode = f[5] if len(f) > 5 else 'IGN'; st = f[6] if len(f) > 6 else 'base'; L = f[7] if len(f) > 7 else 'R'
        assert f[4] in ('up', 'down') and mode in MODE and st in TTYPE and L in ('R', 'E')
        P['fires'].append(dict(id=f[1], coin=f[2], t=_D(f[3]), side=f[4], mode=mode, stream=st, L=L))
    elif k == 'v2':
        P['v2'].append(dict(coin=f[1], t=_D(f[2]), typ=f[3] if len(f) > 3 else 'COIL'))
    elif k == 'bad':
        assert f[4] in ('nodir', 'nomode', 'nocoin', 'notime') and (len(f) == 5 or (len(f) == 6 and f[5] in ('R', 'E')))
        P['bads'].append(dict(id=f[1], coin=f[2], t=_D(f[3]), why=f[4], L=f[5] if len(f) > 5 else 'R'))
    elif k == 'dup':
        P['dups'].append(f[1])
    elif k == 'nofill':
        P['nofill'].append((f[1], _D(f[2]), _D(f[3])))
    elif k == 'file' and len(f) == 4 and f[1] in ('R', 'E'):
        assert f[2] in ('D', 'D-1') and f[3] in ('none', 'empty', 'changed'); P['lists'][(f[1], f[2])] = f[3]
    elif k == 'print':
        P['prints'].append(dict(kind=f[1], t=_D(f[2]), conf=f[3] if len(f) > 3 else 'CONFIRMED'))
    elif k == 'badprint':
        P['badprints'].append(f[1])
    elif k == 'cover':
        assert f[1] in DAYS7 and f[2] in ('none', '23'); P['cover'][f[1]] = f[2]
    elif k == 'calfile':
        assert f[1] in ('none', 'changed'); P['calfile'] = f[1]
    elif k == 'gkgn':
        n = int(f[2]); P['gkg'][_D(f[1])] = (['1'] * n, int(f[3]) if len(f) > 3 else 0)
    elif k == 'gkg':
        P['gkg'][_D(f[1])] = (f[2].split(','), int(f[3]) if len(f) > 3 else 0)
    elif k == 'manifest':
        assert f[2] in ('OK', 'MISSING', 'BADZIP', 'ABSENT'); P['manifest'][_D(f[1])] = f[2]
    elif k == 'gbad':
        assert f[2] in ('notone', 'fields'); P['gbad'].append((_D(f[1]), f[2]))
    elif k == 'gdup':
        P['gdup'].append(_D(f[1]))
    elif k == 'gfile':
        assert f[1] in ('D-2', 'D-1', 'D') and f[2] in ('none', 'empty', 'changed'); P['gfile'][f[1]] = f[2]
    elif k == 'tardis':
        P['tardis'] = True
    elif not parse_y2(f, P):
        return False
    return True


def _w(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'xb') as fh:
        fh.write(data if isinstance(data, bytes) else data.encode())


def _abs(m, t):
    """m (microseconds) + t seconds -> exact UTC seconds as a Decimal"""
    return _D(m) / US + t


def _dayname(D, rel):
    return shift(D, {'D-3': -3, 'D-2': -2, 'D-1': -1, 'D': 0, 'D+1': 1, 'D+2': 2, 'D+3': 3}[rel])



def _rows_of(P, L, m, day, D):
    """the rows of list L in the file of day (the filler, the planted fires, v2 and bad rows), in time order; None when there is no file"""
    rel = 'D-1' if day != D else 'D'; st = P['lists'].get((L, rel), '')
    if st == 'none':
        return None
    if st == 'empty':
        return []
    a = _D(d0_of(day)) / US; b = a + 86400; R = []
    base, step = (_D(450), _D(900)) if L == 'R' else (_D('369.5'), _D(739))
    mm = _D(m) / US; k = int(((a - mm - base) / step).to_integral_value(rounding='ROUND_FLOOR')) - 1
    while mm + base + k * step < b:
        s = base + k * step; k += 1
        if mm + s >= a and not any(n[0] == L and n[1] <= s <= n[2] for n in P['nofill']):
            R.append(dict(coin='ZZZ', t=mm + s, side='up', mode='IGN' if L == 'R' else 'V2', stream='base', typ='CUSUM' if L == 'R' else 'COIL', why=''))
    for f in P['fires']:
        if f['L'] == L and a <= _abs(m, f['t']) < b:
            r = dict(coin=f['coin'], t=_abs(m, f['t']), side=f['side'], mode=f['mode'], stream=f['stream'], typ=TTYPE[f['stream']], why='')
            R += [r] + [dict(r) for d in P['dups'] if d == f['id']]
    if L == 'E':
        R += [dict(coin=v['coin'], t=_abs(m, v['t']), side='up', mode='V2', stream='base', typ=v['typ'], why='') for v in P['v2'] if a <= _abs(m, v['t']) < b]
    R += [dict(coin=x['coin'], t=_abs(m, x['t']), side='up', mode='IGN', stream='base', typ='CUSUM', why=x['why'], id=x['id']) for x in P['bads']
          if a <= _abs(m, x['t']) < b and x.get('L', 'R') == L]
    return sorted(R, key=lambda r: r['t'])


def _rep_line(r):
    t = repr(float(r['t'])); w = r['why']
    fid = 'BAD_%s' % r['id'] if w else '%s_%d%s' % (r['coin'], int(r['t']), '' if r['stream'] == 'base' else '_' + r['stream'])
    v = dict(stream=r['stream'], trigger_type=TTYPE[r['stream']], coin='' if w == 'nocoin' else r['coin'], t='x' if w == 'notime' else t,
             t_full='x' if w == 'notime' else t, utc='x', dir='' if w == 'nodir' else ('LONG' if r['side'] == 'up' else 'SHORT'),
             mode='' if w == 'nomode' else MODE[r['mode']], k='0.9', px='1.5', Sp='0.01', Sn='0.0', sigma_gate='0.001', h_gate='0.02',
             h_ign_gate='0.01', last_move_pct='1.2', n='100', fid=fid, stale_resume='')
    return '\t'.join(v[c] for c in REP_COLS)


def _eng_line(r):
    tt = int(r['t']); fid = '%s_%d' % (r['coin'], tt) + ('' if r['typ'] == 'CUSUM' else '_' + r['stream'] if r['typ'].startswith('CUSUM_') else '_' + r['typ'])
    w = r.get('why') or ''
    if w:
        fid = 'BAD_%s' % r['id']
    return json.dumps(dict(coin='' if w == 'nocoin' else r['coin'], t='x' if w == 'notime' else float(r['t']),
                           dir='' if w == 'nodir' else ('LONG' if r['side'] == 'up' else 'SHORT'),
                           mode='' if w == 'nomode' else ('V2' if r['mode'] == 'V2' else MODE[r['mode']]), k=0.8, trigger_type=r['typ'], fid=fid, px=1.25))


def write_lists(P, home, fo, D, m, exp, later):
    """the replay FIRES files with the chain's index, and the engine's layer2_fires files, of D-1 and D"""
    idx = []; ds = os.path.join(home, 'db', 'data_storage')
    for day in (shift(D, -1), D):
        R = _rows_of(P, 'R', m, day, D)
        if R is not None:
            rel = 'judge1_20260906/work/_replayprep_lane/past_chain_9999/%s/FIRES_%s.tsv' % (day, day); p = os.path.join(fo, rel)
            _w(p, '\t'.join(REP_COLS) + '\n' + ''.join(_rep_line(r) + '\n' for r in R))
            h = sha16(p); exp[os.path.basename(p)] = h; exp[rel] = h; idx.append([day, '9999', str(len(R)), '-', h, '-', '-', rel, '-'])
            if P['lists'].get(('R', 'D' if day == D else 'D-1')) == 'changed':
                later.append(lambda p=p, day=day: _append(p, _rep_line(dict(coin='ZZZ', t=_D(d0_of(day)) / US + 1, side='up', mode='IGN', stream='w40', why='')) + '\n'))
        E = _rows_of(P, 'E', m, day, D)
        if E is not None:
            p = os.path.join(ds, 'layer2_fires_%s.jsonl' % day)
            _w(p, ''.join(_eng_line(r) + '\n' for r in E)); exp[os.path.basename(p)] = sha16(p)
            if P['lists'].get(('E', 'D' if day == D else 'D-1')) == 'changed':
                later.append(lambda p=p, day=day: _append(p, _eng_line(dict(coin='ZZZ', t=_D(d0_of(day)) / US + 1, side='up', mode='V2', stream='base', typ='COIL')) + '\n'))
    _w(os.path.join(fo, INDEX_REL), '\t'.join(['day', 'job', 'fires', 'receipt_sha16', 'fires_sha16', 'state_in_sha16', 'state_out_sha16',
                                                  'fires_file', 'index_sha16']) + '\n' + ''.join('\t'.join(r) + '\n' for r in idx))



def _append(p, text):
    with open(p, 'a') as fh:
        fh.write(text)


def _cal_row(ts, kind, name, conf, src='planted (fetched 20261004)', region='US'):
    if ts is None:
        return ['', '', '', kind, name, region, 'NONE FOUND', conf, '', 'UTC', '', '0']
    u = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
    return [str(ts), u.strftime('%Y%m%d'), u.strftime('%H:%M:%S'), kind, name, region, src, conf, '', 'UTC', '', '0']


def write_calendar(P, fo, D, m, exp, later):
    """FOR/knowledge/MACROCAL_V2.csv: the funding grid of the covered days (D-3 to D+3), the planted prints, the refused rows"""
    if P['calfile'] == 'none':
        return
    rows = []
    for rel in DAYS7:
        st = P['cover'].get(rel, ''); a = d0_of(_dayname(D, rel)) // US
        if st == 'none':
            continue
        rows += [_cal_row(a + h * 3600, 'FUNDING_RESET_1H', 'funding 1h planted', 'DERIVED', 'planted grid', 'GLOBAL') for h in range(24) if not (st == '23' and h == 5)]
        rows += [_cal_row(a + h * 3600, 'FUNDING_RESET_8H', 'funding 8h planted', 'DERIVED', 'planted grid', 'GLOBAL') for h in (0, 8, 16)]
    for x in P['prints']:
        ts = _abs(m, x['t']); assert ts == ts.to_integral_value(), 'a print is on a whole second'
        rows.append(_cal_row(int(ts), x['kind'], '%s planted' % x['kind'], x['conf']))
    rows.sort(key=lambda r: (int(r[0]), r[3]))
    rows += [_cal_row(None, k, 'refused planted', 'REFUSED') for k in P['badprints']]
    b = io.StringIO(); wr = csv.writer(b, lineterminator='\n'); wr.writerow(CAL_COLS); wr.writerows(rows)
    p = os.path.join(fo, 'knowledge', 'MACROCAL_V2.csv'); _w(p, b.getvalue()); exp[os.path.basename(p)] = sha16(p)
    if P['calfile'] == 'changed':
        later.append(lambda p=p: _append(p, ','.join(_cal_row(d0_of(D) // US + 60, 'OTHER_MACRO', 'changed', 'CONFIRMED')) + '\n'))


def _gkg_line(stamp, i, themes, tone, n=27):
    f = [''] * 27; f[0] = '%s-%d' % (stamp, i); f[1] = stamp; f[2] = '1'; f[3] = 'src%d.com' % i; f[4] = 'http://x/%s-%d' % (stamp, i)
    f[7] = themes; f[15] = tone + ',0,0,0,0,0,0'
    return '\t'.join(f[:n])


def write_gdelt(P, home, D, m, exp, later):
    """VA/volat_archive/pulled_20260807/gdelt_raw: gdelt_gkg_filtered_<day>.csv of D-2, D-1, D and one SOURCE_MANIFEST.csv"""
    G = os.path.join(home, 'volat_archive', 'pulled_20260807', 'gdelt_raw'); man = []
    for rel in ('D-2', 'D-1', 'D'):
        day = _dayname(D, rel); st = P['gfile'].get(rel, '')
        if st == 'none':
            continue
        lines = []
        for k in range(96):
            su = d0_of(day) + k * 900 * US; s = _D(su - m) / US; stamp = datetime.datetime.fromtimestamp(su // US, datetime.timezone.utc).strftime('%Y%m%d%H%M%S')
            ms = P['manifest'].get(s, 'OK'); L = []
            if ms not in ('MISSING', 'BADZIP') and st != 'empty':
                tones, cr = P['gkg'].get(s, (['1'] * (10 if k % 2 == 0 else 11), 0))
                L = [_gkg_line(stamp, i + 1, 'ECON_BITCOIN;TAX_X' if i < cr else 'TAX_X', tn) for i, tn in enumerate(tones)]
                L += [L[0]] if s in P['gdup'] and L else []
                L += [_gkg_line(stamp, 900 + j, 'TAX_X', 'abc' if w == 'notone' else '1', 26 if w == 'fields' else 27) for j, (x, w) in enumerate(P['gbad']) if x == s]
            lines += L
            if ms == 'OK':
                man.append('%s,OK,s%s,%d' % (stamp, stamp, len(L)))
            elif ms == 'MISSING':
                man.append('%s,MISSING,,' % stamp)
            elif ms == 'BADZIP':
                man.append('%s,BADZIP,s%s,error' % (stamp, stamp))
        p = os.path.join(G, 'gdelt_gkg_filtered_%s.csv' % day); _w(p, ''.join(x + '\n' for x in lines)); exp[os.path.basename(p)] = sha16(p)
        if st == 'changed':
            later.append(lambda p=p, day=day: _append(p, _gkg_line(day + '000000', 999, 'TAX_X', '1') + '\n'))
    p = os.path.join(G, 'SOURCE_MANIFEST.csv'); _w(p, ''.join(x + '\n' for x in man)); exp[os.path.basename(p)] = sha16(p)


def write_y(P, home, fo, D, m):
    """every file of edition 1; returns (name -> sha16, the changes made after the expected list is taken)"""
    exp, later = {}, []
    write_lists(P, home, fo, D, m, exp, later); write_calendar(P, fo, D, m, exp, later); write_gdelt(P, home, D, m, exp, later)
    write_positions(P, fo, D, m, exp); write_books(P, home, D, m, later)
    return exp, later


# ---------------- edition 2 of plant_Y: the positions, the top of the book, the roster's symbols ----------------
BOOK_HDR = ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'ask_amount', 'ask_price', 'bid_price', 'bid_amount']
BOOK_DAYS = ('D-1', 'D', 'D+1')
STREAMS2 = {'B': 'book_ticker', 'Q': 'quotes'}


def parse_y2(f, P):
    """the items of edition 2 (the docstring); True when f is one of them"""
    k = f[0]
    if k == 'resolved':
        assert len(f) == 3; P.setdefault('resolved', {})[f[1]] = _D(f[2])
    elif k == 'pos':
        assert len(f) in (5, 10, 11) and f[4] in ('LONG', 'SHORT') and f[2]
        x = dict(id=f[1], coin=f[2], t=_D(f[3]), tdir=f[4], net='0.25', peak='0.5', mae='0.3', hold=3600, outcome='TRAIL_EXIT', ex='SL3_2h')
        if len(f) >= 10:
            x.update(net=str(_D(f[5])), peak=str(_D(f[6])), mae=str(_D(f[7])), hold=int(f[8]), outcome=f[9])
        if len(f) == 11:
            x['ex'] = f[10]
        P['pos'].append(x)
    elif k == 'level':
        w = f[4] if len(f) > 4 else 'BQ'; assert len(f) in (4, 5) and w in ('B', 'Q', 'BQ') and _D(f[3]) > _D('0.01')
        P['levels'].append(dict(coin=f[1], t=_D(f[2]), mid=_D(f[3]), w=w))
    elif k == 'bookgap':
        w = f[4] if len(f) > 4 else 'BQ'; assert len(f) in (4, 5) and w in ('B', 'Q', 'BQ') and _D(f[2]) < _D(f[3])
        P['bookgaps'].append(dict(coin=f[1], a=_D(f[2]), b=_D(f[3]), w=w))
    elif k == 'bookfile':
        w = f[4] if len(f) > 4 else 'BQ'; assert len(f) in (4, 5) and f[2] in BOOK_DAYS and f[3] in ('none', 'changed') and w in ('B', 'Q', 'BQ')
        for x in w:
            P['bookfiles'][(f[1], f[2], x)] = f[3]
    elif k == 'sym':
        assert len(f) == 3 and f[2].endswith('USDT'); P['sym'][f[1]] = f[2]
    else:
        return False
    return True


def write_positions(P, fo, D, m, exp):
    """FOR/struct1_20260902/work/rows_<D>.jsonl and rows_<D+1>.jsonl: each card in the file of the day it resolved"""
    wd = os.path.join(fo, 'struct1_20260902', 'work'); files = {D: [], shift(D, 1): []}
    for x in P['pos']:
        t = _abs(m, x['t']); rs = P.get('resolved', {}); res = _abs(m, rs[x['id']]) if x['id'] in rs else t + x['hold']; fday = day_of(int(res * US))
        fire = 'SHORT' if x['tdir'] == 'LONG' else 'LONG'
        line = ('{"t": %s, "resolved_t": %s, "coin": "%s", "fire_dir": "%s", "trade_dir": "%s", "mode": "EXHAUSTION", "exit_sys": "%s", '
                '"archetype": "%s", "outcome": "%s", "net_pct": %s, "gross_pct": %s, "peak_pct": %s, "mae_pct": %s, "hold_s": %d, "k": 0.9, '
                '"ver": "L3rev1", "fd": "%s", "src_day": "%s"}') % (
            t.quantize(_D('0.1')), res.quantize(_D('0.1')), x['coin'], fire, x['tdir'], x['ex'], 'BLOWOFF' if fire == 'LONG' else 'CAPITULATION',
            x['outcome'], x['net'], _D(x['net']) + _D('0.1'), x['peak'], x['mae'], x['hold'], day_of(int(t * US)), fday)
        files.setdefault(fday, []).append(line)
    for day, lines in files.items():
        p = os.path.join(wd, 'rows_%s.jsonl' % day); _w(p, ''.join(l + '\n' for l in lines)); exp[os.path.basename(p)] = sha16(p)


def _book_rows(P, coin, w, day, D, m):
    """the rows of one coin's stream w ('B' or 'Q') on one day, in time order"""
    a = d0_of(day); b = a + 86400 * US; mm = _D(m) / US
    lv = sorted([(mm + x['t'], x['mid']) for x in P['levels'] if x['coin'] == coin and w in x['w']], key=lambda z: z[0])
    ts = set(range(a, b, 10 * US)) | {int((t * US).to_integral_value()) for t, _ in lv if a <= t * US < b}
    gaps = [(mm + g['a'], mm + g['b']) for g in P['bookgaps'] if g['coin'] == coin and w in g['w']]
    sym = P['sym'].get(coin, coin + 'USDT'); R = []
    for t in sorted(ts):
        ts_ = _D(t) / US
        if any(g0 < ts_ < g1 for g0, g1 in gaps):
            continue
        mid = _D(100)
        for tl, ml in lv:
            if tl <= ts_:
                mid = ml
        R.append(('binance-futures', sym, t, t + 5000, '1', str(mid + _D('0.01')), str(mid - _D('0.01')), '1'))
    return R


def _book_write(p, rows):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'xb') as raw:
        with gzip.GzipFile(fileobj=raw, mode='wb', mtime=0, filename='') as gz:
            with io.TextIOWrapper(gz, newline='') as f:
                wr = csv.writer(f, lineterminator='\n'); wr.writerow(BOOK_HDR); wr.writerows(rows)


def write_books(P, home, D, m, later):
    """store/book_ticker_<SYMBOL>_<day>.csv.gz and store/quotes_<SYMBOL>_<day>.csv.gz of D-1, D, D+1 for every coin the items name; the
    expected list takes them from the store (plant() lists the store after write_y)"""
    coins = sorted({x['coin'] for x in P['pos']} | {x['coin'] for x in P['fires'] if x['L'] == 'R'} | {x['coin'] for x in P['levels']}
                   | {x['coin'] for x in P['bookgaps']} | {k[0] for k in P['bookfiles']})
    store = os.path.join(home, 'store')
    for coin in coins:
        sym = P['sym'].get(coin, coin + 'USDT')
        for w, stream in STREAMS2.items():
            for rel in BOOK_DAYS:
                day = shift(D, {'D-1': -1, 'D': 0, 'D+1': 1}[rel]); st = P['bookfiles'].get((coin, rel, w), '')
                if st == 'none':
                    continue
                p = os.path.join(store, '%s_%s_%s-%s-%s.csv.gz' % (stream, sym, day[:4], day[4:6], day[6:]))
                _book_write(p, _book_rows(P, coin, w, day, D, m))
                if st == 'changed':
                    later.append(lambda p=p, sym=sym, day=day: _append_gz(p, 'binance-futures,%s,%d,%d,1,100.01,99.99,1\n' % (sym, d0_of(day) + 5 * US, d0_of(day) + 5 * US + 5000)))


def _append_gz(p, text):
    with open(p, 'ab') as fh:
        fh.write(gzip.compress(text.encode(), mtime=0))
