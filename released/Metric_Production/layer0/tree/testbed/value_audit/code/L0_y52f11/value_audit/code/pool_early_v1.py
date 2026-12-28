#!/usr/bin/env python3
"""pool_early_v1.py (LAYERS, 12 Oct 2026, PAPER F258): THE HELPERS OF THE EARLY SECOND POOL (day_build_v58 in the test home L0_v5g, edits
(X1) to (X6)), for the owner's 20 minutes: layer 0's pool leaves the Mac 20% idle (ARCH's sampler 11286 on 11284: 72% busy, its 390 s);
the day-build members that need no layer 0 member (C1, C2, TRUTH_PATH, TRUTH_TRAIL, the PREP_LVF members, Y1 to Y3, ...: about 1,500
CPU s) can run then, each other one waiting for its layer 0 members' DONE markers (L0_v5a (D)), the day's close for all of them.
  exists(path), fresh(path, max_age): a file there (fresh: changed in the last max_age seconds); never raise (a file can go between two
  looks: the mark is moved aside by its pool at any time).
  ext_needs(P, eds, ext): the members of ext (the first pool's) that member P needs by its register row (needs 'ALL': every one of them;
  '-' or none: none; 'X@-1' (another day) and 'hb:...' never).
  python3 pool_early_v1.py --selftest"""
import os, sys, tempfile, time


def exists(path):
    try:
        return bool(path) and os.path.exists(path)
    except OSError:
        return False


def fresh(path, max_age=60.0):
    try:
        return bool(path) and time.time() - os.path.getmtime(path) < max_age
    except OSError:
        return False


def ext_needs(P, eds, ext):
    nd = ((eds.get(P) or {}).get('needs') or '-').strip()
    if nd == 'ALL':
        return sorted(ext)
    return sorted(x for x in nd.split(',') if x in ext)


def selftest():
    ok = []; t = tempfile.mkdtemp(prefix='early_test_'); f = os.path.join(t, 'MARK')
    ok.append(('exists, fresh: no file, an empty path: False, never raising', not exists(f) and not fresh(f) and not exists('') and not fresh('')))
    open(f, 'w').write('A6\t1\n')
    ok.append(('a new file: there and fresh', exists(f) and fresh(f, 60.0)))
    os.utime(f, (time.time() - 120, time.time() - 120))
    ok.append(('a file untouched for 120 s: there, not fresh at 60 s, fresh at 300 s', exists(f) and not fresh(f, 60.0) and fresh(f, 300.0)))
    eds = {'FIFTHS': {'needs': 'C1,C2,Y3,A1,A6,COIN_C1B'}, 'C1': {'needs': '-'}, 'HEALTH': {'needs': 'ALL'}, 'W': {'needs': 'A1@-1,hb:X:y,A2'}, 'Z': {}}
    ext = {'A1', 'A2', 'A6', 'COIN_C1B'}
    ok.append(('ext_needs: only the first pool\'s names, sorted; ALL is every one; - and none: none; another day\'s and a board wait: never',
               ext_needs('FIFTHS', eds, ext) == ['A1', 'A6', 'COIN_C1B'] and ext_needs('C1', eds, ext) == [] and ext_needs('HEALTH', eds, ext) == sorted(ext)
               and ext_needs('W', eds, ext) == ['A2'] and ext_needs('Z', eds, ext) == [] and ext_needs('NOT_THERE', eds, ext) == []))
    for n_, v in ok:
        print('PASS' if v else 'FAIL', n_)
    print('SELFTEST pool_early_v1: %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
    return 0 if all(v for _, v in ok) else 1


if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(selftest())
    print(__doc__)
