#!/usr/bin/env python3
"""run_mutants_v1.py (Live/live_watch V1.1.3): THE TESTS HAVE TEETH. Each mutant is one planted fault in a copy of code/ (one rule
weakened, one boundary moved, one reader step dropped); the unit tests (tests/test_lw_v1.py) run against the copy and must FAIL.
A mutant whose text is not found in its file is an error (the list went stale), not a pass. Nothing is deleted: every copy stays in
<work>/mutant_<nn>/.
USE: python3 -B tests/run_mutants_v1.py <work folder>     exit 0 = every mutant killed; 1 = a mutant lived or did not apply"""
import os
import shutil
import subprocess
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUTANTS = [   # (file in code/, the text, its mutant, what it breaks)  V1.1: review R1 rules added
    ('lw_l3_rules.py', "return path == root or path.startswith(root + '/')", "return path.startswith(root)", 'whole folder names (lab_days vs lab_days_live)'),
    ('lw_l3_rules.py', "if release and under(path, own + '/' + release):", "if False:", 'own release allowed'),
    ('lw_l3_rules.py', "    for r in s.allow_live:\n", "    for r in []:\n", 'live stores allowed'),
    ('lw_l3_rules.py', "if rest.startswith('current'):", "if rest.startswith('currentX'):", 'own current is RED OWN_CURRENT'),
    ('lw_l3_rules.py', "len(r) > len(best[1])", "len(r) < len(best[1])", 'the longest named root names the reason'),
    ('lw_l3_rules.py', "if area == 'Daily_Build':", "if area == 'Daily_BuildX':", 'Daily_Build named'),
    ('lw_l3_rules.py', "    for r in s.temp_roots:\n", "    for r in []:\n", 'R1 A3: temp folders are NOTE'),
    ('lw_l3_rules.py', "level = 'GREEN' if age <= amber_s else", "level = 'GREEN' if age < amber_s else", 'freshness AMBER bar inclusive'),
    ('lw_l3_rules.py', "'AMBER' if age <= red_s else 'RED'", "'AMBER' if age < red_s else 'RED'", 'freshness RED bar inclusive'),
    ('lw_l3_rules.py', "(table == y2 and hour < due_h)", "(table == y2 and hour <= due_h)", 'band rule: RED from 03:00:00Z'),
    ('lw_l3_rules.py', "if table == y1 or (table == y2 and hour < due_h):", "if table == y1:", 'band rule: the older table before 03:00Z'),
    ('lw_l3_rules.py', "    if table >= today:\n", "    if table > today:\n", 'band rule: a table of today is impossible'),
    ('lw_l3_rules.py', "out.append(finding('NOTE', 'band_table'", "out.append(finding('GREEN', 'band_table'", 'band rule: NOT YET MEASURED is a NOTE'),
    ('lw_l3_rules.py', "if st is not None and now_s - st > status_max_s:", "if False:", 'R1 A4c: an old STATUS line'),
    ('lw_l3_rules.py', "if prev.get('pid') != pid:", "if False:", 'restart: a new pid'),
    ('lw_l3_rules.py', "and runs != prev.get('runs'):", "and False:", 'restart: more launchd runs'),
    ('lw_l3_rules.py', "    if not pid:\n        return finding('RED'", "    if False:\n        return finding('RED'", 'restart: a KeepAlive service without a pid is RED'),
    ('lw_l3_rules.py', "return max([RANK[f['level']] for f in findings] or [0])", "return min([RANK[f['level']] for f in findings] or [0])", 'exit code is the worst level'),
    ('lw_l3_rules.py', "        if key in seen:\n            continue\n", "", 'one finding per distinct path'),
    ('lw_l3_rules.py', "(level, cls, reason), kind, p = max(judged, key=lambda j: WORST[j[0][0]])", "(level, cls, reason), kind, p = judged[0]", 'R1 M1: the worst form counts (a link)'),
    ('lw_l3_rules.py', "if re.fullmatch(release_re, rel) and is_release(rel):", "if is_release(rel):", 'R1 A1: only a release name of the area form'),
    ('lw_l3_rules.py', "if re.fullmatch(release_re, rel) and is_release(rel):", "if re.fullmatch(release_re, rel):", 'R1 A1: a release holds its RELEASE json'),
    ('lw_l3_rules.py', "return any(k == key and label_match(pat, label)", "return any(False and label_match(pat, label)", 'R1 M4: ENV_NOTE values are said'),
    ('lw_l3_rules.py', "if v[0] and not is_band(c, band_codes))", "if v[0])", 'R1 M5: band codes are judged by the table day'),
    ('lw_l3_rules.py', "(b.endswith('.') and code.startswith(b))", "code.startswith(b)", 'R1 M5: a band code name is whole unless it ends with .'),
    ('lw_l3_rules.py', "if l.startswith(prefix) and not any(sv.matches(l) for sv in services)", "if l.startswith(prefix)", 'R1 A10: only unmatched labels'),
    ('lw_l3_rules.py', "if release and current and release != current:", "if release and current:", 'R1 A12: a release other than current'),
    ('lw_l2_readers.py', "if k in ('arguments', 'environment') and", "if k in ('arguments',) and", 'the plist environment is read'),
    ('lw_l2_readers.py', "elif line.startswith('n') and line[1:2] == '/':", "elif line.startswith('n'):", 'lsof: only paths'),
    ('lw_l2_readers.py', "    if lines and lines[-1] != b'':\n        lines = lines[:-1]\n", "", 'tail: a half-written last line is dropped'),
    ('lw_l2_readers.py', "best = v if best is None or v > best else best", "best = v if best is None or v < best else best", 'export: the newest known_at'),
    ('lw_l2_readers.py', "'hour': hours[-1]", "'hour': hours[0]", 'sealed: the newest hour'),
    ('lw_l2_readers.py', "    for line in reversed(lines):\n        if line.startswith('STATUS '):", "    for line in lines:\n        if line.startswith('STATUS '):", 'log: the last STATUS line'),
    ('lw_l2_readers.py', "    if r != w:  ", "    if False:  ", 'R1 M1: the real path is judged too'),
    ('lw_l2_readers.py', "    r = unfirm(os.path.realpath(p), firmlink)", "    r = unfirm(os.path.realpath(w), firmlink)", 'R2-A2: the real path from the text as written'),
    ('lw_l2_readers.py', "            keep(url_path(u.strip(STRIP)))\n", "            pass\n", 'R2-A1: a file: or scheme:/// URL is judged'),
    ('lw_l2_readers.py', "(?:[^\\s,;:]|:(?![/~]))*')", "[^\\s,;]*')", 'R3-A1: a URL ends where the next path of a list starts'),
    ('lw_l2_readers.py', "        glued = p[2:]\n    elif", "        glued = p[p.index('/'):] if '/' in p else ''\n    elif", 'R3-A2: the text glued to a one-letter flag as written'),
    ('lw_l2_readers.py', "    if scheme == 'file':\n", "    if False:\n", 'R2-A1: file://host/a is the absolute /a'),
    ('lw_l2_readers.py', "                p = flag_path(p)\n", "                p = ''\n", 'R2-A1: a path glued to a flag is judged'),
    ('lw_l2_readers.py', "w = unfirm(os.path.normpath(p), firmlink)", "w = unfirm(p, firmlink)", "R1 M1: '..' is taken out before judging"),
    ('lw_l2_readers.py', "if firmlink and (p == firmlink or p.startswith(firmlink + '/')):", "if False:", 'R1 M1: the firmlink prefix is taken off'),
    ('lw_l2_readers.py', "        p = os.path.join(base or '/', p)\n", "        p = '/' + p\n", 'R1 M1: a relative path is joined to its base'),
    ('lw_l2_readers.py', "        tok = URL_IN.sub(' ', tok)\n", "", 'a network URL is not a path'),
    ('lw_l2_readers.py', "if eq and '/' not in head:", "if eq:", "a path holding '=' stays whole"),
    ('lw_l2_readers.py', "or ('/' in p and not p.startswith('//'))", "or False", 'R1 M1: relative pieces are paths'),
    ('lw_l2_readers.py', "                if f[si] == '1':\n", "                if True:\n", 'R1 M5: only stale rows are counted as stale'),
    ('lw_l2_readers.py', "            if k >= since_us:\n", "            if True:\n", 'R1 M5: only the window is counted'),
    ('lw_l2_readers.py', "parts, first = parts[:-1], False", "first = False", 'backwards: a half-written last line is dropped'),
    ('lw_l2_readers.py', "if m and '/' in m.group(2):", "if m:", 'R1 A5: only path pairs of the process env are kept'),
    ('lw_l2_readers.py', "        if left <= 0:\n", "        if False:\n", 'R1 A7: no command once the budget is spent'),
    ('lw_l2_readers.py', "return any(n.startswith('RELEASE_') and n.endswith('.json') for n in os.listdir(d))", "return False", 'R1 A1: a release folder is read'),
    ('lw_l2_readers.py', "                    if is_value(f[vi]):\n", "                    if True:\n", 'a stale value is a stale row with a number'),
    ('lw_l2_readers.py', "        return float(text) == float(text)\n", "        return True\n", 'NaN is no value'),
    ('lw_l3_rules.py', "    if hollow:\n", "    if False:\n", 'stale rows without a value are said, by code and reason'),
    ('lw_l1_settings.py', "        if k not in KEYS:\n", "        if False:\n", 'settings: an unknown key is refused'),
    ('lw_l4_report.py', "if prev_key is None or sha16(key) != prev_key:", "if prev_key is None:", 'R1 A8: a changed non-GREEN set is kept'),
    ('lw_l5_main.py', "    for sf in sorted(set(L2.settings_files(named))):\n", "    for sf in []:\n", 'the settings files the arguments name are read'),
    ('lw_l5_main.py', "    raws += [('launchd arguments', p, cwd) for p in L2.cmdline_paths(args)]\n", "", 'R1 M2: the plist arguments are judged'),
    ('lw_l5_main.py', "    args = info.get('arguments', [])\n", "    if not pid:\n        return\n    args = info.get('arguments', [])\n", 'R1 M3: a service not running is judged from its plist'),
    ('lw_l5_main.py', "        if L3.env_noted(label, k, s.env_note):\n", "        if True:\n", 'R1 M4: environment values are judged'),
    ('lw_l5_main.py', "    env += [('process env', k, v) for k, v in (src.environ(pid, cmd) if pid else [])]\n", "", 'R1 A5: the process environment is judged'),
    ('lw_l5_main.py', "cands = [lab for lab in cands if L2.parse_print(src.launchctl_print('system', lab))]", "cands = cands", 'a system plist that is not loaded is not a service'),
    ('lw_l5_main.py', "findings.append(L3.freshness(fr.name, r.get('mtime'), now_s,", "findings.append(L3.freshness(fr.name, None, now_s,", 'an export holding its header only: the file time'),
    ('lw_l5_main.py', "    if args.from_dir and not (args.out and args.state):\n", "    if False:\n", 'R1 A6: a replay never writes the live STATE'),
    ('lw_l5_main.py', "            if time.monotonic() > deadline:\n", "            if False:\n", 'R1 A7: the run budget names what it did not judge'),
    ('lw_l5_main.py', "    for name, folder in s.stale:\n", "    for name, folder in []:\n", 'R1 M5: the stale rule runs'),
    ('lw_l5_main.py', "    if un:\n", "    if False:\n", 'R1 A10: unwatched labels are said'),
    ('lw_l5_main.py', "    if note:\n", "    if False:\n", 'R1 A12: a release other than current is said'),
    # V1.1.3: deny-list keys are said, not judged; a lane's own output folder (only that lane, only that folder)
    ('lw_l3_rules.py', "    for pat, r, why in s.own_outputs:\n", "    for pat, r, why in []:\n", 'V1.1.3: a lane\'s own output folder is GREEN'),
    ('lw_l3_rules.py', "if label and label_match(pat, label) and under(path, r):", "if under(path, r):", 'V1.1.3: own output only for that lane'),
    ('lw_l3_rules.py', "judged = [(classify_path(p, tool, release, s, label), kind, p)", "judged = [(classify_path(p, tool, release, s), kind, p)", 'V1.1.3: the label reaches the rule'),
    ('lw_l3_rules.py', "re.fullmatch(re.escape(k) + r'(\\[\\d+\\])*', key)", "key.startswith(k)", 'V1.1.3: a deny key is the whole key name'),
    ('lw_l3_rules.py', "return any(t == tool and re.fullmatch(", "return any(True and re.fullmatch(", 'V1.1.3: a deny key only for its tool'),
    ('lw_l5_main.py', "            elif L3.deny_key(svc.tool, key, s.deny_keys):", "            elif False:", 'V1.1.3: the deny list is not judged as reads'),
    ('lw_l5_main.py', "        said += ['deny list %s", "        said += [] and ['deny list %s", 'V1.1.3: the deny list is said (NOTE), not dropped'),
    ('lw_l1_settings.py', " or f[1].rstrip('/') == '' or not f[2].strip():", " or not f[2].strip():", "V1.1.3: an own output is never '/'"),
    ('lw_l1_settings.py', " or f[1].rstrip('/') == '' or not f[2].strip():", " or f[1].rstrip('/') == '':", 'V1.1.3: an own output names its decision'),
    ('lw_l1_settings.py', "if len(f) != 2 or not f[0] or not KEY_NAME.fullmatch(f[1]):", "if len(f) != 2:", 'V1.1.3: a deny entry is tool|key'),
]


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    work = os.path.abspath(argv[0])
    os.makedirs(work, exist_ok=True)
    alive = 0
    for i, (fn, old, new, what) in enumerate(MUTANTS, 1):
        d = os.path.join(work, 'mutant_%02d' % i)
        shutil.copytree(os.path.join(HOME, 'code'), os.path.join(d, 'code'))
        p = os.path.join(d, 'code', fn)
        with open(p, encoding='utf-8') as f:
            text = f.read()
        if text.count(old) != 1:
            print('NOT APPLIED %02d %s: the text is found %d times in %s' % (i, what, text.count(old), fn))
            alive += 1
            continue
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text.replace(old, new))
        os.makedirs(os.path.join(d, 'work'))
        env = dict(os.environ, LW_CODE=os.path.join(d, 'code'), LW_WORK=os.path.join(d, 'work'))
        r = subprocess.run([sys.executable, '-B', '-W', 'ignore', os.path.join(HOME, 'tests', 'test_lw_v1.py')], env=env,
                           capture_output=True, text=True)
        killed = r.returncode != 0
        alive += not killed
        print('%s %02d %s: %s' % ('KILLED' if killed else 'ALIVE ', i, fn, what))
    print('MUTANTS %d of %d killed%s' % (len(MUTANTS) - alive, len(MUTANTS), '' if not alive else ': FAIL'))
    return 0 if not alive else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
