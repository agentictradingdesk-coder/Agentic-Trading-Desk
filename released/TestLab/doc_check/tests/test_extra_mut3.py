"""Extra T3 tests, round 2 (tester2, 7 Dec 2026): for the planted faults that survived test_extra_mut2.py."""
import hashlib
import os
import sys

import doc_check

PY = sys.executable


def put(path: str, text: str) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def sha(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def test_known_hash_before_any_path_is_the_first_path(tmp_path):
    """C5 (survivor x_check_fingerprints__mutmut_21): a hash written before the file names on its line is the
    fingerprint of the first name."""
    b = put(str(tmp_path / "src" / "b.py"), "beta\n")
    put(str(tmp_path / "src" / "a.py"), "alpha\n")
    rows, n = doc_check.check_fingerprints("t", "SCOPE.md", f"{sha(b)} src/b.py src/a.py", [str(tmp_path)])
    assert (rows, n) == ([], 1)


def test_known_hash_after_a_missing_file_is_still_checked(tmp_path):
    """C5 (survivor x_check_fingerprints__mutmut_29): a missing file on a line does not stop the next hash."""
    a = put(str(tmp_path / "src" / "a.py"), "alpha\n")
    line = f"no/such.py {'0' * 64} src/a.py {'1' * 16}"
    rows, n = doc_check.check_fingerprints("t", "SCOPE.md", line, [str(tmp_path)])
    assert n == 1
    assert rows == [doc_check.finding("t", "SCOPE.md", "line 1", "wrong fingerprint", sha(a)[:16], "1" * 16)]


def test_known_folder_findings_name_tool_and_document(tmp_path):
    """C5, C7 and C9 (survivors x_check_folder__mutmut_60, _68, _69): fingerprint and command findings name the tool
    and the document, never null."""
    root = tmp_path / "lab"
    tool = root / "tools" / "t"
    put(str(root / "bad.py"), "import sys\nsys.exit(4)\n")
    put(str(tool / "src" / "a.py"), "alpha\n")
    put(str(tool / "SCOPE.md"), f"src/a.py {'1' * 16}\n\n```sh\n{PY} bad.py\n```\n")
    put(str(tool / "ARCHITECTURE.md"), "## A\ntext\n")
    rows, _, _ = doc_check.check_folder(str(tool), ["A"], str(root / "TOOLS_INDEX.parquet"), ["t"])
    assert sorted((r["tool"], r["document"], r["kind"]) for r in rows) == [
        ("t", "SCOPE.md", "command fails"), ("t", "SCOPE.md", "wrong fingerprint")]


def test_known_empty_section_before_the_last():
    """C3 (survivor x_check_sections__mutmut_15): the section before the last, with no text, is empty."""
    rows, _ = doc_check.check_sections("t", ["A", "B"], "## A\n\n## B\ntext\n")
    assert rows == [doc_check.finding("t", "ARCHITECTURE.md", "## A", "empty", "text under ## A", "no text")]


def test_known_shell_block_after_another_block():
    """C7 (survivor x_fence_commands__mutmut_4): a shell block after a non-shell block is still run."""
    text = "```python\nprint(1)\n```\n```sh\nls\n```\n"
    assert doc_check.fence_commands(text) == [(5, "ls")]


def test_known_named_paths_suffix_and_folders():
    """C6 (survivors x_named_paths__mutmut_4, _6): a capital X suffix is kept; a path with no file suffix is a folder,
    not a file path."""
    assert doc_check.named_paths("see lib/BOX.X here") == ["lib/BOX.X"]
    assert doc_check.named_paths("see x/y/z here") == []
