"""T3 extra: the tool's main(argv) called on the imported module, so planted faults are seen (the T2 tests run it
through runpy as __main__, which mutmut cannot follow). Every output is checked against a recount by separate code:
the planted copy against plants.parquet, results.parquet against the findings, kinds.parquet and the receipt against
results.parquet (contract: answers.toml output_row and receipt_fields)."""
import collections
import datetime
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import planted_errors

UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 1, 5, tzinfo=UTC)
KINDS = ("wrong_value", "missing_value", "duplicated_row", "removed_row", "time_out_of_order", "jump", "extra_event")
PLANTS_SCHEMA = pa.schema([("kind", pa.string()), ("n", pa.int64()), ("columns", pa.string()),
                           ("size", pa.float64())])
ENTRIES = [("wrong_value", 2, "price,size", None), ("missing_value", 2, "note", None), ("duplicated_row", 2, "", None),
           ("removed_row", 2, "", None), ("time_out_of_order", 1, "", None), ("jump", 2, "price", 5.0),
           ("extra_event", 1, "", None)]
CHECK = '''
import shutil
import sys

import pyarrow.parquet as pq

mode, spec, src, dst = sys.argv[1:5]
shutil.copyfile(src, spec + ".copy.parquet")
if mode == "fail":
    sys.exit(5)
if mode == "garbage":
    with open(dst, "wb") as fh:
        fh.write(b"not parquet")
    sys.exit(0)
with pq.ParquetFile(src) as pf:
    copy = pf.read()
if mode == "keys":
    with pq.ParquetFile(spec) as pf:
        pq.write_table(pf.read().select(["id"]).cast(copy.select(["id"]).schema), dst)
    sys.exit(0)
pq.write_table(copy.select(["id"]).slice(0, 0), dst)
'''


def read(path):
    with pq.ParquetFile(path) as pf:
        return pf.read()


def make_table(n=30):
    return pa.table({
        "id": pa.array(list(range(n)), pa.int64()),
        "t": pa.array([T0 + datetime.timedelta(minutes=i) for i in range(n)], pa.timestamp("s", tz="UTC")),
        "price": pa.array([100.0 + 1.5 * i for i in range(n)], pa.float64()),
        "size": pa.array([10 * i for i in range(n)], pa.int64()),
        "note": pa.array([f"n{i}" for i in range(n)], pa.string()),
    })


class Run:
    def __init__(self, tmp, name, mode, spec=None, seed=7, entries=ENTRIES):
        self.tmp = tmp
        self.input = tmp / "in.parquet"
        if not self.input.exists():
            pq.write_table(make_table(), self.input)
            (tmp / "check.py").write_text(CHECK)
        self.plants = tmp / f"{name}_plants_in.parquet"
        pq.write_table(pa.Table.from_pylist([dict(zip(("kind", "n", "columns", "size"), e)) for e in entries],
                                            schema=PLANTS_SCHEMA), self.plants)
        self.spec = str(spec) if spec is not None else str(tmp / name)
        self.out = tmp / name
        self.out.mkdir()
        cmd = f"{sys.executable} -B {tmp / 'check.py'} {mode} {self.spec} {{input}} {{output}}"
        self.code = planted_errors.main(["--check", cmd, "--input", str(self.input), "--plants", str(self.plants),
                                         "--seed", str(seed), "--key", "id", "--time", "t", "--out", str(self.out)])
        self.copy_path = self.tmp / f"{self.spec.split('/')[-1]}.copy.parquet" if spec is None else None

    def results(self):
        return read(self.out / "results.parquet").to_pylist()

    def kinds(self):
        return {r["kind"]: r for r in read(self.out / "kinds.parquet").to_pylist()}

    def planted(self):
        return read(self.out / "plants.parquet").to_pylist()

    def receipt(self):
        found = [p for p in sorted(self.out.rglob("*.parquet"))
                 if p.name != "receipt_draft.parquet" and "written_utc" in pq.ParquetFile(p).schema_arrow.names]
        assert len(found) == 1, found
        return read(found[0]).to_pylist()[0]


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("main")
    blind = Run(tmp, "blind", "none")
    keys = tmp / "keys.parquet"
    named = [p["id"] for p in blind.planted()] + [29, 28]
    pq.write_table(pa.table({"id": pa.array(named, pa.int64())}), keys)
    seen = Run(tmp, "seen", "keys", spec=keys)
    fail = Run(tmp, "fail", "fail")
    garbage = Run(tmp, "garbage", "garbage")
    again = Run(tmp, "again", "none")
    other = Run(tmp, "other", "none", seed=8)
    return {"blind": blind, "seen": seen, "fail": fail, "garbage": garbage, "again": again, "other": other,
            "named": named, "tmp": tmp}


def recount(planted, found):
    plant_ids = {p["id"] for p in planted}
    per = {k: {"caught": 0, "missed": 0, "false_alarms": 0} for k in KINDS}
    for p in planted:
        per[p["kind"]]["caught" if p["id"] in found else "missed"] += 1
    false = sorted(i for i in set(found) if i not in plant_ids)
    return per, false


def test_exit_codes(runs):
    assert [runs[n].code for n in ("blind", "seen", "fail", "garbage", "again", "other")] == [0] * 6


def test_plant_list_honoured(runs):
    planted = runs["blind"].planted()
    count = collections.Counter(p["kind"] for p in planted)
    assert count == {k: n for k, n, _, _ in ENTRIES}
    for p in planted:
        if p["kind"] == "wrong_value":
            assert p["column"] in ("price", "size")
        elif p["kind"] == "missing_value":
            assert (p["column"], p["new"]) == ("note", "")
        elif p["kind"] == "jump":
            assert p["column"] == "price"
            assert float(p["new"]) == float(p["old"]) + 5.0
        else:
            assert p["column"] in ("", None)
    value_ids = [p["id"] for p in planted if p["kind"] in ("wrong_value", "missing_value", "jump")]
    assert len(set(value_ids)) == len(value_ids)


def test_planted_copy_holds_the_plants(runs):
    base = make_table().to_pylist()
    copy = read(runs["tmp"] / "blind.copy.parquet").to_pylist()
    planted = runs["blind"].planted()
    count = collections.Counter(r["id"] for r in copy)
    for p in planted:
        if p["kind"] == "removed_row":
            assert count[p["id"]] == 0
        elif p["kind"] == "duplicated_row":
            assert count[p["id"]] == 2
        elif p["kind"] in ("wrong_value", "missing_value", "jump"):
            rows = [r for r in copy if r["id"] == p["id"]]
            assert len(rows) == 1
            got = rows[0][p["column"]]
            assert ("" if got is None else str(got)) == p["new"]
            assert str(base[p["id"]][p["column"]]) == p["old"]
            assert got != base[p["id"]][p["column"]]
    n = {k: sum(1 for p in planted if p["kind"] == k) for k in KINDS}
    assert len(copy) == 30 - n["removed_row"] + n["duplicated_row"] + n["extra_event"]
    times = [r["t"] for r in copy]
    assert sum(1 for a, b in zip(times, times[1:]) if b < a) >= 1
    assert len(set(times)) > len(set(r["t"] for r in base)) - n["removed_row"] - 2


def test_input_never_changed(runs):
    fresh = runs["tmp"] / "fresh.parquet"
    pq.write_table(make_table(), fresh)
    assert read(runs["blind"].input).equals(read(fresh))


def test_same_seed_same_plants(runs):
    assert runs["again"].planted() == runs["blind"].planted()
    assert runs["other"].planted() != runs["blind"].planted()


def test_blind_check_misses_everything(runs):
    run = runs["blind"]
    res = run.results()
    assert len(res) == len(run.planted())
    assert {r["outcome"] for r in res} == {"missed"}
    per, _ = recount(run.planted(), set())
    kinds = run.kinds()
    for k in KINDS:
        assert (kinds[k]["caught"], kinds[k]["missed"], kinds[k]["false_alarms"]) == (0, per[k]["missed"], 0)
    rec = run.receipt()
    assert (rec["result"], rec["n_cases"], rec["n_pass"], rec["n_fail"]) == ("FAIL", len(res), 0, len(res))
    assert rec["check"] == "planted_errors"
    assert rec["tool"] == "planted_errors"


def test_seen_check_scored_by_recount(runs):
    run = runs["seen"]
    planted = run.planted()
    found = set(runs["named"])
    per, false = recount(planted, found)
    res = run.results()
    plant_rows = [(r["kind"], r["column"] or "", r["id"], r["outcome"]) for r in res if r["kind"]]
    want = [(p["kind"], p["column"] or "", p["id"], "caught" if p["id"] in found else "missed") for p in planted]
    assert sorted(plant_rows) == sorted(want)
    alarms = sorted(r["id"] for r in res if not r["kind"])
    assert alarms == false
    assert all(r["outcome"] == "false_alarm" for r in res if not r["kind"])
    kinds = run.kinds()
    for k in KINDS:
        assert (kinds[k]["caught"], kinds[k]["missed"]) == (per[k]["caught"], per[k]["missed"])
    blank = [r for k, r in kinds.items() if not k]
    assert len(blank) == 1
    assert blank[0]["false_alarms"] == len(false)
    rec = run.receipt()
    n_pass = sum(v["caught"] for v in per.values())
    assert rec["n_cases"] == len(planted) + len(false)
    assert rec["n_pass"] == n_pass
    assert rec["n_fail"] == rec["n_cases"] - n_pass
    assert rec["result"] == ("PASS" if rec["n_fail"] == 0 else "FAIL")
    assert rec["pass_line"] == "every plant caught and no false alarm"


@pytest.mark.parametrize("name", ["fail", "garbage"])
def test_broken_check_every_plant_missed(runs, name):
    run = runs[name]
    res = run.results()
    assert len(res) == len(run.planted())
    assert {r["outcome"] for r in res} == {"missed"}
    rec = run.receipt()
    assert (rec["result"], rec["n_pass"], rec["n_fail"]) == ("FAIL", 0, len(res))


def test_all_caught_passes(tmp_path):
    first = Run(tmp_path, "first", "none", entries=[("removed_row", 2, "", None)])
    keys = tmp_path / "k.parquet"
    pq.write_table(pa.table({"id": pa.array([p["id"] for p in first.planted()], pa.int64())}), keys)
    second = Run(tmp_path, "second", "keys", spec=keys, entries=[("removed_row", 2, "", None)])
    assert second.code == 0
    rec = second.receipt()
    assert (rec["result"], rec["n_cases"], rec["n_pass"], rec["n_fail"]) == ("PASS", 2, 2, 0)


def test_out_taken_refused(tmp_path):
    Run(tmp_path, "x", "none", entries=[("removed_row", 1, "", None)])
    before = read(tmp_path / "x" / "plants.parquet")
    code = planted_errors.main(["--check", "c {input} {output}", "--input", str(tmp_path / "in.parquet"),
                                "--plants", str(tmp_path / "x_plants_in.parquet"), "--seed", "1", "--key", "id",
                                "--out", str(tmp_path / "x")])
    assert code == 2
    assert read(tmp_path / "x" / "plants.parquet").equals(before)
