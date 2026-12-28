"""test_livelayer_v1_engine_v15_na.py (BUILD1, 23 Oct 2026): engine v15 drops the live feed's NA trade rows (price 0 AND amount 0, never in the
Tardis files). The planted world of test_livelayer_v1_ind_v1 replayed in key mode, and into EVERY trade batch the test adds NA rows (one per
coin every 7 minutes, as the live feed shows them):
  N1 v15 with NA rows: the indicator rows of D = prod_NAUTILUS_v4.day(D) (8,640 of 8,640)
  N2 v15 with NA rows: every PRICE bin and A1 step = engine v13 WITHOUT them (the NA rows change nothing anywhere)
  N3 the count na_trades_dropped = the NA rows fed
  N4 CONTROL: engine v14 fed the same NA rows differs from the producer (the test can see the fault)"""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CODE = os.path.join(os.path.dirname(HERE), 'code'); sys.path.insert(0, CODE)
import test_livelayer_v1_ind_v1 as T
import test_livelayer_v1_engine_v14_ind as E

US, MIN, DAY = T.US, T.MIN, T.DAY
res = []


def ok(name, cond, txt):
    res.append(bool(cond)); print('%s %s %s' % (name, 'PASS' if cond else 'FAIL', txt), flush=True)


def with_na(e, fed):
    f0 = e.feed

    def feed(stream, rows, wm):
        if stream == 'trade' and rows:
            lo = min(r['t_ex_us'] for r in rows)
            extra = []
            for c in ('X', 'Y'):
                for k in range(lo // MIN, rows[-1]['t_ex_us'] // MIN + 1):
                    t = k * MIN + 17 * US
                    if k % 7 == 0 and lo <= t <= max(r['t_ex_us'] for r in rows) and (c, t) not in fed:
                        fed.add((c, t)); extra.append(dict(coin=c, symbol=c + 'USDT', id=-(t // 1000), t_ex_us=t, t_recv_us=t + 120_000,
                                                          px=0.0, qty=0.0, buyer_maker=False))
            rows = sorted(rows + extra, key=lambda r: r['t_ex_us'])
        return f0(stream, rows, wm)
    e.feed = feed
    return e


def main():
    tmp = tempfile.mkdtemp(prefix='b1e15_'); store, forr = T.world(tmp); packs = os.path.join(tmp, 'packs')
    os.environ['LIVELAYER_TARDIS_TRADES'] = 'trades_{symbol}_{date}.csv.gz'; os.environ['LIVELAYER_TARDIS_LIQ'] = 'liquidations_{symbol}_{date}.csv.gz'
    import livelayer_v1_tardis_v2 as TD, livelayer_v1_engine_v15 as E15, livelayer_v1_engine_v14 as E14, livelayer_v1_engine_v13 as E13
    coins = {'X': ('XUSDT', None), 'Y': ('YUSDT', None)}; days = [T.D3, T.D2, T.D1, T.D]
    start = T.d0(T.D3); end = T.d0(T.D) + DAY; D0 = T.d0(T.D)
    fed = set()
    e = TD.Replay(tmp, coins, days, mode='key').run(with_na(E.engine(E15, start, ind=True), fed), start, end)
    out, man = e.ind.N.day(T.D, store=store, packs=packs, forensics=forr)
    ref = {}
    for s in ('S01', 'S02', 'S09'):
        for coin, P, v, ka, stale, reason, flags in out[s]:
            ref[(s, coin, P)] = (None if v is None else float(v), reason, bool(stale))
    live = E.ind_rows(e, D0)
    eq = sum(1 for k in ref if live.get(k) == ref[k])
    ok('N1', eq == len(ref) == 8640, 'v15 fed %d NA rows: indicator rows of D = the producer %d of %d' % (len(fed), eq, len(ref)))
    e13 = TD.Replay(tmp, coins, days, mode='key').run(E.engine(E13, start), start, end)
    same = list(e13.out.iter_px()) == list(e.out.iter_px()) and list(e13.out.iter_a1()) == list(e.out.iter_a1())
    ok('N2', same, 'PRICE bins and A1 steps of v15 with NA rows = v13 without them: %s' % same)
    ok('N3', e.counts.get('na_trades_dropped') == len(fed), 'na_trades_dropped %s = NA rows fed %d' % (e.counts.get('na_trades_dropped'), len(fed)))
    fed2 = set()
    e14 = TD.Replay(tmp, coins, days, mode='key').run(with_na(E.engine(E14, start, ind=True), fed2), start, end)
    l14 = E.ind_rows(e14, D0); eq14 = sum(1 for k in ref if l14.get(k) == ref[k])
    ok('N4', eq14 < len(ref), 'control: v14 fed the same NA rows: %d of %d equal (the fault is visible)' % (eq14, len(ref)))
    print('temp root %s (kept; never removed by this test)' % tmp)
    print('E15NA ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    sys.exit(main())
