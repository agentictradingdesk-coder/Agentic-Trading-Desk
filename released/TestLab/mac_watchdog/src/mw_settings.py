"""L1 of mac_watchdog: load and check the settings json (ARCHITECTURE sections 6.1, 10, 15).

The only place a machine name, path or command comes in. Refusals (exit 2) and unreadable settings (exit 3) are decided
here, before any connect, ssh or alert call.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

REQUIRED = (
    'host', 'ssh_user', 'ssh_port', 'health_root', 'health_parts', 'paper_log', 'export_root', 'read_paths',
    'connect_timeout_s', 'ssh_timeout_s', 'recorder_max_age_s', 'paper_max_age_s', 'live_max_age_s', 'idle_lines',
    'alert_command', 'allow_list', 'log_path', 'status_path', 'state_path',
)
OPTIONAL = {'alert_timeout_s': 2, 'interval_s': 30}
PLAIN_NAME = re.compile(r'^[A-Za-z0-9_.][A-Za-z0-9_.-]*$')
PART_NAME = re.compile(r'^[A-Za-z0-9_.-]+$')


class SettingsError(Exception):
    """Settings that cannot be read or lack a key (exit 3)."""


class Refused(Exception):
    """Settings the tool refuses to run (exit 2)."""


@dataclass(frozen=True)
class Settings:
    """The checked settings of one watcher."""

    host: str
    ssh_user: str
    ssh_port: int
    health_root: str
    health_parts: tuple[str, ...]
    paper_log: str
    export_root: str
    connect_timeout_s: float
    ssh_timeout_s: float
    recorder_max_age_s: int
    paper_max_age_s: int
    live_max_age_s: int
    idle_lines: tuple[str, ...]
    alert_command: tuple[str, ...]
    alert_timeout_s: float
    log_path: str
    status_path: str
    state_path: str
    interval_s: float


def read_doc(path: str) -> dict:
    """The settings file as a json object; SettingsError when missing, not json or not an object."""
    try:
        text = Path(path).read_text(encoding='utf-8')
    except OSError as e:
        raise SettingsError(f'settings not readable: {path}: {e.strerror}') from e
    try:
        doc = json.loads(text)
    except ValueError as e:
        raise SettingsError(f'settings not json: {path}: {e}') from e
    if not isinstance(doc, dict):
        raise SettingsError(f'settings not a json object: {path}')
    return doc


def words(doc: dict, key: str) -> tuple[str, ...]:
    """A list of text values of key; SettingsError otherwise."""
    value = doc[key]
    if not isinstance(value, list) or not all(isinstance(w, str) for w in value):
        raise SettingsError(f'settings key {key}: not a list of text')
    return tuple(value)


def text(doc: dict, key: str) -> str:
    """A non-empty text value of key; SettingsError otherwise."""
    value = doc[key]
    if not isinstance(value, str) or not value:
        raise SettingsError(f'settings key {key}: not a text')
    return value


def number(doc: dict, key: str) -> float:
    """A positive number value of key; SettingsError otherwise."""
    value = doc.get(key, OPTIONAL.get(key))
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise SettingsError(f'settings key {key}: not a positive number')
    return float(value)


def whole(doc: dict, key: str) -> int:
    """A positive whole number value of key; SettingsError otherwise."""
    value = doc[key]
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise SettingsError(f'settings key {key}: not a positive whole number')
    return value


def inside(path: str, roots: tuple[str, ...]) -> bool:
    """True when path equals or lies inside one of roots, folder by folder (a text prefix is not a folder)."""
    parts = Path(os.path.normpath(path)).parts
    for root in roots:
        top = Path(os.path.normpath(root)).parts
        if parts[:len(top)] == top:
            return True
    return False


def refuse_checks(doc: dict) -> None:
    """Raise Refused for an unknown key, a host or user that is not a plain name, a read path outside read_paths, a
    part name with a slash, or an alert command not in allow_list."""
    unknown = sorted(set(doc) - set(REQUIRED) - set(OPTIONAL))
    if unknown:
        raise Refused(f'unknown settings keys: {", ".join(unknown)}')
    for key in ('host', 'ssh_user'):
        if not PLAIN_NAME.match(text(doc, key)):
            raise Refused(f'{key} is not a plain name: {doc[key]!r}')
    roots = words(doc, 'read_paths')
    if not roots or not all(Path(r).is_absolute() for r in roots):
        raise Refused('read_paths must be absolute paths')
    parts = words(doc, 'health_parts')
    bad_parts = [p for p in parts if not PART_NAME.match(p) or p in ('.', '..')]
    if not parts or bad_parts:
        raise Refused(f'health_parts must be plain folder names: {bad_parts}')
    reads = [os.path.join(text(doc, 'health_root'), p) for p in parts]
    reads += [text(doc, 'paper_log'), text(doc, 'export_root')]
    outside = [p for p in reads if not Path(p).is_absolute() or not inside(p, roots)]
    if outside:
        raise Refused(f'read paths outside read_paths: {", ".join(outside)}')
    command = words(doc, 'alert_command')
    allowed = doc['allow_list']
    if not isinstance(allowed, list) or not all(isinstance(a, list) for a in allowed):
        raise Refused('allow_list must be a list of word lists')
    if command and list(command) not in allowed:
        raise Refused(f'alert command not in allow_list: {list(command)}')


def load(path: str) -> Settings:
    """The checked settings of the file at path. SettingsError (exit 3): unreadable, a needed key missing or of the
    wrong kind. Refused (exit 2): see refuse_checks."""
    doc = read_doc(path)
    missing = [k for k in REQUIRED if k not in doc]
    if missing:
        raise SettingsError(f'settings key missing: {", ".join(missing)}')
    refuse_checks(doc)
    return Settings(
        host=text(doc, 'host'), ssh_user=text(doc, 'ssh_user'), ssh_port=whole(doc, 'ssh_port'),
        health_root=text(doc, 'health_root'), health_parts=words(doc, 'health_parts'),
        paper_log=text(doc, 'paper_log'), export_root=text(doc, 'export_root'),
        connect_timeout_s=number(doc, 'connect_timeout_s'), ssh_timeout_s=number(doc, 'ssh_timeout_s'),
        recorder_max_age_s=whole(doc, 'recorder_max_age_s'), paper_max_age_s=whole(doc, 'paper_max_age_s'),
        live_max_age_s=whole(doc, 'live_max_age_s'), idle_lines=words(doc, 'idle_lines'),
        alert_command=words(doc, 'alert_command'), alert_timeout_s=number(doc, 'alert_timeout_s'),
        log_path=text(doc, 'log_path'), status_path=text(doc, 'status_path'), state_path=text(doc, 'state_path'),
        interval_s=number(doc, 'interval_s'),
    )
