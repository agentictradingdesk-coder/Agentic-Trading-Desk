#!/usr/bin/env python3
"""layer2_trigger.py — LAYER 2: the scale-invariant ENTRY TRIGGER (-06-30).
Per RESEARCH_CANON_LAYER1_2.md §2. Detects that a coin is IGNITING on a fresh leg, in SELF-RELATIVE units, with NO
fixed thresholds. It is NOT the win/loss filter (Layer 3) and NOT the sizer (Layer 4) — just the scale-invariant trigger.

Pipeline (each step cited in the canon):
  1. NORMALIZE  — standardize each per-step return by the coin's OWN EWMA conditional vol, EX-ANTE: y = r / σ_{t-1}
                  [RiskMetrics 1996; Moskowitz-Ooi-Pedersen 2012]. Ex-ante so a spike can't inflate its own denominator.
  2. TRIGGER    — symmetric CUSUM filter on the SIGNED standardized increments:
                  S+ = max(0, S+ + y);  S- = min(0, S- + y);  fire LONG if S+ > h, SHORT if S- < -h;  reset on fire.
                  [López de Prado, AFML 2018, §2.5.2.1; origin Page 1954]. Fires on a SUSTAINED run; zero-mean noise
                  cancels in the accumulator (up/down) so chop is ignored; reset prevents duplicate fires in one run.
                  Because it accumulates (not a rare single-bar threshold) it FIRES reliably — fixing the dead-FSM trap.
  3. LEG-MATURITY — coin Stochastic %K over its own window; fire FRESH, flag/veto extended. [Lane; Williams 1973]
  4. OFI CONFIRM  — depth-normalized OFI / mlofi aligned with the thrust direction. [Cont-Kukanov-Stoikov 2014]
The macro continuation-vs-fade read (endogenous accel run-up → ride; abrupt → fade; super-exponential → blow-off veto)
is consumed by the CALLER from eng.market_state() at the Layer-2/3 seam. [Marcaccioli-Bouchaud-Benzaquen 2022]

STATEFUL: CUSUM accumulators + EWMA σ persist per coin across ticks. Pure Python, no engine deps → runs IDENTICALLY
offline (calibration on panels) and live (engine feeds each coin's (t, px) every tick). `h` is calibrated to fire-rate.
"""
import math
from collections import deque


class CusumTrigger:
    """Per-coin scale-invariant FAST-THRUST (ignition) trigger. Accumulates RAW log returns into a symmetric CUSUM
    (S+ floored at 0, S- capped at 0). Fires when the cumulative run since reset exceeds a VOL-ANCHORED threshold
    h = m·σ·√H AND that run completed within max_age steps (a fast thrust, not a slow grind — endogenous ignition is
    fast). σ = EWMA per-step vol, EX-ANTE (info up to t-1, so the spike can't inflate its own threshold).
    Feed (t, px) per tick → 'LONG' / 'SHORT' / None.

    Params assume a ~20s feed cadence (the calibration grid). Calibrated on panels 28-30 (35 coins × 3 days):
    com=180 (≈1h EWMA vol) · H=30 (≈10min anchor horizon) · m=3.0 · max_age=40 (≈13min thrust window) · warmup=40
    → 2.6 fires/coin/day, 7/97 dead coin-days, median fired move ≈0.79%, ~50/50 long/short. FEED IT AT ~20s/coin LIVE.

    DUAL-MODE (2026-07-01): fires TWICE along one run so we see fresh legs AND completed thrusts, not just the finish
    line (firing only at completion is what makes 'everything revert' — selection bias). One run emits:
      • IGNITION  — the FIRST time the accumulator crosses the LOWER bar h_ign=m_ign·σ·√H while the run is still YOUNG
                    (ap≤max_age). We do NOT reset — the run keeps building. This is the fresh-leg / continuation catch.
      • EXHAUSTION— the accumulator crosses the FULL bar h=m·σ·√H (the original behavior, byte-identical) → reset.
                    This is the completed-thrust / reversal catch. m_ign<m so ignition fires earlier on the same run.
    Layer 3 (money brain) then decides RIDE (ignition, whale-led) vs FADE (exhaustion, retail-led) vs SKIP."""
    def __init__(self, com=180, H=30, m=3.0, m_ign=1.5, max_age=40, warmup=40, vol_floor=1e-7, min_move=0.003):
        # min_move = ABSOLUTE cost floor (2026-07-01, research-driven): a vol-anchored bar is scale-invariant but in a
        # dead-vol regime it fires on economically trivial moves that can't clear round-trip cost. So the fired move must
        # ALSO clear a floor ≈ k×round-trip-cost. round-trip taker ≈0.086%; k≈3 → 0.30%. threshold = max(vol bar, floor).
        # [Optimal net-of-cost threshold is STRICTLY > raw cost (k>1); no-trade band — Constantinides/Davis-Norman.]
        self.lam = com/(com+1.0); self.H = H; self.m = m; self.m_ign = m_ign; self.max_age = max_age
        self.warmup = warmup; self.vol_floor = vol_floor; self.min_move = min_move
        self.sig2 = None; self.Sp = 0.0; self.Sn = 0.0; self.ap = 0; self.an = 0
        self.ign_p = False; self.ign_n = False                   # already emitted an IGNITION on the current +/- run?
        self.last_px = None; self.n = 0; self.last_fire_t = 0.0; self.last_move = 0.0; self.last_mode = None

    def update(self, t, px):
        """Return None or (dir, mode) where dir∈{'LONG','SHORT'}, mode∈{'IGNITION','EXHAUSTION'}."""
        if px is None or px <= 0:
            return None
        if self.last_px is None:
            self.last_px = px; return None
        r = math.log(px/self.last_px); self.last_px = px; self.n += 1
        if self.sig2 is None:                                    # seed vol on first real return; no fire yet
            self.sig2 = r*r; return None
        sig = math.sqrt(self.sig2)                               # EX-ANTE σ (info up to t-1)
        self.sig_gate = sig                                      # A3: the value the gate ACTUALLY read
        self.sig2 = self.lam*self.sig2 + (1-self.lam)*r*r        # update vol AFTER reading it (no look-ahead)
        if self.n < self.warmup or sig < self.vol_floor:
            return None
        h = self.m*sig*math.sqrt(self.H)                         # full (exhaustion) bar — vol-anchored, scale-invariant
        h_ign = self.m_ign*sig*math.sqrt(self.H)                 # lower (ignition) bar
        np_ = self.Sp + r; nn_ = self.Sn + r
        if np_ <= 0: self.Sp = 0.0; self.ap = 0; self.ign_p = False   # run ended → allow a fresh ignition next run
        else:        self.Sp = np_; self.ap += 1                 # run-age = steps since the accumulator left 0
        if nn_ >= 0: self.Sn = 0.0; self.an = 0; self.ign_n = False
        else:        self.Sn = nn_; self.an += 1
        out = None
        mm = self.min_move                                       # absolute cost floor — the move must clear it to fire
        # ── positive (up) run ──
        if self.Sp > h:                                          # EXHAUSTION (original behavior) → fire + reset
            if self.ap <= self.max_age and self.Sp >= mm:
                out = ('LONG', 'EXHAUSTION'); self.last_move = self.Sp; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sp = 0.0; self.ap = 0; self.ign_p = False
        elif self.Sp > h_ign and not self.ign_p:                 # IGNITION (first cross of lower bar, young run) → NO reset
            self.ign_p = True
            if self.ap <= self.max_age and self.Sp >= mm:
                out = ('LONG', 'IGNITION'); self.last_move = self.Sp; self.last_mode = 'IGNITION'; self.last_fire_t = t
        # ── negative (down) run ──
        elif self.Sn < -h:
            if self.an <= self.max_age and -self.Sn >= mm:
                out = ('SHORT', 'EXHAUSTION'); self.last_move = -self.Sn; self.last_mode = 'EXHAUSTION'; self.last_fire_t = t
            self.Sn = 0.0; self.an = 0; self.ign_n = False
        elif self.Sn < -h_ign and not self.ign_n:
            self.ign_n = True
            if self.an <= self.max_age and -self.Sn >= mm:
                out = ('SHORT', 'IGNITION'); self.last_move = -self.Sn; self.last_mode = 'IGNITION'; self.last_fire_t = t
        return out

    def snapshot(self):
        sig = math.sqrt(self.sig2) if self.sig2 else None        # POST-update (kept for byte-compat)
        sg = getattr(self, 'sig_gate', None)                     # A3: EX-ANTE, the gate's own σ
        return {'Sp': round(self.Sp, 5), 'Sn': round(self.Sn, 5),
                'sigma': round(sig, 7) if sig else None,
                'h': round(self.m*sig*math.sqrt(self.H), 5) if sig else None,
                'h_ign': round(self.m_ign*sig*math.sqrt(self.H), 5) if sig else None,
                'age_p': self.ap, 'age_n': self.an, 'n': self.n, 'mode': self.last_mode,
                'last_move_pct': round(self.last_move*100, 3),
                # A3 (additive): the σ/h the fire gate compared against on THIS tick.
                # 'sigma'/'h'/'h_ign' above are post-update and are retained unchanged so
                # that no stored ledger column is silently renumbered. Ledger sigma1m_bp
                # should be re-sourced from 'sigma_gate' in a separate, declared migration.
                'sigma_gate': round(sg, 7) if sg else None,
                'h_gate': round(self.m*sg*math.sqrt(self.H), 5) if sg else None,
                'h_ign_gate': round(self.m_ign*sg*math.sqrt(self.H), 5) if sg else None}


class Layer2:
    """Manager: one CusumTrigger per coin + leg-maturity (%K) and OFI-confirm gates. The engine calls
    on_tick(coin, t, px, mlofi) each tick → a fire dict {coin,t,dir,k,mlofi,cusum} or None. Gates default LOOSE so the
    trigger FIRES; calibrate h first, then tighten gates as forward A/B. `cooloff_s` debounces repeat fires per coin."""
    def __init__(self, com=180, H=30, m=3.0, m_ign=1.5, max_age=40, warmup=40, k_window=180, min_move=0.003,
                 leg_veto_long=None, leg_veto_short=None, require_ofi=False, cooloff_s=0):
        self.cfg = dict(com=com, H=H, m=m, m_ign=m_ign, max_age=max_age, warmup=warmup, min_move=min_move)
        self.k_window = k_window
        self.leg_veto_long = leg_veto_long       # veto LONG if %K above this (already at the top); None = off
        self.leg_veto_short = leg_veto_short      # veto SHORT if %K below this; None = off
        self.require_ofi = require_ofi
        self.cooloff_s = cooloff_s
        self.trig = {}; self.pxw = {}; self.last_fire = {}

    def warmseed(self, series):
        """Pre-warm each coin's trigger from a {coin: [(t,px)...]} recent history (e.g. the price tape) so it is past
        warmup and fires on the FIRST live thrust instead of after ~13min. Fires produced DURING seeding are discarded
        (we only act on live ticks). Returns the number of coins seeded past warmup."""
        nseed = 0
        for c, s in series.items():
            for t, px in s:
                self.on_tick(c, t, px)        # discard return — just warms CUSUM state + the %K window
            tr = self.trig.get(c)
            if tr and tr.n >= tr.warmup:
                nseed += 1
        return nseed

    def on_tick(self, coin, t, px, mlofi=None):
        tr = self.trig.get(coin)
        if tr is None:
            tr = self.trig[coin] = CusumTrigger(**self.cfg)
            self.pxw[coin] = deque(maxlen=self.k_window)
        if px and px > 0:
            self.pxw[coin].append(px)
        res = tr.update(t, px)
        if not res:
            return None
        sig, mode = res                                         # dual-mode: (dir, IGNITION|EXHAUSTION)
        if self.cooloff_s and t - self.last_fire.get(coin, 0) < self.cooloff_s:
            return None
        # leg-maturity: Stochastic %K over the coin's own window
        w = [p for p in self.pxw[coin] if p and p > 0]
        k = None
        if len(w) >= 10:
            lo, hi = min(w), max(w)
            k = (px - lo)/(hi - lo) if hi > lo else None
        if sig == 'LONG' and self.leg_veto_long is not None and k is not None and k > self.leg_veto_long:
            return None
        if sig == 'SHORT' and self.leg_veto_short is not None and k is not None and k < self.leg_veto_short:
            return None
        if self.require_ofi and mlofi is not None:
            if sig == 'LONG' and mlofi <= 0: return None
            if sig == 'SHORT' and mlofi >= 0: return None
        self.last_fire[coin] = t
        return {'coin': coin, 't': round(t, 2), 'dir': sig, 'mode': mode,
                'k': (round(k, 3) if k is not None else None), 'mlofi': mlofi, 'cusum': tr.snapshot()}
