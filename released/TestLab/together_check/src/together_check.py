"""together_check V0.1: do events of stream A follow events of stream B within a window more often than chance?

Usage: python -B src/together_check.py --input IN.parquet --a A1,A2 --b B1,B2 --window W1,W2 --lag L1,L2
       --null shift|hour --pairing same_coin|every_coin_pair --gaps stretch|fill --draws N --seed S
       --coin COL --time COL --guard GUARD_V9G.py --out OUT_DIR
A stream is COL>=LEVEL, COL<=LEVEL or a bare boolean or 0/1 COL (decisions.toml, what an event is).
The coincidence rate is pyunicorn's trigger coincidence rate of A following B (EventSeries.event_coincidence_analysis,
second value, A as eventseriesx and B as eventseriesy; lab owner rulings 2 and 3); n_b_events is its denominator.
Writes OUT_DIR/together.parquet and one receipt through the receipt tool, run as its own command.
Every coin-day of the input is given to the guard, loaded in one child process, before any event is used.
Exit 0 = written, 2 = bad argument or input, 3 = a disallowed day, a time past the cut-off, an output name taken,
or the guard or receipt tool failed. A refused run writes no together.parquet, only a FAIL receipt.
"""
import argparse
import datetime
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

CHECK = "together_check"
PASS_LINE = "every pair, window and lag given a row and every coin-day allowed by the guard"
CUTOFF_S = 1780272000  # the ask's cut-off as unix seconds: a time at or after it is refused
DAY_S = 86400
MIN_S = 60
OUT_FILE = "together.parquet"
DRAFT = "together_check_draft.parquet"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_TS = pa.timestamp("s", tz="UTC")
UTC = datetime.timezone.utc
STREAM = re.compile(r"^([^<>=]+?)(>=|<=)(.+)$")
BARE = re.compile(r"^[^<>=!]+$")
WORDS = {"null": ("shift", "hour"), "pairing": ("same_coin", "every_coin_pair"), "gaps": ("stretch", "fill")}
OUT_SCHEMA = pa.schema([("coin_a", pa.string()), ("coin_b", pa.string()), ("stream_a", pa.string()),
                        ("stream_b", pa.string()), ("window", pa.int64()), ("lag", pa.int64()),
                        ("n_b_events", pa.int64()), ("coincidence_rate", pa.float64()), ("null_rate", pa.float64()),
                        ("null_spread", pa.float64()), ("share_at_or_beyond", pa.float64())])
GUARD_CHILD = """
import importlib.util, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[1])))
spec = importlib.util.spec_from_file_location("guard_v9g", sys.argv[1])
guard = importlib.util.module_from_spec(spec)
sys.modules["guard_v9g"] = guard
spec.loader.exec_module(guard)
allowed = {(str(c), str(d)[:10]) for c, d in guard.ALLOWED_CD}
asks = json.loads(sys.stdin.read())
sys.stdout.write("\\n" + json.dumps([cd for cd in asks if tuple(cd) not in allowed]) + "\\n")
sys.stdout.flush()
"""


class Refused(Exception):
    """A run that stops: its exit code and its error text."""

    def __init__(self, code: int, why: str) -> None:
        super().__init__(why)
        self.code = code


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    """Every flag optional to argparse, so a missing one is refused with a receipt, never argparse's own exit."""
    p = argparse.ArgumentParser(prog=CHECK)
    for name in ("input", "a", "b", "window", "lag", "null", "pairing", "gaps", "draws", "seed", "coin", "time",
                 "guard", "out"):
        p.add_argument(f"--{name}")
    return p.parse_args(argv)


def whole_list(text: str | None, flag: str) -> list[int]:
    """A comma list of whole numbers at or above 0."""
    try:
        vals = [int(x) for x in (text or "").split(",") if x.strip()]
    except ValueError as exc:
        raise Refused(2, f"--{flag} must be whole minutes: {text!r}") from exc
    if not vals or min(vals) < 0:
        raise Refused(2, f"--{flag} must be whole minutes at or above 0: {text!r}")
    return list(dict.fromkeys(vals))


def parse_stream(text: str) -> tuple[str, str, float]:
    """'COL>=LEVEL', 'COL<=LEVEL' or a bare 'COL' -> (column, op, level); op '' for a bare column."""
    m = STREAM.match(text)
    if m:
        col, op, level = m.group(1).strip(), m.group(2), m.group(3).strip()
        try:
            value = float(level)
        except ValueError as exc:
            raise Refused(2, f"stream {text!r}: the level is not a number") from exc
        if not col or not np.isfinite(value):
            raise Refused(2, f"stream {text!r} is not COL>=LEVEL, COL<=LEVEL or COL")
        return col, op, value
    if not BARE.match(text) or not text.strip():
        raise Refused(2, f"stream {text!r} is not COL>=LEVEL, COL<=LEVEL or COL")
    return text.strip(), "", 0.0


def settings(args: argparse.Namespace) -> dict:
    """Every argument checked before the input is read; the caller gives each, no default."""
    missing = [f"--{n}" for n in ("input", "a", "b", "window", "lag", "null", "pairing", "gaps", "draws", "seed",
                                  "coin", "time", "guard") if getattr(args, n) is None]
    if missing:
        raise Refused(2, f"not given: {', '.join(missing)}")
    for flag, words in WORDS.items():
        if getattr(args, flag) not in words:
            raise Refused(2, f"--{flag} must be one of {words}: {getattr(args, flag)!r}")
    try:
        draws, seed = int(args.draws), int(args.seed)
    except ValueError as exc:
        raise Refused(2, f"--draws and --seed must be whole numbers: {exc}") from exc
    if draws < 1:
        raise Refused(2, f"--draws must be 1 or more: {draws}")
    streams = {side: [s.strip() for s in getattr(args, side).split(",") if s.strip()] for side in ("a", "b")}
    if not streams["a"] or not streams["b"]:
        raise Refused(2, "--a and --b each need a stream")
    return {"a": streams["a"], "b": streams["b"], "windows": whole_list(args.window, "window"),
            "lags": whole_list(args.lag, "lag"), "draws": draws, "seed": seed,
            "parsed": {s: parse_stream(s) for s in streams["a"] + streams["b"]}}


# ---------- L2 readers ----------

def event_mask(col: pa.ChunkedArray, name: str, op: str, level: float) -> np.ndarray:
    """One bool per row: the stream's event; a null reading is no event."""
    typ = col.type
    if op:
        if not (pa.types.is_floating(typ) or pa.types.is_integer(typ)):
            raise Refused(2, f"a level on column {name} of type {typ}, not numeric")
        v = col.to_numpy(zero_copy_only=False).astype(float)
        with np.errstate(invalid="ignore"):
            return np.nan_to_num(v >= level if op == ">=" else v <= level, nan=False).astype(bool)
    if pa.types.is_boolean(typ):
        return col.fill_null(False).to_numpy(zero_copy_only=False).astype(bool)
    if pa.types.is_integer(typ):
        v = col.fill_null(0).to_numpy(zero_copy_only=False)
        if np.isin(v, (0, 1)).all():
            return v == 1
    raise Refused(2, f"bare column {name} of type {typ} is not boolean or 0/1")


def read_input(args: argparse.Namespace, cfg: dict) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]:
    """(coin per row, minute end per row as int64 unix seconds, event mask per stream); only named columns read."""
    cols = list(dict.fromkeys([args.coin, args.time, *(p[0] for p in cfg["parsed"].values())]))
    with pq.ParquetFile(args.input) as pf:
        names = pf.schema_arrow.names
        faults = [c for c in cols if c not in names]
        if faults:
            raise Refused(2, f"columns not in the input: {faults}")
        table = pf.read(columns=cols)
    t = table.column(args.time)
    if pa.types.is_timestamp(t.type):
        t = t.cast(pa.timestamp("s")).cast(pa.int64())
    elif not pa.types.is_integer(t.type):
        raise Refused(2, f"--time {args.time} is neither a timestamp nor int64 unix seconds: {t.type}")
    secs = t.to_numpy(zero_copy_only=False).astype(np.int64)
    coins = np.asarray(table.column(args.coin).cast(pa.string()).to_pylist(), dtype=object)
    masks = {s: event_mask(table.column(c), c, op, lv) for s, (c, op, lv) in cfg["parsed"].items()}
    return coins, secs, masks


def check_days(coins: np.ndarray, secs: np.ndarray, guard: str) -> None:
    """The cut-off, then every coin-day (the guard's day edges (d0, d0 + 1 day]) given to the guard in one child."""
    if secs.size and int(secs.max()) >= CUTOFF_S:
        raise Refused(3, "a time on or after the cut-off of the ask is in the input")
    days = (secs - 1) // DAY_S * DAY_S
    asks = sorted({(str(c), datetime.datetime.fromtimestamp(int(d), UTC).strftime("%Y-%m-%d"))
                   for c, d in zip(coins, days, strict=True)})
    done = subprocess.run([sys.executable, "-B", "-c", GUARD_CHILD, guard], input=json.dumps(asks),
                          capture_output=True, text=True, check=False)
    lines = [ln for ln in done.stdout.splitlines() if ln.startswith("[")]
    if not lines:
        raise Refused(3, f"the guard gave no answer (exit {done.returncode}): {done.stderr.strip()[-2000:]}")
    bad = json.loads(lines[-1])
    if bad:
        raise Refused(3, f"coin-days the guard does not allow: {bad[:20]}")


# ---------- L3 compute ----------

def segments(ta: np.ndarray, tb: np.ndarray, gaps: str) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """[(minute ends, row of A or -1, row of B or -1)] per series: fill = one from first to last minute, stretch =
    each run of back-to-back minutes both coins have."""
    if gaps == "fill":
        grid = np.arange(min(ta[0], tb[0]), max(ta[-1], tb[-1]) + MIN_S, MIN_S, dtype=np.int64)
        return [(grid, lookup(ta, grid), lookup(tb, grid))]
    common = np.intersect1d(ta, tb)
    cuts = np.flatnonzero(np.diff(common) != MIN_S) + 1
    return [(g, lookup(ta, g), lookup(tb, g)) for g in np.split(common, cuts) if g.size]


def lookup(t: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """For each grid minute, the row of t with that minute, or -1."""
    pos = np.clip(np.searchsorted(t, grid), 0, max(t.size - 1, 0))
    return np.where(t[pos] == grid, pos, -1)


def on_grid(mask: np.ndarray, rows: np.ndarray) -> np.ndarray:
    """The event series on a grid: a minute missing from the table is no event."""
    return np.where(rows >= 0, mask[np.maximum(rows, 0)], False)


def n_kept(b: np.ndarray, window: int, lag: int) -> int:
    """The trigger rate's denominator as pyunicorn 1.0.0 counts it: l2 - n22."""
    e2 = np.flatnonzero(b)
    if e2.size == 0 or (lag == 0 and window == 0):
        return int(e2.size)
    return int(e2.size - np.count_nonzero(e2 >= e2[-1] - lag - window))


def trigger_hits(a: np.ndarray, b: np.ndarray, window: int, lag: int, den: int) -> int:
    """B events followed by an A event: pyunicorn's trigger rate of A given B times its denominator."""
    from pyunicorn.eventseries import EventSeries  # noqa: PLC0415 - the package is checked once before any read

    if den == 0 or not a.any():
        return 0
    rate = EventSeries.event_coincidence_analysis(a, b, window, lag=lag)[1]
    return int(round(float(rate) * den))


def pooled(series: list[tuple[np.ndarray, np.ndarray]], window: int, lag: int) -> tuple[int, float | None]:
    """(n_b_events, rate) over the series of one pair: the hits and denominators of each series summed."""
    dens = [n_kept(b, window, lag) for _, b in series]
    total = sum(dens)
    if total == 0:
        return 0, None
    hits = sum(trigger_hits(a, b, window, lag, d) for (a, b), d in zip(series, dens, strict=True))
    return total, hits / total


def surrogates(a_parts: list[np.ndarray], hours: list[np.ndarray], cfg: dict, rng: np.random.Generator,
               null: str) -> list[list[np.ndarray]]:
    """The draws of A: shift = one circular whole-minute offset per series (the pushed minutes come back at its
    start); hour = A's minutes shuffled within the same UTC hour of day of the same series. B is never moved."""
    draws = []
    for _ in range(cfg["draws"]):
        one = []
        for a, hr in zip(a_parts, hours, strict=True):
            if null == "shift":
                one.append(np.roll(a, int(rng.integers(1, a.size)) if a.size > 1 else 0))
                continue
            s = a.copy()
            for h in np.unique(hr):
                idx = np.flatnonzero(hr == h)
                s[idx] = a[idx][rng.permutation(idx.size)]
            one.append(s)
        draws.append(one)
    return draws


def null_stats(rate: float | None, rates: list[float]) -> tuple[float | None, float | None, float | None]:
    """(mean, sample sd with ddof 1, share of draws at or above the rate); all empty when the rate is."""
    if rate is None:
        return None, None, None
    arr = np.asarray(rates, dtype=float)
    spread = float(np.std(arr, ddof=1)) if arr.size > 1 else None
    return float(arr.mean()), spread, float(np.count_nonzero(arr >= rate)) / arr.size


def pair_rows(coin_a: str, coin_b: str, parts: list, masks: dict[str, np.ndarray], cfg: dict, args) -> list[dict]:
    """Every A stream x every B stream x window x lag for one coin pair."""
    rows_a, rows_b = parts[0], parts[1]
    segs = segments(rows_a[1], rows_b[1], args.gaps)
    hours = [((g - MIN_S) // 3600) % 24 for g, _, _ in segs]
    out = []
    for ia, sa in enumerate(cfg["a"]):
        a_parts = [on_grid(masks[sa][rows_a[0]], ra) for _, ra, _ in segs]
        rng = np.random.default_rng([cfg["seed"], cfg["pair_no"], ia])
        draws = surrogates(a_parts, hours, cfg, rng, args.null)
        for sb in cfg["b"]:
            b_parts = [on_grid(masks[sb][rows_b[0]], rb) for _, _, rb in segs]
            for w in cfg["windows"]:
                for g in cfg["lags"]:
                    n_b, rate = pooled(list(zip(a_parts, b_parts, strict=True)), w, g)
                    rates = [] if rate is None else [
                        pooled(list(zip(d, b_parts, strict=True)), w, g)[1] or 0.0 for d in draws]
                    out.append({"coin_a": coin_a, "coin_b": coin_b, "stream_a": sa, "stream_b": sb, "window": w,
                                "lag": g, "n_b_events": n_b, "coincidence_rate": rate,
                                **dict(zip(("null_rate", "null_spread", "share_at_or_beyond"),
                                           null_stats(rate, rates), strict=True))})
    return out


def scan(coins: np.ndarray, secs: np.ndarray, masks: dict[str, np.ndarray], cfg: dict, args) -> pa.Table:
    """The rows of every coin pair --pairing names, sorted by the key."""
    by_coin = {}
    for c in sorted(set(coins.tolist())):
        idx = np.flatnonzero(coins == c)
        idx = idx[np.argsort(secs[idx], kind="stable")]
        by_coin[c] = (idx, secs[idx])
    names = list(by_coin)
    pairs = [(c, c) for c in names] if args.pairing == "same_coin" else [(x, y) for x in names for y in names]
    rows = []
    for k, (ca, cb) in enumerate(pairs):
        rows += pair_rows(ca, cb, [by_coin[ca], by_coin[cb]], masks, {**cfg, "pair_no": k}, args)
    return pa.Table.from_pylist(rows, schema=OUT_SCHEMA)


# ---------- L4 writers ----------

def write_new(table: pa.Table, path: Path) -> None:
    """Exclusive create: never replaces a file."""
    with path.open("xb") as fh:
        pq.write_table(table, fh)


def fingerprint(path: Path) -> str:
    try:
        data = path.read_bytes()
    except OSError:
        data = str(path).encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:16]


def find_lab_tool(name: str) -> Path:
    """A sibling lab tool's src/<name>.py, searched above this code and above the working folder, nearest first."""
    tried = [base.joinpath(*layout, name, "src", f"{name}.py") for start in (Path(__file__).parent, Path.cwd())
             for base in [start.resolve(), *start.resolve().parents] for layout in LAB_LAYOUTS]
    found = next((p for p in tried if p.is_file()), None)
    if found is None:
        raise Refused(3, f"lab tool {name} not found above {Path(__file__).parent} or {Path.cwd()}")
    return found


def write_receipt(args: argparse.Namespace, counts: tuple[int, int], result: str, started: datetime.datetime,
                  clock: float) -> str:
    """The one-row draft in OUT_DIR, the receipt tool run as its own command, then the draft removed."""
    n_cases, n_pass = counts
    row = {"tool": CHECK, "tool_fp": fingerprint(Path(__file__)), "check": CHECK,
           "input_fp": fingerprint(Path(args.input or "")), "pass_line": PASS_LINE, "pass_line_utc": started,
           "started_utc": started, "result": result, "n_cases": n_cases, "n_pass": n_pass,
           "n_fail": n_cases - n_pass, "run_s": time.monotonic() - clock}
    schema = pa.schema([(k, RECEIPT_TS if k.endswith("_utc") else pa.float64() if k == "run_s"
                         else pa.int64() if k.startswith("n_") else pa.string()) for k in row])
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    draft = out / DRAFT
    with draft.open("xb") as fh:
        pq.write_table(pa.Table.from_pylist([row], schema=schema), fh)
    try:
        done = subprocess.run([sys.executable, "-B", str(find_lab_tool("receipt")), str(draft), str(out)],
                              capture_output=True, text=True, check=False)
    finally:
        draft.unlink()
    if done.returncode != 0:
        raise Refused(3, f"receipt tool exit {done.returncode}: {done.stderr.strip()}")
    return done.stdout


# ---------- L5 entry ----------

def run(args: argparse.Namespace) -> tuple[int, int]:
    """Every refusal before any output, then the scan and the one table; (n_cases, n_pass)."""
    cfg = settings(args)
    try:
        import pyunicorn.eventseries  # noqa: F401, PLC0415 - refused with a receipt when the package is missing
    except ImportError as exc:
        raise Refused(2, f"pyunicorn not importable: {exc}") from exc
    out = Path(args.out)
    if (out / OUT_FILE).exists() or (out / DRAFT).exists():
        raise Refused(3, f"OUT_DIR already holds {OUT_FILE} or {DRAFT}; never overwritten")
    coins, secs, masks = read_input(args, cfg)
    check_days(coins, secs, args.guard)
    table = scan(coins, secs, masks, cfg, args)
    out.mkdir(parents=True, exist_ok=True)
    write_new(table, out / OUT_FILE)
    return table.num_rows, table.num_rows - table.column("coincidence_rate").null_count


def main(argv: list[str] | None = None) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.monotonic()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.out is None:
        sys.stderr.write("REFUSED: not given: --out\n")
        return 2
    try:
        counts = run(args)
        sys.stdout.write(write_receipt(args, counts, "PASS", started, clock))
        sys.stdout.write(f"{Path(args.out) / OUT_FILE}\n")
        return 0
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        code = exc.code
    try:
        write_receipt(args, (0, 0), "FAIL", started, clock)
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
