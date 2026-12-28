"""T3 extra tests for lead_lag (tester6, 8 Dec 2026): the lines no T2 test ran.

Each test calls the code in-process with an exact answer from the contract's exit codes
(2 = bad argument, 3 = the receipt tool failed) or from the code's own documented recipe.
"""

import argparse
import hashlib
import runpy
import sys
from pathlib import Path

import pytest

import lead_lag

SRC = Path(lead_lag.__file__).resolve()


def ns(**kw):
    base = {"lags": "1,2", "step": "60", "move": "pct"}
    base.update(kw)
    return argparse.Namespace(**base)


@pytest.mark.parametrize("text", ["a,b", "sol:x", "sol:x,btc:y,eth:z", " ; "])
def test_extra_bad_pairs_refused_with_2(text):
    with pytest.raises(lead_lag.Refused) as exc:
        lead_lag.parse_pairs(text)
    assert exc.value.code == 2
    assert "--pairs" in str(exc.value)


def test_extra_good_pairs_kept_in_order():
    assert lead_lag.parse_pairs(" btc:a , sol:b ;eth:c,sol:d") == [("btc:a", "sol:b"), ("eth:c", "sol:d")]


@pytest.mark.parametrize("kw", [{"lags": "1,x"}, {"step": "1.5"}, {"step": "sixty"}])
def test_extra_settings_not_whole_numbers_refused(kw):
    with pytest.raises(lead_lag.Refused) as exc:
        lead_lag.settings(ns(**kw))
    assert exc.value.code == 2
    assert "whole numbers" in str(exc.value)


@pytest.mark.parametrize("kw", [{"lags": ","}, {"step": "0"}, {"step": "-60"}, {"move": "log"}])
def test_extra_settings_out_of_range_refused(kw):
    with pytest.raises(lead_lag.Refused) as exc:
        lead_lag.settings(ns(**kw))
    assert exc.value.code == 2
    assert "--step must be above 0" in str(exc.value)


@pytest.mark.parametrize("missing", ["lags", "step", "move"])
def test_extra_settings_missing_named(missing):
    with pytest.raises(lead_lag.Refused) as exc:
        lead_lag.settings(ns(**{missing: None}))
    assert exc.value.code == 2
    assert f"--{missing}" in str(exc.value)


def test_extra_settings_good():
    assert lead_lag.settings(ns(lags="-2, 0,3", step="1", move="diff")) == ([-2, 0, 3], 1, "diff")


def test_extra_fingerprint_of_missing_file_is_its_path(tmp_path):
    p = tmp_path / "nope.parquet"
    assert lead_lag.fingerprint(p) == hashlib.sha256(str(p).encode("utf-8")).hexdigest()[:16]


def test_extra_fingerprint_of_file_is_its_bytes(tmp_path):
    p = tmp_path / "f.bin"
    p.write_bytes(b"abc")
    assert lead_lag.fingerprint(p) == hashlib.sha256(b"abc").hexdigest()[:16]


def test_extra_missing_lab_tool_refused_with_3(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(lead_lag.Refused) as exc:
        lead_lag.find_lab_tool("no_such_tool_zz9")
    assert exc.value.code == 3
    assert "no_such_tool_zz9 not found" in str(exc.value)


def test_extra_receipt_tool_found():
    p = lead_lag.find_lab_tool("receipt")
    assert p.is_file() and p.name == "receipt.py" and p.parent.name == "src"


def failing_receipt(tmp_path, monkeypatch):
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('planted receipt fault')\nsys.exit(7)\n")
    monkeypatch.setattr(lead_lag, "find_lab_tool", lambda name: bad)
    out = tmp_path / "out"
    out.mkdir()
    return out


def test_extra_receipt_tool_failure_refused_and_draft_removed(tmp_path, monkeypatch):
    out = failing_receipt(tmp_path, monkeypatch)
    args = argparse.Namespace(input=str(tmp_path / "in.parquet"), out=str(out))
    started = lead_lag.datetime.datetime(2026, 1, 1, tzinfo=lead_lag.UTC)
    with pytest.raises(lead_lag.Refused) as exc:
        lead_lag.write_receipt(args, (2, 1), "PASS", started, 0.0)
    assert exc.value.code == 3
    assert "receipt tool exit 7" in str(exc.value)
    assert "planted receipt fault" in str(exc.value)
    assert list(out.iterdir()) == []


def test_extra_refusal_with_failing_receipt_keeps_first_code(tmp_path, monkeypatch, capsys):
    out = failing_receipt(tmp_path, monkeypatch)
    argv = ["--input", str(tmp_path / "in.parquet"), "--coin", "coin", "--time", "t", "--pairs", "a,b",
            "--guard", str(tmp_path / "g.py"), "--out", str(out), "--lags", "1", "--step", "60", "--move", "pct"]
    assert lead_lag.main(argv) == 2
    err = capsys.readouterr().err
    assert err.count("REFUSED:") == 2
    assert "--pairs" in err and "receipt tool exit 7" in err
    assert list(out.iterdir()) == []


def test_extra_run_as_script_exits_with_main_code(tmp_path, monkeypatch):
    out = failing_receipt(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["lead_lag.py", "--input", "x", "--coin", "c", "--time", "t", "--pairs", "a,b",
                                      "--guard", "g", "--out", str(out)])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(str(SRC), run_name="__main__")
    assert exc.value.code in (2, 3)
