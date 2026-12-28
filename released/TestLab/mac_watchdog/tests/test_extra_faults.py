"""T3 extra tests of mac_watchdog (tester3, 2026-12-12): the planted faults that survived the first T3 check.

judge_all must hand each check its own state entry, so since is kept across rounds (ruling 1 point 1); the refusal
names every outside path joined by ", "; replace_text makes missing parent folders more than one level deep.
"""
from __future__ import annotations

import calendar
import json
import time
from pathlib import Path

import pytest

import mw_judge
import mw_remote
import mw_settings
import mw_write
from mw_probe import Connect

NOW = calendar.timegm(time.strptime('2026-12-12T08:00:00Z', '%Y-%m-%dT%H:%M:%SZ'))
KEPT = '2026-12-11T00:00:00Z'


def iso(t: int) -> str:
    """Unix seconds -> ISO text (separate from the tool)."""
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))


def make_settings(tmp: Path) -> mw_settings.Settings:
    """A checked Settings built by hand, its written files under tmp."""
    return mw_settings.Settings(
        host='mainmac', ssh_user='u', ssh_port=22, health_root='/srv/main/health',
        health_parts=('part_main', 'part_trade'), paper_log='/srv/main/paper/run.log', export_root='/srv/main/export',
        connect_timeout_s=1.0, ssh_timeout_s=5.0, recorder_max_age_s=90, paper_max_age_s=300, live_max_age_s=180,
        idle_lines=('idle',), alert_command=(), alert_timeout_s=2.0, log_path=str(tmp / 'log.tsv'),
        status_path=str(tmp / 'status.json'), state_path=str(tmp / 'state.json'), interval_s=30.0)


def good_readings() -> mw_remote.Readings:
    """Readings where recorder, paper and live are all OK at NOW."""
    row = json.dumps({'utc': iso(NOW - 10), 'conns': {'a': {'frames': 5}}})
    return mw_remote.Readings(
        ok=True, health={'part_main': [row], 'part_trade': [row]},
        paper=(str(NOW - 20), 'working'), exports=(json.dumps({'as_of_us': (NOW - 30) * 1_000_000}),))


def test_extra_judge_all_keeps_each_since(tmp_path: Path) -> None:
    """judge_all: every check still OK keeps the since of its own state entry (main_up, recorder, paper, live)."""
    s = make_settings(tmp_path)
    state = {c: {'state': 'OK', 'since': KEPT} for c in ('main_up', 'recorder', 'paper', 'live')}
    rows = mw_judge.judge_all(s, Connect(ok=True, ms=4, reason=''), good_readings(), state, NOW)
    assert [(r.check, r.state, r.since) for r in rows] == [
        ('main_up', 'OK', KEPT), ('recorder', 'OK', KEPT), ('paper', 'OK', KEPT), ('live', 'OK', KEPT)]


def test_extra_judge_all_new_since_without_state(tmp_path: Path) -> None:
    """judge_all: with no state the since is each check's own good reading time."""
    s = make_settings(tmp_path)
    rows = mw_judge.judge_all(s, Connect(ok=True, ms=4, reason=''), good_readings(), {}, NOW)
    assert [r.since for r in rows] == [iso(NOW), iso(NOW - 10), iso(NOW - 20), iso(NOW - 30)]


def test_extra_refused_names_every_outside_path(tmp_path: Path) -> None:
    """Two read paths outside read_paths: the refusal names both, joined by ', '."""
    doc = {
        'host': 'mainmac', 'ssh_user': 'u', 'ssh_port': 22, 'health_root': '/srv/main/health',
        'health_parts': ['part_main'], 'paper_log': '/other/run.log', 'export_root': '/other/export',
        'read_paths': ['/srv/main'], 'connect_timeout_s': 2, 'ssh_timeout_s': 10, 'recorder_max_age_s': 90,
        'paper_max_age_s': 300, 'live_max_age_s': 180, 'idle_lines': ['idle'], 'alert_command': [],
        'allow_list': [], 'log_path': str(tmp_path / 'log.tsv'), 'status_path': str(tmp_path / 's.json'),
        'state_path': str(tmp_path / 'state.json'),
    }
    p = tmp_path / 'settings.json'
    p.write_text(json.dumps(doc), encoding='utf-8')
    with pytest.raises(mw_settings.Refused) as got:
        mw_settings.load(str(p))
    assert str(got.value) == 'read paths outside read_paths: /other/run.log, /other/export'


def test_extra_replace_text_makes_deep_folders(tmp_path: Path) -> None:
    """replace_text: two missing parent folders are made; the file holds the text and no temp file is left."""
    target = tmp_path / 'a' / 'b' / 'status.json'
    mw_write.replace_text(str(target), 'x\n')
    assert target.read_text(encoding='utf-8') == 'x\n'
    assert sorted(x.name for x in target.parent.iterdir()) == ['status.json']
