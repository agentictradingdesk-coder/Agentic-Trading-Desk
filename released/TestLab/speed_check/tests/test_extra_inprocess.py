"""T3 extra tests: speed_check run in this process (main and its helpers), so the lines run and the planted faults
are seen. The T2 tests drive the tool only through a child process, which coverage and mutmut cannot follow.
The keeper puts src/ on the path, so the module is imported as speed_check (notebook: never src.<module>).
"""
import math
import os
import pathlib
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import speed_check as sc

PLANTED = '''
import os
import sys


def main():
    mode, inp, out = sys.argv[1:4]
    steps = sys.argv[4] if len(sys.argv) > 4 else None
    if mode == "fail2" and inp.endswith("_2.bin"):
        sys.exit(3)
    with open(out, "wb") as f:
        f.write(bytes(os.path.getsize(inp)))
    if steps is not None:
        import pyarrow as pa
        import pyarrow.parquet as pq
        n = os.path.getsize(inp) / 100.0
        pq.write_table(pa.table({"step": ["flat", "grow"], "seconds": [0.5, 0.01 * n ** 3]}), steps)


main()
'''


def bench(tmp, sizes=(1, 2, 4)):
    prog = tmp / "planted.py"
    prog.write_text(PLANTED)
    paths = []
    for s in sizes:
        p = tmp / f"in_{s}.bin"
        p.write_bytes(bytes(int(s * 100)))
        paths.append(str(p))
    return prog, paths


def argv(prog, paths, sizes, out, mode="ok", full=1000, limit=1e9, steps=False):
    tail = " {steps}" if steps else ""
    return ["--run", f"{sys.executable} -B {prog} {mode} {{input}} {{output}}{tail}", "--inputs", ",".join(paths),
            "--sizes", ",".join(str(s) for s in sizes), "--full-size", str(full), "--limit-s", str(limit),
            "--out", str(out)]


def rows_of(out):
    return pq.ParquetFile(out / sc.SPEED).read().to_pylist()


def receipt_of(out):
    found = sorted(out.rglob("receipt_*.parquet"))
    assert len(found) == 1, found
    return pq.ParquetFile(found[0]).read().to_pylist()[0]


# ---------- main, whole runs ----------

def test_main_pass_writes_rows_runs_and_receipt(tmp_path):
    prog, paths = bench(tmp_path)
    out = tmp_path / "out"
    assert sc.main(argv(prog, paths, [1, 2, 4], out)) == 0
    rows = rows_of(out)
    assert [r["kind"] for r in rows] == ["run", "run", "run", "estimate"]
    assert [r["output_bytes"] for r in rows[:3]] == [100, 200, 400]
    assert [r["exit_code"] for r in rows[:3]] == [0, 0, 0]
    assert rows[3]["size"] == 1000 and rows[3]["limit_s"] == 1e9 and rows[3]["over_limit"] is False
    assert sorted(os.listdir(out / sc.RUNS)) == ["01_output", "02_output", "03_output"]
    rc = receipt_of(out)
    assert rc["check"] == "speed_check" and rc["tool"] == "speed_check" and rc["result"] == "PASS"
    assert rc["pass_line"] == sc.PASS_LINE
    assert (rc["n_cases"], rc["n_pass"], rc["n_fail"]) == (3, 3, 0)


def test_main_over_limit_fails(tmp_path):
    prog, paths = bench(tmp_path)
    out = tmp_path / "out"
    assert sc.main(argv(prog, paths, [1, 2, 4], out, full=1e6, limit=1e-9)) == 1
    est = rows_of(out)[-1]
    assert est["over_limit"] is True
    assert receipt_of(out)["result"] == "FAIL"


def test_main_failed_run_gives_empty_estimate(tmp_path):
    prog, paths = bench(tmp_path)
    out = tmp_path / "out"
    assert sc.main(argv(prog, paths, [1, 2, 4], out, mode="fail2")) == 1
    rows = rows_of(out)
    assert [r["exit_code"] for r in rows[:3]] == [0, 3, 0]
    assert rows[3]["wall_s"] is None and rows[3]["over_limit"] is None
    rc = receipt_of(out)
    assert (rc["result"], rc["n_cases"], rc["n_pass"], rc["n_fail"]) == ("FAIL", 3, 2, 1)


def test_main_steps_name_the_fastest_growing_step(tmp_path):
    prog, paths = bench(tmp_path)
    out = tmp_path / "out"
    assert sc.main(argv(prog, paths, [1, 2, 4], out, steps=True)) == 0
    assert rows_of(out)[-1]["fastest_step"] == "grow"
    assert sorted(os.listdir(out / sc.RUNS))[:2] == ["01_output", "01_steps.parquet"]


def test_main_without_steps_placeholder_reads_no_steps(tmp_path):
    prog, paths = bench(tmp_path)
    out = tmp_path / "out"
    assert sc.main(argv(prog, paths, [1, 2, 4], out)) == 0
    assert rows_of(out)[-1]["fastest_step"] is None


@pytest.mark.parametrize("change", ["no_input", "not_growing", "zero_size", "one_input", "words", "zero_full",
                                    "zero_limit", "missing"])
def test_main_refuses_bad_arguments_with_exit_2_and_writes_nothing(tmp_path, change, capsys):
    prog, paths = bench(tmp_path)
    out = tmp_path / "out"
    sizes = [1, 2, 4]
    args = argv(prog, paths, sizes, out)
    if change == "no_input":
        args[1] = args[1].replace("{input}", "x")
    if change == "not_growing":
        args[5] = "4,2,1"
    if change == "zero_size":
        args[5] = "0,2,4"
    if change == "one_input":
        args[3], args[5] = paths[0], "1"
    if change == "words":
        args[5] = "a,b,c"
    if change == "zero_full":
        args[7] = "0"
    if change == "zero_limit":
        args[9] = "0"
    if change == "missing":
        args[3] = ",".join(paths[:2] + [str(tmp_path / "nope.bin")])
    assert sc.main(args) == 2
    assert "REFUSED: " in capsys.readouterr().err
    assert not out.exists()


def test_main_refuses_an_out_dir_that_holds_a_check(tmp_path):
    prog, paths = bench(tmp_path)
    out = tmp_path / "out"
    assert sc.main(argv(prog, paths, [1, 2, 4], out)) == 0
    assert sc.main(argv(prog, paths, [1, 2, 4], out)) == 3
    out2 = tmp_path / "out2"
    (out2 / sc.RUNS).mkdir(parents=True)
    assert sc.main(argv(prog, paths, [1, 2, 4], out2)) == 3
    assert not (out2 / sc.SPEED).exists()


# ---------- helpers, known answers ----------

def test_arg_faults_lists_each_fault():
    assert sc.arg_faults("c {input}", [], [1.0, 2.0], 1.0, 1.0)[0].startswith("give two or more")
    assert sc.arg_faults("c", [], None, 1.0, 1.0) == ["--run holds no {input}", "--sizes must be numbers"]
    assert sc.arg_faults("c {input}", ["a"], None, 1.0, 1.0) == ["--sizes must be numbers"]
    here = __file__
    assert sc.arg_faults("c {input}", [here, here], [1.0, 2.0], 1.0, 1.0) == []
    assert len(sc.arg_faults("c {input}", [here, here], [2.0, 2.0], 1.0, 1.0)) == 1
    assert len(sc.arg_faults("c {input}", [here, here], [-1.0, 2.0], 1.0, 1.0)) == 1
    assert len(sc.arg_faults("c {input}", [here, here], [1.0, 2.0], 1.0, -1.0)) == 1
    assert len(sc.arg_faults("c {input}", [here, here], [1.0, 2.0], -1.0, 1.0)) == 1
    assert len(sc.arg_faults("c {input}", [here, here, here], [1.0, 2.0], 1.0, 1.0)) == 1


def test_split_list_numbers_and_fill():
    assert sc.split_list(" a, b ,,c ") == ["a", "b", "c"]
    assert sc.numbers(["1", "2.5"]) == [1.0, 2.5]
    assert sc.numbers(["1", "x"]) is None
    assert sc.fill("p {input} -o {output} {steps}", {"input": "A", "output": "B", "steps": "C"}) == \
        ["p", "A", "-o", "B", "C"]


def test_fit_power_known_square():
    slope, at_full = sc.fit_power([1.0, 2.0, 4.0], [3.0, 12.0, 48.0], 10.0)
    assert math.isclose(slope, 2.0, rel_tol=1e-9) and math.isclose(at_full, 300.0, rel_tol=1e-9)


def test_fastest_step_picks_largest_slope_and_skips_thin_steps():
    sizes = [1.0, 2.0, 4.0]
    steps = [{"a": 1.0, "b": 1.0, "c": 0.0}, {"a": 2.0, "b": 8.0, "c": 0.0}, {"a": 4.0, "b": 64.0, "c": 5.0}]
    assert sc.fastest_step(sizes, steps) == "b"
    assert sc.fastest_step(sizes, [{"a": 1.0}, {"a": 4.0}, {"a": 2.0}]) == "a"
    assert sc.fastest_step(sizes, [{}, {}, {}]) is None
    assert sc.fastest_step(sizes, [{"c": 1.0}, {}, {}]) is None
    two = [{"x": 1.0, "y": 1.0}, {"x": 4.0, "y": 2.0}, {"x": 16.0, "y": 4.0}]
    assert sc.fastest_step(sizes, two) == "x"
    assert sc.fastest_step(sizes, [dict(reversed(list(d.items()))) for d in two]) == "x"


def run(size, wall, mem, code=0):
    return sc.run_row(size, wall, mem, 10, code)


def test_estimate_row_known_answers():
    runs = [run(1.0, 2.0, 5.0), run(2.0, 4.0, 5.0), run(4.0, 8.0, 5.0)]
    est = sc.estimate_row(runs, [{}, {}, {}], 100.0, 150.0)
    assert math.isclose(est["wall_s"], 200.0, rel_tol=1e-9) and math.isclose(est["time_exponent"], 1.0, rel_tol=1e-9)
    assert math.isclose(est["peak_mem_bytes"], 5.0, rel_tol=1e-9) and abs(est["mem_exponent"]) < 1e-9
    assert est["over_limit"] is True and est["limit_s"] == 150.0 and est["size"] == 100.0
    assert est["output_bytes"] is None and est["exit_code"] is None and est["fastest_step"] is None
    assert sc.estimate_row(runs, [{}, {}, {}], 100.0, 250.0)["over_limit"] is False
    assert sc.estimate_row(runs[:1], [{}], 100.0, 250.0)["wall_s"] is None
    assert sc.estimate_row(runs[:2], [{}, {}], 100.0, 250.0)["wall_s"] is not None
    bad = [run(1.0, 2.0, 5.0), run(2.0, 4.0, 5.0, code=1), run(4.0, 8.0, 5.0)]
    assert sc.estimate_row(bad, [{}, {}, {}], 100.0, 250.0)["over_limit"] is None


def test_run_row_columns():
    r = sc.run_row(2.0, 1.5, 7.0, 9, 0)
    assert set(r) == set(sc.SPEED_SCHEMA.names)
    assert (r["kind"], r["size"], r["wall_s"], r["peak_mem_bytes"], r["output_bytes"], r["exit_code"]) == \
        ("run", 2.0, 1.5, 7.0, 9, 0)
    assert all(r[c] is None for c in ("time_exponent", "mem_exponent", "limit_s", "over_limit", "fastest_step"))


def test_draft_table_counts_and_result():
    est_ok = {"kind": "estimate", "over_limit": False}
    runs = [run(1.0, 1.0, 1.0), run(2.0, 1.0, 1.0, code=2)]
    t = sc.draft_table([*runs, est_ok], ("t", "i"), 5, 1.5).to_pylist()[0]
    assert (t["n_cases"], t["n_pass"], t["n_fail"], t["result"]) == (2, 1, 1, "FAIL")
    assert (t["tool_fp"], t["input_fp"], t["run_s"], t["check"]) == ("t", "i", 1.5, "speed_check")
    good = [run(1.0, 1.0, 1.0), run(2.0, 1.0, 1.0)]
    assert sc.draft_table([*good, est_ok], ("t", "i"), 5, 1.5).to_pylist()[0]["result"] == "PASS"
    none = {"kind": "estimate", "over_limit": None}
    assert sc.draft_table([*good, none], ("t", "i"), 5, 1.5).to_pylist()[0]["result"] == "FAIL"
    over = {"kind": "estimate", "over_limit": True}
    assert sc.draft_table([*good, over], ("t", "i"), 5, 1.5).to_pylist()[0]["result"] == "FAIL"


def test_output_bytes_file_folder_and_missing(tmp_path):
    (tmp_path / "f").write_bytes(b"abc")
    sub = tmp_path / "d" / "e"
    sub.mkdir(parents=True)
    (tmp_path / "d" / "x").write_bytes(b"12")
    (sub / "y").write_bytes(b"12345")
    assert sc.output_bytes(str(tmp_path / "f")) == 3
    assert sc.output_bytes(str(tmp_path / "d")) == 7
    assert sc.output_bytes(str(tmp_path / "none")) == 0


def test_read_steps_reads_and_missing(tmp_path):
    p = tmp_path / "s.parquet"
    pq.write_table(pa.table({"step": ["a", "b"], "seconds": [1, 2.5], "other": [0, 0]}), p)
    assert sc.read_steps(str(p)) == {"a": 1.0, "b": 2.5}
    assert sc.read_steps(str(tmp_path / "none.parquet")) == {}


def test_run_once_exit_code_and_time():
    wall, mem, code = sc.run_once([sys.executable, "-c", "import sys, time; time.sleep(0.05); sys.exit(5)"])
    assert code == 5 and wall >= 0.05 and mem > 0


def test_time_runs_reads_steps_only_with_the_placeholder(tmp_path):
    prog, paths = bench(tmp_path)
    folder = tmp_path / "runs"
    folder.mkdir()
    rows, steps = sc.time_runs(f"{sys.executable} -B {prog} ok {{input}} {{output}} {{steps}}", paths,
                               [1.0, 2.0, 4.0], str(folder))
    assert [r["size"] for r in rows] == [1.0, 2.0, 4.0] and all(set(s) == {"flat", "grow"} for s in steps)
    folder2 = tmp_path / "runs2"
    folder2.mkdir()
    _, steps2 = sc.time_runs(f"{sys.executable} -B {prog} fail2 {{input}} {{output}} {{steps}}", paths,
                             [1.0, 2.0, 4.0], str(folder2))
    assert [bool(s) for s in steps2] == [True, False, True]


def test_sha_and_file_sha(tmp_path):
    p = tmp_path / "f"
    p.write_bytes(b"abc")
    assert sc.sha16(b"abc") == "ba7816bf8f01cfea"
    assert sc.file_sha(str(p)) == "ba7816bf8f01cfea"


def test_write_parquet_never_overwrites(tmp_path):
    t = pa.table({"a": [1]})
    p = str(tmp_path / "t.parquet")
    sc.write_parquet(t, p)
    with pytest.raises(FileExistsError):
        sc.write_parquet(t, p)


def test_ancestors_and_find_receipt_tool(tmp_path):
    deep = tmp_path / "a" / "b"
    deep.mkdir(parents=True)
    found = sc.ancestors(str(deep))
    assert found[0] == str(deep) and found[1] == str(tmp_path / "a") and found[-1] == os.path.dirname(found[-1])
    near = tmp_path / "a" / "testlab" / "tools" / "receipt" / "src"
    near.mkdir(parents=True)
    (near / "receipt.py").write_text("")
    far = tmp_path / "tools" / "receipt" / "src"
    far.mkdir(parents=True)
    (far / "receipt.py").write_text("")
    assert sc.find_receipt_tool([str(deep)]) == str(near / "receipt.py")
    flat = tmp_path / "a" / "b" / "receipt" / "src"
    flat.mkdir(parents=True)
    (flat / "receipt.py").write_text("")
    assert sc.find_receipt_tool([str(deep)]) == str(flat / "receipt.py")
    lone = pathlib.Path(os.path.abspath(os.sep))
    first = sc.find_receipt_tool([str(lone / "no_such_folder_x")])
    assert first == os.path.join(str(lone / "no_such_folder_x"), *sc.RECEIPT_PARTS) or os.path.isfile(first)


def test_refuse_writes_reason(capsys):
    assert sc.refuse(7, ["one", "two"]) == 7
    assert capsys.readouterr().err == "REFUSED: one; two\n"


def test_parse_args_types():
    a = sc.parse_args(["--run", "r", "--inputs", "i", "--sizes", "1", "--full-size", "5", "--limit-s", "2",
                       "--out", "o"])
    assert (a.run, a.full_size, a.limit_s, a.out) == ("r", 5.0, 2.0, "o")
