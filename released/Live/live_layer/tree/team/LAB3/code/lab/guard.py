"""lab/guard.py (EDGE1, WP3; LAB_ARCH_V3 C9): what the lab may read, one day at a time.

One definition: the periods are ALLOWED_PERIODS_V4, read only through BED's periods.py v2 (its status and ask). This module only
  - maps the lab's purposes onto it: build (OPEN or KEPT_ASIDE days), look and card (OPEN days only), one_read (KEPT_ASIDE only);
  - names the root a day belongs to: 'look' (OPEN) or 'kept' (KEPT_ASIDE);
  - keeps the book of one reads: one per frozen claim, with pinned code, logged before the read.
It opens no data file. A refused day never reaches the periods reader.

`periods` is any object with
  status(day) -> 'OPEN' | 'KEPT_ASIDE' | 'CLOSED' | 'WARM_ONLY' | 'ONE_READ' | None (None: in no period, unruled)
  ask(day, purpose, reader) -> 'OPENED' or the reason it refused (purpose: 'build', 'score' or 'one_read')
Its real form is an adapter over BED's periods.py v2, written once WP2 change 5 lands (TP3 part 2).
Tests: tests/test_guard.py (TP3 part 1, posted before this code).
"""
import datetime
import os
import re

PURPOSES = ('build', 'look', 'card')
READER_PURPOSE = {'build': 'build', 'look': 'score', 'card': 'score'}
DAY = re.compile(r'^\d{8}$')
SHA16 = re.compile(r'^[0-9a-f]{16}$')
SEEN_HEADER = 'utc\tclaim_sha16\tcode_shas\tdays\treader\n'


class Refused(Exception):
    """The guard's only answer to a read it does not allow; its text names the day and why."""


def _reader_ok(reader):
    return isinstance(reader, str) and reader.strip() != ''


class Guard:
    def __init__(self, periods, seen_path):
        self.periods = periods
        self.seen_path = seen_path

    def root_for(self, day):
        """'look' for an open day, 'kept' for a kept-aside day, None for every other day."""
        day = str(day)
        if not DAY.match(day):
            return None
        return {'OPEN': 'look', 'KEPT_ASIDE': 'kept'}.get(self.periods.status(day))

    def ask(self, day, purpose, reader):
        """Allow one day for one purpose, or raise Refused. Returns the root the day's tables live in."""
        day = str(day)
        if purpose not in PURPOSES:
            raise Refused('unknown purpose %r (one of %s)' % (purpose, ', '.join(PURPOSES)))
        if not _reader_ok(reader):
            raise Refused('a read nobody owns is refused')
        if not DAY.match(day):
            raise Refused('%r is not a day (YYYYMMDD)' % day)
        status = self.periods.status(day)
        if status == 'OPEN':
            root = 'look'
        elif status == 'KEPT_ASIDE' and purpose == 'build':
            root = 'kept'
        elif status == 'KEPT_ASIDE':
            raise Refused('%s is kept aside: only a frozen claim\'s one read may read it' % day)
        else:
            raise Refused('%s is %s: refused for %s, nothing opened' % (day, status or 'UNRULED (in no period)', purpose))
        answer = self.periods.ask(day, READER_PURPOSE[purpose], reader)
        if answer != 'OPENED':
            raise Refused('%s refused by the periods reader: %s' % (day, answer))
        return root

    def _spent(self, claim_sha16):
        if not os.path.exists(self.seen_path):
            return False
        with open(self.seen_path) as f:
            next(f, None)
            return any(line.split('\t')[1] == claim_sha16 for line in f if '\t' in line)

    def one_read(self, claim_sha16, code_shas, days, reader):
        """The one read of a frozen claim on kept-aside days: once per claim, pinned code, logged BEFORE the read.
        Every check comes first; a refused one read writes nothing. A read the periods reader then refuses stays spent."""
        if not (isinstance(claim_sha16, str) and SHA16.match(claim_sha16)):
            raise Refused('the one read needs the frozen claim\'s sha16')
        if not (isinstance(code_shas, dict) and code_shas and all(isinstance(v, str) and SHA16.match(v) for v in code_shas.values())):
            raise Refused('the one read needs its pinned code (file -> sha16)')
        if not _reader_ok(reader):
            raise Refused('a read nobody owns is refused')
        days = [str(d) for d in days]
        if not days or not all(DAY.match(d) for d in days):
            raise Refused('the one read needs its days (YYYYMMDD)')
        wrong = [d for d in days if self.periods.status(d) != 'KEPT_ASIDE']
        if wrong:
            raise Refused('the one read reads kept-aside days only; refused whole: %s' % ', '.join(wrong))
        if self._spent(claim_sha16):
            raise Refused('claim %s has had its one read: SPENT' % claim_sha16)
        new = not os.path.exists(self.seen_path)
        utc = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        code = ','.join('%s=%s' % kv for kv in sorted(code_shas.items()))
        with open(self.seen_path, 'a') as f:
            if new:
                f.write(SEEN_HEADER)
            f.write('%s\t%s\t%s\t%s\t%s\n' % (utc, claim_sha16, code, ','.join(days), reader))
        for d in days:
            answer = self.periods.ask(d, 'one_read', 'ONE_READ:' + claim_sha16)
            if answer != 'OPENED':
                raise Refused('%s refused by the periods reader: %s (the one read stays spent)' % (d, answer))
        return 'kept'
