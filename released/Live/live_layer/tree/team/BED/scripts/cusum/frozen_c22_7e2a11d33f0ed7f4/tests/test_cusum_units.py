"""STEP 1 of the ladder (BED, 15 Oct 2026; NEW_ALARMS_CUSUM_PLAN_V2 D, the owner 08:18 to 08:20 Berlin): units on PLANTED paths, no data file.
Prices are built as p_k = 100 x exp(r_1 + ... + r_k), so each fed step's log move is exactly the planted r; one price per feed (20 s).
'chop(a, n)' = n steps alternating +a, -a (its swing is exactly a: the seed and every later r^2 equal a^2).
The fire steps below were first found by running the classes, then each one CHECKED against an independent spec of the shipped rule
written here (spec_v0, from layer2_trigger.py lines 56 to 99 as L_TRIGGER_KNOB_MAP 1.3 and 1.4 describe it), and against the arithmetic
in the comments. Run: python3 -B tests/test_cusum_units.py"""
import math, os, sys, zipfile, tempfile, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cusum import trigger as T, outcome as O, reader as R, driver as D, random_times as RT, grade as G, flow as F, theory as TH, guard as GD
import numpy as np
FAILS = []
def ok(name, cond, what=''):
    print(f"{'PASS' if cond else 'FAIL'}  {name} {what}")
    if not cond: FAILS.append(name)
def prices(rs, p0=100.0):
    px = [p0]
    for r in rs: px.append(px[-1] * math.exp(r))
    return px
def run(v, rs, tr=None):
    tr = tr or T.make(v); out = []
    for k, p in enumerate(prices(rs)):
        for s in T.as_list(tr.update(20.0 * k, p)): out.append((k,) + tuple(s[:2]))
    return out
chop = lambda a, n: [a if i % 2 == 0 else -a for i in range(n)]

def spec_v0(rs, com=180, H=30, m=3.0, m_ign=1.5, max_age=40, warmup=40, mm=0.003):
    """the shipped rule, written again from its description: ex-ante swing, EWMA with lam = com/(com+1), up/down totals of RAW log moves
    clamped at 0, EXHAUSTION at m x swing x sqrt(H) (reset even when the age or the floor stops the fire), IGNITION at m_ign x ... once
    per run, the up side first (elif chain)."""
    lam = com / (com + 1.0); s2 = None; Sp = Sn = 0.0; ap = an = 0; ip = inn = False; n = 0; out = []
    for k, r in enumerate(rs, start=1):
        n += 1
        if s2 is None: s2 = r * r; continue
        sig = math.sqrt(s2); s2 = lam * s2 + (1 - lam) * r * r
        if n < warmup or sig < 1e-7: continue
        h = m * sig * math.sqrt(H); hi = m_ign * sig * math.sqrt(H)
        if Sp + r <= 0: Sp, ap, ip = 0.0, 0, False
        else: Sp, ap = Sp + r, ap + 1
        if Sn + r >= 0: Sn, an, inn = 0.0, 0, False
        else: Sn, an = Sn + r, an + 1
        if Sp > h:
            if ap <= max_age and Sp >= mm: out.append((k, 'LONG', 'EXHAUSTION'))
            Sp, ap, ip = 0.0, 0, False
        elif Sp > hi and not ip:
            ip = True
            if ap <= max_age and Sp >= mm: out.append((k, 'LONG', 'IGNITION'))
        elif Sn < -h:
            if an <= max_age and -Sn >= mm: out.append((k, 'SHORT', 'EXHAUSTION'))
            Sn, an, inn = 0.0, 0, False
        elif Sn < -hi and not inn:
            inn = True
            if an <= max_age and -Sn >= mm: out.append((k, 'SHORT', 'IGNITION'))
    return out

def test_v0_is_the_spec():
    rng = random.Random(20261015)
    walk = [rng.gauss(0, 4e-4) for _ in range(5000)]
    paths = {'chop': chop(1e-4, 600), 'ramp': chop(3e-4, 300) + [6.5e-4] * 40, 'jump': chop(3e-4, 300) + [4e-3] + [3e-4] * 30,
             'slow': chop(3e-4, 300) + [8e-5] * 80, 'calm': chop(1e-4, 300) + [2.2e-4] * 30, 'walk': walk}
    for nm, rs in paths.items():
        a = run('V0', rs); b = spec_v0(rs)
        ok(f'(1) V0 = the written spec on the {nm} path', a == b, f'{len(a)} signals')

def test_chop_silent():
    for v in T.VARIANTS:
        ok(f'(2) chop +-1 bp x 600: {v} silent', run(v, chop(1e-4, 600)) == [])

def test_ramp():
    # swing 3e-4 -> bar 3 x 3e-4 x sqrt(30) = 4.93e-3 (rising slowly as the ramp's 6.5e-4 steps enter the swing); total after k ramp
    # steps = 6.5e-4 k: 5.85e-3 at k = 9 (step 309) is the first over the bar (5.2e-3 at k = 8 is under 4.93e-3 x the rise).
    rs = chop(3e-4, 300) + [6.5e-4] * 40
    v0 = run('V0', rs)
    ok('(3) ramp: V0 first signal EXHAUSTION up at step 309', v0[:1] == [(309, 'LONG', 'EXHAUSTION')], str(v0[:2]))
    # the ignition bar 1.5 x ... = 2.47e-3 is crossed at k = 4 (2.6e-3) but 2.6e-3 < the 0.30% floor: V0 latches and never fires it
    ok('(4) ramp: V0 gives NO ignition before its first exhaustion (crossed under the 0.30% floor, latched)', all(k > 309 for k, d, mo in v0 if mo == 'IGNITION'))
    v8 = run('V8', rs)
    ok('(5) ramp: V8 fires the ignition at step 305 (total 3.25e-3 >= max(ignition bar, floor))', v8[:1] == [(305, 'LONG', 'IGNITION')], str(v8[:2]))
    ok('(6) ramp: V3 and V4 = V0 (their changes cannot matter here)', run('V3', rs) == v0 and run('V4', rs) == v0)

def test_jump_frozen_bar():
    # a 0.4% jump lifts the swing from 3e-4 to ~4.2e-4 at once: V0's bar becomes ~6.9e-3, V1 keeps the run's starting bar 4.93e-3;
    # then +3e-4 a step: V1 passes 4.93e-3 at 5.2e-3 (step 305), V0 only at 7.0e-3 (step 311)
    rs = chop(3e-4, 300) + [4e-3] + [3e-4] * 30
    v0 = [s for s in run('V0', rs) if s[2] == 'EXHAUSTION']; v1 = [s for s in run('V1', rs) if s[2] == 'EXHAUSTION']
    ok('(7) jump: V0 exhaustion at step 311', v0[:1] == [(311, 'LONG', 'EXHAUSTION')], str(v0))
    ok('(8) jump: V1 (frozen bar) exhaustion at step 305, 6 feeds (2 min) earlier', v1[:1] == [(305, 'LONG', 'EXHAUSTION')], str(v1))

def test_slow_ramp_time_limit():
    # +8e-5 a step: the total passes the (slowly falling) bar only after ~54 steps, past max_age 40: V0 resets without a signal
    rs = chop(3e-4, 300) + [8e-5] * 80
    ok('(9) slow ramp: V0 silent (the run is older than 40 feeds when it passes the bar)', run('V0', rs) == [])
    ok('(10) slow ramp: V3 (no time limit) fires EXHAUSTION at step 354', run('V3', rs) == [(354, 'LONG', 'EXHAUSTION')], str(run('V3', rs)))

def test_calm_floor():
    # swing 1e-4: bar 1.64e-3 < the 0.30% floor. +2.2e-4 a step: V0's total passes the bar at ~1.8e-3, is under the floor, and is RESET
    # without a signal, again and again: a steady 0.66% move in 30 feeds never fires. V8 fires once the total passes 0.30% (step 314).
    rs = chop(1e-4, 300) + [2.2e-4] * 30
    ok('(11) calm steady ramp: V0 silent (reset at the bar under the floor)', run('V0', rs) == [])
    ok('(12) calm steady ramp: V8 fires EXHAUSTION at step 314 (total 3.08e-3)', run('V8', rs)[:1] == [(314, 'LONG', 'EXHAUSTION')], str(run('V8', rs)))

def test_textbook_same_when_swing_constant():
    # chop +-3e-4 then +3e-4 steps: every r^2 = 9e-8 = the swing^2, so the swing never moves: V2 (steps in swings) = V0 exactly
    rs = chop(3e-4, 300) + [3e-4] * 40
    ok('(13) constant swing: V2 = V0', run('V2', rs) == run('V0', rs), str(run('V0', rs)))

def test_both_sides_order():
    # state planted: the up total just over the ignition bar (not latched) AND the down total past the exhaustion bar; one tiny up step.
    for v in ('V0', 'V4'):
        tr = T.make(v)
        for k, p in enumerate(prices(chop(3e-4, 100))): tr.update(20.0 * k, p)
        sig = math.sqrt(tr.sig2); h = 3 * sig * math.sqrt(30); hi = 1.5 * sig * math.sqrt(30)
        tr.Sp, tr.ap, tr.ign_p = (hi + h) / 2, 5, False             # between the two bars (3.7e-3), over the 0.30% floor
        tr.Sn, tr.an, tr.ign_n = -(h * 1.5 + 0.003), 5, False
        got3 = T.as_list(tr.update(20.0 * 101, tr.last_px * math.exp(1e-9)), tr); got = [g[:2] for g in got3]
        if v == 'V0': ok('(14) same step, both sides: V0 gives only the up IGNITION (the down side is skipped by the elif)', got == [('LONG', 'IGNITION')], str(got))
        else:
            ok('(15) same step, both sides: V4 gives both', got == [('LONG', 'IGNITION'), ('SHORT', 'EXHAUSTION')], str(got))
            ok('(31) V4: each of the two signals keeps its OWN size S (KILL 06:32:43Z (1))', len(got3) == 2 and got3[0][2] > 0 and got3[1][2] > 0
               and abs(got3[0][2] - got3[1][2]) > 1e-6, str([round(g[2], 6) for g in got3]))

def test_outcome():
    te = list(range(3, 3 * 1300, 3)); base = math.log(100.0)
    def lp(moves):   # moves: {bin index: log move from the start}, held until the next
        out = []; cur = 0.0
        for i in range(len(te)):
            cur = moves.get(i, cur); out.append(base + cur)
        return out
    S = 0.005
    ok('(16) outcome GOES_ON', O.label(te, lp({10: 0.002, 20: 0.006}), te[0], 1, S) == ('GOES_ON', te[20]))
    ok('(17) outcome COMES_BACK (down run: d = -1, price up)', O.label(te, lp({15: 0.0051}), te[0], -1, S) == ('COMES_BACK', te[15]))
    ok('(18) outcome NEITHER', O.label(te, lp({5: 0.004, 9: -0.004}), te[0], 1, S) == ('NEITHER', None))
    ok('(19) outcome CUT (the hour leaves the series)', O.label(te, lp({}), te[200], 1, S) == ('CUT', None))
    ok('(20) outcome CUT (a listed gap in the hour)', O.label(te, lp({}), te[0], 1, S, gaps=[(300, 360)]) == ('CUT', None))
    ok('(21) outcome reads only AFTER t0 (a move at t0 itself is not a touch)', O.label(te, lp({0: 0.01}), te[0], 1, S) == ('NEITHER', None))

def test_reader():
    rows = [('agg_trade_id', 'price', 'quantity', 'first_trade_id', 'last_trade_id', 'transact_time', 'is_buyer_maker')]
    T0 = 1785000000000                                     # ms, a multiple of 3,000: bin k0 = T0 / 3000
    tr = [(T0 + 100, 10.0, 1.0, 'false'), (T0 + 2900, 11.0, 2.0, 'true'), (T0 + 2999, 12.0, 1.0, 'false'),    # bin k0
          (T0 + 3000, 13.0, 1.0, 'true'),                                                                      # bin k0 + 1
          (T0 + 60000, 14.0, 1.0, 'false'), (T0 + 60001, 15.0, 1.0, 'false'),                                  # bin k0 + 20 (gap 57 s)
          (T0 + 61000, 16.0, 0.5, 'true'), (T0 + 62999, 17.0, 1.0, 'true'),                                    # bin k0 + 20
          (T0 + 63000, 18.0, 1.0, 'false'), (T0 + 65999, 19.0, 1.0, 'false')]                                  # bin k0 + 21
    d = tempfile.mkdtemp(prefix='cusum_t1_')
    for hdr in (True, False):
        p = os.path.join(d, f'X-aggTrades-{int(hdr)}.zip')
        with zipfile.ZipFile(p, 'w') as z:
            body = ([','.join(rows[0])] if hdr else []) + [f'{i},{px},{q},{i},{i},{t},{b}' for i, (t, px, q, b) in enumerate(tr)]
            z.writestr('X.csv', '\n'.join(body) + '\n')
        got = R.bins_3s(R.iter_trades(p)); k0 = T0 // 3000
        want = [(3 * (k0 + 1), T0 + 2999, 12.0, 3, 10.0 + 12.0, 22.0), (3 * (k0 + 2), T0 + 3000, 13.0, 1, 0.0, 13.0),
                (3 * (k0 + 21), T0 + 62999, 17.0, 4, 14.0 + 15.0, 8.0 + 17.0), (3 * (k0 + 22), T0 + 65999, 19.0, 2, 37.0, 0.0)]
        ok(f'(22) reader, {"with" if hdr else "without"} a header: 10 trades -> 4 bins, last trade time, last price, counts, buy and sell dollars', got == want, str(got))
        ok(f'(23) reader, {"with" if hdr else "without"} a header: one gap listed (57 s)', R.gaps([g[0] for g in got]) == [(3 * (k0 + 2), 3 * (k0 + 21))])

class _Stub:
    """records every feed: (instance id, t, px); never fires."""
    LOG = []
    def __init__(self, **kw): pass
    def update(self, t, px):
        _Stub.LOG.append((id(self), t, px)); return None

def test_driver_feed_rule():
    T.VARIANTS['STUB'] = _Stub
    try:
        ts = [float(i) for i in range(200)]; px = [100.0] * 200
        _Stub.LOG.clear(); D.run(ts, px, 'STUB', t0=0.0, t1=200.0)
        got = [round(t, 6) for _, t, _ in _Stub.LOG]
        # sweeps 0, 3.2, 6.4, ... (repeated adds); a coin is fed at the first sweep at least 20 s after its last feed (a new close each second)
        want = [0.0, 22.4, 44.8, 67.2, 89.6, 112.0, 134.4, 156.8, 179.2]
        ok('(24) driver: fed at sweeps 0, 22.4, 44.8, ... (3.2 s sweep, 20 s cadence)', got == want, str(got))
        ts2 = [float(i) for i in range(0, 2 * 86400, 600)]; px2 = [100.0] * len(ts2)
        _Stub.LOG.clear(); D.run(ts2, px2, 'STUB', t0=0.0, t1=2 * 86400.0)
        ok('(25) driver: continuous = ONE trigger over two days', len({i for i, _, _ in _Stub.LOG}) == 1)
        _Stub.LOG.clear(); D.run(ts2, px2, 'STUB', t0=0.0, t1=2 * 86400.0, reboot_daily=True)
        ids = [i for i, _, _ in _Stub.LOG]
        ok('(26) driver: reboot_daily = a new trigger at the day start (two triggers)', len(set(ids)) == 2 and ids.index(ids[-1]) > 0)
        # closes at 0.0, 25.0, 48.1, 50.5: fed at sweep 0 (price 1), at 25.6 (the 25.0 close, 2), at 51.2 the LAST close <= 51.2 (50.5: 4,
        # not the 48.1 one); 48.0 sees nothing new (48.1 > 48.0)
        _Stub.LOG.clear(); D.run([0.0, 25.0, 48.1, 50.5], [1.0, 2.0, 3.0, 4.0], 'STUB', t0=0.0, t1=60.0)
        got = [(round(t, 6), p) for _, t, p in _Stub.LOG]
        ok('(27) driver: the price fed is the last close with t_last <= t', got == [(0.0, 1.0), (25.6, 2.0), (51.2, 4.0)], str(got))
    finally:
        T.VARIANTS.pop('STUB', None)

def test_label_at():
    ts = [0.0, 1.5, 4.0] + [10.0 + 3 * i for i in range(1300)]; base = math.log(100.0)
    lp = [base, base + 0.01, base] + [base] * 1300
    # a signal at t = 1.0: the entry is the close at 0.0 (the one at 1.5 is after t); the 1.5 close is +1% -> GOES_ON at 1.5
    ok('(28) label_at: entry = the close visible at t, the path starts after t', O.label_at(ts, lp, 1.0, 1, 0.005) == ('GOES_ON', 1.5))
    ok('(29) label_at: CUT when t + 1 h passes the last close', O.label_at(ts, lp, ts[-1] - 100, 1, 0.005) == ('CUT', None))

def test_seconds_to_feeds():
    f = T.feeds(dict(T.PROD, cadence_s=40))
    ok('(30) settings in seconds at a 40 s cadence: com 90, H 15, max_age 20, warmup 20 (KILL 06:28:13Z (2))',
       (f['com'], f['H'], f['max_age'], f['warmup']) == (90.0, 15.0, 20, 20), str(f))
    f = T.feeds(T.PROD)
    ok('(30b) production at 20 s: com 180, H 30, max_age 40, warmup 40 (= the engine class defaults)', (f['com'], f['H'], f['max_age'], f['warmup']) == (180.0, 30.0, 40, 40))

def test_loop_equals_run_layer2():
    """KILL P2 and 06:28:13Z (4): the driver with reboot_daily = backtest/fires._run_layer2 (pinned byte copy dada02f71e5b0193, its env
    stubbed) on a PLANTED series: two days of 3 s closes, a random walk with bursts, closes stamped mid-bin."""
    import hashlib
    bt = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cusum', 'ext', 'bt')
    ok('(32a) the pinned fires.py is dada02f71e5b0193', hashlib.sha256(open(os.path.join(bt, 'backtest', 'fires.py'), 'rb').read()).hexdigest()[:16] == 'dada02f71e5b0193')
    sys.path.insert(0, bt)
    from backtest import fires as FZ
    rng = random.Random(7); d0 = 1784505600.0; ts = []; px = []; p = 100.0
    for i in range(2 * 28800):
        r = rng.gauss(0, 3e-4) + (6e-4 if (i // 400) % 37 == 5 else 0.0) - (6e-4 if (i // 400) % 41 == 9 else 0.0)
        p *= math.exp(r); ts.append(d0 + 3 * i + 1.7); px.append(p)
    day2 = d0 + 86400; a = [k for k, t in enumerate(ts) if t >= day2][0]
    ref = FZ._run_layer2('20260721', {'X': (ts[a:], px[a:])}, prev_series={'X': (ts[:a], px[:a])}, warmseed=True)
    ref = [(f['t'], f['dir']) for f in ref]
    ours = [(round(s[0], 1), s[1]) for s in D.run(ts, px, 'V0', t0=day2, t1=day2 + 86400, reboot_daily=True) if s[2] == 'EXHAUSTION']
    ok('(32) driver (reboot_daily) = _run_layer2 EXHAUSTION fires on a planted day', len(ref) > 3 and ours == ref, f'{len(ref)} vs {len(ours)}')

def test_random_times_and_grade():
    rng = random.Random(3); d0 = 1784505600.0; ts = []; px = []; p = 100.0
    for i in range(10 * 28800):                                   # 10 days of 3 s closes, a walk
        p *= math.exp(rng.gauss(0, 2e-4)); ts.append(d0 + 3 * i + 2.0); px.append(p)
    M, lp = RT.minute_grid(ts, px); th = RT.swing_third(M, RT.swing(lp)); sday = (M - 60) // 86400
    ok('(33) swing third: NO_SCALE on the first 7 days, set from day 8 on', np.all(np.isnan(th[sday < sday[0] + 7])) and np.isfinite(th[sday == sday[0] + 8]).mean() > 0.99)
    t_sig = d0 + 8 * 86400 + 12 * 3600 + 7.0; others = [t_sig - 600.0, t_sig + 1200.0]
    out = RT.draw(M, lp, th, [t_sig], [1], [0.002], excl_t=[t_sig] + others)
    n1, c1, n2, c2 = out[0]; i = int(np.searchsorted(M, t_sig, side='right')) - 1
    sh = ((n1 - 60) % 86400) // 3600; h0 = ((M[i] - 60) % 86400) // 3600; dh = np.minimum(np.abs(sh - h0), 24 - np.abs(sh - h0))   # the signal's minute starts 11:59: start hour 11
    ok('(34) N1: 20 drawn, each within day +-1, hour +-1, the same third, none within 30 min of any signal',
       len(n1) == 20 and np.all(np.abs((n1 - 60) // 86400 - sday[i]) <= 1) and np.all(dh <= 1)
       and np.all(th[np.searchsorted(M, n1)] == th[i]) and all(min(abs(u - x) for x in [t_sig] + others) > 1800 for u in n1), f'{c1} candidates')
    j = np.searchsorted(M, n2); lo15 = np.array([np.nanmin(lp[max(0, k - 15):k + 1]) for k in j])
    ok('(35) N2: each drawn minute had already moved up at least S within 15 min', len(n2) > 0 and np.all(lp[j] - lo15 >= 0.002 - 1e-12), f'{c2} candidates')
    lpx = np.log(np.array(px)); tsa = np.array(ts); ga = np.array([d0 + 5 * 86400.0]); gb = np.array([d0 + 5 * 86400.0 + 50])
    same = True
    for _ in range(300):
        t = rng.uniform(ts[0] + 10, ts[-1] - 10); d = rng.choice([1, -1]); S = rng.uniform(5e-4, 4e-3)
        same &= O.label_at_np(tsa, lpx, ga, gb, t, d, S) == O.label_at(ts, list(lpx), t, d, S, gaps=[(ga[0], gb[0])])
    ok('(36) label_at_np = label_at on 300 random moments', same)
    cs = {'a': (3, 10), 'b': (5, 10)}; pt, dr = G.lifts(['a', 'b'], cs, cs)
    ok('(37) grade: the same counts for signals and nulls give lift 1 in every draw', abs(pt - 1) < 1e-12 and np.nanmax(np.abs(dr - 1)) < 1e-12)

def test_v9_textbook():
    st = dict(T.PROD, k_drift=0.5, h_bar=4.2)               # 4.2, not 4.0: 8 x 0.5 = 4.0 sits on the bar to the last bit of a float
    def run9(rs):
        tr = T.make('V9', st); out = []
        for k, p in enumerate(prices(rs)):
            for x in T.as_list(tr.update(20.0 * k, p), tr): out.append((k,) + tuple(x[:2]))
        return out
    ok('(38) V9: chop +-1 swing a step drains (each +1 - 0.5 then -1 - 0.5 -> 0): silent', run9(chop(4e-4, 600)) == [])
    # chop +-4e-4 ends on a -step (total 0); then +4e-4 a step: the swing stays exactly 4e-4, y = 1, the total grows 0.5 a step:
    # 8 steps -> 4.0 < h 4.2; 9 steps -> 4.5 > 4.2, the raw move 3.6e-3 >= 0.30%: CHANGE up at step 300 + 9 = 309
    ok('(39) V9: a lasting +1 swing a step fires CHANGE up at the 9th step (9 x 0.5 = 4.5 > 4.2)', run9(chop(4e-4, 300) + [4e-4] * 20)[:1] == [(309, 'LONG', 'CHANGE')], str(run9(chop(4e-4, 300) + [4e-4] * 20)[:2]))
    # +1.6e-4 a step = 0.40 swing at first; the swing adapts down slowly (after 60 steps y is ~0.46), still under the drift 0.5: the total
    # drains every step and never builds over 60 steps (V0 adds every step of it); a grind that lasts long enough becomes the new normal
    ok('(40) V9: a grind under the drift (y from 0.40 to ~0.46 over 60 steps) never builds', run9(chop(4e-4, 300) + [1.6e-4] * 60) == [])
    ok('(41) V9: settings k and h reach the class', abs(T.make('V9', dict(T.PROD, k_drift=1.0, h_bar=7.0)).h - 7.0) < 1e-12)

def test_c6_tie_gap_flow():
    """c6 (KILL 06:46:02Z): the tie rule, the last-trade gap clock, the 5 min taker imbalance and M2's call."""
    import math
    # a run 0.9999 -> 1.0 -> 0.9998 -> 0.9997 -> 1.0002 -> 1.0001 (ticks of 1e-4): S = the sum of its log moves; the path later sits EXACTLY
    # at 1.0001 = 0.9999 + 2 ticks; in floats x = log(1.0001) - log(0.9999) is 5.4e-20 UNDER S (found by search), so the old rule said NEITHER
    ps = [0.9999, 1.0, 0.9998, 0.9997, 1.0002, 1.0001]; S = sum(math.log(ps[i + 1]) - math.log(ps[i]) for i in range(5))
    x = math.log(1.0001) - math.log(0.9999)
    ts = [0.0] + [10.0 + 3 * i for i in range(1300)]; lp = [math.log(0.9999)] + [math.log(0.99995)] * 5 + [math.log(1.0001)] * 1295
    ok('(42a) the planted tie: x is under S in floats', x < S, f'{x - S:.3g}')
    ok('(42) TIE RULE: the path at exactly +S (2 ticks) is GOES_ON in label_at and label_at_np', O.label_at(ts, lp, 1.0, 1, S) == ('GOES_ON', 25.0)
       and O.label_at_np(np.array(ts), np.array(lp), np.array([]), np.array([]), 1.0, 1, S) == ('GOES_ON', 25.0))
    ok('(42b) TIE RULE, the down side: a down run (d = -1) of the same size, price up exactly S -> COMES_BACK', O.label_at(ts, lp, 1.0, -1, S) == ('COMES_BACK', 25.0))
    # the gap clock: closes at t_last 0, 30, 71, 100, 141.5 -> gaps (30, 71) and (100, 141.5) (41 s and 41.5 s; 40 s exactly is no gap)
    ok('(43) gaps_last on the last-trade clock (more than 40 s)', R.gaps_last([0.0, 30.0, 71.0, 100.0, 141.5, 181.5]) == [(30.0, 71.0), (100.0, 141.5)])
    # the imbalance: bins ending 3, 6, ..., 600; buy 2 and sell 1 dollars each bin, but the bin ending at 300 has buy 0 and sell 100
    te = [3 * (k + 1) for k in range(200)]; b = [2.0] * 200; a = [1.0] * 200; b[99] = 0.0; a[99] = 100.0; fl = F.Flow(te, b, a)
    # at t = 300: bins ending in (0, 300]: 100 bins: buy 99 x 2 = 198, sell 99 + 100 = 199 -> (198 - 199) / 397
    ok('(44) imb at t = 300: the bin ending AT t counts', abs(fl.imb(300.0) - (198 - 199) / 397) < 1e-12, str(fl.imb(300.0)))
    # at t = 299.9: the bin ending at 300 is not complete: bins ending 3 .. 297 (99 bins): (198 - 99) / 297
    ok('(44b) imb at t = 299.9: a bin ending after t is left out', abs(fl.imb(299.9) - 99 / 297) < 1e-12)
    # at t = 601: bins ending in (301, 601]: 3 .. 600 minus those <= 301 -> 303 .. 600 = 100 bins, all 2 and 1 -> 1/3; an empty window: NaN
    ok('(44c) imb: the window is (t - 300, t]; an empty window is NaN', abs(fl.imb(601.0) - 1 / 3) < 1e-12 and np.isnan(fl.imb(5000.0)))
    ok('(45) M2 call: imb > 0 with an up move = GOES_ON; with a down move = COMES_BACK; 0 or NaN = no call',
       (F.call(0.2, 1), F.call(0.2, -1), F.call(-0.1, -1), F.call(0.0, 1), F.call(float('nan'), 1)) == ('GOES_ON', 'COMES_BACK', 'GOES_ON', '', ''))
    # label_at_np = label_at on a coarse-tick walk (ties happen there), with gaps on the last-trade clock
    rng = random.Random(11); tsl = []; px = []; t = 0.0; p = 0.0614
    for i in range(30000):
        t += rng.choice([1.0, 2.5, 3.0, 3.0, 6.0]) + (45.0 if i % 5000 == 77 else 0.0); p = max(0.05, p + rng.choice([-1e-4, 0, 0, 1e-4])); tsl.append(t); px.append(p)
    lpx = [math.log(v) for v in px]; g = R.gaps_last(tsl); ga = np.array([x[0] for x in g]); gb = np.array([x[1] for x in g]); same = True; ties = 0
    for _ in range(400):
        t0 = rng.uniform(tsl[0] + 10, tsl[-1] - 10); d = rng.choice([1, -1]); S = rng.choice([1, 2, 3]) * (math.log(0.0615) - math.log(0.0614))
        a1 = O.label_at(tsl, lpx, t0, d, S, gaps=g); a2 = O.label_at_np(np.array(tsl), np.array(lpx), ga, gb, t0, d, S); same &= a1 == a2
    cs = {'a': (3, 10), 'b': (5, 10)}; cn = {'a': (1, 10), 'b': (1, 10)}; pt, dr = G.diffs(['a', 'b'], cs, cs); pt2, dr2 = G.diffs(['a', 'b'], cs, cn)
    ok('(47) grade.diffs: the same counts give 0 in every draw; 8/20 - 2/20 = 0.30 at the point', abs(pt) < 1e-12 and np.nanmax(np.abs(dr)) < 1e-12 and abs(pt2 - 0.3) < 1e-12)
    # a call that always says GOES_ON: balanced 0.5 whatever the mix (8 of 10 on in a, 2 of 10 in b); a perfect call: 1.0
    always = {'a': (8, 8, 0, 2), 'b': (2, 2, 0, 8)}; perfect = {'a': (8, 8, 2, 2), 'b': (2, 2, 8, 8)}
    pt, dr = G.balanced_diffs(['a', 'b'], perfect, always)
    ok('(48) balanced hit rate: an always-GOES_ON call scores 0.5 at any mix, a perfect call 1.0; the difference 0.5 in every draw',
       abs(G.balanced(always) - 0.5) < 1e-12 and abs(G.balanced(perfect) - 1) < 1e-12 and abs(pt - 0.5) < 1e-12 and np.nanmax(np.abs(dr[np.isfinite(dr)] - 0.5)) < 1e-12)
    ok('(46) label_at_np = label_at on 400 moments of a coarse-tick walk with last-trade gaps', same and len(g) >= 5, f'{len(g)} gaps')

def test_c9_theory_and_spec():
    """c9 (the owner 09:55 Berlin): the textbook numbers, and the shipped V9 class = the textbook rule written again here."""
    # Montgomery, Introduction to Statistical Quality Control, the tabular CUSUM table (k = 0.5, two-sided): h 4: ARL 168 in control,
    # 8.38 at a 1-sigma shift; h 5: 465 and 10.4
    got = (TH.arl_two_sided(0.5, 4, 0.0, 500), TH.arl_two_sided(0.5, 5, 0.0, 500), TH.arl_two_sided(0.5, 4, 1.0, 500), TH.arl_two_sided(0.5, 5, 1.0, 500))
    want = (168.0, 465.0, 8.38, 10.4)
    ok('(49) theory: the Markov chain gives Montgomery\'s table (168, 465, 8.38, 10.4) within 1%', all(abs(a / b - 1) < 0.01 for a, b in zip(got, want)), str([round(x, 2) for x in got]))
    def spec(r, sig, k, h):
        """Page's rule from its definition, on the same returns: y = r / sig; S = max(0, S + y - k), alarm when S > h, then S = 0;
        the down side the mirror; both sides on every step."""
        up = dn = 0.0; out = []
        for i, x in enumerate(r):
            y = x / sig
            up = max(0.0, up + y - k); dn = min(0.0, dn + y + k)
            if up > h: out.append((i, 'LONG')); up = 0.0
            if dn < -h: out.append((i, 'SHORT')); dn = 0.0
        return out
    rng = np.random.default_rng(49); n = 200000; sig = 3e-4
    z = rng.standard_normal(n); z[50000:50300] += 1.5; z[120000:120200] -= 2.0; z[160000:160050] += 3.0
    px = (100.0 * np.exp(np.cumsum(z * sig))).tolist(); px = [100.0] + px
    r = [math.log(px[i] / px[i - 1]) for i in range(1, len(px))]
    for kk, hh in ((1.0, 7.0), (0.5, 4.0)):
        tr = T.make('V9', dict(T.PROD, k_drift=kk, h_bar=hh, warmup_s=0, min_move=0.0)); tr.lam = 1.0; tr.sig2 = sig * sig
        got = []
        for i, p in enumerate(px):
            for s_ in T.as_list(tr.update(20.0 * i, p), tr): got.append((i - 1, s_[0]))
        want = spec(r, math.sqrt(sig * sig), kk, hh)
        ok(f'(50) the shipped V9 class (normal size held at the truth, no floor) = the textbook rule, alarm for alarm, k {kk} h {hh}', got == want and len(want) >= 3, f'{len(got)} vs {len(want)} alarms')

def test_c10_cap():
    """c10 FIX 1 (fat tails): the cap in the theory and in the class."""
    ok('(51) theory: a cap far out (50 normal sizes) = no cap', abs(TH.arl(1.0, 4.0, 0.0, 500, 50.0) / TH.arl(1.0, 4.0, 0.0, 500) - 1) < 1e-9 and abs(TH.arl(1.0, 7.0, 1.5, 500, 50.0) / TH.arl(1.0, 7.0, 1.5, 500) - 1) < 1e-9)
    def spec(r, sig, k, h, c):
        up = dn = 0.0; out = []
        for i, x in enumerate(r):
            y = max(-c, min(c, x / sig))
            up = max(0.0, up + y - k); dn = min(0.0, dn + y + k)
            if up > h: out.append((i, 'LONG')); up = 0.0
            if dn < -h: out.append((i, 'SHORT')); dn = 0.0
        return out
    rng = np.random.default_rng(51); n = 200000; sig = 3e-4
    z = rng.standard_t(4, n) / math.sqrt(2.0); z[50000:50300] += 1.5; z[120000:120200] -= 2.0
    px = [100.0] + (100.0 * np.exp(np.cumsum(z * sig))).tolist(); r = [math.log(px[i] / px[i - 1]) for i in range(1, len(px))]
    ncap = sum(1 for x in r if abs(x / sig) > 3.0)
    tr = T.make('V9', dict(T.PROD, k_drift=1.0, h_bar=4.0, warmup_s=0, min_move=0.0, y_cap=3.0)); tr.lam = 1.0; tr.sig2 = sig * sig
    got = []; ys = []
    for i, p in enumerate(px):
        for s_ in T.as_list(tr.update(20.0 * i, p), tr): got.append((i - 1, s_[0]))
        if tr.y_raw is not None: ys.append(tr.y_raw)
    want = spec(r, math.sqrt(sig * sig), 1.0, 4.0, 3.0); want_nocap = spec(r, math.sqrt(sig * sig), 1.0, 4.0, 1e9)
    ok('(52) the capped V9 class (cap 3) = the capped rule written again, alarm for alarm, on fat-tailed noise; the cap changes the alarms',
       got == want and len(want) >= 10 and want != want_nocap and ncap > 1000, f'{len(got)} vs {len(want)} alarms; {len(want_nocap)} without the cap; {ncap} steps beyond 3')
    ok('(53) y_raw = the step before the cap (r / normal size) on every step', len(ys) == n and max(abs(a - b / sig) for a, b in zip(ys, r)) < 1e-9)

def test_c11_vol():
    """c11 FIX 2: the volatility CUSUM and the marking, against the rule written again."""
    def spec(r, sig, k, h, c, vk, vh, W, vc=3.0, q=0.5):
        up = dn = 0.0; sv = 0.0; yp = None; lastv = None; out = []; vf = []
        for i, x in enumerate(r):
            yr = x / sig; y = max(-c, min(c, yr))
            if yp is not None:
                sv = max(0.0, sv + min(vc, (math.sqrt(abs(yr - yp) / math.sqrt(2.0)) - 0.822) / 0.349) - vk)
                if sv > vh: sv = 0.0; lastv = i; vf.append(i)
            yp = yr
            mode = 'VOLATILITY' if ((lastv is not None and i - lastv <= W) or sv >= q * vh) else 'CHANGE'
            up = max(0.0, up + y - k); dn = min(0.0, dn + y + k)
            if up > h: out.append((i, 'LONG', mode)); up = 0.0
            if dn < -h: out.append((i, 'SHORT', mode)); dn = 0.0
        return out, vf
    rng = np.random.default_rng(54); n = 200000; sig = 3e-4
    z = rng.standard_t(4, n) / math.sqrt(2.0); z[40000:40600] *= 3.0; z[90000:90300] += 2.0; z[150000:150400] = z[150000:150400] * 2.0 + 2.0
    px = [100.0] + (100.0 * np.exp(np.cumsum(z * sig))).tolist(); r = [math.log(px[i] / px[i - 1]) for i in range(1, len(px))]
    tr = T.make('V9', dict(T.PROD, k_drift=1.0, h_bar=7.0, warmup_s=0, min_move=0.0, y_cap=3.0, vol_k=0.75, vol_h=8.0, vol_window=180)); tr.lam = 1.0; tr.sig2 = sig * sig
    got = []; vt = []
    for i, p in enumerate(px):
        for s_ in T.as_list(tr.update(20.0 * i, p), tr): got.append((i - 1, s_[0], s_[1]))
    vt = [int(round(t / 20.0)) - 1 for t in tr.vol_fires]
    want, vf = spec(r, math.sqrt(sig * sig), 1.0, 7.0, 3.0, 0.75, 8.0, 180)
    modes = {m for _, _, m in want}
    ok('(54) FIX 2: the class = the rule written again: the same alarms, the same marks, the same VOL flags; both marks occur',
       got == want and vt == vf and modes == {'CHANGE', 'VOLATILITY'} and len(vf) >= 3, f'{len(got)} alarms ({sum(1 for a in got if a[2] == "VOLATILITY")} marked), {len(vt)} VOL flags')

def test_c12_diff_scale():
    """c12 FIX 3: the normal size from successive differences ignores a steady drift; start-up from the warm-up average; the whole
    shipped V9 with all three fixes = the rule written again."""
    rng = np.random.default_rng(55); sig = 3e-4
    z = np.concatenate([rng.standard_normal(3000), rng.standard_normal(3000) + 1.0])
    px = [100.0] + (100.0 * np.exp(np.cumsum(z * sig))).tolist()
    a = T.make('V9', dict(T.PROD, k_drift=1.0, h_bar=1e9)); b = T.make('V9', dict(T.PROD, k_drift=1.0, h_bar=1e9, scale='diff'))
    sa = []; sb = []
    for i, p in enumerate(px):
        a.update(20.0 * i, p); b.update(20.0 * i, p); sa.append(getattr(a, 'sig_gate', None)); sb.append(getattr(b, 'sig_gate', None))
    ra = sa[-1] / sa[3000]; rb = sb[-1] / sb[3000]
    ok('(55) FIX 3: after 3,000 steps of a drift of 1 normal step, the raw normal size grows (x1.3 or more), the difference one stays (0.9 to 1.1)', ra > 1.3 and 0.9 < rb < 1.1, f'raw x{ra:.3f}, diff x{rb:.3f}')
    c = T.make('V9', dict(T.PROD, k_drift=1.0, h_bar=7.0, scale='diff')); rr = []
    for i, p in enumerate(px[:43]):                            # px[1] gives the first move (kept as the previous); q from the 2nd move;
        c.update(20.0 * i, p)                                   # the 40th q (px[41]) sets the start; px[42] reads it (sig_gate)
    r = [math.log(px[i] / px[i - 1]) for i in range(1, 43)]; qs = [0.5 * (r[i] - r[i - 1]) ** 2 for i in range(1, len(r))]
    g = getattr(c, 'sig_gate', None)
    ok('(56) FIX 3 start-up: the first normal size = the average of the first 40 squared differences / 2', g is not None and abs(math.sqrt(sum(qs[:40]) / 40) - g) / g < 1e-12, str(g))
    def spec(px, k, h, cap, vk, vh, W, warm, lam, mm, vc=3.0, qv=0.5):
        rp = None; s2 = None; qsum = 0.0; qn = 0; up = dn = 0.0; Rp = Rn = 0.0; sv = 0.0; yp = None; lastv = None; out = []; n = 0
        for i in range(1, len(px)):
            x = math.log(px[i] / px[i - 1]); n += 1
            if rp is None: rp = x; continue
            q = 0.5 * (x - rp) ** 2; rp = x
            if s2 is None:
                qsum += q; qn += 1
                if qn < warm: continue
                s2 = qsum / qn; continue
            sg = math.sqrt(s2); s2 = lam * s2 + (1 - lam) * q
            if n < warm: continue
            yr = x / sg
            if yp is not None:
                sv = max(0.0, sv + min(vc, (math.sqrt(abs(yr - yp) / math.sqrt(2.0)) - 0.822) / 0.349) - vk)
                if sv > vh: sv = 0.0; lastv = n
            yp = yr; y = max(-cap, min(cap, yr))
            mode = 'VOLATILITY' if ((lastv is not None and n - lastv <= W) or sv >= qv * vh) else 'CHANGE'
            u = up + y - k; d = dn + y + k
            if u <= 0: up = 0.0; Rp = 0.0
            else: up = u; Rp += x
            if d >= 0: dn = 0.0; Rn = 0.0
            else: dn = d; Rn += x
            if up > h and Rp >= mm: out.append((i, 'LONG', mode)); up = 0.0; Rp = 0.0
            if dn < -h and -Rn >= mm: out.append((i, 'SHORT', mode)); dn = 0.0; Rn = 0.0
        return out
    z = rng.standard_t(4, 150000) / math.sqrt(2.0); z[40000:40600] *= 3.0; z[90000:90300] += 1.5; z[120000:120400] = z[120000:120400] * 2.0 + 2.0
    px = [100.0] + (100.0 * np.exp(np.cumsum(z * sig))).tolist()
    st = dict(T.PROD, k_drift=1.0, h_bar=7.0, y_cap=3.0, vol_k=0.75, vol_h=8.0, vol_window=180, scale='diff'); tr = T.make('V9', st)
    got = []
    for i, p in enumerate(px):
        for s_ in T.as_list(tr.update(20.0 * i, p), tr): got.append((i, s_[0], s_[1]))
    f = T.feeds(st); want = spec(px, 1.0, 7.0, 3.0, 0.75, 8.0, 180, f['warmup'], f['com'] / (f['com'] + 1.0), st['min_move'])
    ok('(57) the shipped V9 with FIX 1 + 2 + 3 (EWMA, warm-up, floor, cap, marks, difference scale) = the rule written again, alarm for alarm',
       got == want and len(want) >= 10 and {m for _, _, m in want} == {'CHANGE', 'VOLATILITY'}, f'{len(got)} vs {len(want)} alarms')

def test_c13_t_cdf():
    """c13: the t CDF without scipy (so the checks run where scipy is missing, e.g. the Mac VM)."""
    pts = [-30.0, -7.07, -4.2426, -1.0, 0.0, 0.5, 1.414, 3.0, 5.657, 50.0]
    try:
        from scipy.stats import t as _t
        want = {nu: [float(_t.cdf(x, nu)) for x in pts] for nu in (2, 4, 6)}; src = 'scipy'
    except ImportError:                                                     # nu 2 has a simple exact form: 1/2 + t / (2 sqrt(2 + t^2))
        want = {2: [0.5 + x / (2 * math.sqrt(2 + x * x)) for x in pts]}; src = 'the nu 2 formula'
    got_ok = all(max(abs(float(a) - b) for a, b in zip(TH.t_cdf(np.array(pts), nu), w)) < 1e-12 for nu, w in want.items())
    ok(f'(58) theory.t_cdf (closed form, even degrees) = {src} at 10 points, to 1e-12', got_ok)

def test_c15_guard():
    """c15 (EDGE1 08:47:16Z): every reader keeps its declared list AND the guard; the guard alone lets 2025 through."""
    import subprocess
    d = tempfile.mkdtemp(prefix='cusum_guard_'); g = os.path.join(d, 'GUARD.tsv')
    open(g, 'w').write('# test guard\nperiod_id\tstart_utc\tend_utc\tstatus\truled_by\tnote\n'
                       'ARCHIVE\t2022-01-01T00:00\t2025-07-01T00:00\tOPEN\tx\tx\nJUL_UNSEEN\t2026-07-06T00:00\t2026-07-20T00:00\tCLOSED\tx\tx\n'
                       'LEARN62\t2026-07-20T00:00\t2026-09-20T00:00\tOPEN\tx\tx\nFINAL\t2026-09-20T00:00\t2026-10-07T00:00\tCLOSED\tx\tx\n')
    per = GD.open_periods(g); decl = {('ETH', '2022-04'), ('ETH', '2026-07')}
    d25 = GD.month_start('2025-03'); d0725 = GD.month_start('2026-07') + 24 * 86400; d0710 = GD.month_start('2026-07') + 9 * 86400
    res = (GD.check_month('ETH', '2022-04', decl, per, 13), GD.day_open(per, d25), GD.check_month('ETH', '2025-03', decl, per, 13),
           GD.check_month('ETH', '2026-07', decl, per, 13), GD.check_day('ETH', d0725, {('ETH', d0725)}, per), GD.check_day('ETH', d0710, {('ETH', d0710)}, per))
    want = ('', True, 'REFUSED (not declared)', 'REFUSED (guard)', '', 'REFUSED (guard)')
    ok('(59) guard: a declared open month reads; 2025 passes the guard alone but is refused as not declared; a declared month reaching a closed day is refused; days alike', res == want, str(res))
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.join(d, 'out')
    p = subprocess.run([sys.executable, '-B', os.path.join(code, 'steps', 'step6_read_v2.py'), code, os.path.join(d, 'no_such_zip_folder'), g, out,
                        'ETH', '2025-03', 'BTC', '2026-07'], capture_output=True, text=True)
    files = sorted(os.listdir(out)) if os.path.isdir(out) else []
    ok('(60) the step 6 reader v2 refuses pairs outside its declared list and opens nothing (its zip folder does not exist and it does not fail)',
       p.returncode == 0 and p.stdout.count('REFUSED (not declared)') == 2 and files == ['MANIFEST_STEP6_READ.tsv'], (p.stdout + p.stderr).strip()[:200])

def _inline_func(script, name):
    """the source of one def from a step script, exec'd alone (the scripts run on import, so they are not imported)."""
    src = open(script).read(); i = src.index(f'def {name}('); j = src.find('\ndef ', i + 1); k = src.find('\nrows = ', i + 1)
    ends = [x for x in (j, k) if x > 0]; body = src[i:min(ends)] if ends else src[i:]
    ns = {'np': np}; exec(body, ns); return ns[name]

def test_c19_opportunity_and_simple_move():
    """c19 (the owner 12:15, 12:16, 12:28 Berlin): the money check's measure and the simple move alarm, each ONE definition (modules), and
    the inline copies in the real-data steps as they were run equal them."""
    from cusum import opportunity as OP, simple_move as SM
    ts = np.arange(0.0, 7200.0, 3.0); lp = np.zeros(len(ts))
    lp[(ts > 600) & (ts <= 900)] = 0.01; lp[(ts > 900) & (ts <= 1200)] = -0.02; lp[ts > 1200] = 0.0
    no = np.array([], float)
    a = OP.opportunity(ts, lp, no, no, 300.0, 3600)                       # entry 0 at 300 s: up 1% then down 2% inside the hour -> 2%
    b = OP.opportunity(ts, lp, no, no, 700.0, 300)                        # entry 0.01 at 700 s; window (700, 1000]: stays 0.01 then -0.02 -> 3%
    c = OP.opportunity(ts, lp, np.array([1000.0]), np.array([1100.0]), 700.0, 600)   # a gap inside the window -> CUT
    d = OP.opportunity(ts, lp, no, no, 7000.0, 3600)                      # the window passes the last close -> CUT
    e = OP.opportunity(ts, lp, no, no, 601.5, 9)                          # entry = the close at 600 (0.0), not the one at 603 (0.01)
    ok('(61) opportunity: the biggest move either way from the last close at or before t; CUT on a gap or the series end; money = it less 0.09%',
       abs(a - 0.02) < 1e-12 and abs(b - 0.03) < 1e-12 and c is None and d is None and abs(e - 0.01) < 1e-12 and abs(OP.money(ts, lp, no, no, 300.0, 3600) - 0.0191) < 1e-12,
       f'{a} {b} {c} {d} {e}')
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rng = np.random.default_rng(20261019); same = True; n = 0
    tsr = np.cumsum(rng.integers(1, 40, 3000)).astype(float); lpr = np.cumsum(rng.standard_normal(3000) * 1e-3)
    ga = np.array([5000.0, 30000.0]); gb = np.array([5060.0, 30100.0])
    for sc in ('stepR4_opportunity_v1.py', 'stepR5_bar_ladder_v1.py', 'stepR6_simple_move_v1.py', 'stepR7_recent5_v1.py', 'stepR8_learn62_v1.py', 'stepR9_confirm_v1.py'):
        f = _inline_func(os.path.join(code, 'steps', sc), 'opportunity')
        for t in rng.uniform(0, tsr[-1], 200):
            for H in (900, 1800, 3600):
                n += 1; same &= f(tsr, lpr, ga, gb, float(t), H) == OP.opportunity(tsr, lpr, ga, gb, float(t), H)
    ok('(62) the inline opportunity of steps RD4 to RD9 (as run) = cusum/opportunity.py on random paths with gaps', same and n == 3600, f'{n} cases')
    def fires(cls, path):
        m = cls(min_move=0.005); out = []; p = 100.0
        for i in range(200):
            if path == 'up' and 30 <= i < 40: p *= 1.001
            if path == 'down_up' and 30 <= i < 40: p *= 0.999
            if path == 'down_up' and 100 <= i < 110: p *= 1.001
            if path == 'crash' and 30 <= i < 150: p *= 0.999
            o = m.update(20.0 * i, p)
            if o: out.append((i, o[0][0]))
        return out
    got = {k: fires(SM.Move15, k) for k in ('up', 'down_up', 'crash')}
    ok('(63) simple move alarm on planted paths: a 0.6% ramp fires once (step 35, the 6th +0.1% step); down 1% then up 1%: SHORT 34, SHORT 39, LONG 105; a long crash fires every fresh 0.5%',
       got['up'] == [(35, 'LONG')] and got['down_up'] == [(34, 'SHORT'), (39, 'SHORT'), (105, 'LONG')] and len(got['crash']) == 24 and got['crash'][:3] == [(34, 'SHORT'), (39, 'SHORT'), (44, 'SHORT')],
       str({k: v[:4] for k, v in got.items()}))
    src = open(os.path.join(code, 'steps', 'stepR6_simple_move_v1.py')).read(); body = src[src.index('class Move15'):src.index("T.VARIANTS['MOVE15']")]
    ns = {'collections': __import__('collections'), 'math': math}; exec(body, ns); same = True
    for sd in range(20):
        g = np.random.default_rng(sd); p = 100 * np.exp(np.cumsum(g.standard_normal(3000) * 0.002))
        a_ = ns['Move15'](min_move=0.01); b_ = SM.Move15(min_move=0.01)
        same &= [a_.update(20.0 * i, float(x)) for i, x in enumerate(p)] == [b_.update(20.0 * i, float(x)) for i, x in enumerate(p)]
    ok('(64) the inline simple move alarm of step RD6 (as run) = cusum/simple_move.py, fire for fire on 20 random paths', same)

def test_c20_rd9_pin():
    """c20 (EDGE1 11:23:19Z): run RD9 refuses unless the code holds the files of the one CONFIRM read, sha16 for sha16."""
    import subprocess, shutil
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = tempfile.mkdtemp(prefix='cusum_pin_'); c2 = os.path.join(d, 'tool')
    shutil.copytree(code, c2, ignore=shutil.ignore_patterns('__pycache__', '*.tgz', 'frozen_*'))
    p1 = subprocess.run([sys.executable, '-B', os.path.join(code, 'cusum_check.py'), 'run', 'RD9', '--code', code, '--out', os.path.join(d, 'o1')], capture_output=True, text=True, env=dict(os.environ, CUSUM_PXCONFIRM=''))
    open(os.path.join(c2, 'cusum', 'trigger.py'), 'a').write('\n# a changed byte\n')
    p2 = subprocess.run([sys.executable, '-B', os.path.join(c2, 'cusum_check.py'), 'run', 'RD9', '--code', c2, '--out', os.path.join(d, 'o2')], capture_output=True, text=True)
    ok('(65) RD9 with the pinned code passes the pin (and then asks for its data); with one changed byte in trigger.py it is REFUSED and writes nothing',
       p1.returncode == 2 and 'needs: pxconfirm' in p1.stdout and p2.returncode == 3 and 'RD9 REFUSED' in p2.stdout and not os.path.exists(os.path.join(d, 'o2')),
       (p1.stdout + ' | ' + p2.stdout).strip()[:220])

def test_c21_r9b_profiles():
    """c20 dev: stepR9b_profiles prints the shown-only profiles only when it recomputes every R9_TABLE ratio and band exactly (66)."""
    import subprocess, ast, csv as _csv
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = tempfile.mkdtemp(prefix='cusum_r9b_')
    rng = np.random.default_rng(66); rows = []
    for s in ('B5F10', 'B7F30'):
        k = 0
        for di, day in enumerate(('2025-01-08', '2025-02-09', '2025-03-10', '2026-01-08', '2026-02-09', '2026-03-10')):
            for coin in ('ETH', 'SOL'):
                for j in range(3):
                    k += 1; fid = f'{s}_{coin}_{k:04d}'; mode = 'CHANGE' if j % 2 else 'VOLATILITY'
                    base = dict(setting=s, fire_id=fid, coin=coin, period=day[:7], unit=f'{coin}_{di}', mode=mode, fire_move_pct='0.5',
                                t_utc=f'{day} 1{j}:00:00')
                    rows.append(dict(base, kind='FIRE', **{c: f'{rng.uniform(0.2, 2.0) * (3 if di == 4 else 1):.4f}' for c in ('opp15_pct', 'opp30_pct', 'opp60_pct')}))
                    for kind in ('N1', 'N2'):
                        for _ in range(3):
                            rows.append(dict(base, kind=kind, **{c: f'{rng.uniform(0.1, 1.2):.4f}' for c in ('opp15_pct', 'opp30_pct', 'opp60_pct')}))
    H = ['setting', 'fire_id', 'kind', 'coin', 'period', 'unit', 'mode', 'fire_move_pct', 't_utc', 'opp15_pct', 'opp30_pct', 'opp60_pct']
    with open(os.path.join(d, 'R9_ROWS.tsv'), 'w') as f:
        f.write('\t'.join(H) + '\n')
        for r in rows: f.write('\t'.join(r[h] for h in H) + '\n')
    ns = {'np': np}; src = open(os.path.join(code, 'steps', 'stepR9_confirm_v1.py')).read()
    for node in ast.parse(src).body:
        if (isinstance(node, ast.FunctionDef) and node.name == 'ratio_band') or (isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', '') in ('DRAWS', 'BSEED')):
            exec(compile(ast.Module([node], []), 'r9', 'exec'), ns)
    def rt(rr, col, kind):
        fires = {r['fire_id'] for r in rr if r['kind'] == 'FIRE' and r[col] != ''}; has = {r['fire_id'] for r in rr if r['kind'] == kind and r[col] != ''}
        fu, nu = {}, {}
        for r in rr:
            if r[col] == '' or r['fire_id'] not in has or r['fire_id'] not in fires: continue
            dd = fu if r['kind'] == 'FIRE' else (nu if r['kind'] == kind else None)
            if dd is None: continue
            x = dd.setdefault(r['unit'], [0.0, 0]); x[0] += float(r[col]); x[1] += 1
        pt, bd = ns['ratio_band'](fu, nu, sorted(set(fu) | set(nu)))
        return [sum(1 for f_ in fires if f_ in has), round(pt, 3), f'[{bd[0]:.2f}, {bd[1]:.2f}]']
    T = ['setting', 'mode', 'window', 'fires_with_n1', 'ratio_vs_n1', 'ratio_vs_n1_95', 'fires_with_n2', 'ratio_vs_n2', 'ratio_vs_n2_95']; lines = []
    for s in ('B7F30', 'B5F10'):
        for mode in ('ALL', 'CHANGE', 'VOLATILITY'):
            for w, col in (('15 min', 'opp15_pct'), ('30 min', 'opp30_pct'), ('60 min', 'opp60_pct')):
                rr = [r for r in rows if r['setting'] == s and (mode == 'ALL' or r['mode'] == mode)]
                lines.append([s, mode, w] + rt(rr, col, 'N1') + rt(rr, col, 'N2'))
    def write_table(dd, ls):
        with open(os.path.join(dd, 'R9_TABLE.tsv'), 'w') as f:
            f.write('\t'.join(T) + '\n')
            for l_ in ls: f.write('\t'.join(map(str, l_)) + '\n')
    write_table(d, lines)
    p1 = subprocess.run([sys.executable, '-B', os.path.join(code, 'steps', 'stepR9b_profiles_v1.py'), code, d], capture_output=True, text=True)
    d2 = tempfile.mkdtemp(prefix='cusum_r9b_bad_'); shutil_rows = open(os.path.join(d, 'R9_ROWS.tsv')).read(); open(os.path.join(d2, 'R9_ROWS.tsv'), 'w').write(shutil_rows)
    bad = [list(l_) for l_ in lines]; bad[4][7] = round(bad[4][7] + 0.01, 3); write_table(d2, bad)
    p2 = subprocess.run([sys.executable, '-B', os.path.join(code, 'steps', 'stepR9b_profiles_v1.py'), code, d2], capture_output=True, text=True)
    prof = open(os.path.join(d, 'R9B_PROFILES.tsv')).read() if os.path.exists(os.path.join(d, 'R9B_PROFILES.tsv')) else ''
    ok('(66) the R9 profiles: self-check PASS on R9-computed ratios, the two best days named (2026-02-09 first), each year shown; one ratio off by 0.01: exit 3, nothing written',
       p1.returncode == 0 and 'SELF-CHECK PASS: 36' in p1.stdout and 'without 2026-02-09' in prof and 'year 2025' in prof and 'year 2026' in prof
       and p2.returncode == 3 and 'SELF-CHECK FAILED' in p2.stdout and not os.path.exists(os.path.join(d2, 'R9B_PROFILES.tsv')),
       (p1.stdout[:120] + ' | ' + p2.stdout[-120:]).strip())

def test_c21_r12v2_one_yardstick():
    """c21 dev: stepR12 v2 grades a setting against the BASE's baseline moments only; the setting's own N1 and N2 rows change nothing (67)."""
    import subprocess
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = tempfile.mkdtemp(prefix='cusum_r12v2_')
    rng = np.random.default_rng(67); H = ['setting', 'fire_id', 'kind', 'coin', 'period', 'unit', 'mode', 'fire_move_pct', 't_utc', 'opp15_pct', 'opp30_pct', 'opp60_pct']
    def write(path, cand_own):
        rows = []
        for di in range(6):
            for k in range(4):
                v = float(rng.uniform(0.3, 1.5))
                for s, add in (('BASE', 0.0), ('CAND', 0.2)):
                    fid = f'{s}_ETH_{di}_{k}'; base = dict(setting=s, fire_id=fid, coin='ETH', period='2026-08', unit=f'ETH_{20600 + di}', mode='CHANGE', fire_move_pct='0.5', t_utc=f'2026-08-0{di + 1} 1{k}:00:00')
                    rows.append(dict(base, kind='FIRE', opp15_pct=f'{v + add:.4f}', opp30_pct='', opp60_pct=''))
                    for kind in ('N1', 'N2'):
                        for j in range(3):
                            w = (0.4 + 0.1 * j + 0.05 * di) if s == 'BASE' else cand_own
                            rows.append(dict(base, kind=kind, opp15_pct=f'{w:.4f}', opp30_pct='', opp60_pct=''))
        with open(path, 'w') as f:
            f.write('\t'.join(H) + '\n')
            for r in rows: f.write('\t'.join(r[h] for h in H) + '\n')
        return rows
    rows = write(os.path.join(d, 'A.tsv'), 0.5); rng = np.random.default_rng(67); write(os.path.join(d, 'B.tsv'), 9.0)
    out = []
    for nm in ('A', 'B'):
        pr = subprocess.run([sys.executable, '-B', os.path.join(code, 'steps', 'stepR12_headtohead_v2.py'), os.path.join(d, f'{nm}.tsv'), 'BASE', 'CAND', '--baseline', 'N1', '--tries', '2', '--draws', '5000'], capture_output=True, text=True)
        out.append(pr.stdout.strip().splitlines()[-1].split('\t'))
    fb = [float(r['opp15_pct']) for r in rows if r['setting'] == 'BASE' and r['kind'] == 'FIRE']; fc = [float(r['opp15_pct']) for r in rows if r['setting'] == 'CAND' and r['kind'] == 'FIRE']
    bl = [float(r['opp15_pct']) for r in rows if r['setting'] == 'BASE' and r['kind'] == 'N1']
    want = (np.mean(fc) - np.mean(fb)) / np.mean(bl)
    ok('(67) one yardstick: CAND minus BASE on the BASE\'s N1 = (+0.2 per fire) / the base\'s N1 mean, PASS; CAND\'s own N1 rows (0.5 or 9.0) change nothing',
       out[0][10] == f'{want:+.3f}' and out[0][12] == 'PASS' and out[0] == out[1], f'{out[0][10]} want {want:+.3f}; {out[0][11]}')

def test_c21_r14_proof_periods_and_pin():
    """c21 dev: the proof read's periods are the signed days, and a broken or missing pin stops it before any price is read (68)."""
    import subprocess
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = tempfile.mkdtemp(prefix='cusum_r14_')
    st = os.path.join(code, 'steps', 'stepR14_proof_v1.py')
    p1 = subprocess.run([sys.executable, '-B', st, code, os.path.join(d, 'o1'), '--set', 'PROOF', '--pxall', d, '--list-periods'], capture_output=True, text=True)
    pin = os.path.join(d, 'PIN.tsv'); open(pin, 'w').write('cusum/trigger.py\t0000000000000000\n')
    p2 = subprocess.run([sys.executable, '-B', st, code, os.path.join(d, 'o2'), '--set', 'PROOF', '--pxall', d, '--pin', pin], capture_output=True, text=True)
    p3 = subprocess.run([sys.executable, '-B', st, code, os.path.join(d, 'o3'), '--set', 'PROOF', '--pxall', d], capture_output=True, text=True)
    ok('(68) R14 PROOF: 136 spans, 3,859 scored coin-days, 4,964 coin-days read; a broken pin: exit 2, PIN BROKEN, no output folder; no pin: refused',
       'periods 136 scored coin-days 3859 days read 4964' in p1.stdout and p2.returncode == 2 and 'PIN BROKEN' in p2.stdout and not os.path.exists(os.path.join(d, 'o2'))
       and p3.returncode != 0 and 'needs --pin' in (p3.stdout + p3.stderr) and not os.path.exists(os.path.join(d, 'o3')), p1.stdout.strip().splitlines()[-1])

def test_c21_r14b_gate3_lines():
    """c21 dev: stepR14b grades gate 3 only after rebuilding the TABLE's 15 min ratios exactly; one ratio off: exit 3, nothing written (69)."""
    import subprocess, ast
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = tempfile.mkdtemp(prefix='cusum_r14b_')
    rng = np.random.default_rng(69); rows = []; H = ['setting', 'fire_id', 'kind', 'coin', 'period', 'unit', 'mode', 'fire_move_pct', 't_utc', 'opp15_pct', 'opp30_pct', 'opp60_pct']
    for s, add in (('BASE', 0.0), ('F30', 0.15)):
        for di, day in enumerate(('2024-09-03', '2024-10-05', '2024-11-07', '2025-01-15', '2025-02-16', '2025-03-17')):
            for coin in ('ETH', 'SOL'):
                for j in range(3):
                    fid = f'{s}_{coin}_{di}_{j}'; base = dict(setting=s, fire_id=fid, coin=coin, period=day[:7], unit=f'{coin}_{20000 + di}', mode='CHANGE', fire_move_pct='0.5', t_utc=f'{day} 1{j}:00:00')
                    rows.append(dict(base, kind='FIRE', opp15_pct=f'{rng.uniform(0.8, 1.6) + add:.4f}', opp30_pct='', opp60_pct=''))
                    for kind, lo in (('N1', 0.2), ('N2', 0.4)):
                        for _ in range(4): rows.append(dict(base, kind=kind, opp15_pct=f'{rng.uniform(lo, lo + 0.6):.4f}', opp30_pct='', opp60_pct=''))
    rp = os.path.join(d, 'ROWS.tsv')
    with open(rp, 'w') as f:
        f.write('\t'.join(H) + '\n')
        for r in rows: f.write('\t'.join(r[h] for h in H) + '\n')
    ns = {'np': np}; src = open(os.path.join(code, 'steps', 'stepR14_proof_v1.py')).read()
    for node in ast.parse(src).body:
        if (isinstance(node, ast.FunctionDef) and node.name == 'ratio_band') or (isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', '') in ('DRAWS', 'BSEED')):
            exec(compile(ast.Module([node], []), 'r14', 'exec'), ns)
    def rt(rr, kind):
        fires = {r['fire_id'] for r in rr if r['kind'] == 'FIRE'}; has = {r['fire_id'] for r in rr if r['kind'] == kind}; fu, nu = {}, {}
        for r in rr:
            dd = fu if r['kind'] == 'FIRE' else (nu if r['kind'] == kind else None)
            if dd is None: continue
            x = dd.setdefault(r['unit'], [0.0, 0]); x[0] += float(r['opp15_pct']); x[1] += 1
        pt, bd = ns['ratio_band'](fu, nu, sorted(set(fu) | set(nu)))
        return [sum(1 for f_ in fires if f_ in has), round(pt, 3), f'[{bd[0]:.2f}, {bd[1]:.2f}]']
    T_ = ['setting', 'mode', 'window', 'fires_with_n1', 'ratio_vs_n1', 'ratio_vs_n1_95', 'fires_with_n2', 'ratio_vs_n2', 'ratio_vs_n2_95']
    lines = [[s, 'ALL', '15 min'] + rt([r for r in rows if r['setting'] == s], 'N1') + rt([r for r in rows if r['setting'] == s], 'N2') for s in ('BASE', 'F30')]
    def tab(path, ls):
        with open(path, 'w') as f:
            f.write('\t'.join(T_) + '\n')
            for l_ in ls: f.write('\t'.join(map(str, l_)) + '\n')
    tab(os.path.join(d, 'TABLE.tsv'), lines)
    open(os.path.join(d, 'NOISE.tsv'), 'w').write('setting\tshuffled_share_of_real\nBASE\t0.056\nF30\t0.050\n')
    st = os.path.join(code, 'steps', 'stepR14b_gate3_v1.py')
    p1 = subprocess.run([sys.executable, '-B', st, code, rp, os.path.join(d, 'TABLE.tsv'), os.path.join(d, 'NOISE.tsv'), os.path.join(d, 'out1'), '--tag', 'UNIT'], capture_output=True, text=True)
    bad = [list(l_) for l_ in lines]; bad[1][7] = round(bad[1][7] + 0.01, 3); tab(os.path.join(d, 'TABLE_BAD.tsv'), bad)
    p2 = subprocess.run([sys.executable, '-B', st, code, rp, os.path.join(d, 'TABLE_BAD.tsv'), os.path.join(d, 'NOISE.tsv'), os.path.join(d, 'out2'), '--tag', 'UNIT'], capture_output=True, text=True)
    ok('(69) R14b: self-check ok, every gate 3 line printed (noise, own N1, own N2, two head to heads, the battery), GATE 3 PASS on a clear +0.15 a fire; one ratio off by 0.01: exit 3, nothing written',
       p1.returncode == 0 and 'self-check ok' in p1.stdout and 'GATE 3 (lines 1 to 5)\tF30\t\t\tPASS' in p1.stdout and p1.stdout.count('head to head') == 2
       and p2.returncode == 3 and 'SELF-CHECK FAILED' in p2.stdout and not os.path.exists(os.path.join(d, 'out2', 'R14B_UNIT_GATE3.tsv')), p1.stdout[-160:].replace('\n', ' | '))

def test_c21_read_v6_declared_list():
    """c21 dev: the proof prices' reader keeps its declared list: CONFIRM's own days are never read again, a coin outside is refused (70)."""
    import subprocess
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = tempfile.mkdtemp(prefix='cusum_read6_')
    gp = os.path.join(d, 'P.tsv'); open(gp, 'w').write('period_id\tstart_utc\tend_utc\tstatus\truled_by\tnote\nALL\t2022-01-01T00:00\t2026-01-01T00:00\tOPEN\tunit\tunit\n')
    st = os.path.join(code, 'steps', 'step4_read_v6.py')
    p1 = subprocess.run([sys.executable, '-B', st, code, d, gp, os.path.join(d, 'o1'), 'ETH', '20250101-20250113'], capture_output=True, text=True)
    man = os.path.join(d, 'o1', 'MANIFEST_PROOF_READ_ETH_20250101-20250113.tsv')
    p2 = subprocess.run([sys.executable, '-B', st, code, d, gp, os.path.join(d, 'o2'), 'PEPE', '20240901-20240901'], capture_output=True, text=True)
    import datetime as _dt
    d0 = _dt.date(2024, 8, 24); days = [d0 + _dt.timedelta(days=k) for k in range((_dt.date(2025, 1, 1) - d0).days)] + [_dt.date(2025, m, x) for m in range(1, 8) for x in range(14, 30) if not (m == 2 and x == 29)]
    src = open(st).read()
    ok('(70) read v6: days 1 to 13 of Jan 2025 (CONFIRM) give an empty manifest, nothing read; PEPE refused; the declared list = 241 days (130 in 2024, 111 in 2025, no 29 Feb)',
       p1.returncode == 0 and os.path.exists(man) and open(man).read().count('\n') == 1 and p2.returncode != 0 and 'outside the declared list' in (p2.stdout + p2.stderr)
       and len(days) == 241 and 'if not (m == 2 and d == 29)' in src, f'rc {p1.returncode} {p2.returncode}')

def test_c21_signed_alarm():
    """c21: the signed alarm (the owner 17:42 Berlin) = gate 3's F30 exactly, as written in R14_PROOF_SUMMARY d58e833453bec44a; it differs
    from bar 5 in the floor only; the pinned files are c20's bytes (71)."""
    import hashlib
    from cusum import signed as SG
    f30 = {'cadence_s': 20, 'com_s': 7200, 'H_s': 600, 'max_age_s': 800, 'warmup_s': 800, 'm': 3.0, 'm_ign': 1.5, 'min_move': 0.003,
           'vol_floor': 1e-07, 'k_drift': 1.0, 'h_bar': 5.0, 'y_cap': 3.0, 'vol_k': 0.75, 'vol_h': 8.0, 'vol_window': 180, 'scale': 'diff'}
    code = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pins = {'trigger': '015b4bcb178ee1e7', 'driver': 'd87a75ea3e44da3f', 'random_times': '490aa62f7c9e4960', 'reader': '516c924662f648ee'}
    got = {k: hashlib.sha256(open(os.path.join(code, 'cusum', k + '.py'), 'rb').read()).hexdigest()[:16] for k in pins}
    diff = sorted(k for k in set(SG.ALARM) | set(SG.BAR5) if SG.ALARM.get(k) != SG.BAR5.get(k))
    ok('(71) signed alarm: ALARM = gate 3 F30 key for key; vs bar 5 only min_move differs (0.001 -> 0.003); variant V9; trigger, driver, random_times, reader = the pinned bytes',
       SG.ALARM == f30 and diff == ['min_move'] and SG.BAR5['min_move'] == 0.001 and SG.VARIANT == 'V9' and got == pins, f'{diff} {got}')

if __name__ == '__main__':
    for f in (test_v0_is_the_spec, test_chop_silent, test_ramp, test_jump_frozen_bar, test_slow_ramp_time_limit, test_calm_floor,
              test_textbook_same_when_swing_constant, test_both_sides_order, test_outcome, test_reader, test_driver_feed_rule, test_label_at, test_seconds_to_feeds, test_loop_equals_run_layer2, test_random_times_and_grade, test_v9_textbook, test_c6_tie_gap_flow, test_c9_theory_and_spec, test_c10_cap, test_c11_vol, test_c12_diff_scale, test_c13_t_cdf, test_c15_guard, test_c19_opportunity_and_simple_move, test_c20_rd9_pin, test_c21_r9b_profiles,
              test_c21_r12v2_one_yardstick, test_c21_r14_proof_periods_and_pin, test_c21_r14b_gate3_lines, test_c21_read_v6_declared_list,
              test_c21_signed_alarm):
        f()
    print('ALL PASS' if not FAILS else f'FAILED: {FAILS}'); sys.exit(1 if FAILS else 0)
