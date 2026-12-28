"""blind_sheet V0.1: draw a blind hand sheet from a tool's output table and score a filled sheet against its key.

Usage: python -B src/blind_sheet.py draw --output OUT.parquet --raw RAW.parquet --case-key COLS --order COL
       --answer COL [--hide COLS] --around K --n N --strata "COL=N,COL=N" --seed S --out DIR
       python -B src/blind_sheet.py score --sheet FILLED.parquet --key DIR/key.parquet --key-fp DIR/key_fp.parquet
       --pass-line A --out DIR2
draw writes DIR/key.parquet, key_fp.parquet, sheet.parquet (in that order); score writes DIR2/scores.parquet,
receipt_draft.parquet and one receipt through the lab's receipt tool, run as its own command.
Exit 0 = done, 2 = refused before any output (nothing written), 3 = an output already there, the receipt tool failed,
or the key fingerprint differs / a filled case is not in the key (empty scores, FAIL receipt).
"""
import argparse
import datetime
import hashlib
import os
import random
import subprocess
import sys
import time

import pyarrow as pa
import pyarrow.parquet as pq

UTC = datetime.timezone.utc
RECEIPT_TS = pa.timestamp("s", tz="UTC")
KEY = "key.parquet"
KEY_FP = "key_fp.parquet"
SHEET = "sheet.parquet"
SCORES = "scores.parquet"
DRAFT = "receipt_draft.parquet"
TOOL = "blind_sheet"
CHECK = "blind_sheet score"
REST = "rest"
ALL = "ALL"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
SCORES_SCHEMA = pa.schema([("stratum", pa.string()), ("n_cases", pa.int64()), ("n_answered", pa.int64()),
                           ("n_agree", pa.int64()), ("agreement", pa.float64()), ("kappa", pa.float64())])
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", RECEIPT_TS), ("started_utc", RECEIPT_TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])


class Refused(Exception):
    """A bad argument or input: exit 2, nothing written."""


class ToolFailed(Exception):
    """An output already there or the receipt tool failed: exit 3."""


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=TOOL)
    sub = p.add_subparsers(dest="command", required=True)
    d = sub.add_parser("draw")
    for name in ("--output", "--raw", "--case-key", "--order", "--answer", "--strata", "--out"):
        d.add_argument(name, required=True)
    d.add_argument("--hide", default="")
    d.add_argument("--around", type=int, required=True)
    d.add_argument("--n", type=int, required=True)
    d.add_argument("--seed", type=int, required=True)
    s = sub.add_parser("score")
    for name in ("--sheet", "--key", "--key-fp", "--pass-line", "--out"):
        s.add_argument(name, required=True)
    return p.parse_args(argv)


def names(text: str) -> list[str]:
    return [t.strip() for t in text.split(",") if t.strip()]


def parse_strata(text: str) -> list[tuple[str, int]]:
    """'COL=N,COL=N' as [(COL, N)] in the order given."""
    found = []
    for part in names(text):
        col, _, count = part.partition("=")
        try:
            want = int(count)
        except ValueError as exc:
            raise Refused(f"stratum {part!r} is not COL=N") from exc
        if not col.strip() or want < 0:
            raise Refused(f"stratum {part!r} is not COL=N with N >= 0")
        found.append((col.strip(), want))
    return found


def parse_pass_line(text: str) -> float:
    try:
        value = float(text)
    except ValueError as exc:
        raise Refused(f"--pass-line {text!r} is not a number") from exc
    if not 0.0 <= value <= 1.0:
        raise Refused(f"--pass-line {text!r} is not in 0..1")
    return value


# ---------- L2 readers ----------

def load_table(path: str) -> pa.Table:
    """The whole table: blind_sheet is generic, so every column is named and read."""
    try:
        with pq.ParquetFile(path) as pf:
            return pf.read(columns=pf.schema_arrow.names)
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read {path}: {exc}") from exc


def need_columns(table: pa.Table, cols: list[str], what: str) -> None:
    missing = [c for c in cols if c not in table.column_names]
    if missing:
        raise Refused(f"{what} has no column {missing}")


def file_sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


# ---------- L3 compute: draw ----------

def draw_cases(table: pa.Table, strata: list[tuple[str, int]], n: int, seed: int) -> list[tuple[int, str]]:
    """(output row, stratum) for n rows: N rows per value of each stratum column, then the rest at random."""
    if n > table.num_rows:
        raise Refused(f"--n {n} is above the {table.num_rows} output rows")
    values = {col: [str(v) for v in table.column(col).to_pylist()] for col, _ in strata}
    forced = sum(want * len(set(values[col])) for col, want in strata)
    if forced > n:
        raise Refused(f"the strata force {forced} cases, above --n {n}")
    rng = random.Random(seed)
    taken: set[int] = set()
    drawn: list[tuple[int, str]] = []
    for col, want in strata:
        for value in sorted(set(values[col])):
            pool = [i for i, v in enumerate(values[col]) if v == value and i not in taken]
            if len(pool) < want:
                raise Refused(f"stratum {col}={value} has {len(pool)} rows left, needs {want}")
            picked = rng.sample(pool, want)
            taken.update(picked)
            drawn += [(i, f"{col}={value}") for i in picked]
    rest = [i for i in range(table.num_rows) if i not in taken]
    drawn += [(i, REST) for i in rng.sample(rest, n - forced)]
    rng.shuffle(drawn)
    return drawn


def key_table(table: pa.Table, drawn: list[tuple[int, str]], case_key: list[str], answer: str) -> pa.Table:
    """case 1..n in the shuffled order, stratum, output_row, the case key columns as stored, answer as text."""
    rows = [i for i, _ in drawn]
    picked = table.take(pa.array(rows, type=pa.int64()))
    cols = {"case": pa.array(range(1, len(drawn) + 1), type=pa.int64()),
            "stratum": pa.array([s for _, s in drawn], type=pa.string()),
            "output_row": pa.array(rows, type=pa.int64())}
    for c in case_key:
        cols[c] = picked.column(c)
    cols["answer"] = pa.array([str(v) for v in picked.column(answer).to_pylist()], type=pa.string())
    return pa.table(cols)


def lines_around(raw: pa.Table, keys: list[tuple], order: str, case_key: list[str], k: int) -> tuple[pa.Table, list]:
    """The raw table sorted by --order, and per case (in case order) its [(line, row)] within K of its case line."""
    ordered = raw.take(pa.array(sorted(range(raw.num_rows), key=raw.column(order).to_pylist().__getitem__)))
    key_cols = [ordered.column(c).to_pylist() for c in case_key]
    pos: dict[tuple, int] = {}
    for i, key in enumerate(zip(*key_cols, strict=True)):
        pos.setdefault(key, i)
    last = ordered.num_rows - 1
    spans = []
    for key in keys:
        if key not in pos:
            raise Refused(f"case key {key} is not in the raw table")
        p = pos[key]
        spans.append([(line, p + line) for line in range(max(-k, -p), min(k, last - p) + 1)])
    return ordered, spans


def sheet_table(ordered: pa.Table, spans: list, dropped: set[str]) -> pa.Table:
    """case, line, then every raw column but the dropped ones."""
    cases, lines, rows = [], [], []
    for case, span in enumerate(spans, start=1):
        for line, row in span:
            cases.append(case)
            lines.append(line)
            rows.append(row)
    shown = ordered.take(pa.array(rows, type=pa.int64()))
    cols = {"case": pa.array(cases, type=pa.int64()), "line": pa.array(lines, type=pa.int64())}
    for c in ordered.column_names:
        if c not in dropped:
            cols[c] = shown.column(c)
    return pa.table(cols)


# ---------- L3 compute: score ----------

def kappa(pairs: list[tuple[str, str | None]], p_o: float) -> float | None:
    """Cohen kappa of key answer against checker answer (None = unanswered, its own value); None when p_e = 1."""
    n = len(pairs)
    key_count: dict[str | None, int] = {}
    chk_count: dict[str | None, int] = {}
    for key, chk in pairs:
        key_count[key] = key_count.get(key, 0) + 1
        chk_count[chk] = chk_count.get(chk, 0) + 1
    p_e = sum(key_count.get(v, 0) * chk_count.get(v, 0) for v in set(key_count) | set(chk_count)) / (n * n)
    if abs(1.0 - p_e) <= 1e-9:
        return None
    return (p_o - p_e) / (1.0 - p_e)


def agree_counts(key_rows: list[dict], answers: dict[int, str | None]) -> list[dict]:
    """One row per stratum (text order) and ALL last: n_cases, n_answered, n_agree, agreement, kappa."""
    groups: dict[str, list[tuple[str, str | None]]] = {}
    for k in key_rows:
        pair = (k["answer"], answers.get(k["case"]))
        groups.setdefault(k["stratum"], []).append(pair)
        groups.setdefault(ALL, []).append(pair)
    out = []
    for stratum in [*sorted(s for s in groups if s != ALL), ALL]:
        pairs = groups[stratum]
        n_agree = sum(1 for key, chk in pairs if chk == key)
        p_o = n_agree / len(pairs)
        out.append({"stratum": stratum, "n_cases": len(pairs), "n_answered": sum(1 for _, c in pairs if c is not None),
                    "n_agree": n_agree, "agreement": p_o, "kappa": kappa(pairs, p_o)})
    return out


def checker_answers(sheet: pa.Table) -> dict[int, str | None]:
    """case -> the checker answer; an empty or missing answer is None (unanswered)."""
    return {c: (a if a else None) for c, a in zip(sheet.column("case").to_pylist(),
                                                   sheet.column("answer").to_pylist(), strict=True)}


# ---------- L4 writers ----------

def write_new(table: pa.Table, path: str) -> None:
    """Exclusive create: never replaces a file."""
    with open(path, "xb") as fh:
        pq.write_table(table, fh)


def refuse_taken(folder: str, files: tuple[str, ...]) -> None:
    if not os.path.isdir(folder):
        raise Refused(f"--out is not a folder: {folder}")
    taken = [f for f in files if os.path.exists(os.path.join(folder, f))]
    if taken:
        raise ToolFailed(f"{folder} already holds {taken}")


def find_lab_tool(name: str) -> str:
    """A sibling lab tool's src/<name>.py, searched above this code and above the working folder, nearest first."""
    starts = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
    for start in starts:
        base = start
        while True:
            for layout in LAB_LAYOUTS:
                path = os.path.join(base, *layout, name, "src", f"{name}.py")
                if os.path.isfile(path):
                    return path
            parent = os.path.dirname(base)
            if parent == base:
                break
            base = parent
    raise ToolFailed(f"lab tool {name} not found above {starts}")


def write_receipt(row: dict, out: str) -> str:
    """The one-row draft in DIR2, then the receipt tool run as its own command; its stdout."""
    write_new(pa.Table.from_pylist([row], schema=DRAFT_SCHEMA), os.path.join(out, DRAFT))
    cmd = [sys.executable, "-B", find_lab_tool("receipt"), os.path.join(out, DRAFT), out]
    done = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise ToolFailed(f"receipt tool exit {done.returncode}: {done.stderr.strip()}")
    return done.stdout


def refuse(code: int, why: str) -> int:
    sys.stderr.write(f"REFUSED: {why}\n")
    return code


# ---------- L5 entry ----------

def cmd_draw(args: argparse.Namespace) -> int:
    case_key = names(args.case_key)
    if not case_key or args.around < 0:
        raise Refused("--case-key names no column, or --around is below 0")
    strata = parse_strata(args.strata)
    output = load_table(args.output)
    raw = load_table(args.raw)
    need_columns(output, [*case_key, args.answer, *(c for c, _ in strata)], "the output table")
    need_columns(raw, [*case_key, args.order], "the raw table")
    refuse_taken(args.out, (KEY, KEY_FP, SHEET))
    drawn = draw_cases(output, strata, args.n, args.seed)
    key = key_table(output, drawn, case_key, args.answer)
    keys = list(zip(*(key.column(c).to_pylist() for c in case_key), strict=True))
    ordered, spans = lines_around(raw, keys, args.order, case_key, args.around)
    sheet = sheet_table(ordered, spans, {args.answer, *names(args.hide)})
    key_path = os.path.join(args.out, KEY)
    write_new(key, key_path)
    write_new(pa.table({"key_file": pa.array([file_sha256(key_path)], type=pa.string())}),
              os.path.join(args.out, KEY_FP))
    write_new(sheet, os.path.join(args.out, SHEET))
    sys.stdout.write(f"{key_path}\n{os.path.join(args.out, SHEET)}\n")
    return 0


def cmd_score(args: argparse.Namespace, started: datetime.datetime, clock: float) -> int:
    pass_line = parse_pass_line(args.pass_line)
    sheet = load_table(args.sheet)
    need_columns(sheet, ["case", "answer"], "the filled sheet")
    key = load_table(args.key)
    need_columns(key, ["case", "stratum", "answer"], "the key")
    key_fp = load_table(args.key_fp)
    need_columns(key_fp, ["key_file"], "the key fingerprint")
    refuse_taken(args.out, (SCORES, DRAFT))
    key_sha = file_sha256(args.key)
    key_rows = key.to_pylist()
    answers = checker_answers(sheet)
    known = {k["case"] for k in key_rows}
    sound = key_fp.column("key_file").to_pylist() == [key_sha] and set(answers) <= known
    scores = agree_counts(key_rows, answers) if sound else []
    write_new(pa.Table.from_pylist(scores, schema=SCORES_SCHEMA), os.path.join(args.out, SCORES))
    n_pass = scores[-1]["n_agree"] if sound else 0
    passed = sound and all(r["agreement"] >= pass_line for r in scores)
    row = {"tool": TOOL, "tool_fp": file_sha256(os.path.abspath(__file__))[:16], "check": CHECK,
           "input_fp": key_sha[:16], "pass_line": f"agreement >= {args.pass_line} in every stratum and ALL",
           "pass_line_utc": started, "started_utc": started, "result": "PASS" if passed else "FAIL",
           "n_cases": len(key_rows), "n_pass": n_pass, "n_fail": len(key_rows) - n_pass,
           "run_s": time.monotonic() - clock}
    sys.stdout.write(write_receipt(row, args.out))
    return 0 if sound else 3


def main(argv: list[str] | None = None) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.monotonic()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        if args.command == "draw":
            return cmd_draw(args)
        return cmd_score(args, started, clock)
    except Refused as exc:
        return refuse(2, str(exc))
    except (ToolFailed, OSError) as exc:
        return refuse(3, str(exc))


if __name__ == "__main__":  # pragma: no cover: the tests call main in-process, so this guard is never run by them
    sys.exit(main())
