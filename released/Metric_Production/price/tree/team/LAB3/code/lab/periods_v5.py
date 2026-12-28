"""lab/periods_v5.py (TREE, GUARD-V4, LAB_ARCH_V6 ed. 5 13.7; TREE-H10): the lab's own reader of ALLOWED_PERIODS_V5, the owner's
periods WITH HIS WALK (10:52 to 10:56 Berlin; EDGE1's draft f842d718475c02e6, saved by BED as ALLOWED_PERIODS_V5.tsv beside V4).
Tests: tests/test_periods_v5.py V1 to V7 and R32, written first; ed. 4: from_repo() pins BED's saved V5 92b91afd (L4); next_day()
(L9); the reads log written under a lock, made with its header first (L8).

WHY a lab reader: the bench's periods.py (ebc22448, pinned by periods_v3) refuses the whole file on a status it does not know, so it
cannot read WALK_OOS; periods_v3 shuts 6 Apr to 19 Jul 2026 for every purpose.
WHAT it reads: the TSV rows (period_id, start_utc, end_utc, status, ...), '#' lines skipped, times UTC, [start, end) on minute closes.
  - the file's sha16 must be the pinned one, else PinBroken (refuses to start);
  - every status must be one the lab knows (OPEN, CLOSED, WALK_OOS, WARM_ONLY), else UnknownStatus: the WHOLE file refused;
  - status(day): CLOSED if any CLOSED period touches any minute of the day; then the one period holding the whole day (two:
    OVERLAP; none: None, unruled). Ed. 3 (EDGE1's ruling 09:31:20Z): periods_v3's CUSUM proof fence is LIFTED: V4, signed by the
    owner, calls those days SEEN for CUSUM claims after its one read (15 Oct), not shut; the registry marks them SEEN (SE-T4);
  - ask(day, purpose, reader): purpose 'build' on OPEN or WALK_OOS; 'score' on OPEN only; 'walk' (the walk's registered OOS read,
    guard_v5.walk_read) on WALK_OOS only; every allowed ask is logged in the lab's own reads log (never in the periods file's folder)
    BEFORE 'OPENED' is returned; a refused ask writes nothing.
"""
import contextlib
import csv
import datetime
import fcntl
import hashlib
import os
import re

PINS_V5 = {'periods_file': '92b91afd225a5d1b'}                             # BED saved 09:45:21Z: EDGE1's draft f842d718, rows unchanged
STATUSES = ('OPEN', 'CLOSED', 'WALK_OOS', 'WARM_ONLY')
PURPOSE_OK = {'build': ('OPEN', 'WALK_OOS'), 'score': ('OPEN',), 'walk': ('WALK_OOS',)}
DAY = re.compile(r'^\d{8}$')
LOG_HEADER = 'utc\tday\tpurpose\treader\tperiod_id\tperiods_sha16\tcode\n'


@contextlib.contextmanager
def locked_book(path, header):
    """an append-only TSV held under an exclusive lock (flock: the OS lets it go if the job dies, no claim left behind): made with its
    header FIRST by the first holder (a new file is never begun by a data row: EDGE2 09:54:28Z small b); yields write(line)"""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        if os.fstat(fd).st_size == 0:
            os.write(fd, header.encode('utf-8'))

        def write(line):
            os.write(fd, line.encode('utf-8'))
            os.fsync(fd)
        yield write
    finally:
        os.close(fd)                                                           # closing lets the lock go


class PinBroken(Exception):
    """the periods file is not the one pinned: the reader refuses to start"""


class UnknownStatus(Exception):
    """a status the lab does not know: the whole file is refused"""


def _sha16(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


MY_SHA16 = _sha16(os.path.abspath(__file__))


def _t(text):
    return datetime.datetime.strptime(text.strip(), '%Y-%m-%dT%H:%M')


def _day(day):
    d0 = datetime.datetime.strptime(day, '%Y%m%d')
    return d0, d0 + datetime.timedelta(days=1)


class PeriodsV5:
    def __init__(self, periods_file, log_path, pins):
        if not log_path:
            raise ValueError('the lab logs its reads in its own log; none given')
        if os.path.dirname(os.path.abspath(log_path)) == os.path.dirname(os.path.abspath(periods_file)):
            raise ValueError('the lab never logs into the periods file\'s folder (BED\'s): %s' % log_path)
        want = (pins or {}).get('periods_file')
        got = _sha16(periods_file) if os.path.exists(periods_file) else None
        if not want or got != want:
            raise PinBroken('periods_file %s is %s, pinned %s' % (periods_file, got, want))
        with open(periods_file, newline='') as fh:
            rows = list(csv.DictReader((ln for ln in fh if not ln.startswith('#')), delimiter='\t'))
        bad = sorted({r['status'] for r in rows if r['status'] not in STATUSES})
        if bad:
            raise UnknownStatus('status %s not known to the lab: the whole file %s is refused' % (', '.join(bad), periods_file))
        self.periods = [dict(id=r['period_id'], start=_t(r['start_utc']), end=_t(r['end_utc']), status=r['status']) for r in rows]
        for p in self.periods:
            if not p['start'] < p['end']:
                raise UnknownStatus('period %s ends before it starts: the whole file is refused' % p['id'])
        self.periods_file, self.log_path, self.periods_sha16 = periods_file, log_path, got

    @classmethod
    def from_repo(cls, log_path=None):
        """the owner's V5 beside the bench's periods files, pinned; the lab's own reads log"""
        from lab import paths as P
        return cls(os.path.join(P.PERIODS_DIR, 'ALLOWED_PERIODS_V5.tsv'), log_path or P.LAB_READS_LOG, PINS_V5)

    def _holding(self, day):
        d0, d1 = _day(day)
        if any(p['status'] == 'CLOSED' and p['start'] < d1 and p['end'] > d0 for p in self.periods):
            return 'CLOSED', None
        held = [p for p in self.periods if p['start'] <= d0 and d1 <= p['end']]
        if not held:
            return None, None
        if len(held) > 1:
            return 'OVERLAP', None
        return held[0]['status'], held[0]['id']

    def status(self, day):
        day = str(day)
        if not DAY.match(day):
            return None
        return self._holding(day)[0]

    def first_day(self, status):
        """the first whole day of the earliest period with this status (YYYYMMDD), or None"""
        starts = [p['start'] for p in self.periods if p['status'] == status]
        return min(starts).strftime('%Y%m%d') if starts else None

    def next_day(self, status, after=None):
        """the first day after 'after' (YYYYMMDD; None: from the first period with this status) whose status() IS that status; a day
        ruled otherwise inside (a CLOSED bad data day) is stepped over: ONE calendar for the walk (EDGE2 09:54:28Z small a); None when
        no such day is left"""
        spans = [(p['start'], p['end']) for p in self.periods if p['status'] == status]
        if not spans:
            return None
        d = min(s for s, _ in spans) if after is None else datetime.datetime.strptime(after, '%Y%m%d') + datetime.timedelta(days=1)
        end = max(e for _, e in spans)
        while d + datetime.timedelta(days=1) <= end:
            day = d.strftime('%Y%m%d')
            if self.status(day) == status:
                return day
            d += datetime.timedelta(days=1)
        return None

    def ask(self, day, purpose, reader):
        day = str(day)
        if purpose not in PURPOSE_OK:
            return 'refused: unknown purpose %r' % (purpose,)
        if not isinstance(reader, str) or not reader.strip() or '\t' in reader:
            return 'refused: a read nobody owns'
        if not DAY.match(day):
            return 'refused: %r is not a day (YYYYMMDD)' % (day,)
        st, pid = self._holding(day)
        if st not in PURPOSE_OK[purpose]:
            return 'refused: %s is %s, not allowed for %s' % (day, st or 'UNRULED (in no period)', purpose)
        utc = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        with locked_book(self.log_path, LOG_HEADER) as write:
            write('%s\t%s\t%s\t%s\t%s\t%s\tperiods_v5.py=%s\n' % (utc, day, purpose, reader, pid, self.periods_sha16, MY_SHA16))
        return 'OPENED'
