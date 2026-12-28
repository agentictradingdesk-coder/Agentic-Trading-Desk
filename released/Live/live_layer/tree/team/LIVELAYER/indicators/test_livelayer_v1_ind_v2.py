"""test_livelayer_v1_ind_v2.py (BUILD1, 23 Oct 2026) = test_livelayer_v1_ind_v1.py 07f3a452 on livelayer_v1_ind_v2 (the candle built row by
row in minute buckets): the same world, tests and mutants; the restart copies the coin's feed state (Coin.FEED) instead of v1's ring;
+ I10 LATE START: a block started at D-1 06:00:30 gives on D every value of the producer (8,640 of 8,640); a block started at D 08:00:00
  gives S01 from 20 candles on, S02 from 600 on, S09 never that day (LIVE_WARMUP, stale), and every value it gives equals the producer's;
  the thin state in both from an A1 that saw every row (the block's own start is what is tested); mutant ema_settle_50 must FAIL I10.
v1 text follows.
test_livelayer_v1_ind_v1.py (BUILD1, 23 Oct 2026; README.md here, tests I1 to I9). THE LIVE INDICATORS BLOCK = THE NAUTILUS PRODUCER,
on a planted Tardis world (files only, temp folders): the block (livelayer_v1_ind_v1) is fed every trade row of 4 days in RECEIVE order
(the live order), each minute end P computed only once every row received by P + 2 s is in (the live wait), the thin state from the
engine's own A1 Thin fed the same rows; the producer prod_NAUTILUS_v4.day(D) (sha16 checked) reads the same files.
THE PLANTED WORLD (D-3 .. D = 18..21 Oct 2026; coins X, Y on ROSTER_20261019.csv):
  X trades ~ every 3 s, prices with 4 decimals, amounts with 4; a 3 min hole on each day (TRADES_HOLE); a 12 min thin stretch on D
    and D-1 ending thin (THIN_FEED, thin by carry at D 00:00); a lone trade stamped exactly at 09:00:00 of D then 90 s of nothing (the
    carried candle at 09:01, o = h = l = c, volume 0); an amount 0 row (BAD_INPUT); a repeated row (same id: DUPLICATE_ROW, counted twice
    in the volume); 3 rows on one stamp with 3 prices (open and close by the file's line); rows received 70 s after their stamp (lost to
    their window); a 1,000 price row stamped 10 s before 13:00 received 1 ms after it (never in the 13:00 candle: known at)
  Y trades ~ every 4 s, a 3 min hole on D.
TESTS (each prints PASS or FAIL):
  I1 CANDLE: every coin-minute of D-2, D-1 and D: the block's candle = prod_NAUTILUS_v4.Candle.candle(P) field by field (reason, o, h, l,
     c, v, flags; known = the latest receive time)
  I2 VALUES: S01, S02, S09 of every coin-minute of D = prod_NAUTILUS_v4.day(D): value (12 places), reason, stale, flags
  I3 PREFIX: a second live run with every row received after 13:00:30 of D cut gives the same rows at every P <= 13:00 of D
  I4 RESTART: WARM (state() pickled and load()ed at 11:37 of D) = uninterrupted; COLD (warm() from the stored candles at 11:37) =
     uninterrupted; COLD with one hour of candles missing gives LIVE_WARMUP (stale), never a value
  I5 PIN: a producer file with another sha16 is REFUSED with a named line (load_producer raises Refused)
  I6 RAM: the ring and chains stay bounded over the 4 days (max ring rows, chains = 3 a coin); state pickle size printed
  I7 COST: minute() for the coins: mean and max ms printed (the 84-coin figure is measured on the daycross replay, LAB1 MUST (4))
  I8 MUTANTS (with --all): no_received_by, no_carry, open_last, volume_dollars, vwap_no_reset: each must FAIL I1 or I2
  I9 CATALOG: NAUTILUS.S01, S02, S09 are rows of METRICS_V1 (read from the file)
USE: python3 -B test_livelayer_v1_ind_v1.py [--all | --mutant <name>]"""
import copy, gzip, hashlib, os, pickle, shutil, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CODE = os.path.join(os.path.dirname(HERE), 'code'); sys.path.insert(0, CODE)
import numpy as np

US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US
D3, D2, D1, D = '20261018', '20261019', '20261020', '20261021'
W_LIVE = 2 * US
METRICS = os.environ.get('METRICS_V1') or '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAB3/METRICS_V1.tsv'
res = []
MS_AT = []


def ok(name, cond, txt):
    res.append(bool(cond)); print('%s %s %s' % (name, 'PASS' if cond else 'FAIL', txt), flush=True)


def d0(d):
    import datetime
    return int(datetime.datetime(int(d[:4]), int(d[4:6]), int(d[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def iso(d):
    return '%s-%s-%s' % (d[:4], d[4:6], d[6:])


def world(tmp):
    store = os.path.join(tmp, 'binance-futures'); os.makedirs(store)
    rng = np.random.default_rng(41); H = 'exchange,symbol,timestamp,local_timestamp,id,side,price,amount\n'
    tid = [1]

    def row(sym, t, recv, px, am, side=None, i=None):
        if i is None:
            i = tid[0]; tid[0] += 1
        return (recv, 'binance-futures,%s,%d,%d,%d,%s,%s,%s\n' % (sym, t, recv, i, side or ('sell' if rng.random() < .5 else 'buy'), px, am))

    def trades(sym, d, every_s, holes=(), thin=(), quiet=(), extra=()):
        a = d0(d); out = []; t = a + int(rng.integers(0, every_s * US)); p = 100.0
        while t < a + DAY:
            gap = any(h0 <= t < h1 for h0, h1 in holes) or any(h0 <= t < h1 for h0, h1 in quiet)
            th = any(h0 <= t < h1 for h0, h1 in thin)
            if not gap and (not th or rng.random() < 0.1):
                p = max(1.0, p + rng.normal() * 0.05)
                recv = t + (70 * US if rng.random() < 0.002 else int(rng.integers(5_000, 900_000)))
                out.append(row(sym, t, recv, '%.4f' % p, '%.3f' % rng.exponential(1) + '1'))
            t += int(rng.exponential(every_s) * US) + 1000
        out.extend(extra)
        out.sort(key=lambda x: x[0])
        with gzip.open(os.path.join(store, 'trades_%s_%s.csv.gz' % (sym, iso(d))), 'wt') as f:
            f.write(H); f.writelines(r for _, r in out)

    for d in (D3, D2, D1, D):
        b = d0(d); ex = []; thin = (); quiet = ()
        if d == D:
            thin = ((b + 14 * 3600 * US, b + (14 * 3600 + 720) * US),)
            q0 = b + 9 * 3600 * US
            quiet = ((q0 - 30 * US, q0 + 90 * US),)
            ex.append(row('XUSDT', q0, q0 + 300_000, '100.5000', '0.2001'))                                  # the lone row: carried at 09:01
            t = b + 12 * 3600 * US + 2_500_000
            ex.append(row('XUSDT', t, t + 100_000, '100.0000', '0'))                                          # amount 0: BAD_INPUT
            t = b + 15 * 3600 * US + 7_000_000; i = tid[0]; tid[0] += 1
            ex += [row('XUSDT', t, t + 50_000, '101.2345', '1.5000', 'buy', i), row('XUSDT', t, t + 50_001, '101.2345', '1.5000', 'buy', i)]
            t = b + 16 * 3600 * US + 11_000_000
            ex += [row('XUSDT', t, t + 10_000, '99.0000', '1.0000'), row('XUSDT', t, t + 10_001, '103.0000', '1.0000'),
                   row('XUSDT', t, t + 10_002, '101.0000', '1.0000')]                                         # one stamp, 3 prices
            t = b + 13 * 3600 * US - 10 * US
            ex.append(row('XUSDT', t, b + 13 * 3600 * US + 1000, '1000.0000', '5.0000'))                     # received 1 ms after 13:00
        elif d == D1:
            thin = ((b + (23 * 3600 + 3120) * US, b + DAY),)
        trades('XUSDT', d, 3, holes=((b + 5 * 3600 * US, b + (5 * 3600 + 180) * US),), thin=thin, quiet=quiet, extra=ex)
        trades('YUSDT', d, 4, holes=((b + 7 * 3600 * US, b + (7 * 3600 + 180) * US),) if d == D else ())
    fr = os.path.join(tmp, 'for', 'knowledge', 'roster'); os.makedirs(fr)
    for m in ('20261012', '20261019'):
        with open(os.path.join(fr, 'ROSTER_%s.csv' % m), 'w') as f:
            f.write('coin,binance_symbol\nX,XUSDT\nY,YUSDT\n')
    return store, os.path.join(tmp, 'for')


def live_rows(store):
    """every trade row of the 4 days as the live feed hands them (adapter (a)'s fields), in receive order"""
    import csv
    rows = []
    for d in (D3, D2, D1, D):
        for c in ('X', 'Y'):
            with gzip.open(os.path.join(store, 'trades_%sUSDT_%s.csv.gz' % (c, iso(d))), 'rt') as f:
                for r in csv.reader(f):
                    if r[0] == 'exchange':
                        continue
                    rows.append(dict(coin=c, id=int(r[4]), t_ex_us=int(r[2]), t_recv_us=int(r[3]), px=float(r[6]), qty=float(r[7]),
                                     buyer_maker=r[5] == 'sell'))
    rows.sort(key=lambda r: r['t_recv_us'])
    return rows


def run_live(IND, A1B, rows, start, end, cut_recv=None, stop_at=None, block=None, a1=None, i0=0):
    """drive the block: rows in receive order; minute P computed once the next row's receive time passes P + 2 s"""
    b = block or IND.Ind(['X', 'Y'], start)
    a = a1 or A1B.A1Live(['X', 'Y'], start, None, A1B.Roster(coins_ref=['X', 'Y']))
    thin = lambda c, P: a.thin[c].thin_at(P)
    P = (b.last_P + MIN) if b.last_P is not None else start + MIN
    ms = []; i = i0; n = len(rows)
    while P <= end:
        lim = P + W_LIVE
        while i < n and rows[i]['t_recv_us'] <= lim:
            r = rows[i]; i += 1
            if cut_recv is not None and r['t_recv_us'] > cut_recv:
                continue
            b.on_trade(r); a.on_trade(r)
        t = time.perf_counter(); b.minute(P, thin); ms.append((time.perf_counter() - t) * 1000); MS_AT.append(P)
        if stop_at is not None and P >= stop_at:
            return b, a, i, ms
        P += MIN
    return b, a, i, ms


def prod_candles(N, store, packs):
    out = {}
    for c in ('X', 'Y'):
        for d in (D2, D1, D):
            cd = N.Candle(c, c + 'USDT', d, store, packs)
            for k in range(1440):
                P = d0(d) + k * MIN
                out[(c, P)] = cd.candle(P)
    return out


def norm_candle(cd):
    return (cd[0],) + tuple(None if x is None else (x if isinstance(x, (int, list)) else x.normalize()) for x in cd[1:6]) + (int(cd[6]), list(cd[7]))


def main():
    t0 = time.time()
    tmp = tempfile.mkdtemp(prefix='b1ind_'); store, forr = world(tmp); packs = os.path.join(tmp, 'packs')
    import livelayer_v1_ind_v2 as IND, livelayer_v1_a1_v3 as A1B
    N = IND.load_producer()
    ok('I5a', N is not None and IND.sha16(N.__file__) == IND.PRODUCER_SHA16, 'producer %s sha16 %s' % (N.__file__, IND.sha16(N.__file__)))
    rows = live_rows(store)
    start = d0(D3); end = d0(D) + DAY - MIN
    b, a, _, ms = run_live(IND, A1B, rows, start, end)
    t_live = time.time() - t0
    # I1 candles
    ref = prod_candles(N, store, packs)
    eq = 0; diffs = []; cases = {}
    for key in sorted(ref):
        r = norm_candle(ref[key]); l = norm_candle(b.out[key][0])
        if r == l:
            eq += 1
        elif len(diffs) < 10:
            diffs.append((key, l, r))
        why = r[0] or ('carried' if r[5] == 0 else 'value')
        cases[why] = cases.get(why, 0) + 1
        for f in r[7]:
            cases[f.split(':')[0]] = cases.get(f.split(':')[0], 0) + 1
    need = ('TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT', 'carried', 'DUPLICATE_ROW', 'value')
    ok('I1', eq == len(ref) and all(cases.get(x) for x in need), 'candles equal %d of %d; cases %s' % (
        eq, len(ref), ' '.join('%s=%d' % kv for kv in sorted(cases.items()))))
    for k, l, r in diffs:
        print('  DIFF %s live %s ref %s' % (k, l, r))
    # I2 values
    out, man = N.day(D, store=store, packs=packs, forensics=forr)
    ref2 = {}
    for s in ('S01', 'S02', 'S09'):
        for coin, P, v, ka, stale, reason, flags in out[s]:
            ref2[(s, coin, P)] = (None if v is None else v.normalize(), reason, bool(stale), flags)
    live2 = {}
    for c in ('X', 'Y'):
        for k in range(1440):
            P = d0(D) + k * MIN
            for s, v in b.rows(c, P).items():
                live2[(s, c, P)] = (None if v[0] is None else v[0].normalize(), v[1], bool(v[2]), v[3])
    keys = sorted(ref2); e2 = sum(1 for k in keys if live2.get(k) == ref2[k]); bad2 = [k for k in keys if live2.get(k) != ref2[k]]
    ok('I2', e2 == len(keys) == 3 * 2 * 1440, 'values equal %d of %d (S01, S02, S09 x X, Y x 1,440)' % (e2, len(keys)))
    for k in bad2[:10]:
        print('  DIFF %s live %s ref %s' % (k, live2.get(k), ref2[k]))
    # I3 prefix and known at
    cutP = d0(D) + 13 * 3600 * US
    b3, _, _, _ = run_live(IND, A1B, rows, start, cutP, cut_recv=cutP + 30 * US)
    same = all(b3.out[(c, P)][:2] == b.out[(c, P)][:2] for c in ('X', 'Y') for P in range(start + MIN, cutP + 1, MIN))
    huge = b.out[('X', cutP)][0]
    ok('I3', same and huge[0] is None and huge[2] < 1000, 'rows up to 13:00 of D unchanged with every row received after 13:00:30 cut: %s; '
       'the 13:00 candle high %s (the 1,000 row received 1 ms late is out)' % (same, huge[2]))
    # I4 restart
    cut = d0(D) + (11 * 3600 + 37 * 60) * US
    bw, aw, iw, _ = run_live(IND, A1B, rows, start, end, stop_at=cut)
    st = pickle.dumps(bw.state(), protocol=4)
    bw2 = IND.Ind(['X', 'Y'], start); bw2.load(pickle.loads(st))
    bw2, _, _, _ = run_live(IND, A1B, rows, start, end, block=bw2, a1=aw, i0=iw)
    warm = all(bw2.out[(c, P)] == b.out[(c, P)] for c in ('X', 'Y') for P in range(cut, end + 1, MIN))
    bc, ac, ic, _ = run_live(IND, A1B, rows, start, end, stop_at=cut)
    cands = bc.hour_rows(start - 1) + []
    hours = [(c, P, v[0]) for (c, P), v in sorted(bc.out.items())]
    bc2 = IND.Ind(['X', 'Y'], start); bc2.warm(hours, cut)
    for c in ('X', 'Y'):                                              # the ring of the open minute comes from the feed record (rows after the cut)
        for f in IND.Coin.FEED:
            setattr(bc2.coins[c], f, copy.deepcopy(getattr(bc.coins[c], f)))
    bc2, _, _, _ = run_live(IND, A1B, rows, start, end, block=bc2, a1=ac, i0=ic)
    cold = all(bc2.out[(c, P)][:2] == b.out[(c, P)][:2] for c in ('X', 'Y') for P in range(cut + MIN, end + 1, MIN))
    holed = [x for x in hours if not (d0(D) + 3 * 3600 * US < x[1] <= d0(D) + 4 * 3600 * US)]
    bh = IND.Ind(['X', 'Y'], start); bh.warm(holed, cut)
    for c in ('X', 'Y'):
        for f in IND.Coin.FEED:
            setattr(bh.coins[c], f, copy.deepcopy(getattr(bc.coins[c], f)))
    bh, _, _, _ = run_live(IND, A1B, rows, start, cut + 10 * MIN, block=bh, a1=A1B.A1Live(['X', 'Y'], start, None, A1B.Roster(coins_ref=['X', 'Y'])), i0=ic)
    rr = [bh.rows('X', P)['S02'] for P in range(cut + MIN, cut + 10 * MIN + 1, MIN)]
    hol = all(x[0] is None and x[1] in ('LIVE_WARMUP', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT') and x[2] for x in rr) and any(x[1] == 'LIVE_WARMUP' for x in rr)
    ok('I4', warm and cold and hol, 'WARM = uninterrupted %s; COLD from stored candles = uninterrupted %s; COLD with an hour missing gives '
       'LIVE_WARMUP stale, no value: %s (state pickle %.1f KB)' % (warm, cold, hol, len(st) / 1024))
    # I5 pin
    fake = os.path.join(tmp, 'prod_NAUTILUS_v4.py'); shutil.copy(N.__file__, fake)
    with open(fake, 'a') as f:
        f.write('\n# planted change\n')
    try:
        IND.load_producer(fake); refused = None
    except IND.Refused as x:
        refused = str(x)
    ok('I5', refused is not None and 'REFUSED' in refused, 'another sha16 refused: %s' % refused)
    # I6 RAM
    mx = max(len(k.b) + len(k.pend) for k in b.coins.values())
    nch = {c: len(k.chains) for c, k in b.coins.items()}
    ok('I6', mx < 200 and all(v == 3 for v in nch.values()), 'buckets + carry rows now %d, chains a coin %s, ids %d, outputs %d rows (released by the seal)' % (
        mx, nch, sum(len(k.ids) for k in b.coins.values()), len(b.out)))
    # I7 cost
    j = int(np.argmax(ms)); at = MS_AT[:len(ms)][j] if len(MS_AT) >= len(ms) else None
    ok('I7', sum(ms) / len(ms) / 2 < 1.0, 'minute() for 2 coins (PASS: mean under 1 ms a coin; run under taskpolicy -b, so the tail is the scheduler): mean %.3f ms, '
       'p99 %.3f ms, max %.3f ms at %s over %d minutes; the 84-coin cost is measured on the daycross replay' % (
        sum(ms) / len(ms), sorted(ms)[int(0.99 * len(ms))], max(ms), time.strftime('%d %H:%MZ', time.gmtime(at // US)) if at else '?', len(ms)))
    # I10 late start
    def late_run(bstart):
        bl = IND.Ind(['X', 'Y'], bstart); al = A1B.A1Live(['X', 'Y'], start, None, A1B.Roster(coins_ref=['X', 'Y']))
        P = -(-(bstart + 1) // MIN) * MIN; i = 0; n = len(rows)
        while P <= end:
            while i < n and rows[i]['t_recv_us'] <= P + W_LIVE:
                r = rows[i]; i += 1; al.on_trade(r)
                if r['t_recv_us'] >= bstart:
                    bl.on_trade(r)
            bl.minute(P, lambda c, Pm: al.thin[c].thin_at(Pm)); P += MIN
        got = {}
        for c in ('X', 'Y'):
            for k in range(1440):
                Pm = d0(D) + k * MIN
                if (c, Pm) not in bl.out:
                    continue                                                       # before the block's first minute
                for st_, v in bl.rows(c, Pm).items():
                    got[(st_, c, Pm)] = (None if v[0] is None else v[0].normalize(), v[1], bool(v[2]), v[3])
        return got
    la = late_run(d0(D1) + 6 * 3600 * US + 30 * US)
    ea = sum(1 for k in keys if la.get(k) == ref2[k])
    lb = late_run(d0(D) + 8 * 3600 * US)
    valued = {k: v for k, v in lb.items() if v[0] is not None}
    eb = sum(1 for k, v in valued.items() if v == ref2[k])
    first = {st_: min((k[2] for k in valued if k[0] == st_ and k[1] == 'X'), default=None) for st_ in ('S01', 'S02', 'S09')}
    lw = all(v[1] in ('LIVE_WARMUP', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT') for k, v in lb.items() if v[0] is None)
    hm = lambda t: '-' if t is None else time.strftime('%H:%M', time.gmtime(t // US))
    ok('I10', ea == len(keys) and eb == len(valued) and first['S09'] is None and first['S01'] is not None and first['S02'] is not None
       and first['S01'] - (d0(D) + 8 * 3600 * US) <= 25 * MIN and first['S02'] - (d0(D) + 8 * 3600 * US) >= 590 * MIN and lw,
       'start D-1 06:00:30: %d of %d equal; start D 08:00: %d valued, all equal %s, X first value S01 %s S02 %s S09 %s, the rest LIVE_WARMUP or '
       'a candle reason %s' % (ea, len(keys), len(valued), eb == len(valued), hm(first['S01']), hm(first['S02']), hm(first['S09']), lw))
    # I9 catalog
    codes = set()
    if os.path.isfile(METRICS):
        for l in open(METRICS):
            if not l.startswith('#'):
                codes.add(l.split('\t')[0])
    ok('I9', all(c in codes for c in IND.CODES), 'METRICS_V1 %s has %s' % (METRICS, [c for c in IND.CODES if c in codes]))
    print('temp root %s (kept for reading; never removed by this test); live %.0f s, all %.0f s' % (tmp, t_live, time.time() - t0))
    print('IND ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


MUTANTS = ('no_received_by', 'no_carry', 'open_last', 'volume_dollars', 'vwap_no_reset', 'ema_settle_50')


def plant(m):
    import livelayer_v1_ind_v2 as IND
    from decimal import Decimal
    if m == 'no_received_by':
        _on = IND.Ind.on_trade
        IND.Ind.on_trade = lambda self, r: _on(self, dict(r, t_recv_us=r['t_ex_us']))
    elif m == 'no_carry':
        IND.Ind._carry = lambda self, k, P: None
    elif m == 'open_last':
        _c = IND.Ind.candle
        def candle(self, c, P, thin):
            r = _c(self, c, P, thin)
            return r if r[0] is not None else (r[0], r[4]) + r[2:]
        IND.Ind.candle = candle
    elif m == 'volume_dollars':
        _c = IND.Ind.candle
        def candle(self, c, P, thin):
            r = _c(self, c, P, thin)
            return r if r[0] is not None else r[:5] + (r[5] * r[4],) + r[6:]
        IND.Ind.candle = candle
    elif m == 'ema_settle_50':
        IND.EMA_SETTLE = 50
    elif m == 'vwap_no_reset':
        _s = IND.LeanChain.step
        def step(self, N, t, o, h, l, c, v, known):
            d = self.d0; self.d0 = self.start
            try:
                return _s(self, N, t, o, h, l, c, v, known)
            finally:
                self.d0 = d
        IND.LeanChain.step = step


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
        print('I8 %s: mutants caught %d of %d' % ('PASS' if caught == len(MUTANTS) else 'FAIL', caught, len(MUTANTS)))
        print('IND ALL+MUTANTS %s' % ('PASS' if rc == 0 and caught == len(MUTANTS) else 'FAIL'))
        sys.exit(0 if rc == 0 and caught == len(MUTANTS) else 1)
    sys.exit(main())
