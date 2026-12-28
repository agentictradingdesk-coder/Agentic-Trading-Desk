"""T3 extra tests of tidy_drive_notes_only (tester5, 2026-12-10): the same claims as the locked tests, run in-process.

The locked tests start the tool as a separate program, so the line count saw 0% of src/tidy_drive.py. Here the tool's own
source is compiled under its src file name (so the line count and the planted faults see it) and run with __file__ set to
the planted lab's copy (lab/tools/tidy_drive.py), so LAB, OPS and APPROVED are the planted lab's, as in a real run.
The planted lab is the locked test file's Lab class, unchanged. Nothing touches ${DATA_DRIVE} (card R6).
"""
import contextlib
import io
import json
import os
import sys
import time
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_tidy_drive_notes_only import ARCH, PARQ, SEARCH_LINE, SRC, Lab, put, read_tsv, status_of  # noqa: E402


def _moved(value, old, new):
    """A string (or a tuple of strings) under the old lab, moved under the planted lab."""
    if isinstance(value, str) and (value == old or value.startswith(old + os.sep)):
        return new + value[len(old):]
    if isinstance(value, tuple) and value and all(isinstance(v, str) for v in value):
        return tuple(_moved(v, old, new) for v in value)
    return value


def load(lab):
    """The tool's src as a module whose __file__ is SRC, with its lab globals and defaults the planted lab's (ruling 6)."""
    mod = types.ModuleType("tidy_drive_direct")
    mod.__file__ = SRC
    with open(SRC, encoding="utf-8") as f:
        code = compile(f.read(), SRC, "exec")
    exec(code, mod.__dict__)
    old = mod.LAB
    real = os.path.abspath(os.path.join(lab.lab, "tools", "tidy_drive.py"))
    if os.path.islink(real):
        real = os.path.normpath(os.path.join(os.path.dirname(real), os.readlink(real)))
    new = os.path.dirname(os.path.dirname(real))
    for name, value in list(vars(mod).items()):
        if not name.startswith("__"):
            setattr(mod, name, _moved(value, old, new))
    mod._REAL = real
    mod._TOOLFILE = real
    for value in list(vars(mod).values()):
        if isinstance(value, types.FunctionType) and value.__globals__ is mod.__dict__:
            if value.__defaults__:
                value.__defaults__ = tuple(_moved(d, old, new) for d in value.__defaults__)
            if value.__kwdefaults__:
                value.__kwdefaults__ = {k: _moved(d, old, new) for k, d in value.__kwdefaults__.items()}
    return mod


def call(mod, *args):
    """main(args) in this process: (exit code, printed text)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            rc = mod.main(list(args))
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else 1
            print(e.code)
    return rc, buf.getvalue()


@pytest.fixture
def lab():
    lab = Lab()
    yield lab
    lab.done()


def age(lab):
    lab.age_holds()


def test_extra_direct_lab_is_the_planted_one(lab):
    mod = load(lab)
    assert mod.LAB == lab.lab
    assert mod.APPROVED == os.path.join(lab.lab, "approved", "tidy")


def test_extra_direct_help_exits_2(lab):
    mod = load(lab)
    assert call(mod)[0] == 2
    assert call(mod, "--help")[0] == 2
    assert call(mod, "nosuchcommand")[0] == 2


def test_extra_direct_example1_keep_notes(lab):
    lab.plant_examples()
    mod = load(lab)
    y = lab.yes("YES_owner_D1.tsv", [lab.am3], keep="notes")
    rc, out = call(mod, "hold", y, "--dry")
    assert rc == 0, out[-800:]
    assert not lab.holds()
    rc, out = call(mod, "hold", y)
    assert rc == 0, out[-800:]
    assert len(lab.holds()) == 1
    age(lab)
    rc, out = call(mod, "purge", "--dry")
    assert rc == 0, out[-800:]
    rc, out = call(mod, "purge")
    assert rc == 0, out[-800:]
    rows = lab.purge_rows()
    assert status_of(rows, os.path.join(lab.am3, PARQ)).startswith("DELETED")
    assert status_of(rows, os.path.join(lab.am3, ARCH)) == "PUT_BACK"
    assert status_of(rows, os.path.join(lab.am3, "to_other")) == "PUT_BACK"
    assert not os.path.exists(os.path.join(lab.am3, PARQ))
    assert os.path.getsize(os.path.join(lab.am3, ARCH)) == 6_537
    assert "keep = notes rows: 1 small files deleted" in out


def test_extra_direct_example2_no_keep_puts_back_both(lab):
    lab.plant_examples()
    mod = load(lab)
    y = lab.yes("YES_owner_D2.tsv", [lab.am3])
    assert call(mod, "hold", y)[0] == 0
    age(lab)
    rc, out = call(mod, "purge")
    assert rc == 0, out[-800:]
    rows = lab.purge_rows()
    assert status_of(rows, os.path.join(lab.am3, PARQ)) == "PUT_BACK"
    assert status_of(rows, os.path.join(lab.am3, ARCH)) == "PUT_BACK"
    assert "keep = notes rows" not in out


def test_extra_direct_restore_puts_the_hold_back(lab):
    lab.plant_examples()
    mod = load(lab)
    y = lab.yes("YES_owner_R.tsv", [lab.am3], keep="notes")
    assert call(mod, "hold", y)[0] == 0
    st = lab.holds()[0][len("_HOLD_TIDY_"):]
    assert not os.path.exists(lab.am3)
    rc, out = call(mod, "restore", st)
    assert rc == 0, out[-800:]
    assert os.path.getsize(os.path.join(lab.am3, PARQ)) == 9_952
    assert os.path.getsize(os.path.join(lab.am3, ARCH)) == 6_537


def test_extra_direct_ask_with_and_without_keep(lab):
    lab.plant_examples(link=False)
    mod = load(lab)
    rc, out0 = call(mod, "ask", "owner", "--why", "test runs", lab.am3)
    assert rc == 0, out0[-800:]
    r0 = [r for r in lab.ask_rows() if r.get("path") == lab.am3]
    time.sleep(1.1)
    rc, out1 = call(mod, "ask", "owner", "--why", "test runs", "--keep", "notes", lab.am3)
    assert rc == 0, out1[-800:]
    r1 = [r for r in lab.ask_rows() if r.get("path") == lab.am3]
    assert r0[0]["keep"] == "" and r0[0]["readers"] == "-"
    assert r1[0]["keep"] == "notes" and r1[0]["readers"] == "-"
    assert float(r1[0]["frees_gb"]) >= float(r0[0]["frees_gb"])
    assert "keep = notes: only notes go back" in out1
    assert SEARCH_LINE.search(out1) and not SEARCH_LINE.search(out0)


def test_extra_direct_ask_keep_other_value_refused(lab):
    lab.plant_examples()
    mod = load(lab)
    rc, _ = call(mod, "ask", "owner", "--why", "w", "--keep", "all", lab.am3)
    assert rc != 0
    assert not os.path.isdir(os.path.join(lab.lab, "ops", "tidy", "asks")) or not os.listdir(
        os.path.join(lab.lab, "ops", "tidy", "asks"))


def test_extra_direct_ask_paths_from_and_check(lab):
    lab.plant_examples()
    mod = load(lab)
    lst = os.path.join(lab.tmp, "paths.txt")
    with open(lst, "w") as f:
        f.write("# a comment\n\n" + lab.am3 + "\n")
    rc, out = call(mod, "check", "--paths-from", lst)
    assert rc in (0, 1), out[-800:]
    assert lab.am3 in out
    rc, out = call(mod, "check", lab.am3, os.path.join(lab.drv, "other", "never_here"))
    assert "never" in out
    rc, out = call(mod, "ask", "owner", "--why", "w", "--keep", "notes", "--paths-from", lst)
    assert rc == 0, out[-800:]
    assert [r for r in lab.ask_rows() if r.get("path") == lab.am3]


def test_extra_direct_reader_found_and_hold_refused(lab):
    lab.plant_examples()
    with open(os.path.join(lab.code, "x.py"), "w") as f:
        f.write('P = "ONE_PLACE/am3"\n')
    with open(os.path.join(lab.code, "y.py"), "w") as f:
        f.write('P = "ONE_PLACE/am3_old"\n')
    mod = load(lab)
    rc, out = call(mod, "ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    assert rc == 1, out[-800:]
    row = [r for r in lab.ask_rows() if r.get("path") == lab.am3][0]
    assert "x.py" in row["readers"] and "y.py" not in row["readers"]
    y = lab.yes("YES_owner_X.tsv", [lab.am3], keep="notes")
    for extra in (["--dry"], []):
        rc, out = call(mod, "hold", y, *extra)
        assert rc == 1, out[-800:]
        assert any("REFUSED" in x and "code names it" in x and "x.py" in x for x in out.splitlines())
    assert not lab.holds()


@pytest.mark.parametrize("case", ["missing_root", "no_code_roots", "zero_seconds"])
def test_extra_direct_unknown_readers_refused(case):
    lab = Lab(code=case != "no_code_roots",
              code_roots=[os.path.join("/nonexistent_tidy_root_x", "c")] if case == "missing_root" else None,
              extra_toml="code_search_seconds = 0\n" if case == "zero_seconds" else "")
    try:
        lab.plant_examples()
        put(os.path.join(lab.code, "a.py"), 50, text=True)
        mod = load(lab)
        rc, out = call(mod, "ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
        assert rc == 1, out[-800:]
        row = [r for r in lab.ask_rows() if r.get("path") == lab.am3][0]
        assert row["readers"].startswith("UNKNOWN")
        y = lab.yes("YES_owner_U.tsv", [lab.am3], keep="notes")
        rc, out = call(mod, "hold", y)
        assert rc == 1, out[-800:]
        assert any("REFUSED" in x and "readers UNKNOWN" in x for x in out.splitlines())
        assert not lab.holds()
    finally:
        lab.done()


def test_extra_direct_keep_all_refused_at_hold(lab):
    lab.plant_examples()
    mod = load(lab)
    y = lab.yes("YES_owner_A.tsv", [lab.am3], keep="all")
    rc, out = call(mod, "hold", y)
    assert rc == 1, out[-800:]
    assert any("REFUSED" in x and "keep = all" in x for x in out.splitlines())
    assert not lab.holds()


def test_extra_direct_code_readers_function(lab):
    mod = load(lab)
    s = mod.settings(lab.lab)
    sub = os.path.join(lab.code, "node_modules")
    os.makedirs(sub)
    for i in range(7):
        with open(os.path.join(lab.code, f"r{i}.py"), "w") as f:
            f.write(f'"{lab.am3}"\n')
    with open(os.path.join(sub, "hidden.py"), "w") as f:
        f.write('"ONE_PLACE/am3"\n')
    with open(os.path.join(lab.code, "data.bin"), "w") as f:
        f.write('"ONE_PLACE/am3"\n')
    with contextlib.redirect_stdout(io.StringIO()):
        found, unknown = mod.code_readers([lab.am3], s)
    assert not unknown
    got = found[lab.am3]
    assert len(got) == 7 and got == sorted(got)
    assert not any("hidden.py" in g or "data.bin" in g for g in got)
    txt = mod.readers_text(lab.am3, found, unknown)
    assert txt.endswith("; +2 more") and txt.count("; ") == 5
    assert mod.readers_text(lab.am3, {}, {}) == "-"
    assert mod.readers_text(lab.am3, {}, {lab.am3: "why"}) == "UNKNOWN: why"
    with contextlib.redirect_stdout(io.StringIO()):
        found, unknown = mod.code_readers([lab.am3], dict(s, code_roots=[]))
    assert unknown == {lab.am3: "code_roots not set"}


def test_extra_direct_openfiles_sandbox_report(lab):
    lab.plant_examples()
    mod = load(lab)
    rc, out = call(mod, "openfiles")
    assert rc in (0, 1), out[-800:]
    js = os.path.join(lab.tmp, "sandbox.json")
    rc, out = call(mod, "sandbox", js)
    assert rc in (0, 1), out[-800:]
    if rc == 0:
        with open(js) as f:
            json.load(f)
    rc, out = call(mod, "report")
    assert rc in (0, 1), out[-800:]
    rc, out = call(mod, "release", "--dry")
    assert rc in (0, 1, 2), out[-800:]


def test_extra_direct_read_tsv_and_tokens(lab):
    mod = load(lab)
    p = os.path.join(lab.tmp, "t.tsv")
    with open(p, "w") as f:
        f.write("a\tb\n1\t2\n")
    rows = read_tsv(p)
    assert rows == [{"a": "1", "b": "2"}]
    assert mod.tokens("/A/b_C-d") == ["a", "b", "c", "d"]
