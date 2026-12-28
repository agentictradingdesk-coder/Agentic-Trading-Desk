"""Extra T3 tests (tester2, 7 Dec 2026): exact answers for each part, written for the planted faults that survived
the first full mutation run (119 survivors, testlab/k check 7 Dec 2026). Each test names the claim it holds.
"""
import hashlib
import os
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import doc_check

PY = sys.executable


def sha(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def put(path: str, text: str | bytes) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(text.encode() if isinstance(text, str) else text)
    return path


# ---------- command line (survivors x_parse_args__mutmut_*) ----------

@pytest.mark.parametrize("drop", ["--tool-dir", "--template", "--index", "--out"])
def test_planted_missing_required_argument_is_a_usage_error(tmp_path, capsys, drop):
    """C11 and the command: all four arguments are needed; without one, a usage error with exit 2."""
    full = {"--tool-dir": str(tmp_path), "--template": str(tmp_path / "t.md"), "--index": str(tmp_path / "i.parquet"),
            "--out": str(tmp_path)}
    argv = [x for name, value in full.items() if name != drop for x in (name, value)]
    with pytest.raises(SystemExit) as stop:
        doc_check.main(argv)
    assert stop.value.code == 2
    err = capsys.readouterr().err
    assert err.startswith("usage: doc_check ")
    assert drop in err
    assert os.listdir(tmp_path) == []


# ---------- reading text (survivors x_read_text__mutmut_*) ----------

def test_known_bad_bytes_still_read(tmp_path):
    """C15 generic: a document with bytes that are not UTF-8 is still read and checked."""
    p = put(str(tmp_path / "A.md"), b"## One\n\xff\xfe text\n")
    assert doc_check.read_text(p) == "## One\n�� text\n"


# ---------- fences, commands, prose (survivors x_fences_*, x_fence_commands_*, x_prose_lines_*) ----------

TEXT = "\n".join([
    "# T",            # 1
    "",               # 2
    "```Bash  extra",  # 3
    "$ ls -la",       # 4
    "# comment",      # 5
    "",               # 6
    "  echo  hi  ",   # 7
    "$  x y",         # 8
    "```",            # 9
    "after",          # 10
    "```python",      # 11
    "print(1)",       # 12
    "```",            # 13
    "```",            # 14
    "plain",          # 15
    "```",            # 16
    "end",            # 17
])


def test_known_fences_exact():
    """C7: fenced blocks with their info word (first word, lower case), lines and content."""
    assert doc_check.fences(TEXT) == [
        ("bash", 2, 9, "$ ls -la\n# comment\n\n  echo  hi  \n$  x y\n"),
        ("python", 10, 13, "print(1)\n"),
        ("", 13, 16, "plain\n"),
    ]


def test_known_fence_commands_exact():
    """C7: each command line of a shell block, by its 1-based line; comments, blanks and other fences skipped."""
    assert doc_check.fence_commands(TEXT) == [(4, "ls -la"), (7, "echo  hi"), (8, "x y")]


def test_known_prose_lines_exact():
    """C6: paths are looked for only outside fenced blocks."""
    assert doc_check.prose_lines(TEXT) == [(1, "# T"), (2, ""), (10, "after"), (17, "end")]


# ---------- named paths (survivors x_named_paths_*) ----------

def test_known_named_paths_exact():
    """C6: a word with a slash whose last part has a file suffix is a path; folders and web links are not."""
    line = "see src/a.py, then docs/b.md. and x/y/ and http://h/c.py and (lib/d.txt) and /abs/e.json"
    assert doc_check.named_paths(line) == ["src/a.py", "docs/b.md", "lib/d.txt", "/abs/e.json"]


# ---------- paths (survivors x_check_paths_*) ----------

def test_known_missing_path_named_once_at_first_line(tmp_path):
    """C6: a missing path named twice is one finding, at its first line; checks count distinct paths."""
    put(str(tmp_path / "src" / "a.py"), "")
    text = "x\nsee src/a.py and no/such.py\ny\nagain no/such.py\n"
    rows, n = doc_check.check_paths("t", "SCOPE.md", text, [str(tmp_path)])
    assert rows == [doc_check.finding("t", "SCOPE.md", "line 2", "missing path", "no/such.py", "absent")]
    assert n == 2


# ---------- fingerprints (survivors x_check_fingerprints_*) ----------

def test_known_fingerprints_exact(tmp_path):
    """C5: a 64-hex or 16-hex text beside a file name is that file's sha256 today; one finding per wrong one."""
    a = put(str(tmp_path / "src" / "a.py"), "alpha\n")
    b = put(str(tmp_path / "src" / "b.py"), "beta\n")
    put(str(tmp_path / "src" / "dir.d" / "x"), "")
    wrong = "0" * 64
    text = "\n".join([
        f"src/a.py {sha(a)}",                    # 1 right, 64
        f"src/a.py {sha(a)[:16].upper()}",       # 2 right, 16, upper case
        f"src/a.py {wrong}",                     # 3 wrong, 64
        f"src/a.py {'1' * 16} src/b.py {sha(b)[:16]}",  # 4 wrong for a, right for b (each after its path)
        f"{sha(b)} is src/b.py",                 # 5 hash before any path: the first path, right
        f"no/such.py {wrong}",                   # 6 file missing: no check
        f"{wrong} alone",                        # 7 no path: no check
    ])
    rows, n = doc_check.check_fingerprints("t", "ARCHITECTURE.md", text, [str(tmp_path)])
    assert n == 6
    assert rows == [
        doc_check.finding("t", "ARCHITECTURE.md", "line 3", "wrong fingerprint", sha(a), wrong),
        doc_check.finding("t", "ARCHITECTURE.md", "line 4", "wrong fingerprint", sha(a)[:16], "1" * 16),
    ]


def test_known_fingerprint_of_a_folder_is_not_checked(tmp_path):
    """C5: only a file has a fingerprint; a folder named with a suffix is skipped."""
    put(str(tmp_path / "src" / "dir.d" / "x"), "")
    rows, n = doc_check.check_fingerprints("t", "SCOPE.md", f"src/dir.d {'0' * 64}", [str(tmp_path)])
    assert (rows, n) == ([], 0)


# ---------- commands (survivors x_run_help_*, x_check_commands_*) ----------

def test_known_run_help_answers(tmp_path, monkeypatch):
    """C7: --help runs without a shell, in the given folder, time-limited; what went wrong is named."""
    put(str(tmp_path / "ok.py"), "import sys\nsys.exit(0 if sys.argv[1:] == ['--help'] else 5)\n")
    put(str(tmp_path / "bad.py"), "import sys\nsys.exit(4)\n")
    put(str(tmp_path / "slow.py"), "import time\ntime.sleep(5)\n")
    cwd = str(tmp_path)
    assert doc_check.run_help(f"{PY} ok.py", cwd) is None
    assert doc_check.run_help(f"{PY} bad.py", cwd) == "exit 4"
    assert doc_check.run_help("no_such_command_zz9", cwd).startswith("cannot start: ")
    assert doc_check.run_help('echo "open', cwd).startswith("cannot start: ")
    assert doc_check.run_help(f"{PY} ok.py", str(tmp_path / "..")) == "exit 2"
    monkeypatch.setattr(doc_check, "COMMAND_LIMIT_S", 1)
    assert doc_check.run_help(f"{PY} slow.py", cwd) == "time-out after 1 s"


def test_known_check_commands_exact(tmp_path):
    """C7: one finding per failing command, with its line, the command and what went wrong; every command counted."""
    put(str(tmp_path / "ok.py"), "import sys\nsys.exit(0)\n")
    put(str(tmp_path / "bad.py"), "import sys\nsys.exit(4)\n")
    text = f"x\n```sh\n{PY} ok.py\n{PY} bad.py\n```\n"
    rows, n = doc_check.check_commands("t", "README.md", text, str(tmp_path))
    assert n == 2
    assert rows == [doc_check.finding("t", "README.md", "line 4", "command fails", f"{PY} bad.py --help exits 0",
                                      "exit 4")]


# ---------- index, sections (survivors x_check_index_*, x_check_sections_*) ----------

def test_known_index_finding_exact(tmp_path):
    """C8: no row for the tool gives one finding with document the index file, place tool column."""
    rows, n = doc_check.check_index("t", str(tmp_path / "TOOLS_INDEX.parquet"), ["u"])
    assert n == 1
    assert rows == [doc_check.finding("t", "TOOLS_INDEX.parquet", "tool column", "missing", "t", "absent")]
    assert doc_check.check_index("t", "x.parquet", ["u", "t"]) == ([], 1)


def test_known_sections_exact():
    """C2 and C3: one missing finding per absent section, one empty finding per section with no text."""
    text = "# T\n## A\ntext\n## B\n\n   \n## C\nmore\n## B\nlater text\n"
    rows, n = doc_check.check_sections("t", ["A", "B", "C", "D"], text)
    assert n == 4
    assert rows == [
        doc_check.finding("t", "ARCHITECTURE.md", "## D", "missing", "section ## D", "absent"),
        doc_check.finding("t", "ARCHITECTURE.md", "## B", "empty", "text under ## B", "no text"),
    ]


# ---------- the folder (survivors x_check_folder_*) ----------

def test_known_folder_counts_and_order(tmp_path):
    """C4, C10 and C13: a missing SCOPE.md is one finding at place file; README.md is optional; checks are counted;
    rows are sorted by document, place, kind, expected."""
    root = tmp_path / "lab"
    tool = root / "tools" / "t"
    put(str(tool / "ARCHITECTURE.md"), "## A\nsee no/x.py and src/m.py\n## B\n")
    put(str(tool / "src" / "m.py"), "")
    rows, n, read = doc_check.check_folder(str(tool), ["A", "B", "C"], str(root / "TOOLS_INDEX.parquet"), ["t"])
    # index 1 + ARCHITECTURE 1 + 2 paths + 0 fingerprints + 0 commands + 3 sections + SCOPE missing 1
    assert n == 8
    assert read == [str(tool / "ARCHITECTURE.md")]
    assert [(r["document"], r["place"], r["kind"]) for r in rows] == [
        ("ARCHITECTURE.md", "## B", "empty"),
        ("ARCHITECTURE.md", "## C", "missing"),
        ("ARCHITECTURE.md", "line 2", "missing path"),
        ("SCOPE.md", "file", "missing"),
    ]
    assert rows[-1] == doc_check.finding("t", "SCOPE.md", "file", "missing", "SCOPE.md", "absent")


def test_known_folder_commands_run_from_lab_root(tmp_path):
    """C15: commands in the documents run from the lab root (the folder of --index); a README is read when there."""
    root = tmp_path / "lab"
    tool = root / "tools" / "t"
    put(str(root / "here.py"), "import sys\nsys.exit(0)\n")
    put(str(tool / "SCOPE.md"), "s\n")
    put(str(tool / "ARCHITECTURE.md"), "## A\ntext\n")
    put(str(tool / "README.md"), f"```bash\n{PY} here.py\n```\n")
    rows, n, read = doc_check.check_folder(str(tool), ["A"], str(root / "TOOLS_INDEX.parquet"), ["t"])
    assert rows == []
    # index 1 + SCOPE 1 + ARCHITECTURE 1 + 1 section + 1 command (README itself not counted)
    assert n == 5
    assert read == [str(tool / "SCOPE.md"), str(tool / "ARCHITECTURE.md"), str(tool / "README.md")]


# ---------- the draft (survivors x_draft_table_*) ----------

def test_known_draft_exact():
    """C10: the draft row in the receipt shape, times in UTC seconds."""
    d = doc_check.draft_table(7, 2, ("a" * 16, "b" * 16), 1_700_000_000, 0.25)
    assert d.column_names == ["tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc", "started_utc",
                              "result", "n_cases", "n_pass", "n_fail", "run_s"]
    row = d.to_pylist()[0]
    assert row["tool"] == "doc_check"
    assert (row["tool_fp"], row["input_fp"]) == ("a" * 16, "b" * 16)
    assert row["check"] == doc_check.CHECK
    assert row["pass_line"] == doc_check.PASS_LINE
    assert (row["result"], row["n_cases"], row["n_pass"], row["n_fail"], row["run_s"]) == ("FAIL", 7, 5, 2, 0.25)
    assert d.schema.field("started_utc").type == pa.timestamp("s", tz="UTC")
    assert d.schema.field("pass_line_utc").type == pa.timestamp("s", tz="UTC")
    assert int(d.column("started_utc").cast(pa.int64())[0].as_py()) == 1_700_000_000
    assert doc_check.draft_table(3, 0, ("a", "b"), 0, 0.0).to_pylist()[0]["result"] == "PASS"


# ---------- a real run (survivors x_main__mutmut_32, _60) ----------

def real_receipt_tool() -> str:
    """The lab's receipt tool folder, found by walking up from this test file (never a fixed depth)."""
    here = os.path.dirname(os.path.abspath(__file__))
    while not os.path.isfile(os.path.join(here, "testlab", "tools", "receipt", "src", "receipt.py")):
        parent = os.path.dirname(here)
        assert parent != here, "no testlab/tools/receipt above this test"
        here = parent
    return os.path.join(here, "testlab", "tools", "receipt")


def test_known_run_writes_only_in_out_and_times_itself(tmp_path, monkeypatch):
    """C10 and C14: the draft and receipt are written in OUT_DIR, never in the working folder; run_s is the run time."""
    root = tmp_path / "lab"
    (root / "tools").mkdir(parents=True)
    os.symlink(real_receipt_tool(), str(root / "tools" / "receipt"))
    tool = root / "tools" / "t"
    put(str(tool / "SCOPE.md"), "s\n")
    put(str(tool / "ARCHITECTURE.md"), "## A\ntext\n")
    put(str(tmp_path / "T.md"), "## A\n")
    pq.write_table(pa.table({"tool": ["t"]}), str(root / "TOOLS_INDEX.parquet"))
    work = tmp_path / "work"
    put(str(work / "draft.parquet"), "mine")
    out = tmp_path / "out"
    out.mkdir()
    monkeypatch.chdir(str(work))
    argv = ["--tool-dir", str(tool), "--template", str(tmp_path / "T.md"), "--index", str(root / "TOOLS_INDEX.parquet"),
            "--out", str(out)]
    assert doc_check.main(argv) == 0
    assert os.listdir(work) == ["draft.parquet"]
    run_s = []
    for rootdir, _, files in os.walk(str(out)):
        for f in files:
            if f.endswith(".parquet") and f != "findings.parquet":
                pf = pq.ParquetFile(os.path.join(rootdir, f))
                if "run_s" in pf.schema_arrow.names:
                    run_s += pf.read(columns=["run_s"]).column("run_s").to_pylist()
    assert len(run_s) == 1
    assert 0 <= run_s[0] < 60


# ---------- the receipt tool's time limit (survivors x_run_receipt_*) ----------

def test_planted_slow_receipt_tool_is_stopped(tmp_path, monkeypatch):
    """C11: exit 3 when a write fails; a receipt tool that does not finish in its limit is a failed write."""
    root = tmp_path / "lab"
    put(str(root / "tools" / "receipt" / "src" / "receipt.py"), "import time\ntime.sleep(4)\n")
    tool = root / "tools" / "t"
    put(str(tool / "SCOPE.md"), "s\n")
    put(str(tool / "ARCHITECTURE.md"), "## A\ntext\n")
    put(str(tmp_path / "T.md"), "## A\n")
    pq.write_table(pa.table({"tool": ["t"]}), str(root / "TOOLS_INDEX.parquet"))
    out = tmp_path / "out"
    out.mkdir()
    monkeypatch.setattr(doc_check, "RECEIPT_LIMIT_S", 1)
    argv = ["--tool-dir", str(tool), "--template", str(tmp_path / "T.md"), "--index", str(root / "TOOLS_INDEX.parquet"),
            "--out", str(out)]
    assert doc_check.main(argv) == 3
