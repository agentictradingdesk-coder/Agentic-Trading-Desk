"""prod_HLPX_v1 (BUILD3, 24 Oct 2026; producer-design V1.3 step 5; PRODUCERS_HL_PLAN V1.3: builder BUILD3, tester TEST1): Hyperliquid
trade prices every 5 s, from the node fills. Built from the signed cards (LAB1 07:33:28Z + QUANT 07:35:04Z):
RAWCHECK/notes/BUILD/HLPX/PRODUCER_HLPX_V1.yaml cdab768e, HP1_V1.yaml bebfe75a, ARCH_HLPX_V1.md af757bb1, with the rulings that go into
the cards' edition 2 at landing: STRATEGY 08:08:18Z + LAB1 08:11:11Z (the add-on contract grid; the chained CARRY; D-1 not built = HOLE)
and LAB1 08:06:23Z (a day's tail not complete = HOLE). Interface: INTERFACE_HLPX_V1.md (this folder). The code follows the cards and those
rulings; where they differ, they win and this file is the defect.
  CLOCK  u_k = D 00:00:00 + 5 s x k, k = 0..17,279 (addon_contract_v1.grid: 00:00:00 to 23:59:55); as_of = known_at = u
         (MODEL_AVAILABLE_AT, 1 s delay). A trade with block time b counts at the one u with u - 6 s < b <= u - 1 s,
         k = ceil((b - D0 + 1 s) / 5 s); day D covers b in (D0 - 6 s, D0 + 24 h - 6 s], so D-1's last 6 s (D-1's file) are read.
  TRADE  a fill row with side B (the buyer row: each trade once, HP1 E2) of a mapped PERP coin, never a dir 'Settlement' row (a delisting
         settlement closes every position at one price: no trade; QUANT 09:50:42Z MUST); px, sz as the reader parsed them.
  NAMES  S03 = the buyer rows of the window; S04 = sum(px x sz); S02 = S04 / sum(sz) when S03 > 0, else EMPTY NO_TRADE; S01 = the px of
         the last buyer row (by block_number, then file, then the reader's row order) with b <= u - 1 s, when u - b <= 60 s: in the window,
         or CARRIED from an earlier bin, from D-1, or from the chained CARRY (flag CARRIED; stale = 1 when the carried trade is > 5 s old).
  CARRY  carry_in = D-1's carry_out: {hl coin: (px, b)} = the last buyer row per coin ever seen, up to b <= D-1's last covered time.
         carry_out(D) = carry_in updated by D's buyer rows with b <= D0 + 24 h - 6 s (D+1 reads D's last 6 s from D's file itself).
  EMPTY  HOLE (all names): the window touches a HOLE hour of D or of D-1, D-1's tail when it is not complete (its last second, from
         D/0.lz4's head), or D-1 time when D-1 is not built. S01: STALE_PRICE past 60 s; with D-1 not built, S01 stays HOLE until D's
         first trade of the coin (unknown, never NO_HISTORY); NO_HISTORY = no trade since 1 Sep 2025, claimed only on the first day or with
         a chained carry_in (a coin absent from it never traded); with neither, a coin with no known trade is STALE_PRICE.
  Vectorised: one sort of the buyer rows by (coin, bin, block_number, file, row), np.bincount per coin for counts and sums, the last trade
  per bin from the group ends, the carry by np.maximum.accumulate over the bins that traded; the only Python loop is over coins."""
import datetime as dt
import os

import numpy as np

STEP_US, DELAY_US, WIN_US, N_PTS, MAX_AGE_US, STALE_US = 5_000_000, 1_000_000, 6_000_000, 17_280, 60_000_000, 5_000_000
DAY_US, HOUR_US = 86_400_000_000, 3_600_000_000
FIRST_DAY = '20250901'
GROUP, EDITION = 'HLPX', 1
NAMES = ('S01', 'S02', 'S03', 'S04')
LABELS = {'S01': 'hl_last_px', 'S02': 'hl_vwap_5s', 'S03': 'hl_trades_5s', 'S04': 'hl_notional_5s'}
KINDS = {'S01': 'float', 'S02': 'float', 'S03': 'whole', 'S04': 'float'}
REASONS = {'S01': ('HOLE', 'STALE_PRICE', 'NO_HISTORY'), 'S02': ('HOLE', 'NO_TRADE'), 'S03': ('HOLE',), 'S04': ('HOLE',)}
MAX_STALENESS_S = {'S01': 60, 'S02': 5, 'S03': 5, 'S04': 5}
CARDS = {'PRODUCER_HLPX_V1': ('team/RAWCHECK/notes/BUILD/HLPX/PRODUCER_HLPX_V1.yaml', 'cdab768e4e37efa1'),
         'HP1': ('team/RAWCHECK/notes/BUILD/HLPX/HP1_V1.yaml', 'bebfe75af1e72ff6'),
         'ARCH': ('team/RAWCHECK/notes/BUILD/HLPX/ARCH_HLPX_V1.md', 'af757bb1b72ebc89')}
COLS = ('block_time_us', 'block_number', 'coin', 'px', 'sz', 'side', 'tid')
MARKET_TRADES = ('Open Long', 'Open Short', 'Close Long', 'Close Short', 'Long > Short', 'Short > Long', 'Liquidated Cross Long',
                 'Liquidated Isolated Long', 'Liquidated Cross Short', 'Liquidated Isolated Short', 'Auto-Deleveraging')
# LAB1 09:51:50Z (QUANT 09:50:42Z): only HF3_V3's market-trade dir words are trades; any other word (Settlement, Net Child Vaults, a new one)
# is left out, flagged UNMAPPED_DIR and counted, never priced. A table without dir (planted tests) counts every buyer row.


def day0_us(day):
    return int(dt.datetime.strptime(day, '%Y%m%d').replace(tzinfo=dt.timezone.utc).timestamp()) * 1_000_000


def grid(day):
    """the 17,280 points u of day D (addon_contract_v1.grid), int64 microseconds"""
    return day0_us(day) + STEP_US * np.arange(N_PTS, dtype=np.int64)


def _text(fills, k, n):
    """(codes int, dictionary U) of a text column: pyarrow's hash dictionary on a table (no Python string per row), np.unique on arrays"""
    if hasattr(fills, 'column'):
        if k not in fills.column_names:
            return np.zeros(n, np.int64), np.array(['PERP'])
        d = fills.column(k).combine_chunks().dictionary_encode()
        return d.indices.to_numpy(zero_copy_only=False).astype(np.int64), np.asarray(d.dictionary.to_pylist(), dtype='U')
    if k not in fills:
        return np.zeros(n, np.int64), np.array(['PERP'])
    dic, codes = np.unique(np.asarray(fills[k]).astype('U'), return_inverse=True)
    return codes.astype(np.int64), dic


def _arrays(fills):
    """the columns as numpy arrays (a dict of arrays or a pyarrow table) with the text columns coin, side, coin_kind as (codes,
    dictionary), the mask of PERP buyer rows, and the reader's row order; None when no rows"""
    if fills is None:
        return None
    if isinstance(fills, dict) and '_bp' in fills:                                     # already converted (run_day converts once)
        return fills
    if hasattr(fills, 'column') and fills.num_rows:                                     # a reader table: keep the buyer rows first
        import pyarrow as pa, pyarrow.compute as pc                                      # (half the rows; the reader's order kept)
        m = pc.equal(fills.column('side'), 'B')
        if 'coin_kind' in fills.column_names:
            m = pc.and_(m, pc.equal(fills.column('coin_kind'), 'PERP'))
        fills = fills.filter(m)
    get = (lambda k: fills.column(k).to_numpy(zero_copy_only=False)) if hasattr(fills, 'column') else (lambda k: np.asarray(fills[k]))
    n = fills.num_rows if hasattr(fills, 'num_rows') else len(fills['block_time_us'])
    if n == 0:
        return None
    a = {k: get(k) for k in ('block_time_us', 'block_number', 'px', 'sz', 'tid')}
    a['block_time_us'] = a['block_time_us'].astype(np.int64); a['block_number'] = a['block_number'].astype(np.int64)
    a['px'] = a['px'].astype(np.float64); a['sz'] = a['sz'].astype(np.float64)
    a['row'] = np.arange(n, dtype=np.int64)
    a['cc'], a['_coins'] = _text(fills, 'coin', n)
    sc, sd = _text(fills, 'side', n); kc, kd = _text(fills, 'coin_kind', n)
    a['_bp'] = (sd == 'B')[sc] & (kd == 'PERP')[kc]                                     # a PERP buyer row (one row per trade)
    a['_um'] = np.zeros(n, bool)
    if (hasattr(fills, 'column_names') and 'dir' in fills.column_names) or (isinstance(fills, dict) and 'dir' in fills):
        dc, dd = _text(fills, 'dir', n); trade = np.isin(dd, MARKET_TRADES)[dc]
        a['_um'] = a['_bp'] & ~trade; a['_bp'] &= trade                                   # UNMAPPED_DIR: counted, never a trade
    return a


def _concat(parts):
    """one arrays dict from the per-hour arrays of _arrays (reader order kept: each part's rows after the previous part's)"""
    parts = [p for p in parts if p is not None]
    if not parts:
        return None
    coins = np.unique(np.concatenate([p['_coins'] for p in parts]))
    out = {k: np.concatenate([p[k] for p in parts]) for k in ('block_time_us', 'block_number', 'px', 'sz', 'tid', '_bp', '_um')}
    out['cc'] = np.concatenate([np.searchsorted(coins, p['_coins'])[p['cc']] for p in parts]); out['_coins'] = coins
    off = np.cumsum([0] + [len(p['row']) for p in parts[:-1]])
    out['row'] = np.concatenate([p['row'] + o for p, o in zip(parts, off)])
    return out


def _mask(a, lo_us, hi_us, hl_coins, which='_bp'):
    b = a['block_time_us']
    return a[which] & (b > lo_us) & (b <= hi_us) & np.isin(a['_coins'], hl_coins)[a['cc']]


def _unmapped(A, P, d0, hl_sorted):
    """[coin index, point] counts of the buyer rows whose dir word is not a market-trade word (UNMAPPED_DIR), by the same windows"""
    um = np.zeros((len(hl_sorted), N_PTS), np.int64)
    for a, lo, hi in ((P, d0 - WIN_US, d0), (A, d0 - WIN_US, d0 + DAY_US - WIN_US)):
        if a is None or not a['_um'].any():
            continue
        m = _mask(a, lo, hi, hl_sorted, '_um')
        k = -((d0 - DELAY_US - a['block_time_us'][m]) // STEP_US); ci = np.searchsorted(hl_sorted, a['_coins'])[a['cc'][m]]
        np.add.at(um, (ci, k), 1)
    return um


def _buyers(a, lo_us, hi_us, hl_coins, cols=('block_time_us', 'block_number', 'px', 'sz', 'row')):
    """the buyer rows of the mapped perp coins with lo < b <= hi; 'ci' = the coin's index in sorted(hl_coins) (no text per row)"""
    if a is None:
        return None
    keep = _mask(a, lo_us, hi_us, hl_coins)
    if not keep.any():
        return None
    out = {k: a[k][keep] for k in cols}
    out['ci'] = np.searchsorted(np.sort(np.asarray(hl_coins, dtype='U')), a['_coins'])[a['cc'][keep]].astype(np.int32)
    return out


def _last(a, hi_us, hl_coins):
    """{hl coin: (px, b)}: the last buyer row per coin with b <= hi (by block_number, then row order)"""
    r = _buyers(a, -1, hi_us, hl_coins)
    if r is None:
        return {}
    hs = np.sort(np.asarray(hl_coins, dtype='U'))
    o = np.lexsort((r['row'], r['block_number'], r['ci'])); c, px, bt = r['ci'][o], r['px'][o], r['block_time_us'][o]
    end = np.r_[c[1:] != c[:-1], True]
    return {str(hs[k]): (float(p), int(t)) for k, p, t in zip(c[end], px[end], bt[end])}


def _merge(old, new):
    out = dict(old or {})
    for k, v in new.items():
        if k not in out or v[1] >= out[k][1]:
            out[k] = v
    return out


def carry_out(day, fills, carry_in, coin_map):
    """D's CARRY for D+1: carry_in updated by D's buyer rows with b <= D0 + 24 h - 6 s (D's last covered time)"""
    hl = np.array(sorted(k for k, v in coin_map.items() if v is not None), dtype='U')
    return _merge(carry_in, _last(_arrays(fills), day0_us(day) + DAY_US - WIN_US, hl))


def hole_points(day, hole_hours, prev_hole_hours, prev_built, prev_tail_complete=True):
    """bool[17280]: the window (u - 6 s, u - 1 s] touches a HOLE hour [H:00, H+1:00) of D or of D-1, D-1's last second when its tail is
    not complete, or D-1 time when D-1 is not built"""
    u = grid(day); d0 = day0_us(day); lo = u - WIN_US; hi = u - DELAY_US
    spans = [(d0 + h * HOUR_US, d0 + (h + 1) * HOUR_US) for h in hole_hours or ()]
    if prev_built:
        spans += [(d0 - DAY_US + h * HOUR_US, d0 - DAY_US + (h + 1) * HOUR_US) for h in prev_hole_hours or ()]
        if not prev_tail_complete:
            spans.append((d0 - DELAY_US, d0))
    else:
        spans.append((d0 - DAY_US, d0))
    hole = np.zeros(N_PTS, bool)
    for a, z in spans:
        hole |= (hi >= a) & (lo < z - 1)                                                 # (lo, hi] meets [a, z): hi >= a and lo < z - 1 us
    return hole


def compute_day(day, fills, prev_fills, hole_hours, prev_hole_hours, coin_map, prev_built=True, carry_in=None, prev_tail_complete=True,
                carry_chained=None):
    d0 = day0_us(day); u = grid(day)
    pairs = sorted(((hl, ours) for hl, ours in coin_map.items() if ours is not None), key=lambda kv: kv[1])
    hl_coins = np.array([hl for hl, _ in pairs], dtype='U')
    A, P = _arrays(fills), (_arrays(prev_fills) if prev_built else None)
    rows = []
    for src, r in ((0, _buyers(P, d0 - WIN_US, d0, hl_coins)), (1, _buyers(A, d0 - WIN_US, d0 + DAY_US - WIN_US, hl_coins))):
        if r is not None:                                                                # src 0 = D-1's file, 1 = D's
            r['src'] = np.full(len(r['row']), src, np.int64); rows.append(r)
    T = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]} if rows else None
    del rows
    if T is not None:
        T['k'] = (-((d0 - DELAY_US - T['block_time_us']) // STEP_US)).astype(np.int32)  # ceil((b - D0 + 1 s) / 5 s), in 0..17279
    carry = _merge(carry_in if prev_built else None, _last(P, d0 - WIN_US, hl_coins))   # known before D's first window
    hole = hole_points(day, hole_hours, prev_hole_hours, prev_built, prev_tail_complete)
    chained = day <= FIRST_DAY or (prev_built and carry_in is not None and carry_chained is not False)   # absent = never traded
    out = {}
    span = {}
    hl_sorted = np.sort(hl_coins)
    if T is not None:                                                                    # one sort: coin, bin, block_number, file, row
        o = np.lexsort((T['row'], T['src'], T['block_number'], T['k'], T['ci']))
        ci = T['ci'][o]; T = {k: T[k][o] for k in ('k', 'block_time_us', 'px', 'sz')}      # only what the names need, the rest freed
        cut = np.flatnonzero(np.r_[True, ci[1:] != ci[:-1], True])
        span = {str(hl_sorted[ci[a]]): (a, z) for a, z in zip(cut[:-1], cut[1:])}; del ci, o
    um = _unmapped(A, P, d0, hl_sorted)
    for hl, ours in pairs:
        n3 = np.zeros(N_PTS); usd = np.zeros(N_PTS); szs = np.zeros(N_PTS)
        lpx = np.full(N_PTS, np.nan); lt = np.full(N_PTS, -1, np.int64)
        if hl in span:
            a, z = span[hl]
            k, b, px, sz = T['k'][a:z], T['block_time_us'][a:z], T['px'][a:z], T['sz'][a:z]
            n3 = np.bincount(k, minlength=N_PTS).astype(float); usd = np.bincount(k, weights=px * sz, minlength=N_PTS)
            szs = np.bincount(k, weights=sz, minlength=N_PTS)
            last = np.r_[k[1:] != k[:-1], True]
            lpx[k[last]] = px[last]; lt[k[last]] = b[last]
        traded = n3 > 0
        pos = np.maximum.accumulate(np.where(traded, np.arange(N_PTS), -1))
        cpx, ct = carry.get(hl, (np.nan, -1))
        s1 = np.where(pos >= 0, lpx[np.maximum(pos, 0)], cpx)
        t1 = np.where(pos >= 0, lt[np.maximum(pos, 0)], ct)
        have = t1 >= 0
        age = np.where(have, u - t1, -1)
        none = 'HOLE' if not prev_built else ('NO_HISTORY' if chained else 'STALE_PRICE')
        r1 = np.where(hole, 'HOLE', np.where(~have, none, np.where(age > MAX_AGE_US, 'STALE_PRICE', ''))).astype(object)
        r2 = np.where(hole, 'HOLE', np.where(traded, '', 'NO_TRADE')).astype(object)
        r34 = np.where(hole, 'HOLE', '').astype(object)
        ok1 = r1 == ''
        carried = ok1 & ~traded
        S = dict(S01=np.where(ok1, s1, np.nan), S02=np.where(r2 == '', usd / np.where(traded, szs, 1.0), np.nan),
                 S03=np.where(hole, np.nan, n3), S04=np.where(hole, np.nan, usd))
        out[ours] = dict(u_us=u, empty_reason=dict(S01=r1, S02=r2, S03=r34, S04=r34.copy()),
                         flags=np.where(carried, np.where(um[np.searchsorted(hl_sorted, hl)] > 0, 'CARRIED,UNMAPPED_DIR', 'CARRIED'),
                                        np.where(um[np.searchsorted(hl_sorted, hl)] > 0, 'UNMAPPED_DIR', '')).astype(object),
                         unmapped_dir=um[np.searchsorted(hl_sorted, hl)], stale=(carried & (age > STALE_US)).astype(np.int8),
                         age_s=np.where(ok1, age / 1e6, np.nan), **S)
    return out


def raw_check(day, out, fills, prev_fills, hole_hours, coin_map, prev_built=True, rel=1e-6):
    """the producer card's raw_check (a)-(c), per day BEFORE any write; -> {'ok', 'lines', 'named'}. An independent path: each buyer row is
    placed by the window rule (u - 6 s < b <= u - 1 s) with searchsorted on the grid, not by the kernel's bin arithmetic.
    (a) per coin: the distinct tids of the buyer rows with b in (D0 - 6 s, D0 + 24 h - 6 s] whose point is not HOLE = sum(S03), exactly;
    (b) the sum of px x sz over those rows = sum(S04) within rel; (c) each HOLE hour of D gives EMPTY HOLE on D's points whose window
    touches it (721 for an inner hour, 719 for hour 23 whose last 2 points are D+1's) on all four names, never 0."""
    d0 = day0_us(day); u = grid(day); lines = []; named = []; ok = True
    hl_of = {ours: hl for hl, ours in coin_map.items() if ours is not None}
    A, P = _arrays(fills), (_arrays(prev_fills) if prev_built else None)
    pieces = []; hs = np.sort(np.array(list(hl_of.values()), dtype='U'))
    for a in (A, P):
        if a is None:
            continue
        m = _mask(a, d0 - WIN_US, d0 + DAY_US - WIN_US, hs)
        b = a['block_time_us'][m]; j = np.searchsorted(u, b + DELAY_US)                    # the first u with u >= b + 1 s ...
        assert ((u[j] - WIN_US < b) & (b <= u[j] - DELAY_US)).all()                      # ... is the one point whose window holds b
        pieces.append((np.searchsorted(hs, a['_coins'])[a['cc'][m]].astype(np.int32), j.astype(np.int32), a['tid'][m].astype(np.int64),
                       a['px'][m] * a['sz'][m]))
    allc = np.concatenate([p[0] for p in pieces]) if pieces else np.array([], np.int32)
    allj = np.concatenate([p[1] for p in pieces]) if pieces else np.array([], np.int64)
    allt = np.concatenate([p[2] for p in pieces]) if pieces else np.array([], np.int64)
    allu = np.concatenate([p[3] for p in pieces]) if pieces else np.array([], np.float64)
    order = np.argsort(allc, kind='stable'); allc, allj, allt, allu = allc[order], allj[order], allt[order], allu[order]
    cut = np.flatnonzero(np.r_[True, allc[1:] != allc[:-1], True]) if len(allc) else np.array([0, 0])
    by = {str(hs[allc[a]]): (a, z) for a, z in zip(cut[:-1], cut[1:])} if len(allc) else {}; del pieces
    for ours in sorted(out):
        o = out[ours]; hl = hl_of[ours]; a, z = by.get(hl, (0, 0))
        keep = o['empty_reason']['S03'][allj[a:z]] != 'HOLE'
        tids = np.unique(allt[a:z][keep]); want = float(allu[a:z][keep].sum()); nrows = int(keep.sum())
        got_n = float(np.nansum(o['S03'])); got_usd = float(np.nansum(o['S04']))
        a_ok = got_n == len(tids); b_ok = abs(got_usd - want) <= rel * max(1.0, abs(want))
        ok &= a_ok and b_ok
        lines.append('%s (a) trades %d vs distinct tids %d %s; (b) usd %.6f vs %.6f %s' % (
            ours, got_n, len(tids), 'OK' if a_ok else 'DIFFER', got_usd, want, 'OK' if b_ok else 'DIFFER'))
        if nrows != len(tids):
            named.append('%s: %d buyer rows for %d distinct tids (a tid with two buyer rows)' % (ours, nrows, len(tids)))
        exp = np.zeros(N_PTS, bool)
        for h in hole_hours or ():
            a0 = d0 + h * HOUR_US; exp |= (u - DELAY_US >= a0) & (u - WIN_US < a0 + HOUR_US - 1)
        for n in NAMES:
            got = o['empty_reason'][n] == 'HOLE'; miss = int((exp & ~got).sum())
            if miss or np.any(o[n][exp] == 0):
                ok = False; lines.append('%s (c) %s: %d HOLE points not EMPTY HOLE: REFUSED' % (ours, n, miss))
    return dict(ok=bool(ok), lines=lines, named=named)


# ---------------------------------------------------------------- write: the one writer (lab3.write.write_part), candidate store only
LAB3_CODE = os.path.realpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', '..', 'LAB3', 'code'))
CANDIDATE_ROOT = '${HOME_DIR}/volat_store/candidate_days'
VALUE_KIND = {'float': 1, 'whole': 2}
CATALOG = {'X1.HLPX.%s' % n: {'kind': 'CLOCK', 'clock': 5, 'exact_k': False, 'scope': 'coin'} for n in NAMES}   # until METRICS_V1 rows land


def _rows(out_day, day, name, coin):
    """lab3.rows' columns of one name of one coin of one day's compute_day output (as_of = known_at = u)"""
    o = out_day[coin]; v = np.asarray(o[name], np.float64); e = o['empty_reason'][name]; n = len(v)
    ok = e == ''
    bits = np.full(n, None, object); bits[ok] = v[ok].view(np.uint64)[...].tolist() if ok.any() else []
    st = o['stale'] if name == 'S01' else np.zeros(n, np.int8)
    return {'day': np.full(n, int(day), np.int64), 'as_of_us': o['u_us'], 'known_at_us': o['u_us'],
            'value_kind': np.where(ok, VALUE_KIND[KINDS[name]], 0).astype(np.int64), 'value_bits': bits,
            'value_txt': np.full(n, None, object), 'empty_reason': np.where(ok, '', e).astype(object), 'stale': np.asarray(st, np.int64)}


def write_day(day, out, root, coins, sources, prev_out=None, seal=None, catalog=None):
    """the part X1.HLPX of day D through lab3.write.write_part: D-1's rows (prev_out: C1's as-of rule reads D-1 in 00:00 to 00:59) then
    D's; no prev_out = no_prev (00:00 to 00:59 unknown, NO_PREV_DAY). Candidate store only, after the release and LAB1's START PASS."""
    if LAB3_CODE not in os.sys.path:
        os.sys.path.insert(0, LAB3_CODE)
    from lab3 import write as W
    prev = str(W._prev(int(day)))
    codes = {}
    for n in NAMES:
        per = {}
        for c in coins:
            parts = ([_rows(prev_out, prev, n, c)] if prev_out is not None and c in prev_out else []) + ([_rows(out, day, n, c)] if c in out else [])
            if parts:
                per[c] = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
        code = {'step': 5, 'kind': 'NUMBER', 'rows': per}
        if prev_out is None:
            code['no_prev'] = True
        codes['X1.HLPX.%s' % n] = code
    return W.write_part(root, int(day), 'X1.HLPX', codes, list(coins), catalog=catalog or CATALOG, sources=sources, seal=seal)


# ---------------------------------------------------------------- one day from the reader (hl_node_read V1, its signed interface)
READ_COLS = ['block_time_us', 'block_number', 'coin', 'coin_kind', 'dir', 'px', 'sz', 'side', 'tid']


def manifest_of(day, cols_root=None):
    """the reader's day manifest of the fills stream, or None when the day is not converted"""
    import json
    sys_path = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    if sys_path not in os.sys.path:
        os.sys.path.insert(0, sys_path)
    import hl_node_read as HN
    p = os.path.join(cols_root or HN.OUT_ROOT, 'fills', 'day=%s' % day, 'manifest.json')
    if not os.path.isfile(p):
        return None
    with open(p) as f:
        return json.load(f)


def inputs_of(day, coin_map, purpose='research', cols_root=None):
    """D's and D-1's fills (only the mapped coins' columns), their HOLE hours, whether D-1 is built, and the sources {file: sha16}, all
    through hl_node_read.read (law.store_refusal inside) and its manifests; a converted file whose sha16 is not its manifest's is refused"""
    reader = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); tools = os.path.dirname(reader)
    if reader not in os.sys.path:
        os.sys.path.insert(0, reader)                                                     # the module hl_node_read.py, not its folder
    if tools not in os.sys.path:
        os.sys.path.append(tools)                                                         # labcore lives beside the reader
    import hl_node_read as HN
    from labcore import ids
    prev = (dt.datetime.strptime(day, '%Y%m%d') - dt.timedelta(days=1)).strftime('%Y%m%d')
    root = cols_root or HN.OUT_ROOT; hl = sorted(k for k, v in coin_map.items() if v is not None)
    got = {}
    for d in (day, prev):                                                                # every manifest checked before any read
        m = manifest_of(d, root)
        if m is not None and not isinstance(m.get('tail_complete'), bool):               # OX-DATA HLR-07: no default complete
            raise ValueError('fills %s manifest: tail_complete missing or not a bool (tail metadata required): refused' % d)
    for d in (day, prev):
        m = manifest_of(d, root)
        if m is None:
            got[d] = (None, None, None); continue
        p = os.path.join(root, 'fills', 'day=%s' % d, 'part.parquet')
        if ids.sha16_file(p) != m['part_sha16']:
            raise ValueError('fills %s: converted file sha16 differs from its manifest: refused (PRODUCER_HLPX raw_check)' % d)
        kw = {'sides': ['B']} if 'sides' in HN.read.__code__.co_varnames else {}
        if d == prev:                                                                    # D-1: its last 6 s (D's first windows) and the 60 s
            t = _arrays(HN.read(d, 'fills', READ_COLS, hl, purpose=purpose, root=root, from_us=day0_us(day) - 66_000_000, **kw))   # before
        else:                                                                            # D: hour by hour (block order prunes the row groups),
            d0 = day0_us(d)                                                              # each hour reduced to its buyer rows at once
            t = _concat([_arrays(HN.read(d, 'fills', READ_COLS, hl, purpose=purpose, root=root, from_us=d0 + h * HOUR_US if h else None,
                                         to_us=d0 + (h + 1) * HOUR_US if h < 23 else None, **kw)) for h in range(24)])
        got[d] = (t, m['hole_hours'], m)
    if got[day][2] is None:
        raise FileNotFoundError('fills %s not converted: refused' % day)
    src = {}
    for d in (day, prev):
        m = got[d][2]
        if m is not None:
            src['hl_node_cols/fills/day=%s/part.parquet' % d] = m['part_sha16']
            src.update({'hl_node_data/node_fills_by_block/%s' % k: v['sha16'] for k, v in m['raw'].items()})
    pm = got[prev][2]
    return dict(fills=got[day][0], hole_hours=got[day][1], prev_fills=got[prev][0], prev_hole_hours=got[prev][1] or [],
                prev_built=got[prev][2] is not None, prev_tail_complete=pm['tail_complete'] if pm else True, sources=src)


def carry_path(root, day):
    return os.path.join(root, 'carry', GROUP, '%s.npz' % day)


def save_carry(path, carry, chained):
    """the CARRY as an npz of plain arrays (no pickle: contract C4), written whole; chained = unbroken from 1 Sep 2025"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    k = sorted(carry); tmp = path + '.tmp_%d.npz' % os.getpid()
    np.savez(tmp, coin=np.array(k, dtype='U'), px=np.array([carry[c][0] for c in k], np.float64), t_us=np.array([carry[c][1] for c in k], np.int64),
             chained=np.array([bool(chained)]))
    os.replace(tmp, path)


def load_carry(path):
    if not os.path.isfile(path):
        return None
    z = np.load(path, allow_pickle=False)
    return {str(c): (float(p), int(t)) for c, p, t in zip(z['coin'], z['px'], z['t_us'])}, bool(z['chained'][0])


def run_day(day, coin_map, root=CANDIDATE_ROOT, purpose='research', cols_root=None, write=True, prev_out=None):
    """compute, raw_check, then (write=True) write day D and its CARRY; refused before any write when the raw check fails. The chained
    carry_in is D-1's carry file in root (absent: no chain, so a coin with no known trade is STALE_PRICE, never NO_HISTORY). D-1 is read
    from D0 - 66 s only: a carried trade older than that is STALE at D's first point anyway; the chain keeps the rest.
    -> (out, raw_check, index)"""
    I = inputs_of(day, coin_map, purpose, cols_root)
    prev = (dt.datetime.strptime(day, '%Y%m%d') - dt.timedelta(days=1)).strftime('%Y%m%d')
    got = load_carry(carry_path(root, prev)); cin, chain = got if got else (None, False)
    out = compute_day(day, I['fills'], I['prev_fills'], I['hole_hours'], I['prev_hole_hours'], coin_map, I['prev_built'], cin,
                      I['prev_tail_complete'], chain)
    rc = raw_check(day, out, I['fills'], I['prev_fills'], I['hole_hours'], coin_map, I['prev_built'])
    if not rc['ok']:
        raise ValueError('HLPX %s raw_check failed, nothing written: %s' % (day, '; '.join(l for l in rc['lines'] if 'DIFFER' in l or 'REFUSED' in l)[:800]))
    ix = None
    if write:
        ix = write_day(day, out, root, sorted(out), I['sources'], prev_out=prev_out)
        save_carry(carry_path(root, day), carry_out(day, I['fills'], cin, coin_map), day <= FIRST_DAY or (chain and I['prev_built']))
    return out, rc, ix
