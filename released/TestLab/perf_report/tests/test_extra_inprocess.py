"""T3 extra: the T2 tests again, with the tool's main() called in this process instead of a subprocess.

The T2 tests start src/perf_report.py as its own command, so coverage saw 0% of its lines and mutmut 3 (which
switches a planted fault only under the module's own name) could plant nothing. Here Case.run is swapped, for the
tests of this module only, for a call of perf_report.main(argv) that returns the same CompletedProcess shape.
"""
import contextlib
import io
import subprocess

import pytest

import test_perf_report as t2
from test_perf_report import *  # noqa: F401,F403  (the T2 tests, collected again under this module)


def _run_inprocess(self, kind, time_col, ret_col, coin_col=None, gross=False, cost=None, extra_args=(), guard=None,
                   round_trip=None, round_trip_coin=()):
    import perf_report  # src/ is put on the path by the keeper
    args = ["--input", self.table, "--kind", kind, "--time", time_col, "--ret", ret_col]
    if coin_col:
        args += ["--coin", coin_col]
    args += ["--guard", guard or t2.REAL_GUARD]
    if gross:
        args += ["--gross"]
        if round_trip is not None:
            args += ["--round-trip", round_trip]
        for x in round_trip_coin:
            args += ["--round-trip-coin", x]
    if cost:
        args += ["--cost-buy", cost[0], "--cost-sell", cost[1]]
    args += ["--out", self.out, *extra_args]
    argv = [str(x) for x in args]
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = perf_report.main(argv)
        except SystemExit as e:  # argparse refusals
            rc = e.code if isinstance(e.code, int) else 1
    return subprocess.CompletedProcess(argv, rc, out.getvalue(), err.getvalue())


@pytest.fixture(autouse=True, scope="module")
def _inprocess():
    """Module scope, so hypothesis's function-scoped-fixture health check is not hit."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(t2.Case, "run", _run_inprocess)
        yield
