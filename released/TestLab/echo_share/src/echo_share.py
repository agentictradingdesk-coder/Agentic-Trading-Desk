"""echo_share V0.1: how much of an event stream is echoes of itself, and does one stream excite another.

Usage: python -B src/echo_share.py --cut CUT.parquet [--cut ...] --stream NAME=COLUMN>VALUE [--stream ...]
                                   --decay D --out OUT_DIR
Reads the cut files the caller names (one coin-day each, made by make_real_cut.py through the guard), builds one
event stream per rule and coin, fits them all in one tick HawkesExpKern with the caller's decay, and writes
OUT_DIR/streams.parquet, OUT_DIR/pairs.parquet and one receipt through the lab's receipt tool, run as its own command.
Exit 0 = written, 2 = bad argument, file, column or rule, 3 = refused minute, empty stream, tick refusal, output taken
or receipt failed. A refusal writes no streams or pairs file, only a FAIL receipt (ARCHITECTURE 6.5, F7).
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

CHECK = "echo_share"
STREAMS = "streams.parquet"
PAIRS = "pairs.parquet"
CUTOFF = 1780272000  # 1 Jun 2026 00:00Z, the second lock (ruling echo_share_1 point 2)
PASS_LINE = "every stream fitted and no minute on or after 1 Jun 2026"  # decisions.toml receipt counts and result
RULE = re.compile(r"([^=<>]+)=([^=<>]+)([<>])([^=<>]+)")
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_LIMIT_S = 60
TS = pa.timestamp("s", tz="UTC")
STREAMS_SCHEMA = pa.schema([
    ("stream", pa.string()), ("coin", pa.string()), ("rule", pa.string()), ("n_events", pa.int64()),
    ("baseline", pa.float64()), ("branching_ratio", pa.float64()),
])
PAIRS_SCHEMA = pa.schema([
    ("source_stream", pa.string()), ("target_stream", pa.string()), ("cross_excitation", pa.float64()),
])
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])


class Refused(Exception):
    """A refusal: its exit code and its message."""

    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=CHECK)
    p.add_argument("--cut", action="append", required=True)
    p.add_argument("--stream", action="append", required=True)
    p.add_argument("--decay", required=True, type=float)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


# ---------- L2 readers ----------

def parse_stream(text: str) -> tuple[str, str, str, float]:
    """NAME=COLUMN>VALUE or NAME=COLUMN<VALUE -> (name, column, sign, value) (ruling echo_share_1 point 6)."""
    m = RULE.fullmatch(text)
    if m is None:
        raise Refused(2, f"--stream {text!r} is not NAME=COLUMN>VALUE or NAME=COLUMN<VALUE")
    name, column, sign, raw = (g.strip() for g in m.groups())
    try:
        value = float(raw)
    except ValueError:
        raise Refused(2, f"--stream {text!r}: VALUE {raw!r} is not a number") from None
    if not name or not column or not math.isfinite(value):
        raise Refused(2, f"--stream {text!r}: empty name or column, or VALUE not finite")
    return name, column, sign, value


def utc_text(seconds: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(seconds))


def read_cut(path: str, columns: list[str]) -> tuple[str, np.ndarray, dict[str, np.ndarray]]:
    """One cut: (coin, minute_t int64, column -> float64 values, empty as NaN); the second lock before anything else."""
    if not os.path.isfile(path):
        raise Refused(2, f"cut missing: {path}")
    with pq.ParquetFile(path) as pf:
        schema = pf.schema_arrow
        if "minute_t" not in schema.names or "coin" not in schema.names:
            raise Refused(2, f"{path}: no minute_t or coin column")
        if schema.field("minute_t").type != pa.int64():
            raise Refused(2, f"{path}: minute_t is {schema.field('minute_t').type}, must be int64 unix seconds")
        clock = pf.read(columns=["minute_t", "coin"])
        minute_t = np.asarray(clock.column("minute_t").to_pylist(), dtype=np.int64)
        late = minute_t[minute_t >= CUTOFF]
        if late.size:
            first = int(late.min())
            raise Refused(3, f"{path}: minute_t {first} ({utc_text(first)}) is on or after 1 Jun 2026 (1780272000)")
        missing = [c for c in columns if c not in schema.names]
        if missing:
            raise Refused(2, f"{path}: column missing: {', '.join(missing)}")
        table = pf.read(columns=columns) if columns else None
    coins = {c for c in clock.column("coin").to_pylist() if c is not None}
    if len(coins) != 1:
        raise Refused(2, f"{path}: a cut holds one coin, found {sorted(coins)}")
    values: dict[str, np.ndarray] = {}
    for c in columns:
        try:
            raw = [np.nan if v is None else v for v in table.column(c).to_pylist()] if table is not None else []
            values[c] = np.asarray(raw, dtype=np.float64)
        except (TypeError, ValueError):
            raise Refused(2, f"{path}: column {c} is not numeric") from None
    return coins.pop(), minute_t, values


# ---------- L3 compute ----------

def build_streams(cuts: list[tuple[str, np.ndarray, dict[str, np.ndarray]]], rules: list[str],
                  parsed: list[tuple[str, str, str, float]]) -> list[tuple[str, str, str, np.ndarray]]:
    """One stream per rule and coin, sorted by name: event minute_t where the strict rule holds, one per minute."""
    coins = sorted({c for c, _, _ in cuts})
    out: list[tuple[str, str, str, np.ndarray]] = []
    for coin in coins:
        mine = [(t, v) for c, t, v in cuts if c == coin]
        for text, (name, column, sign, value) in zip(rules, parsed, strict=True):
            hit = []
            for t, v in mine:
                col = v[column]
                hit.append(t[col > value] if sign == ">" else t[col < value])
            events = np.unique(np.concatenate(hit)) if hit else np.zeros(0, dtype=np.int64)
            out.append((f"{coin}:{name}", coin, text, events))
    return sorted(out, key=lambda s: s[0])


def fit(arrays: list[np.ndarray], end_time: float, decay: float) -> tuple[np.ndarray, np.ndarray]:
    """HawkesExpKern's default fit (least squares, l2 C=1e3, positive, AGD with line search, tol 1e-5, 100 steps,
    start at ones) of all streams on the window [0, end_time], from tick's public classes as installed (ruling 3:
    tick 0.8.0.2's learner fit takes no end_times; the model's fit does). Returns (baseline, adjacency)."""
    from tick.hawkes import ModelHawkesExpKernLeastSq
    from tick.prox import ProxL2Sq
    from tick.solver import AGD
    k = len(arrays)
    model = ModelHawkesExpKernLeastSq(np.full((k, k), float(decay)))  # tick widens a float decay to this matrix
    model.fit([np.asarray(a, dtype=float) for a in arrays], end_times=float(end_time))
    prox = ProxL2Sq(1.0 / 1e3, positive=True)
    prox.range = (0, model.n_coeffs)
    solver = AGD(tol=1e-5, max_iter=100, verbose=False, print_every=10, record_every=10)
    solver.linesearch = True
    solver.set_model(model).set_prox(prox)
    coeffs = np.asarray(solver.solve(np.ones(model.n_coeffs)), dtype=float)
    return coeffs[:k], coeffs[k:].reshape((k, k))


def result_tables(streams: list[tuple[str, str, str, np.ndarray]], base: np.ndarray, adj: np.ndarray) -> tuple[pa.Table, pa.Table]:
    """streams rows (diagonal) and ordered pair rows (adjacency target row, source column), sorted (6.7)."""
    rows = [{"stream": s[0], "coin": s[1], "rule": s[2], "n_events": int(s[3].size),
             "baseline": float(base[i]), "branching_ratio": float(adj[i, i])} for i, s in enumerate(streams)]
    names = [s[0] for s in streams]
    prs = [{"source_stream": names[j], "target_stream": names[i], "cross_excitation": float(adj[i, j])}
           for j in range(len(names)) for i in range(len(names)) if i != j]
    prs.sort(key=lambda r: (r["source_stream"], r["target_stream"]))
    return pa.Table.from_pylist(rows, schema=STREAMS_SCHEMA), pa.Table.from_pylist(prs, schema=PAIRS_SCHEMA)


# ---------- fingerprints ----------

def sha16(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def input_fp(paths: list[str]) -> str:
    """Of the cut files in the order given; a missing file by its name."""
    parts = []
    for p in paths:
        if os.path.isfile(p):
            with open(p, "rb") as fh:
                parts.append(hashlib.sha256(fh.read()).hexdigest())
        else:
            parts.append("missing:" + p)
    return sha16("\x1f".join(parts).encode("utf-8"))


def tool_fp() -> str:
    with open(os.path.abspath(__file__), "rb") as fh:
        return sha16(fh.read())


# ---------- L4 writers ----------

def write_parquet(table: pa.Table, path: str) -> None:
    """Exclusive create, never overwrite."""
    with open(path, "xb") as fh:
        pq.write_table(table, fh)


def ancestors(path: str) -> list[str]:
    found = [os.path.abspath(path)]
    while os.path.dirname(found[-1]) != found[-1]:
        found.append(os.path.dirname(found[-1]))
    return found


def find_receipt_tool(starts: list[str]) -> str:
    """The lab's receipt tool, searched in the folders above the code and the working folder, nearest first."""
    tried = [os.path.join(base, *layout, *RECEIPT_PARTS)
             for start in starts for base in ancestors(start) for layout in LAB_LAYOUTS]
    return next((p for p in tried if os.path.isfile(p)), tried[0])


RECEIPT_TOOL = ""  # empty: found at the run, never at import


def write_receipt(out: str, cuts: list[str], started: int, run_s: float, counts: tuple[int, int],
                  passed: bool) -> subprocess.CompletedProcess[str]:
    """A one-row draft, handed to the receipt tool run as its own command; the draft is removed after."""
    n_cases, n_pass = counts
    row = {"tool": CHECK, "tool_fp": tool_fp(), "check": CHECK, "input_fp": input_fp(cuts), "pass_line": PASS_LINE,
           "pass_line_utc": started, "started_utc": started, "result": "PASS" if passed else "FAIL",
           "n_cases": n_cases, "n_pass": n_pass, "n_fail": n_cases - n_pass, "run_s": run_s}
    draft = os.path.join(out, f"draft_{os.getpid()}_{started}.parquet")
    write_parquet(pa.Table.from_pylist([row], schema=DRAFT_SCHEMA), draft)
    try:
        tool = RECEIPT_TOOL or find_receipt_tool([os.path.dirname(os.path.abspath(__file__)), os.getcwd()])
        return subprocess.run([sys.executable, "-B", tool, draft, out], capture_output=True, text=True,
                              timeout=RECEIPT_LIMIT_S, check=False)
    finally:
        os.remove(draft)


# ---------- L5 entry ----------

def run_check(args: argparse.Namespace, counts: list[int]) -> tuple[pa.Table, pa.Table]:
    """Every step up to the two tables; counts[0] is set to the streams once they are known."""
    if not (math.isfinite(args.decay) and args.decay > 0):
        raise Refused(2, "--decay must be a finite number above 0 (1 per second)")
    parsed = [parse_stream(r) for r in args.stream]
    names = [p[0] for p in parsed]
    if len(set(names)) != len(names):
        raise Refused(2, "two --stream rules share a name: " + ", ".join(sorted({n for n in names if names.count(n) > 1})))
    columns = sorted({p[1] for p in parsed})
    cuts = [read_cut(c, columns) for c in args.cut]
    streams = build_streams(cuts, args.stream, parsed)
    counts[0] = len(streams)
    empty = [s[0] for s in streams if s[3].size == 0]
    if empty:
        raise Refused(3, "stream with no event: " + ", ".join(empty))
    t0 = int(min(int(t.min()) for _, t, _ in cuts if t.size))
    t1 = int(max(int(t.max()) for _, t, _ in cuts if t.size))
    arrays = [(s[3].astype(np.int64) - t0).astype(float) for s in streams]
    try:
        base, adj = fit(arrays, float(t1 - t0), args.decay)
    except (ValueError, RuntimeError) as exc:
        raise Refused(3, f"tick refused the fit: {exc}") from None
    if not (np.all(np.isfinite(base)) and np.all(np.isfinite(adj))):
        raise Refused(3, "tick gave a baseline or adjacency that is not finite")
    return result_tables(streams, base, adj)


def main(argv: list[str]) -> int:
    started = int(time.time())
    clock = time.monotonic()
    args = parse_args(argv)
    out = args.out
    os.makedirs(out, exist_ok=True)
    counts = [0]
    paths = {"streams": os.path.join(out, STREAMS), "pairs": os.path.join(out, PAIRS)}
    try:
        taken = [p for p in paths.values() if os.path.exists(p)]
        if taken:
            raise Refused(3, "output already there, never overwritten: " + ", ".join(taken))
        st_table, pr_table = run_check(args, counts)
        write_parquet(st_table, paths["streams"])
        write_parquet(pr_table, paths["pairs"])
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        write_receipt(out, args.cut, started, time.monotonic() - clock, (counts[0], 0), False)
        return exc.code
    except OSError as exc:
        sys.stderr.write(f"REFUSED: cannot write outputs: {exc}\n")
        write_receipt(out, args.cut, started, time.monotonic() - clock, (counts[0], 0), False)
        return 3
    done = write_receipt(out, args.cut, started, time.monotonic() - clock, (counts[0], counts[0]), True)
    if done.returncode != 0:
        sys.stderr.write(f"REFUSED: receipt tool exit {done.returncode}: {done.stderr.strip()}\n")
        return 3
    paths["receipt"] = done.stdout.strip()
    sys.stdout.write(json.dumps(paths) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
