"""pt_l1_cases_v2.py (Live/paper_trading V2_0, L1, REPLAY for STRATEGY, 22 Nov 2026): THE CASE ADAPTER. Writes the decision file of the
one reference rule "enter every signal" (brief: planted data and one reference rule only) from the case homes, plus the unit
reference the referee checks (UNIT_MISMATCH). Read, never computed:
  the case list (ALL_SET_V1.tsv: case_id, coin, start_utc): rows whose start day is not inside the caller window are dropped
      BEFORE any case home is opened (a case of April 2026 or later is never opened);
  per case <cases>/<case_id>/1_run/signals/SIGNALS.tsv, only: case_id, coin, try, signal_utc, unit_pct_at_signal.
Rules (SCOPE 5): a minute label HH:MM is the minute that ENDS at HH:MM:00 UTC, so decision_us = the label's instant; known_at_us =
unit_known_at_us = selection_end_us = decision_us (the signal and its unit are written at that minute's end); side long; a try with signal_utc none, or a unit that is not a number, gives no decision (counted in the receipt).
  python3 -B pt_l1_cases_v2.py --cases DIR --list ALL_SET_V1.tsv --window FIRST LAST --seal-day S --out-decisions D.parquet --out-units U.parquet
(outputs Parquet through pt_l1_decisions_v2.write_decisions and pt_l0_tables_v2)"""
import argparse
import calendar
import math
import os
import sys
import time

from pt_l0_base import US
from pt_l0_tables_v2 import write_table
from pt_l1_decisions_v2 import UNIT_SCHEMA, check_window, write_decisions

TT_COLS = ('case_id', 'coin', 'try', 'signal_utc', 'unit_pct_at_signal')


def _tsv(path):
    with open(path, encoding='utf-8') as f:
        rows = [l.rstrip('\n').split('\t') for l in f if l.strip() and not l.startswith('#')]
    return rows[0], rows[1:]


def label_us(text):
    """'YYYY-MM-DD HH:MM' (a minute label = the minute END) -> us"""
    return calendar.timegm(time.strptime(text[:16], '%Y-%m-%d %H:%M')) * US


def cases_in_window(list_path, window):
    h, rows = _tsv(list_path)
    i, c, s = h.index('case_id'), h.index('coin'), h.index('start_utc')
    keep = []
    for r in rows:
        day = int(r[s][:10].replace('-', ''))
        if window[0] <= day <= window[1]:
            keep.append((r[i], r[c]))
    return keep, len(rows)


def reference_decisions(cases_dir, list_path, window, seal_day):
    """-> (decision rows as dicts of COLS, unit_ref {decision_id: unit text}, receipt counts)"""
    window = check_window(window, seal_day)
    cases, n_list = cases_in_window(list_path, window)
    out, ref, cnt = [], {}, {'list_rows': n_list, 'cases_in_window': len(cases), 'no_table': 0, 'tries': 0, 'no_signal': 0, 'bad_unit': 0}
    for case, coin in cases:
        p = os.path.join(cases_dir, case, '1_run', 'signals', 'SIGNALS.tsv')
        if not os.path.isfile(p):
            cnt['no_table'] += 1; continue
        h, rows = _tsv(p)
        ix = {k: h.index(k) for k in TT_COLS}
        for r in rows:
            cnt['tries'] += 1
            conf, unit = r[ix['signal_utc']], r[ix['unit_pct_at_signal']]
            if conf in ('none', '', 'NA'):
                cnt['no_signal'] += 1; continue
            try:
                u = float(unit)
            except ValueError:
                cnt['bad_unit'] += 1; continue
            if not math.isfinite(u) or u <= 0:
                cnt['bad_unit'] += 1; continue
            t = label_us(conf)
            did = '%s_try%s_conf' % (case, r[ix['try']])
            out.append({'decision_id': did, 'case_id': case, 'coin': r[ix['coin']], 'decision_us': str(t), 'known_at_us': str(t), 'unit_pct': unit,
                        'unit_known_at_us': str(t), 'selection_end_us': str(t), 'side': 'long', 'score': '', 'source': 'enter_every_signal'})
            ref[did] = unit
    out.sort(key=lambda d: (int(d['decision_us']), d['decision_id']))
    return out, ref, cnt


def main(argv):
    ap = argparse.ArgumentParser(prog='pt_l1_cases_v2.py')
    for k in ('cases', 'list', 'out-decisions', 'out-units'):
        ap.add_argument('--' + k, required=True)
    ap.add_argument('--window', nargs=2, type=int, required=True)
    ap.add_argument('--seal-day', type=int, required=True)
    a = ap.parse_args(argv)
    for p in (a.out_decisions, a.out_units):
        if os.path.exists(p):
            print('REFUSED RUN_EXISTS: %s' % p); return 2
    rows, ref, cnt = reference_decisions(a.cases, a.list, a.window, a.seal_day)
    write_decisions(a.out_decisions, rows)
    write_table(a.out_units, UNIT_SCHEMA, [{'decision_id': k, 'unit_pct': float(ref[k])} for k in sorted(ref)])
    print('CASES DONE: %d decisions | %s' % (len(rows), ' '.join('%s %d' % kv for kv in sorted(cnt.items()))))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
