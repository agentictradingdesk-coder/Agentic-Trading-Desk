"""T3 extra tests, round 2: exact messages, exact rows and receipt fields, so planted faults in strings, dict keys and
child-process settings are caught (82 survived the first full mutmut run, 7 Dec 2026).
speed_check is called in this process; the keeper puts src/ on the path.
"""
import math
import os
import sys
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import speed_check as sc

PLANTED = '''
import os
import sys
inp, out = sys.argv[2], sys.argv[3]
n = os.path.getsize(inp)
if sys.argv[1] == "fail" and n == 200:
    sys.exit(4)
with open(out, "wb") as f:
    f.write(bytes(n))
'''

EMPTY_EST = {"kind": "estimate", "size": 8.0, "wall_s": None, "peak_mem_bytes": None, "output_bytes": None,
             "exit_code": None, "time_exponent": None, "mem_exponent": None, "limit_s": 10.0, "over_limit": None,
             "fastest_step": None}
GROW = "--sizes must be above 0 and growing (decisions.toml)"
POS = "--full-size and --limit-s must be above 0"
COUNT = "give two or more --inputs and one --sizes value per input"


def bench(tmp, sizes=(1, 2)):
    prog = tmp / "planted.py"
    prog.write_text(PLANTED)
    paths = []
    for s in sizes:
        p = tmp / f"in_{s}.bin"
        p.write_bytes(bytes(int(s * 100)))
        paths.append(str(p))
    return prog, paths


def argv(prog, paths, sizes, out, mode="ok", full=8.0, limit=1e9):
    return ["--run", f"{sys.executable} -B {prog} {mode} {{input}} {{output}}", "--inputs", ",".join(paths),
            "--sizes", ",".join(str(s) for s in sizes), "--full-size", str(full), "--limit-s", str(limit),
            "--out", str(out)]


def receipt_of(out):
    found = sorted(out.rglob("receipt_*.parquet"))
    assert len(found) == 1, found
    return pq.ParquetFile(found[0]).read().to_pylist()[0]


# ---------- arguments ----------

def test_extra_arg_faults_exact_messages():
    here = __file__
    ok2 = [here, here]
    assert sc.arg_faults("x {output}", ["a"], None, 1.0, 1.0) == ["--run holds no {input}", "--sizes must be numbers"]
    assert sc.arg_faults("x {input}", [here], [1.0], 1.0, 1.0) == [COUNT]
    assert sc.arg_faults("x {input}", ok2, [1.0], 1.0, 1.0) == [COUNT]
    assert sc.arg_faults("x {input}", ok2, [1.0, 2.0, 3.0], 1.0, 1.0) == [COUNT]
    assert sc.arg_faults("x {input}", ok2, [2.0, 2.0], 1.0, 1.0) == [GROW]
    assert sc.arg_faults("x {input}", ok2, [0.0, 2.0], 1.0, 1.0) == [GROW]
    assert sc.arg_faults("x {input}", ok2, [2.0, 1.0], 1.0, 1.0) == [GROW]
    assert sc.arg_faults("x {input}", ok2, [0.5, 1.0], 1.0, 1.0) == []
    assert sc.arg_faults("x {input}", ok2, [1.0, 2.0], 0.0, 1.0) == [POS]
    assert sc.arg_faults("x {input}", ok2, [1.0, 2.0], 1.0, 0.0) == [POS]
    assert sc.arg_faults("x {input}", ok2, [1.0, 2.0], 0.5, 0.5) == []
    assert sc.arg_faults("x {input}", ok2, [1.0, 2.0], float("nan"), 1.0) == [POS]
    assert sc.arg_faults("x {input}", ok2, [1.0, 2.0], 1.0, float("nan")) == [POS]
    assert sc.arg_faults("x {input}", [here, "/no/such/x"], [1.0, 2.0], 1.0, 1.0) == ["input missing: /no/such/x"]
    assert sc.arg_faults("x", ["/no/a"], [0.0], 0.0, 0.0) == ["--run holds no {input}", COUNT, GROW, POS,
                                                             "input missing: /no/a"]


def test_extra_parse_args_prog_and_required(capsys):
    full = ["--run", "r", "--inputs", "i", "--sizes", "1", "--full-size", "5", "--limit-s", "2", "--out", "o"]
    a = sc.parse_args(full)
    assert (a.run, a.inputs, a.sizes, a.full_size, a.limit_s, a.out) == ("r", "i", "1", 5.0, 2.0, "o")
    assert isinstance(a.full_size, float) and isinstance(a.limit_s, float)
    for i in range(0, len(full), 2):
        with pytest.raises(SystemExit) as e:
            sc.parse_args(full[:i] + full[i + 2:])
        assert e.value.code == 2
        err = capsys.readouterr().err
        assert err.startswith("usage: speed_check ") and full[i] in err
    with pytest.raises(SystemExit):
        sc.parse_args([*full[:7], "five", *full[8:]])
    capsys.readouterr()


def test_extra_split_numbers_fill():
    assert sc.split_list("a,,b") == ["a", "b"]
    assert sc.split_list(" a ") == ["a"]
    assert sc.split_list("") == []
    assert sc.numbers([]) == []
    assert sc.fill("p --in={input} {output}", {"input": "I", "output": "O"}) == ["p", "--in=I", "O"]
    assert sc.fill("p input {input}", {"input": "I"}) == ["p", "input", "I"]


# ---------- runner and readers ----------

def test_extra_run_once_child_gets_no_stdin_and_its_output_is_dropped(capfd):
    wall, mem, code = sc.run_once([sys.executable, "-c",
                                   "import sys; print('OUT_MARK'); sys.stderr.write('ERR_MARK'); "
                                   "sys.exit(len(sys.stdin.read()) + 6)"])
    assert code == 6
    seen = capfd.readouterr()
    assert "OUT_MARK" not in seen.out and "ERR_MARK" not in seen.err
    assert wall > 0 and mem > 1_000_000


def test_extra_rss_bytes_unit():
    class Usage:
        ru_maxrss = 10
    want = 10.0 if os.uname().sysname == "Darwin" else 10240.0
    got = sc.rss_bytes(Usage())
    assert got == want and isinstance(got, float)


def test_extra_output_bytes_counts_every_file(tmp_path):
    d = tmp_path / "d"
    (d / "s" / "t").mkdir(parents=True)
    (d / "a").write_bytes(bytes(1))
    (d / "b").write_bytes(bytes(2))
    (d / "s" / "c").write_bytes(bytes(4))
    (d / "s" / "t" / "e").write_bytes(bytes(8))
    assert sc.output_bytes(str(d)) == 15
    assert sc.output_bytes(str(d / "s" / "c")) == 4


def test_extra_read_steps_types(tmp_path):
    p = tmp_path / "s.parquet"
    pq.write_table(pa.table({"seconds": [3], "step": [7]}), str(p))
    got = sc.read_steps(str(p))
    assert got == {"7": 3.0}
    assert all(isinstance(k, str) and isinstance(v, float) for k, v in got.items())
    (tmp_path / "dir.parquet").mkdir()
    assert sc.read_steps(str(tmp_path / "dir.parquet")) == {}


# ---------- compute ----------

def test_extra_fit_power_exact():
    slope, at = sc.fit_power([1.0, 2.0, 4.0], [5.0, 10.0, 20.0], 8.0)
    assert math.isclose(slope, 1.0, rel_tol=1e-9) and math.isclose(at, 40.0, rel_tol=1e-9)
    slope, at = sc.fit_power([2.0, 4.0], [2.0, 16.0], 1.0)
    assert math.isclose(slope, 3.0, rel_tol=1e-9) and math.isclose(at, 0.25, rel_tol=1e-9)
    assert isinstance(slope, float) and isinstance(at, float)


def test_extra_fastest_step_rules():
    sizes = [1.0, 2.0, 4.0]
    assert sc.fastest_step(sizes, [{"a": 1.0}, {"a": 2.0}, {"a": -1.0}]) == "a"
    assert sc.fastest_step(sizes, [{"a": 1.0}, {"a": 0.0}, {}]) is None
    assert sc.fastest_step(sizes, [{"a": 4.0, "b": 1.0}, {"a": 2.0, "b": 1.0}, {"a": 1.0, "b": 1.0}]) == "b"
    assert sc.fastest_step(sizes, [{"b": 1.0, "a": 1.0}, {"b": 2.0, "a": 2.0}, {"b": 4.0, "a": 4.0}]) == "a"
    assert sc.fastest_step([1.0, 2.0], [{"a": 1.0}, {"a": 4.0}]) == "a"


def test_extra_estimate_row_exact_rows():
    runs = [sc.run_row(s, 3.0 * s * s, 5.0 * s, 1, 0) for s in (1.0, 2.0, 4.0)]
    est = sc.estimate_row(runs, [{"g": s ** 3} for s in (1.0, 2.0, 4.0)], 8.0, 192.5)
    assert set(est) == set(sc.SPEED_SCHEMA.names)
    want = {"kind": "estimate", "size": 8.0, "output_bytes": None, "exit_code": None, "limit_s": 192.5,
            "over_limit": False, "fastest_step": "g"}
    assert {k: est[k] for k in want} == want
    for k, v in (("wall_s", 192.0), ("peak_mem_bytes", 40.0), ("time_exponent", 2.0), ("mem_exponent", 1.0)):
        assert math.isclose(est[k], v, rel_tol=1e-9), k
    assert sc.estimate_row(runs, [{}] * 3, 8.0, 191.5)["over_limit"] is True
    assert sc.estimate_row(runs, [{}] * 3, 8.0, 192.0 * (1 + 1e-12))["over_limit"] is False
    failed = [*runs[:2], sc.run_row(4.0, 1.0, 1.0, 1, 3)]
    assert sc.estimate_row(failed, [{}] * 3, 8.0, 10.0) == EMPTY_EST
    assert sc.estimate_row(runs[:1], [{}], 8.0, 10.0) == EMPTY_EST
    assert sc.estimate_row([], [], 8.0, 10.0) == EMPTY_EST
    neg = [sc.run_row(s, s, s, 1, -1 if s == 2.0 else 0) for s in (1.0, 2.0, 4.0)]
    assert sc.estimate_row(neg, [{}] * 3, 8.0, 10.0) == EMPTY_EST
    two = sc.estimate_row(runs[:2], [{}, {}], 8.0, 1e9)
    assert two["wall_s"] is not None and two["over_limit"] is False


def test_extra_run_row_exact():
    assert sc.run_row(2.0, 1.5, 9.0, 11, 4) == {
        "kind": "run", "size": 2.0, "wall_s": 1.5, "peak_mem_bytes": 9.0, "output_bytes": 11, "exit_code": 4,
        "time_exponent": None, "mem_exponent": None, "limit_s": None, "over_limit": None, "fastest_step": None}


# ---------- writers ----------

def test_extra_draft_table_every_field():
    good = [sc.run_row(s, s, s, 1, 0) for s in (1.0, 2.0)]
    est = {"kind": "estimate", "over_limit": False}
    t = sc.draft_table([*good, est], ("tf", "if"), 1_000_000, 2.5)
    assert t.schema == sc.DRAFT_SCHEMA
    row = t.to_pylist()[0]
    assert {k: row[k] for k in ("tool", "tool_fp", "check", "input_fp", "pass_line", "result", "n_cases", "n_pass",
                                "n_fail", "run_s")} == {
        "tool": "speed_check", "tool_fp": "tf", "check": "speed_check", "input_fp": "if",
        "pass_line": "estimated wall_s <= limit_s", "result": "PASS", "n_cases": 2, "n_pass": 2, "n_fail": 0,
        "run_s": 2.5}
    assert int(row["started_utc"].timestamp()) == 1_000_000 == int(row["pass_line_utc"].timestamp())
    neg = [sc.run_row(1.0, 1.0, 1.0, 1, -2), sc.run_row(2.0, 1.0, 1.0, 1, 0)]
    r2 = sc.draft_table([*neg, est], ("a", "b"), 0, 0.0).to_pylist()[0]
    assert (r2["n_pass"], r2["n_fail"], r2["result"]) == (1, 1, "FAIL")


def test_extra_write_parquet_reads_back(tmp_path):
    p = tmp_path / "t.parquet"
    sc.write_parquet(pa.table({"a": [1, 2]}), str(p))
    assert pq.ParquetFile(str(p)).read().to_pylist() == [{"a": 1}, {"a": 2}]


def test_extra_find_receipt_layouts(tmp_path):
    start = tmp_path / "a" / "b"
    start.mkdir(parents=True)
    mid = tmp_path / "a" / "tools" / "receipt" / "src"
    mid.mkdir(parents=True)
    (mid / "receipt.py").write_text("")
    assert sc.find_receipt_tool([str(start)]) == str(mid / "receipt.py")
    other = tmp_path / "other"
    other.mkdir()
    assert sc.find_receipt_tool([str(other), str(start)]) == str(mid / "receipt.py") or \
        os.path.isfile(sc.find_receipt_tool([str(other), str(start)]))


def test_extra_run_receipt_uses_the_set_tool(tmp_path, monkeypatch):
    tool = tmp_path / "fake_receipt.py"
    tool.write_text("import sys\nsys.stdout.write('|'.join(sys.argv[1:]))\nsys.stderr.write('E')\nsys.exit(0)\n")
    monkeypatch.setattr(sc, "RECEIPT_TOOL", str(tool))
    done = sc.run_receipt("D", "F")
    assert (done.returncode, done.stdout, done.stderr) == (0, "D|F", "E")


# ---------- main ----------

def test_extra_main_pass_fingerprints_and_stdout(tmp_path, capsys):
    prog, paths = bench(tmp_path)
    out = tmp_path / "out"
    before = int(time.time())
    assert sc.main(argv(prog, paths, [1, 2], out)) == 0
    rc = receipt_of(out)
    run = f"{sys.executable} -B {prog} ok {{input}} {{output}}"
    key = "\x1f".join([run, *paths, "1.0", "2.0", "8.0", "1000000000.0"])
    assert rc["input_fp"] == sc.sha16(key.encode("utf-8"))
    assert rc["tool_fp"] == sc.file_sha(os.path.abspath(sc.__file__))
    assert before <= int(rc["started_utc"].timestamp()) <= int(time.time())
    assert rc["run_s"] >= 0
    rows = pq.ParquetFile(str(out / "speed.parquet")).read()
    assert rows.schema == sc.SPEED_SCHEMA
    assert [r["output_bytes"] for r in rows.to_pylist()] == [100, 200, None]
    assert os.path.isfile(out / "runs" / "01_output") and os.path.isfile(out / "runs" / "02_output")
    printed = capsys.readouterr()
    assert printed.out.strip() != "" and printed.err == ""


def test_extra_main_refusal_messages(tmp_path, capsys):
    prog, paths = bench(tmp_path)
    out = tmp_path / "o"
    assert sc.main(argv(prog, paths, [2, 1], out)) == 2
    assert capsys.readouterr().err == "REFUSED: " + GROW + "\n"
    assert sc.main(argv(prog, paths, ["a", "b"], out)) == 2
    assert capsys.readouterr().err == "REFUSED: --sizes must be numbers\n"
    assert not out.exists()
    (out / "runs").mkdir(parents=True)
    assert sc.main(argv(prog, paths, [1, 2], out)) == 3
    assert capsys.readouterr().err == f"REFUSED: OUT_DIR already holds a speed check: {out}\n"
    out2 = tmp_path / "o2"
    out2.mkdir()
    (out2 / "speed.parquet").write_bytes(b"")
    assert sc.main(argv(prog, paths, [1, 2], out2)) == 3
    assert capsys.readouterr().err == f"REFUSED: OUT_DIR already holds a speed check: {out2}\n"
    assert not (out2 / "runs").exists()


def test_extra_main_cannot_write_is_exit_3(tmp_path, capsys):
    prog, paths = bench(tmp_path)
    out = tmp_path / "o"
    out.mkdir()
    (out / "draft.parquet").write_bytes(b"x")
    assert sc.main(argv(prog, paths, [1, 2], out)) == 3
    err = capsys.readouterr().err
    assert err.startswith("REFUSED: cannot write outputs: ") and "draft.parquet" in err


def test_extra_main_receipt_failure_is_exit_3(tmp_path, monkeypatch, capsys):
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stdout.write('NOPE')\nsys.stderr.write(' boom \\n')\nsys.exit(9)\n")
    monkeypatch.setattr(sc, "RECEIPT_TOOL", str(bad))
    prog, paths = bench(tmp_path)
    assert sc.main(argv(prog, paths, [1, 2], tmp_path / "o")) == 3
    seen = capsys.readouterr()
    assert seen.err == "REFUSED: receipt tool exit 9: boom\n" and "NOPE" not in seen.out


def test_extra_main_failed_run_is_exit_1(tmp_path, capsys):
    prog, paths = bench(tmp_path)
    out = tmp_path / "o"
    assert sc.main(argv(prog, paths, [1, 2], out, mode="fail")) == 1
    rows = pq.ParquetFile(str(out / "speed.parquet")).read().to_pylist()
    assert [r["exit_code"] for r in rows] == [0, 4, None]
    assert receipt_of(out)["result"] == "FAIL"
    capsys.readouterr()
