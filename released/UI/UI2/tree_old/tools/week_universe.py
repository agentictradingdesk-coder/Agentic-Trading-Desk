#!/usr/bin/env python3
"""WEEK UNIVERSE -- VERSION V1, FROZEN 20260823 (owner: 'the list of coins of each week
walked is the top 50 defined at the start'). THE canonical resolver of a walked day's coin
universe: PIT_MEMBERSHIP.csv (ul1_20260801/out), variant TOP50-ALLPERP, the day's month,
status ENTERED|HELD. Point-in-time by construction -- the rank was cut at month start,
never revised. Every walk-era producer that owns a coin loop (fire generation, tapes,
pulls, cubes) cites THIS resolver; a hand-kept coin list is the defect this file ends.
Verified 20260823: 2025-12 -> exactly the 50 downloaded tape coins; ONDO/INJ outside."""
import csv, os, sys

ROOT = os.environ.get('U2_FORENSICS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # UI2 home copy: the old tree's data root from the settings
PIT = os.path.join(ROOT, 'ul1_20260801', 'out', 'PIT_MEMBERSHIP.csv')
VARIANT = 'TOP50-ALLPERP'


def universe_for_month(month):
    """month 'YYYY-MM' -> sorted list of coins. Raises loudly if the register is absent
    or the month has no membership (never an empty-list fallback)."""
    if not os.path.exists(PIT):
        raise SystemExit('STOP REGISTER-ABSENT: %s' % PIT)
    coins = sorted({r['coin'] for r in csv.DictReader(open(PIT))
                    if r['month'] == month and r['variant'] == VARIANT
                    and r['status'] in ('ENTERED', 'HELD')})
    if not coins:
        raise SystemExit('STOP MONTH-NOT-IN-REGISTER: %s has no %s membership'
                         % (month, VARIANT))
    return coins


def universe_for_day(day):
    """day 'YYYYMMDD' -> the coin universe of its month."""
    return universe_for_month('%s-%s' % (day[:4], day[4:6]))


if __name__ == '__main__':
    day = sys.argv[1] if len(sys.argv) > 1 else None
    u = universe_for_day(day) if day and day.isdigit() else universe_for_month(sys.argv[1])
    print('%d coins: %s' % (len(u), ' '.join(u)))
