"""T3 extra tests for doc_check: the lines no T2 test ran (exit 2 and 3 paths, a fingerprint beside a missing path,
the script entry). Contract: exit 0 = done, 2 = refused (nothing written), 3 = a write failed.
"""
import importlib
import os
import runpy
import stat
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

TOOL = "zeta_tool"
HEADINGS = ("1. Identity", "2. Purpose and scope")
HEX64 = "ab" * 32


def find_lab_root():
    """The lab root (testlab): the first parent holding keeper/keeper.py and tools/receipt."""
    here = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isfile(os.path.join(here, "keeper", "keeper.py")) and os.path.isdir(
                os.path.join(here, "tools", "receipt")):
            return here
        parent = os.path.dirname(here)
        assert parent != here, "lab root not found"
        here = parent


LAB = find_lab_root()


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def make_lab(tmp, scope_extra="", receipt_script=None):
    """A planted lab: template, index, tool folder, receipt (the real one linked, or a planted script), out folder."""
    root = os.path.join(tmp, "lab")
    os.makedirs(os.path.join(root, "tools"))
    if receipt_script is None:
        os.symlink(os.path.join(LAB, "tools", "receipt"), os.path.join(root, "tools", "receipt"))
    else:
        write_text(os.path.join(root, "tools", "receipt", "src", "receipt.py"), receipt_script)
    template = write_text(os.path.join(tmp, "T.md"), "".join(f"\n## {h}\nwords\n" for h in HEADINGS))
    index = os.path.join(root, "TOOLS_INDEX.parquet")
    pq.write_table(pa.table({"tool": pa.array([TOOL], pa.string())}), index)
    tool_dir = os.path.join(root, "tools", TOOL)
    write_text(os.path.join(tool_dir, "SCOPE.md"), f"# {TOOL} scope\n\nIt does one thing.\n{scope_extra}")
    write_text(os.path.join(tool_dir, "ARCHITECTURE.md"),
               "# A\n" + "".join(f"\n## {h}\nPlain words\n" for h in HEADINGS))
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    return {"tool_dir": tool_dir, "template": template, "index": index, "out": out}


def argv(lab, out=None):
    return ["--tool-dir", lab["tool_dir"], "--template", lab["template"], "--index", lab["index"],
            "--out", out or lab["out"]]


def run(lab, out=None):
    doc_check = importlib.import_module("doc_check")
    try:
        code = doc_check.main(argv(lab, out))
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def findings(out):
    pf = pq.ParquetFile(os.path.join(out, "findings.parquet"))
    return pf.read(columns=pf.schema_arrow.names).to_pylist()


def test_extra_fingerprint_beside_missing_path_is_not_judged(tmp_path):
    """C: a fingerprint is checked only against a file there today; a missing path gives missing path, no fingerprint."""
    lab = make_lab(str(tmp_path), scope_extra=f"\nsrc/not_there.py {HEX64}\n")
    assert run(lab) == 0
    kinds = [(r["document"], r["kind"], r["expected"]) for r in findings(lab["out"])]
    assert ("SCOPE.md", "missing path", "src/not_there.py") in kinds
    assert not [k for k in kinds if k[1] == "wrong fingerprint"]


def test_extra_fingerprint_after_missing_path_still_checks_next(tmp_path):
    """A fingerprint on a missing path is skipped, and a later line's wrong fingerprint is still found."""
    lab = make_lab(str(tmp_path), scope_extra=f"\nsrc/not_there.py {HEX64}\n\ntools/zeta_tool/SCOPE.md {HEX64}\n")
    assert run(lab) == 0
    wrong = [r for r in findings(lab["out"]) if r["kind"] == "wrong fingerprint"]
    assert len(wrong) == 1
    assert wrong[0]["found"] == HEX64


def test_extra_out_not_a_folder_is_refused(tmp_path):
    """Exit 2 when --out is not a folder, and nothing is written there."""
    lab = make_lab(str(tmp_path))
    missing = os.path.join(str(tmp_path), "no_such_out")
    assert run(lab, out=missing) == 2
    assert not os.path.exists(missing)
    assert os.listdir(lab["out"]) == []


def test_extra_unwritable_out_gives_exit_3(tmp_path):
    """Exit 3 when the outputs cannot be written."""
    lab = make_lab(str(tmp_path))
    os.chmod(lab["out"], stat.S_IRUSR | stat.S_IXUSR)
    try:
        if os.access(lab["out"], os.W_OK):
            pytest.skip("this user can write a read-only folder")
        assert run(lab) == 3
    finally:
        os.chmod(lab["out"], stat.S_IRWXU)


def test_extra_receipt_tool_failure_gives_exit_3(tmp_path):
    """Exit 3 when the receipt tool fails: no receipt, so the run is not done."""
    lab = make_lab(str(tmp_path), receipt_script="import sys\nsys.exit(4)\n")
    assert run(lab) == 3


def test_extra_script_entry_returns_the_exit_code(tmp_path, monkeypatch):
    """Run as a script, the tool exits with main's code (here 2, refused)."""
    lab = make_lab(str(tmp_path))
    path = importlib.import_module("doc_check").__file__
    assert path is not None
    missing = os.path.join(str(tmp_path), "no_such_out")
    monkeypatch.setattr(sys, "argv", [path] + argv(lab, out=missing))
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(path, run_name="__main__")
    assert stop.value.code == 2
