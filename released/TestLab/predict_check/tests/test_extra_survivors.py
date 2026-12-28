"""T3 extra tests for predict_check (tester, 8 Dec 2026): planted faults that survived the second T3 check.
Claims: answers.toml of this tool (a refusal exits non-zero with its error text; the tool runs as its own
command `python -B src/predict_check.py ...`; the guard is run as its own command and is a released file, so
nothing is written beside it). Helpers: tests/test_predict_check.py, tests/test_extra_direct.py.
"""

import sys

import predict_check
from test_extra_direct import argv, one_receipt
from test_predict_check import COINS, all_allowed, make_table, noise_reading, planted_guard, random_moves


def small(tmp_path):
    return make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))


def test_extra_guard_child_writes_no_bytecode_beside_the_guard(tmp_path, monkeypatch):
    """The guard runs as its own command with -B: no __pycache__ appears in the guard's folder."""
    monkeypatch.delenv("PYTHONDONTWRITEBYTECODE", raising=False)
    path = small(tmp_path)
    guard = planted_guard(tmp_path / "g", all_allowed())
    assert predict_check.main(argv(tmp_path, path, guard=guard)) == 0
    assert sorted(p.name for p in guard.parent.iterdir() if p.name == "__pycache__") == []


def test_extra_main_without_argv_reads_the_command_line(tmp_path, monkeypatch):
    """Run as its own command: main() reads every argument after the program name."""
    path = small(tmp_path)
    monkeypatch.setattr(sys, "argv", ["predict_check.py", *argv(tmp_path, path)])
    assert predict_check.main() == 0
    assert one_receipt(tmp_path / "out")["result"] == "PASS"


def test_extra_out_dir_two_levels_deep_is_made(tmp_path):
    path = small(tmp_path)
    out = tmp_path / "a" / "b" / "out"
    assert predict_check.main(argv(tmp_path, path, out=out)) == 0
    assert (out / "by_quantile.parquet").exists() and (out / "by_coin.parquet").exists()


def test_extra_two_missing_columns_named_in_one_error_line(tmp_path, capsys):
    path = small(tmp_path)
    assert predict_check.main(argv(tmp_path, path, reading="no_r", time_col="no_t")) == 2
    err = capsys.readouterr().err
    assert "REFUSED: column no_t is not in the input; column no_r is not in the input\n" in err or \
        "REFUSED: column no_r is not in the input; column no_t is not in the input\n" in err, err


def test_extra_quantiles_refusal_text_is_exact(tmp_path, capsys):
    path = small(tmp_path)
    assert predict_check.main(argv(tmp_path, path, quantiles=0)) == 2
    assert "REFUSED: --quantiles must be 1 or more\n" in capsys.readouterr().err
