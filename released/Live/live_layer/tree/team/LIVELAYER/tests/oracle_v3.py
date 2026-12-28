"""TEST2 oracle_v3 (22 Oct 2026) = oracle_v2 7cfc6d7f + LAB1 RULING 13:46:26Z (the roster) + LAB1 MUST 13:08:07Z (a live start is whole),
for L-T18 and L-T19 (LAB1 yes 14:08:49Z). Identical to oracle_v2 when cfg names no a1_roster and no live flag.
  ROSTER: cfg a1_roster = a folder of ROSTER_<monday of D>.csv (coin column; '#' lines skipped), as the A1 producer reads it (prod_A1_v3
  roster()). A coin outside roster(D) gets PRICE and C0 as before, but NO A1 value and NO A01/A02 step; rule 16 (market silence) looks
  only at the liquidations of roster(D)'s coins. No file for D: no coin gets A1, rule 16 off. No a1_roster: the roster is the coins.
  LIVE: cfg live = True refuses to start (RuntimeError, every gap named) unless C0 is on (cfg c22), A01 on, A02 runs exactly the two
  settings (tag AND G, D, Q), and SCOUT's two files and c22's four files are the pinned ones (LANDING_A01_A02_V1, MANIFEST_c22_7e2a11d3).
  New mutants: roster_ignored (every coin gets A1 and counts for rule 16), require_ignored (a live start never refuses).
oracle_v2 text: TEST2 oracle_v2 (22 Oct 2026) = oracle_v1 with the producers' rules (LAB1 rulings 12:25:02Z Q1 and 12:27:37Z): PRICE by bins_3s_v2
(c835e40a, imported by sha); A1 by the A1 producer's card rules as prod_A1_v3 98349a4f codes them (a row counts in step k when its
EXCHANGE time is in (t_k - 5 s, t_k] AND it was received by t_k; Decimal(price) x Decimal(amount) summed, rounded once half up; EMPTY
(NaN, TRADES_HOLE) when no trade of the coin stamped in [t_k - 60 s, t_k] was received by t_k; 0 when seen with none; rule 16 market
silence over 960 s marks the value stale; THIN_FEED and NO_FILE are not modelled: ORACLE CHOICE, planted cases never hit them);
A01/A02 sums by SCOUT's own sums60 / f15 (imported by sha). test_oracle_v2 proves it equal to the producers on planted rows.
oracle_v1 text: TEST2 oracle_v1 (22 Oct 2026): ARCH_LIVE_LAYER_V3 716edd7fed95a3b3 and the cards (C0 77a1bcd5, A01 cc22a745, A02 5ac4318a) read as
code, in the interface of livelayer_iface_v1. NOT THE PRODUCT and never a source of values: it exists so every L-T test can prove itself
(its control PASSES on the oracle, its planted mutants FAIL) before LIVE4's engine exists. When the engine lands, the same tests run on it.
Where the document leaves a choice the oracle names it ORACLE CHOICE (the real tests read the producer's rule instead):
  - an A1 step k (as_of t_k = 5 s x k) sums liquidation USD (p x q) with RECEIVE time in [t_k - 5 s, t_k); a PRICE bin j (te = 3 s x j)
    holds trades with EXCHANGE time in [te - 3 s, te): close = the last trade by (t_ex, id), tl = its time, n = the count.
  - a STALE input step is not clean for the alarms (no fire on it; A02's quiet run restarts), V3 s2 'a stale input never fires'.
C0 = c22's driver._sweep re-stepped as a stream (sweep every 3.2 s on the grid t0 + k x 3.2 from the UTC midnight at or before start,
a coin fed when a new close arrived and 20 s passed; the trigger itself is c22's T.make(VARIANT, ALARM), imported by sha).
A01 = the card with G1..G5 (equal to SCOUT's a01_onset_v2.find on the same arrays: test_oracle_v1.py). A02 = the card with G6, G7, both
settings on one state (equal to a02_climax_v3.find_episode)."""
import collections, hashlib, heapq, json, math, os, pickle, sys, time
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import expect_v1 as X
SCOUT = os.environ.get('LIVELAYER_SCOUT_ALARMS', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/RESEARCH/tools/alarms')
for _f, _p in (('a01_onset_v2.py', 'ffe90db285aa85c5'), ('a02_climax_v3.py', 'ded5b36195f4b1b5')):
    if X.sha16(os.path.join(SCOUT, _f)) != _p:
        raise SystemExit('REFUSED: %s is not %s' % (_f, _p))
sys.path.insert(0, SCOUT)
import a01_onset_v2 as SA01, a02_climax_v3 as SA02
PX = X.px3s()
SILENCE_US = 960 * 1_000_000; SEEN_US = 60 * 1_000_000

US = 1_000_000; A1_US = 5 * US; BIN_US = 3 * US; DAY_US = 86_400 * US; SWEEP_S = 3.2
CARD = {'C0': '77a1bcd5c4ef398e', 'A01': 'cc22a745e126fbc6', 'A02': '5ac4318af95d7805'}
W = 12; LOOK = 4320; COVER = 0.9; FLOOR = 20000.0; Q = 99.9; REFR = 180; CAP = 720
A02_SETTINGS = (('card_G3_Q15', 3.0, 0.10, 15), ('main_G2_Q30', 2.0, 0.10, 30))
PIN_SCOUT = {'a01_onset_v2.py': 'ffe90db285aa85c5', 'a02_climax_v3.py': 'ded5b36195f4b1b5'}                 # LANDING_A01_A02_V1
PIN_C22 = {'trigger.py': '015b4bcb178ee1e7', 'driver.py': 'd87a75ea3e44da3f', 'signed.py': '085c5e9aeca32cff',
           '__init__.py': 'fc5b31a674327585'}                                                          # MANIFEST_c22_7e2a11d33f0ed7f4
LIVE_SET = {'C0': ['ALARM'], 'A01': ['card'], 'A02': ['card_G3_Q15', 'main_G2_Q30']}                  # V3 s2 L2, L3


def monday(d0_us):
    import datetime
    d = datetime.datetime.fromtimestamp(d0_us // US, datetime.timezone.utc).date()
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def require_live(cfg):
    """the gaps of a live start: [] when C0, A01 and both A02 settings are on and every pinned file is the pinned one"""
    gaps = []
    c22 = cfg.get('c22')
    if not c22:
        gaps.append('C0 off (no c22)')
    else:
        bad = [n for n, p in sorted(PIN_C22.items()) if not os.path.isfile(os.path.join(c22, 'cusum', n)) or X.sha16(os.path.join(c22, 'cusum', n)) != p]
        if bad:
            gaps.append('c22 pins wrong: %s' % ','.join(bad))
    sc = cfg.get('scout_alarms') or SCOUT
    bad = [n for n, p in sorted(PIN_SCOUT.items()) if not os.path.isfile(os.path.join(sc, n)) or X.sha16(os.path.join(sc, n)) != p]
    if bad:
        gaps.append('SCOUT pins wrong: %s' % ','.join(bad))
    a02 = sorted(tuple(s) for s in (cfg.get('a02') or A02_SETTINGS))
    if a02 != sorted(tuple(s) for s in A02_SETTINGS):
        gaps.append('A02 settings %s, the live set is %s' % (a02, sorted(A02_SETTINGS)))
    return gaps


KEEP_BINS = 200          # closed buckets kept for LATE corrections (bounded: 10 min of PRICE, 16 min of A1)


class Alarms:
    """A01 + A02 as one module (V3 s2), streaming one 5 s step at a time for one coin."""

    def __init__(self, a02=A02_SETTINGS, mutant=None, n_start=0):
        self.a02 = [(tag, g, d, int(round(qs / 5))) for tag, g, d, qs in a02]; self.mutant = mutant
        self.n = n_start; self.last_fire = None; self.metrics = []
        self.x = {1: collections.deque(maxlen=W), -1: collections.deque(maxlen=W)}
        self.ring = {1: np.full(LOOK, np.nan), -1: np.full(LOOK, np.nan)}; self.pos = 0
        self.prevS = {1: np.nan, -1: np.nan}; self.prevbar = {1: None, -1: None}
        self.ep = {1: None, -1: None}

    def _bar(self, side):
        if self.n < LOOK:
            return None
        v = self.ring[side][np.isfinite(self.ring[side])]
        if len(v) < COVER * LOOK:
            return None
        return max(float(np.percentile(v, Q)), FLOOR)

    def step(self, k, x_long, x_short, stale_long=False, stale_short=False):
        """-> [(alarm, setting, forced, k, onset_k, S_or_peak, bar_or_kP)] fired at k"""
        out = []; cand = []; S = {}
        for side, xv, st in ((1, x_long, stale_long), (-1, x_short, stale_short)):
            clean = (xv is not None) and math.isfinite(xv) and (not st or self.mutant == 'fire_on_stale')
            if self.mutant == 'zero_history' and not clean and not st:
                xv, clean = 0.0, True
            self.x[side].append(float(xv) if clean else np.nan)
            xs = self.x[side]
            if len(xs) == W:
                a = np.array(xs, float); Sk = float(SA01.sums60(a, np.isfinite(a))[-1])      # SCOUT's own window sum (bits)
            else:
                Sk = np.nan
            if self.mutant == 'sum_drift' and math.isfinite(Sk):
                Sk = Sk * (1 + 1e-12)
            S[side] = Sk
            b = self._bar(side)
            pb, pS = self.prevbar[side], self.prevS[side]
            prev_above = pb is not None and math.isfinite(pS) and pS > pb
            if b is not None and math.isfinite(Sk) and Sk > b and not prev_above:
                cand.append((side, Sk, b))
            self.prevS[side], self.prevbar[side] = Sk, b
            self.metrics.append((k, side, Sk, b))
        if self.mutant == 'ring_unbounded':
            self.__dict__.setdefault('grow', []).append(S[1])                   # a ring that keeps every sum: grows with the run
        for side in (1, -1):
            self.ring[side][self.pos] = S[side]
        self.pos = (self.pos + 1) % LOOK; self.n += 1
        fired = {}
        for side, Sk, b in sorted(cand, key=lambda c: -c[0]):                 # G3: LONGS first
            if self.last_fire is None or k - self.last_fire > REFR:             # G2: more than 180 steps
                out.append(('A01', 'card', side, k, k, Sk, b)); self.last_fire = k; fired[side] = True
        for side in (1, -1):                                                    # A02 on A01's episodes
            xs = list(self.x[side])[-3:]
            if len(xs) == 3:
                a = np.array(xs, float); f15 = float(SA02.f15(a, np.isfinite(a))[-1])        # SCOUT's own 15 s sum
            else:
                f15 = np.nan
            f60 = S[side]; e = self.ep[side]
            if fired.get(side):                                                  # G7: the next onset ends the old episode
                e = dict(k0=k, start=f60, peak=-1.0, kP=-1, maxf60=-np.inf, run={t: 0 for t, _, _, _ in self.a02},
                         done={t: False for t, _, _, _ in self.a02})
                if not (math.isfinite(f60) and f60 > 0):
                    e = None
                self.ep[side] = e
            elif e is not None and k >= e['k0'] + CAP:
                e = self.ep[side] = None
            if e is None:
                continue
            if math.isfinite(f60):
                e['maxf60'] = max(e['maxf60'], f60)
            if math.isfinite(f15) and f15 >= e['peak']:
                e['peak'], e['kP'] = f15, k
                for t in e['run']:
                    e['run'][t] = 0
                continue
            for tag, g, d, q in self.a02:
                if e['kP'] >= 0 and math.isfinite(f15) and f15 <= d * e['peak']:
                    e['run'][tag] += 1
                else:
                    e['run'][tag] = 0
                done = any(e['done'].values()) if self.mutant == 'a02_shared_fired' else e['done'][tag]
                if not done and e['run'][tag] >= q and e['maxf60'] >= g * e['start']:
                    e['done'][tag] = True
                    tg = tag
                    if self.mutant == 'a02_tag_swap':
                        tg = [t for t, _, _, _ in self.a02 if t != tag][0]
                    out.append(('A02', tg, side, k, e['k0'], e['peak'], e['kP']))
        if self.mutant == 'refr_reset_midnight' and (k * A1_US) % DAY_US == 0:
            self.last_fire = None
        return out


class C0Stream:
    """c22's driver._sweep (exact_k) as a stream for one coin: the same trigger object fed at the same sweep times."""

    def __init__(self, T, variant, st, t0_s, mutant=None):
        self.T = T; self.tr = T.make(variant, st); self.c = st['cadence_s']; self.t0 = t0_s
        self.k = 0; self.lastfed = -1e18; self.q = collections.deque(); self.px = None
        self.mutant = mutant; self.variant = variant; self.st = st; self.last_add = None

    def add(self, t_s, px):
        if self.mutant == 'c0_reset_on_gap' and self.last_add is not None and t_s - self.last_add > 30:
            self.tr = self.T.make(self.variant, self.st)
        self.last_add = t_s
        self.q.append((t_s, px))

    def sweep_until(self, t_end_s, inclusive):
        """run sweeps t = t0 + k x 3.2 with t < t_end (or <= when inclusive) -> [(t, side, mode, S)]"""
        out = []
        while True:
            t = self.t0 + self.k * SWEEP_S
            if t > t_end_s or (t == t_end_s and not inclusive):
                break
            new = False
            while self.q and self.q[0][0] <= t:
                self.px = self.q.popleft()[1]; new = True
            if new and t - self.lastfed >= self.c:
                self.lastfed = t
                for side, mode, S in self.T.as_list(self.tr.update(t, self.px), self.tr):
                    out.append((t, side, mode, S))
            self.k += 1
        return out


class Engine:
    def __init__(self, cfg, mutant=None):
        self.cfg = dict(cfg); self.mutant = mutant
        if cfg.get('live') and mutant != 'require_ignored':
            gaps = require_live(cfg)
            if gaps:
                raise RuntimeError('REFUSED live start: ' + '; '.join(gaps))
        self.roster_dir = cfg.get('a1_roster'); self._ro = {}; self.mlast_c = {}
        self.coins = list(cfg['coins']); self.w = dict(cfg.get('w_us', {'trade': 250_000, 'liq': 250_000}))
        if mutant == 'no_wait':
            self.w = {'trade': 0, 'liq': 0}
        self.start = int(cfg['start_us']); self.clock = cfg.get('clock', 'replay'); self.now = self.start
        self.wm = {'trade': self.start, 'liq': self.start}
        self.bins = {c: {} for c in self.coins}; self.steps = {c: {} for c in self.coins}
        self.next_j = self.start // BIN_US + 1; self.next_k = self.start // A1_US + 1
        self.asused = {}; self.order = collections.deque()
        self._values = []; self._fires = []; self._late = []; self.silent_until = None
        self.alarms = {c: Alarms(cfg.get('a02', A02_SETTINGS), mutant) for c in self.coins}
        self.c0 = None
        c22 = cfg.get('c22')
        if c22:
            if c22 not in sys.path:
                sys.path.insert(0, c22)
            from cusum import trigger as T, signed as SG
            mid = (self.start // DAY_US) * DAY_US / US
            t0 = self.start / US if mutant == 'c0_grid_start' else mid
            self.c0 = {c: C0Stream(T, SG.VARIANT, dict(SG.ALARM), t0, mutant) for c in self.coins}
            self._c0args = (T, SG.VARIANT, dict(SG.ALARM), t0)
        self.c0_mode = cfg.get('c0_mode', 'tl'); self.c0_done_s = None; self.retained = []
        self.seen = {c: collections.deque() for c in self.coins}                  # (t_ex, t_recv) of the coin's trades, last minutes
        self.mheap = []; self.mlast = None                                         # rule 16: (mark = max(t, arr), t) of every liq row

    # ---- input
    def feed(self, stream, rows, watermark_us):
        for r in rows:
            if self.mutant == 'keep_all_rows':
                self.retained.append(dict(r))
            if stream == 'trade':
                self.seen[r['coin']].append((r['t_ex_us'], r['t_recv_us']))
                key = r['t_ex_us']; j = key // BIN_US + 1                       # te = the first multiple of 3 s after key
                if self.mutant == 'lookahead_price':
                    j = (key - US) // BIN_US + 1                                 # a trade 1 s into the next bin counts in this one
                b = self.bins[r['coin']]
                if j < self.next_j:
                    if j > self.next_j - KEEP_BINS:
                        b.setdefault(j, []).append(r); self._correct('PRICE', r['coin'], j)
                    else:
                        self._late.append(dict(code='PRICE', coin=r['coin'], k=j, v=None, known_at_us=self.now, dropped=True))
                    continue
                b.setdefault(j, []).append(r)
            else:
                heapq.heappush(self.mheap, (max(r['t_ex_us'], r['t_recv_us']), r['t_ex_us'], r['coin']))
                key = r['t_vis_us'] if self.mutant == 'bin_by_arrival' else r['t_ex_us']
                k = (key + A1_US - 1) // A1_US                                # EXCHANGE time in (t_k - 5 s, t_k]
                if self.mutant == 'lookahead_a1':
                    k = (key - US + A1_US - 1) // A1_US                       # a row 1 s into the next step counts in this one
                elif r['t_recv_us'] > k * A1_US and self.mutant != 'bin_by_arrival':
                    continue                                                  # received after t_k: lost to every window (rule 1)
                s = self.steps[r['coin']]
                if k < self.next_k:
                    if k > self.next_k - KEEP_BINS:
                        s.setdefault(k, []).append(r); self._correct('A1', r['coin'], k)
                    else:
                        self._late.append(dict(code='A1', coin=r['coin'], k=k, v=None, known_at_us=self.now, dropped=True))
                    continue
                s.setdefault(k, []).append(r)
        self.wm[stream] = max(self.wm[stream], int(watermark_us))

    # ---- values
    @staticmethod
    def price_of(rows):
        """bins_3s_v2 (the build's own rule, by sha) on one bin's trades in (t_ex, id) order -> (tl_us, px, n)"""
        if not rows:
            return (None, None, 0)
        rr = sorted(rows, key=lambda r: (r['t_ex_us'], r['id']))
        te, tl, px, n, *_ = PX.bins_3s_v2([(r['t_ex_us'] // 1000, r['px'], r['qty'], r['buyer_maker']) for r in rr])[-1]
        return (tl * 1000, px, n)

    @staticmethod
    def half_up(x):
        return int(x.quantize(Decimal(1), rounding=ROUND_HALF_UP))

    def a1_of(self, coin, k, rows):
        """(s01, s02, reason, vstale) of step k as known now: the rows' exact dollars summed, rounded once half up; EMPTY when not seen"""
        e = k * A1_US
        alive = any(e - SEEN_US <= t <= e and a <= e for t, a in self.seen[coin])
        if not alive:
            return float('nan'), float('nan'), 'TRADES_HOLE', True
        d = lambda r: Decimal(r['p_s']) * Decimal(r['q_s'])
        s01 = float(self.half_up(sum((d(r) for r in rows if r['side'] == 'SELL'), Decimal(0))))
        s02 = float(self.half_up(sum((d(r) for r in rows if r['side'] == 'BUY'), Decimal(0))))
        return s01, s02, None, self.silent_at(e)

    def silent_at(self, e):
        while self.mheap and self.mheap[0][0] <= e:
            _, t, c = heapq.heappop(self.mheap); self.mlast_c[c] = max(self.mlast_c.get(c, t), t)
        ro = self.roster((e // DAY_US) * DAY_US)
        if ro is None:
            return False                                                             # no roster file for D: rule 16 off
        v = [self.mlast_c[c] for c in ro if c in self.mlast_c]
        return not v or e - max(v) > SILENCE_US                                      # rule 16 over roster(D)'s coins only

    def roster(self, d0):
        """roster(D): the A1 producer's ROSTER_<monday>.csv coins; no a1_roster: the engine's coins; no file: None"""
        if self.roster_dir is None or self.mutant == 'roster_ignored':
            return frozenset(self.coins)
        if d0 not in self._ro:
            p = os.path.join(self.roster_dir, 'ROSTER_%s.csv' % monday(d0))
            if not os.path.exists(p):
                self._ro[d0] = None
            else:
                import csv
                self._ro[d0] = frozenset(r['coin'] for r in csv.DictReader(l for l in open(p) if not l.startswith('#')))
        return self._ro[d0]

    def _known(self, t0_wall):
        if self.clock == 'wall' or self.mutant == 'wallclock_known_at':
            return self.now + int((time.perf_counter() - t0_wall) * US) + (int(time.time() * US) % 7 if self.mutant == 'wallclock_known_at' else 0)
        return self.now

    def _emit_value(self, code, coin, k, v, as_of, stale, t0w, reason=None, vstale=False):
        row = dict(code=code, coin=coin, k=k, as_of_us=as_of, v=v, known_at_us=self._known(t0w), stale=bool(stale), reason=reason,
                   vstale=bool(vstale))
        if self.silent_until is None or as_of > self.silent_until:
            self._values.append(row)
        self.asused[(code, coin, k)] = v; self.order.append((code, coin, k))
        while len(self.order) > KEEP_BINS * len(self.coins) * 3:
            self.asused.pop(self.order.popleft(), None)

    def _correct(self, kind, coin, k):
        if kind == 'PRICE':
            v = self.price_of(self.bins[coin][k]); key = ('PRICE', coin, k)
            if self.mutant == 'overwrite_late':
                for row in self._values:
                    if row['code'] == 'PRICE' and row['coin'] == coin and row['k'] == k:
                        row['v'] = v
                return
            if self.asused.get(key) != v:
                self._late.append(dict(code='PRICE', coin=coin, k=k, v=v, known_at_us=self.now))
        else:
            ro = self.roster(((k * A1_US) // DAY_US) * DAY_US)
            if ro is None or coin not in ro:
                return                                                               # outside roster(D): no A1, no LATE A1 row
            s01, s02, _, _ = self.a1_of(coin, k, self.steps[coin][k])
            for code, v in (('A1.S01', s01), ('A1.S02', s02)):
                if self.mutant == 'overwrite_late':
                    for row in self._values:
                        if row['code'] == code and row['coin'] == coin and row['k'] == k:
                            row['v'] = v
                    continue
                u = self.asused.get((code, coin, k))
                if not (u == v or (u != u and v != v)):
                    self._late.append(dict(code=code, coin=coin, k=k, v=v, known_at_us=self.now))

    def advance(self, now_us):
        self.now = max(self.now, int(now_us)); t0w = time.perf_counter()
        wt = self.w['trade']; wl = self.w['liq']
        while self.next_j * BIN_US + wt <= self.now:
            j = self.next_j; te = j * BIN_US; stale = self.wm['trade'] < te
            if self.mutant == 'block_on_stale' and self.wm['liq'] < te:
                break
            for c in self.coins:
                b = self.bins[c]; v = self.price_of(b.get(j, []))
                self._emit_value('PRICE', c, j, v, te, stale, t0w)
                if self.c0 is not None and v[2] > 0:
                    t_known = v[0] / US if self.c0_mode == 'tl' else (te + wt) / US
                    if not (self.mutant == 'c0_drop_late' and stale):
                        self.c0[c].add(t_known, v[1])
                for old in [x for x in b if x <= j - KEEP_BINS]:
                    if self.mutant != 'keep_all_rows':
                        del b[old]
            self.next_j += 1
            if self.mutant == 'slow':
                time.sleep(1.05)                                                  # a bin that takes longer than the 1 s target
        if self.c0 is not None:
            if self.c0_mode == 'tl':
                t_end = (self.next_j - 1) * BIN_US / US; inc = False             # every close with tl < the last computed te is known
            else:
                t_end = self.now / US; inc = True
            for c in self.coins:
                for t, side, mode, S in self.c0[c].sweep_until(t_end, inc):
                    as_of = int(round(t * US))
                    if self.silent_until is not None and as_of <= self.silent_until:
                        continue
                    self._fires.append(dict(alarm='C0', card=CARD['C0'], setting='ALARM', coin=c, side=1 if side == 'LONG' else -1,
                                            as_of_us=as_of, t=t, S=S, mode=mode, warm_up=int(t < self.start / US + 7200),
                                            compute_us=self._known(t0w), write_us=self._known(t0w)))
        while self.next_k * A1_US + wl <= self.now:
            k = self.next_k; tk = k * A1_US; stale = self.wm['liq'] < tk; ro = self.roster((tk // DAY_US) * DAY_US)
            for c in self.coins:
                s = self.steps[c]
                if ro is None or c not in ro:                                        # outside roster(D): no A1, no A01/A02 step
                    sq = self.seen[c]
                    while sq and sq[0][0] < tk - 3 * SEEN_US:
                        sq.popleft()
                    for old in [x for x in s if x <= k]:
                        del s[old]
                    continue
                rows = s.get(k, []); s01, s02, why, vst = self.a1_of(c, k, rows)
                if self.mutant == 'value_ulp' and s01 > 0:
                    s01 = float(np.nextafter(s01, np.inf))
                self._emit_value('A1.S01', c, k, s01, tk, stale, t0w, why, vst); self._emit_value('A1.S02', c, k, s02, tk, stale, t0w, why, vst)
                sq = self.seen[c]
                while sq and sq[0][0] < tk - 3 * SEEN_US:
                    sq.popleft()
                for a, tag, forced, kk, k0, x1, x2 in self.alarms[c].step(k, s01, s02, stale, stale):
                    if self.silent_until is not None and tk <= self.silent_until:
                        continue
                    t_in = max([r['t_ex_us'] for r in rows] or [tk])
                    self._fires.append(dict(alarm=a, card=CARD[a], setting=tag, coin=c, side=-1 if forced == 1 else 1, forced=forced,
                                            as_of_us=tk, k=kk, onset_k=k0, x1=x1, x2=x2, t_ex_input_us=t_in, input_complete_us=tk + wl,
                                            compute_us=self._known(t0w), write_us=self._known(t0w), n_rows=len(rows), stale=stale))
                for old in [x for x in s if x <= k - KEEP_BINS]:
                    if self.mutant != 'keep_all_rows':
                        del s[old]
            self.next_k += 1

    # ---- outputs
    def values(self):
        return list(self._values)

    def fires(self):
        return sorted(self._fires, key=lambda f: (f['as_of_us'], f['coin'], f['alarm'], f['setting']))

    def late(self):
        return list(self._late)

    def metrics(self):
        """V3 s2 METRICS: A01's 60 s sum and its 6 h p99.9 line per coin, side and step"""
        out = []
        for c, a in self.alarms.items():
            for k, side, Sk, b in a.metrics:
                if self.silent_until is None or k * A1_US > self.silent_until:
                    out.append(dict(code='A01.S', coin=c, k=k, side=side, v=Sk)); out.append(dict(code='A01.bar', coin=c, k=k, side=side, v=b))
        return out

    def add_coin(self, coin, at_us):
        """a coin joins the roster mid-day: its A01 history before at_us is NOT VALID (ABSENT), as the build's arrays from D-1 00:00"""
        self.coins.append(coin); self.bins[coin] = {}; self.steps[coin] = {}; self.seen[coin] = collections.deque()
        n0 = 0 if self.mutant == 'fresh_ring_6h' else max(0, (at_us // A1_US + 1) - (self.start // A1_US + 1))
        self.alarms[coin] = Alarms(self.cfg.get('a02', A02_SETTINGS), self.mutant, n_start=n0)
        if self.mutant == 'zero_history':
            self.alarms[coin].ring[1][:] = 0.0; self.alarms[coin].ring[-1][:] = 0.0; self.alarms[coin].n = LOOK
        if self.c0 is not None:
            self.c0[coin] = C0Stream(*self._c0args, self.mutant)

    # ---- restart
    def checkpoint(self):
        st = {k: v for k, v in self.__dict__.items() if k not in ('_values', '_fires', '_late', 'c0', '_c0args')}
        st['c0_state'] = None if self.c0 is None else {c: (s.tr, s.k, s.lastfed, list(s.q), s.px) for c, s in self.c0.items()}
        if self.mutant == 'no_ring_restart':
            st['alarms'] = {c: Alarms(self.cfg.get('a02', A02_SETTINGS), n_start=self.alarms[c].n) for c in self.coins}
        return pickle.dumps(st)

    def restore(self, blob):
        st = pickle.loads(blob); c0s = st.pop('c0_state')
        self.__dict__.update(st)
        if c0s is not None and self.c0 is not None:
            for c, (tr, k, lf, q, px) in c0s.items():
                s = self.c0[c]; s.tr, s.k, s.lastfed, s.q, s.px = tr, k, lf, collections.deque(q), px

    def restart_from_record(self, record, now_us):
        """a NEW engine: start at D-1 00:00 of now (V3 s3.7, G4), the record's rows replayed, outputs up to now not emitted"""
        cfg = self.cfg; mutant = self.mutant
        c = dict(cfg); d = (now_us // DAY_US) * DAY_US - DAY_US
        c['start_us'] = max(d, int(cfg['start_us']))
        e = Engine(c, mutant=mutant); e.silent_until = now_us
        lo = now_us - (3600 * US if mutant == 'ring_1h' else 10 ** 18)
        for stream in ('trade', 'liq'):
            rows = [r for r in record if r['_stream'] == stream and r['_key'] >= max(lo, c['start_us'])]
            e.feed(stream, rows, now_us)
        e.advance(now_us)
        return e

    # ---- day end, sizes, blocks
    def seal(self, day, root):
        import datetime as dt
        lo = int(dt.datetime.strptime(day, '%Y%m%d').replace(tzinfo=dt.timezone.utc).timestamp()) * US; hi = lo + DAY_US
        parts = {'PRICE': [r for r in self._values if r['code'] == 'PRICE' and lo <= r['as_of_us'] < hi],
                 'A1': [r for r in self._values if r['code'].startswith('A1') and lo <= r['as_of_us'] < hi],
                 'ALARM_LIVE': [f for f in self.fires() if lo <= f['as_of_us'] < hi],
                 'LATE': [r for r in self._late if lo <= (r['k'] * (BIN_US if r['code'] == 'PRICE' else A1_US)) < hi]}
        out = {}
        for p, rows in parts.items():
            dd = os.path.join(root, 'day=%s' % day, p); os.makedirs(dd, exist_ok=True)
            b = ''.join(json.dumps(r, sort_keys=True, default=str) + '\n' for r in rows).encode()
            with open(os.path.join(dd, 'rows.jsonl'), 'wb') as f:
                f.write(b)
            out[p] = hashlib.sha256(b).hexdigest()[:16]
        return out

    def state_size(self):
        z = {'price_buckets_rows': sum(len(v) for b in self.bins.values() for v in b.values()),
             'a1_buckets_rows': sum(len(v) for s in self.steps.values() for v in s.values()),
             'a01_ring': sum(len(a.ring[1]) + len(a.ring[-1]) + len(a.__dict__.get('grow', [])) for a in self.alarms.values()),
             'a02_open_episodes': sum((a.ep[1] is not None) + (a.ep[-1] is not None) for a in self.alarms.values()),
             'asused_index': len(self.asused), 'c0_queue': 0 if self.c0 is None else sum(len(s.q) for s in self.c0.values()),
             'retained_rows': len(self.retained), 'seen_rows': sum(len(q) for q in self.seen.values()), 'market_heap': len(self.mheap)}
        return z

    def blocks(self):
        b = [dict(code='PRICE', step_s=3, kind='CLOCK', dtype='tl:<i8,px:<f8,n:<i4', inputs='trades S2', card=''),
             dict(code='A1.S01', step_s=5, kind='CLOCK', dtype='<f8', inputs='forceOrder S3', card=''),
             dict(code='A1.S02', step_s=5, kind='CLOCK', dtype='<f8', inputs='forceOrder S3', card=''),
             dict(code='C0', step_s=3.2, kind='ROWS', dtype='fire', inputs='PRICE', card=CARD['C0']),
             dict(code='A01', step_s=5, kind='ROWS', dtype='fire', inputs='A1.S01,A1.S02', card=CARD['A01']),
             dict(code='A02', step_s=5, kind='ROWS', dtype='fire', inputs='A1.S01,A1.S02,A01', card=CARD['A02'])]
        if self.mutant == 'catalog_drift':
            b[1]['step_s'] = 3
        return b
