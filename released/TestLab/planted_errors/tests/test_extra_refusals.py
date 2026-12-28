"""T3 extra: every refusal of a bad argument or plant list, through the imported main(argv): exit 2, its exact reason
on stderr, nothing written; and the plants that need no --time run without it (contract: answers.toml input and
command; the reasons are the tool's own words, checked so a changed rule cannot pass unseen)."""
import datetime
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import planted_errors

UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 1, 5, tzinfo=UTC)
PLANTS_SCHEMA = pa.schema([("kind", pa.string()), ("n", pa.int64()), ("columns", pa.string()),
                           ("size", pa.float64())])
OUTPUTS = ("results.parquet", "kinds.parquet", "plants.parquet", "receipt_draft.parquet")
CHECK = '''
import sys

import pyarrow.parquet as pq

with pq.ParquetFile(sys.argv[1]) as pf:
    copy = pf.read()
pq.write_table(copy.select(["id"]).slice(0, 0), sys.argv[2])
'''


def setup_files(tmp, entries):
    n = 10
    pq.write_table(pa.table({
        "id": pa.array(list(range(n)), pa.int64()),
        "t": pa.array([T0 + datetime.timedelta(minutes=i) for i in range(n)], pa.timestamp("s", tz="UTC")),
        "price": pa.array([100.0 + i for i in range(n)], pa.float64()),
        "note": pa.array([f"n{i}" for i in range(n)], pa.string())}), tmp / "in.parquet")
    pq.write_table(pa.Table.from_pylist([dict(zip(("kind", "n", "columns", "size"), e)) for e in entries],
                                        schema=PLANTS_SCHEMA), tmp / "plants.parquet")
    (tmp / "check.py").write_text(CHECK)
    out = tmp / "out"
    out.mkdir()
    return out


def call(tmp, entries, key="id", time_col="t", check=None):
    out = setup_files(tmp, entries)
    cmd = check if check is not None else f"{sys.executable} -B {tmp / 'check.py'} {{input}} {{output}}"
    argv = ["--check", cmd, "--input", str(tmp / "in.parquet"), "--plants", str(tmp / "plants.parquet"),
            "--seed", "5", "--key", key, "--out", str(out)]
    if time_col is not None:
        argv += ["--time", time_col]
    return planted_errors.main(argv), out


CASES = [
    ([("bogus", 1, "", None)], {}, "unknown plant kind 'bogus'"),
    ([("removed_row", 0, "", None)], {}, "removed_row: n must be 1 or more, got 0"),
    ([("extra_event", 1, "", None)], {"time_col": None}, "extra_event needs --time"),
    ([("time_out_of_order", 1, "", None)], {"time_col": None}, "time_out_of_order needs --time"),
    ([("wrong_value", 1, "", None)], {}, "wrong_value: no column listed"),
    ([("missing_value", 1, "zz", None)], {}, "missing_value: column zz is not in the table"),
    ([("wrong_value", 1, "id", None)], {}, "wrong_value: column id is a --key column"),
    ([("jump", 1, "price", None)], {}, "jump: no size given"),
    ([("jump", 1, "note", 1.0)], {}, "jump: column note is not numeric"),
    ([("removed_row", 1, "", None)], {"key": ""}, "--key names no column"),
    ([("removed_row", 1, "", None)], {"key": "id,zz"}, "--key column zz is not in the table"),
    ([], {}, "the plant list is empty"),
    ([("removed_row", 1, "", None)], {"check": "x {input}"}, "--check must hold {input} and {output}"),
    ([("removed_row", 1, "", None)], {"check": "x {output}"}, "--check must hold {input} and {output}"),
    ([("extra_event", 1, "", None)], {"time_col": "zz"}, "--time column zz is not in the table"),
    ([("removed_row", 11, "", None)], {}, "too few rows: the plants need 11, the table has 10"),
    ([("time_out_of_order", 3, "", None), ("extra_event", 3, "", None)], {},
     "too few rows: the plants need 12, the table has 10"),
]


@pytest.mark.parametrize("entries,kw,why", CASES)
def test_refused_with_reason(tmp_path, capsys, entries, kw, why):
    code, out = call(tmp_path, entries, **kw)
    err = capsys.readouterr().err
    assert code == 2
    assert err.startswith("REFUSED: ")
    assert why in err.splitlines()[0][len("REFUSED: "):] or why in err.splitlines()
    assert not any((out / n).exists() for n in OUTPUTS)


def test_two_faults_both_named(tmp_path, capsys):
    code, _ = call(tmp_path, [("bogus", 1, "", None), ("jump", 1, "price", None)])
    lines = capsys.readouterr().err.splitlines()
    assert code == 2
    assert lines == ["REFUSED: unknown plant kind 'bogus'", "jump: no size given"]


@pytest.mark.parametrize("entries", [[("wrong_value", 1, "price", None)], [("removed_row", 2, "", None)],
                                     [("jump", 1, "price", 2.0), ("duplicated_row", 1, "", None)]])
def test_no_time_needed(tmp_path, entries):
    code, out = call(tmp_path, entries, time_col=None)
    assert code == 0
    planted = pq.ParquetFile(out / "plants.parquet").read().to_pylist()
    assert sorted(p["kind"] for p in planted) == sorted(k for k, n, _, _ in entries for _ in range(n))


def test_exact_fit_runs(tmp_path):
    code, out = call(tmp_path, [("time_out_of_order", 2, "", None), ("removed_row", 6, "", None)])
    assert code == 0
    assert len(pq.ParquetFile(out / "plants.parquet").read()) == 8


@pytest.mark.parametrize("drop", ["--check", "--input", "--plants", "--seed", "--key", "--out"])
def test_required_argument(drop):
    argv = ["--check", "c", "--input", "i", "--plants", "p", "--seed", "1", "--key", "id", "--out", "o"]
    at = argv.index(drop)
    with pytest.raises(SystemExit) as stop:
        planted_errors.parse_args(argv[:at] + argv[at + 2:])
    assert stop.value.code == 2


def test_args_read_as_given():
    args = planted_errors.parse_args(["--check", "c", "--input", "i", "--plants", "p", "--seed", "12", "--key",
                                      "id", "--time", "t", "--out", "o"])
    assert (args.check, args.input, args.plants, args.seed, args.key, args.time, args.out) == \
        ("c", "i", "p", 12, "id", "t", "o")
    assert planted_errors.parse_args(["--check", "c", "--input", "i", "--plants", "p", "--seed", "1", "--key",
                                      "id", "--out", "o"]).time is None
