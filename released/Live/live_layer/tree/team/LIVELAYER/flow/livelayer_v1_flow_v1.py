"""livelayer_v1_flow_v1.py (BUILD1, 23 Oct 2026; design note README.md here; plan BUILD_PLAN_LIVE_METRICS_B2_V1 batch 2a). THE LIVE FLOW
BLOCK: B1 (taker flow), B2 (VPIN, market one-sided share), B3 (trade counts, blocks, dollars a minute) of each coin and the market at each
minute end P (B1.S09 at its 5 s steps), as layer 0's producers give them.

WHAT IS THE PRODUCERS' (imported by file, sha16 checked; a mismatch REFUSES): every value line: their Tape methods (B1 part, last1000,
vals; B2 window, ev; B3 cut, reason, ev), coin_row, B1 mkt / drift / markets, B2 market_rows, B3 blank and SET, the rounding.
WHAT IS RE-CODED (named DEVIATIONS, proven by test_livelayer_v1_flow_v1.py F1 to F3 against the producers' day(D)):
 (1) the Tape's CONSTRUCTOR: the same arrays (t, arr, side, bad, dup, units, block, sums) made each minute from the live rows the block
     holds per coin: rows of D-1 and D, the last 1,900 s and at least the last 3,000 rows (every window of the three is at most 1,800 s or
     1,000 rows; with 3,000 rows kept the SHORT_HISTORY test of 1,000 rows reads as the producers' D-1 tail gives it); exact integers:
     price and amount as their decimal texts, units = price x amount at the coin's largest decimals so far;
 (2) alive and alive_all: the live spans of the same rows (a row stamped t, received a, is a span [max(t, a), t + 60 s]: the reader's rule);
 (3) thin: day D's minutes from A1's Thin (the reader rule, depth 1), D-1's minutes (k < 0) by the fresh run of D-1 (depth 0) recomputed
     from A1's own minute counts, as the producers read thin(D-1, 0);
 (4) a repeated id: seen before among the rows held (the producers: before in the day's file; the live ids of the last 1,900 s);
     a RE-FED row after a WARM restore (its id held AND received at or before the newest receive time the checkpoint holds) is not a
     repeat the producers ever saw: skipped and counted 'refed' (LIVE4 12:06:32Z ask (2); test_livelayer_v1_engine_v16_warmdup W2);
 (5) B1.S13 and S14 (120 minute ends of S12): the S12 the block computed at those minutes; minutes it did not compute are LIVE_WARMUP
     and the setting is SHORT_HISTORY (the producer's own reason) until 120 are held;
 (6) B1.S09 (5 s): its 12 steps of a minute are computed at the minute's end (from rows received by each step), so its known_at is up
     to 60 s after the step;
 (7) the A variants (.seen_at_e_off, .order_off, .mean_off) are not computed live (no percent table; named).
Rows: {(setting, coin or MARKET, P): (value, reason, stale, flags, producer known_at)}; the live known_at is the compute time. PAPER F258."""
import collections, hashlib, importlib.util, os, sys
from decimal import Decimal
import numpy as np

US = 1_000_000
MIN_US = 60 * US
DAY_US = 86_400 * US
KEEP_US = 1900 * US
KEEP_ROWS = 3000
ALIVE_US = 60 * US
PRODUCER_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'testbed', 'value_audit', 'code', 'L0_y52f11', 'value_audit', 'code')
PINS = {'B1': ('prod_B1_v3.py', 'efc2bc5223eb88e8'), 'B2': ('prod_B2_v1.py', '4db4f27894c16938'), 'B3': ('prod_B3_v2.py', '20653ca19629f7b0')}
MUTANT = {}                                                    # tests only: planted faults (the mutants of F8)
_P = None


class Refused(RuntimeError):
    pass


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def load_producers(folder=None):
    """(B1, B2, B3) producer modules, each imported only when its sha16 is the pinned one"""
    global _P
    if _P is not None:
        return _P
    d = folder or os.environ.get('LIVELAYER_PRODUCERS') or PRODUCER_DIR
    if d not in sys.path:
        sys.path.insert(0, d)
    mods = []
    for g in ('B1', 'B2', 'B3'):
        f, want = PINS[g]; p = os.path.join(d, f)
        if not os.path.isfile(p) or sha16(p) != want:
            raise Refused('REFUSED flow: %s sha16 %s, pinned %s' % (p, sha16(p) if os.path.isfile(p) else 'missing', want))
        spec = importlib.util.spec_from_file_location(f[:-3], p); m = importlib.util.module_from_spec(spec)
        sys.modules[f[:-3]] = m; spec.loader.exec_module(m); mods.append(m)
    _P = tuple(mods)
    return _P


def day0(t):
    return (t // DAY_US) * DAY_US


def _dec(x):
    """(integer mantissa, decimals) of the exchange's number (the feed's float of its text)"""
    s = x if isinstance(x, str) else repr(float(x))
    if 'e' not in s and 'E' not in s and 'n' not in s:
        i, _, f = s.partition('.')
        f = f.rstrip('0') if f else ''
        return (int(i + f) if (i + f).lstrip('-') else 0, len(f))
    d = Decimal(s); sign, digits, exp = d.as_tuple()
    if not isinstance(exp, int):
        return None
    n = int(d.scaleb(-exp)) if exp < 0 else int(d)
    return (n, -exp if exp < 0 else 0)


class Spans:
    """the reader's live spans of one coin's rows: alive(tau) = a row stamped in [tau - 60 s, tau] received by tau"""

    def __init__(self, t, a):
        s = np.maximum(t, a); e = t + ALIVE_US; keep = s <= e; s, e = s[keep], e[keep]
        if len(s):
            o = np.argsort(s, kind='stable'); s, e = s[o], e[o]
            ce = np.maximum.accumulate(e); new = np.empty(len(s), bool); new[0] = True; new[1:] = s[1:] > ce[:-1]
            idx = np.flatnonzero(new); self.s = s[idx]; self.e = np.append(ce[idx[1:] - 1], ce[-1])
        else:
            self.s = self.e = np.zeros(0, np.int64)

    def alive(self, tau):
        i = np.searchsorted(self.s, tau, 'right') - 1
        return bool(i >= 0 and self.e[i] >= tau)

    def alive_all(self, lo, hi):
        i = np.searchsorted(self.s, lo, 'right') - 1
        return bool(i >= 0 and self.e[i] >= hi)


def fresh_states(th, d):
    """thin(d, depth 0): the minute states of day d from A1's minute counts with no carry (the reader's fresh run)"""
    import livelayer_v1_a1_v3 as A1B
    c = th._counts(d); prev = th._counts(d - DAY_US)
    if c is None or prev is None:
        return None
    s = sorted(prev); n = len(s); base = float((s[n // 2] + s[(n - 1) // 2]) / 2.0)
    if base <= 0:
        return None
    on, good = False, 0; st = []
    for x in c:
        x = x / base
        if x < A1B.THIN_START:
            on, good = True, 0
        elif on:
            good = good + 1 if x >= A1B.THIN_RECOVER else 0
            if good >= A1B.THIN_RUN:
                on, good = False, 0
        st.append(on)
    return st


FIELDS = (('t', np.int64), ('a', np.int64), ('seq', np.int64), ('side', np.int8), ('bad', bool), ('dup', bool), ('pm', np.int64),
          ('pd', np.int8), ('qm', np.int64), ('qd', np.int8))


class Coin:
    __slots__ = ('pend', 'A', 'ids', 'seq')

    def __init__(self):
        self.pend = []      # rows since the last minute: [t, a, seq, side, bad, dup, px mantissa, px decimals, q mantissa, q decimals]
        self.A = {f: np.zeros(0, d) for f, d in FIELDS}   # the rows held, in (stamp, arrival) order
        self.ids = collections.OrderedDict()   # id -> t, in arrival order (the rows held)
        self.seq = 0

    def merge(self):
        if not self.pend:
            return
        M = np.array(self.pend, np.int64)
        new = {f: M[:, i].astype(d) for i, (f, d) in enumerate(FIELDS)}
        late = len(self.A['t']) and int(new['t'].min()) < int(self.A['t'][-1])
        A = {f: np.concatenate([self.A[f], new[f]]) for f, _ in FIELDS}
        o = np.lexsort((A['seq'], A['t']))
        if late or not np.all(o == np.arange(len(o))):
            A = {f: A[f][o] for f, _ in FIELDS}
        self.A = A; self.pend = []


class Flow:
    def __init__(self, coins, start_us, producers=None):
        self.P1, self.P2, self.P3 = load_producers(producers)
        self.coins = {c: Coin() for c in coins}; self.start = int(start_us); self.last_P = None
        self.out = {'B1': {}, 'B2': {}, 'B3': {}}
        self.s08 = {}                                   # P -> {coin: B1 S08 result} (B1.S12's history)
        self.s12 = {}                                   # P -> B1 S12 market result
        self.fresh = {}; self.job = None
        self.counts = {'rows': 0, 'bad': 0, 'dup': 0, 'refed': 0}
        self.recv_max = -1; self.horizon = -1           # the newest receive time handed; at a restore, the checkpoint's (re-fed rows)

    def add_coin(self, c):
        self.coins.setdefault(c, Coin())

    # ---------------------------------------------------------------- input
    def on_trade(self, r):
        k = self.coins.get(r['coin'])
        if k is None:
            return
        t, a = int(r['t_ex_us']), int(r['t_recv_us'])
        if t < 0 or a < 0:
            return
        px, q = r.get('px_s', r.get('px')), r.get('q_s', r.get('qty'))
        p = _dec(px) if px is not None else None; qq = _dec(q) if q is not None else None
        bad = p is None or qq is None or p[0] <= 0 or qq[0] <= 0
        side = 0 if bad else (-1 if r.get('buyer_maker') else 1)
        tid = r.get('id'); dup = tid is not None and tid in k.ids
        if dup and a <= self.horizon and not MUTANT.get('no_refed_guard'):
            self.counts['refed'] += 1                                        # re-fed after a WARM restore: already in the tape
            return
        if a > self.recv_max:
            self.recv_max = a
        if tid is not None and not dup:
            k.ids[tid] = t
        k.seq += 1; self.counts['rows'] += 1; self.counts['bad'] += bad; self.counts['dup'] += dup
        k.pend.append([t, a, k.seq, side, bad, dup] + ([0, 0, 0, 0] if bad else [p[0], p[1], qq[0], qq[1]]))

    # ---------------------------------------------------------------- the tape
    def _tape(self, c, P):
        k = self.coins[c]; k.merge(); A = k.A                                # stamp, then arrival (the file's line order)
        t, arr = A['t'], A['a']
        pp = int(A['pd'].max()) if len(t) else 0; qp = int(A['qd'].max()) if len(t) else 0
        px = A['pm'] * np.power(10, pp - A['pd'].astype(np.int64))
        units = px * (A['qm'] * np.power(10, qp - A['qd'].astype(np.int64)))
        return dict(t=t, arr=arr, side=A['side'], bad=A['bad'], dup=A['dup'], px=px, units=units, K=pp + qp, d0=day0(P), spans=Spans(t, arr))

    def _thin_k(self, th, d0, k):
        if MUTANT.get('thin_ignored'):
            return False, False
        if k >= 0:
            if d0 not in th.done:
                th._open(d0)
            if d0 in th.none:
                return False, True
            th.advance_to(d0, k)
            return bool(th.state[d0][k]), False
        d = d0 - DAY_US
        key = (id(th), d)
        if key not in self.fresh:
            self.fresh[key] = fresh_states(th, d)
        st = self.fresh[key]
        if st is None:
            return False, True
        return bool(st[1440 + k]), False

    def _mk(self, cls, g, c, T, th, D):
        """a producer Tape made from the live arrays (the re-coded constructor, deviation (1)), every method the producer's"""
        tp = cls.__new__(cls); d0 = T['d0']
        tp.coin, tp.D, tp.d0, tp.Dp = c, D, d0, None
        tp.has = {D: True, None: True}
        tp.lr = T['spans']
        tp.t, tp.arr, tp.side, tp.bad, tp.dup, tp.units = T['t'], T['arr'], T['side'], T['bad'], T['dup'], T['units']
        tp.K = T['K']; tp.lag = int((tp.arr - tp.t).max()) if len(tp.t) else 0
        tp.isD = tp.t >= d0
        flow = self
        tp.thin_k = lambda k: flow._thin_k(th, d0, k)
        if g in ('B1', 'B2'):
            tp.cD = np.concatenate([[0], np.cumsum(tp.isD, dtype=np.int64)])
        if g == 'B1':
            W = MUTANT.get('whale', self.P1.WHALE)
            tp.whale = tp.units >= W * 10 ** tp.K
            nb = np.ones(len(tp.t), bool)
            if len(tp.t) > 1:
                nb[1:] = (tp.t[1:] != tp.t[:-1]) | (tp.side[1:] != tp.side[:-1])
                if not MUTANT.get('block_stamp_only'):
                    nb[1:] |= T['px'][1:] != T['px'][:-1]
            tp.block = np.cumsum(nb, dtype=np.int64)
            z = lambda a: np.concatenate([[0], np.cumsum(a, dtype=np.int64)])
            b, s = tp.side == 1, tp.side == -1
            tp.cb, tp.cs = z(np.where(b, tp.units, 0)), z(np.where(s, tp.units, 0))
            tp.cwb, tp.cws = z(np.where(b & tp.whale, tp.units, 0)), z(np.where(s & tp.whale, tp.units, 0))
            tp.cache = {}
        if g == 'B3':
            nb = np.ones(len(tp.t), bool)
            if len(tp.t) > 1:
                nb[1:] = (tp.t[1:] != tp.t[:-1]) | (tp.side[1:] != tp.side[:-1])
            nbo = nb.copy()
            if len(tp.t) > 1 and not MUTANT.get('block_stamp_only'):
                nb[1:] |= T['px'][1:] != T['px'][:-1]
            tp.block, tp.oblock = np.cumsum(nb, dtype=np.int32), np.cumsum(nbo, dtype=np.int32)
            tp.cu = np.concatenate([[0], np.cumsum(tp.units, dtype=np.int64)])
        if g == 'B3':
            tp.thin_at = lambda P: tp.thin_k((P - d0) // MIN_US - 1)
        return tp

    # ---------------------------------------------------------------- the minute
    def minute(self, P, thins):
        """every coin and the market at the minute end P, at once (tests; the engine spreads it: begin() then work() each step)"""
        self.begin(P, thins)
        self.work(len(self.coins))

    def begin(self, P, thins):
        """open the minute end P (increasing); thins = {coin: A1's Thin}. A minute still open is finished first"""
        P = int(P)
        if P % MIN_US:
            raise ValueError('minute %d is not a minute end' % P)
        if self.job is not None:
            self.work(len(self.coins))
        if self.last_P is not None and P <= self.last_P:
            raise ValueError('minute %d not after %d' % (P, self.last_P))
        D = int(self.P1.datetime.datetime.fromtimestamp(P // US, self.P1.datetime.timezone.utc).strftime('%Y%m%d'))
        self.job = dict(P=P, D=D, thins=thins, todo=sorted(self.coins), res1={}, res2={})

    def busy(self):
        return self.job is not None

    def work(self, n):
        """compute up to n coins of the open minute (the minute's work spread over the engine's steps: every step stays short); the market
        rows when the last coin is done. -> True when the minute is closed"""
        J = self.job
        if J is None:
            return True
        B1, B2, B3 = self.P1, self.P2, self.P3; P, D = J['P'], J['D']
        while J['todo'] and n > 0:
            c = J['todo'].pop(0); n -= 1
            self._coin(c, P, D, J['thins'][c], J['res1'], J['res2'])
        if J['todo']:
            return False
        res1, res2 = J['res1'], J['res2']
        got = [(c, {'B': {0: res1[c]}}, None) for c in sorted(res1)]
        self.s12[P] = B1.mkt(P, 'S12', [(c, res1[c]['S08']) for c in sorted(res1)])
        hist = {}
        for j in range(120):
            x = P - j * MIN_US
            hist[x] = self.s12.get(x, ('LIVE_WARMUP', None, x, 0, '', False))
        for n_, row in B1.markets(P, 0, got, hist).items():
            self.out['B1'][(n_, 'MARKET', P)] = (row[2], row[5], row[4], row[6], row[3])
        v, cov = B2.market_rows(P, [(c, res2[c]) for c in sorted(res2)])
        self.out['B2'][('S03', 'MARKET', P)] = (v[2], v[5], v[4], v[6], v[3])
        self.out['B2'][('S03.coverage', 'MARKET', P)] = (cov[2], cov[5], cov[4], cov[6], cov[3])
        for x in [x for x in self.s12 if x <= P - 120 * MIN_US]:
            del self.s12[x]
        self.last_P = P; self.job = None
        return True

    def _coin(self, c, P, D, th, res1, res2):
        B1, B2, B3 = self.P1, self.P2, self.P3
        T = self._tape(c, P)
        t1 = self._mk(B1.Tape, 'B1', c, T, th, D)
        v = t1.vals(P, only=[s for s in B1.COIN_S if s != 'S09'])
        res1[c] = v
        o = self.out['B1']
        for sid, r in v.items():
            row = B1.coin_row(c, P, sid, r); o[(sid, c, P)] = (row[2], row[5], row[4], row[6], row[3])
        for k in range(11, -1, -1):
            Ps = P - k * 5 * US
            r = t1.vals(Ps, only=['S09'])['S09']; row = B1.coin_row(c, Ps, 'S09', r)
            o[('S09', c, Ps)] = (row[2], row[5], row[4], row[6], row[3])
        t2 = self._mk(B2.Tape, 'B2', c, T, th, D)
        r2 = t2.ev(P); res2[c] = r2
        for sid in ('S01', 'S02'):
            row = B2.coin_row(c, P, r2); self.out['B2'][(sid, c, P)] = (row[2], row[5], row[4], row[6], row[3])
        t3 = self._mk(B3.Tape, 'B3', c, T, th, D)
        for s_ in B3.SET:
            b = B3.blank(s_); row = B3.coin_row(c, P, t3.ev(P, b))
            self.out['B3'][(s_['setting'], c, P)] = (row[2], row[5], row[4], row[6], row[3])
        self._trim_coin(self.coins[c], P)

    def _trim_coin(self, k, P):
        lo_day = day0(P) - DAY_US
        if True:
            k.merge(); A = k.A; n = len(A['t'])
            keep = (A['t'] > P - KEEP_US) | (np.arange(n) >= n - KEEP_ROWS)
            keep &= A['t'] >= lo_day
            if not keep.all():
                k.A = {f: A[f][keep] for f, _ in FIELDS}
            lim = P - KEEP_US
            while k.ids:
                tid, t = next(iter(k.ids.items()))
                if t > lim:
                    break
                k.ids.popitem(last=False)

    # ---------------------------------------------------------------- output and restarts
    def rows(self, g):
        return self.out[g]

    def release_before(self, P):
        for g in self.out:
            for key in [x for x in self.out[g] if x[2] < P]:
                del self.out[g][key]

    def state(self):
        return dict(version='flow_v1', start=self.start, last_P=self.last_P, counts=dict(self.counts), recv_max=self.recv_max,
                    coins={c: dict(A={f: v.copy() for f, v in k.A.items()}, pend=[list(r) for r in k.pend], ids=list(k.ids.items()), seq=k.seq) for c, k in self.coins.items()},
                    s12=dict(self.s12), out={g: dict(o) for g, o in self.out.items()})

    def load(self, st):
        if st.get('version') != 'flow_v1':
            raise ValueError('flow state %r: flow_v1 only' % (st.get('version'),))
        self.start, self.last_P, self.counts = st['start'], st['last_P'], dict(st['counts'])
        self.counts.setdefault('refed', 0); self.recv_max = self.horizon = int(st.get('recv_max', -1))
        self.coins = {}
        for c, x in st['coins'].items():
            k = Coin(); k.A = {f: np.array(v) for f, v in x['A'].items()}; k.pend = [list(r) for r in x['pend']]; k.ids = collections.OrderedDict(x['ids']); k.seq = x['seq']; self.coins[c] = k
        self.s12 = dict(st['s12']); self.out = {g: dict(o) for g, o in st['out'].items()}; self.fresh = {}; self.job = None
