#!/usr/bin/env python3
"""equality_gate_v1.py (Live/feed V1.5, LIVE4 V71 31 Oct 2026; ARCHITECTURE.md 12.3, the change gate of the availability lane): two
output folders of the lane (the planted scenario's, or a real hour's) are EQUAL when they hold the same folders and the same files and
every file is the same bytes. With --real one difference is by design and checked: AVAIL.tsv's written_utc (the wall time each row was
written; the planted scenario fixes the clock, a real run cannot): its time is masked, the rest of the field (' NO_LIVE_PARTS',
' NO_TWIN_FILE') and every other field must be equal, and each masked value must still be a UTC time. Nothing else is masked: the side
files, the code_sha16 field (the lane's --code-sha16 argument, the same in both runs) and the run logs must be the same bytes.
USE: python3 -B equality_gate_v1.py <OLD_OUT> <NEW_OUT> [--real]   (exit 0 = EQUAL)
     python3 -B equality_gate_v1.py --teeth                       (the gate's own planted differences: each must be NOT EQUAL; exit 0)"""
import os
import re
import shutil
import sys
import tempfile

UTC = re.compile(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ')
WRITTEN = 13                                                                       # AVAIL.tsv: the 14th field, written_utc


def listing(top):
    files, dirs = {}, set()
    for d, ds, fs in os.walk(top):
        for x in ds:
            dirs.add(os.path.relpath(os.path.join(d, x), top))
        for x in fs:
            p = os.path.join(d, x)
            with open(p, 'rb') as f:
                files[os.path.relpath(p, top)] = f.read()
    return files, dirs


def masked(data, why):
    out = []
    for i, line in enumerate(data.decode('utf-8').splitlines()):
        c = line.split('\t')
        if i and len(c) > WRITTEN:
            m = UTC.match(c[WRITTEN])
            if not m:
                why.append('written_utc is not a UTC time: %r' % c[WRITTEN]); return None
            c[WRITTEN] = '<utc>' + c[WRITTEN][m.end():]
        out.append('\t'.join(c))
    return out


def compare(old, new, real=False):
    fo, do = listing(old); fn, dn = listing(new); why = []
    for x in sorted(do ^ dn):
        why.append('folder only in %s: %s' % ('old' if x in do else 'new', x))
    for x in sorted(set(fo) ^ set(fn)):
        why.append('file only in %s: %s' % ('old' if x in fo else 'new', x))
    same = masked_n = 0
    for x in sorted(set(fo) & set(fn)):
        if fo[x] == fn[x]:
            same += 1; continue
        if real and os.path.basename(x) == 'AVAIL.tsv':
            a, b = masked(fo[x], why), masked(fn[x], why)
            if a is not None and a == b:
                masked_n += 1; continue
        why.append('differs: %s' % x)
    return why, same, masked_n, len(fo)


def teeth():
    """each planted difference must make the gate say NOT EQUAL; a written_utc-only difference is EQUAL with --real only"""
    t = tempfile.mkdtemp(prefix='av_teeth_', dir=os.environ.get('TMPDIR')); bad = []
    try:
        def tree(name):
            d = os.path.join(t, name); os.makedirs(os.path.join(d, 'day=20261027', 'trade')); os.makedirs(os.path.join(d, '_spill'))
            open(os.path.join(d, 'day=20261027', 'trade', 'hour=02.avail.parquet'), 'wb').write(b'PAR1' + bytes(range(64)) + b'PAR1')
            open(os.path.join(d, 'day=20261027', 'AVAIL.tsv'), 'w').write(
                'stream\thour\tkind\tfile\tsha16\trows\tkeys_signed\tkeys_avail\tkeys_missing\tkeys_extra\tsigned_file\tsigned_sha16\tcode_sha16\twritten_utc\n'
                'trade\t2026102702\tmain\tday=20261027/trade/hour=02.avail.parquet\tabc\t6\t6\t6\t0\t0\tday=20261027/trade/hour=02.parquet\tdef\tX\t2026-10-27T04:30:00Z\n'
                'trade\t2026102701\tmain\t-\t-\t0\t-\t-\t-\t-\tday=20261027/trade/hour=01.parquet\tghi\tX\t2026-10-27T04:30:00Z NO_LIVE_PARTS\n')
            return d
        base = tree('base')

        def case(name, edit, real, want_equal):
            d = tree(name); edit(d)
            why = compare(base, d, real)[0]
            if (not why) != want_equal:
                bad.append('%s: gate said %s' % (name, 'EQUAL' if not why else 'NOT EQUAL (%s)' % why[0]))
        av = lambda d: os.path.join(d, 'day=20261027', 'AVAIL.tsv')
        def sub(d, a, b):
            s = open(av(d)).read(); open(av(d), 'w').write(s.replace(a, b, 1))
        def flip(d):
            p = os.path.join(d, 'day=20261027', 'trade', 'hour=02.avail.parquet'); b = bytearray(open(p, 'rb').read()); b[10] ^= 1; open(p, 'wb').write(bytes(b))
        case('same', lambda d: None, False, True)
        case('side_file_byte', flip, True, False)
        case('extra_file', lambda d: open(os.path.join(d, 'day=20261027', 'x.parquet'), 'wb').write(b'x'), True, False)
        case('missing_folder', lambda d: shutil.rmtree(os.path.join(d, '_spill')), True, False)
        case('field_changed', lambda d: sub(d, '\t6\t6\t6\t0\t0\t', '\t6\t6\t5\t1\t0\t'), True, False)
        case('suffix_lost', lambda d: sub(d, '04:30:00Z NO_LIVE_PARTS', '04:31:00Z'), True, False)
        case('written_not_utc', lambda d: sub(d, '2026-10-27T04:30:00Z\n', 'soon\n'), True, False)
        case('written_only_real', lambda d: sub(d, '2026-10-27T04:30:00Z\n', '2026-10-31T12:00:07Z\n'), True, True)
        case('written_only_strict', lambda d: sub(d, '2026-10-27T04:30:00Z\n', '2026-10-31T12:00:07Z\n'), False, False)
    finally:
        shutil.rmtree(t, ignore_errors=True)
    for b in bad:
        print('TOOTH MISSING ' + b)
    print('TEETH %s: 9 planted cases' % ('PASS' if not bad else 'FAIL'))
    return 1 if bad else 0


def main(a):
    if a == ['--teeth']:
        return teeth()
    if len(a) not in (2, 3) or (len(a) == 3 and a[2] != '--real'):
        print(__doc__); return 2
    why, same, masked_n, n = compare(a[0], a[1], len(a) == 3)
    for w in why[:40]:
        print('  ' + w)
    print('EQUAL %s: %d files, %d byte-identical, %d AVAIL.tsv equal but written_utc (--real), %d differences' % (
        'PASS' if not why else 'FAIL', n, same, masked_n, len(why)))
    return 0 if not why else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
