"""L2 TRIGGER (BED, 15 Oct 2026; NEW_ALARMS_CUSUM_PLAN_V2 B and section 3 of V1): the engine's CUSUM (V0) and its variants, each ONE change.
V0 = layer2_trigger.CusumTrigger, the engine's own class, from a byte copy pinned by sha16 (other bytes are refused).
Every variant's update() is V0's update() (layer2_trigger.py lines 56 to 99) with ONE change, marked '# CHANGE'; the unit tests prove each
equals V0 where its change cannot matter and differs where it must.
  V1 FROZEN BAR: the bars use the swing read when the run STARTED (the step the total left 0), not the swing now (which the run inflates).
  V2 TEXTBOOK: the totals add r / swing (the move in the coin's own swings, as the file's header says); bars m x sqrt(H) in swings; the
     0.30% floor is checked on the run's RAW move, which is also the signal's size.
  V3 NO TIME LIMIT: max_age has no effect (a slow run may fire).
  V4 BOTH SIDES: the down side is checked on every step, not only when no up branch ran (V0's elif chain); a step may give two signals.
  V9 TEXTBOOK CUSUM (KILL 06:38:45Z): steps in swings with a drift allowance k drained each step; signal 'CHANGE' at h (both in swings).
  V8 FLOOR AS BAR: BOTH bars (exhaustion and ignition) become max(bar, floor) (the header's 'threshold = max(vol bar, floor)'), so a run
     resets only when it passes max(bar, floor); V0 resets at the bar even when the run is under the 0.30% floor, so in calm markets a
     steady move never fires and an ignition crossed under the floor is latched unfired. (KILL 06:28:13Z (3): said for both bars.)
Settings live in SECONDS (KILL R4) and are turned into feeds by the cadence: production = cadence 20 s, com 3,600 s, H 600 s, max_age
800 s, warmup 800 s (= 180, 30, 40, 40 feeds), m 3.0, m_ign 1.5, min_move 0.003, vol_floor 1e-7."""
import hashlib, math, os
from .ext import layer2_trigger as L2
PIN = '19f66092169ea12c'
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ext', 'layer2_trigger.py')
if hashlib.sha256(open(_f, 'rb').read()).hexdigest()[:16] != PIN:
    raise ImportError(f'ext/layer2_trigger.py is not the pinned {PIN}')

PROD = dict(cadence_s=20, com_s=3600, H_s=600, max_age_s=800, warmup_s=800, m=3.0, m_ign=1.5, min_move=0.003, vol_floor=1e-7)

def feeds(st):
    """settings in seconds -> the class's arguments in feeds."""
    c = float(st['cadence_s'])
    return dict(com=st['com_s'] / c, H=st['H_s'] / c, m=st['m'], m_ign=st['m_ign'], max_age=int(round(st['max_age_s'] / c)),
                warmup=int(round(st['warmup_s'] / c)), vol_floor=st['vol_floor'], min_move=st['min_move'])

class V1FrozenBar(L2.CusumTrigger):
    def update(self, t, px):
        if px is None or px <= 0:
            return None
        if self.last_px is None:
            self.last_px = px; return None
        r = math.log(px / self.last_px); self.last_px = px; self.n += 1
        if self.sig2 is None:
            self.sig2 = r * r; return None
        sig = math.sqrt(self.sig2); self.sig_gate = sig
        self.sig2 = self.lam * self.sig2 + (1 - self.lam) * r * r
        if self.n < self.warmup or sig < self.vol_floor:
            return None
        np_ = self.Sp + r; nn_ = self.Sn + r
        if np_ <= 0: self.Sp = 0.0; self.ap = 0; self.ign_p = False
        else:
            if self.Sp == 0.0: self.sig_p0 = sig            # CHANGE: the swing when the up run started
            self.Sp = np_; self.ap += 1
        if nn_ >= 0: self.Sn = 0.0; self.an = 0; self.ign_n = False
        else:
            if self.Sn == 0.0: self.sig_n0 = sig            # CHANGE: the swing when the down run started
            self.Sn = nn_; self.an += 1
        sp0 = getattr(self, 'sig_p0', sig); sn0 = getattr(self, 'sig_n0', sig)
        hp = self.m * sp0 * math.sqrt(self.H); hip = self.m_ign * sp0 * math.sqrt(self.H)   # CHANGE: bars from the run's start
        hn = self.m * sn0 * math.sqrt(self.H); hin = self.m_ign * sn0 * math.sqrt(self.H)
        out = None; mm = self.min_move
        if self.Sp > hp:
            if self.ap <= self.max_age and self.Sp >= mm:
                out = ('LONG', 'EXHAUSTION'); self.last_move = self.Sp; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sp = 0.0; self.ap = 0; self.ign_p = False
        elif self.Sp > hip and not self.ign_p:
            self.ign_p = True
            if self.ap <= self.max_age and self.Sp >= mm:
                out = ('LONG', 'IGNITION'); self.last_move = self.Sp; self.last_mode = 'IGNITION'; self.last_fire_t = t
        elif self.Sn < -hn:
            if self.an <= self.max_age and -self.Sn >= mm:
                out = ('SHORT', 'EXHAUSTION'); self.last_move = -self.Sn; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sn = 0.0; self.an = 0; self.ign_n = False
        elif self.Sn < -hin and not self.ign_n:
            self.ign_n = True
            if self.an <= self.max_age and -self.Sn >= mm:
                out = ('SHORT', 'IGNITION'); self.last_move = -self.Sn; self.last_mode = 'IGNITION'; self.last_fire_t = t
        return out

class V2Textbook(L2.CusumTrigger):
    def update(self, t, px):
        if px is None or px <= 0:
            return None
        if self.last_px is None:
            self.last_px = px; return None
        r = math.log(px / self.last_px); self.last_px = px; self.n += 1
        if self.sig2 is None:
            self.sig2 = r * r; return None
        sig = math.sqrt(self.sig2); self.sig_gate = sig
        self.sig2 = self.lam * self.sig2 + (1 - self.lam) * r * r
        if self.n < self.warmup or sig < self.vol_floor:
            return None
        y = r / sig                                           # CHANGE: the step in the coin's own swings
        h = self.m * math.sqrt(self.H); h_ign = self.m_ign * math.sqrt(self.H)   # CHANGE: bars in swings
        Rp = getattr(self, 'Rp', 0.0); Rn = getattr(self, 'Rn', 0.0)
        np_ = self.Sp + y; nn_ = self.Sn + y
        if np_ <= 0: self.Sp = 0.0; self.ap = 0; self.ign_p = False; Rp = 0.0
        else: self.Sp = np_; self.ap += 1; Rp += r            # CHANGE: the run's raw move kept beside it
        if nn_ >= 0: self.Sn = 0.0; self.an = 0; self.ign_n = False; Rn = 0.0
        else: self.Sn = nn_; self.an += 1; Rn += r
        out = None; mm = self.min_move
        if self.Sp > h:
            if self.ap <= self.max_age and Rp >= mm:          # CHANGE: the floor on the raw move
                out = ('LONG', 'EXHAUSTION'); self.last_move = Rp; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sp = 0.0; self.ap = 0; self.ign_p = False; Rp = 0.0
        elif self.Sp > h_ign and not self.ign_p:
            self.ign_p = True
            if self.ap <= self.max_age and Rp >= mm:
                out = ('LONG', 'IGNITION'); self.last_move = Rp; self.last_mode = 'IGNITION'; self.last_fire_t = t
        elif self.Sn < -h:
            if self.an <= self.max_age and -Rn >= mm:
                out = ('SHORT', 'EXHAUSTION'); self.last_move = -Rn; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sn = 0.0; self.an = 0; self.ign_n = False; Rn = 0.0
        elif self.Sn < -h_ign and not self.ign_n:
            self.ign_n = True
            if self.an <= self.max_age and -Rn >= mm:
                out = ('SHORT', 'IGNITION'); self.last_move = -Rn; self.last_mode = 'IGNITION'; self.last_fire_t = t
        self.Rp, self.Rn = Rp, Rn
        return out

class V3NoTimeLimit(L2.CusumTrigger):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.max_age = 10 ** 12                               # CHANGE: the age limit never stops a fire

class V4BothSides(L2.CusumTrigger):
    def update(self, t, px):
        if px is None or px <= 0:
            return None
        if self.last_px is None:
            self.last_px = px; return None
        r = math.log(px / self.last_px); self.last_px = px; self.n += 1
        if self.sig2 is None:
            self.sig2 = r * r; return None
        sig = math.sqrt(self.sig2); self.sig_gate = sig
        self.sig2 = self.lam * self.sig2 + (1 - self.lam) * r * r
        if self.n < self.warmup or sig < self.vol_floor:
            return None
        h = self.m * sig * math.sqrt(self.H); h_ign = self.m_ign * sig * math.sqrt(self.H)
        np_ = self.Sp + r; nn_ = self.Sn + r
        if np_ <= 0: self.Sp = 0.0; self.ap = 0; self.ign_p = False
        else: self.Sp = np_; self.ap += 1
        if nn_ >= 0: self.Sn = 0.0; self.an = 0; self.ign_n = False
        else: self.Sn = nn_; self.an += 1
        out = []; mm = self.min_move
        if self.Sp > h:
            if self.ap <= self.max_age and self.Sp >= mm:
                out.append(('LONG', 'EXHAUSTION', self.Sp)); self.last_move = self.Sp; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sp = 0.0; self.ap = 0; self.ign_p = False
        elif self.Sp > h_ign and not self.ign_p:
            self.ign_p = True
            if self.ap <= self.max_age and self.Sp >= mm:
                out.append(('LONG', 'IGNITION', self.Sp)); self.last_move = self.Sp; self.last_mode = 'IGNITION'; self.last_fire_t = t
        if self.Sn < -h:                                      # CHANGE: 'if', not 'elif': the down side is always checked
            if self.an <= self.max_age and -self.Sn >= mm:
                out.append(('SHORT', 'EXHAUSTION', -self.Sn)); self.last_move = -self.Sn; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sn = 0.0; self.an = 0; self.ign_n = False
        elif self.Sn < -h_ign and not self.ign_n:
            self.ign_n = True
            if self.an <= self.max_age and -self.Sn >= mm:
                out.append(('SHORT', 'IGNITION', -self.Sn)); self.last_move = -self.Sn; self.last_mode = 'IGNITION'; self.last_fire_t = t
        return out or None

class V8FloorAsBar(L2.CusumTrigger):
    def update(self, t, px):
        if px is None or px <= 0:
            return None
        if self.last_px is None:
            self.last_px = px; return None
        r = math.log(px / self.last_px); self.last_px = px; self.n += 1
        if self.sig2 is None:
            self.sig2 = r * r; return None
        sig = math.sqrt(self.sig2); self.sig_gate = sig
        self.sig2 = self.lam * self.sig2 + (1 - self.lam) * r * r
        if self.n < self.warmup or sig < self.vol_floor:
            return None
        mm = self.min_move
        h = max(self.m * sig * math.sqrt(self.H), mm); h_ign = max(self.m_ign * sig * math.sqrt(self.H), mm)   # CHANGE: bar = max(bar, floor)
        np_ = self.Sp + r; nn_ = self.Sn + r
        if np_ <= 0: self.Sp = 0.0; self.ap = 0; self.ign_p = False
        else: self.Sp = np_; self.ap += 1
        if nn_ >= 0: self.Sn = 0.0; self.an = 0; self.ign_n = False
        else: self.Sn = nn_; self.an += 1
        out = None
        if self.Sp > h:
            if self.ap <= self.max_age:
                out = ('LONG', 'EXHAUSTION'); self.last_move = self.Sp; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sp = 0.0; self.ap = 0; self.ign_p = False
        elif self.Sp > h_ign and not self.ign_p:
            self.ign_p = True
            if self.ap <= self.max_age:
                out = ('LONG', 'IGNITION'); self.last_move = self.Sp; self.last_mode = 'IGNITION'; self.last_fire_t = t
        elif self.Sn < -h:
            if self.an <= self.max_age:
                out = ('SHORT', 'EXHAUSTION'); self.last_move = -self.Sn; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sn = 0.0; self.an = 0; self.ign_n = False
        elif self.Sn < -h_ign and not self.ign_n:
            self.ign_n = True
            if self.an <= self.max_age:
                out = ('SHORT', 'IGNITION'); self.last_move = -self.Sn; self.last_mode = 'IGNITION'; self.last_fire_t = t
        return out

class V9Textbook(L2.CusumTrigger):
    """V9 THE TEXTBOOK CUSUM (KILL 06:38:45Z; Page 1954; EDGE1 06:39:07Z: declared cells under the same pass rule): the step in the coin's
    own swings y = r / swing (ex-ante, as V0), a DRIFT ALLOWANCE k drained every step: S_up = max(0, S_up + y - k), S_dn = min(0, S_dn + y + k),
    so noise drains away and only a lasting change in behaviour builds up; a signal 'CHANGE' when S_up > h (S_dn < -h) AND the run's raw move
    is at least the 0.30% floor (a run over h but under the floor keeps building: never reset unfired, unlike V0); then that side resets.
    No age limit (the drift drains slow noise). Both sides checked on every step. k and h are in swings (settings k_drift, h_bar).
    c10 (the owner 10:06 Berlin, FIX 1 of 3, fat tails): optional y_cap (setting y_cap, default None = c9's V9 exactly): each step's y is
    held inside [-y_cap, +y_cap] before it enters the sums; the run's raw move (Rp, Rn, the signal's S) stays the raw sum of r.
    c11 (FIX 2 of 3, a volatility jump with no direction): optional vol_k, vol_h, vol_window (default None = c10 exactly): a SECOND CUSUM
    watches the size of the moves, not their direction (Hawkins' scale CUSUM, Montgomery 9.1.8: v = (sqrt(|d|) - 0.822) / 0.349, about
    N(0, 1) when d is), on SUCCESSIVE DIFFERENCES of the raw step (before FIX 1's cap), d = (y_i - y_(i-1)) / sqrt(2), so a steady drift
    cancels and only a change in size counts; v is held at most vol_vcap (3, about a 3.5-size difference: FIX 1's idea, so one huge tick
    cannot flag alone): Sv = max(0, Sv + v - vol_k), a VOL flag when Sv > vol_h (then Sv = 0; times kept in vol_fires). A mean alarm is
    marked mode 'VOLATILITY' instead of 'CHANGE' when a VOL flag fired within vol_window steps (the same step included) OR the size sum is
    already at least vol_q x vol_h at that step (the evidence so far: a mean alarm can come before the flag).
    c12 (FIX 3 of 3, a steady slow drift hides itself): optional scale 'diff' (default 'raw' = c11 exactly): the normal size is the EWMA of
    q = (r_i - r_(i-1))^2 / 2, the mean square successive difference (von Neumann 1941): a steady drift cancels in r_i - r_(i-1), so it
    no longer inflates the normal size (with raw r^2 a drift d inflates it by sqrt(1 + d^2) and y falls under k); E q = the variance when
    moves are independent. Start-up: the first normal size is the average of q over the warm-up (not one move), then the same EWMA."""
    def __init__(self, k_drift=0.5, h_bar=8.0, y_cap=None, vol_k=None, vol_h=None, vol_window=None, vol_vcap=3.0, vol_q=0.5, scale='raw', **kw):
        super().__init__(**kw); self.k = k_drift; self.h = h_bar; self.Rp = 0.0; self.Rn = 0.0; self.y_cap = y_cap
        self.scale = scale; self.r_prev = None; self.q_sum = 0.0; self.q_n = 0
        self.vol_k = vol_k; self.vol_h = vol_h; self.vol_window = vol_window; self.Sv = 0.0; self.y_prev = None; self.last_vol_n = None
        self.vol_fires = []; self.vol_vcap = vol_vcap; self.vol_q = vol_q
    def update(self, t, px):
        self.y_raw = None
        if px is None or px <= 0:
            return None
        if self.last_px is None:
            self.last_px = px; return None
        r = math.log(px / self.last_px); self.last_px = px; self.n += 1
        if self.scale == 'diff':                       # c12 FIX 3 (a steady drift hides itself): the normal size from SUCCESSIVE DIFFERENCES
            if self.r_prev is None:
                self.r_prev = r; return None
            q = 0.5 * (r - self.r_prev) ** 2; self.r_prev = r
            if self.sig2 is None:                      # c12 start-up: the first normal size = the AVERAGE over the warm-up, not one move
                self.q_sum += q; self.q_n += 1
                if self.q_n < self.warmup:
                    return None
                self.sig2 = self.q_sum / self.q_n; return None
            sig = math.sqrt(self.sig2); self.sig_gate = sig
            self.sig2 = self.lam * self.sig2 + (1 - self.lam) * q
        else:
            if self.sig2 is None:
                self.sig2 = r * r; return None
            sig = math.sqrt(self.sig2); self.sig_gate = sig
            self.sig2 = self.lam * self.sig2 + (1 - self.lam) * r * r
        if self.n < self.warmup or sig < self.vol_floor:
            return None
        y = r / sig; self.y_raw = y                    # c10: the step in normal sizes as computed, before any cap (read by step F1)
        if self.vol_k is not None:                     # c11 FIX 2 (volatility): a scale CUSUM on successive differences of the RAW step
            if self.y_prev is not None:
                v = min(self.vol_vcap, (math.sqrt(abs(y - self.y_prev) / math.sqrt(2.0)) - 0.822) / 0.349)
                self.Sv = max(0.0, self.Sv + v - self.vol_k)
                if self.Sv > self.vol_h:
                    self.Sv = 0.0; self.last_vol_n = self.n; self.vol_fires.append(t)
            self.y_prev = y
        if self.y_cap is not None:                     # c10 FIX 1 (fat tails): each step counts at most y_cap normal sizes either way
            y = max(-self.y_cap, min(self.y_cap, y))
        mode = 'VOLATILITY' if (self.vol_k is not None and ((self.last_vol_n is not None and self.n - self.last_vol_n <= self.vol_window)
                                                           or self.Sv >= self.vol_q * self.vol_h)) else 'CHANGE'
        up = self.Sp + y - self.k; dn = self.Sn + y + self.k
        if up <= 0: self.Sp = 0.0; self.Rp = 0.0; self.ap = 0
        else: self.Sp = up; self.Rp += r; self.ap += 1
        if dn >= 0: self.Sn = 0.0; self.Rn = 0.0; self.an = 0
        else: self.Sn = dn; self.Rn += r; self.an += 1
        out = []
        if self.Sp > self.h and self.Rp >= self.min_move:
            out.append(('LONG', mode, self.Rp)); self.last_move = self.Rp; self.last_mode = mode; self.last_fire_t = t
            self.Sp = 0.0; self.Rp = 0.0; self.ap = 0
        if self.Sn < -self.h and -self.Rn >= self.min_move:
            out.append(('SHORT', mode, -self.Rn)); self.last_move = -self.Rn; self.last_mode = mode; self.last_fire_t = t
            self.Sn = 0.0; self.Rn = 0.0; self.an = 0
        return out or None

VARIANTS = {'V0': L2.CusumTrigger, 'V1': V1FrozenBar, 'V2': V2Textbook, 'V3': V3NoTimeLimit, 'V4': V4BothSides, 'V8': V8FloorAsBar, 'V9': V9Textbook}

def make(variant, st=None):
    st = st or PROD; kw = feeds(st)
    if variant == 'V9':
        kw.update(k_drift=st.get('k_drift', 0.5), h_bar=st.get('h_bar', 8.0), y_cap=st.get('y_cap'), vol_k=st.get('vol_k'), vol_h=st.get('vol_h'),
                  vol_window=st.get('vol_window'),
                  vol_vcap=st.get('vol_vcap', 3.0), vol_q=st.get('vol_q', 0.5), scale=st.get('scale', 'raw'))
    return VARIANTS[variant](**kw)

def as_list(res, tr=None):
    """one shape for every variant: [] or [(dir, mode, S), ...]. V4 returns S with each signal (KILL 06:32:43Z (1): two signals on one
    step must keep their own S); the others return (dir, mode) and S = tr.last_move."""
    if res is None: return []
    res = res if isinstance(res, list) else [res]
    return [r if len(r) == 3 else (r[0], r[1], None if tr is None else tr.last_move) for r in res]
