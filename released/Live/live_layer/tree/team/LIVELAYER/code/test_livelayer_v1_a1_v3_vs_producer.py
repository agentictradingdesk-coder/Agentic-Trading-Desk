"""test_livelayer_v1_a1_v3_vs_producer.py (BUILD1, 22 Oct 2026) = the v2 test (5311c9af) on engine v4 / a1_v3 + a coin Z OUTSIDE the
producer's roster (LAB1 13:46:26Z): Z trades and has liquidations INSIDE the market silence of 10:00-10:25 (if Z counted, rule 16 would
break: every stale bit there would differ) and must get no A1 at all; the engine reads the roster from the planted roster folder. Mutant
+1: roster_ignored (Z counted in the silence). v2 text follows.
test_livelayer_v1_a1_v2_vs_producer.py (BUILD1, 22 Oct 2026; LAB1 12:25:02Z: 'a re-coded step is a DEVIATION: name it and prove it').
THE A1 STREAM = THE A1 PRODUCER, on a planted Tardis world (files only, temp folders): the engine v2 (livelayer_v1_a1_v2 inside) replays
D-1 and D through adapter (a) v2; the producer prod_A1_v3.day(D) (imported from its home, sha16 checked) reads the same files. Every 5 s
step of D, every coin, S01 and S02: value, empty_reason and stale must be equal (known_at is not compared: the live layer writes its
compute time, LAB1 Q2).
THE PLANTED WORLD (3 days D-2, D-1, D = 19..21 Oct 2026; coins X, Y; reader file names; roster file of the week):
  X trades ~ every 3 s, with a 3 min hole (TRADES_HOLE), a 12 min thin stretch (2 trades a minute vs a base of ~20: THIN_FEED, then
    the 5-minute recovery), D-1 ending thin (23:52-24:00) so D starts thin by the carry of thin(D-1, depth 0), USDT + USDC liquidations every ~23 s, both sides, price strings with many decimals (half-up sums), rows received
    up to 8 s after their stamp (lost to their window), a repeated row, a bad row (side 'xx'), rows straddling 00:00
  Y trades ~ every 4 s, USDT liquidations only, no file on D-1 for liquidations (NO_FILE at P = D 00:00)
  a market-wide liquidation silence 10:00-10:25 of D (> 960 s: every value stale by rule 16), broken once at 10:05:02 by a lone
    2.5 x 1 sell (2.5 dollars: 3 half up, 2 half even)
USE: python3 -B test_livelayer_v1_a1_v2_vs_producer.py <producer code dir (testbed/value_audit/code)> [--all: + the 4 planted mutants]
PASS: equal on all 2 x 2 x 17,280 values; each planted case occurs (counts printed); the producer's sha16 = 98349a4fa1c99f12."""
import gzip, hashlib, os, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np

US = 1_000_000; DAY = 86_400 * US
D2, D1, D = '20261019', '20261020', '20261021'
PROD_SHA16 = '98349a4fa1c99f12'


def d0(d):
    import datetime
    return int(datetime.datetime(int(d[:4]), int(d[4:6]), int(d[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def iso(d):
    return '%s-%s-%s' % (d[:4], d[4:6], d[6:])


def world(tmp):
    store = os.path.join(tmp, 'binance-futures'); os.makedirs(store)
    rng = np.random.default_rng(31); H = 'exchange,symbol,timestamp,local_timestamp,id,side,price,amount\n'
    tid = [1]

    def trades(sym, d, every_s, holes=(), thin=()):
        a = d0(d); out = []; t = a + int(rng.integers(0, every_s * US))
        while t < a + DAY:
            gap = any(h0 <= t < h1 for h0, h1 in holes)
            th = any(h0 <= t < h1 for h0, h1 in thin)
            if not gap and (not th or rng.random() < 0.1):
                recv = t + int(rng.integers(5_000, 900_000))
                out.append((recv, 'binance-futures,%s,%d,%d,%d,%s,%s,%s\n' % (sym, t, recv, tid[0], 'sell' if rng.random() < .5 else 'buy',
                                                                          '%.4f' % (100 + rng.normal()), '%.3f' % rng.exponential(1) + '1')))
                tid[0] += 1
            t += int(rng.exponential(every_s) * US) + 1000
        out.sort()
        with gzip.open(os.path.join(store, 'trades_%s_%s.csv.gz' % (sym, iso(d))), 'wt') as f:
            f.write(H); f.writelines(r for _, r in out)

    def liqs(sym, d, every_s, silence=(), extra=()):
        a = d0(d); out = []; t = a + int(rng.integers(0, every_s * US))
        while t < a + DAY:
            if not any(s0 <= t < s1 for s0, s1 in silence):
                lag = int(rng.integers(20_000, 8 * US)) if rng.random() < 0.3 else int(rng.integers(20_000, 400_000))
                px = '%.6f' % (100 + rng.normal() * 3); am = '%.3f' % (0.001 + rng.exponential(3))
                out.append((t + lag, 'binance-futures,%s,%d,%d,,%s,%s,%s\n' % (sym, t, t + lag, 'sell' if rng.random() < .5 else 'buy', px, am)))
            t += int(rng.exponential(every_s) * US) + 1000
        for row in extra:
            out.append(row)
        out.sort()
        with gzip.open(os.path.join(store, 'liquidations_%s_%s.csv.gz' % (sym, iso(d))), 'wt') as f:
            f.write(H); f.writelines(r for _, r in out)

    a = d0(D)
    sil = ((a + 10 * 3600 * US, a + (10 * 3600 + 1500) * US),)
    for d in (D2, D1, D):
        b = d0(d)
        trades('ZUSDT', d, 5)
        trades('XUSDT', d, 3, holes=((b + 5 * 3600 * US, b + (5 * 3600 + 180) * US),),
               thin=((b + 14 * 3600 * US, b + (14 * 3600 + 720) * US),) if d == D else
               (((b + (23 * 3600 + 3120) * US, b + DAY),) if d == D1 else ()))              # D-1 ends thin: D starts thin by the carry
        trades('YUSDT', d, 4)
    for d in (D1, D):
        b = d0(d)
        ex = []
        if d == D:
            t = b + 12 * 3600 * US + 2_500_000
            th = b + (10 * 3600 + 302) * US                                                                             # a lone x.5 dollar sum
            ex = [(th + 50_000, 'binance-futures,XUSDT,%d,%d,,sell,2.5,1\n' % (th, th + 50_000)),                     # 2.5 -> 3 half up (2 half even)
                  (t + 100_000, 'binance-futures,XUSDT,%d,%d,,sell,101.234567,2.5\n' % (t, t + 100_000)),
                  (t + 100_001, 'binance-futures,XUSDT,%d,%d,,sell,101.234567,2.5\n' % (t, t + 100_001)),           # a repeat (counted, flag only)
                  (t + 200_000, 'binance-futures,XUSDT,%d,%d,,xx,101.0,1.0\n' % (t + 1_000_000, t + 200_000))]          # bad side: BAD_INPUT
        if d == D1:                                                                                                       # straddling 00:00
            t = b + DAY - 2 * US
            ex = [(t + 1_500_000, 'binance-futures,XUSDT,%d,%d,,buy,99.5,3.0\n' % (t, t + 1_500_000))]
        liqs('XUSDT', d, 23, silence=sil, extra=ex)
        liqs('XUSDC', d, 61, silence=sil)
        if d == D:
            liqs('YUSDT', d, 40, silence=sil)
            liqs('ZUSDT', d, 30)                                                                                       # Z: no silence
    fr = os.path.join(tmp, 'for', 'knowledge', 'roster'); os.makedirs(fr)
    with open(os.path.join(fr, 'ROSTER_20261019.csv'), 'w') as f:
        f.write('coin,binance_symbol\nX,XUSDT\nY,YUSDT\n')
    return store, os.path.join(tmp, 'for')


def main(prod_dir):
    sha = hashlib.sha256(open(os.path.join(prod_dir, 'prod_A1_v3.py'), 'rb').read()).hexdigest()[:16]
    tmp = tempfile.mkdtemp(prefix='b1a1p_'); t0 = time.time()
    store, forr = world(tmp)
    os.environ['LIVELAYER_TARDIS_TRADES'] = 'trades_{symbol}_{date}.csv.gz'
    os.environ['LIVELAYER_TARDIS_LIQ'] = 'liquidations_{symbol}_{date}.csv.gz'
    import livelayer_v1_tardis_v2 as TD, livelayer_v1_engine_v4 as EN
    coins = {'X': ('XUSDT', 'XUSDC'), 'Y': ('YUSDT', None), 'Z': ('ZUSDT', None)}
    rp = TD.Replay(tmp, coins, [D1, D], mode='key')
    cfg = dict(coins=['X', 'Y', 'Z'], start_us=d0(D1), has_usdt=rp.has_usdt([D1, D]), alarms='none',
               a1_roster=os.path.join(forr, 'knowledge', 'roster'),
               trade_counts={c: {d0(D2): rp.minute_counts(c, D2)} for c in coins})
    e = rp.run(EN.Engine(cfg), d0(D1), d0(D) + DAY)
    live = {}
    z_rows = 0
    for c, k, tk, s01, s02, kn, st, why, cst in e.out.iter_a1([d0(D)]):
        if c == 'Z':
            z_rows += 1; continue
        live[('S01', c, tk)] = (s01, why, bool(cst)); live[('S02', c, tk)] = (s02, why, bool(cst))
    t_live = time.time() - t0
    sys.path.insert(0, prod_dir)
    import prod_A1_v3 as PA
    out, man = PA.day(D, store=store, packs=os.path.join(tmp, 'packs'), forensics=forr)
    ref = {}
    for s in ('S01', 'S02'):
        for coin, P, v, ka, stale, reason, flags in out[s]:
            ref[(s, coin, P)] = (None if v is None else float(v), reason, bool(stale))
    keys = sorted(ref); eq = sum(1 for k in keys if live.get(k) == ref[k]); bad = [k for k in keys if live.get(k) != ref[k]]
    cnt = {}
    for k in keys:
        r = ref[k]; cnt[r[1] or ('value>0' if r[0] else 'zero')] = cnt.get(r[1] or ('value>0' if r[0] else 'zero'), 0) + 1
        if r[2]:
            cnt['stale'] = cnt.get('stale', 0) + 1
        if k[0] == 'S01' and k[1] == 'X' and k[2] == d0(D) + (10 * 3600 + 305) * US and r[0] == 3.0:
            cnt['half_up_case'] = 1
        if r[1] == 'THIN_FEED' and k[2] < d0(D) + 600 * US:
            cnt['thin_by_carry'] = cnt.get('thin_by_carry', 0) + 1
    cnt['Z_a1_rows'] = z_rows
    ok = z_rows == 0 and sha == PROD_SHA16 and eq == len(keys) == 2 * 2 * 17280 and all(cnt.get(x, 0) > 0 for x in ('TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT', 'NO_FILE', 'value>0', 'stale', 'thin_by_carry', 'half_up_case'))
    print('A1V2 %s producer %s: equal %d of %d (value, reason, stale); cases %s; live %.0f s, all %.0f s' % (
        'PASS' if ok else 'FAIL', sha, eq, len(keys), ' '.join('%s=%d' % kv for kv in sorted(cnt.items())), t_live, time.time() - t0))
    for k in bad[:12]:
        print('  DIFF %s %s %s live %s ref %s' % (k[0], k[1], k[2], live.get(k), ref[k]))
    return 0 if ok else 1


MUTANTS = ('half_even', 'no_received_by', 'silence_900', 'thin_no_carry', 'roster_ignored')


def plant(m):
    """one planted fault in the stream (the test must FAIL on each): rounding half even; rows counted though received after their step
    end; the market silence at 900 s; day D's thin run not carried from D-1's fresh run"""
    import livelayer_v1_a1_v3 as A, livelayer_v1_engine_v4 as EN
    from decimal import Decimal, ROUND_HALF_EVEN
    if m == 'half_even':
        A.half_up = lambda x: int(x.quantize(Decimal(1), rounding=ROUND_HALF_EVEN))
    elif m == 'no_received_by':
        _feed = EN.Engine.feed
        def feed(self, stream, rows, wm):
            if stream == 'liq':
                rows = [dict(r, t_recv_us=min(r['t_recv_us'], r['t_ex_us'])) for r in rows]
            return _feed(self, stream, rows, wm)
        EN.Engine.feed = feed
    elif m == 'silence_900':
        A.TSIL_US = 900 * US
    elif m == 'roster_ignored':
        A.A1Live.in_roster = lambda self, c, P: True
        _sil = A.A1Live.silent
        def silent(self, P):
            ro = self.roster.coins; self.roster.coins = lambda d: frozenset(self.pend) | frozenset(self.last)
            try:
                return _sil(self, P)
            finally:
                self.roster.coins = ro
        A.A1Live.silent = silent
    elif m == 'thin_no_carry':
        _open = A.Thin._open
        def op(self, d):
            _open(self, d); self.valued[d] = (False, 0)
        A.Thin._open = op


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == '--mutant':
        os.environ['LIVELAYER_TARDIS_TRADES'] = 'trades_{symbol}_{date}.csv.gz'; os.environ['LIVELAYER_TARDIS_LIQ'] = 'liquidations_{symbol}_{date}.csv.gz'
        plant(sys.argv[3]); rc = main(sys.argv[1])
        print('MUTANT %s %s' % (sys.argv[3], 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    if len(sys.argv) > 2 and sys.argv[2] == '--all':
        import subprocess
        rc = main(sys.argv[1]); caught = 0
        for m in MUTANTS:
            p = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), sys.argv[1], '--mutant', m], capture_output=True, text=True)
            line = (p.stdout.strip().splitlines() or ['?'])[-1]; caught += p.returncode == 0; print('  ' + line, flush=True)
        print('A1V2 ALL %s: control %s, mutants caught %d of %d' % ('PASS' if rc == 0 and caught == len(MUTANTS) else 'FAIL',
                                                                   'PASS' if rc == 0 else 'FAIL', caught, len(MUTANTS)))
        sys.exit(0 if rc == 0 and caught == len(MUTANTS) else 1)
    sys.exit(main(sys.argv[1]))
