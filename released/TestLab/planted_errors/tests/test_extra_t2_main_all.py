"""T3 extra: the locked T2 tests run again through the imported module's main(argv), so mutmut sees their planted
faults. Every plain function and every class method defined in tests/test_planted_errors.py is rebuilt on this
module's globals (same code, same marks), so the Lab helper's run_tool is this one too. Hypothesis tests stay in T2."""
import types

import planted_errors
import test_planted_errors as t2
from test_planted_errors import *  # noqa: F401,F403  (the T2 helpers and fixtures, under this module's names)


def run_tool(argv):
    """The tool's one command through the imported module; returns its exit code."""
    return planted_errors.main(list(argv))


def _plain(fn):
    return isinstance(fn, types.FunctionType) and fn.__module__ == t2.__name__ and not hasattr(fn, "hypothesis")


def _rebuilt(fn):
    new = types.FunctionType(fn.__code__, globals(), fn.__name__, fn.__defaults__, fn.__closure__)
    new.__dict__.update(fn.__dict__)
    new.__qualname__ = fn.__qualname__
    return new


def _rebuilt_class(cls):
    body = {k: (_rebuilt(v) if _plain(v) else v) for k, v in vars(cls).items() if k not in ("__dict__", "__weakref__")}
    return type(cls.__name__, cls.__bases__, body)


for _name, _obj in list(vars(t2).items()):
    if _name == "run_tool" or _name.startswith("__"):
        continue
    if _plain(_obj):
        globals()[_name] = _rebuilt(_obj)
    elif isinstance(_obj, type) and _obj.__module__ == t2.__name__:
        globals()[_name] = _rebuilt_class(_obj)
