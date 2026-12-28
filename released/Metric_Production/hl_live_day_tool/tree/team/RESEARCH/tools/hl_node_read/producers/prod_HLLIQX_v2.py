# Owner-authorized successor; see ARCH_SUCCESSOR_V2.md. Historical prose below is overridden by its V2 contract.
"""Unsigned HLLIQX successor. Contract: ARCH_SUCCESSOR_V2.md and
HL1_V3, HL2_V3, HL3_V3, HL4_V1, HL5_V1, PRODUCER_HLLIQX_V3.
Historical releases remain unchanged; modeled availability is not observed arrival.
"""
import datetime as dt
import os
import sys

import numpy as np

sys.path.insert(0, os.path.realpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', '..', 'PRODUCERS', 'code')))
import addon_contract_v1 as AC  # noqa: E402

STEP_US, DELAY_US, W60 = AC.STEP_US['5s'], 1_000_000, 12
N_PTS = AC.POINTS['5s']
TAIL_US = 11_000_000                     # LAB1 08:06:23Z: an incomplete tail empties D's last two old-grid points: blocks (23:59:49, 24:00)
FIRST_DAY = '20250901'
NAMES = ('S01', 'S02', 'S03', 'S04', 'S05', 'S06')
LABELS = {'S01': 'hl_liq_long_usd_5s', 'S02': 'hl_liq_short_usd_5s', 'S03': 'hl_liq_trades_5s', 'S04': 'hl_liq_accounts_5s', 'S05': 'hl_liq_max_trade_usd_60s', 'S06': 'hl_liq_backstop_share_60s', 'S07': 'hl_liq_long_top_account_share_60s', 'S08': 'hl_liq_short_top_account_share_60s', 'S09': 'hl_liq_long_account_hhi_60s', 'S10': 'hl_liq_short_account_hhi_60s', 'S11': 'hl_liq_long_counterparty_open_usd_60s', 'S12': 'hl_liq_long_counterparty_close_usd_60s', 'S13': 'hl_liq_short_counterparty_open_usd_60s', 'S14': 'hl_liq_short_counterparty_close_usd_60s'}
KNOWN_METHODS = ('market', 'backstop')
DAY_US, HOUR_US = 86_400_000_000, 3_600_000_000


def day0_us(day):
    return int(dt.datetime.strptime(day, '%Y%m%d').replace(tzinfo=dt.timezone.utc).timestamp()) * 1_000_000


def grid(day):
    """the 17,280 points u of day D (the add-on contract grid), int64 microseconds"""
    return AC.grid(day, '5s')


def _pieces(fills, lo_us, hi_us):
    """the liquidated-account rows with lo < block time <= hi, as arrays (None when there are none)"""
    if fills is None or len(fills['block_time_us']) == 0:
        return None
    b = np.asarray(fills['block_time_us'], np.int64); keep = np.asarray(fills['is_liquidated_account'], bool) & (b > lo_us) & (b <= hi_us)
    if not keep.any():
        return None
    out = {k: np.asarray(fills[k])[keep] for k in ('block_time_us', 'coin', 'px', 'sz', 'side', 'tid', 'liq_user', 'liq_method')}
    out['usd'] = np.asarray(out['px'], np.float64) * np.asarray(out['sz'], np.float64)
    return out


def _cat(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return {k: np.concatenate([a[k], b[k]]) for k in a}


def _tail_complete(man, which):
    if 'own_last_block_time_us' not in man:
        raise ValueError('%s manifest without own_last_block_time_us: refused' % which)
    if not isinstance(man.get('tail_complete'), bool):
        raise ValueError('%s manifest without tail_complete (LAB1 08:06:23Z MUST): refused, a tail is never assumed complete' % which)
    return man['tail_complete']


def _tail_start(man, beginning):
    last = man['own_last_block_time_us']
    if last is None:
        return beginning
    if type(last) is not int or not beginning <= last < beginning + DAY_US:
        raise ValueError('manifest last accepted block outside its day: refused')
    return last + 1


def _touch(u, back_us, a, z):
    """bool: the window (u - back, u - 1 s] holds a block time in [a, z)"""
    return (u - DELAY_US >= a) & (u - back_us < z - 1)


def _hole_points(day, man, prev_man, back_us):
    """bool[17280]: the point's window touches a HOLE hour of D or of D-1, D-1 not built, or an incomplete tail of D or of D-1"""
    u = grid(day); d0 = day0_us(day); hole = np.zeros(N_PTS, bool)
    for h in man.get('hole_hours') or ():
        hole |= _touch(u, back_us, d0 + h * HOUR_US, d0 + (h + 1) * HOUR_US)
    if not _tail_complete(man, 'D'):
        hole |= _touch(u, back_us, _tail_start(man, d0), d0 + DAY_US)                # blocks (23:59:49, 24:00)
    p0 = d0 - DAY_US
    if prev_man is None:
        hole |= _touch(u, back_us, p0, d0)                                           # D-1 not built: every window holding D-1 time
    else:
        for h in prev_man.get('hole_hours') or ():
            hole |= _touch(u, back_us, p0 + h * HOUR_US, p0 + (h + 1) * HOUR_US)
        if not _tail_complete(prev_man, 'D-1'):
            hole |= _touch(u, back_us, _tail_start(prev_man, p0), d0)
    return hole


def _no_history(day, back_us):
    if day > FIRST_DAY:
        return np.zeros(N_PTS, bool)
    if day < FIRST_DAY:
        return np.ones(N_PTS, bool)
    return _touch(grid(day), back_us, day0_us(FIRST_DAY) - DAY_US, day0_us(FIRST_DAY))   # the window holds 31 Aug time


def _rolling(x, op):
    """op over bins k - 11 .. k for k = 0..17279; x holds bins -11 .. 17279 at positions 0 .. 17290"""
    return op(np.lib.stride_tricks.sliding_window_view(x, W60), axis=1)


def _compute_base(day, fills, prev_fills, manifest, prev_manifest, coin_map):
    """-> {our coin: {'u_us', 'S01'..'S06' (NaN where EMPTY), 'empty_reason': {name: obj[17280]}, 'flags': obj[17280]}};
    prev_manifest None = D-1 not built (its fills are then not read)"""
    d0 = day0_us(day); last = d0 + DAY_US - 6_000_000
    p_day = _pieces(fills, d0 - 1, last)                                              # D's file: b >= D0 (the reader's day)
    # First 60s output window is (D0-61s,D0-1s]. Earlier rows would map
    # below bin -11, outside the retained rolling buffer, and cannot contribute.
    p_prev = _pieces(prev_fills, d0 - 61_000_000, d0 - 1) if prev_manifest is not None else None
    p = _cat(p_day, p_prev)
    hole5 = _hole_points(day, manifest, prev_manifest, 6_000_000); hole60 = _hole_points(day, manifest, prev_manifest, 61_000_000)
    nh5 = _no_history(day, 6_000_000); nh60 = _no_history(day, 61_000_000)
    out = {}
    for hl, ours in sorted(coin_map.items(), key=lambda kv: kv[1] or ''):
        if ours is None:
            continue
        S = {n: np.zeros(N_PTS) for n in NAMES}; flags = np.full(N_PTS, '', object)
        sel = (p['coin'] == hl) if p is not None else None
        if sel is not None and sel.any():
            q = {k: v[sel] for k, v in p.items()}
            k = -((-(q['block_time_us'] - d0 + DELAY_US)) // STEP_US)                   # -11 .. 17279 (< 0: S05 S06 only)
            five = k >= 0
            idx = k[five]; usd = q['usd'][five]; side = q['side'][five]
            S['S01'] = np.bincount(idx[side == 'A'], weights=usd[side == 'A'], minlength=N_PTS)[:N_PTS]
            S['S02'] = np.bincount(idx[side == 'B'], weights=usd[side == 'B'], minlength=N_PTS)[:N_PTS]
            if five.any():
                pairs = np.unique(np.c_[idx, q['tid'][five].astype(np.int64)], axis=0)
                S['S03'] = np.bincount(pairs[:, 0], minlength=N_PTS)[:N_PTS].astype(float)
                acc = sorted({(int(i), a) for i, a in zip(idx, q['liq_user'][five])})
                S['S04'] = np.bincount(np.array([i for i, _ in acc], dtype=np.int64), minlength=N_PTS)[:N_PTS].astype(float)
            sh = k + 11                                                                  # position of bin k in arrays of bins -11 .. 17279
            n_pos = N_PTS + W60 - 1
            tot = np.bincount(sh, weights=q['usd'], minlength=n_pos)
            bst = np.bincount(sh, weights=np.where(q['liq_method'] == 'backstop', q['usd'], 0.0), minlength=n_pos)
            cnt = np.bincount(sh, minlength=n_pos).astype(float)
            odd = np.bincount(sh, weights=(~np.isin(q['liq_method'], KNOWN_METHODS)).astype(float), minlength=n_pos)
            wt, wb, wc, wo = (_rolling(a, np.sum) for a in (tot, bst, cnt, odd))
            S['S06'] = np.where(wc > 0, wb / np.where(wt > 0, wt, 1.0), np.nan)
            flags = np.where(wo > 0, 'OTHER_METHOD', '').astype(object)
            tids, inv = np.unique(q['tid'], return_inverse=True)                          # S05: per trade id, its pieces summed
            lo_b = np.full(len(tids), 10 ** 9); hi_b = np.full(len(tids), -10 ** 9)
            np.minimum.at(lo_b, inv, sh); np.maximum.at(hi_b, inv, sh)
            single = lo_b == hi_b; one = single[inv]
            mx = np.zeros(n_pos)
            np.maximum.at(mx, sh[one], np.bincount(inv, weights=q['usd'], minlength=len(tids))[inv[one]])
            S['S05'] = _rolling(mx, np.max)
            for j in np.flatnonzero(~single):                                             # a trade split across bins (rare): exact
                r = inv == j; pos = sh[r]; dol = q['usd'][r]
                for pt in range(max(0, int(pos.min()) - W60 + 1), min(N_PTS - 1, int(pos.max())) + 1):   # point k reads positions k .. k + 11
                    S['S05'][pt] = max(S['S05'][pt], dol[(pos >= pt) & (pos <= pt + W60 - 1)].sum())
        else:
            S['S06'] = np.full(N_PTS, np.nan)
        reason = {}
        for n in NAMES:
            sixty = n in ('S05', 'S06'); h = hole60 if sixty else hole5; nh = nh60 if sixty else nh5
            r = np.where(nh, 'NO_HISTORY', np.where(h, 'HOLE', '')).astype(object)
            if n == 'S06':
                r = np.where((r == '') & np.isnan(S['S06']), 'NO_LIQUIDATION', r).astype(object)
            S[n] = np.where(r == '', S[n], np.nan); reason[n] = r
        flags = np.where(hole60 | nh60, '', flags).astype(object)
        out[ours] = dict(u_us=grid(day), empty_reason=reason, flags=flags, **S)
    return out


def raw_check(day, out, fills, prev_fills, manifest, prev_manifest, coin_map, rel=1e-6):
    """the producer card's raw_check (a)-(d), per day BEFORE any write; -> {'ok', 'lines', 'named'}. An independent path: each piece is
    placed by the window rule itself (u - 6 s < b <= u - 1 s, found by a search on the grid), not by the kernel's bin arithmetic.
    (a) per coin: sum(S01 + S02) over the day's points = sum(px x sz) of the liquidated-account rows in (D0 - 6 s, D0 + 24 h - 6 s] whose
        point is not EMPTY, within rel; (b) per coin: sum(S03) = the distinct (point, tid) pairs of those rows (the card's 'distinct tids';
        a tid whose pieces fall in two points counts in each, named); (c) every liquidation piece has a counterpart row (same tid, not the
        liquidated account) naming the same liquidated account, else NAMED, not refused; (d) each HOLE hour of D gives every point whose
        5 s window touches it (721 for an inner hour) as EMPTY HOLE on S01-S04, never 0."""
    d0 = day0_us(day); u = grid(day); lines = []; named = []; ok = True
    hl_of = {ours: hl for hl, ours in coin_map.items() if ours is not None}
    allf = _cat(_pieces(fills, d0 - 1, d0 + DAY_US), _pieces(prev_fills, d0 - 66_000_000, d0 - 1) if prev_manifest is not None else None)
    for ours in sorted(out):
        o = out[ours]; hl = hl_of[ours]; want_usd = 0.0; pairs = set(); split = {}
        if allf is not None:
            for b, c, usd, tid in zip(allf['block_time_us'], allf['coin'], allf['usd'], allf['tid']):
                if c != hl or not (d0 - 6_000_000 < b <= d0 + DAY_US - 6_000_000):
                    continue
                j = int(np.searchsorted(u, b + DELAY_US))                                # the first u with u >= b + 1 s ...
                assert u[j] - 6_000_000 < b <= u[j] - DELAY_US                           # ... and its window holds b
                if o['empty_reason']['S01'][j] != '':
                    continue
                want_usd += float(usd); pairs.add((j, int(tid))); split.setdefault(int(tid), set()).add(j)
        got_usd = float(np.nansum(o['S01']) + np.nansum(o['S02'])); got_n = float(np.nansum(o['S03']))
        a = abs(got_usd - want_usd) <= rel * max(1.0, abs(want_usd)); bb = got_n == len(pairs)
        ok &= a and bb
        lines.append('%s (a) usd %.6f vs %.6f %s; (b) trades %d vs %d %s' % (ours, got_usd, want_usd, 'OK' if a else 'DIFFER', got_n, len(pairs),
                                                                            'OK' if bb else 'DIFFER'))
        n_split = sum(1 for v in split.values() if len(v) > 1)
        if n_split:
            named.append('%s (b) %d trade ids span two points (each counted in each)' % (ours, n_split))
        exp = np.zeros(N_PTS, bool)
        for h in manifest.get('hole_hours') or ():
            exp |= _touch(u, 6_000_000, d0 + h * HOUR_US, d0 + (h + 1) * HOUR_US)
        for n in ('S01', 'S02', 'S03', 'S04'):
            miss = int((exp & ~(o['empty_reason'][n] == 'HOLE')).sum())
            if miss:
                ok = False; lines.append('%s (d) %s: %d HOLE points not EMPTY HOLE: REFUSED' % (ours, n, miss))
    if fills is not None and len(fills['block_time_us']):
        liq = np.asarray(fills['is_liquidated_account'], bool); lu = np.asarray(fills['liq_user'], object); tid = np.asarray(fills['tid'])
        other = {(int(t), x) for t, x, l in zip(tid, lu, liq) if not l and x is not None}
        lonely = [(int(t), x) for t, x, l in zip(tid, lu, liq) if l and (int(t), x) not in other]
        if lonely:
            named.append('(c) %d liquidation pieces without a counterpart row naming the same account (first tids %s)' % (
                len(lonely), [t for t, _ in lonely[:5]]))
    return dict(ok=bool(ok), lines=lines, named=named)


def compute_day(day, fills, prev_fills, manifest, prev_manifest, coin_map):
    from types import SimpleNamespace
    from liq_extensions_v2 import add
    out = _compute_base(day,fills,prev_fills,manifest,prev_manifest,coin_map)
    core=SimpleNamespace(day0_us=day0_us,grid=grid,STEP_US=STEP_US,DELAY_US=DELAY_US,_hole_points=_hole_points,_no_history=_no_history)
    return add(day,out,fills,prev_fills,manifest,prev_manifest,coin_map,core)
