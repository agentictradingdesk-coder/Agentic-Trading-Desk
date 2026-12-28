"""lab/guard_v6.py (TREE, kanban N9; LAB1 12:26:19Z RULED; the owner 07:54 Berlin, ARCH 14.4: makers, checkers and live history see
every day; the owner 13:55 Berlin: build everything to 19 Oct). GuardV6 = GuardV5 with ONE change: purpose 'build' opens every
calendar day up to today (UTC), whatever its period status (OPEN, WALK_OOS, CLOSED, unruled); each build read is logged in the
periods' reads book as before (purpose build, the period column 'v6:<status>'). 'look' and 'card' (research) are unchanged: GuardV5's
refusals, the walk's walk_read and walk_learn, the OOS book. A build is refused by name only for: a read nobody owns (or with a tab),
not YYYYMMDD, not a calendar day, a day after today. guard_v5.lab_guard() returns this guard (one line there), so no caller changes.
Tests: tests/test_guard_v6_v1.py V1 to V5 (real ALLOWED_PERIODS_V5, the book redirected)."""
import datetime
import hashlib
import os

from lab import guard as G
from lab import guard_v5 as G5
from lab import periods_v5 as P5

MY_SHA16 = hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:16]


class GuardV6(G5.GuardV5):
    def ask(self, day, purpose, reader):
        if purpose != 'build':
            return super().ask(day, purpose, reader)                            # research: v5 exactly
        day = str(day)
        if not G._reader_ok(reader) or '\t' in reader:
            raise G.Refused('a read nobody owns is refused')
        if not G.DAY.match(day):
            raise G.Refused('%r is not a day (YYYYMMDD)' % day)
        try:
            d = datetime.datetime.strptime(day, '%Y%m%d').date()
        except ValueError:
            raise G.Refused('%s is not a calendar day' % day) from None
        today = datetime.datetime.now(datetime.timezone.utc).date()
        if d > today:
            raise G.Refused('%s is after today (%s UTC): nothing to build' % (day, today.strftime('%Y%m%d')))
        st = self.periods.status(day) or 'UNRULED'
        utc = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        with P5.locked_book(self.periods.log_path, P5.LOG_HEADER) as write:
            write('%s\t%s\tbuild\t%s\tv6:%s\t%s\tguard_v6.py=%s\n' % (utc, day, reader, st, self.periods.periods_sha16, MY_SHA16))
        return 'look'


def lab_guard(seen_path=None):
    """THE LAB'S GUARD (v6): as guard_v5.lab_guard (the owner's ALLOWED_PERIODS_V5, the lab's reads log, the OOS book, the walk log)"""
    from lab import paths as P
    return GuardV6(P5.PeriodsV5.from_repo(), seen_path, os.path.join(P.TEAM_LAB, 'reads', 'OOS_READS_LAB.tsv'),
                   [os.path.join(P.PERIODS_DIR, 'WALK_READS_LOG.tsv')])
