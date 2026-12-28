#!/usr/bin/env python3
"""day_complete_v22.py (HCK2 for the JUDGE, 6 Oct 2026; PAPER F258) = code/day_complete_v21.py (0381db136adbf5d1), imported whole and
checked by its sha16 (another file stops the run): every check of v21 (and so of v20, v19, v17) runs as v21 runs it, and two things are new.
 (1) THE ROSTER ROOT (FOR HCK2 21:46:21Z): when --for is not given, the forensics root is VOLAT_FOR from the environment (the build job
     sets it to the 37-coin root), else v17's default; --workers is 2 by default (v21's).
 (2) CLOCK, per day, blocking (the one clock: the JUDGE's rule quoted in hb/JUDGE.txt FOR CLK 14:10:50Z, one 5-second base grid aligned to
     00:00:00 UTC, every as_of on that grid; FOR HCK2 21:44:51Z; FOR CLK 17:09:32Z (2)): every row of every part, read from its file:
     K1  a row whose as_of_us is a multiple of 5,000,000 is ON the clock;
     K2  a row off it carrying 'fid=<fid>' (a fire's own moment) or 'pid=<pid>' (a position's, Y1 and COIN_C5 positions_off) is AT_FIRE:
         counted per name and part, a NOTE;
     K3  a row off it carrying neither: FAULT CLOCK_OFF_GRID, one row per (producer, name) with its count, coins and first as_of; a
         (producer, name) of the KNOWN list (--clock-known FILE: producer and name columns, or producer alone for every name) is a NOTE
         KNOWN instead (the JUDGE 17:09:32Z (2): 'HCK2 lists them as KNOWN');
     K4  the rows carrying 'AT:<us>' (their own moment kept in the flags) are counted.
     The verdict: FAIL with any FAULT; CLOCK is in the seal (v21's nine and CLOCK: ten blocking checks). The count per part is kept in
     <cache>/<F>/CLOCK_<P>_<file sha16>_<this file's sha16>.pkl and reused while the file is the same.
USE: every mode of v21; python3 day_complete_v22.py <D> [<D2>] ... [--clock-known FILE]; --selftest runs v21's and the CLOCK selftest.
"""
import sys, os, re, gzip, glob, hashlib, collections, time, datetime, importlib.util, pickle, tempfile, shutil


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
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v21.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
V21_FILE, V21_SHA16 = os.path.join(CODE, 'day_complete_v21.py'), '53bc3823d0b94a34'


def _load(name, path, want):
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V21 = _load('day_complete_v21', V21_FILE, V21_SHA16)          # v21 loads v20 (and v20 v19, v19 v17 ...), each by sha16
V20, V19, V17 = V21.V20, V21.V19, V21.V17
CHECKS_DAY = V21.CHECKS_DAY + ('CLOCK',)
SEAL_CHECKS = V21.SEAL_CHECKS + ('CLOCK',)
OPTS = V21.OPTS + ('--clock-known',)
TICK = 5 * 10 ** 6
ROOT = V21.ROOT


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def on_clock(s):
    """K1 on the as_of text: a multiple of 5,000,000 exactly when its last 7 digits are 0000000 or 5000000 (10 ** 7 = 2 x 5,000,000)"""
    s = s.strip()
    if len(s) < 7:
        return s.lstrip(b'-') in (b'0',) or (s.isdigit() and int(s) % TICK == 0)
    return s.endswith(b'000000') and s[-7:-6] in (b'0', b'5')


def clock_part(path):
    """{name: [rows, on, fid, pid, off, at, coins off (set), first off as_of]} of one part file (its banner and header lines skipped)"""
    out = {}
    with gzip.open(path, 'rb') as fh:
        for line in fh:
            if line[:1] == b'#':
                continue                                                     # the banner (UI_DATA_INTERFACE_V2 section 2)
            f = line.split(b'\t', 3)
            if len(f) < 4 or f[2] == b'as_of_us':
                continue                                                     # the header line
            a = out.get(f[0])
            if a is None:
                a = out[f[0]] = [0, 0, 0, 0, 0, 0, set(), None]
            a[0] += 1
            fl = line.rstrip(b'\n').rsplit(b'\t', 1)[-1]
            if b'AT:' in fl:
                a[5] += 1
            if on_clock(f[2]):
                a[1] += 1
            elif b'fid=' in fl:
                a[2] += 1
            elif b'pid=' in fl:
                a[3] += 1
            else:
                a[4] += 1; a[6].add(f[1].decode('utf-8', 'replace'))
                if a[7] is None:
                    a[7] = int(f[2])
    return dict((k.decode('utf-8', 'replace'), v) for k, v in out.items())


def read_known(spec):
    """the KNOWN list: {(producer, name)} and {producer} (a row naming no name: every name of it)"""
    names, prods = set(), set()
    if spec:
        for line in open(spec, encoding='utf-8'):
            if line.startswith('#') or not line.strip():
                continue
            f = line.rstrip('\n').split('\t')
            if f[0] == 'producer':
                continue
            if len(f) > 1 and f[1].strip() not in ('', '-', '*'):
                names.add((f[0].strip(), f[1].strip()))
            else:
                prods.add(f[0].strip())
    return names, prods


def clock_rows(P, cnt, known):
    """the CLOCK rows of one part from its counts: K3 a FAULT (or a NOTE KNOWN) per name off the clock without fid= or pid=; one NOTE a part"""
    rows = []; kn, kp = known; tot = [0] * 6
    for name in sorted(cnt):
        a = cnt[name]
        for i in range(6):
            tot[i] += a[i]
        if a[4]:
            k = (P, name) in kn or P in kp
            rows.append(('CLOCK', 'K3', P, name, '', '%s %d of %d rows off the 5 s clock without fid= or pid= on %d coins (%s); first as_of %s' % (
                'KNOWN:' if k else 'CLOCK_OFF_GRID:', a[4], a[0], len(a[6]), ' '.join(sorted(a[6])[:6]), a[7]),
                'AT_FIRE fid= %d, pid= %d; AT: %d' % (a[2], a[3], a[5]), 'NOTE' if k else 'FAULT'))
    rows.append(('CLOCK', 'K0', P, '', '', 'rows %d: on the clock %d, AT_FIRE fid= %d, AT_FIRE pid= %d, off without either %d; with AT: %d; names %d' % (
        tot[0], tot[1], tot[2], tot[3], tot[4], tot[5], len(cnt)), '', 'NOTE'))
    return rows


def clock_task(job):
    F, P, path, fs, cdir, me = job; t0 = time.time()
    pk = os.path.join(cdir, F, 'CLOCK_%s_%s_%s.pkl' % (P, fs, me)) if cdir else None
    if pk and os.path.isfile(pk):
        with open(pk, 'rb') as fh:
            return {'F': F, 'P': P, 'cnt': pickle.load(fh), 'scan': 'cache', 'seconds': round(time.time() - t0, 1)}
    cnt = clock_part(path)
    if pk:
        os.makedirs(os.path.dirname(pk), exist_ok=True)
        try:
            with open(pk, 'xb') as fh:
                pickle.dump(cnt, fh)
        except FileExistsError:
            pass
    return {'F': F, 'P': P, 'cnt': cnt, 'scan': 'scanned', 'seconds': round(time.time() - t0, 1)}


def clock_days(days, workers, cache):
    """CLOCK on each day of days [(F, ctx, sh, res, find, v)]: its rows into find, its verdict into v['CLOCK']; the words"""
    t0 = time.time(); me = _sha16(os.path.abspath(__file__)); known = read_known(opt('--clock-known')); info = []
    jobs = [(d[0], P, os.path.join(ROOT[0], d[0], '%s.tsv.gz' % P), (d[3][P].get('meta') or {}).get('file_sha16', 'nosha'), cache, me)
            for d in days for P in sorted(d[3]) if os.path.isfile(os.path.join(ROOT[0], d[0], '%s.tsv.gz' % P))]
    out = V20._pool(clock_task, jobs, workers)
    for F, ctx, sh, res, find, v in days:
        rows = []
        for r in sorted((r for r in out if r['F'] == F), key=lambda r: r['P']):
            rows += clock_rows(r['P'], r['cnt'], known)
        find += rows; nf = sum(1 for x in rows if x[7] == 'FAULT'); nk = sum(1 for x in rows if x[1] == 'K3' and x[7] == 'NOTE')
        v['CLOCK'] = ('FAIL' if nf else 'PASS', nf)
        tot = [sum(int(re.search(r'%s (\d+)' % w, x[5]).group(1)) for x in rows if x[1] == 'K0') for w in ('on the clock', 'AT_FIRE fid=', 'AT_FIRE pid=', 'off without either')]
        info.append('%s CLOCK %s (%d FAULT, %d KNOWN; rows on the clock %d, AT_FIRE fid= %d, pid= %d, off %d)' % (F, v['CLOCK'][0], nf, nk, tot[0], tot[1], tot[2], tot[3]))
        print('DAY %s: CLOCK %s (%d FAULT: %s; %d KNOWN) parts %d' % (F, v['CLOCK'][0], nf, V17.why_of(rows, 'CLOCK', 8), nk, sum(1 for x in rows if x[1] == 'K0'))); sys.stdout.flush()
    print('CLOCK: %d parts in %.1f s (%d from the cache)' % (len(jobs), time.time() - t0, sum(1 for r in out if r['scan'] == 'cache'))); sys.stdout.flush()
    return 'CLOCK: ' + '; '.join(info)


_H21 = V21.health_days


def health_days(days, workers, cache, regspec):
    """v21's (HEALTH with the fold, then EDITION), then CLOCK"""
    return _H21(days, workers, cache, regspec) + '; ' + clock_days(days, workers, cache)


SEAL = [None]


def board(F2, only, days, pv, pfind, written):
    """v21's board lines with CLOCK beside and in the seal; the seal word kept in SEAL[0] (the exit code)"""
    hb = opt('--board')
    if not F2 or only:
        return
    (Fa, ca, sa, ra, fa, va), (Fb, cb, sb, rb, fb, vb) = days
    lines = []; absent = {F: sorted(x[2] for x in fx if x[0] == 'COVERAGE' and x[1] == 'A1' and x[7] == 'FAULT') for F, fx in ((Fa, fa), (Fb, fb))}
    wait = '; '.join('%s lacks %d producers (%s)' % (F, len(v), ' '.join(v[:12])) for F, v in absent.items() if v); seal = []
    now = lambda: datetime.datetime.utcnow().strftime('%a %b %d %H:%M:%S UTC %Y')
    for c, name in (('COVERAGE', 'COVERAGE'), ('STAMPS', 'STAMPS'), ('MIDNIGHT', 'MIDNIGHT'), ('DAY_TO_DAY', 'DAY TO DAY'), ('STREAMS', 'STREAMS'),
                    ('LOOKAHEAD', 'LOOKAHEAD'), ('IDENTITY', 'IDENTITY'), ('FIFTHS', 'FIFTHS'), ('HEALTH', 'HEALTH'), ('EDITION', 'EDITION'), ('CLOCK', 'CLOCK')):
        wt = ''
        if c in pv:
            ok, why = pv[c][0] == 'PASS', '%d FAULT on the pair (%s)' % (pv[c][1], V17.why_of(pfind, c)); st = [pv[c][0]]
        else:
            ok = va[c][0] == 'PASS' and vb[c][0] == 'PASS'; st = [va[c][0], vb[c][0]]
            wy = V20.fwhy if c == 'FIFTHS' else (lambda f: V17.why_of(f, c))
            if c == 'HEALTH':
                wy = lambda f: '%d metrics; by producer %s' % (sum(1 for x in f if x[0] == 'HEALTH' and x[7] == 'FAULT'), V17.why_of(f, 'HEALTH', 8))
            if c == 'EDITION':
                wy = lambda f: '; '.join(x[5] for x in f if x[0] == 'EDITION' and x[7] == 'FAULT')[:600] or '-'
            why = '%s %d FAULT (%s), %s %d FAULT (%s)' % (Fa, va[c][1], wy(fa), Fb, vb[c][1], wy(fb))
            if not ok and 'FAIL' not in (va[c][0], vb[c][0]):
                wt = 'WAIT: %s %s, %s %s (not run in full: the NOT RUN rows of the registers)' % (Fa, va[c][0], Fb, vb[c][0])
        if c in SEAL_CHECKS:
            seal.append((name, 'FAIL' if 'FAIL' in st else ('PASS' if all(s == 'PASS' for s in st) else 'WAIT')))
        bw = ('REVIEW: ' + why + ' (to the review, never blocks a seal: O2 A)') if c == 'DAY_TO_DAY' else ('FAIL: ' + why)
        word = ('WAIT: ' + wait) if wait else (wt or ('PASS' if ok else bw + '; rows in ' + ', '.join(os.path.basename(p) for p in written[:3])))
        if c == 'FIFTHS':
            al = [sum(1 for x in f if x[0] == 'FIFTHS' and x[7] == 'ALARM') for f in (fa, fb)]
            word += '; TYPE_CHANGED %d and %d ALARM (C4, to the review, never blocks)' % tuple(al)
        lines.append('%s XDAY FINAL %s %s' % (now(), name, word))
    sf = [n for n, s in seal if s == 'FAIL']; sw = [n for n, s in seal if s == 'WAIT']
    sword = ('WAIT: ' + wait) if wait else (('FAIL: ' + ' '.join(sf)) if sf else (('WAIT: ' + ' '.join(sw)) if sw else 'PASS'))
    SEAL[0] = sword.split(':')[0]
    lines.append('%s XDAY FINAL SEAL %s (the %d blocking checks on %s and %s: %s; DAY TO DAY %d FAULT to the review, never blocking: O2 A)' % (
        now(), sword, len(seal), Fa, Fb, ', '.join('%s %s' % ns for ns in seal), pv.get('DAY_TO_DAY', ('', 0))[1]))
    for l in lines:
        print(l)
    if hb:
        with open(hb, 'a') as fh:
            fh.write(''.join(l + '\n' for l in lines))
        print('BOARD %d lines appended to %s' % (len(lines), hb))


V20.CHECKS_DAY, V20.SEAL_CHECKS, V20.health_days, V20.board = CHECKS_DAY, SEAL_CHECKS, health_days, board
V20.__file__ = os.path.abspath(__file__)      # the registers, report and board name the file that runs: this one


# ---------------------------------------------------------------- the CLOCK selftest: a synthetic part, quiet rows and one plant per rule
def _gz(path, rows):
    with gzip.open(path, 'xb') as fh:
        fh.write(b'# l0b TEST banner (selftest)\n')
        fh.write(b'name\tcoin\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n')
        for r in rows:
            fh.write(('\t'.join(str(x) for x in r) + '\n').encode())


def clock_selftest():
    ok = True; L = []; tmp = tempfile.mkdtemp(prefix='hck2_v22_st_'); d0 = 1784505600 * 10 ** 6       # 2026-07-20 00:00:00 UTC
    base = [('X.S01', c, d0 + k * 60 * 10 ** 6, '1', d0 + k * 60 * 10 ** 6, 0, '', '') for c in ('AAA', 'BBB') for k in range(0, 1440, 97)]
    base += [('X.S02', 'AAA', d0 + 123456789, '2', d0 + 123456789, 0, '', 'FIRE:F1,STEP:E,fid=F1')]           # off the clock, a fire's own moment
    base += [('X.S03.positions_off', 'BBB', d0 + 7654321, '3', d0 + 7654321, 0, '', 'pid=BBB|7|L')]           # off the clock, a position's
    base += [('X.S04', 'AAA', d0 + 15 * 10 ** 6, '4', d0 + 15 * 10 ** 6, 0, '', 'AT:%d' % (d0 + 12345678))]     # on the clock, its moment in AT:
    cases = [('clean', [], (set(), set()), set()),
             ('a row off the clock without an id', [('X.S05', 'AAA', d0 + 61 * 10 ** 6 + 1, '5', d0 + 61 * 10 ** 6 + 1, 0, '', '')], (set(), set()), {('K3', 'X.S05')}),
             ('the same row, its name KNOWN', [('X.S05', 'AAA', d0 + 61 * 10 ** 6 + 1, '5', d0 + 61 * 10 ** 6 + 1, 0, '', '')], ({('X', 'X.S05')}, set()), set()),
             ('the same row, its producer KNOWN', [('X.S05', 'AAA', d0 + 61 * 10 ** 6 + 1, '5', d0 + 61 * 10 ** 6 + 1, 0, '', '')], (set(), {'X'}), set()),
             ('a minute row 2.5 s late', [('X.S01', 'CCC', d0 + 2500000, '1', d0 + 2500000, 0, '', 'STEP:M1')], (set(), set()), {('K3', 'X.S01')})]
    try:
        for i, (pid, add, known, want) in enumerate(cases):
            p = os.path.join(tmp, 'X_%d.tsv.gz' % i); _gz(p, base + add); cnt = clock_part(p); rows = clock_rows('X', cnt, known)
            got = set((x[1], x[3]) for x in rows if x[7] == 'FAULT'); k0 = [x for x in rows if x[1] == 'K0'][0][5]
            good = got == want and 'AT_FIRE fid= 1' in k0 and 'AT_FIRE pid= 1' in k0 and 'with AT: 1' in k0; ok = ok and good
            L.append('CLOCK SELFTEST %s: %s; want %s; got %s; %s' % (pid, ('QUIET' if not want else 'CAUGHT') if good else 'NOT AS WANTED', sorted(want), sorted(got), k0))
        for s, w in ((b'1784505600000000', True), (b'1784505605000000', True), (b'1784505602500000', False), (b'1784505600000001', False), (b'1784505660000000', True)):
            good = on_clock(s) == w and (int(s) % TICK == 0) == w; ok = ok and good
            L.append('CLOCK SELFTEST K1 %s: %s' % (s.decode(), 'AS WANTED' if good else 'NOT AS WANTED'))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    L.append('CLOCK SELFTEST %s: %d cases' % ('PASS' if ok else 'FAIL', len(cases) + 5)); print('\n'.join(L)); return ok


def main():
    if '--selftest' in sys.argv:
        a = V20.selftest(); b = V20.health_selftest(); c = V21.edition_selftest(); d = V21.fold_selftest(); e = clock_selftest()
        print('V22 SELFTEST %s (v20 FIFTHS %s, v20 HEALTH %s, v21 EDITION %s, v21 FOLD %s, CLOCK %s)' % tuple(('PASS' if x else 'FAIL') for x in (a and b and c and d and e, a, b, c, d, e)))
        return 0 if a and b and c and d and e else 1
    if any(k in sys.argv for k in ('--editions', '--fifths', '--prove', '--fifths-proof', '--plant-health', '--prove-health')):
        return V21.main()
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] not in OPTS]
    F1 = args[0]; F2 = args[1] if len(args) > 1 else None
    root = opt('--root') or V17.first_dir(V17.ROOTS); ssd = os.path.dirname(root); ROOT[0] = root
    fr = opt('--for') or os.environ.get('VOLAT_FOR') or V17.first_dir(V17.FORS)            # (1) FOR HCK2 21:46:21Z
    print('V22 roster root %s (%s)' % (fr, '--for' if opt('--for') else ('VOLAT_FOR' if os.environ.get('VOLAT_FOR') else 'the default'))); sys.stdout.flush()
    code_dir = os.path.abspath(opt('--code') or CODE)
    if opt('--code'):
        V17.REG = os.path.abspath(os.path.join(code_dir, '..', 'registers')); V17.CATALOGUE = os.path.join(V17.REG, 'L0B_METRIC_CATALOGUE_V2.tsv')
        V17.MIDNIGHT_RULES = None; V17.REASONS = None
    V17.MIDNIGHT_RULES = opt('--midnight-cards') or V17.MIDNIGHT_RULES; V17.REASONS = opt('--reasons') or V17.REASONS
    days, pfind, pv, written = V20.run(F1, F2, root, fr, opt('--cache') or os.path.join(ssd, 'judge_scratch', 'work_XDAY', 'cache'), opt('--reg') or V17.REG,
        opt('--md') or os.path.join(fr, 'judge1_20260906', 'work', '_judge_scratch'), opt('--full') or os.path.join(ssd, 'judge_scratch', 'work_XDAY'),
        int(opt('--workers', '2')), opt('--cat') or V17.CATALOGUE, opt('--label', ''), [p for p in (opt('--parts') or '').split(',') if p], code_dir, None,
        [d for d in (opt('--history') or '').split(',') if d], opt('--fifths-types'))
    if SEAL[0] is None:
        st = [d[5][c][0] for d in days for c in SEAL_CHECKS if c in d[5]]; SEAL[0] = 'FAIL' if 'FAIL' in st else ('PASS' if all(s == 'PASS' for s in st) else 'WAIT')
    print('V22 SEAL %s' % SEAL[0])
    return {'PASS': 0, 'FAIL': 5}.get(SEAL[0], 6)


if __name__ == '__main__':
    sys.exit(main())
