"""doc_check V0.1: are one tool folder's documents present, filled and true today?

Usage: python -B src/doc_check.py --tool-dir TOOL_DIR --template TEMPLATE.md --index TOOLS_INDEX.parquet --out OUT_DIR
Inputs: the tool folder (its scope, architecture and readme documents, read only), the architecture template (its
level-2 headings are the sections looked for) and the lab's tools index (a tool column). The lab root is the folder of
the index; the receipt tool is found there (tools/receipt/src/receipt.py), never from this file's place.
Outputs: OUT_DIR/findings.parquet (tool, document, place, kind, expected, found; all text) and one receipt written by
the receipt tool in OUT_DIR.
Exit 0 = done (PASS or FAIL), 2 = refused (a bad argument or input; nothing written), 3 = a write failed.
"""
import argparse
import hashlib
import os
import pathlib
import re
import shlex
import subprocess
import sys
import time

import pyarrow as pa
import pyarrow.parquet as pq
from markdown_it import MarkdownIt

SCOPE_DOC = "SCOPE.md"
ARCH_DOC = "ARCHITECTURE.md"
README_DOC = "README.md"
COLUMNS = ("tool", "document", "place", "kind", "expected", "found")
FINDINGS = "findings.parquet"
DRAFT = "draft.parquet"
RECEIPT_PARTS = ("tools", "receipt", "src", "receipt.py")
TS = pa.timestamp("s", tz="UTC")
CHECK = "documents_true"
PASS_LINE = "every template section filled, every fingerprint, path and command true, and the index row there"
SHELL_FENCES = ("bash", "sh", "shell", "zsh", "console")
COMMAND_LIMIT_S = 10
RECEIPT_LIMIT_S = 60
ABSENT = "absent"
PATH = re.compile(r"(?:^|(?<=[\s(\[\"'`]))(/?[\w.~-]+(?:/[\w.-]+)+)(?=$|[\s)\]\"'`,;:])")
HEX = re.compile(r"(?<![0-9A-Fa-f])([0-9A-Fa-f]{64}|[0-9A-Fa-f]{16})(?![0-9A-Fa-f])")
FILE_SUFFIX = re.compile(r"[^/]*[^/.]\.[A-Za-z0-9]+")

Finding = dict[str, str]


# ---------- L1 arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="doc_check")
    p.add_argument("--tool-dir", required=True)
    p.add_argument("--template", required=True)
    p.add_argument("--index", required=True)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


# ---------- L2 readers ----------

def read_text(path: str) -> str:
    return pathlib.Path(path).read_text(encoding="utf-8", errors="replace")


def level2_headings(text: str) -> list[tuple[str, int, int]]:
    """Every level-2 heading as (text, first line, line after the heading), 0-based, in file order."""
    tokens = MarkdownIt("commonmark").parse(text)
    found: list[tuple[str, int, int]] = []
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.tag == "h2" and tok.map:
            found.append((tokens[i + 1].content.strip(), tok.map[0], tok.map[1]))
    return found


def fences(text: str) -> list[tuple[str, int, int, str]]:
    """Every fenced block as (info word, first line, end line, content), 0-based."""
    tokens = MarkdownIt("commonmark").parse(text)
    return [(t.info.strip().split(" ")[0].lower() if t.info.strip() else "", t.map[0], t.map[1], t.content)
            for t in tokens if t.type == "fence" and t.map]


def read_index_tools(path: str) -> list[str] | None:
    """The index's tool column, or None when the index has no tool column."""
    with pq.ParquetFile(path) as pf:
        if "tool" not in pf.schema_arrow.names:
            return None
        return [str(v) for v in pf.read(columns=["tool"]).column("tool").to_pylist()]


def file_sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ---------- L3 checks: each returns (findings, number of checks made) ----------

def finding(tool: str, document: str, place: str, kind: str, expected: str, found: str) -> Finding:
    return {"tool": tool, "document": document, "place": place, "kind": kind, "expected": expected, "found": found}


def check_sections(tool: str, wanted: list[str], text: str) -> tuple[list[Finding], int]:
    """Each template heading: absent gives missing, no non-blank line before the next level-2 heading gives empty."""
    lines = text.split("\n")
    heads = level2_headings(text)
    bodies: dict[str, list[str]] = {}
    for i, (name, _, after) in enumerate(heads):
        stop = heads[i + 1][1] if i + 1 < len(heads) else len(lines)
        bodies.setdefault(name, [ln for ln in lines[after:stop] if ln.strip()])
    rows = [finding(tool, ARCH_DOC, f"## {h}", "missing", f"section ## {h}", ABSENT) for h in wanted if h not in bodies]
    rows += [finding(tool, ARCH_DOC, f"## {h}", "empty", f"text under ## {h}", "no text")
             for h in wanted if h in bodies and not bodies[h]]
    return rows, len(wanted)


def resolve(name: str, bases: list[str]) -> str | None:
    """The named path under the first base where it exists (an absolute path as it is), else None."""
    name = os.path.expanduser(name)
    for base in bases:
        candidate = os.path.join(base, name)
        if os.path.exists(candidate):
            return candidate
    return None


def prose_lines(text: str) -> list[tuple[int, str]]:
    """(1-based line number, line) for every line outside the fenced blocks."""
    inside = {n for _, first, end, _ in fences(text) for n in range(first, end)}
    return [(n + 1, ln) for n, ln in enumerate(text.split("\n")) if n not in inside]


def named_paths(line: str) -> list[str]:
    """The file paths named in one line: a word with a slash whose last part has a file suffix."""
    found = [m.rstrip(".") for m in PATH.findall(line)]
    return [p for p in found if "://" not in p and FILE_SUFFIX.fullmatch(p.rsplit("/", 1)[-1])]


def check_paths(tool: str, document: str, text: str, bases: list[str]) -> tuple[list[Finding], int]:
    """Each distinct named path must exist under the tool folder or the lab root."""
    seen: dict[str, int] = {}
    for number, line in prose_lines(text):
        for p in named_paths(line):
            seen.setdefault(p, number)
    rows = [finding(tool, document, f"line {n}", "missing path", p, ABSENT)
            for p, n in seen.items() if resolve(p, bases) is None]
    return rows, len(seen)


def check_fingerprints(tool: str, document: str, text: str, bases: list[str]) -> tuple[list[Finding], int]:
    """A 64-hex or 16-hex text on a line with a file path is that file's sha256 (or its first 16 hex) today."""
    rows: list[Finding] = []
    count = 0
    for number, line in prose_lines(text):
        paths = named_paths(line)
        for match in HEX.finditer(line) if paths else []:
            before = [p for p in paths if line.find(p) < match.start()]
            target = resolve((before or paths)[-1 if before else 0], bases)
            if target is None or not os.path.isfile(target):
                continue
            count += 1
            written = match.group(1).lower()
            real = file_sha256(target)[:len(written)]
            if real != written:
                rows.append(finding(tool, document, f"line {number}", "wrong fingerprint", real, written))
    return rows, count


def fence_commands(text: str) -> list[tuple[int, str]]:
    """(1-based line number, command) for every line of a shell fenced block; comments and blanks skipped."""
    found: list[tuple[int, str]] = []
    for info, first, _, content in fences(text):
        if info not in SHELL_FENCES:
            continue
        for offset, line in enumerate(content.split("\n")):
            line = line.strip().removeprefix("$ ").strip()
            if line and not line.startswith("#"):
                found.append((first + 2 + offset, line))
    return found


def run_help(command: str, cwd: str) -> str | None:
    """Run the command with --help, no shell, time-limited; None when it exits 0, else what went wrong."""
    try:
        done = subprocess.run(shlex.split(command) + ["--help"], cwd=cwd, capture_output=True,
                              stdin=subprocess.DEVNULL, timeout=COMMAND_LIMIT_S, check=False)
    except subprocess.TimeoutExpired:
        return f"time-out after {COMMAND_LIMIT_S} s"
    except (OSError, ValueError) as exc:
        return f"cannot start: {exc}"
    return None if done.returncode == 0 else f"exit {done.returncode}"


def check_commands(tool: str, document: str, text: str, cwd: str) -> tuple[list[Finding], int]:
    commands = fence_commands(text)
    rows = []
    for number, command in commands:
        failed = run_help(command, cwd)
        if failed is not None:
            rows.append(finding(tool, document, f"line {number}", "command fails",
                                f"{command} --help exits 0", failed))
    return rows, len(commands)


def check_index(tool: str, index: str, tools: list[str]) -> tuple[list[Finding], int]:
    rows = [] if tool in tools else [finding(tool, os.path.basename(index), "tool column", "missing", tool, ABSENT)]
    return rows, 1


def check_folder(tool_dir: str, wanted: list[str], index: str, tools: list[str]) -> tuple[list[Finding], int, list[str]]:
    """Every check on the folder: the findings sorted, the number of checks made, and the files read."""
    tool = os.path.basename(os.path.normpath(tool_dir))
    root = os.path.dirname(os.path.abspath(index))
    bases = [tool_dir, root]
    rows, count = check_index(tool, index, tools)
    read: list[str] = []
    for document in (SCOPE_DOC, ARCH_DOC, README_DOC):
        path = os.path.join(tool_dir, document)
        if not os.path.isfile(path):
            if document != README_DOC:
                rows.append(finding(tool, document, "file", "missing", document, ABSENT))
                count += 1
            continue
        count += document != README_DOC
        read.append(path)
        text = read_text(path)
        parts = [check_paths(tool, document, text, bases), check_fingerprints(tool, document, text, bases),
                 check_commands(tool, document, text, root)]
        if document == ARCH_DOC:
            parts.append(check_sections(tool, wanted, text))
        for found, n in parts:
            rows += found
            count += n
    rows.sort(key=lambda r: tuple(r[c] for c in ("document", "place", "kind", "expected", "found")))
    return rows, count, read


# ---------- L4 writers ----------

def sha16(paths: list[str]) -> str:
    h = hashlib.sha256()
    for path in paths:
        with open(path, "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:16]


def write_parquet(table: pa.Table, path: str) -> None:
    """Exclusive create; the close is inside the caller's try (a small file shows a full disk only at close)."""
    with open(path, "xb") as fh:
        pq.write_table(table, fh)


def findings_table(rows: list[Finding]) -> pa.Table:
    schema = pa.schema([(c, pa.string()) for c in COLUMNS])
    return pa.Table.from_pylist(rows, schema=schema)


def draft_table(n_cases: int, n_fail: int, fps: tuple[str, str], started: int, run_s: float) -> pa.Table:
    """The one-row draft in the receipt tool's draft column order."""
    stamp = pa.array([started], pa.int64()).cast(TS)
    cols = {"tool": pa.array(["doc_check"]), "tool_fp": pa.array([fps[0]]), "check": pa.array([CHECK]),
            "input_fp": pa.array([fps[1]]), "pass_line": pa.array([PASS_LINE]), "pass_line_utc": stamp,
            "started_utc": stamp, "result": pa.array(["PASS" if n_fail == 0 else "FAIL"]),
            "n_cases": pa.array([n_cases], pa.int64()), "n_pass": pa.array([n_cases - n_fail], pa.int64()),
            "n_fail": pa.array([n_fail], pa.int64()), "run_s": pa.array([run_s], pa.float64())}
    return pa.table(cols)


def run_receipt(root: str, draft: str, folder: str) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-B", os.path.join(root, *RECEIPT_PARTS), draft, folder]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=RECEIPT_LIMIT_S, check=False)


def refuse(code: int, fault: str) -> int:
    sys.stderr.write("REFUSED: " + fault + "\n")
    return code


# ---------- L5 entry ----------

def read_inputs(args: argparse.Namespace) -> tuple[list[str], list[str]] | str:
    """The template's level-2 headings and the index's tools, or the reason to refuse."""
    if not os.path.isdir(args.tool_dir):
        return f"--tool-dir is not a folder: {args.tool_dir}"
    if not os.path.isdir(args.out):
        return f"--out is not a folder: {args.out}"
    try:
        wanted = [h for h, _, _ in level2_headings(read_text(args.template))]
        tools = read_index_tools(args.index)
    except (OSError, pa.ArrowException) as exc:
        return f"cannot read input: {exc}"
    if not wanted:
        return f"the template has no level-2 heading: {args.template}"
    if tools is None:
        return f"the index has no tool column: {args.index}"
    return wanted, tools


def main(argv: list[str]) -> int:
    started = int(time.time())
    clock = time.monotonic()
    args = parse_args(argv)
    inputs = read_inputs(args)
    if isinstance(inputs, str):
        return refuse(2, inputs)
    wanted, tools = inputs
    rows, n_cases, read = check_folder(args.tool_dir, wanted, args.index, tools)
    n_fail = len(rows)
    fps = (sha16([os.path.abspath(__file__)]), sha16(read + [args.template, args.index]))
    draft = os.path.join(args.out, DRAFT)
    root = os.path.dirname(os.path.abspath(args.index))
    try:
        write_parquet(findings_table(rows), os.path.join(args.out, FINDINGS))
        write_parquet(draft_table(n_cases, n_fail, fps, started, time.monotonic() - clock), draft)
        done = run_receipt(root, draft, args.out)
        os.remove(draft)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return refuse(3, f"cannot write outputs: {exc}")
    if done.returncode != 0:
        return refuse(3, f"receipt tool exit {done.returncode}: {done.stderr.strip()}")
    sys.stdout.write(done.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
