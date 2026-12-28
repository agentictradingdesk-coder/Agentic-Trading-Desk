"""T3 extra tests for feed_day_move (tester3, 8 Dec 2026): the same claims as the T2 tests, run in process so the
lines they reach are counted and planted faults are seen. Each test asserts the exact result and reason."""
import os
import re
import runpy
import shutil
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import feed_day_move as fdm
from test_feed_day_move import make_day, make_lab, today, tree

DAY = "20261120"


def call(monkeypatch, capsys, lab, *args, cmd="move", receipts=None):
    """main() in process: (exit code, stdout lines, stderr)."""
    rec = lab["receipts"] if receipts is None else receipts
    argv = ["feed_day_move.py", cmd, "--settings", str(lab["settings"]), "--receipts", str(rec)]
    monkeypatch.setattr(sys, "argv", argv + [str(a) for a in args])
    with pytest.raises(SystemExit) as e:
        fdm.main()
    out = capsys.readouterr()
    return e.value.code, out.out.strip().splitlines(), out.err


def day_line(lines, day=DAY):
    (line,) = [x for x in lines if x.startswith(f"day {day}:")]
    return line


def moved_lab(tmp_path, monkeypatch, capsys, **kw):
    lab = make_lab(tmp_path, **kw)
    before = tree(make_day(lab["src"], DAY))
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0 and day_line(lines) == f"day {DAY}: MOVED"
    return lab, before


# ---------- settings and call ----------

def test_extra_settings_refusals(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path)
    make_day(lab["src"], DAY)
    cases = [
        (None, "settings unreadable"),
        ("[other]\nx = 1\n", "settings have no [feed_day_move] table"),
        (f'[feed_day_move]\nsrc = "{lab["src"]}"\n',
         "settings keys: missing ['dest', 'min_free_gb_dest', 'need_union', 'union_dir'], unknown []"),
        (lab["settings"].read_text().replace("min_free_gb_dest = 0", "min_free_gb_dest = true"),
         "settings key min_free_gb_dest has the wrong type"),
        (lab["settings"].read_text().replace("need_union = false", "need_union = 1"),
         "settings key need_union has the wrong type"),
        (lab["settings"].read_text().replace(str(lab["src"]), str(tmp_path / "nowhere")), "src or dest is not a folder"),
    ]
    good = lab["settings"].read_text()
    for text, said in cases:
        if text is None:
            lab["settings"].unlink()
        else:
            lab["settings"].write_text(text)
        code, lines, err = call(monkeypatch, capsys, lab, "--day", DAY)
        assert code == 2 and lines == []
        assert err.strip().startswith(f"feed_day_move: {said}"), (said, err)
        lab["settings"].write_text(good)
    code, lines, err = call(monkeypatch, capsys, lab, "--day", DAY, receipts=tmp_path / "no_receipts")
    assert code == 2 and err.strip() == "feed_day_move: the receipts folder does not exist"
    assert not list(lab["receipts"].iterdir()) and not (lab["dest"] / f"day={DAY}").exists()


def test_extra_run_as_main(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path)
    lab["settings"].write_text("[other]\n")
    monkeypatch.setattr(sys, "argv", ["feed_day_move.py", "move", "--settings", str(lab["settings"]),
                                      "--receipts", str(lab["receipts"]), "--day", DAY])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(fdm.__file__, run_name="__main__")
    assert e.value.code == 2
    assert capsys.readouterr().err.strip() == "feed_day_move: settings have no [feed_day_move] table"


# ---------- manifest and day checks ----------

def test_extra_manifest_and_day_refusals(tmp_path, monkeypatch, capsys):
    cases = [
        ("", "REFUSED MANIFEST.tsv is empty"),
        ("a\tb\nx\ty\n", "REFUSED MANIFEST.tsv lacks the columns file, hour, sha16"),
        ("escape", f"REFUSED manifest file day={DAY}/../x.parquet is not inside day={DAY}"),
        ("gone", "WAIT MANIFEST.tsv not written yet"),
        ("extra_ok", "WAIT manifest hours without their SEALED .ok: ['2026112016']"),
        ("unsealed", "WAIT manifest hours without their SEALED .ok: ['2026112015']"),
    ]
    for i, (how, said) in enumerate(cases):
        lab = make_lab(tmp_path / f"c{i}")
        d = make_day(lab["src"], DAY, ok_hours=(14,) if how == "unsealed" else None)
        m = d / "MANIFEST.tsv"
        if how == "escape":
            m.write_text(m.read_text().replace(f"day={DAY}/trade/hour=15.parquet", f"day={DAY}/../x.parquet"))
        elif how == "gone":
            m.unlink()
        elif how == "extra_ok":
            (d / f"SEALED_{DAY}16.ok").write_text("x\n")
        elif how != "unsealed":
            m.write_text(how)
        before = tree(d)
        code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
        assert day_line(lines) == f"day {DAY}: {said}"
        assert code == (1 if said.startswith("REFUSED") else 0)
        assert tree(d) == before and not (lab["dest"] / f"day={DAY}").exists()


def test_extra_blank_manifest_line_and_dry_line(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path)
    d = make_day(lab["src"], DAY)
    m = d / "MANIFEST.tsv"
    head, rest = m.read_text().split("\n", 1)
    m.write_text(head + "\n\n" + rest)
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, "--dry")
    assert code == 0 and day_line(lines) == f"day {DAY}: MOVED"
    assert re.fullmatch(r"feed_day_move move \(dry\): 1 days: MOVED 1; receipt FEEDMOVE_\d{8}T\d{6}Z\.parquet",
                        lines[-1]), lines[-1]
    assert not os.path.islink(d)
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0 and day_line(lines) == f"day {DAY}: MOVED"
    assert re.fullmatch(r"feed_day_move move: 1 days: MOVED 1; receipt FEEDMOVE_\d{8}T\d{6}Z\.parquet", lines[-1])
    assert os.path.islink(d)


def test_extra_not_days_and_today(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path)
    (lab["src"] / "day=20261121").write_bytes(b"a file, not a folder")
    make_day(lab["src"], today())
    for bad in ("2026112x", "20261399", "20261121"):
        code, lines, _err = call(monkeypatch, capsys, lab, "--day", bad)
        assert code == 1 and day_line(lines, bad) == f"day {bad}: REFUSED {fdm.NOT_A_DAY}"
    t = today()
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", t)
    assert code == 0 and day_line(lines, t) == f"day {t}: WAIT today UTC or later: the day is not finished"
    other = make_day(tmp_path, DAY)
    os.symlink(other, lab["src"] / f"day={DAY}")
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 1
    assert day_line(lines) == f"day {DAY}: REFUSED {fdm.NOT_A_DAY}: day={DAY} is a link not to dest"


def test_extra_files_room_and_sha(tmp_path, monkeypatch, capsys):
    cases = [("missing", f"REFUSED manifest file missing: trade/hour=14.parquet"),
             ("stray", "REFUSED file not in the manifest: trade/a_stray.bin"),
             ("link", "REFUSED file not in the manifest: trade/linked"),
             ("byte", "REFUSED sha16 mismatch on the source: aggTrade/hour=15.parquet"),
             ("room", None)]
    for i, (how, said) in enumerate(cases):
        lab = make_lab(tmp_path / f"c{i}", min_free=10 ** 9 if how == "room" else 0)
        d = make_day(lab["src"], DAY)
        if how == "missing":
            (d / "trade" / "hour=14.parquet").unlink()
        elif how == "stray":
            (d / "trade" / "a_stray.bin").write_bytes(b"x")
        elif how == "link":
            os.symlink(tmp_path, d / "trade" / "linked")
        elif how == "byte":
            p = d / "aggTrade" / "hour=15.parquet"
            b = bytearray(p.read_bytes())
            b[7] ^= 1
            p.write_bytes(bytes(b))
        before = tree(d) if how != "link" else None
        code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
        line = day_line(lines)
        assert code == 1
        if said is None:
            assert re.fullmatch(rf"day {DAY}: REFUSED dest free after the day -?\d+\.\d{{3}} GB under min_free_gb_dest",
                                line), line
        else:
            assert line == f"day {DAY}: {said}"
        assert d.is_dir() and not d.is_symlink()
        if before is not None:
            assert tree(d) == before
        assert sorted(os.listdir(lab["dest"])) == []


# ---------- union ----------

def _earlier_wait(lab, n, name):
    for k in range(n):
        row = {"day": DAY, "result": "WAIT", "reason": f"waits for the union file {name} in union_dir", "files": 0,
               "bytes": 0, "sha_checked": 0, "freed_bytes": 0, "mac_free_gb_after": 1.0, "dest_free_gb_after": 1.0}
        other = dict(row, day="20261119")
        pq.write_table(pa.Table.from_pylist([row, other], schema=fdm.COLUMNS),
                       lab["receipts"] / f"FEEDMOVE_2026112{k}T000000Z.parquet")


def test_extra_union_wait_counts(tmp_path, monkeypatch, capsys):
    name = f"UNION_{DAY}_{DAY}.tsv"
    base = f"WAIT waits for the union file {name} in union_dir"
    for n, tail in ((0, ""), (1, ""), (2, "; WAIT for the union 3 runs or more, tell LAYERS")):
        lab = make_lab(tmp_path / f"n{n}", need_union=True)
        make_day(lab["src"], DAY)
        _earlier_wait(lab, n, name)
        (lab["receipts"] / "other.parquet").write_bytes(b"not read")
        code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
        assert code == 0 and day_line(lines) == f"day {DAY}: {base}{tail}", n


# ---------- open files ----------

def test_extra_held_open_and_lsof_faults(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path)
    d = make_day(lab["src"], DAY)
    held = d / "aggTrade" / "hour=14.parquet"
    with open(held, "rb"):
        code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0
    assert day_line(lines) == f"day {DAY}: WAIT a running program holds {os.path.realpath(held)} open"
    bad = tmp_path / "lsof_bad"
    bad.write_text("#!/bin/sh\nexit 3\n")
    bad.chmod(0o755)
    monkeypatch.setattr(fdm, "find_lsof", lambda: str(bad))
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0 and day_line(lines) == f"day {DAY}: WAIT cannot see which files are open (lsof exit 3)"
    monkeypatch.undo()
    monkeypatch.setenv("PATH", "")
    monkeypatch.setattr(os, "confstr", lambda _name: "")
    assert fdm.find_lsof() == "lsof"
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0 and day_line(lines).startswith(f"day {DAY}: WAIT cannot see which files are open (")
    assert not os.path.islink(d) and sorted(os.listdir(lab["dest"])) == []


# ---------- copy, verify, link faults ----------

def test_extra_copy_faults_keep_src_whole(tmp_path, monkeypatch, capsys):
    orig_list = fdm.list_day

    def list_more(path):
        out = orig_list(path)
        if path.endswith(".partial"):
            out["planted.bin"] = 1
        return out

    faults = [("list_day", list_more, "REFUSED the copy's file list differs"),
              ("hash_nocache", lambda p, v: ("0" * 64, 0), "REFUSED the copy fails verification: "),
              ("read_bytes", lambda p: p.encode(), "REFUSED MANIFEST.tsv read through the link differs")]
    for i, (name, fake, said) in enumerate(faults):
        lab = make_lab(tmp_path / f"f{i}")
        d = make_day(lab["src"], DAY)
        before = tree(d)
        monkeypatch.setattr(fdm, name, fake)
        code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
        monkeypatch.undo()
        assert code == 1 and day_line(lines).startswith(f"day {DAY}: {said}"), (name, lines)
        assert d.is_dir() and not d.is_symlink() and tree(d) == before
        assert sorted(os.listdir(lab["dest"])) == []
        assert sorted(os.listdir(lab["src"])) == [f"day={DAY}"]


# ---------- crash leftovers ----------

def test_extra_recover_leftovers(tmp_path, monkeypatch, capsys):
    # a .moving copy beside a working link: deleted, the day is SKIPPED
    lab, before = moved_lab(tmp_path / "a", monkeypatch, capsys)
    moving = lab["src"] / f".day={DAY}.moving"
    shutil.copytree(lab["dest"] / f"day={DAY}", moving)
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0 and day_line(lines) == f"day {DAY}: SKIPPED" and not moving.exists()
    # a .moving day beside a link to a missing dest: put back, then moved
    lab = make_lab(tmp_path / "b")
    d = make_day(lab["src"], DAY)
    before = tree(d)
    moving = lab["src"] / f".day={DAY}.moving"
    os.rename(d, moving)
    os.symlink(lab["dest"] / f"day={DAY}", d)
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0 and day_line(lines) == f"day {DAY}: MOVED" and not moving.exists()
    assert tree(lab["dest"] / f"day={DAY}") == before
    # a .partial file, a .partial folder holding a link, a whole dest copy beside the real src day
    for k, how in enumerate(("file", "folder", "copy")):
        lab = make_lab(tmp_path / f"c{k}")
        d = make_day(lab["src"], DAY)
        before = tree(d)
        partial = lab["dest"] / f"day={DAY}.partial"
        if how == "file":
            partial.write_bytes(b"half")
        elif how == "folder":
            (partial / "sub").mkdir(parents=True)
            (partial / "sub" / "x.bin").write_bytes(b"x")
            os.symlink(tmp_path, partial / "sub" / "out")
        else:
            shutil.copytree(d, lab["dest"] / f"day={DAY}")
            (lab["dest"] / f"day={DAY}" / "junk.bin").write_bytes(b"j")
        code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
        assert code == 0 and day_line(lines) == f"day {DAY}: MOVED", how
        assert sorted(os.listdir(lab["dest"])) == [f"day={DAY}"]
        assert tree(lab["dest"] / f"day={DAY}") == before
        assert tmp_path.is_dir()


# ---------- skipped ----------

def test_extra_skipped_checks(tmp_path, monkeypatch, capsys):
    lab, before = moved_lab(tmp_path, monkeypatch, capsys)
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, "--verify")
    assert code == 0 and day_line(lines) == f"day {DAY}: SKIPPED"
    p = lab["dest"] / f"day={DAY}" / "aggTrade" / "hour=14.parquet"
    good = p.read_bytes()
    p.write_bytes(good[:-1] + bytes([good[-1] ^ 1]))
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0 and day_line(lines) == f"day {DAY}: SKIPPED"
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, "--verify")
    assert code == 1
    assert day_line(lines) == f"day {DAY}: REFUSED src is the link but dest/day does not verify (aggTrade/hour=14.parquet)"
    p.write_bytes(good)
    (lab["dest"] / f"day={DAY}" / "extra.bin").write_bytes(b"e")
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 1
    assert day_line(lines) == f"day {DAY}: REFUSED src is the link but dest/day does not verify (file list)"


# ---------- auto ----------

def test_extra_auto_in_process(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path)
    code, lines, _err = call(monkeypatch, capsys, lab, "--auto")
    assert code == 0 and re.fullmatch(r"feed_day_move move: 0 days: no day; receipt FEEDMOVE_\S+", lines[-1])
    a = tree(make_day(lab["src"], "20261121"))
    b = tree(make_day(lab["src"], DAY, seed=5))
    (lab["src"] / "day=2026112x").mkdir()
    (lab["src"] / "day=201611190").mkdir()
    (lab["src"] / "xday=2026111").mkdir()
    (lab["src"] / "day=20261118").write_bytes(b"file")
    os.symlink(make_day(tmp_path, "20261117"), lab["src"] / "day=20261117")
    code, lines, _err = call(monkeypatch, capsys, lab, "--auto")
    assert code == 0
    assert [x for x in lines if x.startswith("day ")] == [f"day {DAY}: MOVED", "day 20261121: MOVED"]
    assert re.fullmatch(r"feed_day_move move: 2 days: MOVED 2; receipt FEEDMOVE_\S+", lines[-1])
    assert tree(lab["dest"] / "day=20261121") == a and tree(lab["dest"] / f"day={DAY}") == b
    assert os.path.islink(lab["src"] / "day=20261117")


# ---------- restore ----------

def test_extra_restore_paths(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path / "r0")
    make_day(lab["src"], DAY)
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", "2026112", cmd="restore")
    assert code == 1 and day_line(lines, "2026112") == f"day 2026112: REFUSED {fdm.NOT_A_DAY}"
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", "20261121", cmd="restore")
    assert code == 1 and day_line(lines, "20261121") == f"day 20261121: REFUSED {fdm.NOT_A_DAY}"
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, cmd="restore")
    assert code == 1 and day_line(lines) == f"day {DAY}: REFUSED src/day is not the link to a dest/day folder"
    # verification fault: the link stays, no .restoring left
    lab, before = moved_lab(tmp_path / "r1", monkeypatch, capsys)
    src_day = lab["src"] / f"day={DAY}"
    back = lab["src"] / f".day={DAY}.restoring"
    monkeypatch.setattr(fdm, "hash_nocache", lambda p, v: ("0" * 64, 0))
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, cmd="restore")
    monkeypatch.undo()
    assert code == 1 and day_line(lines).startswith(f"day {DAY}: REFUSED the copy fails verification: ")
    assert src_day.is_symlink() and not back.exists()
    # the last rename fails: the link is put back, no .restoring left
    real_rename = os.rename

    def no_restore(a, b):
        if str(a).endswith(".restoring"):
            raise OSError("planted rename fault")
        return real_rename(a, b)

    monkeypatch.setattr(os, "rename", no_restore)
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, cmd="restore")
    monkeypatch.undo()
    assert code == 1
    assert day_line(lines) == f"day {DAY}: REFUSED stopped inside the move, src day kept whole: planted rename fault"
    assert src_day.is_symlink() and os.readlink(src_day) == str(lab["dest"] / f"day={DAY}") and not back.exists()
    # an old .restoring left by a crash: deleted, then RESTORED
    back.mkdir()
    (back / "old.bin").write_bytes(b"old")
    code, lines, _err = call(monkeypatch, capsys, lab, "--day", DAY, cmd="restore")
    assert code == 0 and day_line(lines) == f"day {DAY}: RESTORED"
    assert re.fullmatch(r"feed_day_move restore: 1 days: RESTORED 1; receipt FEEDMOVE_\S+", lines[-1])
    assert src_day.is_dir() and not src_day.is_symlink() and tree(src_day) == before and not back.exists()


# ---------- lab receipt ----------

def test_extra_receipt_tool_not_found(tmp_path, monkeypatch, capsys):
    lab = make_lab(tmp_path)
    make_day(lab["src"], DAY)
    monkeypatch.setattr(fdm, "LAB_LAYOUTS", (("no_such_layout_q7",),))
    monkeypatch.chdir(tmp_path)
    assert fdm.find_receipt_tool() == ""
    code, lines, err = call(monkeypatch, capsys, lab, "--day", DAY)
    assert code == 0 and day_line(lines) == f"day {DAY}: MOVED"
    assert err.strip() == "feed_day_move: lab receipt not written: receipt tool not found"
    assert [p.name for p in lab["receipts"].iterdir() if p.name.startswith(".")] == []
