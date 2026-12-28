"""Proof for a dispute on tests/test_rulings_9.py (and the three tests of tests/test_rulings_6_7.py that ruling 9 withdrew).

1. Store9 builds on the base helpers_rs.Store, which plants no built_marker_v2.py near --built. The contract (ARCHITECTURE
   L5, rs_after.run_markers) rewrites BUILT_D.ok with built_marker_v2 after the swap, and a marker that cannot be made is
   a failed after check, so exit 3. Every older full run (test_row_swap.full_run, test_rulings_6_7.full) accepts rc in
   (0, 3) for this reason. Three tests of test_rulings_9.py demand rc 0 of a full run on that store:
   test_known_rolled_store_full_run_remakes_dropped_day, test_recount_missing_after_equals_before_plus_left_for_nightly,
   test_speed_rolled_stop_under_30s. Only code that calls a missing marker tool a pass could give it.
2. Ruling 9 d1-d2 withdraw "check --day M before"; test_rulings_6_7.py still asks for it in
   test_planted_check_of_m_not_ok_before_is_refused, test_known_full_run_calls_maker_the_nightly_way ([M, M, N, N]) and
   test_known_dry_checks_m_and_never_makes, while test_rulings_9.test_known_dry_reads_no_check_of_m_before forbids it.
"""
import sys
import tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / 'tests'))
sys.path.insert(0, str(HOME / 'src'))

import test_rulings_9  # noqa: E402


def main():
    """one rolled Store9 full run: its rc and every check that is not PASS"""
    with tempfile.TemporaryDirectory() as tmp:
        store = test_rulings_9.Store9(tmp)
        store.roll()
        built = Path(store.built).resolve()
        found = [str(p) for top in list(built.parents)[:4] for p in top.glob('tools/*/built_marker_v2.py')]
        print('built_marker_v2.py planted near --built: %s' % (found or 'none'))
        rc, rows = store.run()
        print('rolled Store9 full run rc: %d' % rc)
        for r in rows:
            if r['check'] not in ('', 'PASS', 'SECOND_NAME_OLD_BYTES') and not r['check'].endswith('before: PASS'):
                print('check not PASS: %s %s: %s' % (r['day'], r['place'], r['check'][:120]))
        makes = [c['day'] for c in store.maker_calls() if c['mode'] == 'make']
        print('make calls: %s (the year_ready part works: only the marker tool is missing)' % makes)
    print('so rc 0 on this store needs a planted built_marker_v2, or rc in (0, 3) as test_row_swap.full_run has.')
    print('ruling 9 d1-d2: check --day M before is withdrawn, yet three locked tests of test_rulings_6_7.py still ask it.')


if __name__ == '__main__':
    main()
