"""livelayer_v1_ind_v1.py (BUILD1, 23 Oct 2026; design note README.md here; plan BUILD_PLAN_LIVE_INDICATORS_V6 section 11, LAB1 PASS
06:08:56Z). THE LIVE INDICATORS BLOCK, batch 1: NAUTILUS.S01 (SMA 20 of the close), NAUTILUS.S02 (EMA 20 of the close), NAUTILUS.S09
(VWAP from the 00:00 candle) of each coin at each minute end P, as layer 0's producer prod_NAUTILUS_v4 (2ad9df92f9f4f82f) gives them.

WHAT IS THE PRODUCER'S, IMPORTED (by file, sha16 checked at load: a mismatch REFUSES the start, never a crash loop): Ema, Win, q12, CTX,
THREE, Z, NEED (its settings file SETTINGS_NAUTILUS_V2.tsv), STALE_REASONS. The three settings' lines are its own (values() lines S01, S02,
S09 and step()'s e20 / smw[20] / vw lines), run on the same objects.

WHAT IS RE-CODED (DEVIATIONS, named; proven by test_livelayer_v1_ind_v1.py I1 and I2 against the producer itself):
 (1) THE CANDLE (prod_C13_v3 trades_at + NAUTILUS Candle.candle, rules 1, 2, 5 to 8) as a stream: per coin a ring of the trade rows of
     the last minute with their receive time and arrival number; at P: window = stamped in (P - 60 s, P] and received by P (rule 1);
     reasons in order TRADES_HOLE (not alive at P, or no good row and nothing to carry), THIN_FEED (A1's thin state of the last full
     minute: the engine's own Thin, the same reader rule), BAD_INPUT (a bad row in the window: price or amount not a number or <= 0);
     NO_FILE never live (the stream exists); a reason gives no candle and the chains are not stepped (rule 3); no good row but alive:
     the last good row in (stamp, arrival) order stamped by P - 60 s and received by P, from D - 1 or D, is carried (o = h = l = c, v 0);
     else open = the first good row, close = the last (stamp, then arrival: the file's line order), high / low = max / min, volume =
     the exact sum of the amounts (Decimal of the exchange text), known = the latest receive time; flags DUPLICATE_ROW (an id seen twice
     inside the ring: the file rule 'seen before in the file' is kept only for the last 2 minutes, named) and NO_RATE_BASE.
 (2) THE CHAIN, LEAN (RAM, LAB1 MUST (3)): rule 13 gives each day D its own chain from 00:00 of D - 2, so a coin runs THREE chains at
     once (for D, D + 1, D + 2), each holding only the three settings' state (n, the 20-close window, the EMA, the VWAP sums), not the
     producer's whole Chain (its 84 settings and 4,320-candle lists: about 3.5 MB a chain, 0.9 GB for 252 chains). The other 81 values
     are not computed (a later batch adds their states the same way, each proven against the producer).
Values: (value Decimal 12 places or None, reason, stale, flags, producer known_at); the live known_at is the compute time (the live
layer's rule), kept beside. A chain that missed candles (a start mid-chain, a COLD start with a hole) is NOT COMPLETE: its values are
empty with reason LIVE_WARMUP (stale), never a guess (complete = its first candle's window (start - 60 s, start] lies after the
block's start, and no minute end since was skipped; a carry in the first minutes after a start can miss a row from before it: named); WARM restarts keep every chain (state()/load()); COLD warms from the hour candle
files (hour_rows / warm) and is complete only when no minute was missed. PAPER F258."""
import collections, hashlib, importlib.util, math, os, sys
from decimal import Decimal, localcontext

US = 1_000_000
MIN_US = 60 * US
DAY_US = 86_400 * US
W_US = 60 * US
BACK = 2
PRODUCER_SHA16 = '2ad9df92f9f4f82f'
PRODUCER_DEFAULT = (os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'testbed', 'value_audit', 'code', 'L0_y52f11', 'value_audit', 'code') + '/'
                    'prod_NAUTILUS_v4.py')
CODES = ('NAUTILUS.S01', 'NAUTILUS.S02', 'NAUTILUS.S09')
SETTINGS = ('S01', 'S02', 'S09')
RING_KEEP_US = 120 * US                    # ids kept for the duplicate flag (rows themselves leave at the minute after their window)
LIVE_WARMUP = 'LIVE_WARMUP'

_NAU = None


class Refused(RuntimeError):
    pass


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def load_producer(path=None, want=PRODUCER_SHA16):
    """the producer module, imported from its file only when its sha16 is the pinned one (LAB1 MUST (2)): else Refused with a named line"""
    global _NAU
    path = path or os.environ.get('LIVELAYER_NAUTILUS') or PRODUCER_DEFAULT
    if not os.path.isfile(path):
        raise Refused('REFUSED indicators: producer file %s missing' % path)
    got = sha16(path)
    if got != want:
        raise Refused('REFUSED indicators: producer %s sha16 %s, pinned %s' % (path, got, want))
    if _NAU is not None and _NAU.__file__ == os.path.abspath(path):
        return _NAU
    d = os.path.dirname(os.path.abspath(path))
    if d not in sys.path:
        sys.path.insert(0, d)
    spec = importlib.util.spec_from_file_location('prod_NAUTILUS_v4', path)
    m = importlib.util.module_from_spec(spec); sys.modules['prod_NAUTILUS_v4'] = m; spec.loader.exec_module(m)
    _NAU = m
    return m


def day0(t):
    return (t // DAY_US) * DAY_US


def dec(x):
    """the exchange's number exactly: the text when given, else the shortest text of the float (the feed's float(text))"""
    return x if isinstance(x, Decimal) else Decimal(x if isinstance(x, str) else repr(float(x)))


def is_bad(px, q):
    try:
        p = float(px); a = float(q)
    except (TypeError, ValueError):
        return True
    return not (math.isfinite(p) and math.isfinite(a)) or p <= 0 or a <= 0


class LeanChain:
    """one coin's chain for one day d0 (started at d0 - 2 days): the state of S01, S02 and S09 only, by the producer's own objects"""
    __slots__ = ('d0', 'start', 'n', 'complete', 'known', 'e20', 'w20', 'vw_pv', 'vw_v')

    def __init__(self, N, d0, start, complete=True):
        self.d0, self.start, self.n, self.complete, self.known = d0, start, 0, complete, None
        self.e20, self.w20 = N.Ema(20), N.Win(20); self.vw_pv, self.vw_v = N.Z, N.Z

    def step(self, N, t, o, h, l, c, v, known):
        with localcontext(N.CTX):
            t3 = h + l + c
            self.n += 1
            self.known = known if self.known is None else max(self.known, known)          # producer M:r16_known_at_latest
            self.e20.up(c)                                                               # producer step(): self.e20.up(c)
            self.w20.push(c)                                                             # producer step(): self.smw[20].push(c)
            if t >= self.d0:
                self.vw_pv += t3 * v; self.vw_v += v                                     # producer M:r7_vwap_from_the_00_candle

    def values(self, N):
        """{setting: Decimal or 'EMPTY:<reason>'} as the producer's values() lines S01, S02, S09"""
        R = {}; n = self.n
        with localcontext(N.CTX):
            def put(k, f):
                if n < N.NEED[k]:
                    R[k] = 'EMPTY:WARMUP'; return
                v = f()
                R[k] = v if isinstance(v, str) else N.q12(v)
            put('S01', lambda: self.w20.s / Decimal(len(self.w20.d)))
            put('S02', lambda: self.e20.v)
            put('S09', lambda: ('EMPTY:NO_VOLUME' if self.vw_v == 0 else self.vw_pv / (N.THREE * self.vw_v)))
        return R

    def state(self):
        return (self.d0, self.start, self.n, self.complete, self.known, self.e20.v, self.e20.c, list(self.w20.d), self.vw_pv, self.vw_v)

    @classmethod
    def from_state(cls, N, st):
        d0, start, n, complete, known, ev, ec, wd, pv, vv = st
        ch = cls(N, d0, start, complete); ch.n, ch.known = n, known
        ch.e20.v, ch.e20.c = ev, ec
        for x in wd:
            ch.w20.push(x)
        ch.vw_pv, ch.vw_v = pv, vv
        return ch


class Coin:
    """one coin's trade ring, carry candidate, alive spans and its chains"""
    __slots__ = ('ring', 'ids', 'best', 'pend', 'chains', 'seq')

    def __init__(self):
        self.ring = []             # [t, a, seq, px Decimal, q Decimal, bad, dup] of rows stamped at or after the last P computed
        self.ids = collections.OrderedDict()   # id -> t (the last 2 minutes): the duplicate flag
        self.best = None           # (t, seq, a, px) the last good row in (t, seq) order with t < last P and a <= last P
        self.pend = []             # good rows with t < last P received after it: carry candidates later
        self.chains = {}           # d0 -> LeanChain
        self.seq = 0


class Ind:
    """the block. on_trade(r) for every trade row (before any dedupe: the producer counts a repeated row); minute(P, thin_at) at each
    minute end once every row received by P is in; values(c, P) -> {code: row}"""

    def __init__(self, coins, start_us, producer=None, want=PRODUCER_SHA16):
        self.N = load_producer(producer, want)
        self.start = int(start_us)
        self.coins = {c: Coin() for c in coins}
        self.last_P = None
        self.out = {}              # (coin, P) -> (candle, {setting: value or 'EMPTY:..'} or None)
        self.counts = {'rows': 0, 'bad': 0, 'dup': 0, 'carried': 0, 'late_after_P': 0}

    def add_coin(self, c):
        self.coins.setdefault(c, Coin())

    # ---------------------------------------------------------------- input
    def on_trade(self, r):
        k = self.coins.get(r['coin'])
        if k is None:
            return
        t, a = int(r['t_ex_us']), int(r['t_recv_us'])
        if t < 0 or a < 0:
            return                                                                       # producer M:g4_no_stamp_no_window
        px, q = r.get('px_s', r.get('px')), r.get('q_s', r.get('qty'))
        bad = is_bad(px, q)
        k.seq += 1; self.counts['rows'] += 1
        tid = r.get('id'); dup = tid is not None and tid in k.ids
        if tid is not None and not dup:
            k.ids[tid] = t
        self.counts['bad'] += bad; self.counts['dup'] += dup
        row = [t, a, k.seq, None if bad else dec(px), None if bad else dec(q), bad, dup]
        if self.last_P is not None and t < self.last_P:
            self.counts['late_after_P'] += 1                                             # its windows are past: a carry candidate only
            if not bad:
                k.pend.append(row)
            return
        k.ring.append(row)

    # ---------------------------------------------------------------- the minute
    def candle(self, c, P, thin):
        """(reason, o, h, l, c, v, known, flags) of coin c's 60 s ending at P: the producer's Candle.candle (rules 1, 2, 5 to 8)"""
        k = self.coins[c]
        alive = any(r[1] <= P and P - W_US <= r[0] <= P for r in k.ring) or \
            any(r[1] <= P and P - W_US <= r[0] <= P for r in k.pend)                      # reader: a trade stamped in [P-60s, P] received by P
        win = sorted((r for r in k.ring if P - W_US < r[0] <= P and r[1] <= P), key=lambda r: (r[0], r[2]))   # M:r1_after_start_up_to_end, received by P
        good = [r for r in win if not r[5]]
        car = None
        if alive and not good:
            cands = [(r[0], r[2], r[1], r[3]) for r in k.ring if r[0] <= P - W_US and r[1] <= P and not r[5]]
            cands += [(r[0], r[2], r[1], r[3]) for r in k.pend if r[0] <= P - W_US and r[1] <= P]
            if k.best is not None:
                cands.append(k.best)
            cands = [x for x in cands if x[0] >= day0(P) - DAY_US]                         # the Coin of day D holds D - 1 and D only
            car = max(cands) if cands else None                                          # M:r5_carried_last_good_row
        thin_on, nobase = thin
        cond = (('TRADES_HOLE', not alive or (not good and car is None)), ('THIN_FEED', thin_on),
                ('BAD_INPUT', any(r[5] for r in win)))
        reason = next((n for n, x in cond if x), None)                                   # M:r6 order (NO_FILE never live)
        if reason is not None:
            return (reason, None, None, None, None, None, P, [])
        fl = ['NO_RATE_BASE'] if nobase else []
        if good:
            if any(r[6] for r in good):
                fl.append('DUPLICATE_ROW')
            flags = sorted('%s:%s' % (x, c) for x in fl)
            pxs = [r[3] for r in good]
            with localcontext(self.N.CTX):
                vol = sum((r[4] for r in good), Decimal(0))                               # M:r2_volume_each_row (exact amounts)
            return (None, good[0][3], max(pxs), min(pxs), good[-1][3], vol, max(r[1] for r in good), flags)
        self.counts['carried'] += 1
        flags = sorted('%s:%s' % (x, c) for x in fl)
        return (None, car[3], car[3], car[3], car[3], self.N.Z, car[2], flags)              # M:r2_no_trade_flat_volume_0

    def minute(self, P, thin_at):
        """every coin at the minute end P (P on the minute grid, increasing); thin_at(c, P) -> (thin, base missing)"""
        P = int(P)
        if P % MIN_US:
            raise ValueError('minute %d is not a minute end' % P)
        if self.last_P is not None and P <= self.last_P:
            raise ValueError('minute %d not after %d' % (P, self.last_P))
        first = self.last_P is None
        for c in sorted(self.coins):
            k = self.coins[c]
            if P % DAY_US == 0:                                                          # rule 13: the chain of day P + 2 starts here
                d = P + BACK * DAY_US
                k.chains.setdefault(d, LeanChain(self.N, d, P, complete=(P - W_US >= self.start)))   # its first window seen whole
            for d in [d for d in k.chains if k.chains[d].d0 + DAY_US <= P]:
                del k.chains[d]                                                          # its day is over
            if first:
                for d in range(day0(P), day0(P) + (BACK + 1) * DAY_US, DAY_US):
                    k.chains.setdefault(d, LeanChain(self.N, d, d - BACK * DAY_US, complete=(d - BACK * DAY_US - W_US >= self.start and d - BACK * DAY_US >= P)))
            cd = self.candle(c, P, thin_at(c, P))
            if cd[0] is None:
                for ch in k.chains.values():
                    if ch.start <= P:
                        ch.step(self.N, P, cd[1], cd[2], cd[3], cd[4], cd[5], cd[6])       # M:r3_skip_empty_candle
            ch = k.chains.get(day0(P))
            vals = None
            if cd[0] is None:
                vals = ch.values(self.N) if (ch is not None and ch.complete) else {s: 'EMPTY:' + LIVE_WARMUP for s in SETTINGS}
            self.out[(c, P)] = (cd, vals, ch.known if ch is not None else None)
            self._evict(k, P)
        self.last_P = P

    def _evict(self, k, P):
        keep = []
        for r in k.ring:
            if r[0] < P:
                if not r[5]:
                    if r[1] <= P:
                        x = (r[0], r[2], r[1], r[3])
                        if k.best is None or x > k.best:
                            k.best = x
                    else:
                        k.pend.append(r)
            else:
                keep.append(r)
        k.ring = keep
        if k.pend:
            still = []
            for r in k.pend:
                if r[1] <= P:
                    x = (r[0], r[2], r[1], r[3])
                    if k.best is None or x > k.best:
                        k.best = x
                else:
                    still.append(r)
            k.pend = still
        while k.ids:
            tid, t = next(iter(k.ids.items()))
            if t >= P - RING_KEEP_US:
                break
            k.ids.popitem(last=False)

    # ---------------------------------------------------------------- output
    def rows(self, c, P):
        """{setting: (value Decimal or None, reason, stale, flags, known)} as the producer's rows_of (rules 15, 16, 18)"""
        cd, vals, known = self.out[(c, P)]
        if vals is None:
            return {s: (None, cd[0], cd[0] in self.N.STALE_REASONS, '', P) for s in SETTINGS}
        fl = ','.join(cd[7]); R = {}
        for s in SETTINGS:
            v = vals[s]
            if isinstance(v, str):
                R[s] = (None, v[6:], v[6:] == LIVE_WARMUP, '', P)
            else:
                R[s] = (v, None, False, fl, known)
        return R

    def release_before(self, P):
        """drop the rows of minutes before P (the seal has them)"""
        for key in [x for x in self.out if x[1] < P]:
            del self.out[key]

    # ---------------------------------------------------------------- restarts
    def state(self):
        return dict(version='ind_v1', start=self.start, last_P=self.last_P, counts=dict(self.counts),
                    coins={c: dict(ring=[list(r) for r in k.ring], ids=list(k.ids.items()), best=k.best, pend=[list(r) for r in k.pend],
                                   seq=k.seq, chains=[ch.state() for ch in k.chains.values()]) for c, k in self.coins.items()},
                    out=dict(self.out))

    def load(self, st):
        if st.get('version') != 'ind_v1':
            raise ValueError('indicator state %r: ind_v1 only' % (st.get('version'),))
        self.start, self.last_P, self.counts = st['start'], st['last_P'], dict(st['counts'])
        self.coins = {}
        for c, x in st['coins'].items():
            k = Coin(); k.ring = [list(r) for r in x['ring']]; k.ids = collections.OrderedDict(x['ids']); k.best = x['best']
            k.pend = [list(r) for r in x['pend']]; k.seq = x['seq']
            k.chains = {s[0]: LeanChain.from_state(self.N, s) for s in x['chains']}
            self.coins[c] = k
        self.out = dict(st['out'])

    def hour_rows(self, h0):
        """the candles of the hour (h0, h0 + 1 h]: [(coin, P, candle)] (a COLD start warms the chains from these)"""
        return [(c, P, v[0]) for (c, P), v in sorted(self.out.items()) if h0 < P <= h0 + 3600 * US]

    def warm(self, candles, upto_P):
        """COLD: chains rebuilt from stored candles [(coin, P, candle)] of every minute end from 00:00 of D - 2 to upto_P; a chain is
        complete only if every minute from its start to upto_P has a stored candle (else LIVE_WARMUP until a new day's chain)"""
        by = collections.defaultdict(dict)
        for c, P, cd in candles:
            by[c][int(P)] = cd
        D = day0(upto_P)
        for c in sorted(self.coins):
            k = self.coins[c]; k.chains = {}
            for d in range(D, D + (BACK + 1) * DAY_US, DAY_US):
                s = d - BACK * DAY_US
                have = all(P in by[c] for P in range(s, upto_P + 1, MIN_US)) if s <= upto_P else True
                k.chains[d] = LeanChain(self.N, d, s, complete=have)
            for P in sorted(by[c]):
                if P > upto_P:
                    continue
                cd = by[c][P]
                if cd[0] is None:
                    for ch in k.chains.values():
                        if ch.start <= P:
                            ch.step(self.N, P, cd[1], cd[2], cd[3], cd[4], cd[5], cd[6])
        self.last_P = upto_P

    def state_size(self):
        return {'ind_ring_rows': sum(len(k.ring) + len(k.pend) for k in self.coins.values()),
                'ind_ids': sum(len(k.ids) for k in self.coins.values()),
                'ind_chains': sum(len(k.chains) for k in self.coins.values()), 'ind_out': len(self.out)}
