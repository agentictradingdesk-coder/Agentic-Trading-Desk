"""T2 tests of mac_watchdog (tester3, 2026-12-12), written before any code from SCOPE.md, ARCHITECTURE.md, answers.toml
and lab owner rulings 1-4 (testlab/rulings/mac_watchdog_1.md .. _4.md).

How the tests drive the tool (standard library seams the code must use):
- entry: mac_watchdog.main(argv) returns the exit code (or raises SystemExit with it).
- round time: time.time(), read once per round (ARCHITECTURE 5.3 and 6.7); the tests fix it.
- main_up: socket.create_connection((host, ssh_port), timeout=connect_timeout_s); the tests answer or refuse it.
- the one ssh command and the alert command: subprocess.run(argv, ...), argv a list, no shell. An argv whose first word is
  ssh is the remote read: the tests run its remote command (the words after the user@host or host word) with /bin/sh on
  this Mac, so planted copies are read as the main Mac's files would be. Any other subprocess.run is the alert call.
Planted health rows are copies of real rows of the real store (part_main health_2026-12-12.jsonl), with utc and frames
changed; planted exports are copies of a real last.json with as_of_us changed.
"""
from __future__ import annotations

import calendar
import contextlib
import functools
import importlib
import io
import itertools
import json
import math
import os
import shlex
import socket
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

REAL_HEALTH = Path('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/health')
REAL_PAPER = Path('${HOME_DIR}/volat_lab/paper_run/run.log')
REAL_EXPORT = Path('${HOME_DIR}/volat_store/livelayer_shadow/export')
PARTS = ('part_main', 'part_trade', 'part_book')
CHECKS = ('main_up', 'recorder', 'paper', 'live')
HOST = 'mainmac'
IDLE = 'idle: market closed'
REAL_RUN = subprocess.run
REAL_TIME = time.time
LIMITS = {'recorder': 90, 'paper': 300, 'live': 180}
FORBIDDEN = ('rm', 'mv', 'cp', 'kill', 'pkill', 'launchctl', 'sudo', 'touch', 'tee', 'chmod', 'dd', 'shutdown', 'reboot')


def epoch(text: str) -> int:
    """ISO text YYYY-MM-DDTHH:MM:SSZ -> unix seconds."""
    return calendar.timegm(time.strptime(text, '%Y-%m-%dT%H:%M:%SZ'))


def iso(t: int) -> str:
    """Unix seconds -> ISO text YYYY-MM-DDTHH:MM:SSZ."""
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))


EX2_ROUND = epoch('2026-12-12T07:55:00Z')


def utc_seconds(value: object) -> int:
    """A health row's utc (ISO text or unix seconds) -> whole unix seconds, by datetime (separate from the tool)."""
    if isinstance(value, (int, float)):
        return math.floor(value)
    return math.floor(datetime.fromisoformat(str(value).replace('Z', '+00:00')).timestamp())


def first_line(path: Path) -> str:
    """The first line of a text file."""
    with path.open(encoding='utf-8') as fh:
        return fh.readline().rstrip('\n')


def last_line(path: Path) -> str:
    """The last non-empty line of a text file, read from its end."""
    with path.open('rb') as fh:
        fh.seek(0, os.SEEK_END)
        size = fh.tell()
        fh.seek(max(0, size - 200_000))
        lines = [x for x in fh.read().decode('utf-8', 'replace').splitlines() if x.strip()]
    return lines[-1] if lines else ''


def line_at(path: Path, k: int) -> str:
    """Line k (0-based) of a text file."""
    with path.open(encoding='utf-8') as fh:
        return next(itertools.islice(fh, k, k + 1)).rstrip('\n')


@functools.lru_cache(maxsize=1)
def real_health_text() -> str:
    """One real health row as stored (part_main, 12 Dec 2026, first row)."""
    return first_line(REAL_HEALTH / 'part_main' / 'health_2026-12-12.jsonl')


@functools.lru_cache(maxsize=1)
def real_export_text() -> str:
    """One real live export last.json as stored (the newest day folder's first file)."""
    days = sorted(REAL_EXPORT.glob('day=*'))
    files = sorted(days[-1].glob('*.last.json'))
    return files[0].read_text(encoding='utf-8')


def find_key(obj: object, key: str) -> object:
    """The first value of key anywhere inside a json object, else None."""
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            got = find_key(v, key)
            if got is not None:
                return got
    if isinstance(obj, list):
        for v in obj:
            got = find_key(v, key)
            if got is not None:
                return got
    return None


def set_key(obj: object, key: str, value: object) -> bool:
    """Replace every value of key inside a json object; True when one was found."""
    found = False
    if isinstance(obj, dict):
        if key in obj:
            obj[key] = value
            found = True
        for v in obj.values():
            found = set_key(v, key, value) or found
    if isinstance(obj, list):
        for v in obj:
            found = set_key(v, key, value) or found
    return found


def health_row(utc: object, zero: str | None = None) -> str:
    """A copy of the real health row with utc set and, if zero is a line name, that line's frames set to 0."""
    row = json.loads(real_health_text())
    row['utc'] = utc
    if zero is not None:
        row['conns'][zero]['frames'] = 0
    return json.dumps(row)


def export_doc(as_of_us: int) -> str:
    """A copy of the real last.json with as_of_us set."""
    doc = json.loads(real_export_text())
    if not set_key(doc, 'as_of_us', as_of_us):
        doc['as_of_us'] = as_of_us
    return json.dumps(doc)


class FakeSock:
    """What the planted create_connection returns: a socket that only closes."""

    def close(self) -> None:
        """Nothing to close."""

    def __enter__(self) -> FakeSock:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


def as_output(kwargs: dict, text: str) -> str | bytes:
    """text as the tool asked subprocess output: str when text/encoding was asked, else bytes."""
    if kwargs.get('text') or kwargs.get('universal_newlines') or kwargs.get('encoding'):
        return text
    return text.encode()


def remote_part(words: list[str], host: str) -> str:
    """The remote command of an ssh argv: every word after the host (or user@host) word."""
    for i, w in enumerate(words[1:], 1):
        if w == host or w.endswith('@' + host):
            return ' '.join(words[i + 1:])
    raise AssertionError(f'no host word {host} in ssh argv {words}')


@dataclass
class Row:
    """One output row."""
    utc: str
    check: str
    state: str
    since: str
    detail: str


@dataclass
class Result:
    """One --once run."""
    code: int
    out: str
    err: str
    rows: list[Row]

    def row(self, check: str) -> Row:
        """The row of one check."""
        got = [r for r in self.rows if r.check == check]
        assert len(got) == 1, f'{check}: {len(got)} rows in {self.out!r}'
        return got[0]


def parse_rows(out: str) -> list[Row]:
    """The tsv rows of stdout whose check field is one of the four checks."""
    rows = []
    for line in out.splitlines():
        f = line.split('\t')
        if len(f) == 5 and f[1] in CHECKS:
            rows.append(Row(*f))
    return rows


class Rig:
    """A planted main Mac in a folder, a fixed clock, a planted connect, ssh run locally, alert calls counted."""

    def __init__(self, root: Path, mp: pytest.MonkeyPatch) -> None:
        self.root = root
        self.clock = EX2_ROUND
        self.up = True
        self.ssh = 'run'
        self.ssh_calls: list[tuple[list[str], dict]] = []
        self.alerts: list[list[str]] = []
        self.connects: list[tuple[object, object]] = []
        self.over: dict = {}
        (root / 'out').mkdir(parents=True, exist_ok=True)
        mp.setattr(time, 'time', self.now)
        mp.setattr(socket, 'create_connection', self.connect)
        mp.setattr(subprocess, 'run', self.run)

    def now(self) -> float:
        """The planted clock."""
        return float(self.clock)

    def connect(self, address: object, timeout: object = None, *args: object, **kwargs: object) -> FakeSock:
        """The planted TCP connect: answers when up, else refuses."""
        self.connects.append((address, timeout))
        if not self.up:
            raise OSError('planted: host unreachable')
        return FakeSock()

    def run(self, argv: object, *args: object, **kwargs: object) -> object:
        """ssh: run its remote command here with /bin/sh (or fail it); anything else: an alert call, counted."""
        words = [str(w) for w in argv] if isinstance(argv, (list, tuple)) else [str(argv)]
        if Path(words[0]).name != 'ssh':
            self.alerts.append(words)
            return subprocess.CompletedProcess(words, 0, as_output(kwargs, ''), as_output(kwargs, ''))
        self.ssh_calls.append((words, dict(kwargs)))
        if self.ssh == 'fail':
            return subprocess.CompletedProcess(words, 255, as_output(kwargs, ''),
                                               as_output(kwargs, 'Permission denied (publickey).'))
        if self.ssh == 'timeout':
            raise subprocess.TimeoutExpired(words, float(str(kwargs.get('timeout') or 10)))
        return REAL_RUN(['/bin/sh', '-c', remote_part(words, HOST)], *args, **kwargs)

    def day(self, dash: bool = True) -> str:
        """The UTC day of the clock, YYYY-MM-DD or YYYYMMDD."""
        return time.strftime('%Y-%m-%d' if dash else '%Y%m%d', time.gmtime(self.clock))

    def health_lines(self, part: str, lines: list[str], day: str | None = None) -> None:
        """Write a part's health file of a day (default the clock's day) with these lines."""
        d = self.root / 'health' / part
        d.mkdir(parents=True, exist_ok=True)
        (d / f'health_{day or self.day()}.jsonl').write_text('\n'.join(lines) + '\n', encoding='utf-8')

    def health(self, part: str, age: int, zero: str | None = None, as_number: bool = False) -> None:
        """A part whose last row is age s old; an older first row has a 0-frame line (only the last row counts)."""
        last = self.clock - age
        utc_last: object = last if as_number else iso(last)
        utc_first: object = last - 60 if as_number else iso(last - 60)
        self.health_lines(part, [health_row(utc_first, zero='MARK1'), health_row(utc_last, zero=zero)])

    def paper(self, age: int, last: str = 'round done', mtime_from: int | None = None) -> None:
        """run.log with this last line, written age s before the clock."""
        p = self.root / 'paper' / 'run.log'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f'start\n{last}\n', encoding='utf-8')
        t = (mtime_from if mtime_from is not None else self.clock) - age
        os.utime(p, (t, t))

    def live(self, ages: dict[str, int], day: str | None = None, base: int | None = None) -> None:
        """One NAME.last.json per entry in day=DAY (default the clock's), as_of_us age s before base (default clock)."""
        d = self.root / 'export' / f'day={day or self.day(dash=False)}'
        d.mkdir(parents=True, exist_ok=True)
        for name, age in ages.items():
            as_of = ((base if base is not None else self.clock) - age) * 1_000_000 + 123_456
            (d / f'{name}.last.json').write_text(export_doc(as_of), encoding='utf-8')

    def fresh(self) -> None:
        """Every reading fresh: parts 5, 10, 20 s old, run.log 40 s, export 60 s."""
        for part, age in zip(PARTS, (5, 10, 20), strict=True):
            self.health(part, age)
        self.paper(40)
        self.live({'BTCUSDT': 60})

    def settings_doc(self) -> dict:
        """The planted settings (every key of ARCHITECTURE section 10), with self.over applied."""
        r = self.root
        alert = [sys.executable, '-B', str(r / 'alert.py')]
        doc = {
            'host': HOST, 'ssh_user': 'owner', 'ssh_port': 22,
            'health_root': str(r / 'health'), 'health_parts': list(PARTS),
            'paper_log': str(r / 'paper' / 'run.log'), 'export_root': str(r / 'export'),
            'read_paths': [str(r / 'health' / p) for p in PARTS] + [str(r / 'paper' / 'run.log'), str(r / 'export')],
            'connect_timeout_s': 3, 'ssh_timeout_s': 10,
            'recorder_max_age_s': 90, 'paper_max_age_s': 300, 'live_max_age_s': 180,
            'idle_lines': [IDLE], 'alert_command': alert, 'allow_list': [alert], 'alert_timeout_s': 2,
            'log_path': str(r / 'out' / 'watch_log.tsv'), 'status_path': str(r / 'out' / 'status.json'),
            'state_path': str(r / 'out' / 'state.json'), 'interval_s': 30,
        }
        doc.update(self.over)
        return doc

    def write_settings(self, doc: dict | None = None) -> Path:
        """Write the settings json; returns its path."""
        p = self.root / 'settings.json'
        p.write_text(json.dumps(doc if doc is not None else self.settings_doc()), encoding='utf-8')
        return p

    def once(self, settings_path: Path | None = None) -> Result:
        """One --once run of the tool in this process."""
        path = settings_path if settings_path is not None else self.write_settings()
        mod = importlib.import_module('mac_watchdog')
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                got = mod.main(['--settings', str(path), '--once'])
            except SystemExit as e:
                got = e.code
        code = 0 if got is None else got if isinstance(got, int) else 1
        return Result(code, out.getvalue(), err.getvalue(), parse_rows(out.getvalue()))

    def log_rows(self) -> list[list[str]]:
        """The tsv log's data rows (the header checked and dropped); none when there is no log."""
        p = self.root / 'out' / 'watch_log.tsv'
        if not p.exists():
            return []
        lines = p.read_text(encoding='utf-8').splitlines()
        assert lines[0].split('\t') == ['utc', 'check', 'state', 'since', 'detail']
        return [x.split('\t') for x in lines[1:] if x.strip()]


def alert_text(rig: Rig, i: int) -> str:
    """Alert call i as one text."""
    return ' '.join(rig.alerts[i])


# ---------------------------------------------------------------- known answers


def test_known_example2_recorder_down_114_s_one_alert(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Example 2 (ruling 1 points 1-2): last rows 07:53:06Z, round 07:55:00Z: recorder DOWN 114 s, since 07:53:06Z."""
    rig = Rig(tmp_path, monkeypatch)
    for part in PARTS:
        rig.health(part, 114)
    rig.paper(40)
    rig.live({'BTCUSDT': 60})
    r = rig.once()
    assert r.code == 0
    assert [x.check for x in r.rows] == list(CHECKS)
    rec = r.row('recorder')
    assert (rec.utc, rec.state, rec.since) == ('2026-12-12T07:55:00Z', 'DOWN', '2026-12-12T07:53:06Z')
    assert rec.detail.endswith('114 s')
    assert [r.row(c).state for c in ('main_up', 'paper', 'live')] == ['OK', 'OK', 'OK']
    assert len(rig.alerts) == 1 and 'recorder' in alert_text(rig, 0) and 'DOWN' in alert_text(rig, 0)
    assert [x[1:3] for x in rig.log_rows()] == [['recorder', 'DOWN']]
    rig.clock += 30
    r2 = rig.once()
    rec2 = r2.row('recorder')
    assert (rec2.state, rec2.since) == ('DOWN', '2026-12-12T07:53:06Z')
    assert rec2.detail.endswith('144 s')
    assert len(rig.alerts) == 1
    assert len(rig.log_rows()) == 1


def test_known_first_round_all_ok_details_no_alert(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Example 1 by shape on planted fresh copies: four OK rows, ages in s, connect in ms; OK on a first round alerts nothing."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    r = rig.once()
    assert r.code == 0
    assert [(x.check, x.state) for x in r.rows] == [(c, 'OK') for c in CHECKS]
    assert all(x.utc == '2026-12-12T07:55:00Z' for x in r.rows)
    d = {x.check: x.detail for x in r.rows}
    assert d['main_up'].endswith(' ms') and d['main_up'][:-3].isdigit()
    assert d['recorder'].endswith('20 s')
    assert (d['paper'], d['live']) == ('40 s', '60 s')
    assert rig.alerts == []
    assert rig.log_rows() == []


@pytest.mark.parametrize(('check', 'age', 'state'), [
    ('recorder', 90, 'OK'), ('recorder', 91, 'DOWN'),
    ('paper', 300, 'OK'), ('paper', 301, 'DOWN'),
    ('live', 180, 'OK'), ('live', 181, 'DOWN'),
])
def test_known_threshold_at_most_is_ok(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, check: str, age: int,
                                       state: str) -> None:
    """D10: an age at most the threshold is OK, one second more is DOWN; the detail is the age in s."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    if check == 'recorder':
        rig.health('part_trade', age)
    if check == 'paper':
        rig.paper(age)
    if check == 'live':
        rig.live({'BTCUSDT': age})
    row = rig.once().row(check)
    assert row.state == state
    assert row.detail.endswith(f'{age} s')


def test_known_oldest_part_decides_and_is_named(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ruling 2 point 3: main 5 s, trade 10 s, book 114 s: DOWN, detail names book and 114 s (a live part hides nothing)."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.health('part_book', 114)
    row = rig.once().row('recorder')
    assert row.state == 'DOWN'
    assert 'book' in row.detail and row.detail.endswith('114 s')


def test_known_zero_frames_names_part_and_line(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ruling 2 point 3: a line with 0 frames in part_trade's last row: DOWN, detail names trade and the line KL2."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.health('part_trade', 10, zero='KL2')
    row = rig.once().row('recorder')
    assert row.state == 'DOWN'
    assert 'trade' in row.detail and 'KL2' in row.detail


def test_known_paper_idle_line_is_ok_when_old(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """F3: run.log 1000 s old with an idle last line is OK; with another last line it is DOWN, detail 1000 s."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.paper(1000, last=IDLE)
    assert rig.once().row('paper').state == 'OK'
    rig.paper(1000, last='order sent')
    row = rig.once().row('paper')
    assert (row.state, row.detail) == ('DOWN', '1000 s')


def test_known_live_newest_is_largest_as_of_not_mtime(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ruling 2 point 1: of two exports the one with the larger as_of_us counts, even when the other file is newer."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.live({'BTCUSDT': 30})
    rig.live({'ETHUSDT': 500})
    day = rig.root / 'export' / f'day={rig.day(dash=False)}'
    os.utime(day / 'BTCUSDT.last.json', (rig.clock - 400, rig.clock - 400))
    os.utime(day / 'ETHUSDT.last.json', (rig.clock - 1, rig.clock - 1))
    row = rig.once().row('live')
    assert (row.state, row.detail) == ('OK', '30 s')


def test_known_live_all_old_down_with_newest_age(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """F4: exports 400 s and 500 s old: live DOWN, detail 400 s (the newest as_of_us)."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.live({'BTCUSDT': 400, 'ETHUSDT': 500})
    row = rig.once().row('live')
    assert (row.state, row.detail) == ('DOWN', '400 s')


def test_known_live_reads_only_the_round_day(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """5.4: no export folder of today (only yesterday's, fresh): live DOWN, detail says missing."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    today = rig.root / 'export' / f'day={rig.day(dash=False)}'
    (today / 'BTCUSDT.last.json').unlink()
    today.rmdir()
    rig.live({'BTCUSDT': 60}, day='20261211')
    row = rig.once().row('live')
    assert row.state == 'DOWN' and 'missing' in row.detail


def test_known_missing_part_file_names_it(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """5.4: today's part_trade file missing: recorder DOWN, detail says missing and names trade."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    (rig.root / 'health' / 'part_trade' / f'health_{rig.day()}.jsonl').unlink()
    row = rig.once().row('recorder')
    assert row.state == 'DOWN' and 'missing' in row.detail and 'trade' in row.detail


def test_known_health_utc_as_unix_number(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Contract input (1): a utc written as unix seconds is read like the ISO one: 30 s OK, 100 s DOWN."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    for part in PARTS:
        rig.health(part, 30, as_number=True)
    row = rig.once().row('recorder')
    assert row.state == 'OK' and row.detail.endswith('30 s')
    for part in PARTS:
        rig.health(part, 100, as_number=True)
    row = rig.once().row('recorder')
    assert row.state == 'DOWN' and row.detail.endswith('100 s')


def test_known_recovery_logs_and_alerts_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """F6: recorder DOWN then OK: two log rows, two alert calls, the second with OK."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.health('part_main', 200)
    rig.once()
    rig.clock += 30
    rig.fresh()
    r = rig.once()
    assert r.row('recorder').state == 'OK'
    assert [x[1:3] for x in rig.log_rows()] == [['recorder', 'DOWN'], ['recorder', 'OK']]
    assert len(rig.alerts) == 2 and 'OK' in alert_text(rig, 1) and 'recorder' in alert_text(rig, 1)


def test_known_power_loss_gives_one_alert(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ruling 2 point 2: host down: main_up DOWN, the three others DOWN 'not read', since kept, no ssh, one alert."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    first = rig.once()
    since = {c: first.row(c).since for c in ('recorder', 'paper', 'live')}
    for _ in range(2):
        rig.clock += 30
        rig.up = False
        r = rig.once()
        assert r.code == 0 and r.row('main_up').state == 'DOWN'
        for c in ('recorder', 'paper', 'live'):
            assert (r.row(c).state, r.row(c).detail, r.row(c).since) == ('DOWN', 'not read', since[c])
    assert rig.ssh_calls[1:] == []
    assert len(rig.alerts) == 1 and 'main_up' in alert_text(rig, 0) and 'DOWN' in alert_text(rig, 0)
    rig.clock += 30
    rig.up = True
    rig.fresh()
    r = rig.once()
    assert [x.state for x in r.rows] == ['OK'] * 4
    assert len(rig.alerts) == 2 and 'main_up' in alert_text(rig, 1) and 'OK' in alert_text(rig, 1)
    assert [x[1:3] for x in rig.log_rows()] == [['main_up', 'DOWN'], ['main_up', 'OK']]


def test_known_ssh_failure_is_one_ssh_alert(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Ruling 2 point 2: host answers, ssh fails: main_up OK, three rows 'not read', one 'ssh' log row and alert; back: ssh OK."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.once()
    rig.clock += 30
    rig.ssh = 'fail'
    r = rig.once()
    assert r.code == 0 and len(r.rows) == 4 and r.row('main_up').state == 'OK'
    assert [(r.row(c).state, r.row(c).detail) for c in ('recorder', 'paper', 'live')] == [('DOWN', 'not read')] * 3
    assert len(rig.alerts) == 1 and 'ssh' in rig.alerts[0] and 'DOWN' in alert_text(rig, 0)
    assert [x[1:3] for x in rig.log_rows()] == [['ssh', 'DOWN']]
    rig.clock += 30
    rig.ssh = 'run'
    rig.fresh()
    r = rig.once()
    assert [x.state for x in r.rows] == ['OK'] * 4
    assert [x[1:3] for x in rig.log_rows()] == [['ssh', 'DOWN'], ['ssh', 'OK']]
    assert len(rig.alerts) == 2


def test_known_ssh_timeout_is_not_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """6.4: an ssh cut at its timeout ends the round normally: exit 0, the three remote checks 'not read'."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.ssh = 'timeout'
    r = rig.once()
    assert r.code == 0
    assert [(r.row(c).state, r.row(c).detail) for c in ('recorder', 'paper', 'live')] == [('DOWN', 'not read')] * 3


def test_known_status_json_holds_the_four_rows(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """7.2: status json = utc of the round and checks, the four rows as stdout shows them."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.health('part_main', 114)
    r = rig.once()
    doc = json.loads((rig.root / 'out' / 'status.json').read_text(encoding='utf-8'))
    assert doc['utc'] == '2026-12-12T07:55:00Z'
    got = [[c['utc'], c['check'], c['state'], c['since'], c['detail']] for c in doc['checks']]
    assert got == [[x.utc, x.check, x.state, x.since, x.detail] for x in r.rows]
    assert (rig.root / 'out' / 'state.json').exists()


def test_known_empty_alert_command_logs_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Contract: an empty alert command means log only: the change is logged, nothing is called."""
    rig = Rig(tmp_path, monkeypatch)
    rig.over = {'alert_command': [], 'allow_list': []}
    rig.fresh()
    rig.health('part_main', 114)
    assert rig.once().row('recorder').state == 'DOWN'
    assert rig.alerts == []
    assert [x[1:3] for x in rig.log_rows()] == [['recorder', 'DOWN']]


# ---------------------------------------------------------------- planted wrong inputs


def assert_refused(rig: Rig, r: Result, code: int) -> None:
    """Refused before anything: the exit code, no connect, no ssh, no alert, no row, nothing written."""
    assert r.code == code, (r.code, r.err)
    assert rig.connects == [] and rig.ssh_calls == [] and rig.alerts == []
    assert r.rows == []
    assert list((rig.root / 'out').iterdir()) == []


def test_planted_alert_command_not_allowed_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Example 3: an alert command not in the allow list: REFUSED, exit 2, nothing run or written."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.over = {'alert_command': ['/bin/rm', '-rf', str(tmp_path / 'paper')]}
    r = rig.once()
    assert_refused(rig, r, 2)
    assert 'REFUSED' in r.err


def test_planted_path_outside_read_paths_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Example 3: a paper_log outside the read paths: REFUSED, exit 2."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.over = {'paper_log': str(tmp_path / 'elsewhere' / 'run.log')}
    r = rig.once()
    assert_refused(rig, r, 2)
    assert 'REFUSED' in r.err


def test_planted_sibling_prefix_path_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Example 3: export_root .../export_evil is not inside the read path .../export (a text prefix is not a folder)."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.over = {'export_root': str(tmp_path / 'export_evil')}
    assert_refused(rig, rig.once(), 2)


def test_planted_host_as_ssh_option_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Section 15: a host that is not a plain name (starts with a dash, an ssh option) is refused, exit 2."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.over = {'host': '-oProxyCommand=touch PWNED'}
    assert_refused(rig, rig.once(), 2)


def test_planted_unknown_key_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Section 10: an unknown settings key is refused, exit 2."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.over = {'remote_command': 'rm -rf /'}
    assert_refused(rig, rig.once(), 2)


def test_planted_settings_not_json_exit_3(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Contract: settings that cannot be read: exit 3; a missing file: exit 3."""
    rig = Rig(tmp_path, monkeypatch)
    p = tmp_path / 'settings.json'
    p.write_text('{"host": ', encoding='utf-8')
    assert_refused(rig, rig.once(p), 3)
    assert_refused(rig, rig.once(tmp_path / 'no_such.json'), 3)


def test_planted_missing_key_exit_3_names_it(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Contract: settings lacking state_path: exit 3, stderr names state_path."""
    rig = Rig(tmp_path, monkeypatch)
    doc = rig.settings_doc()
    del doc['state_path']
    r = rig.once(rig.write_settings(doc))
    assert_refused(rig, r, 3)
    assert 'state_path' in r.err


def test_planted_path_words_are_never_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Section 15: a read path holding shell words is quoted: it is read, the words never run."""
    monkeypatch.chdir(tmp_path)
    rig = Rig(tmp_path, monkeypatch)
    root = tmp_path / 'h $(touch PWNED) `touch PWNED2`;touch PWNED3'
    rig.fresh()
    for part in PARTS:
        (root / part).mkdir(parents=True)
        src = tmp_path / 'health' / part / f'health_{rig.day()}.jsonl'
        (root / part / src.name).write_text(src.read_text(encoding='utf-8'), encoding='utf-8')
    doc = rig.settings_doc()
    doc['health_root'] = str(root)
    doc['read_paths'] = [str(root / p) for p in PARTS] + doc['read_paths'][3:]
    r = rig.once(rig.write_settings(doc))
    assert r.code == 0
    assert r.row('recorder').state == 'OK'
    assert [n for n in ('PWNED', 'PWNED2', 'PWNED3') if (tmp_path / n).exists()] == []


def test_planted_remote_command_is_one_read_only_ssh(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """F9 and 12.3: one TCP connect (3 s) and one ssh (10 s timeout) per round; the remote words only read."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    rig.once()
    assert len(rig.connects) == 1
    address, timeout = rig.connects[0]
    assert tuple(address) == (HOST, 22) and float(str(timeout)) == 3.0
    assert len(rig.ssh_calls) == 1
    words, kwargs = rig.ssh_calls[0]
    assert float(str(kwargs.get('timeout'))) == 10.0
    assert kwargs.get('shell') in (None, False)
    remote = shlex.split(remote_part(words, HOST).replace(';', ' ; ').replace('|', ' | '))
    assert [w for w in remote if w in FORBIDDEN or w.startswith('>>')] == []


# ---------------------------------------------------------------- properties (hypothesis)

PROP = settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])


@PROP
@given(ages=st.lists(st.integers(0, 400), min_size=3, max_size=3), offset=st.integers(0, 80_000))
def test_property_recorder_oldest_part_against_90(monkeypatch: pytest.MonkeyPatch, ages: list[int], offset: int) -> None:
    """For any three part ages: the age shown is the oldest, OK exactly when it is at most 90 s, DOWN names that part."""
    with tempfile.TemporaryDirectory() as d:
        rig = Rig(Path(d), monkeypatch)
        rig.clock = epoch('2026-12-12T00:00:00Z') + 500 + offset
        rig.fresh()
        for part, age in zip(PARTS, ages, strict=True):
            rig.health(part, age)
        row = rig.once().row('recorder')
    oldest = max(ages)
    assert row.state == ('OK' if oldest <= 90 else 'DOWN')
    assert row.detail.endswith(f'{oldest} s')
    if oldest > 90:
        assert any(p.removeprefix('part_') in row.detail for p, a in zip(PARTS, ages, strict=True) if a == oldest)


@PROP
@given(ages=st.lists(st.integers(0, 1000), min_size=1, max_size=5))
def test_property_live_age_is_the_largest_as_of(monkeypatch: pytest.MonkeyPatch, ages: list[int]) -> None:
    """For any set of today's exports: the age is that of the largest as_of_us, OK exactly when at most 180 s."""
    with tempfile.TemporaryDirectory() as d:
        rig = Rig(Path(d), monkeypatch)
        rig.fresh()
        (rig.root / 'export' / f'day={rig.day(dash=False)}' / 'BTCUSDT.last.json').unlink()
        rig.live({f'C{i}USDT': a for i, a in enumerate(ages)})
        row = rig.once().row('live')
    assert (row.state, row.detail) == ('OK' if min(ages) <= 180 else 'DOWN', f'{min(ages)} s')


@PROP
@given(paper_age=st.integers(0, 900), offset=st.integers(0, 80_000))
def test_property_same_readings_same_rows(monkeypatch: pytest.MonkeyPatch, paper_age: int, offset: int) -> None:
    """N5: the same readings and the same round time give the same rows, in two fresh folders."""
    outs = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as d:
            rig = Rig(Path(d), monkeypatch)
            rig.clock = epoch('2026-12-12T00:00:00Z') + 500 + offset
            rig.fresh()
            rig.paper(paper_age)
            outs.append([(x.utc, x.check, x.state, x.since, x.detail) for x in rig.once().rows])
    assert outs[0] == outs[1] and len(outs[0]) == 4


# ---------------------------------------------------------------- recount by separate code


def recount_recorder(lines: dict[str, str], clock: int) -> tuple[str, int, list[str]]:
    """The recorder by hand: oldest last row's age, and the part:line names with 0 frames."""
    rows = {p: json.loads(t) for p, t in lines.items()}
    age = max(clock - utc_seconds(r['utc']) for r in rows.values())
    zero = [f'{p}:{name}' for p, r in rows.items() for name, c in r['conns'].items()
            if isinstance(c, dict) and c.get('frames') == 0]
    state = 'OK' if age <= LIMITS['recorder'] and not zero else 'DOWN'
    return state, age, zero


@pytest.mark.parametrize('k', [0, 150, 400])
def test_recount_real_rows_recorder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, k: int) -> None:
    """Real rows of 11 Dec (line k of each part) planted as last rows, round 37 s after the newest: the tool's recorder
    row equals a recount by datetime over the same rows."""
    lines = {p: line_at(REAL_HEALTH / p / 'health_2026-12-11.jsonl', k) for p in PARTS}
    clock = max(utc_seconds(json.loads(t)['utc']) for t in lines.values()) + 37
    rig = Rig(tmp_path, monkeypatch)
    rig.clock = clock
    rig.fresh()
    for p, t in lines.items():
        rig.health_lines(p, [t])
    row = rig.once().row('recorder')
    state, age, zero = recount_recorder(lines, clock)
    assert row.state == state
    if zero:
        assert any(z.split(':')[1] in row.detail for z in zero)
    else:
        assert row.detail.endswith(f'{age} s')


# ---------------------------------------------------------------- speed


def test_speed_planted_round_under_15_s(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Accepted when 3: a round (connect, the one ssh read, judge, write) takes under 15 s."""
    rig = Rig(tmp_path, monkeypatch)
    rig.fresh()
    t0 = time.perf_counter()
    r = rig.once()
    assert r.code == 0
    assert time.perf_counter() - t0 < 15.0


# ---------------------------------------------------------------- real stores


def real_settings(rig: Rig) -> dict:
    """Settings pointing at the real stores as they are (paths of answers.toml real_sample and ASK.md Data)."""
    doc = rig.settings_doc()
    doc.update({
        'health_root': str(REAL_HEALTH), 'paper_log': str(REAL_PAPER), 'export_root': str(REAL_EXPORT),
        'read_paths': [str(REAL_HEALTH / p) for p in PARTS] + [str(REAL_PAPER), str(REAL_EXPORT)],
    })
    return doc


def recount_real(clock: int) -> dict[str, tuple[str, str | None]]:
    """The three remote checks on the real stores by hand: check -> (state, the detail's end or None)."""
    day = time.strftime('%Y-%m-%d', time.gmtime(clock))
    files = {p: REAL_HEALTH / p / f'health_{day}.jsonl' for p in PARTS}
    got: dict[str, tuple[str, str | None]] = {}
    if all(f.exists() for f in files.values()):
        state, age, zero = recount_recorder({p: last_line(f) for p, f in files.items()}, clock)
        got['recorder'] = (state, None if zero else f'{age} s')
    else:
        got['recorder'] = ('DOWN', None)
    mtime = REAL_PAPER.stat().st_mtime
    p_age = math.floor(clock - mtime)
    p_ok = p_age <= LIMITS['paper'] or last_line(REAL_PAPER).strip() == IDLE
    got['paper'] = ('OK' if p_ok else 'DOWN', f'{p_age} s')
    exports = sorted((REAL_EXPORT / f"day={day.replace('-', '')}").glob('*.last.json'))
    as_of = [find_key(json.loads(f.read_text(encoding='utf-8')), 'as_of_us') for f in exports]
    nums = [int(str(a)) for a in as_of if a is not None]
    if nums:
        l_age = clock - max(nums) // 1_000_000
        got['live'] = ('OK' if l_age <= LIMITS['live'] else 'DOWN', f'{l_age} s')
    else:
        got['live'] = ('DOWN', None)
    return got


def test_real_once_on_the_real_stores(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Example 1 by shape (ruling 1 point 3) on the real stores as they are, today: exit 0, four rows in order, and each
    remote check's state and age equal a recount by hand of the same files (before or after the round), under 15 s.
    The connect is planted (the tests run on the main Mac itself); the ssh's remote command runs here on the real files."""
    rig = Rig(tmp_path, monkeypatch)
    rig.clock = math.floor(REAL_TIME())
    before = recount_real(rig.clock)
    t0 = time.perf_counter()
    r = rig.once(rig.write_settings(real_settings(rig)))
    secs = time.perf_counter() - t0
    after = recount_real(rig.clock)
    assert r.code == 0, r.err
    assert [x.check for x in r.rows] == list(CHECKS)
    assert r.row('main_up').state == 'OK'
    for c in ('recorder', 'paper', 'live'):
        row = r.row(c)
        ok = [e for e in (before[c], after[c]) if e[0] == row.state and (e[1] is None or row.detail.endswith(e[1]))]
        assert ok, (c, row, before[c], after[c])
    assert secs < 15.0


def test_real_day_edge_reads_the_round_day(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The day edge on real rows: 11 Dec's last rows and 12 Dec's first rows of each part planted side by side; a round
    at 11 Dec 23:59:59Z reads 11 Dec's files and the export folder day=20261211, a round in 12 Dec's first minute reads
    12 Dec's (D9: the UTC day of the round)."""
    late = {p: last_line(REAL_HEALTH / p / 'health_2026-12-11.jsonl') for p in PARTS}
    early = {p: first_line(REAL_HEALTH / p / 'health_2026-12-12.jsonl') for p in PARTS}
    clock_a = epoch('2026-12-12T00:00:00Z') - 1
    clock_b = max(utc_seconds(json.loads(t)['utc']) for t in early.values()) + 5
    for name, clock, lines in (('a', clock_a, late), ('b', clock_b, early)):
        rig = Rig(tmp_path / name, monkeypatch)
        rig.clock = clock
        for p in PARTS:
            rig.health_lines(p, [late[p]], day='2026-12-11')
            rig.health_lines(p, [early[p]], day='2026-12-12')
        rig.paper(40)
        rig.live({'BTCUSDT': 10 if name == 'b' else 100}, day='20261211', base=clock)
        rig.live({'BTCUSDT': 100 if name == 'b' else 10}, day='20261212', base=clock)
        r = rig.once()
        state, age, zero = recount_recorder(lines, clock)
        assert r.row('recorder').state == state, name
        if not zero:
            assert r.row('recorder').detail.endswith(f'{age} s'), name
        assert r.row('live').detail == '100 s', name
