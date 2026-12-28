"""T2 tests of planted_errors, from its contract (answers.toml, decisions.toml, ARCHITECTURE.md), written before code.

The tool runs in this process through its one command (runpy of src/planted_errors.py as __main__), so lines run and
planted faults are measured. Fake checks are small scripts this file writes: they name no key, name given keys, fail,
write garbage, or save the copy they were given and what they could see.
Every specific rule below names its source: decisions (decisions.toml, by its "what", each with its ask line) and ask
(the ask's words). The plant lists the tests build are caller inputs (ask: a list of plants: kind, how many, which
columns), not rules: the tests pick them, and each assertion rests on the decision named beside it.
"""
import datetime
import importlib.util
import runpy
import sys
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 1, 5, tzinfo=UTC)
KINDS = ("wrong_value", "missing_value", "duplicated_row", "removed_row", "time_out_of_order", "jump", "extra_event")
VALUE_KINDS = ("wrong_value", "missing_value", "jump")
# decisions (receipt result and pass line): pass_line = 'every plant caught and no false alarm'; its ask source:
# "A check is trusted only when it catches wrong input it was not told about", so one miss or false alarm is FAIL.
PASS_LINE = "every plant caught and no false alarm"
# ask: a list of plants (kind, how many, which columns); decisions (jump plant and its size): the size from the caller.
PLANTS_SCHEMA = pa.schema([("kind", pa.string()), ("n", pa.int64()), ("columns", pa.string()),
                           ("size", pa.float64())])

FAKE_CHECK = '''
import os
import shutil
import sys

import pyarrow as pa
import pyarrow.parquet as pq

mode, spec, src, dst = sys.argv[1:5]
keys = sys.argv[5].split(",")
with pq.ParquetFile(src) as pf:
    copy = pf.read()
if mode == "fail":
    sys.exit(5)
if mode == "garbage":
    with open(dst, "wb") as fh:
        fh.write(b"not parquet")
    sys.exit(0)
if mode == "keys":
    with pq.ParquetFile(spec) as pf:
        found = pf.read().select(keys)
    pq.write_table(found.cast(copy.select(keys).schema), dst)
    sys.exit(0)
if mode == "spy":
    shutil.copyfile(src, os.path.join(spec, "seen_copy.parquet"))
    here = os.path.dirname(os.path.abspath(src))
    seen, has_kind = [], []
    for name in sorted(os.listdir(here)):
        path = os.path.join(here, name)
        cols = []
        if os.path.isfile(path) and path != os.path.abspath(src):
            try:
                cols = pq.ParquetFile(path).schema_arrow.names
            except (OSError, pa.ArrowException):
                cols = []
        seen.append(name)
        has_kind.append("kind" in cols)
    out_plants = os.path.exists(os.path.join(spec, "out", "plants.parquet"))
    pq.write_table(pa.table({"name": seen, "has_kind": has_kind, "out_plants": [out_plants] * len(seen)}),
                   os.path.join(spec, "seen.parquet"))
pq.write_table(copy.select(keys).slice(0, 0), dst)
'''


# ---------- helpers ----------

def read(path):
    with pq.ParquetFile(path) as pf:
        return pf.read()


def run_tool(argv):
    """The tool's one command, run in this process; returns its exit code."""
    spec = importlib.util.find_spec("planted_errors")
    if spec is None or spec.origin is None:
        pytest.fail("no code: src/planted_errors.py not found")
    old = sys.argv
    sys.argv = ["planted_errors.py", *argv]
    try:
        runpy.run_path(spec.origin, run_name="__main__")
    except SystemExit as stop:
        return 0 if stop.code is None else int(stop.code)
    finally:
        sys.argv = old
    return 0


def make_table(n=20):
    ids = list(range(n))
    return pa.table({
        "id": pa.array(ids, pa.int64()),
        "t": pa.array([T0 + datetime.timedelta(minutes=i) for i in ids], pa.timestamp("us", tz="UTC")),
        "price": pa.array([100.0 + 1.5 * i for i in ids], pa.float64()),
        "size": pa.array([10 * i for i in ids], pa.int64()),
        "note": pa.array([f"n{i}" for i in ids], pa.string()),
    })


def plants_table(entries):
    rows = [{"kind": k, "n": n, "columns": c, "size": s} for k, n, c, s in entries]
    return pa.Table.from_pylist(rows, schema=PLANTS_SCHEMA)


class Lab:
    """One run's files in a temp folder: the table, the plant list, the fake check and OUT_DIR."""

    def __init__(self, tmp, table=None, key="id,t"):
        self.tmp = tmp
        self.key = key
        self.input = tmp / "in.parquet"
        pq.write_table(make_table() if table is None else table, self.input)
        self.plants = tmp / "plants_in.parquet"
        self.check_py = tmp / "fake_check.py"
        self.check_py.write_text(FAKE_CHECK)
        self.out = tmp / "out"
        self.out.mkdir()

    def check(self, mode, spec="-"):
        return f"{sys.executable} -B {self.check_py} {mode} {spec} {{input}} {{output}} {self.key}"

    def argv(self, entries, mode="none", spec="-", seed=7, out=None, time_col="t", check=None):
        pq.write_table(plants_table(entries), self.plants)
        args = ["--check", check if check is not None else self.check(mode, spec), "--input", str(self.input),
                "--plants", str(self.plants), "--seed", str(seed), "--key", self.key,
                "--out", str(out or self.out)]
        if time_col is not None:
            args += ["--time", time_col]
        return args

    def run(self, entries, **kw):
        return run_tool(self.argv(entries, **kw))

    def results(self, out=None):
        return read((out or self.out) / "results.parquet").to_pylist()

    def kinds(self, out=None):
        return read((out or self.out) / "kinds.parquet").to_pylist()

    def planted(self, out=None):
        return read((out or self.out) / "plants.parquet").to_pylist()

    def receipt(self, out=None):
        found = [p for p in sorted((out or self.out).rglob("*.parquet"))
                 if "written_utc" in pq.ParquetFile(p).schema_arrow.names]
        assert len(found) == 1, found
        return read(found[0]).to_pylist()[0]


def key_of(row, key="id,t"):
    return tuple(row[k] for k in key.split(","))


def recount(plant_rows, finding_keys, key="id,t"):
    """Separate recount (R9): per kind caught and missed, false alarms, from the plants and the findings."""
    plant_keys = {key_of(p, key) for p in plant_rows}
    per = {}
    for p in plant_rows:
        c = per.setdefault(p["kind"], {"caught": 0, "missed": 0, "false_alarms": 0})
        c["caught" if key_of(p, key) in finding_keys else "missed"] += 1
    false = sorted(k for k in set(finding_keys) if k not in plant_keys)
    return per, false


def replay(lab, entries, extra=(), seed=7):
    """Run once naming nothing, then again with the same seed naming every planted key plus extra keys."""
    first = lab.tmp / "first"
    first.mkdir()
    assert lab.run(entries, out=first, seed=seed) == 0
    planted = lab.planted(first)
    names = lab.key.split(",")
    rows = [{k: p[k] for k in names} for p in planted] + [dict(zip(names, e)) for e in extra]
    spec = lab.tmp / "keys.parquet"
    pq.write_table(pa.Table.from_pylist(rows, schema=read(lab.input).select(names).schema), spec)
    assert lab.run(entries, mode="keys", spec=spec, seed=seed) == 0
    return planted


def spy(lab, entries, seed=7):
    """Run with the spying check; returns (original rows, the copy the check saw, plants.parquet rows)."""
    assert lab.run(entries, mode="spy", spec=lab.tmp, seed=seed) == 0
    return read(lab.input).to_pylist(), read(lab.tmp / "seen_copy.parquet").to_pylist(), lab.planted()


# ---------- known answers: each kind does what decisions.toml says (F2, F3, F5, F6) ----------

def fake_check_then_tool(tmp_path):
    """The fake check itself first (none, keys, fail, garbage, spy), then the tool on it."""
    import subprocess
    lab = Lab(tmp_path)
    spec = tmp_path / "keys.parquet"
    pq.write_table(read(lab.input).select(["id", "t"]).slice(3, 2), spec)
    for mode, want_code in (("none", 0), ("keys", 0), ("fail", 5), ("garbage", 0), ("spy", 0)):
        dst = tmp_path / f"f_{mode}.parquet"
        arg = str(tmp_path) if mode == "spy" else str(spec)
        cmd = [sys.executable, "-B", str(lab.check_py), mode, arg, str(lab.input), str(dst), lab.key]
        assert subprocess.run(cmd, check=False, capture_output=True).returncode == want_code, mode
    assert read(tmp_path / "f_none.parquet").num_rows == 0
    assert read(tmp_path / "f_none.parquet").schema.names == ["id", "t"]
    assert read(tmp_path / "f_keys.parquet").to_pylist() == read(spec).to_pylist()
    assert not (tmp_path / "f_fail.parquet").exists()
    assert (tmp_path / "f_garbage.parquet").read_bytes() == b"not parquet"
    assert read(tmp_path / "seen_copy.parquet").to_pylist() == read(lab.input).to_pylist()
    assert "in.parquet" in read(tmp_path / "seen.parquet").column("name").to_pylist()
    assert lab.run([("removed_row", 1, "", None)]) == 0
    assert len(lab.results()) == 1

# decisions (wrong_value plant): a cell of a listed column set to another row's value of that column
def test_known_wrong_value_changes_one_cell_to_another_rows_value(tmp_path):
    lab = Lab(tmp_path)
    orig, copy, planted = spy(lab, [("wrong_value", 1, "price", None)])
    assert len(planted) == 1 and planted[0]["kind"] == "wrong_value" and planted[0]["column"] == "price"
    assert len(copy) == len(orig)
    diffs = [(a, b) for a, b in zip(orig, copy) if a != b]
    assert len(diffs) == 1
    a, b = diffs[0]
    assert key_of(a) == key_of(planted[0]) == key_of(b)
    assert {k for k in a if a[k] != b[k]} == {"price"}
    assert b["price"] in {r["price"] for r in orig} - {a["price"]}


# decisions (missing_value plant): a cell of a listed column set to null
def test_known_missing_value_sets_one_cell_null(tmp_path):
    lab = Lab(tmp_path)
    orig, copy, planted = spy(lab, [("missing_value", 1, "note", None)])
    diffs = [(a, b) for a, b in zip(orig, copy) if a != b]
    assert len(copy) == len(orig) and len(diffs) == 1
    a, b = diffs[0]
    assert key_of(b) == key_of(planted[0]) and planted[0]["column"] == "note"
    assert b["note"] is None and {k for k in a if a[k] != b[k]} == {"note"}


# decisions (jump plant and its size): the caller's size added to a cell of a listed numeric column
def test_known_jump_adds_the_given_size(tmp_path):
    lab = Lab(tmp_path)
    orig, copy, planted = spy(lab, [("jump", 1, "price", 1000.0)])
    diffs = [(a, b) for a, b in zip(orig, copy) if a != b]
    assert len(copy) == len(orig) and len(diffs) == 1
    a, b = diffs[0]
    assert key_of(b) == key_of(planted[0]) and planted[0]["column"] == "price"
    assert b["price"] == a["price"] + 1000.0 and {k for k in a if a[k] != b[k]} == {"price"}


# decisions (duplicated_row plant): the row written again right after itself
def test_known_duplicated_row_written_again_right_after_itself(tmp_path):
    lab = Lab(tmp_path)
    orig, copy, planted = spy(lab, [("duplicated_row", 1, "", None)])
    assert len(copy) == len(orig) + 1 and planted[0]["column"] == ""
    i = next(j for j, r in enumerate(copy) if key_of(r) == key_of(planted[0]))
    assert copy[i] == copy[i + 1]
    assert copy[:i + 1] + copy[i + 2:] == orig


# decisions (removed_row plant): the row left out, its input key the plant key
def test_known_removed_row_left_out_with_its_input_key(tmp_path):
    lab = Lab(tmp_path)
    orig, copy, planted = spy(lab, [("removed_row", 1, "", None)])
    assert len(copy) == len(orig) - 1
    gone = [r for r in orig if r not in copy]
    assert len(gone) == 1 and key_of(gone[0]) == key_of(planted[0])
    assert [r for r in orig if r != gone[0]] == copy


# decisions (time_out_of_order plant): swapped with the next row, only where that row has a later --time
def test_known_time_out_of_order_swaps_with_the_next_later_row(tmp_path):
    lab = Lab(tmp_path)
    orig, copy, planted = spy(lab, [("time_out_of_order", 1, "", None)])
    assert len(copy) == len(orig) and sorted(copy, key=lambda r: r["id"]) == orig
    i = next(j for j, r in enumerate(orig) if key_of(r) == key_of(planted[0]))
    assert copy[i] == orig[i + 1] and copy[i + 1] == orig[i]
    assert copy[i]["t"] > copy[i + 1]["t"]
    assert all(a == b for j, (a, b) in enumerate(zip(orig, copy)) if j not in (i, i + 1))


# decisions (extra_event plant): a copy of the row at the midpoint time, written right after it
def test_known_extra_event_new_row_at_the_midpoint_time(tmp_path):
    lab = Lab(tmp_path)
    orig, copy, planted = spy(lab, [("extra_event", 1, "", None)])
    assert len(copy) == len(orig) + 1
    i = next(j for j, r in enumerate(copy) if key_of(r) == key_of(planted[0]))
    new, before = copy[i], copy[i - 1]
    assert before in orig and new not in orig
    nxt = orig[orig.index(before) + 1]
    assert new["t"] == before["t"] + (nxt["t"] - before["t"]) / 2
    assert {k: v for k, v in new.items() if k != "t"} == {k: v for k, v in before.items() if k != "t"}
    assert copy[:i] + copy[i + 1:] == orig


# ask: plants the errors in a copy, records them in its own file the check never sees
def test_known_input_never_changed_and_check_never_sees_plants(tmp_path):
    lab = Lab(tmp_path)
    before = lab.input.read_bytes()
    spy(lab, [("wrong_value", 2, "price,size", None), ("removed_row", 1, "", None)])
    assert lab.input.read_bytes() == before
    seen = read(lab.tmp / "seen.parquet").to_pylist()
    assert seen and not any(r["out_plants"] for r in seen)
    assert not any(r["has_kind"] for r in seen)
    assert (lab.out / "plants.parquet").exists()


# decisions (when a finding matches a plant; receipt counts; receipt result and pass line; order of the output rows)
def test_known_every_plant_caught_gives_pass(tmp_path):
    lab = Lab(tmp_path)
    entries = [(k, 1, "price" if k in VALUE_KINDS else "", 5.0 if k == "jump" else None) for k in KINDS]
    planted = replay(lab, entries)
    assert len(planted) == 7 and [p["kind"] for p in planted] == list(KINDS)
    res = lab.results()
    assert [r["outcome"] for r in res] == ["caught"] * 7
    assert [r["kind"] for r in res] == list(KINDS)
    assert [key_of(r) for r in res] == [key_of(p) for p in planted]
    kinds = lab.kinds()
    assert [k["kind"] for k in kinds] == [*KINDS, ""]
    assert all((k["caught"], k["missed"], k["false_alarms"]) == (1, 0, 0) for k in kinds[:7])
    assert (kinds[7]["caught"], kinds[7]["missed"], kinds[7]["false_alarms"]) == (0, 0, 0)
    rec = lab.receipt()
    assert (rec["result"], rec["n_cases"], rec["n_pass"], rec["n_fail"]) == ("PASS", 7, 7, 0)
    assert rec["check"] == "planted_errors" and rec["tool"] == "planted_errors"
    assert rec["pass_line"] == PASS_LINE


# decisions (the kind of a false alarm; receipt counts; receipt result and pass line)
def test_known_extra_key_is_one_false_alarm(tmp_path):
    lab = Lab(tmp_path)
    ghost = (999, T0 + datetime.timedelta(days=9))
    planted = replay(lab, [("missing_value", 2, "size", None)], extra=[ghost])
    res = lab.results()
    assert [r["outcome"] for r in res] == ["caught", "caught", "false_alarm"]
    assert res[2]["kind"] == "" and res[2]["column"] == "" and key_of(res[2]) == ghost
    assert len(planted) == 2
    kinds = lab.kinds()
    assert kinds == [{"kind": "missing_value", "caught": 2, "missed": 0, "false_alarms": 0},
                     {"kind": "", "caught": 0, "missed": 0, "false_alarms": 1}]
    rec = lab.receipt()
    assert (rec["result"], rec["n_cases"], rec["n_pass"], rec["n_fail"]) == ("FAIL", 3, 2, 1)


# decisions (when a finding matches a plant): with no finding, every plant is missed
def test_known_check_naming_nothing_misses_every_plant(tmp_path):
    lab = Lab(tmp_path)
    assert lab.run([("jump", 2, "price", 3.0), ("duplicated_row", 1, "", None)]) == 0
    res = lab.results()
    assert [(r["kind"], r["outcome"]) for r in res] == [("jump", "missed")] * 2 + [("duplicated_row", "missed")]
    assert [r["column"] for r in res] == ["price", "price", ""]
    rec = lab.receipt()
    assert (rec["result"], rec["n_cases"], rec["n_pass"], rec["n_fail"]) == ("FAIL", 3, 0, 3)


# decisions (when a finding matches a plant): the key columns must equal the plant row key exactly
def test_known_neighbour_key_is_not_credited(tmp_path):
    lab = Lab(tmp_path)
    first = tmp_path / "first"
    first.mkdir()
    assert lab.run([("wrong_value", 1, "price", None)], out=first) == 0
    p = lab.planted(first)[0]
    near = (p["id"] + 1, p["t"] + datetime.timedelta(minutes=1)) if p["id"] < 19 else (
        p["id"] - 1, p["t"] - datetime.timedelta(minutes=1))
    spec = tmp_path / "keys.parquet"
    pq.write_table(pa.Table.from_pylist([dict(zip(("id", "t"), near))],
                                        schema=read(lab.input).select(["id", "t"]).schema), spec)
    assert lab.run([("wrong_value", 1, "price", None)], mode="keys", spec=spec) == 0
    assert [r["outcome"] for r in lab.results()] == ["missed", "false_alarm"]


# ask: Generic, any table and any check that writes keyed findings
def test_known_generic_other_table_and_single_string_key(tmp_path):
    table = pa.table({"code": [f"k{i:02d}" for i in range(12)], "v": [float(i) for i in range(12)],
                      "w": list(range(12))})
    lab = Lab(tmp_path, table=table, key="code")
    replay(lab, [("wrong_value", 2, "v,w", None), ("removed_row", 1, "", None)])
    res = lab.results()
    assert [r["outcome"] for r in res] == ["caught"] * 3
    assert all(r["column"] in ("v", "w") for r in res[:2]) and res[2]["column"] == ""
    assert lab.receipt()["result"] == "PASS"


# ---------- planted inputs: refusals before any output (F1), a failing check (F8) ----------

REFUSALS = [
    ("unknown_kind", [("typo_kind", 1, "price", None)], {}),
    ("n_zero", [("wrong_value", 0, "price", None)], {}),
    ("column_not_in_table", [("wrong_value", 1, "nope", None)], {}),
    ("value_plant_on_key_column", [("wrong_value", 1, "id", None)], {}),
    ("jump_without_size", [("jump", 1, "price", None)], {}),
    ("jump_on_text_column", [("jump", 1, "note", 2.0)], {}),
    ("time_kind_without_time", [("extra_event", 1, "", None)], {"time_col": None}),
    ("time_kind_without_time_2", [("time_out_of_order", 1, "", None)], {"time_col": None}),
    ("too_few_rows", [("removed_row", 15, "", None), ("duplicated_row", 10, "", None)], {}),
    ("check_without_input", [("removed_row", 1, "", None)], {"check": "python3 x.py {output}"}),
    ("check_without_output", [("removed_row", 1, "", None)], {"check": "python3 x.py {input}"}),
]


@pytest.mark.parametrize("name,entries,kw", REFUSALS, ids=[r[0] for r in REFUSALS])
def test_planted_bad_arguments_refused_before_any_output(tmp_path, capsys, name, entries, kw):
    lab = Lab(tmp_path)
    before = lab.input.read_bytes()
    assert lab.run(entries, **kw) == 2, name
    assert "REFUSED" in capsys.readouterr().err
    assert list(lab.out.iterdir()) == []
    assert lab.input.read_bytes() == before


def test_planted_key_column_not_in_table_refused(tmp_path, capsys):
    lab = Lab(tmp_path, key="id,nope")
    assert lab.run([("removed_row", 1, "", None)]) == 2
    assert "REFUSED" in capsys.readouterr().err
    assert list(lab.out.iterdir()) == []


def test_planted_unreadable_input_or_plant_list_refused(tmp_path, capsys):
    lab = Lab(tmp_path)
    lab.input.write_bytes(b"not parquet")
    assert lab.run([("removed_row", 1, "", None)]) == 2
    (tmp_path / "b").mkdir()
    lab2 = Lab(tmp_path / "b")
    args = lab2.argv([("removed_row", 1, "", None)])
    lab2.plants.write_bytes(b"not parquet")
    assert run_tool(args) == 2
    assert capsys.readouterr().err.count("REFUSED") == 2
    assert list(lab.out.iterdir()) == [] and list(lab2.out.iterdir()) == []


def test_planted_output_already_there_refused(tmp_path, capsys):
    lab = Lab(tmp_path)
    (lab.out / "results.parquet").write_bytes(b"old")
    assert lab.run([("removed_row", 1, "", None)]) == 2
    assert "REFUSED" in capsys.readouterr().err
    assert (lab.out / "results.parquet").read_bytes() == b"old"


@pytest.mark.parametrize("mode", ["fail", "garbage"])
def test_planted_failing_check_misses_every_plant(tmp_path, mode):
    lab = Lab(tmp_path)
    assert lab.run([("wrong_value", 2, "price", None), ("removed_row", 1, "", None)], mode=mode) == 0
    res = lab.results()
    assert len(res) == 3 and all(r["outcome"] == "missed" for r in res)
    assert lab.kinds()[-1] == {"kind": "", "caught": 0, "missed": 0, "false_alarms": 0}
    rec = lab.receipt()
    assert (rec["result"], rec["n_cases"], rec["n_pass"], rec["n_fail"]) == ("FAIL", 3, 0, 3)
    assert len(lab.planted()) == 3


# ---------- random inputs (hypothesis): rules that always hold (F2, F4, N5) ----------

counts = st.fixed_dictionaries({k: st.integers(0, 2) for k in KINDS}).filter(lambda d: sum(d.values()) > 0)


@settings(max_examples=8, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 2**31 - 1), n=counts)
def test_property_plant_list_honoured_and_input_kept(tmp_path_factory, seed, n):
    tmp = tmp_path_factory.mktemp("prop")
    lab = Lab(tmp, table=make_table(30))
    entries = [(k, c, "price,size" if k in ("wrong_value", "missing_value") else ("price" if k == "jump" else ""),
                2.5 if k == "jump" else None) for k, c in n.items() if c]
    before = lab.input.read_bytes()
    assert lab.run(entries, seed=seed) == 0
    assert lab.input.read_bytes() == before
    planted = lab.planted()
    assert [p["kind"] for p in planted] == [k for k, c, _, _ in entries for _ in range(c)]
    for p in planted:
        if p["kind"] in ("wrong_value", "missing_value"):
            assert p["column"] in ("price", "size")
        elif p["kind"] == "jump":
            assert p["column"] == "price"
        else:
            assert p["column"] == ""
    keys = [key_of(p) for p in planted]
    assert len(set(keys)) == len(keys)
    res = lab.results()
    assert len(res) == len(planted) and all(r["outcome"] == "missed" for r in res)


@settings(max_examples=5, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(seed=st.integers(0, 2**31 - 1))
def test_property_same_seed_same_bytes(tmp_path_factory, seed):
    tmp = tmp_path_factory.mktemp("same")
    lab = Lab(tmp)
    entries = [("wrong_value", 2, "price,size,note", None), ("extra_event", 1, "", None),
               ("removed_row", 1, "", None), ("jump", 1, "size", 7.0)]
    other = tmp / "out2"
    other.mkdir()
    assert lab.run(entries, seed=seed) == 0
    assert lab.run(entries, seed=seed, out=other) == 0
    for name in ("plants.parquet", "results.parquet", "kinds.parquet"):
        assert (lab.out / name).read_bytes() == (other / name).read_bytes(), name


# ---------- recount by separate code (F7, F9, F10) ----------

def test_recount_per_kind_equals_kinds_results_and_receipt(tmp_path):
    lab = Lab(tmp_path, table=make_table(40))
    entries = [("wrong_value", 3, "price,size", None), ("removed_row", 2, "", None), ("jump", 2, "price", 9.0),
               ("extra_event", 2, "", None)]
    first = tmp_path / "first"
    first.mkdir()
    assert lab.run(entries, out=first, seed=11) == 0
    planted = lab.planted(first)
    named = [key_of(p) for p in planted[::2]]
    ghosts = [(500 + i, T0 + datetime.timedelta(days=30 + i)) for i in range(2)]
    spec = tmp_path / "keys.parquet"
    pq.write_table(pa.Table.from_pylist([dict(zip(("id", "t"), k)) for k in named + ghosts],
                                        schema=read(lab.input).select(["id", "t"]).schema), spec)
    assert lab.run(entries, mode="keys", spec=spec, seed=11) == 0
    per, false = recount(planted, set(named + ghosts))
    kinds = {k["kind"]: k for k in lab.kinds()}
    for kind, c in per.items():
        assert (kinds[kind]["caught"], kinds[kind]["missed"], kinds[kind]["false_alarms"]) == (
            c["caught"], c["missed"], 0), kind
    assert kinds[""]["false_alarms"] == len(false) == 2
    res = lab.results()
    assert [key_of(r) for r in res if r["outcome"] == "false_alarm"] == false
    for r, p in zip(res, planted):
        assert r["kind"] == p["kind"] and key_of(r) == key_of(p)
        assert r["outcome"] == ("caught" if key_of(p) in set(named) else "missed")
    caught = sum(c["caught"] for c in per.values())
    missed = sum(c["missed"] for c in per.values())
    rec = lab.receipt()
    assert (rec["n_cases"], rec["n_pass"], rec["n_fail"]) == (len(planted) + 2, caught, missed + 2)
    assert rec["result"] == "FAIL"


# ---------- speed (N1, R11: seconds) ----------

def test_speed_ten_thousand_rows_in_seconds(tmp_path):
    lab = Lab(tmp_path, table=make_table(10_000))
    entries = [("wrong_value", 20, "price,size", None), ("missing_value", 20, "note", None),
               ("removed_row", 20, "", None), ("duplicated_row", 20, "", None), ("extra_event", 20, "", None),
               ("time_out_of_order", 20, "", None), ("jump", 20, "price", 1.0)]
    start = time.perf_counter()
    assert lab.run(entries) == 0
    assert time.perf_counter() - start < 30
    assert len(lab.results()) == 140


# ---------- the fake check itself, then the tool (last, so its failure shows at the end) ----------

def test_known_fake_check_modes_then_tool(tmp_path):
    fake_check_then_tool(tmp_path)
