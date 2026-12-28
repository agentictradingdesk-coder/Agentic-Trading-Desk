"""what_matters V0.1: clustered permutation importance inside time-ordered, purged folds (scikit-learn).

Usage: see answers.toml command. Writes OUT/folds.parquet, OUT/clusters.parquet and one receipt through the
receipt tool (run as its own command). Exit 0 done, 2 refused input (nothing written), 3 receipt tool failed.
"""
import argparse
import datetime
import hashlib
import importlib
import json
import math
import os
import subprocess
import sys
import time

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.metrics import check_scoring
from sklearn.model_selection import TimeSeriesSplit
from sklearn.utils import check_random_state

CUTOFF_S = 1780272000  # the ask's cut-off: no minute on or after it (unix s, UTC)
DAY_S = 86400
BUY_COL, SELL_COL = "cost_buy_10k", "cost_sell_10k"  # the table's cost to buy / sell $10k, dollars
TS = pa.timestamp("s", tz="UTC")
RECEIPT_TOOL = os.path.join("testlab", "tools", "receipt", "src", "receipt.py")


class Refused(Exception):
    """An input the tool must stop on, before any output."""


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="clustered permutation importance in purged time-ordered folds")
    for name in ("--table", "--clusters", "--allowed-days", "--model", "--model-params", "--out"):
        p.add_argument(name, required=True)
    p.add_argument("--target")
    p.add_argument("--target-return-minutes", type=int)
    p.add_argument("--move-col")
    p.add_argument("--cost", choices=("fixed", "table"))
    p.add_argument("--round-trip", type=float)
    p.add_argument("--round-trip-coin", action="append", default=[])
    for name in ("--n-splits", "--gap", "--n-repeats", "--seed"):
        p.add_argument(name, type=int, required=True)
    p.add_argument("--scoring")
    a = p.parse_args()
    if (a.target is None) == (a.target_return_minutes is None):
        raise Refused("give exactly one of --target or --target-return-minutes")
    if a.target_return_minutes is not None:
        if a.move_col is None or a.cost is None:
            raise Refused("--target-return-minutes needs --move-col and --cost")
        if a.target_return_minutes < 1:
            raise Refused("--target-return-minutes must be at least 1")
        if a.gap < a.target_return_minutes:
            raise Refused(f"gap {a.gap} is smaller than the return minutes {a.target_return_minutes} (D3)")
    a.round_trip_pct, a.coin_trip_pct = round_trips(a)
    return a


def round_trips(a: argparse.Namespace) -> tuple[float, dict[str, float]]:
    """Ruling what_matters_2: --round-trip (no default) and --round-trip-coin COIN=FRACTION, only with --cost fixed.
    Fractions become percent (x100), the unit D5 works in."""
    if a.cost != "fixed":
        if a.round_trip is not None or a.round_trip_coin:
            raise Refused("--round-trip and --round-trip-coin go only with --cost fixed")
        return math.nan, {}
    if a.round_trip is None:
        raise Refused("--cost fixed needs --round-trip FRACTION")
    trips = {}
    for item in a.round_trip_coin:
        coin, sep, frac = item.partition("=")
        try:
            value = float(frac)
        except ValueError:
            value = math.nan
        if not sep or not coin or not math.isfinite(value):
            raise Refused(f"--round-trip-coin {item} is not COIN=FRACTION")
        trips[coin] = value * 100.0
    if not math.isfinite(a.round_trip):
        raise Refused("--round-trip must be a number")
    return a.round_trip * 100.0, trips


def load_model(name: str, params_json: str):
    """C6: the caller's scikit-learn class with its params; a name outside sklearn is refused."""
    module, _, cls = name.rpartition(".")
    if not module.startswith("sklearn.") or not cls:
        raise Refused(f"model {name} is not a scikit-learn class")
    try:
        klass = getattr(importlib.import_module(module), cls)
    except (ImportError, AttributeError) as exc:
        raise Refused(f"model {name} cannot be loaded: {exc}") from exc
    params = json.loads(params_json)
    if not isinstance(params, dict):
        raise Refused("--model-params must be a JSON object")
    model = klass(**params)
    if not hasattr(model, "fit"):
        raise Refused(f"model {name} has no fit")
    return model


def read_clusters(path: str) -> tuple[list[str], list, pa.DataType]:
    t = pq.ParquetFile(path).read(columns=["reading", "cluster"])
    return [str(r) for r in t.column("reading").to_pylist()], t.column("cluster").to_pylist(), t.schema.field(
        "cluster").type


def unix_seconds(col: pa.ChunkedArray) -> np.ndarray:
    """t of any timestamp unit (or int seconds) as int64 unix seconds."""
    typ = col.type
    raw = np.asarray(col.cast(pa.int64()).to_numpy(), dtype=np.int64)
    if pa.types.is_timestamp(typ):
        unit = typ.unit  # type: ignore[attr-defined]
        return raw // {"s": 1, "ms": 1000, "us": 1_000_000, "ns": 1_000_000_000}[unit]
    return raw


def check_days(coins: np.ndarray, secs: np.ndarray, allowed_path: str) -> None:
    """C7: every (coin, day) allowed, day = (t - 1 s) // 86400 (a minute ending at 00:00 is the day before)."""
    if len(secs) and int(secs.max()) >= CUTOFF_S:
        raise Refused("a row is on or after the cut-off date")
    a = pq.ParquetFile(allowed_path).read(columns=["coin", "day"])
    days = np.asarray(a.column("day").cast(pa.int32()).to_numpy(), dtype=np.int64)
    ok = set(zip([str(c) for c in a.column("coin").to_pylist()], days.tolist(), strict=True))
    have = set(zip(coins.tolist(), ((secs - 1) // DAY_S).tolist(), strict=True))
    bad = sorted(have - ok)
    if bad:
        coin, day = bad[0]
        when = datetime.date(1970, 1, 1) + datetime.timedelta(days=int(day))
        raise Refused(f"{len(bad)} coin-days not allowed, first {coin} {when.isoformat()}")


def column(table: pa.Table, name: str) -> np.ndarray:
    if name not in table.column_names:
        raise Refused(f"column {name} missing from the table")
    return np.asarray(table.column(name).cast(pa.float64()).to_numpy(zero_copy_only=False), dtype=np.float64)


def return_target(table: pa.Table, coins: np.ndarray, secs: np.ndarray, h: int, move_col: str, cost: str,
                  trip_pct: float = math.nan, coin_trip_pct: dict[str, float] | None = None):
    """D5: sum of the coin's next h one-minute moves minus the cost (percent); NaN without all h next minutes."""
    coin_trip_pct = coin_trip_pct or {}
    move = column(table, move_col)
    buy = column(table, BUY_COL) if cost == "table" else None
    sell = column(table, SELL_COL) if cost == "table" else None
    y = np.full(len(secs), np.nan)
    for coin in np.unique(coins):
        idx = np.flatnonzero(coins == coin)
        idx = idx[np.argsort(secs[idx], kind="stable")]
        if len(idx) <= h:
            continue
        s, m = secs[idx], move[idx]
        gaps = np.isnan(m)  # an empty move only spoils the windows that hold it, never the whole cumulative sum
        csum = np.concatenate([[0.0], np.cumsum(np.where(gaps, 0.0, m))])
        cgap = np.concatenate([[0], np.cumsum(gaps)])
        here, ahead = np.arange(len(idx) - h), np.arange(h, len(idx))
        fwd = csum[ahead + 1] - csum[here + 1]
        fwd = np.where(cgap[ahead + 1] - cgap[here + 1] > 0, np.nan, fwd)
        if buy is not None and sell is not None:
            c = (buy[idx][here] + sell[idx][ahead]) / 100.0
        else:
            c = np.full(len(here), coin_trip_pct.get(str(coin), trip_pct))
        whole = s[ahead] - s[here] == h * 60
        y[idx[here]] = np.where(whole, fwd - c, np.nan)
    return y


def read_inputs(a: argparse.Namespace):
    readings, clusters, ctype = read_clusters(a.clusters)
    f = pq.ParquetFile(a.table)
    if a.target is not None:
        extra = [a.target]
    else:
        extra = [a.move_col] + ([BUY_COL, SELL_COL] if a.cost == "table" else [])
    wanted = list(dict.fromkeys(["coin", "t", *readings, *extra]))
    missing = [n for n in wanted if n not in f.schema_arrow.names]
    if missing:
        raise Refused(f"columns missing from the table: {missing}")
    table = f.read(columns=wanted)
    coins = np.asarray([str(c) for c in table.column("coin").to_pylist()], dtype=object)
    secs = unix_seconds(table.column("t"))
    check_days(coins, secs, a.allowed_days)
    if a.target is not None:
        y = column(table, a.target)
    else:
        y = return_target(table, coins, secs, a.target_return_minutes, a.move_col, a.cost,
                          a.round_trip_pct, a.coin_trip_pct)
    x = np.column_stack([column(table, r) for r in readings]) if readings else np.empty((len(secs), 0))
    keep = np.flatnonzero(~np.isnan(y))
    keep = keep[np.argsort(secs[keep], kind="stable")]
    return readings, clusters, ctype, x[keep], y[keep], secs[keep]


def score(scorer, model, x, y) -> float:
    """The package's one score (a multi-score dict is refused: the tool takes one scorer)."""
    s = scorer(model, x, y)
    if isinstance(s, dict):
        raise ValueError("the scorer gave several scores, give one --scoring")
    return float(s)


def shuffled_drops(model, scorer, x, y, cols: list[int], repeats: int, seed: int) -> float:
    """D1 and C3: one row order for every column of the cluster, drawn as sklearn permutation_importance draws it."""
    base = score(scorer, model, x, y)
    rs = check_random_state(check_random_state(seed).randint(np.iinfo(np.int32).max + 1))
    xp = x.copy()
    order = np.arange(x.shape[0])
    scores = []
    for _ in range(repeats):
        rs.shuffle(order)
        xp[:, cols] = xp[np.ix_(order, cols)]
        scores.append(score(scorer, model, xp, y))
    return float(np.mean(base - np.asarray(scores, dtype=float)))


def run_folds(a, model, readings, clusters, x, y, secs) -> list[dict]:
    """D2: TimeSeriesSplit on the distinct minutes; the model is fitted once per fold."""
    names = sorted(set(clusters))
    cols = {c: [i for i, cc in enumerate(clusters) if cc == c] for c in names}
    minutes = np.unique(secs)
    pos = np.searchsorted(minutes, secs)
    scorer = check_scoring(model, scoring=a.scoring)
    rows = {c: [] for c in names}
    for fold, (mtr, mte) in enumerate(TimeSeriesSplit(n_splits=a.n_splits, gap=a.gap).split(minutes)):
        tr, te = np.flatnonzero(np.isin(pos, mtr)), np.flatnonzero(np.isin(pos, mte))
        base, fitted = math.nan, None
        try:
            fitted = model.fit(x[tr], y[tr])
            base = score(scorer, fitted, x[te], y[te])
        except ValueError as exc:
            sys.stderr.write(f"fold {fold}: no score: {exc}\n")
            fitted = None
        for c in names:
            drop = math.nan
            if fitted is not None:
                drop = shuffled_drops(fitted, scorer, x[te], y[te], cols[c], a.n_repeats, a.seed)
            rows[c].append({"cluster": c, "fold": fold, "n_train": len(tr), "n_test": len(te),
                            "base_score": base, "drop_mean": drop})
    return [r for c in names for r in rows[c]]


def fold_table(rows: list[dict], ctype: pa.DataType) -> pa.Table:
    return pa.table({
        "cluster": pa.array([r["cluster"] for r in rows], ctype),
        "fold": pa.array([r["fold"] for r in rows], pa.int64()),
        "n_train": pa.array([r["n_train"] for r in rows], pa.int64()),
        "n_test": pa.array([r["n_test"] for r in rows], pa.int64()),
        "base_score": pa.array([r["base_score"] for r in rows], pa.float64()),
        "drop_mean": pa.array([None if math.isnan(r["drop_mean"]) else r["drop_mean"] for r in rows], pa.float64()),
    })


def cluster_table(rows: list[dict], readings, clusters, ctype, k: int) -> pa.Table:
    """D4: mean and sample standard deviation (ddof 1) of the fold drops."""
    names = sorted({r["cluster"] for r in rows})
    out = {"cluster": [], "n_readings": [], "readings": [], "drop_mean": [], "drop_std": [], "n_folds": []}
    for c in names:
        d = np.asarray([r["drop_mean"] for r in rows if r["cluster"] == c], dtype=float)
        d = d[np.isfinite(d)]
        members = [r for r, cc in zip(readings, clusters, strict=True) if cc == c]
        out["cluster"].append(c)
        out["n_readings"].append(len(members))
        out["readings"].append(",".join(members))
        out["drop_mean"].append(float(np.mean(d)) if len(d) else None)
        out["drop_std"].append(float(np.std(d, ddof=1)) if len(d) > 1 else None)
        out["n_folds"].append(k)
    return pa.table({
        "cluster": pa.array(out["cluster"], ctype), "n_readings": pa.array(out["n_readings"], pa.int64()),
        "readings": pa.array(out["readings"], pa.string()), "drop_mean": pa.array(out["drop_mean"], pa.float64()),
        "drop_std": pa.array(out["drop_std"], pa.float64()), "n_folds": pa.array(out["n_folds"], pa.int64()),
    })


def fingerprint(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:16]


def find_receipt_tool() -> str:
    """The lab's receipt tool, searched above this file and above the working folder (never ../.. of src)."""
    starts = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
    for start in starts:
        d = start
        while True:
            cand = os.path.join(d, RECEIPT_TOOL)
            if os.path.isfile(cand):
                return cand
            up = os.path.dirname(d)
            if up == d:
                break
            d = up
    raise FileNotFoundError("receipt tool not found")


def write_receipt(out: str, table_path: str, rows: list[dict], started: datetime.datetime, t0: float) -> int:
    n_cases = len(rows)
    n_pass = sum(1 for r in rows if math.isfinite(r["drop_mean"]))
    result = "PASS" if n_cases > 0 and n_pass == n_cases else "FAIL"
    draft = pa.table({
        "tool": ["what_matters"], "tool_fp": [fingerprint(os.path.abspath(__file__))], "check": ["what_matters"],
        "input_fp": [fingerprint(table_path)], "pass_line": ["none"],
        "pass_line_utc": pa.array([started], TS), "started_utc": pa.array([started], TS), "result": [result],
        "n_cases": pa.array([n_cases], pa.int64()), "n_pass": pa.array([n_pass], pa.int64()),
        "n_fail": pa.array([n_cases - n_pass], pa.int64()), "run_s": [time.perf_counter() - t0],
    })
    draft_path = os.path.join(out, "draft_what_matters.parquet")
    pq.write_table(draft, draft_path)
    try:
        done = subprocess.run([sys.executable, "-B", find_receipt_tool(), draft_path, out],
                              capture_output=True, text=True, check=False)
    finally:
        os.remove(draft_path)
    if done.returncode != 0:
        sys.stderr.write(f"receipt tool failed: {done.stderr}")
        return 3
    return 0


def main() -> int:
    started = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    t0 = time.perf_counter()
    try:
        a = parse_args()
        model = load_model(a.model, a.model_params)
        readings, clusters, ctype, x, y, secs = read_inputs(a)
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        return 2
    rows = run_folds(a, model, readings, clusters, x, y, secs) if len(y) else []
    os.makedirs(a.out, exist_ok=True)
    pq.write_table(fold_table(rows, ctype), os.path.join(a.out, "folds.parquet"))
    pq.write_table(cluster_table(rows, readings, clusters, ctype, a.n_splits), os.path.join(a.out, "clusters.parquet"))
    return write_receipt(a.out, a.table, rows, started, t0)


if __name__ == "__main__":
    sys.exit(main())
