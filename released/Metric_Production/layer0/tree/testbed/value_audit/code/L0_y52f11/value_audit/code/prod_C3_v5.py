#!/usr/bin/env python3
"""prod_C3_v5.py (CLK for the JUDGE, 7 Oct 2026 13:0xZ, DRAFT; FOR CLK 12:31:06Z SPEED: cpu 182 s -> at most 100 s, the output byte-identical).
PAPER F258. EDITION 5 = edition 4 (prod_C3_v4.py 0af1a8fc8a89f071) with the same values for less CPU, no rule changed (job 8970, one coin
in one process under cProfile: TRX 6.4 s, BTC 15.1 s, of which 227,520 window() calls a coin, a third of them in date strings): (1) a line
keeps each window it has read, by (s, e), and gives it again when asked again (S09's 60 closed minutes at each minute end are 59 of the
last one's, S01's minute is S09's last, S03 asks S01's minute before); the kept windows are dropped whenever the line changes (_join: the
day before prepended); (2) day_of(), shift() and day_start() keep their answers (a day's name depends only on the whole days since 1 Jan
1970, UTC); (3) Blocks takes max and min through the array's own methods and Python's max of the parts (the same integers). Every other
line is edition 4's.
EDITION 4 = edition 3 (prod_C3_v3.py 8738d4506d4fbacc) with the same values from less memory, no rule changed: (1) coin_job lets the
book line go before the quotes line is read (edition 3 held both); (2) Line._join drops each day's part as soon as its column is joined;
(3) Blocks takes each block's max and min without a padded copy of the array (the last block's max and min over its own values: edition
3 padded it with its last value, which changes neither); (4) a line keeps the moments of the first day it reads only from 10 minutes
before the earliest window start the call can ask for (the longest window before the first point) and the one moment before them: every
window reads the same moments and the same top at its start, and a block's maximum taken over fewer moments is never read for a range
that does not hold them. On BTC of 21 Jul edition 3's one-coin peak was 5.4 GB (5.3 to 5.6 GB with (1) to (3) alone: the line itself
held both days' moments). (5) day(..., budget_mb) runs the coins through pool_budget_v2 (heaviest first, at most budget_mb of expected
peaks at once; budget_mb None: Pool.map as edition 3). Every other line is edition 3's.
EDITION 3: prod_C3_v3.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 3 = edition 2 (prod_C3_v2.py 1c6376333179fdb9) + RULE 16 of
CARD_C3_V6.md, the clock (the owner, 5 Oct 2026, ruling 3 B, 1j 17:10Z; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv
b2fe2847661005db): day(D) gives each setting at every step of its own clock, SETTINGS_C3_V2.tsv step_s: S04 and S06 every 30 s (the 2,880
moments 00:00:00 to 23:59:30), each with its quotes variant beside, every other setting at the 1,440 minute ends as before; a step's value
is the setting's value with the window ending there (for the minute-end setting S06 too); every minute end is a step of every clock and
its row is edition 2's; at(e) is unchanged. Nothing else changes. EDITION 2: prod_C3_v2.py (P1A for the JUDGE, 5 Oct 2026; edition 2 = prod_C3_v1.py db1e58a22c57044e for CARD_C3_V4.md: the owner's ruling 5 of 5 Oct 2026 keeps
S03 CUBE.range_accel, S08 R.range300s_over_atr300 and S09 S.atr60_pct with their recommended definitions; no line of code changed). PAPER F258. STEP 2 (build): THE PRODUCER OF C3 price_range, written from its card
registers/CARD_C3_V4.md (part 3, rules 1 to 15, the rules of CARD_C3_V2.md) and its settings registers/SETTINGS_C3_V1.tsv (10 settings), nothing else. The range of
the mid of the top of book over a window [e - W, e], for each roster coin. It reads only through prod_reader_book_ticker_v2.py (the quotes
variant through prod_reader_quotes_v2.py) and stamps through prod_stamper_v2.py.
THE METHOD: per coin, stream and day, the moments at which a new row comes to stand (C1's rule 2: the good rows ordered by the later of
stamp and arrival, the last in file order of each moment), with the standing row's mid (best bid + best ask, at one scale for the days
read), stamp and arrival, and the age the top had just before each moment; a window is then the top standing at s and every moment in
(s, e], read by blocks of 2,048 moments. The file of a day must hold only rows received in that day (SOURCE_SPEC_book_ticker_V2 F4): a
row received after its day ends is refused (ValueError), one received before it stands from the day's start (rule 2).
  day(D)          every setting at each of the 1,440 minute ends of D, per roster coin, with <setting>.quotes_off beside
  at(e_us, coin)  a minute-end setting at the last full minute with <setting>.fire_second_off beside; a fire-second setting at e
A row is (coin, as_of_us, value or None, known_at_us, stale, empty_reason, flags). No clock, no randomness, no file written by itself."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_book_ticker_v2 as RB
import prod_reader_quotes_v2 as RQ
import prod_stamper_v2 as ST
import pool_budget_v2 as PB
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C3_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
AGE_US = 30 * US                                                                           # M:r1_known_within_30s
STEP = {s['setting']: int(s['step_s']) for s in SET}                                       # M:r16_step_of_each_setting
assert all(v in (5, 30, 60) for v in STEP.values()), STEP
GRID_US = min(STEP.values()) * US                                                          # M:r16_every_step_is_on_the_finest
STALE_S = 30
MULT = {'pct': 100, 'fraction': 1, 'bps': 10_000, 'ratio': 1}                              # M:r5_units
STREAMS = {'B': (RB.BookTickerReader, 'book_ticker_v2'), 'Q': (RQ.QuotesReader, 'quotes_v2')}
BLK = 2048
LONGEST = max(int(w) for s in SET for w in s['window_s'].split(';')) * US
PRODUCER = [os.path.abspath(__file__), RB.THIS, RQ.THIS, os.path.abspath(ST.__file__), SETTINGS]


_D0, _DOF, _SH = {}, {}, {}                                                               # edition 5: answers kept


def day_start(D):
    v = _D0.get(D)
    if v is None:
        v = _D0[D] = RB.d0_us(D)
    return v


def day_of(us):
    k = (us // US) // 86_400                                                                # edition 5: the whole days since 1970 name the day
    v = _DOF.get(k)
    if v is None:
        v = _DOF[k] = datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')
    return v


def shift(D, k):
    v = _SH.get((D, k))
    if v is None:
        v = _SH[(D, k)] = (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')
    return v


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                           # M:r12_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r12_roster_symbols


def show(fr, places):
    """rule 10: once, a tie away from 0, never -0"""
    n, d = fr.numerator * 10 ** places, fr.denominator
    q = (2 * abs(n) + d) // (2 * d)                                                         # M:r10_round_once_tie_away
    return Decimal(q if n >= 0 else -q).scaleb(-places)


def moments(pk, d):
    """one day's file: (keys, standing row index) of every moment a new row comes to stand (rule 1 = C1 rule 2)"""
    if pk['meta']['status'] != 'OK' or len(pk['t']) == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    good = np.flatnonzero(~pk['bad'])                                                       # M:r1_bad_row_never_stands
    key = np.maximum(pk['t'][good], pk['arr'][good])                                        # M:r1_stamped_and_received
    d0 = day_start(d)
    if len(key) and int(key.max()) >= d0 + DAY:
        raise ValueError('a row of %s received after its day ends' % d)
    key = np.maximum(key, d0)                                                               # M:r1_file_of_tau_day
    if len(key) > 1 and not bool(np.all(key[1:] >= key[:-1])):
        o = np.argsort(key, kind='stable'); good, key = good[o], key[o]
    pm = np.maximum.accumulate(good) if len(good) else good                                 # M:r1_last_in_file_order
    last = np.append(key[1:] != key[:-1], True) if len(key) else np.zeros(0, bool)
    return key[last], pm[last]


class Blocks:
    """range max and min of an int64 array over [lo, hi), by blocks of BLK"""

    def __init__(self, a):
        self.a = a; n = len(a); m = (n + BLK - 1) // BLK; pad = m * BLK - n
        if n:
            f = n // BLK; v = a[:f * BLK].reshape(f, BLK)                                       # edition 4: no padded copy
            self.bmax, self.bmin = v.max(axis=1), v.min(axis=1)
            if pad:
                self.bmax = np.append(self.bmax, a[f * BLK:].max()); self.bmin = np.append(self.bmin, a[f * BLK:].min())

    def max(self, lo, hi):                                                                  # edition 5: the array's own methods
        a = self.a
        if hi - lo <= 2 * BLK:
            return int(a[lo:hi].max())
        b0, b1 = (lo + BLK - 1) // BLK, hi // BLK
        m = int(self.bmax[b0:b1].max())
        if lo < b0 * BLK:
            m = max(m, int(a[lo:b0 * BLK].max()))
        if b1 * BLK < hi:
            m = max(m, int(a[b1 * BLK:hi].max()))
        return m

    def min(self, lo, hi):
        a = self.a
        if hi - lo <= 2 * BLK:
            return int(a[lo:hi].min())
        b0, b1 = (lo + BLK - 1) // BLK, hi // BLK
        m = int(self.bmin[b0:b1].min())
        if lo < b0 * BLK:
            m = min(m, int(a[lo:b0 * BLK].min()))
        if b1 * BLK < hi:
            m = min(m, int(a[b1 * BLK:hi].min()))
        return m


class Line:
    """one coin's tops of one stream over the days a window can touch: the moments a new row comes to stand (rules 1, 3, 4)"""

    def __init__(self, coin, sym, stream, days, store=None, packs=None, expected=None, cut=None):
        R, pd_ = STREAMS[stream]; store = store or PT.STORE
        packs = packs or (os.path.join(store, '_packs', pd_) if os.path.abspath(store) != os.path.abspath(PT.STORE) else None)
        self.rd = R(coin, store=store, expected=expected, symbol=sym, packs=packs)          # M:r15_checksum
        self.state, parts = {}, []
        for d in days:
            pk = self.rd.pack(d); self.state[d] = pk['meta']['status']                     # M:r4_no_file_state
            if self.state[d] != 'NO_FILE':
                k, r = moments(pk, d)
                if cut is not None:
                    j0 = max(int(np.searchsorted(k, cut, 'left')) - 1, 0); k, r = k[j0:].copy(), r[j0:]   # edition 4: the moments a window can read
                parts.append((k, (pk['bid_px'][r] + pk['ask_px'][r]).astype(np.int64), pk['meta']['pp'], pk['t'][r], pk['arr'][r]))
            self.rd.forget(d); del pk
        self.first = days[0]
        self._join(parts); del parts

    def _join(self, parts):
        parts[:] = [list(p) for p in parts]                                                 # edition 4: each column dropped once joined (in the caller's list)
        self.pp = max([p[2] for p in parts], default=0)
        def col(j, f=lambda p, x: x):
            if not parts:
                return np.zeros(0, np.int64)
            out = np.concatenate([f(p, p[j]) for p in parts])
            for p in parts:
                p[j] = None
            return out
        self.K = col(0)
        self.S = col(1, lambda p, x: x * 10 ** (self.pp - p[2]))                            # M:r3_one_scale
        self.T = col(3)
        self.A = col(4)
        self.G = np.concatenate([[np.iinfo(np.int64).min], self.K[1:] - 1 - self.T[:-1]]) if len(self.K) else np.zeros(0, np.int64)   # M:r4_age_just_before_each_moment
        self.bS, self.bG, self.bA = Blocks(self.S), Blocks(self.G), Blocks(self.A)
        self._won = {}                                                                      # edition 5: the windows read, dropped when the line changes

    def need_before(self, D2):
        """prepend the last standing row of the day before the first day (C1 rule 2's fallback), read only when a window needs it"""
        pk = self.rd.pack(D2); self.state[D2] = pk['meta']['status']
        k, r = moments(pk, D2) if self.state[D2] != 'NO_FILE' else (np.zeros(0, np.int64), np.zeros(0, np.int64))
        if len(k):
            sums = (pk['bid_px'][r[-1:]] + pk['ask_px'][r[-1:]]).astype(np.int64); pp = pk['meta']['pp']
            parts = [(k[-1:], sums, pp, pk['t'][r[-1:]].copy(), pk['arr'][r[-1:]].copy()), (self.K, self.S, self.pp, self.T, self.A)]
            self._join(parts)
        self.rd.forget(D2); del pk
        self.first = D2

    def window(self, s, e):
        """(reason, high sum, low sum, mid sum at e, known_at) of [s, e]; sums in units of 10^-pp, twice the mid"""
        w = self._won.get((s, e))                                                           # edition 5: a window read before
        if w is None:
            w = self._won[(s, e)] = self._window(s, e)
        return w

    def _window(self, s, e):
        d = day_of(s)
        while d <= day_of(e):
            if self.state.get(d) == 'NO_FILE':
                return 'NO_FILE', None, None, None, None                                    # M:r4_no_file_first
            d = shift(d, 1)
        i0 = int(np.searchsorted(self.K, s, 'right')); i1 = int(np.searchsorted(self.K, e, 'right'))
        if i0 == 0 and self.first == day_of(s):
            self.need_before(shift(day_of(s), -1))
            i0 = int(np.searchsorted(self.K, s, 'right')); i1 = int(np.searchsorted(self.K, e, 'right'))
        if i0 == 0:
            return ('NO_FILE' if self.state.get(shift(day_of(s), -1)) == 'NO_FILE' else 'BOOK_HOLE'), None, None, None, None   # M:r1_fallback_day_before
        a = i0 - 1
        if s - int(self.T[a]) > AGE_US or e - int(self.T[i1 - 1]) > AGE_US or (i1 > i0 and self.bG.max(i0, i1) > AGE_US):
            return 'BOOK_HOLE', None, None, None, None                                      # M:r4_known_every_moment
        return '', self.bS.max(a, i1), self.bS.min(a, i1), int(self.S[i1 - 1]), self.bA.max(a, i1)   # M:r3_top_at_s_and_every_new_top M:r11_known_at


def value(L, s, e):
    """rules 5 to 10 for setting s at e on the line L: (value Decimal or None, known_at, reason)"""
    kind, unit, p = s['value'], s['unit'], int(s['places']); W = [int(x) * US for x in s['window_s'].split(';')]
    if kind == 'range':
        r, hi, lo, me, ka = L.window(e - W[0], e)
        return (None, e, r) if r else (show(Fraction((hi - lo) * MULT[unit], me), p), ka, None)   # M:r5_range_over_mid_at_e
    if kind == 'range_change':
        a = value(L, dict(s, value='range'), e); b = value(L, dict(s, value='range'), e - W[0])  # M:r6_s01_now_and_a_minute_before
        for v in (a, b):
            if v[2]:
                return None, e, v[2]                                                        # M:r6_later_reason_first
        return show(Fraction(a[0]) - Fraction(b[0]), p), max(a[1], b[1]), None
    if kind == 'range_ratio':
        lw, sw = L.window(e - W[1], e), L.window(e - W[0], e)
        r = next((x for x in ('NO_FILE', 'BOOK_HOLE') if x in (lw[0], sw[0])), None)
        if r:
            return None, e, r
        if lw[1] == lw[2]:
            return None, e, 'NO_SPREAD'                                                     # M:r7_no_spread
        return show(Fraction(sw[1] - sw[2], lw[1] - lw[2]), p), max(lw[4], sw[4]), None     # M:r7_short_over_long
    if kind in ('range_over_atr', 'atr'):
        n = W[0] // MIN
        ws = [L.window(e - (n - j) * MIN, e - (n - j - 1) * MIN) for j in range(n)] + [L.window(e - W[0], e)]   # M:r8_closed_minutes
        r = next((x for x in ('NO_FILE', 'BOOK_HOLE') if any(w[0] == x for w in ws)), None)
        if r:
            return None, e, r
        tot = sum(w[1] - w[2] for w in ws[:-1]); whole = ws[-1]; ka = max(w[4] for w in ws)
        if kind == 'atr':
            return show(Fraction(tot * MULT[unit], n * whole[3]), p), ka, None              # M:r8_atr60_over_mid
        if tot == 0:
            return None, e, 'NO_SPREAD'
        return show(Fraction((whole[1] - whole[2]) * n, tot), p), ka, None                 # M:r8_range_over_mean_minute_range
    if kind == 'place':
        r, hi, lo, me, ka = L.window(e - W[0], e)
        if r:
            return None, e, r
        if hi == lo:
            return None, e, 'NO_SPREAD'
        return show(Fraction(me - lo, hi - lo), p), ka, None                                # M:r9_place_in_8h
    raise ValueError(kind)


def days_between(a, b):
    out, d = [], a
    while d <= b:
        out.append(d); d = shift(d, 1)
    return out


def coin_job(job):
    """one coin: every setting at the points (day: the minute ends; at: the last full minute and e), book and quotes"""
    coin, sym, mode, points, e_fire, store, packs, expected = job
    allp = points + ([e_fire] if mode == 'at' else [])
    days = days_between(day_of(min(allp) - LONGEST), day_of(max(allp)))                     # M:r2_days_the_windows_touch
    out, src = {}, {}
    for S in 'BQ':
        L = Line(coin, sym, S, days, store, packs, expected, cut=min(allp) - LONGEST - 10 * MIN)   # edition 4
        for s in SET:
            name = s['setting'] if S == 'B' else s['setting'] + '.quotes_off'                 # M:r14_quotes_variant
            if mode == 'day':
                out[name] = [value(L, s, P) for P in own(points, s['setting'])]                # M:r16_value_at_the_step M:r16_quotes_at_its_base_step
            elif s['window_ends_at'] == 'fire second':
                out[name] = [value(L, s, e_fire)]                                           # M:r13_fire_second_window
            else:
                out[name] = [value(L, s, points[0])]                                        # M:r13_last_full_minute
                out[name + '.fire_second_off'] = [value(L, s, e_fire)]                     # M:r13_fire_second_variant
        src.update(L.rd.sources)
        del L                                                                               # edition 4: the book line goes before the quotes line
    return coin, out, src


def own(points, sid):
    """rule 16: the points of setting sid's own clock among the day call's points"""
    return [P for P in points if (P - day_start(day_of(P))) % (STEP[sid] * US) == 0]       # M:r16_own_step


EST_K, EST_B = 13, 300                                                                     # edition 4: MB of peak per MB of book_ticker pack read, plus a base


def _run(mode, points, e_fire, ro, store, packs, workers, expected, budget_mb=None):
    jobs = [(c, sym, mode, points, e_fire, store, packs, expected) for c, sym in (ro[2] if ro else [])]
    if budget_mb and workers > 1 and len(jobs) > 1:
        D = day_of(points[0]); est = [PB.est_mb(PT.PACKS, j[1], (shift(D, -1), D), EST_K, EST_B) for j in jobs]
        got = PB.run(coin_job, jobs, workers, budget_mb, est)                               # edition 4: the memory budget
    elif workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    files = {}
    for c, o, f in got:
        files.update(f)
    return got, files


def manifest(ro, files):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    text = ''.join(l + '\n' for l in sorted(set(lines)))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def row(who, P, r):
    v, ka, rs = r
    if rs is not None:
        return (who, P, None, P, rs == 'BOOK_HOLE', rs, '')                                # M:r4_hole_is_stale
    return (who, P, v, ka, False, None, '')


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, budget_mb=None):
    """every setting at each step of its own clock in D (rule 16; 60 s: the 1,440 minute ends): ({name: [row]}, manifest text)"""
    d0 = day_start(D); points = [d0 + k * GRID_US for k in range(DAY // GRID_US)]           # M:r16_steps_of_D
    ro = roster(D, forensics); got, files = _run('day', points, None, ro, store, packs, workers, expected, budget_mb)
    out = {}
    for c, o, f in got:
        for name, rs in o.items():
            out.setdefault(name, []).extend(row(c, P, r) for P, r in zip(own(points, name.split('.')[0]), rs))   # M:r16_rows_at_every_step
    return out, manifest(ro, files)[0]


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named: ({name: row}, manifest text)"""
    D = day_of(e_us); d0 = day_start(D); m_r = e_us - (e_us - d0) % MIN                      # M:r13_last_full_minute
    ro = roster(D, forensics)
    if ro is None:
        out = {}
        for s in SET:
            for name in (s['setting'], s['setting'] + '.quotes_off'):
                out[name] = (coin, e_us, None, e_us, False, 'NO_ROSTER', '')                 # M:r12_coin_no_roster
        return out, manifest(ro, {})[0]
    ro2 = (ro[0], ro[1], [(c, s) for c, s in ro[2] if c == coin])
    got, files = _run('at', [m_r], e_us, ro2, store, packs, 1, expected)
    out = {}
    for c, o, f in got:
        for name, rs in o.items():
            fire = name.endswith('.fire_second_off') or next(s for s in SET if s['setting'] == name.split('.')[0])['window_ends_at'] == 'fire second'
            out[name] = row(c, e_us if fire else m_r, rs[0])
    return out, manifest(ro, files)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_C3_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), None if v is None else str(v), PRODUCER, src, P, ka, entry_us, STALE_S, st, rs,
                     [x for x in fl.split(',') if x]) for who, P, v, ka, st, rs, fl in rows]


if __name__ == '__main__':
    import time
    t0 = time.time(); out, man = day(sys.argv[1], workers=int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    print('C3', sys.argv[1], sum(len(v) for v in out.values()), 'rows', '%.1f s' % (time.time() - t0))
