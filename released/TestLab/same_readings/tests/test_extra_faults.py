"""T3 extra tests for same_readings (tester7, 8 Dec 2026): each one catches a planted fault that survived the T2 tests.

Named survivors and the claim each test holds:
- x_main__mutmut_5: main(argv) uses the argv it is given, not sys.argv.
- x_main__mutmut_61: a failed receipt tool makes the run exit 3 (module docstring: exit 3 when the receipt tool failed).
- x_parse_args__mutmut_21: --cut is read as a number.
- x_coin_days__mutmut_21/23: the cutoff refusal names the cutoff rule R12.
- x_rho_matrix__mutmut_24: the constant-column refusal names Spearman rho.
- x_rho_matrix__mutmut_14: with two readings the rho matrix has 1 on its diagonal, as spearmanr gives for three.
- x_representatives__mutmut_19: a one-reading cluster takes no mean of an empty list (no RuntimeWarning).
- x_ask_guard__mutmut_11: a guard child that hangs is stopped at the time limit.
"""

import sys
import warnings
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import same_readings as sr


def test_x_main_uses_given_argv_and_receipt_failure_exits_3(tmp_path, monkeypatch):
    seen = {}

    def fake_run(args, names):
        seen["cut"] = args.cut
        return [1, 1], {1: 0}

    monkeypatch.setattr(sr, "run", fake_run)
    monkeypatch.setattr(sr, "write_receipt", lambda *a, **k: 1)
    monkeypatch.setattr(sys, "argv", ["not_the_tool", "--bogus"])
    out = tmp_path / "out"
    argv = ["--input", "in.parquet", "--readings", "a,b", "--cut", "0.25", "--coin", "coin", "--time", "t",
            "--guard", "g.py", "--out", str(out)]
    assert sr.main(argv) == 3
    assert seen["cut"] == 0.25
    assert pq.ParquetFile(out / "readings.parquet").read().num_rows == 2


def test_x_cut_is_a_number():
    args = sr.parse_args(["--input", "i", "--readings", "a,b", "--cut", "0.3", "--coin", "c", "--time", "t",
                          "--guard", "g", "--out", "o"])
    assert isinstance(args.cut, float)
    assert args.cut == 0.3


def test_x_cutoff_refusal_names_r12():
    t = pa.table({"coin": ["SOL"], "t": pa.array([sr.CUTOFF_S * 1000], pa.timestamp("ms", tz="UTC"))})
    with pytest.raises(sr.Refused) as exc:
        sr.coin_days(t, "coin", "t")
    assert "cutoff (R12)" in str(exc.value)


def test_x_constant_reading_refusal_names_spearman():
    m = np.column_stack([np.arange(10.0), np.ones(10)])
    with pytest.raises(sr.Refused) as exc:
        sr.rho_matrix(m)
    assert "Spearman rho" in str(exc.value)


def test_x_two_reading_rho_diagonal_is_one():
    m = np.column_stack([np.arange(10.0), np.arange(10.0) ** 2 * -1.0])
    rho = sr.rho_matrix(m)
    assert rho.shape == (2, 2)
    assert np.allclose(np.diag(rho), 1.0)
    assert np.isclose(rho[0, 1], -1.0)


def test_x_single_reading_cluster_no_warning():
    rho = np.array([[1.0, 0.1, 0.2], [0.1, 1.0, 0.9], [0.2, 0.9, 1.0]])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        reps = sr.representatives(rho, [1, 2, 2])
    assert reps[1] == 0
    assert reps[2] in (1, 2)


def test_x_hanging_guard_is_stopped(tmp_path, monkeypatch):
    guard = Path(tmp_path / "slow_guard.py")
    guard.write_text("import time\ntime.sleep(4)\n")
    monkeypatch.setattr(sr, "CHILD_LIMIT_S", 0.5)
    with pytest.raises((sr.Refused, Exception)) as exc:
        sr.ask_guard(str(guard), [])
    assert "timed out" in str(exc.value) or isinstance(exc.value, sr.Refused)
