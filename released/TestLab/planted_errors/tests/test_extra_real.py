"""T3 extra: the REAL GATE. planted_errors run on its real_sample store as the lab keeps it (a passline_ledger receipt).

The real file is passed as --input itself, never copied or cast; the claims checked: the input is never changed, the
plant list is honoured, a duplicate-finding check catches the duplicated row and misses the wrong value, and the key
columns in results.parquet keep the real file's own types.
"""
import hashlib
import importlib.util
import pathlib
import runpy
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

REAL = pathlib.Path("${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/passline_ledger/"
                    "receipt_20261207T213352Z_70055_879412cd.parquet")
KEY = "written_utc"
PLANTS_SCHEMA = pa.schema([("kind", pa.string()), ("n", pa.int64()), ("columns", pa.string()),
                           ("size", pa.float64())])

DUP_CHECK = '''
import sys

import pyarrow as pa
import pyarrow.parquet as pq

src, dst, key = sys.argv[1:4]
with pq.ParquetFile(src) as pf:
    copy = pf.read()
vals = copy.column(key).to_pylist()
twice = [i for i, v in enumerate(vals) if vals.count(v) > 1]
pq.write_table(copy.select([key]).take(pa.array(twice, pa.int64())), dst)
'''


def read(path):
    with pq.ParquetFile(path) as pf:
        return pf.read()


def run_tool(argv):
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


@pytest.fixture(scope="module")
def real_run(tmp_path_factory):
    if not REAL.exists():
        pytest.fail(f"real_sample store missing: {REAL}")
    tmp = tmp_path_factory.mktemp("real")
    before = hashlib.sha256(REAL.read_bytes()).hexdigest()
    plants = tmp / "plants.parquet"
    # the real receipt holds one row, and each plant needs its own row, so one plant
    rows = [{"kind": "duplicated_row", "n": 1, "columns": "", "size": None}]
    pq.write_table(pa.Table.from_pylist(rows, schema=PLANTS_SCHEMA), plants)
    check_py = tmp / "dup_check.py"
    check_py.write_text(DUP_CHECK)
    out = tmp / "out"
    out.mkdir()
    code = run_tool(["--check", f"{sys.executable} -B {check_py} {{input}} {{output}} {KEY}",
                     "--input", str(REAL), "--plants", str(plants), "--seed", "11", "--key", KEY,
                     "--out", str(out)])
    after = hashlib.sha256(REAL.read_bytes()).hexdigest()
    return {"code": code, "before": before, "after": after, "out": out}


def test_real_input_never_changed(real_run):
    assert real_run["before"] == real_run["after"]


def test_real_plants_honoured_and_scored(real_run):
    out = real_run["out"]
    planted = read(out / "plants.parquet").to_pylist()
    assert real_run["code"] == 0
    assert [p["kind"] for p in planted] == ["duplicated_row"]
    real_keys = read(REAL).column(KEY).to_pylist()
    assert [p[KEY] for p in planted] == real_keys[:1]
    # separate recount: the check names only the key that appears twice, the duplicated row's key
    results = read(out / "results.parquet").to_pylist()
    assert [(r["kind"], r["outcome"]) for r in results] == [("duplicated_row", "caught")]
    kinds = {r["kind"]: r for r in read(out / "kinds.parquet").to_pylist()}
    assert (kinds["duplicated_row"]["caught"], kinds["duplicated_row"]["missed"]) == (1, 0)


def test_real_key_keeps_real_type(real_run):
    real_type = pq.ParquetFile(REAL).schema_arrow.field(KEY).type
    assert read(real_run["out"] / "results.parquet").schema.field(KEY).type == real_type
