"""approval_checks V0.1: four hard checks on a rule before it is approved.

Usage:
  python3 -B src/approval_checks.py clocks|late|cliff --table TABLE --out OUT [--settings DIR]
  python3 -B src/approval_checks.py later --picks T --rule RULE --bases BASES --out OUT [--settings DIR]
Every limit and both paths are rows of DIR/settings.parquet (settings/ in the tool home when not given). Inputs are read
in place; only OUT is written, by exclusive create.
Exit 0 = PASS, 1 = FAIL or CANNOT TELL, 2 = a refused call (reason on stderr, nothing written), 3 = a fault (stderr).
"""
import argparse
import datetime
import importlib.util
import itertools
import math
import sys
import time
from pathlib import Path
from types import ModuleType

import later
import pyarrow as pa
from approval_parts import (
    CANNOT,
    FAIL,
    NOISE,
    NUMBER,
    PASS,
    WHOLE,
    WORD,
    Line,
    Outcome,
    RefusedCall,
    Rows,
    Settings,
    check_keys,
    is_empty,
    load_columns,
    named,
    number_text,
)

VERSION = "V0.1"
CLOCKS = tuple(range(0, 60, 5))
OTHERS = CLOCKS[1:]
DELAYS = (0, 3, 9, 30, 60)
STEPS = (-1, 0, 1)
THIRDS = (1, 2, 3)
HALVES = {1: "first half", 2: "second half"}
BODY = {"coin": WORD, "t": WHOLE, "day": WORD, "r": NUMBER}
LISTED = {"clock": CLOCKS, "delay": DELAYS, "step": STEPS, "third": THIRDS}
SETTINGS_FILE = "settings.parquet"
LEDGER = "provenance"
OUT_SCHEMA = pa.schema([("check", pa.string()), ("line", pa.string()), ("value", pa.float64()),
                        ("limit", pa.float64()), ("result", pa.string())])

Limits = dict[str, float]


# ---------- L1 settings ----------

def whole_of(values: dict[str, str], key: str) -> int:
    """A settings value that is a whole number; else refused."""
    try:
        return int(values[key])
    except ValueError as exc:
        raise RefusedCall(f"{key} is not a whole number: {values[key]}") from exc


def number_of(values: dict[str, str], key: str) -> float:
    """A settings value that is a finite number; else refused."""
    try:
        found = float(values[key])
    except ValueError as exc:
        raise RefusedCall(f"{key} is not a number: {values[key]}") from exc
    if not math.isfinite(found):
        raise RefusedCall(f"{key} is not a number: {values[key]}")
    return found


def is_day(text: str) -> bool:
    """A calendar day written YYYY-MM-DD."""
    try:
        return datetime.date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


KEYS = ("HALF_DAY", "SEED", "AGE_MAX_S", "SHARE_CLOCKS", "CLOCKS_OVER_ZERO", "SHARE_LATE", "SHARE_CLIFF", "CLIFF_STEP",
        "CHILDREN", "READER_PATH", "PROVENANCE_PATH")


def load_settings(folder: Path) -> Settings:
    """settings.parquet of the folder; refused when it, a key or a value is missing or wrong."""
    table = load_columns(folder / SETTINGS_FILE, {"key": WORD, "value": WORD}, {})
    check_keys(table, ("key",), SETTINGS_FILE)
    values = {k: (v or "").strip() for k, v in zip(table["key"].to_pylist(), table["value"].to_pylist(), strict=True)}
    gone = [k for k in KEYS if not values.get(k)]
    if gone:
        raise RefusedCall(f"{SETTINGS_FILE} has no {', '.join(gone)}")
    known = Settings(
        values["HALF_DAY"], whole_of(values, "SEED"), number_of(values, "AGE_MAX_S"), number_of(values, "SHARE_CLOCKS"),
        number_of(values, "CLOCKS_OVER_ZERO"), number_of(values, "SHARE_LATE"), number_of(values, "SHARE_CLIFF"),
        number_of(values, "CLIFF_STEP"), whole_of(values, "CHILDREN"), Path(values["READER_PATH"]),
        Path(values["PROVENANCE_PATH"]))
    if not is_day(known.half_day):
        raise RefusedCall(f"HALF_DAY is not a day: {known.half_day}")
    if known.children < 1:
        raise RefusedCall("CHILDREN is less than 1")
    if not known.reader.is_file():
        raise RefusedCall(f"READER_PATH is not there: {known.reader}")
    return known


def load_provenance(folder: Path) -> ModuleType:
    """The released provenance module of the settings' folder; refused when it is not there."""
    path = folder / "provenance.py"
    spec = importlib.util.spec_from_file_location("provenance_of_the_settings", path)
    if not path.is_file() or spec is None or spec.loader is None:
        raise RefusedCall(f"PROVENANCE_PATH holds no provenance.py: {folder}")
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True  # a release folder is never written
    spec.loader.exec_module(module)
    return module


# ---------- L2 readers ----------

def load_rows(path: Path, keys: dict[str, str], more: dict[str, str], optional: dict[str, str], known: Settings) -> Rows:
    """The rows of a check's table, each with its half; refused for a key twice, a value not listed or a wrong day."""
    table = load_columns(path, {**keys, **BODY, **more}, optional)
    check_keys(table, (*keys, "coin", "t"), path.name)
    rows = table.to_pylist()
    wrong = sorted({str(r["day"]) for r in rows if not is_day(r["day"] or "")})
    if wrong:
        raise RefusedCall(f"{path.name}: not a day: {named(wrong)}")
    for column in [c for c in LISTED if c in table.column_names]:
        odd = sorted({str(r[column]) for r in rows if r[column] not in LISTED[column]})
        if odd:
            raise RefusedCall(f"{path.name}: {column} not listed: {named(odd)}")
    return [{**r, "half": 1 if r["day"] <= known.half_day else 2} for r in rows]


# ---------- L3 checks ----------

def mean(numbers: list[float]) -> float:
    """The plain mean."""
    return math.fsum(numbers) / len(numbers)


def means_by(rows: Rows, *names: str) -> dict[tuple, float]:
    """The mean r of the rows of each value of the named columns."""
    groups: dict[tuple, list[float]] = {}
    for row in rows:
        groups.setdefault(tuple(row[n] for n in names), []).append(row["r"])
    return {k: mean(v) for k, v in groups.items()}


def above_zero(name: str, value: float) -> Line:
    """A line that asks for more than 0."""
    return Line(name, value, 0.0, PASS if value > 0 else FAIL)


def share_line(name: str, part: float, whole: float, limit: float) -> Line:
    """A share of a mean: at the limit counts; a share of nothing or less fails."""
    if whole <= 0:
        return Line(name, None, limit, FAIL)
    value = part / whole
    return Line(name, value, limit, PASS if value >= limit - NOISE else FAIL)


def outcome(limits: Limits, why: list[str], lines: list[Line], said: list[str], path: Path) -> Outcome:
    """The outcome of a table check: with a why, no line is judged."""
    if why:
        return Outcome([Line(n, None, x, CANNOT) for n, x in limits.items()], [path], [], why)
    return Outcome(lines, [path], said)


def empty_r(rows: Rows) -> list[str]:
    """The rows whose r is empty."""
    return [f"an empty r at {r['coin']} {r['t']}" for r in rows if is_empty(r["r"]) or not math.isfinite(r["r"])]


def half_gaps(rows: Rows, label: str) -> list[str]:
    """What is missing of the rows of one clock, delay or step: all of it, or a half."""
    if not rows:
        return [f"{label} is missing"]
    there = {r["half"] for r in rows}
    return [f"{label} has no row in the {word}" for half, word in HALVES.items() if half not in there]


def old_readings(rows: Rows, age_max_s: float) -> list[str]:
    """The rows whose oldest reading is too old or has no age."""
    why = []
    for r in rows:
        age = r["oldest_reading_s"]
        if is_empty(age) or age > age_max_s:
            text = "has no age" if is_empty(age) else f"is {number_text(age)} s old"
            name = r["oldest_reading"] or "with no name"
            why.append(f"reading {name} {text} at clock {r['clock']} {r['coin']} {r['t']}")
    return why


def clock_gaps(rows: Rows, known: Settings, concept: bool) -> list[str]:
    """Why clocks cannot be told; empty when it can."""
    why = old_readings(rows, known.age_max_s) + empty_r(rows)
    for clock in CLOCKS:
        mine = [r for r in rows if r["clock"] == clock]
        why += half_gaps(mine, f"clock {clock}")
        if concept and mine:
            for third in THIRDS:
                why += half_gaps([r for r in mine if r["third"] == third], f"third {third} of clock {clock}")
    return why


def concept_lines(rows: Rows) -> list[Line]:
    """The concept form: third 3 over third 1 in each half, over the 12 clocks."""
    by = means_by(rows, "third", "half", "clock")
    return [above_zero(f"third {word}", mean([by[3, half, c] for c in CLOCKS]) - mean([by[1, half, c] for c in CLOCKS]))
            for half, word in HALVES.items()]


def abc_lines(rows: Rows, known: Settings) -> list[Line]:
    """The lines a, b and c."""
    by_half, whole = means_by(rows, "half", "clock"), means_by(rows, "clock")
    lines = [above_zero(f"a {word}", mean([by_half[half, c] for c in OTHERS])) for half, word in HALVES.items()]
    over = float(sum(whole[c,] > 0 for c in OTHERS))
    lines.append(Line("b", over, known.clocks_over_zero, PASS if over >= known.clocks_over_zero else FAIL))
    eleven = mean([whole[c,] for c in OTHERS])
    return [*lines, share_line("c", eleven, whole[0,], known.share_clocks)]


def check_clocks(path: Path, known: Settings) -> Outcome:
    """The same at other seconds of the minute."""
    ages = {"oldest_reading_s": NUMBER, "oldest_reading": WORD}
    rows = load_rows(path, {"clock": WHOLE}, ages, {"third": WHOLE}, known)
    concept = bool(rows) and "third" in rows[0]
    limits: Limits = {"a first half": 0.0, "a second half": 0.0, "b": known.clocks_over_zero, "c": known.share_clocks}
    if concept:
        limits = {"third first half": 0.0, "third second half": 0.0}
    why = clock_gaps(rows, known, concept)
    if why:
        return outcome(limits, why, [], [], path)
    whole = means_by(rows, "clock")
    said = [f"mean of the 11 clocks {number_text(mean([whole[c,] for c in OTHERS]))}",
            f"to report: the mean of the 12 clocks {number_text(mean([whole[c,] for c in CLOCKS]))}"]
    return outcome(limits, [], concept_lines(rows) if concept else abc_lines(rows, known), said, path)


def check_late(path: Path, known: Settings) -> Outcome:
    """Bought late."""
    rows = load_rows(path, {"delay": WHOLE}, {}, {}, known)
    limits: Limits = {f"{d} s {word}": 0.0 for d in DELAYS[1:] for word in HALVES.values()}
    limits["60 s share"] = known.share_late
    why = empty_r(rows)
    for delay in DELAYS:
        why += half_gaps([r for r in rows if r["delay"] == delay], f"delay {delay}")
    moments = {d: {(r["coin"], r["t"]) for r in rows if r["delay"] == d} for d in DELAYS}
    why += [f"delay {d} has other moments than delay 0" for d in DELAYS if moments[d] and moments[d] != moments[0]]
    if why:
        return outcome(limits, why, [], [], path)
    by_half, whole = means_by(rows, "delay", "half"), means_by(rows, "delay")
    lines = [above_zero(f"{d} s {word}", by_half[d, half]) for d in DELAYS[1:] for half, word in HALVES.items()]
    lines.append(share_line("60 s share", whole[60,], whole[0,], known.share_late))
    return outcome(limits, [], lines, [], path)


def step_gaps(rows: Rows, cut: str, cliff_step: float) -> list[str]:
    """Why one cut cannot be told: a step or a half missing, or steps not one step looser and one step tighter."""
    by_step = {s: [r for r in rows if r["step"] == s] for s in STEPS}
    why = list(itertools.chain.from_iterable(half_gaps(by_step[s], f"{cut} step {s}") for s in STEPS))
    if why:
        return why
    size = {s: len(by_step[s]) for s in STEPS}
    for s in (-1, 1):
        if abs(abs(size[s] - size[0]) - cliff_step * size[0]) > 1 + NOISE:
            why.append(f"{cut} step {s} has {size[s]} rows, not one step from the {size[0]} of step 0")
    if (size[-1] - size[0]) * (size[1] - size[0]) >= 0:
        why.append(f"{cut} has not one step with more rows and one with fewer")
    return why


def cut_lines(rows: Rows, cut: str, share: float) -> list[Line]:
    """The six lines of one cut."""
    by_half, whole = means_by(rows, "step", "half"), means_by(rows, "step")
    lines = []
    for s in (-1, 1):
        lines += [above_zero(f"{cut} {s} {word}", by_half[s, half]) for half, word in HALVES.items()]
        lines.append(share_line(f"{cut} {s} share", whole[s,], whole[0,], share))
    return lines


def check_cliff(path: Path, known: Settings) -> Outcome:
    """Each cut one step looser and one step tighter."""
    rows = load_rows(path, {"cut": WORD, "step": WHOLE}, {}, {}, known)
    cuts = sorted({r["cut"] for r in rows})
    mine = {c: [r for r in rows if r["cut"] == c] for c in cuts}
    limits: Limits = {f"{c} {s} {word}": known.share_cliff if word == "share" else 0.0
                      for c in cuts for s in (-1, 1) for word in (*HALVES.values(), "share")}
    why = empty_r(rows) + ([] if cuts else ["no cut in the table"])
    for cut in cuts:
        why += step_gaps(mine[cut], cut, known.cliff_step)
    if why:
        return outcome(limits, why, [], [], path)
    return outcome(limits, [], [x for c in cuts for x in cut_lines(mine[c], c, known.share_cliff)], [], path)


# ---------- L4 writers ----------

def say(text: str) -> None:
    """One printed line, for a person."""
    sys.stdout.write(text + "\n")


def printed(found: Outcome) -> list[str]:
    """Every printed line, the last one last."""
    out = []
    for x in found.lines:
        text = f"{x.name}: {number_text(x.value)} (limit {number_text(x.limit)}) {x.result}"
        out.append(f"{text}: {x.detail}" if x.detail and x.result != PASS else text)
    return [*out, *found.said, found.last_line()]


def write_receipt(out: Path, check: str, found: Outcome, stamped: list[Path], provenance: ModuleType, began: float) -> None:
    """The receipt under the next free number, then its stamp; a receipt that gets no stamp is taken away."""
    ledger = out / LEDGER
    ledger.mkdir(parents=True, exist_ok=True)
    rows = [{"check": check, "line": x.name, "value": x.value, "limit": x.limit, "result": x.result} for x in found.lines]
    table = pa.Table.from_pylist(rows, schema=OUT_SCHEMA)
    for k in itertools.count(1):
        path = out / f"approval_{check}_{k}.parquet"
        if path.exists():
            continue
        try:
            provenance.write_new(table, path)
        except FileExistsError:
            continue  # another run took this number first
        try:
            run_id = f"{check} {k}, {time.perf_counter() - began:.2f} s"
            provenance.stamp(ledger, path, Path(__file__).resolve(), VERSION, run_id, stamped)
        except BaseException:
            path.unlink(missing_ok=True)
            raise
        return


# ---------- L5 entry ----------

TABLE_CHECKS = {"clocks": check_clocks, "late": check_late, "cliff": check_cliff}


def parse_args(argv: list[str]) -> argparse.Namespace:
    """The one command; argparse itself ends a wrong call with exit 2."""
    parser = argparse.ArgumentParser(prog="approval_checks", allow_abbrev=False)
    sub = parser.add_subparsers(dest="check", required=True)
    for name in ("later", *TABLE_CHECKS):
        one = sub.add_parser(name, allow_abbrev=False)
        for option in ("--picks", "--rule", "--bases") if name == "later" else ("--table",):
            one.add_argument(option, required=True, type=Path)
        one.add_argument("--out", required=True, type=Path)
        one.add_argument("--settings", type=Path, default=Path(__file__).resolve().parents[1] / "settings")
    return parser.parse_args(argv)


def run_check(args: argparse.Namespace, began: float) -> int:
    """Check, write, then print: a fault in writing prints no PASS. Returns 0 or 1."""
    known = load_settings(args.settings)
    provenance = load_provenance(known.provenance)
    if args.check == "later":
        found = later.check_later(args.picks, args.rule, args.bases, known)
    else:
        found = TABLE_CHECKS[args.check](args.table, known)
    stamped = [*found.inputs, args.settings / SETTINGS_FILE]
    write_receipt(args.out, args.check, found, stamped, provenance, began)
    for line in printed(found):
        say(line)
    return 0 if found.last_line() == PASS else 1


def main(argv: list[str]) -> int:
    """Run the one command: 0 or 1 from the check, 2 for a refused call, 3 for anything else."""
    began = time.perf_counter()
    args = parse_args(argv)
    try:
        return run_check(args, began)
    except RefusedCall as exc:
        sys.stderr.write(f"REFUSED CALL: {exc}\n")
        return 2
    except Exception as exc:  # any fault is 3: Python's own 1 would read as a FAIL
        sys.stderr.write(f"FAULT: {type(exc).__name__}: {exc}\n")
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
