"""idea_pool V0.1: one table of every trading idea the lab has, its status, the step it reached and where its result is.

Usage:
  python3 -B src/idea_pool.py init [--settings DIR]
  python3 -B src/idea_pool.py add --card CARD.toml [--settings DIR]
  python3 -B src/idea_pool.py status --id ID --status S --step N --result-link L [--settings DIR]
  python3 -B src/idea_pool.py show [--id ID] [--settings DIR]
  python3 -B src/idea_pool.py check [--settings DIR]
add and status run under strategy_receipt seal. One row per part file; the pool as read is the newest row of each idea.
Exit 0 done or check PASS, 1 check FAIL, 2 refused and nothing written, 3 failed.
"""
import argparse
import datetime
import hashlib
import importlib.util
import io
import os
import re
import sys
import time
import tomllib
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

VERSION = "V0.1"
SETTINGS_FILE = "settings.parquet"
SETTING_KEYS = ["pool_dir", "ledger_dir", "plans_file", "decisions_file", "provenance_path", "receipt_lib",
                "look_alike"]
SCHEMA = pa.schema([
    ("idea_id", pa.string()), ("mechanism", pa.string()), ("if_false", pa.string()),
    ("other_explanation", pa.string()), ("rough_size_vs_fee", pa.float64()), ("rough_size_source", pa.string()),
    ("sources", pa.string()), ("status", pa.string()), ("step_reached", pa.int64()), ("result_link", pa.string()),
    ("same_as", pa.string()), ("what_is_new", pa.string()), ("written_at", pa.string()),
])
MAY_BE_NULL = ("result_link", "same_as", "what_is_new")
FILE_COLUMN = "__filename"
STATUSES = ["NEW", "IN WALK", "SHOWN", "NOT SHOWN", "CANNOT TELL"]
RESULTS = ("SHOWN", "NOT SHOWN", "CANNOT TELL")
LAST_STEP = 14
TEXT_FIELDS = {"mechanism": "mechanism", "if_false": "if false", "other_explanation": "other explanation",
               "rough_size_source": "rough size source"}
SIZE_WORDS = "rough size against the fee"
CARD_ORDER = ["mechanism", "if_false", "other_explanation", "rough_size_vs_fee", "rough_size_source", "sources"]
PART_NAME = re.compile(r"part_([1-9][0-9]*)\.parquet")
IDEA_ID = re.compile(r"I([0-9]{4,})")
PLAN_LINK = re.compile(r"[0-9]+\.[0-9]+")
DECISION_LINK = re.compile(r"D[0-9]+")
WORD = re.compile(r"[^\W_]+")
TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
THIS_FILE = Path(__file__).resolve()


class Refused(Exception):
    """A refusal: exit 2, nothing written."""


class Failed(Exception):
    """A file that cannot be read or written: exit 3."""


class Parser(argparse.ArgumentParser):
    """A wrong command is refused in one line, like every other refusal."""

    def error(self, message):
        raise Refused(message)


# ---------- L1 settings ----------

def read_settings_row(path: Path) -> dict:
    with pq.ParquetFile(path) as pf:
        missing = [k for k in SETTING_KEYS if k not in pf.schema_arrow.names]
        if missing:
            raise Refused(f"settings miss {', '.join(missing)}: {path}")
        rows = pf.read(columns=SETTING_KEYS).to_pylist()
    if len(rows) != 1:
        raise Refused(f"settings must hold one row: {path}")
    return rows[0]


def load_settings(folder: str | None) -> dict:
    """The one row of settings.parquet, every key filled."""
    path = (Path(folder) if folder else THIS_FILE.parents[1] / "settings") / SETTINGS_FILE
    if not path.is_file():
        raise Refused(f"settings missing: {path}")
    try:
        conf = read_settings_row(path)
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"settings cannot be read: {path}: {exc}") from exc
    for key in SETTING_KEYS:
        good = isinstance(conf[key], float) if key == "look_alike" else isinstance(conf[key], str) and conf[key]
        if not good:
            raise Refused(f"settings hold no good {key}: {path}")
    return conf


def load_module(path: str, name: str):
    """A lab module imported from the path in settings."""
    if not os.path.isfile(path):
        raise Refused(f"{name} is not there: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise Refused(f"{name} cannot be imported: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def need_folders(conf: dict) -> None:
    for key in ("pool_dir", "ledger_dir"):
        if not os.path.isdir(conf[key]):
            raise Refused(f"{key} is not there, run init first: {conf[key]}")


# ---------- L2 readers ----------

def part_paths(pool_dir: str) -> dict[int, Path]:
    """Every part of the pool folder: part number -> path, in number order."""
    found = {}
    for path in Path(pool_dir).resolve().iterdir():
        match = PART_NAME.fullmatch(path.name)
        if match and path.is_file():
            found[int(match.group(1))] = path
    return dict(sorted(found.items()))


def read_pool(parts: dict[int, Path]) -> list[tuple[int, dict]]:
    """(part number, its one row) of every part, in number order, read in one go."""
    if not parts:
        return []
    paths = [str(p) for p in parts.values()]
    data = pq.ParquetDataset(paths, schema=SCHEMA)
    rows = data.read(columns=[*SCHEMA.names, FILE_COLUMN]).to_pylist()
    by_name = {os.path.basename(r.pop(FILE_COLUMN)): r for r in rows}
    if len(rows) != len(parts) or len(by_name) != len(parts):
        raise Failed("the pool cannot be read: a part does not hold one row")
    pool = [(n, by_name[path.name]) for n, path in parts.items()]
    for n, row in pool:
        empty = [k for k in SCHEMA.names if row[k] is None and k not in MAY_BE_NULL]
        if empty:
            raise Failed(f"the pool cannot be read: part_{n} has no {', '.join(empty)}")
    return pool


def parse_card(path: str) -> dict:
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def read_card(path: str) -> dict:
    try:
        return parse_card(path)
    except (OSError, ValueError) as exc:
        raise Refused(f"card cannot be read: {path}: {exc}") from exc


def plan_has(path: str, entry: str) -> bool:
    """A heading line or a dated line numbered entry, matched whole; any other line is prose."""
    number = re.escape(entry)
    line_form = re.compile(rf"#+ +{number} |{number} \(20")
    with open(path, encoding="utf-8", errors="replace") as fh:
        return any(line_form.match(line) for line in fh)


def decision_has(path: str, decision: str) -> bool:
    """decision is a whole value of the column id; the file is plain tab-separated text, quote marks mean nothing."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        header = fh.readline().rstrip("\n").split("\t")
        if "id" not in header:
            raise Failed(f"the decisions file has no column id: {path}")
        at = header.index("id")
        return any(line.rstrip("\n").split("\t")[at:at + 1] == [decision] for line in fh)


def link_found(link: str, conf: dict) -> bool:
    if link.startswith(os.sep):
        return os.path.exists(link)
    if PLAN_LINK.fullmatch(link):
        return plan_has(conf["plans_file"], link)
    if DECISION_LINK.fullmatch(link):
        return decision_has(conf["decisions_file"], link)
    return False


# ---------- L3 compute ----------

def latest(pool: list[tuple[int, dict]]) -> dict[str, tuple[int, dict]]:
    """The pool as read: idea_id -> (part number, row) of its newest row."""
    return {row["idea_id"]: (n, row) for n, row in pool}


def id_number(idea_id: str) -> int:
    """The number of an idea id; 0 when it is not of the form."""
    match = IDEA_ID.fullmatch(idea_id)
    return int(match.group(1)) if match else 0


def next_id(ideas: dict[str, tuple[int, dict]]) -> str:
    return f"I{1 + max((id_number(i) for i in ideas), default=0):04d}"


def word_set(text: str) -> set[str]:
    return set(WORD.findall(text.lower()))


def look_alike(mechanism: str, ideas: dict[str, tuple[int, dict]], line: float) -> str | None:
    """The idea whose mechanism words overlap most, at the line or over it; the lowest id on a tie."""
    words = word_set(mechanism)
    best, named = 0.0, None
    for idea_id in sorted(ideas, key=id_number):
        other = word_set(ideas[idea_id][1]["mechanism"])
        either = words | other
        share = len(words & other) / len(either) if either else 0.0
        if share >= line and share > best:
            best, named = share, idea_id
    return named


def is_blank(value) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def empty_fault(card: dict) -> str | None:
    """The first card field that is empty, in the card's order."""
    for field in CARD_ORDER:
        value = card.get(field)
        if is_blank(value) or (field == "sources" and value == []):
            return f"{TEXT_FIELDS.get(field, SIZE_WORDS if field == 'rough_size_vs_fee' else field)} is empty"
    return None


def as_size(value) -> float | None:
    """The rough size as a float; None when it is text, true/false or not finite."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        size = float(value)
    except OverflowError:
        return None
    return size if abs(size) < float("inf") else None


def source_fault(sources) -> str | None:
    if not isinstance(sources, list):
        return "sources is not a list of link and verified"
    for source in sources:
        link = source.get("link") if isinstance(source, dict) else source
        if is_blank(link):
            return "sources is empty"
        if not isinstance(source, dict) or not isinstance(source.get("verified"), bool):
            return f"source {link} has no verified mark"
        if not isinstance(link, str):
            return f"source {link} is not text"
    return None


def card_fault(card: dict) -> str | None:
    """Why the card does not fit the form, or None."""
    empty = empty_fault(card)
    if empty:
        return empty
    if as_size(card["rough_size_vs_fee"]) is None:
        return f"{SIZE_WORDS} is not a number"
    for field, words in {**TEXT_FIELDS, "same_as": "same_as", "what_is_new": "what_is_new"}.items():
        if not isinstance(card.get(field, ""), str):
            return f"{words} is not text"
    return source_fault(card["sources"])


def repeat_fault(card: dict, ideas: dict[str, tuple[int, dict]], line: float) -> str | None:
    """Why the card repeats an idea of the pool, or None."""
    same_as = card.get("same_as")
    if is_blank(same_as):
        alike = look_alike(card["mechanism"], ideas, line)
        return f"looks like idea {alike}: name same_as" if alike else None
    if same_as not in ideas:
        return f"idea {same_as} is not in the pool"
    status = ideas[same_as][1]["status"]
    if status in RESULTS and is_blank(card.get("what_is_new")):
        return f"idea {same_as} already has a result {status}: say what is new"
    return None


def status_fault(args: argparse.Namespace, ideas: dict[str, tuple[int, dict]]) -> str | None:
    if args.id not in ideas:
        return f"idea {args.id} is not in the pool"
    if args.status not in STATUSES:
        return f"status {args.status} is not one of {', '.join(STATUSES)}"
    if not 1 <= args.step <= LAST_STEP:
        return f"step {args.step} is outside 1 to {LAST_STEP}"
    return None


def clock_text() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime(TIME_FORMAT)


def card_row(card: dict, idea_id: str) -> dict:
    """The row of a new idea."""
    sources = [f"{s['link']} | {'verified' if s['verified'] else 'not verified'}" for s in card["sources"]]
    row = {field: card[field] for field in TEXT_FIELDS}
    row.update(idea_id=idea_id, rough_size_vs_fee=as_size(card["rough_size_vs_fee"]), sources="\n".join(sources),
               status=STATUSES[0], step_reached=1, result_link=None, written_at=clock_text())
    for field in ("same_as", "what_is_new"):
        row[field] = None if is_blank(card.get(field)) else card[field]
    return row


def stamp_faults(prints: dict[str, str], stamps: list[dict]) -> list[str]:
    """Parts whose latest stamp is missing, foreign or of other bytes, and stamped files that are gone."""
    newest: dict[str, list[dict]] = {}
    for stamp in sorted(stamps, key=lambda s: s["time_utc"]):
        held = newest.get(stamp["output_path"], [])
        same = [s for s in held if s["time_utc"] == stamp["time_utc"]]
        newest[stamp["output_path"]] = [*same, stamp]
    faults = []
    for path, now in prints.items():
        name, found = os.path.basename(path), newest.get(path)
        if not found:
            faults.append(f"{name} has no stamp")
        elif any(os.path.basename(s["program_path"]) != THIS_FILE.name for s in found):
            faults.append(f"{name} was stamped by another program")
        elif any(s["output_fp"] != now for s in found):
            faults.append(f"{name} changed after its stamp")
    return faults + [f"stamped but not in the pool: {path}" for path in sorted(newest) if path not in prints]


def run_fault(numbers: list[int], what: str) -> list[str]:
    ok = sorted(numbers) == list(range(1, len(numbers) + 1))
    return [] if ok else [f"{what} do not run from 1 with no gap"]


# ---------- L4 writers ----------

def stage_receipt(receipt, source: str, role: str, table: pa.Table, n_ideas: int) -> None:
    """The whole receipt, staged before the part is written: seal keeps it only when the tool ends with 0."""
    receipt.input(source, role)
    receipt.scope([], [], table.num_rows)
    receipt.nothing_left_out()
    receipt.table("idea row", table)
    receipt.number("ideas in pool", n_ideas, "ideas", None, None)
    receipt.done()


def bytes_print(table: pa.Table) -> str:
    """The fingerprint the part must have: the same table written in memory."""
    buffer = io.BytesIO()
    pq.write_table(table, buffer)
    return hashlib.sha256(buffer.getvalue()).hexdigest()[:16]


def write_part(conf: dict, number: int, table: pa.Table, source: str) -> None:
    """One new part by exclusive create, read back, then its stamp: a part not written whole is never stamped."""
    provenance = load_module(conf["provenance_path"], "provenance")
    path = Path(conf["pool_dir"]) / f"part_{number}.parquet"
    try:
        provenance.write_new(table, path)
    except FileExistsError as exc:
        raise Failed(f"part_{number} was taken by another write: run it again") from exc
    if provenance.fingerprint(path) != bytes_print(table):
        raise Failed(f"part_{number} was not written whole")
    run_id = f"part_{number}:{time.time_ns()}"
    provenance.stamp(conf["ledger_dir"], path, THIS_FILE, VERSION, run_id, [source])


def write_row(conf: dict, receipt, row: dict, parts: dict[int, Path], source: str, role: str, n_ideas: int) -> None:
    if not os.path.isfile(conf["provenance_path"]):
        raise Refused(f"provenance is not there: {conf['provenance_path']}")
    table = pa.Table.from_pylist([row], schema=SCHEMA)
    stage_receipt(receipt, source, role, table, n_ideas)
    write_part(conf, 1 + max(parts, default=0), table, source)


# ---------- L5 entry ----------

def open_receipt(conf: dict):
    """The staged receipt; the library itself refuses a run outside seal."""
    need_folders(conf)
    return load_module(conf["receipt_lib"], "strategy_receipt").open_receipt()


def run_init(conf: dict, _args: argparse.Namespace) -> int:
    for key in ("pool_dir", "ledger_dir"):
        os.makedirs(conf[key], exist_ok=True)
    return 0


def run_add(conf: dict, args: argparse.Namespace) -> int:
    receipt = open_receipt(conf)
    card = read_card(args.card)
    parts = part_paths(conf["pool_dir"])
    ideas = latest(read_pool(parts))
    fault = card_fault(card) or repeat_fault(card, ideas, conf["look_alike"])
    if fault:
        raise Refused(fault)
    row = card_row(card, next_id(ideas))
    write_row(conf, receipt, row, parts, args.card, "card", len(ideas) + 1)
    return 0


def run_status(conf: dict, args: argparse.Namespace) -> int:
    receipt = open_receipt(conf)
    parts = part_paths(conf["pool_dir"])
    ideas = latest(read_pool(parts))
    fault = status_fault(args, ideas)
    if fault is None and not link_found(args.result_link, conf):
        fault = f"result link {args.result_link} is not a path, a plan entry or a decision id"
    if fault:
        raise Refused(fault)
    number, held = ideas[args.id]
    row = {**held, "status": args.status, "step_reached": args.step, "result_link": args.result_link,
           "written_at": clock_text()}
    write_row(conf, receipt, row, parts, str(parts[number]), "idea part", len(ideas))
    return 0


def run_show(conf: dict, args: argparse.Namespace) -> int:
    need_folders(conf)
    ideas = latest(read_pool(part_paths(conf["pool_dir"])))
    if args.id is not None and args.id not in ideas:
        raise Refused(f"idea {args.id} is not in the pool")
    if args.id is not None:
        row = ideas[args.id][1]
        lines = [f"{k}: {'none' if row[k] is None else row[k]}" for k in SCHEMA.names]
    else:
        rows = [ideas[i][1] for i in sorted(ideas, key=id_number)]
        lines = [f"{r['idea_id']} | {r['status']} | step {r['step_reached']} | {r['result_link'] or 'no result link'}"
                 f" | {r['mechanism']}" for r in rows]
    sys.stdout.write("".join(f"{line}\n" for line in lines))
    return 0


def run_check(conf: dict, _args: argparse.Namespace) -> int:
    need_folders(conf)
    provenance = load_module(conf["provenance_path"], "provenance")
    parts = part_paths(conf["pool_dir"])
    ideas = latest(read_pool(parts))
    prints = {str(p): provenance.fingerprint(p) for p in parts.values()}
    known = {p.name for p in parts.values()}
    faults = [f"not a part of the pool: {name}" for name in sorted(os.listdir(conf["pool_dir"])) if name not in known]
    faults += stamp_faults(prints, provenance.read_ledger(Path(conf["ledger_dir"])))
    faults += run_fault(list(parts), "part numbers") + run_fault([id_number(i) for i in ideas], "idea ids")
    word = "FAIL" if faults else "PASS"
    end = f"{word}: {len(ideas)} ideas, {len(parts)} parts, {len(faults)} faults"
    sys.stdout.write("".join(f"{line}\n" for line in [*faults, end]))
    return 1 if faults else 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    top = Parser(prog="idea_pool", allow_abbrev=False)
    sub = top.add_subparsers(dest="cmd", required=True)
    made = {}
    for name in RUNS:
        made[name] = sub.add_parser(name, allow_abbrev=False)
        made[name].add_argument("--settings")
    made["add"].add_argument("--card", required=True)
    made["show"].add_argument("--id")
    for flag in ("--id", "--status", "--result-link"):
        made["status"].add_argument(flag, required=True)
    made["status"].add_argument("--step", required=True, type=int)
    return top.parse_args(argv)


RUNS = {"init": run_init, "add": run_add, "status": run_status, "show": run_show, "check": run_check}


def say(word: str, why: object) -> None:
    """One plain line on stderr, whatever the reason holds."""
    sys.stderr.write(f"{word}: {' '.join(str(why).splitlines())}\n")


def main(argv: list[str]) -> int:
    try:
        args = parse_args(argv)
        return RUNS[args.cmd](load_settings(args.settings), args)
    except Refused as exc:
        say("REFUSED", exc)
        return 2
    except (Failed, OSError, pa.ArrowException, ValueError, KeyError) as exc:
        say("FAILED", exc)
        return 3


if __name__ == "__main__":  # pragma: no cover: run as a command in a child process
    sys.exit(main(sys.argv[1:]))
