#!/usr/bin/env python3
# test_ops_jobs_v2.py (SCO-A151, SCOUT 2026-11-06): the new cases of ops_jobs_v2.py check, written before the tool (red first on v1).
# Fault H5 of team/RESEARCH/GPT/receipts/V16_HELPER_REVIEW_20261106 (CHECKS da0f2a41194e80ab, ops_malformed_typed_intent_not_silent_same):
# a correct ledger header with one malformed INTENT JSON row and an empty JOBS table gave rc 0 and "... | SAME". Old cases: v1 suite on v2.
# Usage: python3 -B test_ops_jobs_v2.py [<tool path>] [<work dir>]; prints OK/FAIL per case and TESTS <passed> of <n>; exit 0 all pass.
import os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'ops_jobs_v2.py')
W = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'work', 'r_%s_%d' % (time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()), os.getpid()))
os.makedirs(W)
LH = 'id\tstatus\tutc\ttext\n'; JH = 'utc\top_id\tjob\tstep\tpurpose\n'
def run(*a):
    p = subprocess.run([sys.executable, '-B', TOOL] + list(a), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout
def wr(n, t):
    p = os.path.join(W, n)
    with open(p, 'w') as f: f.write(t)
    return p
def lrow(op, st, text): return '%s\t%s\t2026-11-06T10:00:00Z\t%s\n' % (op, st, text)
def good(op, job, task='SCO-A9', st='INTENT'): return lrow(op, st, '{"schema":"LOOP_RUNNER_OP_V1","task":"%s","job":"%s"}' % (task, job))
def chk(led, jobs): return run('check', '--jobs', wr(jobs, JH), '--ledger', led, '--task', 'SCO-A9')
CASES = []
def case(f): CASES.append(f); return f
def refused(rc, o): assert rc == 3 and 'REFUSED BAD_INTENT' in o and 'SAME' not in o, (rc, o)
@case
def o01_gpt_broken_json_intent_not_silent_same():
    refused(*chk(wr('L1.tsv', LH + 'SCO-A9-OP01\tINTENT\t2026-01-01T00:00:00Z\t{broken-json\n'), 'J1.tsv'))
@case
def o02_intent_with_three_fields_refused():
    refused(*chk(wr('L2.tsv', LH + 'SCO-A9-OP01\tINTENT\t2026-01-01T00:00:00Z\n'), 'J2.tsv'))
@case
def o03_intent_json_not_object_or_no_task_refused():
    refused(*chk(wr('L3a.tsv', LH + lrow('SCO-A9-OP01', 'INTENT', '["SCO-A9","20270117"]')), 'J3a.tsv'))
    refused(*chk(wr('L3b.tsv', LH + lrow('SCO-A9-OP01', 'INTENT', '{"job":"20270117"}')), 'J3b.tsv'))
@case
def o04_intent_of_the_task_without_job_number_refused():
    refused(*chk(wr('L4a.tsv', LH + lrow('SCO-A9-OP01', 'INTENT', '{"task":"SCO-A9"}')), 'J4a.tsv'))
    refused(*chk(wr('L4b.tsv', LH + good('SCO-A9-OP01', '2027x')), 'J4b.tsv'))
@case
def o05_malformed_row_after_good_rows_still_refused():
    refused(*chk(wr('L5.tsv', LH + good('SCO-A9-OP01', '20270116') + 'SCO-A9-OP02\tINTENT\t2026-01-01T00:00:00Z\t{\n'), 'J5.tsv'))
@case
def o06_well_formed_other_task_and_non_intent_rows_still_same():
    led = wr('L6.tsv', LH + good('SCO-A8-OP01', '20270100', task='SCO-A8') + lrow('SCO-A9-OP01', 'DONE', '{not-json'))
    rc, o = chk(led, 'J6.tsv')
    assert rc == 0 and o.strip().endswith('| SAME') and 'ledger INTENT 0: none' in o, (rc, o)
@case
def o07_good_census_same_and_differ_unchanged():
    led = wr('L7.tsv', LH + good('SCO-A9-OP01', '20270117'))
    j = wr('J7.tsv', JH + '2026-11-06T10:00:00Z\tSCO-A9-OP01\t20270117_judge_RBSCOUT_HCMEM\t5\tw\n')
    rc, o = run('check', '--jobs', j, '--ledger', led, '--task', 'SCO-A9')
    assert rc == 0 and 'census JOBS.tsv 1: 20270117 | ledger INTENT 1: 20270117 | SAME' in o, (rc, o)
    rc, o = chk(led, 'J7b.tsv')
    assert rc == 3 and 'DIFFER' in o and 'REFUSED' not in o, (rc, o)
def main():
    ok = 0
    for f in CASES:
        try: f(); ok += 1; print('OK %s' % f.__name__)
        except Exception as e: print('FAIL %s: %r' % (f.__name__, e))
    print('TESTS %d of %d (tool %s)' % (ok, len(CASES), TOOL)); return 0 if ok == len(CASES) else 1
if __name__ == '__main__': sys.exit(main())
