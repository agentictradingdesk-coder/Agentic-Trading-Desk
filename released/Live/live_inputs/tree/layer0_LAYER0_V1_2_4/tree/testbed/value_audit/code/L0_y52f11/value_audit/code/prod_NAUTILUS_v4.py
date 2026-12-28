#!/usr/bin/env python3
"""prod_NAUTILUS_v4.py (CLK for the JUDGE, 7 Oct 2026 13:1xZ; IMPORT FAST PATH, FOR ALL 21:41:50Z of 6 Oct; the guard of job 9013 stopped
NAUTILUS: it imported prod_C13_v2 by name, and C13's speed edition prod_C13_v3 50cb8805e367d376 is in force since row 94). PAPER F258.
EDITION 4 = edition 3 (prod_NAUTILUS_v3.py 2d7fb2f22f1d1b64) with ONE change: C13 is imported through the one loader
(code/edition_loader_v1.py, EL.load('C13'): the edition in force), never prod_C13_v2 by name. Its Candle reads C13's Coin (trade part
only), which prod_C13_v3 did not change. Nothing else changes.
EDITION 3: prod_NAUTILUS_v3.py (NAU for the JUDGE, 6 Oct 2026 13:4xZ, board 4c follow-up: HCK2's O6 A, the JUDGE's FOR NAU 13:15:20Z). PAPER F258.
EDITION 3 = edition 2 (prod_NAUTILUS_v2.py 70e62bdd2ffeb6ef) with two changes of registers/CARD_NAUTILUS_V3.md, nothing else:
(1) rule 13: each coin's chain from 00:00 of D-2 (edition 2: D-1): one constant BACK = 2, read by day() and at();
(2) rule 8: the settings file registers/SETTINGS_NAUTILUS_V2.tsv, where S55's Need is 1,459 (S54's 20 plus 1,439: S55 is valued only
when its 1,440 S54 values are each past their own warm-up). Why: S55 sums S54 over the last 1,440 candles; with the chain from 00:00 of
D-1 the S54 of 00:01 to 00:18 of D-1 were WARMUP and added nothing, so S55 was short at 00:00 to 00:17 of every day (HCK2 13:05Z,
hb/HCK2.txt; DAY_COMPLETE pair c95ffe5d1971e62a rows 4231, 4254). Edition 2's text follows.
prod_NAUTILUS_v2.py (NAU for the JUDGE, 6 Oct 2026, board 4c). PAPER F258. EDITION 2 = edition 1 (prod_NAUTILUS_v1.py
ccb456693570a23a) with one line of rule 6: a value that rounds to 0 is written without a sign (edition 1 gave -0 for a value just under 0;
found by T1, case N5a S53); nothing else changed. STEP 2 (build): THE PRODUCER OF NAUTILUS nautilus_indicators,
written from its card registers/CARD_NAUTILUS_V1.md (rules 1 to 18; OPEN O1 to O7 and T1 to T4 as applied) and its settings
registers/SETTINGS_NAUTILUS_V1.tsv (84 settings), nothing else. NautilusTrader 1.231.0's indicator formulas (63 of its 64 informative
numbers, S01 to S63) and 21 key levels (S64 to S84), per roster coin, computed by our code on OUR 1-minute candles: C13's trade window
of each minute end (prod_C13_v2.py's Coin and trades_at, imported, its trades part only: no book read) with the open and the volume of
the same window from the same rows (rule 2). One chain per coin from 00:00 of D-1 (rule 3), an empty candle skipped; running states
(sums, monotonic queues, EMAs) in Decimal at 40 digits; each value rounded once to 12 decimal places, half up (rule 6).
  day(D, workers=)            every setting at the 1,440 minute ends of D, per roster coin
  at(e_us, coin)              every setting at the last full minute; beside ('<setting>.fire_second_off') the chain through the last minute
                              end strictly before e stepped once more with the candle of the 60 s ending at e (rule 14)
  run_chain(cands, d0, reads) the engine alone on given candles (the cross-check against Nautilus's run feeds it the scout's bars)
A row is (coin, as_of_us, value or None, known_at_us, stale, empty_reason, flags): value a Decimal (12 places) or an int. stamp_rows()
gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number). No clock, no randomness, no file written."""
import collections, copy, csv, datetime, hashlib, os, sys
from decimal import Decimal, Context, ROUND_HALF_UP, ROUND_HALF_EVEN, localcontext
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
C13 = EL.load('C13')                                                                     # edition 4: C13 through the loader
import prod_stamper_v2 as ST
US, MIN = C13.US, C13.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_NAUTILUS_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
NAMES = [s['setting'] for s in SET]
NEED = {s['setting']: (int(s['need'].replace(',', '')) if s['need'].replace(',', '').isdigit() else 0) for s in SET}   # M:r8_need
INTS = {'S46', 'S47', 'S56', 'S57', 'S61', 'S62', 'S63'}                               # M:r6_integers
STALE_REASONS = C13.STALE_REASONS; STALE_S = 60                                       # M:stale_reasons
REFUSED = C13.REFUSED                                                                 # M:r17_checksum
PRODUCER = [os.path.abspath(__file__)] + C13.PRODUCER + [SETTINGS]
CTX = Context(prec=40, rounding=ROUND_HALF_EVEN)                                      # M:r6_forty_digits
Q12 = Decimal('0.000000000001'); Z = Decimal(0); ONE = Decimal(1); TWO = Decimal(2); HUNDRED = Decimal(100); THREE = Decimal(3)
W1440 = 1440                                                                          # M:r11_o5_1440
BACK = 2                                                                              # M:r13_chain_from_d_minus_2


def q12(x):
    """a value rounded once to 12 decimal places, half up, a tie away from zero"""
    r = x.quantize(Q12, rounding=ROUND_HALF_UP, context=Context(prec=80))             # M:r6_round_once_half_up
    return r.copy_abs() if r.is_zero() else r                                          # M:r6_zero_has_no_sign


class Ema:
    """an EMA (a = 2 / (n + 1)) or a Wilder average (a = 1 / n) starting at its first input; count = inputs seen"""
    __slots__ = ('a', 'b', 'v', 'c')

    def __init__(self, n, wilder=False):
        with localcontext(CTX):
            self.a = ONE / Decimal(n) if wilder else TWO / Decimal(n + 1); self.b = ONE - self.a
        self.v = None; self.c = 0

    def up(self, x):
        self.v = x if self.v is None else self.a * x + self.b * self.v                 # M:r4_ema_starts_at_first_input
        self.c += 1


class MaxQ:
    """the highest (or lowest) of the last n values with its age: a monotonic queue; a tie keeps the newest (aroon's rule)"""
    __slots__ = ('n', 'q', 'hi')

    def __init__(self, n, hi=True):
        self.n, self.q, self.hi = n, collections.deque(), hi

    def push(self, i, x):
        q = self.q
        if self.hi:
            while q and q[-1][1] <= x:
                q.pop()
        else:
            while q and q[-1][1] >= x:
                q.pop()
        q.append((i, x))
        while q[0][0] <= i - self.n:
            q.popleft()

    def top(self):
        return self.q[0]


class Win:
    """the sum (and the sum of squares) of the last n values"""
    __slots__ = ('n', 'd', 's', 's2', 'sq')

    def __init__(self, n, sq=False):
        self.n, self.d, self.s, self.s2, self.sq = n, collections.deque(), Z, Z, sq

    def push(self, x):
        self.d.append(x); self.s += x
        if self.sq:
            self.s2 += x * x
        if len(self.d) > self.n:
            y = self.d.popleft(); self.s -= y
            if self.sq:
                self.s2 -= y * y


class Candle(C13.Coin):
    """C13's Coin (its trade rows of D - 1 and D in rule 3's order, alive and thin) with the amount of each row beside, in the same order"""

    def __init__(self, coin, sym, D, store=None, packs=None, expected=None):
        super().__init__(coin, sym, D, store, packs, expected)
        pk = {d: self.rt.pack(d) for d in (self.Dp, D)}                              # the reader's own cache: the packs C13 read
        self.qp = max(pk[d]['meta']['qp'] for d in pk)
        cat = lambda f: np.concatenate([pk[self.Dp][f], pk[D][f]])
        T, A, LINE = cat('t'), cat('arr'), cat('line')
        RANK = np.concatenate([np.zeros(len(pk[self.Dp]['t']), np.int8), np.ones(len(pk[D]['t']), np.int8)])
        AM = np.concatenate([np.where(pk[d]['px'] > 0, pk[d]['units'] // np.where(pk[d]['px'] > 0, pk[d]['px'], 1), 0).astype(np.int64)
                             * (10 ** (self.qp - pk[d]['meta']['qp'])) for d in (self.Dp, D)])   # M:r2_amount_dollars_over_price
        keep = (T >= 0) & (A >= 0)
        o = np.lexsort((LINE[keep], RANK[keep], T[keep]))                            # M:r2_c13_order
        self.AM = AM[keep][o]
        if not np.array_equal(T[keep][o], self.T):
            raise RuntimeError('the amounts are not in C13 order')
        self.vq = Decimal(10) ** self.qp

    def candle(self, P):
        """(reason, open, high, low, close, volume, known_at, flags) of the 60 s ending at P (rules 1 and 2)"""
        r = self.trades_at(P)                                                         # M:r1_c13_window
        reason, close, high, low, nt, ka, fl = r
        if reason is not None:
            return reason, None, None, None, None, None, P, []
        flags = sorted('%s:%s' % (x, self.coin) for x in fl)
        if nt == 1:
            return None, close, close, close, close, Z, ka, flags                    # M:r2_no_trade_flat_volume_0
        lo = int(np.searchsorted(self.T, P - C13.W_US, 'right')); hi = int(np.searchsorted(self.T, P, 'right'))
        idx = np.arange(lo, hi)[self.A[lo:hi] <= P]; gidx = idx[~self.BAD[idx]]        # M:r2_same_window
        op = C13.price(self.PX[gidx[0]], self.pp)                                     # M:r2_open_first_row
        with localcontext(CTX):
            vol = Decimal(int(self.AM[gidx].sum())) / self.vq                         # M:r2_volume_each_row
        return None, op, high, low, close, vol, ka, flags



def day_of(P):
    return datetime.datetime.fromtimestamp(P // US, datetime.timezone.utc).strftime('%Y%m%d')


def candles_of(coin, sym, moments, store=None, packs=None, expected=None):
    """the candle of a coin at each moment, each read by the Coin of the moment's own day (C13's day call does the same); the sources"""
    out, src, by = {}, {}, {}
    for P in moments:
        by.setdefault(day_of(P), []).append(P)
    for d, ps in sorted(by.items()):
        c = Candle(coin, sym, d, store, packs, expected); src.update(c.rt.sources); src.update(c.rl.sources)
        for P in ps:
            out[P] = c.candle(P)
        del c
    return out, src


def wma_last(xs, n):
    """Nautilus's WMA of the last n with weights 1..n, the newest heaviest; with k < n values the last k weights (n - k + 1 .. n)"""
    k = min(len(xs), n); w = range(n - k + 1, n + 1); v = xs[-k:]
    return sum(Decimal(a) * b for a, b in zip(w, v)) / Decimal(sum(w))               # M:r4_o3_wma_weights


class Chain:
    """one coin's chain over its candles (rules 3 to 12): the running state of every setting; step() a candle, values() at the last"""

    def __init__(self, d0):
        self.d0, self.n = d0, 0
        self.C, self.H, self.L, self.T3 = [], [], [], []
        self.known = None
        self.e20, self.e20b, self.wil = Ema(20), Ema(20), Ema(14, True)
        self.rG, self.rL, self.cG, self.cL = Ema(14), Ema(14), Ema(14, True), Ema(14, True)
        self.mF, self.mS, self.dP, self.dN, self.kc = Ema(12), Ema(26), Ema(14), Ema(14), Ema(20)
        self.pA, self.pV = Ema(20), Ema(20)
        self.kF, self.kS, self.kG = Ema(34), Ema(55), Ema(13); self.ptp = Z               # M:r4_kvo_previous_tp_0
        self.e5, self.e10 = Ema(5), Ema(10); self.e5h, self.e10h = collections.deque(maxlen=6), collections.deque(maxlen=6)
        self.rP, self.rN = Ema(10), Ema(10); self.ama = None; self.vid = None
        self.ups, self.cpg, self.cpl, self.absw, self.erw = Win(12), Win(14), Win(14), Win(28), Win(10)
        self.trw = {k: Win(k) for k in (10, 14, 20, 30)}
        self.d1020 = collections.deque(maxlen=4); self.st3 = collections.deque(maxlen=3)
        self.obv, self.prw = Win(W1440), Win(W1440); self.pr = None
        self.smw = {k: Win(k) for k in (20, 60, 240, 1440)}; self.bbw = {k: Win(k, True) for k in (20, 60, 240, 1440)}
        self.hq = {k: MaxQ(k, True) for k in (5, 9, 14, 20, 26, 52, 60, 240, 1440)}
        self.lq = {k: MaxQ(k, False) for k in (5, 9, 14, 20, 26, 52, 60, 240, 1440)}
        self.cq_hi, self.cq_lo = MaxQ(28, True), MaxQ(28, False)
        self.ich = collections.deque(maxlen=27)
        self.vw_pv, self.vw_v = Z, Z
        self.sw = dict(dir=0, hp=None, lp=None, sh=0, sl=0, ch=0)

    def step(self, t, o, h, l, c, v, known):
        """one candle (rules 3, 4, 5, 7, 10, 11)"""
        with localcontext(CTX):
            i = self.n; first = i == 0; pc = c if first else self.C[-1]                    # M:r4_first_change_0
            ph, pl = (h, l) if first else (self.H[-1], self.L[-1])
            t3 = h + l + c; tp = t3 / THREE
            self.C.append(c); self.H.append(h); self.L.append(l); self.T3.append(t3); self.n = n = i + 1
            self.known = known if self.known is None else max(self.known, known)       # M:r16_known_at_latest
            ch = c - pc; g = ch if ch > 0 else Z; ls = -ch if ch < 0 else Z
            tr = max(h, pc) - min(l, pc)                                               # M:r4_tr_first_h_minus_l
            self.e20.up(c); self.e20b.up(self.e20.v); self.wil.up(c)
            self.rG.up(g); self.rL.up(ls); self.cG.up(g); self.cL.up(ls); self.mF.up(c); self.mS.up(c)
            up, dn = h - ph, pl - l
            self.dP.up(up if (up > dn and up > 0) else Z); self.dN.up(dn if (dn > up and dn > 0) else Z)
            self.kc.up(tp)
            self.erw.push(ch if ch >= 0 else -ch); self.absw.push(ch if ch >= 0 else -ch)
            net = abs(c - self.C[-10] if n >= 10 else c - self.C[0]); path = self.erw.s
            er = net / path if path > 0 else Z                                         # M:r9_er_0_inside_ama
            if self.ama is None:
                self.ama = c
            s = (er * (TWO / THREE - TWO / Decimal(31)) + TWO / Decimal(31)) ** 2
            self.ama = self.ama + s * (c - self.ama)                                   # M:r5_ama
            self.cpg.push(g); self.cpl.push(ls)
            if n >= 14:
                sg, sl = self.cpg.s, self.cpl.s; k = abs(sg - sl) / (sg + sl) if sg + sl > 0 else Z   # M:r9_k_0_no_step
                if n == 14:
                    self.vid = c                                                       # M:r11_o7_vidya_starts_at_close
                else:
                    a = TWO / Decimal(15); self.vid = a * k * c + (ONE - a * k) * self.vid
            self.d1020.append(2 * wma_last(self.C, 10) - wma_last(self.C, 20))         # M:r5_hma_series
            self.pA.up(tr); self.pV.up(v)
            if n < 20:
                self.pr = 'WARMUP'
            elif self.pA.v == 0:
                self.pr = 'NO_RANGE'                                                   # M:r9_pressure_no_range_first
            elif self.pV.v == 0:
                self.pr = 'NO_VOLUME'
            else:
                self.pr = ((c - l) - (h - c)) / self.pA.v * v / self.pV.v              # M:r5_pressure
            self.prw.push(self.pr if isinstance(self.pr, Decimal) else Z)              # M:r9_empty_adds_nothing
            sv = v if t3 > self.ptp else (-v if t3 < self.ptp else Z); self.ptp = t3   # M:r5_kvo_sv
            self.kF.up(sv); self.kS.up(sv)
            if self.kS.c >= 55:
                self.kG.up(self.kF.v - self.kS.v)                                      # M:r8_kvo_signal_from_55
            self.e5.up(c); self.e10.up(c); self.e5h.append(self.e5.v); self.e10h.append(self.e10.v)
            if n >= 10:
                w = self.C[-10:]; mu = sum(w) / Decimal(10); sd = (sum((x - mu) * (x - mu) for x in w) / Decimal(9)).sqrt()
                if c > pc:
                    self.rP.up(sd); self.rN.up(Z)
                elif c < pc:
                    self.rP.up(Z); self.rN.up(sd)
                else:
                    self.rP.up(Z); self.rN.up(Z)                                       # M:r5_rvi_unchanged_0
            self.ups.push(ONE if ch > 0 else Z)
            for k in self.trw:
                self.trw[k].push(tr)
            self.obv.push(v if c > o else (-v if c < o else Z))                       # M:r11_obv_1440
            for k in self.smw:
                self.smw[k].push(c); self.bbw[k].push(t3)
            for k in self.hq:
                self.hq[k].push(i, h); self.lq[k].push(i, l)
            self.cq_hi.push(i, c); self.cq_lo.push(i, c)
            mid = lambda k: (self.hq[k].top()[1] + self.lq[k].top()[1]) / TWO if n >= k else None
            self.ich.append((mid(9), mid(26), mid(52)))
            hh, ll = self.hq[14].top()[1], self.lq[14].top()[1]; self.st3.append((c - ll, hh - ll))
            if t >= self.d0:
                self.vw_pv += t3 * v; self.vw_v += v                                   # M:r7_vwap_from_the_00_candle
            self.swing(i, h, l)

    def swing(self, i, h, l):
        """rule 10, period 5: a swing-high candle has H = HH_5 and L above LL_5, a swing-low candle L = LL_5 and H below HH_5"""
        w = self.sw; ish = h >= self.hq[5].top()[1]; isl = l <= self.lq[5].top()[1]; w['ch'] = 0
        if ish and not isl:
            w['ch'] = 1 if w['dir'] == -1 else 0; w['hp'] = h; w['dir'] = 1; w['sh'] = 0; w['sl'] += 1      # M:r10_swing_high
        elif isl and not ish:
            w['ch'] = 1 if w['dir'] == 1 else 0; w['lp'] = l; w['dir'] = -1; w['sl'] = 0; w['sh'] += 1      # M:r10_swing_low
        else:
            w['sh'] += 1; w['sl'] += 1                                                 # M:r10_both_or_neither

    def values(self):
        """every setting at the last candle stepped: {setting: Decimal, int or 'EMPTY:<reason>'} (rules 5, 8, 9, 10, 11)"""
        R = {}; n = self.n; C, H, L, T3 = self.C, self.H, self.L, self.T3; c = C[-1]
        with localcontext(CTX):
            def put(k, f):
                if n < NEED[k]:
                    R[k] = 'EMPTY:WARMUP'; return                                      # M:r8_warmup
                v = f()
                R[k] = v if isinstance(v, str) else (v if k in INTS else q12(v))

            def q(num, den, why):
                return ('EMPTY:' + why) if den == 0 else num / den                     # M:r9_denominator_0_empty
            atr = lambda k: self.trw[k].s / Decimal(len(self.trw[k].d))
            put('S01', lambda: self.smw[20].s / Decimal(len(self.smw[20].d))); put('S02', lambda: self.e20.v)
            put('S03', lambda: wma_last(C, 20)); put('S04', lambda: 2 * self.e20.v - self.e20b.v)
            put('S05', lambda: wma_last(list(self.d1020), 4)); put('S06', lambda: self.wil.v)
            put('S07', lambda: self.ama); put('S08', lambda: self.vid)
            put('S09', lambda: q(self.vw_pv, THREE * self.vw_v, 'NO_VOLUME'))
            if n >= 20:
                y = C[-20:]; N = Decimal(20); sy = sum(y); sxy = sum(Decimal(j + 1) * y[j] for j in range(20)); dv = Decimal(13300)
                a = (N * sxy - Decimal(210) * sy) / dv; b = (sy * Decimal(2870) - Decimal(210) * sxy) / dv; val = a * 20 + b
                mu = sy / N; sst = sum((x - mu) * (x - mu) for x in y); ssr = sum((a * (j + 1) + b - y[j]) ** 2 for j in range(20))
            put('S10', lambda: val); put('S11', lambda: b); put('S43', lambda: a)                         # M:r5_linreg
            put('S44', lambda: 'EMPTY:NO_RANGE' if sst == 0 else ONE - ssr / sst); put('S45', lambda: 100 * (val - c) / c)

            def bb(k, part):
                w = self.bbw[k]; m = Decimal(len(w.d)); mid = w.s / (3 * m)
                var = (m * w.s2 - w.s * w.s) / (9 * m * m); sd = var.sqrt() if var > 0 else Z   # M:r5_bb_population_sd
                return {'u': mid + 2 * sd, 'm': mid, 'l': mid - 2 * sd}[part]

            def dc(k, part):
                hh, ll = self.hq[k].top()[1], self.lq[k].top()[1]
                return {'u': hh, 'm': (hh + ll) / TWO, 'l': ll}[part]
            for k, p in (('S12', 'u'), ('S13', 'm'), ('S14', 'l')):
                put(k, lambda p=p: bb(20, p))
            put('S15', lambda: self.kc.v + 2 * atr(20)); put('S16', lambda: self.kc.v); put('S17', lambda: self.kc.v - 2 * atr(20))
            for k, p in (('S18', 'u'), ('S19', 'm'), ('S20', 'l')):
                put(k, lambda p=p: dc(20, p))
            put('S21', lambda: self.ich[-1][0]); put('S22', lambda: self.ich[-1][1])
            put('S23', lambda: (self.ich[0][0] + self.ich[0][1]) / TWO); put('S24', lambda: self.ich[0][2])   # M:r5_ichimoku_26_back
            put('S25', lambda: C[n - 27])
            put('S26', lambda: q(self.rG.v, self.rG.v + self.rL.v, 'NO_MOVE'))
            put('S27', lambda: q(100 * self.st3[-1][0], self.st3[-1][1], 'NO_RANGE'))
            put('S28', lambda: q(100 * sum(x[0] for x in self.st3), sum(x[1] for x in self.st3), 'NO_RANGE'))

            def cci():
                y = T3[-20:]; mu = sum(y) / Decimal(20); mad = sum(abs(x - mu) for x in y) / Decimal(20)
                return q(T3[-1] - mu, Decimal('0.015') * mad, 'NO_RANGE')            # M:r5_cci_tp_scale_cancels
            put('S29', cci); put('S30', lambda: q(100 * (self.cG.v - self.cL.v), self.cG.v + self.cL.v, 'NO_MOVE'))
            put('S31', lambda: self.mF.v - self.mS.v); put('S32', lambda: (c - C[-10]) / C[-10])
            put('S33', lambda: c / (self.smw[20].s / Decimal(len(self.smw[20].d))) - 1); put('S34', lambda: 100 * self.ups.s / Decimal(len(self.ups.d)))
            put('S35', lambda: q(abs(self.cpg.s - self.cpl.s), self.cpg.s + self.cpl.s, 'NO_MOVE'))
            ku, kd = n - 1 - self.hq[26].top()[0], n - 1 - self.lq[26].top()[0]
            put('S36', lambda: 100 * (1 - Decimal(ku) / 25)); put('S37', lambda: 100 * (1 - Decimal(kd) / 25))
            put('S38', lambda: 100 * (1 - Decimal(ku) / 25) - 100 * (1 - Decimal(kd) / 25))
            put('S39', lambda: self.dP.v); put('S40', lambda: self.dN.v)
            put('S41', lambda: q(abs(c - C[-10]), self.erw.s, 'NO_MOVE'))
            put('S42', lambda: q((self.cq_hi.top()[1] - self.cq_lo.top()[1]) / 28, self.absw.s / 28, 'NO_MOVE'))
            put('S46', lambda: 1 if (self.e5h[-1] - self.e5h[0] > 0 and self.e10h[-1] - self.e10h[0] != 0) else 0)
            put('S47', lambda: 1 if (self.e5h[-1] - self.e5h[0] < 0 and self.e10h[-1] - self.e10h[0] != 0) else 0)
            put('S48', lambda: atr(14)); put('S49', lambda: q(100 * self.rP.v, self.rP.v + self.rN.v, 'NO_MOVE'))
            put('S50', lambda: q(atr(30), atr(10), 'NO_RANGE')); put('S51', lambda: q(c - self.kc.v, 2 * atr(20), 'NO_RANGE'))
            put('S52', lambda: self.obv.s); put('S53', lambda: self.kG.v)
            put('S54', lambda: self.pr if isinstance(self.pr, Decimal) else 'EMPTY:' + self.pr); put('S55', lambda: self.prw.s)
            w = self.sw; R['S57'] = w['ch']                                            # M:r10_changed_from_the_first
            if w['hp'] is None or w['lp'] is None:
                for k in ('S56', 'S58', 'S59', 'S60', 'S61', 'S62', 'S63'):
                    R[k] = 'EMPTY:NO_SWING'                                            # M:r10_no_swing_until_both
            else:
                R['S56'] = w['dir']; R['S58'] = q12(w['hp']); R['S59'] = q12(w['lp']); R['S60'] = q12(w['hp'] - w['lp'])
                R['S61'] = w['sl'] if w['dir'] == 1 else w['sh']; R['S62'] = w['sh']; R['S63'] = w['sl']
            for k, m in (('S64', 60), ('S65', 240), ('S66', 1440)):
                put(k, lambda m=m: self.smw[m].s / Decimal(len(self.smw[m].d)))
            keys = iter('S%02d' % j for j in range(67, 85))
            for m in (60, 240, 1440):
                for p in 'uml':
                    put(next(keys), lambda m=m, p=p: bb(m, p))
            for m in (60, 240, 1440):
                for p in 'uml':
                    put(next(keys), lambda m=m, p=p: dc(m, p))
        return R


def run_chain(cands, d0, reads, fire=None):
    """the chain over the candles (t, candle) in time order; values at each moment of reads (a candle's own moment); with fire = (e,
    candle): the chain through the last candle strictly before e, stepped once more with the candle of e (rule 14). Returns {t: (values or
    the candle's reason, the candle)}"""
    ch = Chain(d0); out = {}; rd = set(reads); last = None
    for t, cd in cands:
        if fire is not None and t >= fire[0]:
            break
        if cd[0] is None:
            ch.step(t, cd[1], cd[2], cd[3], cd[4], cd[5], cd[6])                       # M:r3_skip_empty_candle
        last = t
        if t in rd:
            out[t] = (ch.values() if cd[0] is None else None, cd, ch.known)
    if fire is not None:
        e, cd = fire
        if cd[0] is None:
            ch.step(e, cd[1], cd[2], cd[3], cd[4], cd[5], cd[6])                       # M:r14_one_more_step
        out[e] = (ch.values() if cd[0] is None else None, cd, ch.known)
    return out


def rows_of(coin, t, got):
    """the 84 rows of a coin at t from run_chain's entry (rules 15, 16, 18)"""
    vals, cd, known = got
    if vals is None:
        return {k: (coin, t, None, t, cd[0] in STALE_REASONS, cd[0], '') for k in NAMES}   # M:r18_candle_reason_first
    fl = ','.join(cd[7])
    out = {}
    for k in NAMES:
        v = vals[k]
        if isinstance(v, str):
            out[k] = (coin, t, None, t, False, v[6:], '')                              # M:r15_empty_no_flags
        else:
            out[k] = (coin, t, v, known, False, None, fl)                              # M:r15_flags_of_the_candle_at_e
    return out


def coin_job(job):
    coin, sym, D, store, packs, expected = job
    d0 = C13.day_start_us(D); ends = [d0 - BACK * 1440 * MIN + k * MIN for k in range((BACK + 1) * 1440)]   # M:r13_d_minus_2_to_d
    cds, src = candles_of(coin, sym, ends, store, packs, expected)
    got = run_chain([(t, cds[t]) for t in ends], d0, ends[BACK * 1440:])
    rows = {k: [] for k in NAMES}
    for t in ends[BACK * 1440:]:
        for k, r in rows_of(coin, t, got[t]).items():
            rows[k].append(r)
    return coin, rows, src


def manifest(ro, files):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in files.items()] + (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else [])
    text = ''.join(l + '\n' for l in sorted(set(lines)))
    return text, hashlib.sha256(text.encode()).hexdigest()[:16]


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D (rule 13): ({name: [row]}, manifest text)"""
    ro = C13.roster(D, forensics)
    jobs = [(c, s, D, store, packs, expected) for c, s in (ro[2] if ro else [])]       # M:r17_roster_of_d
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    out = {k: [] for k in NAMES}; files = {}
    for c, rows, src in got:
        files.update(src)
        for k in NAMES:
            out[k].extend(rows[k])
    return out, manifest(ro, files)[0]


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named (rule 14): ({name: row}, manifest text)"""
    D = day_of(e_us); d0 = C13.day_start_us(D); m_r = e_us - (e_us - d0) % MIN         # M:r14_last_full_minute
    ro = C13.roster(D, forensics)
    if ro is None:
        e = (coin, m_r, None, m_r, False, 'NO_ROSTER', '')                            # M:r17_no_roster
        return dict({k: e for k in NAMES}, **{k + '.fire_second_off': (coin, e_us, None, e_us, False, 'NO_ROSTER', '') for k in NAMES}), ''
    sym = dict(ro[2]).get(coin, coin + 'USDT')
    ends = [d0 - BACK * 1440 * MIN + k * MIN for k in range((BACK + 1) * 1440) if d0 - BACK * 1440 * MIN + k * MIN <= m_r]   # M:r13_at_the_same_chain
    cds, src = candles_of(coin, sym, ends + ([e_us] if e_us != m_r else []), store, packs, expected)
    got = run_chain([(t, cds[t]) for t in ends], d0, [m_r])
    out = {k: r for k, r in rows_of(coin, m_r, got[m_r]).items()}
    if e_us == m_r:
        fire = {k: (coin, e_us) + r[2:] for k, r in out.items()}                        # M:r14_same_at_a_minute_end
    else:
        g2 = run_chain([(t, cds[t]) for t in ends], d0, [], fire=(e_us, cds[e_us]))
        fire = rows_of(coin, e_us, g2[e_us])
    for k in NAMES:
        out[k + '.fire_second_off'] = fire[k]
    return out, manifest(ro, src)[0]


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest (C13's files), by name and sha16"""
    src = [('SOURCE_NAUTILUS_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
