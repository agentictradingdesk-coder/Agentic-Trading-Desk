"""L4 of mac_watchdog: the state file, the status json, the tsv log and the alert call (ARCHITECTURE F6, F10, 5.2, 6.4).

A row is logged and alerted only on a change against the state file's last judged state; on a first round DOWN is a
change and OK is not (ruling 1 point 2). 'not read' rows never change and leave the state file's entry as it was
(ruling 2 point 2). The status json and the state file are replaced whole each round; the log is appended.
"""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

from mw_judge import NOT_READ, Row
from mw_settings import Settings

HEADER = ('utc', 'check', 'state', 'since', 'detail')


def read_state(path: str) -> dict:
    """The state file as check -> {state, since}; empty on a first round or an unreadable file."""
    try:
        doc = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    if not isinstance(doc, dict):
        return {}
    return {k: v for k, v in doc.items() if isinstance(v, dict)}


def changed(row: Row, before: dict | None) -> bool:
    """True when row's state differs from the last judged state; a first DOWN is a change, a first OK is not."""
    if row.detail == NOT_READ:
        return False
    if before is None:
        return row.state == 'DOWN'
    return before.get('state') != row.state


def clean(word: str) -> str:
    """A field with no tab or line break, so one row stays one tsv line."""
    return ' '.join(word.split())


def replace_text(path: str, text: str) -> None:
    """Write text to path through a temp file in the same folder, then replace (the close is inside the try)."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(f'.{target.name}.tmp')
    try:
        with tmp.open('w', encoding='utf-8') as fh:
            fh.write(text)
        os.replace(tmp, target)
    finally:
        if tmp.is_file():
            tmp.unlink()


def append_rows(path: str, rows: list[Row]) -> None:
    """Append rows to the tsv log, writing the header first when the log is new."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    new = not target.is_file()
    with target.open('a', encoding='utf-8', newline='') as fh:
        out = csv.writer(fh, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE, escapechar='\\')
        if new:
            out.writerow(HEADER)
        out.writerows([clean(str(v)) for v in (r.utc, r.check, r.state, r.since, r.detail)] for r in rows)


def call_alert(s: Settings, row: Row) -> None:
    """Call the alert command once with the row's words (no shell, alert_timeout_s); a failure is told on stderr."""
    argv = [*s.alert_command, row.utc, row.check, row.state, row.since, clean(row.detail)]
    try:
        done = subprocess.run(argv, capture_output=True, timeout=s.alert_timeout_s, check=False)
    except subprocess.TimeoutExpired:
        print(f'alert command timed out after {s.alert_timeout_s} s', file=sys.stderr)
        return
    except OSError as e:
        print(f'alert command not started: {e}', file=sys.stderr)
        return
    if done.returncode != 0:
        print(f'alert command exit {done.returncode}', file=sys.stderr)


def apply(s: Settings, rows: list[Row], ssh: Row | None, state: dict) -> None:
    """Log and alert each changed row (the four checks and the ssh row), then rewrite the status json and state file."""
    judged = rows[:1] + ([ssh] if ssh is not None else []) + rows[1:]
    moved = [r for r in judged if changed(r, state.get(r.check))]
    new_state = dict(state)
    for r in judged:
        if r.detail != NOT_READ:
            new_state[r.check] = {'state': r.state, 'since': r.since}
    if moved:
        append_rows(s.log_path, moved)
        if s.alert_command:
            for r in moved:
                call_alert(s, r)
    status = {'utc': rows[0].utc, 'checks': [asdict(r) for r in rows]}
    replace_text(s.status_path, json.dumps(status, sort_keys=True, indent=1) + '\n')
    replace_text(s.state_path, json.dumps(new_state, sort_keys=True, indent=1) + '\n')
