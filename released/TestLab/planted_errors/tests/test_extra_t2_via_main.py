"""T3 extra: the locked T2 tests run again, unchanged, with one difference: their run_tool calls the imported module's
main(argv) instead of runpy of the file as __main__, so the planted faults mutmut puts in the imported module are seen.
Each T2 test is rebuilt on this module's globals (same code, same marks); hypothesis tests are left to T2 itself."""
import types

import planted_errors
import test_planted_errors as t2
from test_planted_errors import *  # noqa: F401,F403  (the T2 helpers and fixtures, under this module's names)


def run_tool(argv):
    """The tool's one command through the imported module; returns its exit code."""
    return planted_errors.main(list(argv))


def _rebuilt(name, fn):
    new = types.FunctionType(fn.__code__, globals(), name, fn.__defaults__, fn.__closure__)
    new.__dict__.update(fn.__dict__)
    new.__wrapped__ = None
    del new.__wrapped__
    return new


for _name, _fn in list(vars(t2).items()):
    if _name.startswith("test_") and isinstance(_fn, types.FunctionType) and not hasattr(_fn, "hypothesis"):
        globals()[_name] = _rebuilt(_name, _fn)
