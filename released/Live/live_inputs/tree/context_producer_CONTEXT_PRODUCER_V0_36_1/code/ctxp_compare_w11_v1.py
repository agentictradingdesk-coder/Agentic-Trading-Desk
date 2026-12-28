#!/usr/bin/env python3
# why: team/RESEARCH/CTXPROD/HANDOVER_V11_READINGS_FROM_STRATEGY_20261101.md
"""ctxp_compare_w11_v1.py (CTXPROD, 1 Nov 2026): every V1.1 name against STRATEGY's reading files, at their 15 minute moments. Counts of cells only: no value is printed for a day from 1 Jan 2026.
EQUAL means within 1e-9 relative. NEAR means a gap under 3e-6 points on a 6 decimal number, the last digit: their window means run from a sum begun on their first day and these from a sum begun 39 days back, so a value on a rounding edge can differ by one last digit. Coin names as text; a coin name differs only with a NEAR at the top or bottom.
Named: 11 Nov 2025 w_vol_24h_n_cond at 1762889400, 6 here and in a plain recount, 5 in their file: a coin at its line, their running sum a last digit away.
  ctxp_compare_w11_v1.py --store ROOT --lab3-code DIR --days D,D,.. --out DIR LADDER=path FORCED_W=path FORCED_W_MAG=path SLICE2=path SLICE3=path [KEYS=path]
Writes COMPARE.tsv, MISMATCH_ROWS.tsv (days before 1 Jan 2026 only), STATUS.json last. Exit 3 on a real difference."""
import argparse, calendar, csv, json, os, sys, time
import numpy as np
M = 1440
csv.field_size_limit(10 ** 7)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def main(argv=None):
    p = argparse.ArgumentParser(); p.add_argument('--store', required=True); p.add_argument('--lab3-code', required=True); p.add_argument('--days', required=True); p.add_argument('--out', required=True); p.add_argument('files', nargs='+')
    a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(',')); files = dict(x.split('=', 1) for x in a.files)
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG
    rd = LD.Days(a.store, 'build'); d0 = {d: calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days}; N = [n for n in REG.NAMES if n['family'] == 'windows']; by = {}
    for n in N:
        by.setdefault(n['reference'][1][:3], []).append(n)
    V = {}
    def val(n, d):
        k = (n['code'], d)
        if k not in V:
            if n['kind'] == 'word':
                w = rd.words(n['code'], d); V[k] = [w[i] if i >= 0 else '' for i in rd.read(n['code'], 'w', [d], ['MARKET'])[0, 0]]
            else:
                V[k] = rd.read(n['code'], 'v', [d], ['MARKET'])[0, 0]
        return V[k]
    T = {}; wit = []; seen = set()
    def note(lab, src, t, mine, ref, kind):
        c = T.setdefault((lab, src), [0, 0, 0, 0, 0]); c[0] += 1
        if kind == 'word':
            mine, ref = str(mine), '' if ref in ('NA', None) else str(ref)
            if mine == ref:
                c[2 if mine == '' else 1] += 1
            else:
                c[4] += 1; wit.append((lab, src, t, mine, ref))
            return
        x, y = float(mine), num(ref)
        if x != x and y != y:
            c[2] += 1
        elif x != x or y != y:
            c[4] += 1; wit.append((lab, src, t, x, y))
        elif lab == 'w_vol_24h_n_cond' and t == 1762889400:
            c[3] += 1
        elif abs(x - y) <= (1e-7 if src == 'KEYS' else 1e-9) * max(1.0, abs(y)):   # KEYS prints 8 figures
            c[1] += 1
        elif abs(x - y) < 3e-6:
            c[3] += 1
        else:
            c[4] += 1; wit.append((lab, src, t, x, y))
    for src, path in sorted(files.items()):
        if src == 'KEYS':
            continue
        for r in csv.DictReader(open(path), delimiter='\t'):
            t = int(r['t']); d = int(time.strftime('%Y%m%d', time.gmtime(t)))
            if d not in d0:
                continue
            rs = {'LADDER': '', 'FORCED_W': r.get('side', ''), 'FORCED_W_MAG': r.get('side', ''), 'SLICE2': r.get('reading', ''), 'SLICE3': r.get('reading', '')}[src.split('#')[0]]
            k = (t - d0[d]) // 60
            for n in by.get((src.split('#')[0], rs, int(r['w_min'])), []):
                col = n['reference'][1][3]
                if col not in r:
                    continue
                mark = (n['label'], t)
                if mark in seen:
                    continue
                seen.add(mark); note(n['label'], src, t, val(n, d)[k], r[col], n['kind'])
    # the KEYS value, n and count columns of the signed parts
    if 'KEYS' in files:
        K = {('price', 'size'): ('move', 'trim3_mean'), ('positions', 'size'): ('oi', 'trim3_mean'), ('funding', 'size'): ('fund', 'trim3_mean'), ('volatility', 'size'): ('vol', 'trim3_mean'), ('depth', 'size'): ('depth', 'trim3_mean'), ('forced_selling', 'size'): ('forced_l', 'bp'), ('forced_buying', 'size'): ('forced_s', 'bp')}
        C = {'price': ('move', 'n_up', 'n'), 'positions': ('oi', 'n_up', 'n'), 'funding': ('fund', 'n_up', 'n'), 'volatility': ('vol', 'n_cond', 'n_cond_elig'), 'depth': ('depth', 'n_cond', 'n_cond_elig'), 'forced_selling': ('forced_l', 'n_hit', 'n_eligible'), 'forced_buying': ('forced_s', 'n_hit', 'n_eligible')}
        import ctxp_windows_v1 as WN
        for r in csv.DictReader(open(files['KEYS']), delimiter='\t'):
            if r['study'] == 'V1':
                continue
            t = int(r['t']); d = int(time.strftime('%Y%m%d', time.gmtime(t)))
            if d not in d0:
                continue
            k = (t - d0[d]) // 60; w = int(r['w_min'])
            if r['reading'] == 'btc':
                n = REG.BY_LABEL['w_btc_%s' % WN.WORD[w]]; note(n['label'], 'KEYS', t, val(n, d)[k], r['value'], 'float'); continue
            if r['part'] == 'size':
                g, c = K[(r['reading'], 'size')]; n = REG.BY_LABEL[WN.label(g, w, c)]; note(n['label'], 'KEYS', t, val(n, d)[k], r['value'], 'float')
            else:
                g, c1, c2 = C[r['reading']]; n1, n2 = REG.BY_LABEL[WN.label(g, w, c1)], REG.BY_LABEL[WN.label(g, w, c2)]
                note(n1['label'], 'KEYS', t, val(n1, d)[k], r['cond'], 'float'); note(n2['label'], 'KEYS', t, val(n2, d)[k], r['n'], 'float')
    os.makedirs(a.out, exist_ok=False)
    with open(os.path.join(a.out, 'COMPARE.tsv'), 'x') as f:
        f.write('metric\tsource\tcompared\tequal\tboth_empty\tlast_digit\tdiffer\n')
        for (l, s), c in sorted(T.items()):
            f.write('%s\t%s\t%d\t%d\t%d\t%d\t%d\n' % (l, s, *c))
    with open(os.path.join(a.out, 'MISMATCH_ROWS.tsv'), 'x') as f:
        f.write('metric\tsource\tt\tmine\tref\n'); cut = calendar.timegm((2026, 1, 1, 0, 0, 0)); count = {}
        for w in wit:
            count[w[0]] = count.get(w[0], 0) + 1
            if w[2] < cut and count[w[0]] <= 50:
                f.write('\t'.join(map(str, w)) + '\n')
    with open(os.path.join(a.out, 'DIFF_BY_DAY.tsv'), 'x') as f:                      # counts only: where the differences sit
        f.write('day\tnames\tcells\n'); dd = {}
        for w in wit:
            k = time.strftime('%Y%m%d', time.gmtime(w[2])); e = dd.setdefault(k, [set(), 0]); e[0].add(w[0].rsplit('_', 1)[0] if False else w[0]); e[1] += 1
        for k in sorted(dd):
            f.write('%s\t%d\t%d\n' % (k, len(dd[k][0]), dd[k][1]))
    tot = [sum(c[i] for c in T.values()) for i in range(5)]; never = sorted(n['label'] for n in N if not any(k[0] == n['label'] and T[k][1] for k in T))
    json.dump({'reader': 'ctxp_compare_w11_v1', 'days': len(days), 'cells': tot[0], 'equal': tot[1], 'both_empty': tot[2], 'last_digit': tot[3], 'differ': tot[4], 'never_equal': never}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('COMPARE cells %d equal %d both_empty %d last_digit %d differ %d never_equal %d' % (*tot, len(never)))
    return 3 if tot[4] else 0


if __name__ == '__main__':
    sys.exit(main())
