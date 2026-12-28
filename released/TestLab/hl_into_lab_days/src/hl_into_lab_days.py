"""hl_into_lab_days: copy the built HL parts of a day from live_hl into lab_days, one parquet receipt per day.

Contract: answers.toml (command, output_row), decisions.toml, rulings 1 to 5 (testlab/rulings/hl_into_lab_days_N).
Exit per day: 0 written or already equal, 3 source missing (WAIT), 2 refused. A list goes on after a 3 day,
stops at a 2 day; the run exits 2 over 3 over 0. Argument faults exit 2 before any day runs.
HL values are copied byte for byte, never opened as data (Design, Never recompute).
"""
import argparse
import fcntl
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

# decisions.toml, the first day: no day before it is written (the 26 Oct write holds HL up to 24 Oct).
FIRST_DAY = 20261025
# ruling 5, decision 3: the first day the nightly HL step wrote RESULT files; before it a day needs only its parts.
FIRST_RESULT_DAY = 20261027
WRITE_26OCT = "4b7329b4ffebfe0e"
CHUNK = 1 << 20
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
SCHEMA = pa.schema([("day", pa.string()), ("part", pa.string()), ("verdict", pa.string()), ("bytes", pa.int64()),
                    ("index_json", pa.string()), ("codes", pa.int64()), ("other_parts_same", pa.int64()),
                    ("hl_job", pa.string()), ("sha16", pa.string()), ("rules_version", pa.string())])


class ArgFault(Exception):
    """A bad argument: the run exits 2 before any day runs."""


def parse_day(text):
    """A UTC day YYYYMMDD as int, or ArgFault."""
    if len(text) != 8 or any(c not in "0123456789" for c in text):
        raise ArgFault(f"bad day {text!r}: want YYYYMMDD")
    y, m, d = int(text[:4]), int(text[4:6]), int(text[6:])
    if not 1 <= m <= 12:
        raise ArgFault(f"bad day {text!r}: month {m}")
    leap = y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
    last = DAYS_IN_MONTH[m - 1] + (1 if m == 2 and leap else 0)
    if not 1 <= d <= last:
        raise ArgFault(f"bad day {text!r}: day {d}")
    return int(text)


def get_args(argv):
    ap = argparse.ArgumentParser(description="copy built HL parts from live_hl into lab_days")
    ap.add_argument("--day", action="append", required=True)
    for key in ("--results-dir", "--built-dir", "--live-hl", "--lab-days", "--out", "--parts"):
        ap.add_argument(key, required=True)
    ap.add_argument("--cap-bytes", type=int, required=True)
    ap.add_argument("--floor-bytes", type=int, required=True)
    a = ap.parse_args(argv)
    days = [parse_day(t) for t in a.day]
    roots = {k: Path(getattr(a, k)) for k in ("results_dir", "built_dir", "live_hl", "lab_days")}
    for k, p in roots.items():
        if not p.is_dir():
            raise ArgFault(f"--{k.replace('_', '-')} {p} is not a folder")
    parts = [p for p in a.parts.split(",") if p]
    if not parts or len(set(parts)) != len(parts) or any("/" in p or p.startswith(".") for p in parts):
        raise ArgFault(f"bad --parts {a.parts!r}")
    out = Path(a.out)
    if out.exists() and not out.is_dir():
        raise ArgFault(f"--out {out} is not a folder")
    for d in days:
        if (out / f"hl_into_lab_days_{d}.parquet").exists():
            raise ArgFault(f"receipt for day {d} already in {out}")
    return days, roots, parts, a.cap_bytes, a.floor_bytes, out


# ---------- L2 readers ----------

def read_result(results_dir, day):
    """The last RESULT line of the day as (job, ok, why); ok when it says rc 0 and BUILT."""
    p = results_dir / f"RESULT_{day}.tsv"
    if not p.is_file():
        return "", False, f"no RESULT_{day}.tsv"
    lines = [ln.split() for ln in p.read_text().splitlines() if ln.strip()]
    last = lines[-1] if lines else []
    ok = len(last) >= 5 and last[1] == "rc" and last[2] == "0" and last[-1] == "BUILT"
    return (last[0] if ok else ""), ok, "last RESULT line is " + (" ".join(last) or "empty")


def files_of(folder):
    """The files of a part, sorted by their path inside it."""
    return sorted((p for p in folder.rglob("*") if p.is_file()), key=lambda p: str(p.relative_to(folder)))


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(CHUNK), b""):
            h.update(chunk)
    return h


def hash_part(folder):
    """(per-file list of (name, sha256 hex), bytes, sha16 over the files in name order)."""
    whole = hashlib.sha256()
    each = []
    total = 0
    for p in files_of(folder):
        h = hashlib.sha256()
        with open(p, "rb") as fh:
            for chunk in iter(lambda: fh.read(CHUNK), b""):
                h.update(chunk)
                whole.update(chunk)
        each.append((str(p.relative_to(folder)), h.hexdigest()))
        total += p.stat().st_size
    return each, total, whole.hexdigest()[:16]


def read_index(folder, part):
    """(index_json yes/no, codes, rules_version) of a part's index.json as stored."""
    try:
        doc = json.loads((folder / "index.json").read_text())
        fmt = doc["format"]
        good = doc["part"] == part and "edition" in fmt and "rule" in fmt
        return ("yes" if good else "no"), len(doc["readings"]), f"{fmt['edition']} {fmt['rule']}"
    except (OSError, ValueError, KeyError, TypeError):
        return "no", 0, ""


def other_index_sha(day_dir, parts):
    """sha256 of every non-HL part's index.json in the lab day."""
    if not day_dir.is_dir():
        return {}
    return {p.name: sha256_file(p / "index.json").hexdigest() for p in sorted(day_dir.iterdir())
            if p.name not in parts and (p / "index.json").is_file()}


# ---------- L4 writer ----------

def copy_part(src, day_dir, part):
    """Copy one part into a tmp folder beside its target, fsync each file, then rename it into place."""
    tmp = day_dir / f".tmp_{part}_{os.getpid()}"
    try:
        for p in files_of(src):
            dst = tmp / p.relative_to(src)
            dst.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "rb") as fi, open(dst, "wb") as fo:
                shutil.copyfileobj(fi, fo, CHUNK)
                fo.flush()
                os.fsync(fo.fileno())
        tmp.mkdir(exist_ok=True)
        os.replace(tmp, day_dir / part)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def write_receipt(out, day, rows):
    out.mkdir(parents=True, exist_ok=True)
    cols = {f.name: [r[f.name] for r in rows] for f in SCHEMA}
    pq.write_table(pa.table(cols, schema=SCHEMA), out / f"hl_into_lab_days_{day}.parquet")


# ---------- one day ----------

def blank(day, part, verdict, other=0, job=""):
    return {"day": str(day), "part": part, "verdict": verdict, "bytes": 0, "index_json": "no", "codes": 0,
            "other_parts_same": other, "hl_job": job, "sha16": "", "rules_version": ""}


def run_day(day, roots, parts, cap, floor):
    """(code, rows) for one day: the gates first, writes only when every gate passed."""
    lab_day = roots["lab_days"] / f"day={day}"
    before = other_index_sha(lab_day, set(parts))
    n_other = len(before)
    if day < FIRST_DAY:
        why = (f"REFUSED: day {day} is before {FIRST_DAY}: lab_days already has its HL parts from the 26 Oct write, "
               f"write.py {WRITE_26OCT}, and this tool never overwrites a part")
        return 2, [blank(day, p, why, n_other) for p in parts]
    job = ""
    if day >= FIRST_RESULT_DAY:
        job, ok, why = read_result(roots["results_dir"], day)
        if not ok:
            return 3, [blank(day, p, f"WAIT: day {day} {why}, not BUILT", n_other) for p in parts]
        if not (roots["built_dir"] / f"BUILT_{day}.ok").is_file():
            return 3, [blank(day, p, f"WAIT: day {day} has no BUILT_{day}.ok", n_other) for p in parts]
    live_day = roots["live_hl"] / f"day={day}"
    missing = [p for p in parts if not (live_day / p / "index.json").is_file()]
    if missing:
        why = f"WAIT: day {day} live_hl lacks {','.join(missing)}"
        return 3, [blank(day, p, why, n_other) for p in parts]
    rows, todo, total, refused = {}, [], 0, ""
    for part in parts:
        each, size, sha16 = hash_part(live_day / part)
        total += size
        _, codes, rules = read_index(live_day / part, part)
        row = blank(day, part, "", n_other, job)
        row.update(sha16=sha16, rules_version=rules)
        target = lab_day / part
        if target.exists():
            same = target.is_dir() and hash_part(target)[0] == each
            row["index_json"] = read_index(target, part)[0]
            row["verdict"] = "REFUSED: already in lab_days, equal"
            if not same:
                refused = f"{part} already in lab_days and different"
        else:
            row.update(bytes=size, codes=codes)
            todo.append(part)
        rows[part] = row
    to_copy = sum(rows[p]["bytes"] for p in todo)
    if not refused and total > cap:
        refused = f"the five parts sum {total} bytes, over the cap {cap}"
    if not refused and shutil.disk_usage(roots["lab_days"]).free - to_copy < floor:
        refused = f"free space after {to_copy} bytes would fall under the floor {floor}"
    if refused:
        for row in rows.values():
            row.update(verdict=f"REFUSED: {refused}, nothing written for day {day}", bytes=0, codes=0)
        return 2, [rows[p] for p in parts]
    if todo:
        lab_day.mkdir(parents=True, exist_ok=True)
        # One writer at a time: every run locks the tool's own file, so no lock file lands in lab_days.
        with open(Path(__file__), "rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            for part in todo:
                copy_part(live_day / part, lab_day, part)
                rows[part]["index_json"], rows[part]["codes"], _ = read_index(lab_day / part, part)
                rows[part]["verdict"] = "COPIED"
    after = other_index_sha(lab_day, set(parts))
    same_n = sum(1 for k, v in before.items() if after.get(k) == v)
    for row in rows.values():
        row["other_parts_same"] = same_n
    return 0, [rows[p] for p in parts]


# ---------- L5 entry ----------

def main():
    try:
        days, roots, parts, cap, floor, out = get_args(sys.argv[1:])
    except ArgFault as e:
        sys.stderr.write(f"hl_into_lab_days: REFUSED: {e}\n")
        return 2
    codes = []
    for i, day in enumerate(days):
        code, rows = run_day(day, roots, parts, cap, floor)
        write_receipt(out, day, rows)
        sys.stderr.write(f"hl_into_lab_days: day {day} exit {code}: {rows[0]['verdict']}\n")
        codes.append(code)
        if code == 2:
            for later in days[i + 1:]:
                write_receipt(out, later, [blank(later, p, f"REFUSED: not run, the list stopped at day {day}")
                                           for p in parts])
            break
    return 2 if 2 in codes else 3 if 3 in codes else 0


if __name__ == "__main__":
    sys.exit(main())
