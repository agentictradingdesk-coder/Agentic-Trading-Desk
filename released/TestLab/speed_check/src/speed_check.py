"""speed_check V0.1: time a command on small inputs of growing size and estimate the full run before it is started.

Usage: python -B src/speed_check.py --run "CMD {input} {output} [{steps}]" --inputs A,B,C --sizes 1,2,4
                                    --full-size N --limit-s SECONDS --out OUT_DIR
Writes OUT_DIR/speed.parquet (one row per run, one estimate row), OUT_DIR/runs/ (what each run wrote) and one
receipt through the lab's receipt tool, run as its own command. It never runs anything of size --full-size.
Exit 0 = PASS, 1 = FAIL (rows written), 2 = bad arguments (nothing written), 3 = OUT_DIR taken or receipt failed.
"""
import argparse
import hashlib
import os
import resource
import subprocess
import sys
import time

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

SPEED = "speed.parquet"
DRAFT = "draft.parquet"
RUNS = "runs"
CHECK = "speed_check"
PASS_LINE = "estimated wall_s <= limit_s"  # decisions.toml: receipt pass_line text
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_LIMIT_S = 60
TS = pa.timestamp("s", tz="UTC")
SPEED_SCHEMA = pa.schema([
    ("kind", pa.string()), ("size", pa.float64()), ("wall_s", pa.float64()), ("peak_mem_bytes", pa.float64()),
    ("output_bytes", pa.int64()), ("exit_code", pa.int64()), ("time_exponent", pa.float64()),
    ("mem_exponent", pa.float64()), ("limit_s", pa.float64()), ("over_limit", pa.bool_()),
    ("fastest_step", pa.string()),
])
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="speed_check")
    p.add_argument("--run", required=True)
    p.add_argument("--inputs", required=True)
    p.add_argument("--sizes", required=True)
    p.add_argument("--full-size", required=True, type=float)
    p.add_argument("--limit-s", required=True, type=float)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def split_list(text: str) -> list[str]:
    return [x.strip() for x in text.split(",") if x.strip()]


def numbers(texts: list[str]) -> list[float] | None:
    try:
        return [float(x) for x in texts]
    except ValueError:
        return None


def arg_faults(run: str, inputs: list[str], sizes: list[float] | None, full: float, limit: float) -> list[str]:
    """Every fault of the arguments (ARCHITECTURE 5.1); no I/O but the existence of the inputs."""
    faults = [] if "{input}" in run else ["--run holds no {input}"]
    if sizes is None:
        return faults + ["--sizes must be numbers"]
    if len(inputs) < 2 or len(inputs) != len(sizes):
        faults.append("give two or more --inputs and one --sizes value per input")
    if any(s <= 0 for s in sizes) or any(b <= a for a, b in zip(sizes, sizes[1:], strict=False)):
        faults.append("--sizes must be above 0 and growing (decisions.toml)")
    if not full > 0 or not limit > 0:
        faults.append("--full-size and --limit-s must be above 0")
    faults += [f"input missing: {p}" for p in inputs if not os.path.exists(p)]
    return faults


# ---------- L2 runner and readers ----------

def rss_bytes(usage: resource.struct_rusage) -> float:
    """One child's peak resident memory: ru_maxrss is bytes on macOS and kilobytes elsewhere."""
    return float(usage.ru_maxrss if os.uname().sysname == "Darwin" else usage.ru_maxrss * 1024)


def fill(run: str, values: dict[str, str]) -> list[str]:
    """The command's words with each {name} replaced by its path."""
    words = run.split()
    for name, value in values.items():
        words = [w.replace("{" + name + "}", value) for w in words]
    return words


def run_once(words: list[str]) -> tuple[float, float, int]:
    """One child: (wall seconds, its own peak memory in bytes, exit code)."""
    t0 = time.monotonic()
    child = subprocess.Popen(words, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _, status, usage = os.wait4(child.pid, 0)
    wall = time.monotonic() - t0
    code = os.waitstatus_to_exitcode(status)
    child.returncode = code
    return wall, rss_bytes(usage), code


def output_bytes(path: str) -> int:
    """Bytes written at path: the file, or every file under the folder summed; 0 when nothing is there."""
    if os.path.isfile(path):
        return os.path.getsize(path)
    total = 0
    for top, _, names in os.walk(path):
        total += sum(os.path.getsize(os.path.join(top, n)) for n in names)
    return total


def read_steps(path: str) -> dict[str, float]:
    """step -> seconds from a run's step times parquet; empty when the run wrote none."""
    if not os.path.isfile(path):
        return {}
    with pq.ParquetFile(path) as pf:
        rows = pf.read(columns=["step", "seconds"]).to_pylist()
    return {str(r["step"]): float(r["seconds"]) for r in rows}


# ---------- L3 compute ----------

def fit_power(sizes: list[float], values: list[float], full: float) -> tuple[float, float]:
    """Slope of log value on log size (decisions.toml) and the fitted line read at full."""
    slope, icpt = np.polyfit(np.log(np.asarray(sizes)), np.log(np.asarray(values)), 1)
    return float(slope), float(np.exp(icpt + slope * np.log(full)))


def fastest_step(sizes: list[float], steps: list[dict[str, float]]) -> str | None:
    """The step whose log seconds on log size has the largest slope (decisions.toml); None when none can be fitted."""
    best: tuple[float, str] | None = None
    for name in sorted({n for s in steps for n in s}):
        pts = [(z, s[name]) for z, s in zip(sizes, steps, strict=True) if s.get(name, 0.0) > 0]
        if len(pts) < 2:
            continue
        slope = fit_power([z for z, _ in pts], [v for _, v in pts], 1.0)[0]
        if best is None or slope > best[0]:
            best = (slope, name)
    return None if best is None else best[1]


def run_row(size: float, wall: float, mem: float, out_bytes: int, code: int) -> dict[str, object]:
    return {"kind": "run", "size": size, "wall_s": wall, "peak_mem_bytes": mem, "output_bytes": out_bytes,
            "exit_code": code, "time_exponent": None, "mem_exponent": None, "limit_s": None, "over_limit": None,
            "fastest_step": None}


def estimate_row(runs: list[dict[str, object]], steps: list[dict[str, float]], full: float,
                 limit: float) -> dict[str, object]:
    """The full run told about; empty estimates when a run failed or under two runs succeeded (decisions.toml)."""
    row: dict[str, object] = {"kind": "estimate", "size": full, "wall_s": None, "peak_mem_bytes": None,
                              "output_bytes": None, "exit_code": None, "time_exponent": None,
                              "mem_exponent": None, "limit_s": limit, "over_limit": None, "fastest_step": None}
    if len(runs) < 2 or any(r["exit_code"] != 0 for r in runs):
        return row
    sizes = [float(str(r["size"])) for r in runs]
    t_exp, wall = fit_power(sizes, [float(str(r["wall_s"])) for r in runs], full)
    m_exp, mem = fit_power(sizes, [float(str(r["peak_mem_bytes"])) for r in runs], full)
    row.update({"wall_s": wall, "peak_mem_bytes": mem, "time_exponent": t_exp, "mem_exponent": m_exp,
                "over_limit": wall > limit, "fastest_step": fastest_step(sizes, steps)})
    return row


# ---------- fingerprints ----------

def sha16(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def file_sha(path: str) -> str:
    with open(path, "rb") as fh:
        return sha16(fh.read())


# ---------- L4 writers ----------

def write_parquet(table: pa.Table, path: str) -> None:
    """Exclusive create, never overwrite."""
    with open(path, "xb") as fh:
        pq.write_table(table, fh)


def draft_table(rows: list[dict[str, object]], fps: tuple[str, str], started: int, run_s: float) -> pa.Table:
    runs = [r for r in rows if r["kind"] == "run"]
    est = rows[-1]
    n_pass = sum(1 for r in runs if r["exit_code"] == 0)
    passed = n_pass == len(runs) and est["over_limit"] is False
    row = {"tool": CHECK, "tool_fp": fps[0], "check": CHECK, "input_fp": fps[1], "pass_line": PASS_LINE,
           "pass_line_utc": started, "started_utc": started, "result": "PASS" if passed else "FAIL",
           "n_cases": len(runs), "n_pass": n_pass, "n_fail": len(runs) - n_pass, "run_s": run_s}
    return pa.Table.from_pylist([row], schema=DRAFT_SCHEMA)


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


def run_receipt(draft: str, folder: str) -> subprocess.CompletedProcess[str]:
    tool = RECEIPT_TOOL or find_receipt_tool([os.path.dirname(os.path.abspath(__file__)), os.getcwd()])
    return subprocess.run([sys.executable, "-B", tool, draft, folder], capture_output=True, text=True,
                          timeout=RECEIPT_LIMIT_S, check=False)


def refuse(code: int, faults: list[str]) -> int:
    sys.stderr.write("REFUSED: " + "; ".join(faults) + "\n")
    return code


# ---------- L5 entry ----------

def time_runs(run: str, inputs: list[str], sizes: list[float],
              folder: str) -> tuple[list[dict[str, object]], list[dict[str, float]]]:
    """Each input once, in the given order, each with its own output and steps path."""
    rows: list[dict[str, object]] = []
    steps: list[dict[str, float]] = []
    for i, (inp, size) in enumerate(zip(inputs, sizes, strict=True)):
        out = os.path.join(folder, f"{i + 1:02d}_output")
        stp = os.path.join(folder, f"{i + 1:02d}_steps.parquet")
        wall, mem, code = run_once(fill(run, {"input": inp, "output": out, "steps": stp}))
        rows.append(run_row(size, wall, mem, output_bytes(out), code))
        steps.append(read_steps(stp) if "{steps}" in run and code == 0 else {})
    return rows, steps


def main(argv: list[str]) -> int:
    started = int(time.time())
    clock = time.monotonic()
    args = parse_args(argv)
    inputs = split_list(args.inputs)
    sizes = numbers(split_list(args.sizes))
    faults = arg_faults(args.run, inputs, sizes, args.full_size, args.limit_s)
    if faults or sizes is None:
        return refuse(2, faults)
    out = args.out
    if os.path.exists(os.path.join(out, SPEED)) or os.path.exists(os.path.join(out, RUNS)):
        return refuse(3, [f"OUT_DIR already holds a speed check: {out}"])
    folder = os.path.join(out, RUNS)
    os.makedirs(folder)
    rows, steps = time_runs(args.run, inputs, sizes, folder)
    rows.append(estimate_row(rows, steps, args.full_size, args.limit_s))
    key = "\x1f".join([args.run, *inputs, *(str(s) for s in sizes), str(args.full_size), str(args.limit_s)])
    fps = (file_sha(os.path.abspath(__file__)), sha16(key.encode("utf-8")))
    draft = os.path.join(out, DRAFT)
    table = draft_table(rows, fps, started, time.monotonic() - clock)
    try:
        write_parquet(pa.Table.from_pylist(rows, schema=SPEED_SCHEMA), os.path.join(out, SPEED))
        write_parquet(table, draft)
        done = run_receipt(draft, out)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return refuse(3, [f"cannot write outputs: {exc}"])
    if done.returncode != 0:
        return refuse(3, [f"receipt tool exit {done.returncode}: {done.stderr.strip()}"])
    sys.stdout.write(done.stdout)
    return 0 if table.column("result")[0].as_py() == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
