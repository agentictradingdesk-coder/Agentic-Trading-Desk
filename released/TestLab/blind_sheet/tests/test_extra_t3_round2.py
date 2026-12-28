"""T3 extra tests for blind_sheet, round 2: the planted faults left after test_extra_t3_messages.py.

Each test names the contract part it holds: ARCH 5.2 (plain types int64, string, double), receipt_fields (answers.toml),
command (answers.toml: the receipt tool run as its own command), ARCH 5.1 (refusals, exit 2).
"""
import importlib
import os

import pyarrow as pa
import pyarrow.parquet as pq


def tool():
    return importlib.import_module("blind_sheet")


def run(argv):
    try:
        code = tool().main([str(a) for a in argv])
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def write(path, cols):
    pq.write_table(pa.table(cols), str(path))
    return str(path)


def whole_file(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def mkdir(base, name):
    p = os.path.join(str(base), name)
    os.makedirs(p)
    return p


def tables(tmp):
    ids = list(range(12))
    output = write(os.path.join(tmp, "OUT.parquet"), {
        "id": ids, "answer": ["up" if i % 2 else "down" for i in ids], "coin": ["A" if i < 6 else "B" for i in ids]})
    raw = write(os.path.join(tmp, "RAW.parquet"), {"id": ids, "t": [10 * i for i in ids], "price": [0.5 * i for i in ids]})
    return output, raw


def draw_argv(output, raw, out, n=12, strata="answer=2"):
    return ["draw", "--output", output, "--raw", raw, "--case-key", "id", "--order", "t", "--answer", "answer",
            "--around", 1, "--n", n, "--strata", strata, "--seed", 1, "--out", out]


def score_argv(sheet, d, out):
    return ["score", "--sheet", sheet, "--key", os.path.join(d, "key.parquet"),
            "--key-fp", os.path.join(d, "key_fp.parquet"), "--pass-line", "0.5", "--out", out]


def drawn(tmp):
    output, raw = tables(tmp)
    d = mkdir(tmp, "d")
    assert run(draw_argv(output, raw, d)) == 0
    return d


def full_sheet(tmp, d):
    key = whole_file(os.path.join(d, "key.parquet")).to_pylist()
    return write(os.path.join(tmp, "f.parquet"), {"case": pa.array([k["case"] for k in key], type=pa.int64()),
                                                  "answer": pa.array([k["answer"] for k in key], type=pa.string())})


def test_extra_empty_draw_keeps_the_plain_types(tmp_path):
    """ARCH 5.2: the key and the sheet keep int64 and string columns even when --n is 0 and no row is drawn."""
    tmp = str(tmp_path)
    output, raw = tables(tmp)
    d = mkdir(tmp, "d")
    assert run(draw_argv(output, raw, d, n=0, strata="")) == 0
    key = whole_file(os.path.join(d, "key.parquet"))
    assert key.num_rows == 0
    want = {"case": pa.int64(), "stratum": pa.string(), "output_row": pa.int64(), "id": pa.int64(),
            "answer": pa.string()}
    assert {f.name: f.type for f in key.schema} == want
    sheet = whole_file(os.path.join(d, "sheet.parquet"))
    assert sheet.num_rows == 0
    assert {f.name: f.type for f in sheet.schema} == {"case": pa.int64(), "line": pa.int64(), "id": pa.int64(),
                                                      "t": pa.int64(), "price": pa.float64()}


def test_extra_receipt_draft_types(tmp_path):
    """receipt_fields, ARCH 5.3: the draft holds times in whole seconds UTC and counts as int64."""
    tmp = str(tmp_path)
    d = drawn(tmp)
    out = mkdir(tmp, "s")
    assert run(score_argv(full_sheet(tmp, d), d, out)) == 0
    schema = pq.ParquetFile(os.path.join(out, "receipt_draft.parquet")).schema_arrow
    for c in ("started_utc", "pass_line_utc"):  # TL01: parquet keeps whole seconds as ms; a guessed type gives us
        t = schema.field(c).type
        assert pa.types.is_timestamp(t) and t.tz == "UTC" and t.unit in ("s", "ms"), (c, t)
    assert all(schema.field(c).type == pa.int64() for c in ("n_cases", "n_pass", "n_fail"))
    assert schema.field("run_s").type == pa.float64()


def test_extra_receipt_tool_named_and_run_without_bytecode(tmp_path, capsys, monkeypatch):
    """command (python -B): the lab tool asked for is receipt, run by this python with -B (no bytecode written)."""
    tmp = str(tmp_path)
    d = drawn(tmp)
    sheet = full_sheet(tmp, d)
    fake = os.path.join(tmp, "flag_receipt.py")
    with open(fake, "w", encoding="utf-8") as fh:
        fh.write("import sys\nprint(sys.dont_write_bytecode, sys.flags.bytes_warning)\n")
    asked = []

    def finder(name):
        asked.append(name)
        return fake

    monkeypatch.setattr(tool(), "find_lab_tool", finder)
    out = mkdir(tmp, "s")
    capsys.readouterr()
    assert run(score_argv(sheet, d, out)) == 0
    assert asked == ["receipt"]
    assert capsys.readouterr().out == "True 0\n"


def test_extra_refused_key_counts_no_pass(tmp_path):
    """receipt_fields: a changed key gives a FAIL receipt with n_pass 0 and every case in n_fail."""
    tmp = str(tmp_path)
    d = drawn(tmp)
    sheet = full_sheet(tmp, d)
    key_path = os.path.join(d, "key.parquet")
    table = whole_file(key_path)
    pq.write_table(table.slice(0, 11), key_path)
    out = mkdir(tmp, "s")
    assert run(score_argv(sheet, d, out)) == 3
    draft = whole_file(os.path.join(out, "receipt_draft.parquet")).to_pylist()[0]
    assert draft["result"] == "FAIL"
    assert (draft["n_cases"], draft["n_pass"], draft["n_fail"]) == (11, 0, 11)


def test_extra_stratum_with_two_equal_signs_is_refused(tmp_path, capsys):
    """ARCH 5.1: COL=N splits at the first '='; 'a=b=2' has N 'b=2', not a number."""
    tmp = str(tmp_path)
    output, raw = tables(tmp)
    d = mkdir(tmp, "d")
    capsys.readouterr()
    assert run(draw_argv(output, raw, d, strata="a=b=2")) == 2
    assert capsys.readouterr().err == "REFUSED: stratum 'a=b=2' is not COL=N\n"
