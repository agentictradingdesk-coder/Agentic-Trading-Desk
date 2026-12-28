"""test_make_price_past_v1.py (LAYERS, 22 Oct 2026) = BED's test_make_price_tardis_v5.py 1b84f466f6f857a5 on make_price_past_v1 with: T3 (D+1 absent: now
COMPLETE, a part), T8 (the reference v3 day_bins on the same world with the D+1 file emptied to its header), T10 (a bad row in the D+1 file is
never read: COMPLETE) and NEW T11 (a day-D trade sitting in the D+1 file is NOT in D's PRICE: the bins with and without it are equal).
BED's text follows.
test_make_price_tardis_v5.py (= v4 740a0393 on make_price_tardis_v5: the import line only.) test_make_price_tardis_v4.py (= v3 06574a16 on make_price_tardis_v4: the import line only.) test_make_price_tardis_v3.py (= v2 6ac8c3d3 on make_price_tardis_v3) test_make_price_tardis_v2.py (BED, 20 Oct 2026; kanban 6.17; = v1 fd2ae76b on make_price_tardis_v2, plus T8, T9): planted Tardis worlds only (v4's fixture shape), temp roots under the
scratch dir (left in place), seconds.
USE: python3 -B test_make_price_tardis_v1.py <maker dir> <e_px2 dir> <lab code dir> <lab3 code dir> <scratch dir>
T1 COMPLETE world: the PRICE part = v4's text path (px3s_tardis_day_v4 then lab/prices.read_px3s2) bit for bit, every coin, 8 fields;
   coins_missing = the NOT_LISTED coin; sources = each day-D raw file's sha16; exit 0; receipt says COMPLETE
T2 a coin's day-D file ABSENT: exit 3, no PRICE part, receipt INCOMPLETE
T3 a coin's D+1 file absent: NOT_READY, exit 3, no PRICE part
T4 a bad trade row: REFUSED, exit 4, no PRICE part
T5 a second run after COMPLETE: exit 5, nothing touched (no new receipt)
T6 the guard refuses: nothing read, nothing written (no receipt)
T7 dense day: 2,000 trades over the day for BTC: still bit for bit with v4's text path
T8 day_bins_lm = px3s_tardis_v3.day_bins on 60 random worlds (out of order, repeated and conflicting ids across files, zero amounts
   in and out of the window, day-D trades in the D-1 and D+1 files, no D-1 file, trades at exactly 00:00 of D and D+1 and 1 us before), chunk sizes 3, 7 and 500,000: every count, zero line
   and bin row equal
T9 a bad row OUTSIDE day D's window (in the D-1 file) is still REFUSED, as v3
T10 an empty amount OUTSIDE the window (in the D+1 file): REFUSED, as v3 (its NaN check)"""
import gzip, json, os, shutil, sys, tempfile
import numpy as np

MAKER, EPX2, LAB, LAB3, SCRATCH = sys.argv[1:6]
sys.path[:0] = [MAKER, EPX2, LAB3, LAB]
import make_price_past_v1 as MT
import px3s_tardis_v3 as T3
import px3s_tardis_day_v4 as V4
import px3s_tardis_v1 as T1
from lab import prices as LP
from lab3 import bins as BN

US = 1_000_000
HDR = 'exchange,symbol,timestamp,local_timestamp,id,side,price,amount'
D0, D1, D2 = '20260309', '20260310', '20260311'
FIELDS = ('te', 'tl', 'px', 'hi', 'lo', 'n', 'buy', 'sell')
res = []


class Open:
    def ask(self, *a):
        return True


class Shut:
    def ask(self, day, *a):
        raise LP.Refused('%s refused (planted)' % day)


def day(d):
    return '%s-%s-%s' % (d[:4], d[4:6], d[6:])


def world(tag, sol_d1=True, btc_d2=True, bad=False, dense=False):
    tmp = tempfile.mkdtemp(prefix='bedpt_%s_' % tag, dir=SCRATCH)
    TR = os.path.join(tmp, 'tardis'); TS = os.path.join(TR, 'binance-futures'); os.makedirs(TS)
    a = T1.day_s(D1) * US
    rng = np.random.default_rng(7)

    def put(sym, d, rows):
        with gzip.open(os.path.join(TS, 'trades_%s_%s.csv.gz' % (sym, day(d))), 'wt') as f:
            f.write(HDR + '\n')
            for i, (ts, s, px, qq) in enumerate(rows):
                f.write('binance-futures,%s,%d,%d,%d,%s,%s,%s\n' % (sym, ts, ts + 1000, 10_000 + i + (int(d) % 100) * 100_000, s, px, qq))
    for d in (D0, D1, D2):
        off = (T1.day_s(d) - T1.day_s(D1)) * US
        if dense and d == D1:
            ts = np.sort(rng.integers(0, 86_400_000_000, 2000)) + a + off
            rows = [(int(t), 'buy' if rng.random() < .5 else 'sell', '%.2f' % (100 + rng.normal()), '%.3f' % rng.uniform(.001, 5)) for t in ts]
        else:
            rows = [(a + off + 1_000, 'buy', '100.5', '1.0'), (a + off + 4_000_000, 'sell', '100.25', '2.0')]
        if bad and d == D1:
            rows.append((a + off + 9_000_000, 'sell', 'x', '1.0'))
        if d != D2 or btc_d2:
            put('BTCUSDT', d, rows)
        put('1000PEPEUSDT', d, [(a + off + 7_000, 'sell', '0.012345', '1000.0')])
        if d != D1 or sol_d1:
            put('SOLUSDT', d, [(a + off + 9_000, 'buy', '150.0', '1.0')])
    ro = os.path.join(tmp, 'ROSTER.csv')
    with open(ro, 'w') as f:
        f.write('# roster\nrank,coin,binance_symbol,onboard_date\n1,BTC,BTCUSDT,2019-09-08\n2,PEPE,1000PEPEUSDT,2023-05-05\n'
                '3,LIT,LITUSDT,2026-12-22\n4,SOL,SOLUSDT,2020-09-14\n')
    return tmp, TR, ro


def ok(name, fn):
    try:
        fn(); res.append(True); print('PASS', name, flush=True)
    except Exception as e:
        import traceback; traceback.print_exc()
        res.append(False); print('FAIL', name, '|', type(e).__name__, str(e)[:300], flush=True)


def run(tmp, TR, ro, guard=Open()):
    LD = os.path.join(tmp, 'lab_days'); RC = os.path.join(tmp, 'rec')
    return MT.make_day(TR, LD, RC, ro, D1, guard, 'bedtest'), LD, RC


def part_of(LD):
    d = os.path.join(LD, 'day=%s' % D1, 'PRICE', 'index.json')
    return json.load(open(d)) if os.path.exists(d) else None


def same_as_text(tmp, TR, ro, LD):
    out = os.path.join(tmp, 'v4out')
    assert V4.main(TR, out, ro, D1, LAB) == 0, 'v4 text path not COMPLETE'
    ix = part_of(LD); assert ix, 'no PRICE part'
    from lab3 import days as DY
    class Days(DY.Days):
        bins = BN.read_bins
    off, ar = Days(LD, 'check').bins(D1, ix['coins'])
    for i, c in enumerate(ix['coins']):
        x = LP.read_px3s2(os.path.join(out, 'px3s2', 'PX3S2_%s_%s.tsv.gz' % (c, D1)), D1)
        a, b = int(off[i]), int(off[i + 1])
        for k in FIELDS:
            got, want = ar[k][a:b], x[k].astype(ar[k].dtype)
            assert got.shape == want.shape and got.tobytes() == want.tobytes(), '%s %s differs from v4 text' % (c, k)
    return ix


def t1():
    tmp, TR, ro = world('t1')
    rc, LD, RC = run(tmp, TR, ro); assert rc == 0, rc
    ix = same_as_text(tmp, TR, ro, LD)
    assert ix['coins'] == ['BTC', 'PEPE', 'SOL'] and ix['coins_missing'] == ['LIT'], (ix['coins'], ix['coins_missing'])
    want = MT.sha16_file(os.path.join(TR, 'binance-futures', 'trades_BTCUSDT_%s.csv.gz' % day(D1)))
    assert ix['sources']['BTC'] == want, ix['sources']
    assert open(os.path.join(RC, 'PRICE_DAY_%s.tsv' % D1)).read().rstrip('\n').split('\n')[-1].startswith('COMPLETE')


def t2():
    tmp, TR, ro = world('t2', sol_d1=False)
    rc, LD, RC = run(tmp, TR, ro); assert rc == 3, rc
    assert part_of(LD) is None, 'a part was written on an INCOMPLETE day'
    assert open(os.path.join(RC, 'PRICE_DAY_%s.tsv' % D1)).read().rstrip('\n').split('\n')[-1].startswith('INCOMPLETE')


def t3():
    tmp, TR, ro = world('t3', btc_d2=False)
    rc, LD, RC = run(tmp, TR, ro); assert rc == 0, rc                          # past_v1: D+1 absent is no reason
    assert part_of(LD) is not None
    assert 'NOT_READY' not in open(os.path.join(RC, 'PRICE_DAY_%s.tsv' % D1)).read()


def t4():
    tmp, TR, ro = world('t4', bad=True)
    rc, LD, RC = run(tmp, TR, ro); assert rc == 4, rc
    assert part_of(LD) is None
    assert 'REFUSED' in open(os.path.join(RC, 'PRICE_DAY_%s.tsv' % D1)).read()


def t5():
    tmp, TR, ro = world('t5')
    rc, LD, RC = run(tmp, TR, ro); assert rc == 0
    n = len(os.listdir(RC)); sha = open(os.path.join(LD, 'day=%s' % D1, 'PRICE', 'index.json'), 'rb').read()
    rc, LD, RC = run(tmp, TR, ro); assert rc == 5, rc
    assert len(os.listdir(RC)) == n and open(os.path.join(LD, 'day=%s' % D1, 'PRICE', 'index.json'), 'rb').read() == sha


def t6():
    tmp, TR, ro = world('t6')
    try:
        run(tmp, TR, ro, Shut())
    except LP.Refused:
        pass
    else:
        raise AssertionError('the guard did not stop it')
    assert not os.path.exists(os.path.join(tmp, 'rec')) and not os.path.exists(os.path.join(tmp, 'lab_days'))


def t7():
    tmp, TR, ro = world('t7', dense=True)
    rc, LD, RC = run(tmp, TR, ro); assert rc == 0, rc
    ix = same_as_text(tmp, TR, ro, LD)
    assert ix['rows'] > 1000, ix['rows']



def rand_world(seed):
    r = np.random.default_rng(seed)
    tmp = tempfile.mkdtemp(prefix='bedpt8_', dir=SCRATCH)
    TS = os.path.join(tmp, 'binance-futures'); os.makedirs(TS)
    a = T1.day_s(D1) * US
    ids = iter(range(1, 10 ** 7))
    pool = []
    for d in (D0, D1, D2):
        if d == D0 and seed % 7 == 0:
            continue                                                          # no D-1 file
        off = (T1.day_s(d) - T1.day_s(D1)) * US
        n = int(r.integers(5, 80))
        ts = list(a + off + r.integers(-3600 * US, 86400 * US + 3600 * US, n)) + [a, a + 86400 * US, a - 1, a + 86400 * US - 1]   # the edges
        rows = []
        for t in ts:
            i = next(ids) if (not pool or r.random() > .15) else pool[int(r.integers(len(pool)))][0]
            px = '%.2f' % (100 + r.normal()); q = '0.0' if r.random() < .08 else '%.3f' % r.uniform(.001, 3)
            sd = 'buy' if r.random() < .5 else 'sell'
            if pool and r.random() < .1:                                      # an exact repeat of an earlier row
                i, t, sd, px, q = pool[int(r.integers(len(pool)))]
            rows.append((i, int(t), sd, px, q)); pool.append((i, int(t), sd, px, q))
        if r.random() < .5:
            rows.sort(key=lambda x: x[1])                                     # sometimes in order, sometimes not
        with gzip.open(os.path.join(TS, 'trades_BTCUSDT_%s.csv.gz' % day(d)), 'wt') as f:
            f.write(HDR + '\n')
            for i, t, sd, px, q in rows:
                f.write('binance-futures,BTCUSDT,%d,%d,%d,%s,%s,%s\n' % (t, t + 1000, i, sd, px, q))
    return TS


def t8():
    T3.use_roster({'BTC': 'BTCUSDT'})
    for seed in range(60):
        TS = rand_world(seed)
        p2 = os.path.join(TS, 'trades_BTCUSDT_%s.csv.gz' % day(D2))
        with gzip.open(p2, 'wt') as f:                                         # past_v1: the reference reads an empty D+1 file
            f.write(HDR + '\n')
        T3._CACHE.clear()
        want = T3.day_bins(TS, 'BTC', D1)
        for ch in (3, 7, 500_000):
            MT.CHUNK = ch
            got = MT.day_bins_lm(T3, TS, 'BTC', D1)
            for k in want:
                assert got.get(k) == want[k], 'seed %d chunk %d: %s %r vs v3 %r' % (seed, ch, k, str(got.get(k))[:80], str(want[k])[:80])
            assert set(got) == set(want), (sorted(got), sorted(want))
    MT.CHUNK = 500_000


def t9():
    tmp, TR, ro = world('t9')
    p = os.path.join(TR, 'binance-futures', 'trades_BTCUSDT_%s.csv.gz' % day(D0))
    body = gzip.open(p, 'rt').read() + 'binance-futures,BTCUSDT,1,2,3,buy,x,1.0\n'
    os.rename(p, p + '.was'); gzip.open(p, 'wt').write(body)
    rc, LD, RC = run(tmp, TR, ro); assert rc == 4, rc
    assert part_of(LD) is None and 'REFUSED' in open(os.path.join(RC, 'PRICE_DAY_%s.tsv' % D1)).read()



def t10():
    tmp, TR, ro = world('t10')
    p = os.path.join(TR, 'binance-futures', 'trades_BTCUSDT_%s.csv.gz' % day(D2))
    body = gzip.open(p, 'rt').read() + 'binance-futures,BTCUSDT,%d,%d,99999999,buy,100.0,\n' % (T1.day_s(D2) * US + 7200 * US, T1.day_s(D2) * US + 7200 * US)
    os.rename(p, p + '.was'); gzip.open(p, 'wt').write(body)
    rc, LD, RC = run(tmp, TR, ro); assert rc == 0, rc                          # past_v1: the D+1 file is never read
    assert part_of(LD) is not None and 'REFUSED' not in open(os.path.join(RC, 'PRICE_DAY_%s.tsv' % D1)).read()


def t11():
    T3.use_roster({'BTC': 'BTCUSDT'})
    TS = rand_world(3)
    p2 = os.path.join(TS, 'trades_BTCUSDT_%s.csv.gz' % day(D2))
    a = T1.day_s(D1) * US; t = a + 86400 * US - 500                            # a trade of day D 0.5 ms before midnight, received after it
    T3._CACHE.clear(); before = MT.day_bins_lm(T3, TS, 'BTC', D1)
    body = gzip.open(p2, 'rt').read() + 'binance-futures,BTCUSDT,%d,%d,98765432,buy,999.0,5.0\n' % (t, t + 1000)
    with gzip.open(p2, 'wt') as f:
        f.write(body)
    T3._CACHE.clear(); after = MT.day_bins_lm(T3, TS, 'BTC', D1)
    assert after['rows'] == before['rows'] and after['n_trades'] == before['n_trades'] and after['from_next'] == 0


for n, f in [('T1 COMPLETE: PRICE part = v4 text path bit for bit; LIT missing; sources = raw sha16', t1),
             ('T2 a day-D file ABSENT: exit 3, no part, INCOMPLETE', t2), ('T3 D+1 absent: COMPLETE, exit 0, a part (past_v1)', t3),
             ('T4 a bad trade row: REFUSED, exit 4, no part', t4), ('T5 run again after COMPLETE: exit 5, nothing touched', t5),
             ('T6 the guard refuses: nothing read or written', t6), ('T7 2,000 trades a day: still = v4 text path bit for bit', t7),
             ('T8 day_bins_lm = v3 day_bins with an empty D+1 file, 60 random worlds, chunks 3, 7, 500,000', t8),
             ('T9 a bad row outside the window (D-1 file): REFUSED as v3', t9),
             ('T10 a bad row in the D+1 file: never read, COMPLETE (past_v1)', t10),
             ('T11 a day-D trade in the D+1 file is NOT in D\'s PRICE (past_v1)', t11)]:
    ok(n, f)
print('TOTAL %d of %d PASS' % (sum(res), len(res)))
sys.exit(0 if res and all(res) else 1)
