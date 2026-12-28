"""test_warm_v0_14.py (live_inputs V0_14, LIVE4 lane KIT2, 6 Nov 2026; tests FIRST: each fails on V0_13, receipt .twins/receipts/): the WARM
start of every process on the shared kit, design B (LIVE4 judge 22:4xZ). Planted data, seconds, no market data.
  W1 the kit is vendored at its pin (tree/live_kit_LIVE_LIVE_KIT_V1_0_1, every file equal to its RELEASE json 9172617d4da857be)
  W2 the sealed-part store: written once (a second write KEPT, bytes unchanged), read back equal, a TORN part read as absent and named
  W3 the start kind on the kit: Warm.step writes a slot the next start takes (with its lineage); COLD with no slot; WARM from a slot within 120 s; a TORN newest slot skipped and named, the older whole slot
     taken; a slot older than 120 s COLD; a planned stop note: WARM within 7,200 s; the lineage carried by a WARM start, new at a COLD start;
     the day clock rides in the slot (a seal due before the stop is still due after a WARM start: planted midnight)
  W4 C4's sealed hours and tail (ll_c4_parts_v1): restore(tail + hours) equals the held state, array by array and list by list, and every
     prod_C4_v1 setting equals the never-split twin for the next 30 minutes; also after a rebase (a roll); a missing hour part refused, a tail that does not add up and an hour part short of a block refused
  W5 each runner (main, coin, ctxm, flush) starts through ll_warm_v1.Warm, writes its slot by warm.step every loop, prints FIRST TICK with
     its kind and seconds, keeps its last minute in the slot and on a WARM start ticks the minute that ended while down (catch-up), uses the kit's day clock events, and holds no V0_13 own copy (ll_dayroll_v2, ll_state_v1, ll_ownday_v1)
  W6 main's seal child is the kit's SpawnTask on ll_ownday_v2 (whose writer is the kit's OwnDays); the planted export day seals to the SAME
     arrays as V0_13's writer
  W7 the context's sealed-day part (ll_ctx_live_v4.day_part): only caches of days before today and not of a today kind, no memory map;
     an entry that cannot be pickled left out and named (J20270399), a windows day given back to the live Source and a memory map kept as
     its file (J20270454: ctxm rebuilt them, WARM 62 s), a map outside this process's MM_DIR or any bad entry skipped and named, never
     raised (J20270522), the rest put back equal, only on the same day
  W9 (J20270411) a slot never holds an object of a class defined in the running script: a planted script whose make_state returns one has
     its slot refused and named 'MAIN CLASS IN SLOT', the next start is COLD (never a crash); with plain data the next start is WARM; main
     turns its Tails and A1Live's roster into plain data in the slot child (to_plain) and back after its classes exist (from_plain)
  W8 the guard is the kit's (ll_warm_v1.guard on settings/data/ROOTS.tsv = V0_13 FORBID): an OUTSIDE path refused with exit 2
  python3 -B test_warm_v0_14.py <home> <layer0 code>"""
import hashlib, json, os, pickle, re, subprocess, sys, tempfile, time
HOME, L0 = os.path.abspath(sys.argv[1]), sys.argv[2]
os.environ.setdefault('VOLAT_CODE', L0); sys.path[:0] = [os.path.join(HOME, 'code'), L0]
import numpy as np

def _mkdtemp(prefix='w14_', **kw):
    """a fresh scratch folder: under $LL_TEST_TMP when set (a machine whose temp disk is full or forbids deletes), else tempfile's"""
    b = os.environ.get('LL_TEST_TMP')
    if not b:
        return tempfile.mkdtemp(prefix=prefix)
    p = os.path.join(b, '%s%d_%d' % (prefix, os.getpid(), time.time_ns())); os.makedirs(p)
    return p

RES = []


def check(n, ok, line):
    RES.append(ok); print('%s %s: %s' % ('PASS' if ok else 'FAIL', n, line), flush=True)


def guarded(n, fn):
    try:
        fn()
    except Exception as e:
        check(n, False, 'raised %r' % (e,))


def W1():
    T = os.path.join(HOME, 'tree', 'live_kit_LIVE_LIVE_KIT_V1_0_1'); j = os.path.join(T, 'RELEASE_LIVE_LIVE_KIT_V1_0_1.json')
    pin = hashlib.sha256(open(j, 'rb').read()).hexdigest()[:16]; files = json.load(open(j))['files']; bad = []
    for d, _, fs in os.walk(T):
        for f in fs:
            p = os.path.join(d, f); r = os.path.relpath(p, T)
            if r != 'RELEASE_LIVE_LIVE_KIT_V1_0_1.json' and files.get(r) != hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]:
                bad.append(r)
    check('W1_kit_pinned', pin == '9172617d4da857be' and not bad and os.path.exists(os.path.join(T, 'code', 'lk_l4_slots.py')), 'json %s, files off the json %s' % (pin, bad))


def W2():
    import ll_parts_v1 as P
    d = _mkdtemp(); p = P.Parts(d); a = {'x': np.arange(5), 'w': ('', 1, 2)}
    r1 = p.put('hour', '2026110622', 'main', a); b1 = open(p.path('hour', '2026110622', 'main'), 'rb').read()
    r2 = p.put('hour', '2026110622', 'main', {'x': 0}); b2 = open(p.path('hour', '2026110622', 'main'), 'rb').read(); g = p.get('hour', '2026110622', 'main')
    p.put('day', '20261106', 'ctx', a); q = p.path('day', '20261106', 'ctx'); open(q, 'r+b').truncate(7); t = p.get('day', '20261106', 'ctx')
    check('W2_parts', r1 == 'WRITTEN' and r2 == 'KEPT' and b1 == b2 and (g['x'] == a['x']).all() and g['w'] == a['w'] and t is None and any('unreadable' in s for s in p.seen)
          and p.keys('hour', 'main') == ['2026110622'], 'first %s, second %s, torn read %s, seen %s' % (r1, r2, t, p.seen))


def W3():
    import ll_warm_v1 as W, lk_l4_dayclock as DCK
    say = []; d = _mkdtemp(); NS = 10 ** 9; t0 = 1794009600 * NS - 30 * NS        # 23:59:30Z
    w = W.Warm(d, 'main', 'V14 t', slot_s=0, log=say.append); st, i = w.start(t0); lin0 = w.lineage
    clk = DCK.DayClock('20261106'); ev = clk.events(1794009600 * 1_000_000)                # the roll at 00:00:00Z: the seal of 20261106 now pending
    w.slots.write(t0 + 1 * NS, lambda: dict(D='20261107', clock=clk, lineage=w.lineage, n=1), sync=True)
    w.slots.write(t0 + 2 * NS, lambda: dict(D='20261107', clock=clk, lineage=w.lineage, n=2), sync=True)
    w2 = W.Warm(d, 'main', 'V14 t', log=say.append); st2, i2 = w2.start(t0 + 60 * NS)
    seal = st2['clock'].events(1794009600 * 1_000_000 + 125 * 1_000_000) if st2 else None
    newest = max(w.slots.paths, key=lambda p: pickle.load(open(p, 'rb'))['wall_ns']); open(newest, 'r+b').truncate(11)
    w3 = W.Warm(d, 'main', 'V14 t', log=say.append); st3, i3 = w3.start(t0 + 61 * NS)
    w4 = W.Warm(d, 'main', 'V14 t', log=say.append); st4, i4 = w4.start(t0 + 200 * NS)
    os.makedirs(os.path.join(d, 'main', 'downtime'), exist_ok=True); import lk_l4_slots as SL
    SL.downtime_begin(os.path.join(d, 'main'), 'planted release', t0 + 3 * NS)
    w5 = W.Warm(d, 'main', 'V14 t', log=say.append); st5, i5 = w5.start(t0 + 3000 * NS)
    d2 = _mkdtemp(); ws = W.Warm(d2, 'coin', 'V14 t', slot_s=0, log=say.append); ws.start(t0); ws.next_ns = 0; wp = ws.step(t0 + 5 * NS, lambda: dict(D='20261107', k=7)); ws.stop()
    wn = W.Warm(d2, 'coin', 'V14 t', log=say.append); stn, inn = wn.start(t0 + 30 * NS); stepped = wp is not None and inn['kind'] == 'WARM' and stn['k'] == 7 and stn['lineage'] == ws.lineage
    ok = stepped and w5.planned == 7200 and w4.planned is None and (i['kind'] == 'COLD' and ev == ['roll'] and i2['kind'] == 'WARM' and st2['n'] == 2 and w2.lineage == lin0 and seal == ['seal'] and st2['clock'].prev == '20261106'
          and i3['kind'] == 'WARM' and st3['n'] == 1 and any('unreadable' in s for s in i3['seen'])
          and i4['kind'] == 'COLD' and w4.lineage != lin0 and i5['kind'] == 'WARM' and 'planned' in i5['why'])
    check('W3_start_kind', ok, 'step wrote a slot the next start took %s; cold %s; warm %s n=%s lineage kept %s; seal after the WARM start %s; torn newest -> %s n=%s seen %s; 200 s old -> %s; planned 3000 s -> %s (%s)' % (
        stepped, i['kind'], i2['kind'], st2 and st2['n'], w2.lineage == lin0, seal, i3['kind'], st3 and st3['n'], i3['seen'], i4['kind'], i5['kind'], i5['why']))


def W4():
    import prod_C4_v1 as C4, ll_c4_live_v2 as C4L, ll_c4_parts_v1 as C4P
    US = 1_000_000; MIN = 60 * US; H = 3600 * US; d0 = 1794009600 * US; S0 = d0 - 5 * H; rng = np.random.default_rng(11); n_q = 30 * 720
    qt = S0 + np.arange(n_q) * 5 * US + rng.integers(0, 4 * US, n_q); mid = 100000 + np.cumsum(rng.integers(-30, 31, n_q)); arr = qt + rng.integers(1000, 400000, n_q)
    hole = (qt >= S0 + 3 * H) & (qt < S0 + 3 * H + 200 * US); qt, mid, arr = qt[~hole], mid[~hole], arr[~hole]

    def pack(lo, hi):
        i = np.flatnonzero((qt >= lo) & (qt < hi))
        return {0: {'t': qt[i], 'arr': arr[i], 'bid_px': mid[i] - 5, 'ask_px': mid[i] + 5, 'bad': np.zeros(len(i), bool), 'meta': dict(pp=2, status='OK')}}
    coins = ['BTC', 'ETH']; c4 = {c: C4L.C4Coin(C4, S0, d0 - 86400 * US, 52 * 3600) for c in coins}; t = S0 + MIN; store = {}; res = []; rebased = 0
    sids = sorted(C4.SP)
    while t <= S0 + 29 * H:
        for c in coins:
            c4[c].minute(pack(t - 2 * MIN, t + 1))
        if t == S0 + 26 * H + 17 * MIN:                                    # a roll in the middle of an hour: the origin moves by whole minutes
            rebased = sum(c4[c].rebase(26 * 3600, d0) for c in coins)
        HB = t // H * H
        for Hh in range(min(c4[c].S0 for c in coins) // H * H, HB, H):
            if Hh not in store:
                x = C4P.c4_hour(c4, coins, Hh)
                if x is not None:
                    store[Hh] = x
        if t in (S0 + 7 * H + 23 * MIN, S0 + 26 * H + 41 * MIN, S0 + 28 * H + 59 * MIN):
            tail = pickle.loads(pickle.dumps(C4P.c4_tail(c4, coins, HB), protocol=4)); st = pickle.loads(pickle.dumps(store, protocol=4)); r = {}
            ok_r = C4P.c4_restore(r, coins, tail, HB, st.get, lambda s0: C4L.C4Coin(C4, s0, c4['BTC'].d0, 52 * 3600))
            same = ok_r and all(all(np.array_equal(getattr(c4[c], k), getattr(r[c], k)) for k in C4P.FIELDS + ('unk', 'taus')) and c4[c].E == r[c].E and c4[c].S0 == r[c].S0
                                and list(c4[c].bsum) == list(r[c].bsum) and list(c4[c].s60) == list(r[c].s60) and list(c4[c].bmax) == list(r[c].bmax) and list(c4[c].p60) == list(r[c].p60) for c in coins)
            diff = 0
            twin = {}
            for c in coins:                                                    # the never-split twin: a plain copy of the held object (not through ll_c4_parts_v1)
                x = c4[c]; y = C4L.C4Coin(C4, x.S0, x.d0, 52 * 3600)
                for k in C4P.FIELDS + ('unk',):
                    getattr(y, k)[:] = getattr(x, k)
                y.bsum[:] = x.bsum; y.s60[:] = x.s60; y.bmax[:] = x.bmax; y.p60[:] = x.p60; y.E = x.E; y.g.E = x.E; y.g.J = x.E // 60; y.g.cache = {}; twin[c] = y
            for _ in range(30):
                tt2 = t + (_ + 1) * MIN
                for c in coins:
                    p_ = pack(tt2 - 2 * MIN, tt2 + 1); twin[c].minute(p_); r[c].minute(p_)
                    diff += sum(twin[c].value(s) != r[c].value(s) for s in sids)
            miss = dict(store); miss.pop(sorted(miss)[len(miss) // 2]); r2 = {}
            r3 = {}; badt = dict(tail, BTC=dict(tail['BTC'], E=tail['BTC']['E'] + 60))                 # a tail that does not add up with the hours
            cut = pickle.loads(pickle.dumps(st, protocol=4)); h1 = sorted(cut)[-1]; cut[h1]['BTC']['bsum'] = cut[h1]['BTC']['bsum'][:-1]; cut[h1]['BTC']['pinc'] = cut[h1]['BTC']['pinc'][:-1]; r4 = {}   # an hour part short of one block
            refused = (not C4P.c4_restore(r2, coins, tail, HB, miss.get, lambda s0: C4L.C4Coin(C4, s0, c4['BTC'].d0, 52 * 3600)) and not C4P.c4_restore(r3, coins, badt, HB, st.get, lambda s0: C4L.C4Coin(C4, s0, c4['BTC'].d0, 52 * 3600))
                       and not C4P.c4_restore(r4, coins, tail, HB, cut.get, lambda s0: C4L.C4Coin(C4, s0, c4['BTC'].d0, 52 * 3600)))
            res.append((t, same, diff, refused, len(store)))
        t += MIN
    ok = rebased > 0 and len(res) == 3 and all(s and d == 0 and rf for _, s, d, rf, _ in res)
    check('W4_c4_parts', ok, 'rebased blocks %d; per split point (minute, equal state, differing values over 30 min, missing hour refused, hour parts): %s' % (rebased, [((a - S0) // MIN, b, c, d, e) for a, b, c, d, e in res]))


def W5():
    bad = []
    for proc, f in (('main', 'll_inputs_run_v5.py'), ('coin', 'll_coin_run_v6.py'), ('ctxm', 'll_ctxm_run_v6.py'), ('flush', 'll_flush_run_v4.py')):   # V0_14_1: the runners the .sh runs
        p = os.path.join(HOME, 'code', f)
        if not os.path.exists(p):
            bad.append('%s: no %s' % (proc, f)); continue
        s = open(p).read(); sh = open(os.path.join(HOME, 'live_inputs.sh')).read()
        for need in ("W.Warm(state_dir, '%s'" % proc, 'warm.step(time.time_ns(), make_state)', "FIRST TICK %s" % proc, 'clock.events(', 'def make_state(', "nextm = max(WST['lastu'] + MIN, now() // MIN * MIN)", 'lastu=', "print('READY %s" % proc):
            if need not in s:
                bad.append('%s lacks %r' % (proc, need))
        for old in ('ll_dayroll_v2', 'll_state_v1', 'll_ownday_v1', 'STT.', 'DR.Child', 'DR.DayClock'):
            if re.search(r'\b%s' % re.escape(old), s.split('"""', 2)[2]):
                bad.append('%s still uses %s' % (proc, old))
        if proc == 'main' and 'int(DEPTH_S) + warm.max_gap_s, warm.planned)' not in s:
            bad.append('main judges its depth slot without the start\'s planned limit (J20270522)')
        if 'code/%s' % f not in sh:
            bad.append('live_inputs.sh does not run %s' % f)
    check('W5_runners_warm', not bad, '; '.join(bad) or 'main, coin, ctxm, flush: Warm start, slot each loop, FIRST TICK named, kit day clock, no V0_13 own copy')


def W6():
    p = os.path.join(HOME, 'code', 'll_inputs_run_v4.py'); s = open(p).read() if os.path.exists(p) else ''
    import ll_ownday_v1 as OD1, ll_ownday_v2 as OD2
    d = _mkdtemp(); ex = os.path.join(d, 'export', 'day=20261105'); os.makedirs(ex); coins = ['BTC', 'ETH']; d0 = 1794268800 - 86400 * 3
    with open(os.path.join(ex, 'export_00.tsv'), 'w') as f:
        for k in range(0, 30):
            for c in coins:
                f.write('C13.S05\t%s\t%d\t0\t%s\t0\t\t\n' % (c, (1794268800 - 86400 * 2 + k * 60) * 1_000_000, 1.5 + k))
            f.write('D2.S04\tMARKET\t%d\t0\t%s\t0\t\t\n' % ((1794268800 - 86400 * 2 + k * 60) * 1_000_000, 0.25 * k))
    D_ = time.strftime('%Y%m%d', time.gmtime(1794268800 - 86400 * 2)); os.rename(ex, os.path.join(d, 'export', 'day=%s' % D_))
    a = OD1.seal(os.path.join(d, 'o1'), D_, (os.path.join(d, 'export'),), coins); b = OD2.seal(os.path.join(d, 'o2'), D_, (os.path.join(d, 'export'),), coins)
    za, zb = np.load(a), np.load(b); same = sorted(za.files) == sorted(zb.files) and all(np.array_equal(za[k], zb[k], equal_nan=za[k].dtype.kind == 'f') for k in za.files)
    again = OD2.seal(os.path.join(d, 'o2'), D_, (os.path.join(d, 'export'),), coins) == b
    cli = subprocess.run([sys.executable, '-B', os.path.join(HOME, 'code', 'll_ownday_v2.py'), 'seal', os.path.join(d, 'o3'), D_, os.path.join(HOME, 'settings', 'data', 'ROSTER_LIVE.tsv'), os.path.join(d, 'export')], capture_output=True, text=True)
    spawn = 'KC.SpawnTask(' in s and "ok_text='SEALED'" in s and 'll_ownday_v2' in s
    check('W6_seal_kit', same and again and spawn and cli.returncode == 0 and cli.stdout.startswith('SEALED %s' % D_), 'arrays equal to V0_13 writer %s, kept on a second seal %s, main seals by SpawnTask %s, CLI rc %s %r' % (same, again, spawn, cli.returncode, cli.stdout[:60]))


class _WDay(dict):                                                       # a windows day as the context producer makes it (ctxp_build_v1.WDay)
    pass


def W7():
    import ll_ctx_live_v4 as CL, types
    class S: pass
    Bm = types.SimpleNamespace(WDay=_WDay)
    ctx = S(); ctx.day = 20261107; ctx.B = Bm; ctx.src = S(); mmf = os.path.join(_mkdtemp(), 'a.npy'); np.save(mmf, np.arange(100000.0))      # 800 kB: copied as bytes it would show in the part's size
    wd = _WDay({'MID': np.load(mmf, mmap_mode='r'), 'pos': {'BTC': 0}}); wd.src, wd.d, wd._mm = ctx.src, 20261106, True    # .src is the live Source (a local class: never pickled whole)
    ctx.src.local = lambda: 0
    ctx.src.cache = {('w_day', 20261105): {'a': np.ones(3)}, ('w_day', 20261107): 1, ('w_res', 20261105): 2, ('pos', 20261106): np.load(mmf, mmap_mode='r'), 'plain': 3, ('x', 20261101, 20261106): 4,
                     ('w_day', 20261106): wd, ('local', 20261104): (lambda: 0)}                     # an entry that cannot be pickled: left out and named, the part still written
    ctx.pday = {20261106: (1, 2), 20261107: (3,)}; ctx.nof = {('nofile', 'C', 20261106): np.zeros(2), ('nofile', 'C', 20261107): 1}
    CL.MM_DIR = os.path.dirname(mmf)
    p = CL.day_part(ctx); raw = pickle.dumps(p, protocol=4); q = pickle.loads(raw); new = S(); new.day = 20261107; new.B = Bm; new.src = S(); new.src.cache = {}; new.pday = {}; new.nof = {}
    n = CL.put_day_part(new, q); other = S(); other.day = 20261108; other.B = Bm; other.src = S(); other.src.cache = {}; other.pday = {}; other.nof = {}
    w2 = new.src.cache.get(('w_day', 20261106)); m2 = new.src.cache.get(('pos', 20261106))
    CL.MM_DIR = _mkdtemp(); far = S(); far.day = 20261107; far.B = Bm; far.src = S(); far.src.cache = {}; far.pday = {}; far.nof = {}   # J20270522: a part made with another map folder
    try:
        nf = CL.put_day_part(far, q); far_ok = (('pos', 20261106) not in far.src.cache and ('w_day', 20261106) not in far.src.cache and far.src.cache.get(('x', 20261101, 20261106)) == 4
                                                and len(CL.PUT_SKIPPED) == 2 and all('MM_DIR' in x for x in CL.PUT_SKIPPED))
    except Exception as e:
        nf, far_ok = repr(e), False
    CL.MM_DIR = None
    wd_ok = isinstance(w2, _WDay) and w2.src is new.src and w2.d == 20261106 and w2._mm and isinstance(w2['MID'], np.memmap) and os.path.realpath(w2['MID'].filename or '/none') == os.path.realpath(mmf) and list(w2['MID'][:4]) == [0.0, 1.0, 2.0, 3.0]
    mm_ok = isinstance(m2, np.memmap) and os.path.realpath(m2.filename or '/none') == os.path.realpath(mmf) and list(m2[:4]) == [0.0, 1.0, 2.0, 3.0] and len(raw) < 20000                    # the maps travel as file names, not bytes
    ok = (sorted(map(str, p['cache'])) == sorted(map(str, [('w_day', 20261105), ('x', 20261101, 20261106), ('pos', 20261106), ('w_day', 20261106)])) and list(p['pday']) == [20261106] and len(p['nof']) == 1 and n == 4
          and CL.put_day_part(other, q) == 0 and not other.src.cache and len(p['skipped']) == 1 and 'local' in p['skipped'][0] and (new.src.cache[('w_day', 20261105)]['a'] == 1).all()
          and new.src.cache[('x', 20261101, 20261106)] == 4 and new.pday[20261106] == (1, 2) and wd_ok and mm_ok and far_ok)
    check('W7_ctx_day_part', ok, 'kept %s, pday %s, nof %d, put back %d, other day %s, skipped %s, windows day back on the live Source %s, maps as files %s (%d bytes), maps of another folder skipped and named %s (%s)' % (
        sorted(map(str, p['cache'])), list(p['pday']), len(p['nof']), n, other.src.cache, p.get('skipped'), wd_ok, mm_ok, len(raw), far_ok, nf))


def W8():
    r = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, %r); import ll_warm_v1 as W; W.guard(["${HOME_DIR}/volat_store/lab_days/day=1", "/tmp/x"], %r)' % (
        os.path.join(HOME, 'code'), os.path.join(HOME, 'settings', 'data', 'ROOTS.tsv'))], capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, %r); import ll_warm_v1 as W; W.guard(["/tmp/x"], %r); print("ADMITTED")' % (
        os.path.join(HOME, 'code'), os.path.join(HOME, 'settings', 'data', 'ROOTS.tsv'))], capture_output=True, text=True)
    sys.path.insert(0, os.path.join(HOME, 'code')); import ll_state_v1 as ST1
    rows = [l.split('\t')[1].rstrip('\n') for l in open(os.path.join(HOME, 'settings', 'data', 'ROOTS.tsv')) if l.startswith('OUTSIDE\t')]
    check('W8_guard_kit', r.returncode == 2 and 'OUTSIDE_PATH' in r.stderr and r2.returncode == 0 and 'ADMITTED' in r2.stdout and tuple(rows) == ST1.FORBID, 'refused rc %d %r; admitted rc %d; ROOTS = V0_13 FORBID %s' % (r.returncode, r.stderr[:90], r2.returncode, tuple(rows) == ST1.FORBID))


def W9():
    d = _mkdtemp(); code = os.path.join(HOME, 'code')
    prog = """import sys, time; sys.path.insert(0, %r); import ll_warm_v1 as W
class Mine: pass
w = W.Warm(%r, 'main', 'V14 t', slot_s=0, log=print); w.start(time.time_ns()); w.next_ns = 0
w.step(time.time_ns(), lambda: dict(D='20261107', x=Mine() if sys.argv[1] == 'bad' else 1)); w.stop(); print('COUNTS', w.slots.n)
""" % (code, d)
    f = os.path.join(d, 'planted_script.py'); open(f, 'w').write(prog)
    r1 = subprocess.run([sys.executable, '-B', f, 'bad'], capture_output=True, text=True)
    load = "import sys, time; sys.path.insert(0, %r); import ll_warm_v1 as W; st, i = W.Warm(%r, 'main', 'V14 t', log=lambda m: None).start(time.time_ns()); print('KIND', i['kind'])" % (code, d)
    k1 = subprocess.run([sys.executable, '-B', '-c', load], capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, '-B', f, 'good'], capture_output=True, text=True)
    k2 = subprocess.run([sys.executable, '-B', '-c', load], capture_output=True, text=True)
    s4 = open(os.path.join(HOME, 'code', 'll_inputs_run_v4.py')).read()
    static = 'st = to_plain({k: globals()[k] for k in STATE' in s4 and 'st = to_plain({k: globals()[k] for k in DSTATE})' in s4 and "from_plain(dict(WST['st']" in s4 and 'from_plain(dict(depth=' in s4
    import ast as _a, ll_warm_v1 as W                                   # main's to_plain / from_plain run on planted script classes
    tree = _a.parse(s4); fns = [n for n in tree.body if isinstance(n, _a.FunctionDef) and n.name in ('to_plain', 'from_plain')]
    tl = [n for n in tree.body if isinstance(n, _a.Assign) and any(getattr(t, 'id', '') == 'TAILS' for t in n.targets)]
    ns = {'__name__': '__main__'}
    exec(compile(_a.Module(body=tl + fns, type_ignores=[]), 'main_fns', 'exec'), ns)
    exec('class Tail:\n    def __init__(self, s):\n        self.s, self.parts, self.h = s, {}, "2026110700"\nclass RosterAll: pass\nclass A1: pass', ns)
    t = ns['Tail']('bookTicker'); t.parts = {'p1': 5}; a1 = ns['A1'](); a1.roster = ns['RosterAll']()
    plain = ns['to_plain']({'tb': t, 'td': ns['Tail']('depth'), 'a1': a1, 'live': {'x': 1}})
    left = W.main_classes({k: v for k, v in plain.items() if k != 'a1'}) + W.main_classes(vars(plain['a1']))
    back = ns['from_plain'](dict(plain)); behav = not left and type(back['tb']).__name__ == 'Tail' and back['tb'].parts == {'p1': 5} and back['tb'].s == 'bookTicker' and type(back['a1'].roster).__name__ == 'RosterAll'
    ok = 'MAIN CLASS IN SLOT' in r1.stdout and 'KIND COLD' in k1.stdout and 'KIND WARM' in k2.stdout and static and behav and not k1.stderr and not k2.stderr
    check('W9_no_main_class_in_slot', ok, 'planted __main__ class: %r, next start %r; plain: next start %r; main to_plain/from_plain wired %s, on planted classes %s (left %s)' % (
        [l for l in r1.stdout.splitlines() if 'MAIN' in l or 'COUNTS' in l][:2], k1.stdout.strip() or k1.stderr[-120:], k2.stdout.strip() or k2.stderr[-120:], static, behav, left))


for n, fn in (('W1', W1), ('W2', W2), ('W3', W3), ('W4', W4), ('W5', W5), ('W6', W6), ('W7', W7), ('W8', W8), ('W9', W9)):
    guarded(n, fn)
print('V0_14 WARM TESTS: %d of %d FAIL' % (RES.count(False), len(RES)), flush=True)
sys.exit(0 if all(RES) else 1)
