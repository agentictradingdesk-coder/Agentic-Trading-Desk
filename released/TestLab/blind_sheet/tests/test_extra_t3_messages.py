"""T3 extra tests for blind_sheet: exact refusal messages, the command line, the receipt draft, the lab tool lookup.

Written at T3 against the planted faults that survived the T2 tests. Each test names the contract part it holds:
ARCH 5.1 (refusals before any output, exit 2), ARCH 6.5 (an output already there, exit 3), receipt_fields
(answers.toml), command (answers.toml: the two commands and their options).
"""
import hashlib
import importlib
import os
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest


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


def read_rows(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names).to_pylist()


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def mkdir(base, name):
    p = os.path.join(str(base), name)
    os.makedirs(p)
    return p


def tables(tmp, raw_ids=None, extra_raw=None):
    """12 output rows (id 0..11), answer up/down, coin A/B; raw of the same ids unless raw_ids is given."""
    ids = list(range(12))
    output = write(os.path.join(tmp, "OUT.parquet"), {
        "id": ids, "answer": ["up" if i % 2 else "down" for i in ids], "coin": ["A" if i < 6 else "B" for i in ids]})
    rids = ids if raw_ids is None else raw_ids
    cols = {"id": rids, "t": [10 * i for i in rids], "price": [0.5 * i for i in rids]}
    cols.update(extra_raw or {})
    raw = write(os.path.join(tmp, "RAW.parquet"), cols)
    return output, raw


def draw_argv(output, raw, out, n=12, strata="answer=2", around=1, case_key="id", order="t", answer="answer",
              hide=None):
    argv = ["draw", "--output", output, "--raw", raw, "--case-key", case_key, "--order", order, "--answer", answer]
    if hide is not None:
        argv += ["--hide", hide]
    return argv + ["--around", around, "--n", n, "--strata", strata, "--seed", 1, "--out", out]


def score_argv(sheet, d, out, pass_line="0.5", key_fp=None):
    return ["score", "--sheet", sheet, "--key", os.path.join(d, "key.parquet"),
            "--key-fp", key_fp or os.path.join(d, "key_fp.parquet"), "--pass-line", pass_line, "--out", out]


def drawn(tmp):
    output, raw = tables(tmp)
    d = mkdir(tmp, "d")
    assert run(draw_argv(output, raw, d)) == 0
    return d


def full_sheet(tmp, d, name="f.parquet"):
    key = read_rows(os.path.join(d, "key.parquet"))
    return write(os.path.join(tmp, name), {"case": pa.array([k["case"] for k in key], type=pa.int64()),
                                           "answer": pa.array([k["answer"] for k in key], type=pa.string())})


def refused(capsys, argv, code, message):
    capsys.readouterr()
    assert run(argv) == code
    assert capsys.readouterr().err == f"REFUSED: {message}\n"


# ---------- draw refusals, exact messages (ARCH 5.1, ARCH 6.5) ----------

def test_extra_draw_refusal_messages(tmp_path, capsys):
    tmp = str(tmp_path)
    output, raw = tables(tmp)
    d = mkdir(tmp, "d")
    refused(capsys, draw_argv(output, raw, d, n=13), 2, "--n 13 is above the 12 output rows")
    refused(capsys, draw_argv(output, raw, d, n=3, strata="answer=2"), 2, "the strata force 4 cases, above --n 3")
    refused(capsys, draw_argv(output, raw, d, strata="answer=x"), 2, "stratum 'answer=x' is not COL=N")
    refused(capsys, draw_argv(output, raw, d, strata="answer=-1"), 2, "stratum 'answer=-1' is not COL=N with N >= 0")
    refused(capsys, draw_argv(output, raw, d, strata="=2"), 2, "stratum '=2' is not COL=N with N >= 0")
    refused(capsys, draw_argv(output, raw, d, case_key=" , "), 2, "--case-key names no column, or --around is below 0")
    refused(capsys, draw_argv(output, raw, d, around=-1), 2, "--case-key names no column, or --around is below 0")
    refused(capsys, draw_argv(output, raw, d, answer="nope"), 2, "the output table has no column ['nope']")
    refused(capsys, draw_argv(output, raw, d, strata="nope=1"), 2, "the output table has no column ['nope']")
    refused(capsys, draw_argv(output, raw, d, order="nope"), 2, "the raw table has no column ['nope']")
    missing = os.path.join(tmp, "none.parquet")
    capsys.readouterr()
    assert run(draw_argv(missing, raw, d)) == 2
    assert capsys.readouterr().err.startswith(f"REFUSED: cannot read {missing}: ")
    not_dir = os.path.join(tmp, "no_dir")
    refused(capsys, draw_argv(output, raw, not_dir), 2, f"--out is not a folder: {not_dir}")
    assert os.listdir(d) == []


def test_extra_draw_stratum_with_too_few_rows_left(tmp_path, capsys):
    """claims: a draw that cannot meet its strata writes nothing; b=y has no row left once a took them."""
    tmp = str(tmp_path)
    vals = ["x"] * 9 + ["y"] * 3
    output = write(os.path.join(tmp, "o.parquet"), {"id": list(range(12)), "answer": vals, "a": vals, "b": vals})
    raw = write(os.path.join(tmp, "r.parquet"), {"id": list(range(12)), "t": list(range(12))})
    d = mkdir(tmp, "d")
    refused(capsys, draw_argv(output, raw, d, strata="a=3,b=3"), 2, "stratum b=y has 0 rows left, needs 3")
    assert os.listdir(d) == []


def test_extra_draw_case_key_missing_from_raw(tmp_path, capsys):
    tmp = str(tmp_path)
    output, raw = tables(tmp, raw_ids=[i for i in range(12) if i != 7])
    d = mkdir(tmp, "d")
    refused(capsys, draw_argv(output, raw, d), 2, "case key (7,) is not in the raw table")
    assert os.listdir(d) == []


def test_extra_draw_output_already_there(tmp_path, capsys):
    tmp = str(tmp_path)
    output, raw = tables(tmp)
    d = mkdir(tmp, "d")
    with open(os.path.join(d, "sheet.parquet"), "wb") as fh:
        fh.write(b"x")
    refused(capsys, draw_argv(output, raw, d), 3, f"{d} already holds ['sheet.parquet']")


def test_extra_draw_prints_its_two_paths_and_zero_strata_is_allowed(tmp_path, capsys):
    """command: draw names the key and the sheet it wrote; a COL=0 stratum forces nothing (N >= 0)."""
    tmp = str(tmp_path)
    output, raw = tables(tmp)
    d = mkdir(tmp, "d")
    capsys.readouterr()
    assert run(draw_argv(output, raw, d, n=5, strata="coin=0,answer=1")) == 0
    out = capsys.readouterr().out
    assert out == f"{os.path.join(d, 'key.parquet')}\n{os.path.join(d, 'sheet.parquet')}\n"
    labels = sorted(k["stratum"] for k in read_rows(os.path.join(d, "key.parquet")))
    assert labels == ["answer=down", "answer=up", "rest", "rest", "rest"]


def test_extra_draw_without_hide_keeps_every_raw_column_but_the_answer(tmp_path):
    """claims: every raw column but --answer and --hide is kept; no --hide hides nothing more."""
    tmp = str(tmp_path)
    output, raw = tables(tmp, extra_raw={"XXXX": list(range(12)), "answer": ["z"] * 12})
    d = mkdir(tmp, "d")
    assert run(draw_argv(output, raw, d)) == 0
    names = pq.ParquetFile(os.path.join(d, "sheet.parquet")).schema_arrow.names
    assert names == ["case", "line", "id", "t", "price", "XXXX"]


def test_extra_draw_two_hide_columns(tmp_path):
    tmp = str(tmp_path)
    output, raw = tables(tmp, extra_raw={"h1": list(range(12)), "h2": list(range(12))})
    d = mkdir(tmp, "d")
    assert run(draw_argv(output, raw, d, hide=" h1 , h2 ")) == 0
    assert pq.ParquetFile(os.path.join(d, "sheet.parquet")).schema_arrow.names == ["case", "line", "id", "t", "price"]


# ---------- score refusals and receipt (ARCH 5.1, 6.5, receipt_fields) ----------

def test_extra_score_refusal_messages(tmp_path, capsys):
    tmp = str(tmp_path)
    d = drawn(tmp)
    sheet = full_sheet(tmp, d)
    out = mkdir(tmp, "s")
    refused(capsys, score_argv(sheet, d, out, pass_line="abc"), 2, "--pass-line 'abc' is not a number")
    refused(capsys, score_argv(sheet, d, out, pass_line="1.01"), 2, "--pass-line '1.01' is not in 0..1")
    no_answer = write(os.path.join(tmp, "g.parquet"), {"case": [1]})
    refused(capsys, score_argv(no_answer, d, out), 2, "the filled sheet has no column ['answer']")
    bad_key_dir = mkdir(tmp, "k")
    write(os.path.join(bad_key_dir, "key.parquet"), {"case": [1], "answer": ["up"]})
    write(os.path.join(bad_key_dir, "key_fp.parquet"), {"key_file": ["x"]})
    refused(capsys, score_argv(sheet, bad_key_dir, out), 2, "the key has no column ['stratum']")
    bad_fp = write(os.path.join(tmp, "fp.parquet"), {"other": ["x"]})
    refused(capsys, score_argv(sheet, d, out, key_fp=bad_fp), 2, "the key fingerprint has no column ['key_file']")
    assert os.listdir(out) == []
    with open(os.path.join(out, "receipt_draft.parquet"), "wb") as fh:
        fh.write(b"x")
    refused(capsys, score_argv(sheet, d, out), 3, f"{out} already holds ['receipt_draft.parquet']")
    out2 = mkdir(tmp, "s2")
    with open(os.path.join(out2, "scores.parquet"), "wb") as fh:
        fh.write(b"x")
    refused(capsys, score_argv(sheet, d, out2), 3, f"{out2} already holds ['scores.parquet']")


def test_extra_score_pass_line_edges_are_allowed(tmp_path):
    tmp = str(tmp_path)
    d = drawn(tmp)
    sheet = full_sheet(tmp, d)
    for i, line in enumerate(("0", "1", "0.0", "1.0")):
        assert run(score_argv(sheet, d, mkdir(tmp, f"s{i}"), pass_line=line)) == 0, line


def test_extra_score_draft_and_receipt_fields(tmp_path, capsys):
    """receipt_fields: tool_fp is this code's fingerprint, input_fp the key's, pass_line names A, run_s seconds."""
    tmp = str(tmp_path)
    d = drawn(tmp)
    sheet = full_sheet(tmp, d)
    out = mkdir(tmp, "s")
    capsys.readouterr()
    assert run(score_argv(sheet, d, out, pass_line="0.5")) == 0
    printed = capsys.readouterr().out
    assert printed.strip() != ""
    draft = read_rows(os.path.join(out, "receipt_draft.parquet"))
    assert len(draft) == 1
    r = draft[0]
    assert r["tool"] == "blind_sheet" and r["check"] == "blind_sheet score"
    assert r["tool_fp"] == sha(os.path.abspath(tool().__file__))[:16]
    assert r["input_fp"] == sha(os.path.join(d, "key.parquet"))[:16]
    assert r["pass_line"] == "agreement >= 0.5 in every stratum and ALL"
    assert r["result"] == "PASS" and (r["n_cases"], r["n_pass"], r["n_fail"]) == (12, 12, 0)
    assert 0.0 <= r["run_s"] < 60.0
    assert r["pass_line_utc"] == r["started_utc"]


def test_extra_score_kappa_with_answers_outside_the_key(tmp_path):
    """claims: kappa from the contingency table. Key 6 up 6 down; the checker says side for every case:
    p_o 0, p_e 0 (no shared value), kappa 0 in every stratum."""
    tmp = str(tmp_path)
    d = drawn(tmp)
    key = read_rows(os.path.join(d, "key.parquet"))
    sheet = write(os.path.join(tmp, "f.parquet"), {"case": [k["case"] for k in key], "answer": ["side"] * len(key)})
    out = mkdir(tmp, "s")
    assert run(score_argv(sheet, d, out)) == 0
    for r in read_rows(os.path.join(out, "scores.parquet")):
        assert r["agreement"] == 0.0 and r["kappa"] == 0.0, r


def test_extra_receipt_tool_failure_is_exit_3(tmp_path, capsys, monkeypatch):
    """ARCH 6.5: the receipt tool failing gives exit 3 with its message."""
    tmp = str(tmp_path)
    d = drawn(tmp)
    sheet = full_sheet(tmp, d)
    fake = os.path.join(tmp, "fake_receipt.py")
    with open(fake, "w", encoding="utf-8") as fh:
        fh.write("import sys\nsys.stderr.write('boom\\n')\nsys.exit(4)\n")
    monkeypatch.setattr(tool(), "find_lab_tool", lambda name: fake)
    out = mkdir(tmp, "s")
    refused(capsys, score_argv(sheet, d, out), 3, "receipt tool exit 4: boom")


def test_extra_receipt_tool_gets_the_draft_and_the_folder(tmp_path, capsys, monkeypatch):
    """receipt_fields: the receipt tool is run as its own command on the draft in DIR2 and DIR2; its stdout is shown."""
    tmp = str(tmp_path)
    d = drawn(tmp)
    sheet = full_sheet(tmp, d)
    fake = os.path.join(tmp, "echo_receipt.py")
    with open(fake, "w", encoding="utf-8") as fh:
        fh.write("import sys\nprint('|'.join(sys.argv[1:]))\n")
    monkeypatch.setattr(tool(), "find_lab_tool", lambda name: fake)
    out = mkdir(tmp, "s")
    capsys.readouterr()
    assert run(score_argv(sheet, d, out)) == 0
    assert capsys.readouterr().out == f"{os.path.join(out, 'receipt_draft.parquet')}|{out}\n"


# ---------- the lab tool lookup ----------

def test_extra_find_lab_tool(tmp_path, monkeypatch):
    t = tool()
    path = t.find_lab_tool("receipt")
    assert path.endswith(os.path.join("tools", "receipt", "src", "receipt.py")) and os.path.isfile(path)
    monkeypatch.chdir(str(tmp_path))
    here = os.path.dirname(os.path.abspath(t.__file__))
    with pytest.raises(t.ToolFailed) as err:
        t.find_lab_tool("no_such_tool_zz")
    assert str(err.value) == f"lab tool no_such_tool_zz not found above {[here, os.getcwd()]}"


def test_extra_find_lab_tool_from_the_working_folder(tmp_path, monkeypatch):
    """A tool found only above the working folder, in each lab layout."""
    t = tool()
    for i, layout in enumerate(((), ("tools",), ("testlab", "tools"))):
        base = os.path.join(str(tmp_path), f"lab{i}")
        src = os.path.join(base, *layout, f"only_here_{i}", "src")
        os.makedirs(src)
        target = os.path.join(src, f"only_here_{i}.py")
        with open(target, "w", encoding="utf-8") as fh:
            fh.write("")
        deep = os.path.join(base, "a", "b")
        os.makedirs(deep)
        monkeypatch.chdir(deep)
        assert os.path.realpath(t.find_lab_tool(f"only_here_{i}")) == os.path.realpath(target)


# ---------- the command line ----------

def test_extra_main_reads_sys_argv(tmp_path, capsys, monkeypatch):
    tmp = str(tmp_path)
    d = drawn(tmp)
    sheet = full_sheet(tmp, d)
    monkeypatch.setattr(sys, "argv", ["blind_sheet.py", *score_argv(sheet, d, mkdir(tmp, "s"), pass_line="x")])
    capsys.readouterr()
    assert tool().main() == 2
    assert capsys.readouterr().err == "REFUSED: --pass-line 'x' is not a number\n"


DRAW_REQUIRED = ["--output", "--raw", "--case-key", "--order", "--answer", "--strata", "--out", "--around", "--n",
                 "--seed"]
SCORE_REQUIRED = ["--sheet", "--key", "--key-fp", "--pass-line", "--out"]


def without(argv, option):
    i = argv.index(option)
    return argv[:i] + argv[i + 2:]


def test_extra_every_option_is_required(tmp_path, capsys):
    """command: each named option of draw and score is required; the usage names the tool."""
    tmp = str(tmp_path)
    full_draw = [str(a) for a in draw_argv("o", "r", tmp)]
    for opt in DRAW_REQUIRED:
        capsys.readouterr()
        assert run(without(full_draw, opt)) == 2, opt
        err = capsys.readouterr().err
        assert err.startswith("usage: blind_sheet draw") and opt in err, (opt, err)
    full_score = [str(a) for a in score_argv("f", tmp, tmp)]
    for opt in SCORE_REQUIRED:
        capsys.readouterr()
        assert run(without(full_score, opt)) == 2, opt
        err = capsys.readouterr().err
        assert err.startswith("usage: blind_sheet score") and opt in err, (opt, err)
    capsys.readouterr()
    assert run([]) == 2
    assert capsys.readouterr().err.startswith("usage: blind_sheet ")


def test_extra_number_options_must_be_whole_numbers(tmp_path, capsys):
    tmp = str(tmp_path)
    for opt in ("--around", "--n", "--seed"):
        argv = [str(a) for a in draw_argv("o", "r", tmp)]
        argv[argv.index(opt) + 1] = "1.5"
        capsys.readouterr()
        assert run(argv) == 2, opt
        assert "invalid int value" in capsys.readouterr().err, opt
