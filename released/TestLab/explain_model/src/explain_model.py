"""explain_model V0.1: SHAP values of a fitted scikit-learn or LightGBM model for the rows the caller names.

Usage: python -B src/explain_model.py --model MODEL.pkl --rows ROWS.parquet[,...] --background BG.parquet[,...]
       --readings A,B,C --out OUT_DIR
Writes OUT_DIR/shap_values.parquet, OUT_DIR/importance.parquet and one receipt through the lab's receipt tool.
Exit 0 = written; 2 = refused (no background, a missing or non-numeric column, a minute from the cut-off on, a
background coin-day that is also explained, a model that does not load or that shap refuses); a refused run writes
only a FAIL receipt.
"""
import argparse
import datetime
import hashlib
import math
import pickle
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import lightgbm
import pyarrow as pa
import pyarrow.parquet as pq
import shap
from shap.maskers import Independent

CHECK = "explain_model"
SHAP_FILE = "shap_values.parquet"
IMPORTANCE_FILE = "importance.parquet"
CUTOFF_S = 1_780_272_000  # R12, ruling point 2: unix seconds of the cut-off day's first second, UTC
DAY_S = 86_400  # guard day edges (d0, d0+86400]: a minute ending at 00:00 belongs to the day before
MAX_BACKGROUND = 1000  # owner choice 1: a random sample of up to 1,000 background rows
SAMPLE_SEED = 0  # ARCHITECTURE.md 19: a fixed seed so the same inputs give the same output
RECEIPT_PARTS = ("testlab", "tools", "receipt", "src", "receipt.py")
TS = pa.timestamp("s", tz="UTC")
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
PASS_LINE = "PASS when no lock refused the run and both parquet files are written (answers.toml receipt_fields)"
LOAD_ERRORS = (pickle.UnpicklingError, EOFError, ImportError, AttributeError, IndexError)


class Refused(Exception):
    """A run the contract refuses: exit 2, no data file, a FAIL receipt."""


def parse(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=CHECK)
    p.add_argument("--model", required=True)
    p.add_argument("--rows", required=True)
    p.add_argument("--background")
    p.add_argument("--readings", required=True)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def files_of(text: str) -> list[Path]:
    return [Path(s) for s in text.split(",") if s]


def read_files(paths: list[Path], readings: list[str]) -> pa.Table:
    """coin, minute_t and the named readings of every file, one table; types checked, values never changed."""
    want = ["coin", "minute_t", *readings]
    schema = pa.schema([("coin", pa.string()), ("minute_t", pa.int64())] + [(r, pa.float64()) for r in readings])
    parts = []
    for path in paths:
        pf = pq.ParquetFile(path)
        have = pf.schema_arrow
        missing = [c for c in want if have.get_field_index(c) < 0]
        if missing:
            raise Refused(f"{path.name}: column(s) not in the file: {missing}")
        bad = [r for r in ["minute_t", *readings] if not pa.types.is_integer(have.field(r).type)
               and not (r != "minute_t" and pa.types.is_floating(have.field(r).type))]
        if bad:
            raise Refused(f"{path.name}: column(s) not numeric as named: {bad}")
        parts.append(pf.read(columns=want).cast(schema))
    return pa.concat_tables(parts)


def check_cutoff(tab: pa.Table, what: str) -> None:
    """Second lock (ruling point 2, R12): no minute from 1 Jun 2026 00:00 UTC on."""
    late = [t for t in tab.column("minute_t").to_pylist() if t >= CUTOFF_S]
    if late:
        first = min(late)
        when = datetime.datetime.fromtimestamp(first, tz=datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        raise Refused(f"{what}: minute_t {first} ({when}) is on or after the cut-off 1780272000 (R12)")


def coin_days(tab: pa.Table) -> set[tuple[str, int]]:
    coins = tab.column("coin").to_pylist()
    return {(str(c), (int(t) - 1) // DAY_S) for c, t in zip(coins, tab.column("minute_t").to_pylist(), strict=True)}


def load_model(path: Path) -> Any:
    return pickle.loads(path.read_bytes())


def is_yes_no(model: object) -> bool:
    """A yes/no model: its raw scale is log-odds, so a chance in percent can be shown beside it (owner choice 2)."""
    if isinstance(model, lightgbm.Booster):
        return str(model.dump_model().get("objective", "")).startswith("binary")
    return len(getattr(model, "classes_", [])) == 2


def explain(model: Any, x: Any, bg: Any) -> Any:
    """Owner choice 1: TreeExplainer for trees, the general explainer for the rest, both on the background."""
    if isinstance(model, (lightgbm.Booster, lightgbm.LGBMModel)):
        return shap.TreeExplainer(model, data=bg, feature_perturbation="interventional")(x)
    return shap.Explainer(model, Independent(bg, max_samples=MAX_BACKGROUND))(x)


def chance(raw: float) -> float:
    if raw >= 0:
        return 100.0 / (1.0 + math.exp(-raw))
    e = math.exp(raw)
    return 100.0 * e / (1.0 + e)


def shap_rows(rows: pa.Table, readings: list[str], ex: Any, yes_no: bool) -> list[tuple]:
    n = rows.num_rows
    values: Any = ex.values
    base_values: Any = ex.base_values
    vals = values if values.ndim == 3 else values[:, :, None]
    base = base_values.reshape(n, -1).tolist()
    vlist = vals.tolist()
    k = len(base[0])
    coins = [str(c) for c in rows.column("coin").to_pylist()]
    times = rows.column("minute_t").to_pylist()
    out = []
    for i in range(n):
        for o in range(k):
            b = float(base[i][o])
            raw = b + sum(float(vlist[i][j][o]) for j in range(len(readings)))
            pct = chance(raw) if yes_no and k == 1 else None
            out += [(coins[i], int(times[i]), name, o, float(vlist[i][j][o]), b, pct)
                    for j, name in enumerate(readings)]
    return sorted(out, key=lambda r: r[:4])


def shap_table(rows: list[tuple]) -> pa.Table:
    cols = list(zip(*rows, strict=True))
    return pa.table({"coin": pa.array(cols[0], type=pa.string()), "minute_t": pa.array(cols[1], type=pa.int64()),
                     "reading": pa.array(cols[2], type=pa.string()), "output": pa.array(cols[3], type=pa.int64()),
                     "shap_value": pa.array(cols[4], type=pa.float64()),
                     "base_value": pa.array(cols[5], type=pa.float64()),
                     "chance_pct": pa.array(cols[6], type=pa.float64())})


def importance_table(rows: list[tuple]) -> pa.Table:
    """One row per reading and output: the mean over the explained rows of the absolute SHAP value."""
    sums: dict[tuple[str, int], list[float]] = {}
    for r in rows:
        sums.setdefault((r[2], r[3]), []).append(abs(r[4]))
    keys = sorted(sums)
    return pa.table({"reading": pa.array([k[0] for k in keys], type=pa.string()),
                     "output": pa.array([k[1] for k in keys], type=pa.int64()),
                     "mean_abs_shap": pa.array([sum(sums[k]) / len(sums[k]) for k in keys], type=pa.float64())})


def counts(rows: list[tuple]) -> tuple[int, int, int]:
    """n_cases: rows explained; n_pass: rows with a finite SHAP value for every named reading."""
    ok: dict[tuple[str, int], bool] = {}
    for r in rows:
        ok[(r[0], r[1])] = ok.get((r[0], r[1]), True) and math.isfinite(r[4])
    n, n_pass = len(ok), sum(ok.values())
    return n, n_pass, n - n_pass


def compute(a: argparse.Namespace) -> tuple[pa.Table, pa.Table, tuple[int, int, int]]:
    if not a.background:
        raise Refused("no --background: the explainer background must come from the days the model was fitted on")
    readings = [r for r in a.readings.split(",") if r]
    rows = read_files(files_of(a.rows), readings)
    bg = read_files(files_of(a.background), readings)
    check_cutoff(rows, "--rows")
    check_cutoff(bg, "--background")
    shared = sorted(coin_days(rows) & coin_days(bg))
    if shared:
        raise Refused(f"--background holds {len(shared)} explained coin-day(s), first {shared[0]}: never the days explained")
    model = load_model(Path(a.model))
    x = rows.select(readings).to_pandas().to_numpy(dtype="float64")
    bg_x = shap.utils.sample(bg.select(readings).to_pandas().to_numpy(dtype="float64"), MAX_BACKGROUND,
                             random_state=SAMPLE_SEED)
    out = shap_rows(rows, readings, explain(model, x, bg_x), is_yes_no(model))
    return shap_table(out), importance_table(out), counts(out)


def sha16_file(p: Path) -> str:
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    except OSError:
        return hashlib.sha256(str(p).encode()).hexdigest()[:16]


def input_fp(paths: list[Path]) -> str:
    return hashlib.sha256(",".join(sha16_file(p) for p in paths).encode()).hexdigest()[:16]


def receipt_tool() -> Path:
    """The lab's receipt tool: searched in the folders above this code and the working folder (never a fixed depth)."""
    here = Path(__file__).resolve()
    for base in [*here.parents, Path.cwd(), *Path.cwd().parents]:
        cand = base.joinpath(*RECEIPT_PARTS)
        if cand.is_file():
            return cand
    raise FileNotFoundError("the receipt tool testlab/tools/receipt was not found")


def write_receipt(out: Path, fp: str, started: float, result: str, n: tuple[int, int, int]) -> None:
    start = datetime.datetime.fromtimestamp(int(started), tz=datetime.timezone.utc)
    row = {"tool": [CHECK], "tool_fp": [sha16_file(Path(__file__))], "check": [CHECK], "input_fp": [fp],
           "pass_line": [PASS_LINE], "pass_line_utc": [start], "started_utc": [start], "result": [result],
           "n_cases": [n[0]], "n_pass": [n[1]], "n_fail": [n[2]], "run_s": [round(time.time() - started, 3)]}
    tmp = Path(tempfile.mkdtemp(prefix="explain_model_draft_"))
    try:
        draft = tmp / "draft.parquet"
        pq.write_table(pa.table(row, schema=DRAFT_SCHEMA), draft)
        r = subprocess.run([sys.executable, "-B", str(receipt_tool()), str(draft), str(out)],
                           capture_output=True, text=True, timeout=120, check=False)
        if r.returncode != 0:
            raise RuntimeError(f"the receipt tool failed: {r.stderr.strip()}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv: list[str]) -> int:
    started = time.time()
    a = parse(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    fp = input_fp(files_of(a.rows))
    try:
        sv, imp, n = compute(a)
    except (Refused, OSError, pa.ArrowException, ValueError, TypeError, *LOAD_ERRORS) as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        write_receipt(out, fp, started, "FAIL", (0, 0, 0))
        return 2
    pq.write_table(sv, out / SHAP_FILE)
    pq.write_table(imp, out / IMPORTANCE_FILE)
    write_receipt(out, fp, started, "PASS", n)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
