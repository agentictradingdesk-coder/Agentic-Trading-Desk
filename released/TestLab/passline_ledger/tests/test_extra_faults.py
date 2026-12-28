"""T3 extra tests of passline_ledger: planted faults the T2 suite let live (testlab/k check, 2026-12-07 19:2xZ).

Run in this process (import passline_ledger; the keeper's conftest puts src/ on the path), each in its own temp
working folder, so a file written to the wrong place shows. They prove C1, C3, C5, C6, C9 and C10 more tightly:
exact file names (the lab disk ignores case, so a name is checked by listing the folder), every required argument,
the start time kept in UTC under another local zone, the count columns on a ledger with no try, the receipt draft
types, and a receipt tool that fails or is too slow.
"""
import datetime
import os
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import passline_ledger as pl

UTC = datetime.timezone.utc
REFUSED_TEXT = "REFUSED: no stamp for this check and question, or started before its newest stamp\n"
PAST = "2020-01-01T00:00:00+00:00"
REQUIRED = {
    "stamp": ["--ledger", "--out", "--check", "--tool", "--question", "--line", "--numbers", "--who"],
    "try": ["--ledger", "--out", "--check", "--tool", "--question", "--started", "--receipt"],
    "count": ["--ledger", "--out"],
}
CASES = [(cmd, flag) for cmd, flags in REQUIRED.items() for flag in flags]


def future():
    return (datetime.datetime.now(UTC) + datetime.timedelta(days=1)).isoformat()


def argv_of(cmd, ledger, out, started=PAST):
    base = [cmd, "--ledger", str(ledger), "--out", str(out)]
    pair = ["--check", "chk", "--tool", "toolA", "--question", "q1"]
    if cmd == "stamp":
        return base + pair + ["--line", "all pass", "--numbers", "1,2.5", "--who", "tester"]
    if cmd == "try":
        return base + pair + ["--started", started, "--receipt", "runs/r.parquet"]
    return base


def without(argv, flag):
    i = argv.index(flag)
    return argv[:i] + argv[i + 2:]


def new_dir(root, name):
    d = root / name
    d.mkdir()
    return d


def read(path):
    with pq.ParquetFile(path) as pf:
        return pf.read()


def test_extra_exact_file_names_in_out_and_nothing_elsewhere(tmp_path, monkeypatch):
    """C1, C3, C5, C6, C10: row.parquet or count.parquet in OUT, the receipt under OUT, nothing in the work folder."""
    monkeypatch.chdir(tmp_path)
    ledger = tmp_path / "ledger.parquet"
    outs = [new_dir(tmp_path, f"o{i}") for i in range(4)]
    assert pl.main(argv_of("stamp", ledger, outs[0])) == 0
    assert pl.main(argv_of("try", ledger, outs[1], PAST)) == 1
    assert pl.main(argv_of("try", ledger, outs[2], future())) == 0
    assert pl.main(argv_of("count", ledger, outs[3])) == 0
    for out, name in zip(outs, ("row.parquet", "row.parquet", "row.parquet", "count.parquet")):
        names = sorted(os.listdir(out))
        assert name in names and "receipts" in names and "draft.parquet" in names, names
        assert len(names) == 3, names
        found = os.listdir(out / "receipts")
        assert len(found) == 1 and found[0].startswith("receipt_"), found
    assert [read(o / "row.parquet").num_rows for o in outs[:3]] == [1, 0, 1]
    assert sorted(os.listdir(tmp_path)) == ["ledger.parquet", "o0", "o1", "o2", "o3"]


def test_extra_refused_try_says_why_on_stderr(tmp_path, monkeypatch, capsys):
    """C3: the refusal is written as REFUSED with its reason, one line."""
    monkeypatch.chdir(tmp_path)
    assert pl.main(argv_of("try", tmp_path / "ledger.parquet", new_dir(tmp_path, "o"))) == 1
    assert capsys.readouterr().err == REFUSED_TEXT


@pytest.mark.parametrize("cmd,flag", CASES, ids=[f"{c}{f}" for c, f in CASES])
def test_extra_each_required_argument_missing_exits_2(tmp_path, monkeypatch, capsys, cmd, flag):
    """Bad arguments exit 2 (the module doc) before any file is touched."""
    monkeypatch.chdir(tmp_path)
    ledger = tmp_path / "ledger.parquet"
    out = new_dir(tmp_path, "o")
    with pytest.raises(SystemExit) as stop:
        pl.main(without(argv_of(cmd, ledger, out), flag))
    assert stop.value.code == 2
    assert capsys.readouterr().err.startswith("usage: passline_ledger ")
    assert not ledger.exists() and os.listdir(out) == []


def test_extra_no_subcommand_or_naive_start_exits_2(tmp_path, monkeypatch, capsys):
    """The subcommand is required; a start time with no UTC offset is refused (C9)."""
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as stop:
        pl.main([])
    assert stop.value.code == 2
    with pytest.raises(SystemExit) as stop:
        pl.main(argv_of("try", tmp_path / "l.parquet", new_dir(tmp_path, "o"), "2026-01-01T00:00:00"))
    assert stop.value.code == 2
    assert "usage: passline_ledger " in capsys.readouterr().err


def test_extra_start_time_kept_in_utc_under_another_local_zone():
    """C5, C9: --started is stored in UTC whatever the machine's local zone."""
    old = os.environ.get("TZ")
    os.environ["TZ"] = "Asia/Tokyo"
    time.tzset()
    try:
        t = pl.utc_time("2026-01-01T05:00:00+02:00")
    finally:
        if old is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = old
        time.tzset()
    assert t.utcoffset() == datetime.timedelta(0)
    assert (t.hour, t.minute) == (3, 0)


def test_extra_count_with_no_try_keeps_its_three_columns(tmp_path, monkeypatch):
    """C6: count.parquet has exactly check, question, n_tries even when the ledger holds no try."""
    monkeypatch.chdir(tmp_path)
    ledger = tmp_path / "ledger.parquet"
    assert pl.main(argv_of("stamp", ledger, new_dir(tmp_path, "s"))) == 0
    out = new_dir(tmp_path, "c")
    assert pl.main(argv_of("count", ledger, out)) == 0
    t = read(out / "count.parquet")
    assert t.num_rows == 0
    assert t.schema == pa.schema([("check", pa.string()), ("question", pa.string()), ("n_tries", pa.int64())])


def test_extra_receipt_draft_has_the_receipt_types(tmp_path, monkeypatch):
    """C10: the draft handed to the receipt tool keeps whole-second UTC times and integer counts."""
    monkeypatch.chdir(tmp_path)
    out = new_dir(tmp_path, "o")
    assert pl.main(argv_of("stamp", tmp_path / "ledger.parquet", out)) == 0
    draft = read(out / "draft.parquet")
    row = draft.to_pylist()[0]
    assert row["pass_line_utc"].microsecond == 0 and row["started_utc"].microsecond == 0
    assert row["pass_line_utc"].utcoffset() == datetime.timedelta(0)
    assert draft.schema.field("n_cases").type == pa.int64()


def test_extra_receipt_tool_too_slow_fails_with_exit_3(tmp_path, monkeypatch, capsys):
    """C10: a receipt tool that runs past the limit is a failed write, exit 3, never a silent wait."""
    monkeypatch.chdir(tmp_path)
    slow = tmp_path / "slow.py"
    slow.write_text("import time\ntime.sleep(4)\n")
    monkeypatch.setattr(pl, "RECEIPT_TOOL", str(slow))
    monkeypatch.setattr(pl, "RECEIPT_LIMIT_S", 1)
    start = time.perf_counter()
    assert pl.main(argv_of("stamp", tmp_path / "ledger.parquet", new_dir(tmp_path, "o"))) == 3
    assert time.perf_counter() - start < 3.5
    assert "FAILED: cannot write" in capsys.readouterr().err


def test_extra_receipt_tool_failing_gives_exit_3(tmp_path, monkeypatch, capsys):
    """C10: a receipt tool that exits non-zero gives exit 3 with its exit code and message."""
    monkeypatch.chdir(tmp_path)
    bad = tmp_path / "bad.py"
    bad.write_text("import sys\nsys.stderr.write('no receipt')\nsys.exit(4)\n")
    monkeypatch.setattr(pl, "RECEIPT_TOOL", str(bad))
    assert pl.main(argv_of("count", tmp_path / "ledger.parquet", new_dir(tmp_path, "o"))) == 3
    assert "FAILED: receipt tool exit 4: no receipt" in capsys.readouterr().err
