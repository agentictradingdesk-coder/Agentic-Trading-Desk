"""run_mutants_v2.py (Live/paper_trading V2_0, REPLAY, 22 Nov 2026): SCOPE 8 T5, one mutant per guard of V2_0, each must be killed.
Each mutant: a copy of code/ in a temporary folder (TMPDIR) with ONE text replaced (found exactly once), then the referee suites run with
PT_CODE pointing at the copy; killed = at least one suite fails. The unmutated copy must pass first.
  python3 -B run_mutants_v2.py <work folder>      last line: MUTANTS OK: n of n killed | MUTANTS FAILED: ..."""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(HERE), 'code')
SUITES = ('test_referee_fill_v2.py', 'test_referee_plants_v2.py', 'test_referee_hand_v2.py', 'test_referee_null_v2.py', 'test_referee_rpv2a_v2.py', 'test_cases_adapter_v2.py',
          'test_tables_v2.py')
MUTANTS = [
    ('G01 stamp after decision', 'pt_l1_decisions_v2.py', "    if t['known_at_us'] > t['decision_us']:", '    if False:'),
    ('G02 unit after decision', 'pt_l1_decisions_v2.py', "    if t['unit_known_at_us'] > t['decision_us']:", '    if False:'),
    ('G03 selection after decision', 'pt_l1_decisions_v2.py', "    if t['selection_end_us'] > t['decision_us']:", '    if False:'),
    ('G04 decision day in window', 'pt_l1_decisions_v2.py', "    if not window[0] <= day_of_us(t['decision_us']) <= window[1]:", '    if False:'),
    ('G05 window before the seal day', 'pt_l1_decisions_v2.py', '    if l >= s:', '    if False:'),
    ('G06 fill delay (the one fill at t + DELAY_S)', 'pt_l3_units_v2.py', "    f = FV.fill(pv, int(t_d) + int(delay_us), side, 'taker')", "    f = FV.fill(pv, int(t_d), side, 'taker')"),
    ('G28 the fill pinned by sha256 (REPLAY2)', 'pt_l5_referee_v2.py', '    if got != sha256:', '    if False:'),
    ('G07 tie goes against us', 'pt_l3_units_v2.py', '        if hit_stop:', '        if hit_stop and not hit_tgt:'),
    ('G08 hole', 'pt_l3_units_v2.py', '        if te[i] - prev > hole_us:', '        if False:'),
    ('G09 cost', 'pt_l3_units_v2.py', '    return side * (exit_px / fill_px - 1.0) * 100.0 / unit_pct - cost_pct / unit_pct', '    return side * (exit_px / fill_px - 1.0) * 100.0 / unit_pct'),
    ('G10 lag on exits', 'pt_l5_referee_v2.py', "            row.update(exit_te_us=p.te[i], exit_known_us=p.te[i] + c.lag_us)", "            row.update(exit_te_us=p.te[i], exit_known_us=p.te[i])"),
    ('G11 case busy', 'pt_l3_case_v2.py', '        if any(k is None or k > t_us for _, k, _ in tr):', '        if False:'),
    ('G12 case won', 'pt_l3_case_v2.py', '        if any(r in WIN for _, _, r in tr):', '        if False:'),
    ('G13 case two losses', 'pt_l3_case_v2.py', '        if sum(r in FAIL for _, _, r in tr) >= 2:', '        if sum(r in FAIL for _, _, r in tr) >= 3:'),
    ('G14 prefix audit', 'pt_l5_referee_v2.py', '        if part != exp:', '        if False:'),
    ('G15 window before every open', 'pt_l2_research_v2.py', '            if not self.window[0] <= d <= self.window[1]:', '            if False:'),
    ('G16 S1 stamp before as_of', 'pt_l5_engine.py', '        elif ev.known_at_us < ev.as_of_us:', '        elif False:'),
    ('G17 S1 price exit at known time', 'pt_l3_rules.py', 'self._exit(b.known_us, why, b.px)', 'self._exit(b.te_us, why, b.px)'),
    ('G18 NO_FILL known after lag', 'pt_l5_referee_v2.py', "exit_known_us=wait_end + c.lag_us)", "exit_known_us=wait_end)"),
    ('G19 every decision holds its case', 'pt_l5_referee_v2.py', "                    if base['reason'] != 'NOT_LISTED':", "                    if base['fill_te_us'] is not None:"),
    ('G20 receipt bound to the bytes', 'pt_l5_referee_v2.py', "    if rec.get('decisions_sha16') != _file16(decisions):", '    if False:'),
    ('G21 failed audit refused', 'pt_l5_referee_v2.py', "    if rec.get('verdict') != 'PASSED' or rec.get('differences') != 0:", '    if False:'),
    ('G22 unit mismatch', 'pt_l1_decisions_v2.py', '        if ref is None or float(ref) != u:', '        if False:'),
    ('G23 case list window first', 'pt_l1_cases_v2.py', '        if window[0] <= day <= window[1]:', '        if True:'),
    ('G24 receipt needs the provider', 'pt_l5_referee_v2.py', "    if rec.get('provider') != 'CUT_VIEW':", '    if False:'),
    ('G25 provider cuts at the known time', 'pt_l2_research_v2.py', '        last = min(t1_us, self.cut_us - self._lag)', '        last = t1_us'),
    ('G26 table schema checked on read (REPLAY2)', 'pt_l0_tables_v2.py', '    if got != exp:', '    if False:'),
    ('G27 a text decision file refused (REPLAY2)', 'pt_l1_decisions_v2.py', "        raise Refused('BAD_HEADER', '%s: the decision file must be Parquet", "        return [], []  # mutant\n        raise Refused('BAD_HEADER', '%s: the decision file must be Parquet"),
]


def suites_pass(code_dir):
    env = dict(os.environ, PT_CODE=code_dir, PYTHONDONTWRITEBYTECODE='1')
    bad = []
    for s in SUITES:
        r = subprocess.run([sys.executable, '-B', os.path.join(HERE, s)], cwd=HERE, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            bad.append(s)
    return bad


def main(work):
    os.makedirs(work, exist_ok=True)
    base = tempfile.mkdtemp(prefix='mut_base_', dir=work)
    shutil.copytree(CODE, os.path.join(base, 'code'))
    if suites_pass(os.path.join(base, 'code')):
        print('MUTANTS FAILED: the unmutated copy does not pass'); return 3
    killed = 0
    for name, fn, old, new in MUTANTS:
        d = tempfile.mkdtemp(prefix='mut_', dir=work)
        c = os.path.join(d, 'code'); shutil.copytree(CODE, c)
        p = os.path.join(c, fn); s = open(p).read()
        if s.count(old) != 1:
            print('NOT FOUND %s (%d copies of the text)' % (name, s.count(old))); continue
        open(p, 'w').write(s.replace(old, new))
        bad = suites_pass(c)
        killed += bool(bad)
        print('%s %-34s %s' % ('KILLED  ' if bad else 'SURVIVED', name, ', '.join(bad)))
    ok = killed == len(MUTANTS)
    print('MUTANTS %s: %d of %d killed' % ('OK' if ok else 'FAILED', killed, len(MUTANTS)))
    return 0 if ok else 3


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
