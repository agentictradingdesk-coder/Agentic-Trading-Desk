"""T3 extra tests of tidy_drive_release_keep (tester2, 2026-12-15): the lines no locked test ran (keeper record 14:5xZ, 71 %).

src/tidy_drive.py is the whole live tools/disk/tidy_drive.py with one change in cmd_release, so the branches it keeps are
the ones the parent edition's own T3 extra tests ran (testlab/tools/tidy_drive_readers/tests/test_extra_t3*.py). They are
loaded here unchanged and run on this edition's module: the readers' test module they import is this tool's T2 copy of it
(its tidy_drive is this src, its planted lab gets one harmless code file, builder dispute 15 Dec 14:47Z). Nothing here
touches a real drive.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_tidy_drive_release_keep as K  # noqa: E402

sys.modules["test_tidy_drive_readers"] = K.R
PARENT_TESTS = os.path.join(K.find_home("tidy_drive_readers"), "tests")
E = K.load(os.path.join(PARENT_TESTS, "test_extra_t3.py"), "test_extra_t3")
sys.modules["test_extra_t3"] = E
S = K.load(os.path.join(PARENT_TESTS, "test_extra_t3_survivors.py"), "parent_extra_t3_survivors")
L = K.load(os.path.join(PARENT_TESTS, "test_extra_t3_last7.py"), "parent_extra_t3_last7")

lab, mod = E.lab, E.mod
for _m in (E, S, L):
    for _k, _v in vars(_m).items():
        if _k.startswith("test_extra_") and callable(_v):
            globals()["test_extra_parent_" + _k[len("test_extra_"):]] = _v
del globals()["test_extra_parent_hold_core_other_drive"]   # its lab has no code file: rewritten below with one


def test_extra_hold_core_other_drive_with_one_code_file(mod, lab, monkeypatch, capsys):
    """The parent's case, its planted code root given one harmless file first (the live base's R16, dispute 14:47Z)."""
    K.one_code_file(lab)
    s = mod.settings()
    ps = [os.path.join(lab.drv, n) for n in ("od1", "od2")]
    for p in ps:
        E.put(os.path.join(p, "x.bin"), 10)
    real = os.stat

    def stat_(q, *a, **k):
        if q == lab.drv:
            return E.types.SimpleNamespace(st_dev=-5)
        return real(q, *a, **k)
    monkeypatch.setattr(os, "stat", stat_)
    rc = mod.hold_core([E.row(p) for p in ps], s, False, "hold")
    monkeypatch.setattr(os, "stat", real)
    assert rc == 1
    out = capsys.readouterr().out
    head = "".join(f"REFUSED {p}: not on the same drive as {lab.drv} (a hold is a rename, never a copy)\n" for p in ps)
    assert out.startswith(head), out
    # the live base (the edition's today) names the file it keeps the refusals in
    assert re.fullmatch(r"hold: nothing held; 2 refused; the refusals are kept in "
                        r"ops/tidy/receipts/REFUSED_\d{8}T\d{6}Z\.tsv\n", out[len(head):]), out
