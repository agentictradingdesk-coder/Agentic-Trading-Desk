#!/usr/bin/env python3
"""argv_files_v1.py (LAYERS, 11 Oct 2026, PAPER F258): READ ONLY. EVERY FILE A HOME'S ROWS NAME EXISTS. Job 11125 (P2's proof on L0_v4)
stopped in 0.5 s: the TRUTH rows' argv named registers/RULED_FIRES_V7.tsv, which the test home lacked (the register in force moved to
V7 at 08:05Z; make_home_l0_v3's one check looks at .py files only, the guard at code). This check reads the home's PRODUCER_EDITIONS.tsv,
takes each producer's newest row, and lists every absolute path with a file extension (.py .tsv .md .json .csv .txt .pkl .npz .gz) named in
its driver, argv, env, settings, edition and patch columns that does not exist (Mac and WDBLACK paths read through the VM mounts when
run there). rc 0: none missing; rc 1: the list.
  python3 argv_files_v1.py <home> [--all]   (--all: every row's status, else IN rows only)
  python3 argv_files_v1.py --selftest"""
import csv, os, re, sys, tempfile

MAC = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics'
COLS = ('driver', 'argv', 'env', 'settings', 'edition', 'patch')
EXT = ('.py', '.tsv', '.md', '.json', '.csv', '.txt', '.pkl', '.npz', '.gz')
PAT = re.compile(r'(/(?:Users|Volumes)/[^\s\'";,|=]+)')


def L(p):
    """a Mac or WDBLACK path as this machine sees it"""
    if os.path.exists(p):
        return p
    for a, b in ((MAC, os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics')),
                 ('${DATA_DRIVE}', os.path.expanduser('~/mnt/WDBLACK'))):
        if p.startswith(a + '/') and os.path.isdir(b):
            return b + p[len(a):]
    return p


def missing(home, every=False):
    f = os.path.join(L(home), 'value_audit', 'registers', 'PRODUCER_EDITIONS.tsv')
    newest = {}
    for r in csv.DictReader((l for l in open(f) if not l.startswith('#')), delimiter='\t'):
        newest[r['producer']] = r
    out = {}
    for P, r in sorted(newest.items()):
        st = (r.get('status') or 'IN').strip() or 'IN'
        if st != 'IN' and not every:
            continue
        for c in COLS:
            for p in PAT.findall(r.get(c) or ''):
                if p.endswith(EXT) and not os.path.exists(L(p)):
                    out.setdefault(p, []).append('%s:%s' % (P, c))
    return len(newest), out


def selftest():
    ok = []
    with tempfile.TemporaryDirectory() as t:
        h = os.path.join(t, 'H'); os.makedirs(os.path.join(h, 'value_audit', 'registers'))
        there = os.path.join(t, 'there.tsv'); open(there, 'w').write('x\n')
        reg = os.path.join(h, 'value_audit', 'registers', 'PRODUCER_EDITIONS.tsv')

        def W(rows):
            open(reg, 'w').write('# a test register\nproducer\tdriver\targv\tenv\tstatus\n' + ''.join('\t'.join(r) + '\n' for r in rows))
        W([('A', '/Users/x/none_a.py', '', '', 'IN'), ('A', '${DATA_DRIVE}/q.py', '%s main' % there, '', 'IN')])
        n, m = missing(h)
        ok.append(('the newest row only (an older row naming a missing file is not read)', n == 1 and '/Users/x/none_a.py' not in m))
        ok.append(('a missing driver named by the newest row is listed', '${DATA_DRIVE}/q.py' in m))
        W([('B', there, '${HOME_DIR}/x/RULED_FIRES_V7.tsv 54b52400dd28bd5f main %s' % there, 'K=${DATA_DRIVE}/e.json', 'IN'),
           ('C', '/Users/y/gone.py', '', '', 'OUT')])
        n, m = missing(h)
        ok.append(('a register named in argv (the 11125 case) and a file in env are listed', '${HOME_DIR}/x/RULED_FIRES_V7.tsv' in m and '${DATA_DRIVE}/e.json' in m))
        ok.append(('an OUT row is not read unless --all', '/Users/y/gone.py' not in m and '/Users/y/gone.py' in missing(h, True)[1]))
        W([('D', there, '%s main' % there, '', 'IN')])
        ok.append(('every file there: nothing listed', missing(h)[1] == {}))
    for n_, v in ok:
        print('%s %s' % ('PASS' if v else 'FAIL', n_))
    print('UNITS argv_files_v1: %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
    return 0 if all(v for _, v in ok) else 1


if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(selftest())
    n, m = missing(sys.argv[1], '--all' in sys.argv)
    for p, w in sorted(m.items()):
        print('MISSING %s <- %s' % (p, ', '.join(w)))
    print('ARGV FILES %s: %d newest rows, %d files named that do not exist: %s' % (sys.argv[1], n, len(m), 'PASS' if not m else 'FAIL'))
    sys.exit(0 if not m else 1)
