#!/usr/bin/env python3
# why: team/RESEARCH/CTXPROD/HANDOVER_V15_FROM_STRATEGY_20261101.md
"""ctxp_compare_x15_v1.py (CTXPROD, 2 Nov 2026): the V1.5 names against STRATEGY's CURVE_KEYS.tsv in <root>/<c|r>_<metric>_<part>_<w>/p, at their moments. EQUAL within 1e-7 relative; LAST DIGIT as ctxp_compare_v12_v1. No value printed for a day from 1 Jan 2026.
  ctxp_compare_x15_v1.py --store ROOT --lab3-code DIR --days D,D,.. --out DIR --root DIR
Writes COMPARE.tsv, MISMATCH_ROWS.tsv, STATUS.json last. Exit 3 on a difference."""
import argparse, calendar, csv, json, os, sys, time
csv.field_size_limit(10 ** 7)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab3-code', 'days', 'out', 'root'):
        p.add_argument('--' + k, required=True)
    a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(','))
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG, ctxp_xcurves_v1 as XC, ctxp_metrics13_v1 as X
    rd = LD.Days(a.store, 'build'); d0 = {d: calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days}; V = {}; T = {}; wit = []
    def val(lab, d):
        k = (lab, d); n = REG.BY_LABEL[lab]
        if k not in V:
            if n['kind'] == 'word':
                w = rd.words(n['code'], d); V[k] = [w[i] if i >= 0 else '' for i in rd.read(n['code'], 'w', [d], ['MARKET'])[0, 0]]
            else:
                V[k] = rd.read(n['code'], 'v', [d], ['MARKET'])[0, 0]
        return V[k]
    def walk(path, cols):
        for r in csv.DictReader(open(path), delimiter='\t'):
            t = int(r['t']); dd = int(time.strftime('%Y%m%d', time.gmtime(t)))
            if dd not in d0:
                continue
            k = (t - d0[dd]) // 60
            for lab, col, word in cols:
                x = val(lab, dd)[k]; c = T.setdefault(lab, [0, 0, 0, 0, 0]); c[0] += 1
                if word:
                    if x == r[col]:
                        c[1] += 1
                    else:
                        c[3] += 1; wit.append((lab, t, x, r[col]))
                    continue
                x = float(x); y = num(r[col])
                if x != x and y != y:
                    c[2] += 1
                elif x == x and y == y and abs(x - y) <= 1e-7 * max(1.0, abs(y)):
                    c[1] += 1
                elif x == x and y == y and lab.endswith(('_value', '_p10', '_p90')) and abs(x - y) < 2.5e-6:
                    c[4] += 1
                elif x == x and y == y and lab.endswith('_position') and abs(abs(x - y) * float(val(lab[:-8] + 'n_ref', dd)[k]) / 100.0 - round(abs(x - y) * float(val(lab[:-8] + 'n_ref', dd)[k]) / 100.0)) < 1e-6 and abs(x - y) * float(val(lab[:-8] + 'n_ref', dd)[k]) / 100.0 < 2.5:
                    c[4] += 1
                else:
                    c[3] += 1; wit.append((lab, t, x, y))
    for m, q, w in XC.CURVES:
        t = XC.tag(m, q, w); walk(os.path.join(a.root, 'c_%s_%s_%d' % (m, q, w), 'p', 'CURVE_KEYS.tsv'), [('xc_%s_d' % t, 'd', False), ('xc_%s_prev' % t, 'm_prev', False), ('xc_%s_n_prev' % t, 'n_prev', False)])
    for m, w in XC.ROLLS:
        t = '%s_%s' % (m, X.TAG[w]); l = 'xr_%s_' % t; walk(os.path.join(a.root, 'r_%s_size_%d' % (m, w), 'p', 'CURVE_KEYS.tsv'), [(l + 'value', 'm', False), (l + 'n_ref', 'n_ref', False), (l + 'first_u', 'first_u', False), (l + 'last_u', 'last_u', False), (l + 'p10', 'p10', False), (l + 'p90', 'p90', False), (l + 'position', 'd', False), (l + 'reason', 'reason', True)])
    os.makedirs(a.out, exist_ok=False)
    with open(os.path.join(a.out, 'COMPARE.tsv'), 'x') as f:
        f.write('metric\tcompared\tequal\tboth_empty\tdiffer\tlast_digit\n')
        for l, c in sorted(T.items()):
            f.write('%s\t%d\t%d\t%d\t%d\t%d\n' % (l, *c))
    cut = calendar.timegm((2026, 1, 1, 0, 0, 0)); seen = {}
    with open(os.path.join(a.out, 'MISMATCH_ROWS.tsv'), 'x') as f:
        f.write('metric\tt\tmine\tref\n')
        for w in wit:
            seen[w[0]] = seen.get(w[0], 0) + 1
            if w[1] < cut and seen[w[0]] <= 30:
                f.write('\t'.join(map(str, w)) + '\n')
    tot = [sum(c[i] for c in T.values()) for i in range(5)]
    json.dump({'reader': 'ctxp_compare_x15_v1', 'cells': tot[0], 'equal': tot[1], 'both_empty': tot[2], 'differ': tot[3], 'last_digit': tot[4]}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('COMPARE cells %d equal %d both_empty %d differ %d last_digit %d' % tuple(tot))
    return 3 if tot[3] else 0


if __name__ == '__main__':
    sys.exit(main())
