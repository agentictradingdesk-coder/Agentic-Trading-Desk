"""repair_wait_met: tell Baker the day a repair item's awaited tool is out (P6 check R6).

Command: repair_wait_met.py check --list LIST_TOML --now UTC_ISO --tools-root TOOLS_ROOT
Reads the repair list once (tomllib) and, for each item with a non-empty waits_for_tool, the first 3 lines of
TOOLS_ROOT/NAME/STATUS.md (once per tool). Prints one tab-separated line per kept item (id, tool, out, status_time,
result) and a check line. Exit 0: no wait met; 1: a wait met; 2: REFUSED. Writes nothing, deletes nothing.
"""

import argparse
import sys
import tomllib
from datetime import UTC, datetime
from pathlib import Path

ISO_SHAPE = "dddd-dd-ddTdd:dd:ddZ"
ISO_LEN = len(ISO_SHAPE)
PASSED = "All steps passed"


class Refused(Exception):
    """A fault in the inputs: the check prints REFUSED with the reason and exits 2."""


# ---------------------------------------------------------------- L2 readers


def read_list(path: Path) -> list[dict[str, object]]:
    """Read the repair list once; return its [[item]] tables in list order. Refuses an unreadable or non-TOML file."""
    try:
        with open(path, "rb") as fh:
            data = tomllib.load(fh)
    except (OSError, ValueError) as err:
        raise Refused(f"{path}: {err}") from err
    raw = data.get("item", [])
    return [it for it in raw if isinstance(it, dict)] if isinstance(raw, list) else []


def read_status_head(root: Path, name: str) -> list[str] | None:
    """Return the first 3 lines of ROOT/NAME/STATUS.md without line ends (readline on newline=''), or None if absent."""
    path = root / name / "STATUS.md"
    if not path.is_file():
        return None
    with open(path, encoding="utf-8", errors="replace", newline="") as fh:
        return [fh.readline().rstrip("\r\n") for _ in range(3)]


# ---------------------------------------------------------------- L3 compute


def parse_iso(text: object) -> datetime | None:
    """A UTC ISO time to the second (YYYY-MM-DDTHH:MM:SSZ) as an aware datetime, or None if it is not one.

    The form is checked character by character, then datetime.fromisoformat (C code, no strptime) reads it.
    """
    if not isinstance(text, str) or len(text) != ISO_LEN:
        return None
    for pos, char in enumerate(text):
        want = ISO_SHAPE[pos]
        if (want == "d" and not ("0" <= char <= "9")) or (want != "d" and char != want):
            return None
    try:
        return datetime.fromisoformat(text[:-1]).replace(tzinfo=UTC)
    except ValueError:
        return None


def check_name(name: object, label: str, root: Path) -> str:
    """The awaited tool name, refused unless it is one plain folder name (no '/', '\\', '..', leading '.')."""
    if not isinstance(name, str) or "/" in name or "\\" in name or name.startswith("."):
        raise Refused(f'item {label}: waits_for_tool must be one folder name under {root}/ (no "/" or "..")')
    return name


def kept_items(items: list[dict[str, object]], now: datetime, root: Path) -> list[tuple[int, str, datetime]]:
    """Items with a non-empty waits_for_tool as (id, tool, updated); every field checked before any STATUS.md read."""
    kept = []
    for item in items:
        name = item.get("waits_for_tool")
        if name is None or (isinstance(name, str) and not name.strip()):
            continue
        item_id = item.get("id")
        label = str(item_id) if item_id is not None else "?"
        tool = check_name(name, label, root)
        if not isinstance(item_id, int) or isinstance(item_id, bool):
            raise Refused(f"item {label}: id")
        updated = parse_iso(item.get("updated"))
        if updated is None:
            raise Refused(f"item {label}: updated")
        if updated > now:
            raise Refused(f"item {label}: updated {item.get('updated')} is after now")
        kept.append((item_id, tool, updated))
    return kept


def parse_status(lines: list[str] | None, name: str, now: datetime) -> tuple[str, str, datetime | None]:
    """(out, status_time text, status_time) from STATUS.md's first 3 lines; refuses a status time after now."""
    if lines is None:
        return "missing", "-", None
    first = lines[0].rstrip()
    inner = first[first.rfind("(") + 1:-1] if first.endswith(")") and "(" in first else ""
    when = parse_iso(inner)
    if when is not None and when > now:
        raise Refused(f"{name}: STATUS.md time {inner} is after now")
    out = "yes" if PASSED in lines[2] else "no"
    return out, (inner if when is not None else "-"), when


def item_result(item_id: int, tool: str, updated: datetime, status: tuple[str, str, datetime | None]) -> str:
    """'REPAIR_WAIT_MET ID TOOL out since TIME' when out is yes and updated is strictly before the status time."""
    out, text, when = status
    if out == "yes" and when is not None and updated < when:
        return f"REPAIR_WAIT_MET {item_id} {tool} out since {text}"
    return "ok"


def check_line(rows: list[list[str]]) -> tuple[str, int]:
    """The check line and exit code: n is the met count when any is met, else the kept count."""
    if not rows:
        return "ok no item waits for a tool", 0
    met = sum(1 for row in rows if row[4] != "ok")
    if met:
        return f"REPAIR_WAIT_MET ({met} items)", 1
    return f"ok {len(rows)} items wait, none met", 0


def build_rows(list_path: Path, now: datetime, root: Path) -> list[list[str]]:
    """Every item line, worked in full before anything is printed (a refusal prints no item line)."""
    kept = kept_items(read_list(list_path), now, root)
    heads: dict[str, tuple[str, str, datetime | None]] = {}
    rows = []
    for item_id, tool, updated in kept:
        if tool not in heads:
            heads[tool] = parse_status(read_status_head(root, tool), tool, now)
        status = heads[tool]
        rows.append([str(item_id), tool, status[0], status[1], item_result(item_id, tool, updated, status)])
    return rows


# ---------------------------------------------------------------- L4 writer and L5 entry


def format_lines(rows: list[list[str]], check: str) -> str:
    """Tab-separated item lines, then the check line."""
    return "".join("\t".join(row) + "\n" for row in rows) + check + "\n"


PARSERS: dict[str, argparse.ArgumentParser] = {}


def command_parser() -> argparse.ArgumentParser:
    """The command's parser (check --list --now --tools-root), built once per process and kept in PARSERS."""
    if "check" in PARSERS:
        return PARSERS["check"]
    parser = argparse.ArgumentParser(prog="repair_wait_met")
    sub = parser.add_subparsers(dest="cmd", required=True)
    chk = sub.add_parser("check", help="report repair items whose awaited tool is out")
    chk.add_argument("--list", required=True, type=Path)
    chk.add_argument("--now", required=True)
    chk.add_argument("--tools-root", required=True, type=Path)
    PARSERS["check"] = parser
    return parser


def main() -> int:
    """Parse the command, run the check, print its lines; return 0, 1 or 2."""
    args = command_parser().parse_args()
    try:
        now = parse_iso(args.now)
        if now is None:
            raise Refused(f"--now {args.now}: not a UTC ISO time YYYY-MM-DDTHH:MM:SSZ")
        rows = build_rows(args.list, now, args.tools_root)
    except Refused as err:
        sys.stdout.write(f"REFUSED: {err}\n")
        return 2
    check, code = check_line(rows)
    sys.stdout.write(format_lines(rows, check))
    return code


if __name__ == "__main__":
    sys.exit(main())
