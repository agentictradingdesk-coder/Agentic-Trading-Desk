"""approval_checks, the check later: the rule run again for each sampled moment on cut data, each in a child of its own.

First the control (child/control_rule.py) runs the very same way: when it gets a value after its cut, that is a fault.
"""
import datetime
import json
import os
import random
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from approval_parts import (
    CANNOT,
    FAIL,
    FLAG,
    NOISE,
    PASS,
    WHOLE,
    WORD,
    Fault,
    Line,
    Outcome,
    RefusedCall,
    Rows,
    Settings,
    check_keys,
    is_empty,
    is_kind,
    load_columns,
    named,
)

CHILD = Path(__file__).resolve().parent / "child"
CONTROL = CHILD / "control_rule.py"
CONTROL_BASE = "control.parquet"
CHILD_LIMIT_S = 600
NOON_S = 43200
HINDSIGHT = "hindsight"
FULL = 100.0
MARK = ["mark", ""]
PROGRAM_FOLDERS = tuple(Path(os.path.realpath(p)) for p in (
    sys.prefix, sys.base_prefix, os.path.dirname(os.__file__), CHILD, "/System", "/usr/lib", "/usr/share", "/dev", "/etc",
    "/var/db"))


@dataclass(frozen=True)
class Base:
    """One table the rule ranks against, and the column that says when a row was known."""

    name: str
    table: pa.Table
    known: str


@dataclass(frozen=True)
class Moment:
    """One coin and second, with the row of the picks table."""

    coin: str
    t: int
    row: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Answer:
    """What one child gave: the row (None when no answer, with why) and the notes of its hook."""

    moment: Moment
    row: dict[str, Any] | None
    why: str
    notes: list[list[str]]
    folder: Path


# ---------- inputs ----------

def load_picks(path: Path) -> tuple[Rows, list[str]]:
    """Every row of T in order of coin and second, and its columns."""
    table = load_columns(path,{"coin": WORD, "t": WHOLE, "picked": FLAG}, {}, every=True)
    check_keys(table, ("coin", "t"), path.name)
    if table["picked"].null_count:
        raise RefusedCall(f"{path.name}: a row with no picked")
    return sorted(table.to_pylist(), key=lambda r: (r["coin"], r["t"])), table.column_names


def load_base(path: Path) -> Base:
    """One base table; refused when no column says when a row was known."""
    table = load_columns(path,{}, {}, every=True)
    known = next((c for c in ("known_t", "t") if c in table.column_names), None)
    if known is None:
        raise RefusedCall(f"{path.name} has neither known_t nor t")
    kind = table.schema.field(known).type
    if not is_kind(kind, "number"):
        raise RefusedCall(f"{path.name}: {known} is not a number of seconds")
    return Base(path.name, table, known)


def base_files(folder: Path) -> list[Path]:
    """Every parquet file of the folder of bases, by name."""
    if not folder.is_dir():
        raise RefusedCall(f"not a folder: {folder}")
    return sorted(p for p in folder.glob("*.parquet") if not p.name.startswith("."))


def draw(rows: Rows, seed: int) -> list[Moment]:
    """Every picked row and as many refused ones drawn by the seed, in order; none when either kind is missing."""
    picked, refused = [r for r in rows if r["picked"]], [r for r in rows if not r["picked"]]
    if not picked or not refused:
        return []
    drawn = random.Random(seed).sample(refused, min(len(picked), len(refused)))
    return [Moment(r["coin"], r["t"], r) for r in sorted(picked + drawn, key=lambda r: (r["coin"], r["t"]))]


# ---------- one child ----------

def child_env(folder: Path, t: int, reader: Path) -> dict[str, str]:
    """The environment of a rule's process: its cut, the cut reader, the list its hook writes, its own temporary folder."""
    path = os.pathsep.join(x for x in (str(CHILD), os.environ.get("PYTHONPATH", "")) if x)
    return {**os.environ, "PYTHONPATH": path, "PYTHONDONTWRITEBYTECODE": "1", "LAB_CUT_S": str(t),
            "LAB_READER_PATH": str(reader), "LAB_OPENED_LIST": str(folder / "opened"), "TMPDIR": str(folder)}


def read_notes(path: Path) -> list[list[str]]:
    """What the hook wrote; a fault when it does not begin with its mark: the child had no cut."""
    lines = []
    if path.is_file():
        with open(path, "rb") as fh:
            lines = [json.loads(x) for x in fh.read().splitlines()]
    if not lines or lines[0] != MARK:
        raise Fault("a child ran without its cut")
    return lines


def read_answer(path: Path) -> dict[str, Any] | None:
    """The one row of F; None when it is not there or not one row with picked."""
    if not path.is_file():
        return None
    try:
        with pq.ParquetFile(path) as f:
            rows = f.read(columns=f.schema_arrow.names).to_pylist()
    except pa.ArrowException:
        return None
    return rows[0] if len(rows) == 1 else None


def run_child(rule: Path, moment: Moment, bases: list[Base], reader: Path) -> Answer:
    """Run the rule for one moment on the base rows known before it, in a folder of its own that goes with it."""
    with tempfile.TemporaryDirectory(prefix="approval_") as name:
        folder = Path(os.path.realpath(name))
        cut, out = folder / "bases", folder / "answer.parquet"
        cut.mkdir()
        for base in bases:
            pq.write_table(base.table.filter(pc.field(base.known) < moment.t), cut / base.name)
        call = [sys.executable, "-B", str(rule), "--coin", moment.coin, "--t", str(moment.t), "--bases", str(cut),
                "--out", str(out)]
        row, why = None, ""
        env = {**child_env(folder, moment.t, reader), "LAB_RULE_FOLDER": os.path.realpath(rule.parent)}
        try:
            done = subprocess.run(call, cwd=folder, env=env, timeout=CHILD_LIMIT_S,
                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            row = read_answer(out) if done.returncode == 0 else None
            why = f"exit {done.returncode}"
        except subprocess.TimeoutExpired:
            why = f"over {CHILD_LIMIT_S} s"
        if row is not None and "picked" not in row:
            row, why = None, "no picked in its row"
        return Answer(moment, row, why, read_notes(folder / "opened"), folder)


# ---------- the control ----------

def run_control(moment: Moment, reader: Path) -> Answer:
    """The control at one cut; a fault when it gives no answer, or gets a value it must not."""
    times = pa.array([moment.t - 1, moment.t, moment.t + 1], pa.int64())
    answer = run_child(CONTROL, moment, [Base(CONTROL_BASE, pa.table({"t": times}), "t")], reader)
    if answer.row is None:
        raise Fault(f"the control gave no answer ({answer.why})")
    if answer.row["leaks"]:
        raise Fault("the control got a value from after its cut")
    return answer


def control(first: Moment, reader: Path) -> tuple[bool, list[Answer]]:
    """Whether the reader's cut is proven: the control withheld something at the first sampled moment, else at noon of
    the reader's own first open day."""
    answers = [run_control(first, reader)]
    row = answers[0].row or {}
    if not row["withheld"] and row["first"]:
        day = datetime.datetime.strptime(str(row["first"]), "%Y%m%d").replace(tzinfo=datetime.UTC)
        answers.append(run_control(Moment(row["coin"], int(day.timestamp()) + NOON_S), reader))
    return bool((answers[-1].row or {})["withheld"]), answers


def run_moments(rule: Path, moments: list[Moment], bases: list[Base], known: Settings) -> list[Answer]:
    """Every moment, so many children at a time; a fault in one starts no other."""
    with ThreadPoolExecutor(max_workers=known.children) as pool:
        waits = [pool.submit(run_child, rule, m, bases, known.reader) for m in moments]
        try:
            return [w.result() for w in waits]
        except BaseException:
            pool.shutdown(wait=True, cancel_futures=True)
            raise


# ---------- judging ----------

def is_same(mine: Any, given: Any) -> bool:
    """Equal within the noise for numbers, else equal; or both empty."""
    if is_empty(mine) or is_empty(given):
        return is_empty(mine) and is_empty(given)
    if isinstance(mine, int | float) and isinstance(given, int | float):
        return mine == given or abs(mine - given) <= NOISE
    return bool(mine == given)


def differing(answer: Answer) -> list[str]:
    """The columns whose given value is not that of T."""
    row = answer.row or {}
    return [c for c, x in row.items() if c in answer.moment.row and not is_same(answer.moment.row[c], x)]


def taken_as(path: Path, answer: Answer, rule: Path, reader_folders: set[Path]) -> str:
    """What an opened file is: allowed, past (the reader's own, past its cut) or outside."""
    if path.is_relative_to(answer.folder) or any(path.is_relative_to(p) for p in PROGRAM_FOLDERS):
        return "allowed"
    beside = path.parent.parent if path.parent.name == "__pycache__" else path.parent
    if path == rule or (beside == rule.parent and path.suffix in (".py", ".pyc")):
        return "allowed"
    return "past" if any(path.is_relative_to(p) for p in reader_folders) else "outside"


def sort_files(answers: list[Answer], rule: Path, reader_folders: set[Path]) -> tuple[list[str], list[str]]:
    """The files read past the cut reader, and the files and programs outside, each once."""
    past, outside = set(), set()
    for answer in answers:
        for kind, text in answer.notes:
            if kind == "start":
                outside.add(f"the program {text}")
            elif kind == "open":
                found = taken_as(Path(text), answer, rule, reader_folders)
                if found != "allowed":
                    (past if found == "past" else outside).add(text)
    return sorted(past), sorted(outside)


def unseen_ways(answers: list[Answer]) -> list[str]:
    """The ways to read files that no list can hold, which the rule used, each once."""
    return [f"cannot be seen: {x}" for x in sorted({text for a in answers for kind, text in a.notes if kind == "unseen"})]


def why_not_told(answers: list[Answer], past: list[str], columns: list[str]) -> list[str]:
    """Why same cannot be told from the answers; empty when it can."""
    uncut = sorted({text for a in answers for kind, text in a.notes if kind == "uncut"})
    why = [f"the reader call {x} cannot be cut" for x in uncut]
    why += [f"the reader's file {x} is read past its cut" for x in past]
    strange = sorted({c for a in answers for c in a.row or {} if c not in columns})
    why += [f"the rule gives {c}, which the picks have not" for c in strange]
    return why + [f"the rule gives no answer at {a.moment.coin} {a.moment.t}, {a.why}" for a in answers if a.row is None]


def same_line(answers: list[Answer], why: list[str]) -> Line:
    """The line same: one difference is FAIL, whatever else cannot be told."""
    told = [a for a in answers if a.row is not None]
    odd = [(a, differing(a)) for a in told]
    odd = [(a, columns) for a, columns in odd if columns]
    if odd:
        one, columns = odd[0]
        detail = (f"{len(odd)} of {len(told)} moments differ, the first {one.moment.coin} {one.moment.t} "
                  f"in {named(columns)}")
        return Line("same", FULL * (len(told) - len(odd)) / len(told), FULL, FAIL, detail)
    return Line("same", None, FULL, CANNOT) if why else Line("same", FULL, FULL, PASS)


def none_line(name: str, count: int, detail: list[str]) -> Line:
    """A line that asks for none."""
    return Line(name, float(count), 0.0, FAIL if count else PASS, named(detail))


def name_lines(picks: Path, columns: list[str], bases: list[Base]) -> list[Line]:
    """The lines hindsight and not live."""
    tables = [(picks.name, columns), *((b.name, b.table.column_names) for b in bases)]
    later_names = [f"{c} of {name}" for name, names in tables for c in names if HINDSIGHT in c.lower()]
    dead = {b.name: sum(x is not None and not x for x in b.table["live"].to_pylist())
            for b in bases if "live" in b.table.column_names}
    return [none_line(HINDSIGHT, len(later_names), later_names),
            none_line("not live", sum(dead.values()), [f"{n} rows of {name}" for name, n in dead.items() if n])]


def not_compared(answers: list[Answer], columns: list[str]) -> list[str]:
    """The printed line that names the columns of T the rule does not give."""
    given = [set(a.row) for a in answers if a.row is not None]
    missing = [c for c in columns if c not in ("coin", "t") and given and not all(c in g for g in given)]
    return [f"not compared, as the rule does not give it: {', '.join(missing)}"] if missing else []


def check_later(picks: Path, rule: Path, folder: Path, known: Settings) -> Outcome:
    """Nothing from later: the control, then every sampled moment again on cut data."""
    rows, columns = load_picks(picks)
    if not rule.is_file():
        raise RefusedCall(f"no such rule: {rule}")
    files = base_files(folder)
    bases = [load_base(p) for p in files]
    inputs = [picks, rule, *files]
    lines = name_lines(picks, columns, bases)
    moments = draw(rows, known.seed)
    if not moments:
        why = ["no picked row" if not any(r["picked"] for r in rows) else "no refused row"]
        return Outcome([Line("same", None, FULL, CANNOT), *lines, Line("outside files", None, 0.0, CANNOT)], inputs, [], why)
    program = Path(os.path.realpath(rule))
    proven, controls = control(moments[0], known.reader)
    answers = run_moments(program, moments, bases, known)
    reader_folders = {Path(os.path.realpath(known.reader)).parent}
    reader_folders |= {Path(text) for a in (*controls, *answers) for kind, text in a.notes if kind == "folder"}
    past, outside = sort_files(answers, program, reader_folders)
    why = [] if proven else ["the cut of the reader is not proven: the control had nothing withheld"]
    why += why_not_told(answers, past, columns)
    unseen = unseen_ways(answers)
    lines = [same_line(answers, why), *lines, none_line("outside files", len(unseen + outside), unseen + outside)]
    said = [f"outside files: {x}" for x in unseen]
    return Outcome(lines, inputs, said + not_compared(answers, columns), why)
