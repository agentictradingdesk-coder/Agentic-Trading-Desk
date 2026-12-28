#!/usr/bin/env python3
# why: team/RESEARCH/CTXPROD/HANDOVER_V13_V14_FROM_STRATEGY_20261101.md
"""ctxp_compare_m13_v1.py (CTXPROD, 1 Nov 2026): the V1.3 and V1.4 names against METRICS13.tsv at its 15 minute moments, the file printed at 10 figures, so EQUAL within 1e-8 relative. No value printed for a day from 1 Jan 2026.
  ctxp_compare_m13_v1.py --store ROOT --lab3-code DIR --days D,D,.. --out DIR --metrics FILE [FILE ..]
Writes COMPARE.tsv, MISMATCH_ROWS.tsv, STATUS.json last. Exit 3 on a difference."""
import argparse, calendar, csv, json, os, sys, time


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab3-code', 'days', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--metrics', nargs='+', required=True); a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(','))
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG, ctxp_metrics13_v1 as X
    rd = LD.Days(a.store, 'build'); d0 = {d: calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days}; V = {}; T = {}; wit = []; seen = set()
    def val(lab, d):
        k = (lab, d)
        if k not in V:
            V[k] = rd.read(REG.BY_LABEL[lab]['code'], 'v', [d], ['MARKET'])[0, 0]
        return V[k]
    for path in a.metrics:
        for r in csv.DictReader(open(path), delimiter='\t'):
            m, w = r['metric'], int(r['w_min'])
            if m == 'f_sideb' or m not in X.PAIRS or w not in X.PAIRS[m][0]:
                continue
            t = int(r['t']); d = int(time.strftime('%Y%m%d', time.gmtime(t)))
            if d not in d0 or (m, w, t) in seen:
                continue
            seen.add((m, w, t)); k = (t - d0[d]) // 60
            for f in X.PAIRS[m][1]:
                lab = X.label(m, w, f); x = float(val(lab, d)[k]); y = num(r[f]); c = T.setdefault(lab, [0, 0, 0, 0]); c[0] += 1
                if x != x and y != y:
                    c[2] += 1
                elif x == x and y == y and abs(x - y) <= 1e-8 * max(1.0, abs(y)):
                    c[1] += 1
                else:
                    c[3] += 1; wit.append((lab, t, x, y))
    os.makedirs(a.out, exist_ok=False)
    with open(os.path.join(a.out, 'COMPARE.tsv'), 'x') as f:
        f.write('metric\tcompared\tequal\tboth_empty\tdiffer\n')
        for l, c in sorted(T.items()):
            f.write('%s\t%d\t%d\t%d\t%d\n' % (l, *c))
    cut = calendar.timegm((2026, 1, 1, 0, 0, 0)); cnt = {}
    with open(os.path.join(a.out, 'MISMATCH_ROWS.tsv'), 'x') as f:
        f.write('metric\tt\tmine\tref\n')
        for w in wit:
            cnt[w[0]] = cnt.get(w[0], 0) + 1
            if w[1] < cut and cnt[w[0]] <= 30:
                f.write('\t'.join(map(str, w)) + '\n')
    tot = [sum(c[i] for c in T.values()) for i in range(4)]
    json.dump({'reader': 'ctxp_compare_m13_v1', 'cells': tot[0], 'equal': tot[1], 'both_empty': tot[2], 'differ': tot[3]}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('COMPARE cells %d equal %d both_empty %d differ %d' % tuple(tot))
    return 3 if tot[3] else 0


if __name__ == '__main__':
    sys.exit(main())
