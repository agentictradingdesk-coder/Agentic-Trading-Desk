#!/usr/bin/env python3
"""plant_TR_v1.py (the JUDGE lane, 5 Oct 2026, step 3 of TRUTH_PATH, TRUTH_GRADE and TRUTH_NET). PAPER F258. Edition 1, written from
plant_A1_v1.py (its frame: the case folder, the roster, the expected list taken before a 'changed' file is changed, gzip mtime 0), with the
fire-list rows of plant_Y_v1.py (63fb71e4e7a2432d: the replay FIRES files with the chain's index and the engine's layer2_fires files, their
filler, copied in) and the book rows of plant_Q1_v1.py (516e6af50d095646: book_ticker and quotes files cut by arrival, copied in), and new
items for a path: a card of the positions list, a level of the background, a gap in the feed, a bad book row, the day after. Never
imported: the code is copied. It computes no answer: the answers stay in the EDGES files, the reading in oracle_TRUTH_<P>_v1.py, which makes
the same rows from the same grammar, apart from this file.
THE GRAMMAR, items separated by ';', times in seconds relative to the minute end m, exact decimals (D = 2026-08-21, a Friday, roster week
2026-08-17; m = 12:00 unless m:HH:MM):
 roster:A,B | roster:A=SYMBASE,B (the coin read as <SYMBASE>USDT: PEPE=1000PEPE) | roster:none ; no roster item: the roster holds the fires'
   coins, each as <COIN>USDT
 THE FIRES
 card:<id>:<COIN>:<t>:<LONG|SHORT>[:<res>]  a card of the positions list: entry m + t, trade_dir LONG or SHORT, fire_dir the opposite, mode
   EXHAUSTION, exit_sys SL3_2h, resolved res seconds later (7200 unless said), written into rows_<day of its resolution>.jsonl (FOR/
   struct1_20260902/work), fd the day of t; rows_<D> and rows_<D+1> are always written (empty when no card)
 fire:<id>:<COIN>:<t>:<up|down>[:<EXH|IGN>[:<base|w30|w40>[:<R|E>]]]  a trigger (plant_Y_v1): R the replay (FIRES_<day>.tsv named by the
   chain's index), E the engine (layer2_fires_<day>.jsonl); up = dir LONG; IGN, base and R unless said; plant_Y_v1's filler always: the
   replay holds ZZZ up at m + 450 + 900 k on D-1 and D, the engine a V2 row (COIL) of ZZZ at m + 369.5 + 739 k
 list:<positions|engine|replay>  the list the case reads (positions unless said)
 file:<P|R|E>:<D-1|D|D+1>:<none|empty|changed>  a fire-list file: none no file (the replay: no index row), empty the header only (the
   engine and the positions: 0 bytes), changed one line more after the expected list is taken
 THE BOOK (plant_Q1_v1's rows)
 book:<id>:<COIN>:<t>:<bid>:<ask>[:<arrival>]  one book_ticker row, amounts 1, received at its stamp unless said
 quote:<id>:<COIN>:<t>:<bid>:<ask>[:<arrival>]  the same in the quotes file
 level:<COIN>:<from>:<to>:<bid>:<ask>  the background rows of both streams stamped in [m + from, m + to] carry this bid and ask
 bookfeed:<COIN>:stop:<t>  the coin's background book_ticker rows kept up to m + t (every day)
 bookfeed:<COIN>:gap:<from>:<to>  no background book_ticker row stamped strictly between m + from and m + to
 badbook:<id>:<COIN>:<t>:<noask|nobid|crossed>  one bad book_ticker row at m + t, received at its stamp: its ask (or bid) price and amount
   empty, or bid 100.10 above ask 100.00
 file:<COIN>:<BT|QU>:<D-1|D|D+1>:<none|empty20|changed>  BT book_ticker, QU quotes: no file, a 20-byte empty gzip, or one row more
   appended after the expected list is taken
THE BACKGROUND, per coin named by a fire or a book item (by its symbol): book_ticker and quotes rows one at every whole second of D-1, D and
D+1, bid 99.95, ask 100.05, amounts 1, each received 2 ms after its stamp. A book file holds the rows RECEIVED in its day, in arrival order,
then stamp, a background row before a planted row, planted rows in the order planted (plant_Q1_v1). Background files that no item changes
are made once in the cache and hard-linked: the same plant gives the same bytes.
It returns where the files are (store, forensics, home, packs), the day, m, the list read, the fires planted (id -> kind, fid, coin, e_us) and the expected list (file label -> sha16: book files by name, positions files by day as the fire list reader labels them, engine
and replay files by name). Usage: import plant_TR_v1 as PL; PL.plant(case_row, root, cache) (prove_TRUTH_<P>_v1.py)."""
import csv, datetime, gzip, hashlib, io, json, os
from decimal import Decimal
US = 1_000_000; MIN = 60 * US; DAYUS = 86_400 * US
DAY = '20260821'
BK_HDR = ['exchange', 'symbol', 'timestamp', 'local_timestamp', 'ask_amount', 'ask_price', 'bid_price', 'bid_amount']
KIND = {'BT': 'book_ticker', 'QU': 'quotes'}
REP_COLS = ['stream', 'trigger_type', 'coin', 't', 't_full', 'utc', 'dir', 'mode', 'k', 'px', 'Sp', 'Sn', 'sigma_gate', 'h_gate', 'h_ign_gate',
            'last_move_pct', 'n', 'fid', 'stale_resume']                     # prod_reader_fire_list_v1.REP_COLS (replay_fires_v3.py:262)
INDEX_REL = 'judge1_20260906/work/_replayprep_lane/vm_tests/finish_chain_20250929_20260920/RECEIPTS.tsv'
TTYPE = {'base': 'CUSUM', 'w30': 'CUSUM_W30', 'w40': 'CUSUM_W40'}
MODE = {'EXH': 'EXHAUSTION', 'IGN': 'IGNITION'}
REL = {'D-1': -1, 'D': 0, 'D+1': 1}


def d0_of(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_of(us):
    return datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')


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
    P = dict(roster=None, sym={}, m='12:00', cards=[], fires=[], list='positions', lists={}, book=[], quote=[], level=[], stop={}, gap={},
             bad=[], files={}, v2=[], bads=[], dups=[], nofill=[])
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        if f[0] == 'roster':
            P['roster'] = []
            for x in ([] if f[1] == 'none' else f[1].split(',')):
                c, _, b = x.partition('='); P['roster'].append(c)
                P['sym'][c] = (b or c) + 'USDT'
        elif f[0] == 'm':
            P['m'] = f[1] + ':' + f[2]
        elif f[0] == 'card':
            assert f[4] in ('LONG', 'SHORT')
            P['cards'].append(dict(id=f[1], coin=f[2], t=Decimal(f[3]), td=f[4], res=Decimal(f[5]) if len(f) > 5 else Decimal(7200)))
        elif f[0] == 'fire':
            mode = f[5] if len(f) > 5 else 'IGN'; st = f[6] if len(f) > 6 else 'base'; L = f[7] if len(f) > 7 else 'R'
            assert f[4] in ('up', 'down') and mode in MODE and st in TTYPE and L in ('R', 'E')
            P['fires'].append(dict(id=f[1], coin=f[2], t=Decimal(f[3]), side=f[4], mode=mode, stream=st, L=L))
        elif f[0] == 'list':
            assert f[1] in ('positions', 'engine', 'replay'); P['list'] = f[1]
        elif f[0] == 'file' and len(f) == 4:
            assert f[1] in ('P', 'R', 'E') and f[2] in REL and f[3] in ('none', 'empty', 'changed'); P['lists'][(f[1], f[2])] = f[3]
        elif f[0] == 'file' and len(f) == 5:
            assert f[2] in KIND and f[3] in REL and f[4] in ('none', 'empty20', 'changed'); P['files'][(f[1], f[2], f[3])] = f[4]
        elif f[0] in ('book', 'quote'):
            P[f[0]].append(dict(id=f[1], coin=f[2], t=f[3], bid=f[4], ask=f[5], arr=f[6] if len(f) > 6 and f[6] != '' else f[3]))
        elif f[0] == 'level':
            P['level'].append(dict(coin=f[1], a=sec(f[2]), b=sec(f[3]), bid=f[4], ask=f[5]))
        elif f[0] == 'bookfeed' and f[2] == 'stop':
            P['stop'][f[1]] = sec(f[3])
        elif f[0] == 'bookfeed' and f[2] == 'gap':
            P['gap'].setdefault(f[1], []).append((sec(f[3]), sec(f[4])))
        elif f[0] == 'badbook':
            assert f[4] in ('noask', 'nobid', 'crossed'); P['bad'].append(dict(id=f[1], coin=f[2], t=f[3], how=f[4]))
        else:
            raise ValueError('cannot plant %r' % it)
    return P


def symbol(P, c):
    return P['sym'].get(c, c + 'USDT')


def coins(P):
    return list(dict.fromkeys([x['coin'] for x in P['cards'] + P['fires'] + P['book'] + P['quote'] + P['bad']] + [x['coin'] for x in P['level']]))


def bg_rows(P, c, d, m, kind):
    """the background rows of coin c received in day d: (arr, t, 0, 0, bid, ask, ask_amount, bid_amount); and whether an item changed them"""
    a0 = d0_of(d); out = []; changed = False
    lv = [x for x in P['level'] if x['coin'] == c]
    stop = P['stop'].get(c) if kind == 'BT' else None; gaps = P['gap'].get(c, []) if kind == 'BT' else []
    for x in range(a0 - US, a0 + DAYUS, US):
        if not (a0 <= x + 2000 < a0 + DAYUS):
            continue
        if stop is not None and x > m + stop:
            changed = True; continue
        if any(m + g0 < x < m + g1 for g0, g1 in gaps):
            changed = True; continue
        bid, ask = '99.95', '100.05'
        for L in lv:
            if m + L['a'] <= x <= m + L['b']:
                bid, ask = L['bid'], L['ask']; changed = True
        out.append((x + 2000, x, 0, 0, bid, ask, '1', '1'))
    return out, changed


def planted_rows(P, c, d, kind):
    """the planted rows of coin c received in day d, in the order planted"""
    a0 = d0_of(d); m = P['_m']; out = []
    for i, r in enumerate(P['book' if kind == 'BT' else 'quote']):
        if r['coin'] == c and a0 <= m + sec(r['arr']) < a0 + DAYUS:
            out.append((m + sec(r['arr']), m + sec(r['t']), 1, i, r['bid'], r['ask'], '1', '1'))
    if kind == 'BT':
        for i, r in enumerate(P['bad']):
            t = m + sec(r['t'])
            if r['coin'] == c and a0 <= t < a0 + DAYUS:
                bid, ask, aa, ba = {'noask': ('99.95', '', '', '1'), 'nobid': ('', '100.05', '1', ''), 'crossed': ('100.10', '100.00', '1', '1')}[r['how']]
                out.append((t, t, 1, 1000 + i, bid, ask, aa, ba))
    return out


def cached(cache, fname, rows_fn):
    os.makedirs(cache, exist_ok=True); p = os.path.join(cache, fname)
    if not os.path.exists(p):
        write(p, BK_HDR, rows_fn())
    return p


def write_book(P, store, cache, D, m, changed):
    """the book_ticker and quotes files of D-1, D and D+1 of every coin named"""
    dn = {shift(D, k): r for r, k in REL.items()}
    for c in coins(P):
        sym = symbol(P, c)
        for kind in ('BT', 'QU'):
            for d, rel in dn.items():
                st = KIND[kind]; p = os.path.join(store, name(st, sym, d)); fs = P['files'].get((c, kind, rel))
                if fs == 'none':
                    continue
                if fs == 'empty20':
                    with open(p, 'xb') as f:
                        f.write(gzip.compress(b'', mtime=0))
                    continue
                bg, ch = bg_rows(P, c, d, m, kind); pl = planted_rows(P, c, d, kind)
                line = lambda r: ('binance-futures', sym, r[1], r[0], r[6], r[5], r[4], r[7])
                if not pl and not ch and fs != 'changed':
                    os.link(cached(cache, '%s_%s_%s.csv.gz' % (st, sym, d), lambda: [line(r) for r in bg]), p)
                else:
                    write(p, BK_HDR, [line(r) for r in sorted(bg + pl, key=lambda r: r[:4])])
                if fs == 'changed':
                    changed.append((p, 'binance-futures,%s,%d,%d,1,100.05,99.95,1\n' % (sym, d0_of(D) + US, d0_of(D) + US + 2000), True))


def _w(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'xb') as fh:
        fh.write(data if isinstance(data, bytes) else data.encode())


def _abs(m, t):
    """m (microseconds) + t seconds -> exact UTC seconds as a Decimal (plant_Y_v1)"""
    return Decimal(m) / US + t


def card_line(cd, m):
    t = _abs(m, cd['t']); r = t + cd['res']; fd = day_of(sec(t)); sd = day_of(sec(r))
    fdir = 'SHORT' if cd['td'] == 'LONG' else 'LONG'
    txt = ('{"t": %s, "resolved_t": %s, "coin": "%s", "fire_dir": "%s", "trade_dir": "%s", "mode": "EXHAUSTION", "exit_sys": "SL3_2h", '
           '"archetype": "%s", "outcome": "TIME", "net_pct": 0.1, "gross_pct": 0.2, "peak_pct": 0.3, "mae_pct": -0.1, "hold_s": %d, '
           '"k": 1.0, "ver": "L3rev1", "fd": "%s", "src_day": "%s"}') % (t, r, cd['coin'], fdir, cd['td'],
                                                                    'CAPITULATION' if cd['td'] == 'LONG' else 'BLOWOFF', int(cd['res']), fd, sd)
    return sd, txt


def write_positions(P, fo, D, m, exp, later):
    """rows_<D>.jsonl and rows_<D+1>.jsonl (the reader's positions of D), each card in the file of the day it resolved"""
    rows = {}
    for cd in P['cards']:
        sd, txt = card_line(cd, m); rows.setdefault(sd, []).append(txt)
    for d in (D, shift(D, 1)):
        rel = {D: 'D', shift(D, 1): 'D+1'}[d]; how = P['lists'].get(('P', rel), '')
        if how == 'none':
            continue
        p = os.path.join(fo, 'struct1_20260902', 'work', 'rows_%s.jsonl' % d)
        _w(p, '' if how == 'empty' else ''.join(x + '\n' for x in rows.get(d, [])))
        exp[d] = sha16(p)
        if how == 'changed':
            later.append(lambda p=p: _append(p, card_line(dict(id='x', coin='ZZZ', t=Decimal(1), td='LONG', res=Decimal(10)), d0_of(D))[1] + '\n'))


def _rows_of(P, L, m, day, D):
    """the rows of list L in the file of day (the filler, the planted fires), in time order; None when there is no file (plant_Y_v1)"""
    rel = 'D-1' if day != D else 'D'; st = P['lists'].get((L, rel), '')
    if st == 'none':
        return None
    if st == 'empty':
        return []
    a = Decimal(d0_of(day)) / US; b = a + 86400; R = []
    base, step = (Decimal(450), Decimal(900)) if L == 'R' else (Decimal('369.5'), Decimal(739))
    mm = Decimal(m) / US; k = int(((a - mm - base) / step).to_integral_value(rounding='ROUND_FLOOR')) - 1
    while mm + base + k * step < b:
        s = base + k * step; k += 1
        if mm + s >= a and not any(n[0] == L and n[1] <= s <= n[2] for n in P['nofill']):
            R.append(dict(coin='ZZZ', t=mm + s, side='up', mode='IGN' if L == 'R' else 'V2', stream='base', typ='CUSUM' if L == 'R' else 'COIL', why=''))
    for f in P['fires']:
        if f['L'] == L and a <= _abs(m, f['t']) < b:
            r = dict(coin=f['coin'], t=_abs(m, f['t']), side=f['side'], mode=f['mode'], stream=f['stream'], typ=TTYPE[f['stream']], why='')
            R += [r] + [dict(r) for d in P['dups'] if d == f['id']]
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
    return json.dumps(dict(coin=r['coin'], t=float(r['t']), dir='LONG' if r['side'] == 'up' else 'SHORT',
                           mode='V2' if r['mode'] == 'V2' else MODE[r['mode']], k=0.8, trigger_type=r['typ'], fid=fid, px=1.25))


def write_lists(P, home, fo, D, m, exp, later):
    """the replay FIRES files with the chain's index, and the engine's layer2_fires files, of D-1 and D (plant_Y_v1)"""
    idx = []; ds = os.path.join(home, 'db', 'data_storage')
    for day in (shift(D, -1), D):
        R = _rows_of(P, 'R', m, day, D)
        if R is not None:
            rel = 'judge1_20260906/work/_replayprep_lane/past_chain_9999/%s/FIRES_%s.tsv' % (day, day); p = os.path.join(fo, rel)
            _w(p, '\t'.join(REP_COLS) + '\n' + ''.join(_rep_line(r) + '\n' for r in R))
            h = sha16(p); exp[os.path.basename(p)] = h; exp[rel] = h; idx.append([day, '9999', str(len(R)), '-', h, '-', '-', rel, '-'])
            if P['lists'].get(('R', 'D' if day == D else 'D-1')) == 'changed':
                later.append(lambda p=p, day=day: _append(p, _rep_line(dict(coin='ZZZ', t=Decimal(d0_of(day)) / US + 1, side='up', mode='IGN', stream='w40', why='')) + '\n'))
        E = _rows_of(P, 'E', m, day, D)
        if E is not None:
            p = os.path.join(ds, 'layer2_fires_%s.jsonl' % day)
            _w(p, ''.join(_eng_line(r) + '\n' for r in E)); exp[os.path.basename(p)] = sha16(p)
            if P['lists'].get(('E', 'D' if day == D else 'D-1')) == 'changed':
                later.append(lambda p=p, day=day: _append(p, _eng_line(dict(coin='ZZZ', t=Decimal(d0_of(day)) / US + 1, side='up', mode='V2', stream='base', typ='COIL')) + '\n'))
    _w(os.path.join(fo, INDEX_REL), '\t'.join(['day', 'job', 'fires', 'receipt_sha16', 'fires_sha16', 'state_in_sha16', 'state_out_sha16',
                                                  'fires_file', 'index_sha16']) + '\n' + ''.join('\t'.join(r) + '\n' for r in idx))


def _append(p, text):
    with open(p, 'a') as fh:
        fh.write(text)


def fid_of(P, f, m):
    """the fid the fire list reader gives a planted fire: a position's pid, a trigger's fid"""
    t = _abs(m, f['t'])
    if 'td' in f:
        return 'positions', '%s|%d|%s' % (f['coin'], int(t), f['td'])
    if f['L'] == 'E':
        return 'engine', '%s_%d' % (f['coin'], int(t)) + ('' if f['stream'] == 'base' else '_' + f['stream'])
    return 'replay', '%s_%d%s' % (f['coin'], int(t), '' if f['stream'] == 'base' else '_' + f['stream'])


def plant(case, root, cache=None):
    """one EDGES row (a dict) -> files under root/<case>; returns where they are, the fires and the expected list"""
    P = parse(case['plant']); cid = case['case']
    cache = cache or os.path.join(os.path.dirname(os.path.abspath(root)), 'plant_cache_TR')
    home = os.path.join(root, cid); store = os.path.join(home, 'store'); fo = os.path.join(home, 'forensics')
    os.makedirs(store); os.makedirs(fo)                                    # a new folder per case: refuses an old one
    D = DAY; d0 = d0_of(D)
    hh, mm = P['m'].split(':'); m = d0 + (int(hh) * 60 + int(mm)) * MIN; P['_m'] = m
    ro = P['roster'] if P['roster'] is not None else list(dict.fromkeys(x['coin'] for x in P['cards'] + P['fires']))
    if P['roster'] != []:
        rd = os.path.join(fo, 'knowledge', 'roster'); os.makedirs(rd)
        with open(os.path.join(rd, 'ROSTER_%s.csv' % monday(D)), 'x') as f:
            f.write('# planted by plant_TR_v1.py for case %s\nrank,coin,binance_symbol\n' % cid)
            for i, c in enumerate(ro):
                f.write('%d,%s,%s\n' % (i + 1, c, symbol(P, c)))
    changed = []; exp = {}; later = []
    write_book(P, store, cache, D, m, changed)
    write_positions(P, fo, D, m, exp, later)
    write_lists(P, home, fo, D, m, exp, later)
    expected = {f: sha16(os.path.join(store, f)) for f in sorted(os.listdir(store))}
    for p, line, gz in changed:
        with open(p, 'ab') as f:
            f.write(gzip.compress(line.encode(), mtime=0))
    for fn in later:
        fn()
    expected.update(exp)
    fires = {}
    for f in P['cards'] + P['fires']:
        kind, fid = fid_of(P, f, m)
        fires[f['id']] = dict(kind=kind, fid=fid, coin=f['coin'], e_us=sec(_abs(m, f['t'])))
    first = (P['cards'] + P['fires'])[0]['id'] if P['cards'] + P['fires'] else None
    return dict(case=cid, store=store, forensics=fo, home=home, packs=os.path.join(home, 'packs'), D=D, d0=d0, m=m, list=P['list'],
                fires=fires, first=first, expected=expected, roster=ro)


def cases(path):
    """the rows of an EDGES file"""
    return list(csv.DictReader(io.StringIO(''.join(l for l in open(path) if not l.startswith('#'))), delimiter='\t'))
