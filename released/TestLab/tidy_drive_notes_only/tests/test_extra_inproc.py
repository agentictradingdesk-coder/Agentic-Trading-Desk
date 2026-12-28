"""T3 extra tests of tidy_drive_notes_only (tester5, 2026-12-10), lab owner ruling 5: the in-process tests counted by lines.

tests/test_extra_direct.py (locked) set the module's __file__ to the planted lab's copy, and coverage names run code by
__file__, so src/tidy_drive.py showed 0%. Here load() keeps __file__ = SRC and, after exec, moves every module-level name
and every function default the src built from its own LAB to the planted lab (as the src builds them, l.36-50). The same
16 claims of test_extra_direct.py run through this load. Nothing touches ${DATA_DRIVE} (card R6).
"""
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_extra_direct as D  # noqa: E402
from test_tidy_drive_notes_only import SRC, Lab  # noqa: E402


def _moved(value, old, new):
    """A string (or a tuple of strings) under the old lab, moved under the planted lab."""
    if isinstance(value, str) and (value == old or value.startswith(old + os.sep)):
        return new + value[len(old):]
    if isinstance(value, tuple) and value and all(isinstance(v, str) for v in value):
        return tuple(_moved(v, old, new) for v in value)
    return value


def load(lab):
    """The tool's src as a module whose __file__ is SRC, with its lab globals and defaults the planted lab's."""
    mod = types.ModuleType("tidy_drive_inproc")
    mod.__file__ = SRC
    with open(SRC, encoding="utf-8") as f:
        code = compile(f.read(), SRC, "exec")
    exec(code, mod.__dict__)
    old = mod.LAB
    real = os.path.abspath(os.path.join(lab.lab, "tools", "tidy_drive.py"))
    if os.path.islink(real):
        real = os.path.normpath(os.path.join(os.path.dirname(real), os.readlink(real)))
    new = os.path.dirname(os.path.dirname(real))
    for name, value in list(vars(mod).items()):
        if not name.startswith("__"):
            setattr(mod, name, _moved(value, old, new))
    mod._REAL = real
    mod._TOOLFILE = real
    for value in list(vars(mod).values()):
        if isinstance(value, types.FunctionType) and value.__globals__ is mod.__dict__:
            if value.__defaults__:
                value.__defaults__ = tuple(_moved(d, old, new) for d in value.__defaults__)
            if value.__kwdefaults__:
                value.__kwdefaults__ = {k: _moved(d, old, new) for k, d in value.__kwdefaults__.items()}
    return mod


@pytest.fixture
def lab(monkeypatch):
    monkeypatch.setattr(D, "load", load)
    lab = Lab()
    yield lab
    lab.done()


def test_extra_inproc_file_is_src_and_lab_is_planted(lab):
    mod = load(lab)
    assert mod.__file__ == SRC
    assert mod.LAB == lab.lab
    assert mod.OPS == os.path.join(lab.lab, "ops", "tidy")
    assert mod.settings.__defaults__ == (lab.lab,)


def test_extra_inproc_lab_is_the_planted_one(lab):
    D.test_extra_direct_lab_is_the_planted_one(lab)


def test_extra_inproc_help_exits_2(lab):
    D.test_extra_direct_help_exits_2(lab)


def test_extra_inproc_example1_keep_notes(lab):
    D.test_extra_direct_example1_keep_notes(lab)


def test_extra_inproc_example2_no_keep_puts_back_both(lab):
    D.test_extra_direct_example2_no_keep_puts_back_both(lab)


def test_extra_inproc_restore_puts_the_hold_back(lab):
    D.test_extra_direct_restore_puts_the_hold_back(lab)


def test_extra_inproc_ask_with_and_without_keep(lab):
    D.test_extra_direct_ask_with_and_without_keep(lab)


def test_extra_inproc_ask_keep_other_value_refused(lab):
    D.test_extra_direct_ask_keep_other_value_refused(lab)


def test_extra_inproc_ask_paths_from_and_check(lab):
    D.test_extra_direct_ask_paths_from_and_check(lab)


def test_extra_inproc_reader_found_and_hold_refused(lab):
    D.test_extra_direct_reader_found_and_hold_refused(lab)


@pytest.mark.parametrize("case", ["missing_root", "no_code_roots", "zero_seconds"])
def test_extra_inproc_unknown_readers_refused(case, monkeypatch):
    monkeypatch.setattr(D, "load", load)
    D.test_extra_direct_unknown_readers_refused(case)


def test_extra_inproc_keep_all_refused_at_hold(lab):
    D.test_extra_direct_keep_all_refused_at_hold(lab)


def test_extra_inproc_code_readers_function(lab):
    D.test_extra_direct_code_readers_function(lab)


def test_extra_inproc_openfiles_sandbox_report(lab):
    D.test_extra_direct_openfiles_sandbox_report(lab)


def test_extra_inproc_read_tsv_and_tokens(lab):
    D.test_extra_direct_read_tsv_and_tokens(lab)
