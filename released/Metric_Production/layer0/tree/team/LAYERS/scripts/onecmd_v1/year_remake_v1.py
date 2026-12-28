#!/usr/bin/env python3
"""year_remake_v1.py (LAYERS, 15 Oct 2026, PAPER F258): THE RE-MAKE OF A PUBLISHED YEAR DAY, for run_day_v34's cut 18 (the owner 06:33 Berlin:
'fix 10-12 October and re-run them'; FAILURES_V7 152; EDGE1 15 Oct 00:52:51Z (3) and (4)). Two functions:
  compare(tday, Y, D, l0, lax) -> (ok, lines, rows): every member file <P>.tsv.gz of D's version in force (Y/<l0>/<D>, by its pointer)
     against the test day's file of the same name: the lines after the '#' header lines must be the same bytes (sha256 of the stream;
     the header names the producer's edition, which a new edition changes). A member of the version in force that the test day lacks,
     or whose lines differ, FAILS, unless it is named in lax: then its differing lines are counted (and how many went from a value 0 to
     EMPTY BAD_INPUT or NO_LEVELS, ARCH's rule 18 for D1) and said, not failed. A member only in the test day is NEW (the members the
     version in force could not make). ok is True when nothing FAILS.
  publish_remake(tday, Y, D, tag, l0, YL) -> (v, files, bytes, old): year_l0_v2.publish over a day in force: the sealed test day made the
     new version Y/<l0>/<D>_<tag> by hard links, read-only, beside the old one (nothing moved, nothing deleted), its _r2roots link, then the
     pointer <D> replaced in ONE rename (atomic); STOP (YL.YearStop) when D is not published, when <D>_<tag> or its _r2roots link exists,
     when the test day is not sealed or not on the year's drive, or when the pointer changed meanwhile.
  python3 year_remake_v1.py --selftest     the units on a planted year root"""
import gzip, hashlib, os, shutil, stat, sys, tempfile

ZERO = ('0', '0.000000', '0.0000')


def _stream(p):
    """(sha256 of the lines after the leading '#' lines, their count, the header lines)"""
    h = hashlib.sha256(); n = 0; head = []
    with gzip.open(p, 'rb') as f:
        for ln in f:
            if n == 0 and ln.startswith(b'#'):
                head.append(ln.decode('utf-8', 'replace').rstrip('\n')); continue
            h.update(ln); n += 1
    return h.hexdigest()[:16], n, head


def _lines(p):
    with gzip.open(p, 'rt') as f:
        for ln in f:
            if not ln.startswith('#'):
                yield ln.rstrip('\n')


def _count(po, pn):
    """the lines of two member files compared in order: (differ, extra, zero_to_empty {reason: n})"""
    d = 0; z = {}; it_o, it_n = _lines(po), _lines(pn); extra = 0; hdr = None
    while True:
        a = next(it_o, None); b = next(it_n, None)
        if a is None and b is None:
            break
        if a is None or b is None:
            extra += 1; continue
        if hdr is None:
            hdr = a.split('\t'); continue                                                  # the column line ('name coin as_of_us value ...')
        if a != b:
            d += 1; x, y = a.split('\t'), b.split('\t')
            try:
                iv, ir = hdr.index('value'), hdr.index('empty_reason')
                if len(x) == len(y) == len(hdr) and x[iv] in ZERO and x[ir] == '' and y[iv] == '' and y[ir]:
                    z[y[ir]] = z.get(y[ir], 0) + 1
            except ValueError:
                pass
    return d, extra, z


def compare(tday, Y, D, l0, lax=()):
    import year_l0_v2 as YL
    old = YL.published(Y, D, l0)
    if not old:
        return False, ['%s is not published in %s/%s: nothing to compare' % (D, Y, l0)], []
    mem = lambda d: sorted(f for f in os.listdir(d) if f.endswith('.tsv.gz') and os.path.isfile(os.path.join(d, f)))
    fo, fn = mem(old), set(mem(tday)); rows = []; ok = True
    for f in fo:
        P = f[:-7]
        if f not in fn:
            rows.append((P, 'GONE', '-', '-', '-')); ok = False; continue
        ho, no, _ = _stream(os.path.join(old, f)); hn, nn, _ = _stream(os.path.join(tday, f))
        if ho == hn and no == nn:
            rows.append((P, 'EQUAL', no, nn, '-')); continue
        if P in lax:
            d, extra, z = _count(os.path.join(old, f), os.path.join(tday, f))
            rows.append((P, 'DIFF_COUNTED', no, nn, 'lines differ %d, extra %d, from 0 to EMPTY: %s' % (d, extra, ', '.join('%s %d' % kv for kv in sorted(z.items())) or 'none')))
        else:
            rows.append((P, 'DIFF', no, nn, 'sha %s vs %s' % (ho, hn))); ok = False
    for f in sorted(fn - set(fo)):
        rows.append((f[:-7], 'NEW', '-', _stream(os.path.join(tday, f))[1], '-'))
    c = {}
    for r in rows:
        c[r[1]] = c.get(r[1], 0) + 1
    lines = ['%s against %s: %s; %s' % (tday, old, ', '.join('%s %d' % kv for kv in sorted(c.items())), 'PASS' if ok else 'FAIL')]
    lines += ['%s %s %s' % (r[0], r[1], r[4]) for r in rows if r[1] != 'EQUAL']
    return ok, lines, rows


def publish_remake(tday, Y, D, tag, l0, YL):
    root = os.path.join(Y, l0); v = os.path.join(root, '%s_%s' % (D, tag)); ptr = os.path.join(root, D)
    old = YL.published(Y, D, l0)
    if not old:
        raise YL.YearStop('%s is not published in %s: nothing to re-make' % (D, root))
    if os.path.lexists(v) or os.path.realpath(old) == os.path.realpath(v):
        raise YL.YearStop('%s is there already: a new tag for the re-make' % v)
    r2 = os.path.join(root, '_r2roots', '%s_%s' % (D, tag))
    if os.path.lexists(r2):
        raise YL.YearStop('%s is there already' % r2)
    if not os.path.isfile(os.path.join(tday, 'SEAL_%s.tsv' % D)):
        raise YL.YearStop('the test day %s is not sealed' % tday)
    if os.stat(tday).st_dev != os.stat(root).st_dev:
        raise YL.YearStop('the test day %s and the year root %s are not on one drive: no hard links' % (tday, root))
    was = os.readlink(ptr)
    os.mkdir(v); n = 0; b = 0
    for dp, ds, fs in os.walk(tday):
        ds.sort(); rel = os.path.relpath(dp, tday)
        dst = v if rel == '.' else os.path.join(v, rel)
        if rel != '.':
            os.mkdir(dst)
        for f in sorted(fs):
            s = os.path.join(dp, f)
            if os.path.islink(s):
                raise YL.YearStop('the test day holds a link %s: not published (%s left half made, the pointer untouched)' % (s, v))
            os.link(s, os.path.join(dst, f)); n += 1; b += os.path.getsize(s)
    for dp, ds, fs in os.walk(v, topdown=False):
        for f in fs:
            p = os.path.join(dp, f); os.chmod(p, os.stat(p).st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
        os.chmod(dp, os.stat(dp).st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    os.makedirs(os.path.dirname(r2), exist_ok=True); os.mkdir(r2); os.symlink(os.path.join('..', '..', '%s_%s' % (D, tag)), os.path.join(r2, D))
    tmp = os.path.join(root, '.%s.remake%d' % (D, os.getpid()))
    os.symlink('%s_%s' % (D, tag), tmp)
    if os.readlink(ptr) != was:
        os.unlink(tmp); raise YL.YearStop('the pointer %s changed meanwhile: not replaced (%s made, not in force)' % (ptr, v))
    os.rename(tmp, ptr)                                                                    # one rename: the pointer leads to the old or the new, never to nothing
    if YL.published(Y, D, l0) != os.path.realpath(v):
        raise YL.YearStop('the pointer %s does not lead to the sealed %s' % (ptr, v))
    return v, n, b, old


def selftest():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import year_l0_v2 as YL
    ok = []
    t = tempfile.mkdtemp(prefix='remake_'); Y = os.path.join(t, 'Y'); D = '20251010'; root = os.path.join(Y, 'l0b')
    os.makedirs(os.path.join(root, '_r2roots'))

    def day(path, members, seal=True):
        os.makedirs(path)
        for P, lines in members.items():
            with gzip.open(os.path.join(path, P + '.tsv.gz'), 'wt') as f:
                f.write('# producer %s prod_%s_vX.py\n' % (P, P) + 'name\tcoin\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n' + ''.join(l + '\n' for l in lines))
        if seal:
            open(os.path.join(path, 'SEAL_%s.tsv' % D), 'w').write('seal\n')
    good = ['S01\tBTC\t1\t5\t1\t0\t\t', 'S01\tFIL\t1\t0\t1\t0\t\t']
    day(os.path.join(root, D + '_r1'), {'A1': good, 'D1': good})
    os.symlink(D + '_r1', os.path.join(root, D))
    t1 = os.path.join(t, 'test1'); day(t1, {'A1': good, 'D1': ['S01\tBTC\t1\t5\t1\t0\t\t', 'S01\tFIL\t1\t\t1\t0\tBAD_INPUT\t'], 'D3': good})
    r = compare(t1, Y, D, 'l0b', ['D1'])
    ok.append(('compare: A1 EQUAL, D1 (lax) counted 1 line from 0 to EMPTY BAD_INPUT, D3 NEW: PASS',
               r[0] and [x[1] for x in r[2]] == ['EQUAL', 'DIFF_COUNTED', 'NEW'] and 'BAD_INPUT 1' in r[2][1][4]))
    r = compare(t1, Y, D, 'l0b', [])
    ok.append(('compare: the same D1 not lax: DIFF, FAIL', not r[0] and r[2][1][1] == 'DIFF'))
    t2 = os.path.join(t, 'test2'); day(t2, {'D1': good})
    r = compare(t2, Y, D, 'l0b', ['D1'])
    ok.append(('compare: A1 missing in the test day: GONE, FAIL', not r[0] and r[2][0][1] == 'GONE'))
    t3 = os.path.join(t, 'test3'); day(t3, {'A1': good, 'D1': good})
    with gzip.open(os.path.join(t3, 'A1.tsv.gz'), 'wt') as f:
        f.write('# producer A1 a NEW edition named here\nname\tcoin\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n' + ''.join(l + '\n' for l in good))
    ok.append(('compare: only the header line differs: EQUAL', compare(t3, Y, D, 'l0b', [])[0]))
    v, n, b, old = publish_remake(t1, Y, D, 'r2', 'l0b', YL)
    ok.append(('publish_remake: the pointer leads to the new version, the old one stays sealed, the _r2roots link made',
               YL.published(Y, D, 'l0b') == os.path.realpath(v) and os.path.isfile(os.path.join(root, D + '_r1', 'SEAL_%s.tsv' % D))
               and os.path.islink(os.path.join(root, '_r2roots', D + '_r2', D)) and n == 4))
    for name, f in (('publish_remake: the same tag again STOPS', lambda: publish_remake(t1, Y, D, 'r2', 'l0b', YL)),
                    ('publish_remake: a day not published STOPS', lambda: publish_remake(t1, Y, '20251011', 'r3', 'l0b', YL)),
                    ('publish_remake: an unsealed test day STOPS, the pointer untouched', lambda: publish_remake(os.path.join(t, 'test4'), Y, D, 'r3', 'l0b', YL))):
        if 'unsealed' in name:
            day(os.path.join(t, 'test4'), {'A1': good}, seal=False)
        try:
            f(); ok.append((name, False))
        except YL.YearStop:
            ok.append((name, YL.published(Y, D, 'l0b') == os.path.realpath(v)))
    for dp, ds, fs in os.walk(t):
        os.chmod(dp, 0o755)
        for f in fs:
            os.chmod(os.path.join(dp, f), 0o644)
    shutil.rmtree(t)
    for name, g in ok:
        print('%s %s' % ('PASS' if g else 'FAIL', name))
    print('UNITS year_remake_v1: %d PASS / %d FAIL' % (sum(1 for _, g in ok if g), sum(1 for _, g in ok if not g)))
    return 0 if all(g for _, g in ok) else 1


if __name__ == '__main__':
    sys.exit(selftest() if sys.argv[1:] == ['--selftest'] else 2)
