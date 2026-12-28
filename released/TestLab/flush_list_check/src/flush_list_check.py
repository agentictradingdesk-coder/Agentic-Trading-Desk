"""flush_list_check V0.1: six checks (C1..C6) that the flush list fed to flush_entry is right, before any study uses it.

Usage: python -B src/flush_list_check.py --flushes EVENTCLOCK_MAG.parquet --guard GUARD_V9G.py
           --eventclock EVENTCLOCK.parquet --room-list FLUSHALL_ROOM2.parquet --floor-rule FLOOR_RULE.txt
           --keep-list FLUSH_KEEP_V2.parquet [--word-bands WORD_BANDS.parquet] --seed SEED --out OUT_DIR
The table words (open_table, layer MAIN), the forced dollars (open_numbers) and the closes (prices) are read only through
the guard imported from --guard, on its allowed coin-days, with its day edge (d0, d0 + 86400].
Writes c1_rebuild .. c6_keep, summary (parquet) and one receipt per check through the lab's receipt tool.
Exit 0 = written (a FAIL check is written as it is), 2 = bad or missing input, 3 = sha16 mismatch, guard refusal,
a day on or after the cutoff, output already there, or receipt tool failed (ARCHITECTURE 6.5).
"""
import argparse
import datetime
import hashlib
import importlib.util
import math
import random
import re
import subprocess
import sys
import time
import types
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

TOOL = "flush_list_check"
DAY = 86400
MIN = 60
EPOCH = datetime.date(1970, 1, 1)
CUTOFF = datetime.date(2026, 6, 1)  # R12: never read data from this day on
CUTOFF_DAY = (CUTOFF - EPOCH).days
GUARD_REFUSALS = ("NotAllowedDay", "Superseded", "RawAllDays", "ListChanged")
SHA = {"flushes": "3b8f5c3b73f42eaf", "eventclock": "b17998a205a80f66", "room_list": "114867ebfe0a8d9d",
       "floor_rule": "e30d771e482857fb", "keep_list": "c6c7f38d5e9fb243"}  # decisions.toml input stamps
NAMED = ("HYPE_321", "ETH_794", "ZEC_618", "BTC_748", "ETH_451")  # ask C2: the 5 named flushes
N_DRAWN = 5  # ask C2: + 5 drawn by the stamped seed
N_MISSING = 10  # ask C3: 10 random very-large+ minutes
N_SMALLEST = 10  # ask C4: the 10 smallest
LOOK = range(-10, 6)  # ask C2: minutes t0-10 .. t0+5
BEFORE = 10  # ask C2: no very-large+ minute in the 10 minutes before
GAP = 5 * MIN  # decisions.toml episode: joined at a gap of 5 min or less
ROOM_MOVES = 60  # decisions.toml room_before: closes t0-61 .. t0-1, 60 moves
KEEP_ROOM = 0.35  # ask: kept = room_before >= 0.35
RESCUE_COSTS = 3.0  # ask: |1-min move| >= 3 costs
RESCUE_MIN = 3  # ask: within 3 min
ROOM_TOL = 1e-9  # ask C5: equal to 1e-9
PCT = 100.0  # rulings 3 and 4: moves in percent of price, cost as stored in percent
FLOOR_Q = 0.10  # decisions.toml C6 small: the coin's 10th percentile of own3
OWN_MS = range(-10, 3)  # decisions.toml C6: minutes -10 .. 2
OWN3_MS = (0, 1, 2)
WORD_COLS = {"sell_bn": "bn", "sell_hl": "hl", "mkt_sell": "mk"}
PARTS = ("bn", "hl", "mk")
LEVEL = {"large": 1, "very large": 2, "huge": 3, "extreme": 4}  # decisions.toml very-large+
VLPLUS = 2
WORD_RX = re.compile(r"extreme|huge|very large|large")
COINS_RX = re.compile(r"in (\d+) of \d+ measured coins")
MKT_COINS = 10  # decisions.toml flush minute: mkt_sell printed in at least 10 measured coins
MAIN_COLS = ["minute_t", "dim", "part", "window", "column", "text"]
# speed (B7 real run): only the rows the ask names are read from MAIN, inside the guard's own read
MAIN_FILTER = [("dim", "==", "forced"), ("part", "==", "INTO"), ("window", "==", "LAST"),
               ("column", "in", list(WORD_COLS))]
NO_WORDS = "no word definition given"
TABLES = ("c1_rebuild", "c2_look", "c2_verdict", "c3_missing", "c4_size", "c5_room", "c6_keep", "summary")
PASS_LINES = {
    "C1": "the same flushes at the same t0, 0 differences; every difference listed with its reason",
    "C2": "t0 is the first very-large+ minute of its episode, no very-large+ minute in the 10 minutes before, side test",
    "C3": "0 drawn very-large+ minutes without a reason",
    "C4": "every flush's word agrees with its size vs usual by the word definition; any disagreement listed",
    "C5": "room_before recount equal to the stored value within 1e-9; the rescued: rescue minute recounted",
    "C6": "small, late and keep recounted from the floor rule equal the keep list, 0 differences",
}
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_LIMIT_S = 60
DRAFT = "receipt_draft.part"
TS = pa.timestamp("s", tz="UTC")
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
I64, F64, STR, BOOL = pa.int64(), pa.float64(), pa.string(), pa.bool_()
SCHEMAS = {
    "c1_rebuild": [("coin", STR), ("t0_list", I64), ("t0_rebuilt", I64), ("flush_id", STR), ("status", STR),
                   ("reason", STR)],
    "c2_look": [("flush_id", STR), ("m", I64), ("t", I64), ("usd_bn", F64), ("usd_hl", F64), ("usd_mkt", F64),
                ("word_bn", STR), ("word_hl", STR), ("word_mkt", STR), ("price_costs", F64)],
    "c2_verdict": [("flush_id", STR), ("drawn", BOOL), ("first_of_episode", BOOL), ("running_before", BOOL),
                   ("side_ok", BOOL), ("side_note", STR), ("pass", BOOL)],
    "c3_missing": [("coin", STR), ("t", I64), ("reason", STR), ("pass", BOOL)],
    "c4_size": [("flush_id", STR), ("coin", STR), ("t0", I64), ("part", STR), ("usd_t0", F64), ("usual_p10", F64),
                ("usual_p90", F64), ("word", STR), ("band_from", F64), ("band_to", F64), ("agrees", BOOL),
                ("note", STR)],
    "c5_room": [("flush_id", STR), ("room_list", F64), ("room_recount", F64), ("abs_diff", F64), ("room_pass", BOOL),
                ("rescued", BOOL), ("rescue_t_list", I64), ("rescue_t_recount", I64), ("rescue_pass", BOOL)],
    "c6_keep": [("flush_id", STR), ("coin", STR), ("own3_list", F64), ("own3_recount", F64), ("floor_recount", F64),
                ("small_list", BOOL), ("small_recount", BOOL), ("late_list", BOOL), ("late_recount", BOOL),
                ("keep_list", BOOL), ("keep_recount", BOOL), ("status", STR), ("reason", STR)],
    "summary": [("check", STR), ("pass_line", STR), ("n_cases", I64), ("n_pass", I64), ("n_fail", I64),
                ("result", STR)],
}

Row = dict[str, Any]


class Refused(Exception):
    """A sha16 mismatch, a guard refusal or a day on or after the cutoff: exit 3, no tables."""


# ---------- L2 readers ----------

def sha16(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def check_sha16(args: argparse.Namespace) -> None:
    for name, want in SHA.items():
        got = sha16(getattr(args, name))
        if got != want:
            raise Refused(f"--{name.replace('_', '-')} sha16 is {got}, stamped {want}")


def read_cols(path: str, cols: list[str] | None = None) -> pa.Table:
    with pq.ParquetFile(path) as pf:
        return pf.read(columns=cols)


def empty(v: Any) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v)) or (isinstance(v, str) and not v.strip())


def as_secs(col: pa.ChunkedArray) -> list[int | None]:
    """Times read as stored (int unix seconds, float seconds or a timestamp of any unit) as int unix seconds."""
    if pa.types.is_timestamp(col.type):
        col = col.cast(pa.timestamp("s", tz=col.type.tz), safe=False).cast(I64)
    return [None if empty(v) else int(round(float(v))) for v in col.to_pylist()]


def as_float(v: Any) -> float | None:
    return None if empty(v) else float(v)


def read_flushes(path: str) -> list[Row]:
    t = read_cols(path, ["flush_id", "coin", "t0", "rescue_t", "cost"])
    rows = [{"flush_id": str(f), "coin": str(c), "t0": t0, "rescue_t": r, "cost": float(k)}
            for f, c, t0, r, k in zip(t.column("flush_id").to_pylist(), t.column("coin").to_pylist(),
                                      as_secs(t.column("t0")), as_secs(t.column("rescue_t")),
                                      t.column("cost").to_pylist(), strict=True)]
    return sorted(rows, key=lambda r: r["flush_id"])


def by_id(path: str, cols: list[str]) -> dict[str, Row]:
    t = read_cols(path, cols)
    return {str(r["flush_id"]): r for r in t.to_pylist()}


def read_eventclock(path: str) -> dict[tuple[str, int], float | None]:
    """(flush_id, m) -> bn_l + hl_l as stored; None when either is empty (never filled with 0)."""
    t = read_cols(path, ["flush_id", "m", "bn_l", "hl_l"])
    out: dict[tuple[str, int], float | None] = {}
    for f, m, b, h in zip(t.column("flush_id").to_pylist(), t.column("m").to_pylist(),
                          t.column("bn_l").to_pylist(), t.column("hl_l").to_pylist(), strict=True):
        bv, hv = as_float(b), as_float(h)
        out[(str(f), int(m))] = None if bv is None or hv is None else bv + hv
    return out


def read_bands(path: str | None) -> list[tuple[str, float, float]]:
    if path is None:
        return []
    t = read_cols(path, ["word", "ratio_from", "ratio_to"])
    return [(str(w), float(a), float(b)) for w, a, b in zip(t.column("word").to_pylist(),
            t.column("ratio_from").to_pylist(), t.column("ratio_to").to_pylist(), strict=True)]


def load_guard(path: str) -> types.ModuleType:
    """guard_v9g from the --guard path; importing it hooks every open of the process."""
    p = Path(path)
    spec = importlib.util.spec_from_file_location(p.stem, p)
    if spec is None or spec.loader is None or not p.is_file():
        raise OSError(f"no guard at {p}")
    guard = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = guard
    spec.loader.exec_module(guard)
    return guard


def day_of(t: int) -> int:
    """The guard's day of a minute ending at t: (d0, d0 + 86400]."""
    return (t - 1) // DAY


def day_text(day: int) -> str:
    return (EPOCH + datetime.timedelta(day)).isoformat()


def frame_cols(frame: Any) -> dict[str, list[Any]]:
    t = frame if isinstance(frame, pa.Table) else pa.Table.from_pandas(frame, preserve_index=False)
    return t.to_pydict()


class Store:
    """Every read of the table words, forced dollars and closes, through the guard only, once per coin-day."""

    def __init__(self, guard: types.ModuleType) -> None:
        self.guard = guard
        self.allowed: set[tuple[str, int]] = {(c, (datetime.date.fromisoformat(str(d)[:10]) - EPOCH).days)
                                              for c, d in guard.ALLOWED_CD}
        self.refusals = tuple(getattr(guard, n) for n in GUARD_REFUSALS if hasattr(guard, n))
        self.numbers: dict[tuple[str, int], dict[int, Row]] = {}
        self.closes: dict[str, dict[int, float]] = {}
        self.no_numbers: set[str] = set()

    def call(self, fn: str, *a: Any, **k: Any) -> Any:
        try:
            return getattr(self.guard, fn)(*a, **k)
        except self.refusals as exc:
            raise Refused(f"the guard refused {fn}: {exc}") from exc

    def check_day(self, coin: str, day: int) -> None:
        if day >= CUTOFF_DAY:
            raise Refused(f"{coin} {day_text(day)} is on or after {CUTOFF}")

    def words(self, coin: str, day: int) -> dict[int, dict[str, str]]:
        """minute_t -> {sell_bn|sell_hl|mkt_sell: text} of the rows dim forced, part INTO, window LAST."""
        self.check_day(coin, day)
        cols = frame_cols(self.call("open_table", coin, day_text(day), layer="MAIN", columns=MAIN_COLS,
                                    filters=MAIN_FILTER))
        lo, hi = day * DAY, (day + 1) * DAY
        out: dict[int, dict[str, str]] = {}
        for t, dim, part, win, col, text in zip(*(cols[c] for c in MAIN_COLS), strict=True):
            if dim == "forced" and part == "INTO" and win == "LAST" and col in WORD_COLS and lo < int(t) <= hi:
                out.setdefault(int(t), {})[str(col)] = "" if empty(text) else str(text)
        return out

    def numbers_at(self, coin: str, t: int) -> Row | None:
        day = day_of(t)
        key = (coin, day)
        if key not in self.numbers:
            self.check_day(coin, day)
            cols = [f"{p}_l.{c}" for p in PARTS for c in ("v1", "mark", "p10", "p90")]
            path = str(Path(self.guard.NUM) / f"NUM_{coin}_dim6_forced.parquet")
            try:
                got = frame_cols(self.call("open_numbers", path, coin, day_text(day), columns=cols))
            except FileNotFoundError:  # pragma: no cover: only a real store missing a coin file reaches it
                # ARCHITECTURE 5.4: a missing numbers row is a fail row, never 0; the store has no file for this coin
                if coin not in self.no_numbers:
                    sys.stderr.write(f"numbers store has no file for {coin}: its dollars and marks stay empty\n")
                self.no_numbers.add(coin)
                got = {}
            names = list(got)
            self.numbers[key] = {int(r[0]): dict(zip(names, r, strict=True))
                                 for r in zip(*(got[n] for n in names), strict=True)}
        return self.numbers[key].get(t)

    def close(self, coin: str, t: int) -> float | None:
        """The ln close of the minute ending at t: the guard price of the 3 s bin ending at t (ruling 3 point 2)."""
        if coin not in self.closes:
            self.closes[coin] = self.load_closes(coin)
        return self.closes[coin].get(t)

    def load_closes(self, coin: str) -> dict[int, float]:
        """One prices call per run of consecutive allowed days of the coin."""
        days = sorted(d for c, d in self.allowed if c == coin)
        out: dict[int, float] = {}
        i = 0
        while i < len(days):
            j = i
            while j + 1 < len(days) and days[j + 1] == days[j] + 1:
                j += 1
            self.check_day(coin, days[j])
            ends, px = self.call("prices", coin, days[i] * DAY, (days[j] + 1) * DAY)
            keep = ends % MIN == 0
            out.update(zip((int(e) for e in ends[keep]), (float(p) for p in px[keep]), strict=True))
            i = j + 1
        return out


# ---------- L3 compute ----------

WORD_OF: dict[str, str] = {}  # speed (ruling 6 b): each distinct text parsed once


def word(text: Any) -> str:
    if empty(text):
        return ""
    s = str(text)
    if s not in WORD_OF:
        m = WORD_RX.search(s)
        WORD_OF[s] = m.group(0) if m else ""
    return WORD_OF[s]


def level(text: Any) -> int:
    return LEVEL.get(word(text), 0)


def is_flush_minute(w: dict[str, str]) -> bool:
    """decisions.toml flush minute (PICK_RULE point 1)."""
    bn, hl, mk = (level(w.get(c)) for c in WORD_COLS)
    if bn >= VLPLUS or hl >= VLPLUS:
        return True
    if mk < VLPLUS:
        return False
    n = COINS_RX.search(w.get("mkt_sell", ""))
    return bn >= 1 or hl >= 1 or (n is not None and int(n.group(1)) >= MKT_COINS)


def episodes(ts: list[int]) -> list[list[int]]:
    eps: list[list[int]] = []
    for t in sorted(ts):
        if eps and t - eps[-1][-1] <= GAP:
            eps[-1].append(t)
        else:
            eps.append([t])
    return eps


def window_ok(store: Store, coin: str, t0: int) -> bool:
    """Every day of the look-back (t0-61 min) and the rescue minutes (t0+3 min) is an allowed coin-day."""
    days = range(day_of(t0 - (ROOM_MOVES + 1) * MIN), day_of(t0 + RESCUE_MIN * MIN) + 1)
    return all((coin, d) in store.allowed for d in days)


def move_pct(store: Store, coin: str, t: int) -> float | None:
    """100 x |ln close(t) - ln close(t - 1 min)| (rulings 3 and 4)."""
    a, b = store.close(coin, t - MIN), store.close(coin, t)
    return None if a is None or b is None else PCT * abs(b - a)


def room_before(store: Store, coin: str, t0: int, cost: float) -> float | None:
    moves = [move_pct(store, coin, t0 - k * MIN) for k in range(ROOM_MOVES, 0, -1)]
    if any(m is None for m in moves):
        return None
    return sum(m for m in moves if m is not None) / ROOM_MOVES / cost


def rescue_t(store: Store, coin: str, t0: int, cost: float) -> int | None:
    for k in range(1, RESCUE_MIN + 1):
        m = move_pct(store, coin, t0 + k * MIN)
        if m is not None and m / cost >= RESCUE_COSTS:
            return t0 + k * MIN
    return None


class World:
    """The table words of every allowed coin-day of the list's coins, read once, and the episodes rebuilt from them."""

    def __init__(self, store: Store, flushes: list[Row]) -> None:
        self.store = store
        self.cost = {f["coin"]: f["cost"] for f in reversed(flushes)}
        self.words: dict[str, dict[int, dict[str, str]]] = {}
        self.minutes: dict[str, list[int]] = {}
        self.eps: dict[str, list[list[int]]] = {}
        self.ep_at: dict[tuple[str, int], list[int]] = {}  # speed (ruling 6 a): minute -> its episode
        for coin in sorted(self.cost):
            days = sorted(d for c, d in store.allowed if c == coin)
            for d in days:
                store.check_day(coin, d)
            w: dict[int, dict[str, str]] = {}
            for d in days:
                w.update(store.words(coin, d))
            self.words[coin] = w
            self.minutes[coin] = sorted(t for t, x in w.items() if is_flush_minute(x))
            self.eps[coin] = episodes(self.minutes[coin])
            self.ep_at.update(((coin, t), e) for e in self.eps[coin] for t in e)

    def episode_of(self, coin: str, t: int) -> list[int] | None:
        return self.ep_at.get((coin, t))

    def why_not_kept(self, coin: str, t0: int) -> str:
        """Empty when the episode starting at t0 is kept by the written rule, else the reason."""
        if not window_ok(self.store, coin, t0):
            return "window touches a closed day"
        cost = self.cost[coin]
        room = room_before(self.store, coin, t0, cost)
        if room is not None and room >= KEEP_ROOM:
            return ""
        if rescue_t(self.store, coin, t0, cost) is not None:
            return ""
        return "room_before missing" if room is None else f"room_before {room:.6g} < {KEEP_ROOM}"

    def kept(self) -> dict[tuple[str, int], list[int]]:
        return {(c, e[0]): e for c, eps in self.eps.items() for e in eps if not self.why_not_kept(c, e[0])}


def c1_rebuild(world: World, flushes: list[Row]) -> list[Row]:
    kept = world.kept()
    rows: list[Row] = []
    used: set[tuple[str, int]] = set()
    for f in flushes:
        key = (f["coin"], f["t0"])
        row = {"coin": f["coin"], "t0_list": f["t0"], "t0_rebuilt": None, "flush_id": f["flush_id"]}
        if key in kept:
            used.add(key)
            rows.append({**row, "t0_rebuilt": f["t0"], "status": "same", "reason": None})
            continue
        ep = world.episode_of(f["coin"], f["t0"])
        if ep is not None and (f["coin"], ep[0]) in kept and (f["coin"], ep[0]) not in used:
            used.add((f["coin"], ep[0]))
            rows.append({**row, "t0_rebuilt": ep[0], "status": "t0_differs",
                         "reason": f"the rebuilt episode starts {(f['t0'] - ep[0]) // MIN} min before the listed t0"})
            continue
        if ep is None:
            why = "no very-large+ flush minute at t0 in the table words"
        elif ep[0] != f["t0"]:
            why = f"t0 is inside the episode that starts at {ep[0]}"
        else:
            why = world.why_not_kept(f["coin"], f["t0"])
        rows.append({**row, "status": "only_in_list", "reason": why})
    for (coin, t0) in sorted(set(kept) - used):
        rows.append({"coin": coin, "t0_list": None, "t0_rebuilt": t0, "flush_id": None, "status": "only_in_rebuild",
                     "reason": "a kept episode of the written rule with no flush in the list"})
    return sorted(rows, key=lambda r: (r["coin"], r["t0_list"] or -1, r["t0_rebuilt"] or -1))


def draw(rng: random.Random, items: list[Any], n: int) -> list[Any]:
    return rng.sample(items, min(n, len(items)))


def c2_look(world: World, flushes: list[Row], rng: random.Random, room: dict[str, Row]) -> tuple[list[Row], list[Row]]:
    by = {f["flush_id"]: f for f in flushes}
    others = [f["flush_id"] for f in flushes if f["flush_id"] not in NAMED]
    picked = [(fid, False) for fid in NAMED if fid in by] + [(fid, True) for fid in draw(rng, others, N_DRAWN)]
    store = world.store
    look: list[Row] = []
    verdict: list[Row] = []
    for fid, drawn in picked:
        f = by[fid]
        coin, t0, cost = f["coin"], f["t0"], f["cost"]
        c0 = store.close(coin, t0)
        for m in LOOK:
            t = t0 + m * MIN
            num = store.numbers_at(coin, t) or {}
            w = world.words[coin].get(t, {})
            ct = store.close(coin, t)
            look.append({"flush_id": fid, "m": m, "t": t, "usd_bn": as_float(num.get("bn_l.v1")),
                         "usd_hl": as_float(num.get("hl_l.v1")), "usd_mkt": as_float(num.get("mk_l.v1")),
                         "word_bn": word(w.get("sell_bn")), "word_hl": word(w.get("sell_hl")),
                         "word_mkt": word(w.get("mkt_sell")),
                         "price_costs": None if c0 is None or ct is None else PCT * (ct - c0) / cost})
        ep = world.episode_of(coin, t0)
        first = ep is not None and ep[0] == t0
        mins = set(world.minutes[coin])
        running = any(t0 - k * MIN in mins for k in range(1, BEFORE + 1))
        num0 = store.numbers_at(coin, t0) or {}
        bad = [c for c, p in WORD_COLS.items() if level(room.get(fid, {}).get(c)) >= VLPLUS
               and (empty(num0.get(f"{p}_l.mark")) or level(num0.get(f"{p}_l.mark")) != level(room[fid][c]))]
        verdict.append({"flush_id": fid, "drawn": drawn, "first_of_episode": first, "running_before": running,
                        "side_ok": not bad, "side_note": "; ".join(f"{c}: no {WORD_COLS[c]}_l mark of the same word"
                                                                    for c in bad) or None,
                        "pass": first and not running and not bad})
    return sorted(look, key=lambda r: (r["flush_id"], r["m"])), sorted(verdict, key=lambda r: r["flush_id"])


def c3_missing(world: World, flushes: list[Row], rng: random.Random) -> list[Row]:
    listed = {(f["coin"], f["t0"]) for f in flushes}
    pool = [(c, t) for c in sorted(world.minutes) for t in world.minutes[c] if (c, t) not in listed]
    rows: list[Row] = []
    for coin, t in draw(rng, pool, N_MISSING):
        ep = world.episode_of(coin, t)
        if ep is not None and ep[0] != t:
            why = f"inside an earlier episode (starts at {ep[0]})"
        else:
            why = world.why_not_kept(coin, t)
            why = why or "other: the first minute of a kept episode of the written rule, not in the list (see C1)"
        rows.append({"coin": coin, "t": t, "reason": why, "pass": bool(why)})
    return sorted(rows, key=lambda r: (r["coin"], r["t"]))


def c4_size(store: Store, flushes: list[Row], bands: list[tuple[str, float, float]], words: World) -> list[Row]:
    rows: list[Row] = []
    for p in PARTS:
        wcol = next(c for c, q in WORD_COLS.items() if q == p)
        by_coin: dict[str, list[tuple[float, str, Row, Row]]] = {}
        for f in flushes:
            num = store.numbers_at(f["coin"], f["t0"])
            v = None if num is None else as_float(num.get(f"{p}_l.v1"))
            if num is not None and v is not None:
                by_coin.setdefault(f["coin"], []).append((v, f["flush_id"], f, num))
        for items in by_coin.values():
            for v, fid, f, num in sorted(items, key=lambda x: (x[0], x[1]))[:N_SMALLEST]:
                p10, p90 = as_float(num.get(f"{p}_l.p10")), as_float(num.get(f"{p}_l.p90"))
                w = word(words.words[f["coin"]].get(f["t0"], {}).get(wcol))
                band = next(((a, b) for bw, a, b in bands if bw == w), None)
                ratio = None if p90 is None or p90 == 0 else v / p90
                agrees = None if not bands else band is not None and ratio is not None and band[0] <= ratio < band[1]
                note = [NO_WORDS] if not bands else ([] if agrees else ["word disagrees with its size vs usual"])
                if fid == NAMED[0]:
                    note.append(f"{fid}: {v:,.0f} dollars at t0 on {p}, the coin's usual band as stored "
                                f"p10 {p10} .. p90 {p90}")
                rows.append({"flush_id": fid, "coin": f["coin"], "t0": f["t0"], "part": p, "usd_t0": v,
                             "usual_p10": p10, "usual_p90": p90, "word": w,
                             "band_from": None if band is None else band[0],
                             "band_to": None if band is None else band[1], "agrees": agrees,
                             "note": "; ".join(note) or None})
    return sorted(rows, key=lambda r: (r["flush_id"], r["part"]))


def c5_room(store: Store, flushes: list[Row], room: dict[str, Row]) -> list[Row]:
    rows: list[Row] = []
    for f in flushes:
        coin, t0, cost = f["coin"], f["t0"], f["cost"]
        stored = as_float(room.get(f["flush_id"], {}).get("room_before"))
        got = room_before(store, coin, t0, cost)
        diff = None if stored is None or got is None else abs(stored - got)
        rescued = f["rescue_t"] is not None
        rt = rescue_t(store, coin, t0, cost)
        rows.append({"flush_id": f["flush_id"], "room_list": stored, "room_recount": got, "abs_diff": diff,
                     "room_pass": diff is not None and diff <= ROOM_TOL, "rescued": rescued,
                     "rescue_t_list": f["rescue_t"], "rescue_t_recount": rt,
                     "rescue_pass": (rt == f["rescue_t"]) if rescued else None})
    return rows


def percentile(vals: list[float], q: float) -> float:
    """Linear between the two nearest flushes (ARCHITECTURE 19: how the percentile falls between two flushes)."""
    s = sorted(vals)
    pos = q * (len(s) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def c6_keep(flushes: list[Row], own: dict[tuple[str, int], float | None], keep: dict[str, Row]) -> list[Row]:
    mine: dict[str, tuple[float, bool] | None] = {}
    by_coin: dict[str, list[float]] = {}
    for f in flushes:
        vals = {m: own.get((f["flush_id"], m)) for m in OWN_MS}
        if any(v is None for v in vals.values()):
            mine[f["flush_id"]] = None
            continue
        v: dict[int, float] = {m: x for m, x in vals.items() if x is not None}
        own3 = sum(v[m] for m in OWN3_MS)
        mine[f["flush_id"]] = (own3, any(v[m] > v[0] for m in OWN_MS if m < 0))
        by_coin.setdefault(f["coin"], []).append(own3)
    floor = {c: percentile(x, FLOOR_Q) for c, x in by_coin.items()}
    rows: list[Row] = []
    for f in flushes:
        k = keep.get(f["flush_id"])
        row: Row = {n: None for n, _ in SCHEMAS["c6_keep"]}
        row.update({"flush_id": f["flush_id"], "coin": f["coin"]})
        if k is not None:
            row.update({"own3_list": as_float(k.get("own3")), "small_list": bool(k["small"]),
                        "late_list": bool(k["late"]), "keep_list": bool(k["keep"])})
        got = mine[f["flush_id"]]
        if got is None:
            row.update({"status": "minute_missing", "reason": "a minute of m = -10..2 has no EVENTCLOCK row or value"})
            rows.append(row)
            continue
        own3, late = got
        small = own3 < floor[f["coin"]]
        row.update({"own3_recount": own3, "floor_recount": floor[f["coin"]], "small_recount": small,
                    "late_recount": late, "keep_recount": not small and not late})
        if k is None:
            row.update({"status": "only_in_flushes", "reason": "no row in the keep list"})
        elif (row["small_list"], row["late_list"], row["keep_list"]) == (small, late, row["keep_recount"]):
            row.update({"status": "same"})
        else:
            names = [n for n in ("small", "late", "keep") if row[f"{n}_list"] != row[f"{n}_recount"]]
            row.update({"status": "differs", "reason": "differs on " + ", ".join(names)})
        rows.append(row)
    ids = {f["flush_id"] for f in flushes}
    for fid in sorted(set(keep) - ids):
        k = keep[fid]
        row = {n: None for n, _ in SCHEMAS["c6_keep"]}
        row.update({"flush_id": fid, "coin": str(k.get("coin")), "own3_list": as_float(k.get("own3")),
                    "small_list": bool(k["small"]), "late_list": bool(k["late"]), "keep_list": bool(k["keep"]),
                    "status": "only_in_keep_list", "reason": "not in the flush list"})
        rows.append(row)
    return sorted(rows, key=lambda r: r["flush_id"])


def summary_row(check: str, n_cases: int, n_fail: int, force_fail: bool = False) -> Row:
    return {"check": check, "pass_line": PASS_LINES[check], "n_cases": n_cases, "n_pass": n_cases - n_fail,
            "n_fail": n_fail, "result": "FAIL" if n_fail or force_fail else "PASS"}


def phase(name: str, since: float) -> float:
    """One stderr line per phase with its seconds (ruling 6: time each phase)."""
    now = time.monotonic()
    sys.stderr.write(f"phase {name}: {now - since:.1f} s\n")
    return now


def compute(args: argparse.Namespace) -> dict[str, list[Row]]:
    start = time.monotonic()
    check_sha16(args)
    flushes = read_flushes(args.flushes)
    room = by_id(args.room_list, ["flush_id", "room_before", *WORD_COLS])
    own = read_eventclock(args.eventclock)
    keep = by_id(args.keep_list, ["flush_id", "coin", "own3", "small", "late", "keep"])
    bands = read_bands(args.word_bands)
    tick = phase("inputs read", start)
    store = Store(load_guard(args.guard))
    world = World(store, flushes)
    tick = phase("words read and episodes", tick)
    rng = random.Random(args.seed)
    t: dict[str, list[Row]] = {"c1_rebuild": c1_rebuild(world, flushes)}
    tick = phase("C1", tick)
    t["c2_look"], t["c2_verdict"] = c2_look(world, flushes, rng, room)
    tick = phase("C2", tick)
    t["c3_missing"] = c3_missing(world, flushes, rng)
    tick = phase("C3", tick)
    t["c4_size"] = c4_size(store, flushes, bands, world)
    tick = phase("C4", tick)
    t["c5_room"] = c5_room(store, flushes, room)
    tick = phase("C5", tick)
    t["c6_keep"] = c6_keep(flushes, own, keep)
    phase("C6", tick)
    t["summary"] = [
        summary_row("C1", len(t["c1_rebuild"]), sum(r["status"] != "same" for r in t["c1_rebuild"])),
        summary_row("C2", len(t["c2_verdict"]), sum(not r["pass"] for r in t["c2_verdict"])),
        summary_row("C3", len(t["c3_missing"]), sum(not r["pass"] for r in t["c3_missing"])),
        summary_row("C4", len(t["c4_size"]), sum(not r["agrees"] for r in t["c4_size"]), force_fail=not bands),
        summary_row("C5", len(t["c5_room"]), sum(not r["room_pass"] or r["rescue_pass"] is False
                                                 for r in t["c5_room"])),
        summary_row("C6", len(t["c6_keep"]), sum(r["status"] != "same" for r in t["c6_keep"])),
    ]
    return t


def to_table(name: str, rows: list[Row]) -> pa.Table:
    schema = pa.schema(SCHEMAS[name])
    t = pa.Table.from_pylist(rows, schema=schema)
    return t.take(pc.call_function("sort_indices", [t.column(0)])) if name == "summary" else t


# ---------- L4 writers and receipts ----------

def write_parquet(path: Path, table: pa.Table) -> None:
    """Never overwrites (F10)."""
    with open(path, "xb") as fh:
        pq.write_table(table, fh)


def ancestors(path: Path) -> list[Path]:
    return [path, *path.parents]


def find_receipt_tool(starts: list[Path]) -> Path:
    """The lab's receipt tool, searched in the folders above the code and the working folder, nearest first."""
    tried = [base.joinpath(*layout, *RECEIPT_PARTS) for start in starts for base in ancestors(start)
             for layout in LAB_LAYOUTS]
    return next((p for p in tried if p.is_file()), tried[0])


RECEIPT_TOOL = ""  # empty: found at the run, never at import


def input_fp(args: argparse.Namespace, check: str) -> str:
    """sha16 of EVENTCLOCK_MAG, or for C2/C5 and C6 the sha16 of the stamps of the files that check reads."""
    names = {"C2": ["flushes", "room_list"], "C5": ["flushes", "room_list"],
             "C6": ["flushes", "eventclock", "floor_rule", "keep_list"]}.get(check, ["flushes"])
    if len(names) == 1:
        return SHA["flushes"]
    return hashlib.sha256(" ".join(SHA[n] for n in names).encode()).hexdigest()[:16]


def write_receipt(args: argparse.Namespace, row: Row, started: int, clock: float) -> int:
    out = Path(args.out)
    draft = {"tool": TOOL, "tool_fp": sha16(str(Path(__file__).resolve())), "check": row["check"],
             "input_fp": input_fp(args, row["check"]), "pass_line": row["pass_line"], "pass_line_utc": started,
             "started_utc": started, "result": row["result"], "n_cases": row["n_cases"], "n_pass": row["n_pass"],
             "n_fail": row["n_fail"], "run_s": time.monotonic() - clock}
    path = out / DRAFT
    with open(path, "xb") as fh:
        pq.write_table(pa.Table.from_pylist([draft], schema=DRAFT_SCHEMA), fh)
    tool = RECEIPT_TOOL or str(find_receipt_tool([Path(__file__).resolve().parent, Path.cwd()]))
    done = subprocess.run([sys.executable, "-B", tool, str(path), str(out)], capture_output=True, text=True,
                          timeout=RECEIPT_LIMIT_S, check=False)
    path.unlink()
    sys.stderr.write(done.stderr)
    return done.returncode


# ---------- L5 entry ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=TOOL)
    for name in ("--flushes", "--guard", "--eventclock", "--room-list", "--floor-rule", "--keep-list", "--out"):
        p.add_argument(name, required=True)
    p.add_argument("--word-bands")
    p.add_argument("--seed", type=int, required=True)
    return p.parse_args(argv)


def main(argv: list[str]) -> int:
    started = int(time.time())
    clock = time.monotonic()
    args = parse_args(argv)
    out = Path(args.out)
    if any((out / f"{n}.parquet").exists() for n in TABLES):
        sys.stderr.write(f"REFUSED: an output is already in {out}\n")
        return 3
    try:
        tables = compute(args)
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        return 3
    except (OSError, ImportError, pa.ArrowException, KeyError) as exc:
        sys.stderr.write(f"REFUSED: cannot read inputs: {exc}\n")
        return 2
    out.mkdir(parents=True, exist_ok=True)
    for name in TABLES:
        write_parquet(out / f"{name}.parquet", to_table(name, tables[name]))
    for r in tables["summary"]:
        sys.stdout.write(f"{r['check']} {r['result']} {r['n_fail']} of {r['n_cases']} failed\n")
        if write_receipt(args, r, started, clock) != 0:
            return 3
    return 0


if __name__ == "__main__":  # pragma: no cover: the tests run main() in process
    sys.exit(main(sys.argv[1:]))
