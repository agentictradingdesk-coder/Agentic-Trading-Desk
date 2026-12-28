#!/usr/bin/env python3
# why: skill market-reading-protocol, section At coin level; team/RESEARCH/CTXPROD/DESIGN_COIN_MINUTE_20261102.md
"""ctxp_meaning_coin_v1.py (CTXPROD, 2 Nov 2026): does each coin part mean what its card says, at any minute? Pass lines fixed before the first run. Imports no producer arithmetic. Relations on every coin and minute of sampled days; the hand-over's examples read literally; a plain recount from the lab cells at minutes on and off the 15 minute marks. Refuses a day from 1 Jan 2026 unless --counts-only.
  ctxp_meaning_coin_v1.py --store ROOT --lab-days ROOT --lab3-code DIR --days D,D,.. --out DIR
Writes MEANING.tsv, BY_NAME.tsv, STATUS.json last. Exit 3 on any FAIL."""
import argparse, json, math, os, sys
import numpy as np
from ctxp_meaning_market_v1 import Lab, close, earlier, stamp
M = 1440
OFF = (0, 7, 15, 311, 733, 1200, 1439)


def med(x):
    s = sorted(x); n = len(s)
    return (s[(n - 1) // 2] + s[n // 2]) / 2.0


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab-days', 'lab3-code', 'days', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--counts-only', action='store_true', help='PASS, FAIL and how many, no value: for any month')
    a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(','))
    if days[-1] >= 20260101 and not a.counts_only:
        print('REFUSED: values are open here on Sep-Dec 2025 only'); return 2
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG, ctxp_coin_v1 as CN
    st = LD.Days(a.store, 'build'); lab = Lab(LD.Days(a.lab_days, 'build'), LD.NotBuilt); rows = []; N = [n for n in REG.NAMES if n['family'] == 'coin']; have = {n['label'] for n in N}; sample = days[len(days) // 2::max(len(days) // 12, 1)]
    def check(names, what, n, bad, detail=''):
        rows.append((','.join(names), what, int(n), int(bad), 'NOT_PROVEN' if n == 0 else 'FAIL' if bad else 'PASS', '' if a.counts_only else detail))
    def get(lab_, d):
        n = REG.BY_LABEL[lab_]; cs = st.index(str(d), n['part'])['coins']
        if n['kind'] == 'word':
            w = st.words(n['code'], d); x = st.read(n['code'], 'w', [d], cs)[0]; return {c: np.array([w[q] if q >= 0 else '' for q in x[i]], dtype=object) for i, c in enumerate(cs)}
        x = st.read(n['code'], 'v', [d], cs)[0]; return {c: x[i] for i, c in enumerate(cs)}
    def rel(pre, f, what, test):
        tot = bad = 0
        for d in sample:
            A = [get(pre + x, d) for x in f]
            for c in A[0]:
                u, b = test(*[y[c] for y in A]); tot += int(u); bad += int(b)
        check([pre + x for x in f], what, tot, bad)
    def cuts(l):
        rel(l, ['p10', 'p90'], 'p10 <= p90', lambda x, y: (np.isfinite(x).sum(), (x[np.isfinite(x)] > y[np.isfinite(x)]).sum()))
        rel(l, ['position'], '0 to 100', lambda x: (np.isfinite(x).sum(), ((x[np.isfinite(x)] < 0) | (x[np.isfinite(x)] > 100)).sum()))
        rel(l, ['first_u', 'last_u', 'n_ref', 'first_known'], 'marks inside the reference, on the 15 minute grid, first known at or before it', lambda f_, l_, n_, k_: (np.isfinite(f_).sum(), ((l_ < f_) | ((l_ - f_) / 900 + 1 < n_) | (k_ > f_) | (f_ % 900 != 0))[np.isfinite(f_)].sum()))
        rel(l, ['reason'], 'only the four words', lambda w_: (len(w_), sum(x not in ('', 'WARMUP', 'THIN', 'COLLAPSED', 'NOVALUE') for x in w_)))
        rel(l, ['rank', 'rank_den'], 'rank from 1 to its eligible count', lambda x, y: (np.isfinite(x).sum(), ((x < 1) | (x > y))[np.isfinite(x)].sum()))
    for r, w in CN.LEVELS:
        l = CN.part_name('cl', r, w) + '_'
        if r == 'c_beta':
            rel(l, ['rank', 'rank_den'], 'rank from 1 to its eligible count; no reference stored', lambda x, y: (np.isfinite(x).sum(), ((x < 1) | (x > y))[np.isfinite(x)].sum()))
            continue
        cuts(l)
        names = {x for x, _ in CN.fields(r, w)}
        if 'known' in names and r != 'c_range':
            rel(l, ['known'], 'known cells from 0 to the window', lambda k: (np.isfinite(k).sum(), ((k < 0) | (k > max(w, 1)))[np.isfinite(k)].sum()))
        if 'known' in names and r == 'c_range':
            rel(l, ['known'], 'known mids from 0 to W + 1', lambda k: (np.isfinite(k).sum(), ((k < 0) | (k > w + 1))[np.isfinite(k)].sum()))
        if 'value' in names and 'physical' in names:
            rel(l, ['value', 'physical'], 'a value has no physical reason of no figure', lambda v, ph: (len(v), sum(y == y and x not in ('', ) and r != 'c_liq' and 'zero' not in x and 'of' not in x for y, x in zip(v, ph))))
        if 'den' in names:
            rel(l, ['value', 'den'], 'a known figure has a denominator above 0', lambda v, q: (np.isfinite(v).sum(), (~(q[np.isfinite(v)] > 0)).sum()))
        if 'ends' in names:
            rel(l, ['value', 'ends'], 'a known move has both ends; a range with a value names its ends in the four words', lambda v, e: (np.isfinite(v).sum(), sum(y == y and x not in ('', 'both ends known', 'start missing', 'end missing', 'both ends missing') for y, x in zip(v, e))))
        if r in CN.LIQ:
            rel(l, ['value', 'reason', 'position'], 'an observed zero has no reason and no position', lambda v, w_, q: ((v == 0).sum(), sum(x == 0 and (y != '' or z == z) for x, y, z in zip(v, w_, q))))
        if r == 'c_taker':
            rel(l, ['value'], 'between -1 and 1', lambda v: (np.isfinite(v).sum(), (np.abs(v[np.isfinite(v)]) > 1 + 1e-9).sum()))
        if r == 'c_range' or r == 'c_spread' or r == 'c_depth':
            if 'value' in names:
                rel(l, ['value'], '0 or above', lambda v: (np.isfinite(v).sum(), (v[np.isfinite(v)] < 0).sum()))
    for r, w in CN.CURVES:
        l = CN.part_name('cc', r, w) + '_'; cuts(l); lv = CN.part_name('cl', r, w) + '_value'; lag = CN.lag_of(w)
        if lv in have:
            tot = bad = 0; dc = CN.dec_of(r)
            for d in sample:
                D, V, V0 = get(l + 'd', d), get(lv, d), get(lv, earlier(d, 1))
                for c in D:
                    if c not in V0:
                        continue
                    line = np.concatenate((V0[c], V[c])); dd = line[M:] - line[M - lag:2 * M - lag]; k = np.isfinite(dd); tot += k.sum(); bad += (np.abs(D[c] - dd)[k] > 3e-6 * np.maximum(1, np.abs(line[M:][k]))).sum() + (~np.isfinite(D[c][k])).sum()
            check([l + 'd', lv], 'change = this store now minus this store at the lag, exact minute', tot, bad)
        else:
            rel(l, ['d'], 'stands as a number', lambda v: (np.isfinite(v).sum(), 0))
    def at(lab_, t, c):
        import time as _t
        d = int(_t.strftime('%Y%m%d', _t.gmtime(t))); return get(lab_, d)[c][(t % 86400) // 60]
    def lit(names, what, ok):
        check(names, what, 1, 0 if ok else 1)
    if days[0] <= 20250919 <= days[-1]:
        t = stamp('2025-09-19 14:00'); lit(['cl_range_1h_known'], 'ASTER 19 Sep 14:00: 1 h range 61 of 61 mids at the end, 60 of 61 an hour back', at('cl_range_1h_known', t, 'ASTER') == 61 and at('cl_range_1h_known', t - 3600, 'ASTER') == 60)
    if days[0] <= 20251107 <= days[-1]:
        t = stamp('2025-11-07 15:30'); lit(['cc_liq_s_15m_reason', 'cc_liq_s_15m_d'], 'RENDER 7 Nov 15:30: a known change with collapsed cuts', at('cc_liq_s_15m_reason', t, 'RENDER') == 'COLLAPSED' and at('cc_liq_s_15m_d', t, 'RENDER') == at('cc_liq_s_15m_d', t, 'RENDER'))
    if days[0] <= 20251228 <= days[-1]:
        lit(['cc_fund_now_n_ref'], 'RENDER 28 Dec funding: about 2,785 past changes behind it', any(abs(x - 2785) <= 100 for x in get('cc_fund_now_n_ref', 20251228)['RENDER'] if x == x))
    bad, cnt = {}, {}
    for d in sample:
        coins = sorted(lab.coins(d))[::9]; dd = [earlier(d, 2), earlier(d, 1), d]
        for c in coins:
            mid = lab.line('C13.S05', c, dd); top = lab.line('D3.S01', c, dd); b, s = lab.line('B1.S01', c, dd), lab.line('B1.S02', c, dd); mid = np.where(mid > 0, mid, np.nan)
            if c not in get('cl_move_1h_value', d):                    # only a coin with no mid that day has no row
                if np.isfinite(lab.line('C13.S05', c, dd)[2 * M:]).any():
                    bad['cl_move_1h_value'] = bad.get('cl_move_1h_value', 0) + 1; cnt['cl_move_1h_value'] = cnt.get('cl_move_1h_value', 0) + 1
                continue
            for k in OFF:
                j = 2 * M + k; x1 = float('%.6f' % (100 * (mid[j] / mid[j - 60] - 1))) if mid[j] == mid[j] and mid[j - 60] == mid[j - 60] else math.nan
                u = top[j - 59:j + 1]; u = u[np.isfinite(u)]; x2 = float('%.6f' % med(u.tolist())) if len(u) >= 54 else math.nan
                w = mid[j - 60:j + 1]; w = w[np.isfinite(w)]; x3 = (w.max() / w.min() - 1) * 100 if len(w) >= 55 else math.nan
                pair = np.isfinite(b[j - 59:j + 1]) & np.isfinite(s[j - 59:j + 1]); x4 = math.nan
                if pair.sum() >= 54:
                    bb, ss = b[j - 59:j + 1][pair].sum(), s[j - 59:j + 1][pair].sum(); x4 = (bb - ss) / (bb + ss) if bb + ss > 0 else math.nan
                for lab_, x in (('cl_move_1h_value', x1), ('cl_depth_1h_value', x2), ('cl_range_1h_value', x3), ('cl_taker_1h_value', x4)):
                    cnt[lab_] = cnt.get(lab_, 0) + 1
                    if not close(x, get(lab_, d)[c][k], 2e-6):
                        bad[lab_] = bad.get(lab_, 0) + 1
    for l_ in cnt:
        check([l_], 'plain recount from the lab cells, on and off the 15 minute marks', cnt[l_], bad.get(l_, 0))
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
    json.dump({'reader': 'ctxp_meaning_coin_v1', 'checks': len(rows), 'fails': fails, 'names_with_no_check': no}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('MEANING checks %d fails %d names with no check %d' % (len(rows), fails, len(no)))
    return 3 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
