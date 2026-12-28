"""T3 extra tests: the contract of ARCHITECTURE.md (sections 5.2, 5.3, 6.1, 6.5) checked by calling the layers directly.

tests/test_receipt.py runs the tool as a subprocess and tests/test_extra_inprocess.py runs it as __main__ through runpy;
in both, a planted fault is not switched on (the module is not imported as `receipt`). These call receipt.main and
the layers L2-L5 as an imported module, so a fault planted in any of them is seen.
"""
import datetime
import os
import re

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import receipt

UTC = datetime.timezone.utc
TS = pa.timestamp("s", tz="UTC")
DRAFT_TYPES = [
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
]
NAMES = [n for n, _ in DRAFT_TYPES]


def good():
    return {
        "tool": "where_v2", "tool_fp": "0123456789abcdef", "check": "unit_tests", "input_fp": "fedcba9876543210",
        "pass_line": "all cases pass", "pass_line_utc": datetime.datetime(2026, 12, 1, 8, 0, 0, tzinfo=UTC),
        "started_utc": datetime.datetime(2026, 12, 7, 9, 30, 15, tzinfo=UTC), "result": "PASS",
        "n_cases": 10, "n_pass": 10, "n_fail": 0, "run_s": 1.25,
    }


def table(rows, types=None):
    types = types if types is not None else DRAFT_TYPES
    return pa.table({n: [r.get(n) for r in rows] for n, _ in types}, schema=pa.schema(types))


def draft(tmp_path, rows, types=None, name="d.parquet"):
    path = tmp_path / name
    pq.write_table(table(rows, types), path)
    return str(path)


@pytest.fixture
def out(tmp_path):
    d = tmp_path / "receipts"
    d.mkdir()
    return d


def listing(d):
    return sorted(os.listdir(d))


# ---------- L5 main: exit codes and words (6.5) ----------

@pytest.mark.parametrize("argv", [[], ["one"], ["a", "b", "c"]])
def test_extra_main_wrong_argument_count(capsys, argv):
    assert receipt.main(argv) == 2
    got = capsys.readouterr()
    assert "usage" in got.err.lower() and got.out == ""


def test_extra_main_draft_missing_is_2(tmp_path, out, capsys):
    assert receipt.main([str(tmp_path / "nope.parquet"), str(out)]) == 2
    got = capsys.readouterr()
    assert got.err.startswith("REFUSED") and got.out == "" and listing(out) == []


def test_extra_main_draft_not_parquet_is_2(tmp_path, out, capsys):
    bad = tmp_path / "d.parquet"
    bad.write_text("tool,result\nx,PASS\n")
    assert receipt.main([str(bad), str(out)]) == 2
    got = capsys.readouterr()
    assert got.err.startswith("REFUSED") and got.out == "" and listing(out) == []


@pytest.mark.parametrize("col,val", [("tool_fp", "XYZ"), ("result", "maybe"), ("check", "  "), ("run_s", -1.0),
                                     ("n_cases", 11)])
def test_extra_main_bad_draft_is_2_and_names_the_field(tmp_path, out, capsys, col, val):
    assert receipt.main([draft(tmp_path, [good() | {col: val}]), str(out)]) == 2
    got = capsys.readouterr()
    assert got.err.startswith("REFUSED") and col in got.err and got.out == ""
    assert listing(out) == []


def test_extra_main_folder_missing_is_3(tmp_path, capsys):
    missing = tmp_path / "no_such_dir"
    assert receipt.main([draft(tmp_path, [good()]), str(missing)]) == 3
    got = capsys.readouterr()
    assert got.err.startswith("REFUSED") and got.out == "" and not missing.exists()


def test_extra_main_folder_is_a_file_is_3(tmp_path, capsys):
    f = tmp_path / "afile"
    f.write_text("x")
    assert receipt.main([draft(tmp_path, [good()]), str(f)]) == 3
    assert capsys.readouterr().err.startswith("REFUSED")


def test_extra_main_valid_is_0_and_prints_path(tmp_path, out, capsys):
    assert receipt.main([draft(tmp_path, [good()]), str(out)]) == 0
    got = capsys.readouterr()
    printed = got.out.strip()
    assert got.out.endswith("\n") and got.err == ""
    assert listing(out) == [os.path.basename(printed)] and os.path.isfile(printed)
    assert os.path.dirname(printed) == str(out)


def test_extra_main_name_taken_is_3_and_first_kept(tmp_path, out, capsys):
    """Same draft, same process, so the same name (5.2): the second write is refused, the first file unchanged (F6)."""
    d = draft(tmp_path, [good()])
    assert receipt.main([d, str(out)]) == 0
    first = listing(out)
    with open(out / first[0], "rb") as fh:
        before = fh.read()
    capsys.readouterr()
    assert receipt.main([d, str(out)]) == 3
    got = capsys.readouterr()
    assert got.err.startswith("REFUSED") and got.out == ""
    assert listing(out) == first
    with open(out / first[0], "rb") as fh:
        assert fh.read() == before


def test_extra_main_write_error_is_3(tmp_path, out, capsys, monkeypatch):
    def boom(*_a, **_k):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(receipt, "write_receipt", boom)
    assert receipt.main([draft(tmp_path, [good()]), str(out)]) == 3
    got = capsys.readouterr()
    assert got.err.startswith("REFUSED") and got.out == ""


# ---------- the receipt's name (5.2, 6.3) ----------

def test_extra_name_shape(tmp_path, out):
    assert receipt.main([draft(tmp_path, [good()]), str(out)]) == 0
    name = listing(out)[0]
    m = re.fullmatch(r"receipt_(\d{8}T\d{6}Z)_(\d+)_([0-9a-f]{8})\.parquet", name)
    assert m, name
    assert m.group(1) == "20261207T093015Z"
    assert int(m.group(2)) == os.getpid()


@pytest.mark.parametrize("col,val", [("tool", "other"), ("tool_fp", "1111111111111111"), ("check", "other"),
                                     ("input_fp", "2222222222222222"),
                                     ("started_utc", datetime.datetime(2026, 12, 7, 9, 30, 16, tzinfo=UTC))])
def test_extra_name_key_changes_with_each_key_column(col, val):
    a = receipt.receipt_name(good())
    b = receipt.receipt_name(good() | {col: val})
    assert a.rsplit("_", 1)[1] != b.rsplit("_", 1)[1]


def test_extra_name_same_for_same_draft():
    assert receipt.receipt_name(good()) == receipt.receipt_name(dict(good()))


# ---------- L3 validate: every fault named, no I/O (6.1, 6.5) ----------

def test_extra_validate_good_has_no_fault():
    assert receipt.validate_draft(table([good()])) == []


def test_extra_validate_names_every_schema_fault():
    types = [(n, pa.string()) if n == "n_cases" else (n, t) for n, t in DRAFT_TYPES if n != "input_fp"]
    types += [("log", pa.string())]
    faults = receipt.validate_draft(table([good() | {"n_cases": "10", "log": "x"}], types))
    text = " | ".join(faults)
    assert len(faults) == 3, faults
    assert "input_fp" in text and "log" in text and "n_cases" in text


def test_extra_validate_out_of_order_refused():
    faults = receipt.validate_draft(table([good()], DRAFT_TYPES[1:] + DRAFT_TYPES[:1]))
    assert len(faults) == 1 and "order" in faults[0], faults


@pytest.mark.parametrize("n", [0, 2, 3])
def test_extra_validate_row_count(n):
    faults = receipt.validate_draft(table([good()] * n))
    assert len(faults) == 1 and str(n) in faults[0], faults


def test_extra_validate_names_every_value_fault():
    bad = good() | {"tool": " ", "tool_fp": "ABC", "input_fp": "x", "result": "ok", "n_pass": -1, "n_fail": 0,
                    "n_cases": 5, "run_s": float("inf")}
    text = " | ".join(receipt.validate_draft(table([bad])))
    for word in ("tool ", "tool_fp", "input_fp", "result", "n_pass", "n_cases", "run_s"):
        assert word in text, (word, text)


@pytest.mark.parametrize("col", NAMES)
def test_extra_validate_null_named(col):
    faults = receipt.validate_draft(table([good() | {col: None}]))
    assert faults and all(col in f for f in faults), faults


@pytest.mark.parametrize("col", ["tool", "check", "pass_line"])
def test_extra_validate_blank_text_named(col):
    faults = receipt.validate_draft(table([good() | {col: " \t"}]))
    assert len(faults) == 1 and col in faults[0], faults


@pytest.mark.parametrize("col", ["tool_fp", "input_fp"])
def test_extra_validate_bad_fingerprint_named(col):
    faults = receipt.validate_draft(table([good() | {col: "0123456789abcdeF"}]))
    assert len(faults) == 1 and col in faults[0], faults


@pytest.mark.parametrize("col", ["n_cases", "n_pass", "n_fail"])
def test_extra_validate_each_negative_count_named(col):
    row = good() | {"n_cases": 0, "n_pass": 0, "n_fail": 0} | {col: -1}
    faults = receipt.validate_draft(table([row]))
    assert any(col in f and "negative" in f for f in faults), faults


def test_extra_validate_zero_counts_and_zero_run_s_are_valid():
    assert receipt.validate_draft(table([good() | {"n_cases": 0, "n_pass": 0, "n_fail": 0, "run_s": 0.0}])) == []


@pytest.mark.parametrize("v", [float("nan"), float("-inf"), -1e-9])
def test_extra_validate_bad_run_s_alone(v):
    faults = receipt.validate_draft(table([good() | {"run_s": v}]))
    assert len(faults) == 1 and "run_s" in faults[0], faults


def test_extra_validate_counts_that_do_not_add_alone():
    faults = receipt.validate_draft(table([good() | {"n_pass": 9}]))
    assert len(faults) == 1 and "n_cases" in faults[0], faults


@pytest.mark.parametrize("res", ["PASS", "FAIL"])
def test_extra_validate_both_results_valid(res):
    assert receipt.validate_draft(table([good() | {"result": res}])) == []


# ---------- times in seconds (5.3) ----------

def ms_types():
    return [(n, pa.timestamp("ms", tz="UTC")) if t == TS else (n, t) for n, t in DRAFT_TYPES]


def test_extra_millisecond_draft_is_read_back_to_seconds(tmp_path, out):
    assert receipt.main([draft(tmp_path, [good()], ms_types()), str(out)]) == 0
    t = pq.ParquetFile(out / listing(out)[0]).read(columns=["started_utc"])
    assert t.to_pylist()[0]["started_utc"] == good()["started_utc"]


def test_extra_fraction_of_second_refused(tmp_path, out, capsys):
    r = good() | {"started_utc": datetime.datetime(2026, 12, 7, 9, 30, 15, 500000, tzinfo=UTC)}
    assert receipt.main([draft(tmp_path, [r], ms_types()), str(out)]) == 2
    assert capsys.readouterr().err.startswith("REFUSED") and listing(out) == []


def test_extra_other_time_zone_refused(tmp_path, out):
    types = [(n, pa.timestamp("s", tz="Europe/Madrid")) if n == "started_utc" else (n, t) for n, t in DRAFT_TYPES]
    assert receipt.main([draft(tmp_path, [good()], types), str(out)]) == 2
    assert listing(out) == []


# ---------- L4 writer and the receipt's bytes (5.2, 6.3) ----------

def test_extra_receipt_bytes_shape_and_written_utc():
    w = datetime.datetime(2026, 12, 7, 13, 0, 5, tzinfo=UTC)
    data = receipt.receipt_bytes(table([good()]), w)
    pf = pq.ParquetFile(pa.BufferReader(data))
    assert pf.schema_arrow.names == NAMES + ["written_utc"]
    t = pf.read(columns=NAMES + ["written_utc"])
    row = t.to_pylist()[0]
    assert row["written_utc"] == w
    for k, v in good().items():
        assert row[k] == v, k


def test_extra_write_receipt_written_utc_is_now_to_the_second(out):
    before = datetime.datetime.now(UTC).replace(microsecond=0)
    path = receipt.write_receipt(table([good()]), str(out))
    after = datetime.datetime.now(UTC)
    w = pq.ParquetFile(path).read(columns=["written_utc"]).to_pylist()[0]["written_utc"]
    assert before <= w <= after and w.microsecond == 0
    assert os.path.dirname(path) == str(out)


def test_extra_write_receipt_name_taken_raises_and_keeps_file(out):
    path = receipt.write_receipt(table([good()]), str(out))
    with open(path, "rb") as fh:
        before = fh.read()
    with pytest.raises(OSError):
        receipt.write_receipt(table([good()]), str(out))
    with open(path, "rb") as fh:
        assert fh.read() == before
    assert listing(out) == [os.path.basename(path)]
