#!/usr/bin/env python3
"""day_complete_v27.py (HCK2 for the JUDGE, 7 Oct 2026; PAPER F258) = code/day_complete_v26.py (d06b2fca301144d2), imported whole and checked
by its sha16 (another file stops the run), plus ONLY (the JUDGE, FOR HCK2 11:39:27Z: 'read_record() takes the newest record of a version in
registers/ too ... so a repair can add its own record beside the pool's'): THE RECORDS OF A VERSION. The build record of a version is every
L0B_EDITIONS_BUILT_<D>_<tag>.tsv and L0B_EDITIONS_BUILT_<D>_<tag>_<suffix>.tsv of the first place that holds one (the day folder, under D;
then $DB2_BUILT_DIR, --built-dir, registers/, under the folder's real name <D>_<tag>), read in order of name: a later record replaces the rows
of the producers it names (a repair record holding TRUTH_PATH alone replaces TRUTH_PATH's rows and keeps the pool's others), so the newest
record by name decides for each producer. One record: v23's rule, line for line. A name like <D>_<tag>0 (another version) is never read.
The newest record names the build in the summary; every record read is printed ('V27 RECORDS'). Every other rule and check is v26's, line for line.
USE: every mode of v26; --selftest (v26's, then R on planted records).
"""
import sys, os, re, glob, hashlib, importlib.util, tempfile


def _sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def _first(cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]


HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v26.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
V26_FILE, V26_SHA16 = os.path.join(CODE, 'day_complete_v26.py'), '47f463d9e76d03c1'


def _load(name, path, want):
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V26 = _load('day_complete_v26', V26_FILE, V26_SHA16)          # v26 loads v25 ... v17, each by sha16
V25, V24, V23, V22, V21, V20, V17 = V26.V25, V26.V24, V26.V23, V26.V22, V26.V21, V26.V20, V26.V17
_READ23 = V23.read_record


def records(folder, D):
    """the records of the version, in order of name, from the first place holding one"""
    c = sorted(glob.glob(os.path.join(folder, 'L0B_EDITIONS_BUILT_%s*.tsv' % D)))
    if c:
        return c
    real = os.path.basename(os.path.realpath(folder))
    for d in (os.environ.get('DB2_BUILT_DIR'), V23.opt('--built-dir'), V17.REG):
        if not d:
            continue
        c = sorted(p for p in glob.glob(os.path.join(d, 'L0B_EDITIONS_BUILT_%s*.tsv' % real))
                   if re.match(r'^L0B_EDITIONS_BUILT_%s(_[^/]+)?\.tsv$' % re.escape(real), os.path.basename(p)))
        if c:
            return c
    return []


def read_record(folder, D):
    cands = records(folder, D)
    if len(cands) <= 1:
        return _READ23(folder, D)                     # one record (or none): v23's rule
    rec = {}
    for p in cands:
        tmp = tempfile.mkdtemp(prefix='v27rec_')
        os.symlink(p, os.path.join(tmp, 'L0B_EDITIONS_BUILT_%s.tsv' % D))
        q, r, why = _READ23(tmp, D)
        if r is None:
            return p, None, why
        rec.update(r)                                   # a later record replaces the rows of the producers it names
    print('V27 RECORDS %s: %s' % (D, ' + '.join('%s %s' % (os.path.basename(p), _sha16(p)) for p in cands)), flush=True)
    return cands[-1], rec, ''                         # the newest record names the build (its sha16 in the summary); all are printed above


V23.read_record = read_record; V21.read_record = read_record
V20.__file__ = os.path.abspath(__file__)      # the registers, report and board name the file that runs: this one


def rec_selftest():
    L = []; ok = True; D = '20990101'
    head = '# test\nday\tversion\tproducer\trole\tfile\tsha16\tof_producer\trow\tnote\n'
    def w(d, name, rows):
        with open(os.path.join(d, name), 'x') as fh:
            fh.write(head + ''.join('%s\tr7\t%s\t%s\t%s\t%s\t%s\t1\t-\n' % (D, P, role, f, s, P) for P, role, f, s in rows))
    reg = tempfile.mkdtemp(prefix='v27reg_'); day = tempfile.mkdtemp(prefix='v27day_'); vf = os.path.join(day, '%s_r7' % D); os.makedirs(vf)
    w(reg, 'L0B_EDITIONS_BUILT_%s_r7.tsv' % D, [('P1', 'CODE', 'p1.py', 'aaaa000000000001'), ('P2', 'CODE', 'p2.py', 'bbbb000000000001'), ('P2', 'CARD', 'c2.md', 'cccc000000000001')])
    w(reg, 'L0B_EDITIONS_BUILT_%s_r7_repair1.tsv' % D, [('P2', 'CODE', 'p2.py', 'bbbb000000000002'), ('P2', 'CARD', 'c2.md', 'cccc000000000002')])
    w(reg, 'L0B_EDITIONS_BUILT_%s_r70.tsv' % D, [('P1', 'CODE', 'p1.py', 'ffff000000000000')])
    save = V17.REG; V17.REG = reg
    try:
        p, rec, why = read_record(vf, D)
        a = rec and [x['sha16'] for x in rec['P1']] == ['aaaa000000000001'] and sorted(x['sha16'] for x in rec['P2']) == ['bbbb000000000002', 'cccc000000000002']
        L.append('R %s: the pool record and a repair record: P1 kept, P2 replaced; r70 not read (%s)' % ('PASS' if a else 'FAIL', os.path.basename(p) if p else p))
        os.rename(os.path.join(reg, 'L0B_EDITIONS_BUILT_%s_r7_repair1.tsv' % D), os.path.join(reg, 'x_moved.tsv'))
        p, rec, why = read_record(vf, D)
        b = rec and [x['sha16'] for x in rec['P2'] if x['role'] == 'CODE'] == ['bbbb000000000001'] and p.endswith('_r7.tsv')
        L.append('R %s: one record: v23\'s rule (%s)' % ('PASS' if b else 'FAIL', os.path.basename(p or '-')))
    finally:
        V17.REG = save
    ok = bool(a and b)
    L.append('R SELFTEST %s: 2 cases' % ('PASS' if ok else 'FAIL')); print('\n'.join(L)); return ok


def main():
    if '--selftest' in sys.argv:
        a = V26.main() == 0; b = rec_selftest()
        print('V27 SELFTEST %s (v26 %s, v27 R %s)' % tuple(('PASS' if x else 'FAIL') for x in (a and b, a, b)))
        return 0 if a and b else 1
    if '--rec-selftest' in sys.argv:
        return 0 if rec_selftest() else 1
    return V26.main()


if __name__ == '__main__':
    sys.exit(main())
