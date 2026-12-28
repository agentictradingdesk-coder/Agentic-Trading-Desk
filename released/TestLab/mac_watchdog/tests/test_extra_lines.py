"""T3 extra tests of mac_watchdog (tester3, 2026-12-12): the lines the T2 tests did not run, each run in process.

Covers: the SIGTERM loop and main's loop branch, the __main__ line, the judges' odd inputs (bad utc, unreadable part,
missing or unreadable paper log, nested or bad as_of_us), the remote read's cut-short output and start failure, the
settings' wrong kinds and refusals, the state file that is not an object, the temp-file cleanup and the alert failures.
"""
from __future__ import annotations

import calendar
import json
import runpy
import subprocess
import sys
import time
from pathlib import Path

import pytest

import mac_watchdog
import mw_judge
import mw_remote
import mw_settings
import mw_write
from mw_probe import Connect

NOW = calendar.timegm(time.strptime('2026-12-12T08:00:00Z', '%Y-%m-%dT%H:%M:%SZ'))
DAY = '2026-12-12'


def iso(t: int) -> str:
    """Unix seconds -> ISO text (separate from the tool)."""
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))


def make_settings(tmp: Path, alert: tuple[str, ...] = ('/bin/echo',)) -> mw_settings.Settings:
    """A checked Settings built by hand, its written files under tmp."""
    return mw_settings.Settings(
        host='mainmac', ssh_user='u', ssh_port=22, health_root='/srv/main/health',
        health_parts=('part_main', 'part_trade'), paper_log='/srv/main/paper/run.log', export_root='/srv/main/export',
        connect_timeout_s=1.0, ssh_timeout_s=5.0, recorder_max_age_s=90, paper_max_age_s=300, live_max_age_s=180,
        idle_lines=('idle',), alert_command=alert, alert_timeout_s=2.0, log_path=str(tmp / 'log.tsv'),
        status_path=str(tmp / 'status.json'), state_path=str(tmp / 'state.json'), interval_s=30.0)


def good_doc(tmp: Path) -> dict:
    """A settings json object the tool accepts."""
    return {
        'host': 'mainmac', 'ssh_user': 'u', 'ssh_port': 22, 'health_root': '/srv/main/health',
        'health_parts': ['part_main'], 'paper_log': '/srv/main/paper/run.log', 'export_root': '/srv/main/export',
        'read_paths': ['/srv/main'], 'connect_timeout_s': 2, 'ssh_timeout_s': 10, 'recorder_max_age_s': 90,
        'paper_max_age_s': 300, 'live_max_age_s': 180, 'idle_lines': ['idle'], 'alert_command': ['/bin/echo', 'hi'],
        'allow_list': [['/bin/echo', 'hi']], 'log_path': str(tmp / 'log.tsv'), 'status_path': str(tmp / 's.json'),
        'state_path': str(tmp / 'state.json'),
    }


def load_doc(tmp: Path, doc: object) -> mw_settings.Settings:
    """Write doc as the settings file and load it."""
    p = tmp / 'settings.json'
    p.write_text(json.dumps(doc), encoding='utf-8')
    return mw_settings.load(str(p))


# --- mac_watchdog: stop, loop, main's loop branch, __main__ ---

def test_extra_loop_one_round_then_sigterm(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """loop: SIGTERM handler set, one round, sleep to the next 30 s mark, the handler ends the loop."""
    s = make_settings(tmp_path)
    handlers: dict[int, object] = {}
    rounds: list[mw_settings.Settings] = []
    sleeps: list[float] = []
    monkeypatch.setitem(mac_watchdog.STOP, 'flag', False)
    monkeypatch.setattr(mac_watchdog.signal, 'signal', lambda sig, h: handlers.__setitem__(sig, h))
    monkeypatch.setattr(mac_watchdog, 'one_round', lambda st: rounds.append(st) or [])
    monkeypatch.setattr(mac_watchdog.time, 'time', lambda: 100.0)

    def fake_sleep(secs: float) -> None:
        sleeps.append(secs)
        mac_watchdog.stop(mac_watchdog.signal.SIGTERM, None)

    monkeypatch.setattr(mac_watchdog.time, 'sleep', fake_sleep)
    mac_watchdog.loop(s)
    assert handlers[mac_watchdog.signal.SIGTERM] is mac_watchdog.stop
    assert rounds == [s]
    assert sleeps == [20.0]
    assert mac_watchdog.STOP['flag'] is True


def test_extra_stop_sets_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    """stop sets the flag and nothing else."""
    monkeypatch.setitem(mac_watchdog.STOP, 'flag', False)
    assert mac_watchdog.stop(15, None) is None
    assert mac_watchdog.STOP == {'flag': True}


def test_extra_main_without_once_runs_loop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """main without --once calls loop with the loaded settings and returns 0, printing nothing."""
    s = make_settings(tmp_path)
    called: list[mw_settings.Settings] = []
    monkeypatch.setattr(mac_watchdog.mw_settings, 'load', lambda p: s)
    monkeypatch.setattr(mac_watchdog, 'loop', lambda st: called.append(st))
    assert mac_watchdog.main(['--settings', 'x.json']) == 0
    assert called == [s]


def test_extra_dunder_main_exits_with_code(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Run as a script: the exit code of main reaches sys.exit (3 for a missing settings file)."""
    monkeypatch.setattr(sys, 'argv', ['mac_watchdog', '--settings', str(tmp_path / 'none.json')])
    with pytest.raises(SystemExit) as got:
        runpy.run_path(str(Path(mac_watchdog.__file__)), run_name='__main__')
    assert got.value.code == 3


# --- mw_judge ---

def test_extra_utc_seconds_odd_values() -> None:
    """utc_seconds: bool, list, bad text and text without a zone are None; a float floors; Z text is read."""
    assert mw_judge.utc_seconds(True) is None
    assert mw_judge.utc_seconds([1]) is None
    assert mw_judge.utc_seconds(None) is None
    assert mw_judge.utc_seconds('garbage') is None
    assert mw_judge.utc_seconds('2026-12-12T08:00:00') is None
    assert mw_judge.utc_seconds(5.7) == 5
    assert mw_judge.utc_seconds('2026-12-12T08:00:00Z') == NOW


def test_extra_last_row_skips_bad_lines() -> None:
    """last_row: a non-json line and a row without utc are skipped; none left gives None."""
    good = json.dumps({'utc': iso(NOW), 'n': 1})
    assert mw_judge.last_row([good, 'not json']) == {'utc': iso(NOW), 'n': 1}
    assert mw_judge.last_row(['not json', json.dumps({'x': 1}), json.dumps([1])]) is None


def test_extra_zero_lines_conns_not_object() -> None:
    """zero_lines: conns that is not an object gives no lines; non-object values are skipped."""
    assert mw_judge.zero_lines({'conns': [1, 2]}) == []
    assert mw_judge.zero_lines({}) == []
    assert mw_judge.zero_lines({'conns': {'a': {'frames': 0}, 'b': {'frames': 3}, 'c': 0}}) == ['a']


def test_extra_recorder_unreadable_part(tmp_path: Path) -> None:
    """recorder: a part with no readable row is DOWN 'unreadable: <part>', before the zero lines and the age."""
    s = make_settings(tmp_path)
    row = json.dumps({'utc': iso(NOW - 10), 'conns': {'a': {'frames': 0}, 'b': {'frames': 5}}})
    r = mw_remote.Readings(ok=True, health={'part_main': ['not json'], 'part_trade': [row]})
    got = mw_judge.judge_recorder(s, r, None, NOW)
    assert got == mw_judge.Row(iso(NOW), 'recorder', 'DOWN', iso(NOW - 10),
                               'unreadable: part_main, trade a 0 frames, trade 10 s')


def test_extra_recorder_empty_part_is_unreadable(tmp_path: Path) -> None:
    """recorder: a part file with no lines is unreadable, not missing."""
    s = make_settings(tmp_path)
    row = json.dumps({'utc': iso(NOW - 5)})
    r = mw_remote.Readings(ok=True, health={'part_main': [], 'part_trade': [row]})
    got = mw_judge.judge_recorder(s, r, None, NOW)
    assert got.state == 'DOWN'
    assert got.detail == 'unreadable: part_main, trade 5 s'


def test_extra_paper_missing_and_unreadable(tmp_path: Path) -> None:
    """paper: no run.log is DOWN 'missing: paper_log'; an mtime that is not a number is DOWN 'unreadable: paper_log'."""
    s = make_settings(tmp_path)
    missing = mw_judge.judge_paper(s, mw_remote.Readings(ok=True, paper=None), None, NOW)
    assert missing == mw_judge.Row(iso(NOW), 'paper', 'DOWN', iso(NOW), 'missing: paper_log')
    bad = mw_judge.judge_paper(s, mw_remote.Readings(ok=True, paper=('abc', 'x')), None, NOW)
    assert bad == mw_judge.Row(iso(NOW), 'paper', 'DOWN', iso(NOW), 'unreadable: paper_log')
    kept = mw_judge.judge_paper(s, mw_remote.Readings(ok=True, paper=None),
                                {'state': 'DOWN', 'since': '2026-12-11T00:00:00Z'}, NOW)
    assert kept.since == '2026-12-11T00:00:00Z'


def test_extra_first_value_depth_first() -> None:
    """first_value: own key first, then depth first in order through objects and lists; None values are passed over."""
    assert mw_judge.first_value({'k': 9, 'a': {'k': 1}}, 'k') == 9
    assert mw_judge.first_value({'a': {'k': 1}, 'b': {'k': 2}}, 'k') == 1
    assert mw_judge.first_value({'a': {'b': 1}, 'c': [{'d': 2}, {'k': 7}]}, 'k') == 7
    assert mw_judge.first_value([{'k': None}, {'k': 3}], 'k') == 3
    assert mw_judge.first_value([[], [{'x': {'k': 4}}]], 'k') == 4
    assert mw_judge.first_value({'a': [1, 'k']}, 'k') is None
    assert mw_judge.first_value('k', 'k') is None


def test_extra_as_of_seconds_odd_values() -> None:
    """as_of_seconds: bad json, bool, float and absent give None; a nested whole number is floored to seconds."""
    assert mw_judge.as_of_seconds('not json') is None
    assert mw_judge.as_of_seconds('{"as_of_us": true}') is None
    assert mw_judge.as_of_seconds('{"as_of_us": 1.5}') is None
    assert mw_judge.as_of_seconds('{"x": 1}') is None
    assert mw_judge.as_of_seconds('{"x": {"as_of_us": 2999999}}') == 2


def test_extra_live_no_as_of_us(tmp_path: Path) -> None:
    """live: export files without a usable as_of_us give DOWN 'no as_of_us: day=YYYYMMDD'."""
    s = make_settings(tmp_path)
    r = mw_remote.Readings(ok=True, exports=('{"a": 1}\n', 'not json\n'))
    got = mw_judge.judge_live(s, r, DAY, None, NOW)
    assert got == mw_judge.Row(iso(NOW), 'live', 'DOWN', iso(NOW), 'no as_of_us: day=20261212')


def test_extra_live_newest_of_good_files(tmp_path: Path) -> None:
    """live: a bad file among good ones is passed over; the largest as_of_us decides."""
    s = make_settings(tmp_path)
    t1 = (NOW - 50) * 1_000_000
    t2 = (NOW - 20) * 1_000_000
    r = mw_remote.Readings(ok=True, exports=(json.dumps({'as_of_us': t1}), 'bad', json.dumps({'as_of_us': t2})))
    got = mw_judge.judge_live(s, r, DAY, None, NOW)
    assert got == mw_judge.Row(iso(NOW), 'live', 'OK', iso(NOW - 20), '20 s')


def test_extra_judge_ssh_rows() -> None:
    """judge_ssh: no connect gives None; failed readings DOWN with the reason; good readings OK 'read'."""
    up = Connect(ok=True, ms=3, reason='')
    down = Connect(ok=False, ms=0, reason='refused')
    assert mw_judge.judge_ssh(down, None, None, NOW) is None
    assert mw_judge.judge_ssh(up, None, None, NOW) is None
    bad = mw_judge.judge_ssh(up, mw_remote.Readings(ok=False, reason='exit 255: x'), None, NOW)
    assert bad == mw_judge.Row(iso(NOW), 'ssh', 'DOWN', iso(NOW), 'exit 255: x')
    good = mw_judge.judge_ssh(up, mw_remote.Readings(ok=True), None, NOW)
    assert good == mw_judge.Row(iso(NOW), 'ssh', 'OK', iso(NOW), 'read')


# --- mw_remote ---

def test_extra_parse_cut_short(tmp_path: Path) -> None:
    """parse: output without the end marker is ok False 'output cut short', nothing else filled."""
    got = mw_remote.parse(make_settings(tmp_path), '@@H0\nline\n@@P\n')
    assert got == mw_remote.Readings(ok=False, reason='output cut short')


def test_extra_read_not_started(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """read: ssh that cannot start is ok False 'not started: <strerror>' (or the error text when it has none)."""
    s = make_settings(tmp_path)

    def no_file(*a: object, **k: object) -> object:
        raise FileNotFoundError(2, 'No such file or directory')

    monkeypatch.setattr(mw_remote.subprocess, 'run', no_file)
    assert mw_remote.read(s, DAY) == mw_remote.Readings(ok=False, reason='not started: No such file or directory')

    def plain(*a: object, **k: object) -> object:
        raise OSError('boom')

    monkeypatch.setattr(mw_remote.subprocess, 'run', plain)
    assert mw_remote.read(s, DAY) == mw_remote.Readings(ok=False, reason='not started: boom')


# --- mw_settings ---

def test_extra_settings_good_doc_loads(tmp_path: Path) -> None:
    """The good doc loads, with the optional keys at their defaults."""
    s = load_doc(tmp_path, good_doc(tmp_path))
    assert s.alert_timeout_s == 2.0
    assert s.interval_s == 30.0
    assert s.ssh_port == 22
    assert s.health_parts == ('part_main',)


def test_extra_settings_not_an_object(tmp_path: Path) -> None:
    """A json list is SettingsError 'not a json object'."""
    with pytest.raises(mw_settings.SettingsError, match='not a json object'):
        load_doc(tmp_path, [1])


@pytest.mark.parametrize(('key', 'value', 'words'), [
    ('read_paths', '/srv/main', 'read_paths: not a list of text'),
    ('health_parts', ['a', 3], 'health_parts: not a list of text'),
    ('host', '', 'host: not a text'),
    ('paper_log', 5, 'paper_log: not a text'),
    ('connect_timeout_s', 0, 'connect_timeout_s: not a positive number'),
    ('ssh_timeout_s', True, 'ssh_timeout_s: not a positive number'),
    ('interval_s', 'x', 'interval_s: not a positive number'),
    ('ssh_port', True, 'ssh_port: not a positive whole number'),
    ('ssh_port', 2.5, 'ssh_port: not a positive whole number'),
    ('live_max_age_s', 0, 'live_max_age_s: not a positive whole number'),
])
def test_extra_settings_wrong_kind(tmp_path: Path, key: str, value: object, words: str) -> None:
    """A key of the wrong kind is SettingsError naming the key and the kind."""
    doc = good_doc(tmp_path)
    doc[key] = value
    with pytest.raises(mw_settings.SettingsError) as got:
        load_doc(tmp_path, doc)
    assert str(got.value) == f'settings key {words}'


@pytest.mark.parametrize(('key', 'value', 'words'), [
    ('read_paths', ['srv/main'], 'read_paths must be absolute paths'),
    ('read_paths', [], 'read_paths must be absolute paths'),
    ('health_parts', ['a/b'], "health_parts must be plain folder names: ['a/b']"),
    ('health_parts', ['..'], "health_parts must be plain folder names: ['..']"),
    ('health_parts', [], 'health_parts must be plain folder names: []'),
    ('allow_list', 'x', 'allow_list must be a list of word lists'),
    ('allow_list', [['/bin/echo', 'hi'], 'x'], 'allow_list must be a list of word lists'),
])
def test_extra_settings_refused(tmp_path: Path, key: str, value: object, words: str) -> None:
    """A refused value is Refused with its reason."""
    doc = good_doc(tmp_path)
    doc[key] = value
    with pytest.raises(mw_settings.Refused) as got:
        load_doc(tmp_path, doc)
    assert str(got.value) == words


# --- mw_write ---

def test_extra_read_state_not_object(tmp_path: Path) -> None:
    """read_state: a json list is an empty state; entries that are not objects are dropped."""
    p = tmp_path / 'state.json'
    p.write_text('[1, 2]', encoding='utf-8')
    assert mw_write.read_state(str(p)) == {}
    p.write_text(json.dumps({'paper': {'state': 'OK'}, 'x': 1}), encoding='utf-8')
    assert mw_write.read_state(str(p)) == {'paper': {'state': 'OK'}}


def test_extra_replace_text_cleans_temp_on_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """replace_text: when the replace fails, the error goes up and the temp file is removed; the target is untouched."""
    target = tmp_path / 'status.json'
    target.write_text('old', encoding='utf-8')

    def fail(a: object, b: object) -> None:
        raise OSError('no replace')

    monkeypatch.setattr(mw_write.os, 'replace', fail)
    with pytest.raises(OSError, match='no replace'):
        mw_write.replace_text(str(target), 'new')
    assert sorted(x.name for x in tmp_path.iterdir()) == ['status.json']
    assert target.read_text(encoding='utf-8') == 'old'


def test_extra_replace_text_writes(tmp_path: Path) -> None:
    """replace_text: the target holds the text and no temp file is left."""
    target = tmp_path / 'sub' / 'state.json'
    mw_write.replace_text(str(target), 'abc\n')
    assert target.read_text(encoding='utf-8') == 'abc\n'
    assert sorted(x.name for x in target.parent.iterdir()) == ['state.json']


def alert_row() -> mw_judge.Row:
    """A changed row to alert."""
    return mw_judge.Row(iso(NOW), 'paper', 'DOWN', iso(NOW - 60), 'missing:\tpaper_log')


def test_extra_alert_argv_and_timeout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                      capsys: pytest.CaptureFixture[str]) -> None:
    """call_alert: argv is the command then the row's words (detail cleaned), timeout alert_timeout_s; a timeout is
    told on stderr."""
    s = make_settings(tmp_path, alert=('/bin/echo', 'x'))
    seen: list[tuple[list[str], dict]] = []

    def slow(argv: list[str], **k: object) -> object:
        seen.append((argv, k))
        raise subprocess.TimeoutExpired(argv, 2.0)

    monkeypatch.setattr(mw_write.subprocess, 'run', slow)
    mw_write.call_alert(s, alert_row())
    assert seen[0][0] == ['/bin/echo', 'x', iso(NOW), 'paper', 'DOWN', iso(NOW - 60), 'missing: paper_log']
    assert seen[0][1]['timeout'] == 2.0
    assert 'shell' not in seen[0][1] or seen[0][1]['shell'] is False
    assert capsys.readouterr().err == 'alert command timed out after 2.0 s\n'


def test_extra_alert_not_started(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                 capsys: pytest.CaptureFixture[str]) -> None:
    """call_alert: a command that cannot start is told on stderr, no raise."""
    s = make_settings(tmp_path)

    def nope(argv: list[str], **k: object) -> object:
        raise OSError('gone')

    monkeypatch.setattr(mw_write.subprocess, 'run', nope)
    assert mw_write.call_alert(s, alert_row()) is None
    assert capsys.readouterr().err == 'alert command not started: gone\n'


def test_extra_alert_nonzero_exit(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                  capsys: pytest.CaptureFixture[str]) -> None:
    """call_alert: a nonzero exit is told on stderr; exit 0 says nothing."""
    s = make_settings(tmp_path)
    monkeypatch.setattr(mw_write.subprocess, 'run',
                        lambda argv, **k: subprocess.CompletedProcess(argv, 4, b'', b''))
    mw_write.call_alert(s, alert_row())
    assert capsys.readouterr().err == 'alert command exit 4\n'
    monkeypatch.setattr(mw_write.subprocess, 'run',
                        lambda argv, **k: subprocess.CompletedProcess(argv, 0, b'', b''))
    mw_write.call_alert(s, alert_row())
    assert capsys.readouterr().err == ''
