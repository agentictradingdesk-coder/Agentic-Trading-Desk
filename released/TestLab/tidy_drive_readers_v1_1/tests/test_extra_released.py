"""T3 extra tests of tidy_drive_readers_v1_1 (tester7, 2026-12-12): the released tidy_drive_readers tests, run on V1.1.

ARCHITECTURE.md F4 and 12.3 ("unchanged: released answers hold with no entries, the released tests"), SCOPE.md Not its job
and claim 6 of answers.toml: with reader_skip_records unset, every rule, file, line and exit code stays as released.
So every test of the released tool's home (testlab/tools/tidy_drive_readers/tests/test_*.py) is loaded at run time and
collected here. Those tests import tidy_drive, which here is this tool's src/tidy_drive.py (the keeper puts src/ on the
path), so they run on V1.1 in this process and the lines they reach count for it. Their planted labs set no
reader_skip_records, which is the released case.
"""
import glob
import importlib.util
import os

import pytest

RELEASED = "tidy_drive_readers"


def find_tool(name):
    """The home of a sibling lab tool, looked for from this file upwards at run time (a copy of the tests finds it too)."""
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        p = os.path.join(d, "testlab", "tools", name)
        if os.path.isdir(os.path.join(p, "tests")) and os.path.isdir(os.path.join(p, "src")):
            return p
        d = os.path.dirname(d)
    raise AssertionError(f"testlab/tools/{name} not found above this file")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def collect_released():
    """Each released test function and fixture, under a name that holds its file's name (no clash between files)."""
    found = {}
    files = sorted(glob.glob(os.path.join(find_tool(RELEASED), "tests", "test_*.py")))
    assert files, f"no released tests found in {RELEASED}/tests"
    for path in files:
        stem = os.path.splitext(os.path.basename(path))[0]
        mod = load(path, f"v11_rel_{stem}")
        for key, val in vars(mod).items():
            if key.startswith("test_") and callable(val):
                found[f"test_rel_{stem[5:]}__{key[5:]}" if not key.startswith("test_real_")
                      else f"test_real_rel_{stem[5:]}__{key[10:]}"] = val
            elif hasattr(val, "_pytestfixturefunction") or type(val).__name__ == "FixtureFunctionDefinition":
                found.setdefault(key, val)
    return found


vars().update(collect_released())


def test_x_released_tests_found():
    """The released home still holds tests and they were collected here (a moved home fails loudly, never silently)."""
    names = [k for k in globals() if k.startswith(("test_rel_", "test_real_rel_"))]
    assert len(names) > 10, names
    with pytest.raises(AssertionError):
        find_tool("no_such_tool_here")
