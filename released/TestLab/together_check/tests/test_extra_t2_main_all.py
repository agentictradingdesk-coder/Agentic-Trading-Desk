"""T3 extra: the locked T2 tests run again through the imported module's main(argv), so the line count and mutmut
see them (the T2 tests run the tool as a child process, which neither sees). Every plain function of
tests/test_together_check.py is rebuilt on this module's globals (same code), so its helpers call this run. Left out:
the hypothesis test, the speed test and the test_real_* tests (they stay in T2, run there as child processes)."""
import contextlib
import io
import types

import test_together_check as t2
import together_check

SKIP = ("test_real_", "test_speed_")


def run(root, table, a, b, window="2", lag="1", null="shift", pairing="same_coin", gaps="fill", draws="50",
        seed="1", guard=None, out=None, time_col="minute_t", drop=()):
    """The T2 helper's arguments, the tool called in this process; returns returncode, stdout, stderr."""
    out = out or root / "out"
    if guard is None:
        guard = planted_guard(root / "g", {(c, DAY) for c in coins_of(table)})  # noqa: F821 - rebuilt below
    pairs = [("--input", str(table)), ("--a", a), ("--b", b), ("--window", str(window)), ("--lag", str(lag)),
             ("--null", null), ("--pairing", pairing), ("--gaps", gaps), ("--draws", str(draws)),
             ("--seed", str(seed)), ("--coin", "coin"), ("--time", time_col), ("--guard", str(guard)),
             ("--out", str(out))]
    argv = []
    for flag, value in pairs:
        if flag not in drop:
            argv += [flag, value]
    so, se = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
        code = together_check.main(argv)
    return types.SimpleNamespace(returncode=code, stdout=so.getvalue(), stderr=se.getvalue())


def _plain(fn):
    return isinstance(fn, types.FunctionType) and fn.__module__ == t2.__name__ and not hasattr(fn, "hypothesis")


def _rebuilt(fn):
    new = types.FunctionType(fn.__code__, globals(), fn.__name__, fn.__defaults__, fn.__closure__)
    new.__dict__.update(fn.__dict__)
    new.__qualname__ = fn.__qualname__
    return new


for _name, _obj in list(vars(t2).items()):
    if _name == "run" or _name.startswith("__") or _name.startswith(SKIP):
        continue
    if _plain(_obj):
        globals()[_name] = _rebuilt(_obj)
    elif not _name.startswith("test_"):
        globals()[_name] = _obj
