"""T3 extra tests of tidy_drive_release_keep (tester2, 2026-12-15): the planted faults the keeper's run of 15 Dec 15:08Z
named as surviving, each caught by what the tool must do (card R5, R7, R14, R16; the settings and the reach).

hold_rows_now 315 (the REFUSED receipt's header) and 375 (the screen file of a hold with more than SCREEN_LINES paths),
purge_line 22 (bytes of the rows kept in the hold), reach_reason 16 (settings with no reach), settings 10 (the file
it opens is team.toml, by its exact name: the lab disk finds a name in any case), NameFinder 5 (a path asked with a
trailing slash), Tally 2 (a fresh tally has freed nothing). Every test runs in this process on temp folders.
"""
import io
import os
import pathlib
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_tidy_drive_release_keep as K  # noqa: E402

T = K.T


def quiet_lab(monkeypatch, tmp_path):
    """OPS and LAB in the temp folder; no open files and no watched texts, so only the yes rows decide."""
    monkeypatch.setattr(T, "LAB", str(tmp_path))
    monkeypatch.setattr(T, "OPS", str(tmp_path / "ops" / "tidy"))
    monkeypatch.setattr(T, "open_paths", lambda s: [])
    monkeypatch.setattr(T, "watched_texts", lambda s: [])
    return tmp_path / "ops" / "tidy"


def test_extra_refused_receipt_names_its_columns(monkeypatch, tmp_path, capsys):
    """hold_rows_now 315: a hold whose every row is refused keeps the refusals in REFUSED_<stamp>.tsv with the columns
    path, reason, yes_file (the hourly check reads them by these names)."""
    ops = quiet_lab(monkeypatch, tmp_path)
    rows = [{"path": "/Volumes/D/data/a", "owner": "", "said_utc": "", "said_by": "", "yes_file": "YES_x.tsv"}]
    code, cut = T.hold_rows_now(rows, {"reach": ["/Volumes/D"]}, False, "hold", 0)
    assert (code, cut) == (1, "")
    names = sorted(os.listdir(ops / "receipts"))
    assert len(names) == 1 and names[0].startswith("REFUSED_") and names[0].endswith(".tsv"), names
    lines = (ops / "receipts" / names[0]).read_text().splitlines()
    assert lines == ["path\treason\tyes_file",
                     "/Volumes/D/data/a\tthe yes names no owner, time or who said it\tYES_x.tsv"]
    assert "hold: nothing held; 1 refused; the refusals are kept in ops/tidy/receipts/" in capsys.readouterr().out


def test_extra_big_hold_writes_its_lines_to_hold_lines_file(monkeypatch, tmp_path, capsys):
    """hold_rows_now 375: a hold of more than SCREEN_LINES paths writes every line to ops/tidy/checks/HOLD_LINES_<stamp>.txt,
    named exactly so."""
    ops = quiet_lab(monkeypatch, tmp_path)
    monkeypatch.setattr(T, "all_reasons", lambda *a, **k: None)
    drive = tmp_path / "drive"
    (drive / "data").mkdir(parents=True)
    rows = []
    for i in range(T.SCREEN_LINES + 1):
        f = drive / "data" / f"f{i:02d}.bin"
        f.write_bytes(b"x")
        rows.append({"path": str(f), "owner": "baker", "said_utc": "2026-12-15T00:00Z", "said_by": "owner",
                     "yes_file": "YES_x.tsv"})
    code, _ = T.hold_rows_now(rows, {"reach": [str(drive)]}, False, "hold", 0)
    assert code == 0
    st = [n[5:-4] for n in os.listdir(ops / "receipts") if n.startswith("HOLD_")]
    assert len(st) == 1, st
    assert sorted(os.listdir(ops / "checks")) == [f"HOLD_LINES_{st[0]}.txt"]
    held = (ops / "checks" / f"HOLD_LINES_{st[0]}.txt").read_text().splitlines()
    assert len(held) == T.SCREEN_LINES + 1 and all(x.startswith("HELD ") for x in held)
    assert f"HOLD_LINES_{st[0]}.txt" in capsys.readouterr().out


def test_extra_purge_line_counts_bytes_kept_in_the_hold():
    """purge_line 22: the bytes put back include the rows kept in the hold, not only the ones put back."""
    out = [["h1", "/o/1", 2_000_000_000, "KEPT_IN_HOLD (a reader)"],
           ["h2", "/o/2", 500_000_000, "PUT_BACK"],
           ["h3", "/o/3", 7, "DELETED"]]
    line = T.purge_line("20261215T000000Z", out, T.Tally(), False)
    assert "2 small files and notes put back (2.50 GB)" in line, line
    assert "1 files deleted" in line


def test_extra_fresh_tally_has_freed_nothing():
    """Tally 2: a hold's tally starts at 0 bytes freed; 49,999,999 bytes then print as 0.0 GB, not 0.1 GB."""
    t = T.Tally()
    assert (t.freed, t.small_del, t.notes_rows, t.linked, t.inodes) == (0, 0, 0, {}, set())
    t.freed += 49_999_999
    assert T.purge_line("20261215T000000Z", [], t, True).startswith("WOULD PURGE 20261215T000000Z: 0.0 GB freed")


def test_extra_reach_reason_with_no_reach_setting():
    """reach_reason 16: settings with no reach list refuse every path as outside the reach (no crash)."""
    assert T.reach_reason("/Volumes/D/data/a", {}) == "outside the reach"
    assert T.reach_reason("/Volumes/D/data/a", {}, must_exist=False) == "outside the reach"


def test_extra_settings_opens_team_toml_by_its_exact_name(monkeypatch, tmp_path):
    """settings 10: the settings come from <lab>/team.toml, that exact name (the lab disk would also find TEAM.TOML)."""
    (tmp_path / "team.toml").write_text('[tidy_drive]\nreach = ["/Volumes/D"]\n')
    asked = []

    def spy(path, *_a, **_k):
        asked.append(path)
        return io.BytesIO(pathlib.Path(path).read_bytes())

    monkeypatch.setattr(T, "open", spy, raising=False)
    assert T.settings(str(tmp_path)) == {"reach": ["/Volumes/D"]}
    assert asked == [os.path.join(str(tmp_path), "team.toml")]


def test_extra_name_finder_path_with_trailing_slash():
    """NameFinder 5: a path asked with a trailing slash is known by its own last name and parent, and found by them."""
    nf = T.NameFinder(["/Volumes/D/data/foo/"])
    assert nf.by_name == {"foo": [("/Volumes/D/data/foo/", "data/")]}
    assert nf.named_in('x = "data/foo"\n') == {"/Volumes/D/data/foo/"}
    assert nf.named_in('x = "data/foobar"\n') == set()
