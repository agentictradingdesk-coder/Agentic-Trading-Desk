"""L3: age, late, reason, the runs of late checks, which sends are due, and the texts. No file and no clock here."""

import datetime as dt
from collections import defaultdict
from collections.abc import Iterable
from typing import NamedTuple

from lja_jobs import Job, limit_s
from lja_read import Reading

REPEAT_S = 600  # decisions.toml, when to send


class Age(NamedTuple):
    """One job at one check: a row of the AGES file."""

    check_t: int
    job: str
    newest_output_time: str | None
    age_s: float | None
    limit_s: int
    late: str
    reason: str
    warming_since: str | None
    alarm_sent_to: str | None = None


class Sent(NamedTuple):
    """One send to one receiver, for one job: a row of the SENT file."""

    check_t: int
    job: str
    event: str
    receiver: str
    sent_t: float
    seconds: float
    result: str
    message: str


class Told(NamedTuple):
    """The last send of a job that reached a receiver."""

    event: str
    check_t: int


class Run(NamedTuple):
    """An unbroken run of late checks that is over: its first check, its last row, and the check that was on time again."""

    first_t: int
    last: Age
    back_t: int


def iso(unix_s: float) -> str:
    """Unix seconds as ISO 8601 text in UTC."""
    return dt.datetime.fromtimestamp(unix_s, dt.UTC).isoformat().replace("+00:00", "Z")


def judge(job: Job, reading: Reading, check_t: int, warming_before: str | None) -> Age:
    """The job's row. warming_before: since when its row before said it warms up, None when it did not."""
    if reading.output_t is None:
        newest, age, reason = None, None, reading.reason
    else:
        newest, age = iso(reading.output_t), check_t - reading.output_t
        reason = "OLD" if age > limit_s(job) else "OK"
    late = reason != "OK"
    since = (warming_before or iso(check_t)) if late and reading.started else None
    return Age(check_t, job.job, newest, age, limit_s(job), "yes" if late else "no", reason, since)


def _knows_late(told: Told | None) -> bool:
    """Whether the last word that reached the receiver was that the job is late."""
    return told is not None and told.event != "back"


def due(row: Age, told: Told | None) -> str | None:
    """The event to send now to one receiver, or None. told: its last send that went through."""
    if row.late == "no":
        return "back" if _knows_late(told) else None
    if told is None or not _knows_late(told):
        return "late"
    return "still_late" if row.check_t - told.check_t >= REPEAT_S else None


class Book:
    """The late runs, what each receiver was told, and the runs that ended before a receiver was told of them.

    After a restart the day's AGES rows and the SENT rows are played back through the same two methods (see, note). So a
    run that began the day before counts from the first check of this day.
    """

    def __init__(self) -> None:
        self.late: dict[str, tuple[int, Age]] = {}  # per late job: the first check of its run, its last row
        self.told: dict[tuple[str, str], Told] = {}
        self.tried: dict[tuple[str, str], int] = {}  # the last check that sent, whether it went through or not
        self.missed: defaultdict[str, list[Run]] = defaultdict(list)  # per receiver

    def see(self, rows: list[Age]) -> None:
        """Takes in the rows of a check, before its sends."""
        for r in rows:
            if r.late == "yes":
                self.late[r.job] = (self.late[r.job][0] if r.job in self.late else r.check_t, r)
            elif r.job in self.late:
                first_t, last = self.late.pop(r.job)
                self._ended(Run(first_t, last, r.check_t))

    def _ended(self, run: Run) -> None:
        """Keeps the run for each receiver that was sent word of it in vain, or still waits for an older run of the job."""
        for (job, receiver), tried_t in self.tried.items():
            if job == run.last.job:
                in_vain = tried_t >= run.first_t and not _knows_late(self.told.get((job, receiver)))
                if in_vain or any(m.last.job == job for m in self.missed[receiver]):
                    self.missed[receiver].append(run)

    def note(self, sends: Iterable[Sent]) -> None:
        """Takes in sends; a failed one reached nobody. A "back" that arrived settles the job's missed runs."""
        for s in sends:
            self.tried[s.job, s.receiver] = s.check_t
            if s.result == "ok":
                self.told[s.job, s.receiver] = Told(s.event, s.check_t)
                if s.event == "back":
                    self.missed[s.receiver] = [m for m in self.missed[s.receiver] if m.last.job != s.job]

    def replay(self, checks: Iterable[list[Age]], sends: list[Sent]) -> None:
        """Plays the record back: the rows of each check in order, each after the sends of the checks before it."""
        done = 0
        for rows in checks:
            start = done
            while done < len(sends) and sends[done].check_t < rows[0].check_t:
                done += 1
            self.note(sends[start:done])
            self.see(rows)
        self.note(sends[done:])

    def owed(self, receiver: str, rows: list[Age]) -> list[Run]:
        """The runs to tell the receiver now: the missed ones of jobs on time at this check. A job late again waits."""
        on_time = {r.job for r in rows if r.late == "no"}
        return [m for m in self.missed[receiver] if m.last.job in on_time]


def _found(row: Age) -> str:
    """What was found of the job's output, in words."""
    if row.age_s is None:
        return "no output found" if row.reason == "NO_OUTPUT" else "not readable"
    return f"newest output {row.age_s:.0f} s old"


def message(row: Age, event: str, first_late_t: int | None = None) -> str:
    """The text of a send about one job. first_late_t: the first check of its late run, None when it is back.

    It names the job and never its path: the inbox program copies a file named in a text.
    """
    warming = f", warming up since {row.warming_since[11:16]}Z" if row.warming_since else ""
    words = {"late": f"late{warming}", "still_late": f"still late{warming}", "back": "back on time"}
    first = "" if first_late_t is None else f"; first late {iso(first_late_t)}"
    return f"{row.job}: {words[event]}; {_found(row)}; limit {row.limit_s} s{first}"


def missed_message(runs: list[Run]) -> str:
    """The one text that names every late run a receiver was not told of in time; empty when there is none."""
    if not runs:
        return ""
    each = [f"{m.last.job}: first late {iso(m.first_t)}, back on time {iso(m.back_t)}, {_found(m.last)}" for m in runs]
    return "; ".join([f"back on time, late runs with an alarm that did not arrive: {len(runs)}", *each])


def top_line(rows: list[Age], missed: str = "") -> str:
    """The screens' line: the late jobs, or that all are on time; then the missed runs the screens never showed."""
    late = [f"{r.job} ({_found(r)})" for r in rows if r.late == "yes"]
    now = f"LATE: {', '.join(late)}" if late else f"live outputs on time: {len(rows)} of {len(rows)}"
    return f"{now}; {missed}" if missed else now
