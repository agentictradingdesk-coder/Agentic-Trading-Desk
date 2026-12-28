"""test_livelayer_v1_flow_v1.py (BUILD1, 23 Oct 2026; README.md here, tests F1 to F8, written BEFORE the code). THE LIVE FLOW BLOCK = THE B1,
B2, B3 PRODUCERS on a planted Tardis world (temp folders): the block is fed every trade row of 4 days in RECEIVE order (the live order),
each minute end P computed once every row received by P + 2 s is in, the thin state from A1's Thin fed the same rows; the producers
prod_B1_v3, prod_B2_v1, prod_B3_v2 (sha16 checked) read the same files with day(D).
THE WORLD (D-3 .. D = 18..21 Oct 2026; coins X, Y, Z on the roster): trades of about 100 dollars every 3 s (X) and 4 s (Y, Z); WHALES
(a row of 30,000 dollars) every 7 minutes on X, a whale BLOCK (3 rows of one stamp, side and price, 10,000 dollars each) every 11 minutes
on X, three rows of one stamp and side at three prices (9,000 dollars each: three blocks) every 13 minutes, a 24,999 and a 25,000 dollar
row every 17 minutes; a 3 min hole on X each day; a 12 min thin stretch on X on D; an amount 0 row (BAD_INPUT); a repeated id; rows received 70 s late;
Z one-sided (90 pct taker buys) for the B2 market share; a 30,000 dollar whale stamped 10 s before 13:00 received 1 ms after it.
TESTS: F1 B1 = day(D) (S01-S08 at minute ends, S09 at its 5 s steps, S10-S19 market), F2 B2 = day(D) (S01, S02, S03), F3 B3 = day(D)
(S01-S04): value, reason, stale, flags of every row; F4 prefix: every row received after 13:00:30 cut changes no row at or before 13:00,
and the 13:00 whale received late is in no 13:00 value; F5 WARM restart (state() pickled at 11:37 and loaded) = unbroken; F7 cost
(minute() mean per coin); F8 mutants (--all): no_received_by, whale_24999, block_stamp_only, thin_ignored: each fails F1-F3.
F6 (bands) is in test_livelayer_v1_band_v1.py.
USE: python3 -B test_livelayer_v1_flow_v1.py [--all | --mutant <name>]"""
import gzip, os, pickle, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LL = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LL, 'code'))
import numpy as np

US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US
D3, D2, D1, D = '20261018', '20261019', '20261020', '20261021'
W_LIVE = 2 * US
COINS = ['X', 'Y', 'Z']
res = []


def ok(name, cond, txt):
    res.append(bool(cond)); print('%s %s %s' % (name, 'PASS' if cond else 'FAIL', txt), flush=True)


def d0(d):
    import datetime
    return int(datetime.datetime(int(d[:4]), int(d[4:6]), int(d[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def iso(d):
    return '%s-%s-%s' % (d[:4], d[4:6], d[6:])


def world(tmp):
    store = os.path.join(tmp, 'binance-futures'); os.makedirs(store)
    rng = np.random.default_rng(53); H = 'exchange,symbol,timestamp,local_timestamp,id,side,price,amount\n'
    tid = [1]

    def row(sym, t, recv, px, am, side, i=None):
        if i is None:
            i = tid[0]; tid[0] += 1
        return (recv, 'binance-futures,%s,%d,%d,%d,%s,%s,%s\n' % (sym, t, recv, i, side, px, am))

    def trades(sym, d, every_s, buy_share=0.5, holes=(), thin=(), extra=(), whales=False):
        a = d0(d); out = []; t = a + int(rng.integers(0, every_s * US)); p = 100.0; k = 0
        while t < a + DAY:
            if not any(h0 <= t < h1 for h0, h1 in holes) and (not any(h0 <= t < h1 for h0, h1 in thin) or rng.random() < 0.1):
                p = max(1.0, p + rng.normal() * 0.05)
                recv = t + (70 * US if rng.random() < 0.002 else int(rng.integers(5_000, 900_000)))
                side = 'buy' if rng.random() < buy_share else 'sell'
                out.append(row(sym, t, recv, '%.4f' % p, '%.3f' % rng.exponential(1) + '1', side))
            t += int(rng.exponential(every_s) * US) + 1000
        if whales:
            for m in range(7, 1440, 7):
                t = a + m * MIN + 23 * US
                out.append(row(sym, t, t + 80_000, '100.0000', '300.0000', 'buy' if m % 2 else 'sell'))
            for m in range(11, 1440, 11):
                t = a + m * MIN + 41 * US; s = 'sell' if m % 3 else 'buy'
                for j in range(3):
                    out.append(row(sym, t, t + 60_000 + j, '100.5000', '99.5025', s))
            for m in range(5, 1440, 13):                                 # one stamp and side, three prices: three blocks of 9,000 dollars
                t = a + m * MIN + 17 * US; s = 'buy' if m % 2 else 'sell'
                for j, pz in enumerate(('100.5000', '100.6000', '100.7000')):
                    out.append(row(sym, t, t + 70_000 + j, pz, '%.4f' % (9000 / float(pz)), s))
            for m in range(3, 1440, 17):                                 # 24,999 dollars (not a whale) and 25,000 (a whale)
                t = a + m * MIN + 29 * US
                out.append(row(sym, t, t + 50_000, '100.0000', '249.9900', 'buy'))
                out.append(row(sym, t + 3 * US, t + 3 * US + 50_000, '100.0000', '250.0000', 'sell'))
        out.extend(extra)
        out.sort(key=lambda x: x[0])
        with gzip.open(os.path.join(store, 'trades_%s_%s.csv.gz' % (sym, iso(d))), 'wt') as f:
            f.write(H); f.writelines(r for _, r in out)

    for d in (D3, D2, D1, D):
        b = d0(d); ex = []; thin = ()
        if d == D:
            thin = ((b + 14 * 3600 * US, b + (14 * 3600 + 720) * US),)
            t = b + 12 * 3600 * US + 2_500_000
            ex.append(row('XUSDT', t, t + 100_000, '100.0000', '0', 'buy'))                                   # BAD_INPUT
            t = b + 15 * 3600 * US + 7_000_000; i = tid[0]; tid[0] += 1
            ex += [row('XUSDT', t, t + 50_000, '101.2345', '1.5000', 'buy', i), row('XUSDT', t, t + 50_001, '101.2345', '1.5000', 'buy', i)]
            t = b + 13 * 3600 * US - 10 * US
            ex.append(row('XUSDT', t, b + 13 * 3600 * US + 1000, '100.0000', '300.0000', 'buy'))              # a whale received 1 ms late
        elif d == D1:
            thin = ((b + (23 * 3600 + 3120) * US, b + DAY),)
        trades('XUSDT', d, 3, holes=((b + 5 * 3600 * US, b + (5 * 3600 + 180) * US),), thin=thin, extra=ex, whales=True)
        trades('YUSDT', d, 4)
        trades('ZUSDT', d, 4, buy_share=0.9)
    fr = os.path.join(tmp, 'for', 'knowledge', 'roster'); os.makedirs(fr)
    for m in ('20261012', '20261019'):
        with open(os.path.join(fr, 'ROSTER_%s.csv' % m), 'w') as f:
            f.write('coin,binance_symbol\nX,XUSDT\nY,YUSDT\nZ,ZUSDT\n')
    return store, os.path.join(tmp, 'for')


def live_rows(store):
    import csv
    rows = []
    for d in (D3, D2, D1, D):
        for c in COINS:
            with gzip.open(os.path.join(store, 'trades_%sUSDT_%s.csv.gz' % (c, iso(d))), 'rt') as f:
                for r in csv.reader(f):
                    if r[0] == 'exchange':
                        continue
                    rows.append(dict(coin=c, id=int(r[4]), t_ex_us=int(r[2]), t_recv_us=int(r[3]), px=float(r[6]), qty=float(r[7]),
                                     buyer_maker=r[5] == 'sell'))
    rows.sort(key=lambda r: r['t_recv_us'])
    return rows


def run_live(FL, A1B, rows, start, end, cut_recv=None, stop_at=None, block=None, a1=None, i0=0):
    b = block or FL.Flow(COINS, start)
    a = a1 or A1B.A1Live(COINS, start, None, A1B.Roster(coins_ref=COINS))
    P = (b.last_P + MIN) if b.last_P is not None else start + MIN
    ms = []; i = i0; n = len(rows)
    while P <= end:
        lim = P + W_LIVE
        while i < n and rows[i]['t_recv_us'] <= lim:
            r = rows[i]; i += 1
            if cut_recv is not None and r['t_recv_us'] > cut_recv:
                continue
            b.on_trade(r); a.on_trade(r)
        t = time.perf_counter(); b.minute(P, a.thin); ms.append((time.perf_counter() - t) * 1000)
        if stop_at is not None and P >= stop_at:
            return b, a, i, ms
        P += MIN
    return b, a, i, ms


def norm(v):
    from decimal import Decimal
    from fractions import Fraction
    if v is None:
        return None
    if isinstance(v, (Decimal, Fraction, float)):
        return Decimal(v).normalize() if not isinstance(v, Fraction) else v
    return v


def compare(name, ref_out, live, settings, D0, skip=()):
    eq = n = 0; bad = []; cases = {}
    for sid in settings:
        for coin, P, v, ka, stale, reason, flags in ref_out[sid]:
            if P < D0:
                continue
            n += 1
            want = (norm(v), reason, bool(stale), flags)
            got = live.get((sid, coin, P))
            if got is not None:
                got = (norm(got[0]), got[1], bool(got[2]), got[3])
            if got == want:
                eq += 1
            elif len(bad) < 8:
                bad.append((sid, coin, P, got, want))
            cases[reason or 'value'] = cases.get(reason or 'value', 0) + 1
    ok(name, eq == n and n > 0, '%d of %d rows equal; cases %s' % (eq, n, ' '.join('%s=%d' % kv for kv in sorted(cases.items()))))
    for x in bad:
        print('  DIFF %s' % (x,))
    return eq == n


def main():
    t0 = time.time()
    tmp = tempfile.mkdtemp(prefix='b1flow_'); store, forr = world(tmp); packs = os.path.join(tmp, 'packs')
    import livelayer_v1_flow_v1 as FL, livelayer_v1_a1_v3 as A1B
    rows = live_rows(store); start = d0(D3); end = d0(D) + DAY; D0 = d0(D)          # 00:00 of D+1 computes S09's last 11 steps of D
    b, a, _, ms = run_live(FL, A1B, rows, start, end)
    t_live = time.time() - t0
    P1, P2, P3 = FL.load_producers()
    o1, _ = P1.day(D, store=store, packs=packs, forensics=forr)
    o2, _ = P2.day(D, store=store, packs=packs, forensics=forr)
    o3, _ = P3.day(D, store=store, packs=packs, forensics=forr)
    compare('F1', o1, b.rows('B1'), [s for s in o1 if '.' not in s or s.endswith('.coverage')], D0)
    compare('F2', o2, b.rows('B2'), ['S01', 'S02', 'S03', 'S03.coverage'], D0)
    compare('F3', o3, b.rows('B3'), ['S01', 'S02', 'S03', 'S04'], D0)
    # F4 prefix and known at
    cutP = D0 + 13 * 3600 * US
    b4, _, _, _ = run_live(FL, A1B, rows, start, cutP, cut_recv=cutP + 30 * US)
    full = b.rows('B1'); part = b4.rows('B1')
    same = all(full.get(k) == v for k, v in part.items() if k[2] <= cutP)
    s01 = full.get(('S01', 'X', cutP))
    ok('F4', same and s01 is not None and (s01[0] is None or s01[0] < 30000),
       'rows at or before 13:00 equal with rows received after 13:00:30 cut: %s; X S01 at 13:00 = %s (the late whale out)' % (same, s01[:2] if s01 else None))
    # F5 WARM restart
    cut = D0 + (11 * 3600 + 37 * 60) * US
    bw, aw, iw, _ = run_live(FL, A1B, rows, start, end, stop_at=cut)
    bw2 = FL.Flow(COINS, start); bw2.load(pickle.loads(pickle.dumps(bw.state(), protocol=4)))
    bw2, _, _, _ = run_live(FL, A1B, rows, start, end, block=bw2, a1=aw, i0=iw)
    warm = all(bw2.rows(g) == b.rows(g) for g in ('B1', 'B2', 'B3'))
    ok('F5', warm, 'WARM restore at 11:37 then on: every B1, B2, B3 row = unbroken %s' % warm)
    # F7 cost
    ok('F7', sum(ms) / len(ms) / len(COINS) < 20, 'minute() for %d coins: mean %.2f ms, p99 %.2f ms, max %.2f ms over %d minutes' % (
        len(COINS), sum(ms) / len(ms), sorted(ms)[int(0.99 * len(ms))], max(ms), len(ms)))
    print('temp root %s (kept; never removed by this test); live %.0f s, all %.0f s' % (tmp, t_live, time.time() - t0))
    print('FLOW ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


MUTANTS = ('no_received_by', 'whale_24999', 'block_stamp_only', 'thin_ignored')


def plant(m):
    import livelayer_v1_flow_v1 as FL
    if m == 'no_received_by':
        _on = FL.Flow.on_trade
        FL.Flow.on_trade = lambda self, r: _on(self, dict(r, t_recv_us=r['t_ex_us']))
    elif m == 'whale_24999':
        FL.MUTANT['whale'] = 24999
    elif m == 'block_stamp_only':
        FL.MUTANT['block_stamp_only'] = True
    elif m == 'thin_ignored':
        FL.MUTANT['thin_ignored'] = True


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--mutant':
        plant(sys.argv[2]); rc = main()
        print('MUTANT %s %s' % (sys.argv[2], 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    if len(sys.argv) > 1 and sys.argv[1] == '--all':
        import subprocess
        rc = main(); caught = 0
        for m in MUTANTS:
            p = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--mutant', m], capture_output=True, text=True)
            line = (p.stdout.strip().splitlines() or ['?'])[-1]; caught += p.returncode == 0; print('  ' + line, flush=True)
        print('F8 %s: mutants caught %d of %d' % ('PASS' if caught == len(MUTANTS) else 'FAIL', caught, len(MUTANTS)))
        sys.exit(0 if rc == 0 and caught == len(MUTANTS) else 1)
    sys.exit(main())
