"""prod_HLPOSM_v1 (BUILD3, 24 Oct 2026; producer-design V1.3 step 5; PRODUCERS_HL_PLAN V1.3 + STRATEGY 09:17:14Z: builder BUILD3, tester
TEST1): Hyperliquid positions rebuilt every minute from the last snapshot plus every fill since. Built from the signed cards (LAB1
07:34:19Z + QUANT 07:35:04Z): RAWCHECK/notes/BUILD/HLPOSM/PRODUCER_HLPOSM_V1.yaml, HM1_V1.yaml, HM2_V1.yaml, ARCH_HLPOSM_V1.md, with LAB1
08:11:11Z (the add-on contract minute grid). Interface: INTERFACE_HLPOSM_V1.md (this folder). Where the cards differ, they win.
  CLOCK  u_m = D 00:00 + 60 s x m, m = 0..1439; as_of = known_at = u (MODEL_AVAILABLE_AT). The snapshot in force at u: the last k with
         t_k + 1 s <= u (t_k = the Funding event's time, b_k its block; D-1's snapshots included). pos_a(u) = szi_a(k) + the account's PERP
         fills of the coin with block_number >= b_k (b_k's own fills: the snapshot is taken before them) and block time <= u - 1 s,
         +sz for B, -sz for A. A position with |pos| < 1e-9 coins is closed (dropped).
  HM1    S01 = sum(pos > 0); S02 = -sum(pos < 0); S03 = the long share by size of the 100 largest |pos| (ties: account address ascending);
         S04 = sum(pos) over |pos| x HLPX S01(u) >= 1,000,000.
  HM2    S05 = sum of HLLIQX S01 over its points in (u - 60 s, u] / (HM1 S01(u - 60 s) x HLPX S01(u - 60 s)); S06 the same with S02.
  EMPTY  HM1: HOLE (a fills HOLE hour meets (t_k, u - 1 s], until the next snapshot; or no snapshot known yet with D-1 not built),
         NO_HISTORY (no snapshot ever, D-1 built), STALE_SNAPSHOT (older than 3,900 s), NO_POSITIONS, S04 NO_PRICE. HM2: HOLE,
         STALE_SNAPSHOT, NO_PRICE, NO_POSITIONS from its inputs at u - 60 s and the window.
  Per coin and snapshot: the positions as a dense vector over the coin's accounts (ranked by address), the fills after b_k sorted by
  block time, each minute's new fills added with np.add.at, sums and np.argpartition for the top 100; the Python loops are over coins,
  snapshots and minutes (1,440 a coin), never over fills or accounts."""
import os

import numpy as np

import prod_HLPX_v1 as PX

MIN_US, N_MIN, DELAY_US = 60_000_000, 1440, 1_000_000
MAX_AGE_US, STALE_US, BIG_USD, TOP, ZERO = 3_900_000_000, 3_600_000_000, 1_000_000.0, 100, 1e-9
DAY_US, HOUR_US = PX.DAY_US, PX.HOUR_US
GROUP, EDITION = 'HLPOSM', 1
NAMES = ('S01', 'S02', 'S03', 'S04', 'S05', 'S06')
LABELS = {'S01': 'hl_oi_long_coins_1m', 'S02': 'hl_oi_short_coins_1m', 'S03': 'hl_top100_long_share_1m', 'S04': 'hl_big_net_coins_1m',
          'S05': 'hl_liq_long_share_1m', 'S06': 'hl_liq_short_share_1m'}
REASONS = {n: ('HOLE', 'STALE_SNAPSHOT', 'NO_POSITIONS', 'NO_HISTORY') for n in ('S01', 'S02', 'S03')}
REASONS['S04'] = REASONS['S01'] + ('NO_PRICE',)
REASONS['S05'] = REASONS['S06'] = ('HOLE', 'STALE_SNAPSHOT', 'NO_PRICE', 'NO_POSITIONS')
CARDS = {'PRODUCER_HLPOSM_V1': 'team/RAWCHECK/notes/BUILD/HLPOSM/PRODUCER_HLPOSM_V1.yaml', 'HM1': 'team/RAWCHECK/notes/BUILD/HLPOSM/HM1_V1.yaml',
         'HM2': 'team/RAWCHECK/notes/BUILD/HLPOSM/HM2_V1.yaml', 'ARCH': 'team/RAWCHECK/notes/BUILD/HLPOSM/ARCH_HLPOSM_V1.md'}


def grid(day):
    return PX.day0_us(day) + MIN_US * np.arange(N_MIN, dtype=np.int64)


def _get(t, k):
    if hasattr(t, 'column'):
        return t.column(k).to_numpy(zero_copy_only=False)
    return np.asarray(t[k])


def _n(t):
    if t is None:
        return 0
    return t.num_rows if hasattr(t, 'num_rows') else len(t[next(iter(t))])


def _enc(t, k):
    """(codes int64, dictionary U) of a text column: pyarrow's hash dictionary on a table, np.unique on arrays"""
    if hasattr(t, 'column'):
        d = t.column(k).combine_chunks().dictionary_encode()
        return d.indices.to_numpy(zero_copy_only=False).astype(np.int64), np.asarray(d.dictionary.to_pylist(), dtype='U')
    dic, c = np.unique(np.asarray(t[k]).astype('U'), return_inverse=True)
    return c.astype(np.int64), dic


def _has(t, k):
    return k in (t.column_names if hasattr(t, 'column_names') else t)


def _tables(pos_tabs, fill_tabs, hl_coins):
    """the snapshots and fills of the mapped PERP coins, with ONE account code space (ranked by address, so code order = address order):
    -> (t_k[], b_k[], snaps {hl: [(acct codes, szi) per snapshot k]}, fills {hl: (bn, bt, acct codes, signed sz)}, accounts U[]).
    The snapshot list is GLOBAL: every (funding_time_us, block_number) of a PERP row of any coin (a coin with no row holds nothing then)."""
    hl_coins = np.asarray(hl_coins, dtype='U'); parts = []
    for kind, tabs in (('P', pos_tabs), ('F', fill_tabs)):
        for t in tabs:
            n = _n(t)
            if not n:
                continue
            cc, cd = _enc(t, 'coin'); ac, ad = _enc(t, 'account')
            ok = np.ones(n, bool)
            if _has(t, 'coin_kind'):
                kc, kd = _enc(t, 'coin_kind'); ok = (kd == 'PERP')[kc]
            parts.append((kind, t, cc, cd, ac, ad, ok))
    if not parts:
        return np.zeros(0, np.int64), np.zeros(0, np.int64), {}, {}, np.zeros(0, 'U1')
    accounts = np.unique(np.concatenate([p[5] for p in parts]))
    gs = {'P': [], 'F': []}
    for kind, t, cc, cd, ac, ad, ok in parts:
        mapped = np.isin(cd, hl_coins)[cc] & ok                                           # mapped PERP rows only (all coins' snapshots kept below)
        acc = np.searchsorted(accounts, ad)[ac]; coin = cd[cc]
        if kind == 'P':
            ft = np.asarray(_get(t, 'funding_time_us')).astype(np.int64); bn = np.asarray(_get(t, 'block_number')).astype(np.int64)
            gs['P'].append(dict(ft=ft[ok], bn=bn[ok], m=mapped[ok], coin=coin[ok], acc=acc[ok], szi=np.asarray(_get(t, 'szi'), np.float64)[ok]))
        else:
            sc, sd = _enc(t, 'side'); sgn = np.where(sd == 'B', 1.0, np.where(sd == 'A', -1.0, 0.0))[sc] * np.asarray(_get(t, 'sz'), np.float64)
            gs['F'].append(dict(bn=np.asarray(_get(t, 'block_number')).astype(np.int64)[mapped], bt=np.asarray(_get(t, 'block_time_us')).astype(np.int64)[mapped],
                                coin=coin[mapped], acc=acc[mapped], sgn=sgn[mapped]))
    snaps, fil = {}, {}
    tk = bk = np.zeros(0, np.int64)
    if gs['P']:
        P = {k: np.concatenate([g[k] for g in gs['P']]) for k in gs['P'][0]}
        key, sid = np.unique(np.c_[P['ft'], P['bn']], axis=0, return_inverse=True); sid = np.asarray(sid).ravel()
        tk, bk = key[:, 0], key[:, 1]
        m = P['m']; coin, sid, acc, szi = P['coin'][m], sid[m], P['acc'][m], P['szi'][m]
        o = np.lexsort((sid, coin)); coin, sid, acc, szi = coin[o], sid[o], acc[o], szi[o]
        for c in hl_coins.tolist():
            a, z = np.searchsorted(coin, c, 'left'), np.searchsorted(coin, c, 'right')
            cut = np.searchsorted(sid[a:z], np.arange(len(tk) + 1))
            snaps[c] = [(acc[a:z][cut[i]:cut[i + 1]], szi[a:z][cut[i]:cut[i + 1]]) for i in range(len(tk))]
    if gs['F']:
        F = {k: np.concatenate([g[k] for g in gs['F']]) for k in gs['F'][0]}
        o = np.lexsort((F['bn'], F['coin'])); F = {k: v[o] for k, v in F.items()}
        for c in hl_coins.tolist():
            a, z = np.searchsorted(F['coin'], c, 'left'), np.searchsorted(F['coin'], c, 'right')
            if z > a:
                fil[c] = (F['bn'][a:z], F['bt'][a:z], F['acc'][a:z], F['sgn'][a:z])
    return tk, bk, snaps, fil, accounts


def _hole_spans(day, hole_hours, prev_hole_hours, prev_built):
    d0 = PX.day0_us(day)
    spans = [(d0 + h * HOUR_US, d0 + (h + 1) * HOUR_US) for h in hole_hours or ()]
    if prev_built:
        spans += [(d0 - DAY_US + h * HOUR_US, d0 - DAY_US + (h + 1) * HOUR_US) for h in prev_hole_hours or ()]
    else:
        spans.append((-2 ** 62, d0))                                                     # D-1 not built: nothing before D0 is known
    return spans


def _px_at(series, us):
    """values and reasons of a 5 s series {'u_us', 'S01', 'reason'} at the times us (exact points; absent = HOLE)"""
    if series is None:
        return np.full(len(us), np.nan), np.full(len(us), 'HOLE', object)
    u = np.asarray(series['u_us'], np.int64); j = np.searchsorted(u, us); j = np.minimum(j, len(u) - 1)
    hit = (len(u) > 0) & (u[j] == us)
    v = np.where(hit, np.asarray(series['S01'], np.float64)[j], np.nan)
    r = np.where(hit, np.asarray(series['reason'], object)[j], 'HOLE').astype(object)
    return np.where(r == '', v, np.nan), r


def _top_share(p, rank):
    """S03 over the 100 largest |p| (ties by rank = address ascending)"""
    a = np.abs(p)
    if len(a) <= TOP:
        sel = np.arange(len(a))
    else:
        part = np.argpartition(-a, TOP - 1)[:TOP]; thr = a[part].min()
        gt = np.flatnonzero(a > thr); eq = np.flatnonzero(a == thr)
        eq = eq[np.argsort(rank[eq], kind='stable')][:TOP - len(gt)]
        sel = np.r_[gt, eq]
    den = a[sel].sum()
    return float(p[sel][p[sel] > 0].sum() / den) if den > 0 else np.nan


def compute_day(day, positions, prev_positions, fills, prev_fills, hole_hours, prev_hole_hours, coin_map, px, liq, prev_built=True,
                carry_in=None):
    u = grid(day)
    pairs = sorted(((hl, ours) for hl, ours in coin_map.items() if ours is not None), key=lambda kv: kv[1])
    hl_coins = [hl for hl, _ in pairs]
    tk, bk, snaps, fil, names = _tables([prev_positions if prev_built else None, positions], [prev_fills if prev_built else None, fills], hl_coins)
    seen = np.zeros(len(names), bool); where = np.zeros(len(names), np.int64)
    spans = _hole_spans(day, hole_hours, prev_hole_hours, prev_built)
    kin = np.searchsorted(tk + DELAY_US, u, side='right') - 1                           # the snapshot in force: t_k + 1 s <= u
    have = kin >= 0
    age = np.where(have, u - tk[np.maximum(kin, 0)], -1) if len(tk) else np.full(N_MIN, -1)
    hole = np.zeros(N_MIN, bool)
    for a, z in spans:                                                                   # a HOLE hour meets (t_k, u - 1 s]
        lo = np.where(have, tk[np.maximum(kin, 0)], -2 ** 62) if len(tk) else np.full(N_MIN, -2 ** 62)
        hole |= (u - DELAY_US >= a) & (lo < z - 1)
    base = np.where(~have, 'NO_HISTORY' if prev_built else 'HOLE', np.where(hole, 'HOLE', np.where(age > MAX_AGE_US, 'STALE_SNAPSHOT', '')))
    out = {}
    for hl, ours in pairs:
        S = {n: np.full(N_MIN, np.nan) for n in NAMES}; nacc = np.zeros(N_MIN, np.int64)
        R = {n: base.astype(object).copy() for n in ('S01', 'S02', 'S03', 'S04')}
        pv, pr = _px_at(px.get(ours) if px else None, u)
        f = fil.get(hl)
        for k in sorted(set(kin[(base == '')].tolist())):
            mins = np.flatnonzero((kin == k) & (base == ''))
            sa, sz = snaps[hl][k] if hl in snaps else (np.zeros(0, np.int64), np.zeros(0))
            if f is not None:
                fm = (f[0] >= bk[k]) & (f[1] <= u[mins[-1]] - DELAY_US)
                fb, fa, fs = f[1][fm], f[2][fm], f[3][fm]
                o = np.argsort(fb, kind='stable'); fb, fa, fs = fb[o], fa[o], fs[o]
            else:
                fb, fa, fs = np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0)
            both = np.r_[sa, fa]; seen[both] = True; accts = np.flatnonzero(seen); seen[accts] = False   # the accounts, ranked by
            where[accts] = np.arange(len(accts)); inv = where[both]                              # address, without a sort
            pos = np.zeros(len(accts)); np.add.at(pos, inv[:len(sa)], sz)
            fi = inv[len(sa):]; cut = np.searchsorted(fb, u[mins] - DELAY_US, side='right'); done = 0
            rank = np.arange(len(accts))
            for m, c in zip(mins, cut):
                if c > done:
                    np.add.at(pos, fi[done:c], fs[done:c]); done = c
                live = np.abs(pos) >= ZERO
                if not live.any():
                    for n in R:
                        R[n][m] = 'NO_POSITIONS'
                    continue
                p = pos[live]; nacc[m] = len(p)
                S['S01'][m] = p[p > 0].sum(); S['S02'][m] = -p[p < 0].sum(); S['S03'][m] = _top_share(p, rank[live])
                if pr[m] != '':
                    R['S04'][m] = 'NO_PRICE'
                else:
                    S['S04'][m] = p[np.abs(p) * pv[m] >= BIG_USD].sum()
        for n in ('S01', 'S02', 'S03', 'S04'):
            S[n] = np.where(R[n] == '', S[n], np.nan)
        # HM2: liquidated dollars of (u - 60 s, u] over HM1 x price at u - 60 s
        prev1 = {n: np.r_[np.nan, S[n][:-1]] for n in ('S01', 'S02')}
        prevr = {n: np.concatenate([np.array(['HOLE'], object), R[n][:-1]]) for n in ('S01', 'S02')}
        ci = (carry_in or {}).get(ours)
        if ci is not None:
            for n in ('S01', 'S02'):
                prev1[n][0] = ci[n]; prevr[n][0] = ci['reason_' + n]
        qv, qr = _px_at(px.get(ours) if px else None, u - MIN_US)
        L = liq.get(ours) if liq else None
        for n, src, hm in (('S05', 'S01', 'S01'), ('S06', 'S02', 'S02')):
            if L is None:
                win = np.zeros(N_MIN); bad = np.ones(N_MIN, bool)
            else:
                lu = np.asarray(L['u_us'], np.int64); lv = np.asarray(L[src], np.float64); lr = np.asarray(L['reason'], object)
                cs = np.r_[0.0, np.cumsum(np.where(lr == '', lv, 0.0))]; cb = np.r_[0, np.cumsum(lr != '')]
                lo = np.searchsorted(lu, u - MIN_US, side='right'); hi = np.searchsorted(lu, u, side='right')
                win = cs[hi] - cs[lo]; bad = ((cb[hi] - cb[lo]) > 0) | ((hi - lo) != MIN_US // PX.STEP_US)
            den = prev1[hm] * qv; hr = prevr[hm]
            r = np.where(bad | (hr == 'HOLE'), 'HOLE', np.where(np.isin(hr, ['STALE_SNAPSHOT', 'NO_HISTORY']), 'STALE_SNAPSHOT',
                         np.where(qr != '', 'NO_PRICE', np.where((hr == 'NO_POSITIONS') | ~(den > 0), 'NO_POSITIONS', ''))))
            R[n] = r.astype(object); S[n] = np.where(r == '', win / np.where(den > 0, den, 1.0), np.nan)
        out[ours] = dict(u_us=u, empty_reason=R, stale=((age > STALE_US) & have).astype(np.int8), snapshot_age_s=np.where(have, age / 1e6, np.nan),
                         flags=np.where(have, 'SNAPSHOT_AGE', '').astype(object), accounts=nacc, **S)
    return out


def carry_out(out):
    return {c: {'S01': float(o['S01'][-1]), 'S02': float(o['S02'][-1]), 'reason_S01': o['empty_reason']['S01'][-1],
                'reason_S02': o['empty_reason']['S02'][-1]} for c, o in out.items()}


def raw_check(day, out, positions, prev_positions, fills, prev_fills, coin_map, prev_built=True, rel=1e-9, max_share=0.001,
              hole_hours=(), prev_hole_hours=(), max_dev=1e-6):
    """(a) the snapshot tie: for each pair (k, k+1) with t_(k+1) in D, every account's szi(k) + its PERP fills of blocks [b_k, b_(k+1))
    equals szi(k+1) within rel x (|szi(k)| + the account's traded size in the window + |szi(k+1)|) plus 1e-12 coins (float rounding
    grows with the sizes summed: on 20251010/15 a 1e-9 bar on the position alone named 1e-10-coin dust; BUILD3 default); a pair whose window meets a fills HOLE hour is skipped and named; a pair whose share of
    differing accounts is above max_share, or whose summed absolute deviation is above max_dev of the snapshot's gross positions (OX-DATA
    HLR-08: a headcount never clears a large error; BUILD3 default 1e-6, for the card's next edition), refuses the day; (b) S01 = S02 within rel (plus 1e-6 coins) at every valued minute; (c) every
    minute whose rebuild window (t_k, u - 1 s] meets a HOLE hour is EMPTY HOLE on S01-S04"""
    hl_of = {ours: hl for hl, ours in coin_map.items() if ours is not None}
    tk, bk, snaps, fil, names = _tables([prev_positions if prev_built else None, positions], [prev_fills if prev_built else None, fills],
                                        list(hl_of.values()))
    d0 = PX.day0_us(day); spans = _hole_spans(day, hole_hours, prev_hole_hours, prev_built)
    ok = True; lines = []; named = []; tie = []
    for ours in sorted(out):
        hl = hl_of[ours]
        for k in range(len(tk) - 1):
            if not (d0 <= tk[k + 1] < d0 + DAY_US):
                continue
            if any(tk[k] < z and tk[k + 1] > a for a, z in spans):
                named.append('%s tie %d -> %d skipped: a fills HOLE hour between' % (ours, tk[k], tk[k + 1])); continue
            sa, sz = snaps[hl][k]; ta, tz = snaps[hl][k + 1]; NA = len(names)
            reb = np.bincount(sa, weights=sz, minlength=NA); scale = np.abs(reb)
            f = fil.get(hl)
            if f is not None:
                m = (f[0] >= bk[k]) & (f[0] < bk[k + 1])
                reb += np.bincount(f[2][m], weights=f[3][m], minlength=NA)
                scale = scale + np.bincount(f[2][m], weights=np.abs(f[3][m]), minlength=NA)   # the sizes summed into the rebuild
            nxt = np.bincount(ta, weights=tz, minlength=NA)
            live = (np.abs(reb) >= ZERO) | (np.abs(nxt) >= ZERO)
            # float rounding grows with the sizes summed, not with what is left: rel x (|szi_k| + the account's traded size + |szi_k+1|)
            bad = live & (np.abs(reb - nxt) > rel * (scale + np.abs(nxt)) + 1e-12)
            accts = np.flatnonzero(live); diff = np.flatnonzero(bad).tolist()
            share = len(diff) / len(accts) if len(accts) else 0.0
            gross = float(np.abs(nxt).sum()); dev = float(np.abs(reb - nxt)[bad].sum()); dshare = dev / gross if gross > 0 else (np.inf if dev else 0.0)
            tie.append(dict(coin=ours, t_k=int(tk[k]), t_k1=int(tk[k + 1]), accounts=len(accts), differ=len(diff), share=share,
                            deviation_coins=dev, deviation_share=dshare))
            if share > max_share or dshare > max_dev:                                    # OX-DATA HLR-08: a headcount never clears size
                ok = False; lines.append('%s (a) tie %d -> %d: %d of %d accounts differ (%.4f), %.6g coins = %.3g of gross: REFUSED; first %s' % (
                    ours, tk[k], tk[k + 1], len(diff), len(accts), share, dev, dshare, [str(names[i]) for i in sorted(diff)[:3]]))
            elif diff:
                named.append('%s (a) tie %d -> %d: %d of %d accounts differ (within %.4f)' % (ours, tk[k], tk[k + 1], len(diff), len(accts), max_share))
        o = out[ours]; v = (o['empty_reason']['S01'] == '') & (o['empty_reason']['S02'] == '')
        bal = np.abs(o['S01'][v] - o['S02'][v]) <= rel * np.maximum(o['S01'][v], o['S02'][v]) + 1e-6
        if not bal.all():
            ok = False; lines.append('%s (b) long != short at %d minutes: REFUSED' % (ours, int((~bal).sum())))
        u = grid(day); kin = np.searchsorted(tk + DELAY_US, u, side='right') - 1
        lo = np.where(kin >= 0, tk[np.maximum(kin, 0)], -2 ** 62) if len(tk) else np.full(N_MIN, -2 ** 62)
        exp = np.zeros(N_MIN, bool)
        for a, z in spans:
            exp |= (u - DELAY_US >= a) & (lo < z - 1) & (kin >= 0)
        for n in ('S01', 'S02', 'S03', 'S04'):
            if (o['empty_reason'][n][exp] != 'HOLE').any():
                ok = False; lines.append('%s (c) %s: %d rebuild minutes over a HOLE hour not EMPTY HOLE: REFUSED' % (
                    ours, n, int((o['empty_reason'][n][exp] != 'HOLE').sum())))
        lines.append('%s ties %d' % (ours, sum(1 for r in tie if r['coin'] == ours)))
    return dict(ok=bool(ok), lines=lines, named=named, tie=tie)


def write_day(day, out, root, coins, sources, prev_out=None, seal=None, catalog=None):
    """the part X1.HLPOSM of day D through lab3.write.write_part (step 60; cell m = point m); prev_out = D-1's output for C1's first hour"""
    if PX.LAB3_CODE not in os.sys.path:
        os.sys.path.insert(0, PX.LAB3_CODE)
    from lab3 import write as W
    cat = catalog or {'X1.HLPOSM.%s' % n: {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'} for n in NAMES}
    prev = str(W._prev(int(day)))

    def rows(o, d, n):
        v = np.asarray(o[n], np.float64); e = o['empty_reason'][n]; ok = e == ''; k = len(v)
        bits = np.full(k, None, object)
        if ok.any():
            bits[ok] = v[ok].view(np.uint64).tolist()
        st = o['stale'] if n in ('S01', 'S02', 'S03', 'S04') else np.zeros(k, np.int8)
        return {'day': np.full(k, int(d), np.int64), 'as_of_us': o['u_us'], 'known_at_us': o['u_us'], 'value_kind': np.where(ok, 1, 0).astype(np.int64),
                'value_bits': bits, 'value_txt': np.full(k, None, object), 'empty_reason': np.where(ok, '', e).astype(object),
                'stale': np.asarray(st, np.int64)}
    codes = {}
    for n in NAMES:
        per = {}
        for c in coins:
            parts = ([rows(prev_out[c], prev, n)] if prev_out is not None and c in prev_out else []) + ([rows(out[c], day, n)] if c in out else [])
            if parts:
                per[c] = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
        code = {'step': 60, 'kind': 'NUMBER', 'rows': per}
        if prev_out is None:
            code['no_prev'] = True
        codes['X1.HLPOSM.%s' % n] = code
    return W.write_part(root, int(day), 'X1.HLPOSM', codes, list(coins), catalog=cat, sources=sources, seal=seal)
