"""T3 extra tests of tidy_drive_notes_only (tester5, 2026-12-10): the 14 planted faults that survived the outside run
of 18:48:27Z. Each test checks what the tool prints or writes exactly where a fault changed it: the refused counts,
the GB figures (a byte count shown in GB is small), the keep column's default, the keep = notes line, the snapshot's
seconds, the purge wait's default, the sandbox's home and missing reach, the never list's trailing slash and the
owner's registration as the purge word. Loaded in-process as test_extra_lines.py loads the tool.
"""
import json
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_extra_lines as L  # noqa: E402
import test_extra_srcname as N  # noqa: E402
from test_tidy_drive_notes_only import Lab, put  # noqa: E402


@pytest.fixture
def lab():
    lab = Lab()
    yield lab
    lab.done()


@pytest.fixture
def mod(lab, monkeypatch):
    m = N.load(lab)
    monkeypatch.setattr(m, "open_paths", lambda s=None: [])
    return m


def test_extra_survivors_ask_default_keep_counts_and_lines(mod, lab, capsys):
    s = mod.settings()
    good = os.path.join(lab.drv, "ask", "g")
    put(os.path.join(good, "small.bin"), 200)
    rc = mod.cmd_ask("owner", "why", ["/elsewhere/x", "/elsewhere/y", good], s)
    out = capsys.readouterr().out
    assert rc == 1
    assert "; 2 refused" in out and "-2 refused" not in out
    assert "keep = notes" not in out
    assert "0.00 GB go back as small files" in out
    adir = os.path.join(mod.OPS, "asks")
    files = [f for f in os.listdir(adir) if f.startswith("ASK_owner_")]
    assert len(files) == 1
    rows = mod.read_tsv(os.path.join(adir, files[0]), ["path", "keep"])
    assert [(r["path"], r["keep"]) for r in rows] == [(good, "")]


def test_extra_survivors_purge_view_line_back_in_gb(mod, tmp_path):
    f = tmp_path / "small.bin"
    put(str(f), 200)
    v = mod.PurgeView({"keep_small_mb": 5})
    v.add(0, str(f))
    assert v.back > 0
    assert "0.00 GB go back as small files" in v.line(1)


def test_extra_survivors_openfiles_says_the_set_seconds(mod, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(mod, "OPEN_DIR", str(tmp_path / "open"))
    monkeypatch.setattr(mod, "lsof_view", lambda: (["/a"], True, 3, 3))
    assert mod.cmd_openfiles({"open_snapshot_seconds": 77}) == 0
    assert "a hold may use it for 77 s" in capsys.readouterr().out


def test_extra_survivors_release_counts_every_bad_row(mod, lab, capsys):
    rel = os.path.join(lab.drv, "rel2")
    os.makedirs(rel)
    lst = L.write(os.path.join(lab.tmp, "lists", "REL2.tsv"),
                  "path\ttime_utc\nrel/x\t2026-12-10T00:00Z\nrel/y\t2026-12-10T00:00Z\n")
    s = dict(mod.settings(), release=[{"seat": "doc", "list": lst, "roots": [rel], "said": "owner, once"}])
    assert mod.cmd_release(s, dry=True) == 1
    assert "release: nothing to hold; 2 refused" in capsys.readouterr().out


def test_extra_survivors_hold_other_drive_counts_both(mod, lab, monkeypatch, capsys):
    s = mod.settings()
    p1 = os.path.join(lab.drv, "od1")
    p2 = os.path.join(lab.drv, "od2")
    put(os.path.join(p1, "x.bin"), 10)
    put(os.path.join(p2, "x.bin"), 10)
    real = os.stat

    def stat_(q, *a, **k):
        if q == lab.drv:
            return types.SimpleNamespace(st_dev=-5)
        return real(q, *a, **k)
    monkeypatch.setattr(os, "stat", stat_)
    rc = mod.hold_core([L.row(p1), L.row(p2)], s, False, "hold")
    monkeypatch.setattr(os, "stat", real)
    assert rc == 1
    assert "hold: nothing held; 2 refused" in capsys.readouterr().out


def test_extra_survivors_dry_hold_shows_gb(mod, lab, capsys):
    s = mod.settings()
    p = os.path.join(lab.drv, "dry1")
    put(os.path.join(p, "x.bin"), 1000)
    assert mod.hold_core([L.row(p)], s, True, "hold") == 0
    assert f"WOULD HOLD {p} (0.00 GB, owner o)" in capsys.readouterr().out


def test_extra_survivors_hold_wait_defaults_to_24_h(mod, lab, capsys):
    s = dict(mod.settings())
    s.pop("hold_hours", None)
    p = os.path.join(lab.drv, "wait1")
    put(os.path.join(p, "x.bin"), 10)
    assert mod.hold_core([L.row(p)], s, False, "hold") == 0
    assert "purge after 24 h" in capsys.readouterr().out


def test_extra_survivors_sandbox_home_and_no_reach(mod, tmp_path, capsys):
    out = str(tmp_path / "sb.json")
    assert mod.cmd_sandbox(out, {"never": []}) == 0
    with open(out, encoding="utf-8") as f:
        conf = json.load(f)
    deny = conf["sandbox"]["filesystem"]["denyRead"]
    assert os.path.join(os.path.expanduser("~"), ".ssh") in deny
    assert capsys.readouterr().out == ""


def test_extra_survivors_never_strips_only_slashes(mod):
    s = {"never": ["/a/bX/"]}
    assert mod.never_reason("/a/b", s) is None
    assert mod.never_reason("/a/bX/c", s) == "on the never list (/a/bX)"


def test_extra_survivors_purge_line_put_back_in_gb(mod):
    out = [["/h/x/note.md", "/x/note.md", 4096, "PUT_BACK"]]
    line = mod.purge_line("20261201T000000Z", out, mod.Tally(), False)
    assert "1 small files and notes put back (0.00 GB)" in line


def test_extra_survivors_purge_now_by_registered_seat(mod, lab):
    st = "20261106T000000Z"
    L.receipt(mod, st, [[os.path.join(lab.drv, "p"), "-", "0", "PLANNED", "RELEASE_doc.tsv"]])
    reg = {"seat": "doc", "list": "/l/REL.tsv", "roots": ["/r"], "said": "owner, once"}
    assert mod.purge_now(st, {"release": [reg]}) is True
    assert mod.purge_now(st, {"release": [dict(reg, seat="pix")]}) is False
