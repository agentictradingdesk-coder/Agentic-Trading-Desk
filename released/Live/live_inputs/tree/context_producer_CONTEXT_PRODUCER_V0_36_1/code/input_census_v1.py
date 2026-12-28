#!/usr/bin/env python3
"""input_census_v1.py (CTXPROD, 1 Nov 2026): before any run, what every input of the Context producer holds on every day.
why: PROMPT_BUILDER_CONTEXT_PRODUCER_V1 point 3 ("A folder is not proof of its contents: check each input code on each day, and report
missing days by name before any run") and point 6 (the spread defect), plus the USDC day-wide look-ahead question found reading oi_v2.

Writes (OUT must exist, no file overwritten):
  CENSUS_CODES.tsv   day, code, row, built (1/0), step, finite minutes, reason counts: COUNTS ONLY, on every day
  CENSUS_MISSING.tsv code, days missing by name
  USDC_RULES.tsv     per day the three USDC rules compared: coin-minutes and market minutes where they differ (counts only)
  SPREAD_SCALE.tsv   per month Sep 2025 to Feb 2026 only: the 24 h median of D2.S04 and the ratio (values allowed there by the guards)
  SUMMARY.md, then STATUS.json last
For Mar-Oct 2026 only counts are written, never a value, average or percentile (the owner's research months, 1 Nov 11:59-12:00 Berlin).
Reads through the one reader, lab3.days.Days(root, 'build'), and labcore's known() is not needed here: counts keep v and e apart."""
import argparse, json, os, sys, time
import numpy as np

MKT_CODES = ('C2.S02', 'C2.S02.coverage', 'D2.S04', 'D2.S04.coverage', 'D3.S16', 'D3.S16.coverage')
BTC_CODES = ('C1.S14', 'C1.S18')
COIN_CODES = ('C13.S05', 'C13.S01', 'E2.S02', 'A1.S08', 'A1.S09', 'A1.S10', 'A1.S11')
VALUES_LAST_DAY = 20260228


def day_list(root):
    return sorted(int(n[4:]) for n in os.listdir(root) if n.startswith('day=') and n[4:].isdigit())


def census_code(rd, day, code, row_names, coins):
    """(built, step, v, e): v and e as (rows, steps); not built: (0, '', None, None)"""
    D = str(day)
    try:
        step = rd.step(code, D)
        v = np.asarray(rd.read(code, 'v', [D], row_names)[0], float)
        e = np.asarray(rd.read(code, 'e', [D], row_names)[0])
    except rd_not_built:
        return 0, '', None, None
    return 1, step, v, e


def usdc_rules(A, U, reasons_u, eU):
    """A, U: (coins, 1440) all-contract and USDC values of one side; eU the USDC reason ids. The three rules of 'this coin has a USDC contract':
      day   = any USDC value anywhere in the day (oi_v2 today: it looks at later minutes of the day)
      past  = a USDC value at or before this minute of the day
      word  = the USDC reason at this minute is not NO_FILE (no later minute read)
    -> hole masks of each"""
    fin, fu = np.isfinite(A), np.isfinite(U)
    day = np.isfinite(U).any(1)[:, None]
    past = np.maximum.accumulate(fu, axis=1)
    nofile = [i for i, w in enumerate(reasons_u) if w == 'NO_FILE' or w.startswith('NO_FILE')]
    word = ~np.isin(eU, nofile)
    miss = fin & ~fu
    return miss & day, miss & past, miss & word


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--lab-days', required=True); p.add_argument('--lab3-code', required=True); p.add_argument('--out', required=True)
    p.add_argument('--first', type=int, default=20250901); p.add_argument('--last', type=int, default=20261031)
    a = p.parse_args()
    t0 = time.time()
    sys.path.append(a.lab3_code)
    from lab3 import days as LD
    global rd_not_built
    rd_not_built = LD.NotBuilt
    rd = LD.Days(a.lab_days, 'build')
    for n in ('CENSUS_CODES.tsv', 'CENSUS_MISSING.tsv', 'USDC_RULES.tsv', 'SPREAD_SCALE.tsv', 'ROSTERS.tsv', 'SUMMARY.md', 'STATUS.json'):
        if os.path.exists(os.path.join(a.out, n)):
            print('REFUSED: %s exists' % n); return 2
    days = [d for d in day_list(a.lab_days) if a.first <= d <= a.last]
    miss = {}
    roster_differs = []; rosters = []
    no_base = []
    fc = open(os.path.join(a.out, 'CENSUS_CODES.tsv'), 'x')
    fc.write('day\tcode\trow\tbuilt\tstep\trows\tfinite\tfinite_with_reason\treasons\n')
    fu = open(os.path.join(a.out, 'USDC_RULES.tsv'), 'x')
    fu.write('day\tside\thole_day\thole_past\thole_word\tday_not_past\tday_not_word\tword_not_day\tminutes_market_differs_day_vs_word\tminutes_market_differs_day_vs_past\n')
    hist = []; hdays = []; mon = {}
    finite_with_reason = 0
    for d in days:
        D = str(d)
        try:
            # the roster: the coins of the part holding the mid (BASE to 19 Jul 2026, BASE.C13 from 20 Jul), and the OI and liquidation parts must agree
            cs = [sorted(c for c in rd.index(D, rd.part_of(x, D))['coins'] if c != 'MARKET') for x in ('C13.S05', 'E2.S02', 'A1.S08')]
            if cs[0] != cs[1] or cs[0] != cs[2]:
                roster_differs.append(d)
            coins = cs[0]; rosters.append((d, len(coins), rd.part_of('C13.S05', D)))
        except LD.NotBuilt:
            no_base.append(d); coins = None
        if coins is None:
            for code in MKT_CODES + BTC_CODES + COIN_CODES:
                miss.setdefault(code, []).append(d)
                fc.write('%d\t%s\t\t0\t\t\t\t\t\n' % (d, code))
            continue
        vals = {}
        for code, names in [(c, ['MARKET']) for c in MKT_CODES] + [(c, ['BTC']) for c in BTC_CODES] + [(c, coins) for c in COIN_CODES]:
            built, step, v, e = census_code(rd, d, code, names, coins)
            if not built:
                miss.setdefault(code, []).append(d)
                fc.write('%d\t%s\t%s\t0\t\t\t\t\t\n' % (d, code, names[0] if len(names) == 1 else 'coins'))
                continue
            words = rd.reasons(code, D)
            fin = np.isfinite(v); fr = int((fin & (e != 0)).sum()); finite_with_reason += fr
            ids, n = np.unique(e, return_counts=True)
            txt = ';'.join('%s=%d' % (words[int(i)] if int(i) < len(words) and words[int(i)] else 'none', int(k)) for i, k in zip(ids, n))
            fc.write('%d\t%s\t%s\t1\t%s\t%d\t%d\t%d\t%s\n' % (d, code, names[0] if len(names) == 1 else 'coins', step, v.shape[0], int(fin.sum()), fr, txt))
            vals[code] = (v, e, words)
        if all(c in vals for c in ('A1.S08', 'A1.S09', 'A1.S10', 'A1.S11')):
            anyU = np.isfinite(vals['A1.S10'][0]) | np.isfinite(vals['A1.S11'][0])
            for side, a_, u_ in (('long', 'A1.S08', 'A1.S10'), ('short', 'A1.S09', 'A1.S11')):
                A, U, eU, wU = vals[a_][0], vals[u_][0], vals[u_][1], vals[u_][2]
                hd, hp, hw = usdc_rules(A, U, wU, eU)
                # the producer's day rule is any value on EITHER side (oi_v2), so restate it here
                hd = np.isfinite(A) & ~np.isfinite(U) & anyU.any(1)[:, None]
                fu.write('%d\t%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n' % (d, side, int(hd.sum()), int(hp.sum()), int(hw.sum()), int((hd & ~hp).sum()),
                         int((hd & ~hw).sum()), int((hw & ~hd).sum()), int((hd != hw).any(0).sum()), int((hd != hp).any(0).sum())))
        if d <= VALUES_LAST_DAY and 'D2.S04' in vals:
            x = vals['D2.S04'][0][0]
            hist.append(x); hdays.append(d)
    fc.close(); fu.close()
    # the spread scale, Sep-Feb only (the guards): the 24 h median of D2.S04 and spread_5m / that median, per month
    with open(os.path.join(a.out, 'SPREAD_SCALE.tsv'), 'x') as f:
        f.write('month\tminutes\tspread_min\tspread_p50\tmed24_min\tmed24_p1\tmed24_p50\tmed24_max\tratio_min\tratio_p50\tratio_p99\tratio_max\n')
        if hist:
            s = np.concatenate(hist); N = len(s); med = np.full(N, np.nan); cnt = np.zeros(N, int)
            W = np.lib.stride_tricks.sliding_window_view(np.concatenate([np.full(1439, np.nan), s[:-1]]), 1439)
            for i0 in range(0, N, 4096):
                w = W[i0:i0 + 4096]; c = np.isfinite(w).sum(1); cnt[i0:i0 + len(w)] = c
                ok = c >= 720
                if ok.any():
                    med[i0:i0 + len(w)][ok] = np.nanmedian(w[ok], axis=1)
            W5 = np.lib.stride_tricks.sliding_window_view(np.concatenate([np.full(4, np.nan), s]), 5)
            s5 = np.full(N, np.nan); ok5 = np.isfinite(W5).any(1); s5[ok5] = np.nanmedian(W5[ok5], axis=1)
            with np.errstate(invalid='ignore', divide='ignore'):
                r = np.where(np.isfinite(med) & (med > 0), s5 / med, np.nan)
            months = np.repeat(np.array([d // 100 for d in hdays]), 1440)
            for m in sorted(set(months.tolist())):
                k = months == m; a1, a2, a3 = s[k], med[k], r[k]
                a1 = a1[np.isfinite(a1)]; a2 = a2[np.isfinite(a2)]; a3 = a3[np.isfinite(a3)]
                if not len(a2):
                    f.write('%d\t%d\t\t\t\t\t\t\t\t\t\t\n' % (m, int(k.sum()))); continue
                f.write('%d\t%d\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\n' % (
                    m, int(k.sum()), a1.min(), np.median(a1), a2.min(), np.percentile(a2, 1), np.median(a2), a2.max(), a3.min(), np.median(a3), np.percentile(a3, 99), a3.max()))
    with open(os.path.join(a.out, 'CENSUS_MISSING.tsv'), 'x') as f:
        f.write('code\tn_days_missing\tdays\n')
        for c in MKT_CODES + BTC_CODES + COIN_CODES:
            f.write('%s\t%d\t%s\n' % (c, len(miss.get(c, [])), ','.join(map(str, miss.get(c, [])))))
    with open(os.path.join(a.out, 'ROSTERS.tsv'), 'x') as f:
        f.write('day\troster_n\tpart\n' + ''.join('%d\t%d\t%s\n' % r for r in rosters))
    L = ['# input_census_v1 (CTXPROD)', 'roster differs between the mid, OI and liquidation parts on: %s' % (','.join(map(str, roster_differs)) or 'none'), 'days folders %d (%d..%d)' % (len(days), days[0], days[-1]), 'no BASE index: %s' % (','.join(map(str, no_base)) or 'none'),
         'finite value carrying a reason id, every input, every day: %d' % finite_with_reason, '%.1f s' % (time.time() - t0)]
    L += ['%s missing %d days' % (c, len(miss.get(c, []))) for c in MKT_CODES + BTC_CODES + COIN_CODES]
    with open(os.path.join(a.out, 'SUMMARY.md'), 'x') as f:
        f.write('\n'.join(L) + '\n')
    with open(os.path.join(a.out, 'STATUS.json'), 'x') as f:
        json.dump({'reader': 'input_census_v1', 'days': len(days), 'no_base': no_base, 'finite_with_reason': finite_with_reason, 'seconds': round(time.time() - t0, 1)}, f, indent=1)
    print('\n'.join(L))
    return 0


if __name__ == '__main__':
    sys.exit(main())
