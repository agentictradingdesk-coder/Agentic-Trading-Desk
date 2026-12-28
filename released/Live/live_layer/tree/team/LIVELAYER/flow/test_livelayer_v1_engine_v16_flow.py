"""test_livelayer_v1_engine_v16_flow.py (BUILD1 for LIVE4, 23 Oct 2026): the flow block and the bands INSIDE engine v16, on the planted world
of test_livelayer_v1_flow_v1 (4 days, coins X, Y, Z), replayed by adapter (a) livelayer_v1_tardis_v2 in key mode (1 s ticks):
  V1 flow_store of D (B1 minute settings, B2 S01/S02/S03, B3 S01-S04: value, reason, stale) = the producers' day(D), every row
  V2 PRICE bins and A1 steps of v16 (flow and bands on) = v15 on the same replay (the additions change nothing else)
  V3 WARM: a checkpoint at 11:37 of D restored into a new engine, replayed on: flow_store of D = unbroken
  V4 a v15 checkpoint restored into v16: the flow block starts fresh (rows after the restore exist; no exception)
  V5 bands plumbing: with bands_root = the real lab_days, every A1 step and flow row carries a table day (the newest built PCT at or
     before the planted day) and NO_BAND for the planted coins (they are in no table; MARKET rows are banded from the real table);
     with bands_root = an empty folder: table day 0. The table is loaded at the engine start, never on a step (V6)
  V6 every advance() stays short: each step's own CPU under 1 s and the wall p99 under 0.1 s; the wall max printed beside (under
     taskpolicy -b a step can wait on the disk; the wall at live priority is checked by the real-feed smoke)
  MUTANT (--mutant load_on_lookup, livelayer_v1_band_v1): a band lookup that loads its table must FAIL V6
USE: python3 -B test_livelayer_v1_engine_v16_flow.py [--mutant load_on_lookup]"""
import os, pickle, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CODE = os.path.join(os.path.dirname(HERE), 'code'); sys.path.insert(0, CODE)
import test_livelayer_v1_flow_v1 as T

US, MIN, DAY = T.US, T.MIN, T.DAY
res = []


def ok(name, cond, txt):
    res.append(bool(cond)); print('%s %s %s' % (name, 'PASS' if cond else 'FAIL', txt), flush=True)


def engine(EN, start, **kw):
    cfg = dict(coins=T.COINS, start_us=start, alarms='none', a1_roster='coins', w_us={'trade': 2 * US, 'liq': 2 * US})
    cfg.update(kw)
    return EN.Engine(cfg)


def store_rows(e, D0):
    out = {}
    for name, seg in e.flow_store.get(D0, {}).items():
        for coin, x in seg.items():
            for i in range(len(x['t'])):
                v = x['v'][i]
                out[(name, coin, x['t'][i])] = (None if v != v else v, e.flow_names[x['why'][i]] or None, bool(x['st'][i]))
    return out


def main(mutant=None):
    t0 = time.time()
    if mutant:
        sys.path.insert(0, HERE); import livelayer_v1_band_v1 as BDM; BDM.MUTANT[mutant] = True
    tmp = tempfile.mkdtemp(prefix='b1e16_'); store, forr = T.world(tmp); packs = os.path.join(tmp, 'packs')
    os.environ['LIVELAYER_TARDIS_TRADES'] = 'trades_{symbol}_{date}.csv.gz'; os.environ['LIVELAYER_TARDIS_LIQ'] = 'liquidations_{symbol}_{date}.csv.gz'
    import livelayer_v1_tardis_v2 as TD, livelayer_v1_engine_v16 as E16, livelayer_v1_engine_v15 as E15, livelayer_v1_flow_v1 as FL
    coins = {c: (c + 'USDT', None) for c in T.COINS}; days = [T.D3, T.D2, T.D1, T.D]
    start = T.d0(T.D3); end = T.d0(T.D) + DAY + MIN; D0 = T.d0(T.D)
    e = engine(E16, start, flow=True, bands=True)
    adv = e.advance; steps = []; cpus = []

    def timed(now):
        a = time.perf_counter(); c0 = time.process_time(); r = adv(now); d = time.perf_counter() - a; steps.append(d); cpus.append(time.process_time() - c0)
        if d > 0.5:                                                         # named: wall vs this process's CPU (a stall shows wall >> cpu)
            print('  SLOW %.3f s wall, %.3f s cpu at %s' % (d, time.process_time() - c0, time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(now // US))), flush=True)
        return r
    e.advance = timed
    e = TD.Replay(tmp, coins, days, mode='key').run(e, start, end)
    live = store_rows(e, D0)
    P1, P2, P3 = FL.load_producers()
    ref = {}
    for g, mod, sids in (('B1', P1, [s for s in P1.COIN_S if s != 'S09'] + list(P1.MKT_S)), ('B2', P2, ['S01', 'S02', 'S03']), ('B3', P3, ['S01', 'S02', 'S03', 'S04'])):
        out, _ = mod.day(T.D, store=store, packs=packs, forensics=forr)
        for sid in sids:
            for coin, P, v, ka, stale, reason, flags in out[sid]:
                ref[('%s.%s' % (g, sid), coin, P)] = (None if v is None else float(v), reason, bool(stale))
    eq = sum(1 for k in ref if live.get(k) == ref[k]); bad = [k for k in ref if live.get(k) != ref[k]]
    ok('V1', eq == len(ref) and len(ref) > 50000, 'flow_store of D = producers: %d of %d rows' % (eq, len(ref)))
    for k in bad[:6]:
        print('  DIFF %s live %s ref %s' % (k, live.get(k), ref[k]))
    e15 = TD.Replay(tmp, coins, days, mode='key').run(engine(E15, start), start, end)
    same = list(e15.out.iter_px()) == list(e.out.iter_px()) and list(e15.out.iter_a1()) == list(e.out.iter_a1())
    ok('V2', same, 'PRICE bins and A1 steps of v16 (flow, bands on) = v15: %s' % same)
    cut = D0 + (11 * 3600 + 37 * 60) * US
    ea = TD.Replay(tmp, coins, days, mode='key').run(engine(E16, start, flow=True), start, cut)
    eb = engine(E16, start, flow=True); eb.restore(ea.checkpoint())
    eb = TD.Replay(tmp, coins, days, mode='key').run(eb, cut, end)
    lw = store_rows(eb, D0); full = store_rows(engine_run := e, D0)
    keys = [k for k in full if k[2] > cut + 5 * MIN]
    warm = all(lw.get(k) == full[k] for k in keys)
    ok('V3', warm and len(keys) > 10000, 'WARM restore at 11:37: %d later rows = unbroken %s' % (len(keys), warm))
    e15c = TD.Replay(tmp, coins, days, mode='key').run(engine(E15, start), start, cut)
    ec = engine(E16, start, flow=True); ec.restore(e15c.checkpoint())
    ec = TD.Replay(tmp, coins, days, mode='key').run(ec, cut, cut + 30 * MIN)
    n4 = sum(1 for k in store_rows(ec, D0) if k[2] > cut)
    ok('V4', ec.flow is not None and n4 > 0, 'v15 checkpoint into v16: block fresh, %d rows after the restore' % n4)
    bds = {bd for seg in e.a1_band.values() for x in seg.values() for bd in x['bd']}
    pf = {p for seg in e.flow_store.get(D0, {}).values() for coin, x in seg.items() if coin in T.COINS for p in x['p']}
    pm = {p for seg in e.flow_store.get(D0, {}).values() for coin, x in seg.items() if coin not in T.COINS for p in x['p']}
    bdf = {b for name, seg in e.flow_store.get(D0, {}).items() if not name.endswith('.coverage') for x in seg.values() for b in x['bd']}   # coverage rows: never banded
    eo = engine(E16, start, bands=True, bands_root=tempfile.mkdtemp(dir=tmp))
    eo = TD.Replay(tmp, coins, [T.D3], mode='key').run(eo, start, start + 600 * US)
    bdo = {bd for seg in eo.a1_band.values() for x in seg.values() for bd in x['bd']}
    ok('V5', e.bands is not None and bds and all(b > 0 for b in bds) and bdf and all(b > 0 for b in bdf) and pf == {-128} and bdo == {0},
       'real lab_days: A1 table days %s, flow table days %s; planted coins\' bands %s (no table); MARKET rows %d distinct bands (banded, real table); empty root: table day %s'
       % (sorted(bds)[:3], sorted(bdf)[:3], sorted(pf), len(pm), sorted(bdo)))
    s = sorted(steps); c = sorted(cpus)
    ok('V6', c[-1] < 1.0 and s[int(.99 * len(s))] < 0.1, 'advance() with flow on, 3 coins: its own CPU max %.3f s; wall p99 %.4f s, max %.3f s over %d steps '
       '(wall above CPU = waiting on the disk: this test runs under taskpolicy -b as the protocol asks; wall at live priority is the real-feed '
       'smoke\'s check)' % (c[-1], s[int(.99 * len(s))], s[-1], len(s)))
    print('temp root %s (kept; never removed by this test); %.0f s' % (tmp, time.time() - t0))
    print('E16FLOW ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    m = sys.argv[sys.argv.index('--mutant') + 1] if '--mutant' in sys.argv else None
    rc = main(m)
    if m:
        print('MUTANT %s %s' % (m, 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    sys.exit(rc)
