"""Proof for a dispute on tests/helpers_rs.py: the base planted Store, used by every test in tests/test_row_swap.py,
plants no COMPARE_D.tsv in its roots and gives no --ready-settings, while rulings 6 and 7 (decisions.toml) make the tool
refuse a root with no COMPARE_D.tsv and call the pack maker in the year_ready form with --ready-settings.
So one code cannot pass test_planted_root_without_compare_is_refused and the full runs of test_row_swap.py together.
"""
import sys
import tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / 'tests'))

import helpers_rs  # noqa: E402


def main():
    """build one base Store and print what it lacks"""
    with tempfile.TemporaryDirectory() as tmp:
        store = helpers_rs.Store(tmp)
        argv = store.argv()
        for day in helpers_rs.DAYS:
            compare = store.root(day) / ('COMPARE_%s.tsv' % day)
            print('base Store root of %s has COMPARE_%s.tsv: %s' % (day, day, compare.is_file()))
        print('base Store argv gives --ready-settings: %s' % ('--ready-settings' in argv))
        print('base Store pack maker text: %r' % store.pack_maker.read_text())
    print('ruling 6 decision 2: a root with no COMPARE_D.tsv is REFUSED (test_planted_root_without_compare_is_refused)')
    print('ruling 7 decision 3: the maker is called with the --ready-settings values (mode, --day, --out added)')
    print('so every full run of tests/test_row_swap.py must refuse under the contract, yet those tests expect a swap.')
    print('ruling 6 What to do: helpers_rs.py plants a COMPARE file and empty-exchange receipt rows in EACH planted root,')
    print('and ruling 7 B5 queue: the planted pack maker follows the call form decision 4 sets; only Store67 does so.')


if __name__ == '__main__':
    main()
