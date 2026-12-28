#!/usr/bin/env python3
"""levels_liq_v8.py (the JUDGE, 4 Oct 2026). PAPER F258. EDITION 8 = edition 7 + --check-against compares only the settings the proven file measured (60 s sums of both contracts); edition 7 also compared the USDC-only settings with the both-contract numbers (1,229 false differences). EDITION 7 = edition 6 (levels_liq_v6.py) + the levels follow the definition: a coin counts only at a minute or fire where it is visible (file present, a trade in the 60 s before, rule C off, no bad row of the side in the window), so a coin's levels are over its visible minutes, the market is the sum of the visible coins and a minute with no coin visible is empty, not 0 (edition 6 summed every roster coin, as the proven LEVELS_liq_minute_V4 did; the two differ on 28 Jul only). The raw sums are still compared with LEVELS_liq_minute_V4 by --check-against. EDITION 6 = edition 5 (levels_liq_v5.py) + the max of the step function rounded to the cent: edition 5 added and took away each row's dollars in binary, so a window left empty could hold a residue above 0 (ADA read a top 12% cut of 0 dollars on 17 Sep for S07, from minutes of 1e-12 dollars counted as not zero). EDITION 5: STEP 1, SUB-STEP 1f (the levels) FOR ANY PRODUCER OF THE LIQUIDATION STREAM, driven
by its settings file (SETTINGS_<P>_V<n>.tsv: setting, side, window_s, scope, window_ends_at, aggregate, contracts). Reads only through the
stream's reader (prod_reader_liquidations_v6.py, its packs). For every setting and every coin of the week's roster it computes the value at
every minute end m of the 3 standard days (the 1,440 minute ends 00:00 to 23:59; a row counts when stamped in (m - W, m] and received by m),
and for a setting read at the fire second also at every fire of the record; then the levels: per coin (rows, empty minutes by reason, zero,
the middle and the top 12% cut of its non-zero minutes, the largest, minutes over each floor, its day dollars), per setting (coins reaching
each floor, coins with too few non-zero minutes, the largest, middle and smallest coin by their own dollars), for a market setting the
roster's sum (minutes at 0, quarters of the non-zero minutes, minutes over each floor, the BTC and ETH share, late dollars), and at the fires.
The aggregate 'max of the 30 s sum over the last 600 s' is exact: the 30 s sum as known at each moment e (rows stamped in (e - 30 s, e],
received by e) is a step function; its maximum over (m - 600 s, m] is taken over every step.
An empty minute's reason, the first that holds: NO_FILE (the USDT liquidation file of a day the window touches is missing), TRADES_HOLE (no
trade of the coin stamped in [m - 60 s, m] and received by m), THIN_FEED (rule C on at the last full minute), BAD_INPUT (a bad row of the side
in the window). Writes registers/LEVELS_<P>_V<n>.tsv (day, scope, side = the setting, measure, value) and .md; never over a file.
--check-against LEVELS_liq_minute_V4.tsv: the 60 s settings must give that file's numbers (market long and short; per coin long and short).
  python3 levels_liq_v5.py --settings ../registers/SETTINGS_<P>_V1.tsv --out-tag <P> [--check-against ../registers/LEVELS_liq_minute_V4.tsv]"""
import argparse, csv, hashlib, os, sys, time
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import source_liq_minute_expect_v2 as X
import prod_reader_liquidations_v6 as RD
REG = os.path.join(PT.VA, 'registers'); US = 1_000_000; MIN = 60 * US
FLOORS = (50000, 100000, 250000); MINN = 10


def tsv(p):
    return list(csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t'))


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def stepmax(st_, en_, vv, his, span):
    """for each hi in his: the max over e in (hi - span, hi] of the sum of vv over the intervals [st_, en_) holding e (exact, every step)"""
    if len(st_) == 0:
        return np.zeros(len(his))
    pts = np.concatenate([st_, en_]); dv = np.concatenate([vv, -vv]); o = np.lexsort((dv, pts)); pts, dv = pts[o], dv[o]; run = np.cumsum(dv)
    out = np.zeros(len(his))
    for j, hi in enumerate(his):
        a = np.searchsorted(pts, hi - span, 'right'); b = np.searchsorted(pts, hi, 'right')
        best = run[a - 1] if a > 0 else 0.0
        if b > a:
            best = max(best, run[a:b].max())
        out[j] = max(best, 0.0)
    return np.round(out, 2)                                                       # v6: a residue of the binary sums is 0


def w_coin(job):
    coin, sym, D, S = job; d0 = X.d0_us(D); Dp = X.shift(D, -1)
    rd = RD.LiqReader(coin, symbol=sym)
    pk = [rd.liquidations(dd) for dd in (Dp, D)]
    cat = lambda f: np.concatenate([p[f] for p in pk])
    t, arr, side, usd, bad, q = cat('t'), cat('arr'), cat('side'), cat('usd'), cat('bad'), cat('q')
    m = d0 + np.arange(1440, dtype=np.int64) * MIN
    file_ok = np.full(1440, bool(pk[1]['has_usdt'])); file_ok[0] = bool(pk[1]['has_usdt']) and bool(pk[0]['has_usdt'])
    s_, e_ = rd._spans(int(m[0]), int(m[-1])); i = np.searchsorted(s_, m, 'right') - 1
    alive = (i >= 0) & (e_[np.maximum(i, 0)] >= m) if len(s_) else np.zeros(1440, bool)
    st, _, _ = rd.thin(D); thin_prev = np.zeros(1440, bool)
    if st is not None:
        thin_prev[1:] = st[:-1]; prev = rd.thin(Dp, 0)[0]; thin_prev[0] = bool(prev[1439]) if prev is not None else False
    k = -((d0 - t) // MIN); inday = (k >= 0) & (k <= 1439); kk = np.clip(k, 0, 1439)
    fires = sorted(f for c, f in X.fires(D) if c == coin)
    out, ff = {}, {}
    for s in S:
        sg = 1 if s['side'] == 'long' else -1; W = int(s['window_s']) * US
        cm = (q == 1) if s['contracts'] == 'USDC only' else np.ones(len(q), bool)
        ok = (side == sg) & cm; good = ok & ~bad
        inwin = inday & (t > d0 + kk * MIN - W); got = inwin & (arr <= d0 + kk * MIN)
        if s['aggregate'].startswith('max'):
            st_ = np.maximum(t[good], arr[good]); en_ = t[good] + W; vv = usd[good]
            v = stepmax(st_, en_, vv, m, 600 * US); allv = v
        else:
            v = np.bincount(k[got & good], usd[got & good], 1440); allv = np.bincount(k[inwin & good], usd[inwin & good], 1440)
        badk = np.zeros(1440, bool); badk[np.unique(k[got & ok & bad])] = True
        reason = np.where(~file_ok, 'NO_FILE', np.where(~alive, 'TRADES_HOLE', np.where(thin_prev, 'THIN_FEED', np.where(badk, 'BAD_INPUT', ''))))
        out[s['setting']] = (v, allv, reason)
        if s['window_ends_at'] == 'fire second' and fires:
            fa = np.array(fires, dtype=np.int64)
            if s['aggregate'].startswith('max'):
                fv = stepmax(st_, en_, vv, fa, 600 * US)
            else:
                fv = np.array([float(usd[good & (t > f - W) & (t <= f) & (arr <= f)].sum()) for f in fires])
            mi = np.clip((fa - d0) // MIN, 0, 1439)                                                        # the minute holding the fire
            badf = np.array([bool((ok & bad & (t > f - W) & (t <= f) & (arr <= f)).any()) for f in fires])
            visf = np.array([bool(file_ok[k]) and rd.alive(int(f)) for k, f in zip(mi, fa)]) & ~thin_prev[mi] & ~badf          # thin: the last full minute before the fire
            ff[s['setting']] = (fv, visf)
    return coin, D, out, ff



def q(a, p):
    return round(float(np.percentile(a, p)), 2) if len(a) else 0.0


def coin_rows(D, c, sid, v, re_, F0, w60):
    val = re_ == ''; vv = v[val]; ac = vv[vv > 0]
    R = [(D, c, sid, 'rows', 1440), (D, c, sid, 'valued_minutes', int(val.sum())), (D, c, sid, 'nonzero_minutes', int(len(ac))),
         (D, c, sid, 'nonzero_middle', round(float(np.median(ac)), 2) if len(ac) else 0.0), (D, c, sid, 'nonzero_top12_cut', q(ac, 88)),
         (D, c, sid, 'max', round(float(vv.max()), 2) if len(vv) else 0.0), (D, c, sid, 'minutes_ge_%d' % F0, int((vv >= F0).sum()))]
    R += [(D, c, sid, 'empty_' + r.lower(), int((re_ == r).sum())) for r in ('NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT')]
    if w60:
        R.append((D, c, sid, 'day_usd', round(float(vv.sum()))))
    return R


def raw_market(mk, allk, V, FLOORS):
    act = mk[mk > 0]; day = float(mk.sum()); out = {'day_usd_all': round(float(allk.sum())), 'day_usd_counted': round(day), 'minutes_at_0': int((mk == 0).sum())}
    out.update({'nonzero_q%d' % p: q(act, p) for p in (25, 50, 75)}); out.update({'minutes_ge_%d' % f: int((mk >= f).sum()) for f in FLOORS})
    be = sum(float(V[c].sum()) for c in V if c in ('BTC', 'ETH')); out['btc_eth_share_pct'] = round(100 * be / day, 1) if day else None
    late = float(allk.sum() - mk.sum()); out['late_usd'] = round(late); out['late_share_pct'] = round(100 * late / float(allk.sum()), 2) if allk.sum() else None
    out.update({'late_cross_%d' % f: int(((allk >= f) & (mk < f)).sum()) for f in FLOORS})
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--settings', required=True); ap.add_argument('--out-tag', required=True)
    ap.add_argument('--days', default='20260917,20260728,20260819'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--check-against', default='')
    a = ap.parse_args(); t0 = time.time(); days = a.days.split(','); S = tsv(a.settings); F0 = FLOORS[0]
    vs = sorted(int(x.split('_V')[-1][:-4]) for x in os.listdir(REG) if x.startswith('LEVELS_%s_V' % a.out_tag) and x.endswith('.tsv'))
    out_t = os.path.join(REG, 'LEVELS_%s_V%d.tsv' % (a.out_tag, (vs[-1] + 1) if vs else 1)); out_m = out_t[:-4] + '.md'
    for p in (out_t, out_m):
        if os.path.exists(p):
            raise SystemExit('EXISTS, never written over: %s' % p)
    with Pool(a.workers) as pool:
        res = pool.map(w_coin, [(c, s, D, S) for D in days for c, s in X.roster(D)], chunksize=2)
    R = []; RAW = {}
    for D in days:
        rs = [(c, o, ff) for c, d, o, ff in res if d == D]
        for s in S:
            sid = s['setting']; V = {c: o[sid][0] for c, o, ff in rs}; A = {c: o[sid][1] for c, o, ff in rs}; RE = {c: o[sid][2] for c, o, ff in rs}
            w60 = int(s['window_s']) == 60 and s['aggregate'] == 'sum'
            cmp_ = w60 and s['contracts'] == 'USDT+USDC'
            if s['scope'] == 'coin':
                Vv = {c: V[c][RE[c] == ''] for c in V}
                for c in V:
                    R += coin_rows(D, c, sid, V[c], RE[c], F0, w60)
                    if cmp_:
                        v = V[c]; ac = v[v > 0]
                        RAW.update({(D, c, sid, 'nonzero_minutes'): int(len(ac)), (D, c, sid, 'nonzero_middle'): round(float(np.median(ac)), 2) if len(ac) else 0.0,
                                    (D, c, sid, 'nonzero_top12_cut'): q(ac, 88), (D, c, sid, 'minutes_ge_%d' % F0): int((v >= F0).sum()), (D, c, sid, 'day_usd'): round(float(v.sum()))})
                okc = sorted(((float(Vv[c].sum()), c) for c in Vv if int((Vv[c] > 0).sum()) >= MINN), reverse=True)
                R.append((D, 'SIZE', sid, 'coins_with_too_few_minutes', sum(1 for c in Vv if int((Vv[c] > 0).sum()) < MINN)))
                for tag, (dol, c) in ((('large', okc[0]), ('mid', okc[len(okc) // 2]), ('small', okc[-1])) if okc else ()):
                    v = Vv[c]; ac = v[v > 0]
                    R += [(D, 'SIZE', sid, tag + '_coin', c), (D, 'SIZE', sid, tag + '_nonzero_minutes', int(len(ac))), (D, 'SIZE', sid, tag + '_normal', round(float(np.median(ac)), 2)),
                          (D, 'SIZE', sid, tag + '_big', q(ac, 88))] + [(D, 'SIZE', sid, tag + '_minutes_ge_%d' % f, int((v >= f).sum())) for f in FLOORS]
                p88 = sorted((q(Vv[c][Vv[c] > 0], 88), c) for c in Vv if int((Vv[c] > 0).sum()) >= MINN)
                R += [(D, 'COINS', sid, 'top12_cut_lowest', '%s %s' % (p88[0][1], round(p88[0][0])) if p88 else None),
                      (D, 'COINS', sid, 'top12_cut_highest', '%s %s' % (p88[-1][1], round(p88[-1][0])) if p88 else None)]
                R += [(D, 'COINS', sid, 'coins_reaching_%d' % f, sum(1 for c in Vv if (Vv[c] >= f).any())) for f in FLOORS]
                fz = [ff[sid] for c, o, ff in rs if sid in ff]
                if fz:
                    fv = np.concatenate([x[0] for x in fz]); vf = np.concatenate([x[1] for x in fz]); val = fv[vf]; nz = val[val > 0]
                    R += [(D, 'FIRES', sid, 'fires', int(len(fv))), (D, 'FIRES', sid, 'empty', int((~vf).sum())), (D, 'FIRES', sid, 'zero', int((val == 0).sum())),
                          (D, 'FIRES', sid, 'nonzero_q50', q(nz, 50)), (D, 'FIRES', sid, 'nonzero_q90', q(nz, 90)), (D, 'FIRES', sid, 'max', round(float(val.max()), 2) if len(val) else 0.0)]
            else:
                vis = {c: RE[c] == '' for c in RE}; nvis = np.sum(list(vis.values()), 0); valued = nvis > 0
                mk = np.sum([np.where(vis[c], V[c], 0.0) for c in V], 0); allk = np.sum([np.where(vis[c], A[c], 0.0) for c in A], 0)
                m = mk[valued]; al = allk[valued]; act = m[m > 0]; day = float(m.sum())
                R += [(D, 'MARKET', sid, 'minutes_valued', int(valued.sum())), (D, 'MARKET', sid, 'minutes_empty', int((~valued).sum())), (D, 'MARKET', sid, 'day_usd_counted', round(day)),
                      (D, 'MARKET', sid, 'minutes_at_0', int((m == 0).sum()))]
                R += [(D, 'MARKET', sid, 'nonzero_q%d' % p, q(act, p)) for p in (25, 50, 75, 90, 99)] + [(D, 'MARKET', sid, 'max', round(float(m.max()), 2) if len(m) else 0.0)]
                R += [(D, 'MARKET', sid, 'minutes_ge_%d' % f, int((m >= f).sum())) for f in FLOORS]
                be = sum(float(np.where(vis[c], V[c], 0.0).sum()) for c in V if c in ('BTC', 'ETH'))
                R.append((D, 'MARKET', sid, 'btc_eth_share_pct', round(100 * be / day, 1) if day else None))
                late = float(al.sum() - m.sum())
                R += [(D, 'MARKET', sid, 'late_usd', round(late)), (D, 'MARKET', sid, 'late_share_pct', round(100 * late / float(al.sum()), 2) if al.sum() else None)]
                R += [(D, 'MARKET', sid, 'late_cross_%d' % f, int(((al >= f) & (m < f)).sum())) for f in FLOORS]
                R += [(D, 'MARKET', sid, 'minutes_no_coin_visible', int((~valued).sum())), (D, 'MARKET', sid, 'minutes_below_roster', int((nvis < len(RE)).sum()))]
                if cmp_:
                    RAW.update({(D, 'MARKET', sid, k): v for k, v in raw_market(np.sum(list(V.values()), 0), np.sum(list(A.values()), 0), V, FLOORS).items()})
    with open(out_t, 'x') as fh:
        fh.write('# %s (the JUDGE, %s) by levels_liq_v8.py@%s from %s@%s through prod_reader_liquidations_v6.py@%s: day, scope, side = setting, measure, value; over the visible coins and minutes\n' % (
            os.path.basename(out_t), time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), sha16(__file__), os.path.basename(a.settings), sha16(a.settings), sha16(RD.__file__)))
        w = csv.writer(fh, delimiter='\t', lineterminator='\n'); w.writerow(['day', 'scope', 'side', 'measure', 'value']); w.writerows(R)
    L = ['# %s' % os.path.basename(out_m), '', '%d rows, %d settings, %d days, %.1f s' % (len(R), len(S), len(days), time.time() - t0)]
    if a.check_against:
        old = {(r['day'], r['scope'], r['side'], r['measure']): r['value'] for r in tsv(a.check_against)}
        side_of = {s['setting']: s['side'] for s in S}; eq = ne = 0; diffs = []
        for (d, sc, sid, me), nv in RAW.items():
            ov = old.get((d, sc, side_of[sid], me))
            if ov is None:
                continue
            same = str(nv) == ov or (ov not in ('', 'None') and nv is not None and abs(float(ov) - float(nv)) < 1e-6)
            eq += same; ne += not same
            if not same:
                diffs.append('%s %s %s %s: old %s new %s' % (d, sc, sid, me, ov, nv))
        L.append('CHECK the raw sums (every roster coin, every minute) against %s@%s: %d equal, %d differ' % (os.path.basename(a.check_against), sha16(a.check_against), eq, ne)); L += diffs[:40]
    open(out_m, 'x').write('\n'.join(L) + '\n'); print('\n'.join(L[:46])); print('WROTE', out_t, sha16(out_t))


if __name__ == '__main__':
    main()
