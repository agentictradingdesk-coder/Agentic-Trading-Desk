"""OWNER: TREE (card TABLES-V2, step S4). derived_v2: the 47 lab readings of READINGS_V2 (28 'derived', 19 'rule' words) for every coin
and minute end of a day, from BINARY layer 0 and the stored readings of stored_v2, by C1's own rules: nowread_v3 c5f10e73 Reader.derived
(moment: no side, no cut), other_coins, wave_minutes, tags, closed, btc_push, grade_signed; nowread_v4 abcc2b04 (the same answers);
nowread_v5 ed. 8 (code 80818f1d): filled_grade for the tags' two fifths, us_open_ny for CLOCK, oi_<w>m_bn to 6 decimals, the 7 count rows.
The test oracle is C1 itself (tests/test_derived_v2.py: the real modules on planted text worlds), and the gate is v5b on real days.

THE FAST WAY RESTS ON FACTS OF THE BINARY DAY, each checked here; a day that breaks one is REFUSED (named), never built another way:
  F1 every row the 47 read has known_at <= as_of (a row is in force for every minute end at or after its as_of);
  F2 one row per (name, coin, as_of);
  F3 as_of on its step (60 s; A1 S04: 30 s) and inside its own file's day (so C1's day windows only add rows before the window);
  F4 A1 S08 / S09 values whole numbers (their sums are exact in float64, whatever the order).
With them: a window (a, u] holds every row with as_of in it; Series.at(t) is the last row with as_of <= t; other_coins and wave_minutes
read the minute rows as they are. Sums are made as Python's sum makes them: from 0, one value after the other in as_of order
(np.cumsum along each window), so the doubles are the same; '%.0f' is np.rint (both round the exact double half to even); '%.6f' is
Python's own format."""
import datetime
import os

import numpy as np
import polars as pl

US = 1_000_000
M = 60 * US
DAY_US = 86_400 * US
FORCE_USD = 50000.0
WAVE_USD = 100000.0
WIN_S = {'liq_coin_short_max30s_10m_grid': 600, 'net_60m': 3600, 'net_180m': 10800, 'net_360m': 21600, 'oi_60m_bn': 4200,
         'oi_180m_bn': 11400, 'oi_360m_bn': 22200, 'wave_minutes_15m_long': 900, 'wave_minutes_15m_short': 900,
         'other_coins_long_1m': 120, 'other_coins_short_1m': 120, 'other_coins_long_top': 120, 'other_coins_short_top': 120,
         'other_coins_long_rest': 120, 'other_coins_short_rest': 120}          # nowread_v3 lines 130 to 133
NYSE_HOLIDAYS = frozenset(('20250901', '20251127', '20251225', '20260101', '20260119', '20260216', '20260403', '20260525', '20260619',
                           '20260703', '20260907', '20261126', '20261225'))      # nowread_v5 ed. 8


class Refused(Exception):
    pass


def day_start_us(D):
    return int(datetime.datetime.strptime(D, '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def shift(D, n):
    return (datetime.datetime.strptime(D, '%Y%m%d') + datetime.timedelta(days=n)).strftime('%Y%m%d')


def value_text():
    k = pl.col('value_kind')
    return (pl.when(k == 0).then(pl.lit(''))
            .when(k == 1).then(pl.col('value_f64').cast(pl.String))
            .when(k == 2).then(pl.col('value_f64').cast(pl.Int64).cast(pl.String))
            .otherwise(pl.col('value_txt').fill_null('')))


def read_rows(root, days, part, names, coins=None, not_coins=()):
    """rows (name, coin, as_of_us, known_at_us, v text, x = float(v) or null, day) of one part on the days there, C1's kept rows only"""
    fr = []
    for d in days:
        p = os.path.join(root, 'day=%s' % d, '%s.parquet' % part)
        if not os.path.exists(p):
            continue
        q = (pl.scan_parquet(p).with_columns(pl.col('name').cast(pl.String), pl.col('coin').cast(pl.String))
             .filter(pl.col('name').is_in(names)))
        if coins is not None:
            q = q.filter(pl.col('coin').is_in(coins))
        if not_coins:
            q = q.filter(~pl.col('coin').is_in(list(not_coins)))
        fr.append(q.filter(pl.col('as_of_us').is_not_null() & pl.col('known_at_us').is_not_null())
                  .select('name', 'coin', 'as_of_us', 'known_at_us', value_text().alias('v'))
                  .with_columns(pl.col('v').cast(pl.Float64, strict=False).alias('x'), pl.lit(d).alias('day')).collect())
    if not fr:
        return pl.DataFrame(schema={'name': pl.String, 'coin': pl.String, 'as_of_us': pl.Int64, 'known_at_us': pl.Int64,
                                    'v': pl.String, 'x': pl.Float64, 'day': pl.String})
    return pl.concat(fr)


def any_rows(root, days):
    """v3's '#ROWS' (TREE, the seam LAB3 asked 2026-10-20T08:10:35Z for 6.18): {day: the coins with any A1 S08 / S09 line in the day's
    A1 file} (an empty set where the day has no A1 file). The body is build_derived's old inline read, unchanged; a maker on lab3.days
    replaces this module function (derived_v2.any_rows = ...) with Days.coins_with_rows, as it replaces read_rows."""
    out = {}
    for d in days:
        p = os.path.join(root, 'day=%s' % d, 'A1.parquet')
        out[d] = set() if not os.path.exists(p) else set(
            pl.scan_parquet(p).with_columns(pl.col('name').cast(pl.String), pl.col('coin').cast(pl.String))
            .filter(pl.col('name').is_in(['S08', 'S09'])).select('coin').unique().collect()['coin'].to_list())
    return out


def check_facts(rows, what, step_us, whole=False):
    """F1 to F4 on rows of one series kind; raises Refused naming the first break"""
    if rows.height == 0:
        return
    late = rows.filter(pl.col('known_at_us') > pl.col('as_of_us'))
    if late.height:
        r = late.row(0, named=True)
        raise Refused('F1 %s: %d rows known after their as_of (first %s %s as_of %d known %d)' % (what, late.height, r['name'], r['coin'],
                                                                                                r['as_of_us'], r['known_at_us']))
    dup = rows.group_by('name', 'coin', 'as_of_us').len().filter(pl.col('len') > 1)
    if dup.height:
        raise Refused('F2 %s: %d (name, coin, as_of) with more than one row' % (what, dup.height))
    off = rows.filter(pl.col('as_of_us') % step_us != 0)
    if off.height:
        raise Refused('F3 %s: %d rows off the %d s step' % (what, off.height, step_us // US))
    d0 = pl.col('day').str.to_datetime('%Y%m%d', time_zone='UTC').dt.epoch('us')
    out = rows.filter((pl.col('as_of_us') < d0) | (pl.col('as_of_us') >= d0 + DAY_US))
    if out.height:
        raise Refused('F3 %s: %d rows with an as_of outside their file\'s day' % (what, out.height))
    if whole:
        frac = rows.filter(pl.col('x').is_not_null() & (pl.col('x') > 0) & (pl.col('x') != pl.col('x').floor()))
        big = rows.filter(pl.col('x').is_not_null() & (pl.col('x').abs() >= 2.0 ** 47))
        if frac.height or big.height:
            raise Refused('F4 %s: %d positive values not whole, %d too large for exact sums' % (what, frac.height, big.height))


class Slots:
    """one series kind as dense arrays per coin over the slots [t0, t0 + n * step): x (0.0 where no value), has a row, has a value"""
    def __init__(self, rows, coins, t0, n, step):
        self.t0, self.n, self.step = t0, n, step
        ci = {c: i for i, c in enumerate(coins)}
        self.x = np.zeros((len(coins), n))
        self.row = np.zeros((len(coins), n), bool)
        self.val = np.zeros((len(coins), n), bool)
        if rows.height:
            r = rows.filter(pl.col('coin').is_in(list(ci)))
            c = np.array([ci[k] for k in r['coin'].to_list()], dtype=np.int64)
            s = ((r['as_of_us'].to_numpy() - t0) // step).astype(np.int64)
            ok = (s >= 0) & (s < n)
            xv = r['x'].is_not_null().to_numpy()                            # a value: float(text) is a number (NaN text too)
            x = r['x'].fill_null(0.0).to_numpy()
            self.row[c[ok], s[ok]] = True
            self.val[c[ok], s[ok]] = xv[ok]
            self.x[c[ok], s[ok]] = np.where(xv[ok], x[ok], 0.0)

    def index(self, t):
        return (np.asarray(t, dtype=np.int64) - self.t0) // self.step


def window_sum(sl, grid, w_us):
    """per coin and u: (any row in (u - w, u], number of values, the sum as Python's sum makes it) of the slots"""
    L = w_us // sl.step
    iu = sl.index(grid)
    idx = iu[:, None] + np.arange(-L + 1, 1)[None, :]
    okc = (idx >= 0) & (idx < sl.n)
    idx = np.clip(idx, 0, sl.n - 1)
    nc = sl.x.shape[0]
    anyrow = np.zeros((nc, len(grid)), bool)
    nval = np.zeros((nc, len(grid)), np.int64)
    tot = np.zeros((nc, len(grid)))
    zero = np.zeros((len(grid), 1))
    for c in range(nc):
        X = np.where(okc, sl.x[c][idx], 0.0)
        anyrow[c] = (sl.row[c][idx] & okc).any(axis=1)
        nval[c] = (sl.val[c][idx] & okc).sum(axis=1)
        tot[c] = np.cumsum(np.concatenate([zero, X], axis=1), axis=1)[:, -1]
    return anyrow, nval, tot


def window_max(sl, grid, w_us):
    L = w_us // sl.step
    iu = sl.index(grid)
    idx = iu[:, None] + np.arange(-L + 1, 1)[None, :]
    okc = (idx >= 0) & (idx < sl.n)
    idx = np.clip(idx, 0, sl.n - 1)
    nc = sl.x.shape[0]
    has = np.zeros((nc, len(grid)), bool)
    mx = np.zeros((nc, len(grid)))
    for c in range(nc):
        v = sl.val[c][idx] & okc
        has[c] = v.any(axis=1)
        mx[c] = np.where(v, sl.x[c][idx], -np.inf).max(axis=1)
    return has, mx


def last_at(sl, t, first_slot=0):
    """per coin, the slot of the last row with as_of <= t among slots >= first_slot (-1: none): Series.at under F1 and F2"""
    nc = sl.x.shape[0]
    pos = np.where(sl.row, np.arange(sl.n)[None, :], -1)
    if first_slot > 0:
        pos[:, :first_slot] = -1
    run = np.maximum.accumulate(pos, axis=1)
    it = sl.index(t)
    out = np.full((nc, len(it)), -1, np.int64)
    ok = (it >= 0)
    itc = np.clip(it, 0, sl.n - 1)
    out[:, ok] = run[:, itc[ok]]
    big = it >= sl.n
    if big.any():
        out[:, big] = run[:, -1][:, None]
    return out


def rint(a):
    return np.rint(a)


def fmt6(y):
    return float('%.6f' % y)


def btc_push_v(b15, b30, b60):
    """btc_push of nowread_v3 (lines 271 to 278), on arrays (NaN for None): '' when one is None"""
    none = np.isnan(b15) | np.isnan(b30) | np.isnan(b60)
    with np.errstate(invalid='ignore'):
        neg = (b15 < 0).astype(int) + (b30 < 0).astype(int) + (b60 < 0).astype(int)
        pos = (b15 > 0).astype(int) + (b30 > 0).astype(int) + (b60 > 0).astype(int)
        dn = ((b15 <= -0.3) | (b60 <= -0.5)) & (neg >= 2)
        up = ((b15 >= 0.3) | (b60 >= 0.5)) & (pos >= 2)
    return np.where(none, '', np.where(dn, 'DOWN', np.where(up, 'UP', 'NONE')))


def closed_v(oi, net):
    """closed of nowread_v3 (lines 256 to 262): '' when one is None; FLAT when either is 0"""
    none = np.isnan(oi) | np.isnan(net)
    flat = (oi == 0) | (net == 0)
    with np.errstate(invalid='ignore'):
        word = np.where(oi > 0, np.where(net > 0, 'LONGS_IN', 'SHORTS_IN'), np.where(net > 0, 'SHORTS_OUT', 'LONGS_OUT'))
    return np.where(none, '', np.where(flat, 'FLAT', word))


def grade_filled(v, cuts, none):
    """nowread_v5 filled_grade over nowread_v3 grade_signed, one value: v float or None; cuts {ck: float} (present, maybe empty) or
    None (no FIFTHS rows for the code and owner); none the none value or None"""
    if v is not None and none is not None and v == none:
        return 0
    if cuts is not None and all(cuts.get('c%d' % k) is None for k in (1, 2, 3, 4)):
        return None
    if v is None:
        return None
    if none is not None and v == none:
        return 0
    if cuts is None:
        return None
    sd = '-' if v < 0 else '+'
    cs = [cuts.get('c%d%s' % (k, sd)) for k in (1, 2, 3, 4)] if v != 0 else [None] * 4
    if all(c is None for c in cs):
        cs = [cuts.get('c%d' % k) for k in (1, 2, 3, 4)]
    g = 5
    for k, c in enumerate(cs, 1):
        if c is not None and abs(v) <= c:
            g = k
            break
    return -g if v < 0 else g


def ny_summer(u):
    t = datetime.datetime.fromtimestamp(u / US, datetime.timezone.utc)

    def sunday(month, n):
        d = datetime.datetime(t.year, month, 1, tzinfo=datetime.timezone.utc)
        return d + datetime.timedelta(days=(6 - d.weekday()) % 7 + 7 * (n - 1))
    return sunday(3, 2) + datetime.timedelta(hours=7) <= t < sunday(11, 1) + datetime.timedelta(hours=6)


def us_open_ny(u):
    t = datetime.datetime.fromtimestamp(u / US, datetime.timezone.utc)
    if t.weekday() >= 5 or t.strftime('%Y%m%d') in NYSE_HOLIDAYS:
        return False
    o = 13 * 60 + 30 if ny_summer(u) else 14 * 60 + 30
    m = t.hour * 60 + t.minute + t.second / 60.0 + t.microsecond / 6e7
    return o < m <= o + 30


def roster_of(rows_any, onboard, D):
    """nowread_v5 day_roster: coins with an A1 S08 / S09 row in the day's file, onboard on or before D; MARKET never"""
    day = '%s-%s-%s' % (D[:4], D[4:6], D[6:])
    return sorted(c for c in set(rows_any) if c != 'MARKET' and c in onboard and onboard[c] <= day)


def build_derived(D, coins, root, grid, st, prev_open, onboard, cuts, none_for):
    """{reading: (value array: float with NaN for empty (NUMBER) or str with '' (WORD), reason array of str)} for the 47, each array in
    the order coins x grid. st: {stored reading: array in that order} (NUMBER float with NaN for empty, WORD str with ''); prev_open:
    is D-1 open and built (C1's l0_day): else every window into it is WINDOW_NOT_WHOLE, and D-1 is never read; onboard {coin: date};
    cuts {(owner, code): {ck: float} or absent}; none_for(code, owner) -> float or None"""
    d0 = day_start_us(D)
    grid = np.asarray(grid, dtype=np.int64)
    nC, nU = len(coins), len(grid)
    days = [shift(D, -1), D] if prev_open else [D]
    t0 = d0 - DAY_US if prev_open else d0
    nmin = (d0 + DAY_US - t0) // M
    out = {}
    fl = lambda a: np.asarray(a, dtype=float).reshape(nC, nU)
    S = {k: (fl(v) if v.dtype != object and v.dtype.kind == 'f' else np.asarray(v, dtype=object).reshape(nC, nU)) for k, v in st.items()}
    U = np.broadcast_to(grid[None, :], (nC, nU))
    whole = lambda W: np.ones(nU, bool) if prev_open else (grid - W * US >= d0)

    def put(name, val, why):
        val = np.broadcast_to(np.asarray(val), (nC, nU))
        why = np.broadcast_to(np.asarray(why, dtype=object), (nC, nU))
        out[name] = (val.reshape(-1).copy(), why.reshape(-1).copy())

    def num(val, ok, why_empty):
        """a NUMBER row: the value where ok, else empty with its reason"""
        v = np.where(ok, val, np.nan)
        w = np.where(ok, '', why_empty).astype(object)
        return v, w

    # ---- other_coins_<side>_30s (A2 counts less 1 when the coin's own 30 s sum is above 0)
    for nm, a, own in (('other_coins_long_30s', 'coins_long_30s', 'coin_long_30s'), ('other_coins_short_30s', 'coins_short_30s', 'coin_short_30s')):
        cnt, o = S[a], S[own]
        ok = ~np.isnan(cnt) & ~np.isnan(o)
        with np.errstate(invalid='ignore'):
            val = np.trunc(np.where(ok, cnt, 0.0)) - (o > 0).astype(float)
        put(nm, *num(val, ok, 'NO_INPUT'))
    # ---- closed_bn, closed_hl
    for nm, oi in (('closed_bn', 'oi_10m_bn'), ('closed_hl', 'oi_10m_hl')):
        w = closed_v(S[oi], S['net_300s'])
        put(nm, w, np.where(w != '', '', 'NO_INPUT'))
    # ---- the coin series
    a1 = read_rows(root, days, 'A1', ['S04'], coins=coins)
    b1 = read_rows(root, days, 'B1', ['S01', 'S02'], coins=coins)
    e2 = read_rows(root, days, 'E2', ['S02'], coins=coins)
    check_facts(a1, 'A1 S04', 30 * US)
    check_facts(b1, 'B1 S01/S02', M)
    check_facts(e2, 'E2 S02', M)
    s04 = Slots(a1.filter(pl.col('name') == 'S04'), coins, t0, (d0 + DAY_US - t0) // (30 * US), 30 * US)
    has, mx = window_max(s04, grid, 600 * US)
    ok = has & whole(600)[None, :]
    put('liq_coin_short_max30s_10m_grid', np.where(ok, rint(np.where(has, mx, 0.0)), np.nan),
        np.where(ok, '', np.where(whole(600)[None, :], 'NO_ROWS', 'WINDOW_NOT_WHOLE')))
    sb = Slots(b1.filter(pl.col('name') == 'S01'), coins, t0, nmin, M)
    ss = Slots(b1.filter(pl.col('name') == 'S02'), coins, t0, nmin, M)
    so = Slots(e2.filter(pl.col('name') == 'S02'), coins, t0, nmin, M)
    for w in (60, 180, 360):
        rb, vb, tb = window_sum(sb, grid, w * M)
        rs, vs, ts = window_sum(ss, grid, w * M)
        wh = whole(w * 60)[None, :]
        ok = rb & wh
        put('net_%dm' % w, np.where(ok, rint(tb - ts), np.nan), np.where(ok, '', np.where(wh, 'NO_ROWS', 'WINDOW_NOT_WHOLE')))
        out['net_%dm_missing' % w] = ((np.maximum(w - vb, 0) + np.maximum(w - vs, 0)).astype(float).reshape(-1),
                                      np.full(nC * nU, '', dtype=object))
        # oi_<w>m_bn: E2 S02 at a = u - w and at u, on the series of the days {day(a - 600 s - 1 h), day(u)}
        a = grid - w * M
        with_prev = (a - 600 * US - 3600 * US) < d0
        first_D = (d0 - t0) // M
        ia_u, iu_u = last_at(so, a), last_at(so, grid)                         # with D-1 (when it is read at all)
        ia_d, iu_d = last_at(so, a, first_D), last_at(so, grid, first_D)       # D only
        ia = np.where(with_prev[None, :], ia_u, ia_d)
        iu = np.where(with_prev[None, :], iu_u, iu_d)
        cidx = np.arange(nC)[:, None]
        x0 = np.where((ia >= 0) & so.val[cidx, np.clip(ia, 0, None)], so.x[cidx, np.clip(ia, 0, None)], np.nan)
        x1 = np.where((iu >= 0) & so.val[cidx, np.clip(iu, 0, None)], so.x[cidx, np.clip(iu, 0, None)], np.nan)
        good = ~np.isnan(x0) & ~np.isnan(x1) & (x0 != 0) & (x1 != 0)
        wh = whole(WIN_S['oi_%dm_bn' % w])[None, :]
        ok = good & wh
        with np.errstate(divide='ignore', invalid='ignore'):
            y = 100 * (x1 / np.where(good, x0, 1.0) - 1)
        val = np.full((nC, nU), np.nan)
        val[ok] = [fmt6(z) for z in y[ok]]
        put('oi_%dm_bn' % w, val, np.where(ok, '', np.where(wh, 'NO_ROWS', 'WINDOW_NOT_WHOLE')))
    # ---- btc_push, hour_utc
    push = btc_push_v(S['btc_15m'], S['btc_30m'], S['btc_1h'])
    put('btc_push', push, np.where(push != '', '', 'NO_INPUT'))
    hh = np.array([datetime.datetime.fromtimestamp(u / US, datetime.timezone.utc).strftime('%H:%M:%S') for u in grid], dtype=object)
    put('hour_utc', np.broadcast_to(hh[None, :], (nC, nU)), np.full((nC, nU), '', dtype=object))
    # ---- every coin's A1 S08 / S09 minute rows (other coins, top, rest, wave minutes, the counts)
    liq = read_rows(root, days, 'A1', ['S08', 'S09'], not_coins=('MARKET',))
    any_rows_d = any_rows(root, days)                                           # seam 2 (LAB3 6.18): {day: coins}, looked up at call time
    check_facts(liq, 'A1 S08/S09', M, whole=True)
    lc = sorted(set(liq['coin'].to_list()) | set(coins))
    li = {c: i for i, c in enumerate(lc)}
    side = {}
    for sd, nm in (('long', 'S08'), ('short', 'S09')):
        r = liq.filter(pl.col('name') == nm)
        Sl = Slots(r, lc, t0, nmin, M)
        pos = Sl.val & (Sl.x > 0)
        A = np.where(pos, Sl.x, 0.0)                                           # each coin's dollars of the minute (0: none)
        tot_all = A.sum(axis=0)                                                # exact: whole numbers (F4)
        # the largest coin by (dollars, coin name): coin names in sorted order, so the last of the largest wins a tie
        key1 = np.where(pos, A, -1.0)                                          # top1: ties to the larger coin name (lc sorted)
        rev = key1[::-1]
        t1 = len(lc) - 1 - np.argmax(rev, axis=0)
        v1 = key1[t1, np.arange(nmin)]
        k2 = key1.copy()
        k2[t1, np.arange(nmin)] = -1.0
        rev2 = k2[::-1]
        t2 = len(lc) - 1 - np.argmax(rev2, axis=0)
        v2 = k2[t2, np.arange(nmin)]
        mx = np.where(v1 > 0, v1, 0.0)
        W = (tot_all >= WAVE_USD) & (tot_all - mx >= FORCE_USD)               # a wave minute
        iu = Sl.index(grid)
        cI = np.array([li[c] for c in coins])
        own = A[cI][:, iu]                                                     # (nC, nU)
        tot = tot_all[iu][None, :] - own
        is1 = (t1[iu][None, :] == cI[:, None])
        tv = np.where(is1, v2[iu][None, :], v1[iu][None, :])
        tci = np.where(is1, t2[iu][None, :], t1[iu][None, :])
        has_top = tv > 0
        tvv = np.where(has_top, tv, 0.0)
        names = np.array(lc, dtype=object)
        top = np.where(has_top, names[tci], '-')
        wh = whole(120)[None, :]
        topw = np.array(['%s %.0f' % (a_, b_) for a_, b_ in zip(top.reshape(-1), rint(tvv).reshape(-1))], dtype=object).reshape(nC, nU)
        put('other_coins_%s_1m' % sd, np.where(wh, rint(tot), np.nan), np.where(wh, '', 'WINDOW_NOT_WHOLE'))
        put('other_coins_%s_top' % sd, np.where(wh, topw, ''), np.where(wh, '', 'WINDOW_NOT_WHOLE'))
        put('other_coins_%s_rest' % sd, np.where(wh, rint(tot - tvv), np.nan), np.where(wh, '', 'WINDOW_NOT_WHOLE'))
        jj = iu[:, None] - np.arange(15)[None, :]
        wv = np.where(jj >= 0, W[np.clip(jj, 0, None)], False).sum(axis=1)
        wh15 = whole(900)
        put('wave_minutes_15m_%s' % sd, np.broadcast_to(np.where(wh15, wv.astype(float), np.nan)[None, :], (nC, nU)),
            np.broadcast_to(np.where(wh15, '', 'WINDOW_NOT_WHOLE').astype(object)[None, :], (nC, nU)))
        # the counts: the day's roster coins with no valued row at the minute (any value, 0 included)
        P = Sl.val
        fday = np.array([shift(D, -1) if t0 + k * M < d0 else D for k in range(nmin)])
        rost = {d: roster_of(any_rows_d[d], onboard, d) for d in days}
        inR = {d: np.array([c in set(rost[d]) for c in lc]) for d in days}
        nR = {d: int(inR[d].sum()) for d in days}
        miss_all = np.array([nR[fday[k]] - int((P[:, k] & inR[fday[k]]).sum()) for k in range(nmin)])
        # other_coins_<side>_1m_missing: m = u (a day D minute): every roster coin but the coin itself
        inD = inR[D]
        ownR = inD[cI][:, None]
        ownP = P[cI][:, iu]
        cm = (miss_all[iu][None, :] - (ownR & ~ownP).astype(int))
        out['other_coins_%s_1m_missing' % sd] = (cm.astype(float).reshape(-1), np.full(nC * nU, '', dtype=object))
        wm = np.where(jj >= 0, miss_all[np.clip(jj, 0, None)], 0).sum(axis=1)
        out['wave_minutes_15m_%s_missing' % sd] = (np.broadcast_to(wm.astype(float)[None, :], (nC, nU)).reshape(-1).copy(),
                                                   np.full(nC * nU, '', dtype=object))
        side[sd] = True
    # ---- the two fifths the tags read (made inside derived, then retired by v5): filled_grade
    def fifth(vals, owner_of, code):
        g = np.full((nC, nU), np.nan)
        for i, c in enumerate(coins):
            ow = owner_of(c)
            cu = cuts.get((ow, code))
            nv = none_for(code, ow)
            memo = {}
            for j in range(nU):
                x = vals[i, j]
                key = None if np.isnan(x) else x
                if key not in memo:
                    memo[key] = grade_filled(key, cu, nv)
                r = memo[key]
                g[i, j] = np.nan if r is None else r
        return g
    fw = fifth(S['whale_net_300s'], lambda c: c, 'B1.S04')
    fb = fifth(S['btc_net_300s'], lambda c: 'BTC', 'B1.S03')
    # ---- the tags (nowread_v3 tags, side None: both sides)
    V = lambda k: out[k][0].reshape(nC, nU).astype(float) if k in out else S[k]
    tag = {}
    pushw = out['btc_push'][0].reshape(nC, nU)
    dial = S['dial_15m']
    oi10 = S['oi_10m_bn']
    for sd in ('LONG', 'SHORT'):
        lg, sfx, sg = sd == 'LONG', '_' + sd, (1 if sd == 'SHORT' else -1)
        lo = 'long' if lg else 'short'
        own = S['coin_long_60s' if lg else 'coin_short_60s']
        tot, rest = V('other_coins_%s_1m' % lo), V('other_coins_%s_rest' % lo)
        oth = V('other_coins_long_30s' if lg else 'other_coins_short_30s')
        wq = V('wave_minutes_15m_%s' % lo)
        n_cf, n_mf, n_wv = np.isnan(own), np.isnan(tot) | np.isnan(rest), np.isnan(wq)
        with np.errstate(invalid='ignore'):
            cf = own > 0
            mf = (tot >= FORCE_USD) & (rest >= FORCE_USD)
            wv = wq > 0
        yn = lambda b, none: (np.where(none, '', np.where(b, 'YES', 'NO')).astype(object), np.where(none, 'NO_INPUT', '').astype(object))
        tag['COIN_FORCED' + sfx] = yn(cf, n_cf)
        tag['MARKET_FORCED' + sfx] = yn(mf, n_mf)
        tag['WAVE' + sfx] = yn(wv, n_wv)
        ch = S['context_hours']
        chs = np.where(ch == None, '', ch).astype(object)                     # noqa: E711
        tag['TREND_HOURS' + sfx] = (chs, np.where(chs != '', '', 'NO_INPUT').astype(object))
        nin = n_cf | n_mf | n_wv | np.isnan(dial) | np.isnan(oth) | (pushw == '')
        with np.errstate(invalid='ignore'):
            q = (~mf) & (~wv) & (oth == 0) & (pushw == 'NONE') & (dial < 0.3) & (~cf)
            chp = (dial >= 0.3) & (~cf) & (~mf)
        tag['QUIET' + sfx] = (np.where(nin, '', np.where(q, 'YES', 'NO')).astype(object), np.where(nin, 'NO_INPUT', '').astype(object))
        tag['CHOP' + sfx] = (np.where(nin, '', np.where(chp, 'YES', 'NO')).astype(object), np.where(nin, 'NO_INPUT', '').astype(object))
        nbt = np.isnan(fw) | np.isnan(oi10)
        with np.errstate(invalid='ignore'):
            bt = (sg * fw >= 4) & (oi10 > 0)
        tag['BIG_TAKER' + sfx] = (np.where(nbt, '', np.where(bt, 'YES', 'NO')).astype(object), np.where(nbt, 'NO_INPUT', '').astype(object))
        nbp = np.isnan(fb) | (pushw == '')
        with np.errstate(invalid='ignore'):
            bp = (pushw == ('UP' if sg > 0 else 'DOWN')) & (sg * fb >= 4)
        tag['BTC_PUSHERS' + sfx] = (np.where(nbp, '', np.where(bp, 'YES', 'NO')).astype(object),
                                    np.where(np.isnan(fb), 'NO_INPUT', '').astype(object))
    tag['TREND_NOW'] = (pushw.astype(object), np.where(pushw != '', '', 'NO_INPUT').astype(object))
    tp, tsn = S['min_to_print'], S['min_since_print']
    with np.errstate(invalid='ignore'):
        pr = (~np.isnan(tp) & (tp <= 15)) | (~np.isnan(tsn) & (tsn <= 30))
    uo = np.array([us_open_ny(int(u)) for u in grid])[None, :]
    clock = np.where(pr & uo, 'PRINT+US_OPEN', np.where(pr, 'PRINT', np.where(uo, 'US_OPEN', 'NONE'))).astype(object)
    tag['CLOCK'] = (clock, np.full((nC, nU), '', dtype=object))
    z, p15 = S['news_burst_z'], S['print_within_15m']
    nn = np.isnan(z) & np.isnan(p15)
    with np.errstate(invalid='ignore'):
        yes = (p15 == 1) | (~np.isnan(z) & (z >= 3))
    tag['NEWS'] = (np.where(nn, '', np.where(yes, 'YES', 'NO')).astype(object), np.where(nn, 'NO_INPUT', '').astype(object))
    for k, (v, w) in tag.items():
        out[k] = (np.asarray(v).reshape(-1), np.asarray(w).reshape(-1))
    return out


def cuts_from_fifths(root, D, codes):
    """{(owner, code): {ck: float}}: the FIFTHS rows of D as nowread_v4's coin_day keeps them (name '<code>|c1'..'c4' with an optional
    sign, a code of the readings; a row with an empty value makes the code present with no cut)"""
    import re
    p = os.path.join(root, 'day=%s' % D, 'FIFTHS.parquet')
    out = {}
    if not os.path.exists(p):
        return out
    pat = '^(%s)[|]c[1-4][+-]?$' % '|'.join(re.escape(c) for c in sorted(codes))
    f = (pl.scan_parquet(p).with_columns(pl.col('name').cast(pl.String), pl.col('coin').cast(pl.String))
         .filter(pl.col('name').str.contains(pat)).select('name', 'coin', value_text().alias('v')).collect())
    for nm, coin, v in f.iter_rows():
        m, ck = nm.split('|')
        cm = out.setdefault((coin, m), {})
        if v != '':
            cm[ck] = float(v)
    return out


def none_table(reg_dir):
    """nowread_v3 _none_values and none_for over the registers FIFTHS_NONE_V1.tsv and FIFTHS_NONE_VALUE_V1.tsv"""
    import csv
    no, val = {}, {}
    try:
        with open(os.path.join(reg_dir, 'FIFTHS_NONE_V1.tsv')) as fh:
            for r in csv.DictReader((l for l in fh if not l.startswith('#')), delimiter='\t'):
                no['%s.%s' % (r['producer'], r['name'])] = None
        with open(os.path.join(reg_dir, 'FIFTHS_NONE_VALUE_V1.tsv')) as fh:
            for r in csv.DictReader((l for l in fh if not l.startswith('#')), delimiter='\t'):
                val[('%s.%s' % (r['producer'], r['name']), r['owner'])] = float(r['none_value'])
    except OSError:
        pass

    def none_for(code, owner):
        if code in no:
            return None
        return val.get((code, owner), val.get((code, '*'), 0.0))
    return none_for
