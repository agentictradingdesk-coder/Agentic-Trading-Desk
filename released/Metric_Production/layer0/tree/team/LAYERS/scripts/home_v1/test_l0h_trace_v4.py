#!/usr/bin/env python3
"""test_l0h_trace_v4.py (LAYERS, 14 Oct 2026, PAPER F258): UNITS OF l0h_trace_v4 (l0h_trace_v3 loaded as usercustomize), run with the python
that will run the traced job. = test_l0h_trace_v2.py's 3 units + 5 for the place of a path (FAILURES_V7 136, notes/EDGE_CASE_TRACE_V1.md):
  shutil.rmtree from another working folder: every removal placed in the removed folder, none in the working folder (job 12175's 88);
  a PATH program ('true'): no row in the working folder (job 12175's ps, vm_stat, chmod);
  a script started with Popen(cwd=...): placed under that cwd;
  an unreadable folder handle: one 'FD?/<name>' row (year_isolation_v3 calls it UNPLACED, a fault);
  a write still traced as w (the check of real writes is unchanged).
Usage: python3 test_l0h_trace_v4.py --selftest [<the l0h_trace_v4 folder>]"""
import glob, os, subprocess, sys, tempfile


def rows_of(au):
    return [l.rstrip('\n').split('\t') for f in glob.glob(au + '/open_*.tsv') for l in open(f)]


def selftest(tr):
    t = os.path.realpath(tempfile.mkdtemp(prefix='trace4_test_')); ok = []
    other = t + '/other_site'; os.makedirs(other); au = t + '/audit'; os.makedirs(au)
    open(other + '/sitecustomize.py', 'w').write("import os\nos.environ['OTHER_SITE_RAN'] = '1'\n")
    open(t + '/in.txt', 'w').write('x\n')
    code = ("import os; open(%r).read(); open(%r, 'w').write('y'); print('OTHER', os.environ.get('OTHER_SITE_RAN'))" % (t + '/in.txt', t + '/out.txt'))
    env = dict(os.environ, PYTHONPATH=other + ':' + tr, DB2_AUDIT_DIR=au, DB2_AUDIT_PREFIXES=t + '/')
    r = subprocess.run([sys.executable, '-B', '-c', code], env=env, capture_output=True, text=True)
    ok.append(('the other sitecustomize ran', 'OTHER 1' in r.stdout))
    rows = rows_of(au)
    ok.append(('the trace beside it: the read and the write', any(x[2] == 'r' and x[3] == t + '/in.txt' for x in rows)
               and any(x[2] == 'w' and x[3] == t + '/out.txt' for x in rows)))
    au2 = t + '/audit2'; os.makedirs(au2)
    env2 = dict(env); env2.pop('DB2_AUDIT_DIR')
    subprocess.run([sys.executable, '-B', '-c', code], env=env2, capture_output=True, text=True)
    ok.append(('no DB2_AUDIT_DIR: nothing written', glob.glob(au2 + '/*') == [] and len(glob.glob(au + '/open_*.tsv')) == 1))
    # the place of a path
    wd = t + '/wd'; os.makedirs(wd); tmp = t + '/bycoin_tmp/P1'; os.makedirs(tmp)
    for n in ('435256.t', '574c44.t'):
        open(os.path.join(tmp, n), 'w').write('z')
    sub = t + '/sub'; os.makedirs(sub); open(sub + '/script.py', 'w').write('pass\n')
    au3 = t + '/audit3'; os.makedirs(au3)
    code3 = ("import os, shutil, subprocess, sys\n"
             "shutil.rmtree(%r)\n"
             "subprocess.run(['true'])\n"
             "subprocess.run([sys.executable, '-B', 'script.py'], cwd=%r)\n"
             "try:\n    os.remove('gone.t', dir_fd=987)\nexcept OSError:\n    pass\n"
             "print('DONE')\n") % (t + '/bycoin_tmp', sub)
    env3 = dict(env, DB2_AUDIT_DIR=au3, DB2_MEMBER='CLOSE')
    env3['PYTHONPATH'] = tr
    r3 = subprocess.run([sys.executable, '-B', '-c', code3], env=env3, cwd=wd, capture_output=True, text=True)
    rows3 = rows_of(au3)
    xs = [x[3] for x in rows3 if x[2] == 'x']
    ok.append(('rmtree from another working folder: the 2 files and the 2 folders placed where they were, none in the working folder',
               'DONE' in r3.stdout and tmp + '/435256.t' in xs and tmp + '/574c44.t' in xs and t + '/bycoin_tmp' in xs and not any(p.startswith(wd) for p in xs)))
    ok.append(('a PATH program (true): no row in the working folder', not any(x[3] == wd + '/true' for x in rows3)))
    ok.append(('a script started with Popen(cwd=...): placed under that cwd', any(x[2] == 'p' and x[3] == sub + '/script.py' for x in rows3)
               and not any(x[3] == wd + '/script.py' for x in rows3)))
    ok.append(('an unreadable folder handle: one FD? row', any(x[2] == 'x' and x[3] == 'FD?/gone.t' for x in rows3)))
    ok.append(('the member column is kept (CLOSE)', bool(rows3) and all(x[0] == 'CLOSE' for x in rows3)))
    for name, g in ok:
        print('%s %s' % ('PASS' if g else 'FAIL', name))
    n = sum(1 for _, g in ok if g)
    if n != len(ok):
        print('ROWS3', rows3[:20], 'STDERR', r3.stderr[-500:])
    print('SELFTEST %s %d of %d (planted in %s; python %s)' % ('PASS' if n == len(ok) else 'FAIL', n, len(ok), t, sys.version.split()[0]))
    return 0 if n == len(ok) else 1


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == '--selftest':
        tr = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'l0h_trace_v4')
        sys.exit(selftest(tr))
    print(__doc__); sys.exit(2)
