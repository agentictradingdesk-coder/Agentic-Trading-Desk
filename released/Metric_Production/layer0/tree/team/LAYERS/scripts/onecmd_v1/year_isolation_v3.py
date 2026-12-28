#!/usr/bin/env python3
"""year_isolation_v3.py (LAYERS, 14 Oct 2026, PAPER F258): = year_isolation_v2.py (b6a9adc0db7f4869) with TWO changes (FAILURES_V7 row 136,
notes/EDGE_CASE_TRACE_V1.md; job 12175 counted 97 writes outside, none a write):
  (P) WAY p (a program started) IS NOT A WRITE: listed as 'PROGRAM <path> by <members>' and counted (programs), never a fault;
  (U) A PATH THE TRACE COULD NOT PLACE (l0h_trace_v3 writes 'FD?/<name>' when a folder handle cannot be read) is a fault: 'UNPLACED (<way>) ...'.
Every other way (w, d, l, m, x, c) outside the allowed folders stays a fault, as in v2. Read with the trace l0h_trace_v3 (through
l0h_trace_v4), which places a removal by its folder handle and a program by the PATH. The summary line adds programs and unplaced.
EDITION 2: year_isolation_v2.py (LAYERS, 11 Oct 2026, PAPER F258): = year_isolation_v1.py (d6f854f0e249cd1f) with ONE addition (made by
make_year_isolation_v2.py): --known <path>[,<path>..]: a write or change under a known path is LISTED ('KNOWN WRITE ...') and counted, not
a fault. run_day_v7 --year names one: hb/DB2.txt, the board every pool appends its lines to (day_build_v58 hb(), line 487: open(HB, 'a')),
which the trace logs as a write outside the year (ARCH 11:42:18Z (3): 'nothing outside Y and the day's test folders'): ARCH rules whether
it stands; every other write outside stays a fault.
EDITION 1: year_isolation_v1.py (LAYERS, 11 Oct 2026, PAPER F258): READ ONLY. A YEAR DAY TOUCHED NOTHING OF THE 2026 LINE (ARCH 11:42:18Z condition
(3), and LAYERS 11:4xZ: FIFTHS and C6 read volat_l0b by a fixed path). From one run's trace (the day build's audit, db2_audit_v1:
open_<pid>.tsv lines '<member>\t<pid>\t<way>\t<path>', way r, w or another letter for a change):
  READS of the roots in force: any read under ${DATA_DRIVE}/volat_l0b, volat_l0b_old, volat_l05, volat_lyr or volat_lyr_mod (or a
      --forbid prefix) is a FAULT, named with its member;
  WRITES: any write or change (every way but r) outside the allowed prefixes (--allow: the year root, the day's test folders, the run's
      out folder; /dev, /tmp and the system's temporary folders always allowed) is a FAULT;
  MEMBERS: with --members P,P every one must have trace lines (a trace without the members is no proof: job 11130's was).
Prints the faults and 'ISOLATION <audit>: <n> processes, <m> members, <r> reads of the 2026 roots, <w> writes outside: PASS | FAIL'.
  python3 year_isolation_v2.py <audit dir> --allow <prefix>[,<prefix>..] [--forbid <prefix>[,..]] [--known <path>[,..]] [--members P,P]
  python3 year_isolation_v2.py --selftest"""
import collections, glob, os, sys, tempfile

ROOTS_2026 = ('${DATA_DRIVE}/volat_l0b', '${DATA_DRIVE}/volat_l0b_old', '${DATA_DRIVE}/volat_l05', '${DATA_DRIVE}/volat_lyr',
              '${DATA_DRIVE}/volat_lyr_mod')
ALWAYS = ('/dev/', '/tmp/', '/private/tmp/', '/private/var/folders/', '/var/folders/')


def under(p, q):
    q = q.rstrip('/')
    return p == q or p.startswith(q + '/')


def check(adir, allow, forbid=ROOTS_2026, members=(), known=(), notes=None):
    rows = []
    for f in sorted(glob.glob(os.path.join(adir, 'open_*.tsv'))):
        for l in open(f, errors='replace'):
            x = l.rstrip('\n').split('\t')
            if len(x) == 4:
                rows.append(x)
    reads, writes, kw = collections.OrderedDict(), collections.OrderedDict(), collections.OrderedDict()
    progs, unplaced = collections.OrderedDict(), collections.OrderedDict()                  # edition 3 (P) (U)
    for m, pid, way, p in rows:
        p = os.path.normpath(p) if p.startswith('/') else p
        if p.startswith('FD?/'):                                                             # edition 3 (U): never placed, a fault
            unplaced.setdefault((way, p), set()).add(m)
            continue
        if way == 'p':                                                                       # edition 3 (P): a program started, not a write
            progs.setdefault(p, set()).add(m)
            continue
        if way == 'r':
            if any(under(p, q) for q in forbid):
                reads.setdefault(p, set()).add(m)
        elif p.startswith('/') and not any(under(p, q) for q in allow) and not p.startswith(ALWAYS):
            if any(under(p, q) for q in known):                                                 # edition 2: listed, not a fault
                kw.setdefault((way, p), set()).add(m)
            else:
                writes.setdefault((way, p), set()).add(m)
    seen = set(r[0] for r in rows)
    missing = sorted(P for P in members if not any(m == P or m.startswith(P + '_') for m in seen))
    faults = ['READ %s by %s' % (p, ','.join(sorted(ms))) for p, ms in reads.items()]
    faults += ['WRITE (%s) %s by %s' % (w, p, ','.join(sorted(ms))) for (w, p), ms in writes.items()]
    faults += ['UNPLACED (%s) %s by %s' % (w, p, ','.join(sorted(ms))) for (w, p), ms in unplaced.items()]
    faults += ['NO TRACE of member %s' % P for P in missing]
    s = dict(processes=len(set(r[1] for r in rows)), members=len(seen - {'-', 'BUILD'}), reads=len(reads), writes=len(writes), missing=len(missing),
             known=len(kw), programs=len(progs), unplaced=len(unplaced))
    if notes is not None:
        notes.extend('KNOWN WRITE (%s) %s by %s' % (w, p, ','.join(sorted(ms))) for (w, p), ms in kw.items())
        notes.extend('PROGRAM %s by %s' % (p, ','.join(sorted(ms)[:6]) + (' and %d more' % (len(ms) - 6) if len(ms) > 6 else '')) for p, ms in progs.items())
    return faults, s


def selftest():
    ok = []
    with tempfile.TemporaryDirectory() as t:
        a = os.path.join(t, 'audit'); os.makedirs(a)
        Y = '${DATA_DRIVE}/judge_scratch/work_LAYERS/year52'
        open(os.path.join(a, 'open_1.tsv'), 'w').write(
            'A6_20250910\t1\tr\t%s/volat_l0b/20250909/E2.tsv.gz\n' % Y +
            'A6_20250910\t1\tw\t${DATA_DRIVE}/judge_scratch/work_DB2/drivers_y1/r2_l0b/20250910/A6.tsv.gz\n'
            'A6_20250910\t1\tr\t${HOME_DIR}/dev/x/prod_A6_v3.py\n'
            'A6_20250910\t1\tw\t/private/var/folders/ab/T/tmp1\n')
        open(os.path.join(a, 'open_2.tsv'), 'w').write(
            'FIFTHS_20250910\t2\tr\t${DATA_DRIVE}/volat_l0b/20250909/FIFTHS.tsv.gz\n'
            'FIFTHS_20250910\t2\tw\t${DATA_DRIVE}/judge_scratch/work_BED/fif11/drivers/cache/k.pkl\n'
            'FIFTHS_20250910\t2\td\t${DATA_DRIVE}/judge_scratch/work_DB2/drivers_y1/x\n')
        allow = (Y, '${DATA_DRIVE}/judge_scratch/work_DB2/drivers_y1', '${DATA_DRIVE}/judge_scratch/work_DB2/20250910_y1')
        f, s = check(a, allow, members=('A6', 'FIFTHS', 'C6'))
        ok.append(('a read of 2026\'s volat_l0b is a fault, named with its member', 'READ ${DATA_DRIVE}/volat_l0b/20250909/FIFTHS.tsv.gz by FIFTHS_20250910' in f))
        ok.append(('a write outside the allowed folders (FIFTHS\' shared cache) is a fault; the test folders, the year root and the temporary folders are not',
                   'WRITE (w) ${DATA_DRIVE}/judge_scratch/work_BED/fif11/drivers/cache/k.pkl by FIFTHS_20250910' in f and not any('drivers_y1' in x or 'var/folders' in x for x in f)))
        ok.append(('a member with no trace line is a fault (C6)', 'NO TRACE of member C6' in f and s['missing'] == 1))
        ok.append(('the counts: 2 processes, 2 members, 1 read, 1 write outside', (s['processes'], s['members'], s['reads'], s['writes']) == (2, 2, 1, 1)))
        open(os.path.join(a, 'open_2.tsv'), 'w').write('FIFTHS_20250910\t2\tr\t%s/volat_l0b/20250909/FIFTHS.tsv.gz\n' % Y)
        f2, s2 = check(a, allow, members=('A6', 'FIFTHS'))
        ok.append(('the same day reading the year root only, writing only allowed: no fault', f2 == []))
        ok.append(('volat_l0b_year is not volat_l0b (a prefix of the name alone is not under it)', not under('${DATA_DRIVE}/volat_l0b_year/x', '${DATA_DRIVE}/volat_l0b')))
        hb = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/hb/DB2.txt'
        open(os.path.join(a, 'open_3.tsv'), 'w').write('-\t3\tw\t%s\n-\t3\tw\t%s/hb/OTHER.txt\n' % (hb, os.path.dirname(os.path.dirname(hb))))
        nt = []
        f3, s3 = check(a, allow, members=('A6', 'FIFTHS'), known=(hb,), notes=nt)
        ok.append(('edition 2: a write to a known path (the board hb/DB2.txt) is listed, not a fault; a write beside it (hb/OTHER.txt) is a fault',
                   nt == ['KNOWN WRITE (w) %s by -' % hb] and s3['known'] == 1 and f3 == ['WRITE (w) %s/hb/OTHER.txt by -' % os.path.dirname(os.path.dirname(hb))]))
        f4, s4 = check(a, allow, members=('A6', 'FIFTHS'))
        ok.append(('edition 2: without --known the same board write is a fault (edition 1 unchanged)', 'WRITE (w) %s by -' % hb in f4 and s4['known'] == 0))
        H = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52w10'
        b = os.path.join(t, 'audit3'); os.makedirs(b)
        open(os.path.join(b, 'open_9.tsv'), 'w').write(
            'CLOSE\t9\tp\t%s/value_audit/code/l0b_bycoin_v3.py\n' % H + 'A1_20250910\t9\tp\t%s/drivers/work_AB1/mklinks_v1.py\n' % H +
            'CLOSE\t9\tx\t${DATA_DRIVE}/judge_scratch/work_DB2/drivers_y1/r2_l0b/20250910/x.t\n' +
            'CLOSE\t9\tx\t%s/value_audit/code/435256.t\n' % H + 'CLOSE\t9\tx\tFD?/gone.t\n')
        n5 = []
        f5, s5 = check(b, allow, notes=n5)
        ok.append(('edition 3 (P): 2 programs started outside (the home\'s scripts) are listed as PROGRAM, not faults',
                   s5['programs'] == 2 and not any('l0b_bycoin_v3.py' in x or 'mklinks' in x for x in f5) and any(x.startswith('PROGRAM %s/drivers/work_AB1/mklinks_v1.py' % H) for x in n5)))
        ok.append(('edition 3: a removal (x) placed outside the allowed folders is still a fault; one inside is not',
                   'WRITE (x) %s/value_audit/code/435256.t by CLOSE' % H in f5 and not any('drivers_y1' in x for x in f5)))
        ok.append(('edition 3 (U): a path the trace could not place is a fault', 'UNPLACED (x) FD?/gone.t by CLOSE' in f5 and s5['unplaced'] == 1))
        ok.append(('edition 3: the counts: 1 write outside, 2 programs, 1 unplaced', (s5['writes'], s5['programs'], s5['unplaced']) == (1, 2, 1)))
    for n, v in ok:
        print('%s %s' % ('PASS' if v else 'FAIL', n))
    print('UNITS year_isolation_v3: %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
    return 0 if all(v for _, v in ok) else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--selftest']:
        sys.exit(selftest())
    g = lambda k: a[a.index(k) + 1] if k in a else None
    allow = tuple(x for x in (g('--allow') or '').split(',') if x)
    forbid = tuple(x for x in (g('--forbid') or '').split(',') if x) or ROOTS_2026
    nt = []
    f, s = check(a[0], allow, forbid, tuple(x for x in (g('--members') or '').split(',') if x), tuple(x for x in (g('--known') or '').split(',') if x), nt)
    for x in f[:200] + nt[:300]:
        print(x)
    print('ISOLATION %s: %d processes, %d members, %d reads of the 2026 roots, %d writes outside, %d unplaced, %d members untraced, %d known writes listed, %d programs started (not writes): %s' % (
        a[0], s['processes'], s['members'], s['reads'], s['writes'], s['unplaced'], s['missing'], s['known'], s['programs'], 'PASS' if not f else 'FAIL'))
    sys.exit(0 if not f else 1)
