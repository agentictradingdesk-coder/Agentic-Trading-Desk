#!/usr/bin/env python3
# test_receipt_num_v3.py (SCO-A151, SCOUT 2026-11-06): the new cases of receipt_num_v3.py, written before the tool (red first on v2).
# Faults H3 and H4 of team/RESEARCH/GPT/receipts/V16_HELPER_REVIEW_20261106 (CHECKS da0f2a41194e80ab): num_ambiguous_source_header_refuses
# (two waves_2509 headers, values 30 and 0, sealed count 2) and num_large_integer_exact_count (threshold 9007199254740993 sealed 2, not 1).
# One more found here: count_ge on a .jsonl input crashed with a traceback (rc 1). Old cases: tests of receipt_num_v2 run on v3.
# Usage: python3 -B test_receipt_num_v3.py [<tool path>] [<work dir>] [<v2 tool path>]; exit 0 when all pass.
import os, sys, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'receipt_num_v3.py')
W = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'work', 'r_%s_%d' % (time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()), os.getpid()))
V2 = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', '..', 'receipt_num_v2', 'receipt_num_v2.py')
os.makedirs(W)
def run(*a, tool=None):
    p = subprocess.run([sys.executable, '-B', tool or TOOL] + list(a), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout
def wr(n, t):
    p = os.path.join(W, n)
    with open(p, 'w') as f: f.write(t)
    return p
def val(o):
    l = [x for x in o.split('\n') if x.startswith('RECEIPT LINE ')]
    return l[0].split(' = ', 1)[1].split(' ', 1)[0] if l else None
N = [0]
def ge(text, col, v, *extra, ext='tsv'):
    N[0] += 1; f = wr('in%d.%s' % (N[0], ext), text); r = os.path.join(W, 'R%d.tsv' % N[0])
    rc, o = run('add', '--receipt', r, '--name', 'X%d' % N[0], '--op', 'count_ge', '--input', f, '--column', col, '--value', v, *extra)
    return rc, o, r
CASES = []
def case(f): CASES.append(f); return f
@case
def r01_gpt_duplicate_source_header_refused():
    rc, o, r = ge('V\twaves_2509\twaves_2509\nV1\t30\t0\n', 'waves', '30', '--melt-prefix', 'waves_')
    assert rc == 3 and 'REFUSED DUP_HEADER' in o and not os.path.exists(r), (rc, o)
@case
def r02_gpt_large_integer_exact():
    rc, o, r = ge('n\n9007199254740992\n9007199254740993\n', 'n', '9007199254740993')
    assert rc == 0 and val(o) == '1', (rc, o)
@case
def r03_exact_edges():
    for text, v, want in (('n\n9007199254740992\n9007199254740993\n', '9007199254740992', '2'),
                          ('n\n-9007199254740993\n-9007199254740992\n', '-9007199254740992', '1'),
                          ('n\n9007199254740992.5\n', '9007199254740993', '0'),
                          ('n\n9007199254740993.0\n', '9007199254740993', '1'),
                          ('n\n0.1\n0.2\n0.30000000000000001\n', '0.3', '1'),
                          ('n\n100\n99\n', '1e2', '1'), ('n\n30\n29\n', ' 30 ', '1'),
                          ('n\n123456789012345678901234567890\n123456789012345678901234567889\n', '123456789012345678901234567890', '1')):
        rc, o, r = ge(text, 'n', v)
        assert rc == 0 and val(o) == want, (text, v, want, rc, o)
@case
def r04_refusals_kept():
    for text, v, word in (('n\n5\n', 'abc', 'BAD_VALUE'), ('n\n5\n', 'nan', 'BAD_VALUE'), ('n\n5\n', '1e400', 'BAD_VALUE'),
                          ('n\nx\n', '3', 'NOT_NUMBER'), ('n\ninf\n', '3', 'NOT_NUMBER')):
        rc, o, r = ge(text, 'n', v)
        assert rc == 3 and ('REFUSED %s' % word) in o and not os.path.exists(r), (text, v, rc, o)
@case
def r05_duplicate_header_refused_without_melt_too():
    rc, o, r = ge('V\tm\tn\tn\nV1\t5\t30\t0\n', 'm', '0')
    assert rc == 3 and 'REFUSED DUP_HEADER' in o and not os.path.exists(r), (rc, o)
@case
def r06_melt_long_header_collision_refused():
    rc, o, r = ge('V\tsuffix_2509\twaves_2509\nV1\tx\t30\n', 'waves', '30', '--melt-prefix', 'waves_')
    assert rc == 3 and 'REFUSED DUP_HEADER' in o and not os.path.exists(r), (rc, o)
@case
def r07_valid_gpt_melt_still_one():
    rc, o, r = ge('# planted only\nV\twaves_2509\twaves_2510\nV1\t30\t29\nALL\t99\t99\n', 'waves', '30', '--skip-comment', '--drop-row', 'ALL', '--melt-prefix', 'waves_')
    assert rc == 0 and val(o) == '1', (rc, o)
    rc, o = run('check', '--receipt', r)
    assert rc == 0 and 'PASS 1 lines' in o, (rc, o)
@case
def r08_check_fails_a_v2_line_sealed_on_a_duplicate_header():
    f = wr('amb.tsv', 'V\twaves_2509\twaves_2509\nV1\t30\t0\n'); r = os.path.join(W, 'Ramb.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'AMB', '--op', 'count_ge', '--input', f, '--column', 'waves', '--value', '30', '--melt-prefix', 'waves_', tool=V2)
    assert rc == 0 and val(o) == '2', ('v2 fixture', rc, o)
    rc, o = run('check', '--receipt', r)
    assert rc == 3 and 'DUP_HEADER' in o, (rc, o)
@case
def r09_count_ge_on_jsonl_refused_not_crash():
    rc, o, r = ge('{"n": 5}\n{"n": 40}\n', 'n', '30', ext='jsonl')
    assert rc == 3 and o.startswith('REFUSED FILTER_FORMAT') and 'Traceback' not in o and not os.path.exists(r), (rc, o)
def main():
    ok = 0
    for f in CASES:
        try: f(); ok += 1; print('OK %s' % f.__name__)
        except Exception as e: print('FAIL %s: %r' % (f.__name__, e))
    print('TESTS %d of %d (tool %s)' % (ok, len(CASES), TOOL)); return 0 if ok == len(CASES) else 1
if __name__ == '__main__': sys.exit(main())
