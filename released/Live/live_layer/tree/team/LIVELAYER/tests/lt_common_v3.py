"""TEST2 lt_common_v3 (= v2 on livelayer_iface_v3 / oracle_v3, for L-T18 and L-T19). v2 text: TEST2 lt_common_v2 (= v1 on livelayer_iface_v2 / oracle_v2). v1 text: TEST2 lt_common_v1: the one way every L-T test reports. A test = a check(make, label) -> (ok, measured text); run() calls it on the
target (LIVE4's engine when LIVELAYER_ENGINE is set, else the oracle: the CONTROL), then on each oracle MUTANT, which must FAIL.
The last line printed is the test's one line: 'L-T<n> PASS|FAIL <measured>; control ..., mutants caught m of n'."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import livelayer_iface_v3 as IF

C22 = os.environ.get('LIVELAYER_C22', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/BED/scripts/cusum/frozen_c22_7e2a11d33f0ed7f4')


def run(name, check, mutants):
    make, label = IF.load_engine(None)
    ok, meas = check(make, label)
    print('  %s CONTROL %s %s (%s)' % (name, 'PASS' if ok else 'FAIL', meas, label), flush=True)
    caught = 0
    for m in mutants:
        mk, lb = IF.load_engine(m)
        try:
            mok, mmeas = check(mk, lb)
        except Exception as e:                                                  # a crash is a caught fault too, named
            mok, mmeas = False, 'raised %s: %s' % (type(e).__name__, str(e)[:80])
        caught += (not mok)
        print('  %s MUTANT %s %s %s' % (name, m, 'CAUGHT' if not mok else 'MISSED', mmeas), flush=True)
    allok = ok and caught == len(mutants)
    print('%s %s %s; control %s, mutants caught %d of %d' % (name, 'PASS' if allok else 'FAIL', meas, 'PASS' if ok else 'FAIL', caught,
                                                              len(mutants)), flush=True)
    return allok


def c22_ok():
    return os.path.isdir(os.path.join(C22, 'cusum'))
