#!/usr/bin/env python3
# why: skill market-curves; team/RESEARCH/plans/V12_CURVES_RESULT_20261101.md
"""ctxp_meaning_curves_v1.py (CTXPROD, 1 Nov 2026): does each V1.2 name mean what its card says? Pass lines fixed before the first run. Imports no producer arithmetic: from the store's own figures, a plain list and a plain sort, every minute for the changes and every N hours for the cuts. Refuses a day from 1 Jan 2026.
  ctxp_meaning_curves_v1.py --store ROOT --lab3-code DIR --days D,D,.. --out DIR [--ref-first SECOND] [--every-hours 6]
Writes MEANING.tsv, BY_NAME.tsv, STATUS.json last. Exit 3 on any FAIL."""
import argparse, calendar, json, math, os, sys, time
import numpy as np
M = 1440
# name: (figure code in the store, numerator, n, lag)
C = {'move': ('mr_move_trim3_mean', None, 'mr_move_n', 1440), 'up': ('mr_hour_n_up', 'mr_hour_n', 'mr_hour_n', 60), 'down': ('mr_hour_n_down', 'mr_hour_n', 'mr_hour_n', 60), 'vol': ('mr_range_trim3_mean', None, 'mr_range_n', 15), 'spread': ('mr_spread_n_wider', 'mr_spread_n', 'mr_spread_n', 15), 'depth': ('mr_depth_trim3_mean', None, 'mr_depth_n', 15), 'forced_s': ('mr_forced_s_n_hit', 'mr_forced_s_n_eligible', 'mr_forced_s_n_eligible', 15), 'fund': ('mr_fund_trim3_mean', None, 'mr_fund_n', 1440), 'btc': ('mr_btc_24h', None, None, 1440)}
R = {'move_4h': ('w_move_4h_trim3_mean', 'w_move_4h_n', 240, 6), 'move_24h': ('mr_move_trim3_mean', 'mr_move_n', 1440, 6), 'btc_24h': ('mr_btc_24h', None, 1440, 6), 'oi_4h': ('w_oi_4h_trim3_mean', 'w_oi_4h_n', 240, 6), 'oi_24h': ('mr_oi_trim3_mean', 'mr_oi_n', 1440, 6), 'vol_15m': ('mr_range_trim3_mean', 'mr_range_n', 15, 6), 'vol_24h': ('w_vol_24h_trim3_mean', 'w_vol_24h_n', 1440, 6), 'depth_1h': ('w_depth_1h_trim3_mean', 'w_depth_1h_n', 60, 6), 'depth_24h': ('w_depth_24h_trim3_mean', 'w_depth_24h_n', 1440, 6), 'fund_now': ('mr_fund_trim3_mean', 'mr_fund_n', 0, 10)}


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab3-code', 'days', 'out'):
        p.add_argument('--' + k, required=True)
    p.add_argument('--ref-first', type=int, default=None); p.add_argument('--every-hours', type=int, default=6); p.add_argument('--x15', action='store_true', help='the V1.5 names')
    a = p.parse_args(argv); days = sorted(int(x) for x in a.days.split(','))
    if days[-1] >= 20260101:
        print('REFUSED: values are open here on Sep-Dec 2025 only'); return 2
    sys.path.append(a.lab3_code); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lab3 import days as LD
    import ctxp_registry_v1 as REG
    global C, R
    CP, RP, FAM = 'c_', 'r_', 'curves'
    if a.x15:
        import ctxp_xcurves_v1 as XC, ctxp_metrics13_v1 as X
        CP, RP, FAM = 'xc_', 'xr_', 'xcurves'
        C = {XC.tag(m, p, w): ((X.label(m, w, 'num'), X.label(m, w, 'den'), X.label(m, w, 'den'), XC.lag_min(w)) if p == 'count' else (X.label(m, w, 'value'), None, X.label(m, w, 'n'), XC.lag_min(w))) for m, p, w in XC.CURVES}
        R = {'%s_%s' % (m, X.TAG[w]): (X.label(m, w, 'value'), X.label(m, w, 'n'), w, XC.dec(m)) for m, w in XC.ROLLS}
    st = LD.Days(a.store, 'build'); t0 = np.repeat([calendar.timegm(time.strptime(str(d), '%Y%m%d')) for d in days], M) + 60 * np.tile(np.arange(M), len(days)); rows = []
    def G(lab):
        n = REG.BY_LABEL[lab]
        return np.concatenate([st.read(n['code'], 'v', [d], ['MARKET'])[0, 0] for d in days])
    def W(lab):
        n = REG.BY_LABEL[lab]; o = []
        for d in days:
            w = st.words(n['code'], d); o += [w[i] if i >= 0 else '' for i in st.read(n['code'], 'w', [d], ['MARKET'])[0, 0]]
        return o
    def check(names, what, n, bad, detail=''):
        rows.append((','.join(names), what, n, bad, 'NOT_PROVEN' if n == 0 else 'FAIL' if bad else 'PASS', detail))
    for c, (f, den, nn, lag) in C.items():
        x = G(f); den_ = G(den) if den else None; fig = 100 * x / np.where(den_ > 0, den_, np.nan) if den else (np.round(x, 6) if c == 'btc' else x); nv = G(nn) if nn else None; D = G(CP + '%s_d' % c); P = G(CP + '%s_prev' % c)
        fp = np.full(len(fig), np.nan); fp[lag:] = fig[:-lag]
        if a.ref_first:                                  # a store built to compare holds no lag before its grid
            fp[t0 - lag * 60 < a.ref_first] = np.nan
        ok = np.isfinite(fig) & np.isfinite(fp) & (t0 >= t0[0] + lag * 60)
        if nv is not None:
            np_ = np.full(len(fig), np.nan); np_[lag:] = nv[:-lag]
            if a.ref_first:
                np_[t0 - lag * 60 < a.ref_first] = np.nan
            with np.errstate(invalid='ignore'):
                ok &= (nv >= 20) & (np_ >= 20)
            q = G(CP + '%s_n_prev' % c); f2 = t0 >= t0[0] + lag * 60; g = np.isfinite(np_) & np.isfinite(q) & f2; check([CP + '%s_n_prev' % c], 'equals n of this store at the lag', int(g.sum()), int((np_ != q)[g].sum()))
        g = t0 >= t0[0] + lag * 60; check([CP + '%s_prev' % c], 'equals the figure of this store at the lag, exact lookup', int((np.isfinite(fp) & g).sum()), int((np.abs(P - fp) > 1e-7 * np.maximum(1, np.abs(fp)))[np.isfinite(fp) & np.isfinite(P) & g].sum()) + int((np.isfinite(fp) != np.isfinite(P))[g].sum()))
        check([CP + '%s_d' % c], 'equals figure now minus figure at the lag, every minute', int(ok.sum()), int((np.abs(D - (fig - fp)) > 1e-6 * np.maximum(1, np.abs(fig)))[ok].sum()) + int((np.isfinite(D) != ok)[g].sum()))
    idx = range(0, len(t0), 60 * a.every_hours)
    for c, (f, nn, w_min, dec) in R.items():
        x = G(f); nv = G(nn) if nn else None; dx = [float('%.*f' % (dec, y)) if y == y and (nv is None or nv[i] >= 20) else math.nan for i, y in enumerate(x)]; dx = np.array(dx); marks = np.flatnonzero((t0 % 900 == 0) & np.isfinite(dx) & (t0 >= (a.ref_first or 0))); w = max(w_min * 60, 900)
        l = RP + '%s_' % c; p10, p90, pos, nr, fu, lu, val = [G(l + s) for s in ('p10', 'p90', 'position', 'n_ref', 'first_u', 'last_u', 'value')]; why = W(l + 'reason'); bad = {k: 0 for k in ('cut', 'n', 'span', 'pos', 'why')}; m = 0
        for i in idx:
            t = t0[i]; m += 1; earliest = t0[marks[0]] if len(marks) else None
            if earliest is None or t - 30 * 86400 < earliest:
                bad['why'] += why[i] != 'WARMUP'; continue
            g = marks[(t0[marks] >= t - 30 * 86400) & (t0[marks] <= t - w)]; v = sorted(dx[g].tolist()); bad['n'] += len(v) != nr[i]
            if len(g):
                bad['span'] += (t0[g[0]] != fu[i]) + (t0[g[-1]] != lu[i])
            per = 0; edge = None
            for u in t0[g][::-1]:
                if edge is None or edge - u >= w:
                    per += 1; edge = u
            if per < 12:
                bad['why'] += why[i] != 'THIN'; continue
            a10, a90 = v[max(math.ceil(10 * len(v) / 100.0), 1) - 1], v[max(math.ceil(90 * len(v) / 100.0), 1) - 1]; bad['cut'] += (a10 != p10[i]) + (a90 != p90[i])
            if a10 == a90:
                bad['why'] += why[i] != 'COLLAPSED'
            elif dx[i] != dx[i]:
                bad['why'] += why[i] != 'NOVALUE'
            else:
                below = sum(y < dx[i] for y in v); bad['pos'] += abs(100.0 * below / len(v) - pos[i]) > 1e-9; bad['why'] += why[i] != ''
        check([l + 'p10', l + 'p90'], 'cuts from a plain sort of this store at the marks', m, bad['cut']); check([l + 'n_ref'], 'count of past marks', m, bad['n']); check([l + 'first_u', l + 'last_u'], 'first and last mark, inside [t - 30 d, t - W]', m, bad['span']); check([l + 'position'], 'share strictly below, ties not below', m, bad['pos']); check([l + 'reason'], 'word as the rule says', m, bad['why'])
        g = np.isfinite(val); check([l + 'value'], 'the figure at its decimals, under 20 coins empty', int(g.sum()), int((np.abs(val[g] - np.nan_to_num(dx[g])) > 1e-12).sum()) + int((np.isfinite(dx) != g).sum()))
        g = np.isfinite(p10); check([l + 'p10', l + 'p90'], 'p10 <= p90', int(g.sum()), int((p10[g] > p90[g]).sum())); g = np.isfinite(pos); check([l + 'position'], '0 to 100', int(g.sum()), int(((pos[g] < 0) | (pos[g] > 100)).sum()))
    N = [n for n in REG.NAMES if n['family'] == FAM]; os.makedirs(a.out, exist_ok=True)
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
    json.dump({'reader': 'ctxp_meaning_curves_v1', 'checks': len(rows), 'fails': fails, 'names_with_no_check': no}, open(os.path.join(a.out, 'STATUS.json'), 'x'))
    print('MEANING checks %d fails %d names with no check %d' % (len(rows), fails, len(no)))
    return 3 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
