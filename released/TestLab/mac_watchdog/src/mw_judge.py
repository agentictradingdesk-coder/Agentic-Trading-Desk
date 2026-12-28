"""L3 of mac_watchdog: one judge per check (ARCHITECTURE 6.3, F1-F5, F10; rulings 1 and 2).

Each judge returns a Row (check, state, since, detail). Ages are whole seconds against the round time; since is the time
of the last good reading the check can see, kept from the state before while the state does not change (ruling 1 point 1).
"""
from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass
from datetime import datetime

from mw_probe import Connect
from mw_remote import Readings
from mw_settings import Settings

NOT_READ = 'not read'


@dataclass(frozen=True)
class Row:
    """One output row of a round."""

    utc: str
    check: str
    state: str
    since: str
    detail: str


def iso(t: int) -> str:
    """Unix seconds -> YYYY-MM-DDTHH:MM:SSZ."""
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))


def utc_seconds(value: object) -> int | None:
    """A health row's utc (ISO 8601 text or unix seconds) -> whole unix seconds; None when it is neither."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return math.floor(value)
    if not isinstance(value, str):
        return None
    try:
        stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        return None
    if stamp.tzinfo is None:
        return None
    return math.floor(stamp.timestamp())


def since_for(state: str, reading: int | None, before: dict | None, now: int) -> str:
    """since: kept from the state before while the state is the same; else the good reading's time, else the round time."""
    if before and before.get('state') == state and isinstance(before.get('since'), str):
        return before['since']
    return iso(reading if reading is not None else now)


def make_row(check: str, state: str, detail: str, reading: int | None, before: dict | None, now: int) -> Row:
    """The row of a judged check."""
    return Row(iso(now), check, state, since_for(state, reading, before, now), detail)


def judge_main_up(c: Connect, before: dict | None, now: int) -> Row:
    """main_up: OK when the connect succeeded, detail its time in ms; else DOWN, detail why."""
    if c.ok:
        return make_row('main_up', 'OK', f'{c.ms} ms', now, before, now)
    return make_row('main_up', 'DOWN', f'no connect: {c.reason}', None, before, now)


def last_row(lines: list[str]) -> dict | None:
    """The last line of a part that is a json object with a utc, else None."""
    for line in reversed(lines):
        try:
            doc = json.loads(line)
        except ValueError:
            continue
        if isinstance(doc, dict) and utc_seconds(doc.get('utc')) is not None:
            return doc
    return None


def zero_lines(doc: dict) -> list[str]:
    """The line names of conns whose frames is 0 (values that are not objects are skipped)."""
    conns = doc.get('conns')
    if not isinstance(conns, dict):
        return []
    return [name for name, c in conns.items() if isinstance(c, dict) and c.get('frames') == 0]


def short(part: str) -> str:
    """A part's short name: part_book -> book."""
    return part.removeprefix('part_')


def judge_recorder(s: Settings, r: Readings, before: dict | None, now: int) -> Row:
    """recorder: each part judged alone on its last row; the oldest decides the age and is named; DOWN over the limit,
    on a missing or unreadable part, or on a line with 0 frames (ruling 2 point 3)."""
    times: dict[str, int] = {}
    bad: list[str] = []
    zeros: list[str] = []
    for part in s.health_parts:
        lines = r.health.get(part)
        doc = last_row(lines) if lines else None
        if lines is None:
            bad.append(f'missing: {part}')
        elif doc is None:
            bad.append(f'unreadable: {part}')
        else:
            times[part] = utc_seconds(doc.get('utc')) or 0
            zeros += [f'{short(part)} {line} 0 frames' for line in zero_lines(doc)]
    reading = max(times.values()) if times else None
    words = bad + zeros
    if times:
        oldest = min(times, key=lambda p: (times[p], s.health_parts.index(p)))
        age = now - times[oldest]
        words.append(f'{short(oldest)} {age} s')
        if age > s.recorder_max_age_s:
            bad.append('old')
    state = 'DOWN' if bad or zeros else 'OK'
    return make_row('recorder', state, ', '.join(words), reading, before, now)


def judge_paper(s: Settings, r: Readings, before: dict | None, now: int) -> Row:
    """paper: OK when run.log is at most paper_max_age_s old or its last line is an idle line; detail the age in s."""
    if r.paper is None:
        return make_row('paper', 'DOWN', 'missing: paper_log', None, before, now)
    try:
        mtime = float(r.paper[0])
    except ValueError:
        return make_row('paper', 'DOWN', 'unreadable: paper_log', None, before, now)
    age = math.floor(now - mtime)
    idle = r.paper[1].strip() in [x.strip() for x in s.idle_lines]
    state = 'OK' if age <= s.paper_max_age_s or idle else 'DOWN'
    return make_row('paper', state, f'{age} s', math.floor(mtime), before, now)


def first_value(obj: object, key: str) -> object:
    """The first value of key anywhere inside a json value (depth first, in order), else None."""
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            got = first_value(v, key)
            if got is not None:
                return got
    if isinstance(obj, list):
        for v in obj:
            got = first_value(v, key)
            if got is not None:
                return got
    return None


def as_of_seconds(text: str) -> int | None:
    """The as_of_us of one export file, in whole seconds; None when absent or not a whole number."""
    try:
        value = first_value(json.loads(text), 'as_of_us')
    except ValueError:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value // 1_000_000


def judge_live(s: Settings, r: Readings, day: str, before: dict | None, now: int) -> Row:
    """live: the newest export is the largest as_of_us over today's files (ruling 2 point 1); OK at most live_max_age_s."""
    folder = f'day={day.replace("-", "")}'
    if not r.exports:
        return make_row('live', 'DOWN', f'missing: {folder}', None, before, now)
    found = [t for t in (as_of_seconds(x) for x in r.exports) if t is not None]
    if not found:
        return make_row('live', 'DOWN', f'no as_of_us: {folder}', None, before, now)
    newest = max(found)
    age = now - newest
    state = 'OK' if age <= s.live_max_age_s else 'DOWN'
    return make_row('live', state, f'{age} s', newest, before, now)


def not_read(check: str, before: dict | None, now: int) -> Row:
    """A check that could not be read this round: DOWN 'not read', since kept from the state before (ruling 2 point 2)."""
    since = before['since'] if before and isinstance(before.get('since'), str) else iso(now)
    return Row(iso(now), check, 'DOWN', since, NOT_READ)


def judge_ssh(c: Connect, r: Readings | None, before: dict | None, now: int) -> Row | None:
    """The ssh row (log and alert only): None when the host did not answer (ssh not tried); else OK or DOWN, why."""
    if not c.ok or r is None:
        return None
    if r.ok:
        return make_row('ssh', 'OK', 'read', now, before, now)
    return make_row('ssh', 'DOWN', r.reason, None, before, now)


def judge_all(s: Settings, c: Connect, r: Readings | None, state: dict, now: int) -> list[Row]:
    """The four rows in order main_up, recorder, paper, live; the three remote ones 'not read' when r is None or failed."""
    day = time.strftime('%Y-%m-%d', time.gmtime(now))
    rows = [judge_main_up(c, state.get('main_up'), now)]
    if r is None or not r.ok:
        return rows + [not_read(x, state.get(x), now) for x in ('recorder', 'paper', 'live')]
    rows.append(judge_recorder(s, r, state.get('recorder'), now))
    rows.append(judge_paper(s, r, state.get('paper'), now))
    rows.append(judge_live(s, r, day, state.get('live'), now))
    return rows
