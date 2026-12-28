#!/usr/bin/env python3
# test_receipt_num_v2.py (SCO-A137, SCOUT 2026-11-06): smallest cases of receipt_num_v2.py (v1 plus --skip-comment, --drop-row,
# --where, --melt-prefix, --long-where, op count_ge), written before the tool (red first). Fixtures copy the shapes of the kit
# outputs COUNT_V1.tsv (# line, ALL row) and REAL_V1.tsv (# line, wide by month); every number is planted, no data file is read.
# Usage: python3 -B test_receipt_num_v2.py [<tool path>] [<work dir>]; exit 0 when all pass.
import os, sys, subprocess, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'receipt_num_v2.py')
V1 = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'tools', 'receipt_num_v1', 'receipt_num_v1.py'))
W = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'work', 'r_%s_%d' % (time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()), os.getpid()))
os.makedirs(W)
def run(*a, tool=None):
    p = subprocess.run([sys.executable, '-B', tool or TOOL] + list(a), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    return p.returncode, p.stdout
def wr(n, t):
    p = os.path.join(W, n)
    with open(p, 'w') as f: f.write(t)
    return p
COUNT = ('# COUNT V1 (planted): detection only\nmonth\tfires\twaves\tcoins\tmax_fires_in_a_wave\n'
         '2509\t100\t31\t5\t9\n2510\t200\t29\t5\t40\n2511\t300\t30\t5\t8\n2512\t400\t45\t5\t7\nALL\t1000\t135\t5\t40\n# months with 30 or more waves: 3 of 4\n')
REAL = ('# REAL V1 (planted)\nhorizon\twaves\tlead\tlead_2509\twaves_2509\tcounted_2509\tlead_2510\twaves_2510\tcounted_2510\tlead_2511\twaves_2511\tcounted_2511\tlead_2512\twaves_2512\tcounted_2512\n'
        '15m\t100\t1.5\t4.0\t20\tyes\t3.0\t30\tyes\t-1.0\t25\tyes\t5.0\t25\tno\n1h\t100\t2.5\t6.0\t20\tyes\t1.0\t30\tyes\t3.5\t25\tyes\t2.0\t25\tyes\n')
CASES = []
def case(f): CASES.append(f); return f
def val(o):
    l = [x for x in o.split('\n') if x.startswith('RECEIPT LINE ')]
    return l[0].split(' = ', 1)[1].split(' ', 1)[0] if l else None
@case
def t01_v1_ops_unchanged():
    f = wr('plain.tsv', 'a\tb\n1\t2\n3\t4\n'); r = os.path.join(W, 'R1.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'n1', '--op', 'sum', '--input', f, '--column', 'a')
    assert rc == 0 and val(o) == '4', (rc, o)
    rc, o = run('check', '--receipt', r)
    assert rc == 0 and 'RECEIPT CHECK PASS 1 lines' in o, (rc, o)
@case
def t02_comment_line_refused_without_flag():
    f = wr('COUNT_V1.tsv', COUNT); r = os.path.join(W, 'R2.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'n', '--op', 'sum', '--input', f, '--column', 'waves')
    assert rc == 3 and 'REFUSED' in o, (rc, o)
@case
def t03_skip_comment_and_drop_all():
    f = wr('COUNT_V1b.tsv', COUNT); r = os.path.join(W, 'R3.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'waves', '--op', 'sum', '--input', f, '--column', 'waves', '--skip-comment', '--drop-row', 'ALL')
    assert rc == 0 and val(o) == '135', (rc, o)
    rc, o = run('add', '--receipt', r, '--name', 'months', '--op', 'count_rows', '--input', f, '--skip-comment', '--drop-row', 'ALL')
    assert rc == 0 and val(o) == '4', (rc, o)
    rc, o = run('check', '--receipt', r)
    assert rc == 0 and 'RECEIPT CHECK PASS 2 lines' in o, (rc, o)
@case
def t04_count_ge_the_count_bar():
    f = wr('COUNT_V1c.tsv', COUNT); r = os.path.join(W, 'R4.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'months_waves_ge30', '--op', 'count_ge', '--input', f, '--column', 'waves', '--value', '30', '--skip-comment', '--drop-row', 'ALL')
    assert rc == 0 and val(o) == '3', (rc, o)
    assert run('check', '--receipt', r)[0] == 0
@case
def t05_count_ge_value_not_number_refused():
    f = wr('COUNT_V1d.tsv', COUNT); r = os.path.join(W, 'R5.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'x', '--op', 'count_ge', '--input', f, '--column', 'waves', '--value', 'many', '--skip-comment', '--drop-row', 'ALL')
    assert rc == 3 and 'REFUSED BAD_VALUE' in o and not os.path.exists(r), (rc, o)
@case
def t06_melt_where_long_where_the_race_months():
    f = wr('REAL_V1.tsv', REAL); r = os.path.join(W, 'R6.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'm15_ge3', '--op', 'count_ge', '--input', f, '--column', 'lead', '--value', '3', '--skip-comment', '--where', 'horizon=15m', '--melt-prefix', 'lead_', '--long-where', 'counted=yes')
    assert rc == 0 and val(o) == '2', (rc, o)
    rc, o = run('add', '--receipt', r, '--name', 'm1h_ge3', '--op', 'count_ge', '--input', f, '--column', 'lead', '--value', '3', '--skip-comment', '--where', 'horizon=1h', '--melt-prefix', 'lead_', '--long-where', 'counted=yes')
    assert rc == 0 and val(o) == '2', (rc, o)
    rc, o = run('add', '--receipt', r, '--name', 'm15_rows', '--op', 'count_rows', '--input', f, '--skip-comment', '--where', 'horizon=15m', '--melt-prefix', 'lead_')
    assert rc == 0 and val(o) == '4', (rc, o)
    rc, o = run('add', '--receipt', r, '--name', 'w15', '--op', 'sum', '--input', f, '--column', 'waves', '--skip-comment', '--where', 'horizon=15m', '--melt-prefix', 'lead_')
    assert rc == 0 and val(o) == '100', (rc, o)
    rc, o = run('check', '--receipt', r)
    assert rc == 0 and 'RECEIPT CHECK PASS 4 lines' in o, (rc, o)
@case
def t07_where_column_missing_refused():
    f = wr('REAL_V1b.tsv', REAL); r = os.path.join(W, 'R7.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'x', '--op', 'count_rows', '--input', f, '--skip-comment', '--where', 'nocol=1')
    assert rc == 3 and 'REFUSED BAD_WHERE' in o, (rc, o)
@case
def t08_where_without_equals_refused():
    f = wr('REAL_V1c.tsv', REAL); r = os.path.join(W, 'R8.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'x', '--op', 'count_rows', '--input', f, '--skip-comment', '--where', 'horizon')
    assert rc == 3 and 'REFUSED BAD_WHERE' in o, (rc, o)
@case
def t09_melt_prefix_matches_nothing_refused():
    f = wr('REAL_V1d.tsv', REAL); r = os.path.join(W, 'R9.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'x', '--op', 'count_rows', '--input', f, '--skip-comment', '--melt-prefix', 'gain_')
    assert rc == 3 and 'REFUSED NO_MELT' in o, (rc, o)
@case
def t10_filters_on_jsonl_refused():
    f = wr('x.jsonl', '{"a": 1}\n'); r = os.path.join(W, 'R10.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'x', '--op', 'count_rows', '--input', f, '--skip-comment')
    assert rc == 3 and 'REFUSED FILTER_FORMAT' in o, (rc, o)
@case
def t11_drop_row_matches_nothing_refused():
    f = wr('COUNT_V1e.tsv', COUNT); r = os.path.join(W, 'R11.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'x', '--op', 'count_rows', '--input', f, '--skip-comment', '--drop-row', 'TOTAL')
    assert rc == 3 and 'REFUSED NO_DROP' in o, (rc, o)
@case
def t12_check_fails_a_hand_edited_value():
    f = wr('COUNT_V1f.tsv', COUNT); r = os.path.join(W, 'R12.tsv')
    assert run('add', '--receipt', r, '--name', 'w', '--op', 'sum', '--input', f, '--column', 'waves', '--skip-comment', '--drop-row', 'ALL')[0] == 0
    t = open(r).read().replace('\t135\t', '\t136\t'); open(r, 'w').write(t)
    rc, o = run('check', '--receipt', r)
    assert rc == 3 and 'NOT_FROM_TOOL' in o, (rc, o)
@case
def t13_check_reads_v1_lines():
    f = wr('plain2.tsv', 'a\n5\n6\n'); r = os.path.join(W, 'R13.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'v1line', '--op', 'max', '--input', f, '--column', 'a', tool=V1)
    assert rc == 0, (rc, o)
    assert run('add', '--receipt', r, '--name', 'v2line', '--op', 'count_ge', '--input', f, '--column', 'a', '--value', '6')[0] == 0
    rc, o = run('check', '--receipt', r)
    assert rc == 0 and 'RECEIPT CHECK PASS 2 lines' in o, (rc, o)
@case
def t14_long_where_without_melt_refused():
    f = wr('REAL_V1e.tsv', REAL); r = os.path.join(W, 'R14.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'x', '--op', 'count_rows', '--input', f, '--skip-comment', '--long-where', 'counted=yes')
    assert rc == 2 and 'USAGE' in o, (rc, o)
@case
def t15_count_ge_on_non_number_cell_refused():
    f = wr('mixed.tsv', 'a\n5\nx\n'); r = os.path.join(W, 'R15.tsv')
    rc, o = run('add', '--receipt', r, '--name', 'x', '--op', 'count_ge', '--input', f, '--column', 'a', '--value', '1')
    assert rc == 3 and 'REFUSED NOT_NUMBER' in o, (rc, o)
def main():
    ok = skip = 0
    for f in CASES:
        if f is t13_check_reads_v1_lines and not os.path.isfile(V1):
            skip += 1; print('SKIP %s: it needs receipt_num_v1, which is not in the public copy' % f.__name__); continue
        try: f(); ok += 1; print('OK %s' % f.__name__)
        except Exception as e: print('FAIL %s: %r' % (f.__name__, e))
    print('TESTS %d of %d, %d skipped (tool %s)' % (ok, len(CASES), skip, TOOL)); return 0 if ok + skip == len(CASES) else 1
if __name__ == '__main__': sys.exit(main())
