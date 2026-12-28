"""Planted tests for add_row, lint and preflight, plus one mutant per guard (TOOL_DESIGN_V3 section 6). Seconds, temp folders only.

Usage: python3 test_scripts.py          (tests on these scripts, then the mutants: each mutant must make a test FAIL)
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LH = 'id\tdate_utc\tseat\ttags\twhat_happened\troot_cause\tcost_hours\trule_now\tcheck_id\tstatus\tevidence\n'
RH = 'id\tutc\tseat\tstep\tscheme\twindow\tfires\twaves\tdays\tresult\tinterval\tverdict\tledger_row\tevidence\n'
AJ = '{"seat":"%s","updated_utc":"2026-01-01T00:00:00Z","read_first":[],"goal":"g","windows":{},"tools":{},"rules":[],"status":"s","handover":{"doing":"d","next":[],"blocked_on":"","files":[]}}'


def run(sd, script, *args):
    return subprocess.run([sys.executable, os.path.join(sd, script), *args], capture_output=True, text=True)


def team(tmp):
    for seat, sub in (('AAA', ''), ('BBB', 'LAB3')):  # BBB sits one level deeper, as real seats do (team/LAB3/...)
        d = os.path.join(tmp, 'RESEARCH', sub, seat)
        os.makedirs(d)
        open(os.path.join(d, 'agent.json'), 'w').write(AJ % seat)
        open(os.path.join(d, f'LESSONS_{seat}_V1.tsv'), 'w').write(LH + f'{seat}1\t2026-01-01T00:00:00Z\t{seat}\tcov\tw\tr\t1\trule {seat}\t\tOPEN\te\n')
        open(os.path.join(d, f'RESULTS_{seat}_V1.tsv'), 'w').write(RH)
    return os.path.join(tmp, 'RESEARCH')


def tests(sd):
    fails = []
    with tempfile.TemporaryDirectory() as tmp:
        root = team(tmp)
        les = os.path.join(root, 'AAA', 'LESSONS_AAA_V1.tsv')
        res = os.path.join(root, 'AAA', 'RESULTS_AAA_V1.tsv')
        base = ['seat=AAA', 'tags=t,scope:general', 'what_happened=w', 'root_cause=r', 'cost_hours=1', 'rule_now=x', 'evidence=e']
        r = run(sd, 'preflight.py', root, '--seat', 'AAA', '--tags', 'cov')
        if 'NO INDEX' not in r.stdout or 'rule AAA' in r.stdout:
            fails.append('preflight with no index must say so and walk nothing without --scan')
        r = run(sd, 'preflight.py', root, '--seat', 'AAA', '--tags', 'cov', '--scan')
        if 'rule AAA' not in r.stdout or 'rule BBB' not in r.stdout:
            fails.append('preflight --scan must find lessons of every seat by scanning')
        open(os.path.join(root, 'LAB3', 'LESSONS_INDEX_V1.tsv'), 'w').write(LH + 'Z9\t2026-01-01T00:00:00Z\tZZZ\tx\tw\tr\t1\trule Z\t\tOPEN\te\n')
        r = run(sd, 'lint.py', root)
        if r.returncode != 0:
            fails.append('clean team (with an old index file lying around) must lint clean: ' + r.stdout)
        r = run(sd, 'add_row.py', les, 'id=F1', 'date_utc=2099-01-01T00:00:00Z', 'check_id=', 'status=OPEN', *base)
        if r.returncode == 0:
            fails.append('typed stamp after the clock must be refused')
        r = run(sd, 'add_row.py', les, 'id=F2', 'date_utc=2026-01-01 00:00', 'check_id=', 'status=OPEN', *base)
        if r.returncode == 0:
            fails.append('non-clock stamp must be refused')
        r = run(sd, 'add_row.py', les, 'id=F3', 'check_id=', 'status=CLOSED', *base)
        if r.returncode == 0:
            fails.append('CLOSED without check_id must be refused')
        r = run(sd, 'add_row.py', les, 'id=AAA1', 'check_id=', 'status=OPEN', *base)
        if r.returncode == 0:
            fails.append('duplicate id must be refused')
        r = run(sd, 'add_row.py', res, 'id=R1', 'seat=AAA', 'step=1', 'scheme=s', 'window=w', 'fires=1', 'waves=1', 'days=1',
                'result=r', 'interval=i', 'verdict=UNSURE (coverage)', 'ledger_row=', 'evidence=e')
        if r.returncode == 0:
            fails.append('verdict outside the list must be refused')
        r = run(sd, 'add_row.py', les, 'id=OK1', 'check_id=', 'status=OPEN', *base)
        if r.returncode != 0 or not any('.pre_' in f for f in os.listdir(os.path.join(root, 'AAA'))):
            fails.append('a good row must be added, with a twin: ' + r.stderr)
        with open(les, 'a') as f:
            f.write('BAD\t2026-01-01T00:00:00Z\tAAA\tx\n')
        r = run(sd, 'lint.py', root)
        if r.returncode == 0 or 'fields' not in r.stdout:
            fails.append('a wrong column count must be flagged')
        r = run(sd, 'lint.py', root, '--seats', 'BBB')
        idx = open(os.path.join(root, 'LESSONS_INDEX_V1.tsv')).read()
        if 'AAA1' not in idx or 'BBB1' not in idx:
            fails.append('index must hold every seat even when --seats narrows the checks (no partial index)')
        if 'Z9' in idx or idx.count('AAA1') != 1:
            fails.append('an old index file must never be read as a seat (no rows counted twice)')
        os.rename(os.path.join(root, 'LAB3', 'BBB', 'LESSONS_BBB_V1.tsv'), os.path.join(tmp, 'moved.tsv'))
        r = run(sd, 'lint.py', root, '--seats', 'AAA')
        if r.returncode != 2 or 'BBB1' not in open(os.path.join(root, 'LESSONS_INDEX_V1.tsv')).read():
            fails.append('lint must refuse to shrink the index when a seat file is missing (partial copy)')
        os.rename(os.path.join(tmp, 'moved.tsv'), os.path.join(root, 'LAB3', 'BBB', 'LESSONS_BBB_V1.tsv'))
        open(os.path.join(root, 'LAB3', 'BBB', 'agent.json'), 'w').write((AJ % 'BBB').replace('2026-01-01T00:00:00Z', '2099-01-01T00:00:00Z'))
        r = run(sd, 'lint.py', root, '--seats', 'BBB')
        if 'after the clock' not in r.stdout:
            fails.append('agent.json stamp after the clock must be flagged')
        r = run(sd, 'preflight.py', root, '--seat', 'AAA', '--tags', 'cov')
        if 'rule AAA' not in r.stdout or 'rule BBB' not in r.stdout:
            fails.append('preflight must show matching lessons from every seat')
    with tempfile.TemporaryDirectory() as tmp:  # repeats and checks
        root = team(tmp)
        les = os.path.join(root, 'AAA', 'LESSONS_AAA_V1.tsv')
        with open(les, 'a') as f:
            f.write('AAA2\t2026-10-23T08:00:00Z\tAAA\tstamps,repeat:AAA1\tw\tr\t1\tx\t\tOPEN\te\n')
            f.write('AAA3\t2026-10-23T08:00:00Z\tAAA\tstamps\tw\tr\t1\tx\tCK1\tCLOSED\te\n')
            f.write('AAA4\t2026-10-23T08:00:00Z\tAAA\tstamps\tw\tr\t1\tx\tCK9\tCLOSED\te\n')
        r = run(sd, 'lint.py', root)
        if 'REPEATS\t2026-W43\t1' not in r.stdout:
            fails.append('a lesson tagged repeat:<id> must be counted in its week')
        ck = os.path.join(root, 'AAA', 'CHECKS_AAA_V1.tsv')
        open(ck, 'w').write('check_id\tlesson_id\tplant_cmd\towner\nCK1\tAAA3\texit 3\tAAA\n')
        r = run(sd, 'checks_run.py', os.path.dirname(root))
        if 'FIRED\tCK1' not in r.stdout or r.returncode != 0:
            fails.append('a check that refuses its plant must read FIRED')
        if 'UNPROVEN\tAAA\tAAA4' not in r.stdout or 'AAA3' in r.stdout.split('UNPROVEN')[-1]:
            fails.append('a CLOSED lesson with no planted test must read UNPROVEN (and only that one)')
        open(ck, 'a').write('CK2\tAAA3\ttrue\tAAA\n')
        r = run(sd, 'checks_run.py', os.path.dirname(root))
        if 'SILENT\tCK2' not in r.stdout or r.returncode == 0:
            fails.append('a check that lets its plant through must read SILENT and fail the run')
    return fails


MUTANTS = [
    ('add_row.py', "    if rec[stamp_col] > now_utc():", "    if False:"),
    ('add_row.py', "    if not STAMP.match(rec[stamp_col]):", "    if False:"),
    ('add_row.py', "rec['status'] == 'CLOSED' and not rec['check_id']", "False"),
    ('add_row.py', "if rec['id'] in {r[0] for r in body}:", "if False:"),
    ('add_row.py', "if kind == 'RESULTS' and rec['verdict'] not in VERDICTS:", "if False:"),
    ('lint.py', "        if len(r) != len(cols):", "        if False:"),
    ('lint.py', "        sink = p if p is not None else []\n        for f in tsvs(d, 'LESSONS'):\n            lessons +=", "        sink = p if p is not None else []\n        for f in (tsvs(d, 'LESSONS') if p is not None else []):\n            lessons +="),
    ('lint.py', "    if STAMP.match(st) and st > now:", "    if False:"),
    ('preflight.py', "recursive=True)", "recursive=False)"),
    ('lint.py', " or os.path.basename(p).startswith('LESSONS_INDEX')", ""),
    ('lint.py', "        if reps and STAMP.match(r['date_utc']):", "        if False:"),
    ('lint.py', "    if os.path.exists(out) and not a.allow_shrink:", "    if False:"),
    ('checks_run.py', "state = 'FIRED' if r.returncode != 0 else 'SILENT'", "state = 'FIRED'"),
    ('checks_run.py', "unproven = [l for l in closed if l['check_id'] not in checks]", "unproven = []"),
]


def main():
    fails = tests(HERE)
    for f in fails:
        print('FAIL', f)
    print(f'TESTS {"PASS" if not fails else "FAIL"} ({len(fails)} failing)')
    killed = 0
    for i, (fn, old, new) in enumerate(MUTANTS, 1):
        with tempfile.TemporaryDirectory() as md:
            for f in os.listdir(HERE):
                if f.endswith('.py'):
                    shutil.copyfile(os.path.join(HERE, f), os.path.join(md, f))  # copyfile: the install is read-only
            src = open(os.path.join(md, fn)).read()
            if old not in src:
                print(f'MUTANT {i} {fn}: pattern not found (update the mutant)')
                continue
            open(os.path.join(md, fn), 'w').write(src.replace(old, new, 1))
            if fn == 'preflight.py':
                os.remove(os.path.join(md, 'lint.py'))  # preflight must find lessons alone when no index exists
                shutil.copyfile(os.path.join(HERE, 'lint.py'), os.path.join(md, 'lint.py'))
            bad = tests(md)
            ok = bool(bad)
            killed += ok
            print(f'MUTANT {i} {fn}: {"KILLED" if ok else "SURVIVED"}')
    print(f'MUTANTS {killed} of {len(MUTANTS)} killed')
    sys.exit(0 if not fails and killed == len(MUTANTS) else 1)


if __name__ == '__main__':
    main()
