"""T3 extra tests for feed_day_move (tester3, 8 Dec 2026, round 2): the planted faults that survived the first round.
The receipt row's counts on WAIT, MOVED and SKIPPED days (contract output_row: 0 unless MOVED, freed_bytes = bytes on
MOVED), lsof found with no PATH at all, a link inside a day listed and never followed, and a failing lab receipt tool
reported with its exit code and its own error text."""
import os

import pyarrow.parquet as pq

import feed_day_move as fdm
from test_extra_inprocess import DAY, call, day_line
from test_feed_day_move import make_day, make_lab


def day_bytes(day_dir):
    n = 0
    for root, _dirs, files in os.walk(day_dir):
        n += sum(os.path.getsize(os.path.join(root, f)) for f in files)
    return n


def only_row(receipts):
    (name,) = [p for p in os.listdir(receipts) if p.startswith("FEEDMOVE_")]
    rows = pq.ParquetFile(os.path.join(receipts, name)).read().to_pylist()
    assert len(rows) == 1
    return rows[0]


def test_extra_receipt_counts_wait_moved_skipped(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path / "lab", need_union=True)
    d = make_day(lab["src"], DAY)
    size = day_bytes(d)
    n_files = sum(len(f) for _r, _d, f in os.walk(d))
    runs = []
    for k in range(3):
        r = tmp_path / f"rec{k}"
        r.mkdir()
        runs.append(r)
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, receipts=runs[0])
    assert code == 0 and day_line(lines).startswith(f"day {DAY}: WAIT waits for the union file")
    wait = only_row(runs[0])
    assert (wait["files"], wait["bytes"], wait["sha_checked"], wait["freed_bytes"]) == (0, 0, 0, 0)
    (lab["union"] / f"UNION_{DAY}_{DAY}.tsv").write_text("u\n")
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, receipts=runs[1])
    assert code == 0 and day_line(lines) == f"day {DAY}: MOVED"
    moved = only_row(runs[1])
    assert (moved["files"], moved["bytes"], moved["freed_bytes"]) == (n_files, size, size)
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, receipts=runs[2])
    assert code == 0 and day_line(lines) == f"day {DAY}: SKIPPED"
    skipped = only_row(runs[2])
    assert (skipped["files"], skipped["bytes"], skipped["sha_checked"], skipped["freed_bytes"]) == (0, 0, 0, 0)
    assert skipped["reason"] == ""


def test_extra_lsof_found_with_no_path(monkeypatch):
    monkeypatch.delenv("PATH", raising=False)
    found = fdm.find_lsof()
    assert os.path.basename(found) == "lsof" and os.path.isabs(found) and os.access(found, os.X_OK)


def test_extra_link_inside_day_listed_not_followed(tmp_path):
    d = tmp_path / "day"
    (d / "sub").mkdir(parents=True)
    (d / "sub" / "a.bin").write_bytes(b"abc")
    os.symlink(tmp_path, d / "sub" / "out")
    os.symlink(d / "sub" / "a.bin", d / "f_link")
    assert fdm.list_day(str(d)) == {os.path.join("sub", "a.bin"): 3, os.path.join("sub", "out"): -1, "f_link": -1}


def test_extra_receipt_tool_failure_reported(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path / "lab")
    make_day(lab["src"], DAY)
    tool = tmp_path / "bad_receipt.py"
    tool.write_text("import sys\nprint('tool says hi')\nsys.stderr.write('boom from tool\\n')\nsys.exit(3)\n")
    monkeypatch.setattr(fdm, "find_receipt_tool", lambda: str(tool))
    code, lines, err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0 and day_line(lines) == f"day {DAY}: MOVED"
    assert err.strip() == "feed_day_move: lab receipt not written: receipt tool exit 3: boom from tool"
    assert [p.name for p in lab["receipts"].iterdir() if p.name.startswith(".")] == []
