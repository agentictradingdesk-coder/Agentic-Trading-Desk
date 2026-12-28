"""chance_stability V0.1: is a result rare against chance, with every try counted, and does it hold across time and coins.

Usage: see the card (answers.toml command). Exit 0 = written, 2 = bad input (nothing written),
3 = no N in the ledger (zero rows, FAIL receipt), no draw could be made, or a child tool failed.
"""
import argparse
import datetime
import hashlib
import os
import subprocess
import sys
import tempfile

import numpy as np
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

TOOL = "chance_stability"
DAY = 86400
CUTOFF_S = 1780272000  # R12: the first second that may not be read
DAY_SPAN = 100000  # days kept apart in one int64 key (about 270 years)
UNIT = {"s": 1, "ms": 1000, "us": 1000000, "ns": 1000000000}
TS_S = pa.timestamp("s", tz="UTC")
OUT_SCHEMA = pa.schema([
    ("split", pa.string()), ("value", pa.string()), ("n_events", pa.int64()), ("measure", pa.float64()),
    ("chance_mean", pa.float64()), ("same_side", pa.bool_()), ("observed", pa.float64()), ("draws", pa.int64()),
    ("p_chance", pa.float64()), ("n_tries", pa.int64()), ("p_corrected", pa.float64()),
    ("share_months_same_side", pa.float64()), ("share_coins_same_side", pa.float64()),
    ("largest_coin", pa.string()), ("largest_coin_share", pa.float64()),
])
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS_S), ("started_utc", TS_S), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
NO_STAMP = "no stamp line in the ledger for this check and question"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
CHILD_LIMIT_S = 300
RECEIPT_TOOL = ""  # empty: found at the run, never at import
LEDGER_TOOL = ""  # empty: found at the run, never at import


class BadInput(Exception):
    """A bad argument or table: message on stderr, nothing written, exit 2."""


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=TOOL)
    p.add_argument("--table", action="append", required=True)
    for name in ("--time-col", "--coin-col", "--result-col", "--event", "--ledger", "--check", "--question", "--out"):
        p.add_argument(name, required=True)
    p.add_argument("--measure", required=True, choices=["mean", "share"])
    p.add_argument("--observed", required=True, type=float)
    p.add_argument("--side", required=True, choices=["above", "below"])
    p.add_argument("--draw", required=True, choices=["clock", "shuffle"])
    p.add_argument("--draws", required=True, type=int)
    p.add_argument("--seed", required=True, type=int)
    args = p.parse_args(argv)
    if args.draws < 1:
        p.error("--draws must be at least 1")
    return args


def parse_event(text: str) -> tuple[str, str, float]:
    """--event NAME, NAME>VALUE or NAME<VALUE -> (column, op, value); op '' for a flag column."""
    for op in (">", "<"):
        if op in text:
            name, _, value = text.partition(op)
            try:
                return name, op, float(value)
            except ValueError as exc:
                raise BadInput(f"--event {text}: {value!r} is not a number") from exc
    return text, "", 0.0


# ---------- L2 readers ----------

def read_tables(paths: list[str], cols: list[str]) -> pa.Table:
    """All tables in one read, naming only the columns used (R15)."""
    try:
        return ds.dataset(paths, format="parquet").to_table(columns=cols)
    except (OSError, pa.ArrowException) as exc:
        raise BadInput(f"cannot read the tables: {exc}") from exc


def file_fp(paths: list[str]) -> str:
    h = hashlib.sha256()
    for path in paths:
        with open(path, "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:16]


def newest_stamp(ledger: str, check: str, question: str) -> tuple[str, datetime.datetime | None]:
    """The newest stamp line of the check and question, for the receipt only (not judged)."""
    with pq.ParquetFile(ledger) as pf:
        rows = pf.read(columns=["kind", "check", "question", "line", "at_utc"]).to_pylist()
    stamps = [r for r in rows if r["kind"] == "stamp" and r["check"] == check and r["question"] == question]
    if not stamps:
        return NO_STAMP, None
    best = max(stamps, key=lambda r: r["at_utc"])
    return str(best["line"]), best["at_utc"]


def ancestors(path: str) -> list[str]:
    found = [os.path.abspath(path)]
    while os.path.dirname(found[-1]) != found[-1]:
        found.append(os.path.dirname(found[-1]))
    return found


def find_tool(name: str) -> str:
    """A sibling lab tool, searched in the folders above the code and the working folder, nearest first."""
    starts = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
    tried = [os.path.join(base, *layout, name, "src", name + ".py")
             for start in starts for base in ancestors(start) for layout in LAB_LAYOUTS]
    return next((p for p in tried if os.path.isfile(p)), tried[0])


def read_n_tries(ledger: str, check: str, question: str) -> int | None:
    """N = n_tries of the check and question, from the passline_ledger count command run as its own command."""
    tool = LEDGER_TOOL or find_tool("passline_ledger")
    with tempfile.TemporaryDirectory() as tmp:
        done = subprocess.run([sys.executable, "-B", tool, "count", "--ledger", ledger, "--out", tmp],
                              capture_output=True, text=True, timeout=CHILD_LIMIT_S, check=False)
        if done.returncode != 0:
            raise RuntimeError(f"passline_ledger count exit {done.returncode}: {done.stderr.strip()}")
        with pq.ParquetFile(os.path.join(tmp, "count.parquet")) as pf:
            rows = pf.read(columns=["check", "question", "n_tries"]).to_pylist()
    found = [int(r["n_tries"]) for r in rows if r["check"] == check and r["question"] == question]
    return found[0] if found else None


# ---------- L3 compute: columns ----------

def time_seconds(col: pa.ChunkedArray) -> np.ndarray:
    """int64 unix seconds as stored, or a timestamp of any unit (rounded up to the second: day edges stay right).
    A time at or after the cutoff is refused (R12)."""
    if col.null_count:
        raise BadInput("the time column has empty values")
    if pa.types.is_timestamp(col.type):
        unit = UNIT[col.type.unit]
        raw = np.asarray(col.cast(pa.timestamp(col.type.unit)).cast(pa.int64()).to_numpy(), dtype=np.int64)
    elif pa.types.is_integer(col.type):
        unit = 1
        raw = np.asarray(col.to_numpy(), dtype=np.int64)
    else:
        raise BadInput(f"the time column is {col.type}, not int64 seconds or a timestamp")
    if raw.size and int(raw.max()) >= CUTOFF_S * unit:
        raise BadInput("a time at or after 1 June 2026 00:00Z: refused (R12)")
    return -(-raw // unit)


def empty_mask(col: pa.ChunkedArray) -> np.ndarray:
    """True where the value is null or NaN."""
    nulls = np.asarray(col.is_null().to_numpy(zero_copy_only=False), dtype=bool)
    if pa.types.is_floating(col.type):
        vals = np.asarray(col.fill_null(0.0).to_numpy(), dtype=np.float64)
        return nulls | np.isnan(vals)
    return nulls


def flag_values(col: pa.ChunkedArray, what: str) -> np.ndarray:
    """A boolean or 0/1 integer column as 0.0/1.0 (empty as 0)."""
    if pa.types.is_boolean(col.type):
        return np.asarray(col.fill_null(False).to_numpy(zero_copy_only=False), dtype=np.float64)
    if pa.types.is_integer(col.type):
        vals = np.asarray(col.fill_null(0).to_numpy(), dtype=np.int64)
        if not np.isin(vals, [0, 1]).all():
            raise BadInput(f"{what} holds values other than 0 and 1")
        return vals.astype(np.float64)
    raise BadInput(f"{what} is {col.type}, not boolean or 0/1")


def result_values(col: pa.ChunkedArray, measure: str) -> np.ndarray:
    if measure == "share":
        return flag_values(col, "the result column")
    if not (pa.types.is_floating(col.type) or pa.types.is_integer(col.type) or pa.types.is_boolean(col.type)):
        raise BadInput(f"the result column is {col.type}, not a number")
    return np.asarray(col.cast(pa.float64()).fill_null(0.0).to_numpy(), dtype=np.float64)


def event_values(col: pa.ChunkedArray, op: str, value: float) -> np.ndarray:
    """The event mask from a flag column or a strict rule on a number column (empty is no event)."""
    if not op:
        return flag_values(col, "the event column") > 0.5
    if not (pa.types.is_floating(col.type) or pa.types.is_integer(col.type)):
        raise BadInput(f"the event rule column is {col.type}, not a number")
    vals = np.asarray(col.cast(pa.float64()).fill_null(np.nan).to_numpy(), dtype=np.float64)
    with np.errstate(invalid="ignore"):
        return vals > value if op == ">" else vals < value


def coin_codes(col: pa.ChunkedArray) -> tuple[np.ndarray, np.ndarray]:
    names = np.asarray(col.cast(pa.string()).fill_null("").to_numpy(zero_copy_only=False), dtype=object)
    uniq, codes = np.unique(names.astype(str), return_inverse=True)
    return uniq, codes.astype(np.int64)


def month_text(day: np.ndarray) -> np.ndarray:
    return np.datetime_as_string(day.astype("datetime64[s]").astype("datetime64[M]"), unit="M")


def load(args: argparse.Namespace) -> dict[str, np.ndarray]:
    """The rows that count, as numpy columns: time, day, clock, month, coin code, result, event."""
    ev_col, op, value = parse_event(args.event)
    cols = list(dict.fromkeys([args.time_col, args.coin_col, args.result_col, ev_col]))
    table = read_tables(args.table, cols)
    t = time_seconds(table.column(args.time_col))
    names, coin = coin_codes(table.column(args.coin_col))
    res = result_values(table.column(args.result_col), args.measure)
    ev = event_values(table.column(ev_col), op, value)
    keep = ~empty_mask(table.column(args.result_col))
    t, coin, res, ev = t[keep], coin[keep], res[keep], ev[keep]
    if not ev.any():
        raise BadInput("no event in the table")
    day = (t - 1) // DAY * DAY
    day_idx = (day - day.min()) // DAY
    if day_idx.size and int(day_idx.max()) >= DAY_SPAN:
        raise BadInput("the table spans too many days")
    return {"t": t, "day": day, "clock": t - day, "day_idx": day_idx, "month": month_text(day), "coin": coin,
            "names": names, "res": res, "ev": ev}


# ---------- L3 compute: draws ----------

def draw_shuffle(d: dict[str, np.ndarray], idx: np.ndarray, m: int, rng: np.random.Generator) -> np.ndarray:
    """m draw measures: in each coin and day of the slice, its events moved to as many of its rows, no replacement."""
    group = d["coin"][idx] * DAY_SPAN + d["day_idx"][idx]
    vals, ev = d["res"][idx], d["ev"][idx]
    sums = np.zeros(m)
    for g in np.unique(group[ev]):
        rows = group == g
        v = vals[rows]
        k, n = int(ev[rows].sum()), int(rows.sum())
        if k == n:
            sums += v.sum()
            continue
        chosen = np.argpartition(rng.random((m, n)), k - 1, axis=1)[:, :k]
        sums += v[chosen].sum(axis=1)
    return sums / int(ev.sum())


def draw_clock(d: dict[str, np.ndarray], idx: np.ndarray, m: int, rng: np.random.Generator) -> np.ndarray | None:
    """m draw measures: each event moved to a row of its coin at its clock time on another day of the slice.
    None when an event has no such row."""
    key = d["coin"][idx] * (DAY + 1) + d["clock"][idx]
    comp = key * DAY_SPAN + d["day_idx"][idx]
    order = np.argsort(comp, kind="stable")
    sc, vals = comp[order], d["res"][idx][order]
    ev = d["ev"][idx]
    k_ev, c_ev = key[ev], comp[ev]
    gs = np.searchsorted(sc, k_ev * DAY_SPAN, "left")
    ge = np.searchsorted(sc, (k_ev + 1) * DAY_SPAN, "left")
    lo = np.searchsorted(sc, c_ev, "left")
    hi = np.searchsorted(sc, c_ev, "right")
    own = hi - lo
    n_other = (ge - gs) - own
    if (n_other < 1).any():
        return None
    u = rng.integers(0, n_other[None, :], size=(m, k_ev.size))
    pos = gs[None, :] + u + (u >= (lo - gs)[None, :]) * own[None, :]
    return vals[pos].sum(axis=1) / k_ev.size


def draws(d: dict[str, np.ndarray], idx: np.ndarray, how: str, m: int,
          rng: np.random.Generator) -> np.ndarray | None:
    if how == "clock":
        return draw_clock(d, idx, m, rng)
    return draw_shuffle(d, idx, m, rng)


def chance_share(sample: np.ndarray, observed: float, side: str) -> float:
    """(b + 1) / (m + 1), b the draws at or beyond the observed value on the side (Phipson and Smyth)."""
    b = int((sample >= observed).sum()) if side == "above" else int((sample <= observed).sum())
    return (b + 1) / (sample.size + 1)


def correct(p: float, n: int) -> float:
    """Bonferroni for N tries."""
    return min(1.0, n * p)


# ---------- L3 compute: splits ----------

def slices(d: dict[str, np.ndarray]) -> list[tuple[str, str, np.ndarray]]:
    """(split, value, row mask) for each month, coin and half present, in row order."""
    t_ev = d["t"][d["ev"]]
    mid2 = int(t_ev.min()) + int(t_ev.max())
    first = 2 * d["t"] < mid2
    out = [("month", str(mo), d["month"] == mo) for mo in np.unique(d["month"])]
    out += [("coin", str(d["names"][c]), d["coin"] == c) for c in np.unique(d["coin"])]
    out += [("half", name, mask) for name, mask in (("first", first), ("second", ~first)) if mask.any()]
    return out


def side_of(x: float, centre: float) -> int:
    return int(np.sign(x - centre))


def slice_row(d: dict[str, np.ndarray], kind: str, value: str, mask: np.ndarray, args: argparse.Namespace,
              rng: np.random.Generator, whole_side: int) -> dict[str, object]:
    idx = np.flatnonzero(mask)
    ev = d["ev"][idx]
    n_ev = int(ev.sum())
    measure = float(d["res"][idx][ev].sum() / n_ev) if n_ev else None
    sample = draws(d, idx, args.draw, args.draws, rng) if n_ev else None
    cm = float(sample.mean()) if sample is not None else None
    same = None
    if measure is not None and cm is not None and n_ev < idx.size:
        same = whole_side != 0 and side_of(measure, cm) == whole_side
    return {"split": kind, "value": value, "n_events": n_ev, "measure": measure, "chance_mean": cm,
            "same_side": same}


def share_on_side(rows: list[dict[str, object]], kind: str) -> float | None:
    counted = [bool(r["same_side"]) for r in rows if r["split"] == kind and r["same_side"] is not None]
    return sum(counted) / len(counted) if counted else None


def coin_share(rows: list[dict[str, object]], whole_cm: float | None) -> tuple[str | None, float | None]:
    """Each coin's events x (its measure - chance_mean) over the same sum for all events; the largest."""
    coins = [r for r in rows if r["split"] == "coin" and r["n_events"]]
    if whole_cm is None or not coins:
        return None, None
    parts = [float(r["n_events"]) * (float(r["measure"]) - whole_cm) for r in coins]  # type: ignore[arg-type]
    total = sum(parts)
    if total == 0.0:
        return None, None
    shares = [p / total for p in parts]
    best = int(np.argmax(shares))
    return str(coins[best]["value"]), shares[best]


def compute(d: dict[str, np.ndarray], args: argparse.Namespace, n_tries: int) -> tuple[list[dict[str, object]], int]:
    """All rows (splits then summary) and the number of draws made."""
    rng = np.random.default_rng(args.seed)
    every = np.arange(d["t"].size)
    sample = draws(d, every, args.draw, args.draws, rng)
    whole_cm = float(sample.mean()) if sample is not None else None
    whole_side = side_of(args.observed, whole_cm) if whole_cm is not None else 0
    rows = [slice_row(d, kind, value, mask, args, rng, whole_side) for kind, value, mask in slices(d)]
    p = chance_share(sample, args.observed, args.side) if sample is not None else None
    coin, share = coin_share(rows, whole_cm)
    n_ev = int(d["ev"].sum())
    rows.append({"split": "summary", "value": None, "n_events": n_ev, "measure": float(d["res"][d["ev"]].sum() / n_ev),
                 "chance_mean": whole_cm, "same_side": None, "observed": args.observed, "draws": args.draws,
                 "p_chance": p, "n_tries": n_tries, "p_corrected": correct(p, n_tries) if p is not None else None,
                 "share_months_same_side": share_on_side(rows, "month"),
                 "share_coins_same_side": share_on_side(rows, "coin"), "largest_coin": coin,
                 "largest_coin_share": share})
    return rows, (args.draws if sample is not None else 0)


# ---------- L4 writers ----------

def write_rows(out: str, rows: list[dict[str, object]]) -> None:
    pq.write_table(pa.Table.from_pylist(rows, schema=OUT_SCHEMA), os.path.join(out, TOOL + ".parquet"))


def to_second(t: datetime.datetime) -> datetime.datetime:
    return t.astimezone(datetime.timezone.utc).replace(microsecond=0)


def write_receipt(out: str, draft: dict[str, object]) -> None:
    """The one-row draft, then the receipt tool run as its own command into OUT_DIR/receipts."""
    folder = os.path.join(out, "receipts")
    os.makedirs(folder, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "draft.parquet")
        pq.write_table(pa.Table.from_pylist([draft], schema=DRAFT_SCHEMA), path)
        tool = RECEIPT_TOOL or find_tool("receipt")
        done = subprocess.run([sys.executable, "-B", tool, path, folder], capture_output=True, text=True,
                              timeout=CHILD_LIMIT_S, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"receipt tool exit {done.returncode}: {done.stderr.strip()}")


# ---------- L5 entry ----------

def finish(args: argparse.Namespace, started: datetime.datetime, rows: list[dict[str, object]], made: int,
           n_tries: int | None) -> int:
    """Writes the rows and the receipt; returns the exit code."""
    line, line_utc = newest_stamp(args.ledger, args.check, args.question)
    ok = n_tries is not None and made == args.draws
    draft = {"tool": TOOL, "tool_fp": file_fp([os.path.abspath(__file__)]), "check": TOOL,
             "input_fp": file_fp(args.table), "pass_line": line, "pass_line_utc": to_second(line_utc or started),
             "started_utc": to_second(started), "result": "PASS" if ok else "FAIL", "n_cases": args.draws,
             "n_pass": made, "n_fail": args.draws - made,
             "run_s": (datetime.datetime.now(datetime.timezone.utc) - started).total_seconds()}
    write_rows(args.out, rows)
    write_receipt(args.out, draft)
    if n_tries is None:
        sys.stderr.write("FAILED: no N in the ledger for this check and question\n")
    elif not ok:
        sys.stderr.write("FAILED: the chance draws could not be made (an event has no row to move to)\n")
    return 0 if ok else 3


def main(argv: list[str]) -> int:
    started = datetime.datetime.now(datetime.timezone.utc)
    args = parse_args(argv)
    try:
        d = load(args)
    except BadInput as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        return 2
    try:
        os.makedirs(args.out, exist_ok=True)
        n_tries = read_n_tries(args.ledger, args.check, args.question)
        rows, made = compute(d, args, n_tries) if n_tries is not None else ([], 0)
        return finish(args, started, rows, made, n_tries)
    except (OSError, pa.ArrowException, subprocess.TimeoutExpired, RuntimeError) as exc:
        sys.stderr.write(f"FAILED: {exc}\n")
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
