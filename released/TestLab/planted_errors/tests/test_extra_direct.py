"""T3 extra tests of planted_errors, through the imported module: planted_errors.main(argv).

The tests in test_extra_survivors.py catch five planted faults when run by hand (K test), but they run the tool through
runpy as __main__, and the planted-fault run maps tests to functions by the module's name, so it never gave them those
faults (K check 8 Dec 2026 16:3xZ: the same five survived). These tests make the same claims through the imported
module, so the planted-fault run maps them.
Tables copy the lab's clock and types: int64 unix seconds, side int8 1/-1 (REAL DATA rule in the tester's role file).
Each test names its source: claims (answers.toml claims) or the contract (answers.toml input, output_row).
"""
import pyarrow as pa
import pyarrow.parquet as pq
from test_planted_errors import Lab, read

T0 = 1_767_571_200  # 2026-01-05 00:00:00 UTC as int64 unix seconds


def direct(argv):
    """The tool's main, called on the imported module; its exit code."""
    import planted_errors
    return planted_errors.main(argv)


def lab_table(ts=None):
    n = 12 if ts is None else len(ts)
    times = [T0 + 60 * i for i in range(n)] if ts is None else ts
    return pa.table({
        "id": pa.array(list(range(n)), pa.int64()),
        "ts": pa.array(times, pa.int64()),
        "side": pa.array([1 if i % 2 else -1 for i in range(n)], pa.int8()),
        "qty": pa.array([10 * i + 1 for i in range(n)], pa.int64()),
    })


def test_extra_direct_copy_keeps_column_types(tmp_path):
    """claims (generic: any table) and input (units and clock as stored): a value plant keeps the column's type,
    so an int8 side stays int8 in the copy the check reads."""
    table = lab_table()
    lab = Lab(tmp_path, table=table, key="id")
    spy = tmp_path / "spy"
    spy.mkdir()
    assert direct(lab.argv([("wrong_value", 1, "side", None)], mode="spy", spec=str(spy), time_col=None)) == 0
    assert read(spy / "seen_copy.parquet").schema == table.schema


def test_extra_direct_plants_keep_old_and_new_as_text(tmp_path):
    """output_row: plants.parquet holds the old value and the new value as text."""
    table = lab_table()
    lab = Lab(tmp_path, table=table, key="id")
    assert direct(lab.argv([("wrong_value", 1, "qty", None)], time_col=None)) == 0
    (plant,) = lab.planted()
    assert plant["old"] == str(table.column("qty").to_pylist()[plant["id"]])
    assert plant["new"] != ""
    assert plant["new"] != plant["old"]


def test_extra_direct_null_time_still_plants(tmp_path):
    """claims (generic: any table, the plant list is honoured): a time column with an empty value still gets its
    time_out_of_order plant, on rows whose times are both there."""
    ts = [T0 + 60 * i for i in range(12)]
    ts[5] = None
    lab = Lab(tmp_path, table=lab_table(ts), key="id")
    assert direct(lab.argv([("time_out_of_order", 1, "", None)], time_col="ts")) == 0
    (plant,) = lab.planted()
    assert plant["kind"] == "time_out_of_order"
    assert plant["id"] not in (4, 5)


def test_extra_direct_pair_plants_never_share_a_row(tmp_path):
    """claims (the plant list is honoured: n plants of each kind): two time_out_of_order plants need four rows of
    their own. Times 1,2,3,3 allow a swap to start only at row 0 or row 1, so two swaps would share a row: exit 2."""
    lab = Lab(tmp_path, table=lab_table([T0 + 1, T0 + 2, T0 + 3, T0 + 3]), key="id")
    for seed in range(20):
        out = tmp_path / f"out_{seed}"
        out.mkdir()
        code = direct(lab.argv([("time_out_of_order", 2, "", None)], seed=seed, out=out, time_col="ts"))
        assert code == 2, f"seed {seed} gave exit {code}"
        assert not (out / "plants.parquet").exists()


def test_extra_direct_plant_list_without_size_column(tmp_path):
    """input (the ask's plant list is kind, how many, which columns; size is required for a jump): a list with no
    size column and a jump is refused with exit 2, not a crash."""
    lab = Lab(tmp_path, table=lab_table(), key="id")
    plants = tmp_path / "plants_nosize.parquet"
    pq.write_table(pa.table({"kind": ["jump"], "n": pa.array([1], pa.int64()), "columns": ["qty"]}), plants)
    argv = ["--check", lab.check("none"), "--input", str(lab.input), "--plants", str(plants), "--seed", "7",
            "--key", "id", "--out", str(lab.out)]
    assert direct(argv) == 2
    assert not (lab.out / "results.parquet").exists()
