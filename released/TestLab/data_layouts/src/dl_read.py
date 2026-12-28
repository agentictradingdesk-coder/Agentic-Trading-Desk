"""L2 readers of data_layouts: day folder names, the coin list of a day index, proof code names, and the guard's answers.

Names only: no value file is ever opened. A day folder is listed with os.scandir; hidden names (starting with '.') are
neither parts nor asides; '.aside_' names are counted apart. The guard (the reader named in SETTINGS.json) is asked only
in a child process (subprocess, 60 s timeout), never imported here.
Namings of a store root: day=YYYYMMDD folders; KEY=VALUE folders (a coin) holding day=YYYYMMDD folders; or entries named
NAME_COIN_YYYYMMDD (a file suffix allowed). Refuses nothing: a missing, refused or empty root is a status text.
"""
import json
import os
import subprocess
import sys

TIMEOUT = 60
CHILD = r"""
import importlib.util, json, sys
sys.argv[0] = "data_layouts"
spec = importlib.util.spec_from_file_location("guard_reader", sys.argv[1])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
if sys.argv[2] == "bounds":
    print(json.dumps([getattr(m, "FIRST", None), getattr(m, "LAST", None)]))
else:
    day, rows = sys.argv[3], sys.argv[4].split(",")
    cp = m.codes(int(day))
    dy = getattr(m, "_dy", None)
    out = {}
    for code, part in cp.items():
        have = rows
        if dy is not None:
            have = dy.index(day, part)["readings"].get(code, {}).get("coins_with_rows", [])
        out[code] = [r for r in rows if r in have]
    print(json.dumps(out))
"""


class GuardFailed(Exception):
    """The guard child failed or timed out (exit 3 in the entry)."""


class Day:
    """One day of a store: its day number, sorted part names, aside count, coins (None: no coin index) and, on a
    proof day, the parsed BASE index (names only)."""

    def __init__(self, day: int, parts: tuple[str, ...], aside: int, coins: list[str] | None,
                 base: dict[str, object] | None = None) -> None:
        self.day = day
        self.parts = parts
        self.aside = aside
        self.coins = coins
        self.base = base


def _visible(path: str) -> list[os.DirEntry[str]]:
    with os.scandir(path) as it:
        return [e for e in it if not e.name.startswith(".")]


def _day_of(text: str) -> int | None:
    return int(text) if len(text) == 8 and text.isdigit() else None


def _split(names: list[str]) -> tuple[tuple[str, ...], int]:
    parts = tuple(sorted(n for n in names if ".aside_" not in n))
    return parts, len(names) - len(parts)


def read_coins(path: str, full: bool) -> tuple[list[str] | None, dict[str, object] | None]:
    """The 'coins' list of a day index (one open; only the head is read unless full) and, when full, the whole dict."""
    if not os.path.isfile(path):
        return None, None
    with open(path, "rb") as f:
        if full:
            got = json.loads(f.read())
            coins = got.get("coins") if isinstance(got, dict) else None
            return (list(coins) if isinstance(coins, list) else None), (got if isinstance(got, dict) else None)
        raw = f.read(1 << 16)
        for _ in range(2):
            at = raw.find(b'"coins":')
            if at >= 0:
                text = raw[at + 8:].decode("utf-8", "replace").lstrip()
                try:
                    coins, _end = json.JSONDecoder().raw_decode(text)
                    return (list(coins) if isinstance(coins, list) else None), None
                except ValueError:
                    pass
            raw += f.read()
    return None, None


def list_day_folder(path: str, day: int, full: bool) -> Day:
    """A day=YYYYMMDD folder -> Day; coins from BASE/index.json (whole when full)."""
    parts, aside = _split([e.name for e in _visible(path)])
    coins, base = read_coins(os.path.join(path, "BASE", "index.json"), full)
    return Day(day, parts, aside, coins, base)


def list_root(root: str, full_days: set[int]) -> tuple[str, list[Day]]:
    """A store root -> (status, days in day order). status is '' when days were found, else the reason
    ('missing', 'refused: ...', 'empty: no day folder in a known naming')."""
    if not os.path.exists(root):
        return "missing: no such root", []
    try:
        top = _visible(root)
    except OSError as exc:
        return f"refused: {exc.strerror or exc}", []
    days = [(d, e) for e in top if e.name.startswith("day=") and (d := _day_of(e.name[4:])) is not None]
    if days:
        return "", [list_day_folder(e.path, d, d in full_days) for d, e in sorted(days, key=lambda x: x[0])]
    found = _keyed(top) or _named(top)
    if not found:
        return "empty: no day folder in a known naming", []
    return "", found


def _keyed(top: list[os.DirEntry[str]]) -> list[Day]:
    """KEY=VALUE folders (VALUE a coin) holding day=YYYYMMDD folders: a day's parts are the union of its entries."""
    names: dict[int, set[str]] = {}
    coins: dict[int, set[str]] = {}
    aside: dict[int, int] = {}
    for e in top:
        key, sep, coin = e.name.partition("=")
        if not sep or key == "day" or not e.is_dir():
            continue
        for de in _visible(e.path):
            d = _day_of(de.name[4:]) if de.name.startswith("day=") else None
            if d is None or not de.is_dir():
                continue
            got = [x.name for x in _visible(de.path)]
            names.setdefault(d, set()).update(n for n in got if ".aside_" not in n)
            aside[d] = aside.get(d, 0) + sum(".aside_" in n for n in got)
            coins.setdefault(d, set()).add(coin)
    return [Day(d, tuple(sorted(names[d])), aside[d], sorted(coins[d])) for d in sorted(names)]


def _named(top: list[os.DirEntry[str]]) -> list[Day]:
    """Entries named NAME_COIN_YYYYMMDD[.suffix]: a folder gives its entries as parts, a file its name without
    _COIN_YYYYMMDD; the coin comes from the name."""
    names: dict[int, set[str]] = {}
    coins: dict[int, set[str]] = {}
    aside: dict[int, int] = {}
    for e in top:
        stem, dot, suffix = e.name.partition(".")
        bits = stem.split("_")
        d = _day_of(bits[-1]) if len(bits) >= 3 else None
        if d is None:
            continue
        coin = bits[-2]
        if e.is_dir():
            got = [x.name for x in _visible(e.path)]
        else:
            got = ["_".join(bits[:-2]) + dot + suffix]
        names.setdefault(d, set()).update(n for n in got if ".aside_" not in n)
        aside[d] = aside.get(d, 0) + sum(".aside_" in n for n in got)
        coins.setdefault(d, set()).add(coin)
    return [Day(d, tuple(sorted(names[d])), aside[d], sorted(coins[d])) for d in sorted(names)]


def index_codes(day_dir: str, day: Day, rows: list[str]) -> dict[str, list[str]]:
    """Closed proof day: {code: rows with a row for it} from the part index files (names only; guard not called).
    The BASE index kept from the listing is used, never read again."""
    out: dict[str, list[str]] = {}
    for part in day.parts:
        if ".tmp_" in part:
            continue
        if part == "BASE" and day.base is not None:
            ix: object = day.base
        else:
            p = os.path.join(day_dir, part, "index.json")
            if not os.path.isfile(p):
                continue
            with open(p, "rb") as f:
                ix = json.loads(f.read())
        readings = ix.get("readings", {}) if isinstance(ix, dict) else {}
        for code, meta in readings.items() if isinstance(readings, dict) else ():
            have = meta.get("coins_with_rows", []) if isinstance(meta, dict) else []
            out.setdefault(str(code), [])
            out[str(code)] = sorted(set(out[str(code)]) | {r for r in rows if r in have})
    return out


def _child(args: list[str]) -> object:
    try:
        proc = subprocess.run([sys.executable, "-B", "-c", CHILD, *args], capture_output=True, text=True,
                              timeout=TIMEOUT, check=False)
    except subprocess.TimeoutExpired as exc:
        raise GuardFailed(f"guard call {args[1]} timed out after {TIMEOUT} s") from exc
    lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
    if proc.returncode != 0 or not lines:
        raise GuardFailed(f"guard call {args[1]} failed: {proc.stderr.strip()[-800:]}")
    return json.loads(lines[-1])


def guard_bounds(reader: str) -> tuple[int, int] | None:
    """The reader's own FIRST and LAST, asked in a child process; None when it has no such pair."""
    got = _child([reader, "bounds"])
    if isinstance(got, list) and len(got) == 2 and all(isinstance(x, int) for x in got):
        return int(got[0]), int(got[1])
    return None


def guard_codes(reader: str, day: int, rows: list[str]) -> dict[str, list[str]]:
    """Open proof day: {code: rows with a row for it} from the guard's codes(day), asked in a child process."""
    got = _child([reader, "codes", str(day), ",".join(rows)])
    if not isinstance(got, dict):
        raise GuardFailed("guard call codes gave no mapping")
    return {str(k): [str(r) for r in v] for k, v in got.items() if isinstance(v, list)}
