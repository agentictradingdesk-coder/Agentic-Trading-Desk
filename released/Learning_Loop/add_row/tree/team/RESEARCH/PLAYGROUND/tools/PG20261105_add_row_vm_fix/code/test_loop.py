"""Planted tests for the loop v2 scripts, plus mutants: each must make a test FAIL. Seconds, temp folder.
Usage: python3 test_loop.py
"""
import hashlib, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
import json
from common import TRIED_COLS, PROMPT_COLS
ROSTER = ['0_LOOP', '1_IDEAS', '2_ALARMS', '7_TOOLS']


def cfg(proc, **k):
    c = {'roster': ['2_ALARMS'], 'tools_process': '7_TOOLS', 'ledger': '', 'ledger_id_col': 'ask_id', 'ledger_from': '20261101'}
    c.update(k)
    json.dump(c, open(os.path.join(proc, 'LOOP.json'), 'w'))  # noqa: E402


def run(sd, s, *a):
    return subprocess.run([sys.executable, os.path.join(sd, s), *a], capture_output=True, text=True)


def good(**k):
    r = {c: 'none' for c in TRIED_COLS}
    r.update(id='T1', process='2_ALARMS', seat='X', run='R', what_tried='w', thought_file='thoughts/T1.md', expected='e', actual='a', verdict='WORKED', fail_layer='NONE',
             minutes_active='5', minutes_waiting='unknown', minutes_blocked='0', closest_existing='c', tools_used='t@abc', receipts='r')
    r.pop('utc')
    r.update(k)
    return [f'{c}={v}' for c, v in r.items()]


def tests(sd):
    fails = []
    with tempfile.TemporaryDirectory() as t:
        d = os.path.join(t, 'PROCESS', '2_ALARMS')
        os.makedirs(os.path.join(d, 'thoughts'))
        open(os.path.join(d, 'thoughts', 'T1.md'), 'w').write('x')
        open(os.path.join(d, 'STAGES.tsv'), 'w').write('stage\tquestion\nGRADE\tq\n')
        f = os.path.join(d, 'TRIED_ALARMS_V1.tsv')

        def must(name, code, *args):
            r = run(sd, 'add_row.py', f, *args)
            if (r.returncode == 0) != (code == 0):
                fails.append(f'{name}: exit {r.returncode} {r.stderr[:80]}')
        must('blank field', 1, *good(what_tried=' '))
        must('bad verdict', 1, *good(verdict='PASS'))
        must('no thought file', 1, *good(thought_file='thoughts/none.md'))
        open(os.path.join(d, 'thoughts', 'E.md'), 'w').close()
        must('empty thought file', 1, *good(thought_file='thoughts/E.md'))
        must('failed no layer', 1, *good(verdict='FAILED', failed_stage='GRADE', why='w'))
        must('failed no why', 1, *good(verdict='FAILED', failed_stage='GRADE', fail_layer='RULE', why='none'))
        must('failed bad stage', 1, *good(verdict='FAILED', failed_stage='NOPE', fail_layer='RULE', why='w'))
        must('invalid blames premise', 1, *good(verdict='INVALID_TEST', failed_stage='GRADE', fail_layer='PREMISE', why='w'))
        must('months no ledger', 1, *good(months_read='202509'))
        must('prompt no fix', 1, *good(verdict='FAILED', failed_stage='GRADE', fail_layer='PROMPT', why='w'))
        must('minutes word', 1, *good(minutes_active='soon'))
        must('planned read months', 1, *good(verdict='PLANNED', months_read='202509', ledger_row='A'))
        dz = os.path.join(t, 'design.md')
        open(dz, 'w').write('The rule:\nevery metric at its\nresearch cadence, never slower.\n')
        must('tools no quote', 1, *good(id='Z1', process='7_TOOLS'))
        must('tools no file', 1, *good(id='Z2', process='7_TOOLS', closest_existing='design=/nonexistent/x; rule="every metric at its research cadence"'))
        must('tools wrong words', 1, *good(id='Z3', process='7_TOOLS', closest_existing=f'design={dz}; rule="every metric in five minute batches"'))
        must('tools real quote', 0, *good(id='Z4', process='7_TOOLS', closest_existing=f'design={dz}; rule="every metric at its research cadence"'))
        must('playground row with blanks still written', 0, *good(id='PG1', what_tried=' ', playground_ref='tools/x'))
        must('playground row that read outcomes is a trial: refused', 1, *good(id='PG2', what_tried=' ', playground_ref='tools/x', months_read='202509'))
        must('good row', 0, *good())
        must('used id', 1, *good())
        must('good failure', 0, *good(id='T2', verdict='FAILED', failed_stage='GRADE', fail_layer='RULE', why='w', months_read='202509', ledger_row='ASK1'))
        pr = os.path.join(t, 'PROCESS', 'PROMPTS')
        os.makedirs(pr)
        open(os.path.join(pr, 'a_V1.md'), 'w').write('hello')
        sha = hashlib.sha256(b'hello').hexdigest()[:16]
        rec = dict.fromkeys(PROMPT_COLS, 'x')
        rec.pop('utc')
        rec.update(file='a_V1.md', sha16=sha, status='CURRENT', eval_ref='none', id='P1', prompt='a')
        reg = os.path.join(pr, 'PROMPTS_V1.tsv')
        if run(sd, 'add_row.py', reg, *[f'{k}={v}' for k, v in rec.items()]).returncode == 0:
            fails.append('CURRENT with no test accepted')
        rec['eval_ref'] = 'E1'
        run(sd, 'add_row.py', reg, *[f'{k}={v}' for k, v in rec.items()])
        proc = os.path.join(t, 'PROCESS')
        cfg(proc)
        if 'LESSONS_ALARMS_V1.tsv missing' not in run(sd, 'loop_check.py', proc).stdout:
            fails.append('missing register not caught')
        for n, cols in (('LESSONS', 'id'), ('GAPS', 'id'), ('CHANGES', 'id')):
            open(os.path.join(d, f'{n}_ALARMS_V1.tsv'), 'w').write(cols + '\n')
        open(os.path.join(d, 'START_HERE.md'), 'w').write('x')
        if run(sd, 'loop_check.py', proc).returncode != 0:
            fails.append('clean folder refused')
        served = os.path.join(t, 'served.md')
        open(served, 'w').write('hello')
        cfg(proc, served_prompts={'a': served})
        if run(sd, 'loop_check.py', proc).returncode != 0:
            fails.append('served prompt equal to CURRENT refused')
        open(served, 'w').write('changed')
        if 'not the CURRENT registered version' not in run(sd, 'loop_check.py', proc).stdout:
            fails.append('served prompt that changed was not caught')
        cfg(proc)
        rec2 = dict(rec, id='P2', version='V2', status='CURRENT')
        run(sd, 'add_row.py', reg, *[f'{k}={v}' for k, v in rec2.items()])
        if run(sd, 'loop_check.py', proc).returncode == 0:
            fails.append('two CURRENT versions accepted')
        run(sd, 'add_row.py', reg, *[f'{k}={v}' for k, v in dict(rec, id='P3', status='RETIRED').items()])
        if run(sd, 'loop_check.py', proc).returncode != 0:
            fails.append('a later RETIRED row did not end the old CURRENT')
        open(os.path.join(pr, 'a_V1.md'), 'w').write('edited')
        if run(sd, 'loop_check.py', proc).returncode == 0:
            fails.append('edited prompt not caught')
        open(os.path.join(pr, 'a_V1.md'), 'w').write('hello')
        keep = open(f).read()
        bad = keep.rstrip('\n').split('\n')[-1].split('\t')
        bad[0], bad[9] = 'HAND1', 'PLAN_ONLY'
        open(f, 'a').write('\t'.join(bad) + '\n')
        if 'not a row add_row would accept' not in run(sd, 'loop_check.py', proc).stdout:
            fails.append('hand-written row with a bad verdict not caught')
        fix = keep.rstrip('\n').split('\n')[-1].split('\t')
        fix[0], fix[5] = 'HAND1_FIX', 'replaces HAND1: same try, written with add_row'
        open(f, 'a').write('\t'.join(fix) + '\n')
        if 'HAND1:' in run(sd, 'loop_check.py', proc).stdout:
            fails.append('corrected row did not clear the old one')
        fix[0], fix[5] = 'HAND2', 'x'
        open(f, 'a').write('\t'.join(bad).replace('HAND1', 'HAND2') + '\n' + '\t'.join(fix).replace('HAND2', 'HAND2_C1', 1) + '\n')
        if 'HAND2:' in run(sd, 'loop_check.py', proc).stdout:
            fails.append('a _C1 row did not clear the old one')
        open(f, 'w').write(keep)
        open(f, 'a').write('SHORT\trow\n')
        if 'fields, want' not in run(sd, 'loop_check.py', proc).stdout:
            fails.append('malformed TRIED row not caught')
        open(f, 'w').write(keep)
        keep = open(reg).read()
        open(reg, 'w').write('invalid\nignored\n')
        if 'wrong header' not in run(sd, 'loop_check.py', proc).stdout:
            fails.append('bad PROMPTS header not caught')
        open(reg, 'w').write(keep)
        th = os.path.join(d, 'thoughts', 'T1.md')
        open(th, 'w').close()
        if 'missing or empty' not in run(sd, 'loop_check.py', proc).stdout:
            fails.append('empty thought file not caught')
        open(th, 'w').write('x')
        led = os.path.join(t, 'led.tsv')
        open(led, 'w').write('# c\ntry_utc\task_id\n20261102T000000Z\tASK1\n20261102T000002Z\tASK\n20261102T000001Z\tASK2\n20251101T000000Z\tOLD\n')
        o = run(sd, 'loop_check.py', proc, '--ledger', led, '--since', '20261101')
        if o.returncode == 0 or 'ASK2' not in o.stdout or 'OLD' in o.stdout or 'row: ASK\n' not in o.stdout or 'row: ASK1' in o.stdout:
            fails.append('ledger gap not caught right: ' + o.stdout[:200])
        cfg(proc, ledger=led)
        pg = os.path.join(t, 'PG')
        os.makedirs(pg)
        open(os.path.join(pg, 'INDEX.tsv'), 'w').write('id\tclosest_released\twhy_not_it\tpath\nA\tc\tw\t.\n')
        if 'SCOPED' not in run(sd, 'loop_check.py', proc, '--ledger', led, '--since', '20261103').stdout:
            fails.append('moved start not labelled SCOPED')
        if run(sd, 'loop_check.py', proc, '--accept', '--playground', pg).returncode == 0:
            fails.append('--accept passed with an unlogged try')
        for name in ROSTER:
            short = name.split('_', 1)[-1]
            o2 = os.path.join(proc, name)
            os.makedirs(o2, exist_ok=True)
            open(os.path.join(o2, 'START_HERE.md'), 'w').write('x')
            open(os.path.join(o2, 'STAGES.tsv'), 'w').write('stage\n')
            for n, cols in (('TRIED', TRIED_COLS), ('LESSONS', ['id']), ('GAPS', ['id']), ('CHANGES', ['id'])):
                g = os.path.join(o2, f'{n}_{short}_V1.tsv')
                if not os.path.exists(g):
                    open(g, 'w').write('\t'.join(cols) + '\n')
        if run(sd, 'loop_check.py', proc, '--accept', '--playground', pg, '--since', '20261103').returncode == 0:
            fails.append('--accept took --since')
        if run(sd, 'loop_check.py', proc, '--accept', '--playground', pg, '--ledger', led).returncode == 0:
            fails.append('--accept took --ledger')
        clean = os.path.join(t, 'clean.tsv')
        open(clean, 'w').write('try_utc\task_id\tkind\n20261102T000000Z\tASK1\tRESULT\n20261102T000003Z\tREG9\tPREREG\n')
        cfg(proc, roster=ROSTER, ledger=clean, ledger_result_col='kind', ledger_result_value='RESULT')
        o = run(sd, 'loop_check.py', proc, '--accept', '--playground', pg)
        if o.returncode != 0 or 'FULL_PASS' not in o.stdout:
            fails.append('full clean set not passed (a registration needs no row): ' + o.stdout[-200:])
        if run(sd, 'loop_check.py', proc, '--try', 'ASK1').returncode != 0:
            fails.append('--try missed a logged trial')
        if run(sd, 'loop_check.py', proc, '--try', 'ASK9').returncode == 0:
            fails.append('--try passed an unlogged trial')
        if run(sd, 'loop_check.py', proc, '--edition', 'NOPE_V9').returncode == 0:
            fails.append('--edition passed with no tools row')
        if run(sd, 'add_row.py', f, *good(id='T7', months_read='202509', ledger_row='REG9')).returncode == 0:
            fails.append('add_row took a registration id for a result')
        if run(sd, 'add_row.py', f, *good(id='T8', months_read='202509', ledger_row='ASK1')).returncode != 0:
            fails.append('add_row refused a real result id')
        open(os.path.join(d, 'STAGES.tsv'), 'w').write('stage\tquestion\nGRADE\tq\n')
        if run(sd, 'add_row.py', f, *good(id='T10', months_read='202509', ledger_row='UNREGISTERED')).returncode == 0:
            fails.append('UNREGISTERED accepted as a good result')
        if run(sd, 'add_row.py', f, *good(id='T11', months_read='202509', ledger_row='UNREGISTERED', verdict='INVALID_TEST', fail_layer='PROCESS', failed_stage='GRADE', why='no prereg')).returncode != 0:
            fails.append('UNREGISTERED refused as an invalid test: ' + run(sd, 'add_row.py', f, *good(id='T12', months_read='202509', ledger_row='UNREGISTERED', verdict='INVALID_TEST', fail_layer='PROCESS', failed_stage='GRADE', why='no prereg')).stderr[-150:])
        if run(sd, 'add_row.py', f, *good(id='T9', process='9_NOPE')).returncode == 0:
            fails.append('add_row took a process outside the roster')
        cfg(proc, roster=ROSTER, ledger=clean, ledger_result_col='kind', ledger_result_value='RESULT')
        lz = os.path.join(d, 'LESSONS_ALARMS_V1.tsv')
        open(lz, 'w').write('\t'.join(['id', 'date_utc', 'seat', 'tags', 'what_happened', 'root_cause', 'cost_hours', 'rule_now', 'check_id', 'status', 'evidence']) + '\n')
        lrow = ['id=L1', 'seat=X', 'what_happened=w', 'root_cause=r', 'cost_hours=1', 'rule_now=x', 'check_id=', 'status=OPEN', 'evidence=e']
        if run(sd, 'add_row.py', lz, 'tags=t', *lrow).returncode == 0:
            fails.append('lesson with no scope accepted')
        if run(sd, 'add_row.py', lz, 'tags=t,scope:general', *lrow).returncode != 0:
            fails.append('lesson with scope refused')
        open(clean, 'w').write('try_utc\task_id\tkind\n')
        if run(sd, 'loop_check.py', proc, '--accept', '--playground', pg).returncode == 0:
            fails.append('empty ledger accepted')
        cfg(proc, roster=[])
        if run(sd, 'loop_check.py', proc, '--accept', '--playground', pg).returncode == 0:
            fails.append('empty roster accepted')
        os.remove(os.path.join(proc, 'LOOP.json'))
        if run(sd, 'loop_check.py', proc, '--accept', '--playground', pg).returncode == 0:
            fails.append('no LOOP.json accepted')
        cfg(proc, roster=ROSTER)
        nl = os.path.join(t, 'newloop')
        if run(sd, 'loop_init.py', nl, '--roster', '1_A,2_B', '--tools-process', '9_TOOLS').returncode != 0 or not os.path.isfile(os.path.join(nl, '9_TOOLS', 'TRIED_TOOLS_V1.tsv')):
            fails.append('loop_init did not build the folders')
        if run(sd, 'loop_init.py', nl, '--roster', '1_A').returncode == 0:
            fails.append('loop_init overwrote a loop')
        if run(sd, 'loop_check.py', nl).returncode != 0:
            fails.append('a fresh loop_init loop does not pass its own check')
        open(os.path.join(pg, 'INDEX.tsv'), 'w').write('id\tclosest_released\twhy_not_it\tpath\nA\t\t\t.\n')
        if run(sd, 'loop_check.py', proc, '--playground', pg).returncode == 0:
            fails.append('playground row without closest thing accepted')
        open(os.path.join(pg, 'INDEX.tsv'), 'w').write('id\tclosest_released\twhy_not_it\tpath\nA\t\twhy\t.\n')
        if run(sd, 'loop_check.py', proc, '--playground', pg).returncode == 0:
            fails.append('playground row with no closest thing accepted')
        o = run(sd, 'loop_find.py', proc, pg, 'ASK1')
        if 'HITS\t2' not in o.stdout:
            fails.append('find missed: ' + o.stdout[:100])
        o = run(sd, 'loop_find.py', proc, pg, 'ASK1', 'zzzz')
        if 'HITS\t0' not in o.stdout:
            fails.append('all-words mode matched one word')
        o = run(sd, 'loop_find.py', proc, pg, '--any', 'ASK1', 'zzzz')
        if 'HITS\t2' not in o.stdout:
            fails.append('--any missed')
        extra = os.path.join(t, 'extra.tsv')
        open(extra, 'w').write('h\nFINDME\n')
        open(os.path.join(proc, 'SEARCH_ALSO.txt'), 'w').write('extra.tsv\n')
        if 'HITS\t1' not in run(sd, 'loop_find.py', proc, pg, 'FINDME').stdout:
            fails.append('SEARCH_ALSO not searched')
        o = run(sd, 'preflight.py', proc, '--seat', 'X', '--process', d)
        if 'START_HERE' not in o.stdout:
            fails.append('preflight has no process page')
    return fails


MUTANTS = [('loop_check.py', "not in {r['sha16'] for r in cur}:", "in ['x']:"),
           ('loop_check.py', "latest[(r['prompt'], r['version'])] = r", "latest[r['id']] = r"),
           ('add_row.py', "if PLAYGROUND[0]:", "if False:"), ('add_row.py', "and rec.get('months_read', 'none') == 'none'", ""),
           ('loop_check.py', "(warnings if play else problems).append(f'{r[\"id\"]}: not a row", "problems.append(f'{r[\"id\"]}: not a row"),
           ('add_row.py', "if rec['verdict'] != 'INVALID_TEST' or rec['fail_layer'] != 'PROCESS':", "if False:"),
           ('loop_check.py', "for r in got if re.search(r'_C\\d+$', r['id'])}", "for r in got if False}"),
           ('loop_check.py', "if r['id'] not in replaced and", "if True and"),
           ('loop_check.py', "(blank or r['verdict'] not in TRIED_VERDICTS or", "(False and"),
           ('add_row.py', "if rec['process'] == (cfg or {}).get('tools_process', '7_TOOLS'):", "if False:"), ('add_row.py', "' '.join(m.group(2).split()) not in words", "False"),
           ('loop_check.py', "if a.accept and not ids:", "if False:"),
           ('loop_check.py', "and (a.since or a.ledger or not cfg)", "and (a.ledger or not cfg)"),
           ('add_row.py', "if cfg and rec['process'] not in cfg['roster']:", "if False:"), ('add_row.py', "if bad:\n            FAIL(f'ledger_row", "if False:\n            FAIL(f'ledger_row"),
           ('common.py', "keep = [l for l in keep if l[j] == rv]", "pass"), ('add_row.py', "if kind == 'LESSONS' and not", "if False and not"),
           ('loop_check.py', "if not ok:\n            problems.append(f'trial", "if False:\n            problems.append(f'trial"),
           ('loop_check.py', "if not ok:\n            problems.append(f'edition", "if False:\n            problems.append(f'edition"),
           ('common.py', "if not cfg.get('roster') or", "if False or"), ('loop_check.py', "'FULL_PASS' if a.accept else", "'FULL_PASS' if True else"),
           ('loop_check.py', "if cols and head != cols:", "if False:"), ('loop_check.py', "if len(r) != len(head):\n            problems", "if False:\n            problems"),
           ('loop_check.py', "if not os.path.isfile(os.path.join(d, need)):", "if False:"), ('loop_check.py', "or os.path.getsize(t) == 0", ""),
           ('add_row.py', "or os.path.getsize(thought) == 0", ""),
           ('add_row.py', "if rec['verdict'] == 'PLANNED' and rec['months_read'] != 'none':", "if False:"),
           ('loop_find.py', "(got if any_mode else got == len(words))", "got"), ('loop_find.py', "if os.path.exists(also):", "if False:"),
           ('preflight.py', "if a.process:", "if False:"),
           ('add_row.py', "if empty:", "if False:"), ('add_row.py', "if rec['verdict'] not in TRIED_VERDICTS:", "if False:"),
           ('add_row.py', "if rec['months_read'] != 'none' and rec['ledger_row'] == 'none':", "if False:"),
           ('add_row.py', "if rec['verdict'] == 'INVALID_TEST' and rec['fail_layer'] == 'PREMISE':", "if False:"),
           ('add_row.py', "if rec['fail_layer'] == 'PROMPT' and rec['prompt_fix'] == 'none':", "if False:"),
           ('add_row.py', "if rec['failed_stage'] not in stages:", "if False:"),
           ('add_row.py', "and rec['eval_ref'] in ('', 'none'):", "and False:"),
           ('loop_check.py', "!= r['sha16']:", "== 'x':"), ('loop_check.py', "if d >= since and i not in logged]", "if i not in logged]"),
           ('loop_check.py', "if d >= since and i not in logged]", "if d >= since]"),
           ('loop_check.py', "if not r['closest_released'].strip() or", "if False or"),
           ('loop_find.py', "if n > 1 and", "if False and")]


def main():
    f = tests(HERE)
    print('TESTS', 'PASS' if not f else f)
    survived = 0
    for s, old, new in MUTANTS:
        with tempfile.TemporaryDirectory() as t:
            for n in os.listdir(HERE):
                if n.endswith('.py'):
                    shutil.copyfile(os.path.join(HERE, n), os.path.join(t, n))  # copyfile: the install is read-only
            src = open(os.path.join(t, s)).read()
            assert old in src, old
            open(os.path.join(t, s), 'w').write(src.replace(old, new))
            if not tests(t):
                survived += 1
                print('SURVIVED', s, old)
    print(f'MUTANTS killed {len(MUTANTS) - survived} of {len(MUTANTS)}')
    sys.exit(1 if f or survived else 0)


if __name__ == '__main__':
    main()
