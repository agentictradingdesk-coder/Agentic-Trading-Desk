#!/usr/bin/env python3
"""oracle_Y1_v5.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 5 = oracle_Y1_v4.py on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52), from
registers/CARD_Y1_V5.md and SETTINGS_Y1_V2.tsv only: S24 the UTC minute of the day of the card's resolved_t (rule 16; NO_CARD with no card);
S25 the move at k = 240 (rule 23), S26 and S28 by the touch and reach rules at their levels (rule 24), S27 the largest minus move (rule 25);
G5: a rounded move that rounds to 0 is 0.0000, never -0.0000. Edition 4 follows.
oracle_Y1_v4.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 4 = oracle_Y1_v3.py on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC),
from registers/CARD_Y1_V3.md: the coin column E:<COIN> is the engine's CUSUM EXHAUSTION trigger of the coin (our side the fade); R:<COIN> is no
fire any more (the replay is never read); P:<COIN> the position (beside, switched off); the items v2:<COIN>:<t>[:<TYPE>] (an engine V2 row, never a
fire) and bad:<id>:<COIN>:<t>:<why>[:<R|E>] parse; real() reads the positions and the engine's layer2_fires (never the replay). Edition 3 follows.
oracle_Y1_v3.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (ce1417791d1f6b98) reading the plant item resolved:<id>:<s>
(CARD_Y1_V2 E41: a card's resolved_t at m + s, apart from t + hold_s). EDITION 2 = edition 1 (458e85e5bfcc0f66) with one fault found by T3 on 17 Sep
(runner job 5029): a card's moment (S16 to S21, card rule 18) is the card's own resolved_t; edition 1 took t0 + hold_s, and hold_s is the
ledger's whole seconds (Q-C1: round(_rt - entry_t)), so it differed by up to 0.5 s from resolved_t (round(_rt, 1)) on 20 positions.
STEP 3 (test): THE INDEPENDENT READING OF Y1 fire_outcome, written from
registers/CARD_Y1_V1.md (rules 1 to 21) and SETTINGS_Y1_V1.tsv only, never from the producer: the answer of any Y1 setting for one fire,
with its stamps (known_at, stale) and the variant V-QUOTES. edges_check_v14.py calls parse() and answer(); T3 calls real() and answer_fire().
THE PLANT, items separated by ';', times in seconds relative to the minute end m (exact decimals); day D = 2026-08-21, m = 12:00 unless m:HH:MM:
 m:HH:MM | day:full | roster:A,B | sym:<COIN>:<SYMBOL>
 | pos:<id>:<COIN>:<t>:<LONG|SHORT>[:<net>:<peak>:<mae>:<hold_s>:<outcome>[:<exit_sys>]]  a card (net 0.25, peak 0.5, mae 0.3, hold 3600,
   TRAIL_EXIT, SL3_2h unless said); a position = one (coin, whole second of t, side), its SL3_2h card representing, else the first exit_sys
 | fire:<id>:<COIN>:<t>:<up|down>[:<EXH|IGN>[:<base|w30|w40>[:<R|E>]]]  a trigger (IGN, base, R unless said) | bad:<id>:<COIN>:<t>:<why>
 | level:<COIN>:<t>:<mid>[:<B|Q>]  the mid from m + t on (100 before any level); B book_ticker, Q quotes, both unless said
 | bookgap:<COIN>:<from>:<to>[:<B|Q>]  no row stamped in (m + from, m + to) | bookfile:<COIN>:<D-1|D|D+1>:<none|changed>[:<B|Q>]
 | resolved:<id>:<s>  the card <id>'s resolved_t at m + s (else t + hold_s)
 THE BOOK of every coin named: a row every 10 s on the UTC grid from 00:00 of D-1 to 23:59:50 of D+1 and one at each level's moment.
 at: m (the fires of the lists, read through the day), or fire+<s> (a fire the lists do not hold, at m + s: the coin column X:<COIN>:<side>).
 The coin column: P:<COIN> the position of the coin, R:<COIN> its replayed EXHAUSTION trigger.
READING NOTES (choices the card leaves to the reading): G1 S09 is empty NO_TOP when p0 is not known (rule 5: it reads the top); G2 an empty
value's known_at is its as_of (rule 18); G3 a card's numbers are shown as written, trailing zeros dropped (0.250 is 0.25); G4 the moves are
exact Decimals, rounded only where a setting says."""
import math
from decimal import Decimal, ROUND_HALF_UP
DAY = Decimal(86400); TEN = Decimal(10); Q4 = Decimal('0.0001'); Q2 = Decimal('0.01')
REL = {'D-1': -1, 'D': 0, 'D+1': 1}


def parse(plant):
    P = dict(m='12:00', full=False, roster=None, sym={}, pos=[], fires=[], bads=[], levels=[], gaps=[], files={}, resolved={}, bad=[])
    for it in [x.strip() for x in plant.split(';') if x.strip()]:
        f = it.split(':')
        try:
            if f[0] == 'm':
                assert len(f) == 3 and 0 <= int(f[1]) < 24 and 0 <= int(f[2]) < 60; P['m'] = f[1] + ':' + f[2]
            elif f[0] == 'day':
                assert f[1:] == ['full']; P['full'] = True
            elif f[0] == 'roster':
                P['roster'] = [] if f[1] == 'none' else f[1].split(',')
            elif f[0] == 'sym':
                assert len(f) == 3 and f[2].endswith('USDT'); P['sym'][f[1]] = f[2]
            elif f[0] == 'pos':
                assert len(f) in (5, 10, 11) and f[4] in ('LONG', 'SHORT') and f[2]
                x = dict(id=f[1], coin=f[2], t=Decimal(f[3]), side=1 if f[4] == 'LONG' else -1, net='0.25', peak='0.5', mae='0.3', hold=3600, out='TRAIL_EXIT', ex='SL3_2h')
                if len(f) >= 10:
                    x.update(net=f[5], peak=f[6], mae=f[7], hold=int(f[8]), out=f[9]); [Decimal(v) for v in f[5:8]]
                if len(f) == 11:
                    x['ex'] = f[10]
                P['pos'].append(x)
            elif f[0] == 'fire':
                mode = f[5] if len(f) > 5 else 'IGN'; st = f[6] if len(f) > 6 else 'base'; L = f[7] if len(f) > 7 else 'R'
                assert f[4] in ('up', 'down') and mode in ('EXH', 'IGN') and st in ('base', 'w30', 'w40') and L in ('R', 'E')
                P['fires'].append(dict(coin=f[2], t=Decimal(f[3]), up=f[4] == 'up', mode=mode, L=L))
            elif f[0] == 'bad':
                assert len(f) in (5, 6) and (len(f) == 5 or f[5] in ('R', 'E')); P['bads'].append(f[2])
            elif f[0] == 'v2':
                assert len(f) in (3, 4); Decimal(f[2])                                                # rule 1: never a fire
            elif f[0] == 'resolved':
                assert len(f) == 3; P['resolved'][f[1]] = Decimal(f[2])
            elif f[0] == 'level':
                w = f[4] if len(f) > 4 else 'BQ'; assert len(f) in (4, 5) and w in ('B', 'Q', 'BQ')
                P['levels'].append(dict(coin=f[1], t=Decimal(f[2]), mid=Decimal(f[3]), w=w))
            elif f[0] == 'bookgap':
                w = f[4] if len(f) > 4 else 'BQ'; assert len(f) in (4, 5) and w in ('B', 'Q', 'BQ')
                P['gaps'].append(dict(coin=f[1], a=Decimal(f[2]), b=Decimal(f[3]), w=w))
            elif f[0] == 'bookfile':
                w = f[4] if len(f) > 4 else 'BQ'; assert len(f) in (4, 5) and f[2] in REL and f[3] in ('none', 'changed')
                for x in w:
                    P['files'][(f[1], f[2], x)] = f[3]
            else:
                P['bad'].append(it)
        except (IndexError, ValueError, AssertionError, ArithmeticError):
            P['bad'].append(it)
    return P


def mclock(P):
    h, mi = P['m'].split(':')
    return Decimal(int(h) * 3600 + int(mi) * 60)


def fmt(d):
    """a Decimal as written, trailing zeros dropped (G3)"""
    s = format(d.normalize(), 'f')
    return '0' if s in ('-0', '') else s


class PlantBook:
    """the planted book of one coin and stream ('B' or 'Q') as the card reads it (rule 4)"""

    def __init__(self, P, coin, w):
        m = mclock(P)
        self.lv = sorted([(m + x['t'], x['mid']) for x in P['levels'] if x['coin'] == coin and w in x['w']], key=lambda z: z[0])
        self.gaps = [(m + g['a'], m + g['b']) for g in P['gaps'] if g['coin'] == coin and w in g['w']]
        self.days = {k for rel, k in REL.items() if P['files'].get((coin, rel, w)) != 'none'}

    def has_day(self, k):
        return k in self.days

    def ingap(self, t):
        return any(a < t < b for a, b in self.gaps)

    def mid_at(self, t):
        v = Decimal(100)
        for tl, ml in self.lv:
            if tl <= t:
                v = ml
        return v

    def top(self, u):
        """(the stamp of the last row at or before u, its mid), or None"""
        lo = -DAY; best = None
        g = (u // TEN) * TEN if u >= 0 else -((-u) // TEN) * TEN
        if g > u:
            g -= TEN
        while g >= lo and (self.ingap(g) or g >= 2 * DAY):
            g -= TEN
        if g >= lo:
            best = g
        for tl, ml in self.lv:
            if tl <= u and lo <= tl < 2 * DAY and not self.ingap(tl) and (best is None or tl > best):
                best = tl
        return None if best is None else (best, self.mid_at(best))


def dayof(t):
    return math.floor(t / DAY)


def outcome(s, t0, side, card, book):
    """the value of setting s for a fire at t0 (seconds from 00:00 of D), our side +1/-1, its card (or None), the book: dict(value,
    known_at, stale) with known_at in seconds from 00:00 of D"""
    g = s['given']; H = int(s['horizon_min']) if s['horizon_min'] else 0
    if g == 'entry_min':
        return dict(value=str(math.floor((t0 - dayof(t0) * DAY) / 60)), known_at=t0, stale=False)   # rule 13
    if g.startswith('card_'):
        if card is None:
            return dict(value='EMPTY:NO_CARD', known_at=t0, stale=False)                         # rule 14
        res = card['res']                                                                         # rule 18: the card's resolved_t (edition 2)
        v = {'card_net': fmt(Decimal(card['net'])), 'card_trail': '1' if card['out'] == 'TRAIL_EXIT' else '0',
             'card_hold': str((Decimal(card['hold']) / 60).quantize(Q2, rounding=ROUND_HALF_UP)), 'card_outcome': card['out'],
             'card_mae': fmt(Decimal(card['mae'])), 'card_peak': fmt(Decimal(card['peak'])),
             'card_exit_min': str(math.floor((res - dayof(res) * DAY) / 60))}[g]                # rule 16: the minute of resolved_t's UTC day
        return dict(value=v, known_at=res, stale=False)
    end = t0 + 60 * H
    if any(not book.has_day(k) for k in range(dayof(t0 - 30), dayof(end) + 1)):
        return dict(value='EMPTY:NO_FILE', known_at=end, stale=False)                            # rule 17
    e = book.top(t0)
    if e is None or e[0] < t0 - 30:
        return dict(value='EMPTY:NO_TOP', known_at=end, stale=True)                              # rule 5
    p0 = e[1]
    if g == 'entry_px':
        return dict(value=fmt(p0), known_at=t0, stale=False)                                     # rule 15
    if g == 'entry_t':
        return dict(value=fmt(e[0] - dayof(t0) * DAY), known_at=t0, stale=False)
    ks = [H] if g in ('in_profit', 'move_at') else list(range(1, H + 1))                          # rules 7, 23
    mv = {}
    for k in ks:
        x = book.top(t0 + 60 * k)
        mv[k] = None if x is None or x[0] < t0 + 60 * k - 30 else side * (x[1] - p0) / p0 * 100 + 0   # rules 4, 6 (+ 0: no -0)
    E = lambda r, st: dict(value='EMPTY:' + r, known_at=end, stale=st)
    V = lambda v: dict(value=v, known_at=end, stale=False)
    if g == 'n_fin':
        return V(str(sum(1 for k in ks if mv[k] is not None)))                                   # rule 10
    if g == 'first_profit':
        for k in ks:
            if mv[k] is None:
                return E('NO_TOP', True)
            if mv[k] > 0:
                return V(str(k))
        return E('NOT_REACHED', False)                                                           # rule 11
    if any(mv[k] is None for k in ks):
        return E('NO_TOP', True)                                                                 # rule 7
    q = lambda d: str(d.quantize(Q4, rounding=ROUND_HALF_UP) + 0)                                    # G5: never -0.0000
    if g == 'in_profit':
        return V('1' if mv[H] > 0 else '0')                                                      # rule 8
    if g == 'move_at':
        return V(q(mv[H]))                                                                       # rule 23
    if g == 'peak':
        return V(q(max(mv.values())))
    if g == 'ride_peak':
        return V(q(-min(mv.values())))                                                           # rule 25
    if g == 'mae':
        return V(q(max(Decimal(0), -min(mv.values()))))
    if g == 'drawdown':
        top_ = max(mv.values()); ks_ = min(k for k in ks if mv[k] == top_)
        return V(q(top_ - min(mv[k] for k in ks if k >= ks_)))                                   # rule 9
    if g == 'share_profit':
        return V(q(Decimal(sum(1 for k in ks if mv[k] > 0)) / H))
    th = Decimal(s['threshold'])
    if g == 'reach':
        return V('1' if any(mv[k] >= th for k in ks) else '0')                                   # rule 12
    if g == 'never_below':
        return V('1' if all(mv[k] >= th for k in ks) else '0')
    if g == 'touch':
        return V('1' if any(mv[k] <= th for k in ks) else '0')
    raise ValueError(g)


def plant_fire(P, coin_col, at):
    """(t0 seconds from 00:00 of D, our side, card or None) of the case's fire"""
    m = mclock(P); f = coin_col.split(':')
    if f[0] == 'X':
        return m + (Decimal(at.split('+')[1]) if at != 'm' else 0), (1 if f[2] == 'LONG' else -1), None
    if f[0] == 'E':
        x = [y for y in P['fires'] if y['coin'] == f[1] and y['L'] == 'E' and y['mode'] == 'EXH'][0]     # rule 1: the engine's EXHAUSTION
        return m + x['t'], (-1 if x['up'] else 1), None                                              # rule 2: the fade
    cards = [y for y in P['pos'] if y['coin'] == f[1]]
    g = {}
    for c in cards:
        g.setdefault((math.floor(m + c['t']), c['side']), []).append(c)
    k = sorted(g)[0]; rep = sorted(g[k], key=lambda c: (c['ex'] != 'SL3_2h', c['ex']))[0]       # rule 1: SL3_2h represents
    return m + rep['t'], rep['side'], dict(rep, res=m + P['resolved'][rep['id']] if rep['id'] in P['resolved'] else m + rep['t'] + rep['hold'])


def answer(P, s, at='m', coin=None):
    """dict(value, flags, known_at (seconds from m), stale, variants) of setting s for the case's fire; None when the plant does not parse"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})             # rule 20
    t0, side, card = plant_fire(P, coin or 'P:ETH', at)
    c = (coin or 'P:ETH').split(':')[1]
    r = outcome(s, t0, side, card, PlantBook(P, c, 'B'))
    q = outcome(s, t0, side, card, PlantBook(P, c, 'Q'))                                           # rule 19
    return dict(value=r['value'], flags=[], known_at=float(r['known_at'] - mclock(P)), stale=r['stale'], variants={'V-QUOTES': q['value']})


class RealBook:
    """a coin's book_ticker (or quotes) of D-1, D and D+1 read apart from the readers (pandas, the prices as written): the top of rule 4"""

    def __init__(self, store, stream, symbol, D):
        import calendar, datetime, os
        import numpy as np, pandas as pd
        d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])); self.d0 = calendar.timegm(d.timetuple()) * 10**6
        self.days, T, B, A = set(), [], [], []
        for k in (-1, 0, 1):
            x = d + datetime.timedelta(days=k); p = os.path.join(store, '%s_%s_%s.csv.gz' % (stream, symbol, x.strftime('%Y-%m-%d')))
            if not os.path.isfile(p):
                continue
            self.days.add(k)
            df = pd.read_csv(p, usecols=['timestamp', 'ask_price', 'bid_price'], dtype={'timestamp': 'int64', 'ask_price': str, 'bid_price': str})
            ok = df['ask_price'].notna() & df['bid_price'].notna()
            df = df[ok]
            T.append(df['timestamp'].to_numpy()); B.append(df['bid_price'].to_numpy()); A.append(df['ask_price'].to_numpy())
        self.t = np.concatenate(T) if T else np.zeros(0, dtype='int64')
        self.b = np.concatenate(B) if B else np.zeros(0, dtype=object); self.a = np.concatenate(A) if A else np.zeros(0, dtype=object)
        self.np = np

    def has_day(self, k):
        return k in self.days

    def top(self, u):
        """u in seconds from 00:00 of D (Decimal): the last good row stamped at or before u, file order (a bad row: a price not above 0 or
        a crossed top, skipped)"""
        us = self.d0 + int((u * 10**6).to_integral_value(rounding='ROUND_FLOOR'))
        i = int(self.np.searchsorted(self.t, us, 'right')) - 1
        while i >= 0:
            b, a = Decimal(self.b[i]), Decimal(self.a[i])
            if b > 0 and a > 0 and b < a:
                return Decimal(int(self.t[i]) - self.d0) / 10**6, (b + a) / 2
            i -= 1
        return None


def real(D, for_root, coins):
    """the fires of D of the coins named (P: positions of rows_D and rows_D+1 with fd D, grouped by coin, whole second and trade_dir, the
    SL3_2h card representing; R: the replayed EXHAUSTION triggers of FIRES_D, rows with a coin, a dir, a mode and a number t), read
    apart from the reader: [(tag, name, coin, t0 seconds from 00:00 of D, side, card)]"""
    import calendar, csv, datetime, json, os
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])); d0 = Decimal(calendar.timegm(d.timetuple()))
    nd = (d + datetime.timedelta(days=1)).strftime('%Y%m%d'); out = []; g = {}
    for day in (D, nd):
        p = os.path.join(for_root, 'struct1_20260902', 'work', 'rows_%s.jsonl' % day)
        for ln in (open(p).read().splitlines() if os.path.isfile(p) else []):
            r = json.loads(ln, parse_float=str, parse_int=str)
            if r.get('fd') != D or r.get('coin') not in coins:
                continue
            t = Decimal(r['t']); key = (r['coin'], math.floor(t), r['trade_dir'])
            g.setdefault(key, []).append(dict(t=t - d0, res=Decimal(r['resolved_t']) - d0, side=1 if r['trade_dir'] == 'LONG' else -1, net=r['net_pct'], peak=r['peak_pct'],
                                              mae=r['mae_pct'], hold=int(Decimal(r['hold_s'])), out=r['outcome'], ex=r['exit_sys']))
    for (c, sec, td), cs in sorted(g.items()):
        rep = sorted(cs, key=lambda x: (x['ex'] != 'SL3_2h', x['ex']))[0]
        out.append(('P', '%s|%d|%s' % (c, sec, td), c, rep['t'], rep['side'], rep))
    import gzip
    ds = os.path.join(os.path.dirname(os.path.abspath(for_root)), 'db', 'data_storage'); p = None
    for q in (os.path.join(ds, 'layer2_fires_%s.jsonl' % D), os.path.join(ds, 'layer2_fires_%s.jsonl.gz' % D)):
        for _ in range(8):
            if not os.path.islink(q):
                break
            tq = os.readlink(q); q = tq if os.path.isabs(tq) else os.path.normpath(os.path.join(os.path.dirname(q), tq))
            if q.startswith('/Volumes/Expansion') and not os.path.isdir('/Volumes/Expansion'):
                q = os.path.expanduser('~/mnt/Expansion') + q[len('/Volumes/Expansion'):]
        if os.path.isfile(q):
            p = q; break
    seen = set()
    for ln in ((gzip.open(p, 'rt') if p.endswith('.gz') else open(p)).read().splitlines() if p else []):
        try:
            r = json.loads(ln, parse_float=str, parse_int=str)
        except ValueError:
            continue
        if not isinstance(r, dict) or not str(r.get('fid') or ''):
            continue
        fid = str(r['fid'])
        if fid in seen:
            continue
        seen.add(fid)
        try:
            t = Decimal(str(r.get('t')))
        except ArithmeticError:
            continue
        if r.get('mode') != 'EXHAUSTION' or r.get('trigger_type') not in ('CUSUM', 'CUSUM_W30', 'CUSUM_W40') or r.get('coin') not in coins or r.get('dir') not in ('LONG', 'SHORT') or not t.is_finite():
            continue
        out.append(('E', fid, r['coin'], t - d0, -1 if r['dir'] == 'LONG' else 1, None))
    return out
