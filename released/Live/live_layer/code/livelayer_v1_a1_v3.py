"""livelayer_v1_a1_v3.py (BUILD1, 22 Oct 2026) = livelayer_v1_a1_v2.py daeb4382 + LAB1 RULING 13:46:26Z (rule 16 and the roster): the
coins that get A1, and the coins whose liquidations count for rule 16's market silence, are the PRODUCER's own roster(D), read from the
same file the build reads (<VOLAT_FOR>/knowledge/roster/ROSTER_<monday of D>.csv, VOLAT_FOR = root_year52r, prod_A1_v3 lines 85-90),
never the feed's list; a coin outside it gets no A1 at all (no row, named outside), as the build. No roster file for D: no coin gets A1
and rule 16 is off (the producer: NO_ROSTER, market rows only). The silence keeps one latest-time per coin so the set can change by day.
PROOF on 20 and 21 Oct: J477003 (every built coin, 1,728,000 steps a day equal). v2 text follows.
livelayer_v1_a1_v2.py (BUILD1, 22 Oct 2026; LAB1 ruling Q1 12:25:02Z 'the PRODUCER's rule wins'; Q3 lead prod_A1_v3 98349a4f).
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
import collections, csv, datetime, hashlib, heapq, os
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
RULE = 'prod_A1_v3 98349a4fa1c99f12 re-coded as a stream (DEVIATION; REAL proof J477003, 20 and 21 Oct, every built coin)'
PRODUCER_SHA16 = '98349a4fa1c99f12'             # the REAL proof PASSED: J477003 (LAB1 REVIEW 13:46:26Z), so the seal may write lab_days_live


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


ROSTER_DIR_DEFAULT = None                       # V1.4.1 (R1 A1d): no code default outside the release; the settings name the folder


def monday(d0_us):
    d = datetime.datetime.fromtimestamp(d0_us // US, datetime.timezone.utc).date()
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


class Roster:
    """the A1 producer's roster(D): ROSTER_<monday>.csv of its VOLAT_FOR tree (coin column; '#' lines skipped, as prod_A1_v3.roster);
    None for a day without the file. A planted dict {day start us: [coins]} may stand in for the files (tests)."""

    def __init__(self, folder=None, planted=None, coins_ref=None):
        self.folder = folder or os.environ.get('LIVELAYER_A1_ROSTER_DIR') or ROSTER_DIR_DEFAULT
        self.planted = planted; self.cache = {}; self.seen = {}; self.coins_ref = coins_ref
        if self.folder is None and planted is None and coins_ref is None:
            raise ValueError('SETTINGS ERROR no A1 roster folder (a1_roster_dir): no default outside the release (V1.4.1, REVIEW_V1_4_R1 A1d)')

    def coins(self, d0_us):
        if self.coins_ref is not None:                  # planted tests: the engine's own coins are the roster (TEST2 expect_v1 writes the same)
            return frozenset(self.coins_ref)
        if self.cache.get(d0_us) is not None:           # LIVE4 2 Nov: 'no file yet' is not remembered, in a checkpoint least of all: a weekly file landing after midnight is taken at the next call
            return self.cache[d0_us]
        if self.planted is not None:
            s = self.planted.get(d0_us); s = None if s is None else frozenset(s)
        else:
            p = os.path.join(self.folder, 'ROSTER_%s.csv' % monday(d0_us))
            if not os.path.exists(p):
                # : last week's coins until the week's file lands, not remembered
                # V1.4 (LIVE4_LL 6 Nov): the newest earlier week's file, no 4-week limit (the release never receives a file by itself)
                mon = monday(d0_us)
                older = sorted(n for n in (os.listdir(self.folder) if os.path.isdir(self.folder) else ()) if len(n) == 19 and n.startswith('ROSTER_') and n.endswith('.csv') and n[7:15].isdigit() and n[7:15] < mon)
                if older:
                    q = os.path.join(self.folder, older[-1])
                    return frozenset(r['coin'] for r in csv.DictReader(l for l in open(q) if not l.startswith('#')))
                s = None                                                                   # M:r8_no_roster
            else:
                rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
                s = frozenset(r['coin'] for r in rows)
                self.seen[os.path.basename(p)] = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
        self.cache[d0_us] = s
        return s


class A1Live:
    """the A1 block of one engine: per coin trades' live spans and thin state, per coin liquidation rows by step, the market's silence"""

    def __init__(self, coins, start_us, has_usdt=None, roster=None):
        self.start_day = day0(start_us); self.roster = roster if roster is not None else Roster()
        self.last = {}                           # coin -> latest exchange time of its rows with max(t, arr) <= the last P asked
        self.pend = {}                           # coin -> heap of (max(t, arr), t) not yet passed
        self.has_usdt = has_usdt                 # None: every coin-day has its USDT stream (planted, live); else {(coin, day0): bool}
        self.alive = {}                          # coin -> [best_e, heap of (s, e)]
        self.thin = {}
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
            heapq.heappush(self.pend.setdefault(r['coin'], []), (max(t, a), t))           # M:r16_row_has_time M:r16_received_by_e

    def is_alive(self, c, P):
        st = self.alive[c]; h = st[1]
        while h and h[0][0] <= P:
            s, e = heapq.heappop(h)
            if e > st[0]:
                st[0] = e
        return st[0] >= P

    def silent(self, P):
        """rule 16 at P over the roster(D of P)'s coins (M:r16_every_roster_coin); no roster: off (M:r16_no_roster_rule_off)"""
        ro = self.roster.coins(day0(P))
        for c, h in self.pend.items():
            while h and h[0][0] <= P:
                m, t = heapq.heappop(h)
                if t > self.last.get(c, -1):
                    self.last[c] = t
        if ro is None:
            return False
        v = [self.last[c] for c in ro if c in self.last]
        last = max(v) if v else None
        return last is None or P - last > TSIL_US                                          # M:r16_longer_than_T

    def in_roster(self, c, P):
        """the coin gets A1 at P only when it is on roster(D of P) (the build: one coin job per roster coin, nothing else)"""
        ro = self.roster.coins(day0(P))
        return ro is not None and c in ro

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
        return {'a1_alive_spans': sum(len(v[1]) for v in self.alive.values()), 'a1_market_heap': sum(len(h) for h in self.pend.values()),
                'a1_count_days': sum(len(th.counts) for th in self.thin.values())}
