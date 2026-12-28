"""prod_HLLIQX_v1 (BUILD2, 24 Oct 2026; producer-design V1.3 step 5): Hyperliquid liquidations, every 5 s, from the liquidated account's own
fill rows. Built from the signed cards (LAB1 + QUANT 07:33-07:35Z): RAWCHECK/notes/BUILD/HLLIQX/PRODUCER_HLLIQX_V1.yaml, HL1_V1 (S01 S02),
HL2_V1 (S03 S04), HL3_V1 (S05 S06), ARCH_HLLIQX_V1.md, with two rulings for the cards' edition 2: the add-on grid (STRATEGY 08:08:18Z) and
the day manifests with tail_complete (LAB1 08:06:23Z). Interface: INTERFACE_HLLIQX_V1.md (this folder). Tests: TEST2, written first.
The code follows the cards; where they differ, the cards win and this file is the defect.
  CLOCK  u_k = D 00:00:00 + 5 s x k, k = 0..17,279 (addon_contract_v1.grid(D, '5s'): 00:00:00 to 23:59:55); as_of = known_at = u
         (MODEL_AVAILABLE_AT, 1 s delay). A piece with block time b counts in the 5 s names at the one u with u - 6 s < b <= u - 1 s,
         k = ceil((b - D0 + 1 s) / 5 s); the 60 s names (S05 S06) at u read (u - 61 s, u - 1 s] = bins k - 11 .. k. Day D covers
         b in (D0 - 6 s, D0 + 24 h - 6 s]: its first points read D-1's file (the reader keeps a block in the day of its block time), its
         last 6 s belong to D+1's 00:00:00.
  PIECE  a fill row with is_liquidated_account = true (only the liquidated account's row: every piece once). side A = a LONG force-closed
         (forced sell): S01; side B = a SHORT force-closed (forced buy): S02. Dollars = px x sz (float64 from the reader, no rounding).
  EMPTY  HOLE: the point's window touches a HOLE hour of D or of D-1, D-1 is not built (the CARRY), or the tail of D or of D-1 is not
         complete (manifest tail_complete false: the last TAIL_US of that day, the blocks read from the next day's first file).
         NO_HISTORY: the window reaches before 1 Sep 2025 00:00:00. NO_LIQUIDATION: S06 when its window holds no piece. An empty bin
         of a complete hour is a real 0.
  A manifest is the reader's day manifest ({'hole_hours': [...], 'tail_complete': bool, ...}); a manifest without tail_complete is
  refused (ValueError): the tail is never assumed complete.
  Vectorised: one pass over the pieces (a few thousand a day), bin arrays per coin, rolling 12-bin windows by sliding views; the only
  Python loop is over coins (about 60) and over the rare trade ids whose pieces fall in more than one bin (S05 is per trade id)."""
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
LABELS = {'S01': 'hl_liq_long_usd_5s', 'S02': 'hl_liq_short_usd_5s', 'S03': 'hl_liq_trades_5s', 'S04': 'hl_liq_accounts_5s',
          'S05': 'hl_liq_max_trade_usd_60s', 'S06': 'hl_liq_backstop_share_60s'}
KNOWN_METHODS = ('market', 'backstop')
MARKET_TRADES = ('Open Long', 'Open Short', 'Close Long', 'Close Short', 'Long > Short', 'Short > Long', 'Liquidated Cross Long',
                 'Liquidated Isolated Long', 'Liquidated Cross Short', 'Liquidated Isolated Short', 'Auto-Deleveraging')   # HF3_V5's list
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
    if 'dir' in fills:                                                                 # PRODUCER_HLLIQX_V4 raw_check (e): market-trade rows
        keep &= np.isin(np.asarray(fills['dir'], object), MARKET_TRADES)               # only; a planted input without the column is the
    if 'coin_kind' in fills:                                                           # edition-1 test form (every row a market trade)
        keep &= np.asarray(fills['coin_kind'], object) == 'PERP'                       # spot rows never (QUANT MUST 07:27Z)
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
    if not isinstance(man.get('tail_complete'), bool):
        raise ValueError('%s manifest without tail_complete (LAB1 08:06:23Z MUST): refused, a tail is never assumed complete' % which)
    return man['tail_complete']


def _tail_from(man, end_us):
    """the first block time of the incomplete tail: just after the reader's own_last_block_time_us (PRODUCER_HLLIQX_V4 raw_check (d))"""
    last = man.get('own_last_block_time_us')
    return int(last) + 1 if last is not None else end_us - TAIL_US + 1


def _touch(u, back_us, a, z):
    """bool: the window (u - back, u - 1 s] holds a block time in [a, z)"""
    return (u - DELAY_US >= a) & (u - back_us < z - 1)


def _hole_points(day, man, prev_man, back_us):
    """bool[17280]: the point's window touches a HOLE hour of D or of D-1, D-1 not built, or an incomplete tail of D or of D-1"""
    u = grid(day); d0 = day0_us(day); hole = np.zeros(N_PTS, bool)
    for h in man.get('hole_hours') or ():
        hole |= _touch(u, back_us, d0 + h * HOUR_US, d0 + (h + 1) * HOUR_US)
    if not _tail_complete(man, 'D'):                                                  # V4: (own_last_block_time_us, D+1 00:00), the reader's
        hole |= _touch(u, back_us, _tail_from(man, d0 + DAY_US), d0 + DAY_US)            # span; an edition-1 manifest: the last TAIL_US
    p0 = d0 - DAY_US
    if prev_man is None:
        hole |= _touch(u, back_us, p0, d0)                                           # D-1 not built: every window holding D-1 time
    else:
        for h in prev_man.get('hole_hours') or ():
            hole |= _touch(u, back_us, p0 + h * HOUR_US, p0 + (h + 1) * HOUR_US)
        if not _tail_complete(prev_man, 'D-1'):
            hole |= _touch(u, back_us, _tail_from(prev_man, d0), d0)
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


def compute_day(day, fills, prev_fills, manifest, prev_manifest, coin_map):
    """-> {our coin: {'u_us', 'S01'..'S06' (NaN where EMPTY), 'empty_reason': {name: obj[17280]}, 'flags': obj[17280]}};
    prev_manifest None = D-1 not built (its fills are then not read)"""
    d0 = day0_us(day); last = d0 + DAY_US - 6_000_000
    p_day = _pieces(fills, d0 - 1, last)                                              # D's file: b >= D0 (the reader's day)
    p_prev = _pieces(prev_fills, d0 - 66_000_000, d0 - 1) if prev_manifest is not None else None   # D-1's last 66 s: the first
    p = _cat(p_day, p_prev)                                                           # points (5 s from D-1 23:59:54) and S05 S06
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


def raw_check(day, out, fills, prev_fills, manifest, prev_manifest, coin_map, rel=1e-6, unmapped_dir=None):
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
    if unmapped_dir:                                                                   # (e) counted by inputs_of over every row of the day
        named.append('(e) UNMAPPED_DIR %s (never priced as a trade)' % dict(sorted(unmapped_dir.items())))
    elif unmapped_dir is None and fills is not None and 'dir' in fills and len(fills['block_time_us']):   # (e) planted inputs: counted here
        words, cnt = np.unique(np.asarray(fills['dir'], object)[~np.isin(np.asarray(fills['dir'], object), MARKET_TRADES + ('Buy', 'Sell', 'Spot Dust Conversion'))],
                               return_counts=True)
        if len(words):
            named.append('(e) UNMAPPED_DIR %s (never priced as a trade)' % dict(zip([str(w) for w in words], [int(c) for c in cnt])))
    if fills is not None and len(fills['block_time_us']):
        liq = np.asarray(fills['is_liquidated_account'], bool); lu = np.asarray(fills['liq_user'], object); tid = np.asarray(fills['tid'])
        other = {(int(t), x) for t, x, l in zip(tid, lu, liq) if not l and x is not None}
        lonely = [(int(t), x) for t, x, l in zip(tid, lu, liq) if l and (int(t), x) not in other]
        if lonely:
            named.append('(c) %d liquidation pieces without a counterpart row naming the same account (first tids %s)' % (
                len(lonely), [t for t, _ in lonely[:5]]))
    return dict(ok=bool(ok), lines=lines, named=named)


# ---------------------------------------------------------------- one day from the reader and the write (mirrors prod_HLPX_v1, BUILD3)
LAB3_CODE = os.path.realpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', '..', '..', 'LAB3', 'code'))
CANDIDATE_ROOT = '${HOME_DIR}/volat_store/candidate_days'
KINDS = {'S01': 'float', 'S02': 'float', 'S03': 'whole', 'S04': 'whole', 'S05': 'float', 'S06': 'float'}
VALUE_KIND = {'float': 1, 'whole': 2}
CATALOG = {'X1.HLLIQX.%s' % n: {'kind': 'CLOCK', 'clock': 5, 'exact_k': False, 'scope': 'coin'} for n in NAMES}   # until METRICS_V1 rows
READ_COLS = ['block_time_us', 'coin', 'coin_kind', 'dir', 'px', 'sz', 'side', 'tid', 'liq_user', 'liq_method', 'is_liquidated_account']


def _reader():
    rd = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); tools = os.path.dirname(rd)
    for p in (rd, tools):
        if p not in sys.path:
            sys.path.insert(0, p)
    import hl_node_read as HN
    return HN


def manifest_of(day, cols_root=None):
    """the reader's day manifest of the fills stream, or None when the day is not converted"""
    import json
    HN = _reader(); p = os.path.join(cols_root or HN.OUT_ROOT, 'fills', 'day=%s' % day, 'manifest.json')
    if not os.path.isfile(p):
        return None
    with open(p) as f:
        return json.load(f)


def _arrays(t):
    """a pyarrow table of the fills -> plain numpy arrays (strings as objects, None kept)"""
    return {c: (np.asarray(t.column(c).to_numpy(zero_copy_only=False)) if c in t.column_names else None) for c in READ_COLS}


def inputs_of(day, coin_map, purpose='research', cols_root=None):
    """D's fills, D-1's last 66 s, both manifests (checked before any read: tail_complete must be a bool) and the sources {file: sha16},
    through hl_node_read.read (law.store_refusal and the part's sha16 against its manifest inside)"""
    HN = _reader(); root = cols_root or HN.OUT_ROOT; hl = sorted(k for k, v in coin_map.items() if v is not None)
    prev = (dt.datetime.strptime(day, '%Y%m%d') - dt.timedelta(days=1)).strftime('%Y%m%d')
    man = {d: manifest_of(d, root) for d in (day, prev)}
    if man[day] is None:
        raise ValueError('fills %s not converted under %s: refused' % (day, root))
    for d, m in man.items():
        if m is not None and not isinstance(m.get('tail_complete'), bool):
            raise ValueError('fills %s manifest: tail_complete missing (LAB1 08:06:23Z): refused' % d)
    d0 = day0_us(day); unmapped = {}
    import pyarrow.compute as pc

    def keep_liq(t, count=False):                                                     # filtered in Arrow: only liquidation rows become
        if count:                                                                     # Python objects (memory, T5); raw_check (e): every
            for r in pc.value_counts(t.column('dir')).to_pylist():                    # other dir word of the day, counted on all rows
                w = r['values']
                if w not in MARKET_TRADES + ('Buy', 'Sell', 'Spot Dust Conversion'):
                    unmapped[str(w)] = unmapped.get(str(w), 0) + int(r['counts'])
        return _arrays(t.filter(pc.is_valid(t.column('liq_user'))))                  # liquidation trades, both sides (raw_check (c))
    parts = [keep_liq(HN.read(day, 'fills', READ_COLS, hl, purpose=purpose, root=root, from_us=d0 + h * HOUR_US if h else None,
                              to_us=d0 + (h + 1) * HOUR_US if h < 23 else None), count=True) for h in range(24)]   # hour by hour: memory
    fills = {k: np.concatenate([q[k] for q in parts]) for k in READ_COLS}
    prev_fills = (keep_liq(HN.read(prev, 'fills', READ_COLS, hl, purpose=purpose, root=root, from_us=d0 - 66_000_000))
                  if man[prev] is not None else None)
    src = {'fills/day=%s/part.parquet' % d: m['part_sha16'] for d, m in man.items() if m is not None}
    for d, m in man.items():
        if m is not None:
            src.update({'raw:%s' % k: v['sha16'] for k, v in (m.get('raw') or {}).items()})
    return dict(fills=fills, prev_fills=prev_fills, manifest=man[day], prev_manifest=man[prev], sources=src, unmapped_dir=unmapped)


def _rows(out_day, day, name, coin):
    o = out_day[coin]; v = np.asarray(o[name], np.float64); e = o['empty_reason'][name]; n = len(v); ok = e == ''
    bits = np.full(n, None, object)
    if ok.any():
        bits[ok] = v[ok].view(np.uint64).tolist()
    return {'day': np.full(n, int(day), np.int64), 'as_of_us': o['u_us'], 'known_at_us': o['u_us'],
            'value_kind': np.where(ok, VALUE_KIND[KINDS[name]], 0).astype(np.int64), 'value_bits': bits,
            'value_txt': np.full(n, None, object), 'empty_reason': np.where(ok, '', e).astype(object), 'stale': np.zeros(n, np.int64)}


def write_day(day, out, root, sources, seal=None, catalog=None):
    """the part X1.HLLIQX of day D through lab3.write.write_part (event sums: no D-1 rows, no_prev). A test root until the release
    review; the candidate store only after it and LAB1's START PASS"""
    if os.path.realpath(root).startswith(os.path.realpath(CANDIDATE_ROOT)) and not os.environ.get('HLLIQX_STORE_GO'):
        raise PermissionError('candidate_days before the release review: refused (STRATEGY 2026-10-25T03:02:36Z: a test root on WDBLACK)')
    if LAB3_CODE not in sys.path:
        sys.path.insert(0, LAB3_CODE)
    from lab3 import write as W
    coins = sorted(out)
    codes = {'X1.HLLIQX.%s' % n: {'step': 5, 'kind': 'NUMBER', 'no_prev': True, 'rows': {c: _rows(out, day, n, c) for c in coins}} for n in NAMES}
    return W.write_part(root, int(day), 'X1.HLLIQX', codes, coins, catalog=catalog or CATALOG, sources=sources, seal=seal)
