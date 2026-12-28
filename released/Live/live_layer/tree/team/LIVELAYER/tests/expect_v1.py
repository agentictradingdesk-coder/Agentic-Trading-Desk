"""TEST2 expect_v1 (22 Oct 2026): THE PLANTED EXPECTATIONS FROM THE PRODUCERS' OWN CODE, never from TEST2's oracle.
PRICE: bins_3s_v2 (team/PRICES/code/e_px2/px3s_v2.py c835e40ae004cdd2, what make_price_past_v1 7271bdff calls), env LIVELAYER_PX3S.
A1 ( LAB1 RULING Q1 12:25:02Z: 'the PRODUCER's rule wins, never the oracle's ... make the planted A1
expectation from the producer's own function by sha16'). The planted rows are written as Tardis day files (the producer's real input
format) into a temp store, with a roster, and the A1 producer's OWN day(D) is called on them (prod_A1_v3 98349a4fa1c99f12, read through
its own reader prod_reader_liquidations_v6 8566228f82a32839): the expectation is the producer's output, nothing re-coded here.
LAB1 12:25:02Z Q3 asks LAYERS to confirm prod_A1_v3 is the version the year build's A1 pins: until then this is the named LEAD.
env LIVELAYER_A1PROD = the producer's code folder (default testbed/value_audit/code; its ../registers holds SETTINGS_A1_V4.tsv).
expect(liq_rows, trade_rows, coins, days) -> {('A1.S01'|'A1.S02', coin, k): (value float or nan, empty_reason or None, stale bool)}
with k the global 5 s step (as_of = k x 5 s), for every step of the days asked."""
import csv, datetime, gzip, hashlib, importlib, io, math, os, sys, tempfile

US = 1_000_000
A1PROD = os.environ.get('LIVELAYER_A1PROD', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')
PINS = {'prod_A1_v3.py': '98349a4fa1c99f12', 'prod_reader_liquidations_v6.py': '8566228f82a32839'}
PX3S = os.environ.get('LIVELAYER_PX3S', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/PRICES/code/e_px2')
PX3S_PIN = 'c835e40ae004cdd2'


def px3s():
    got = sha16(os.path.join(PX3S, 'px3s_v2.py'))
    if got != PX3S_PIN:
        raise SystemExit('REFUSED: px3s_v2.py is %s, pinned %s' % (got, PX3S_PIN))
    if PX3S not in sys.path:
        sys.path.insert(0, PX3S)
    return importlib.import_module('px3s_v2')


def price_bins(trade_rows):
    """{(coin, j): (tl_us, px, n)} by bins_3s_v2 on each coin's trades in (t_ex, id) order; j = te / 3 s"""
    PX = px3s(); out = {}
    for c in sorted({r['coin'] for r in trade_rows}):
        rr = sorted((r for r in trade_rows if r['coin'] == c), key=lambda r: (r['t_ex_us'], r['id']))
        for te, tl, px, n, *_ in PX.bins_3s_v2([(r['t_ex_us'] // 1000, r['px'], r['qty'], r['buyer_maker']) for r in rr]):
            out[(c, te // 3)] = (tl * 1000, px, n)
    return out


def same_price(a, b):
    """PRICE at lab_days' types: tl int, px float, n int; an empty bin has no row (None)"""
    ea = a is None or not a[2]; eb = b is None or not b[2]
    if ea or eb:
        return ea and eb
    return int(a[0]) == int(b[0]) and float(a[1]) == float(b[1]) and int(a[2]) == int(b[2])


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def _ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def _day(t_us):
    return datetime.datetime.fromtimestamp(t_us // US, datetime.timezone.utc).strftime('%Y%m%d')


def _shift(D, k):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)
    return d.strftime('%Y%m%d')


def _write(path, header, rows):
    with gzip.open(path, 'wt', newline='') as f:
        f.write(','.join(header) + '\n')
        for r in rows:
            f.write(','.join(str(x) for x in r) + '\n')


def write_store(store, liq_rows, trade_rows, coins, days):
    """Tardis-format files of every coin and day asked plus the day before (header only when no row)"""
    alld = sorted(set(days) | {_shift(d, -1) for d in days})
    for c in coins:
        for D in alld:
            lq = [r for r in liq_rows if r['coin'] == c and _day(r['t_ex_us']) == D]
            tr = [r for r in trade_rows if r['coin'] == c and _day(r['t_ex_us']) == D]
            _write(os.path.join(store, 'liquidations_%sUSDT_%s.csv.gz' % (c, _ymd(D))),
                   ('exchange', 'symbol', 'timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount'),
                   [('binance-futures', c + 'USDT', r['t_ex_us'], r['t_recv_us'], '', r['side'].lower(), r['p_s'], r['q_s'])
                    for r in sorted(lq, key=lambda r: (r['t_ex_us'], r['t_recv_us']))])
            _write(os.path.join(store, 'trades_%sUSDT_%s.csv.gz' % (c, _ymd(D))),
                   ('exchange', 'symbol', 'timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount'),
                   [('binance-futures', c + 'USDT', r['t_ex_us'], r['t_recv_us'], r['id'], 'sell' if r['buyer_maker'] else 'buy', r['px_s'], r['qty_s'])
                    for r in sorted(tr, key=lambda r: (r['t_ex_us'], r['id']))])


def producer():
    for f, want in PINS.items():
        got = sha16(os.path.join(A1PROD, f))
        if got != want:
            raise SystemExit('REFUSED: %s is %s, pinned %s' % (f, got, want))
    if A1PROD not in sys.path:
        sys.path.insert(0, A1PROD)
    return importlib.import_module('prod_A1_v3')


_MEMO = {}


def expect(liq_rows, trade_rows, coins, days):
    import pickle
    key = hashlib.sha256(pickle.dumps((liq_rows, trade_rows, list(coins), list(days)))).hexdigest()
    if key not in _MEMO:
        _MEMO[key] = _expect(liq_rows, trade_rows, coins, days)
    return _MEMO[key]


def _expect(liq_rows, trade_rows, coins, days):
    PR = producer(); out = {}
    with tempfile.TemporaryDirectory() as td:
        store = os.path.join(td, 'store'); packs = os.path.join(td, 'packs'); fx = os.path.join(td, 'forensics')
        os.makedirs(store); os.makedirs(packs)
        write_store(store, liq_rows, trade_rows, coins, days)
        for D in days:
            rd = os.path.join(fx, 'knowledge', 'roster'); os.makedirs(rd, exist_ok=True)
            p = os.path.join(rd, 'ROSTER_%s.csv' % PR.monday(D))
            if not os.path.exists(p):
                with open(p, 'w') as f:
                    f.write('coin,binance_symbol\n' + ''.join('%s,%sUSDT\n' % (c, c) for c in coins))
            res, _ = PR.day(D, store=store, packs=packs, forensics=fx)
            for code, sid in (('A1.S01', 'S01'), ('A1.S02', 'S02')):
                for coin, P, v, ka, stale, reason, fl in res[sid]:
                    out[(code, coin, P // (5 * US))] = (float('nan') if v is None else float(v), reason, bool(stale))
    return out


def same(a, b):
    """numbers at the type lab_days stores (A1 'v' <f8): equal floats, or both empty (NaN / None)"""
    fa = float('nan') if a is None else float(a); fb = float('nan') if b is None else float(b)
    return (math.isnan(fa) and math.isnan(fb)) or fa == fb


def days_of(t0, t1):
    out = []; d = _day(t0)
    while day_start(d) <= t1:
        out.append(d); d = _shift(d, 1)
    return out


def day_start(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def a1_arrays(liq_rows, trade_rows, coins, t0, t1):
    """{coin: (k0, xl, xs)}: the A1 producer's S01/S02 over the 5 s steps k0 .. t1 // 5 s (k0 = the first step after t0), NaN = empty"""
    ex = expect(liq_rows, trade_rows, coins, days_of(t0, t1)); out = {}
    k0, k1 = t0 // (5 * US) + 1, t1 // (5 * US)
    nan = (float('nan'), None, False)
    for c in coins:
        xl = [ex.get(('A1.S01', c, k), nan)[0] for k in range(k0, k1 + 1)]
        xs = [ex.get(('A1.S02', c, k), nan)[0] for k in range(k0, k1 + 1)]
        out[c] = (k0, xl, xs)
    return out, ex


SCOUT = os.environ.get('LIVELAYER_SCOUT_ALARMS', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/RESEARCH/tools/alarms')
A02_SET = (('main_G2_Q30', 2.0, 0.10, 6), ('card_G3_Q15', 3.0, 0.10, 3))


def ref_fires(k0, xl, xs):
    """the cards' own code (SCOUT a01_onset_v2 ffe90db2, a02_climax_v3 ded5b361, by sha) on built arrays: {(alarm, setting, side, k, onset_k)}
    side = the price push (+1 up: shorts forced), k global steps"""
    import numpy as np
    for f, p in (('a01_onset_v2.py', 'ffe90db285aa85c5'), ('a02_climax_v3.py', 'ded5b36195f4b1b5')):
        if sha16(os.path.join(SCOUT, f)) != p:
            raise SystemExit('REFUSED: %s is not %s' % (f, p))
    if SCOUT not in sys.path:
        sys.path.insert(0, SCOUT)
    A01 = importlib.import_module('a01_onset_v2'); A02 = importlib.import_module('a02_climax_v3')
    xl = np.asarray(xl, float); xs = np.asarray(xs, float); cl, cs = np.isfinite(xl), np.isfinite(xs)
    ons = A01.find(xl, cl, xs, cs, A01.LOOK); out = set()
    for k, side, *_ in ons:
        out.add(('A01', 'card', -side, k0 + k, k0 + k))
    for forced, x, cc in ((1, xl, cl), (-1, xs, cs)):
        F15 = A02.f15(x, cc); F60 = A01.sums60(x, cc); ks = sorted(o[0] for o in ons if o[1] == forced)
        for i, ka in enumerate(ks):
            ke = min(ka + A02.CAP, ks[i + 1] if i + 1 < len(ks) else len(x), len(x))
            for tag, g, d, q in A02_SET:
                r = A02.find_episode(F15, F60, ka, ke, g=g, d=d, q=q)
                if r:
                    out.add(('A02', tag, -forced, k0 + r[0], k0 + ka))
    return out
