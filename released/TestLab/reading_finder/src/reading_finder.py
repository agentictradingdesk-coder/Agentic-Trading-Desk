"""reading_finder V0.1: every stored reading the lab's lookup finds for a concept's words, split into usable and excluded.

Usage (under strategy_receipt seal):
  python3 -B src/reading_finder.py find --words W --scope coin|market --run-last-day YYYY-MM-DD
                                        [--code CODE ...] [--settings DIR]
Every answer is the print of the lookup (settings lookup_path), kept word for word; the registers are never parsed here.
Exit 0 done; 2 refused, nothing written; 3 failed.
"""
import argparse
import datetime
import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import NoReturn

import pyarrow as pa
import pyarrow.parquet as pq

SETTING_KEYS = ("lookup_path", "receipt_lib", "last_allowed_day")
SCOPES = ("coin", "market")
LABELS = {"STATUS": "status", "MEANS": "means", "UNIT": "unit", "SCOPE": "scope_text", "STEP": "step",
          "WINDOW": "window", "MAY USE": "may_use", "FIRST DAY": "first_day", "LAST DAY": "last_day", "CARD": "card",
          "EMPTY MEANS": "empty_means", "NEVER READ AS": "never_as", "READ IT AS": "read_it_as"}
FLAGS = ("STOP", "CAUTION", "RULE")
HEAD = "== "
INDENT = "   "
UNKNOWN_CODE = ": NOT FOUND in "
NO_MATCH = "nothing matched"
NO_CARD = "NO_CARD"
LATE = "no day inside the run: FIRST DAY "
TEXT = pa.string()
SCHEMA = pa.schema([
    ("code", TEXT), ("name", TEXT), ("status", TEXT), ("flag", TEXT), ("means", TEXT), ("unit", TEXT),
    ("scope_text", TEXT), ("step", TEXT), ("window", TEXT), ("may_use", TEXT), ("first_day", TEXT),
    ("last_day", TEXT), ("card", TEXT), ("empty_means", TEXT), ("never_as", TEXT), ("read_it_as", TEXT),
    ("runs_to", TEXT), ("scope_match", pa.bool_()), ("usable", pa.bool_()), ("why_excluded", TEXT),
])


class Refused(Exception):
    """A refusal before any output: exit 2, one line."""


class Parser(argparse.ArgumentParser):
    """An argument parser whose errors are refusals of one line."""

    def error(self, message: str) -> NoReturn:
        raise Refused(message)


# ---------- settings ----------

def load_settings(folder: Path) -> dict:
    """The one row of settings.parquet."""
    path = folder / "settings.parquet"
    if not path.is_file():
        raise Refused(f"settings missing: {path}")
    pf = pq.ParquetFile(path)
    missing = [k for k in SETTING_KEYS if k not in pf.schema_arrow.names]
    if missing:
        raise Refused(f"settings key missing: {', '.join(missing)}")
    rows = pf.read(columns=list(SETTING_KEYS)).to_pylist()
    if len(rows) != 1:
        raise Refused(f"settings must hold one row, not {len(rows)}: {path}")
    empty = [k for k in SETTING_KEYS if not rows[0][k]]
    if empty:
        raise Refused(f"settings key empty: {', '.join(empty)}")
    return rows[0]


# ---------- readers: the lookup ----------

def load_module(name: str, path: str) -> ModuleType:
    """A python file as a module; its main does not run."""
    if not Path(path).is_file():
        raise Refused(f"file missing: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise Refused(f"not a python file: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def register_paths(lookup: str) -> list[str]:
    """The register files the lookup itself names, its environment overrides included; every one must be there."""
    mod = load_module("reading_finder_lookup", lookup)
    paths = list(dict.fromkeys([mod.METRICS, mod.METRICS2, mod.TRAPS, *mod.CATALOGS]))
    gone = [p for p in paths if not Path(p).is_file()]
    if gone:
        raise Refused(f"register file missing: {', '.join(gone)}")
    return paths


def ask_lookup(lookup: str, args: list[str], words: str) -> list[dict]:
    """The readings one call of the lookup prints."""
    done = subprocess.run([sys.executable, "-B", lookup, *args], capture_output=True, text=True)
    said = [x for x in done.stderr.split("\n") if x.strip()]
    last = said[-1].strip() if said else "nothing on its stderr"
    if done.returncode != 0:
        raise Refused(f"the lookup ended with {done.returncode}: {last}")
    if not done.stdout.strip():
        raise Refused(f"the lookup printed nothing: {last}")
    return parse(done.stdout, words)


def missing_row(code: str | None, words: str) -> dict:
    row = dict.fromkeys(SCHEMA.names)
    row.update(code=code, status="NOT FOUND", usable=False, why_excluded="NEW: " + words)
    return row


def start_row(line: str, words: str) -> dict:
    """The row a "== " line starts: a reading, or a code the lookup does not know."""
    rest = line[len(HEAD):]
    code, unknown, _ = rest.partition(UNKNOWN_CODE)
    if unknown and "  " not in code:
        return missing_row(code, words)
    code, gap, name = rest.partition("  ")
    if not gap or not code:
        raise Refused(f"the lookup printed a line this tool does not know: {line.strip()}")
    row = dict.fromkeys(SCHEMA.names)
    row.update(code=code, name=name or None)
    return row


def parse(text: str, words: str) -> list[dict]:
    """The lookup's print as rows, cut at line ends only; a line of any other form is refused."""
    lines = text.removesuffix("\n").split("\n")
    if lines == [NO_MATCH]:
        return [missing_row(None, words)]
    rows: list[dict] = []
    for line in lines:
        if line.startswith(HEAD):
            rows.append(start_row(line, words))
            continue
        label, colon, value = line[len(INDENT):].partition(": ")
        field = "flag" if label in FLAGS else LABELS.get(label)
        if not rows or not line.startswith(INDENT) or not colon or field is None or rows[-1][field] is not None:
            raise Refused(f"the lookup printed a line this tool does not know: {line.strip()}")
        rows[-1][field] = line[len(INDENT):] if field == "flag" else value or None
    return rows


# ---------- compute: the split ----------

def is_day(text: str | None) -> bool:
    return text is not None and len(text) == 8 and text.isascii() and text.isdigit()


def is_late(row: dict, end: str) -> bool:
    return is_day(row["first_day"]) and row["first_day"] > end


def reason(row: dict, end: str) -> str | None:
    """Why a reading is not usable, quoted from the lookup; None when it is usable."""
    flag = row["flag"] or ""
    if flag.startswith("STOP"):
        return flag.partition(": ")[2]
    if "not in the nightly build" in flag:
        return row["status"] or flag
    if "never the basis of a claim" in flag:
        return flag.partition(": ")[2]
    no_card = any((row[k] or "").startswith(NO_CARD) for k in ("status", "card"))
    if no_card and (row["may_use"] or "").startswith("NONE"):
        return NO_CARD
    if is_late(row, end):
        return LATE + row["first_day"]
    return None


def judge(row: dict, scope: str, end: str) -> dict:
    """The row with its split; a missing reading is already excluded and stays as it is."""
    if row["usable"] is False:
        return row
    why = reason(row, end)
    last = row["last_day"]
    return {**row, "usable": why is None, "why_excluded": why,
            "scope_match": None if row["scope_text"] is None else scope in row["scope_text"],
            "runs_to": end if is_day(last) and last > end else last}


def merged(found: list[dict], asked: list[dict]) -> list[dict]:
    """One row per code, in the words' place first."""
    by_code: dict = {}
    for row in found + asked:
        by_code.setdefault(row["code"], row)
    return list(by_code.values())


# ---------- writers ----------

def write_receipt(receipt, inputs: list[str], rows: list[dict], found: int, day: str) -> None:
    for path in inputs:
        receipt.input(path, "register")
    receipt.scope([], [], 0)
    late = sum(r["why_excluded"] == LATE + (r["first_day"] or "") for r in rows)
    receipt.left_out("rule", f"readings that start after the run last day {day}", late,
                     "FIRST DAY is after the run last day")
    receipt.table("readings", pa.Table.from_pylist(rows, schema=SCHEMA))
    usable = sum(r["usable"] for r in rows)
    receipt.number("found", found, "readings", found, None)
    receipt.number("usable", usable, "readings", len(rows), None)
    receipt.done()


def shown(row: dict) -> str:
    """One line for a person."""
    word = "USABLE" if row["usable"] else "EXCLUDED"
    parts = [f"{word} {row['code'] or '-'} {row['name'] or ''}", row["status"] or ""]
    if row["usable"]:
        parts += [f"{row['first_day'] or '?'} to {row['runs_to'] or '?'}", row["flag"] or ""]
    else:
        parts.append(row["why_excluded"])
    return " | ".join(" ".join(p.split()) for p in parts if p)


# ---------- entry ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    top = Parser(prog="reading_finder", allow_abbrev=False)
    sub = top.add_subparsers(dest="command", required=True)
    ap = sub.add_parser("find", allow_abbrev=False)
    ap.add_argument("--words", required=True)
    ap.add_argument("--scope", required=True)
    ap.add_argument("--run-last-day", required=True)
    ap.add_argument("--code", nargs="+", action="extend", default=[])
    ap.add_argument("--settings", default=str(Path(__file__).resolve().parents[1] / "settings"))
    return top.parse_args(argv)


def as_day(text: str, what: str) -> datetime.date:
    try:
        day = datetime.date.fromisoformat(text)
    except ValueError:
        raise Refused(f"{what} is not a date YYYY-MM-DD: {text}") from None
    if day.isoformat() != text:
        raise Refused(f"{what} is not a date YYYY-MM-DD: {text}")
    return day


def check_args(a: argparse.Namespace, last_allowed: str) -> None:
    if not a.words.strip():
        raise Refused("words are empty")
    if a.scope not in SCOPES:
        raise Refused(f"scope is not coin or market: {a.scope}")
    if as_day(a.run_last_day, "run last day") > as_day(last_allowed, "last_allowed_day"):
        raise Refused(f"run last day {a.run_last_day} is after {last_allowed}")
    if not all(c.strip() for c in a.code):
        raise Refused("a code is empty")


def run_find(a: argparse.Namespace) -> None:
    conf = load_settings(Path(a.settings))
    check_args(a, conf["last_allowed_day"])
    receipt = load_module("reading_finder_receipt", conf["receipt_lib"]).open_receipt()
    lookup = conf["lookup_path"]
    registers = register_paths(lookup)
    by_words = ask_lookup(lookup, ["--grep", a.words], a.words)
    asked = ask_lookup(lookup, a.code, a.words) if a.code else []
    end = a.run_last_day.replace("-", "")
    rows = [judge(r, a.scope, end) for r in merged(by_words, asked)]
    rows.sort(key=lambda r: not r["usable"])
    found = sum(r["code"] is not None for r in by_words)
    write_receipt(receipt, [lookup, *registers], rows, found, a.run_last_day)
    for row in rows:
        print(shown(row))


def main(argv: list[str] | None = None) -> int:
    try:
        run_find(parse_args(sys.argv[1:] if argv is None else argv))
    except Refused as exc:
        print("REFUSED: " + " ".join(str(exc).split("\n")), file=sys.stderr)
        return 2
    except (OSError, ValueError, AttributeError) as exc:
        print(f"FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
