"""livelayer_v1_alarms_v5 (LIVE4, 26 Nov 2026) = livelayer_v1_alarms_v4 2b612feffebed86c
with ONE addition: the A02N setting a02n_G1_Q30 (G 1.0, D 0.10, Q 30 s: card A02N_CARD_V2 = the research N0 of a02_redesign_fires_v5/v6), run by
the same SCOUT find_episode as the other two settings. A state written by v1-v4 (no a02n entry in an open episode) loads with a02n marked
fired for the episodes open at that moment (never watched from their onset: no fire there), run 0. Proof: tests/ll/test_a02n_v5.py and
LAB_DATA/ONE_PLACE/checks/live4_a02_replay_v0_1. v4 text follows.
BUILD2 livelayer_v1_alarms_v4 (22 Oct 2026) = v3 8626fda3 + LAB1 MUST 14:25:07Z (require compares the FULL settings and the card sha16s):
the three card files on disk must be the card sha16s every fire carries (team/RESEARCH/alarms, env LIVELAYER_CARDS), and the windows the
pinned code runs must be the cards' (A01: 12 rows, 4,320 sums, p99.9, floor 20,000, cover 0.9, refractory 180; A02: cap 720; C0: the
signed ALARM). v3 text: BUILD2 livelayer_v1_alarms_v3 (22 Oct 2026) = v2 8fcf532c + TEST2 14:20:54Z (L-T19): require compares each A02 setting's VALUES
(G, D, Q) and C0's setting with the cards, not only the tags: a changed Q under the same tag is refused. v2 text: BUILD2 livelayer_v1_alarms_v2 (22 Oct 2026) = v1 3afc6ea7 + LAB1 MUST 13:08:07Z: cfg['require'] names the alarms a LIVE run expects
(e.g. {'C0': ['ALARM'], 'A01': ['card'], 'A02': ['card_G3_Q15', 'main_G2_Q30']}); the module REFUSES to start (RuntimeError, named) when one
is off (C0 without cfg c22) or its settings differ; pins already refuse at import. v1 text follows.
BUILD2 livelayer_v1_alarms_v1 (22 Oct 2026): THE LIVE ALARMS of the live layer, on BUILD1's engine.
Spec: team/ARCH/ARCH_LIVE_LAYER_V3.md 716edd7fed95a3b3 s2 'THE ALARMS EXACTLY', s3.6 (fire rows), s3.7 (warm start), s5 (ties).
Cards: C0 77a1bcd5c4ef398e, A01 cc22a745e126fbc6, A02 5ac4318af95d7805. Plan: team/BUILDTEST/BUILD2/BUILD_PLAN_LIVE_ALARMS_V1.md.
Paper mode: nothing trades. No outcome is computed here, ever.

THE DEFINITIONS ARE IMPORTED, PINNED BY SHA16 AT IMPORT (another sha is refused):
  C0  = BED's frozen c22: cusum.trigger.make('V9', cusum.signed.ALARM), trigger.as_list (c22 7e2a11d3 MANIFEST pins below).
  A01 = SCOUT's a01_onset_v2 (ffe90db2): sums60, bar_at and find, called on the coin's ring window at every 5 s step.
  A02 = SCOUT's a02_climax_v3 (ded5b361): f15 and find_episode, called on the open episode's rows at every step, per setting.
This module only SCHEDULES those calls with what the engine knows at each step. The only rule code here is what crosses a window:
  - C0's sweep schedule = c22 driver._sweep (exact_k) re-stepped as a stream: sweeps t = t0 + k x 3.2 s, t0 = the UTC midnight at or
    before the start; at a sweep the coin's price is its last close with t_close <= t; it is fed only if a new close arrived since the
    last sweep AND t - last feed >= cadence (20 s). Test: stream = driver.run on planted closes (test_livelayer_v1_alarms_v1.py U1).
  - A01's fire chain across windows: a fire needs MORE than 180 steps since the coin's last fire, either side (G2), LONGS first (G3,
    already inside find for one step), the chain from the engine's start (G4: D-1 00:00). Test: stream = A01.find on the full arrays.
STALE (V3 s2, s3.5; LAB1 RULING 12:27:37Z): a stale A1 step is NOT CLEAN (its x is absent: no S, no f15, so no fire and A02's quiet
run restarts). A stale PRICE bin is NEVER fed to C0: C0 acts as if no new close arrived (its own rule feeds only on a new close), the
skip is counted in METRICS (C0.skipped_stale), and a LATE correction never feeds C0 back. So no fire and no state comes from a stale input.
Times: integer microseconds since the epoch (UTC). A1 step k: as_of t_k = k x 5 s. PRICE bin j: te = j x 3 s."""
import bisect, collections, hashlib, importlib.util, math, os, sys
import numpy as np

US = 1_000_000; A1_US = 5 * US; BIN_US = 3 * US; DAY_US = 86_400 * US; SWEEP_S = 3.2; WARM_FLAG_S = 7200.0
CARD = {'C0': '77a1bcd5c4ef398e', 'A01': 'cc22a745e126fbc6', 'A02': '5ac4318af95d7805'}
A02_SETTINGS = (('card_G3_Q15', 3.0, 0.10, 15), ('main_G2_Q30', 2.0, 0.10, 30), ('a02n_G1_Q30', 1.0, 0.10, 30))   # v5: + A02N   # V3 s2 L3: the card's since 20 Oct; the studied
PIN_SCOUT = {'a01_onset_v2.py': 'ffe90db285aa85c5', 'a02_climax_v3.py': 'ded5b36195f4b1b5'}   # LANDING_A01_A02_V1
PIN_C22 = {'trigger.py': '015b4bcb178ee1e7', 'driver.py': 'd87a75ea3e44da3f', 'signed.py': '085c5e9aeca32cff',
           '__init__.py': 'fc5b31a674327585'}                                                # MANIFEST_c22_7e2a11d33f0ed7f4
from ll_l1_paths import ALARMS_TEAM as R
SCOUT_DIR = os.environ.get('LIVELAYER_SCOUT_ALARMS', R + '/RESEARCH/tools/alarms')
C22_DIR = os.environ.get('LIVELAYER_C22', R + '/BED/scripts/cusum/frozen_c22_7e2a11d33f0ed7f4')
VERSION = 'livelayer_v1_alarms_v5'
STATE_OK = ('livelayer_v1_alarms_v1', 'livelayer_v1_alarms_v2', 'livelayer_v1_alarms_v3', 'livelayer_v1_alarms_v4', 'livelayer_v1_alarms_v5')
CARDS_DIR = os.environ.get('LIVELAYER_CARDS', R + '/RESEARCH/alarms')
CARD_FILES = {'C0': 'C0_CUSUM_ALARM_CARD_V1.md', 'A01': 'A01_FORCED_ONSET_CARD_V1.md', 'A02': 'A02_FORCED_CLIMAX_CARD_V1.md'}
CARD_WINDOWS = {'A01': {'W': 12, 'LOOK': 4320, 'Q': 99.9, 'FLOOR': 20000.0, 'COVER': 0.9, 'REFR': 180}, 'A02': {'CAP': 720}}   # the cards s2-3, s7 G2   # the same state layout
LIVE_SET = {'C0': ['ALARM'], 'A01': ['card'], 'A02': ['card_G3_Q15', 'main_G2_Q30', 'a02n_G1_Q30']}   # V3 s2 L2, L3
MODE_CODE = {'CHANGE': 0, 'VOLATILITY': 1, 'ONSET': 2, 'CLIMAX': 3}      # the fire's mode as a number for the seal (C0: card s2 label)
FIRE_FIELDS = (('side', '+1 up, -1 down (the price push)'), ('forced', '+1 longs forced, -1 shorts forced, 0 C0'), ('k', '5 s step'),
               ('t_ex_input_us', 'us'), ('input_complete_us', 'us'), ('compute_us', 'us'), ('write_us', 'us'), ('n_rows', 'rows'),
               ('onset_k', '5 s step'), ('episode_id', 'id'), ('S', 'USD (A01 S, A02 peak15) or log move (C0)'),
               ('bar_or_kP', 'USD (A01 bar) or 5 s step (A02 peak step)'), ('mode_code', '0 CHANGE 1 VOLATILITY 2 ONSET 3 CLIMAX'),
               ('warm_up', '1 = in the first 2 h of a C0 span'))
METRIC_CODES = (('C0', 'coin per fed sweep', 'swings', 'C0 S_up at the feed; the row also holds sigma, S_dn, R_up, R_dn, feeds, warm'),
                ('C0.skipped_stale', 'coin per bin', 'count', 'a stale PRICE bin not fed to C0 (LAB1 12:27:37Z)'),
                ('A01.S', 'coin side step', 'USD', 'f60: the 60 s forced sum (SCOUT sums60)'),
                ('A01.bar', 'coin side step', 'USD', 'the 6 h p99.9 line, floor 20,000; None without cover (SCOUT bar_at)'),
                ('A01.cover', 'coin side step', 'share', 'valid share of the previous 4,320 sums'),
                ('A01.refr_left', 'coin step', 'steps', 'refractory steps left (both sides)'),
                ('A02.f15', 'coin side step, open episode', 'USD', 'the 15 s forced sum (SCOUT f15)'),
                ('A02.peak15', 'coin side step, open episode', 'USD', 'the episode largest f15 so far'),
                ('A02.grown', 'coin side step setting', 'flag', 'largest f60 >= G x f60 at the onset'),
                ('A02.quiet', 'coin side step setting', 'steps', 'the quiet run so far'),
                ('A02.disagree', 'coin side step setting', 'count', 'tracker vs find_episode differ: must stay 0'),
                ('STATE.size', 'coin per minute', 'entries', 'entries held for the coin (rings, episode rows, C0 queue)'))


def sha16(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def _pinned(folder, pins):
    bad = {n: sha16(os.path.join(folder, n)) for n in pins if sha16(os.path.join(folder, n)) != pins[n]}
    if bad:
        raise ImportError('%s: not the pinned files %s' % (folder, bad))


def load_scout(folder=None):
    """SCOUT's A01 and A02 modules by path, refused unless both sha16s = LANDING_A01_A02_V1"""
    folder = folder or SCOUT_DIR
    _pinned(folder, PIN_SCOUT)
    if folder not in sys.path:
        sys.path.insert(0, folder)                       # a02_climax_v3 imports a01_onset_v2 by name: the same pinned file
    import a01_onset_v2 as A01, a02_climax_v3 as A02
    for m, n in ((A01, 'a01_onset_v2.py'), (A02, 'a02_climax_v3.py')):
        if os.path.realpath(m.__file__) != os.path.realpath(os.path.join(folder, n)):
            raise ImportError('%s imported from %s, not %s' % (n, m.__file__, folder))
    return A01, A02


def load_c22(root=None):
    """c22's trigger and signed setting, refused unless the 4 files = MANIFEST_c22"""
    root = root or C22_DIR
    _pinned(os.path.join(root, 'cusum'), PIN_C22)
    if root not in sys.path:
        sys.path.insert(0, root)
    from cusum import trigger as T, signed as SG
    if os.path.realpath(os.path.dirname(T.__file__)) != os.path.realpath(os.path.join(root, 'cusum')):
        raise ImportError('cusum imported from %s, not %s' % (T.__file__, root))
    return T, SG


# ------------------------------------------------------------------------------------------------------------------- C0
class C0Coin:
    """one coin's C0: c22's trigger, fed on driver._sweep's schedule, step by step"""

    def __init__(self, T, variant, st, t0_s, span_start_s):
        self.tr = T.make(variant, st); self.c = st['cadence_s']; self.t0 = t0_s; self.span = span_start_s
        self.k = 0; self.lastfed = -1e18; self.q = collections.deque(); self.last = None   # last = (t_close, px, stale, meta)

    def add(self, t_close_s, px, stale, meta):
        self.q.append((t_close_s, px, stale, meta))

    def next_t(self):
        return self.t0 + self.k * SWEEP_S                    # exact_k: no float drift over days (driver._sweep exact_k)

    def sweep_until(self, T, t_end_s, inclusive):
        """every sweep t < t_end (<= when inclusive) -> [(t, side, mode, S, fed_close, metrics)]; metrics per fed sweep"""
        out = []
        while True:
            t = self.next_t()
            if t > t_end_s or (t == t_end_s and not inclusive):
                break
            new = False
            while self.q and self.q[0][0] <= t:              # bisect_right(ts, t): closes with t_close <= t
                self.last = self.q.popleft(); new = True
            if new and t - self.lastfed >= self.c:           # a new close since the last sweep AND cadence passed
                self.lastfed = t
                sig = T.as_list(self.tr.update(t, self.last[1]), self.tr)
                tr = self.tr
                m = dict(t=t, sigma=(math.sqrt(tr.sig2) if tr.sig2 is not None else None), S_up=tr.Sp, S_dn=tr.Sn, R_up=tr.Rp,
                         R_dn=tr.Rn, feeds=tr.n, warm=int(tr.n < tr.warmup or t < self.span + WARM_FLAG_S))
                out.append((t, sig, self.last, m))
            self.k += 1
        return out


# ------------------------------------------------------------------------------------------------------------- A01 + A02
class Ring:
    """the last NX rows of one coin-side, chronological, for SCOUT's window calls (NaN = absent / not clean)"""

    def __init__(self, nx, prefill=0):
        self.nx = nx; self.buf = np.full(nx * 2, np.nan); self.pos = 0
        for _ in range(min(prefill, nx)):
            self.push(np.nan)

    def push(self, v):
        if self.pos == len(self.buf):
            self.buf[:self.nx - 1] = self.buf[self.pos - self.nx + 1:self.pos]; self.pos = self.nx - 1
        self.buf[self.pos] = v; self.pos += 1

    def window(self):
        return self.buf[max(0, self.pos - self.nx):self.pos]


class Episode:
    """one A02 episode (A01 onset -> k0 + 720 excluded, or the next onset of that coin and side), both settings on ONE state"""

    def __init__(self, eid, k0, start, settings):
        self.id = eid; self.k0 = k0; self.start = start; self.F15 = []; self.F60 = []
        self.fired = {t: False for t, _, _, _ in settings}
        self.peak = -1.0; self.kP = -1; self.maxf60 = -np.inf; self.run = {t: 0 for t, _, _, _ in settings}   # metrics tracker
        self.pmax = -np.inf; self.f60max = -np.inf                                                          # the call gate


class A0102Coin:
    """A01 + A02 for one coin (V3 s2: A02's episodes start at A01's onsets, so one module, one state)"""

    def __init__(self, A01, A02, settings, n_absent=0, metrics=True):
        self.A01, self.A02 = A01, A02; self.settings = settings; self.with_metrics = metrics; self.gate_off = False
        self.NX = A01.LOOK + A01.W + 1                   # S(k-1-LOOK) needs its 12 rows: bar(k-1) for G1 needs LOOK + 13 rows
        self.x = {1: Ring(self.NX, n_absent), -1: Ring(self.NX, n_absent)}
        self.S = {1: Ring(A01.LOOK + 1, n_absent), -1: Ring(A01.LOOK + 1, n_absent)}   # the 60 s sums, for bar_at
        self.last_fire = None; self.ep = {1: None, -1: None}; self.n_ep = 0

    def step(self, k, x_long, x_short, clean_long, clean_short):
        """-> fires [(alarm, setting, forced, k, onset_k, eid, S_or_peak, bar_or_kP)], metrics rows"""
        A01, A02 = self.A01, self.A02; out = []; met = []
        for side, xv, cl in ((1, x_long, clean_long), (-1, x_short, clean_short)):
            ok = cl and xv is not None and math.isfinite(xv)
            self.x[side].push(float(xv) if ok else np.nan)
        win = {s: self.x[s].window() for s in (1, -1)}
        S = {}; short = len(win[1]) < A01.W                               # the first 11 steps: no 60 s sum yet (as on the full array)
        for s in (1, -1):
            if short:
                Sk = float('nan')
            else:
                w12 = win[s][-A01.W:]
                Sk = float(A01.sums60(w12, np.isfinite(w12))[-1])             # = S[k] of sums60 on the full array (U9: byte-equal)
            S[s] = Sk; self.S[s].push(Sk)
            if self.with_metrics:                                           # the bar as a METRIC; the fire decision is find's own
                Sw = self.S[s].window(); b, cov = A01.bar_at(Sw, len(Sw) - 1)  # S[k-LOOK .. k-1]: the previous 6 h of sums
                met.append(dict(code='A01.S', side=s, v=Sk)); met.append(dict(code='A01.bar', side=s, v=b))
                met.append(dict(code='A01.cover', side=s, v=float(cov)))
        cand = []
        if any(math.isfinite(S[s]) and S[s] > A01.FLOOR for s in (1, -1)):  # find has no candidate unless S(k) > FLOOR: exact skip
            cln = {s: np.isfinite(win[s]) for s in (1, -1)}
            cand = A01.find(win[1], cln[1], win[-1], cln[-1], len(win[1]) - 1)   # this step only; LONGS first inside (G3)
        fired = {}
        for f in cand:
            if self.last_fire is None or k - self.last_fire > A01.REFR:        # G2: MORE than 180 steps; G4: chain from start
                side = f[1]; self.last_fire = k; fired[side] = True
                out.append(('A01', 'card', side, k, k, None, f[2], f[3]))
        if self.with_metrics:
            left = 0 if self.last_fire is None else max(0, A01.REFR + 1 - (k - self.last_fire))
            met.append(dict(code='A01.refr_left', side=0, v=float(left)))
        for side in (1, -1):
            e = self.ep[side]
            if e is None and not fired.get(side):
                continue
            x3 = win[side][-3:]
            f15 = float(A02.f15(x3, np.isfinite(x3))[-1]) if len(x3) == 3 else float('nan')
            if fired.get(side):                                                 # G7: the next onset ends the old episode
                e = None
                if math.isfinite(S[side]) and S[side] > 0:                      # find_episode's own start rule
                    self.n_ep += 1; e = Episode(self.n_ep, k, S[side], self.settings)
                self.ep[side] = e
            elif e is not None and k >= e.k0 + A02.CAP:                         # G7: k0 + 720 excluded
                e = self.ep[side] = None
            if e is None:
                continue
            e.F15.append(f15); e.F60.append(S[side])
            if math.isfinite(f15):
                e.pmax = max(e.pmax, f15)
            if math.isfinite(S[side]):
                e.f60max = max(e.f60max, S[side])
            self._track(e, f15, S[side])
            n = len(e.F15); F15 = F60 = None
            for tag, g, d, qs in self.settings:
                q = int(round(qs / 5))
                if e.fired[tag]:
                    continue
                r = None
                if self.gate_off or self._may_fire(e, g, d, q):
                    if F15 is None:
                        F15 = np.array(e.F15); F60 = np.array(e.F60)
                    r = A02.find_episode(F15, F60, 0, n, g=g, d=d, q=q)          # SCOUT's rule on rows k0 .. k only
                mine = e.run[tag] >= q and e.maxf60 >= g * e.start
                if r is not None and r[0] < n - 1:
                    raise RuntimeError('A02 %s episode %d: find_episode fires at %d, before this step %d' % (tag, e.id, r[0], n - 1))
                hit = r is not None
                if hit != mine:
                    met.append(dict(code='A02.disagree', side=side, v=1.0, setting=tag))
                if hit:
                    e.fired[tag] = True
                    out.append(('A02', tag, side, k, e.k0, e.id, float(r[1]), e.k0 + int(r[2])))
            if not self.with_metrics:
                continue
            met.append(dict(code='A02.f15', side=side, v=f15, eid=e.id)); met.append(dict(code='A02.peak15', side=side, v=e.peak, eid=e.id))
            for tag, g, d, qs in self.settings:
                met.append(dict(code='A02.grown', side=side, v=float(e.maxf60 >= g * e.start), eid=e.id, setting=tag))
                met.append(dict(code='A02.quiet', side=side, v=float(e.run[tag]), eid=e.id, setting=tag))
        return out, met

    @staticmethod
    def _may_fire(e, g, d, q):
        """a NECESSARY condition for find_episode to fire at this step (so skipping the call when False is exact): a fire needs a
        quiet run of q steps with no new peak inside it, so the peak over the run is the episode's largest valid f15 P, and each of the
        last q f15 is valid and <= d x P; and the largest f60 >= g x the start. (Proof in the plan s2; U2 checks gate on = gate off.)"""
        if len(e.F15) < q or not e.f60max >= g * e.start:
            return False
        lim = d * e.pmax
        return all(math.isfinite(v) and v <= lim for v in e.F15[-q:])

    def _track(self, e, v, f60):
        """the metrics tracker (peak15, kP, quiet run, largest f60): find_episode's state, kept to WRITE the metrics; the fire is
        decided by SCOUT's find_episode; a difference is counted as A02.disagree (a live two-computation check, must stay 0)"""
        if math.isfinite(f60):
            e.maxf60 = max(e.maxf60, f60)
        k = e.k0 + len(e.F15) - 1
        if math.isfinite(v) and v >= e.peak:
            e.peak, e.kP = v, k
            for t in e.run:
                e.run[t] = 0
            return
        for tag, g, d, qs in self.settings:
            e.run[tag] = e.run[tag] + 1 if (e.kP >= 0 and math.isfinite(v) and v <= d * e.peak) else 0


# ------------------------------------------------------------------------------------------------------------- the module
class AlarmModule:
    """the alarms on BUILD1's engine. The engine calls: on_price (each PRICE bin, in order), sweep_c0 (after the PRICE loop),
    on_a1 (each A1 step per coin). Outputs: fires() (V3 s3.6 rows), metrics(). Restart: state()/load(), silent_until, add_coin."""

    def __init__(self, cfg, clock=None):
        self.cfg = dict(cfg); self.coins = list(cfg['coins']); self.start = int(cfg['start_us'])
        self.settings_ = tuple(cfg.get('a02') or A02_SETTINGS)
        self.c0_mode = cfg.get('c0_mode', 'tl'); self.w = dict(cfg.get('w_us') or {'trade': 250_000, 'liq': 250_000})
        self.clock = clock or (lambda: 0)
        self.A01, self.A02 = load_scout(cfg.get('scout_alarms'))
        self.c0 = None; self.T = None
        if cfg.get('c22'):
            self.T, SG = load_c22(cfg['c22']); self.variant, self.st = SG.VARIANT, dict(SG.ALARM)
            self.t0 = (self.start // DAY_US) * DAY_US / US                        # the UTC midnight at or before the start
            self.c0 = {c: C0Coin(self.T, self.variant, self.st, self.t0, self.start / US) for c in self.coins}
        self.k_first = self.start // A1_US + 1; self.with_metrics = bool(cfg.get('metrics', True))
        self.a = {c: A0102Coin(self.A01, self.A02, self.settings_, metrics=self.with_metrics) for c in self.coins}
        self._fires = []; self._metrics = []; self._drained = 0; self.silent_until = None; self.n_skipped = 0
        if cfg.get('require') is not None:
            self.require(cfg['require'])

    def require(self, expected):
        """LAB1 MUST 13:08:07Z: a live run never starts with an expected alarm off or a setting changed: RuntimeError naming each gap"""
        want = LIVE_SET if expected in (True, 'live') else expected
        have = self.settings(); gaps = []
        for a, tags in sorted(want.items()):
            if sorted(have.get(a, [])) != sorted(tags):
                gaps.append('%s expected %s, running %s' % (a, sorted(tags), sorted(have.get(a, []))))
        card = {t: (g, d, q) for t, g, d, q in A02_SETTINGS}                     # the card's own values (V3 s2 L3)
        for t, g, d, q in self.settings_:
            if t in card and (float(g), float(d), float(q)) != tuple(float(x) for x in card[t]):
                gaps.append('A02 %s runs G %s D %s Q %s s, the card says G %s D %s Q %s s' % ((t, g, d, q) + card[t]))
        if self.c0 is not None and want.get('C0'):
            sg = sys.modules.get('cusum.signed')
            if sg is None or dict(sg.ALARM) != self.st or sg.VARIANT != self.variant:
                gaps.append('C0 setting is not cusum.signed.ALARM / VARIANT of the pinned c22')
        for a, fn in sorted(CARD_FILES.items()):                               # LAB1 14:25:07Z: the card sha16, read from the card itself
            if a not in want:
                continue
            path = os.path.join(self.cfg.get('cards') or CARDS_DIR, fn)
            got = sha16(path) if os.path.isfile(path) else 'MISSING'
            if got != CARD[a]:
                gaps.append('%s card %s is %s, the fires carry %s' % (a, fn, got, CARD[a]))
        for a, mod in (('A01', self.A01), ('A02', self.A02)):
            for name, val in CARD_WINDOWS[a].items():
                if a in want and getattr(mod, name, None) != val:
                    gaps.append('%s window %s runs %r, the card says %r' % (a, name, getattr(mod, name, None), val))
        if gaps:
            raise RuntimeError('alarms refused to start: ' + '; '.join(gaps))
        return True

    # ---- PRICE -> C0
    def on_price(self, coin, j, te_us, v, stale):
        if self.c0 is None or not v or not v[2]:
            return
        if stale:                                                                 # LAB1 ruling 12:27:37Z: never fed to C0
            self.n_skipped += 1
            if not self._silent(te_us):
                self._metrics.append(dict(code='C0.skipped_stale', coin=coin, as_of_us=int(te_us), known_at_us=self.clock(), stale=True,
                                          v=1.0))
            return
        t_known = v[0] / US if self.c0_mode == 'tl' else (te_us + self.w['trade']) / US
        self.c0[coin].add(t_known, float(v[1]), bool(stale), (int(v[0]), int(te_us), int(v[2])))

    def sweep_c0(self, te_last_us, now_us):
        if self.c0 is None:
            return []
        if self.c0_mode == 'tl':
            t_end, inc = te_last_us / US, False                                   # every close with tl < te_last is known
        else:
            t_end, inc = now_us / US, True
        new = []
        for c in self.coins:
            for t, sig, last, m in self.c0[c].sweep_until(self.T, t_end, inc):
                as_of = int(round(t * US))
                if self._silent(as_of):
                    continue
                self._metrics.append(dict(code='C0', coin=c, as_of_us=as_of, known_at_us=self.clock(), stale=False,
                                          v=m['S_up'], **{k: v for k, v in m.items() if k != 't'}))
                for side, mode, Smove in sig:
                    tl_us, te_us, n = last[3]
                    now = self.clock()
                    f = dict(alarm='C0', card=CARD['C0'], setting='ALARM', coin=c, side=1 if side == 'LONG' else -1, forced=0,
                             as_of_us=as_of, k=None, t_ex_input_us=tl_us, input_complete_us=max(te_us + self.w['trade'], as_of),
                             compute_us=now, write_us=now, n_rows=n, onset_k=None, episode_id=None, S=Smove, bar_or_kP=None,
                             mode=mode, mode_code=MODE_CODE[mode], warm_up=m['warm'], stale=False)
                    self._fires.append(f); new.append(f)
        return new

    # ---- A1 -> A01 + A02
    def on_a1(self, coin, k, tk_us, s01, s02, stale, t_ex_input_us, input_complete_us, n_rows, stale_short=None):
        st_s = stale if stale_short is None else stale_short
        fires, met = self.a[coin].step(k, s01, s02, not stale, not st_s)
        silent = self._silent(tk_us); new = []
        if not silent:
            if k % 12 == 0:                                                       # LAB1 12:27:37Z: state size per coin in METRICS
                met.append(dict(code='STATE.size', side=0, v=float(self.coin_size(coin))))
            kn = self.clock()
            for m in met:
                m.update(coin=coin, k=k, as_of_us=tk_us, known_at_us=kn, stale=bool(stale)); self._metrics.append(m)
        for a, tag, forced, kk, k0, eid, x1, x2 in fires:
            if silent:
                continue
            now = self.clock()
            f = dict(alarm=a, card=CARD[a], setting=tag, coin=coin, side=-1 if forced == 1 else 1, forced=forced, as_of_us=tk_us, k=kk,
                     t_ex_input_us=t_ex_input_us, input_complete_us=input_complete_us, compute_us=now, write_us=now, n_rows=n_rows,
                     onset_k=k0, episode_id=eid, S=x1, bar_or_kP=x2, mode='ONSET' if a == 'A01' else 'CLIMAX',
                     mode_code=MODE_CODE['ONSET' if a == 'A01' else 'CLIMAX'], warm_up=0, stale=bool(stale))
            self._fires.append(f); new.append(f)
        return new

    def _silent(self, as_of):
        return self.silent_until is not None and as_of <= self.silent_until

    # ---- roster, restart, outputs
    def add_coin(self, coin, at_us):
        """a coin joins mid-day: its A01 steps from the engine start to at_us are ABSENT (the build's arrays from D-1 00:00), so its
        first bar comes when 90 pct of the last 6 h of 60 s sums are valid (about 5.4 h; LAB1 ruling 3, 11:40:41Z)"""
        self.coins.append(coin)
        n_abs = max(0, (at_us // A1_US + 1) - self.k_first)
        self.a[coin] = A0102Coin(self.A01, self.A02, self.settings_, n_absent=n_abs, metrics=self.with_metrics)
        if self.c0 is not None:
            self.c0[coin] = C0Coin(self.T, self.variant, self.st, self.t0, at_us / US)

    def state(self):
        """everything the cards need to go on (V3 s3.7): C0 triggers, sweep k, last feed, queue, last close; A01 rings and chain;
        A02 open episodes. Plain picklable objects (the engine writes it every minute)."""
        c0 = None if self.c0 is None else {c: dict(tr=s.tr, k=s.k, lastfed=s.lastfed, q=list(s.q), last=s.last, span=s.span, t0=s.t0)
                                           for c, s in self.c0.items()}
        a = {c: dict(x={s: (x.buf.copy(), x.pos) for s, x in o.x.items()}, S={s: (x.buf.copy(), x.pos) for s, x in o.S.items()},
                     last_fire=o.last_fire, ep={sd: (None if e is None else dict(e.__dict__)) for sd, e in o.ep.items()}, n_ep=o.n_ep)
             for c, o in self.a.items()}
        return dict(version=VERSION, coins=list(self.coins), c0=c0, a=a, n_skipped=self.n_skipped, k_first=self.k_first)

    def load(self, st):
        if st.get('version') not in STATE_OK:
            raise ValueError('state of %s, this is %s' % (st.get('version'), VERSION))
        self.coins = list(st['coins']); self.n_skipped = st['n_skipped']; self.k_first = st['k_first']
        if self.c0 is not None and st['c0'] is not None:
            self.c0 = {}
            for c, d in st['c0'].items():
                s = C0Coin(self.T, self.variant, self.st, d['t0'], d['span'])
                s.tr, s.k, s.lastfed, s.q, s.last = d['tr'], d['k'], d['lastfed'], collections.deque(d['q']), d['last']
                self.c0[c] = s
        self.a = {}
        for c, d in st['a'].items():
            o = A0102Coin(self.A01, self.A02, self.settings_, metrics=self.with_metrics)
            for s, (buf, pos) in d['x'].items():
                o.x[s].buf = buf.copy(); o.x[s].pos = pos
            for s, (buf, pos) in d['S'].items():
                o.S[s].buf = buf.copy(); o.S[s].pos = pos
            o.last_fire, o.n_ep = d['last_fire'], d['n_ep']
            for sd, ed in d['ep'].items():                                        # plain dicts in the state: the engine may load
                e = None                                                          # this file under another module name (HOOKS_V1 s1)
                if ed is not None:
                    e = Episode.__new__(Episode); e.__dict__.update(ed); e.F15 = list(ed['F15']); e.F60 = list(ed['F60'])
                    e.fired = dict(ed['fired']); e.run = dict(ed['run'])
                    for t, _, _, _ in self.settings_:                             # v5: a setting new to this state
                        if t not in e.fired: e.fired[t] = True; e.run[t] = 0          # (not watched from the onset: no fire)
                o.ep[sd] = e
            self.a[c] = o

    def fires(self):
        return list(self._fires)

    def metrics(self):
        return list(self._metrics)

    def drain(self):
        """-> (fires, metrics) written since the last drain, and forgets the METRICS rows (the engine writes them each step, so the
        module never holds a day of rows: V3 s6.2); fires stay readable through fires() (a few hundred a day)"""
        f = self._fires[self._drained:]; self._drained = len(self._fires)
        m = self._metrics; self._metrics = []
        return f, m

    def coin_size(self, coin):
        """entries held for one coin: A01 rings (x and S, both sides), A02 open episode rows, C0 queue"""
        o = self.a[coin]
        n = sum(min(x.pos, x.nx) for x in o.x.values()) + sum(min(x.pos, x.nx) for x in o.S.values())
        n += sum(len(e.F15) for e in o.ep.values() if e is not None)
        return n + (0 if self.c0 is None or coin not in self.c0 else len(self.c0[coin].q))

    def state_size(self):
        return {'a01_ring': sum(x.nx for o in self.a.values() for x in o.x.values()),
                'a01_sums_ring': sum(x.nx for o in self.a.values() for x in o.S.values()),
                'a02_open_episodes': sum((o.ep[1] is not None) + (o.ep[-1] is not None) for o in self.a.values()),
                'a02_episode_rows': sum(len(e.F15) for o in self.a.values() for e in o.ep.values() if e is not None),
                'c0_queue': 0 if self.c0 is None else sum(len(s.q) for s in self.c0.values())}

    @staticmethod
    def fire_fields():
        return list(FIRE_FIELDS)

    def settings(self):
        return {'C0': ['ALARM'] if self.c0 is not None else [], 'A01': ['card'], 'A02': [t for t, _, _, _ in self.settings_]}

    @staticmethod
    def metric_codes():
        return list(METRIC_CODES)

    @staticmethod
    def blocks():
        return [dict(code='C0', step_s=3.2, kind='ROWS', dtype='fire', inputs='PRICE', card=CARD['C0']),
                dict(code='A01', step_s=5, kind='ROWS', dtype='fire', inputs='A1.S01,A1.S02', card=CARD['A01']),
                dict(code='A02', step_s=5, kind='ROWS', dtype='fire', inputs='A1.S01,A1.S02,A01', card=CARD['A02'])]
