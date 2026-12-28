"""T3 extra tests for luck_fdr, written against the planted faults that survived the first full check (8 Dec 2026):
the argument parser, the ledger read with more than one row, exact refusal texts, the receipt folder, zero rows,
column types and the helpers. Claims C1-C9 from answers.toml; exit codes from ARCHITECTURE.md section 6.5.
"""
import datetime
import json
import os
import pathlib
import shutil
import tempfile

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import luck_fdr
from test_extra_inprocess import Box, refused
from test_luck_fdr import CHECK, QUESTION, iso_now, ledger_cmd

_MULTI = {}


def multi_ledger():
    """One real ledger with three count rows: (CHECK, q_other) 2 tries, (chk_other, QUESTION) 4, (CHECK, QUESTION) 6."""
    if "led" not in _MULTI:
        d = pathlib.Path(tempfile.mkdtemp(prefix="luck_fdr_multi_"))
        led = d / "ledger.parquet"
        k = [0]

        def out():
            k[0] += 1
            o = d / f"o{k[0]}"
            o.mkdir()
            return o

        for check, question, n in ((CHECK, "q_other", 2), ("chk_other", QUESTION, 4), (CHECK, QUESTION, 6)):
            ledger_cmd("stamp", "--ledger", led, "--out", out(), "--check", check, "--tool", "luck_fdr",
                       "--question", question, "--line", "kept by BY", "--numbers", "0.05", "--who", "tester6")
            for _ in range(n):
                ledger_cmd("try", "--ledger", led, "--out", out(), "--check", check, "--tool", "luck_fdr",
                           "--question", question, "--started", iso_now(), "--receipt", "runs/receipt_x.parquet")
        _MULTI["led"] = led
    return _MULTI["led"]


def multi_box(n_rows=3):
    b = Box(n_rows=n_rows)
    shutil.copyfile(multi_ledger(), b.ledger)
    return b


def test_extra_read_n_picks_the_matching_row_c3(capsys):
    """C3: N is n_tries of the row whose check AND question both match, among several rows."""
    b = multi_box()
    code, _, err = b.run(capsys)
    assert code == 0, err
    assert b.results().column("n_tries").to_pylist() == [6, 6, 6]
    b.done()
    for check, question in ((CHECK, "q_none"), ("chk_none", QUESTION), ("chk_other", "q_other")):
        b = multi_box()
        refused(b, capsys, 3, f"no ledger row for check {check} and question {question}", check=check,
                question=question)
        b.done()
    b = multi_box()
    code, _, err = b.run(capsys, check="chk_other")
    assert code == 0, err
    assert b.results().column("n_tries").to_pylist() == [4, 4, 4]
    b.done()


def test_extra_read_n_direct(tmp_path):
    """read_n alone: N, no faults, the count folder made and removed; a refused ledger gives its exact text."""
    led = tmp_path / "ledger.parquet"
    shutil.copyfile(multi_ledger(), led)
    out = tmp_path / "out"
    out.mkdir()
    args = luck_fdr.parse_args(["--input", "x", "--id", "i", "--rate", "0.1", "--ledger", str(led), "--check", CHECK,
                                "--question", QUESTION, "--out", str(out)])
    assert luck_fdr.read_n(args) == (6, [])
    assert sorted(os.listdir(out)) == []
    led.write_bytes(b"not parquet")
    n, faults = luck_fdr.read_n(args)
    assert n == 0 and len(faults) == 1
    assert faults[0].startswith("passline_ledger count exit ")
    code_text, _, rest = faults[0][len("passline_ledger count exit "):].partition(": ")
    assert code_text.isdigit() and int(code_text) != 0
    assert rest and not rest.startswith("b'") and rest == rest.strip()
    assert sorted(os.listdir(out)) == []


def test_extra_parse_args_names_and_types(capsys):
    """The parser: every flag by its full name, --rate a float, --p and --t default None, no abbreviations, each
    required flag refused when missing, and the program named luck_fdr in its usage line."""
    full = ["--input", "I", "--id", "D", "--ledger", "L", "--check", "C", "--question", "Q", "--out", "O",
            "--rate", "0.25"]
    a = luck_fdr.parse_args(full)
    assert (a.input, a.id, a.ledger, a.check, a.question, a.out) == ("I", "D", "L", "C", "Q", "O")
    assert a.rate == 0.25 and isinstance(a.rate, float)
    assert a.p is None and a.t is None
    a = luck_fdr.parse_args(full + ["--p", "P", "--t", "T"])
    assert (a.p, a.t) == ("P", "T")
    for i in range(0, len(full), 2):
        with pytest.raises(SystemExit) as ex:
            luck_fdr.parse_args(full[:i] + full[i + 2:])
        assert ex.value.code == 2
        err = capsys.readouterr().err
        assert err.startswith("usage: luck_fdr ")
        assert full[i] in err
    with pytest.raises(SystemExit):
        luck_fdr.parse_args([x if x != "--input" else "--inp" for x in full])
    assert "usage: luck_fdr " in capsys.readouterr().err
    with pytest.raises(SystemExit):
        luck_fdr.parse_args(full + ["--pp", "P"])
    capsys.readouterr()
    with pytest.raises(SystemExit):
        luck_fdr.parse_args([x if x != "0.25" else "high" for x in full])
    capsys.readouterr()


def test_extra_to_second_and_column_floats():
    """to_second drops the microseconds only; column_floats gives float64 even for an integer column."""
    t = datetime.datetime(2026, 1, 2, 3, 4, 5, 678901, tzinfo=datetime.timezone.utc)
    assert luck_fdr.to_second(t) == datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc)
    got = luck_fdr.column_floats(pa.table({"a": pa.array([0, 1], type=pa.int64())}), "a")
    assert got.dtype == np.float64 and got.tolist() == [0.0, 1.0]


def test_extra_find_tool_cwd_and_default(tmp_path, monkeypatch):
    """find_tool: a tool found only from the working folder is found there; with none, the first place tried
    (beside the code) is named."""
    (tmp_path / "tools" / "only_here" / "src").mkdir(parents=True)
    target = tmp_path / "tools" / "only_here" / "src" / "x.py"
    target.write_text("")
    monkeypatch.chdir(tmp_path)
    found = luck_fdr.find_tool(("only_here", "src", "x.py"))
    assert os.path.realpath(found) == os.path.realpath(str(target))
    code_dir = os.path.dirname(os.path.abspath(luck_fdr.__file__))
    assert luck_fdr.find_tool(("nowhere", "y.py")) == os.path.join(code_dir, "nowhere", "y.py")


def test_extra_receipts_folder_already_there(capsys):
    """C8: a second run into an OUT whose receipts folder exists still writes its receipt; the stdout names it."""
    b = Box(n_rows=3)
    (b.out / "receipts").mkdir(parents=True)
    code, out, err = b.run(capsys)
    assert code == 0, err
    rc_files = sorted(b.out.rglob("receipt_*.parquet"))
    assert len(rc_files) == 1
    said = json.loads(out)
    assert sorted(said) == ["faults", "receipt", "results"]
    assert said["results"] == str(b.out / "results.parquet")
    assert said["faults"] == []
    assert said["receipt"] and said["receipt"] == said["receipt"].strip()
    assert os.path.basename(str(rc_files[0])) in said["receipt"]
    rc = b.receipt()
    assert rc["pass_line_utc"].tzinfo is not None
    draft = pq.ParquetFile(b.out / "draft.parquet").read()
    assert draft.column_names == luck_fdr.DRAFT_SCHEMA.names
    b.done()


def test_extra_zero_rows_types_c6(capsys):
    """C6: a table with no rows still gives every column its type (n_tries int64, t float64, kept_t3 bool)."""
    for t in (None, []):
        b = Box(n_rows=0, n_ledger=2, p=[], t=t)
        code, _, err = b.run(capsys, t="tv" if t is not None else None)
        assert code == 0, err
        tab = b.results()
        assert tab.num_rows == 0
        want = {"raw_p": pa.float64(), "t": pa.float64(), "p_by": pa.float64(), "kept_by": pa.bool_(),
                "p_bh": pa.float64(), "kept_bh": pa.bool_(), "kept_t3": pa.bool_(), "n_tries": pa.int64()}
        for name, typ in want.items():
            assert tab.schema.field(name).type == typ, name
        b.done()


def test_extra_no_t_types_c6(capsys):
    """C6: with no --t, t is a float64 null column and kept_t3 a bool null column."""
    b = Box(n_rows=2)
    code, _, err = b.run(capsys)
    assert code == 0, err
    tab = b.results()
    assert tab.schema.field("t").type == pa.float64()
    assert tab.schema.field("kept_t3").type == pa.bool_()
    assert tab.schema.field("raw_p").type == pa.float64()
    b.done()


def test_extra_exact_refusal_texts_c7(capsys):
    """C7: the refusal line joins every fault with '; ' after 'REFUSED: ', each fault in its own words."""
    b = Box(n_rows=3, t=[1.0, 2.0, 4.0])
    code, _, err = b.run(capsys, rate="0", p=None, t="tv")
    assert code == 2
    assert err == ("REFUSED: rate 0.0 is not strictly between 0 and 1; raw p from --t alone is open for the judge "
                   "(ARCHITECTURE.md section 19): give --p\n")
    b.done()
    b = Box(n_rows=2, p=[0.1, 1.5])
    code, _, err = b.run(capsys)
    assert code == 2 and err == "REFUSED: p outside 0 to 1 in column pv\n"
    b.done()
    b = Box(n_rows=4, n_ledger=3)
    code, _, err = b.run(capsys)
    assert code == 3 and err == "REFUSED: N 3 from the ledger is smaller than the 4 rows\n"
    b.done()
    b = Box(n_rows=3)
    code, _, err = b.run(capsys, check="other")
    assert code == 3 and err == f"REFUSED: no ledger row for check other and question {QUESTION}\n"
    b.done()
    b = Box(n_rows=3)
    code, _, err = b.run(capsys, p="nope")
    assert code == 2 and err == "REFUSED: column missing: nope\n"
    b.done()
    b = Box(n_rows=3)
    missing = b.dir / "none.parquet"
    code, _, err = b.run(capsys, table=missing)
    assert code == 2 and err == f"REFUSED: input missing: {missing}\n"
    b.done()


def test_extra_same_column_for_p_and_t(capsys):
    """The same column named for --p and --t is read once and used for both."""
    b = Box(n_rows=3, p=[0.01, 0.5, 0.9])
    code, _, err = b.run(capsys, t="pv")
    assert code == 0, err
    tab = b.results()
    assert tab.column("t").to_pylist() == [0.01, 0.5, 0.9]
    assert tab.column("raw_p").to_pylist() == [0.01, 0.5, 0.9]
    b.done()


def test_extra_statsmodels_refusal_exact(capsys, monkeypatch):
    """C7: the statsmodels refusal text is exact, for ValueError and ZeroDivisionError, with n_cases the rows."""
    for exc in (ValueError("v planted"), ZeroDivisionError("z planted")):
        def bad(*_a, _e=exc, **_k):
            raise _e
        monkeypatch.setattr(luck_fdr, "multipletests", bad)
        b = Box(n_rows=3)
        code, _, err = b.run(capsys)
        assert code == 3
        assert err == f"REFUSED: statsmodels refused: {exc}\n"
        rc = b.receipt()
        assert (rc["n_cases"], rc["n_pass"], rc["n_fail"]) == (3, 0, 3)
        b.done()


def test_extra_receipt_failure_exact(capsys, monkeypatch):
    """6.5: a failing receipt tool gives 'FAILED: receipt tool exit N: <its stderr>' with N its exit code."""
    monkeypatch.setattr(luck_fdr, "RECEIPT_PARTS", ("no_such_receipt_tool", "receipt.py"))
    b = Box(n_rows=3)
    code, out, err = b.run(capsys)
    assert code == 3 and out == ""
    head, _, rest = err.partition(": ")
    assert head == "FAILED"
    assert rest.startswith("receipt tool exit 2: ")
    assert "no_such_receipt_tool" in rest and "b'" not in rest
    assert err.endswith("\n") and not err.endswith(" \n")
    b.done()
