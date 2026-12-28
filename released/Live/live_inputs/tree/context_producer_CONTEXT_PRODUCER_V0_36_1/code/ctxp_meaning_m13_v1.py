#!/usr/bin/env python3
# why: team/RESEARCH/plans/PROTOCOL_MARKET_READING_V1.md step 5
"""ctxp_meaning_m13_v1.py (CTXPROD, 1 Nov 2026): does each V1.3 and V1.4 name mean what its card says? Pass lines fixed before the first run. Imports no producer arithmetic: relations on every minute, and a plain recount coin by coin in Python lists from the lab cells at moments every N hours. Refuses a day from 1 Jan 2026.
  ctxp_meaning_m13_v1.py --store ROOT --lab-days ROOT --lab3-code DIR --days D,D,.. --out DIR [--every-hours 48]
Writes MEANING.tsv, BY_NAME.tsv, STATUS.json last. Exit 3 on any FAIL."""
import argparse, calendar, json, math, os, sys, time
import numpy as np
from ctxp_meaning_market_v1 import Lab, close, earlier
M = 1440


def tr(v):
    y = sorted(round(x, 6) for x in v)
    return sum(y[3:-3]) / (len(y) - 6) if len(y) >= 20 else math.nan


def med(v):
    s = sorted(v); n = len(s)
    return (s[(n - 1) // 2] + s[n // 2]) / 2.0


def recount(lab, d, k):
    """{(metric, w): {field: number}} for what a plain list can say"""
    coins = sorted(lab.coins(d)); days = [earlier(d, i) for i in range(8, -1, -1)]; j = 8 * M + k; R = {}
    mid = {c: lab.line('C13.S05', c, days) for c in coins}
    for w in (60, 240, 1440, 10080):
        mv = {}
        for c in coins:
            a, b = mid[c][j], mid[c][j - w]
            if a == a and b == b and a > 0 and b > 0:
                mv[c] = round(100.0 * (a / b - 1.0), 6)
        v = sorted(mv.values()); n = len(v)
        if n:
            md = med(v); R[('m_disp', w)] = {'value': (sum(v[-5:]) / 5 - sum(v[:5]) / 5) if n >= 20 else math.nan, 'num': sum(x > md + 1.0 for x in v), 'den': n, 'n': n}
        if 'BTC' in mv:
            R[('b_rel', w)] = {'value': mv['BTC'] - tr(list(mv.values())), 'n': n}
            if w == 240 and mv['BTC'] != 0:
                o = [x for c, x in mv.items() if c != 'BTC']; h = sum((x > 0) == (mv['BTC'] > 0) and x != 0 for x in o); R[('b_same', w)] = {'value': 100.0 * h / len(o) if len(o) >= 20 else math.nan, 'num': h, 'den': len(o), 'n': len(o)}
    for w in (1440, 10080):
        ma = hi = lo = n = 0
        for c in coins:
            e = mid[c][j]; p = [x for x in mid[c][j - w:j:15].tolist()]; f = [x for x in p if x == x and x > 0]
            if e == e and e > 0 and len(f) >= 0.9 * len(p):
                n += 1; ma += e > sum(f) / len(f); hi += e >= max(f); lo += e <= min(f)
        for m, h in (('br_ma', ma), ('br_high', hi), ('br_low', lo)):
            R[(m, w)] = {'value': 100.0 * h / n if n >= 20 else math.nan, 'num': h, 'den': n, 'n': n}
    f = [x for x in (lab.line('E1.S01', c, [d])[k] for c in coins) if x == x]; g = sorted(f)
    R[('fu_disp', 0)] = {'value': (sum(g[-5:]) / 5 - sum(g[:5]) / 5) if len(g) >= 20 else math.nan, 'num': sum(x > 0.0001 for x in g), 'den': len(g), 'n': len(g)}
    f = [x for x in (lab.line('E3.S01', c, [d])[k] for c in coins) if x == x]; R[('fu_prem', 0)] = {'value': tr(f), 'num': sum(x < 0 for x in f), 'den': len(f), 'n': len(f)}
    for w in (60, 240, 1440):
        n = 0; vals = []
        for c in coins:
            x = mid[c][j - w:j + 1]; x = np.where(x > 0, x, np.nan); r = x[1:] / x[:-1] - 1.0; k_ = np.isfinite(r)
            if k_.mean() >= 0.9:
                t = float((r[k_] ** 2).sum())
                if t > 0:
                    vals.append(float((r[k_ & (r < 0)] ** 2).sum()) / t)
        R[('v_down', w)] = {'value': tr(vals), 'num': sum(v > 0.5 for v in vals), 'den': len(vals), 'n': len(vals)}
    imb = []; pr = []
    for c in coins:
        for name, code, out in (('imb', 'D3.S03', imb), ('prem', 'E3.S01', pr)):
            x = lab.line(code, c, days)[j - 59:j + 1]; f_ = x[np.isfinite(x)]
            if len(f_) >= 54:
                out.append(float(np.median(f_)))
    R[('d_imb', 60)] = {'value': tr(imb), 'num': sum(v < 0 for v in imb), 'den': len(imb), 'n': len(imb)}; R[('fu_prem', 60)] = {'value': tr(pr), 'num': sum(v < 0 for v in pr), 'den': len(pr), 'n': len(pr)}
    def at(c, jj):
        q, px = lab.line('E2.S02', c, days), lab.line('C13.S01', c, days); ages = []
        for dd in days:
            pos, _, ag, _, _ = lab.cell('E2.S02', dd); ages.append(ag[pos[c]] if ag is not None and c in pos else np.full(M, np.nan))
        ages = np.concatenate(ages); Q = P_ = None
        for b in range(16):
            if q[jj - b] == q[jj - b]:
                if q[jj - b] >= 0 and (ages[jj - b] if ages[jj - b] >= 0 else 0.0) + 60 * b <= 900:
                    Q = q[jj - b]
                break
        for b in range(16):
            if px[jj - b] == px[jj - b]:
                if px[jj - b] > 0:
                    P_ = px[jj - b]
                break
        return None if Q is None or P_ is None else Q * P_
    for w in (60, 240, 1440, 10080):
        ch = []
        for c in coins:
            a_, b_ = at(c, j), at(c, j - w)
            if a_ is not None and b_ is not None and a_ > 0 and b_ > 0:
                ch.append(100.0 * (a_ / b_ - 1.0))
        R[('p_usd', w)] = {'value': tr(ch), 'n': len(ch)}
    for w in (60, 240, 1440):
        tk = []
        for c in coins:
            b, s = lab.line('B1.S01', c, days)[j - w + 1:j + 1], lab.line('B1.S02', c, days)[j - w + 1:j + 1]
            if np.isfinite(b).mean() >= 0.9 and np.isfinite(s).mean() >= 0.9:
                x, y = float(np.nansum(b)), float(np.nansum(s))
                if x + y > 0:
                    tk.append((x - y) / (x + y))
        R[('m_taker', w)] = {'value': tr(tk), 'num': sum(v > 0 for v in tk), 'den': len(tk), 'n': len(tk)}
    return R


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab-days', 'lab3-code', 'days', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--every-hours', type=int, default=48); a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(','))
    if days[-1] >= 20260101:
        print('REFUSED: values are open here on Sep-Dec 2025 only'); return 2
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG, ctxp_metrics13_v1 as X
    st = LD.Days(a.store, 'build'); lab = Lab(LD.Days(a.lab_days, 'build'), LD.NotBuilt); N = [n for n in REG.NAMES if n['family'] == 'metrics13']; t0 = np.repeat([calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days], M) + 60 * np.tile(np.arange(M), len(days)); rows = []
    V = {n['label']: np.concatenate([st.read(n['code'], 'v', [d], ['MARKET'])[0, 0] for d in days]) for n in N}
    def check(names, what, n, bad, detail=''):
        rows.append((','.join(names), what, n, bad, 'NOT_PROVEN' if n == 0 else 'FAIL' if bad else 'PASS', detail))
    SHARE = ('b_same', 'br_ma', 'br_high', 'br_low', 'p_add_up', 'p_add_down'); RANGE = {'m_taker': (-1, 1), 'v_down': (0, 1), 'v_corr': (-1, 1), 'f_conc_l': (0, 1), 'f_conc_s': (0, 1), 'f_side': (-1, 1)}
    for m, (ws, fields) in X.PAIRS.items():
        for w in ws:
            L = lambda f: X.label(m, w, f); v = V[L('value')]; g = np.isfinite(v)
            if m in SHARE:
                check([L('value'), L('num'), L('den')], 'value = 100 x num / den', int(g.sum()), int((np.abs(v - 100 * V[L('num')] / np.where(V[L('den')] > 0, V[L('den')], 1)) > 1e-9)[g].sum()))
            if 'num' in fields and m != 'f_side':
                f = np.isfinite(V[L('num')]) & np.isfinite(V[L('den')]); check([L('num'), L('den')], 'num <= den', int(f.sum()), int((V[L('num')] > V[L('den')])[f].sum()))
            if m in RANGE:
                lo, hi = RANGE[m]; check([L('value')], 'between %g and %g' % (lo, hi), int(g.sum()), int(((v < lo - 1e-9) | (v > hi + 1e-9))[g].sum()))
            if m == 'f_side':
                x, y = V[L('num')], V[L('den')]; check([L('value'), L('num'), L('den')], 'side = (long - short) / (long + short), dollars summed first', int(g.sum()), int((np.abs(v - (x - y) / np.where(x + y > 0, x + y, 1)) > 1e-9)[g].sum()))
            f = np.isfinite(V[L('n')]); check([L('n')], 'a count, 0 or above', int(f.sum()), int((V[L('n')] < 0)[f].sum()))
            if m in ('d_usd', 's_tail'):
                check([L('value')], 'above 0', int(g.sum()), int((v <= 0)[g].sum()))
    bad, nm, wit = {}, {}, {}; idx = list(range(0, len(t0), 60 * a.every_hours))
    for i in idx:
        t = int(t0[i]); d = int(time.strftime('%Y%m%d', time.gmtime(t)))
        if d < days[0] + 8:
            continue
        for (m, w), r in recount(lab, d, (t % 86400) // 60).items():
            if m not in X.PAIRS or w not in X.PAIRS[m][0]:
                continue
            for f, x in r.items():
                l_ = X.label(m, w, f); nm[l_] = nm.get(l_, 0) + 1
                if not close(float(x), V[l_][i], 1e-5):
                    bad[l_] = bad.get(l_, 0) + 1; wit.setdefault(l_, '%d mine %s stored %s' % (t, x, V[l_][i]))
    for l_ in sorted(nm):
        check([l_], 'plain coin-by-coin recount at %d moments' % len(idx), nm[l_], bad.get(l_, 0), wit.get(l_, ''))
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
    json.dump({'reader': 'ctxp_meaning_m13_v1', 'checks': len(rows), 'fails': fails, 'names_with_no_check': no}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('MEANING checks %d fails %d names with no check %d' % (len(rows), fails, len(no)))
    return 3 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
