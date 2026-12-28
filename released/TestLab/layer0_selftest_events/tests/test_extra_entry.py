"""T3 extra test of layer0_selftest_events: the file run as a program hands main's code to the shell, for each of the contract's three codes.

It runs in this process (runpy), so the entry's last line counts as run; the other test files start the tool as a program of its own.
"""

import runpy
import sys

import layer0_selftest_events as tool
import lse_stage
import pytest


@pytest.mark.parametrize(('fault', 'code', 'words'), [(None, 0, 'STAGED one=1\n'), (lse_stage.RefusedError('why'), 2, 'REFUSED why\n'),
                                                      (PermissionError('no room'), 3, 'FAILED PermissionError: no room\n')])
def test_known_exit_code_of_the_program(monkeypatch, capsys, fault, code, words):
    asked = []

    def stage(*a):
        asked.append(a)
        if fault is not None:
            raise fault
        return {'one': 1}

    monkeypatch.setattr(lse_stage, 'stage', stage)
    monkeypatch.setattr(sys, 'argv', ['tool', 'stage', '--base', 'b', '--edition', 'e', '--wait-limit-s', '5'])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(tool.__file__), run_name='__main__')
    assert e.value.code == code
    assert capsys.readouterr().out == words
    assert asked == [('b', 'e', 5)]
