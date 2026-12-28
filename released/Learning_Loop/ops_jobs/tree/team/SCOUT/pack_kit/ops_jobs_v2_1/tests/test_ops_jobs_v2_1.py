#!/usr/bin/env python3
# test_ops_jobs_v2_1.py (SCO-A160, SCOUT 2026-11-06): test_ops_jobs_v2.py 7 cases on ops_jobs_v2_1.py (o06 now expects EMPTY_CENSUS: an empty
# census is never SAME) plus r01 to r07, fault R2 (H6) of team/RESEARCH/GPT/receipts/ALARM_RELEASE_V20_20261106_GPT1/REVIEW.md: GPT's
# discriminator (one JOBS row with job NOT_A_JOB, empty ledger: was rc 0 SAME) and the valid, empty and opdone controls. Red first on v2.
# The v2 header follows.
# test_ops_jobs_v2.py (SCO-A151, SCOUT 2026-11-06): the new cases of ops_jobs_v2.py check, written before the tool (red first on v1).
# Fault H5 of team/RESEARCH/GPT/receipts/V16_HELPER_REVIEW_20261106 (CHECKS da0f2a41194e80ab, ops_malformed_typed_intent_not_silent_same):
# a correct ledger header with one malformed INTENT JSON row and an empty JOBS table gave rc 0 and "... | SAME". Old cases: v1 suite on v2.
# Usage: python3 -B test_ops_jobs_v2.py [<tool path>] [<work dir>]; prints OK/FAIL per case and TESTS <passed> of <n>; exit 0 all pass.
import os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'ops_jobs_v2_1.py')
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
    assert rc == 3 and 'REFUSED EMPTY_CENSUS' in o and 'SAME' not in o, (rc, o)   # v2.1: well-formed rows pass the INTENT check; the empty census is refused by name
@case
def o07_good_census_same_and_differ_unchanged():
    led = wr('L7.tsv', LH + good('SCO-A9-OP01', '20270117'))
    j = wr('J7.tsv', JH + '2026-11-06T10:00:00Z\tSCO-A9-OP01\t20270117_judge_RBSCOUT_HCMEM\t5\tw\n')
    rc, o = run('check', '--jobs', j, '--ledger', led, '--task', 'SCO-A9')
    assert rc == 0 and 'census JOBS.tsv 1: 20270117 | ledger INTENT 1: 20270117 | SAME' in o, (rc, o)
    rc, o = chk(led, 'J7b.tsv')
    assert rc == 3 and 'DIFFER' in o and 'REFUSED' not in o, (rc, o)
J1 = '2026-11-06T10:00:00Z\tSCO-A9-OP01\t20270117_judge_RBSCOUT_HCMEM\t5\tw\n'
D1 = '2026-11-06T10:05:00Z\tSCO-A9-OP01 opdone\tRELBRIDGE OPDONE SCO-A9-OP01 job 20270117 (rc 0)\n'
def chkj(led, jobs_text, n):
    return run('check', '--jobs', wr(n, JH + jobs_text), '--ledger', led, '--task', 'SCO-A9')
def word(rc, o, w): assert rc == 3 and ('REFUSED %s' % w) in o and 'SAME' not in o, (rc, o)
@case
def r01_gpt_not_a_job_row_empty_ledger_refused_by_name():
    word(*chkj(wr('R1.tsv', LH), '2026-11-06T17:00:00Z\tSCO-A9-OP01\tNOT_A_JOB\tCLAIM\tsynthetic malformed job\n', 'RJ1.tsv'), 'BAD_JOB_ROW')
@case
def r02_empty_jobs_empty_ledger_refused_empty_census():
    word(*chkj(wr('R2.tsv', LH), '', 'RJ2.tsv'), 'EMPTY_CENSUS')
@case
def r03_valid_job_and_its_opdone_same():
    rc, o = chkj(wr('R3.tsv', LH + good('SCO-A9-OP01', '20270117')), J1 + D1, 'RJ3.tsv')
    assert rc == 0 and 'census JOBS.tsv 1: 20270117 | ledger INTENT 1: 20270117 | SAME' in o, (rc, o)
@case
def r04_malformed_row_beside_a_valid_one_still_refused():
    word(*chkj(wr('R4.tsv', LH + good('SCO-A9-OP01', '20270117')), J1 + '2026-11-06T10:01:00Z\tSCO-A9-OP02\tNOT_A_JOB\t5\tw\n', 'RJ4.tsv'), 'BAD_JOB_ROW')
@case
def r05_bad_shapes_refused_by_field():
    led = wr('R5.tsv', LH + good('SCO-A9-OP01', '20270117'))
    word(*chkj(led, 'yesterday\tSCO-A9-OP01\t20270117_judge_X\t5\tw\n', 'RJ5a.tsv'), 'BAD_JOB_ROW')
    word(*chkj(led, '2026-11-06T10:00:00Z\tSCO-A8-OP01\t20270117_judge_X\t5\tw\n', 'RJ5b.tsv'), 'BAD_JOB_ROW')
    word(*chkj(led, '2026-11-06T10:00:00Z\tSCO-A9-OP01\t20270117_judge_X\t5\n', 'RJ5c.tsv'), 'BAD_JOB_ROW')
    word(*chkj(led, J1 + J1, 'RJ5d.tsv'), 'BAD_JOB_ROW')
@case
def r06_opdone_without_its_job_or_wrong_number_refused():
    led = wr('R6.tsv', LH + good('SCO-A9-OP01', '20270117'))
    word(*chkj(led, D1, 'RJ6a.tsv'), 'BAD_OPDONE_ROW')
    word(*chkj(led, J1 + D1.replace('job 20270117', 'job 20270118'), 'RJ6b.tsv'), 'BAD_OPDONE_ROW')
@case
def r07_intent_but_no_job_row_differ_not_refused():
    rc, o = chkj(wr('R7.tsv', LH + good('SCO-A9-OP01', '20270117')), '', 'RJ7.tsv')
    assert rc == 3 and 'DIFFER' in o and 'REFUSED' not in o, (rc, o)
def main():
    ok = 0
    for f in CASES:
        try: f(); ok += 1; print('OK %s' % f.__name__)
        except Exception as e: print('FAIL %s: %r' % (f.__name__, e))
    print('TESTS %d of %d (tool %s)' % (ok, len(CASES), TOOL)); return 0 if ok == len(CASES) else 1
if __name__ == '__main__': sys.exit(main())
