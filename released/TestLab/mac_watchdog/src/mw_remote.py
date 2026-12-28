"""L2 of mac_watchdog: the one read-only ssh command of a round and its parse (ARCHITECTURE F9, 6.6, 15).

The remote command is built here from fixed words (echo, if/test, tail, stat, cat) and the settings' paths, each quoted
with shlex.quote; no settings text is ever run. Its output is marked sections, one per reading.
"""
from __future__ import annotations

import shlex
import subprocess
from dataclasses import dataclass, field

from mw_settings import Settings

MISSING = '@@MISSING'
END = '@@END'
FILE = '@@F'


@dataclass(frozen=True)
class Readings:
    """Raw readings of one round. ok False when the ssh failed (reason says why); then nothing else is filled."""

    ok: bool
    reason: str = ''
    health: dict[str, list[str] | None] = field(default_factory=dict)
    paper: tuple[str, str] | None = None
    exports: tuple[str, ...] = ()


def part_file(s: Settings, part: str, day: str) -> str:
    """The health file of one part for a UTC day YYYY-MM-DD."""
    return f'{s.health_root.rstrip("/")}/{part}/health_{day}.jsonl'


def export_dir(s: Settings, day: str) -> str:
    """The export folder of a UTC day YYYY-MM-DD (named day=YYYYMMDD)."""
    return f'{s.export_root.rstrip("/")}/day={day.replace("-", "")}'


def remote_command(s: Settings, day: str) -> str:
    """The one remote shell text: per part its last two lines, run.log's mtime and last line, every export file."""
    out = []
    for i, part in enumerate(s.health_parts):
        q = shlex.quote(part_file(s, part, day))
        out.append(f'echo @@H{i}; if [ -f {q} ]; then tail -n 2 {q}; else echo {MISSING}; fi')
    q = shlex.quote(s.paper_log)
    out.append(f'echo @@P; if [ -f {q} ]; then stat -f %Fm {q}; tail -n 1 {q}; else echo {MISSING}; fi')
    d = shlex.quote(export_dir(s, day))
    out.append(f'echo @@E; for f in {d}/*.last.json; do if [ -f "$f" ]; then echo {FILE}; cat "$f"; echo; fi; done')
    out.append(f'echo {END}')
    return '; '.join(out)


def ssh_argv(s: Settings, day: str) -> list[str]:
    """The ssh argv: batch mode (no password prompt), port, user@host, the remote command as one word."""
    return ['ssh', '-o', 'BatchMode=yes', '-o', f'ConnectTimeout={round(s.connect_timeout_s)}', '-p', str(s.ssh_port),
            f'{s.ssh_user}@{s.host}', remote_command(s, day)]


def sections(lines: list[str], names: list[str]) -> dict[str, list[str]]:
    """The output lines grouped under each marker line of names (markers are whole lines)."""
    got: dict[str, list[str]] = {}
    current: list[str] | None = None
    for line in lines:
        if line in names:
            current = got.setdefault(line, [])
            continue
        if current is not None:
            current.append(line)
    return got


def parse(s: Settings, out: str) -> Readings:
    """The readings of the remote command's stdout; ok False when its end marker is missing."""
    lines = out.splitlines()
    if END not in lines:
        return Readings(ok=False, reason='output cut short')
    names = [f'@@H{i}' for i in range(len(s.health_parts))] + ['@@P', '@@E', END]
    sec = sections(lines, names)
    health: dict[str, list[str] | None] = {}
    for i, part in enumerate(s.health_parts):
        got = [x for x in sec.get(f'@@H{i}', []) if x.strip()]
        health[part] = None if got == [MISSING] else got
    p = sec.get('@@P', [])
    paper = (p[0], p[1] if len(p) > 1 else '') if p and p[0] != MISSING else None
    exports: list[str] = []
    for line in sec.get('@@E', []):
        if line == FILE:
            exports.append('')
        elif exports:
            exports[-1] += line + '\n'
    return Readings(ok=True, health=health, paper=paper, exports=tuple(exports))


def read(s: Settings, day: str) -> Readings:
    """Run the one ssh command (ssh_timeout_s, no shell) and parse it; a failure or timeout is Readings(ok=False)."""
    try:
        done = subprocess.run(ssh_argv(s, day), capture_output=True, text=True, timeout=s.ssh_timeout_s, check=False)
    except subprocess.TimeoutExpired:
        return Readings(ok=False, reason=f'timeout {round(s.ssh_timeout_s)} s')
    except OSError as e:
        return Readings(ok=False, reason=f'not started: {e.strerror or e}')
    if done.returncode != 0:
        why = ' '.join(str(done.stderr or '').split())[:200]
        return Readings(ok=False, reason=f'exit {done.returncode}: {why}')
    return parse(s, str(done.stdout or ''))
