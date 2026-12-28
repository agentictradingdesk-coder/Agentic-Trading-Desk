"""L1 settings of data_layouts: the store list (DATA_STORES.tsv) and the day rule (SETTINGS.json) of an index folder.

Inputs: the index folder named by the caller (--index-dir). Outputs: stores as (store, root, reader) in file order, the
SETTINGS.json dict. Refuses (Refused, exit 2 in the entry) a missing DATA_STORES.tsv or one whose header lacks store, root
or reader. No path is written in code: every root and the reader path come from these two files.
"""
import csv
import json
import os

NEEDED = ("store", "root", "reader")


class Refused(Exception):
    """A request the tool refuses before any output (exit 2)."""


def load_stores(index_dir: str) -> list[tuple[str, str, str]]:
    """DATA_STORES.tsv of index_dir -> [(store, root, reader)], one per store (its first row), in file order."""
    path = os.path.join(index_dir, "DATA_STORES.tsv")
    if not os.path.isfile(path):
        raise Refused(f"no DATA_STORES.tsv in {index_dir}")
    with open(path, newline="") as f:
        rows = list(csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    if not rows or not all(c in rows[0] for c in NEEDED):
        raise Refused(f"{path}: the header must hold {', '.join(NEEDED)}")
    head = rows[0]
    at = {c: head.index(c) for c in NEEDED}
    seen: dict[str, tuple[str, str, str]] = {}
    for r in rows[1:]:
        cells = r + [""] * (len(head) - len(r))
        store = cells[at["store"]].strip()
        if store and store not in seen:
            seen[store] = (store, cells[at["root"]].strip(), cells[at["reader"]].strip())
    return list(seen.values())


def load_settings(index_dir: str) -> dict[str, object]:
    """SETTINGS.json of index_dir as a dict; an absent file is an empty dict (no day rule, no reader)."""
    path = os.path.join(index_dir, "SETTINGS.json")
    if not os.path.isfile(path):
        return {}
    with open(path) as f:
        got = json.load(f)
    return got if isinstance(got, dict) else {}


def day_rule(settings: dict[str, object]) -> tuple[int, int] | None:
    """(first_open_day_reader, last_open_day) when SETTINGS.json holds both as day numbers, else None."""
    first, last = settings.get("first_open_day_reader"), settings.get("last_open_day")
    if isinstance(first, int) and isinstance(last, int):
        return first, last
    return None


def extra_roots(items: list[str]) -> list[tuple[str, str]]:
    """--extra-root NAME=PATH values -> [(NAME, PATH)]; a value without '=' or with an empty side is refused."""
    out: list[tuple[str, str]] = []
    for it in items:
        name, sep, path = it.partition("=")
        if not sep or not name.strip() or not path.strip():
            raise Refused(f"--extra-root wants NAME=PATH, got {it!r}")
        out.append((name.strip(), path.strip()))
    return out
