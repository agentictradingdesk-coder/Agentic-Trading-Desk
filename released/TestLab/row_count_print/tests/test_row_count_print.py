"""Tests of row_count_print, written before its code from ASK.md, SCOPE.md, ARCHITECTURE.md and answers.toml.

The tool is driven in-process through main(argv), the entry named in ARCHITECTURE 6.1 L5, and a few times as its one
command. Every expected line is worked here by hand or by a collections.Counter recount, never taken from the tool.
"""
import collections
import contextlib
import importlib
import io
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

# The ask's own files (ASK.md, Examples) and the released tool (ASK.md, Reuses).
PLANTED = "${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/requests/row_count_print/planted/PLANTED_MINUTES.parquet"
EMPTY = "${HOME_DIR}/dev/AI_Trading_Team/ops/scribe/requests/row_count_print/planted/PLANTED_EMPTY.parquet"
V1_0 = "${HOME_DIR}/volat_release/TestLab/row_count/ROW_COUNT_V1_0/src/row_count.py"
LAB = "${HOME_DIR}/dev/AI_Trading_Team"  # ARCHITECTURE 19: --out is run from the lab's root
# The real_sample store (the card).
REAL = "${HOME_DIR}/dev/AI_Trading_Team/testlab/TOOLS_INDEX.parquet"

SETTINGS = settings(max_examples=40, deadline=None, suppress_health_check=[HealthCheck.too_slow])
CLOCK_FIELDS = {"pass_line_utc", "started_utc", "run_s", "written_utc"}  # these differ between any two runs


# ---------- helpers ----------

def tool():
    return importlib.import_module("row_count_print")


def run(*argv):
    """main(argv) in this process: exit code, stdout, stderr."""
    module = tool()
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main([str(a) for a in argv])
        except SystemExit as stop:
            code = stop.code
    return (0 if code is None else code), out.getvalue(), err.getvalue()


def show(table, column):
    return run("--table", table, "--column", column, "--print")


def command(argv, cwd):
    """The one command as its own process. MUTANT_UNDER_TEST is emptied: a child process tests the code as written."""
    path = Path(str(tool().__file__)).resolve()
    env = dict(os.environ, MUTANT_UNDER_TEST="")
    return subprocess.run([sys.executable, "-B", str(path), *[str(a) for a in argv]], cwd=str(cwd), env=env,
                          capture_output=True, check=False)


def write(folder, columns, name="table.parquet"):
    path = Path(folder) / name
    pq.write_table(pa.table(columns), str(path))
    return path


def lines(text):
    """Split on the line feed only, so a stray carriage return inside a line is seen."""
    found = text.split("\n")
    return found[:-1] if found[-1] == "" else found


def clean(value):
    """decisions: a value that holds a tab or a line break, each is printed as one space."""
    return str(value).replace("\t", " ").replace("\n", " ").replace("\r", " ")


def recount(values):
    """The separate recount: Counter, sorted by value, then NULL (decisions: a missing value), then TOTAL."""
    found = collections.Counter(values)
    want = [f"{clean(k)}\t{found[k]}" for k in sorted(k for k in found if k is not None)]
    if None in found:
        want.append(f"NULL\t{found[None]}")
    return [*want, f"TOTAL\t{len(values)}"]


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def out_folder(tmp_path, name):
    folder = tmp_path / name
    folder.mkdir()
    return folder


def receipt_row(folder):
    found = [p for p in folder.glob("receipt_*.parquet") if p.name != "receipt_draft.parquet"]
    assert len(found) == 1, found
    rows = read_all(found[0]).to_pylist()
    assert len(rows) == 1
    return {k: v for k, v in rows[0].items() if k not in CLOCK_FIELDS}


def run_v1_0(table, column, folder):
    done = subprocess.run([sys.executable, "-B", V1_0, "--table", str(table), "--column", column, "--out", str(folder)],
                          cwd=LAB, capture_output=True, check=False)
    assert done.returncode == 0, done.stderr


def same_files_as_v1_0(mine, released):
    assert read_all(mine / "counts.parquet").equals(read_all(released / "counts.parquet"))
    assert receipt_row(mine) == receipt_row(released)
    assert len(os.listdir(mine)) == len(os.listdir(released))


# ---------- known answers ----------

def test_known_example_1_coin():
    code, out, _ = show(PLANTED, "coin")
    assert code == 0
    assert lines(out) == ["HYPE\t4", "SOL\t4", "ZEC\t1", "NULL\t1", "TOTAL\t10"]


def test_known_example_2_judged():
    code, out, _ = show(PLANTED, "judged")
    assert code == 0
    assert lines(out) == ["NOT_JUDGED:NO_CUTS\t3", "OK\t7", "TOTAL\t10"]


def test_known_example_2_empty_table():
    for column in ("coin", "judged"):
        code, out, _ = show(EMPTY, column)
        assert code == 0
        assert lines(out) == ["TOTAL\t0"]


def test_known_one_command(tmp_path):
    """The one command, from any folder (design step 5: any member may run it)."""
    done = command(["--table", PLANTED, "--column", "coin", "--print"], tmp_path)
    assert done.returncode == 0, done.stderr
    assert lines(done.stdout.decode("utf-8")) == ["HYPE\t4", "SOL\t4", "ZEC\t1", "NULL\t1", "TOTAL\t10"]
    # pyarrow's own log lines (proof/pyarrow_import_writes_stderr.py) are not the tool's words; any other line fails.
    words = lines(done.stderr.decode("utf-8", "replace"))
    assert [ln for ln in words if "arrow/cpp/src/arrow/util/cpu_info.cc" not in ln] == []
    refused = command(["--table", PLANTED, "--column", "nosuchcolumn", "--print"], tmp_path)
    assert refused.returncode == 2
    assert refused.stdout == b""
    assert os.listdir(tmp_path) == []


def test_known_numbers_sort_as_numbers(tmp_path):
    """V1_0 sorts by the stored value: 9 before 10, negatives first, the missing one last."""
    table = write(tmp_path, {"n": pa.array([10, 9, None, -3, 9], pa.int64())})
    code, out, _ = show(table, "n")
    assert code == 0
    assert lines(out) == ["-3\t1", "9\t2", "10\t1", "NULL\t1", "TOTAL\t5"]


def test_known_all_missing(tmp_path):
    table = write(tmp_path, {"s": pa.array([None, None, None], pa.string())})
    code, out, _ = show(table, "s")
    assert code == 0
    assert lines(out) == ["NULL\t3", "TOTAL\t3"]


def test_known_tab_and_breaks_become_one_space(tmp_path):
    """decisions: a value that holds a tab or a line break, the tab or break is printed as one space."""
    table = write(tmp_path, {"s": pa.array(["a\tb", "c\nd", "c\nd", "e\rf"], pa.string())})
    code, out, _ = show(table, "s")
    assert code == 0
    assert lines(out) == ["a b\t1", "c d\t2", "e f\t1", "TOTAL\t4"]


def test_known_any_column_type(tmp_path):
    """Any column: one line per value with its count, for types whose text the ask does not fix (only counts checked)."""
    columns = {
        "f": pa.array([0.5, 2.25, 0.5, None], pa.float64()),
        "b": pa.array([False, True, False, None], pa.bool_()),
        "t": pa.array([1, 2, 1, None], pa.timestamp("ms", tz="UTC")),
        "i": pa.array([-1, 1, -1, None], pa.int8()),
    }
    table = write(tmp_path, columns)
    for name in columns:
        code, out, _ = show(table, name)
        assert code == 0, name
        assert [ln.split("\t")[1] for ln in lines(out)] == ["2", "1", "1", "4"], name
        assert [ln.split("\t")[0] for ln in lines(out)][2:] == ["NULL", "TOTAL"], name


def test_known_out_alone_leaves_v1_0_files(tmp_path, monkeypatch):
    """decisions: when a file is written, only when --out is given; then exactly V1_0's files, and no counts printed."""
    monkeypatch.chdir(LAB)
    mine, released = out_folder(tmp_path, "mine"), out_folder(tmp_path, "released")
    code, out, err = run("--table", PLANTED, "--column", "coin", "--out", mine)
    assert code == 0, err
    run_v1_0(PLANTED, "coin", released)
    same_files_as_v1_0(mine, released)
    assert not [ln for ln in lines(out) if "\t" in ln]


def test_known_print_and_out_both_happen(tmp_path, monkeypatch):
    """decisions: --print and --out given together, both happen. TOTAL is the last line (ARCHITECTURE 6.2)."""
    monkeypatch.chdir(LAB)
    mine, released = out_folder(tmp_path, "mine"), out_folder(tmp_path, "released")
    code, out, err = run("--table", PLANTED, "--column", "judged", "--print", "--out", mine)
    assert code == 0, err
    run_v1_0(PLANTED, "judged", released)
    same_files_as_v1_0(mine, released)
    assert lines(out)[-3:] == ["NOT_JUDGED:NO_CUTS\t3", "OK\t7", "TOTAL\t10"]
    assert len([ln for ln in lines(out) if "\t" in ln]) == 3


def doctored(monkeypatch, change):
    """Let the tool load the released row_count, then change that loaded copy (ARCHITECTURE 6.2 load_row_count)."""
    module = tool()
    load = module.load_row_count

    def load_and_change(*args, **kwargs):
        released = load(*args, **kwargs)
        change(released)
        return released

    monkeypatch.setattr(module, "load_row_count", load_and_change)


def test_known_count_and_order_come_from_v1_0(tmp_path, monkeypatch):
    """decisions: where the count and the sort come from. V1_0's count is swapped for a false one: it is what shows."""
    table = write(tmp_path, {"x": pa.array(["a", "b", "b"], pa.string())})
    false_counts = pa.table({"x": pa.array(["q", "p"], pa.string()), "n_rows": pa.array([77, 5], pa.int64())})

    def change(released):
        released.count_values = lambda *args, **kwargs: false_counts

    doctored(monkeypatch, change)
    code, out, _ = show(table, "x")
    assert code == 0
    assert lines(out) == ["q\t77", "p\t5", "TOTAL\t3"]


def test_known_refusal_comes_from_v1_0(tmp_path, monkeypatch):
    """decisions: where the refusal comes from. V1_0's reader is made to refuse: its words are the message."""
    table = write(tmp_path, {"x": pa.array(["a"], pa.string())})

    def change(released):
        def refuse_always(*args, **kwargs):
            raise released.Refused("planted reason")
        released.load_column = refuse_always

    doctored(monkeypatch, change)
    code, out, err = show(table, "x")
    assert code == 2
    assert out == ""
    assert err == "REFUSED: planted reason\n"


# ---------- planted wrong inputs ----------

def test_planted_example_3_missing_column():
    code, out, err = show(PLANTED, "nosuchcolumn")
    assert code == 2
    assert out == ""
    assert err == "REFUSED: --column nosuchcolumn is not a column of the table\n"  # V1_0's own message


def test_planted_missing_column_of_empty_table():
    code, out, err = show(EMPTY, "nosuchcolumn")
    assert code == 2
    assert out == ""
    assert "nosuchcolumn" in err


def test_planted_missing_column_with_out_writes_nothing(tmp_path):
    folder = out_folder(tmp_path, "out")
    for extra in ([], ["--print"]):
        code, out, err = run("--table", PLANTED, "--column", "nosuchcolumn", "--out", folder, *extra)
        assert code == 2
        assert out == ""
        assert err.count("nosuchcolumn") == 1
        assert os.listdir(folder) == []


def test_planted_neither_print_nor_out(tmp_path):
    """decisions: neither --print nor --out given, refused, exit 2; before the table is read, so an absent one too."""
    for table in (PLANTED, tmp_path / "absent.parquet"):
        code, out, err = run("--table", table, "--column", "coin")
        assert code == 2
        assert out == ""
        assert "--print" in err and "--out" in err


def test_planted_required_arguments_missing():
    for argv in (["--column", "coin", "--print"], ["--table", PLANTED, "--print"], []):
        code, out, err = run(*argv)
        assert code == 2
        assert out == ""
        assert err != ""


def test_planted_table_that_cannot_be_read(tmp_path):
    text = tmp_path / "text.parquet"
    text.write_bytes(b"coin\nSOL\n")
    for table in (text, tmp_path / "absent.parquet"):
        code, out, err = show(table, "coin")
        assert code == 2
        assert out == ""
        assert err.startswith("REFUSED: ")


def test_planted_out_is_not_a_folder(tmp_path):
    """ARCHITECTURE 6.5: V1_0's exit ends the run, nothing is printed after it."""
    code, out, err = run("--table", PLANTED, "--column", "coin", "--print", "--out", tmp_path / "absent")
    assert code == 2
    assert out == ""
    assert err.startswith("REFUSED: ")
    assert os.listdir(tmp_path) == []


def test_planted_out_already_taken(tmp_path):
    """ARCHITECTURE 6.5: V1_0's exit 3 is the exit, the old file stays, no counts are printed."""
    old = tmp_path / "counts.parquet"
    old.write_bytes(b"keep me")
    code, out, err = run("--table", PLANTED, "--column", "coin", "--print", "--out", tmp_path)
    assert code == 3
    assert out == ""
    assert err.startswith("REFUSED: ")
    assert old.read_bytes() == b"keep me"
    assert os.listdir(tmp_path) == ["counts.parquet"]


def test_planted_print_alone_writes_no_file_and_keeps_the_input(tmp_path, monkeypatch):
    home = out_folder(tmp_path, "cwd")
    table = write(tmp_path, {"x": pa.array(["a", None, "a"], pa.string())})
    before = table.read_bytes()
    stamp = table.stat().st_mtime_ns
    monkeypatch.chdir(home)
    code, _, _ = show(table, "x")
    assert code == 0
    assert os.listdir(home) == []
    assert sorted(os.listdir(tmp_path)) == ["cwd", "table.parquet"]
    assert table.read_bytes() == before
    assert table.stat().st_mtime_ns == stamp


# ---------- recount by separate code ----------

def test_recount_random_strings(tmp_path):
    rng = random.Random(20261210)
    values = [rng.choice(["SOL", "HYPE", "ZEC", "btc", "NOT_JUDGED:NO_CUTS", "", "é", None]) for _ in range(3000)]
    table = write(tmp_path, {"v": pa.array(values, pa.string()), "other": pa.array(range(3000), pa.int64())})
    code, out, _ = show(table, "v")
    assert code == 0
    assert lines(out) == recount(values)


def test_recount_random_seconds(tmp_path):
    """int64 unix seconds, as the lab stores its clock: printed as stored."""
    rng = random.Random(7)
    values = [1767225600 + 60 * rng.randrange(60) for _ in range(500)]
    table = write(tmp_path, {"ts": pa.array(values, pa.int64())})
    code, out, _ = show(table, "ts")
    assert code == 0
    assert lines(out) == recount(values)


# ---------- properties (hypothesis) ----------

WORDS = st.lists(st.one_of(st.none(), st.text(alphabet="abZ é\t\n", max_size=4)), max_size=60)
NUMBERS = st.lists(st.one_of(st.none(), st.integers(min_value=-120, max_value=120)), max_size=60)
NAMES = st.text(alphabet="abcxyz_", min_size=1, max_size=8).filter(lambda s: s != "n_rows")


@SETTINGS
@given(WORDS, NAMES)
def test_property_any_text_column_equals_recount(values, name):
    with tempfile.TemporaryDirectory() as tmp:
        table = write(tmp, {name: pa.array(values, pa.string())})
        code, out, _ = show(table, name)
    assert code == 0
    assert lines(out) == recount(values)


@SETTINGS
@given(NUMBERS, st.randoms(use_true_random=False))
def test_property_shuffled_rows_give_the_same_print(values, rnd):
    """chance_line N/A: shuffled input must give the same print. The input's bytes never change."""
    shuffled = list(values)
    rnd.shuffle(shuffled)
    with tempfile.TemporaryDirectory() as tmp:
        first = write(tmp, {"v": pa.array(values, pa.int8())})
        second = write(tmp, {"v": pa.array(shuffled, pa.int8())}, "shuffled.parquet")
        before = first.read_bytes()
        one, two, again = show(first, "v"), show(second, "v"), show(first, "v")
        assert first.read_bytes() == before
    assert one[0] == 0
    assert lines(one[1]) == recount(values)
    assert one == two == again


# ---------- the real store ----------

def test_real_tools_index_every_plain_column():
    """The real_sample store, read where it lives: every text and whole-number column equals a separate recount."""
    tool()
    pf = pq.ParquetFile(REAL)
    kinds = (pa.types.is_string, pa.types.is_large_string, pa.types.is_integer)
    names = [f.name for f in pf.schema_arrow if f.name != "n_rows" and any(kind(f.type) for kind in kinds)]
    assert names
    stored = pf.read(columns=names)
    assert stored.num_rows > 0
    for name in names:
        code, out, _ = show(REAL, name)
        assert code == 0, name
        assert lines(out) == recount(stored.column(name).to_pylist()), name


# ---------- speed ----------

def test_speed_one_call_within_1_s(tmp_path):
    """decisions: the speed limit, 1 s a call, on one hour: hundreds of rows. The best of 3 calls, so that another
    program's load on the machine is not timed as the tool's."""
    values = [("SOL", "HYPE", "ZEC")[i % 3] for i in range(900)]
    table = write(tmp_path, {"coin": pa.array(values, pa.string())})
    took = []
    for _ in range(3):
        start = time.perf_counter()
        done = command(["--table", table, "--column", "coin", "--print"], tmp_path)
        took.append(time.perf_counter() - start)
        assert done.returncode == 0, done.stderr
        assert lines(done.stdout.decode("utf-8")) == ["HYPE\t300", "SOL\t300", "ZEC\t300", "TOTAL\t900"]
    assert min(took) <= 1.0, took
