"""BUILD2 test_livelayer_v1_alarms_v4 (22 Oct 2026): unit tests of livelayer_v1_alarms_v4 (= v3 tests + U10 cards and windows), planted, seconds each. Each prints one line.
U1 C0 stream = c22 driver.run (batch) fire for fire on planted closes, sweeps called in irregular chunks; mutant: grid from the start.
U2 A01 + A02 stream = SCOUT's find / find_episode on the full arrays (3 seeds, NaN rows), both settings; A02.disagree = 0; the A01.S
   metric = sums60 on the full array by bytes; the find_episode call gate on = off; mutant: the fire chain off must differ.
U3 pins: a SCOUT file with one byte changed is refused (ImportError); a c22 file likewise.
U4 stale A1: a burst on stale steps never fires; the same burst clean fires A01 (and its A02 climax).
U5 stale C0 (LAB1 ruling 12:27:37Z): stale PRICE bins are never fed: C0 with bins 1,000-1,600 stale = driver.run on the closes
   WITHOUT those bins (fires and state), C0.skipped_stale = the stale bins with a close; all bins stale: 0 fires.
U6 restart: state() mid-episode -> a new module load() -> fires after = the uninterrupted run (A01, both A02 settings, C0).
U7 metrics: C0 sigma, S_up, S_dn, R_up, R_dn, warm; A01 S, bar, cover, refr_left; A02 f15, peak15, grown, quiet with episode id.
U9 require (LAB1 MUST 13:08:07Z): a live cfg with C0 off, or an A02 setting missing, is REFUSED; the full set starts.
U10 require, cards and windows (LAB1 MUST 14:25:07Z): a card file changed by one byte, or A01's refractory changed in the running code,
    is REFUSED; the true cards start.
U8 add_coin: a coin added at 04:00 has no bar until 90 pct of the last 6 h of sums are valid (= SCOUT find with NaN before 04:00).
Usage: python3 test_livelayer_v1_alarms_v1.py   (env LIVELAYER_SCOUT_ALARMS, LIVELAYER_C22; U1, U5 and the C0 part of U6 need c22)"""
import math, os, pickle, shutil, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import livelayer_v1_alarms_v4 as AL

US = AL.US; D21 = 1792540800 * US
assert D21 == (1792454400 + 86400) * US                   # 2026-10-21 00:00Z, computed, not typed (TEST2's lesson)
SET = {'main_G2_Q30': (2.0, 0.10, 6), 'card_G3_Q15': (3.0, 0.10, 3)}
RES = []


def line(name, ok, txt):
    RES.append(ok); print('%s %s %s' % (name, 'PASS' if ok else 'FAIL', txt), flush=True)


def c22_ok():
    return os.path.isdir(os.path.join(AL.C22_DIR, 'cusum'))


def module(coins=('X',), start=D21 + US, c22=True, **kw):
    cfg = dict(coins=list(coins), start_us=start, w_us={'trade': 250_000, 'liq': 250_000}, c22=AL.C22_DIR if (c22 and c22_ok()) else None)
    cfg.update(kw)
    return AL.AlarmModule(cfg)


# ---------------------------------------------------------------------------------------------------------------- planted
def closes(seed, hours=8, runs=10):
    rng = np.random.default_rng(seed); n = int(hours * 1200)
    te = D21 + 3 * US * np.arange(1, n + 1); keep = rng.random(n) < 0.85
    tl = te - rng.integers(1000, 2_999_000, n); tl -= tl % 1000
    r = rng.normal(0, 6e-5, n)
    for i0 in rng.integers(400, n - 200, runs):
        r[i0:i0 + 50] += rng.choice([-1, 1]) * 0.011 / 50
    px = 100 * np.exp(np.cumsum(r))
    return [(int(a), int(b), float(p)) for a, b, p, k in zip(te, tl, px, keep) if k]


def arrays(seed, n=12000, nb=30):
    rng = np.random.default_rng(seed)
    xl = rng.exponential(120.0, n) * (rng.random(n) < 0.3); xs = rng.exponential(120.0, n) * (rng.random(n) < 0.3)
    for k0 in rng.integers(4400, n - 800, nb):
        x = xl if rng.random() < 0.5 else xs; a = rng.uniform(1500, 30000)
        prof = np.array([0.1, 0.3, 0.6, 1.0, 2.0, 3.5, 4.0, 2.5, 1.0, 0.3])
        x[k0:k0 + 10] += a * prof * rng.uniform(0.5, 2.0)
        if rng.random() < 0.4:
            x[k0 + 14:k0 + 16] += a * rng.uniform(0.2, 1.5)
    xl[rng.integers(0, n, n // 240)] = np.nan; xs[rng.integers(0, n, n // 240)] = np.nan
    return xl, xs


def scout_fires(xl, xs, A01, A02):
    cl, cs = np.isfinite(xl), np.isfinite(xs); ons = A01.find(xl, cl, xs, cs, A01.LOOK)
    a01 = sorted((k, side) for k, side, *_ in ons); a02 = set()
    for forced, x, cc in ((1, xl, cl), (-1, xs, cs)):
        F15 = A02.f15(x, cc); F60 = A01.sums60(x, cc); ks = sorted(o[0] for o in ons if o[1] == forced)
        for j, k0 in enumerate(ks):
            ke = min(k0 + A02.CAP, ks[j + 1] if j + 1 < len(ks) else len(x), len(x))
            for t, (g, d, q) in SET.items():
                r = A02.find_episode(F15, F60, k0, ke, g=g, d=d, q=q)
                if r:
                    a02.add((t, r[0], forced, k0))
    return a01, a02


def stream_a(m, xl, xs, k0=0, stale=None, coin='X'):
    for i in range(len(xl)):
        k = k0 + i
        m.on_a1(coin, k, k * AL.A1_US, xl[i], xs[i], bool(stale[i]) if stale is not None else False, k * AL.A1_US, k * AL.A1_US, 1)
    f = m.fires()
    a01 = sorted((x['k'] - k0, x['forced']) for x in f if x['alarm'] == 'A01')
    a02 = {(x['setting'], x['k'] - k0, x['forced'], x['onset_k'] - k0) for x in f if x['alarm'] == 'A02'}
    return a01, a02


# ---------------------------------------------------------------------------------------------------------------- tests
def u1():
    if not c22_ok():
        return line('U1', False, 'no c22 at %s' % AL.C22_DIR)
    T, SG = AL.load_c22(); sys.path.insert(0, AL.C22_DIR); from cusum import driver as DRV
    out = []
    for seed, grid in ((1, 'mid'), (2, 'mid'), (1, 'start')):
        cl = closes(seed); start = D21 + 7 * US
        bat = DRV.run([c[1] / 1e6 for c in cl], [c[2] for c in cl], SG.VARIANT, dict(SG.ALARM), t0=D21 / 1e6, t1=D21 / 1e6 + 8 * 3600)
        m = module(start=start)
        if grid == 'start':                                 # mutant: the sweep grid from the start, not the UTC midnight
            for s in m.c0.values():
                s.t0 = start / 1e6
        rng = np.random.default_rng(seed + 9)
        for i, (te, tl, p) in enumerate(cl):
            m.on_price('X', te // AL.BIN_US, te, (tl, p, 1), False)
            if rng.random() < 0.3:
                m.sweep_c0(te, te)
        m.sweep_c0(D21 + 8 * 3600 * US, D21 + 8 * 3600 * US)
        got = [(f['as_of_us'], f['side']) for f in m.fires() if f['alarm'] == 'C0']
        want = [(int(round(t * 1e6)), 1 if s == 'LONG' else -1) for t, s, *_ in bat]
        out.append((seed, grid, len(want), got == want))
    ok = out[0][3] and out[1][3] and not out[2][3] and out[0][2] >= 5 and out[1][2] >= 5
    line('U1', ok, 'C0 stream = driver.run: seed 1 %d fires %s, seed 2 %d fires %s; mutant grid-from-start caught %s' % (
        out[0][2], out[0][3], out[1][2], out[1][3], not out[2][3]))


def u2():
    A01, A02 = AL.load_scout(); res = []; dis = 0
    for seed in (1, 2, 3):
        xl, xs = arrays(seed); s1, s2 = scout_fires(xl, xs, A01, A02)
        m = module(c22=False); g1, g2 = stream_a(m, xl, xs)
        dis += sum(1 for r in m.metrics() if r['code'] == 'A02.disagree')
        Sf = {1: A01.sums60(xl, np.isfinite(xl)), -1: A01.sums60(xs, np.isfinite(xs))}
        sb = sum(1 for r in m.metrics() if r['code'] == 'A01.S' and np.float64(r['v']).tobytes() != Sf[r['side']][r['k']].tobytes())
        res.append((seed, len(s1), g1 == s1, len(s2), g2 == s2, sb))
    xl, xs = arrays(2); m = module(c22=False); m.a['X'].gate_off = True; g_off = stream_a(m, xl, xs)
    m = module(c22=False); g_on = stream_a(m, xl, xs); gate_same = g_off == g_on and len(g_on[1]) >= 1
    old = A01.REFR
    try:                                                      # mutant: no fire chain across windows (refractory off in the stream)
        xl, xs = arrays(1); m = module(c22=False); A01.REFR = -1; g1m, _ = stream_a(m, xl, xs)
    finally:
        A01.REFR = old
    s1o, _ = scout_fires(xl, xs, A01, A02)
    caught = g1m != s1o
    ok = all(r[2] and r[4] and r[5] == 0 for r in res) and sum(r[1] for r in res) >= 12 and sum(r[3] for r in res) >= 6 and dis == 0
    line('U2', ok and caught and gate_same, 'A01/A02 stream = SCOUT find/find_episode: %s; A02.disagree %d; call gate on = off %s; mutant chain off caught %s' % (
        ', '.join('seed %d A01 %d %s A02 %d %s, S bytes differ %d' % r for r in res), dis, gate_same, caught))


def u3():
    tmp = tempfile.mkdtemp(prefix='b2u3_'); ok1 = ok2 = False
    try:
        for n in AL.PIN_SCOUT:
            shutil.copy(os.path.join(AL.SCOUT_DIR, n), tmp)
        with open(os.path.join(tmp, 'a01_onset_v2.py'), 'ab') as f:
            f.write(b'\n# one byte more\n')
        try:
            AL._pinned(tmp, AL.PIN_SCOUT)
        except ImportError:
            ok1 = True
        if c22_ok():
            t2 = os.path.join(tmp, 'c22', 'cusum'); shutil.copytree(os.path.join(AL.C22_DIR, 'cusum'), t2)
            with open(os.path.join(t2, 'signed.py'), 'ab') as f:
                f.write(b'\n')
            try:
                AL._pinned(t2, AL.PIN_C22)
            except ImportError:
                ok2 = True
        else:
            ok2 = None
    finally:
        pass                                                  # temp dir left in place: this seat never deletes
    line('U3', ok1 and ok2 is not False, 'changed SCOUT file refused %s; changed c22 file refused %s' % (ok1, ok2))


def burst_arrays(n=5200, at=4700):
    x = np.full(n, 50.0); y = np.full(n, 40.0)
    prof = [6000, 9000, 12000, 30000, 40000] + [0] * 15
    x[at:at + len(prof)] = prof
    return x, y


def u4():
    xl, xs = burst_arrays(); st = np.zeros(len(xl), bool); st[4690:4730] = True
    m1 = module(c22=False); a1, b1 = stream_a(m1, xl, xs)
    m2 = module(c22=False); a2, b2 = stream_a(m2, xl, xs, stale=st)
    ok = len(a1) == 1 and len(b1) >= 1 and not any(4690 <= k < 4730 + 12 for k, _ in a2) and not any(4690 <= k < 4800 for _, k, *_ in b2)
    line('U4', ok, 'fresh: A01 %d, A02 %d; stale over the burst: A01 %d, A02 %d (none from the stale steps)' % (len(a1), len(b1), len(a2), len(b2)))


def u5():
    if not c22_ok():
        return line('U5', False, 'no c22')
    T, SG = AL.load_c22(); sys.path.insert(0, AL.C22_DIR); from cusum import driver as DRV
    cl = closes(1); lo, hi = 1000, 1600
    st = [lo <= i < hi for i in range(len(cl))]; kept = [c for c, x in zip(cl, st) if not x]
    bat = DRV.run([c[1] / 1e6 for c in kept], [c[2] for c in kept], SG.VARIANT, dict(SG.ALARM), t0=D21 / 1e6, t1=D21 / 1e6 + 8 * 3600)
    want = [(int(round(t * 1e6)), 1 if s_ == 'LONG' else -1) for t, s_, *_ in bat]
    res = {}
    for mode in ('part', 'all'):
        m = module()
        for i, (te, tl, p) in enumerate(cl):
            m.on_price('X', te // AL.BIN_US, te, (tl, p, 1), st[i] if mode == 'part' else True)
            m.sweep_c0(te, te)
        m.sweep_c0(D21 + 8 * 3600 * US, D21 + 8 * 3600 * US)
        res[mode] = ([(f['as_of_us'], f['side']) for f in m.fires() if f['alarm'] == 'C0'], m.n_skipped,
                     sum(1 for r in m.metrics() if r['code'] == 'C0.skipped_stale'))
    ok = res['part'][0] == want and len(want) >= 5 and res['part'][1] == res['part'][2] == hi - lo and res['all'][0] == [] and res['all'][1] == len(cl)
    line('U5', ok, 'C0 with %d stale bins = driver.run without them: %d of %d fires equal %s; skipped %d (metrics %d); all stale: fires %d' % (
        hi - lo, len(set(res['part'][0]) & set(want)), len(want), res['part'][0] == want, res['part'][1], res['part'][2], len(res['all'][0])))


def u6():
    xl, xs = arrays(2); n = len(xl); cl = closes(3, hours=n * 5 / 3600 + 0.1) if c22_ok() else []
    k00 = D21 // AL.A1_US
    def run(m, lo, hi, ci):
        for i in range(lo, hi):
            k = k00 + i; tk = k * AL.A1_US
            while ci < len(cl) and cl[ci][0] <= tk:
                te, tl, p = cl[ci]; m.on_price('X', te // AL.BIN_US, te, (tl, p, 1), False); m.sweep_c0(te, te); ci += 1
            m.on_a1('X', k, tk, xl[i], xs[i], False, tk, tk, 1)
        return ci
    ref = module(start=D21); run(ref, 0, n, 0)
    ons = sorted(f['onset_k'] for f in ref.fires() if f['alarm'] == 'A02')
    cut = ons[len(ons) // 2] - k00 + 2                         # inside an A02 episode that fires after the cut
    tcut = (k00 + cut - 1) * AL.A1_US
    m = module(start=D21); ci = run(m, 0, cut, 0); blob = pickle.dumps(m.state())
    m2 = module(start=D21); m2.load(pickle.loads(blob)); run(m2, cut, n, ci)
    key = lambda f: (f['alarm'], f['setting'], f['side'], f['as_of_us'])
    want = {key(f) for f in ref.fires() if f['as_of_us'] > tcut}; got = {key(f) for f in m2.fires()}
    openep = [f for f in ref.fires() if f['alarm'] == 'A02' and f['as_of_us'] > tcut and f['onset_k'] * AL.A1_US <= tcut]
    kinds = sorted({k[0] for k in want})
    ok = got == want and len(want) >= 5 and 'A01' in kinds and 'A02' in kinds and len(openep) >= 1 and (not c22_ok() or 'C0' in kinds)
    line('U6', ok, 'fires after the cut: uninterrupted %d, restored equal %d, extra %d (%s; A02 from an episode open at the cut %d; state %d bytes)' % (
        len(want), len(got & want), len(got - want), ','.join(kinds), len(openep), len(blob)))


def u7():
    xl, xs = burst_arrays(); m = module(); stream_a(m, xl, xs)
    if c22_ok():
        for te, tl, p in closes(1, hours=1):
            m.on_price('X', te // AL.BIN_US, te, (tl, p, 1), False); m.sweep_c0(te, te)
    codes = {r['code'] for r in m.metrics()}
    c0 = [r for r in m.metrics() if r['code'] == 'C0']
    need = {'A01.S', 'A01.bar', 'A01.cover', 'A01.refr_left', 'A02.f15', 'A02.peak15', 'A02.grown', 'A02.quiet'} | ({'C0'} if c22_ok() else set())
    c0ok = not c22_ok() or (c0 and all(k in c0[-1] for k in ('sigma', 'S_up', 'S_dn', 'R_up', 'R_dn', 'warm')))
    epok = all('eid' in r for r in m.metrics() if r['code'].startswith('A02'))
    line('U7', need <= codes and c0ok and epok, 'metric codes %s; C0 fields %s; A02 rows carry the episode id %s' % (
        sorted(codes), sorted(c0[-1]) if c0 else None, epok))


def u8():
    A01, _ = AL.load_scout(); n = 7300; add = 2880                                  # 00:00 start, coin Z added at 04:00 (step 2880)
    x = np.full(n, 30.0); y = np.full(n, 25.0); x[3600:3605] = [60000] * 5; y[6840:6845] = [60000] * 5   # 05:00 and 09:30
    xl = x.copy(); xs = y.copy(); xl[:add] = np.nan; xs[:add] = np.nan
    ref = sorted((k, s) for k, s, *_ in A01.find(xl, np.isfinite(xl), xs, np.isfinite(xs), 0))
    m = module(coins=('X',), start=D21, c22=False); k0 = D21 // AL.A1_US + 1
    m.add_coin('Z', D21 + add * AL.A1_US - AL.A1_US)
    for i in range(add, n):
        k = k0 + i; m.on_a1('Z', k, k * AL.A1_US, x[i], y[i], False, 0, 0, 1)
    got = sorted((f['k'] - k0, f['forced']) for f in m.fires() if f['alarm'] == 'A01')
    line('U8', got == ref and len(ref) == 1 and ref[0][0] > 6400, 'Z added at 04:00: SCOUT %s, live %s' % (ref, got))


def u9():
    res = []
    for name, kw, want_ok in (('full', dict(require='live'), True), ('C0 off', dict(require='live', c22=False), False),
                              ('one A02 setting', dict(require='live', a02=(AL.A02_SETTINGS[0],)), False),
                              ('Q changed under its tag', dict(require='live', a02=(('card_G3_Q15', 3.0, 0.10, 30), AL.A02_SETTINGS[1])), False),
                              ('G changed under its tag', dict(require='live', a02=(AL.A02_SETTINGS[0], ('main_G2_Q30', 2.5, 0.10, 30))), False)):
        try:
            c22 = kw.pop('c22', True); module(c22=c22, **kw); ok = True; msg = 'started'
        except RuntimeError as e:
            ok = False; msg = str(e)[:60]
        res.append((name, ok == want_ok, msg))
    good = all(r[1] for r in res) and c22_ok()
    line('U9', good, '; '.join('%s: %s' % (r[0], r[2]) for r in res))


def u10():
    tmp = tempfile.mkdtemp(prefix='b2u10_'); res = []
    for fn in AL.CARD_FILES.values():
        shutil.copy(os.path.join(AL.CARDS_DIR, fn), tmp)
    try:
        module(require='live', cards=tmp); res.append(('true cards', True, 'started'))
    except RuntimeError as e:
        res.append(('true cards', False, str(e)[:80]))
    with open(os.path.join(tmp, AL.CARD_FILES['A02']), 'ab') as f:
        f.write(b'\n')
    try:
        module(require='live', cards=tmp); res.append(('A02 card changed', False, 'started'))
    except RuntimeError as e:
        res.append(('A02 card changed', 'A02 card' in str(e), str(e)[:70]))
    A01, _ = AL.load_scout(); old = A01.REFR
    try:
        A01.REFR = 179
        module(require='live'); res.append(('A01 refractory 179', False, 'started'))
    except RuntimeError as e:
        res.append(('A01 refractory 179', 'REFR' in str(e), str(e)[:70]))
    finally:
        A01.REFR = old
    line('U10', all(r[1] for r in res) and c22_ok(), '; '.join('%s: %s' % (r[0], r[2]) for r in res))


if __name__ == '__main__':
    print('pins: SCOUT %s, c22 %s' % (AL.SCOUT_DIR, AL.C22_DIR))
    for f in (u1, u2, u3, u4, u5, u6, u7, u8, u9, u10):
        try:
            f()
        except Exception as e:
            import traceback; traceback.print_exc(); line(f.__name__.upper(), False, 'raised %s: %s' % (type(e).__name__, e))
    print('UNITS %s %d of %d' % ('PASS' if all(RES) else 'FAIL', sum(RES), len(RES)))
    sys.exit(0 if all(RES) else 1)
