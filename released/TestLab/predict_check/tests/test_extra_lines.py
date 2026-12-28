"""T3 extra tests for predict_check (tester, 8 Dec 2026): the two lines no test ran at the first T3 check
(src/predict_check.py 300 and 349). Claims: answers.toml of this tool (a refusal gives its exit code and a
FAIL receipt; the tool runs as its own command). Helpers: tests/test_predict_check.py, tests/test_extra_direct.py.
"""

import runpy
import sys

import predict_check
from test_extra_direct import argv
from test_predict_check import COINS, make_table, noise_reading, random_moves, receipts


def test_extra_receipt_tool_that_fails_refuses_with_3(tmp_path, monkeypatch, capsys):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('boom')\nsys.exit(5)\n", encoding="utf-8")
    monkeypatch.setattr(predict_check, "find_lab_tool", lambda name: bad)
    out = tmp_path / "out"
    assert predict_check.main(argv(tmp_path, path)) == 3
    err = capsys.readouterr().err
    assert err.count("REFUSED: receipt tool exit 5: boom") == 2, err
    assert receipts(out) == []
    assert not (out / "predict_check_draft.parquet").exists()


def test_extra_run_as_main_exits_with_the_refusal_code(tmp_path, monkeypatch, capsys):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    monkeypatch.setattr(sys, "argv", ["predict_check.py", *argv(tmp_path, path, horizons="bad")])
    try:
        runpy.run_path(predict_check.__file__, run_name="__main__")
    except SystemExit as exc:
        code = exc.code
    else:
        code = None
    assert code == 2
    assert "REFUSED" in capsys.readouterr().err
    assert len(receipts(tmp_path / "out")) == 1
