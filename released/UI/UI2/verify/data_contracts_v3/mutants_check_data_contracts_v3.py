#!/usr/bin/env python3
"""mutants_check_data_contracts_v3.py (UI2 V2.31, UI seat, 1 Nov 2026; v2's 19 + 2 for wait_for): planted bugs in check_data_contracts_v3.py;
each must make test_check_data_contracts_v3.py fail; the real checker passes. USE: python3 -B mutants_check_data_contracts_v3.py <checker> <test> <work>"""
import os, subprocess, sys
M = [
 ('every key of * not walked', "            for kk, vv in items:\n                go(vv, i + 1,", "            for kk, vv in list(items)[:1]:\n                go(vv, i + 1,"),
 ('receipt sha16 not compared', "if os.path.isfile(df) and get(r, rc['sha16_key']) != sha16(df):", "if False:"),
 ('a late day passes', "        if due and due[-1] in miss:", "        if False:"),
 ('a gap passes', "        R.add('FAIL' if gaps else 'PASS', s, 'no missing day", "        R.add('PASS', s, 'no missing day"),
 ('due hours ignored', "    t = now - hours * 3600.0", "    t = now"),
 ('late severity ignored', "            R.add('WARN' if h else D.get('late', 'FAIL'), s, 'day %s' % due[-1],", "            R.add('WARN' if h else 'FAIL', s, 'day %s' % due[-1],"),
 ('the receipt count not compared', "                if n is None or str(n) != str(rr.get(key)):", "                if n is None:"),
 ('a missing marker passes', "            ok = bool(mr) and os.path.isfile(mp)", "            ok = True"),
 ('any different file passes', "            ok = ha == hb or (known is not None and [ha, hb] == list(known))", "            ok = True"),
 ('a header difference passes', "        if head != list(j['header']):", "        if False:"),
 ('a repeated id passes', "            if dup:", "            if False:"),
 ('inactive skipped silently as FAIL', "        R.add('PASS', s, 'not active yet', c.get('active_note', ''))", "        R.add('FAIL', s, 'not active yet', c.get('active_note', ''))"),
 ('a held day fails', "            R.add('WARN' if h else D.get('late', 'FAIL'), s, 'day %s' % due[-1],", "            R.add(D.get('late', 'FAIL'), s, 'day %s' % due[-1],"),
 ('held forever (the upstream ignored)', "            return None if (ur and os.path.isfile(up)) else", "            return 'x' if (ur and os.path.isfile(up)) else"),
 ('a relative setting not read from the home', "        at = lambda v: v if os.path.isabs(v) else os.path.join(home, v)", "        at = lambda v: v"),
 ('a missing required path only warns', "for word, key in (('FAIL', 'require'), ('WARN', 'expect')):", "for word, key in (('WARN', 'require'), ('WARN', 'expect')):"),
 ('a part without index passes', "noix = [n for n in subs if not os.path.isfile(os.path.join(folder, n, pt.get('index', 'index.json')))]", "noix = []"),
 ('a part set aside counted', "                    and not any(x in n for x in pt.get('ignore', []))]", "                    ]"),
 ('state file age not checked', "R.add('PASS' if age <= j['max_age_s'] else 'FAIL', s, '%s age %.0f s' % (j['file'], age)", "R.add('PASS', s, '%s age %.0f s' % (j['file'], age)"),
 ('a FAIL returns 0', "    return 1 if R.n['FAIL'] else 0", "    return 0"),
 ('the owner not required', "        if not c.get('store') or not c.get('owner'):", "        if not c.get('store'):"),
]
def main():
    chk, test, work = sys.argv[1:4]; os.makedirs(work, exist_ok=True); base = open(chk).read(); alive = 0
    for i, (name, a, b) in enumerate(M):
        if base.count(a) != 1:
            print('STOP mutant %r: its line is found %d times' % (name, base.count(a))); return 2
        p = os.path.join(work, 'mutant_%02d.py' % i); open(p, 'w').write(base.replace(a, b))
        caught = subprocess.run([sys.executable, '-B', test, p, os.path.join(work, 't%02d' % i)], capture_output=True).returncode != 0
        alive += not caught; print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([sys.executable, '-B', test, chk, os.path.join(work, 'ctl')], capture_output=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real checker) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1
if __name__ == '__main__':
    sys.exit(main())
