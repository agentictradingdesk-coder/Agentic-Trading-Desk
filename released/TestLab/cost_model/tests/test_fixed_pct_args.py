"""Known tests for --fixed-pct and --fixed-pct-coin (lab owner ruling testlab/rulings/cost_model_5.md point 1), written
at T2 before the code: the fixed round trip comes from the caller's arguments, and the code names no coin.
--fixed-pct PCT (default 0.17) is every coin not named; --fixed-pct-coin COIN=PCT (repeatable) is one coin's own.
They set fixed_pct on a source-fixed row and the subtraction in net_pct with --net-cost fixed.
"""
import contextlib
import datetime
import inspect
import io
import math
import pathlib
import shutil
import subprocess
import sys
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq

HOME = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = HOME / "src" / "cost_model.py"
UTC = datetime.timezone.utc
FEE = 0.045  # decisions: the caller gives the taker fee with --taker-fee-pct (test value)
DEFAULT_FIXED = 0.17  # decisions: --fixed-pct default 0.17, ruling cost_model_5 point 1
TOL = 1e-12  # float sums in another order, not a claim threshold


def lab_root():
    """The first folder above the tests that holds testlab/real_cases/cuts (never a fixed depth)."""
    for p in HOME.parents:
        if (p / "testlab" / "real_cases" / "cuts").is_dir():
            return p
    return HOME.parents[2]


LAB = lab_root()
SOL = LAB / "testlab" / "real_cases" / "cuts" / "CUT_SOL_20251014.parquet"  # ruling 1 point 4: real_sample
SOL_CUT = pq.ParquetFile(SOL).read()
COIN_TYPE = SOL_CUT.schema.field("coin").type
SOL_D0 = int(datetime.datetime(2025, 10, 14, tzinfo=UTC).timestamp())
# SOL_D0 itself is the minute ending 14 Oct 00:00Z: it belongs to 13 Oct, so it has no row in this cut (fixed source)
NO_ROW = SOL_D0


def close(a, b):
    if a is None or b is None:
        return a is None and b is None
    return math.isclose(a, b, rel_tol=TOL, abs_tol=TOL)


def trades_table(rows):
    """rows: (minute_t, coin, side, size_usd); types per answers.toml input: int64, text, int8, float64."""
    return pa.table({
        "minute_t": pa.array([r[0] for r in rows], type=pa.int64()),
        "coin": pa.array([r[1] for r in rows], type=pa.string()).cast(COIN_TYPE),
        "side": pa.array([r[2] for r in rows], type=pa.int8()),
        "size_usd": pa.array([float(r[3]) for r in rows], type=pa.float64()),
    })


def run_case(rows, extra):
    """Runs the tool on the real SOL cut with these trades and extra arguments. Returns (code, rows, output text)."""
    d = pathlib.Path(tempfile.mkdtemp(prefix="cost_model_fixed_"))
    try:
        trades = d / "trades.parquet"
        pq.write_table(trades_table(rows), trades)
        out = d / "out"
        out.mkdir()
        argv = ["--trades", str(trades), "--cuts", str(SOL), "--taker-fee-pct", str(FEE), *extra, "--out", str(out)]
        code, text = call_tool(argv)
        got = pq.ParquetFile(out / "trades_cost.parquet").read().to_pylist() if code == 0 else []
        return code, got, text
    finally:
        shutil.rmtree(d, ignore_errors=True)


def call_tool(argv):
    """In-process through cost_model.main when it exists (planted faults are seen at T3), else the command."""
    import cost_model  # the keeper's conftest puts src/ on the path

    main = getattr(cost_model, "main", None)
    if main is None:
        r = subprocess.run([sys.executable, "-B", str(SCRIPT), *argv], capture_output=True, text=True, timeout=900,
                           cwd=str(LAB))
        return r.returncode, r.stdout + r.stderr
    buf = io.StringIO()
    old = sys.argv
    code = 0
    try:
        with contextlib.redirect_stderr(buf), contextlib.redirect_stdout(buf):
            if inspect.signature(main).parameters:
                got = main(argv)
            else:
                sys.argv = [str(SCRIPT), *argv]
                got = main()
            code = int(got or 0)
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.argv = old
    return code, buf.getvalue()


def test_known_fixed_pct_coin_sets_that_coin():
    """Ruling 5 point 1: --fixed-pct-coin SOL=0.11 gives a SOL fixed row 0.11 (1.1 dollars on 1000)."""
    code, rows, text = run_case([(NO_ROW, "SOL", 1, 1000.0)], ["--fixed-pct-coin", "SOL=0.11"])
    assert code == 0, text
    (r,) = rows
    assert r["source"] == "fixed" and close(r["fixed_pct"], 0.11), r
    assert close(r["total_pct"], 0.11) and close(r["total_usd"], 1.1), r


def test_known_hype_without_argument_is_default():
    """Ruling 5 point 1: the code names no coin. Without the HYPE argument a HYPE fixed row gives 0.17, the default;
    with --fixed-pct-coin HYPE=0.13 it gives 0.13 and a SOL fixed row in the same run stays 0.17."""
    trades = [(NO_ROW, "HYPE", 1, 1000.0), (NO_ROW, "SOL", -1, 1000.0)]
    code, rows, text = run_case(trades, [])
    assert code == 0, text
    assert [r["source"] for r in rows] == ["fixed", "fixed"]
    assert close(rows[0]["fixed_pct"], DEFAULT_FIXED) and close(rows[1]["fixed_pct"], DEFAULT_FIXED), rows
    code, rows, text = run_case(trades, ["--fixed-pct-coin", "HYPE=0.13"])
    assert code == 0, text
    assert close(rows[0]["fixed_pct"], 0.13) and close(rows[1]["fixed_pct"], DEFAULT_FIXED), rows


def test_known_fixed_pct_sets_every_unnamed_coin():
    """Ruling 5 point 1: --fixed-pct 0.2 is the round trip of every coin not named; a named coin keeps its own."""
    trades = [(NO_ROW, "HYPE", 1, 1000.0), (NO_ROW, "SOL", 1, 2000.0), (NO_ROW, "XRP", -1, 500.0)]
    code, rows, text = run_case(trades, ["--fixed-pct", "0.2", "--fixed-pct-coin", "HYPE=0.13"])
    assert code == 0, text
    assert [round(r["fixed_pct"], 12) for r in rows] == [0.13, 0.2, 0.2], rows
    assert close(rows[1]["total_usd"], 4.0) and close(rows[2]["total_usd"], 1.0), rows


def test_known_fixed_pct_coin_repeated():
    """Ruling 5 point 1: --fixed-pct-coin may be given more than once, each coin its own value."""
    trades = [(NO_ROW, "HYPE", 1, 1000.0), (NO_ROW, "SOL", 1, 1000.0)]
    code, rows, text = run_case(trades, ["--fixed-pct-coin", "HYPE=0.13", "--fixed-pct-coin", "SOL=0.11"])
    assert code == 0, text
    assert close(rows[0]["fixed_pct"], 0.13) and close(rows[1]["fixed_pct"], 0.11), rows


def test_known_net_fixed_uses_the_coin_argument():
    """Ruling 5 point 1: with --horizon 1 --net-cost fixed, net_pct = gross_pct minus the coin's --fixed-pct-coin, here a
    SOL trade on a real minute with its book known: net = gross - 0.11, whatever the row's source."""
    mins = SOL_CUT.column("minute_t").to_pylist()
    moves = dict(zip(mins, SOL_CUT.column("move_1m_pct").to_pylist()))
    m = next(x for x in mins[1:-1] if moves.get(x + 60) is not None)
    code, rows, text = run_case([(m, "SOL", 1, 1000.0)],
                                ["--fixed-pct-coin", "SOL=0.11", "--horizon", "1", "--net-cost", "fixed"])
    assert code == 0, text
    (r,) = rows
    assert close(r["gross_pct"], moves[m + 60]), r
    assert close(r["net_pct"], moves[m + 60] - 0.11), r
