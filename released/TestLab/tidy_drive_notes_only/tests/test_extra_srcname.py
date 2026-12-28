"""T3 extra tests of tidy_drive_notes_only (tester5, 2026-12-10): the in-process tests counted by lines, second try.

The outside record of 18:03:32Z ran test_extra_inproc.py (load with __file__ = SRC) and src/tidy_drive.py stayed 0 %.
Likely cause: coverage decides once per code file name (co_filename) whether to trace it and keeps that answer.
test_extra_direct.py (locked) runs first and compiles the src under SRC with __file__ = the planted lab's copy, so the
answer for the name SRC is "not traced" for the whole session, and test_extra_inproc.py's code (same name SRC) is never
traced. Here the src is compiled under another spelling of the same path (src/./tidy_drive.py), a name coverage has
not seen, with __file__ = SRC, so its answer is new and names src/tidy_drive.py. The rest is test_extra_inproc.py's load.
Nothing touches ${DATA_DRIVE} (card R6).
"""
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_extra_direct as D  # noqa: E402
import test_extra_inproc as P  # noqa: E402
from test_tidy_drive_notes_only import SRC, Lab  # noqa: E402

CODE_NAME = os.path.join(os.path.dirname(SRC), ".", os.path.basename(SRC))


def load(lab):
    """The tool's src as a module compiled under CODE_NAME, __file__ = SRC, its lab globals and defaults the planted lab's."""
    mod = types.ModuleType("tidy_drive")
    mod.__file__ = SRC
    with open(SRC, encoding="utf-8") as f:
        code = compile(f.read(), CODE_NAME, "exec")
    exec(code, mod.__dict__)
    old = mod.LAB
    real = os.path.abspath(os.path.join(lab.lab, "tools", "tidy_drive.py"))
    if os.path.islink(real):
        real = os.path.normpath(os.path.join(os.path.dirname(real), os.readlink(real)))
    new = os.path.dirname(os.path.dirname(real))
    for name, value in list(vars(mod).items()):
        if not name.startswith("__"):
            setattr(mod, name, P._moved(value, old, new))
    mod._REAL = real
    mod._TOOLFILE = real
    for value in list(vars(mod).values()):
        if isinstance(value, types.FunctionType) and value.__globals__ is mod.__dict__:
            if value.__defaults__:
                value.__defaults__ = tuple(P._moved(d, old, new) for d in value.__defaults__)
            if value.__kwdefaults__:
                value.__kwdefaults__ = {k: P._moved(d, old, new) for k, d in value.__kwdefaults__.items()}
    return mod


@pytest.fixture
def lab(monkeypatch):
    monkeypatch.setattr(D, "load", load)
    lab = Lab()
    yield lab
    lab.done()


def test_extra_srcname_code_name_is_new_and_lab_is_planted(lab):
    mod = load(lab)
    assert CODE_NAME != SRC
    assert os.path.samefile(CODE_NAME, SRC)
    assert mod.__file__ == SRC
    assert mod.main.__code__.co_filename == CODE_NAME
    assert mod.LAB == lab.lab
    assert mod.OPS == os.path.join(lab.lab, "ops", "tidy")


def test_extra_srcname_lab_is_the_planted_one(lab):
    D.test_extra_direct_lab_is_the_planted_one(lab)


def test_extra_srcname_help_exits_2(lab):
    D.test_extra_direct_help_exits_2(lab)


def test_extra_srcname_example1_keep_notes(lab):
    D.test_extra_direct_example1_keep_notes(lab)


def test_extra_srcname_example2_no_keep_puts_back_both(lab):
    D.test_extra_direct_example2_no_keep_puts_back_both(lab)


def test_extra_srcname_restore_puts_the_hold_back(lab):
    D.test_extra_direct_restore_puts_the_hold_back(lab)


def test_extra_srcname_ask_with_and_without_keep(lab):
    D.test_extra_direct_ask_with_and_without_keep(lab)


def test_extra_srcname_ask_keep_other_value_refused(lab):
    D.test_extra_direct_ask_keep_other_value_refused(lab)


def test_extra_srcname_ask_paths_from_and_check(lab):
    D.test_extra_direct_ask_paths_from_and_check(lab)


def test_extra_srcname_reader_found_and_hold_refused(lab):
    D.test_extra_direct_reader_found_and_hold_refused(lab)


@pytest.mark.parametrize("case", ["missing_root", "no_code_roots", "zero_seconds"])
def test_extra_srcname_unknown_readers_refused(case, monkeypatch):
    monkeypatch.setattr(D, "load", load)
    D.test_extra_direct_unknown_readers_refused(case)


def test_extra_srcname_keep_all_refused_at_hold(lab):
    D.test_extra_direct_keep_all_refused_at_hold(lab)


def test_extra_srcname_code_readers_function(lab):
    D.test_extra_direct_code_readers_function(lab)


def test_extra_srcname_openfiles_sandbox_report(lab):
    D.test_extra_direct_openfiles_sandbox_report(lab)


def test_extra_srcname_read_tsv_and_tokens(lab):
    D.test_extra_direct_read_tsv_and_tokens(lab)
