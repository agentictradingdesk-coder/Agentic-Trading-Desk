"""livelayer_v1_a1_v2.py (BUILD1, 22 Oct 2026; LAB1 ruling Q1 12:25:02Z 'the PRODUCER's rule wins'; Q3 lead prod_A1_v3 98349a4f).
THE A1 BLOCK, edition 2: A1.S01 / A1.S02 (5 s) of each coin by the A1 producer's rules, RE-CODED AS A STREAM.

DEVIATION (named, LAB1 12:25:02Z): the producer testbed/value_audit/code/prod_A1_v3.py 98349a4fa1c99f12 (+ its reader
prod_reader_liquidations_v6.py and SETTINGS_A1_V4.tsv) computes a whole day from files (Coin.ev, LiqReader.alive/thin/dollars); those
rules live inside its file reader, so they cannot be called step by step. Each rule below is re-coded line for line and carries the
producer's own marker (# M:<name>). PROOF REQUIRED before use: L-T0 REAL, this block = prod_A1_v3.day(D) on every coin of 20 and 21 Oct
(J4770xx), plus TEST2's planted tests made from the producer's own function. Until that PASS, PRODUCER_SHA16 stays None and the seal
refuses the real root.

The value of setting S01 (long, side sell) / S02 (short, side buy) at a step end P = t_k (5 s grid), for one coin:
  window (M:r1): liquidation rows of both contracts (USDT + USDC, M:r6) STAMPED in (P - 5 s, P] AND RECEIVED by P (a row received later
    is lost to every window, M:r1_received_by_e); dollars = Decimal(price string) x Decimal(amount string), summed raw, rounded ONCE half up
    to a whole dollar (M:r2, M:exact_dollars); side sell -> S01, buy -> S02 (M:r3).
  empty (M:r5 order NO_FILE, TRADES_HOLE, THIN_FEED, BAD_INPUT):
    NO_FILE      the coin's USDT stream is missing on a day the window touches (D-1 too when P - 5 s < D 00:00)
    TRADES_HOLE  not alive(P): no trade stamped in [P - 60 s, P] was received by P (spans [max(t, a), t + 60 s], reader v6)
    THIN_FEED    the thin state of the last full minute ended by P: minute counts (a trade counted in its minute when received by the
                 minute's end) against base = median of the previous day's 1,440 counts: on when < 1 pct, off after 5 minutes in a row
                 >= 20 pct; day D carries the end state of D-1's fresh run (depth 1 -> 0); no base -> not thin (NO_RATE_BASE)
    BAD_INPUT    a bad row (no stamp, side not buy/sell, price or amount missing or <= 0) in the window, any side
  stale (M:r16): reason TRADES_HOLE or THIN_FEED, or the whole market's liquidation stream (every roster coin, both contracts, any side,
    bad rows too) silent more than 960 s at P (the latest exchange time among rows with max(t, arr) <= P).
  value: whole dollars (an int; 0 when seen with no row, M:r7) or None with the reason."""
import collections, heapq
from decimal import Decimal, ROUND_HALF_UP

US = 1_000_000
A1_US = 5 * US
MIN_US = 60 * US
DAY_US = 86_400 * US
W_US = 5 * US                                   # SETTINGS_A1_V4 S01/S02 window_s 5
ALIVE_US = 60 * US                              # reader v6: alive = a trade stamped in [tau - 60 s, tau] received by tau
TSIL_US = 960 * US                              # SETTINGS_A1_V4 market_silence_s
THIN_START, THIN_RECOVER, THIN_RUN = 0.01, 0.20, 5
ORDER = ('NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT')
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED'}
RULE = 'prod_A1_v3 98349a4fa1c99f12 re-coded as a stream (DEVIATION, proof pending)'
PRODUCER_SHA16 = None                           # set only after the L-T0 REAL proof PASSES (LAB1 review)


def half_up(x):
    return int(x.quantize(Decimal(1), rounding=ROUND_HALF_UP))                          # M:r2_round_once_half_up


def step_of(r):
    """the A1 step k (t_k = 5 s x k) whose window (t_k - 5 s, t_k] holds the row's EXCHANGE time"""
    return -((-r['t_ex_us']) // A1_US)


def bad(r):
    t, a = r.get('t_ex_us', -1), r.get('t_recv_us', -1)
    p, q = r.get('p'), r.get('q')
    return (t is None or t < 0 or a is None or a < 0 or r.get('side') not in ('SELL', 'BUY') or p is None or q is None
            or not (p == p) or not (q == q) or p <= 0 or q <= 0)                         # M:r4 (the reader's 'bad')


def dollars(r):
    ps = r.get('p_s') or r.get('px_str'); qs = r.get('q_s') or r.get('am_str')                 # the exchange's strings (iface v2 / adapter)
    return Decimal(ps if ps else repr(float(r['p']))) * Decimal(qs if qs else repr(float(r['q'])))   # M:exact_dollars


def day0(t_us):
    return (t_us // DAY_US) * DAY_US


class Thin:
    """one coin's minute counts and thin states, day by day (reader v6 thin(D, depth 1), carrying the end state of thin(D - 1, depth 0)).
    counts of a day exist from the day the engine started observing (zeros when no trade came: the stream exists, as a present but
    empty file), or when handed (set_counts: a history day, e.g. D-2 for D-1's base); missing (None) otherwise or when marked missing."""

    def __init__(self, observed_from):
        self.observed_from = observed_from       # the day start from which this engine sees every trade of the coin
        self.counts = {}; self.missing = set()
        self.base = {}; self.none = set(); self.done = {}; self.state = {}; self.valued = {}; self.fresh = {}

    def _counts(self, d):
        if d in self.missing:
            return None
        if d not in self.counts and d >= self.observed_from:
            self.counts[d] = [0] * 1440
        return self.counts.get(d)

    def count(self, t_ex, t_recv):
        d = day0(t_ex); m = (t_ex - d) // MIN_US
        if t_recv <= d + (m + 1) * MIN_US:                                                # M: counted when received by the minute's end
            c = self._counts(d)
            if c is not None:
                c[m] += 1

    def set_counts(self, d, counts):
        if counts is None:
            self.missing.add(d)
        else:
            self.counts[d] = list(counts)

    def _median_prev(self, d):
        prev = self._counts(d - DAY_US)
        if prev is None:
            return 0.0
        s = sorted(prev); n = len(s)
        return float((s[n // 2] + s[(n - 1) // 2]) / 2.0)                                 # = float(np.median(prev))

    def _open(self, d):
        for old in [x for x in list(self.counts) + list(self.done) if x < d - 2 * DAY_US]:    # bounded: 3 days kept
            for dct in (self.counts, self.base, self.done, self.state, self.valued, self.fresh):
                dct.pop(old, None)
            self.none.discard(old)
        base = self._median_prev(d)
        p = d - DAY_US
        carry = self.fresh[p] if (p in self.done and p not in self.none and self.done[p] == 1440) else (False, 0)   # M:carry
        self.base[d] = base; self.done[d] = 0; self.state[d] = [False] * 1440
        self.valued[d] = carry; self.fresh[d] = (False, 0)
        if self._counts(d) is None or base <= 0:
            self.none.add(d)

    def advance_to(self, d, m_last):
        """process minutes up to m_last of day d (both runs) when their counts are final"""
        if d not in self.done:
            self._open(d)
        if d in self.none:
            self.done[d] = max(self.done[d], m_last + 1); return
        c = self._counts(d); base = self.base[d]
        runs = [list(self.valued[d]), list(self.fresh[d])]
        for i in range(self.done[d], m_last + 1):
            x = c[i] / base
            for run in runs:
                if x < THIN_START:
                    run[0], run[1] = True, 0
                elif run[0]:
                    run[1] = run[1] + 1 if x >= THIN_RECOVER else 0
                    if run[1] >= THIN_RUN:
                        run[0], run[1] = False, 0
            self.state[d][i] = runs[0][0]
        self.valued[d] = tuple(runs[0]); self.fresh[d] = tuple(runs[1]); self.done[d] = max(self.done[d], m_last + 1)

    def thin_at(self, P):
        """(thin, base missing) of the last full minute ended by P (M:r5_thin_last_full_minute)"""
        d = day0(P); k = (P - d) // MIN_US - 1
        if k < 0:
            d = d - DAY_US; k = 1439
        if d < self.observed_from - DAY_US:
            return False, True
        self.advance_to(d, k)
        if d in self.none:
            return False, True
        return bool(self.state[d][k]), False


class A1Live:
    """the A1 block of one engine: per coin trades' live spans and thin state, per coin liquidation rows by step, the market's silence"""

    def __init__(self, coins, start_us, has_usdt=None):
        self.start_day = day0(start_us)
        self.has_usdt = has_usdt                 # None: every coin-day has its USDT stream (planted, live); else {(coin, day0): bool}
        self.alive = {}                          # coin -> [best_e, heap of (s, e)]
        self.thin = {}
        self.mkt = []                            # heap of (max(t, arr), t) not yet passed
        self.mkt_last = None
        for c in coins:
            self.add_coin(c)

    def add_coin(self, c):
        self.alive[c] = [-1, []]; self.thin[c] = Thin(self.start_day)

    def on_trade(self, r):
        c = r['coin']; t, a = r['t_ex_us'], r['t_recv_us']
        s = max(t, a); e = t + ALIVE_US
        if s <= e:
            heapq.heappush(self.alive[c][1], (s, e))
        self.thin[c].count(t, a)

    def on_liq(self, r):
        t, a = r.get('t_ex_us', -1), r.get('t_recv_us', -1)
        if t is not None and a is not None and t >= 0 and a >= 0:
            heapq.heappush(self.mkt, (max(t, a), t))                                       # M:r16_row_has_time M:r16_received_by_e

    def is_alive(self, c, P):
        st = self.alive[c]; h = st[1]
        while h and h[0][0] <= P:
            s, e = heapq.heappop(h)
            if e > st[0]:
                st[0] = e
        return st[0] >= P

    def silent(self, P):
        while self.mkt and self.mkt[0][0] <= P:
            m, t = heapq.heappop(self.mkt)
            if self.mkt_last is None or t > self.mkt_last:
                self.mkt_last = t
        return self.mkt_last is None or P - self.mkt_last > TSIL_US                       # M:r16_longer_than_T

    def value(self, c, P, rows, silent):
        """-> (S01, S02, reason, stale): rows = the step's liquidation rows (stamped in (P - 5 s, P]); only those received by P count"""
        idx = [r for r in rows if r['t_recv_us'] <= P and P - W_US < r['t_ex_us'] <= P]   # M:r1_after_start_up_to_end M:r1_received_by_e
        days = (day0(P) - DAY_US, day0(P)) if P - W_US < day0(P) else (day0(P),)
        thin, _ = self.thin[c].thin_at(P)
        cond = {'NO_FILE': self.has_usdt is not None and not all(self.has_usdt.get((c, d), False) for d in days),
                'TRADES_HOLE': not self.is_alive(c, P),
                'THIN_FEED': thin,
                'BAD_INPUT': any(bad(r) for r in idx)}
        reason = next((x for x in ORDER if cond[x]), None)
        if reason is not None:
            return None, None, reason, (reason in STALE_REASONS) or silent
        s01, s02, _, _ = self.value_rows(idx, P)
        return s01, s02, None, silent

    def value_rows(self, rows, P):
        """the sums alone (a LATE correction of a step that was seen): whole dollars of the rows received by P stamped in (P - 5 s, P]"""
        idx = [r for r in rows if r['t_recv_us'] <= P and P - W_US < r['t_ex_us'] <= P]
        if any(bad(r) for r in idx):
            return None, None, 'BAD_INPUT', False
        s01 = sum((dollars(r) for r in idx if r['side'] == 'SELL'), Decimal(0))          # M:r2_sum_raw M:r3_side
        s02 = sum((dollars(r) for r in idx if r['side'] == 'BUY'), Decimal(0))
        return float(half_up(s01)), float(half_up(s02)), None, False

    def state_size(self):
        return {'a1_alive_spans': sum(len(v[1]) for v in self.alive.values()), 'a1_market_heap': len(self.mkt),
                'a1_count_days': sum(len(th.counts) for th in self.thin.values())}
