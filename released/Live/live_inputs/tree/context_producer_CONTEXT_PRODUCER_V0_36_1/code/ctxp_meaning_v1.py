#!/usr/bin/env python3
# why: team/RESEARCH/plans/PLAN_CONTEXT_PRODUCER_20261101.md section 8
"""ctxp_meaning_v1.py (CTXPROD, 1 Nov 2026): does each X1.CTXP value mean what its name says? Pass lines fixed here, before this tool's first run. It imports no producer code: it reads the stored values, the lab's
OTHER rows (per-coin C1.S14, MARKET A1.S12, D3.S17) and Binance's own published open interest, routes the producer does not use for that value. A check with nothing to compare says NOT_PROVEN, never PASS.
  ctxp_meaning_v1.py --store ROOT --lab-days ROOT --lab3-code DIR --metrics-root DIR --days D,D,.. --crash-day D --out DIR
Refuses a day from 1 Mar 2026: this tool prints values. Writes MEANING.tsv (one row per check), BY_NAME.tsv (one row per metric), STATUS.json last. Exit 3 on any FAIL."""
import argparse, calendar, json, os, sys, time
import numpy as np
M = 1440


def rank(x):
    o = np.argsort(x); r = np.empty(len(x)); r[o] = np.arange(len(x)); return r


def spearman(a, b):
    k = np.isfinite(a) & np.isfinite(b)
    return float(np.corrcoef(rank(a[k]), rank(b[k]))[0, 1]) if k.sum() > 2 else float('nan')


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab-days', 'lab3-code', 'metrics-root', 'days', 'crash-day', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--counts-only', action='store_true', help='PASS, FAIL and how many, no value, gap or correlation: for any month')
    a = p.parse_args(argv)
    days = sorted(int(x) for x in a.days.split(',')); crash = int(a.crash_day)
    if days[-1] >= 20260301 and not a.counts_only:
        print('REFUSED: values are shown here; from 1 Mar 2026 only counts may be reported (--counts-only)'); return 2
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG
    st = LD.Days(a.store, 'build'); lab = LD.Days(a.lab_days, 'build')
    NUM = [n for n in REG.NAMES if n['kind'] != 'word']
    V = {n['label']: np.concatenate([st.read(n['code'], 'v', [d], ['MARKET'])[0, 0] for d in days]) for n in NUM}
    E = {n['label']: np.concatenate([st.read(n['code'], 'e', [d], ['MARKET'])[0, 0] for d in days]) for n in NUM}
    day_of = np.repeat(np.array(days), M)
    rows = []

    def check(names, what, n, bad, detail='', rule=''):
        """n compared, bad failing: PASS only with something compared"""
        v = 'NOT_PROVEN' if n == 0 else 'FAIL' if bad else 'PASS'
        detail = '' if a.counts_only else detail
        rows.append((','.join(names), what, rule, n, bad, v, detail))

    def rng(names, lo, hi):
        for x in names:
            f = np.isfinite(V[x]); b = int(((V[x][f] < lo) | (V[x][f] > hi)).sum())
            check([x], 'range %g to %g' % (lo, hi), int(f.sum()), b, 'min %s max %s' % (V[x][f].min() if f.any() else 'none', V[x][f].max() if f.any() else 'none'), 'every value')

    def rows_lab(code, row):
        return np.concatenate([lab.read(code, 'v', [d], [row])[0, 0] for d in days])

    # 1. ranges and relations among names
    H = ('6h', '24h', '7d')
    rng(['%s_%s' % (k, h) for k in ('down_share', 'up_share', 'below0') for h in H], 0, 1)
    rng(['n_liq_min_all', 'n_liq_min_usdt', 'n_spread_min', 'n_depth_min'], 0, 5)
    rng(['n_spread_hist', 'n_depth_hist'], 0, 1439); rng(['n_btc_moves_all'], 0, 1440)
    rng(['days_btc_vol_den', 'days_btc_vol_den_all'], 0, 30); rng(['oi_age_s'], 0, 900)
    rng(['btc_vol_num', 'btc_vol_den', 'btc_vol_num_all', 'btc_vol_den_all', 'btc_vol_den_all_day', 'mkt_oi_usd', 'mkt_oi_usd_w0', 'liqL_5m', 'liqS_5m', 'liqL_usdt_5m', 'liqS_usdt_5m', 'liqL_oi_bp_5m', 'liqS_oi_bp_5m', 'spread_5m', 'depth_5m'], 0, 1e15)
    R = V['roster_n']
    for x in ['n_coins_' + h for h in H] + ['n_coins_oi', 'n_coins_liq', 'n_coins_liq_now', 'n_chg_1h', 'n_chg_24h']:
        f = np.isfinite(V[x]); check([x], 'at most roster_n', int(f.sum()), int((V[x][f] > R[f]).sum()), 'lowest share of roster %.3f' % np.nanmin(V[x] / R), 'every value')
    for r_, n_, d_ in (('btc_vol_regime', 'btc_vol_num', 'btc_vol_den'), ('btc_vol_regime_all', 'btc_vol_num_all', 'btc_vol_den_all'), ('btc_vol_regime_all_day', 'btc_vol_num_all', 'btc_vol_den_all_day')):
        f = np.isfinite(V[r_]); check([r_], 'equals num / den', int(f.sum()), int((np.abs(V[r_][f] * V[d_][f] / V[n_][f] - 1) > 1e-12).sum()), '', '1e-12 relative')
    for bp, u in (('liqL_oi_bp_5m', 'liqL_usdt_5m'), ('liqS_oi_bp_5m', 'liqS_usdt_5m')):
        f = np.isfinite(V[bp]); check([bp], 'equals usdt / base x 1e4', int(f.sum()), int((np.abs(V[bp][f] - V[u][f] / V['mkt_oi_usd_w0'][f] * 1e4) > 1e-9).sum()), '', '1e-9')
    for u, al in (('liqL_usdt_5m', 'liqL_5m'), ('liqS_usdt_5m', 'liqS_5m')):
        f = np.isfinite(V[u]) & np.isfinite(V[al]); check([u], 'at or below all contracts', int(f.sum()), int((V[u][f] > V[al][f] + 1e-6).sum()), '', 'every value')
    f = np.isfinite(V['b15_prior15']); check(['n_b15_prior15', 'roster_n_prior15'], 'count at or below its roster', int(f.sum()), int((V['n_b15_prior15'][f] > V['roster_n_prior15'][f]).sum()), '', 'every value')
    for d in days:
        k = day_of == d; x = V['btc_vol_den_all_day'][k]
        check(['btc_vol_den_all_day'], 'one value across %d' % d, int(np.isfinite(x).sum()), int(np.unique(x[np.isfinite(x)]).size > 1), '', 'unique')
    check(['roster_n'], 'one value per day', len(days), sum(np.unique(R[day_of == d]).size != 1 for d in days), '', 'unique')
    # 2. empties are words, never 0: an empty cell has a reason, a value has none
    for x in V:
        f = np.isfinite(V[x]); check([x], 'value has no reason; empty has one', len(f), int((E[x][f] != 0).sum() + (E[x][~f] == 0).sum()), 'empty %d' % int((~f).sum()), 'every cell')

    # 3. another route in the lab
    t0s = {d: calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days}
    btc14 = rows_lab('C1.S14', 'BTC'); f = np.isfinite(btc14) & np.isfinite(V['btc_24h'])
    check(['btc_24h'], "against the lab's C1.S14 of BTC", int(f.sum()), int((np.abs(btc14[f] - V['btc_24h'][f]) >= 0.01).sum()), 'max diff %.5f' % np.abs(btc14[f] - V['btc_24h'][f]).max(), 'under 0.01 pct')
    med = []; dn = []; up = []; b0 = []
    for d in days:
        pt = lab.part_of('C13.S05', str(d)); coins = [c for c in lab.index(str(d), pt)['coins'] if c != 'MARKET']
        x = lab.read('C1.S14', 'v', [d], coins)[0]
        with np.errstate(invalid='ignore'):
            n = np.isfinite(x).sum(0).astype(float); n[n == 0] = np.nan
            med.append(np.nanmedian(x, axis=0)); dn.append((x <= -2).sum(0) / n); up.append((x >= 2).sum(0) / n); b0.append((x < 0).sum(0) / n)
    med, dn, up, b0 = map(np.concatenate, (med, dn, up, b0))
    for name, y, tol in (('med_24h', med, 0.05), ('down_share_24h', dn, 0.04), ('up_share_24h', up, 0.04), ('below0_24h', b0, 0.04)):
        f = np.isfinite(y) & np.isfinite(V[name]); d_ = np.abs(y[f] - V[name][f])
        check([name], "against the coins' own C1.S14 (another producer)", int(f.sum()), int((d_ >= tol).sum()), 'max diff %.5f, median %.5f' % (d_.max(), np.median(d_)), 'under %g' % tol)
    for s_, code in (('liqL_5m', 'A1.S12'), ('liqS_5m', 'A1.S13')):
        x = rows_lab(code, 'MARKET'); w = np.lib.stride_tricks.sliding_window_view(np.concatenate([np.full(4, np.nan), x]), 5)
        f = np.isfinite(V[s_]) & np.isfinite(w).all(1) & (np.tile(np.arange(M), len(days)) >= 4); y = np.nansum(w, axis=1); d_ = np.abs(y[f] - V[s_][f])   # the given days are not neighbours: no window across a join
        check([s_], "against the sum of the lab's MARKET %s" % code, int(f.sum()), int((d_ > 5 * (0.5 * R[f] + 0.5)).sum()), 'max diff %.1f USD' % d_.max(), 'within whole-dollar rounding: 5 x (0.5 coins + 0.5)')
    dep = rows_lab('D3.S17', 'MARKET'); rho = spearman(V['depth_ratio_24h'], dep)
    check(['depth_ratio_24h', 'depth_5m'], 'moves against D3.S17 (+ = thinner)', int(np.isfinite(V['depth_ratio_24h'] + dep).sum()), int(not rho < -0.3), 'Spearman %.3f' % rho, 'below -0.3')
    sp = rows_lab('D2.S04', 'MARKET'); rho = spearman(V['spread_5m'], sp)
    check(['spread_5m'], 'tracks the minute spread D2.S04', int(np.isfinite(V['spread_5m'] + sp).sum()), int(not rho > 0.9), 'Spearman %.3f' % rho, 'above 0.9')
    f = np.isfinite(V['btc_7d'] + V['btc_7d_compound']); s_ = float((np.sign(V['btc_7d'][f]) == np.sign(V['btc_7d_compound'][f])).mean()) if f.any() else float('nan')
    check(['btc_7d', 'btc_7d_compound'], 'two routes to a week agree in sign', int(f.sum()), int(not s_ >= 0.95), 'share %.4f; max gap %.3f pct' % (s_, np.abs(V['btc_7d'][f] - V['btc_7d_compound'][f]).max() if f.any() else 0), 'at least 0.95')
    rho = spearman(V['btc_vol_num'], V['btc_vol_num_all'])
    check(['btc_vol_num', 'btc_vol_num_all'], 'the two spreads measure one thing', int(np.isfinite(V['btc_vol_num'] + V['btc_vol_num_all']).sum()), int(not rho >= 0.9), 'Spearman %.3f' % rho, 'at least 0.90')
    # the price effect: chg - qchg moves with the median coin over the same hour: a price rise lifts dollars, not positions
    c = rows_lab('C2.S03', 'MARKET'); dq = V['mkt_oi_chg_1h'] - V['mkt_oi_qchg_1h']; rho = spearman(dq, c)
    check(['mkt_oi_chg_1h', 'mkt_oi_qchg_1h'], 'dollars less positions follows price (C2.S03)', int(np.isfinite(dq + c).sum()), int(not rho > 0.7), 'Spearman %.3f' % rho, 'above 0.7')
    c24 = med; dq = V['mkt_oi_chg_24h'] - V['mkt_oi_qchg_24h']; rho = spearman(dq, c24)
    check(['mkt_oi_chg_24h', 'mkt_oi_qchg_24h'], 'dollars less positions follows price (24 h)', int(np.isfinite(dq + c24).sum()), int(not rho > 0.7), 'Spearman %.3f' % rho, 'above 0.7')

    # 3b. more routes, fixed before their first run: the same quantity from readings the producer does not use for it
    def lines_for(code, row, ds):
        out = np.full(len(ds) * M, np.nan)
        for i, dd in enumerate(ds):
            try:
                out[i * M:(i + 1) * M] = lab.read(code, 'v', [dd], [row])[0, 0]
            except LD.NotBuilt:
                pass
        return out
    import datetime

    def back(d, n):
        return [int((datetime.datetime.strptime(str(d), '%Y%m%d') - datetime.timedelta(days=k)).strftime('%Y%m%d')) for k in range(n, -1, -1)]
    # BTC jumpiness from the BTC mid itself, not C1.S18
    Rn, Rd, Rr, An, Ad, Ar, Add = [], [], [], [], [], [], []
    for d in days:
        ds = back(d, 32); mid = lines_for('C13.S05', 'BTC', ds)
        with np.errstate(invalid='ignore', divide='ignore'):
            mv = 100.0 * (mid[60:] / mid[:-60] - 1.0)
        mv = np.concatenate([np.full(60, np.nan), mv]); j0 = 32 * M; num24 = np.full((M, 31), np.nan)
        for k in range(M):
            for dd in range(31):
                x = mv[j0 + k - M * dd - 60 * np.arange(24)]
                if np.isfinite(x).all():
                    num24[k, dd] = x.std()
        cnt = np.isfinite(num24[:, 1:]).sum(1); den = np.array([np.nanmedian(num24[k, 1:]) if cnt[k] >= 10 else np.nan for k in range(M)])
        Rn.append(num24[:, 0]); Rd.append(den); Rr.append(num24[:, 0] / den)
        w = np.lib.stride_tricks.sliding_window_view(mv, M); nk = np.isfinite(w).sum(1)
        with np.errstate(invalid='ignore'):
            roll = np.where(nk >= 1368, np.nanstd(np.where(nk[:, None] > 0, w, 0.0), axis=1), np.nan)
        roll = np.concatenate([np.full(M - 1, np.nan), roll])
        past = np.column_stack([roll[j0 + np.arange(M) - M * dd] for dd in range(1, 31)]); c2 = np.isfinite(past).sum(1)
        d2 = np.array([np.nanmedian(past[k]) if c2[k] >= 10 else np.nan for k in range(M)])
        An.append(roll[j0 + np.arange(M)]); Ad.append(d2); Ar.append(roll[j0 + np.arange(M)] / d2); Add.append(np.full(M, d2[0]))
    for nm, y in (('btc_vol_num', Rn), ('btc_vol_den', Rd), ('btc_vol_regime', Rr), ('btc_vol_num_all', An), ('btc_vol_den_all', Ad), ('btc_vol_regime_all', Ar), ('btc_vol_den_all_day', Add)):
        y = np.concatenate(y); f = np.isfinite(y) & np.isfinite(V[nm]); d_ = np.abs(y[f] / V[nm][f] - 1)
        by = ' '.join('%d:%d' % (dd, int((np.abs(y / V[nm] - 1) > 0.05)[day_of == dd].sum())) for dd in days)
        check([nm], "from BTC's mid, not C1.S18", int(f.sum()), int((d_ > 0.05).sum()), 'max relative gap %.4f; over the line by day %s' % (d_.max() if f.any() else 0, by), 'within 5 pct')
    y = np.concatenate(Ar) * np.concatenate(Ad) / np.concatenate(Add); f = np.isfinite(y) & np.isfinite(V['btc_vol_regime_all_day']); d_ = np.abs(y[f] / V['btc_vol_regime_all_day'][f] - 1)
    check(['btc_vol_regime_all_day'], "from BTC's mid, not C1.S18", int(f.sum()), int((d_ > 0.05).sum()), 'max relative gap %.4f' % (d_.max() if f.any() else 0), 'within 5 pct')
    # 6 h and 7 d from trade closes, not mids, roster of the day
    T6 = {k: [] for k in ('btc', 'up', 'below0')}; T7 = {k: [] for k in ('med', 'down', 'up', 'below0')}; same7 = []; gone7 = []
    for d in days:
        pt = lab.part_of('C13.S01', str(d)); coins = [c for c in lab.index(str(d), pt)['coins'] if c != 'MARKET']; ds = back(d, 7)
        X = np.full((len(coins), len(ds) * M), np.nan)
        for i, dd in enumerate(ds):
            try:
                X[:, i * M:(i + 1) * M] = lab.read('C13.S01', 'v', [dd], coins)[0]
            except LD.NotBuilt:
                pass
        j = 7 * M + np.arange(M); Y = np.full(X.shape, np.nan)
        for i, dd in enumerate(ds):
            try:
                Y[:, i * M:(i + 1) * M] = lab.read('C13.S05', 'v', [dd], coins)[0]
            except LD.NotBuilt:
                pass
        with np.errstate(invalid='ignore', divide='ignore'):
            ac = 100.0 * (X[:, j] / X[:, j - 10080] - 1.0); am = 100.0 * (Y[:, j] / Y[:, j - 10080] - 1.0); ok = np.isfinite(ac) & np.isfinite(am)
            mc = np.where(ok, ac, np.nan); mm = np.where(ok, am, np.nan); any_ = ok.any(0); gg = np.full(M, np.nan)
            gg[any_] = np.abs(np.nanmedian(mc[:, any_], axis=0) - np.nanmedian(mm[:, any_], axis=0)); same7.append(gg); gone7.append((np.isfinite(am) & ~np.isfinite(ac)).sum(0))
            a6 = 100.0 * (X[:, j] / X[:, j - 360] - 1.0); a7 = 100.0 * (X[:, j] / X[:, j - 10080] - 1.0)
            n6 = np.isfinite(a6).sum(0).astype(float); n7 = np.isfinite(a7).sum(0).astype(float); n6[n6 == 0] = np.nan; n7[n7 == 0] = np.nan
            T6['btc'].append(a6[coins.index('BTC')]); T6['up'].append((a6 >= 1).sum(0) / n6); T6['below0'].append((a6 < 0).sum(0) / n6)
            T7['med'].append(np.nanmedian(a7, axis=0) if np.isfinite(a7).any() else np.full(M, np.nan)); T7['down'].append((a7 <= -5).sum(0) / n7); T7['up'].append((a7 >= 5).sum(0) / n7); T7['below0'].append((a7 < 0).sum(0) / n7)
    for nm, y, tol in (('btc_6h', T6['btc'], 0.1), ('up_share_6h', T6['up'], 0.1), ('med_7d', T7['med'], 0.1), ('down_share_7d', T7['down'], 0.1), ('up_share_7d', T7['up'], 0.1), ('below0_7d', T7['below0'], 0.1)):
        y = np.concatenate(y); f = np.isfinite(y) & np.isfinite(V[nm]); d_ = np.abs(y[f] - V[nm][f])
        by = ' '.join('%d:%d' % (dd, int((np.abs(y - V[nm]) >= tol)[day_of == dd].sum())) for dd in days)
        check([nm], 'from trade closes, not mids', int(f.sum()), int((d_ >= tol).sum()), 'max gap %.4f, median %.4f; over the line by day %s' % (d_.max() if f.any() else 0, np.median(d_) if f.any() else 0, by), 'under %g' % tol)
    g7 = np.concatenate(same7); f = np.isfinite(g7); gone = np.concatenate(gone7)
    check(['med_7d'], 'closes and mids over the SAME coins (the guess behind the fail above)', int(f.sum()), int((g7[f] >= 0.1).sum()), 'max gap %.4f, median %.4f; minutes where a coin had a mid but no close %d of %d' % (g7[f].max() if f.any() else 0, np.median(g7[f]) if f.any() else 0, int((gone > 0).sum()), len(gone)), 'under 0.1')
    # short side from the lab's X1.LIQX, its own producer: USDT dollars = S04 x OI dollars of 60 s before; so the short USDT sum against the lab's per-coin bp
    for nm_u, nm_b, code in (('liqS_usdt_5m', 'liqS_oi_bp_5m', 'X1.LIQX.S04'), ('liqL_usdt_5m', 'liqL_oi_bp_5m', 'X1.LIQX.S03')):
        ys = []
        for d in days:
            pt = lab.part_of('E2.S02', str(d)); coins = [c for c in lab.index(str(d), pt)['coins'] if c != 'MARKET']
            b = lab.read(code, 'v', [d], coins)[0]; b = b[:, ::b.shape[1] // M]; oi = lab.read('E2.S02', 'v', [d], coins)[0]; px = lab.read('C13.S01', 'v', [d], coins)[0]
            den = np.concatenate([np.full((len(coins), 1), np.nan), (oi * px)[:, :-1]], axis=1); usd = np.nansum(b * den / 1e4, axis=0)
            ys.append(np.concatenate([np.full(4, np.nan), np.lib.stride_tricks.sliding_window_view(usd, 5).sum(1)]))
        y = np.concatenate(ys); f = np.isfinite(y) & np.isfinite(V[nm_u]) & (V[nm_u] > 50000); rel = np.abs(y[f] / V[nm_u][f] - 1)
        check([nm_u, nm_b], "from the lab's %s (per coin, its own producer)" % code, int(f.sum()), int((np.percentile(rel, 95) > 0.05) if f.any() else 0), 'minutes above 50,000 USD; median gap %.4f, p95 %.4f' % ((np.median(rel), np.percentile(rel, 95)) if f.any() else (0, 0)), 'p95 relative gap within 5 pct')
    # the basket's 15 minute move from the coins' own mids (C1.S16 is BTC's move on every coin's row: my first route here was wrong, J20265696)
    ys = []
    for d in days:
        ds = back(d, 1); pt = lab.part_of('C13.S05', str(d)); out_ = []
        for dd in ds:
            try:
                cs = [c for c in lab.index(str(dd), lab.part_of('C13.S05', str(dd)))['coins'] if c != 'MARKET']; x = lab.read('C13.S05', 'v', [dd], cs)[0]
                pv = lab.read('C13.S05', 'v', [back(dd, 1)[0]], cs)[0]; xx = np.concatenate([pv[:, -15:], x], axis=1)
                with np.errstate(invalid='ignore', divide='ignore'):
                    out_.append(np.nanmedian(100.0 * (xx[:, 15:] / xx[:, :-15] - 1.0), axis=0))
            except LD.NotBuilt:
                out_.append(np.full(M, np.nan))
        ys.append(np.concatenate(out_))
    pr = np.concatenate([y[M - 15:2 * M - 15] for y in ys]); no = np.concatenate([y[M:] for y in ys])
    for nm, y in (('b15_prior15', pr), ('b15_chg_15m', no - pr)):
        f = np.isfinite(y) & np.isfinite(V[nm]); d_ = np.abs(y[f] - V[nm][f])
        check([nm], "from the coins' own 15 minute mid moves", int(f.sum()), int((d_ >= 0.01).sum()), 'max gap %.5f' % (d_.max() if f.any() else 0), 'under 0.01 pct')

    # 4. the outside record: Binance's own dollar open interest (label T - 300), same coins, every hour
    import pyarrow.parquet as pq
    cache = {}

    def binance(sym, d, label):
        p = os.path.join(a.metrics_root, 'day=%d' % d, sym + '.parquet')
        if p not in cache:
            cache[p] = None
            if os.path.isfile(p):
                t = pq.read_table(p, columns=['create_time_us', 'sum_open_interest_value']).to_pydict()
                cache[p] = {int(x): y for x, y in zip(t['create_time_us'], t['sum_open_interest_value'])}
        return None if cache[p] is None else cache[p].get(label * 1000000)
    n_mom = bad = 0; worst = 0.0; shares = []
    for d in days:
        pt = lab.part_of('E2.S02', str(d)); coins = [c for c in lab.index(str(d), pt)['coins'] if c != 'MARKET']
        oi = lab.read('E2.S02', 'v', [d], coins)[0]; px = lab.read('C13.S01', 'v', [d], coins)[0]
        for h in range(1, 24):
            k = h * 60; t = t0s[d] + k * 60; mine = ref = 0.0
            for i, c in enumerate(coins):
                y = None
                for sym in (c + 'USDT', '1000' + c + 'USDT'):
                    y = binance(sym, d, t - 300)
                    if y is not None:
                        break
                if y is not None and np.isfinite(oi[i, k]) and np.isfinite(px[i, k]):
                    mine += oi[i, k] * px[i, k]; ref += float(y)
            if ref > 0:
                n_mom += 1; rel = abs(mine / ref - 1); worst = max(worst, rel); bad += int(rel > 0.005); shares.append(mine / V['mkt_oi_usd'][days.index(d) * M + k])
    check(['mkt_oi_usd', 'mkt_oi_usd_w0', 'n_coins_oi', 'oi_age_s'], "against Binance's published dollar open interest", n_mom, bad, 'worst %.4f; notional covered from %.3f' % (worst, min(shares) if shares else 0), 'within 0.5 pct, same coins, every hour')

    # 5. known event, the crash day against the other days given
    oth = [d for d in days if d != crash]
    if not oth:                                                            # one day asked (the day check): no other day to rank it against
        return finish(rows, a, days, REG, os)
    def top(x, fn=np.nanmax):
        return fn(V[x][day_of == crash]), max((fn(V[x][day_of == d]) for d in oth)) if fn is np.nanmax else min((fn(V[x][day_of == d]) for d in oth))
    for x in ('liqL_oi_bp_5m', 'liqL_5m', 'liqL_usdt_5m', 'spread_ratio_24h', 'spread_5m'):
        c_, o_ = top(x); check([x], 'the crash day holds the largest value', 1, int(not c_ > o_), 'crash %.4f others %.4f' % (c_, o_), 'crash above the others')
    c_, o_ = top('depth_ratio_24h', np.nanmin); check(['depth_ratio_24h'], 'the crash day holds the thinnest book', 1, int(not c_ < o_), 'crash %.4f others %.4f' % (c_, o_), 'crash below the others')
    for nm, side in (('med_6h', -1), ('below0_6h', 1), ('down_share_6h', 1)):
        if side < 0:
            c_, o_ = top(nm, np.nanmin); ok = c_ < o_
        else:
            c_, o_ = top(nm); ok = c_ >= o_
        check([nm], 'the crash day holds the extreme', 1, int(not ok), 'crash %.4f others %.4f' % (c_, o_), 'crash beyond the others')

    return finish(rows, a, days, REG, os)


def finish(rows, a, days, REG, os):
    with open(os.path.join(a.out, 'MEANING.tsv'), 'x') as f:
        f.write('names\tcheck\trule\tcompared\tfailing\tverdict\tdetail\n')
        for r in rows:
            f.write('\t'.join(map(str, r)) + '\n')
    by = {}
    for r in rows:
        for x in r[0].split(','):
            by.setdefault(x, []).append(r)
    with open(os.path.join(a.out, 'BY_NAME.tsv'), 'x') as f:
        f.write('code\tlabel\tchecks\tpass\tfail\tnot_proven\thas_a_route_outside_itself\n')
        for n in REG.NAMES:
            rs = by.get(n['label'], [])
            f.write('%s\t%s\t%d\t%d\t%d\t%d\t%s\n' % (n['code'], n['label'], len(rs), sum(r[5] == 'PASS' for r in rs), sum(r[5] == 'FAIL' for r in rs), sum(r[5] == 'NOT_PROVEN' for r in rs),
                                                      'yes' if any(not (r[1].startswith(('range', 'value has', 'at most', 'equals', 'one value', 'at or below', 'count at'))) for r in rs) else 'no'))
    fails = [r for r in rows if r[5] == 'FAIL']
    st_ = {'reader': 'ctxp_meaning_v1', 'days': days, 'checks': len(rows), 'pass': sum(r[5] == 'PASS' for r in rows), 'fail': len(fails), 'not_proven': sum(r[5] == 'NOT_PROVEN' for r in rows), 'failing': [r[:2] + r[6:] for r in fails][:40],
           'names_with_no_outside_route': [n['label'] for n in REG.NAMES if not any(not r[1].startswith(('range', 'value has', 'at most', 'equals', 'one value', 'at or below', 'count at')) for r in by.get(n['label'], []))]}
    with open(os.path.join(a.out, 'STATUS.json'), 'x') as f:
        json.dump(st_, f, indent=1)
    print(json.dumps(st_)[:3500])
    return 3 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
