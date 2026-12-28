#!/usr/bin/env python3
"""day_complete_v26.py (HCK2 for the JUDGE, 7 Oct 2026; PAPER F258) = code/day_complete_v25.py (0d6feba31d483667), imported whole and checked
by its sha16 (another file stops the run), plus ONLY two changes, both the check reading the in-force cards it did not read (the triage of
job 8724's close of 20260720_r6, registers/DAY_COMPLETE_20260720_V1_r14.tsv 4e829c7fc79ebde1: 740 + 260 COVERAGE A5 rows of the check):
  (L) THE OWN CLOCK OF AN ABOVE PRODUCER. A producer outside the catalogue whose forms the check holds (v17 FORMS_CARD), whose in-force card
      gives the own clock (names step_s) and whose in-force settings file has a step_s column (today LEVELS: CARD_LEVELS_V14.md rule 29,
      SETTINGS_LEVELS_V6.tsv: A1.S01 and A1.S02 every 5 s, A1.S03, A1.S04 and A1.S07 every 30 s): a name that is such a setting, or a setting
      with its variant after a dot (A1.S01.few_off), is checked as v24 checks a catalogue name of that step (STEP_<s>S: every row on its
      step, 86,400 / s a coin; then its minute ends as MINUTE), unless it is laid out as DAY (a cut or count row of the setting, one a
      coin at 00:00, CARD_LEVELS_V14 line 51: 'the cut and count rows'). Every other name of it is v25's, line for line.
  (S) A VARIANT ON ANOTHER FIRE LIST BY ITS CARD. SIDE's '<setting>.replay_off' (the replayed triggers FIRES_<D>.tsv) and
      '<setting>.all_modes_off' (every mode, not only EXHAUSTION), CARD_SIDE_V5.md line 72: their rows are not the day's CUSUM list, so
      their COVERAGE A5 (rows against the list's fires) and STAMPS B6 (fire ids not in the day's lists) are NOTEs quoting that line.
Every other rule and check is v25's (and so v24's, v23's, ...), line for line.
USE: every mode of v25; --selftest (v25's, then L and S on planted cases).
"""
import sys, os, hashlib, importlib.util, collections


def _sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def _first(cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]


HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v25.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
V25_FILE, V25_SHA16 = os.path.join(CODE, 'day_complete_v25.py'), '8f3ae257c5a62800'


def _load(name, path, want):
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V25 = _load('day_complete_v25', V25_FILE, V25_SHA16)          # v25 loads v24 (and so v23 ... v17), each by sha16
V24, V23, V22, V21, V20, V17 = V25.V24, V25.V23, V25.V22, V25.V21, V25.V20, V25.V17


# ---------------------------------------------------------------- (L) the own clock of an above producer
_CLOCKS = {}; _LAST = []


def above_clock(P):
    """({setting: step_s below 60}, words) of producer P's in-force row when its card gives the own clock, else ({}, words)"""
    if P not in _CLOCKS:
        if not _LAST:
            _LAST.append(V24.in_force(os.path.join(V24.REG, 'PRODUCER_EDITIONS.tsv')))
        r = _LAST[0].get(P)
        ck, why = V24.clock_of(r, V24.REG) if r is not None else ({}, 'no row in the register')
        _CLOCKS[P] = ({k: v for k, v in ck.items() if 0 < v < 60 and 86400 % v == 0}, why)
    return _CLOCKS[P]


def step_setting(ck, name):
    best = None
    for k in ck:
        if (name == k or name.startswith(k + '.')) and (best is None or len(k) > len(best)):
            best = k
    return best


# ---------------------------------------------------------------- (S) a variant on another fire list by its card
OTHER_LIST = {'SIDE': (('.replay_off', '.all_modes_off'), 'CARD_SIDE_V5.md 54e750f25df2cfd3 line 72: "- Beside, switched off: V-REPLAY '
                       '(\'<setting>.replay_off\': the replayed triggers instead of the engine\'s) and V-ALLMODES (\'<setting>.all_modes_off\': '
                       'every mode, not only EXHAUSTION), for the four settings."')}


def other_list(out, P, n0):
    if P not in OTHER_LIST:
        return out
    suf, why = OTHER_LIST[P]; find = out['find']
    for i in range(n0, len(find)):
        x = find[i]
        if x[2] == P and x[7] == 'FAULT' and x[3].endswith(suf) and (x[0], x[1]) in (('COVERAGE', 'A5'), ('STAMPS', 'B6')):
            find[i] = tuple(x[:5]) + (x[5] + ' (a variant on another fire list than the day\'s CUSUM list, by its card)', why + ' || ' + x[6], 'NOTE')
            if x[0] == 'COVERAGE':
                out['gaps'] -= 1
            else:
                out['stamp_faults'] -= 1
    return out


_GRID25 = V17.check_grid      # v24's check_grid (the grid form), over v17's


def check_grid(out, by, P, ctx, cat):
    n0 = len(out['find'])
    if P not in cat and P in V17.FORMS_CARD and P not in V17.ONE_NAME_BOTH:
        ck, why = above_clock(P)
        if ck:
            rows = {}
            for name in by:
                k = step_setting(ck, name)
                if k and V17.name_form(by[name]) != 'DAY':      # a cut or count row of the setting (one a coin at 00:00): v17's DAY
                    rows[name] = {'step_s': str(ck[k]), 'step_source': '%s (setting %s)' % (why, k), 'scope': ''}
            if rows:
                cat = dict(cat); cat[P] = rows
    return other_list(_GRID25(out, by, P, ctx, cat), P, n0)


V17.check_grid = check_grid
V20.__file__ = os.path.abspath(__file__)      # the registers, report and board name the file that runs: this one


# ---------------------------------------------------------------- the self-test of (L) and (S)
def ls_selftest():
    D = '20260720'; d0 = V17.d0_us(D); L = []; ok = True
    ctx = {'D': D, 'roster': ['BTC', 'ETH'], 'fires': [], 'positions': [], 'editions': {}, 'holes': []}
    full5 = list(range(0, 86400, 5)); mins = list(range(0, 86400, 60))
    saved = _CLOCKS.get('LEVELS'); _CLOCKS['LEVELS'] = ({'A1.S01': 5, 'A1.S03': 30}, 'test card (own clock)')
    cases = [('LEVELS A1.S01 every 5 s step', 'A1.S01', {'BTC': full5, 'ETH': full5}, set()),
             ('LEVELS A1.S01.w7_off, a variant, every 5 s step', 'A1.S01.w7_off', {'BTC': full5, 'ETH': full5}, set()),
             ('LEVELS A1.S01.few_off, one step missing on BTC', 'A1.S01.few_off', {'BTC': full5[1:], 'ETH': full5}, {('A3', 'BTC')}),
             ('LEVELS A1.S03 laid out at the minute ends only', 'A1.S03', {'BTC': mins, 'ETH': mins}, {('F', '')}),
             ('LEVELS A1.S01.c1, a cut row a coin at 00:00: v17 DAY', 'A1.S01.c1', {'BTC': [0], 'ETH': [0]}, set()),
             ('LEVELS E1.x, no clock: v17 MINUTE', 'E1.x', {'BTC': mins, 'ETH': mins}, set()),
             ('LEVELS A1.S010, not A1.S01 (no dot): v17 MINUTE', 'A1.S010', {'BTC': mins, 'ETH': mins}, set())]
    try:
        for what, name, rows, want in cases:
            out = {'find': [], 'gaps': 0, 'stamp_faults': 0, 'forms': collections.Counter(), 'event_rows': 0, 'fid_rows': 0, 'fid_bad': 0,
                   'stats': {}, 'mid': {}, 'marks': {}}
            by = {name: {c: V24._g(d0, secs) for c, secs in rows.items()}}
            for g in by[name].values():
                g['gridk'] = sorted(set(t // 60 for t in rows[next(iter(rows))] if t % 60 == 0))[:5] if g['ng'] <= 4 else None     # the scan's kseen
            check_grid(out, by, 'LEVELS', ctx, {})
            got = set((x[1], x[4]) for x in out['find'] if x[7] == 'FAULT'); good = got == want; ok = ok and good
            L.append('L %s: %s (faults %s)' % ('PASS' if good else 'FAIL', what, sorted(got) or 'none'))
    finally:
        if saved is None:
            _CLOCKS.pop('LEVELS', None)
        else:
            _CLOCKS['LEVELS'] = saved
    out = {'find': [('COVERAGE', 'A5', 'SIDE', 'S01.replay_off', 'BTC', 'rows 6, fires of the coin 2', '', 'FAULT'),
                    ('STAMPS', 'B6', 'SIDE', 'S01.all_modes_off', '', '9 fire ids not in the day\'s lists', 'x', 'FAULT'),
                    ('COVERAGE', 'A5', 'SIDE', 'S01', 'BTC', 'rows 3, fires of the coin 2', '', 'FAULT'),
                    ('COVERAGE', 'A5', 'Y1', 'S01.replay_off', 'BTC', 'rows 3, fires of the coin 2', '', 'FAULT')],
           'gaps': 3, 'stamp_faults': 1}
    other_list(out, 'SIDE', 0); other_list(out, 'Y1', 0)
    got = [x[7] for x in out['find']]; good = got == ['NOTE', 'NOTE', 'FAULT', 'FAULT'] and out['gaps'] == 2 and out['stamp_faults'] == 0
    ok = ok and good
    L.append('S %s: SIDE .replay_off and .all_modes_off NOTE, SIDE S01 and another producer FAULT, counters %d gaps %d stamps (%s)' % (
        'PASS' if good else 'FAIL', out['gaps'], out['stamp_faults'], got))
    L.append('L+S SELFTEST %s: %d cases' % ('PASS' if ok else 'FAIL', len(cases) + 1)); print('\n'.join(L)); return ok


def main():
    if '--selftest' in sys.argv:
        a = V25.main() == 0; b = ls_selftest()
        print('V26 SELFTEST %s (v25 %s, v26 L+S %s)' % tuple(('PASS' if x else 'FAIL') for x in (a and b, a, b)))
        return 0 if a and b else 1
    if '--ls-selftest' in sys.argv:
        return 0 if ls_selftest() else 1
    print('V26 own clocks: %s' % ' '.join('%s %s' % (P, ','.join('%s=%ds' % kv for kv in sorted(above_clock(P)[0].items())))
                                           for P in sorted(V17.FORMS_CARD) if above_clock(P)[0]))
    return V25.main()


if __name__ == '__main__':
    sys.exit(main())
