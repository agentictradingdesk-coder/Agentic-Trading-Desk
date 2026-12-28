"""Tests for doc_check, written from SCOPE.md, ARCHITECTURE.md, the card and the claims (T1) only, before the code.

The tool is driven in-process through its entry doc_check.main(argv) (ARCHITECTURE 6.1 L5), with the arguments of its
one command: --tool-dir, --template, --index, --out. Exit 0 = done (PASS or FAIL), 2 = refused, nothing written.
Each test builds a planted lab root in a temp folder: the template, TOOLS_INDEX.parquet, a tool folder, and a link
tools/receipt to the lab's real receipt tool (the tool finds the receipt tool from the folder of --index, D2).
Claims C1-C15 are in answers.toml.
"""
import glob
import hashlib
import importlib
import os
import random
import sys
import tempfile
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

COLUMNS = ("tool", "document", "place", "kind", "expected", "found")
KINDS = {"missing", "empty", "wrong fingerprint", "missing path", "command fails"}
SECTION_NAMES = (
    "Identity", "Purpose and scope", "Requirements", "Context", "Data", "Design", "Interfaces", "Implementation",
    "Where everything is placed", "Settings", "Running it on the Mac", "Tests", "Release and install",
    "Operations", "Safety", "Documents of the tool", "Decisions", "Words used", "Risks and open questions",
    "Release checklist",
)
HEADINGS = tuple(f"{i}. {name}" for i, name in enumerate(SECTION_NAMES, start=1))
TOOL = "zeta_tool"


# ---------- helpers ----------

def find_lab_root():
    """The lab root (testlab): the first parent holding keeper/keeper.py and tools/receipt (works in a copy too)."""
    here = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isfile(os.path.join(here, "keeper", "keeper.py")) and os.path.isdir(
                os.path.join(here, "tools", "receipt")):
            return here
        parent = os.path.dirname(here)
        assert parent != here, "lab root not found"
        here = parent


LAB = find_lab_root()


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def template_text(headings=HEADINGS):
    parts = ["# ARCHITECTURE template\n\nFill every section.\n"]
    for h in headings:
        parts.append(f"\n## {h}\nWhat goes here, in a few words.\n\n### a sub part\nMore words for the writer.\n")
    return "".join(parts)


def arch_text(headings=HEADINGS, empty=(), extra=None):
    """ARCHITECTURE.md with these headings; those in empty have no text; extra maps heading to added lines."""
    extra = extra or {}
    parts = [f"# ARCHITECTURE: {TOOL}\n"]
    for h in headings:
        parts.append(f"\n## {h}\n")
        if h not in empty:
            parts.append("Plain words about this part of the tool\n")
        for line in extra.get(h, []):
            parts.append(line + "\n")
    return "".join(parts)


SCOPE = f"# {TOOL} scope\n\n## Job\nIt does one small thing\n\n## Not its job\n- anything else\n"


def make_lab(tmp, name=TOOL, index_tools=None, headings=HEADINGS, arch=None, scope=SCOPE):
    """A planted lab root in tmp: template, index, tool folder, receipt link, empty out folder."""
    root = os.path.join(tmp, "lab")
    os.makedirs(os.path.join(root, "tools"))
    os.symlink(os.path.join(LAB, "tools", "receipt"), os.path.join(root, "tools", "receipt"))
    template = write_text(os.path.join(tmp, "ARCHITECTURE_TEMPLATE.md"), template_text(headings))
    index = os.path.join(root, "TOOLS_INDEX.parquet")
    tools = index_tools if index_tools is not None else ["other_tool", name]
    pq.write_table(pa.table({"tool": pa.array(tools, pa.string())}), index)
    tool_dir = os.path.join(root, "tools", name)
    os.makedirs(tool_dir)
    if scope is not None:
        write_text(os.path.join(tool_dir, "SCOPE.md"), scope)
    text = arch_text(headings) if arch is None else arch
    if text != "":
        write_text(os.path.join(tool_dir, "ARCHITECTURE.md"), text)
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    return {"root": root, "template": template, "index": index, "tool_dir": tool_dir, "out": out}


def run(lab, out=None):
    """Run doc_check.main with the one command's arguments; return the exit code."""
    doc_check = importlib.import_module("doc_check")
    argv = ["--tool-dir", lab["tool_dir"], "--template", lab["template"], "--index", lab["index"],
            "--out", out or lab["out"]]
    try:
        code = doc_check.main(argv)
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def findings(out):
    return read_all(os.path.join(out, "findings.parquet")).to_pylist()


def receipt(out):
    found = [p for p in glob.glob(os.path.join(out, "**", "*.parquet"), recursive=True)
             if os.path.basename(p) != "findings.parquet"]
    assert len(found) == 1, found
    rows = read_all(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def all_files(d):
    return sorted(os.path.relpath(p, d) for p in glob.glob(os.path.join(d, "**", "*"), recursive=True)
                  if os.path.isfile(p))


def one(rows, kind):
    assert len(rows) == 1, rows
    assert rows[0]["kind"] == kind, rows
    return rows[0]


def check_receipt_counts(out, n_findings):
    r = receipt(out)
    assert r["n_fail"] == r["n_cases"] - r["n_pass"]
    assert r["n_cases"] >= len(HEADINGS) + 1
    if n_findings == 0:
        assert r["result"] == "PASS" and r["n_fail"] == 0
    else:
        assert r["result"] == "FAIL" and r["n_fail"] >= 1
    return r


# ---------- known answers ----------

def test_known_clean_folder_gives_zero_rows_and_pass():
    """C9 C10: a clean folder gives zero rows with the six text columns and a PASS receipt."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        assert run(lab) == 0
        table = read_all(os.path.join(lab["out"], "findings.parquet"))
        assert table.num_rows == 0
        for c in COLUMNS:
            assert c in table.column_names
        for field in table.schema:
            assert pa.types.is_string(field.type) or pa.types.is_large_string(field.type), field
        r = check_receipt_counts(lab["out"], 0)
        assert r["n_pass"] == r["n_cases"]


def test_known_missing_section():
    """C2: a template section absent from ARCHITECTURE.md gives one missing finding at that heading."""
    with tempfile.TemporaryDirectory() as tmp:
        gone = HEADINGS[6]
        lab = make_lab(tmp, arch=arch_text([h for h in HEADINGS if h != gone]))
        assert run(lab) == 0
        row = one(findings(lab["out"]), "missing")
        assert row["document"] == "ARCHITECTURE.md"
        assert gone in row["place"]
        assert row["tool"] == TOOL
        assert row["found"] == "absent"
        r = check_receipt_counts(lab["out"], 1)
        assert r["n_fail"] == 1


def test_known_empty_section():
    """C3: a section with no text under it before the next level-2 heading gives one empty finding."""
    with tempfile.TemporaryDirectory() as tmp:
        hollow = HEADINGS[11]
        lab = make_lab(tmp, arch=arch_text(empty={hollow}))
        assert run(lab) == 0
        row = one(findings(lab["out"]), "empty")
        assert row["document"] == "ARCHITECTURE.md"
        assert hollow in row["place"]
        check_receipt_counts(lab["out"], 1)


def test_known_last_section_empty():
    """C3: the last section with nothing under it to the end of the file is empty too."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, arch=arch_text(empty={HEADINGS[-1]}))
        assert run(lab) == 0
        row = one(findings(lab["out"]), "empty")
        assert HEADINGS[-1] in row["place"]


def test_known_sections_come_from_the_template_file():
    """C1: a heading added only to the template is looked for; level-3 headings of the template are not."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        write_text(lab["template"], template_text(HEADINGS + ("21. Extra part",)))
        assert run(lab) == 0
        row = one(findings(lab["out"]), "missing")
        assert "Extra part" in row["place"]


def test_known_fewer_template_headings_fewer_checks():
    """C1: a template without two headings, with the same ARCHITECTURE.md, gives no finding and fewer checks."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        assert run(lab) == 0
        full = receipt(lab["out"])["n_cases"]
        write_text(lab["template"], template_text(HEADINGS[:-2]))
        out2 = os.path.join(tmp, "out2")
        os.mkdir(out2)
        assert run(lab, out2) == 0
        assert findings(out2) == []
        assert receipt(out2)["n_cases"] == full - 2


def test_known_missing_scope():
    """C4: a missing SCOPE.md gives one missing finding naming SCOPE.md."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, scope=None)
        assert run(lab) == 0
        row = one(findings(lab["out"]), "missing")
        assert "SCOPE.md" in row["document"] + row["place"]
        check_receipt_counts(lab["out"], 1)


def test_known_missing_architecture():
    """C4: a missing ARCHITECTURE.md gives a missing finding naming ARCHITECTURE.md, and FAIL."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, arch="")
        assert run(lab) == 0
        rows = findings(lab["out"])
        assert any(r["kind"] == "missing" and "ARCHITECTURE.md" in r["document"] + r["place"] for r in rows), rows
        assert receipt(lab["out"])["result"] == "FAIL"


def fp_lab(tmp, written):
    """A lab whose ARCHITECTURE.md writes the fingerprint text beside data/table.csv; returns lab and real sha."""
    lab = make_lab(tmp)
    data = write_text(os.path.join(lab["tool_dir"], "data", "table.csv"), "a,b\n1,2\n")
    real = sha(data)
    text = written(real)
    write_text(os.path.join(lab["tool_dir"], "ARCHITECTURE.md"),
               arch_text(extra={HEADINGS[4]: ["", f"data/table.csv sha256 {text}", ""]}))
    return lab, real


def flip(hextext):
    return ("0" if hextext[0] != "0" else "1") + hextext[1:]


def test_known_right_sha256_no_finding():
    """C5: a sha256 equal to the file's hash today gives no finding."""
    with tempfile.TemporaryDirectory() as tmp:
        lab, _ = fp_lab(tmp, lambda real: real)
        assert run(lab) == 0
        assert findings(lab["out"]) == []
        assert receipt(lab["out"])["result"] == "PASS"


def test_known_right_short_hash_no_finding():
    """C5: a 16-hex short hash equal to the first 16 hex of the file's sha256 gives no finding."""
    with tempfile.TemporaryDirectory() as tmp:
        lab, _ = fp_lab(tmp, lambda real: real[:16])
        assert run(lab) == 0
        assert findings(lab["out"]) == []


def test_planted_wrong_sha256():
    """C5: a sha256 that differs from the file's hash gives one wrong fingerprint finding."""
    with tempfile.TemporaryDirectory() as tmp:
        lab, real = fp_lab(tmp, flip)
        assert run(lab) == 0
        row = one(findings(lab["out"]), "wrong fingerprint")
        assert row["document"] == "ARCHITECTURE.md"
        assert real in row["expected"] + row["found"]
        check_receipt_counts(lab["out"], 1)


def test_planted_wrong_short_hash():
    """C5: a short hash that differs from the file's gives one wrong fingerprint finding."""
    with tempfile.TemporaryDirectory() as tmp:
        lab, real = fp_lab(tmp, lambda r: flip(r[:16]))
        assert run(lab) == 0
        row = one(findings(lab["out"]), "wrong fingerprint")
        assert real[:16] in row["expected"] + row["found"]


def test_planted_file_changed_after_writing():
    """C5: the fingerprint is of the file today: change the file after the text was written, and it is wrong."""
    with tempfile.TemporaryDirectory() as tmp:
        lab, _ = fp_lab(tmp, lambda real: real)
        write_text(os.path.join(lab["tool_dir"], "data", "table.csv"), "a,b\n1,3\n")
        assert run(lab) == 0
        one(findings(lab["out"]), "wrong fingerprint")


def test_planted_missing_path():
    """C6: a named path that exists neither under the tool folder nor the lab root gives one missing path."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, arch=arch_text(extra={HEADINGS[8]: ["", "notes/absent_file.md", ""]}))
        assert run(lab) == 0
        row = one(findings(lab["out"]), "missing path")
        assert "notes/absent_file.md" in row["expected"] + row["found"]
        assert row["document"] == "ARCHITECTURE.md"
        check_receipt_counts(lab["out"], 1)


def test_known_path_under_tool_folder_and_lab_root():
    """C6: a path under the tool folder, and one only under the lab root, are both found: no finding."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, arch=arch_text(extra={HEADINGS[8]: ["", "notes/here_file.md", "", "docs/lab_file.md",
                                                                ""]}))
        write_text(os.path.join(lab["tool_dir"], "notes", "here_file.md"), "x\n")
        write_text(os.path.join(lab["root"], "docs", "lab_file.md"), "y\n")
        assert run(lab) == 0
        assert findings(lab["out"]) == []


def test_planted_missing_path_in_scope():
    """C6: paths are checked in SCOPE.md too, with document SCOPE.md."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, scope=SCOPE + "\n## Who calls it\n- reads notes/absent_too.md\n")
        assert run(lab) == 0
        row = one(findings(lab["out"]), "missing path")
        assert row["document"] == "SCOPE.md"


def command_lab(tmp, command):
    return make_lab(tmp, arch=arch_text(extra={HEADINGS[10]: ["", "```bash", command, "```", ""]}))


def test_known_command_that_starts_no_finding():
    """C7: a fenced command whose --help exits 0 gives no finding."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = command_lab(tmp, f"{sys.executable} -B")
        assert run(lab) == 0
        assert findings(lab["out"]) == []
        assert receipt(lab["out"])["result"] == "PASS"


def test_planted_command_not_found():
    """C7: a fenced command that cannot start gives one command fails finding."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = command_lab(tmp, "no_such_program_zq --verbose")
        assert run(lab) == 0
        one(findings(lab["out"]), "command fails")
        check_receipt_counts(lab["out"], 1)


def test_planted_command_nonzero_exit():
    """C7: a fenced command whose --help run exits non-zero gives one command fails finding."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = command_lab(tmp, f"{sys.executable} -c \"raise SystemExit(4)\"")
        assert run(lab) == 0
        one(findings(lab["out"]), "command fails")


def test_planted_command_without_shell():
    """C7: commands run without a shell: a shell-only line fails and the shell never runs its second part."""
    with tempfile.TemporaryDirectory() as tmp:
        marker = os.path.join(tmp, "shell_ran")
        lab = command_lab(tmp, f"{sys.executable} -B && touch {marker}")
        run(lab)
        assert not os.path.exists(marker)


def test_planted_command_time_out():
    """C7: a command still running after 10 s is stopped and gives one command fails finding."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = command_lab(tmp, f"{sys.executable} -c \"import time; time.sleep(40)\"")
        start = time.monotonic()
        assert run(lab) == 0
        assert time.monotonic() - start < 30
        one(findings(lab["out"]), "command fails")


def test_planted_index_without_the_tool():
    """C8: no index row for the folder name gives one missing finding about the index."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, index_tools=["other_tool", "zeta_tool_two"])
        assert run(lab) == 0
        row = one(findings(lab["out"]), "missing")
        assert row["document"] not in ("ARCHITECTURE.md", "SCOPE.md")
        check_receipt_counts(lab["out"], 1)


def test_known_tool_name_is_the_folder_name():
    """C15: any folder name works; the finding's tool is the folder name."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, name="omega", index_tools=["omega"])
        assert run(lab) == 0
        assert findings(lab["out"]) == []
        second = os.path.join(tmp, "b")
        os.makedirs(second)
        lab2 = make_lab(second, name="omega", index_tools=["zeta"])
        assert run(lab2) == 0
        row = one(findings(lab2["out"]), "missing")
        assert row["tool"] == "omega"


def test_known_found_never_null():
    """C9: every finding has every column filled with text, never a null."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, scope=None, arch=arch_text([h for h in HEADINGS if h != HEADINGS[0]], empty={HEADINGS[3]},
                                                       extra={HEADINGS[5]: ["", "notes/gone_away.md", ""]}),
                       index_tools=["nobody"])
        assert run(lab) == 0
        rows = findings(lab["out"])
        assert len(rows) == 5, rows
        for r in rows:
            for c in COLUMNS:
                assert isinstance(r[c], str), (c, r)
            assert r["kind"] in KINDS


# ---------- refusals: exit 2, nothing written ----------

def refused(lab):
    assert run(lab) == 2
    assert all_files(lab["out"]) == []


def test_planted_refuse_missing_tool_dir():
    """C11: a --tool-dir that is not a folder is refused."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        lab["tool_dir"] = os.path.join(tmp, "no_such_folder")
        refused(lab)


def test_planted_refuse_missing_template():
    """C11: a missing template is refused."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        os.remove(lab["template"])
        refused(lab)


def test_planted_refuse_template_without_level2():
    """C11: a template with no level-2 heading is refused."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        write_text(lab["template"], "# Title only\n\n### a level three\ntext\n")
        refused(lab)


def test_planted_refuse_unreadable_index():
    """C11: an index that is not parquet is refused."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        write_text(lab["index"], "not a parquet file\n")
        refused(lab)


def test_planted_refuse_index_without_tool_column():
    """C11: an index with no tool column is refused."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        pq.write_table(pa.table({"name": pa.array([TOOL], pa.string())}), lab["index"])
        refused(lab)


# ---------- nothing changed, same output, small ----------

def test_known_inputs_unchanged():
    """C12: the tool folder, the template and the index are byte for byte the same after a run."""
    with tempfile.TemporaryDirectory() as tmp:
        lab, _ = fp_lab(tmp, flip)
        files = [os.path.join(lab["tool_dir"], f) for f in all_files(lab["tool_dir"])]
        files += [lab["template"], lab["index"]]
        before = {f: sha(f) for f in files}
        assert run(lab) == 0
        assert {f: sha(f) for f in files} == before
        assert set(all_files(lab["tool_dir"])) == {os.path.relpath(f, lab["tool_dir"]) for f in files[:-2]}


def test_known_rerun_same_rows_same_order_and_small():
    """C13 C14: a re-run gives the same rows in the same order, sorted; the outputs are under 100 KB."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, scope=None, arch=arch_text([h for h in HEADINGS if h != HEADINGS[2]],
                                                       empty={HEADINGS[7], HEADINGS[1]},
                                                       extra={HEADINGS[9]: ["", "b_dir/zz.md", "", "a_dir/yy.md"]}))
        assert run(lab) == 0
        out2 = os.path.join(tmp, "out2")
        os.mkdir(out2)
        assert run(lab, out2) == 0
        first, second = findings(lab["out"]), findings(out2)
        assert first == second
        keys = [(r["document"], r["place"], r["kind"], r["expected"]) for r in first]
        assert keys == sorted(keys)
        size = sum(os.path.getsize(os.path.join(lab["out"], f)) for f in all_files(lab["out"]))
        assert size < 100_000


# ---------- random inputs (hypothesis) ----------

@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(missing=st.sets(st.sampled_from(HEADINGS), max_size=5), empty=st.sets(st.sampled_from(HEADINGS), max_size=5),
       n_gone=st.integers(0, 3), n_bad_fp=st.integers(0, 2))
def test_property_one_finding_per_planted_fault(missing, empty, n_gone, n_bad_fp):
    """C2 C3 C5 C6 C10: every planted fault gives exactly one finding of its kind; the counts add up."""
    empty = empty - missing
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        lines = [f"gone_{i}/file_{i}.md" for i in range(n_gone)]
        for i in range(n_bad_fp):
            data = write_text(os.path.join(lab["tool_dir"], "data", f"t{i}.csv"), f"v\n{i}\n")
            lines.append(f"data/t{i}.csv sha256 {flip(sha(data))}")
        if lines:
            refs = "\n## Refs\n" + "".join(x + "\n\n" for x in lines)
            write_text(os.path.join(lab["tool_dir"], "SCOPE.md"), SCOPE + refs)
        write_text(os.path.join(lab["tool_dir"], "ARCHITECTURE.md"),
                   arch_text([h for h in HEADINGS if h not in missing], empty=empty))
        assert run(lab) == 0
        rows = findings(lab["out"])
        kinds = [r["kind"] for r in rows]
        assert kinds.count("missing") == len(missing)
        assert kinds.count("empty") == len(empty)
        assert kinds.count("missing path") == n_gone
        assert kinds.count("wrong fingerprint") == n_bad_fp
        r = receipt(lab["out"])
        assert r["n_fail"] == r["n_cases"] - r["n_pass"]
        assert (r["result"] == "PASS") == (len(rows) == 0)
        assert r["n_fail"] == len(rows)


# ---------- recount by separate code ----------

def test_recount_section_findings_match_own_count():
    """C2 C3: on random planted folders the tool's section findings equal a count made by the test's own reading."""
    rng = random.Random(20261207)
    for _ in range(6):
        with tempfile.TemporaryDirectory() as tmp:
            heads = list(HEADINGS)
            rng.shuffle(heads)
            missing = set(heads[:rng.randint(0, 4)])
            empty = set(heads[4:4 + rng.randint(0, 4)])
            lab = make_lab(tmp, arch=arch_text([h for h in HEADINGS if h not in missing], empty=empty))
            assert run(lab) == 0
            own = own_section_count(lab["template"], os.path.join(lab["tool_dir"], "ARCHITECTURE.md"))
            got = {(next(h for h in HEADINGS if h in r["place"]), r["kind"]) for r in findings(lab["out"])}
            assert got == own
            assert own == {(h, "missing") for h in missing} | {(h, "empty") for h in empty}


def own_section_count(template, arch):
    """The test's own reading: level-2 lines of the template; in ARCHITECTURE.md, absent or with no text after."""
    with open(template, encoding="utf-8") as f:
        wanted = [line[3:].strip() for line in f if line.startswith("## ")]
    with open(arch, encoding="utf-8") as f:
        lines = f.read().split("\n")
    body = {}
    current = None
    for line in lines:
        if line.startswith("## "):
            current = line[3:].strip()
            body[current] = []
        elif current is not None and line.strip():
            body[current].append(line)
    out = set()
    for h in wanted:
        if h not in body:
            out.add((h, "missing"))
        elif not body[h]:
            out.add((h, "empty"))
    return out


def test_recount_fingerprints_by_hashlib():
    """C5: fingerprints written from a separate hashlib.sha256 over the bytes are all accepted; one flipped is not."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        lines = []
        for i in range(6):
            p = write_text(os.path.join(lab["tool_dir"], "data", f"f{i}.txt"), "row\n" * (i + 1))
            with open(p, "rb") as f:
                h = hashlib.sha256(f.read()).hexdigest()
            lines += [f"data/f{i}.txt sha256 {h}" if i % 2 else f"data/f{i}.txt sha16 {h[:16]}", ""]
        lines += ["data/f0.txt sha256 " + flip(hashlib.sha256(b"row\n").hexdigest()), ""]
        write_text(os.path.join(lab["tool_dir"], "ARCHITECTURE.md"), arch_text(extra={HEADINGS[4]: [""] + lines}))
        assert run(lab) == 0
        one(findings(lab["out"]), "wrong fingerprint")


# ---------- speed ----------

def test_speed_big_planted_folder_under_one_second():
    """C14: a folder with 20 sections, 100 paths and 40 fingerprints, no commands: run_s under 1 s."""
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp)
        lines = []
        for i in range(40):
            p = write_text(os.path.join(lab["tool_dir"], "data", f"s{i}.txt"), f"{i}\n" * 500)
            lines += [f"data/s{i}.txt sha256 {sha(p)}", ""]
        lines += [x for i in range(60) for x in (f"data/s{i % 40}.txt", "")]
        write_text(os.path.join(lab["tool_dir"], "ARCHITECTURE.md"), arch_text(extra={HEADINGS[4]: [""] + lines}))
        start = time.monotonic()
        assert run(lab) == 0
        wall = time.monotonic() - start
        assert findings(lab["out"]) == []
        assert receipt(lab["out"])["run_s"] < 1.0
        assert wall < 5.0


def test_speed_real_receipt_folder():
    """C14 C15: the lab's real receipt tool folder is checked in under 1 s plus 10 s per fenced command."""
    real = os.path.join(LAB, "tools", "receipt")
    texts = []
    for name in ("SCOPE.md", "ARCHITECTURE.md", "README.md"):
        p = os.path.join(real, name)
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                texts.append(f.read())
    heads = [line[3:].strip() for line in texts[1].split("\n") if line.startswith("## ")] if len(texts) > 1 else []
    n_fences = sum(t.count("```") for t in texts) // 2
    with tempfile.TemporaryDirectory() as tmp:
        lab = make_lab(tmp, name="receipt_copy_unused", headings=tuple(heads) or HEADINGS)
        lab["tool_dir"] = real
        pq.write_table(pa.table({"tool": pa.array(["receipt"], pa.string())}), lab["index"])
        start = time.monotonic()
        assert run(lab) == 0
        wall = time.monotonic() - start
        assert wall < 1.0 + 10.0 * n_fences
        assert not any(r["kind"] in ("missing", "empty") and r["document"] == "ARCHITECTURE.md"
                       for r in findings(lab["out"]))
        assert receipt(lab["out"])["run_s"] >= 0


def test_planted_unknown_argument_refused():
    """C11: an unknown argument is refused with exit 2."""
    doc_check = importlib.import_module("doc_check")
    with pytest.raises(SystemExit) as stop:
        doc_check.main(["--tool-dir", "x", "--no-such-flag"])
    assert stop.value.code == 2
