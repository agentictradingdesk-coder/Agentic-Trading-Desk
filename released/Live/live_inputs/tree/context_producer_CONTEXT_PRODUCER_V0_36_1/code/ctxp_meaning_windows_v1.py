#!/usr/bin/env python3
# why: team/RESEARCH/plans/PROTOCOL_MARKET_READING_V1.md step 5; every timeframe the same treatment
"""ctxp_meaning_windows_v1.py (CTXPROD, 1 Nov 2026): does each V1.1 reading mean what its card says? Pass lines fixed here before this tool's first run. Imports no producer arithmetic: every number recounted coin by coin from the lab cells, at moments every N hours and the moments the V1.1 result page names, or from this store's own earlier windows.
RELATIONS on every minute; RECOUNT at the moments; NAMED moments read literally. Refuses a day from 1 Jan 2026: values are open here on Sep-Dec 2025 only.
  ctxp_meaning_windows_v1.py --store ROOT --lab-days ROOT --lab3-code DIR --days D,D,.. --out DIR [--ref-first SECOND] [--every-hours 48]
Writes MEANING.tsv, BY_NAME.tsv, STATUS.json last. Exit 3 on any FAIL."""
import argparse, calendar, json, math, os, sys, time
import numpy as np
from ctxp_meaning_market_v1 import Lab, stats, close, stamp, earlier

M = 1440
SP = {60: 60 * np.arange(1, 168), 240: 240 * np.arange(1, 42), 1440: 1440 * np.arange(1, 30)}
NAMED = {'fast': stamp('2025-09-26 04:45'), 'slow_up': stamp('2025-10-03 00:00'), 'slow_down': stamp('2025-09-28 00:00')}


START = [0]


def first_built(lab):
    for x in sorted(lab.rd.days()):
        try:
            lab.coins(int(x)); return int(x)
        except lab.nb:
            pass


def mean90(x, j, w):
    v = x[max(j - w + 1, 0):j + 1]; f = np.isfinite(v)
    return float(v[f].mean()) if j - w + 1 >= START[0] and f.sum() >= 0.9 * w else math.nan


def sampled(x, j, n, step):
    if j - (n - 1) * step < START[0]:
        return math.nan
    v = x[j - step * np.arange(n)]; v = v[np.isfinite(v)]
    return float(np.median(v)) if len(v) >= 0.9 * n else math.nan


def rank(v, p):
    s = sorted(v); return s[max(math.ceil(p * len(s) / 100.0), 1) - 1]


def recount(lab, d, k, windows, r_first):
    coins = sorted(lab.coins(d)); days = [earlier(d, i) for i in range(39, -1, -1)]; j = 39 * M + k; out = {}; bp = {}; START[0] = sum(x < first_built(lab) for x in days) * M
    MID = {c: lab.line('C13.S05', c, days) for c in coins}
    for c, x in MID.items():
        MID[c] = np.where(x > 0, x, np.nan)
    for w in windows['move']:
        p = [(float('%.6f' % (100 * (MID[c][j] / MID[c][j - w] - 1))), c) for c in coins if MID[c][j] == MID[c][j] and MID[c][j - w] == MID[c][j - w]]; out[('move', w)] = stats(p, len(coins))
        if 'BTC' in MID and w >= 10080:
            b = MID['BTC']; out[('btc', w)] = float('%.6f' % (100 * (b[j] / b[j - w] - 1))) if b[j] == b[j] and b[j - w] == b[j - w] else math.nan
    FU = {c: lab.line('E1.S01', c, days) for c in coins}
    for w in windows['fund']:
        p = []
        for c in coins:
            v = mean90(FU[c], j, w)
            if v == v:
                p.append((float('%.10f' % v), c))
        out[('fund', w)] = stats(p, len(coins))
    for pre, ws, code in (('vol', windows['vol'], None), ('depth', windows['depth'], 'D3.S01')):
        for w in ws:
            P, Raw = [], []; hit = elig = 0
            for c in coins:
                if pre == 'vol':
                    m = MID[c]; rg = np.full(len(m), np.nan)
                    from numpy.lib.stride_tricks import sliding_window_view as S
                    a = S(m, 16); ok = np.isfinite(a).all(1); rg[15:][ok] = (a[ok].max(1) / a[ok].min(1) - 1) * 100
                    f = lambda jj, ww=w: mean90(rg, jj, ww)
                else:
                    t = lab.line(code, c, days); f = (lambda jj: sampled(t, jj, 60, 1)) if w == 60 else (lambda jj: sampled(t, jj, 96, 15))
                x = f(j)
                if x == x:
                    Raw.append((float('%.6f' % x), c))
                if w == 10080:
                    u = [f(j - 1440 * (7 + i), 1440) for i in range(30)]; u = [y for y in u if y == y]; need = 27
                else:
                    u = [f(j - int(o)) for o in SP[w] if j - int(o) >= 0]; u = [y for y in u if y == y]; need = 10
                if len(u) < need or not np.median(u) > 0:
                    continue
                if x == x:
                    r = x / float(np.median(u)); P.append((float('%.6f' % r), c)); elig += 1
                    if w == 10080:
                        hit += r > 1
                    else:
                        q = rank(u, 90 if pre == 'vol' else 10); hit += float('%.6f' % x) > q if pre == 'vol' else float('%.6f' % x) < q
            s = stats(P, len(coins)); s.update(n_cond=hit, n_cond_elig=elig, raw_trim=stats(Raw, len(coins))['trim3_mean']); out[(pre, w)] = s
    # positions: quantity carried at most 900 s counting its row age, close at most 900 s, by walking back
    def at(c, jj):
        q, px = lab.line('E2.S02', c, days), lab.line('C13.S01', c, days); ages = []
        for dd in days:
            pos, _, ag, _, _ = lab.cell('E2.S02', dd); ages.append(ag[pos[c]] if ag is not None and c in pos else np.full(M, np.nan))
        ages = np.concatenate(ages); Q = P_ = None
        for b in range(16):
            if q[jj - b] == q[jj - b]:
                age = (ages[jj - b] if ages[jj - b] >= 0 else 0.0) + 60 * b
                if q[jj - b] >= 0 and age <= 900:
                    Q = q[jj - b]
                break
        for b in range(16):
            if px[jj - b] == px[jj - b]:
                if px[jj - b] > 0:
                    P_ = px[jj - b]
                break
        return (None, None) if Q is None or P_ is None else (Q, P_)
    for w in windows['oi']:
        p = []
        for c in coins:
            a, _ = at(c, j); b, pb = at(c, j - w)
            if a is not None and b is not None and b * pb > 0:
                p.append((float('%.6f' % (100 * (a / b - 1))), c))
        out[('oi', w)] = stats(p, len(coins))
    for s, al, us in (('forced_l', 'A1.S08', 'A1.S10'), ('forced_s', 'A1.S09', 'A1.S11')):
        for w in windows['forced']:
            ne = nh = 0; tot = 0.0; anyc = False; nc = 0; mo = 0.0
            for c in coins:
                A, U, E1, E2 = lab.line(al, c, days), lab.line(us, c, days), lab.line('A1.S10', c, days), lab.line('A1.S11', c, days); cov = False; usd = 0.0
                for jj in range(j - w + 1, j + 1):
                    a = A[jj]
                    if a != a:
                        continue
                    day0 = jj - jj % M
                    if U[jj] != U[jj] and (np.isfinite(E1[day0:jj + 1]).any() or np.isfinite(E2[day0:jj + 1]).any()):
                        continue
                    cov = True; usd += a - (U[jj] if U[jj] == U[jj] else 0.0)
                if cov:
                    ne += 1; nh += usd > 0; tot += usd; anyc = True
                x, y = at(c, j - w)
                if x is not None:
                    nc += 1; mo += x * y
            bp = float('%.6f' % (tot / mo * 1e4)) if anyc and ne >= 20 and nc >= 20 and mo > 0 else math.nan
            out[(s, w)] = {'n_eligible': ne, 'n_hit': nh, 'hit': nh / ne if ne >= 20 else math.nan, 'n_oi_w0': nc, 'bp': bp}
    return out


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab-days', 'lab3-code', 'days', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--ref-first', type=int, default=None); p.add_argument('--every-hours', type=int, default=48)
    a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(','))
    if days[-1] >= 20260101:
        print('REFUSED: values are open here on Sep-Dec 2025 only'); return 2
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG, ctxp_windows_v1 as WN
    st = LD.Days(a.store, 'build'); lab = Lab(LD.Days(a.lab_days, 'build'), LD.NotBuilt); N = [n for n in REG.NAMES if n['family'] == 'windows']
    V = {n['label']: np.concatenate([st.read(n['code'], 'v', [d], ['MARKET'])[0, 0] for d in days]) for n in N if n['kind'] != 'word'}; W = {}
    for n in N:
        if n['kind'] == 'word':
            W[n['label']] = sum(([st.words(n['code'], d)[i] if i >= 0 else '' for i in st.read(n['code'], 'w', [d], ['MARKET'])[0, 0]] for d in days), [])
    t0 = np.repeat([calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days], M) + 60 * np.tile(np.arange(M), len(days)); rows = []

    def check(names, what, n, bad, detail=''):
        rows.append((','.join(names), what, n, bad, 'NOT_PROVEN' if n == 0 else 'FAIL' if bad else 'PASS', detail))
    L = WN.label; windows = {'move': WN.MOVE_W, 'oi': WN.OI_W, 'fund': WN.FUND_W, 'vol': WN.VOL_W, 'depth': WN.DEPTH_W, 'forced': WN.FORCED_W}
    for pf in ('move', 'oi', 'fund', 'vol', 'depth'):
        for w in windows[pf]:
            v = lambda c: V[L(pf, w, c)]; fin = np.isfinite(v('n')); check([L(pf, w, c) for c in ('n_up', 'n_down', 'n_zero', 'n')], 'up + down + zero = n', int(fin.sum()), int((v('n_up') + v('n_down') + v('n_zero') != v('n'))[fin].sum()))
            r = v('n') + v('n_missing'); check([L(pf, w, 'n_missing')], 'n + missing is one roster inside a day', int(fin.sum()), int(sum(len(set(r[i:i + M])) > 1 for i in range(0, len(r), M))))
            f2 = np.isfinite(v('median'))
            for x, y in (('min_value', 'bot5_mean'), ('bot5_mean', 'trim3_mean'), ('trim3_mean', 'top5_mean'), ('top5_mean', 'max_value'), ('min_value', 'median'), ('median', 'max_value')):
                check([L(pf, w, x), L(pf, w, y)], '%s <= %s' % (x, y), int(f2.sum()), int((v(x) > v(y) + 1e-9)[f2].sum()))
            check([L(pf, w, 'mean'), L(pf, w, 'trim_gap')], 'gap = mean - trimmed', int(f2.sum()), int((np.abs(v('mean') - v('trim3_mean') - v('trim_gap')) > 1e-9)[f2].sum()))
            if pf in ('vol', 'depth'):
                check([L(pf, w, 'n_cond'), L(pf, w, 'n_cond_elig')], 'count <= eligible', len(t0), int((v('n_cond') > v('n_cond_elig')).sum()))
    marks60 = {}
    for s in ('forced_l', 'forced_s'):
        for w in WN.FORCED_W:
            v = lambda c: V[L(s, w, c)]; f = np.isfinite(v('below'))
            check([L(s, w, c) for c in ('below', 'equal', 'above', 'n_pos')], 'below + equal + above = positive windows', int(f.sum()), int((v('below') + v('equal') + v('above') != v('n_pos'))[f].sum()))
            check([L(s, w, 'n_hit'), L(s, w, 'n_eligible')], 'count <= eligible', len(t0), int((v('n_hit') > v('n_eligible')).sum()))
            h = v('hit'); fh = np.isfinite(h); check([L(s, w, 'hit')], 'hit = n_hit / n_eligible', int(fh.sum()), int((np.abs(h - v('n_hit') / np.where(v('n_eligible') > 0, v('n_eligible'), 1)) > 1e-12)[fh].sum()))
            b = v('bp'); fb = np.isfinite(b); check([L(s, w, 'bp')], '0 or above', int(fb.sum()), int((b < 0)[fb].sum()))
            z = v('zero_share'); fz = np.isfinite(z); check([L(s, w, 'zero_share')], '0 to 1', int(fz.sum()), int(((z < 0) | (z > 1))[fz].sum()))
            mg = v('magnitude'); fm = np.isfinite(mg); check([L(s, w, 'magnitude'), L(s, w, 'ref_median')], 'magnitude = bp / ref_median', int(fm.sum()), int(((mg <= 0) | (np.abs(mg - b / v('ref_median')) > 1e-5 * np.maximum(1, mg)))[fm].sum()))
            e_, l_ = v('earliest'), v('latest'); fe = np.isfinite(e_); check([L(s, w, 'earliest'), L(s, w, 'latest')], 'inside 30 days, ending a window back', int(fe.sum()), int(((e_ < t0 - 30 * 86400) | (l_ > t0 - w * 60))[fe].sum()))
            # the reference, from this store's own bp, disjoint windows
            ts = t0 if a.ref_first is None else t0[t0 >= a.ref_first]; off = 0 if a.ref_first is None else len(t0) - len(ts); idx = list(range(0, len(t0), 60 * a.every_hours)); bad = nn = 0
            for i in idx:
                t = t0[i]; g = (ts <= t - w * 60) & (ts >= t - 30 * 86400) & ((t - ts) % (w * 60) == 0); r = b[off:][g]; r = r[np.isfinite(r)]; pos = r[r > 0]; nn += 1
                bad += (r.size != v('n_ref')[i]) + (pos.size != v('n_pos')[i])
            check([L(s, w, 'n_ref'), L(s, w, 'n_pos')], "recounted from this store's earlier windows", nn, bad)
    idx = list(range(0, len(t0), 60 * a.every_hours)) + [int(np.searchsorted(t0, x)) for x in NAMED.values() if t0[0] <= x <= t0[-1]]
    bad, nm, wit = {}, {}, {}
    for i in idx:
        t = int(t0[i]); d = int(time.strftime('%Y%m%d', time.gmtime(t))); R = recount(lab, d, (t % 86400) // 60, windows, a.ref_first)
        for (pre, w), r in R.items():
            if pre == 'btc':
                l_ = 'w_btc_%s' % WN.WORD[w]; nm[l_] = nm.get(l_, 0) + 1
                if not close(r, V[l_][i], 1e-5):
                    bad[l_] = bad.get(l_, 0) + 1; wit.setdefault(l_, '%d mine %s stored %s' % (t, r, V[l_][i]))
                continue
            for c, x in r.items():
                l_ = L(pre, w, c); got = W[l_][i] if l_ in W else V[l_][i]; nm[l_] = nm.get(l_, 0) + 1
                if not close(x, got, 2e-5):
                    bad[l_] = bad.get(l_, 0) + 1; wit.setdefault(l_, '%d mine %s stored %s' % (t, x, got))
    for l_ in sorted(nm):
        check([l_], 'coin-by-coin recount at %d moments' % len(idx), nm[l_], bad.get(l_, 0), wit.get(l_, ''))
    def lit(names, what, ok):
        check(names, what, 1, 0 if ok else 1)
    if t0[0] <= NAMED['fast'] <= t0[-1]:
        i = int(np.searchsorted(t0, NAMED['fast'])); lit([L('move', 240, 'n_up'), L('move', 240, 'n_down')], '26 Sep 04:45: 4 h 46 up, 5 down', V[L('move', 240, 'n_up')][i] == 46 and V[L('move', 240, 'n_down')][i] == 5)
    for key, want in (('slow_up', 12.2), ('slow_down', -13.2)):
        if t0[0] <= NAMED[key] <= t0[-1]:
            g = np.flatnonzero((t0 >= NAMED[key]) & (t0 < NAMED[key] + 86400) & (t0 % 900 == 0)); x = V[L('move', 10080, 'trim3_mean')][g]; lit([L('move', 10080, 'trim3_mean')], '%s: a 7 d reading of about %.1f that day' % (key, want), np.any(np.abs(x - want) < .1))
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
            v = by.get(n['label'], []); ver = 'NOT_PROVEN' if not v or 'PASS' not in v and 'FAIL' not in v else 'FAIL' if 'FAIL' in v else 'PASS'
            f.write('%s\t%d\t%d\t%d\t%d\t%s\n' % (n['label'], len(v), v.count('PASS'), v.count('FAIL'), v.count('NOT_PROVEN'), ver))
    fails = sum(r[4] == 'FAIL' for r in rows); no = [n['label'] for n in N if n['label'] not in by]
    json.dump({'reader': 'ctxp_meaning_windows_v1', 'checks': len(rows), 'fails': fails, 'names_with_no_check': no, 'moments': len(idx)}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('MEANING checks %d fails %d names with no check %d moments %d' % (len(rows), fails, len(no), len(idx)))
    return 3 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
