#!/usr/bin/env python3
# why: team/RESEARCH/CTXPROD/HANDOVER_COIN_FROM_STRATEGY_20261102.md
"""ctxp_compare_coin_v1.py (CTXPROD, 2 Nov 2026): the coin names at every 15 minute mark against STRATEGY's signed tables, every coin. What is not stored is read back: an early twin from last minute's row of the part, a curve start from the row one lag back. EQUAL within 1e-7 relative; LAST DIGIT a figure 2.5e-6 away. Inputs: the J6205 list, parent_path and extended_path; c_beta from its own table. No value printed for a day from 1 Jan 2026.
  ctxp_compare_coin_v1.py --store ROOT --lab3-code DIR --days D,D,.. --out DIR --list J6205.tsv --beta TABLE [--parts r:w,..]
Writes COMPARE.tsv, MISMATCH_ROWS.tsv, STATUS.json last. Exit 3 on a difference."""
import argparse, calendar, csv, json, os, sys, time
csv.field_size_limit(10 ** 7)
LCOL = {'value': 'm', 'n_ref': 'n_ref', 'first_u': 'first_u', 'last_u': 'last_u', 'p10': 'p10', 'p90': 'p90', 'position': 'd', 'reason': 'reason', 'rank': 'rank', 'rank_den': 'rank_den', 'known': 'known_minutes', 'den': 'denominator', 'physical': 'physical', 'ends': 'ends'}
CCOL = {'d': 'm', 'n_ref': 'n_ref', 'first_u': 'first_u', 'last_u': 'last_u', 'p10': 'p10', 'p90': 'p90', 'position': 'd', 'reason': 'reason', 'rank': 'rank', 'rank_den': 'rank_den'}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab3-code', 'days', 'out', 'list', 'beta'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--parts', default=None); a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(','))
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG, ctxp_coin_v1 as CN
    rd = LD.Days(a.store, 'build'); d0 = {d: calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days}; V = {}; T = {}; wit = []; only = None if not a.parts else {(x.split(':')[0], int(x.split(':')[1])) for x in a.parts.split(',')}
    def cols_of(lab, d):
        k = (lab, d); n = REG.BY_LABEL[lab]
        if k not in V:
            cs = rd.index(str(d), n['part'])['coins']
            if n['kind'] == 'word':
                w = rd.words(n['code'], d); x = rd.read(n['code'], 'w', [d], cs)[0]; V[k] = {c: [w[q] if q >= 0 else '' for q in x[i]] for i, c in enumerate(cs)}
            else:
                x = rd.read(n['code'], 'v', [d], cs)[0]; V[k] = {c: x[i] for i, c in enumerate(cs)}
        return V[k]
    def walk(path, pre, cols, back=False):
        for r in csv.DictReader(open(path), delimiter='\t'):
            t = int(r['t']); d = int(time.strftime('%Y%m%d', time.gmtime(t)))
            if d not in d0:
                continue
            q = (t - d0[d]) // 60; c = r['coin']
            if back and q >= 1 and pre + 'value' in REG.BY_LABEL and c in cols_of(pre + 'value', d):
                x = float(cols_of(pre + 'value', d)[c][q - 1]); y = num(r['m_e']); e_ = T.setdefault(pre + 'value (early, row before)', [0, 0, 0, 0, 0]); e_[0] += 1
                if x != x and y != y:
                    e_[2] += 1
                elif x == x and y == y and abs(x - y) <= 1e-7 * max(1.0, abs(y)):
                    e_[1] += 1
                elif x == x and y == y and abs(x - y) < 2.5e-6:
                    e_[4] += 1
                else:
                    e_[3] += 1; wit.append((pre + 'value (early)', t, c, x, y))
            for f, col in cols.items():
                lab = pre + f
                if lab not in REG.BY_LABEL or col not in r:
                    continue
                n = REG.BY_LABEL[lab]; tab = cols_of(lab, d)
                if c not in tab:
                    continue
                x = tab[c][q]; t_ = T.setdefault(lab, [0, 0, 0, 0, 0]); t_[0] += 1
                if n['kind'] == 'word':
                    y = r[col]
                    if x == y:
                        t_[1 if x else 2] += 1
                    else:
                        t_[3] += 1; wit.append((lab, t, c, x, y))
                    continue
                x = float(x); y = num(r[col])
                if x != x and y != y:
                    t_[2] += 1
                elif x == x and y == y and abs(x - y) <= 1e-7 * max(1.0, abs(y)):
                    t_[1] += 1
                elif x == x and y == y and abs(x - y) < 2.5e-6:
                    t_[4] += 1
                else:
                    t_[3] += 1; wit.append((lab, t, c, x, y))
    for r in csv.DictReader(open(a.list), delimiter='\t'):
        rr, w = r['reading'], int(r['w_min'])
        if only and (rr, w) not in only:
            continue
        pth = r.get('parent_path')
        if pth and os.path.exists(pth):
            walk(pth, CN.part_name('cl', rr, w) + '_', LCOL, True)
        pth = r.get('extended_path') or r.get('original_run_extended_path')
        if pth and os.path.exists(pth):
            walk(pth, CN.part_name('cc', rr, w) + '_', CCOL)
    if not only:
        walk(a.beta, CN.part_name('cl', 'c_beta', 0) + '_', LCOL)
    os.makedirs(a.out, exist_ok=False)
    with open(os.path.join(a.out, 'COMPARE.tsv'), 'x') as f:
        f.write('metric\tcompared\tequal\tboth_empty\tdiffer\tlast_digit\n')
        for l, c in sorted(T.items()):
            f.write('%s\t%d\t%d\t%d\t%d\t%d\n' % (l, *c))
    cut = calendar.timegm((2026, 1, 1, 0, 0, 0)); seen = {}
    with open(os.path.join(a.out, 'MISMATCH_ROWS.tsv'), 'x') as f:
        f.write('metric\tt\tcoin\tmine\tref\n')
        for w in wit:
            seen[w[0]] = seen.get(w[0], 0) + 1
            if w[1] < cut and seen[w[0]] <= 12:
                f.write('\t'.join(map(str, w)) + '\n')
    tot = [sum(c[i] for c in T.values()) for i in range(5)]
    json.dump({'reader': 'ctxp_compare_coin_v1', 'cells': tot[0], 'equal': tot[1], 'both_empty': tot[2], 'differ': tot[3], 'last_digit': tot[4]}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('COMPARE cells %d equal %d both_empty %d differ %d last_digit %d' % tuple(tot))
    return 3 if tot[3] else 0


if __name__ == '__main__':
    sys.exit(main())
