"""T3 extra tests (tester8, 2026-12-12): the lines no T2 test ran.

Lines 46, 65, 68: argument faults exit 2 before any day runs (answers.toml command; module docstring).
Lines 124-125: a live part whose index.json cannot be read is copied byte for byte with index_json no, codes 0
and rules_version empty (Design, Never recompute: HL values are never opened as data).
Line 131: a lab day with no folder yet has no other parts to keep (other_parts_same 0).
Line 255: the module run as a script exits with main's code.
"""
import json
import runpy
import shutil
import sys

import pytest

import test_hl_into_lab_days as T

DAY = 20261210


@pytest.fixture
def w(tmp_path):
    return T.World(tmp_path)


@pytest.mark.parametrize("bad", ["20261131", "20260229", "20261200", "20261232"])
def test_extra_bad_day_of_month(monkeypatch, w, bad):
    w.day(DAY)
    rc = T.run_tool(monkeypatch, w.argv([bad]))
    assert rc == 2
    assert not w.out.exists() or not any(w.out.iterdir())


def test_extra_leap_day_allowed_by_parser():
    assert T.hl_into_lab_days.parse_day("20280229") == 20280229
    with pytest.raises(T.hl_into_lab_days.ArgFault):
        T.hl_into_lab_days.parse_day("20270229")


@pytest.mark.parametrize("parts", [",", "X1.HLPX,X1.HLPX", "../X1.HLPX", ".hidden", "a/b"])
def test_extra_bad_parts(monkeypatch, w, parts):
    w.day(DAY)
    before = T.tree(w.lab)
    argv = w.argv([DAY])
    argv[argv.index("--parts") + 1] = parts
    rc = T.run_tool(monkeypatch, argv)
    assert rc == 2
    assert T.tree(w.lab) == before
    assert not w.out.exists()


def test_extra_out_is_a_file(monkeypatch, w):
    w.day(DAY)
    w.out.write_text("not a folder")
    before = T.tree(w.lab)
    rc = T.run_tool(monkeypatch, w.argv([DAY]))
    assert rc == 2
    assert w.out.read_text() == "not a folder"
    assert T.tree(w.lab) == before


@pytest.mark.parametrize("text", ["not json {", json.dumps({"part": "X1.HLPX", "readings": {}}), "[]"])
def test_extra_unreadable_index_copied_as_is(monkeypatch, w, text):
    w.day(DAY)
    src = w.live / f"day={DAY}" / "X1.HLPX"
    (src / "index.json").write_text(text)
    rc = T.run_tool(monkeypatch, w.argv([DAY]))
    assert rc == 0
    r = T.receipt(w.out, DAY)
    row = r["X1.HLPX"]
    assert row["verdict"] == "COPIED"
    assert row["index_json"] == "no"
    assert row["codes"] == 0
    assert row["rules_version"] == ""
    assert row["bytes"] == T.recount_bytes(src)
    assert row["sha16"] == T.recount_sha16(src)
    T.same_files(src, w.lab / f"day={DAY}" / "X1.HLPX")
    good = r["X1.HLFLOWX"]
    assert good["index_json"] == "yes"
    assert good["codes"] == T.CODES["X1.HLFLOWX"]
    assert good["rules_version"] == T.RULES_VERSION


def test_extra_lab_day_folder_absent(monkeypatch, w):
    w.day(DAY)
    shutil.rmtree(w.lab / f"day={DAY}")
    rc = T.run_tool(monkeypatch, w.argv([DAY]))
    assert rc == 0
    r = T.receipt(w.out, DAY)
    assert sorted(r) == sorted(T.PARTS)
    for part in T.PARTS:
        assert r[part]["verdict"] == "COPIED"
        assert r[part]["other_parts_same"] == 0
        T.same_files(w.live / f"day={DAY}" / part, w.lab / f"day={DAY}" / part)
    assert sorted(p.name for p in (w.lab / f"day={DAY}").iterdir()) == sorted(T.PARTS)


@pytest.mark.parametrize("ok", [True, False])
def test_extra_run_as_script(monkeypatch, w, ok):
    w.day(DAY)
    argv = w.argv([DAY] if ok else ["2026121"])
    monkeypatch.setattr(sys, "argv", [str(T.TOOL)] + argv)
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(T.TOOL), run_name="__main__")
    assert e.value.code == (0 if ok else 2)
    if ok:
        assert T.receipt(w.out, DAY)["X1.HLPX"]["verdict"] == "COPIED"
