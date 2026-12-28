#!/usr/bin/env python3
"""prod_B1_v3.py (CLK for the JUDGE, 6 Oct 2026, board p4). PAPER F258. EDITION 3 = edition 2 (prod_B1_v2.py e09b3e6c8dc80095) + RULE 23 of
CARD_B1_V7.md, the clock (the owner, 5 Oct 2026, ruling 3 B, 1j 17:10Z; the list of record registers/METRIC_CLOCK_FIFTHS_V1.tsv
b2fe2847661005db): day(D) gives each setting at every step of its own clock, SETTINGS_B1_V2.tsv step_s: S09 every 5 s (the 17,280 moments
00:00:00 to 23:59:55), every other setting at the 1,440 minute ends as before; a step's value is the setting's value at that moment (the
window ends there); every minute end is a step of every clock and its row is edition 2's; at(e) is unchanged. Nothing else changes.
EDITION 2: prod_B1_v2.py (the JUDGE, 5 Oct 2026). PAPER F258. Edition 2 = edition 1 (8a1c03da73cf8ce2) with the rows of D-1 kept as CARD_B1_V2.md part 2 says: those stamped in its last 2 h 10 min (7,800 s; edition 1 kept 7,500 s, enough for every window) and its last 3,000 rows, all of D-1 when it has 3,000 rows or fewer (edition 1 then kept only the last 7,500 s, so S06 read SHORT_HISTORY where the card counts the older rows of D-1: case E322). Nothing else changed. prod_B1_v1.py (the JUDGE, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF B1 taker_flow, written from its card registers/CARD_B1_V1.md
(22 rules) and its settings registers/SETTINGS_B1_V1.tsv (19 settings), nothing else. Per roster coin, in exact dollars (+ taker buy,
- taker sell; whale = a row, or for S06 a block of one stamp, side and price, of 25,000 dollars or more): S01 and S02 the minute's buying
and selling, S03 to S05 the 300 s net flow (all, whale, retail), S06 the whale blocks of the last 1,000 rows, S07 the change of S04 against
the 300 s before, S08 the buy/sell ratio of 300 s, S09 the 5 s net flow a second; for the market: S10 and S11 the sums, S12 the median
ratio, S13 and S14 its drift and squared drift against the last 120 minute ends, S15 to S17 the whale breadth of S04, S06 and S07, S18 the
10th percentile and S19 the sold share of S06. A window over 60 s (and S06's 1,000 rows) is empty unless the coin was seen through it
(the owner's B for A1's S07, applied by the JUDGE, O-B1-1). The rows only through prod_reader_trades_v1.py, alive and thin through
prod_reader_liquidations_v6.py, stamps through prod_stamper_v2.py; the window, seen and block rules are B3's and B2's (proven, T1 and T3).
  day(D)            every setting at the 1,440 minute ends of D, with seen_at_e_off beside S03 to S08 and the coverage of every market setting
  at(e_us, coin)    the fire-second settings at e; the minute-end ones at the last full minute with the read at e beside (fire_second_off)
A row is (coin or MARKET, as_of_us, value (an int of dollars, or a Decimal of at most 4 places) or None, known_at_us, stale, empty_reason,
flags); stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_trades_v1 as TR
import prod_reader_liquidations_v6 as RD
import prod_stamper_v2 as ST
US, MIN = TR.US, TR.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_B1_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
COIN_S = [s['setting'] for s in SET if s['scope'] == 'coin']; MKT_S = [s['setting'] for s in SET if s['scope'] == 'market']
MINUTE_END = {s['setting'] for s in SET if s['window_ends_at'] == 'minute end'}
STEP = {s['setting']: int(s['step_s']) for s in SET}                                       # M:r23_step_of_each_setting
assert all(v in (5, 30, 60) for v in STEP.values()) and all(STEP[x] == 60 for x in MKT_S), STEP
FAST = [x for x in COIN_S if STEP[x] != 60]                                                # M:r23_the_fast_coin_settings
WHALE = 25000                                                                              # M:r4_whale_25000
N1000 = 1000                                                                               # M:r5_last_1000
SPREAD_K = Fraction(14826, 10000)                                                          # M:r13_robust_spread_1_4826
D1_ROWS, D1_SECS = 3000, 7800                                                              # M:r5_D1_rows_kept (card part 2: the last 2 h 10 min and the last 3,000 rows)
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED'}                                               # M:r22_stale
STALE_S = 60
PLACES = {'S08': 4, 'S12': 4, 'S13': 4, 'S14': 4, 'S15': 4, 'S16': 4, 'S17': 4, 'S19': 4}
PRODUCER = [os.path.abspath(__file__), TR.THIS, RD.THIS, os.path.abspath(ST.__file__), SETTINGS]
CHECKSUM = (TR.ChecksumError, RD.ChecksumError)


def rnd(q, places=0):
    """q rounded once, half up, a tie away from 0: an int (places 0) or a Decimal without trailing zeros"""
    s = -1 if q < 0 else 1; n = (abs(q) * 10 ** places + Fraction(1, 2)).__floor__()      # M:r2_round_once_half_up
    if places == 0:
        return s * int(n)
    t = ('%d.%0*d' % (n // 10 ** places, places, n % 10 ** places)).rstrip('0').rstrip('.')
    return Decimal(t if s > 0 or t == '0' else '-' + t)


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                           # M:r11_no_roster
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), [(r['coin'], r.get('binance_symbol') or r['coin'] + 'USDT') for r in rows]   # M:r21_roster_symbols


def packs_of(store, packs):
    if packs:
        return os.path.join(packs, 'trades_v1'), os.path.join(packs, 'reader_v6')
    if os.path.abspath(store) == os.path.abspath(TR.STORE):
        return os.path.join(PT.PACKS, 'trades_v1'), os.path.join(PT.PACKS, 'reader_v6')
    return os.path.join(store, '_packs', 'trades_v1'), os.path.join(store, '_packs', 'reader_v6')


class Tape:
    """one coin's trade rows of D and the tail of D-1 (its last 7,500 s and 3,000 rows), read once, in stamp order"""

    def __init__(self, coin, sym, D, store=None, packs=None, expected=None):
        store = store or TR.STORE; tp, lp = packs_of(store, packs)
        self.tr = TR.TradesReader(coin, store=store, expected=expected, symbol=sym, packs=tp)   # M:r21_checksum
        self.lr = RD.LiqReader(coin, store=store, expected=expected, symbol=sym, packs=lp)
        self.coin, self.D, self.d0, self.Dp = coin, D, RD.day_start_us(D), RD.shift(D, -1)
        days = (self.Dp, D); pk = {d: self.tr.pack(d) for d in days}
        self.has = {d: bool(pk[d]['meta']['has']) for d in days}
        t1 = pk[self.Dp]['t']; keep1 = t1 > self.d0 - D1_SECS * US
        if len(t1) > D1_ROWS:
            keep1 |= t1 >= np.partition(t1, len(t1) - D1_ROWS)[len(t1) - D1_ROWS]
        else:
            keep1[:] = True                                                                   # M:r5_D1_all_when_3000_or_fewer
        keep = {self.Dp: keep1, D: slice(None)}
        kk = {d: pk[d]['meta']['pp'] + pk[d]['meta']['qp'] for d in days}; kp = {d: pk[d]['meta']['pp'] for d in days}
        self.K = K = max(kk.values()); KP = max(kp.values())

        def cat(f, sc=None):
            for d in days:
                assert sc is None or len(pk[d][f]) == 0 or int(np.abs(pk[d][f]).max()) * 10 ** sc[d] < 2 ** 62
            return np.concatenate([pk[d][f][keep[d]] * (10 ** sc[d] if sc else 1) for d in days])
        t, arr, side, bad, dup = cat('t'), cat('arr'), cat('side'), cat('bad'), cat('dup')
        units = cat('units', {d: K - kk[d] for d in days}); px = cat('px', {d: KP - kp[d] for d in days})
        isD = np.concatenate([np.zeros(int(np.count_nonzero(keep1)), bool), np.ones(len(pk[D]['t']), bool)])
        o = np.lexsort((np.arange(len(t)), t))                                                # M:r5_stamp_then_file_order
        self.t, self.arr, self.side, self.bad, self.dup, self.units, self.isD = t[o], arr[o], side[o], bad[o], dup[o], units[o], isD[o]
        px = px[o]; self.tr._pk.clear()
        assert float(self.units.astype(np.float64).sum()) < 2.0 ** 62
        self.whale = self.units >= WHALE * 10 ** K                                            # M:r4_whale_at_or_over
        nb = np.ones(len(self.t), bool); nb[1:] = (self.t[1:] != self.t[:-1]) | (self.side[1:] != self.side[:-1]) | (px[1:] != px[:-1])
        self.block = np.cumsum(nb, dtype=np.int64); del nb, px                                # M:r5_blocks_stamp_side_price
        z = lambda a: np.concatenate([[0], np.cumsum(a, dtype=np.int64)])
        b, s = self.side == 1, self.side == -1
        self.cb, self.cs = z(np.where(b, self.units, 0)), z(np.where(s, self.units, 0))
        self.cwb, self.cws = z(np.where(b & self.whale, self.units, 0)), z(np.where(s & self.whale, self.units, 0))
        self.cD = z(self.isD.astype(np.int64))
        self.lag = int((self.arr - self.t).max()) if len(self.t) else 0
        self.thD, self.thP = self.lr.thin(D)[0], self.lr.thin(self.Dp, 0)[0]               # M:r19_thin_carry
        self.cache = {}

    def thin_k(self, k):
        st = self.thD if k >= 0 else self.thP
        return (bool(st[k if k >= 0 else 1440 + k]) if st is not None else False), st is None

    def part(self, P, W, span):
        """the window (P - W, P] received by P: (reason, sums, known_at, dup) per class buy, sell, wb, ws, rb, rs"""
        key = (P, W, span)
        if key in self.cache:
            return self.cache[key]
        lo = np.searchsorted(self.t, P - W, 'right'); hi = np.searchsorted(self.t, P, 'right')   # M:r1_after_start_up_to_end
        z = max(lo, np.searchsorted(self.t, P - self.lag, 'right'))
        late = np.flatnonzero(self.arr[z:hi] > P) + z                                         # M:r1_received_by_e
        ok = self.arr[lo:hi] <= P; sd = self.side[lo:hi]; wh = self.whale[lo:hi]
        reason = None
        if not self.has[self.D] or (P - W < self.d0 and not self.has[self.Dp]):
            reason = 'NO_FILE'                                                                # M:r9_no_file
        elif not (self.lr.alive_all(P - W, P) if span else self.lr.alive(P)):
            reason = 'TRADES_HOLE'                                                            # M:r9_trades_hole M:r9_B_alive_through
        elif any(self.thin_k(k)[0] for k in (range((P - W - self.d0) // MIN - 1, (P - self.d0) // MIN) if span else [(P - self.d0) // MIN - 1])):
            reason = 'THIN_FEED'                                                              # M:r9_thin M:r9_B_no_thin_minute
        elif self.bad[lo:hi][ok].any():
            reason = 'BAD_INPUT'                                                              # M:r9_bad_row
        lu = lambda c: int(c[hi] - c[lo])
        sums = dict(buy=lu(self.cb) - int(self.units[late][self.side[late] == 1].sum()), sell=lu(self.cs) - int(self.units[late][self.side[late] == -1].sum()),
                    wb=lu(self.cwb) - int(self.units[late][(self.side[late] == 1) & self.whale[late]].sum()),
                    ws=lu(self.cws) - int(self.units[late][(self.side[late] == -1) & self.whale[late]].sum()))
        sums['rb'], sums['rs'] = sums['buy'] - sums['wb'], sums['sell'] - sums['ws']        # M:r4_retail_under
        masks = dict(buy=sd == 1, sell=sd == -1, wb=(sd == 1) & wh, ws=(sd == -1) & wh, rb=(sd == 1) & ~wh, rs=(sd == -1) & ~wh)
        a = self.arr[lo:hi]; dd = self.dup[lo:hi]
        ka = {c: (int(a[m & ok].max()) if (m & ok).any() else None) for c, m in masks.items()}
        du = {c: bool(dd[m & ok].any()) for c, m in masks.items()}
        self.cache[key] = r = (reason, sums, ka, du)
        return r

    def last1000(self, P, span):
        """(reason, the rows) of the last 1,000 rows stamped at or before P and received by P (B2's rules)"""
        hi = np.searchsorted(self.t, P, 'right'); z = min(hi, np.searchsorted(self.t, P - self.lag, 'right'))
        zone = np.arange(z, hi)[self.arr[z:hi] <= P]
        nD = int(self.cD[z]) + int(self.isD[zone].sum()); tot = z + len(zone); need = N1000 - len(zone)
        w = zone[-N1000:] if need <= 0 else np.concatenate([np.arange(max(0, z - need), z), zone])
        reach = nD < N1000 or (len(w) and not self.isD[w[0]])
        if not self.has[self.D] or (reach and not self.has[self.Dp]):
            return 'NO_FILE', w                                                               # M:r5_no_file
        if tot < N1000:
            return 'SHORT_HISTORY', w                                                         # M:r5_short_history
        t1 = int(self.t[w[0]])
        if not (self.lr.alive_all(t1, P) if span else self.lr.alive(P)):
            return 'TRADES_HOLE', w
        if any(self.thin_k(k)[0] for k in (range((t1 - self.d0) // MIN - 1, (P - self.d0) // MIN) if span else [(P - self.d0) // MIN - 1])):
            return 'THIN_FEED', w
        if self.bad[w].any():
            return 'BAD_INPUT', w
        return None, w

    def vals(self, P, span=True, only=None):
        """{setting: (reason, exact value, known_at, dup, norate)} of the coin settings at P"""
        norate = self.thin_k((P - self.d0) // MIN - 1)[1]; F = Fraction; S = 10 ** self.K; out = {}
        mx = lambda *k: max([x for x in k if x is not None], default=None)
        want = only or COIN_S
        if 'S01' in want or 'S02' in want:
            r, s, ka, du = self.part(P, 60 * US, False)
            out['S01'] = (r, None if r else F(s['buy'], S), ka['buy'], du['buy'], norate)    # M:r3_buy_dollars
            out['S02'] = (r, None if r else F(s['sell'], S), ka['sell'], du['sell'], norate)  # M:r3_sell_dollars
        if any(x in want for x in ('S03', 'S04', 'S05', 'S07', 'S08')):
            r, s, ka, du = self.part(P, 300 * US, span)
            out['S03'] = (r, None if r else F(s['buy'] - s['sell'], S), mx(ka['buy'], ka['sell']), du['buy'] or du['sell'], norate)   # M:r3_net
            out['S04'] = (r, None if r else F(s['wb'] - s['ws'], S), mx(ka['wb'], ka['ws']), du['wb'] or du['ws'], norate)          # M:r4_whale_net
            out['S05'] = (r, None if r else F(s['rb'] - s['rs'], S), mx(ka['rb'], ka['rs']), du['rb'] or du['rs'], norate)          # M:r4_retail_net
            if not r and s['sell'] == 0:
                out['S08'] = ('NO_TAKER_SELL', None, None, False, norate)                    # M:r7_no_taker_sell
            else:
                out['S08'] = (r, None if r else F(s['buy'], s['sell']), mx(ka['buy'], ka['sell']), du['buy'] or du['sell'], norate)   # M:r7_ratio
        if 'S07' in want:
            r2, s2, ka2, du2 = self.part(P - 300 * US, 300 * US, span)
            a = out['S04']; b = (r2, None if r2 else F(s2['wb'] - s2['ws'], S), mx(ka2['wb'], ka2['ws']), du2['wb'] or du2['ws'])
            out['S07'] = (a[0] or b[0], None if (a[0] or b[0]) else a[1] - b[1], mx(a[2], b[2]), a[3] or b[3], norate)          # M:r6_change_300s
        if 'S09' in want:
            r, s, ka, du = self.part(P, 5 * US, False)
            out['S09'] = (r, None if r else F(s['buy'] - s['sell'], S * 5), mx(ka['buy'], ka['sell']), du['buy'] or du['sell'], norate)   # M:r8_rate_5s
        if 'S06' in want:
            r, w = self.last1000(P, span)
            if r:
                out['S06'] = (r, None, None, False, norate)
            else:
                g = self.block[w]; st = np.flatnonzero(np.concatenate([[True], g[1:] != g[:-1]]))
                bs = np.add.reduceat(self.units[w], st) if len(w) else np.zeros(0, np.int64)
                big = bs >= WHALE * S                                                         # M:r5_whale_block
                rows = np.concatenate([w[st[i]:(st[i + 1] if i + 1 < len(st) else len(w))] for i in np.flatnonzero(big)]) if big.any() else np.zeros(0, np.int64)
                q = F(int((bs[big] * self.side[w][st][big]).sum()), S)                       # M:r5_signed_whale_blocks
                out['S06'] = (None, q, int(self.arr[rows].max()) if len(rows) else None, bool(self.dup[rows].any()) if len(rows) else False, norate)
        return out


def steps(D, sid):
    """rule 23: the moments of D on the setting's own clock: d0, d0 + step, ... (60 s: the 1,440 minute ends)"""
    d0 = RD.day_start_us(D); st = STEP[sid] * US
    return [d0 + k * st for k in range(86400 * US // st)]                                    # M:r23_steps_of_D


def coin_job(job):
    coin, sym, D, points, hist, store, packs, expected, fast = job
    c = Tape(coin, sym, D, store, packs, expected)
    B = [c.vals(P) for P in points]; A = [c.vals(P, span=False, only=['S03', 'S04', 'S05', 'S06', 'S07', 'S08']) for P in points]
    H = {P: c.vals(P, only=['S08'])['S08'] for P in hist}                                    # M:r13_S12_history
    Fz = {sid: [c.vals(P, only=[sid])[sid] for P in pts] for sid, pts in (fast or {}).items()}   # M:r23_value_at_the_step
    return coin, dict(B=B, A=A, H=H, F=Fz), dict(list(c.tr.sources.items()) + list(c.lr.sources.items()))


def coin_row(coin, P, sid, r):
    reason, q, ka, dup, norate = r
    if reason is not None:
        return (coin, P, None, P, reason in STALE_REASONS, reason, '')                       # M:r10_empty_with_reason M:r18_empty_no_flags
    fl = (['NO_RATE_BASE:%s' % coin] if norate else []) + (['DUPLICATE_ROW:%s' % coin] if dup else [])   # M:r17_duplicate
    return (coin, P, rnd(q, PLACES.get(sid, 0)), ka if ka is not None else P, False, None, ','.join(sorted(fl)))   # M:r22_known_at


def med(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2                       # M:r12_median


BASE = {'S10': 'S01', 'S11': 'S02', 'S12': 'S08', 'S15': 'S04', 'S16': 'S06', 'S17': 'S07', 'S18': 'S06', 'S19': 'S06'}


def mkt(P, sid, res):
    """(reason, exact value, known_at, coverage, flags, stale) of market setting sid at P from res = [(coin, the base result)]"""
    vis = [(c, r) for c, r in res if r[0] is None]; left = {c: r[0] for c, r in res if r[0] is not None}
    if not vis:
        if sid == 'S12' and 'NO_TAKER_SELL' in left.values():
            return 'NO_TAKER_SELL', None, P, 0, '', False                                    # M:r12_no_ratio
        rs = set(left.values()); common = rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY'   # M:r11_common_reason
        return common, None, P, 0, '', bool(left) and all(v in STALE_REASONS for v in left.values())
    qs = [r[1] for c, r in vis]; n = len(vis)
    if sid in ('S10', 'S11'):
        q = sum(qs, Fraction(0))                                                              # M:r11_sum_of_coins
    elif sid == 'S12':
        q = med(qs)
    elif sid in ('S15', 'S16', 'S17'):
        q = Fraction(sum(1 for x in qs if x > 0) - sum(1 for x in qs if x < 0), n)           # M:r15_share_above_less_below
    elif sid == 'S18':
        q = sorted(qs)[-(-n // 10) - 1]                                                       # M:r16_nearest_rank
    else:
        q = Fraction(sum(1 for x in qs if x < 0), n)                                          # M:r16_sold_share
    fl = ['NO_RATE_BASE:%s' % c for c, r in vis if r[4]] + ['DUPLICATE_ROW:%s' % c for c, r in vis if r[3]] + \
         ['BAD_INPUT:%s' % c for c, v in left.items() if v == 'BAD_INPUT']                  # M:r18_flags_counted_only
    return None, q, max([r[2] for c, r in vis if r[2] is not None], default=P), n, ','.join(sorted(fl)), False


def drift(P, s12):
    """(reason, exact S13, known_at, coverage, flags) at the minute end P from s12 = {time: S12's mkt result}"""
    xs = [s12[P - j * MIN] for j in range(120)]; x0 = xs[0]                                # M:r13_120_minute_ends
    if x0[0] is not None:
        return x0[0], None, P, x0[3], '', x0[5]
    if any(x[0] is not None for x in xs):
        return 'SHORT_HISTORY', None, P, x0[3], '', False                                    # M:r13_short_history
    v = [x[1] for x in xs]; mid = med(v); spread = SPREAD_K * med([abs(x - mid) for x in v])
    if spread == 0:
        return 'NO_SPREAD', None, P, x0[3], '', False                                        # M:r13_no_spread
    return None, (sum(v[:5], Fraction(0)) / 5 - sum(v, Fraction(0)) / 120) / spread, x0[2], x0[3], x0[4], False   # M:r13_mean5_less_mean120


def mrow(P, sid, r, sq=False):
    reason, q, ka, cov, fl, st = r
    if reason is not None:
        return ('MARKET', P, None, P, st, reason, ''), ('MARKET', P, cov, P, False, None, '')
    return ('MARKET', P, rnd(q * q if sq else q, PLACES.get(sid, 0)), ka, False, None, fl), ('MARKET', P, cov, P, False, None, '')   # M:r14_squared


def _run(D, points, hist, ro, store, packs, workers, expected, fast=None):
    jobs = [(coin, sym, D, points, hist, store, packs, expected, fast) for coin, sym in (ro[2] if ro else [])]
    if workers > 1 and len(jobs) > 1:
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
    return ''.join(l + '\n' for l in sorted(set(lines)))


def markets(P, k, got, s12):
    """{name: row} of every market setting at the point P (index k of the coin results)"""
    out = {}
    for sid in MKT_S:
        if sid in ('S13', 'S14'):
            v, cov = mrow(P, sid, drift(P, s12), sq=(sid == 'S14'))
        else:
            v, cov = mrow(P, sid, mkt(P, sid, [(c, o['B'][k][BASE[sid]]) for c, o, f in got]))
        out[sid] = v; out[sid + '.coverage'] = cov                                            # M:r11_coverage
    return out


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at each step of its own clock in D (rule 23; 60 s: the 1,440 minute ends): ({name: [row]}, manifest text)"""
    d0 = RD.day_start_us(D); points = [d0 + k * MIN for k in range(1440)]; hist = [d0 - j * MIN for j in range(1, 120)]
    fast = {sid: steps(D, sid) for sid in FAST}
    ro = roster(D, forensics); got, files = _run(D, points, hist, ro, store, packs, workers, expected, fast); out = {}
    for c, o, f in got:
        for sid in COIN_S:
            if sid in fast:
                out.setdefault(sid, []).extend(coin_row(c, P, sid, r) for P, r in zip(fast[sid], o['F'][sid]))   # M:r23_rows_at_every_step
                continue
            out.setdefault(sid, []).extend(coin_row(c, P, sid, o['B'][k][sid]) for k, P in enumerate(points))
            if sid in o['A'][0]:
                out.setdefault(sid + '.seen_at_e_off', []).extend(coin_row(c, P, sid, o['A'][k][sid]) for k, P in enumerate(points))   # M:r9_A_variant
    if ro is None:
        for sid in MKT_S:
            out[sid] = [('MARKET', P, None, P, False, 'NO_ROSTER', '') for P in points]       # M:r11_no_roster
        return out, manifest(ro, files)
    s12 = {P: mkt(P, 'S12', [(c, o['B'][k]['S08']) for c, o, f in got]) for k, P in enumerate(points)}
    s12.update({P: mkt(P, 'S12', [(c, o['H'][P]) for c, o, f in got]) for P in hist})
    for k, P in enumerate(points):
        for n, row in markets(P, k, got, s12).items():
            out.setdefault(n, []).append(row)
    return out, manifest(ro, files)


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin named and the market: ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = RD.day_start_us(D); m_r = e_us - (e_us - d0) % MIN                                 # M:r20_last_full_minute
    hist = sorted({m_r - j * MIN for j in range(1, 120)} | {e_us - j * MIN for j in range(1, 120)})
    ro = roster(D, forensics); got, files = _run(D, [m_r, e_us], hist, ro, store, packs, workers, expected); out = {}
    if ro is None:
        for s in SET:
            out[s['setting']] = (coin if s['scope'] == 'coin' else 'MARKET', e_us, None, e_us, False, 'NO_ROSTER', '')
        return out, manifest(ro, files)
    for c, o, f in got:
        if c != coin:
            continue
        for sid in COIN_S:
            if sid in MINUTE_END:
                out[sid] = coin_row(c, m_r, sid, o['B'][0][sid]); out[sid + '.fire_second_off'] = coin_row(c, e_us, sid, o['B'][1][sid])   # M:r20_minute_end_record
            else:
                out[sid] = coin_row(c, e_us, sid, o['B'][1][sid])                            # M:r20_fire_second_window
            if sid in o['A'][1]:
                k = 0 if sid in MINUTE_END else 1
                out[sid + '.seen_at_e_off'] = coin_row(c, [m_r, e_us][k], sid, o['A'][k][sid])
    s12 = {}
    for k, P in enumerate([m_r, e_us]):
        s12[P] = mkt(P, 'S12', [(c, o['B'][k]['S08']) for c, o, f in got])
    for P in hist:
        if P not in s12:
            s12[P] = mkt(P, 'S12', [(c, o['H'][P]) for c, o, f in got])
    rm, re_ = markets(m_r, 0, got, s12), markets(e_us, 1, got, s12)
    for sid in MKT_S:
        if sid in MINUTE_END:
            out[sid], out[sid + '.coverage'], out[sid + '.fire_second_off'] = rm[sid], rm[sid + '.coverage'], re_[sid]
        else:
            out[sid], out[sid + '.coverage'] = re_[sid], re_[sid + '.coverage']
    return out, manifest(ro, files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_B1_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
