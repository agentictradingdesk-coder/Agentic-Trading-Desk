#!/usr/bin/env python3
# why: team/RESEARCH/CTXPROD/HANDOVER_V12_FROM_STRATEGY_20261101.md
"""ctxp_compare_v12_v1.py (CTXPROD, 1 Nov 2026): the V1.2 names against STRATEGY's CURVE_KEYS.tsv at their 15 minute moments, then the Sep-Apr KEYS by counts. EQUAL within 1e-7 relative: their source files print 12 figures, so a change differs at most there. LAST DIGIT: a rolling value or cut at 6 decimals one unit away, because they rounded a number read back at 12 figures and this tool rounds the full number. No value printed for a day from 1 Jan 2026.
  ctxp_compare_v12_v1.py --store ROOT --lab3-code DIR --days D,D,.. --out DIR --curve-root DIR [--keys KEYS.tsv]
Writes COMPARE.tsv, MISMATCH_ROWS.tsv, STATUS.json last. Exit 3 on a difference."""
import argparse, calendar, csv, json, os, sys, time
csv.field_size_limit(10 ** 7)
DIRS = {'move': 'direction24', 'btc': 'dim_btc', 'up': 'dim_breadth_up', 'down': 'dim_breadth_down', 'vol': 'dim_volatility', 'spread': 'dim_spread', 'depth': 'dim_depth', 'forced_s': 'dim_forced_buying', 'fund': 'dim_funding'}
ROLL = {'move_4h': 'roll_price_240', 'move_24h': 'roll_price_1440', 'btc_24h': 'roll_btc_1440', 'oi_4h': 'roll_positions_240', 'oi_24h': 'roll_positions_1440', 'vol_15m': 'roll_volatility_15', 'vol_24h': 'roll_volatility_1440', 'depth_1h': 'roll_depth_60', 'depth_24h': 'roll_depth_1440', 'fund_now': 'roll_funding_0'}
KEYS = {('price', 'direction', 1440): 'c_move_d', ('btc', 'size', 1440): 'c_btc_d', ('price', 'up', 60): 'c_up_d', ('price', 'down', 60): 'c_down_d', ('volatility', 'size', 15): 'c_vol_d', ('spread', 'count', 5): 'c_spread_d', ('depth', 'size', 5): 'c_depth_d', ('forced_buying', 'count', 5): 'c_forced_s_d', ('funding', 'size', 0): 'c_fund_d',
        ('price', 'rolling', 240): 'r_move_4h_position', ('price', 'rolling', 1440): 'r_move_24h_position', ('btc', 'rolling', 1440): 'r_btc_24h_position', ('positions', 'rolling', 240): 'r_oi_4h_position', ('positions', 'rolling', 1440): 'r_oi_24h_position', ('volatility', 'rolling', 15): 'r_vol_15m_position', ('volatility', 'rolling', 1440): 'r_vol_24h_position', ('depth', 'rolling', 60): 'r_depth_1h_position', ('depth', 'rolling', 1440): 'r_depth_24h_position', ('funding', 'rolling', 0): 'r_fund_now_position'}


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float('nan')


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab3-code', 'days', 'out', 'curve-root'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--keys', default=None); a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(','))
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG
    rd = LD.Days(a.store, 'build'); d0 = {d: calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days}; V = {}; T = {}; wit = []
    def val(lab, d):
        k = (lab, d); n = REG.BY_LABEL[lab]
        if k not in V:
            if n['kind'] == 'word':
                w = rd.words(n['code'], d); V[k] = [w[i] if i >= 0 else '' for i in rd.read(n['code'], 'w', [d], ['MARKET'])[0, 0]]
            else:
                V[k] = rd.read(n['code'], 'v', [d], ['MARKET'])[0, 0]
        return V[k]
    def note(lab, src, t, x, ref, word=False):
        c = T.setdefault((lab, src), [0, 0, 0, 0, 0]); c[0] += 1
        if word:
            if x == ref:
                c[1] += 1
            else:
                c[3] += 1; wit.append((lab, src, t, x, ref))
            return
        y = num(ref); x = float(x)
        if x != x and y != y:
            c[2] += 1
        elif x == x and y == y and abs(x - y) <= 1e-7 * max(1.0, abs(y)):
            c[1] += 1
        elif x == x and y == y and lab.startswith('r_') and lab.endswith(('_value', '_p10', '_p90')) and abs(x - y) < 2.5e-6:
            c[4] += 1
        elif x == x and y == y and lab.endswith('_position') and pos_step(lab, t, x, y):
            c[4] += 1
        else:
            c[3] += 1; wit.append((lab, src, t, x, y))
    def pos_step(lab, t, x, y):
        """a position one or two past values away: what one last digit of the figure moves"""
        d = int(time.strftime('%Y%m%d', time.gmtime(t))); n = float(val(lab[:-len('position')] + 'n_ref', d)[(t - d0[d]) // 60]); k = abs(x - y) * n / 100.0
        return abs(k - round(k)) < 1e-6 and round(k) <= 2

    def walk(path, cols, src):
        for r in csv.DictReader(open(path), delimiter='\t'):
            t = int(r['t']); d = int(time.strftime('%Y%m%d', time.gmtime(t)))
            if d in d0:
                for lab, col, word in cols:
                    note(lab, src, t, val(lab, d)[(t - d0[d]) // 60], r[col], word)
    for c, sub in DIRS.items():
        cols = [('c_%s_d' % c, 'd', False), ('c_%s_prev' % c, 'm_prev', False)] + ([] if c == 'btc' else [('c_%s_n_prev' % c, 'n_prev', False)])
        walk(os.path.join(a.curve_root, sub, 'CURVE_KEYS.tsv'), cols, sub)
    for c, sub in ROLL.items():
        l = 'r_%s_' % c; walk(os.path.join(a.curve_root, sub, 'CURVE_KEYS.tsv'), [(l + 'value', 'm', False), (l + 'n_ref', 'n_ref', False), (l + 'first_u', 'first_u', False), (l + 'last_u', 'last_u', False), (l + 'p10', 'p10', False), (l + 'p90', 'p90', False), (l + 'position', 'd', False), (l + 'reason', 'reason', True)], sub)
    if a.keys:
        for r in csv.DictReader(open(a.keys), delimiter='\t'):
            k = (r['reading'], r['part'], int(r['w_min'])); t = int(r['t']); d = int(time.strftime('%Y%m%d', time.gmtime(t)))
            if k in KEYS and d in d0:
                note(KEYS[k], 'KEYS', t, val(KEYS[k], d)[(t - d0[d]) // 60], r['value'])
    os.makedirs(a.out, exist_ok=False)
    with open(os.path.join(a.out, 'COMPARE.tsv'), 'x') as f:
        f.write('metric\tsource\tcompared\tequal\tboth_empty\tdiffer\tlast_digit\n')
        for (l, s), c in sorted(T.items()):
            f.write('%s\t%s\t%d\t%d\t%d\t%d\t%d\n' % (l, s, *c))
    cut = calendar.timegm((2026, 1, 1, 0, 0, 0)); seen = {}
    with open(os.path.join(a.out, 'MISMATCH_ROWS.tsv'), 'x') as f:
        f.write('metric\tsource\tt\tmine\tref\n')
        for w in wit:
            seen[w[0]] = seen.get(w[0], 0) + 1
            if w[2] < cut and seen[w[0]] <= 30:
                f.write('\t'.join(map(str, w)) + '\n')
    tot = [sum(c[i] for c in T.values()) for i in range(5)]
    json.dump({'reader': 'ctxp_compare_v12_v1', 'cells': tot[0], 'equal': tot[1], 'both_empty': tot[2], 'differ': tot[3], 'last_digit': tot[4]}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('COMPARE cells %d equal %d both_empty %d differ %d last_digit %d' % tuple(tot))
    return 3 if tot[3] else 0


if __name__ == '__main__':
    sys.exit(main())
