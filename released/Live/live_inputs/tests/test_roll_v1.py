"""test_roll_v1.py (LIVE4, 6 Nov 2026; LIVE_CHANGE T4 step 7; V0_14 LIVE4_KIT2: R7 reads the runners live_inputs.sh runs and accepts the kit clock's events()): the V0_13 pieces on planted data, seconds, no market data.
  R1 DayClock (V0_14: the kit's lk_l4_dayclock): 'roll' once at the first moment of a new day, 'seal' once from 00:02Z, nothing else
  R2 Child (V0_14: the kit's lk_l4_child.ForkChild): an answer comes back without the loop waiting; a refused os.nice (nice 20) does not kill the child (LESSONS_LIVE4 9)
  R3 ll_ownday_v2 (V0_14; the kit's writer): seal of planted export rows -> load equals the parse; a sealed day is never rewritten; Past serves own rows after the seed
  R4 ll_roster_v1: the table's coins and symbols in prod_E2_v1.roster's shape, every day; a producer's roster() patched
  R5 ll_state_v1: WARM within 120 s of the last own minute tick, COLD after (and with none), every start marked; guard refuses an outside path
  R6 ll_ctx_live_v4.CtxLive.roll_day: yesterday is served from RAM after the roll (own-first), the new day is empty, caches of the old day go
  R7 the four runners: each asks the day clock before its ticks, has a roll(), and main's roll moves every day-held object
  R8 the settings given name no forbidden root (ll_state_v1.FORBID)
  python3 -B test_roll_v1.py <home> <settings>"""
import calendar, os, re, shutil, subprocess, sys, tempfile, time, types
HOME, SET = os.path.abspath(sys.argv[1]), sys.argv[2]
sys.path.insert(0, os.path.join(HOME, 'code'))
import numpy as np
import ll_warm_v1                                                    # V0_14: puts the vendored kit on the path
import lk_l4_dayclock as DR, lk_l4_child as KC, ll_ownday_v2 as OD, ll_roster_v1 as RO, ll_state_v1 as ST   # V0_14: R1 the kit's DayClock, R2 the kit's ForkChild, R3 ll_ownday_v2 (the runners' modules); R5 stays on V0_13's ll_state_v1 (kept for the way back; V0_14 start kinds: test_warm_v0_14 W3)
US = 1_000_000; MIN = 60 * US; RES = []



def _mkdtemp(prefix='w14_', **kw):
    """a fresh scratch folder: under $LL_TEST_TMP when set (a machine whose temp disk is full or forbids deletes), else tempfile's"""
    b = os.environ.get('LL_TEST_TMP')
    if not b:
        return tempfile.mkdtemp(prefix=prefix)
    p = os.path.join(b, '%s%d_%d' % (prefix, os.getpid(), time.time_ns())); os.makedirs(p)
    return p

def check(n, ok, line):
    RES.append(ok); print('%s %s: %s' % ('PASS' if ok else 'FAIL', n, line), flush=True)


def R1():
    c = DR.DayClock('20261106'); t0 = DR.d0_of('20261106'); got = []
    for s in range(23 * 3600 + 58 * 60, 24 * 3600 + 5 * 60, 30):
        w = c.due(t0 + s * US)
        if w: got.append((w, time.strftime('%H:%M:%S', time.gmtime(t0 / US + s))))
    check('R1_dayclock', got == [('roll', '00:00:00'), ('seal', '00:02:00')] and c.D == '20261107', str(got))


def R2():
    ch = KC.ForkChild(); orig = os.nice; os.nice = lambda n: (_ for _ in ()).throw(OSError(1, 'refused at nice 20'))
    try:
        ch.start(lambda: sum(range(10 ** 6)), 'sum')
        t = time.time(); r = None
        while r is None and time.time() - t < 20:
            r = ch.poll(); time.sleep(0.01) if r is None else None
    finally:
        os.nice = orig
    check('R2_child', r == ('ok', sum(range(10 ** 6))) and not ch.busy, 'answer %s, busy %s' % (r, ch.busy))


def planted_export(root, D, coins):
    d0 = DR.d0_of(D); os.makedirs(os.path.join(root, 'day=%s' % D))
    with open(os.path.join(root, 'day=%s' % D, 'export_00.tsv'), 'w') as f:
        for k in (0, 1, 59):
            for i, c in enumerate(coins):
                f.write('C1.S25\t%s\t%d\t%d\t%r\t0\t\t\n' % (c, d0 + k * MIN, d0 + k * MIN, 0.001 * (i + 1) * (k + 1)))
            f.write('E1.S05\tMARKET\t%d\t%d\t%r\t0\t\t\n' % (d0 + k * MIN, d0 + k * MIN, 5.0 + k))
            f.write('C1.S25\tBTC\t%d\t%d\tNaN\t0\t\tBOOK_HOLE\n' % (d0 + k * MIN + 5 * US, d0 + k * MIN))   # a 5 s stamp: not a minute row


def R3():
    tmp = _mkdtemp(prefix='t4_r3_'); coins = ['BTC', 'ETH']
    try:
        planted_export(os.path.join(tmp, 'exp'), '20261106', coins)
        p = OD.seal(os.path.join(tmp, 'own'), '20261106', (os.path.join(tmp, 'exp'),), coins); m1 = os.path.getmtime(p)
        v, e, rv, re_, n = OD.parse_day((os.path.join(tmp, 'exp'),), '20261106', coins); L = OD.load(os.path.join(tmp, 'own'), '20261106', coins)
        same = all(np.array_equal(v[c], L[0][c], equal_nan=True) and np.array_equal(e[c], L[1][c]) for c in v) and all(np.array_equal(rv[x], L[2][x], equal_nan=True) for x in rv)
        time.sleep(0.01); OD.seal(os.path.join(tmp, 'own'), '20261106', (os.path.join(tmp, 'exp'),), coins); kept = os.path.getmtime(p) == m1
        P = OD.Past(None, os.path.join(tmp, 'own'), (os.path.join(tmp, 'exp'),), coins, '20261105')
        a = P.coin('C1.S25', '20261106'); b = P.market('E1.S05', '20261106')
        ok = same and kept and n == 9 and a[1, 59] == 0.002 * 60 and b[1] == 6.0 and P.coin('C1.S25', '20261104') is None
        check('R3_ownday', ok, 'rows %d, load == parse %s, sealed day kept %s, own ETH 00:59 %r, E1.S05 00:01 %r' % (n, same, kept, a[1, 59], b[1]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def R4():
    tmp = _mkdtemp(prefix='t4_r4_'); p = os.path.join(tmp, 'R.tsv')
    try:
        open(p, 'w').write('# planted\ncoin\tbinance_symbol\nBTC\tBTCUSDT\nPEPE\t1000PEPEUSDT\n')
        g = RO.load(p); m = types.SimpleNamespace(roster=lambda D, f=None: None); RO.patch(p, m)
        ok = g[2] == [('BTC', 'BTCUSDT'), ('PEPE', '1000PEPEUSDT')] and m.roster('20261109', '/nowhere') == g and m.roster('20261231') == g
        check('R4_roster', ok, '%s; Monday 9 Nov and 31 Dec answered by the table' % g[2])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def R5():
    tmp = _mkdtemp(prefix='t4_r5_'); d = os.path.join(tmp, 'day=20261107'); os.makedirs(d); t = DR.d0_of('20261107') + 10 * MIN
    try:
        open(os.path.join(d, 'TICKS_00.tsv'), 'w').write('%d\tfeed\t1\t1\t1\n%d\tC1_fine\t1\t1\t1\n' % (t, t + 35 * US))
        w = ST.start_kind([d], t + 100 * US); c = ST.start_kind([d], t + 500 * US); p = ST.start_kind([d], t + 500 * US, note='release'); n = ST.start_kind([os.path.join(tmp, 'none')], t)
        mk = ST.mark(os.path.join(tmp, 'state'), 'main', c)
        r = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, %r); import ll_state_v1 as S; S.guard(["${HOME_DIR}/volat_store/lab_days/day=1"])' % os.path.join(HOME, 'code')], capture_output=True, text=True)
        ok = w['kind'] == 'WARM' and c['kind'] == 'COLD' and p['kind'] == 'WARM' and n['kind'] == 'COLD' and os.path.exists(mk) and r.returncode == 2 and 'REFUSED OUTSIDE_PATH' in r.stderr
        check('R5_state', ok, 'after 100 s %s, 500 s %s, 500 s planned %s, no ticks %s, mark written %s, guard rc %d' % (w['kind'], c['kind'], p['kind'], n['kind'], os.path.exists(mk), r.returncode))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def R6():
    import ll_ctx_live_v4 as CL
    import datetime
    add = lambda d, k: int((datetime.date(d // 10000, d // 100 % 100, d % 100) + datetime.timedelta(days=k)).strftime('%Y%m%d'))

    class Src:
        def __init__(s, rd, nb): s.rd, s.cache = rd, {}
        def roster(s, d): return None
        def coin(s, code, d, field='v'): return None
        def nofile(s, code, d): return None
        def row(s, code, row, d, uk): return None
        def roll(s, d): return np.zeros(1440), np.zeros(1440)
        def holes(s, d): return None
        def forget_before(s, d):
            for k in [k for k in s.cache if k[0] == 'w_day' and k[1] < add(d, -39)]: del s.cache[k]
    B = types.SimpleNamespace(Source=Src, day_add=add, FAMILIES={}, MR=None, market_hist=lambda src, d: {'d': d})
    K = types.SimpleNamespace(roll_all=lambda x: (np.zeros(1), np.zeros(1)))
    CL.MM_DIR = None; CL.OWN_ROOT = None; CL.SEED_LAST = '20261105'
    c = CL.CtxLive(B, K, types.SimpleNamespace(), None, None, '20261106', ['BTC', 'ETH'], ())
    c.mdays, c.mhist, c.mtoday = [20261005 + i for i in range(0)] + [20261006], [{'d': 20261006}], {'x': 1}
    c.put('E2.S02', 'ETH', 1439, 4.5); c.src.cache[('w_day', 20261106)] = 'partial'; c.src.cache[('w_day', 20261104)] = 'past'; c.src.cache[('w_res', 1)] = 1
    gone = c.roll_day(20261107); nm = c.roll_market(20261106)
    y = c.src.coin('E2.S02', 20261106); t = c.src.coin('E2.S02', 20261107)
    ok = (y[1, 1439] == 4.5 and np.isnan(t).all() and c.day == 20261107 and ('w_day', 20261106) not in c.src.cache and ('w_day', 20261104) in c.src.cache
          and ('w_res', 1) not in c.src.cache and c.mdays[-1] == 20261106 and c.mtoday is None and CL.TODAY[0] == '20261107')
    check('R6_ctx_roll_day', ok, 'yesterday ETH 23:59 from RAM %r, today empty %s, caches of the old day let go %d, market days end %s' % (y[1, 1439], np.isnan(t).all(), gone, c.mdays[-1:]))


def R7():
    bad = []
    sh = open(os.path.join(HOME, 'live_inputs.sh')).read(); runs = {k: re.search(r'code/(ll_%s_run_v\d+\.py)' % k, sh).group(1) for k in ('inputs', 'coin', 'ctxm', 'flush')}   # V0_14: the runners live_inputs.sh runs
    for f in runs.values():
        s = open(os.path.join(HOME, 'code', f)).read()
        if 'def roll(' not in s or not re.search(r'clock\.(due|events)\(', s): bad.append(f + ' no roll/clock')
        if '86_400_000_000) / 1e6)' in s: bad.append(f + ' day-end stop')
    s = open(os.path.join(HOME, 'code', runs['inputs'])).read()
    for w in ('.rebase(', 's05b = s05b[24:]', 'retx.val[:, :5760] = retx.val[:, 1440:]', 'ctx.roll_day(', 'ctx.roll_market(', 'del x._d[dd]', 'x.eng.d0', 'seal_missing(['):
        if w not in s: bad.append('main roll lacks ' + w)
    check('R7_runners_roll', not bad, '; '.join(bad) or 'four runners: clock and roll; main moves C4, E1, RETX, context, tickers, books, depth; seal at 00:02Z')


def R8():
    v = [l.rstrip('\n').split('=', 1)[1] for l in open(SET) if '=' in l and not l.startswith('#')]
    bad = [x for x in v if any(x.startswith(f) or (x.rstrip('/') + '/').startswith(f) for f in ST.FORBID)]
    check('R8_settings_no_outside', not bad, '%d values, outside %s' % (len(v), bad))


for t in (R1, R2, R3, R4, R5, R6, R7, R8):
    try:
        t()
    except Exception as e:
        check(t.__name__, False, 'ERROR %r' % e)
print('test_roll_v1: %d of %d PASS' % (sum(RES), len(RES)))
sys.exit(0 if all(RES) else 1)
