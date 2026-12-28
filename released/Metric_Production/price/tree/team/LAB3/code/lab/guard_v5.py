"""lab/guard_v5.py (TREE, GUARD-V4, LAB_ARCH_V6 ed. 5 13.7 and D7; TREE-H10, H11; R32, R33): the lab's guard over the owner's
periods with his walk (periods_v5.PeriodsV5). guard.py (EDGE1) is kept as it is; GuardV5 is a Guard with:
  ask(day, purpose, reader): OPEN days: build, look, card -> 'look'; WALK_OOS days: build only -> 'look' (no outcome looked at);
    a look or a card of a WALK_OOS day is refused here: it is read only by the walk, through walk_read; everything else refused.
  walk_read(family, day, reader) -> dict(root='look', reused): the walk's ONE out-of-sample read of a WALK_OOS day for a FAMILY
    (the registry's family root: parts, ancestors, question class; SE-T4 names it), in date order, no jump: a family's first OOS day
    is the first WALK_OOS day, then each next day; the same family twice: refused; another family: allowed, reused=True (counted
    RE-USED OOS, D7). The book row is written BEFORE the read (a read the periods reader then refuses stays spent); a refused
    walk_read writes nothing. The book (OOS_READS_LAB.tsv) is the guard's until SE-T4's registry holds it.
  window(t0_us, t1_us, purpose, reader, back=False): R30, the guard on EVERY window (D6 a): every day a window touches is asked;
    anchored on its first day (forward) or last day (back): refused there = refused whole; the first other day refused CUTS it.
  walk_learn(family, day, reader) (ed. 4): the LEARNING read of a WALK_OOS day the family already read as OOS; logged kind 'learn'.
  ONE BOOK (ed. 4, until SE-T4's registry): other_books (the bench's WALK_READS_LOG beside the periods file) are READ ONLY and count:
    an OOS read there is an OOS read here. from_repo(seat) wires the owner's V5 (pinned 92b91afd), the lab's book and the bench's log.
  SIDE BY SIDE (ed. 4, EDGE2 09:54:28Z): walk_read and walk_learn read the book and write their row under ONE exclusive lock on the
    book (flock: released by the OS if a job dies); the book and the reads log are made with their header first. The bench's reader
    does not take this lock: two READERS racing on one family-day stays open until SE-T4's registry is the one book.
  IN ORDER (ed. 4): a family's next day is the next WALK_OOS day BY STATUS (periods.next_day): a CLOSED day inside is stepped over.
  one_read: refused: V5 has no kept-aside block; the walk reads those days.
Tests: tests/test_periods_v5.py G1 to G7, written first; ed. 4: L1 to L10; WIRED (ed. 5): lab_guard(), tests/test_wire_v5.py.
"""
import datetime
import os

from lab import guard as G
from lab import periods_v5 as P5

OOS_HEADER = 'utc\tfamily\tday\treader\tkind\n'
OOS_HEADER_ED3 = ['utc', 'family', 'day', 'reader']                                 # ed. 3's book: its rows are OOS reads

US = 1_000_000


def _day_of(t_us):
    return datetime.datetime.fromtimestamp(t_us // US, datetime.timezone.utc).strftime('%Y%m%d')


def _start_us(day):
    return int(datetime.datetime.strptime(day, '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


class GuardV5(G.Guard):
    def __init__(self, periods, seen_path, oos_path, other_books=()):
        super().__init__(periods, seen_path)
        if not oos_path:
            raise ValueError('the walk\'s OOS book needs its path')
        self.oos_path, self.other_books = oos_path, list(other_books)
        self._read_to, self._status = {}, {}                                  # per book: (bytes read, header); per day: status
        self._oos, self._by_day, self._learn = {}, {}, []                     # family -> its OOS days; day -> its OOS families; learn rows to check

    def root_for(self, day):
        day = str(day)
        if not G.DAY.match(day):
            return None
        return 'look' if self.periods.status(day) in ('OPEN', 'WALK_OOS') else None

    def ask(self, day, purpose, reader):
        day = str(day)
        if purpose not in G.PURPOSES:
            raise G.Refused('unknown purpose %r (one of %s)' % (purpose, ', '.join(G.PURPOSES)))
        if not G._reader_ok(reader):
            raise G.Refused('a read nobody owns is refused')
        if not G.DAY.match(day):
            raise G.Refused('%r is not a day (YYYYMMDD)' % day)
        status = self.periods.status(day)
        if status == 'OPEN' or (status == 'WALK_OOS' and purpose == 'build'):
            pass
        elif status == 'WALK_OOS':
            raise G.Refused('%s is a WALK_OOS day: read only by the walk, once per family, in date order (walk_read)' % day)
        else:
            raise G.Refused('%s is %s: refused for %s, nothing opened' % (day, status or 'UNRULED (in no period)', purpose))
        answer = self.periods.ask(day, G.READER_PURPOSE[purpose], reader)
        if answer != 'OPENED':
            raise G.Refused('%s refused by the periods reader: %s' % (day, answer))
        return 'look'

    def _walk_status(self, day):
        if day not in self._status:                                            # the periods are pinned: a day's status never changes
            self._status[day] = self.periods.status(day)
        return self._status[day]

    def _grown(self, path, mine):
        """the book's new lines into the indexes, reading only the lines added since the last call (whole lines; a line still being
        written waits).
        A book that shrinks or vanishes is refused: the books are append-only."""
        done, head = self._read_to.get(path, (0, None))
        if not os.path.exists(path):
            if done:
                raise G.Refused('the book %s is gone: the books are append-only, the walk is refused' % path)
            return
        size = os.path.getsize(path)
        if size < done:
            raise G.Refused('the book %s shrank (%d bytes, %d read): the books are append-only, the walk is refused' % (path, size, done))
        if size == done:
            return
        with open(path, 'rb') as f:
            f.seek(done)
            chunk = f.read(size - done)
        end = chunk.rfind(b'\n') + 1
        lines = chunk[:end].decode('utf-8').split('\n')[:-1]
        if head is None and lines:
            head, lines = lines[0].split('\t'), lines[1:]
            if mine and head not in (OOS_HEADER.rstrip('\n').split('\t'), OOS_HEADER_ED3):
                raise G.Refused('the book %s does not begin with its header (%s): the walk is refused until it is fixed'
                                % (path, '\t'.join(head)[:80]))
            if not mine:
                lack = [c for c in ('family_root', 'kind', 'day') if c not in head]
                if lack:
                    raise G.Refused('the book %s has no %s column: it cannot be read, the walk is refused' % (path, ', '.join(lack)))
        for line in lines:
            r = line.split('\t')
            if mine:
                if len(r) < len(head):
                    raise G.Refused('the book %s holds a short line (%d of %d fields): the walk is refused until it is fixed'
                                    % (path, len(r), len(head)))
                f_, d_, k_ = r[1], r[2], (r[4] if len(r) > 4 else 'oos')
            else:
                x = dict(zip(head, r))
                f_, d_, k_ = x.get('family_root', ''), x.get('day', '').replace('-', ''), x.get('kind', '')
            if k_ not in ('oos', 'learn') or self._walk_status(d_) != 'WALK_OOS':
                raise G.Refused('the book %s holds a %s read of %s by %s, not a WALK_OOS read: the walk is refused until it is fixed'
                                % (path, k_, d_, f_))
            if k_ == 'oos':
                self._oos.setdefault(f_, set()).add(d_)
                self._by_day.setdefault(d_, set()).add(f_)
            else:
                self._learn.append((f_, d_, path))
        self._read_to[path] = (done + end, head)

    def _refresh(self):
        """the books brought up to date: this guard's book + the other books read ONLY (the bench's WALK_READS_LOG: family_root, kind,
        day YYYY-MM-DD, read by name), so a family's OOS read counts whichever reader wrote it (one book until SE-T4's registry).
        Each book is read once, then only its new whole lines (L6); kept: family -> OOS days, day -> OOS families (no row list).
        Refused (never read as empty, never skipped): a book it cannot read (a column missing), a kind not 'oos'/'learn', a read of a
        day that is not WALK_OOS, a book that shrank or vanished, a learning read with no OOS read of that family and day in ANY book
        (checked after every book is read: the two readers write different books)."""
        self._grown(self.oos_path, True)
        for p in self.other_books:
            self._grown(p, False)
        for f, d, p in self._learn:
            if d not in self._oos.get(f, ()):
                raise G.Refused('the book %s holds a learn read of %s by %s before its OOS read: the walk is refused until it is fixed'
                                % (p, d, f))
        self._learn = []

    def _row(self, family, day, reader, kind):
        utc = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        return '%s\t%s\t%s\t%s\t%s\n' % (utc, family, day, reader, kind)

    def walk_learn(self, family, day, reader):
        """the walk's LEARNING read of a WALK_OOS day the family already read as OOS (OOS then learning); logged"""
        day = str(day)
        if not (isinstance(family, str) and family.strip() and '\t' not in family and '\n' not in family):
            raise G.Refused('a walk read needs its family (the registry\'s family root)')
        if not G._reader_ok(reader) or '\t' in reader:
            raise G.Refused('a read nobody owns is refused')
        if self.periods.status(day) != 'WALK_OOS':
            raise G.Refused('%s is not a WALK_OOS day: read it with ask()' % day)
        with P5.locked_book(self.oos_path, OOS_HEADER) as write:              # the book read and written under ONE lock
            self._refresh()
            if day not in self._oos.get(family, ()):
                raise G.Refused('family %s has not read %s as OOS: it is not a learning day for it yet' % (family, day))
            write(self._row(family, day, reader, 'learn'))
        answer = self.periods.ask(day, 'walk', reader)
        if answer != 'OPENED':
            raise G.Refused('%s refused by the periods reader: %s' % (day, answer))
        return 'look'

    def walk_read(self, family, day, reader):
        day = str(day)
        if not (isinstance(family, str) and family.strip() and '\t' not in family and '\n' not in family):
            raise G.Refused('a walk read needs its family (the registry\'s family root)')
        if not G._reader_ok(reader) or '\t' in reader:
            raise G.Refused('a read nobody owns is refused')
        if not G.DAY.match(day):
            raise G.Refused('%r is not a day (YYYYMMDD)' % day)
        status = self.periods.status(day)
        if status != 'WALK_OOS':
            raise G.Refused('%s is %s: the walk reads WALK_OOS days only' % (day, status or 'UNRULED (in no period)'))
        with P5.locked_book(self.oos_path, OOS_HEADER) as write:              # R33 under jobs side by side: check and row under ONE lock
            self._refresh()
            mine = self._oos.get(family, set())
            if day in mine:
                raise G.Refused('family %s has read %s as OOS: a second OOS read is refused (a learning read: walk_learn)'
                                % (family, day))
            nxt = self.periods.next_day('WALK_OOS', max(mine) if mine else None)
            if day != nxt:
                raise G.Refused('the walk goes in date order, no jump: family %s reads %s next, not %s' % (family, nxt, day))
            reused = bool(self._by_day.get(day, set()) - {family})
            write(self._row(family, day, reader, 'oos'))
        answer = self.periods.ask(day, 'walk', reader)
        if answer != 'OPENED':
            raise G.Refused('%s refused by the periods reader: %s (the OOS read stays spent)' % (day, answer))
        return dict(root='look', reused=reused)

    def window(self, t0_us, t1_us, purpose, reader, back=False):
        """R30 (D6 a): the guard on EVERY window. (t0_us, t1_us] touches the UTC days day(t0 + 1 us) .. day(t1) (a minute end at 00:00 is the new day's, as the tables); each is asked in turn.
        Forward (back=False: a hold, a path ahead, a watch window): anchored on the FIRST day (refused there: Refused, whole); the first
        later day the purpose may not read CUTS the window at that day's 00:00. Back (back=True: a Roll, a RankPastRolling, a path behind):
        anchored on the LAST day; going back, the first day refused CUTS the window at the end of that day. Returns dict(days (in order,
        each asked and allowed), cut_us (None when whole), cut_day). A cut day is never asked as open and never read."""
        if not (isinstance(t0_us, int) and isinstance(t1_us, int)) or not t0_us < t1_us:
            raise ValueError('a window needs int t0_us < t1_us')
        first, last = _day_of(t0_us + 1), _day_of(t1_us)                     # the lab's tables: an instant t belongs to day floor(t)
        days, d = [], first
        while d <= last:
            days.append(d)
            d = (datetime.datetime.strptime(d, '%Y%m%d') + datetime.timedelta(days=1)).strftime('%Y%m%d')
        order = list(reversed(days)) if back else days
        got = []
        for i, d in enumerate(order):
            try:
                self.ask(d, purpose, reader)
            except G.Refused:
                if i == 0:
                    raise
                cut_us = _start_us(order[i - 1]) if back else _start_us(d)
                return dict(days=sorted(got), cut_us=cut_us, cut_day=d)
            got.append(d)
        return dict(days=sorted(got), cut_us=None, cut_day=None)


    def one_read(self, claim_sha16, code_shas, days, reader):
        raise G.Refused('periods V5 has no kept-aside block: 6 Apr to 5 Jul 2026 are walked in order (walk_read)')


def from_files(periods_file, pins, log_path, seen_path, oos_path, other_books=()):
    return GuardV5(P5.PeriodsV5(periods_file, log_path, pins), seen_path, oos_path, other_books)


def lab_guard(seen_path=None):
    """THE LAB'S GUARD from the owner's sign of LAB_ARCH_V6 ed. 6 (11:06Z; EDGE1 11:06:35Z 'wire GUARD-V4 now'): GuardV5 over the owner's
    ALLOWED_PERIODS_V5 (pinned 92b91afd), the lab's own reads log, the lab's OOS book (team/LAB/reads/OOS_READS_LAB.tsv), the bench's
    WALK_READS_LOG read only (BED's periods_v4 refuses walk reads: it stays empty); seen_path the caller's (None: no seen file).
    Every lab entry point that reads or packs days takes this one (tests/test_wire_v5.py W1 to W6)."""
    from lab import guard_v6                                                   # v6 (TREE, N9, LAB1 12:26:19Z): build opens every day
    return guard_v6.lab_guard(seen_path)


def from_repo(seat):
    """the lab's guard with the seat's seen file"""
    from lab import paths as P
    return lab_guard(os.path.join(P.TEAM_LAB, 'reads', 'SEEN_%s.tsv' % seat))

