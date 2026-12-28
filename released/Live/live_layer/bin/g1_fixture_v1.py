#!/usr/bin/env python3
"""g1_fixture_v1.py (Live/live_layer V1.4.1, LIVE4_LL 7 Nov 2026; REVIEW_V1_4_R1 A7, LIVE4 judge 23:4xZ): THE ONE COPY of the band lookup
suite's fixture (tree/team/LIVELAYER/flow/test_livelayer_v1_band_v1.py G1-G3) into a TEST store (the settings' TEST_FIXTURES/g1), never
into the release (release and GitHub stay small); its manifest is the release's tests/ll/G1_FIXTURE_MANIFEST.tsv.
What it copies from a BUILT lab days root (research's), day D (20261104): FORMAT.json; parts PCT, BASE.A1, BASE.B1, BAND.BASE.A1,
BAND.BASE.B1 whole; the index.json of every input part D's PCT names (lab3 tb._check_inputs reads them). Byte for byte; a test fixture,
never a live input. When the release manifest exists the new store must match it row for row (rc 3 named), else it is written.
USE: python3 -B bin/g1_fixture_v1.py copy <research lab_days root> <home> <day> <store>   (refuses if the store exists)
     python3 -B bin/g1_fixture_v1.py check <store> <manifest>                         (rc 0 equal, 3 named differences; units runs it)"""
import json, os, shutil, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'code'))
from ll_l0_base import check_store, sha16_file   # noqa: E402

PARTS = ('PCT', 'BASE.A1', 'BASE.B1', 'BAND.BASE.A1', 'BAND.BASE.B1')
MANIFEST = os.path.join('tests', 'll', 'G1_FIXTURE_MANIFEST.tsv')


def main(a):
    if len(a) == 3 and a[0] == 'check':
        bad = check_store(a[1], a[2])
        print('G1 FIXTURE CHECK %s: %s' % ('OK' if not bad else 'FAILED', '; '.join(bad) or '%s matches %s' % (a[1], a[2]))); return 3 if bad else 0
    if len(a) != 5 or a[0] != 'copy':
        print(__doc__); return 2
    src, home, d, out = os.path.abspath(a[1]), os.path.abspath(a[2]), a[3], os.path.abspath(a[4])
    if os.path.exists(out):
        print('REFUSED: %s exists (the fixture is copied once)' % out); return 2
    tmp = out + '.tmp_%d' % os.getpid(); os.makedirs(os.path.join(tmp, 'day=%s' % d))
    shutil.copy2(os.path.join(src, 'FORMAT.json'), os.path.join(tmp, 'FORMAT.json'))
    for p in PARTS:
        shutil.copytree(os.path.join(src, 'day=%s' % d, p), os.path.join(tmp, 'day=%s' % d, p), copy_function=shutil.copy2)
    n = 0
    for s in json.load(open(os.path.join(src, 'day=%s' % d, 'PCT', 'index.json'))).get('inputs', {}):
        dd, pt = s.split('/', 1); q = os.path.join(tmp, 'day=%s' % dd, pt)
        if os.path.isdir(q):
            continue
        os.makedirs(q); shutil.copy2(os.path.join(src, 'day=%s' % dd, pt, 'index.json'), os.path.join(q, 'index.json')); n += 1
    rows = []
    for dp, dn, fs in sorted(os.walk(tmp)):
        dn.sort()
        for f in sorted(fs):
            p = os.path.join(dp, f); rows.append('%s\t%s\t%d' % (os.path.relpath(p, tmp), sha16_file(p), os.path.getsize(p)))
    os.rename(tmp, out)
    man = os.path.join(home, MANIFEST)
    body = ('# G1 fixture (V1.4.1, REVIEW_V1_4_R1 A7): %s day=%s parts %s whole and the index.json of the %d input parts its PCT names, '
            'FORMAT.json; copied ONCE %s by bin/g1_fixture_v1.py into a TEST store (never the release)\nfile\tsha16\tbytes\n' % (
                os.path.basename(src) + ' (a BUILT lab days root)', d, ', '.join(PARTS), n, time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())) + '\n'.join(rows) + '\n')
    tot = sum(int(r.split('\t')[2]) for r in rows)
    print('G1 FIXTURE day %s: %d files, %.1f MB into %s' % (d, len(rows), tot / 2 ** 20, out))
    if os.path.isfile(man):
        bad = check_store(out, man)
        print('G1 FIXTURE against the release manifest: %s' % ('EQUAL' if not bad else 'DIFFERENT: ' + '; '.join(bad))); return 3 if bad else 0
    open(man, 'w').write(body); print('G1 FIXTURE manifest written into the release home: %s' % man)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
