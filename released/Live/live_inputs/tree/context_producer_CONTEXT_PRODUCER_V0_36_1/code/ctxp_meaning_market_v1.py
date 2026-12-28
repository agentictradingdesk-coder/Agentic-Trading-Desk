#!/usr/bin/env python3
# why: team/RESEARCH/plans/PROTOCOL_MARKET_READING_V1.md step 5
"""ctxp_meaning_market_v1.py (CTXPROD, 1 Nov 2026): does each V1 market reading mean what its card says? Pass lines fixed here before this tool's first run. Imports no producer arithmetic: the registry gives only codes; every number is recounted here coin by coin from the lab cells, at the moments of the grid every 6 hours and the moments the V1 result page names.
Three kinds of check, per name: RELATIONS on every minute (counts add up, order holds); RECOUNT at the moments; RECORD against another route where one exists (trend names of this store, the lab's C1.S14, C2.S03). Moments named on the V1 result page are read literally. Refuses a day from 1 Jan 2026 unless --counts-only: V1 values are open on Sep-Dec 2025 only.
  ctxp_meaning_market_v1.py --store ROOT --old-store ROOT --lab-days ROOT --lab3-code DIR --days D,D,.. --out DIR [--ref-first SECOND] [--counts-only]
Writes MEANING.tsv, BY_NAME.tsv, STATUS.json last. Exit 3 on any FAIL."""
import argparse, calendar, json, math, os, sys, time
import numpy as np

M = 1440
PREF = ('move', 'hour', 'range', 'depth', 'oi', 'fund')
A1 = ('A1.S08', 'A1.S09', 'A1.S10', 'A1.S11')


def stamp(s):
    return calendar.timegm(time.strptime(s, '%Y-%m-%d %H:%M'))


NAMED = {'crash': stamp('2025-10-10 21:00'), 'fil': stamp('2025-11-07 18:15'), 'aster': stamp('2025-09-20 12:15'), 'dec30': stamp('2025-12-30 02:15')}


def close(a, b, tol=1e-9):
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    if a != a or b != b:
        return a != a and b != b
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def stats(pairs, n_all):
    """pairs: (value at its printed decimals, coin): what the card promises, recounted"""
    pairs = sorted(pairs); v = [p[0] for p in pairs]; n = len(v)
    r = {'n': n, 'n_missing': n_all - n, 'n_up': sum(x > 0 for x in v), 'n_down': sum(x < 0 for x in v), 'n_zero': sum(x == 0 for x in v)}
    if n < 20:
        return dict(r, median=math.nan, mean=math.nan, trim3_mean=math.nan, trim_gap=math.nan, top5_mean=math.nan, bot5_mean=math.nan, max_value=math.nan, min_value=math.nan, max_coin='', min_coin='')
    med = (v[n // 2] + v[(n - 1) // 2]) / 2.0; mean = sum(v) / n; tr = sum(v[3:-3]) / (n - 6)
    return dict(r, median=med, mean=mean, trim3_mean=tr, trim_gap=mean - tr, top5_mean=sum(v[-5:]) / 5, bot5_mean=sum(v[:5]) / 5, max_value=v[-1], min_value=v[0], max_coin=pairs[-1][1], min_coin=pairs[0][1])


class Lab:
    def __init__(self, rd, NotBuilt):
        self.rd, self.nb, self.c = rd, NotBuilt, {}

    def coins(self, d):
        return [c for c in self.rd.index(str(d), self.rd.part_of('C13.S05', str(d)))['coins'] if c != 'MARKET']

    def cell(self, code, d):
        k = (code, d)
        if k not in self.c:
            if len(self.c) > 800:
                self.c.clear()
            try:
                cs = self.coins(d); v = self.rd.read(code, 'v', [d], cs)[0]; e = self.rd.read(code, 'e', [d], cs)[0]
            except self.nb:                                 # a day not built: every cell empty
                self.c[k] = ({}, None, None, None, None); return self.c[k]
            st = v.shape[1] // M                                # a finer row: its cell at each minute end
            self.c[k] = ({c: i for i, c in enumerate(cs)}, np.where(np.isfinite(v) & (e == 0), v, np.nan)[:, ::st], self.rd.read(code, 'a', [d], cs)[0][:, ::st] if code == 'E2.S02' else None, e[:, ::st], self.rd.reasons(code, d))
        return self.c[k]

    def line(self, code, coin, days):
        out = []
        for d in days:
            pos, x = self.cell(code, d)[:2]
            out.append(x[pos[coin]] if coin in pos else np.full(M, np.nan))
        return np.concatenate(out)


def earlier(d, n):
    t = calendar.timegm(time.strptime(str(d), '%Y%m%d')) - 86400 * n
    return int(time.strftime('%Y%m%d', time.gmtime(t)))


def rank_read(x, p):
    """inverted CDF, by hand"""
    return x[max(math.ceil(p * len(x) / 100.0), 1) - 1]


def recount(lab, d, k):
    """every coin reading of one moment, from the lab cells"""
    coins = sorted(lab.coins(d)); days = [earlier(d, 2), earlier(d, 1), d]; j = 2 * M + k; out = {}
    P = {p: [] for p in PREF}; un = el = th = thel = 0; sp = []; L = {}; S = {}
    for c in coins:
        mid = lab.line('C13.S05', c, days); mid = np.where(mid > 0, mid, np.nan)
        if mid[j] == mid[j] and mid[j - M] == mid[j - M]:
            P['move'].append((float('%.6f' % (100 * (mid[j] / mid[j - M] - 1))), c))
        h = lab.line('C1.S13', c, days)[j]
        if h == h:
            P['hour'].append((float('%.6f' % h), c))
        f = lab.line('E1.S01', c, [d])[k]
        if f == f:
            P['fund'].append((float('%.10f' % f), c))
        w = mid[j - 15:j + 1]
        if np.isfinite(w).all():
            P['range'].append((float('%.6f' % ((w.max() / w.min() - 1) * 100)), c))
        # own usual of the range: the same number at j - 1440 .. j - 16
        hist = []
        for i in range(j - M, j - 15):
            g = mid[i - 15:i + 1]
            if np.isfinite(g).all():
                hist.append(float('%.6f' % ((g.max() / g.min() - 1) * 100)))
        if len(hist) >= 720 and np.isfinite(w).all():
            el += 1; un += float('%.6f' % ((w.max() / w.min() - 1) * 100)) > rank_read(sorted(hist), 90)
        top = lab.line('D3.S01', c, days); now = top[j - 4:j + 1]; base = top[j - 1439:j]; base = base[np.isfinite(base)]
        if np.isfinite(now).any() and len(base) >= 720 and np.median(base) > 0:
            P['depth'].append((float('%.6f' % round(float(np.nanmedian(now) / np.median(base)), 9)), c))
        if np.isfinite(now).any():
            hist = []
            for i in range(j - M, j - 4):
                g = top[i - 4:i + 1]
                if np.isfinite(g).any():
                    hist.append(float('%.6f' % np.nanmedian(g)))
            if len(hist) >= 720:
                thel += 1; th += float('%.6f' % np.nanmedian(now)) < rank_read(sorted(hist), 10)
        cost = 2 * lab.line('X1.COST.S01', c, days) * mid / 1e4; now = cost[j - 4:j + 1]; base = cost[j - 1439:j]; base = base[np.isfinite(base)]
        if np.isfinite(now).any() and len(base) >= 720 and np.median(base) > 0:
            sp.append(round(float(np.nanmedian(now) / np.median(base)), 9))
    for p in PREF:
        if p != 'oi':
            out[p] = stats(P[p], len(coins))
    out['range'].update(n_unusual=un, n_unusual_elig=el); out['depth'].update(n_thin=th, n_thin_elig=thel)
    wid = [x for x in sp if x > 1.005]
    out['spread'] = {'n': len(sp), 'n_wider': len(wid), 'n_narrower': sum(x < 0.995 for x in sp), 'wider_median': float(np.median(wid)) if wid else math.nan, 'median': float(np.median(sp)) if len(sp) >= 20 else math.nan}
    # open interest: carry up to 900 s counting the row age, close up to 900 s, by walking back
    def oi_at(j_, c):
        q = lab.line('E2.S02', c, days); px = lab.line('C13.S01', c, days); a = []
        for dd in days:
            pos, _, ag, _, _ = lab.cell('E2.S02', dd); a.append(ag[pos[c]] if c in pos else np.full(M, np.nan))
        a = np.concatenate(a); Q = P_ = None
        for b in range(16):
            if q[j_ - b] == q[j_ - b]:
                age = (a[j_ - b] if a[j_ - b] >= 0 else 0.0) + 60 * b
                if q[j_ - b] >= 0 and age <= 900:
                    Q = q[j_ - b]
                break
        for b in range(16):
            if px[j_ - b] == px[j_ - b]:
                if px[j_ - b] > 0:
                    P_ = px[j_ - b]
                break
        return (None, None) if Q is None or P_ is None else (Q, P_)
    pairs = []; mo = 0.0; nc = 0
    for c in coins:
        a, _ = oi_at(j, c); b, bp_ = oi_at(j - M, c); x, y = oi_at(j - 5, c)
        if a is not None and b is not None and b * bp_ > 0:
            pairs.append((float('%.6f' % (100 * (a / b - 1))), c))
        if x is not None:
            mo += x * y; nc += 1
    out['oi'] = stats(pairs, len(coins))
    # recorded liquidations, USDT part: past-only USDC rule
    for side, al, us, key in (('l', 'A1.S08', 'A1.S10', 'forced_l'), ('s', 'A1.S09', 'A1.S11', 'forced_s')):
        tot = 0.0; any_cell = False; ne = nh = 0; ok_side = True
        for c in coins:
            cov = False; usd = 0.0
            for m_ in range(j - 4, j + 1):
                i = m_ // M; dd = days[i]; kk = m_ % M
                A = lab.line(al, c, [dd])[kk]
                if A != A:
                    continue
                # a USDC contract exists once a USDC value appeared earlier that UTC day, either side
                U = lab.line(us, c, [dd])[kk]; ever = np.isfinite(lab.line('A1.S10', c, [dd])[:kk + 1]).any() or np.isfinite(lab.line('A1.S11', c, [dd])[:kk + 1]).any()
                if U != U and ever:
                    continue
                cov = True; usd += A - (U if U == U else 0.0)
            if cov:
                ne += 1; nh += usd > 0; tot += usd; any_cell = True
        out[key] = {'n_eligible': ne, 'n_hit': nh, 'hit': nh / ne if ne >= 20 else math.nan, 'bp': float('%.6f' % (tot / mo * 1e4)) if any_cell and ne >= 20 and nc >= 20 and mo > 0 else math.nan}
    p1 = lab.line('C13.S05', 'BTC', days)
    out['btc'] = 100 * (p1[j] / p1[j - M] - 1) if 'BTC' in coins and p1[j] > 0 and p1[j - M] > 0 else math.nan
    return out


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'old-store', 'lab-days', 'lab3-code', 'days', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--ref-first', type=int, default=None); p.add_argument('--every-hours', type=int, default=6); p.add_argument('--counts-only', action='store_true')
    a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(','))
    if days[-1] >= 20260101 and not a.counts_only:
        print('REFUSED: V1 values are open on Sep-Dec 2025 only; later months: --counts-only'); return 2
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG
    st = LD.Days(a.store, 'build'); lab = Lab(LD.Days(a.lab_days, 'build'), LD.NotBuilt); old = LD.Days(a.old_store, 'build') if not a.counts_only or a.old_store else None
    N = [n for n in REG.NAMES if n['family'] == 'market']; NUM = [n for n in N if n['kind'] != 'word']
    V = {n['label']: np.concatenate([st.read(n['code'], 'v', [d], ['MARKET'])[0, 0] for d in days]) for n in NUM}
    W = {}
    for n in N:
        if n['kind'] == 'word':
            W[n['label']] = sum(([st.words(n['code'], d)[i] if i >= 0 else '' for i in st.read(n['code'], 'w', [d], ['MARKET'])[0, 0]] for d in days), [])
    t0 = np.repeat([calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days], M) + 60 * np.tile(np.arange(M), len(days))
    rows = []

    def check(names, what, n, bad, detail=''):
        rows.append((','.join(names), what, n, bad, 'NOT_PROVEN' if n == 0 else 'FAIL' if bad else 'PASS', '' if a.counts_only else detail))

    def lab_(x, s=''):
        return 'mr_%s_%s' % (x, s) if s else x
    # 1. relations, every minute
    for pf in PREF:
        v = lambda c: V[lab_(pf, c)]
        fin = np.isfinite(v('n')); check([lab_(pf, c) for c in ('n_up', 'n_down', 'n_zero', 'n')], 'up + down + zero = n, every minute', int(fin.sum()), int((v('n_up') + v('n_down') + v('n_zero') != v('n'))[fin].sum()))
        roster = v('n') + v('n_missing'); check([lab_(pf, 'n_missing')], 'n + missing is one whole roster inside a day', int(fin.sum()), int(sum(len(set(roster[i:i + M])) > 1 for i in range(0, len(roster), M))))
        f2 = np.isfinite(v('median')); o = [('min_value', 'bot5_mean'), ('bot5_mean', 'trim3_mean'), ('trim3_mean', 'top5_mean'), ('top5_mean', 'max_value'), ('min_value', 'median'), ('median', 'max_value')]
        for x, y in o:
            check([lab_(pf, x), lab_(pf, y)], '%s <= %s' % (x, y), int(f2.sum()), int((v(x) > v(y) + 1e-9)[f2].sum()))
        check([lab_(pf, 'mean'), lab_(pf, 'trim_gap')], 'gap = mean - trimmed', int(f2.sum()), int((np.abs(v('mean') - v('trim3_mean') - v('trim_gap')) > 1e-9)[f2].sum()))
        check([lab_(pf, 'median')], 'sizes empty exactly under 20 coins', int(fin.sum()), int(((v('n') >= 20) != f2)[fin].sum()))
    for x, e in (('range_n_unusual', 'range_n_unusual_elig'), ('depth_n_thin', 'depth_n_thin_elig'), ('spread_n_wider', 'spread_n'), ('spread_n_narrower', 'spread_n'), ('forced_l_n_hit', 'forced_l_n_eligible'), ('forced_s_n_hit', 'forced_s_n_eligible')):
        x, e = 'mr_' + x, 'mr_' + e; check([x, e], 'count <= its eligible', len(V[x]), int((V[x] > V[e]).sum()))
    for s in ('forced_l', 'forced_s'):
        v = lambda c: V[lab_(s, c)]; f = np.isfinite(v('below'))
        check([lab_(s, 'below'), lab_(s, 'equal'), lab_(s, 'above'), lab_(s, 'n_pos')], 'below + equal + above = positive windows', int(f.sum()), int((v('below') + v('equal') + v('above') != v('n_pos'))[f].sum()))
        check([lab_(s, 'n_pos'), lab_(s, 'n_ref')], 'positive windows <= windows', len(t0), int((v('n_pos') > v('n_ref')).sum()))
        z = v('zero_share'); fz = np.isfinite(z); check([lab_(s, 'zero_share')], 'zero share 0 to 1', int(fz.sum()), int(((z < 0) | (z > 1))[fz].sum()))
        h = v('hit'); fh = np.isfinite(h); check([lab_(s, 'hit')], 'hit = n_hit / n_eligible', int(fh.sum()), int((np.abs(h - v('n_hit') / np.where(v('n_eligible') > 0, v('n_eligible'), 1)) > 1e-12)[fh].sum()))
        b = v('bp'); fb = np.isfinite(b); check([lab_(s, 'bp')], '0 or above', int(fb.sum()), int((b < 0)[fb].sum()))
        mg = v('magnitude'); fm = np.isfinite(mg); check([lab_(s, 'magnitude'), lab_(s, 'ref_median')], 'magnitude = bp / ref_median, positive', int(fm.sum()), int(((mg <= 0) | (np.abs(mg - b / v('ref_median')) > 1e-5 * np.maximum(1, mg)))[fm].sum()))
        e_ = v('earliest'); l_ = v('latest'); fe = np.isfinite(e_); check([lab_(s, 'earliest'), lab_(s, 'latest')], 'reference inside the 30 days before the minute', int(fe.sum()), int(((e_ < t0 - 30 * 86400) | (l_ >= t0) | (e_ > l_))[fe].sum()))
    # 2. references, recounted from the store's own 15 minute marks
    marks = np.flatnonzero(t0 % 900 == 0)
    if a.ref_first:
        marks = marks[t0[marks] >= a.ref_first]
    tm = t0[marks]; idx = list(range(0, len(t0), 60 * a.every_hours)) + [int(np.searchsorted(t0, x)) for x in NAMED.values() if t0[0] <= x <= t0[-1]]
    for pfx, col, lb in [(q, 'mr_%s_trim3_mean' % q, 'mr_prior_%s_' % q) for q in PREF] + [('bt1', 'mr_btc_24h', 'mr_prior_bt1_')]:
        places = 10 if pfx == 'fund' else 6; ref = np.array([float('%.*f' % (places, x)) if x == x else np.nan for x in V[col][marks]]); bad = 0; nn = 0
        for i in idx:
            g = (tm >= t0[i] - 30 * 86400) & (tm < t0[i]); r = ref[g]; r = r[np.isfinite(r)]; x = V[col][i]; nn += 1
            if r.size != V[lb + 'n'][i]:
                bad += 1; continue
            if x == x and r.size:
                x = float('%.*f' % (places, x)); bad += ((r < x).sum() != V[lb + 'below'][i]) + ((r == x).sum() != V[lb + 'equal'][i]) + ((r > x).sum() != V[lb + 'above'][i])
                first = tm[g][np.isfinite(ref[g])][0]; med = np.median(r) if t0[i] - first >= 14 * 86400 else np.nan; bad += not close(med, V[lb + 'median'][i])
        check([lb + c for c in ('n', 'median', 'below', 'equal', 'above')], 'recounted from the 15 minute marks of this store', nn, bad)
    for s in ('forced_l', 'forced_s'):
        ref = np.array([float('%.6f' % x) if x == x else np.nan for x in V[lab_(s, 'bp')][marks]]); bad = nn = 0
        for i in idx:
            g = (tm >= t0[i] - 30 * 86400) & (tm < t0[i]); r = ref[g]; tt = tm[g][np.isfinite(r)]; r = r[np.isfinite(r)]; pos = r[r > 0]; nn += 1
            adm = r.size > 0 and t0[i] - tt[0] >= 14 * 86400 and pos.size >= 50
            bad += (r.size != V[lab_(s, 'n_ref')][i]) + (pos.size != V[lab_(s, 'n_pos')][i]) + (not close(np.median(pos) if adm else np.nan, V[lab_(s, 'ref_median')][i]))
        check([lab_(s, c) for c in ('n_ref', 'n_pos', 'ref_median', 'bp')], 'reference recounted from the 15 minute marks of this store', nn, bad)
    # 3. the coin-by-coin recount at the moments
    bad = {}; n_m = {}; wit = {}
    for i in idx:
        t = int(t0[i]); d = int(time.strftime('%Y%m%d', time.gmtime(t))); k = (t % 86400) // 60; R = recount(lab, d, k)
        for fam, r in R.items():
            if fam == 'btc':
                l_ = 'mr_btc_24h'; n_m[l_] = n_m.get(l_, 0) + 1; ok = close(r, V[l_][i])
                if not ok:
                    bad[l_] = bad.get(l_, 0) + 1
                continue
            for c, x in r.items():
                l_ = lab_(fam, c); got = W[l_][i] if l_ in W else V[l_][i]; n_m[l_] = n_m.get(l_, 0) + 1
                if not close(x, got, 1e-6):
                    bad[l_] = bad.get(l_, 0) + 1; wit.setdefault(l_, '%d mine %s stored %s' % (t, x, got))
    for l_ in sorted(n_m):
        check([l_], 'coin-by-coin recount at %d moments, every 6 hours and the named ones' % len(idx), n_m[l_], bad.get(l_, 0), wit.get(l_, ''))
    # 4. another route
    if not a.counts_only:
        def old_(code, row='MARKET'):
            return np.concatenate([old.read(code, 'v', [d], [row])[0, 0] for d in days])
        BY = REG.BY_LABEL
        for mine, other, tol, what in (('mr_btc_24h', 'btc_24h', 1e-5, "against this store's trend btc_24h (6 decimals)"), ('mr_move_median', 'med_24h', 1e-5, "against this store's trend med_24h"), ('mr_forced_l_bp', 'liqL_oi_bp_5m', 1e-5, 'against liqL_oi_bp_5m: only a stale-marked cell or the 20 coin floor may differ'), ('mr_forced_s_bp', 'liqS_oi_bp_5m', 1e-5, 'against liqS_oi_bp_5m: as the long side')):
            x, y = V[mine], old_(BY[other]['code']); g = np.isfinite(x) & np.isfinite(y); e = np.abs(x - y)
            check([mine], what, int(g.sum()), int((e[g] > tol).sum()), 'largest %.6g' % (e[g].max() if g.any() else 0))
        y = old_(BY['n_coins_24h']['code']); g = np.isfinite(y); check(['mr_move_n'], "equals this store's n_coins_24h", int(g.sum()), int((V['mr_move_n'] != y)[g].sum()))
        y = np.concatenate([lab.rd.read('C2.S03', 'v', [d], ['MARKET'])[0, 0] for d in days]); g = np.isfinite(V['mr_hour_median']) & np.isfinite(y); e = np.abs(V['mr_hour_median'] - y)
        check(['mr_hour_median'], 'against the lab C2.S03 (the same cells through the market row, not a separate record)', int(g.sum()), int((e[g] > 0.1).sum()), 'median gap %.5f largest %.4f' % (np.median(e[g]) if g.any() else 0, e[g].max() if g.any() else 0))
        # 5. moments named on the result page, read literally
        def at(key):
            return int(np.searchsorted(t0, NAMED[key]))
        def lit(names, what, ok):
            check(names, what, 1, 0 if ok else 1)
        if t0[0] <= NAMED['fil'] <= t0[-1]:
            i = at('fil'); lit(['mr_move_max_coin', 'mr_move_max_value', 'mr_move_trim_gap'], '7 Nov 18:15: FIL the biggest mover, about +147; mean about 16.9, trimmed about 13.4, gap about 3.5', W['mr_move_max_coin'][i] == 'FIL' and abs(V['mr_move_max_value'][i] - 147) < 1 and abs(V['mr_move_mean'][i] - 16.9) < .1 and abs(V['mr_move_trim3_mean'][i] - 13.4) < .1)
        if t0[0] <= NAMED['aster'] <= t0[-1]:
            i = at('aster'); lit(['mr_oi_max_coin', 'mr_oi_mean', 'mr_oi_trim3_mean'], '20 Sep 12:15: ASTER open interest up about 1,438; mean about 27.5; trimmed about -0.5', W['mr_oi_max_coin'][i] == 'ASTER' and abs(V['mr_oi_max_value'][i] - 1438) < 5 and abs(V['mr_oi_mean'][i] - 27.5) < .1 and abs(V['mr_oi_trim3_mean'][i] + .5) < .1)
        if t0[0] <= NAMED['dec30'] <= t0[-1]:
            i = at('dec30'); lit(['mr_forced_l_n_hit', 'mr_forced_l_n_eligible', 'mr_forced_l_bp'], '30 Dec 02:15: 52 of 52 coins with long liquidations, size about 0.035 bp', V['mr_forced_l_n_hit'][i] == 52 and V['mr_forced_l_n_eligible'][i] == 52 and abs(V['mr_forced_l_bp'][i] - .035) < .001)
        if t0[0] <= NAMED['crash'] <= t0[-1]:
            i = at('crash'); o = (t0 >= stamp('2025-10-01 00:00')) & (t0 < stamp('2025-11-01 00:00')); cr = (t0 >= stamp('2025-10-10 20:00')) & (t0 < stamp('2025-10-11 02:00'))
            for l_, fn in (('mr_range_trim3_mean', np.nanmax), ('mr_range_n_unusual', np.nanmax), ('mr_forced_l_bp', np.nanmax), ('mr_spread_wider_median', np.nanmax), ('mr_depth_trim3_mean', np.nanmin), ('mr_depth_n_thin', np.nanmax)):
                lit([l_], "the crash of 10 Oct holds October's extreme", fn(V[l_][cr]) == fn(V[l_][o]))
            lit(['mr_move_trim3_mean', 'mr_hour_n_down'], '10 Oct 21:00: most coins down over the hour, the typical 24 h move below 0', V['mr_hour_n_down'][i] > .6 * V['mr_hour_n'][i] and V['mr_move_trim3_mean'][i] < 0)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, 'MEANING.tsv'), 'x') as f:
        f.write('names\tcheck\tcompared\tfailing\tverdict\tdetail\n')
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')
    by = {}
    for r in rows:
        for x in r[0].split(','):
            by.setdefault(x, []).append(r[4])
    with open(os.path.join(a.out, 'BY_NAME.tsv'), 'x') as f:
        f.write('name\tchecks\tpass\tfail\tnot_proven\tverdict\n')
        for n in N:
            v = by.get(n['label'], []); ver = 'NOT_PROVEN' if not v or 'NOT_PROVEN' in v and 'PASS' not in v else 'FAIL' if 'FAIL' in v else 'PASS'
            f.write('%s\t%d\t%d\t%d\t%d\t%s\n' % (n['label'], len(v), v.count('PASS'), v.count('FAIL'), v.count('NOT_PROVEN'), ver))
    fails = sum(r[4] == 'FAIL' for r in rows); uncovered = [n['label'] for n in N if n['label'] not in by]
    json.dump({'reader': 'ctxp_meaning_market_v1', 'checks': len(rows), 'fails': fails, 'names_with_no_check': uncovered, 'moments': len(idx)}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('MEANING checks %d fails %d names with no check %d moments %d' % (len(rows), fails, len(uncovered), len(idx)))
    return 3 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
