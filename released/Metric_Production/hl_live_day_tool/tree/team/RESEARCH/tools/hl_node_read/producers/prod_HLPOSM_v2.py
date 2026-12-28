# Owner-authorized successor; see ARCH_SUCCESSOR_V2.md. Historical prose below is overridden by its V2 contract.
"""Unsigned HLPOSM successor. Contract: ARCH_SUCCESSOR_V2.md and
HM1_V3, HM2_V3, HM3_V1, HM4_V1, PRODUCER_HLPOSM_V3.
Historical releases remain unchanged; modeled availability is not observed arrival.
"""
import os

import numpy as np

import prod_HLPX_v2 as PX

MIN_US, N_MIN, DELAY_US = 60_000_000, 1440, 1_000_000
MAX_AGE_US, STALE_US, BIG_USD, TOP, ZERO = 3_900_000_000, 3_600_000_000, 1_000_000.0, 100, 1e-9
DAY_US, HOUR_US = PX.DAY_US, PX.HOUR_US
GROUP, EDITION = 'HLPOSM', 2
NAMES = tuple('S%02d'%i for i in range(1,10))
LABELS = {'S01': 'hl_oi_long_coins_1m', 'S02': 'hl_oi_short_coins_1m', 'S03': 'hl_top100_long_share_1m', 'S04': 'hl_big_net_coins_1m', 'S05': 'hl_long_liq_to_prior_oi_ratio_60s', 'S06': 'hl_short_liq_to_prior_oi_ratio_60s', 'S07': 'hl_prior_long_exposure_hit_share_60s', 'S08': 'hl_prior_short_exposure_hit_share_60s', 'S09': 'hl_fixed_big_cohort_net_change_coins_60s'}
REASONS = {n: ('HOLE', 'STALE_SNAPSHOT', 'NO_POSITIONS', 'NO_HISTORY') for n in ('S01', 'S02', 'S03')}
REASONS['S04'] = REASONS['S01'] + ('NO_PRICE',)
REASONS['S05'] = REASONS['S06'] = ('HOLE', 'STALE_SNAPSHOT', 'NO_PRICE', 'NO_POSITIONS')
CARDS = {'HM1_V3': 'team/RAWCHECK/notes/BUILD/HLPOSM/HM1_V3.yaml', 'HM2_V3': 'team/RAWCHECK/notes/BUILD/HLPOSM/HM2_V3.yaml', 'HM3_V1': 'team/RAWCHECK/notes/BUILD/HLPOSM/HM3_V1.yaml', 'HM4_V1': 'team/RAWCHECK/notes/BUILD/HLPOSM/HM4_V1.yaml', 'PRODUCER_HLPOSM_V3': 'team/RAWCHECK/notes/BUILD/HLPOSM/PRODUCER_HLPOSM_V3.yaml'}


def grid(day):
    return PX.day0_us(day) + MIN_US * np.arange(N_MIN, dtype=np.int64)


def _get(t, k):
    from metric_runtime import column
    return column(t, k)


def _n(t):
    if t is None:
        return 0
    return t.num_rows if hasattr(t, 'num_rows') else len(t[next(iter(t))])


def _enc(t, k):
    """(codes int64, dictionary U) of a text column: pyarrow's hash dictionary on a table, np.unique on arrays"""
    from metric_runtime import dictionary
    return dictionary(t, k)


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
            ft = np.asarray(_get(t, 'funding_time_us')).astype(np.int64)
            if not _has(t, 'block_time_us'):
                raise ValueError('positions require containing block_time_us')
            ft = np.maximum(ft, np.asarray(_get(t, 'block_time_us'), np.int64))
            bn = np.asarray(_get(t, 'block_number')).astype(np.int64)
            gs['P'].append(dict(ft=ft[ok], bn=bn[ok], m=mapped[ok], coin=coin[ok], acc=acc[ok], szi=np.asarray(_get(t, 'szi'), np.float64)[ok]))
        else:
            sc, sd = _enc(t, 'side'); sgn = np.where(sd == 'B', 1.0, np.where(sd == 'A', -1.0, 0.0))[sc] * np.asarray(_get(t, 'sz'), np.float64)
            gs['F'].append(dict(bn=np.asarray(_get(t, 'block_number')).astype(np.int64)[mapped], bt=np.asarray(_get(t, 'block_time_us')).astype(np.int64)[mapped],
                                coin=coin[mapped], acc=acc[mapped], sgn=sgn[mapped]))
    snaps, fil = {}, {}
    tk = bk = np.zeros(0, np.int64)
    if gs['P']:
        P = {k: np.concatenate([g[k] for g in gs['P']]) for k in gs['P'][0]}
        from metric_runtime.grouping import unique_pairs
        key, sid = unique_pairs(P['ft'],P['bn'])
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
    if series is None or len(series['u_us']) == 0:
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
                carry_in=None, missing_spans=(), prepared_positions=None):
    u = grid(day)
    pairs = sorted(((hl, ours) for hl, ours in coin_map.items() if ours is not None), key=lambda kv: kv[1])
    hl_coins = [hl for hl, _ in pairs]
    tk, bk, snaps, fil, names = prepared_positions if prepared_positions is not None else _tables([prev_positions if prev_built else None, positions], [prev_fills if prev_built else None, fills], hl_coins)
    seen = np.zeros(len(names), bool); where = np.zeros(len(names), np.int64)
    spans = _hole_spans(day, hole_hours, prev_hole_hours, prev_built) + list(missing_spans)
    kin = np.searchsorted(tk + DELAY_US, u, side='right') - 1                           # the snapshot in force: t_k + 1 s <= u
    have = kin >= 0
    age = np.where(have, u - (tk[np.maximum(kin, 0)] + DELAY_US), -1) if len(tk) else np.full(N_MIN, -1)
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
        from position_extensions_v2 import MinuteExtensions
        ext = MinuteExtensions(u,names,hl,[prev_fills if prev_built else None,fills],pv,pr,spans,BIG_USD)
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
                ext.observe(m, accts, pos)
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
                lu = np.asarray(L['u_us'], np.int64)
                if np.any(np.diff(lu) <= 0) or np.any(lu % PX.STEP_US):
                    raise ValueError('liquidation grid must be unique, sorted and aligned')
                lv = np.asarray(L[src], np.float64); lr = np.asarray(L['reason'], object)
                cs = np.r_[0.0, np.cumsum(np.where(lr == '', lv, 0.0))]; cb = np.r_[0, np.cumsum(lr != '')]
                lo = np.searchsorted(lu, u - MIN_US, side='right'); hi = np.searchsorted(lu, u, side='right')
                win = cs[hi] - cs[lo]; bad = ((cb[hi] - cb[lo]) > 0) | ((hi - lo) != MIN_US // PX.STEP_US)
            den = prev1[hm] * qv; hr = prevr[hm]
            r = np.where(bad | (hr == 'HOLE'), 'HOLE', np.where(np.isin(hr, ['STALE_SNAPSHOT', 'NO_HISTORY']), 'STALE_SNAPSHOT',
                         np.where(qr != '', 'NO_PRICE', np.where((hr == 'NO_POSITIONS') | ~(den > 0), 'NO_POSITIONS', ''))))
            R[n] = r.astype(object); S[n] = np.where(r == '', win / np.where(den > 0, den, 1.0), np.nan)
        out[ours] = dict(u_us=u, empty_reason=R, stale=((age > STALE_US) & have).astype(np.int8), snapshot_age_s=np.where(have, age / 1e6, np.nan),
                         flags=np.where(have, 'SNAPSHOT_AGE', '').astype(object), accounts=nacc, **S)
        ext.finish(out[ours])
    # Globally observed snapshots distinguish absent listing from missing source.
    for hl,ours in coin_map.items():
        if ours is None or ours not in out:continue
        if prev_built and prev_positions is not None and len(tk) and not any(len(a) for a,p in snaps.get(hl,())):
            for name,reason in out[ours]['empty_reason'].items():
                reason[:]='NOT_LISTED';out[ours][name][:]=np.nan
    return out


def carry_out(out):
    return {c: {'S01': float(o['S01'][-1]), 'S02': float(o['S02'][-1]), 'reason_S01': o['empty_reason']['S01'][-1],
                'reason_S02': o['empty_reason']['S02'][-1]} for c, o in out.items()}


def raw_check(day, out, positions, prev_positions, fills, prev_fills, coin_map, prev_built=True, rel=1e-9, max_share=0.001,
              hole_hours=(), prev_hole_hours=(), missing_spans=(), prepared_positions=None):
    """(a) the snapshot tie: for each pair (k, k+1) with t_(k+1) in D, every account's szi(k) + its PERP fills of blocks [b_k, b_(k+1))
    equals szi(k+1) within rel (plus 1e-12 coins); a pair whose window meets a fills HOLE hour is skipped and named; a pair whose share of
    differing accounts is reported; any unexplained numerical discrepancy refuses the day; (b) S01 = S02 within rel (plus 1e-6 coins) at every valued minute; (c) every
    minute whose rebuild window (t_k, u - 1 s] meets a HOLE hour is EMPTY HOLE on S01-S04"""
    hl_of = {ours: hl for hl, ours in coin_map.items() if ours is not None}
    tk, bk, snaps, fil, names = prepared_positions if prepared_positions is not None else _tables([prev_positions if prev_built else None, positions], [prev_fills if prev_built else None, fills],
                                        list(hl_of.values()))
    d0 = PX.day0_us(day); spans = _hole_spans(day, hole_hours, prev_hole_hours, prev_built) + list(missing_spans)
    ok = True; lines = []; named = []; tie = []
    for ours in sorted(out):
        if np.all(out[ours]['empty_reason']['S01'] == 'NOT_LISTED'):
            named.append(ours+' NOT_LISTED: no position rows in supplied snapshot support')
            continue
        hl = hl_of[ours]
        for k in range(len(tk) - 1):
            if not (d0 <= tk[k + 1] < d0 + DAY_US):
                continue
            if any(tk[k] < z and tk[k + 1] > a for a, z in spans):
                named.append('%s tie %d -> %d skipped: a fills HOLE hour between' % (ours, tk[k], tk[k + 1])); continue
            sa, sz = snaps[hl][k]; ta, tz = snaps[hl][k + 1]; NA = len(names)
            # NumPy returns int64 for empty weighted input; later fills still
            # carry fractional native quantities and require a float accumulator.
            reb = np.bincount(sa, weights=sz, minlength=NA).astype(np.float64, copy=False)
            f = fil.get(hl)
            ids,qty=np.zeros(0,np.int64),np.zeros(0)
            if f is not None:
                m = (f[0] >= bk[k]) & (f[0] < bk[k + 1])
                ids,qty=f[2][m],f[3][m]
                reb += np.bincount(ids, weights=qty, minlength=NA)
            nxt = np.bincount(ta, weights=tz, minlength=NA)
            from metric_runtime.numeric import reconcile_suspects
            naive_max=float(np.max(np.abs(reb-nxt))) if len(reb) else 0.
            reb,refined=reconcile_suspects(reb,nxt,sa,sz,ids,qty,rel,1e-12,(np.abs(reb)>=ZERO)|(np.abs(nxt)>=ZERO))
            live = (np.abs(reb) >= ZERO) | (np.abs(nxt) >= ZERO)
            bad = live & (np.abs(reb - nxt) > rel * np.maximum(np.abs(reb), np.abs(nxt)) + 1e-12)
            accts = np.flatnonzero(live); diff = np.flatnonzero(bad).tolist()
            share = len(diff) / len(accts) if len(accts) else 0.0
            tie.append(dict(coin=ours, t_k=int(tk[k]), t_k1=int(tk[k + 1]), accounts=len(accts), differ=len(diff), share=share))
            error = np.abs(reb - nxt)
            gross = float(np.abs(nxt).sum())
            tie[-1].update(decimal_recomputed_accounts=refined,naive_max_abs_error=naive_max,max_abs_error=float(error.max()) if len(error) else 0.,
                sum_abs_error=float(error.sum()), gross_coins=gross,
                error_over_gross=float(error.sum()/gross) if gross else None,
                affected_gross_coins=float(np.abs(nxt)[bad].sum()),
                known_at_us=int(tk[k+1]+DELAY_US))
            if diff:
                ok = False
                lines.append('%s snapshot tie: %d accounts outside numerical tolerance: REFUSED' % (ours,len(diff)))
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
