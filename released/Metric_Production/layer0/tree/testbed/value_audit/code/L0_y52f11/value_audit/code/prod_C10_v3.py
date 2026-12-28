#!/usr/bin/env python3
"""prod_C10_v3.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 3 = prod_C10_v1.py f7b5e8edc14510ed with ONLY its producer import through code/edition_loader_v1.py, C13 = EL.load('C13'); no rule, line or name changed). Edition 1: prod_C10_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C10 price_legs, written from its card
registers/CARD_C10_V1.md (19 rules, OPEN O1 to O4 as applied) and its settings registers/SETTINGS_C10_V1.tsv (57 settings for 99
metrics), nothing else. Built on C13 minute_price (prod_C13_v1.py): it takes C13's rows of D-1 and D as arguments and reads no file of
its own. The dial (C9 rule 6) is computed here with sliding windows (monotonic queues over the last 120 minute ends); per coin and swing
size X (0.25, 0.5, 1 dial) one chain of legs from its cold start at the first minute of D-1 (rules 3 to 13); the market (rule 16).
Exact: prices Decimal, the dial and the thresholds Fraction, each quotient and median rounded once to 12 decimal places, half up, a tie
away from zero. No clock, no randomness, no file written.
  day(D, inputs=None)          every setting at the 1,440 minute ends of D, the coverage of S43 to S57 beside; inputs = {'C13': {D-1:
                               C13 day rows, D: C13 day rows}}; when None C10 calls prod_C13_v1.day for D-1 and D itself
  at(e_us, coin, inputs=None)  the read at a moment e: every setting at the last full minute; beside ('<setting>.fire_second_off') the
                               chain through the last minute end strictly before e stepped once more with C13's 60 s ending at e, under
                               the dial of C13's windows ending at e, e - 60 s, ... (C13's own Coin.trades_at gives those rows)
A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags); value an int or a Decimal. stamp_rows()
gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number)."""
import collections, copy, csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL; C13 = EL.load('C13')  # edition 3: C13 through the loader (code/edition_loader_v1.py)
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C10_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
SPEC = {s['setting']: (s['quantity'], Fraction(Decimal(s['swing_x'])), s['scope']) for s in SET}
XS = sorted({x for q, x, sc in SPEC.values()})                                        # M:blank_swing_x
COIN_SETS = [s for s in SPEC if SPEC[s][2] == 'coin']; MKT_SETS = [s for s in SPEC if SPEC[s][2] == 'market']
DIAL_W = 120; LAST_SWINGS = 8                                                         # M:r2_dial_120 M:r13_last_8
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED'}; STALE_S = 60; DEC = 12
REFUSED = C13.REFUSED                                                                 # M:r18_checksum
PRODUCER = [os.path.abspath(__file__)] + C13.PRODUCER + [SETTINGS]
OF = {'pullback share median': 'pullback share', 'up leg share': 'leg dir', 'big leg share': 'leg rel size',
      'leg rel size median': 'leg rel size', 'pullback rel median': 'pullback rel'}


def q12(x):
    """a Fraction rounded once to 12 decimal places, half up, a tie away from zero"""
    n, d = abs(x.numerator) * 10 ** DEC, x.denominator; q, r = divmod(n, d)
    if 2 * r >= d:
        q += 1                                                                        # M:r14_half_up_away_from_zero
    return Decimal(-q if x < 0 else q).scaleb(-DEC)


def med(xs):
    s = sorted(xs); k = len(s)
    return s[k // 2] if k % 2 else (s[k // 2 - 1] + s[k // 2]) / 2                  # M:r16_median


def index(*outs):
    """C13 rows (one or more days) -> {(coin, as_of): (close, high, low, known_at, flags) or (None, reason, stale)}"""
    ix = {}
    for out in outs:
        hi = {(r[0], r[1]): r for r in out.get('S02', [])}; lo = {(r[0], r[1]): r for r in out.get('S03', [])}
        for r in out.get('S01', []):
            k = (r[0], r[1])
            ix[k] = (None, r[5], bool(r[4])) if r[5] is not None else (r[2], hi[k][2], lo[k][2], r[3], [x for x in (r[6] or '').split(',') if x])
    return ix


def widths(ser):
    """per index the coin's 120-minute width pct (a Fraction) when it has a value there, else None: C9 rules 1 to 4 over the minute
    ends given, by monotonic queues of the window's highs and lows (rule 2)"""
    qh, ql, out = collections.deque(), collections.deque(), []
    for i, x in enumerate(ser):
        while qh and qh[0] <= i - DIAL_W:
            qh.popleft()
        while ql and ql[0] <= i - DIAL_W:
            ql.popleft()                                                              # M:r2_window_120_minute_ends
        if x[0] is None:
            out.append(None); continue
        while qh and ser[qh[-1]][1] <= x[1]:
            qh.pop()
        while ql and ser[ql[-1]][2] >= x[2]:
            ql.pop()
        qh.append(i); ql.append(i)
        out.append(100 * (Fraction(ser[qh[0]][1]) - Fraction(ser[ql[0]][2])) / Fraction(x[0]))   # M:r2_width_pct
    return out


def dial_of(ws_by_coin, ka_by_coin, n):
    """per index (the dial or None, its known_at or None): the median width of the coins with one, empty when none or 0"""
    out = []
    for i in range(n):
        ws = [w[i] for w in ws_by_coin.values() if w[i] is not None]
        d = med(ws) if ws else None
        out.append((d, max(k[i] for c, k in ka_by_coin.items() if ws_by_coin[c][i] is not None)) if d else (None, None))   # M:r2_dial_median M:r2_empty_dial
    return out


class Chain:
    """one coin's legs at one swing size (rules 3 to 13)"""

    def __init__(self, X, d0):
        self.X, self.d0, self.dir, self.swings, self.done, self.after = X, d0, None, [], [], []

    def pb(self, cl):
        if self.E == self.S:
            return Fraction(0)
        v = (self.E - cl) / (self.E - self.S) if self.dir > 0 else (cl - self.E) / (self.S - self.E)   # M:r6_pullback_share
        return Fraction(1) if v > 1 else (Fraction(0) if v < 0 else v)                # M:r6_clipped

    def begin(self, t, cl):
        self.dir, self.S, self.E, self.tE, self.begun, self.run, self.rec = 1, cl, cl, t, t, Fraction(0), None   # M:r3_cold_start_up_leg

    def step(self, t, hi, lo, cl, dial):
        self.after.append((t, hi, lo))
        k = 1 - self.X * dial / 100 if self.dir > 0 else 1 + self.X * dial / 100
        if (self.dir > 0 and lo <= self.E * k) or (self.dir < 0 and hi >= self.E * k):   # M:r4a_reversal_first
            self.swings.append(('H' if self.dir > 0 else 'L', self.E, self.tE, t))    # M:r4a_swing_confirmed
            if t >= self.d0:
                self.done.append((100 * abs(self.E - self.S) / self.S, self.rec))     # M:r10_completed_today
            if self.dir > 0:
                x = min(l for u, h, l in self.after); tx = next(u for u, h, l in self.after if l == x)   # M:r4a_new_extreme_lowest_low
            else:
                x = max(h for u, h, l in self.after); tx = next(u for u, h, l in self.after if h == x)
            self.dir, self.S, self.E, self.tE, self.begun = -self.dir, self.E, x, tx, t   # M:r4a_new_leg_begins_at_t
            self.after = [a for a in self.after if a[0] > tx]; self.rec = None; self.run = self.pb(cl)   # M:r9_new_leg_run
            return
        if (self.dir > 0 and hi > self.E) or (self.dir < 0 and lo < self.E):          # M:r4b_extreme_extends
            self.E, self.tE, self.after = (hi if self.dir > 0 else lo), t, []
            if self.run > 0:
                self.rec = self.run if self.rec is None else max(self.rec, self.run)   # M:r9_recovered
            self.run = self.pb(cl)
            return
        self.run = max(self.run, self.pb(cl))                                         # M:r9_run

    def values(self, t, cl):
        size = 100 * abs(self.E - self.S) / self.S                                    # M:r5_size
        H = [s[1] for s in self.swings if s[0] == 'H']; L = [s[1] for s in self.swings if s[0] == 'L']
        st = 0
        if len(H) > 1 and len(L) > 1:
            st = 1 if (H[-1] > H[-2] and L[-1] > L[-2]) else (-1 if (H[-1] < H[-2] and L[-1] < L[-2]) else 0)   # M:r7_structure
        sizes = [a for a, b in self.done]; recs = [b for a, b in self.done if b is not None]
        m_ = med(sizes) if sizes else None; typ = med(recs) if recs else None          # M:r10_median_size M:r12_typical
        tail = self.swings[-LAST_SWINGS:]

        def last_better(kind, better):
            pts = [s for s in tail if s[0] == kind]
            for j in range(len(pts) - 1, 0, -1):
                if better(pts[j][1], pts[j - 1][1]):
                    return (t - pts[j][2]) // MIN                                     # M:r13_minutes_since
            return None
        pb = None if self.E == self.S else self.pb(cl)
        return {'leg dir': self.dir, 'leg age': (t - self.begun) // MIN, 'leg size pct': size, 'pullback share': pb,   # M:r5_dir_age
                'swing structure': st, 'swing n today': sum(1 for s in self.swings if s[3] >= self.d0), 'swings total': len(self.swings),   # M:r8_today_total
                'prior legs n': len(sizes), 'prior legs median size pct': m_,
                'leg rel size': None if not sizes or m_ == 0 else size / m_,          # M:r11_rel_size
                'typical pullback share': typ, 'pullback rel': None if pb is None or not typ else pb / typ,   # M:r12_pullback_rel
                'min since higher low': last_better('L', lambda a, b: a > b), 'min since lower high': last_better('H', lambda a, b: a < b)}


def drive(ser, ends, dial, X, d0, upto=None):
    """a coin's chain over its minutes (rules 1 to 3): per index ('R', reason, stale) or ('V', values, flags, known_at); the chain
    and the dial known at the end"""
    ch, known, res = None, None, []
    for i, t in enumerate(ends):
        if upto is not None and t > upto:
            break
        if dial[i][0] is not None:
            known = dial[i][0]                                                        # M:r2_dial_carried
        x = ser[i]
        if x[0] is None:
            res.append(('R', x[1], x[2])); continue                                   # M:r1_skipped_minute M:r15_c13_reason
        if known is None:
            res.append(('R', 'NO_DIAL', False)); continue                             # M:r2_no_dial_yet M:r15_no_dial
        cl, hi, lo = Fraction(x[0]), Fraction(x[1]), Fraction(x[2])
        if ch is None:
            ch = Chain(X, d0); ch.begin(t, cl)
        else:
            ch.step(t, hi, lo, cl, known)
        res.append(('V', ch.values(t, cl), sorted(x[4]), max([x[3]] + ([dial[i][1]] if dial[i][1] is not None else []))))   # M:r15_flags M:r15_known_at
    return res, ch, known


REASON = {'pullback share': 'NO_RANGE', 'prior legs median size pct': 'NO_PRIOR_LEG', 'leg rel size': 'NO_PRIOR_LEG',
          'typical pullback share': 'NO_PULLBACK', 'min since higher low': 'NO_SWING', 'min since lower high': 'NO_SWING'}


def coin_value(q, r, P):
    """(reason or None, exact Fraction, value, known_at, stale, flags) of quantity q from a drive() result r at P"""
    if r[0] == 'R':
        return r[1], None, None, P, bool(r[2]), []
    v = r[1][q]
    if v is None:
        rs = REASON.get(q) or ('NO_RANGE' if r[1]['pullback share'] is None else 'NO_PULLBACK')   # M:r12_pullback_rel_reasons
        return rs, None, None, P, False, []
    if isinstance(v, int):
        return None, Fraction(v), v, r[3], False, r[2]
    return None, v, q12(v), r[3], False, r[2]                                         # M:r14_rounded_once


def coin_row(c, P, v):
    if v[0] is not None:
        return (c, P, None, P, v[4], v[0], '')                                        # M:r15_empty_no_flags
    return (c, P, v[2], v[3], False, None, ','.join(v[5]))


def market(q, vals, P):
    """rule 16: vals = [(coin, coin_value of OF[q])] -> (the market row, its coverage row)"""
    vis = [(c, v) for c, v in vals if v[0] is None]; left = {c: v[0] for c, v in vals if v[0] is not None}
    if not vis:
        rs = set(left.values()); common = (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY') if left else 'NO_ROSTER'   # M:r16_common_reason
        return ('MARKET', P, None, P, bool(left) and all(r in STALE_REASONS for r in left.values()), common, ''), ('MARKET', P, 0, P, False, None, '')
    xs = [v[1] for c, v in vis]
    if q == 'up leg share':
        x = Fraction(sum(1 for y in xs if y == 1), len(xs))                           # M:r16_up_leg_share
    elif q == 'big leg share':
        x = Fraction(sum(1 for y in xs if y > 1), len(xs))                            # M:r16_big_over_1
    else:
        x = med(xs)
    fl = sorted({f for c, v in vis for f in v[5]} | {'BAD_INPUT:%s' % c for c, r in left.items() if r == 'BAD_INPUT'})   # M:r16_flags
    return ('MARKET', P, q12(x), max(v[3] for c, v in vis), False, None, ','.join(fl)), ('MARKET', P, len(vis), P, False, None, '')


def coin_job(job):
    """every X's drive of one coin at every index (one coin per worker)"""
    c, ser, ends, dial, d0 = job
    return c, {X: drive(ser, ends, dial, X, d0)[0] for X in XS}


def rows_at(ks, points, got, coins, out, sfx=''):
    """the rows of every setting at the indices ks (of points) from every coin's drive results"""
    for k, P in zip(ks, points):
        for s in COIN_SETS:
            q, X, _ = SPEC[s]
            for c in coins:
                out.setdefault(s + sfx, []).append(coin_row(c, P, coin_value(q, got[c][X][k], P)))
        for s in MKT_SETS:
            q, X, _ = SPEC[s]
            row, cov = market(q, [(c, coin_value(OF[q], got[c][X][k], P)) for c in coins], P)
            out.setdefault(s + sfx, []).append(row)
            if not sfx:
                out.setdefault(s + '.coverage', []).append(cov)


def prepare(ix, coins, ends):
    """per coin its series over the minute ends, and the dial per index (rule 2)"""
    sers = {c: [ix.get((c, t), (None, 'NO_ROW', False)) for t in ends] for c in coins}
    ws = {c: widths(s) for c, s in sers.items()}
    ka = {c: [x[3] if x[0] is not None else None for x in s] for c, s in sers.items()}
    return sers, dial_of(ws, ka, len(ends))


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """every setting at the 1,440 minute ends of D (rule 19): ({name: [row]}, manifest text)"""
    Dp = C13.shift(D, -1); d0 = C13.day_start_us(D); ends = [d0 - 1440 * MIN + k * MIN for k in range(2880)]   # M:r1_minutes_of_D_minus_1_and_D
    ro = C13.roster(D, forensics); coins = [c for c, s in ro[2]] if ro else []      # M:r18_roster_of_D
    if inputs is None:
        a, m1 = C13.day(Dp, store, packs, forensics, workers, expected); b, m2 = C13.day(D, store, packs, forensics, workers, expected)
        inputs = {'C13': {Dp: a, D: b}, 'manifest': m1 + m2}
    sers, dial = prepare(index(*inputs['C13'].values()), coins, ends)
    jobs = [(c, sers[c], ends, dial, d0) for c in coins]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = dict(p.map(coin_job, jobs, chunksize=1))
    else:
        got = dict(coin_job(j) for j in jobs)
    out = {s: [] for s in COIN_SETS + MKT_SETS + [s + '.coverage' for s in MKT_SETS]}
    rows_at(range(1440, 2880), ends[1440:], got, coins, out)                          # M:r19_day_call
    return out, inputs.get('manifest', '')


def c13_points(coin, sym, pts, store=None, packs=None, expected=None):
    """C13's close, high and low of a coin at moments, each read by C13's own Coin on the moment's day"""
    out, src, by = {}, {}, {}
    for P in pts:
        by.setdefault(datetime.datetime.fromtimestamp(P // US, datetime.timezone.utc).strftime('%Y%m%d'), []).append(P)
    for d, ps in sorted(by.items()):
        c = C13.Coin(coin, sym, d, store, packs, expected); src.update(c.rt.sources); src.update(c.rl.sources)
        for P in ps:
            r = c.trades_at(P)
            out[(coin, P)] = (None, r[0], r[0] in C13.STALE_REASONS) if r[0] is not None else (r[1], r[2], r[3], r[5], ['%s:%s' % (f, coin) for f in r[6]])
    return out, src


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """the read at the moment e (rule 17): the coin named and the market at the last full minute, the fire step beside"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = C13.day_start_us(D); m_r = e_us - (e_us - d0) % MIN; before = m_r - MIN if m_r == e_us else m_r   # M:r17_strictly_before
    ro = C13.roster(D, forensics); coins = [c for c, s in ro[2]] if ro else []
    if ro is None:
        e = (coin, m_r, None, m_r, False, 'NO_ROSTER', '')
        return dict({s: e for s in COIN_SETS}, **{s: ('MARKET',) + e[1:] for s in MKT_SETS}), ''
    ends = [d0 - 1440 * MIN + k * MIN for k in range(2880) if d0 - 1440 * MIN + k * MIN <= m_r]
    fire = sorted(e_us - k * MIN for k in range(DIAL_W))
    if inputs is None:
        ix, files = {}, {}
        for c, sym in ro[2]:
            r, f = c13_points(c, sym, sorted(set(ends) | set(fire)), store, packs, expected); ix.update(r); files.update(f)
        man = ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in sorted(files.items())) + '%s@%s\n' % (os.path.basename(ro[0]), ro[1])
    else:
        ix, man = inputs['C13pts'], inputs.get('manifest', '')
    sers, dial = prepare(ix, coins, ends); fsers, fdial = prepare(ix, coins, fire); out, got, gotf = {}, {}, {}
    for c in coins:
        got[c], gotf[c] = {}, {}
        for X in XS:
            res, _, _ = drive(sers[c], ends, dial, X, d0); got[c][X] = res
            res_b, ch, known = drive(sers[c], ends, dial, X, d0, before)
            x = fsers[c][-1]; dd = fdial[-1][0] if fdial[-1][0] is not None else known    # M:r17_fire_dial
            if x[0] is None:
                gotf[c][X] = [('R', x[1], x[2])]
            elif dd is None:
                gotf[c][X] = [('R', 'NO_DIAL', False)]
            else:
                c2 = copy.deepcopy(ch); cl, hi, lo = Fraction(x[0]), Fraction(x[1]), Fraction(x[2])
                if c2 is None:
                    c2 = Chain(X, d0); c2.begin(e_us, cl)
                else:
                    c2.step(e_us, hi, lo, cl, dd)                                     # M:r17_one_more_step
                gotf[c][X] = [('V', c2.values(e_us, cl), sorted(x[4]), max([x[3]] + ([fdial[-1][1]] if fdial[-1][1] is not None else [])))]
    rows_at([len(ends) - 1], [m_r], got, coins, out); rows_at([0], [e_us], gotf, coins, out, '.fire_second_off')
    pick = lambda rows: next((r for r in rows if r[0] in (coin, 'MARKET')), None)
    return {k: pick(v) for k, v in out.items() if pick(v) is not None}, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest (C13's files), by name and sha16"""
    src = [('SOURCE_C10_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
