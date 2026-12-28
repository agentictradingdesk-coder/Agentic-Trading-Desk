#!/usr/bin/env python3
"""ctxp_compare_v1.py (CTXPROD, 1 Nov 2026): the value-by-value check, each metric against the playground value it replaces. Pass rule fixed by the brief before any result: 0 mismatches.
Compared as text in the playground's own format (trend %.6f, counts whole, liq and oi by oi_v1/liq5_v1's FMT; mkt repr, exact). Every row of the playground file whose as_of falls on a built
day is compared; a playground row on a day this run has not built is counted 'not compared', never equal.
  ctxp_compare_v1.py --ctxp-root ROOT --lab3-code DIR --days 20251010,... --out DIR  --set kind=TREND_GRID.tsv ...   (kind: trend liq5 oi mkt)
Refuses a day from 1 Mar 2026: the playgrounds hold nothing there and the guards allow only counts. Writes COMPARE.tsv, MISMATCH_ROWS.tsv (first 200 of each name, Sep-Feb only), STATUS.json last."""
import argparse, csv, json, os, sys, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ctxp_registry_v1 as REG

M = 1440
# A row here is a difference ruled on, by exact row, never a tolerance. STRATEGY REVIEW CTXPROD-2, 12:16:43Z: the no-future USDC value is right; name the 2 differences.
_BONK = 'oi_v2 read later minutes: BONK 585 USD at 20250922 00:00, its USDC file begins at minute 1'
NAMED_DIFFERENCES = {('liqL_usdt_5m', '1758499200/0'): _BONK, ('liqL_oi_bp_5m', '1758499200/0'): _BONK}
TREND_FMT = '%.6f'
FMT = {'liqL_5m': '%.1f', 'liqS_5m': '%.1f', 'spread_5m': '%.4f', 'spread_ratio_24h': '%.6f', 'depth_5m': '%.1f', 'depth_ratio_24h': '%.6f', 'mkt_oi_usd': '%.0f', 'liqL_oi_bp_5m': '%.6f',
       'liqS_oi_bp_5m': '%.6f', 'mkt_oi_chg_1h': '%.6f', 'mkt_oi_chg_24h': '%.6f', 'mkt_oi_usd_w0': '%.0f', 'liqL_usdt_5m': '%.1f', 'liqS_usdt_5m': '%.1f', 'mkt_oi_qchg_1h': '%.6f', 'mkt_oi_qchg_24h': '%.6f'}


def text(kind, col, x, count):
    """the value as the playground wrote it"""
    if kind == 'mkt':
        if not np.isfinite(x):
            return ''
        return str(int(x)) if count and x == int(x) else repr(float(x))
    if not np.isfinite(x):
        return 'NA'
    if count:
        return '%d' % int(round(x))
    return (TREND_FMT if kind == 'trend' else FMT[col]) % x


def read_table(path):
    with open(path, newline='') as f:
        return list(csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t'))


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--ctxp-root', required=True); p.add_argument('--lab3-code', required=True); p.add_argument('--days', required=True); p.add_argument('--out', required=True)
    p.add_argument('--set', nargs='+', required=True, help='kind=path')
    p.add_argument('--counts-only', action='store_true', help='counts of equal and differing cells, no value: for a month whose values stay closed here')
    a = p.parse_args(argv); t0 = time.time()
    days = sorted(int(x) for x in a.days.split(','))
    if days[-1] >= 20260301 and not a.counts_only:
        print('REFUSED: no playground holds a day from 1 Mar 2026'); return 2
    sys.path.append(a.lab3_code)
    from lab3 import days as LD
    rd = LD.Days(a.ctxp_root, 'build')
    import calendar
    d0 = {d: calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days}
    V = {}; kinds = {x.split('=', 1)[0] for x in a.set}
    for n in [n for n in REG.NAMES if n['reference'] and n['reference'][0] in kinds or 'mkt' in kinds and n['label'].startswith(('b15_', 'n_b15_', 'roster_n'))]:
        if n['kind'] == 'word':
            V[n['label']] = {}
            for d in days:
                w = rd.words(n['code'], d); V[n['label']][d] = [w[i] if i >= 0 else '' for i in rd.read(n['code'], 'w', [d], ['MARKET'])[0, 0]]
        else:
            V[n['label']] = {d: rd.read(n['code'], 'v', [d], ['MARKET'])[0, 0] for d in days}
    tally = {}; wit = []
    mkt = {}
    def note(label, src, row_id, mine, ref):
        t = tally.setdefault((label, src), {'n': 0, 'equal': 0, 'both_empty': 0, 'presence': 0, 'value': 0, 'witness': ''})
        t['n'] += 1
        empty = ('', 'NA')
        if mine in empty and ref in empty:
            t['both_empty'] += 1
        elif (mine in empty) != (ref in empty):
            t['presence'] += 1; t['witness'] = t['witness'] or '%s mine %s ref %s' % (row_id, mine, ref); wit.append((label, src, row_id, mine, ref))
        elif mine == ref:
            t['equal'] += 1
        else:
            t['value'] += 1; t['witness'] = t['witness'] or '%s mine %s ref %s' % (row_id, mine, ref); wit.append((label, src, row_id, mine, ref))
    notc = {}
    for spec in a.set:
        kind, path = spec.split('=', 1); src = os.path.basename(os.path.dirname(path)) + '/' + os.path.basename(path)
        rows = read_table(path); cols = [n for n in REG.NAMES if n['reference'] and n['reference'][0] == kind]
        if kind == 'v1':                                   # V1_MOMENTS: compared as numbers at its printed decimals, coin names as text
            for r in rows:
                t = int(r['t']); d = int(time.strftime('%Y%m%d', time.gmtime(t)))
                if d not in d0:
                    notc[src] = notc.get(src, 0) + 1; continue
                k = (t - t % 60 - d0[d]) // 60
                for n in cols:
                    col = n['reference'][1]; x = V[n['label']][d][k]; ref = r.get(col, '')
                    if n['kind'] == 'word':
                        note(n['label'], src, str(t), x, ref); continue
                    places = 10 if col.startswith(('fund.', 'prior.fund.')) and col != 'prior.fund.trim3_mean.prior_median' else 6   # that one column is printed at 6 there; the store keeps the fuller number
                    mine = '' if x != x else '%.3e' % x if col.endswith('.magnitude') and 0 < x < 1e-6 else '%.*f' % (places, x)
                    rf = '' if ref in ('', 'NA') else '%.3e' % float(ref) if col.endswith('.magnitude') and 0 < float(ref) < 1e-6 else '%.*f' % (places, float(ref))
                    note(n['label'], src, str(t), mine, rf)
            continue
        for r in rows:
            t, mn = int(r['t']), int(r['minute']); s = t + 60 * mn; m = s - s % 60
            d = int(time.strftime('%Y%m%d', time.gmtime(m)))
            if d not in d0:
                notc[src] = notc.get(src, 0) + 1; continue
            k = (m - d0[d]) // 60
            for n in cols:
                col = n['reference'][1]
                if col not in r:
                    continue
                x = V[n['label']][d][k]
                if n['label'] == 'oi_age_s' and np.isfinite(x):
                    x = x + (s - m)          # the producer stores the minute end; a fire second adds t - m
                note(n['label'], src, '%d/%d' % (t, mn), text(kind, col, x, n['kind'] == 'whole' or col in ('oi_age_s',)), r[col])
            if kind == 'mkt':
                mkt[(src, t, mn)] = (r['basket_15m'], r['n_basket_15m'], r['roster_n'])
    # b15: compared with the playground's own rows, minute 0 against -15, minute -1 against -16 (mc_v16's chg)
    for (src, t, mn), (b, nb, rn) in list(mkt.items()):
        if mn not in (0, -1):
            continue
        prev = mkt.get((src, t, mn - 15))
        if prev is None:
            continue
        s = t + 60 * mn; m = s - s % 60; d = int(time.strftime('%Y%m%d', time.gmtime(m))); k = (m - d0[d]) // 60
        chg = repr(float(b) - float(prev[0])) if b and prev[0] else ''
        for lab, ref in (('b15_chg_15m', chg), ('b15_prior15', prev[0]), ('n_b15_prior15', prev[1]), ('roster_n_prior15', prev[2])):
            whole = REG.BY_LABEL[lab]['kind'] == 'whole'
            note(lab, src, '%d/%d' % (t, mn), text('mkt', lab, V[lab][d][k], whole), ref)
    named = NAMED_DIFFERENCES
    unnamed = [w for w in wit if (w[0], w[2]) not in named]; found = sorted({(w[0], w[2]) for w in wit} & set(named))
    bad = len(unnamed); n_eq = sum(t['equal'] for t in tally.values())
    if a.counts_only:
        wit = []
        for t in tally.values():
            t['witness'] = ''
    with open(os.path.join(a.out, 'COMPARE.tsv'), 'x') as f:
        f.write('metric\tsource\tcompared\tequal\tboth_empty\tpresence_mismatch\tvalue_mismatch\twitness\n')
        for (lab, src), t in sorted(tally.items()):
            f.write('%s\t%s\t%d\t%d\t%d\t%d\t%d\t%s\n' % (lab, src, t['n'], t['equal'], t['both_empty'], t['presence'], t['value'], t['witness']))
    with open(os.path.join(a.out, 'MISMATCH_ROWS.tsv'), 'x') as f:
        f.write('metric\tsource\tt/minute\tmine\tref\n')
        seen = {}
        for w in wit:
            seen[w[0]] = seen.get(w[0], 0) + 1
            if seen[w[0]] <= 200:
                f.write('\t'.join(map(str, w)) + '\n')
    never = sorted(n['label'] for n in REG.NAMES if n['reference'] and not any(k[0] == n['label'] and tally[k]['equal'] for k in tally))
    verdict = 'FAIL' if bad else 'NOT_PROVEN' if never else 'PASS'
    st = {'reader': 'ctxp_compare_v1', 'verdict': verdict, 'days': days, 'equal': n_eq, 'mismatches': bad, 'named_differences_found': ['%s %s: %s' % (k, r, named[(k, r)]) for k, r in found], 'names_never_compared_with_a_number': never, 'rows_on_other_days': notc, 'seconds': round(time.time() - t0, 1)}
    with open(os.path.join(a.out, 'STATUS.json'), 'x') as f:
        json.dump(st, f, indent=1)
    print(json.dumps(st))
    return 3 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
