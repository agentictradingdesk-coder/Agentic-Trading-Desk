"""Proof: tests/test_real_news_drift.py runs news_drift on --days 20260217, but the real class store (the test's own
--class-root) has no day=20260217 folder, so no code can read news_class's labels for that day and every real test fails
at setup with exit 3. Prints the store's listing around the asked day."""
import os
import sys

ROOT = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed'
ASKED = 'day=20260217'


def main() -> int:
    try:
        names = sorted(os.listdir(ROOT))
    except OSError as e:
        print(f'class root unreadable: {ROOT}: {e}')
        return 1
    days = [n for n in names if n.startswith('day=')]
    print(f'class root {ROOT}: {len(days)} day folders, first {days[:1]}, last {days[-3:]}')
    print(f'{ASKED} present: {ASKED in days}')
    if ASKED not in days:
        print(f'WHY: the real test asks the tool to label stories on {ASKED[4:]}, a day the class store does not hold, so the tool '
              'must stop (exit 3, a needed input cannot be read) and the test fixture fails. The test needs a day the store holds '
              f'and the guard allows, for example one of {days[-3:]}.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
