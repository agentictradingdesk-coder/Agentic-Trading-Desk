#!/usr/bin/env python3
"""year_l0_v2.py (LAYERS, 11 Oct 2026, PAPER F258): = year_l0_v1.py (3f4ac5f858ac1260) with ONE addition and a 10th column (made by
make_year_l0_v2.py; read by run_day_v7.py --year):
  (C) close_ok(close_log, D): THE TEST CLOSE'S OWN STEPS ARE PART OF THE VERDICT (ARCH 11:42:18Z condition (1): the real path's steps
      run on every year day, the day check among them). A test day's close (day_build_v58 closeday with close_steps36) runs assemble,
      by coin, editions, seal, seal check, day complete (the day check, day_complete_v28) and then the compare with the version in
      force, each writing 'CLOSE <D> <step> rc <n> in <s> s' into work_DB2/<D>_<test>/JOB<J>_CLOSE.log. The seal comes BEFORE the day
      check, so a sealed test day does not say its day check passed (job 11130: 'CLOSE 20261008 day complete rc 5' after 'seal check
      rc 0', COVERAGE FAIL on its 4 members). Now each of the six steps must say rc 0, else the day FAILS; the day complete may fail
      only as the real path's close lets it (day_build_v58 line 2170, edition 47 (F), ruled (W) 03:47:50Z: its only verdict not PASS
      is LOOKAHEAD WAIT, PART W needs D+1; lookahead_only() below is that function, copied whole), and then the day passes with the
      note LOOKAHEAD_WAIT (its day check is due again after D+1, as on the real path); the compare is not judged (a year day has no
      version in force to compare with), its rc said. The day complete's text read is the close log between its 'seal check' line
      and its 'day complete' line (the tool's own output).
  YEAR_DAYS.tsv: a 10th column note (LOOKAHEAD_WAIT or -).
  CUT 2 (before any review or run): the layer 0 folder inside Y is named by the caller (l0=, default volat_l0b; the year's is ARCH's l0b,
      YEAR_START_V1 section 2: ${DATA_DRIVE}/volat_year52/l0b): check_root, published, previous_ok and publish take it.
EDITION 1: year_l0_v1.py (LAYERS, 11 Oct 2026, PAPER F258): THE YEAR'S LAYER 0 DAYS: CHECKED, PUBLISHED, RECORDED. ARCH 11:42:18Z chose way (B)
for the one command's year mode (run_day_v6 --year): each year day is built by the day build's TEST path (it can not write into the 2026
line by construction) with the year's layer 0 root as the members' root; then this module, in this order, on that sealed test day:
  verdict(tday, D, expected, pool_log)   ARCH's verdict of the day: every expected member 'MEMBER <P> <D> END ... rc 0' in the pool's log,
      its <P>.tsv.gz, parts/<P>.manifest.tsv and parts/<P>.inputs.tsv in the test day (and parts/<P>.coins.tsv with coins=True);
      MANIFEST_<D>.tsv names exactly the expected members; SEAL_<D>.tsv lists exactly their data files; a member more or less FAILS.
  publish(tday, Y, D, tag)   the test day hard-linked file by file into Y/volat_l0b/<D>_<tag> (the same drive; a NEW folder: one there
      STOPS), every file and folder of it read-only as the real path leaves a sealed day; Y/volat_l0b/_r2roots/<D>_<tag>/<D> ->
      ../../<D>_<tag> as the real path makes it; then the pointer Y/volat_l0b/<D> -> <D>_<tag>: a symlink made under a temporary name and
      renamed onto a name that does not exist (checked right before; one there STOPS). The test day stays as the record.
  record(Y, row)   one line appended to Y/YEAR_DAYS.tsv (O_APPEND, never rewritten): utc, day, tag, verdict, seal sha16, files, bytes,
      test day, job.
And before a day: check_root(Y, job) (Y is the year's root: absolute; not volat_l0b, volat_l05, volat_lyr or inside them; made on first use
with Y/YEAR_ROOT.txt saying what it is and the job; an existing Y without that file STOPS) and previous_ok(Y, D) (the day before is
published: its pointer to a version holding SEAL_<D-1>.tsv, and its YEAR_DAYS.tsv row PASS).
Nothing is written but under Y (and the test day's modes: its files are the published ones).
  python3 year_l0_v1.py --selftest"""
import datetime, hashlib, os, re, stat, sys, tempfile, time

FORBIDDEN = ('${DATA_DRIVE}/volat_l0b', '${DATA_DRIVE}/volat_l05', '${DATA_DRIVE}/volat_lyr', '${DATA_DRIVE}/volat_lyr_mod',
             '${DATA_DRIVE}/volat_l0b_old')
MARK = 'YEAR_ROOT.txt'
DAYS = 'YEAR_DAYS.tsv'
L0 = 'volat_l0b'                                                                         # cut 2: the layer 0 folder's name in Y
COLS = ('utc', 'day', 'tag', 'verdict', 'seal_sha16', 'files', 'bytes', 'test_day', 'job', 'note')               # edition 2: note
CLOSE_STEPS = ('assemble', 'by coin', 'editions', 'seal', 'seal check', 'day complete')                     # edition 2 (C)


class YearStop(Exception):
    """the year's day can not go on: nothing more is done for it, and the range stops"""


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()[:16]


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(k)).strftime('%Y%m%d')


def inside(p, q):
    p, q = os.path.normpath(p), os.path.normpath(q)
    return p == q or p.startswith(q + '/')


def check_root(Y, job, forbidden=FORBIDDEN, l0=L0):
    if not os.path.isabs(Y):
        raise YearStop('the year root %s is not an absolute path' % Y)
    for f in forbidden:
        if inside(Y, f) or inside(f, Y):
            raise YearStop('the year root %s is or holds a root in force (%s)' % (Y, f))
    if os.path.lexists(Y):
        if not os.path.isfile(os.path.join(Y, MARK)):
            raise YearStop('%s exists without %s: not a year root this command made' % (Y, MARK))
    else:
        os.makedirs(os.path.join(Y, l0, '_r2roots'))
        with open(os.path.join(Y, MARK), 'x') as f:
            f.write('# the year\'s layer 0 root (%s inside), made by run_day_v7 --year, job %s, %s; days published by year_l0_v2.py\n' % (l0, 
                job, datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')))
    for sub in (l0, l0 + '/_r2roots'):
        if not os.path.isdir(os.path.join(Y, sub)):
            raise YearStop('%s has no %s' % (Y, sub))
    return os.path.join(Y, l0)


def rows(Y):
    p = os.path.join(Y, DAYS)
    if not os.path.exists(p):
        return []
    out = []
    for l in open(p):
        if l.startswith('#') or l.startswith('utc\t') or not l.strip():
            continue
        out.append(dict(zip(COLS, l.rstrip('\n').split('\t'))))
    return out


def published(Y, D, l0=L0):
    """the version folder of D in Y when its pointer stands and it is sealed, else None"""
    ptr = os.path.join(Y, l0, D)
    if not os.path.islink(ptr):
        return None
    v = os.path.realpath(ptr)
    return v if os.path.isfile(os.path.join(v, 'SEAL_%s.tsv' % D)) else None


def previous_ok(Y, D, l0=L0):
    P = shift(D, -1)
    if not published(Y, P, l0):
        raise YearStop('the day before, %s, is not published in %s' % (P, Y))
    if not any(r['day'] == P and r['verdict'] == 'PASS' for r in rows(Y)):
        raise YearStop('the day before, %s, has no PASS row in %s' % (P, os.path.join(Y, DAYS)))
    return P


def seal_rows(tday, D):
    p = os.path.join(tday, 'SEAL_%s.tsv' % D)
    if not os.path.isfile(p):
        return None, None
    lines = open(p).read().splitlines()
    head = lines[0] if lines and lines[0].startswith('#') else ''
    body = [l.split('\t') for l in lines if l and not l.startswith('#') and not l.startswith('path\t')]
    return head, {x[0]: (int(x[1]), x[2]) for x in body if len(x) == 3}


def manifest_producers(tday, D):
    p = os.path.join(tday, 'MANIFEST_%s.tsv' % D)
    if not os.path.isfile(p):
        return None
    out = []
    for l in open(p):
        if l.startswith('#') or l.startswith('producer\t') or not l.strip():
            continue
        out.append(l.split('\t')[0])
    return out


def verdict(tday, D, expected, pool_log, coins=False):
    """ARCH's verdict of the test day: (True or False, [lines])"""
    E = sorted(set(expected)); bad = []
    log = open(pool_log, errors='replace').read() if os.path.isfile(pool_log) else ''
    for P in E:
        m = re.findall(r'^MEMBER %s %s END \S+ rc (-?\d+)' % (re.escape(P), D), log, re.M)
        if not m or m[-1] != '0':
            bad.append('MEMBER %s: %s' % (P, 'no END line in the pool log' if not m else 'rc %s' % m[-1]))
        for f in ['%s.tsv.gz' % P, 'parts/%s.manifest.tsv' % P, 'parts/%s.inputs.tsv' % P] + (['parts/%s.coins.tsv' % P] if coins else []):
            if not os.path.isfile(os.path.join(tday, f)):
                bad.append('FILE %s: missing' % f)
    mp = manifest_producers(tday, D)
    if mp is None:
        bad.append('MANIFEST_%s.tsv: missing' % D)
    elif sorted(mp) != E:
        bad.append('MANIFEST_%s.tsv: %s more, %s missing' % (D, ','.join(sorted(set(mp) - set(E))) or 'none', ','.join(sorted(set(E) - set(mp))) or 'none'))
    head, sr = seal_rows(tday, D)
    if sr is None:
        bad.append('SEAL_%s.tsv: missing' % D)
    else:
        data = sorted(p[:-7] for p in sr if '/' not in p and p.endswith('.tsv.gz'))
        if data != E:
            bad.append('SEAL_%s.tsv: data files %s more, %s missing' % (D, ','.join(sorted(set(data) - set(E))) or 'none', ','.join(sorted(set(E) - set(data))) or 'none'))
    ok = not bad
    return ok, ['VERDICT %s %s: %d expected members, %s' % (D, 'PASS' if ok else 'FAIL', len(E), 'each rc 0, its files, the manifest and the seal exactly them' if ok else '%d faults' % len(bad))] + bad


def lookahead_only(D, text):
    """edition 47 (F): True when the day check's text of D says PASS for every check but LOOKAHEAD, which says WAIT, and SEAL WAIT
    (day_build_v58.py line 2130, copied whole: the real path's rule)"""
    pairs = []
    for l in text.splitlines():
        if l.startswith('DAY %s: ' % D):
            pairs += re.findall(r'\b([A-Z][A-Z0-9_]*) ([A-Z]+) \(', l)
    bad = [p for p in pairs if p[1] != 'PASS']
    return (len(pairs) >= 3 and bad == [('LOOKAHEAD', 'WAIT')] and re.search(r'^\S* ?SEAL WAIT\s*$', text, re.M) is not None
            and re.search(r'\b(FAIL|STOP|ERROR|Traceback)\b', text) is None)


def close_ok(close_log, D):
    """edition 2 (C): the test close's steps from its log -> (True or False, [lines], note: LOOKAHEAD_WAIT or -)"""
    if not os.path.isfile(close_log):
        return False, ['CLOSE %s FAIL: no close log %s' % (D, close_log)], '-'
    lines = open(close_log, errors='replace').read().splitlines()
    rx = re.compile(r'^CLOSE %s (.+?) rc (-?\d+) in ' % D)
    got, at = {}, {}
    for i, l in enumerate(lines):
        m = rx.match(l)
        if m:
            got[m.group(1)] = int(m.group(2)); at[m.group(1)] = i
    bad, out, note = [], [], '-'
    for s in CLOSE_STEPS:
        if s not in got:
            bad.append('CLOSE %s %s: not run (no line)' % (D, s))
        elif got[s] != 0:
            if s == 'day complete' and 'seal check' in at and lookahead_only(D, '\n'.join(lines[at['seal check'] + 1:at[s]])):
                note = 'LOOKAHEAD_WAIT'
                out.append('CLOSE %s day complete rc %d: its only verdict not PASS is LOOKAHEAD WAIT (PART W needs D+1): passed as the real path\'s '
                           'close passes it (edition 47 (F)); its day check is due again after D+1' % (D, got[s]))
                continue
            bad.append('CLOSE %s %s: rc %d' % (D, s, got[s]))
    if 'compare' in got:
        out.append('CLOSE %s compare rc %d: not judged (a year day has no version in force to compare with)' % (D, got['compare']))
    ok = not bad
    return ok, ['CLOSE %s %s: %s' % (D, 'PASS' if ok else 'FAIL', ', '.join('%s rc %s' % (s, got.get(s, '-')) for s in CLOSE_STEPS))] + out + bad, note


def publish(tday, Y, D, tag, l0=L0):
    """the sealed test day into Y/volat_l0b/<D>_<tag> by hard links, read-only, its _r2roots link, then the pointer <D>"""
    root = os.path.join(Y, l0); v = os.path.join(root, '%s_%s' % (D, tag)); ptr = os.path.join(root, D)
    if not os.path.isfile(os.path.join(tday, 'SEAL_%s.tsv' % D)):
        raise YearStop('the test day %s is not sealed' % tday)
    if os.path.lexists(v) or os.path.lexists(ptr):
        raise YearStop('%s or its pointer %s is already there: nothing is written over a day' % (v, ptr))
    if os.stat(tday).st_dev != os.stat(root).st_dev:
        raise YearStop('the test day %s and the year root %s are not on one drive: no hard links' % (tday, root))
    os.mkdir(v); n = 0; b = 0
    for dp, ds, fs in os.walk(tday):
        ds.sort(); rel = os.path.relpath(dp, tday)
        dst = v if rel == '.' else os.path.join(v, rel)
        if rel != '.':
            os.mkdir(dst)
        for f in sorted(fs):
            s = os.path.join(dp, f)
            if os.path.islink(s):
                raise YearStop('the test day holds a link %s: not published' % s)
            os.link(s, os.path.join(dst, f)); n += 1; b += os.path.getsize(s)
    for dp, ds, fs in os.walk(v, topdown=False):
        for f in fs:
            p = os.path.join(dp, f); os.chmod(p, os.stat(p).st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
        os.chmod(dp, os.stat(dp).st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    r2 = os.path.join(root, '_r2roots', '%s_%s' % (D, tag))
    os.mkdir(r2); os.symlink(os.path.join('..', '..', '%s_%s' % (D, tag)), os.path.join(r2, D))
    tmp = os.path.join(root, '.%s.tmp%d' % (D, os.getpid()))
    os.symlink('%s_%s' % (D, tag), tmp)
    if os.path.lexists(ptr):
        os.unlink(tmp); raise YearStop('the pointer %s appeared meanwhile: not replaced' % ptr)
    os.rename(tmp, ptr)
    if published(Y, D, l0) != os.path.realpath(v):
        raise YearStop('the pointer %s does not lead to the sealed %s' % (ptr, v))
    return v, n, b


def record(Y, row):
    p = os.path.join(Y, DAYS)
    fd = os.open(p, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        if os.fstat(fd).st_size == 0:
            os.write(fd, ('# YEAR_DAYS: one line per year day this command published or refused (year_l0_v1.py)\n' + '\t'.join(COLS) + '\n').encode())
        os.write(fd, ('\t'.join(str(row.get(c, '-')) for c in COLS) + '\n').encode())
    finally:
        os.close(fd)


def selftest():
    ok = []

    def T(name, f):
        try:
            v = f()
        except Exception as e:
            v = False; name += ' (%s: %s)' % (type(e).__name__, e)
        ok.append((name, bool(v)))

    def stops(f, word):
        try:
            f()
        except YearStop as e:
            return word in str(e)
        return False

    with tempfile.TemporaryDirectory() as t:
        Y = os.path.join(t, 'year52')

        def day(D, members, extra=(), seal=True, drop=None):
            td = os.path.join(t, 'drivers_y%s' % D, 'r2_l0b', D); os.makedirs(os.path.join(td, 'parts')); os.makedirs(os.path.join(td, 'by_coin'))
            for P in list(members) + list(extra):
                if P != drop:
                    open(os.path.join(td, P + '.tsv.gz'), 'w').write(P)
                for k in ('manifest', 'inputs'):
                    open(os.path.join(td, 'parts', '%s.%s.tsv' % (P, k)), 'w').write(k)
            open(os.path.join(td, 'by_coin', 'BTC.tsv.gz'), 'w').write('b')
            open(os.path.join(td, 'MANIFEST_%s.tsv' % D), 'w').write('# m\nproducer\tedition\n' + ''.join('%s\te\n' % P for P in list(members) + list(extra)))
            if seal:
                fs = []
                for dp, ds, ff in os.walk(td):
                    for f in ff:
                        fs.append(os.path.relpath(os.path.join(dp, f), td))
                open(os.path.join(td, 'SEAL_%s.tsv' % D), 'w').write('# era TARDIS; l0b seal x; day %s\npath\tsize\tsha16\n' % D + ''.join(
                    '%s\t%d\t%s\n' % (f, os.path.getsize(os.path.join(td, f)), sha16(os.path.join(td, f))) for f in sorted(fs)))
            lg = os.path.join(t, 'pool_%s.log' % D)
            open(lg, 'w').write(''.join('MEMBER %s %s END 10:00:00 rc 0 in 1.0 s, cpu 1.0 s\n' % (P, D) for P in list(members) + list(extra)))
            return td, lg
        E = ['A1', 'C6', 'FIFTHS']
        T('check_root: makes the root with its mark', lambda: check_root(Y, 1) == os.path.join(Y, 'volat_l0b') and os.path.isfile(os.path.join(Y, MARK)))
        T('check_root: the root in force and a folder inside it STOP', lambda: stops(lambda: check_root('${DATA_DRIVE}/volat_l0b', 1), 'in force')
          and stops(lambda: check_root('${DATA_DRIVE}/volat_l0b/x', 1), 'in force') and stops(lambda: check_root('${DATA_DRIVE}', 1), 'holds'))
        os.makedirs(os.path.join(t, 'other'))
        T('check_root: a folder without the mark STOPS', lambda: stops(lambda: check_root(os.path.join(t, 'other'), 1), 'without'))
        td, lg = day('20250910', E)
        T('verdict PASS: every expected member rc 0, its files, the manifest and the seal exactly them', lambda: verdict(td, '20250910', E, lg)[0])
        td2, lg2 = day('20250911', E, extra=['TRUTH_PATH'])
        T('verdict FAIL: a 39th member (in the manifest and the seal)', lambda: (lambda r: not r[0] and any('TRUTH_PATH more' in x for x in r[1]))(verdict(td2, '20250911', E, lg2)))
        td3, lg3 = day('20250912', E, drop='C6')
        T('verdict FAIL: a member\'s data file missing (and not in the seal)', lambda: (lambda r: not r[0] and any('FILE C6.tsv.gz' in x for x in r[1]))(verdict(td3, '20250912', E, lg3)))
        open(lg, 'a').write('MEMBER FIFTHS 20250910 END 10:01:00 rc 1 in 1.0 s\n')
        T('verdict FAIL: a member\'s last END line rc 1', lambda: (lambda r: not r[0] and any('MEMBER FIFTHS: rc 1' in x for x in r[1]))(verdict(td, '20250910', E, lg)))
        T('verdict with coins: a missing coins file FAILS', lambda: not verdict(td2, '20250911', E + ['TRUTH_PATH'], lg2, coins=True)[0])
        v, n, b = publish(td, Y, '20250910', 'r52')
        T('publish: the 12 files hard-linked (same inodes), read-only, the pointer and the _r2roots link', lambda: (
            os.stat(os.path.join(v, 'A1.tsv.gz')).st_ino == os.stat(os.path.join(td, 'A1.tsv.gz')).st_ino
            and not os.access(os.path.join(v, 'parts', 'A1.manifest.tsv'), os.W_OK) and not (os.stat(v).st_mode & stat.S_IWUSR)
            and os.readlink(os.path.join(Y, 'volat_l0b', '20250910')) == '20250910_r52'
            and os.path.realpath(os.path.join(Y, 'volat_l0b', '_r2roots', '20250910_r52', '20250910')) == os.path.realpath(v)
            and published(Y, '20250910') == os.path.realpath(v) and n == 12))
        T('publish again: STOPS, nothing written over', lambda: stops(lambda: publish(td, Y, '20250910', 'r53'), 'already there'))
        tdu, lgu = day('20250913', E, seal=False)
        T('publish an unsealed day: STOPS', lambda: stops(lambda: publish(tdu, Y, '20250913', 'r52'), 'not sealed'))
        T('previous_ok: no row yet STOPS', lambda: stops(lambda: previous_ok(Y, '20250911'), 'no PASS row'))
        record(Y, dict(utc='u', day='20250910', tag='r52', verdict='PASS', seal_sha16='s', files=n, bytes=b, test_day=td, job=1))
        T('previous_ok: the day before published and PASS', lambda: previous_ok(Y, '20250911') == '20250910')
        T('previous_ok: two days later STOPS (the day before missing)', lambda: stops(lambda: previous_ok(Y, '20250912'), 'not published'))
        T('record: appended, the header once', lambda: (lambda x: x.count('utc\tday') == 1 and len(rows(Y)) == 1)(open(os.path.join(Y, DAYS)).read()))
        T('edition 2: the note column recorded and read back (- when the row has none)', lambda: rows(Y)[0]['note'] == '-' and (
            record(Y, dict(utc='u', day='20250911', tag='r52', verdict='PASS', note='LOOKAHEAD_WAIT')) or rows(Y)[1]['note'] == 'LOOKAHEAD_WAIT'))
        D8 = '20261008'
        real = ('CLOSE 20261008 assemble rc 0 in 0.0 s\nCLOSE 20261008 by coin rc 0 in 7.0 s\nCLOSE 20261008 editions rc 0 in 0.1 s\n'
                'SEALED 20261008: 94 files, 199134717 bytes, SEAL_20261008.tsv d0b89cb71cbf4a6f; chmod -R a-w rc 0\nCLOSE 20261008 seal rc 0 in 0.1 s\n'
                'SEAL OK 20261008: 94 files re-hashed, every one the same as at the seal; read-only: yes\nCLOSE 20261008 seal check rc 0 in 0.1 s\n')
        dc = lambda cov, la, seal: ('DAY 20261008: parts 4, rows 9407744, scanned 4, cached 0; COVERAGE %s (0) STAMPS PASS (0) STREAMS PASS (0)\n'
                                    'DAY 20261008: LOOKAHEAD %s (0) IDENTITY PASS (0)\nDAY 20261008: EDITION PASS (0 FAULT: -) in 0.0 s\nV22 SEAL %s\n' % (cov, la, seal))
        cw = lambda name, txt: (open(os.path.join(t, name), 'w').write(txt), os.path.join(t, name))[1]
        j11130 = cw('c11130.log', real + 'DAY 20261008: parts 4, rows 9407744, scanned 4, cached 0; COVERAGE FAIL (518375) STAMPS FAIL (6743) STREAMS PASS (0)\n'
                    'DAY 20261008: LOOKAHEAD PASS (0) IDENTITY PASS (0)\nDAY 20261008: HEALTH FAIL (124 FAULT, 0 ALARM, 0 OK, 924 not on the day)\n'
                    'V22 SEAL FAIL\nCLOSE 20261008 day complete rc 5 in 34.8 s\n')
        T('edition 2 (C): job 11130\'s close (its lines): sealed, its day check rc 5 (COVERAGE FAIL): the close FAILS', lambda: (lambda r: not r[0]
          and 'CLOSE 20261008 day complete: rc 5' in r[1] and r[1][0].startswith('CLOSE 20261008 FAIL: assemble rc 0'))(close_ok(j11130, D8)))
        cp = cw('cpass.log', real + dc('PASS', 'PASS', 'PASS') + 'CLOSE 20261008 day complete rc 0 in 30.0 s\nCLOSE 20261008 compare rc 1 in 2.0 s\n')
        T('edition 2 (C): the six steps rc 0, the compare rc 1: PASS, the compare said and not judged', lambda: (lambda r: r[0] and r[2] == '-'
          and any('compare rc 1: not judged' in x for x in r[1]))(close_ok(cp, D8)))
        cl = cw('clook.log', real + dc('PASS', 'WAIT', 'WAIT') + 'CLOSE 20261008 day complete rc 5 in 30.0 s\n')
        T('edition 2 (C): the day check\'s only verdict not PASS LOOKAHEAD WAIT (and SEAL WAIT): PASS as the real path, the note LOOKAHEAD_WAIT',
          lambda: (lambda r: r[0] and r[2] == 'LOOKAHEAD_WAIT')(close_ok(cl, D8)))
        ce = cw('clerr.log', real + dc('PASS', 'WAIT', 'WAIT') + 'Traceback (most recent call last): x\nCLOSE 20261008 day complete rc 5 in 30.0 s\n')
        T('edition 2 (C): LOOKAHEAD WAIT with a Traceback in the day check\'s text: FAIL', lambda: not close_ok(ce, D8)[0])
        cm = cw('cmiss.log', real.replace('CLOSE 20261008 by coin rc 0 in 7.0 s\n', '') + dc('PASS', 'PASS', 'PASS') + 'CLOSE 20261008 day complete rc 0 in 30.0 s\n')
        T('edition 2 (C): a step without its line (by coin): FAIL; no close log: FAIL', lambda: (lambda r: not r[0]
          and 'CLOSE 20261008 by coin: not run (no line)' in r[1])(close_ok(cm, D8)) and not close_ok(os.path.join(t, 'none.log'), D8)[0])
        cs = cw('cseal.log', real.replace('seal check rc 0', 'seal check rc 1') + dc('PASS', 'PASS', 'PASS') + 'CLOSE 20261008 day complete rc 0 in 30.0 s\n')
        T('edition 2 (C): the seal check rc 1: FAIL', lambda: (lambda r: not r[0] and 'CLOSE 20261008 seal check: rc 1' in r[1])(close_ok(cs, D8)))
        Y2 = os.path.join(t, 'volat_year52')
        T('cut 2: the folder named l0b: the root made with Y/l0b/_r2roots and its mark naming it', lambda: check_root(Y2, 2, l0='l0b') == os.path.join(Y2, 'l0b')
          and os.path.isdir(os.path.join(Y2, 'l0b', '_r2roots')) and not os.path.exists(os.path.join(Y2, 'volat_l0b')) and '(l0b inside)' in open(os.path.join(Y2, MARK)).read())
        tdb, lgb = day('20250914', E)
        vb, nb, bb = publish(tdb, Y2, '20250914', 'r52', l0='l0b')
        T('cut 2: published into Y/l0b: the pointer and the _r2roots link there, found there and not under volat_l0b', lambda: published(Y2, '20250914', 'l0b') == os.path.realpath(vb)
          and os.readlink(os.path.join(Y2, 'l0b', '20250914')) == '20250914_r52' and published(Y2, '20250914') is None
          and os.path.realpath(os.path.join(Y2, 'l0b', '_r2roots', '20250914_r52', '20250914')) == os.path.realpath(vb))
        record(Y2, dict(utc='u', day='20250914', tag='r52', verdict='PASS'))
        T('cut 2: previous_ok in Y/l0b', lambda: previous_ok(Y2, '20250915', 'l0b') == '20250914' and stops(lambda: previous_ok(Y2, '20250915'), 'not published'))
        T('cut 2: a year root made with one folder name and asked with another STOPS', lambda: stops(lambda: check_root(Y2, 3), 'has no volat_l0b'))
    for n_, v_ in ok:
        print('%s %s' % ('PASS' if v_ else 'FAIL', n_))
    print('UNITS year_l0_v2: %d PASS / %d FAIL' % (sum(1 for _, v_ in ok if v_), sum(1 for _, v_ in ok if not v_)))
    return 0 if all(v_ for _, v_ in ok) else 1


if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(selftest())
    print(__doc__)
