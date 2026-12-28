"""The purge, hold and pack receipts of tidy_drive_receipts, on planted labs and drives."""
import gzip
import os
import re
import signal
import stat
import subprocess
import time
import unicodedata

import pytest
import tidy_drive
from helpers_tdr import (HOLD_COLS, NEW_COLS, OLD_COLS, PREFIX, ST, ST2, Lab, old_rows, picture, put, read_cut, read_packed,
                         read_rows, write_rows)
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as hs
from standin_tdr import live_module

UTC = re.compile(r"\d{4}-?\d\d-?\d\dT\d\d:?\d\d(:?\d\d)?")


def numbers(text):
    """The whole numbers printed, with or without commas between the thousands."""
    return {int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", text)}


def plain_receipt(lab, st=ST, n=4):
    """An old plain receipt of n rows in the old four columns."""
    d = lab.drive
    rows = [[f"{d}/{PREFIX}{st}{d}/old/f{i}.bin", f"{d}/old/f{i}.bin", 100 + i, "DELETED"] for i in range(n)]
    write_rows(lab.plain_file(st), OLD_COLS, rows)
    return lab.plain_file(st).read_bytes()


# ---------- the request's examples ----------

def example_1(tmp_path, mod=None):
    lab = Lab(tmp_path / "ex1", mod=mod)
    old = lab.drive / "old"
    lab.plant_hold({old: {"a.bin": 9_000_000, "b.bin": 8_000_000, "note.md": b"n" * 100}})
    return lab, old


def test_known_example_1_purge(tmp_path):
    lab, old = example_1(tmp_path)
    code, out = lab.run("purge")
    assert code == 0
    assert f"PURGED {ST}" in out and "2 files deleted" in out and "1 small files and notes put back" in out
    folders, header, rows = read_packed(lab.purge_file())
    assert folders == [str(lab.hold_dir())]
    assert header == NEW_COLS
    assert sorted(rows) == [[f"{old}/a.bin", "9000000", "DELETED"], [f"{old}/b.bin", "8000000", "DELETED"],
                            [f"{old}/note.md", "100", "PUT_BACK"]]
    assert not any(PREFIX in cell for row in rows for cell in row)
    assert not lab.plain_file().exists() and not lab.part_file().exists()
    assert os.listdir(old) == ["note.md"] and (old / "note.md").read_bytes() == b"n" * 100
    before = picture(lab.root)
    code, out = lab.run("purge")
    assert code == 0 and "PURGED" not in out
    assert picture(lab.root) == before


def test_known_example_2_pack_then_purge_then_restore(tmp_path):
    lab = Lab(tmp_path / "ex2")
    old = lab.drive / "old"
    lab.plant_hold({old: {"left.bin": 9_000_000}})
    raw = plain_receipt(lab)
    code, out = lab.run("pack-receipts")
    assert code == 0 and "REFUSED" not in out
    assert gzip.decompress(lab.purge_file().read_bytes()) == raw
    assert not lab.plain_file().exists() and not lab.part_file().exists()
    assert {1, len(raw), lab.purge_file().stat().st_size} <= numbers(out)
    before = picture(lab.root)
    code, out = lab.run("purge")
    assert code == 0 and "PURGED" not in out
    code, out = lab.run("restore", ST)
    assert code == 1 and "REFUSED" in out and "was purged" in out
    assert picture(lab.root) == before


def test_planted_example_3_other_content_is_refused(tmp_path):
    lab = Lab(tmp_path / "ex3")
    plain_receipt(lab)
    lab.purge_file().write_bytes(gzip.compress(b"original\tbytes\tstatus\n"))
    before = picture(lab.root)
    code, out = lab.run("pack-receipts")
    assert code == 1
    assert any("REFUSED" in x and ST in x for x in out.splitlines())
    assert picture(lab.root) == before


def test_planted_one_refused_stamp_does_not_stop_the_others(tmp_path):
    """Ruling 1, point 3. The refused stamp is the first and the last one, so order cannot hide a stop."""
    lab = Lab(tmp_path / "two")
    stamps = [ST, ST2, "20261203T000000Z"]
    raws = {st: plain_receipt(lab, st, n) for n, st in enumerate(stamps, 3)}
    for st in (stamps[0], stamps[2]):
        lab.purge_file(st).write_bytes(gzip.compress(b"other"))
    code, out = lab.run("pack-receipts")
    assert code == 1
    refused = [x for x in out.splitlines() if x.startswith("REFUSED")]
    assert len(refused) == 2 and ST in refused[0] and stamps[2] in refused[1]
    for st in (stamps[0], stamps[2]):
        assert lab.plain_file(st).read_bytes() == raws[st]
        assert gzip.decompress(lab.purge_file(st).read_bytes()) == b"other"
    assert not lab.plain_file(ST2).exists()
    assert gzip.decompress(lab.purge_file(ST2).read_bytes()) == raws[ST2]


def test_planted_a_packed_file_that_cannot_be_read_is_refused(tmp_path):
    lab = Lab(tmp_path / "broken")
    raw = plain_receipt(lab)
    lab.purge_file().write_bytes(gzip.compress(raw)[:-12])
    before = picture(lab.root)
    code, out = lab.run("pack-receipts")
    assert code == 1 and "REFUSED" in out
    assert picture(lab.root) == before


# ---------- pack-receipts ----------

def test_known_both_forms_with_equal_content_lose_only_the_plain_file(tmp_path):
    lab = Lab(tmp_path / "equal")
    raw = plain_receipt(lab)
    packed = gzip.compress(raw, 1)
    lab.purge_file().write_bytes(packed)
    code, _ = lab.run("pack-receipts")
    assert code == 0
    assert lab.purge_file().read_bytes() == packed
    assert not lab.plain_file().exists()


def test_known_pack_dry_lists_and_changes_nothing(tmp_path):
    lab = Lab(tmp_path / "dry")
    for st in (ST, ST2):
        plain_receipt(lab, st)
    before = picture(lab.root)
    code, out = lab.run("pack-receipts", "--dry")
    assert code == 0 and ST in out and ST2 in out
    assert picture(lab.root) == before


def test_known_pack_counts_files_and_bytes_and_leaves_other_receipts(tmp_path):
    lab = Lab(tmp_path / "count")
    raws = [plain_receipt(lab, st, n) for st, n in ((ST, 40), (ST2, 900))]
    others = [f"HOLD_{ST}.tsv", f"RESTORE_{ST}.tsv", f"REFUSED_{ST}.tsv", f"PURGE_{ST}_KILLED_20261205T000000Z.tsv.gz"]
    for name in others:
        put(lab.receipts / name, b"path\tstatus\n")
    code, out = lab.run("pack-receipts")
    assert code == 0
    after = sum(lab.purge_file(st).stat().st_size for st in (ST, ST2))
    assert {2, sum(map(len, raws)), after} <= numbers(out)
    assert all((lab.receipts / name).read_bytes() == b"path\tstatus\n" for name in others)
    assert len(os.listdir(lab.receipts)) == len(others) + 2


def test_planted_part_of_a_killed_pack_is_written_again(tmp_path):
    lab = Lab(tmp_path / "again")
    raw = plain_receipt(lab)
    lab.part_file().write_bytes(b"half a file")
    code, _ = lab.run("pack-receipts")
    assert code == 0
    assert gzip.decompress(lab.purge_file().read_bytes()) == raw
    assert os.listdir(lab.receipts) == [lab.purge_file().name]


@settings(max_examples=40, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(raw=hs.binary(max_size=3000))
def test_property_pack_keeps_every_byte(tmp_path_factory, raw):
    lab = Lab(tmp_path_factory.mktemp("pack") / "lab")
    lab.plain_file().write_bytes(raw)
    code, _ = lab.run("pack-receipts")
    assert code == 0 and not lab.plain_file().exists()
    assert gzip.decompress(lab.purge_file().read_bytes()) == raw


# ---------- purge ----------

def test_known_every_kind_of_thing_keeps_its_own_line(tmp_path):
    lab = Lab(tmp_path / "kinds", drives=2)
    one, two = lab.drives[0] / "one", lab.drives[1] / "two"
    lab.plant_hold({one: {"big.bin": 6_000_000, "small.bin": 10, "linked.bin": 7_000_000, "taken.txt": b"held",
                          "stuck.bin": 8_000_000}, two: {"locked/x.bin": 9_000_000}})
    os.link(lab.held(one) / "linked.bin", lab.root / "other_name")
    put(one / "taken.txt", b"new")
    locked = lab.held(two) / "locked"
    os.chmod(locked, 0o555)
    real_remove = os.remove

    def remove(p, *a, **k):
        if str(p).endswith("stuck.bin"):
            raise PermissionError(1, "Operation not permitted")
        real_remove(p, *a, **k)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(tidy_drive.os, "remove", remove)
        code, out = lab.run("purge")
    assert code == 0
    folders, header, rows = read_packed(lab.purge_file())
    assert sorted(folders) == sorted(str(lab.hold_dir(ST, i)) for i in (0, 1))
    assert header == NEW_COLS
    got = {r[0]: r[1:] for r in rows}
    assert len(rows) == len(got) == 7
    assert got[f"{one}/big.bin"] == ["6000000", "DELETED"]
    assert got[f"{one}/small.bin"] == ["10", "PUT_BACK"]
    assert got[f"{one}/linked.bin"] == ["7000000", "DELETED (a hard link: the bytes stay under its other name)"]
    assert got[f"{one}/taken.txt"] == ["4", "KEPT_IN_HOLD (something is at the original path)"]
    assert got[f"{one}/stuck.bin"] == ["8000000", "FAILED (Operation not permitted; the file stays in the hold)"]
    assert got[f"{two}/locked"] == ["0", "MADE_WRITABLE (a read-only folder inside the hold)"]
    assert got[f"{two}/locked/x.bin"] == ["9000000", "DELETED"]
    assert "2 files deleted, 1 deleted as hard links" in out and "2 small files and notes put back" in out
    assert "1 folders made writable, 1 failed" in out
    assert (one / "taken.txt").read_bytes() == b"new"


def test_known_size_that_cannot_be_read_is_minus_one(tmp_path):
    lab, old = example_1(tmp_path)
    real_lstat = os.lstat

    def lstat(p, *a, **k):
        if str(p).endswith("/b.bin"):
            raise PermissionError(13, "Permission denied")
        return real_lstat(p, *a, **k)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(tidy_drive.os, "lstat", lstat)
        lab.run("purge")
    rows = {r[0]: r[1:] for r in read_packed(lab.purge_file())[2]}
    assert rows[f"{old}/b.bin"] == ["-1", "FAILED (Permission denied; the file stays in the hold)"]


def test_known_purge_dry_writes_nothing(tmp_path):
    lab, _ = example_1(tmp_path)
    before = picture(lab.root)
    code, out = lab.run("purge", "--dry")
    assert code == 0 and f"WOULD PURGE {ST}" in out and "2 files deleted" in out
    assert picture(lab.root) == before


def test_known_empty_hold_still_gets_a_receipt(tmp_path):
    lab = Lab(tmp_path / "empty")
    lab.plant_hold({lab.drive / "old": {}})
    assert lab.run("purge")[0] == 0
    folders, header, rows = read_packed(lab.purge_file())
    assert (folders, header, rows) == ([str(lab.hold_dir())], NEW_COLS, [])


def many_files(n):
    """Half go (.bin), half go back (.md), in a hold whose yes says keep = small."""
    return {f"f{i:05d}.{'md' if i % 2 else 'bin'}": b"x" for i in range(n)}


def test_known_rows_can_be_read_while_the_purge_runs(tmp_path):
    """The .part stands before the first delete, and lacks at most the last 1,000 rows at any time."""
    lab = Lab(tmp_path / "flush")
    lab.plant_hold({lab.drive / "old": many_files(5200)}, keep="small")
    real = {"remove": os.remove, "rename": os.rename}
    done, seen = [], []

    def wrap(name):
        def act(p, *a, **k):
            if f"/{PREFIX}" in str(p) and "/old/" in str(p):
                assert lab.part_file().exists()
                if len(done) in (1000, 2000, 2700, 5199):
                    seen.append((len(done), len(read_cut(lab.part_file())[2])))
                done.append(str(p))
            return real[name](p, *a, **k)
        return act

    with pytest.MonkeyPatch.context() as mp:
        for name in real:
            mp.setattr(tidy_drive.os, name, wrap(name))
        assert lab.run("purge")[0] == 0
    assert len(done) == 5200 and len(seen) == 4
    assert all(n - 1000 <= rows <= n for n, rows in seen), seen
    assert len(read_packed(lab.purge_file())[2]) == 5200


def test_planted_receipt_that_does_not_read_back(tmp_path):
    """The receipt's file is emptied under the running purge: its rows cannot be counted at the end."""
    lab = Lab(tmp_path / "spoiled")
    lab.plant_hold({lab.drive / "old": many_files(3000)}, keep="small")
    real_remove, count = os.remove, []

    def remove(p, *a, **k):
        count.append(1)
        if len(count) == 1400:                     # 1,400 of 1,500 deletes: two flushes or more are on disk
            os.truncate(lab.part_file(), 0)
        real_remove(p, *a, **k)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(tidy_drive.os, "remove", remove)
        code, out = lab.run("purge")
    assert code == 1
    assert lab.part_file().exists()
    assert not lab.purge_file().exists() and not lab.plain_file().exists()
    assert any(ST in x and not x.startswith("PURGED") for x in out.splitlines())


def test_known_part_of_a_killed_purge_is_set_aside(tmp_path):
    lab, old = example_1(tmp_path)
    half = gzip.compress(b"# hold x\noriginal\tbytes\tstatus\n")[:-8]
    lab.part_file().write_bytes(half)
    assert lab.run("purge")[0] == 0
    (killed,) = lab.killed_files()
    assert re.fullmatch(rf"PURGE_{ST}_KILLED_\d{{8}}T\d{{6}}Z\.tsv\.gz", killed.name)
    assert killed.read_bytes() == half
    assert len(read_packed(lab.purge_file())[2]) == 3 and not lab.part_file().exists()
    assert os.listdir(old) == ["note.md"]


@pytest.mark.parametrize("name", [f"PURGE_{ST}.tsv.gz.part", f"PURGE_{ST}_KILLED_20261203T000000Z.tsv.gz"])
def test_known_a_killed_purge_never_counts_as_purged(tmp_path, name):
    lab, old = example_1(tmp_path)
    (lab.receipts / name).write_bytes(b"half")
    code, out = lab.run("restore", ST)
    assert code == 0 and "was purged" not in out
    assert sorted(os.listdir(old)) == ["a.bin", "b.bin", "note.md"]


@pytest.mark.parametrize("name", [f"PURGE_{ST}.tsv.gz", f"PURGE_{ST}.tsv"])
def test_known_a_stamp_with_a_purge_receipt_is_taken(tmp_path, name):
    """A second hold in the same second would mix with the purged one: both forms keep the stamp taken."""
    lab = Lab(tmp_path / "stamp")
    (lab.receipts / name).write_bytes(b"")
    given_out = [ST, ST, ST2]
    with lab.patched() as mp:
        mp.setattr(tidy_drive, "stamp", lambda *_: given_out.pop(0) if len(given_out) > 1 else given_out[0])
        mp.setattr(tidy_drive.time, "sleep", lambda *_: None)
        assert tidy_drive.free_stamp() == ST2


def wait_and_kill(cmd, ready):
    """Starts the command and sends SIGKILL as soon as ready() holds."""
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as child:
        end = time.monotonic() + 120
        while not ready() and child.poll() is None and time.monotonic() < end:
            time.sleep(0.002)
        child.send_signal(signal.SIGKILL)
        said = child.communicate()[0]
    assert child.returncode == -signal.SIGKILL, said[-2000:]


def test_recount_purge_killed_half_way(tmp_path):
    n = 30_000
    lab = Lab(tmp_path / "killed")
    old = lab.drive / "old"
    names = many_files(n)
    lab.plant_hold({old: names}, keep="small")
    held = lab.held(old)
    wait_and_kill(lab.child_command("purge"), lambda: len(os.listdir(held)) < n - 6000)
    left = set(os.listdir(held))
    gone = set(names) - left
    assert 6000 < len(gone) < n, "the kill came too late to show anything"
    assert not lab.purge_file().exists() and not lab.plain_file().exists()
    first = read_cut(lab.part_file())[2]
    in_part = {os.path.basename(r[0]) for r in first}
    assert len(in_part) == len(first) and in_part <= gone
    assert len(gone - in_part) <= 1000
    for orig, size, status in first:
        assert (size, status) == ("1", "PUT_BACK" if os.path.exists(orig) else "DELETED")

    assert lab.run("purge")[0] == 0
    (killed,) = lab.killed_files()
    assert read_cut(killed)[2] == first
    second = read_packed(lab.purge_file())[2]
    assert {os.path.basename(r[0]) for r in second} == left and len(second) == len(left)
    assert set(os.listdir(old)) == {x for x in names if x.endswith(".md")}


NAMES = hs.text(alphabet="ab\t\"\n\r#' é.", min_size=1, max_size=8).filter(lambda x: x not in (".", ".."))


def check_names_come_back(lab, names):
    """What the receipt says of each odd name against what stands on the drives afterwards."""
    trees = {d / "old": {x: (6_000_000 if i % 3 == 0 else 5) for i, x in enumerate(names)} for d in lab.drives}
    lab.plant_hold(trees)
    before = {str(d / "old") + "/" + x: size for d in lab.drives for x, size in trees[d / "old"].items()}
    assert lab.run("purge")[0] == 0
    folders, header, rows = read_packed(lab.purge_file())
    assert header == NEW_COLS and sorted(folders) == sorted(str(lab.hold_dir(ST, i)) for i in range(len(lab.drives)))
    want = [[str(lab.held(p)), p, str(size), "PUT_BACK" if os.path.lexists(p) else "DELETED"] for p, size in before.items()]
    assert sorted(old_rows(folders, rows)) == sorted(want)
    assert sum(r[3] == "DELETED" for r in want) == sum(size == 6_000_000 for size in before.values())


def test_known_hard_names_on_two_drives(tmp_path):
    check_names_come_back(Lab(tmp_path / "names", drives=2),
                          ["a\tb", "c\nd", "e\n#f", 'g"h', "i\rj", "# hold k", "'l'", " m ", "n\r\no", '"', "é"])


@settings(max_examples=60, deadline=None)
@given(names=hs.lists(NAMES, min_size=1, max_size=8, unique_by=lambda x: unicodedata.normalize("NFC", x).casefold()))
def test_property_any_name_comes_back_from_the_receipt(tmp_path_factory, names):
    check_names_come_back(Lab(tmp_path_factory.mktemp("names") / "lab", drives=2), names)


def test_recount_the_live_file_gives_the_same_rows_and_words(tmp_path):
    """The live tool on a twin lab: its four old columns and its printed lines, against the new one's."""
    said, rows = [], []
    for name, mod in (("twin_a", live_module()), ("twin_b", tidy_drive)):
        lab = Lab(tmp_path / name, drives=2, mod=mod)
        one, two = (d / "t" for d in lab.drives)
        lab.plant_hold({one: {"a.bin": 6_000_000, "sub/b.md": 20, "sub/c.bin": 30}, two: {"d.bin": 7_000_000}})
        lab.plant_hold({one: {"e.bin": 40, "e.toml": 50}}, st=ST2, keep="notes")
        os.chmod(lab.held(one) / "sub", 0o555)
        dry = lab.run("purge", "--dry")
        real = lab.run("purge")
        said.append([[x.replace(str(lab.root), "") for x in (out).splitlines() if "PURGE" in x or x.startswith("purge")]
                     for _, out in (dry, real)] + [dry[0], real[0]])
        got = []
        for st in (ST, ST2):
            if mod is tidy_drive:
                folders, _, new = read_packed(lab.purge_file(st))
                got += old_rows(folders, new)
            else:
                got += read_rows(lab.plain_file(st))[1]
        rows.append(sorted([x.replace(str(lab.root), "") for x in r] for r in got))
    assert len(rows[0]) == 7
    assert rows[0] == rows[1]
    assert said[0] == said[1]


# ---------- hold and restore ----------

def plant_paths(lab, n):
    paths = [lab.drives[i % len(lab.drives)] / "new" / f"p{i:04d}.bin" for i in range(n)]
    for p in paths:
        put(p, p.name.encode())
    return sorted(paths, key=str)


def test_known_hold_writes_its_receipt_twice_and_one_line_per_move(tmp_path):
    lab = Lab(tmp_path / "hold")
    paths = plant_paths(lab, 12)
    real_rename, seen = os.rename, []

    def rename(a, b, *x, **k):
        if "/new/" in str(a):
            (receipt,) = lab.receipts.glob("HOLD_*.tsv")
            logs = list(lab.receipts.glob("HOLDLOG_*.tsv"))
            log = [r for p in logs for r in [read_rows(p)] for r in [r[0], *r[1]] if r[0] != "path"] if (
                logs and logs[0].stat().st_size) else []
            seen.append((receipt.stat().st_mtime_ns, {r[9] for r in read_rows(receipt)[1]}, log))
            if str(a).endswith("p0005.bin"):
                raise PermissionError(1, "Operation not permitted")
        return real_rename(a, b, *x, **k)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(tidy_drive.os, "rename", rename)
        code, out = lab.run("hold", lab.yes(paths))
    assert code == 1 and "FAILED" in out                        # one path failed, as today
    assert len(seen) == 12
    assert len({x[0] for x in seen}) == 1 and all(x[1] == {"PLANNED"} for x in seen)
    for i, (_, _, log) in enumerate(seen):
        assert [r[0] for r in log] == [str(p) for p in paths[:i]]
        assert all(len(r) == 3 and UTC.match(r[2]) for r in log)
        assert all(r[1].startswith("FAILED") if r[0].endswith("p0005.bin") else r[1] == "HELD" for r in log)
    st = lab.hold_stamp()
    assert os.listdir(lab.receipts) == [f"HOLD_{st}.tsv"]
    header, rows = read_rows(lab.receipts / f"HOLD_{st}.tsv")
    assert header == HOLD_COLS and [r[0] for r in rows] == [str(p) for p in paths]
    for r in rows:
        assert r[1] == str(lab.held(r[0], st))
        failed = r[0].endswith("p0005.bin")
        assert r[9].startswith("FAILED (Operation not permitted") if failed else r[9] == "HELD"
        assert os.path.exists(r[0]) == failed and os.path.exists(r[1]) != failed


class Killed(BaseException):
    pass


@pytest.mark.parametrize("after_the_move", [False, True])
@pytest.mark.parametrize("then", ["restore", "purge"])
def test_known_a_stopped_hold_can_be_restored_and_purged(tmp_path, monkeypatch, after_the_move, then):
    """Stopped at the 8th move: before it, or between the move and its log line. The rest of hold never runs."""
    lab = Lab(tmp_path / "stopped", drives=2, hold_hours=0)
    paths = plant_paths(lab, 12)
    yes = lab.yes(paths, keep="small")
    real_rename, moves = os.rename, []

    def rename(a, b, *x, **k):
        if "/new/" in str(a):
            moves.append(a)
            if len(moves) == 8:
                if after_the_move:
                    real_rename(a, b, *x, **k)
                raise Killed
        return real_rename(a, b, *x, **k)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(tidy_drive.os, "rename", rename)
        with pytest.raises(Killed):
            lab.run("hold", yes)
    st, moved = lab.hold_stamp(), paths[:8 if after_the_move else 7]
    assert all(lab.held(p, st).exists() and not p.exists() for p in moved)
    if then == "restore":
        code, _ = lab.run("restore", st)
        assert code == 0
        assert all(p.read_bytes() == p.name.encode() for p in paths)
        assert read_rows(lab.receipts / f"RESTORE_{st}.tsv") == (["path", "status"], [[str(p), "RESTORED"] for p in moved])
    else:
        code, _ = lab.run("purge")
        assert code == 0
        assert sorted(read_packed(lab.purge_file(st))[2]) == [[str(p), "9", "DELETED"] for p in moved]
        assert [p.exists() for p in paths] == [p not in moved for p in paths]


def test_recount_hold_killed_half_way(tmp_path):
    lab = Lab(tmp_path / "killed_hold", drives=2)
    paths = plant_paths(lab, 8000)
    cmd = lab.child_command("hold", lab.yes(paths))
    wait_and_kill(cmd, lambda: not paths[1500].exists())
    moved = [p for p in paths if not p.exists()]
    assert 1500 < len(moved) < len(paths), "the kill came too late to show anything"
    st = lab.hold_stamp()
    assert all(lab.held(p, st).exists() for p in moved)
    code, _ = lab.run("restore", st)
    assert code == 0
    assert all(p.read_bytes() == p.name.encode() for p in paths)


def test_known_path_inside_a_held_folder_is_skipped(tmp_path):
    """The check against folders above, at any depth; a name that only starts alike is another path."""
    lab = Lab(tmp_path / "above")
    for name in ("a/b/c/d.bin", "a/x.bin", "a.b/y.bin", "ab/z.bin"):
        put(lab.drive / "top" / name, 10)
    top = lab.drive / "top"
    code, out = lab.run("hold", lab.yes([top / "a", top / "a" / "b" / "c" / "d.bin", top / "a.b", top / "ab", top / "ab"]))
    assert code == 0
    rows = read_rows(lab.receipts / f"HOLD_{lab.hold_stamp()}.tsv")[1]
    assert [r[0] for r in rows] == sorted(str(top / x) for x in ("a", "a.b", "ab"))
    skipped = [x for x in out.splitlines() if x.startswith("SKIPPED")]
    assert len(skipped) == 2
    assert f"SKIPPED {top}/a/b/c/d.bin: already held with a folder above it" in skipped
    assert f"SKIPPED {top}/ab: already held with {top}/ab" in skipped


def test_known_other_receipts_and_the_open_folder_stay_as_they_are(tmp_path):
    lab = Lab(tmp_path / "others")
    put(lab.ops / "open" / "OPEN_20261201T000000Z.txt", b"/some/file\n")
    opened = picture(lab.ops / "open")
    missing = lab.drive / "not_there"
    code, _ = lab.run("hold", lab.yes([missing]))
    assert code == 1
    (refused,) = lab.receipts.glob("REFUSED_*.tsv")
    assert read_rows(refused) == (["path", "reason", "yes_file"],
                                  [[str(missing), "does not exist", "YES_owner_20261130T120000Z.tsv"]])
    put(lab.drive / "there.bin", 10)
    put(lab.drive / "there2.bin", 10)
    before = picture(lab.drive)
    both = lab.yes([lab.drive / "there.bin", lab.drive / "there2.bin"])
    assert lab.run("hold", both, "--dry")[0] == 0
    assert picture(lab.drive) == before and os.listdir(lab.receipts) == [refused.name]
    assert lab.run("hold", both)[0] == 0
    st = lab.hold_stamp()
    put(lab.drive / "there.bin", 3)
    code, _ = lab.run("restore", st)
    assert code == 1
    assert read_rows(lab.receipts / f"RESTORE_{st}.tsv") == (
        ["path", "status"], [[f"{lab.drive}/there.bin", "REFUSED"], [f"{lab.drive}/there2.bin", "RESTORED"]])
    assert picture(lab.ops / "open") == opened


def test_known_a_receipt_is_a_plain_file_the_owner_can_read(tmp_path):
    """Nothing but the receipt is left after a purge, and it opens for its owner."""
    lab, _ = example_1(tmp_path)
    lab.run("purge")
    assert sorted(os.listdir(lab.receipts)) == [f"HOLD_{ST}.tsv", lab.purge_file().name]
    assert stat.S_ISREG(lab.purge_file().stat().st_mode) and os.access(lab.purge_file(), os.R_OK)
