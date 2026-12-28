"""same_readings V0.1: which readings say the same thing.

Spearman rho on the readings the caller names (scipy.stats.spearmanr), distance 1 - |rho| (squareform), hierarchical
clustering (scipy.cluster.hierarchy.linkage) cut by fcluster at the caller's cut (criterion distance), and one
representative per cluster: the reading with the highest mean |rho| to the others of its cluster, a tie to the reading
named first (decisions.toml).

Usage: python -B src/same_readings.py --input IN.parquet --readings A,B,C --cut D --coin COL --time COL
       --guard GUARD.py --out OUT_DIR [--method M]
Writes OUT_DIR/readings.parquet, OUT_DIR/clusters.parquet and one receipt through the lab's receipt tool (run as its
own command). Every coin-day of the input is given first to the guard, run as its own command.
Exit 0 = done, 3 = refused (no data files, a FAIL receipt), or the receipt tool failed.
"""
import argparse
import hashlib
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from scipy.stats import spearmanr

CHECK = "same_readings"
READINGS = "readings.parquet"
CLUSTERS = "clusters.parquet"
DRAFT = "receipt_draft.part"  # never matches *receipt*.parquet: only the receipt tool's file does
PASS_LINE = "every named reading clustered and every coin-day allowed by the guard"  # decisions.toml receipt
CUTOFF_S = 1780272000  # R12 / ASK.md: the data cutoff, unix s
US_PER_S = 1_000_000
DAY_US = 86_400 * US_PER_S
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
CHILD_LIMIT_S = 120
RECEIPT_TS = pa.timestamp("s", tz="UTC")
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", RECEIPT_TS), ("started_utc", RECEIPT_TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
READINGS_SCHEMA = pa.schema([("reading", pa.string()), ("cluster", pa.int64()), ("is_representative", pa.bool_())])
CLUSTERS_SCHEMA = pa.schema([("cluster", pa.int64()), ("representative", pa.string())])
# The guard's driver: guard_v9g has no command line, so this child loads it from its path and asks check() for each
# (coin, day); a refusal raises, so the child exits non-zero (answers.toml command: the guard run as its own command).
GUARD_DRIVER = (
    "import importlib.util, sys\n"
    "spec = importlib.util.spec_from_file_location('guard_v9g', sys.argv[1])\n"
    "g = importlib.util.module_from_spec(spec)\n"
    "spec.loader.exec_module(g)\n"
    "a = sys.argv[2:]\n"
    "for coin, day in zip(a[0::2], a[1::2]):\n"
    "    g.check(day, 'same_readings', coin)\n"
)


class Refused(Exception):
    """A refused run: no data files, a FAIL receipt, a non-zero exit (answers.toml output_row)."""


# ---------- L1 entry ----------

def parse_args(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=CHECK)
    for name in ("--input", "--readings", "--coin", "--time", "--guard", "--out"):
        p.add_argument(name, required=True)
    p.add_argument("--cut", type=float, required=True)
    p.add_argument("--method", default=None)
    return p.parse_args(argv)


# ---------- L2 gate ----------

def coin_days(table: pa.Table, coin: str, tcol: str) -> list[tuple[str, str]]:
    """(coin, UTC day) of every row: a minute ending at midnight belongs to the day before (the guard's day edge).
    Any time at or after the cutoff CUTOFF_S is refused here, before the guard is asked."""
    col = table.column(tcol)
    us = pc.cast(col, pa.timestamp("us", tz=col.type.tz)).cast(pa.int64()).to_numpy(zero_copy_only=False)
    if bool(np.any(us >= CUTOFF_S * US_PER_S)):
        raise Refused("a time at or after the cutoff (R12) is in the input")
    days = (us - 1) // DAY_US
    pairs = sorted(set(zip(table.column(coin).to_pylist(), days.tolist(), strict=True)))
    return [(str(c), str(np.datetime64(int(d), "D"))) for c, d in pairs]


def ask_guard(guard: str, pairs: list[tuple[str, str]]) -> None:
    flat = [x for pair in pairs for x in pair]
    done = subprocess.run([sys.executable, "-B", "-c", GUARD_DRIVER, guard, *flat], capture_output=True, text=True,
                          timeout=CHILD_LIMIT_S, check=False)
    if done.returncode != 0:
        last = (done.stderr.strip().splitlines() or ["no reason given"])[-1]
        raise Refused(f"the guard refused a coin-day of the input: {last}")


# ---------- L3 reader ----------

def read_input(path: str, names: list[str], coin: str, tcol: str) -> pa.Table:
    if len(names) < 2:
        raise Refused(f"two or more readings are needed, {len(names)} named")
    with pq.ParquetFile(path) as pf:
        schema = pf.schema_arrow
        missing = [n for n in [coin, tcol, *names] if n not in schema.names]
        if missing:
            raise Refused(f"named columns missing from the input: {missing}")
        text = [n for n in names if not (pa.types.is_integer(schema.field(n).type)
                                         or pa.types.is_floating(schema.field(n).type))]
        if text:
            raise Refused(f"named readings that are not numeric: {text}")
        return pf.read(columns=list(dict.fromkeys([coin, tcol, *names])))


def matrix(table: pa.Table, names: list[str]) -> np.ndarray:
    """Rows by readings, only the rows where every named reading is present (decisions.toml)."""
    m = np.column_stack([pc.cast(table.column(n), pa.float64()).to_numpy(zero_copy_only=False) for n in names])
    return m[np.all(np.isfinite(m), axis=1)]


# ---------- L4 compute ----------

def rho_matrix(m: np.ndarray) -> np.ndarray:
    stat = np.asarray(spearmanr(m)[0], dtype=np.float64)  # [0] = the statistic (rho)
    rho = stat if stat.ndim == 2 else np.array([[1.0, float(stat)], [float(stat), 1.0]])
    if not np.all(np.isfinite(rho)):
        raise Refused("a reading has no finite Spearman rho (a constant column, or too few rows)")
    return rho


def cluster(rho: np.ndarray, cut: float, method: str | None) -> list[int]:
    d = 1.0 - np.abs(rho)
    d = (d + d.T) / 2.0
    np.fill_diagonal(d, 0.0)
    condensed = squareform(np.clip(d, 0.0, None), checks=False)
    tree = linkage(condensed) if method is None else linkage(condensed, method=method)
    return [int(x) for x in fcluster(tree, cut, criterion="distance")]


def representatives(rho: np.ndarray, labels: list[int]) -> dict[int, int]:
    """cluster -> index of its reading with the highest mean |rho| to the others; a tie to the first named."""
    a = np.abs(rho)
    reps: dict[int, int] = {}
    for c in sorted(set(labels)):
        idx = [i for i, x in enumerate(labels) if x == c]
        score = np.array([float(np.mean([a[i, j] for j in idx if j != i])) if len(idx) > 1 else 1.0 for i in idx],
                         dtype=np.float64)
        reps[c] = idx[int(np.argmax(score))]
    return reps


# ---------- L5 writers ----------

def write_tables(out: Path, names: list[str], labels: list[int], reps: dict[int, int]) -> None:
    rep_set = set(reps.values())
    rt = pa.table([names, labels, [i in rep_set for i in range(len(names))]], schema=READINGS_SCHEMA)
    ct = pa.table([list(reps), [names[i] for i in reps.values()]], schema=CLUSTERS_SCHEMA)
    for name, table in ((READINGS, rt), (CLUSTERS, ct)):
        pq.write_table(table, out / name)


def sha16(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def find_receipt_tool(starts: list[Path]) -> Path:
    """The lab's receipt tool, searched in the folders above the code and the working folder, nearest first."""
    tried = [base.joinpath(*layout, *RECEIPT_PARTS) for start in starts for base in [start, *start.parents]
             for layout in LAB_LAYOUTS]
    return next((p for p in tried if p.is_file()), tried[0])


def write_receipt(args: argparse.Namespace, started: int, clock: float, n_cases: int, n_pass: int,
                  ok: bool) -> int:
    """The draft inside --out, then the receipt tool as its own command; the draft is removed after."""
    out = Path(args.out)
    row = {"tool": CHECK, "tool_fp": sha16(str(Path(__file__).resolve())), "check": CHECK,
           "input_fp": sha16(args.input), "pass_line": PASS_LINE, "pass_line_utc": started,
           "started_utc": started, "result": "PASS" if ok else "FAIL", "n_cases": n_cases, "n_pass": n_pass,
           "n_fail": n_cases - n_pass, "run_s": time.monotonic() - clock}
    draft = out / DRAFT
    pq.write_table(pa.Table.from_pylist([row], schema=DRAFT_SCHEMA), draft)
    tool = find_receipt_tool([Path(__file__).resolve().parent, Path.cwd()])
    done = subprocess.run([sys.executable, "-B", str(tool), str(draft), str(out)], capture_output=True, text=True,
                          timeout=CHILD_LIMIT_S, check=False)
    draft.unlink()
    sys.stderr.write(done.stderr)
    return done.returncode


def run(args: argparse.Namespace, names: list[str]) -> tuple[list[int], dict[int, int]]:
    """Gate first (nothing is used past a refusal), then read, rho, the tree, the cut and the representatives."""
    table = read_input(args.input, names, args.coin, args.time)
    ask_guard(args.guard, coin_days(table, args.coin, args.time))
    rho = rho_matrix(matrix(table, names))
    labels = cluster(rho, args.cut, args.method)
    return labels, representatives(rho, labels)


def main(argv: list[str] | None = None) -> int:
    started = int(time.time())
    clock = time.monotonic()
    args = parse_args(argv)
    names = [n for n in args.readings.split(",") if n]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        labels, reps = run(args, names)
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        write_receipt(args, started, clock, len(names), 0, ok=False)
        return 3
    write_tables(out, names, labels, reps)
    code = write_receipt(args, started, clock, len(names), len(labels), ok=True)
    return 0 if code == 0 else 3


if __name__ == "__main__":
    sys.exit(main())
