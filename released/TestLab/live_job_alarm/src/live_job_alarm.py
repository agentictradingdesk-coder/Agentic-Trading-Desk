"""L5: the command. Every 20 s or less it judges the age of each live job's newest output and sends an alarm when one is late.

It only reads the jobs' outputs, writes only in --out, and signals no process but the sends it started itself.
A write of its own that fails does not stop the loop: it is tried again at every check, and the sends go on.
Exit 0 done, 1 an own file could not be written (--once, or at the end of the loop), 2 REFUSED (a job's path is an alert
log), 3 a bad setting, job table or own record.
"""

import argparse
import contextlib
import errno
import signal
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

import lja_jobs
import lja_judge
import lja_read
import lja_send
import lja_write

MAX_EVERY_S = 20  # decisions.toml, how often
CUT_S = 15  # decisions.toml, send time limit
WRITE_EVERY_S = 60
TOP_LINE = "owner top line"
NOTIFICATION = "macos notification"
NO_FILE_LEFT = (errno.ENFILE, errno.EMFILE)  # ruling 4: the machine or this process has no open file left


def _settings() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("--jobs", "--out", "--inbox", "--sender", "--to", "--notify"):
        p.add_argument(name, required=True)
    p.add_argument("--check-every", type=int, default=MAX_EVERY_S)
    p.add_argument("--once", action="store_true")
    p.add_argument("--now", type=int)
    return p.parse_args()


class Trouble:
    """What fails now. Each is named in one stderr line when it starts to fail and in one when it works again."""

    def __init__(self) -> None:
        self.now: set[str] = set()

    def note(self, what: str, why: str | None) -> None:
        """why: the reason it failed this time, None when it worked. A line that cannot be printed is let go."""
        if (why is not None) == (what in self.now):
            return
        self.now ^= {what}
        with contextlib.suppress(OSError, ValueError):
            print(f"{what}: works again" if why is None else f"{what}: failing, {why}", file=sys.stderr, flush=True)


class Due(NamedTuple):
    """One text to send to one receiver, about one job or about several that are back on time."""

    receiver: str
    event: str
    jobs: list[str]
    text: str


class Alarm:
    """The jobs, the receivers and the record: what one check needs and leaves for the next."""

    def __init__(self, args: argparse.Namespace, jobs: list[lja_jobs.Job], check_t: int) -> None:
        self.args = args
        self.jobs = jobs
        self.out = Path(args.out)
        self.members = {f"{m.strip()} inbox": m.strip() for m in args.to.split(",")}
        self.sent = lja_write.SentLog(self.out)
        self.ages = lja_write.AgesDay(self.out, check_t)
        self.past: list[lja_write.AgesDay] = []  # days that are over and not written yet
        self.warming = self.ages.warming()
        self.book = lja_judge.Book()
        self.book.replay(self.ages.checks(), self.sent.rows())
        self.trouble = Trouble()
        self.written_t = 0

    def check(self, check_t: int) -> None:
        """One check of every job: read, judge, the top line and the heartbeat, the sends, the record."""
        cut_at = time.monotonic() + CUT_S
        rows = [lja_judge.judge(j, lja_read.newest(j, check_t), check_t, self.warming.get(j.job)) for j in self.jobs]
        self.warming = {r.job: r.warming_since for r in rows}
        self.book.see(rows)
        line = lja_judge.top_line(rows, lja_judge.missed_message(self.book.owed(TOP_LINE, rows)))
        start = time.monotonic()
        why = self._try("STATE.json", lambda: lja_write.state(self.out, check_t, rows, line))
        shown = lja_send.Result("ok" if why is None else f"failed: {why}", time.time(), time.monotonic() - start)
        self._try("HEARTBEAT.parquet", lambda: lja_write.heartbeat(self.out, check_t))
        sends = self._send(check_t, self._due(rows), shown, cut_at)
        if sends:
            self.book.note(sends)
            self.sent.add(sends)
            told = [r._replace(alarm_sent_to=_reached(r.job, sends)) for r in rows]
            self._try("STATE.json", lambda: lja_write.state(self.out, check_t, told, line))
            self._keep(check_t, told)
        else:
            self._keep(check_t, rows)

    def _try(self, name: str, write: Callable[[], None]) -> str | None:
        """Makes one write of an own file; returns why it failed, or None."""
        why = None
        try:
            write()
        except OSError as e:
            why = e.strerror or str(e)
        except lja_write.BadRecord as e:  # a new day's file that is there already: never written over, its rows stay held
            why = str(e)
        self.trouble.note(name, why)
        return why

    def _due(self, rows: list[lja_judge.Age]) -> list[Due]:
        """The texts to send: one per job and receiver, then one per receiver for all the late runs it was not told of."""
        receivers = (*self.members, TOP_LINE, NOTIFICATION)
        owed = {receiver: self.book.owed(receiver, rows) for receiver in receivers}
        joint = {(m.last.job, receiver) for receiver, runs in owed.items() for m in runs}
        todo = []
        for r in rows:
            for receiver in receivers:
                event = lja_judge.due(r, self.book.told.get((r.job, receiver)))
                if event and (r.job, receiver) not in joint:
                    first_t = self.book.late[r.job][0] if r.job in self.book.late else None
                    todo.append(Due(receiver, event, [r.job], lja_judge.message(r, event, first_t)))
        for receiver, runs in owed.items():
            if runs:
                jobs = sorted({m.last.job for m in runs})
                todo.append(Due(receiver, "back", jobs, lja_judge.missed_message(runs)))
        return todo

    def _send(self, check_t: int, todo: list[Due], shown: lja_send.Result, cut_at: float) -> list[lja_judge.Sent]:
        """Sends what is due; one row per job. The top line was shown when the state file was written."""
        commands = [self._command(d.receiver, d.text) for d in todo if d.receiver != TOP_LINE]
        ended = iter(lja_send.send_all(commands, cut_at))
        sends = []
        for d in todo:
            e = shown if d.receiver == TOP_LINE else next(ended)
            sends += [lja_judge.Sent(check_t, j, d.event, d.receiver, e.sent_t, e.seconds, e.result, d.text) for j in d.jobs]
        return sends

    def _command(self, receiver: str, text: str) -> list[str]:
        if receiver == NOTIFICATION:
            return lja_send.notify_command(self.args.notify, text)
        return lja_send.inbox_command(self.args.inbox, self.args.sender, self.members[receiver], text)

    def _keep(self, check_t: int, rows: list[lja_judge.Age]) -> None:
        """Writes the sends, and the rows once a minute. A day that is over is held until its rows are written."""
        if check_t // lja_read.DAY != self.ages.check_t // lja_read.DAY:
            self.past.append(self.ages)
            self.ages = lja_write.AgesDay(self.out, check_t)
        self.ages.held += rows
        self._write_held()
        if check_t - self.written_t >= WRITE_EVERY_S and self._try(self.ages.path.name, self.ages.write) is None:
            self.written_t = check_t

    def _write_held(self) -> None:
        """Writes what should be in a file already: the sends, and the days that are over."""
        if self.sent.unsaved:
            self._try(self.sent.path.name, self.sent.write)
        self.past = [day for day in self.past if self._try(day.path.name, day.write) is not None]

    def close(self) -> None:
        """Writes all that is still held."""
        self._write_held()
        self._try(self.ages.path.name, self.ages.write)


def _reached(job: str, sends: list[lja_judge.Sent]) -> str | None:
    """Each receiver the job's alarm reached, with its send time; None when it reached nobody."""
    return "; ".join(f"{s.receiver} {lja_judge.iso(s.sent_t)}" for s in sends if s.job == job and s.result == "ok") or None


def _begin(args: argparse.Namespace, check_t: int) -> Alarm:
    """Reads the job table and the own record. Raises Refused, BadTable or BadRecord."""
    jobs = lja_jobs.load(Path(args.jobs), frozenset(lja_read.KINDS))
    lja_jobs.refuse_alert_logs(jobs, Path(args.out))
    Path(args.out).mkdir(parents=True, exist_ok=True)
    return Alarm(args, jobs, check_t)


def _loop(args: argparse.Namespace) -> int:
    """Checks at each mark of the clock until SIGTERM, then writes the rows still held. A mark missed is not made up.

    When no file can be opened at the start, that is no bad table and no bad record: it begins at a later mark.
    """
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    alarm, start = None, Trouble()
    while not stop.is_set():
        check_t = int(time.time())
        try:
            alarm = alarm or _begin(args, check_t)
            start.note("start", None)
        except (lja_jobs.BadTable, lja_write.BadRecord) as e:
            if not (isinstance(e.__cause__, OSError) and e.__cause__.errno in NO_FILE_LEFT):
                raise
            start.note("start", str(e))
        if alarm:
            alarm.check(check_t)
        stop.wait(args.check_every - time.time() % args.check_every + 0.01)
    if alarm:
        alarm.close()
    return 1 if alarm and alarm.trouble.now else 0


def _once(args: argparse.Namespace) -> int:
    """One check, at --now when it is given."""
    check_t = int(time.time()) if args.now is None else args.now
    alarm = _begin(args, check_t)
    alarm.check(check_t)
    return 1 if alarm.trouble.now else 0


def main() -> int:
    """Runs the command; returns its exit code."""
    args = _settings()
    if not 1 <= args.check_every <= MAX_EVERY_S or (args.now is not None and not args.once):
        print(f"--check-every is 1 to {MAX_EVERY_S} seconds, and --now is only for --once", file=sys.stderr)
        return 3
    try:
        return _once(args) if args.once else _loop(args)
    except lja_jobs.Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2
    except (lja_jobs.BadTable, lja_write.BadRecord) as e:
        print(e, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
