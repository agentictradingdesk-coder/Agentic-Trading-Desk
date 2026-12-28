"""T3 extra test: guard_v8.py's own command 'guard_v8.py test' run in this process (runpy as __main__), so its lines are counted.

guard_v8.py is byte for byte V1_2's (ruling guard_compact_log_2 point 8); this is guard_hourly_log's tests/test_extra_v8_main.py.
guard_v8 hooks nothing; this file runs after test_extra_inprocess.py has put every hook back. Its 12 cases read the real stores
(TABLE, the PX price file, the numbers store) and its temp folders go under this test's tmp_path (TMPDIR set).
"""
import importlib.util
import runpy
import sys

import pytest


def test_real_extra_guard_v8_own_test(monkeypatch, tmp_path, capsys):
    import builtins
    assert not getattr(builtins, '_guard_v9_on', False), 'a guard hook is still on'
    path = importlib.util.find_spec('guard_v8').origin
    monkeypatch.setenv('TMPDIR', str(tmp_path))
    monkeypatch.setattr(sys, 'argv', [path, 'test'])
    runpy.run_path(path, run_name='__main__')
    out = capsys.readouterr().out.splitlines()
    assert out[-1] == 'GUARD V8 TEST PASS 12 of 12', out
    assert len([x for x in out if x.startswith('PASS ')]) == 12


def test_extra_guard_v8_no_test_word(monkeypatch, capsys):
    path = importlib.util.find_spec('guard_v8').origin
    monkeypatch.setattr(sys, 'argv', [path, 'other'])
    ns = runpy.run_path(path, run_name='__main__')
    assert capsys.readouterr().out == '' and 'res' not in ns
    with pytest.raises(ns['ListChanged']):
        ns['_load'](path, 'ffff')
