"""test_livelayer_v1_engine_v14_ind.py (BUILD1, 23 Oct 2026): the indicators block INSIDE engine v14 (cfg ind=True), on the planted world of
test_livelayer_v1_ind_v1 (4 days, X and Y), replayed by adapter (a) livelayer_v1_tardis_v2 in key mode:
  E1 VALUES: the engine's ind_store of day D (S01, S02, S09 of every coin-minute: value as float, reason, stale) = prod_NAUTILUS_v4.day(D)
  E2 PRICE AND A1 UNCHANGED: the same replay through engine v13 gives every PRICE bin and A1 step of v14 (the hook adds, never changes)
  E3 WARM: a checkpoint at 11:37 of D restored into a new engine, replayed on: day D's indicator rows = uninterrupted
  E4 OLDER CHECKPOINT: a v13 checkpoint restored into v14 (cfg ind): the block starts fresh (late chains: S01 after 20 candles, S02
     after 600, S09 the next day), every value it gives = the producer's, the rest LIVE_WARMUP
  E5 PIN: cfg ind={'producer': <a changed copy>}: the engine starts, ind is off, ind_refused names the sha16; no exception
  E6 SEAL CATALOG: engine.blocks() carries NAUTILUS.S01, S02, S09 (CLOCK 60 s), so seal v9 can write them
  E7 SEAL v9: the part IND_LIVE read back by lab3 (CLOCK 60 s, C1 cells) = the engine's rows
  E8 NO BLOCK: an engine without it seals every part equal to seal v8 by sha16
USE: python3 -B test_livelayer_v1_engine_v14_ind.py"""
import os, pickle, shutil, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CODE = os.path.join(os.path.dirname(HERE), 'code'); sys.path.insert(0, CODE)
import test_livelayer_v1_ind_v1 as T

US, MIN, DAY = T.US, T.MIN, T.DAY
res = []


def ok(name, cond, txt):
    res.append(bool(cond)); print('%s %s %s' % (name, 'PASS' if cond else 'FAIL', txt), flush=True)


def engine(EN, start, **kw):
    cfg = dict(coins=['X', 'Y'], start_us=start, alarms='none', a1_roster='coins', w_us={'trade': 2 * US, 'liq': 2 * US})
    cfg.update(kw)
    return EN.Engine(cfg)


def ind_rows(e, D0):
    out = {}
    for c, x in e.ind_store.get(D0, {}).items():
        for i in range(len(x['P'])):
            P = x['P'][i] * MIN
            for j, s in enumerate(('S01', 'S02', 'S09')):
                v = x['v%d' % j][i]
                out[(s, c, P)] = (None if v != v else v, e_reason(x['why%d' % j][i]), bool(x['st%d' % j][i]))
    return out


def e_reason(i):
    import livelayer_v1_engine_v14 as EN
    return EN.IND_REASONS[i] or None


def main():
    t0 = time.time()
    tmp = tempfile.mkdtemp(prefix='b1e14_'); store, forr = T.world(tmp); packs = os.path.join(tmp, 'packs')
    os.environ['LIVELAYER_TARDIS_TRADES'] = 'trades_{symbol}_{date}.csv.gz'; os.environ['LIVELAYER_TARDIS_LIQ'] = 'liquidations_{symbol}_{date}.csv.gz'
    import livelayer_v1_tardis_v2 as TD, livelayer_v1_engine_v14 as EN, livelayer_v1_engine_v13 as E13
    coins = {'X': ('XUSDT', None), 'Y': ('YUSDT', None)}
    days = [T.D3, T.D2, T.D1, T.D]
    start = T.d0(T.D3); end = T.d0(T.D) + DAY; D0 = T.d0(T.D)
    e = TD.Replay(tmp, coins, days, mode='key').run(engine(EN, start, ind=True), start, end)
    live = ind_rows(e, D0)
    N = e.ind.N
    out, man = N.day(T.D, store=store, packs=packs, forensics=forr)
    ref = {}
    for s in ('S01', 'S02', 'S09'):
        for coin, P, v, ka, stale, reason, flags in out[s]:
            ref[(s, coin, P)] = (None if v is None else float(v), reason, bool(stale))
    keys = sorted(ref); eq = sum(1 for k in keys if live.get(k) == ref[k]); bad = [k for k in keys if live.get(k) != ref[k]]
    ok('E1', eq == len(keys) == 3 * 2 * 1440, 'engine ind_store of D = producer day(D): %d of %d' % (eq, len(keys)))
    for k in bad[:8]:
        print('  DIFF %s live %s ref %s' % (k, live.get(k), ref[k]))
    e13 = TD.Replay(tmp, coins, days, mode='key').run(engine(E13, start), start, end)
    same = list(e13.out.iter_px()) == list(e.out.iter_px()) and list(e13.out.iter_a1()) == list(e.out.iter_a1())
    ok('E2', same, 'PRICE bins and A1 steps of v14 = v13 on the same replay: %s (%d bins)' % (same, len(list(e.out.iter_px()))))
    cut = D0 + (11 * 3600 + 37 * 60) * US
    ea = TD.Replay(tmp, coins, days, mode='key').run(engine(EN, start, ind=True), start, cut)
    blob = ea.checkpoint(); eb = engine(EN, start, ind=True); eb.restore(blob)
    eb = TD.Replay(tmp, coins, days, mode='key').run(eb, cut, end)            # rows keyed from the cut on (the restored follower's part)
    lw = ind_rows(eb, D0)
    warm = all(lw.get(k) == live.get(k) for k in live)
    ok('E3', warm, 'WARM restore at 11:37 of D then replayed on: every indicator row of D = uninterrupted %s' % warm)
    e13c = TD.Replay(tmp, coins, days, mode='key').run(engine(E13, start), start, cut)
    ec = engine(EN, start, ind=True); ec.restore(e13c.checkpoint())
    ec = TD.Replay(tmp, coins, days, mode='key').run(ec, cut, end)
    lc = ind_rows(ec, D0)
    after = {k: v for k, v in lc.items() if k[2] > cut}
    valued = {k: v for k, v in after.items() if v[0] is not None}
    veq = all(v == ref[k] for k, v in valued.items())
    f02 = min((k[2] for k in valued if k[0] == 'S02' and k[1] == 'X'), default=None)
    f01 = min((k[2] for k in valued if k[0] == 'S01' and k[1] == 'X'), default=None)
    n09 = sum(1 for k in valued if k[0] == 'S09')
    empt = all(v[1] in ('LIVE_WARMUP', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT') for v in after.values() if v[0] is None)
    fresh = ec.ind is not None and veq and empt and n09 == 0 and f01 is not None and f01 - cut <= 25 * MIN and (f02 is None or f02 - cut >= 590 * MIN)
    ok('E4', fresh, 'v13 checkpoint into v14: block fresh at the restore (a late chain): %d valued rows after it, all = the producer %s; X first '
       'S01 +%s min, S02 +%s min, S09 none that day (%d); the rest LIVE_WARMUP or a candle reason %s' % (
           len(valued), veq, None if f01 is None else (f01 - cut) // MIN, None if f02 is None else (f02 - cut) // MIN, n09, empt))
    fake = os.path.join(tmp, 'prod_NAUTILUS_v4.py'); shutil.copy(N.__file__, fake)
    with open(fake, 'a') as f:
        f.write('\n# planted change\n')
    try:
        ef = engine(EN, start, ind={'producer': fake}); pin = ef.ind is None and 'REFUSED' in (ef.ind_refused or ''); why = ef.ind_refused
    except Exception as x:
        pin = False; why = 'raised %r' % x
    ok('E5', pin, 'a changed producer: engine up, block off: %s' % why)
    codes = {b['code']: b for b in e.blocks()}
    cat = all(codes.get(c, {}).get('kind') == 'CLOCK' and codes[c]['step_s'] == 60 for c in ('NAUTILUS.S01', 'NAUTILUS.S02', 'NAUTILUS.S09'))
    ok('E6', cat, 'blocks carry the three codes CLOCK 60 s: %s; state_size %s' % (cat, {k: v for k, v in e.state_size().items() if k.startswith('ind')}))
    # E7 SEAL v9: IND_LIVE read back by lab3 (C1: the cell at t = the latest row with as_of <= t and known_at <= t) = the store
    import livelayer_v1_seal_v9 as S9, livelayer_v1_seal_v8 as S8
    r7 = tempfile.mkdtemp(prefix='b1e14s_', dir=tmp); sh7 = e.seal(T.D, r7)
    W, BN, DY = S9.lab3(e.cfg); days = DY.Days(r7, 'check')
    good = True; nval = 0
    for j, code in enumerate(S9.IND_CODES):
        v = days.read(code, 'v', [int(T.D)], ['X', 'Y'])
        for ci, c in enumerate(('X', 'Y')):
            x = e.ind_store[D0][c]; rows = sorted((x['kn'][i], x['P'][i] * MIN, x['v%d' % j][i]) for i in range(len(x['P'])))
            for i in range(0, 1440, 7):
                t = D0 + i * MIN; best = None
                for kn, P, val in rows:
                    if kn <= t and P <= t and (best is None or P > best[0]):
                        best = (P, val)
                want = best[1] if best else float('nan')
                got = v[0, ci, i]
                nval += want == want
                good = good and ((want != want and got != got) or got == want)
    ok('E7', 'IND_LIVE' in sh7 and good and nval > 1000, 'parts %s; IND_LIVE cells = the row known by then: %s (%d valued cells checked)' % (sorted(sh7), good, nval))
    # E8 an engine without the block seals as seal v8 (every part sha16 equal)
    e0 = TD.Replay(tmp, coins, days_ := [T.D1, T.D], mode='key').run(engine(EN, T.d0(T.D1)), T.d0(T.D1), D0 + 3 * 3600 * US)
    ra = tempfile.mkdtemp(prefix='b1e14a_', dir=tmp); rb = tempfile.mkdtemp(prefix='b1e14b_', dir=tmp)
    sa = S9.seal_day(e0, T.D, ra); sb = S8.seal_day(e0, T.D, rb)
    ok('E8', sa == sb and 'IND_LIVE' not in sa, 'no block: seal v9 parts = seal v8 parts by sha16: %s (%s)' % (sa == sb, sorted(sa)))
    print('temp root %s (kept; never removed by this test); %.0f s' % (tmp, time.time() - t0))
    print('E14IND ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
