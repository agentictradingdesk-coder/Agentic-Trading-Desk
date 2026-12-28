"""feed_day_move V0.1: move each finished sealed recorder day from src to dest, prove the copy byte for byte against the
day's own manifest, free the src copy and leave a symbolic link at the old path.

Usage: python -B src/feed_day_move.py move --settings SETTINGS.toml --receipts RECEIPTS_DIR (--day D ... | --auto)
                                      [--dry] [--verify]
       python -B src/feed_day_move.py restore --settings SETTINGS.toml --receipts RECEIPTS_DIR --day D
Writes RECEIPTS_DIR/FEEDMOVE_<UTC stamp>.parquet (one row per day), one lab receipt through the receipt tool and one
last printed line. Exit 0 = every day MOVED, SKIPPED, WAIT or RESTORED; 1 = any REFUSED; 2 = bad call or settings.
"""
import argparse
import datetime
import fcntl
import hashlib
import os
import subprocess
import sys
import tomllib

import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

BLOCK = 8 * 2 ** 20
GB = 1e9
MANIFEST = "MANIFEST.tsv"
OK_HEAD, OK_TAIL = "SEALED_", ".ok"
UNION_HEAD, UNION_TAIL = "UNION_", ".tsv"
NOT_A_DAY = "not a day (YYYYMMDD) in src"
SETTING_KEYS = {"src": str, "dest": str, "union_dir": str, "min_free_gb_dest": (int, float), "need_union": bool}
COLUMNS = pa.schema([
    ("day", pa.string()), ("result", pa.string()), ("reason", pa.string()), ("files", pa.int64()),
    ("bytes", pa.int64()), ("sha_checked", pa.int64()), ("freed_bytes", pa.int64()),
    ("mac_free_gb_after", pa.float64()), ("dest_free_gb_after", pa.float64()),
])
TS = pa.timestamp("s", tz="UTC")
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
CHECK = "feed_day_move"
PASS_LINE = "every day asked is MOVED, SKIPPED, WAIT or RESTORED, none REFUSED (answers.toml receipt_fields)"
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
UNION_WAIT_RUNS = 3


class Stop(Exception):
    """A day's result other than MOVED: (result, reason)."""

    def __init__(self, result: str, reason: str) -> None:
        super().__init__(reason)
        self.result = result
        self.reason = reason


class BadSettings(Exception):
    pass


# ---------- L1 settings ----------

def load_settings(path: str) -> dict:
    """The [feed_day_move] table, exactly the five keys with their types; the only place a path comes from."""
    try:
        with open(path, "rb") as fh:
            table = tomllib.load(fh).get("feed_day_move")
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise BadSettings(f"settings unreadable: {exc}") from exc
    if not isinstance(table, dict):
        raise BadSettings("settings have no [feed_day_move] table")
    extra = sorted(set(table) - set(SETTING_KEYS))
    missing = sorted(set(SETTING_KEYS) - set(table))
    if extra or missing:
        raise BadSettings(f"settings keys: missing {missing}, unknown {extra}")
    for key, kind in SETTING_KEYS.items():
        if not isinstance(table[key], kind) or (kind != bool and isinstance(table[key], bool)):
            raise BadSettings(f"settings key {key} has the wrong type")
    for key in ("src", "dest", "union_dir"):
        table[key] = os.path.abspath(table[key])
    if not os.path.isdir(table["src"]) or not os.path.isdir(table["dest"]):
        raise BadSettings("src or dest is not a folder")
    return table


# ---------- L2 readers ----------

def read_manifest(day_dir: str, day: str) -> list[tuple[str, str, str]]:
    """(path inside the day folder, hour, sha16) per manifest row; MANIFEST.tsv is read once, never rewritten."""
    with open(os.path.join(day_dir, MANIFEST), "rb") as fh:
        lines = fh.read().decode("utf-8").splitlines()
    if not lines:
        raise Stop("REFUSED", "MANIFEST.tsv is empty")
    head = lines[0].split("\t")
    if not {"file", "hour", "sha16"} <= set(head):
        raise Stop("REFUSED", "MANIFEST.tsv lacks the columns file, hour, sha16")
    i_file, i_hour, i_sha = head.index("file"), head.index("hour"), head.index("sha16")
    prefix = f"day={day}/"
    rows = []
    for line in lines[1:]:
        if not line:
            continue
        cells = line.split("\t")
        rel = cells[i_file]
        if not rel.startswith(prefix) or ".." in rel.split("/"):
            raise Stop("REFUSED", f"manifest file {rel} is not inside day={day}")
        rows.append((rel[len(prefix):], cells[i_hour], cells[i_sha]))
    return rows


def list_day(day_dir: str) -> dict[str, int]:
    """{path inside the folder: size} of every file; a link inside is listed with size -1 (never followed)."""
    out = {}
    for root, dirs, files in os.walk(day_dir):
        for name in files + [d for d in dirs if os.path.islink(os.path.join(root, d))]:
            p = os.path.join(root, name)
            rel = os.path.relpath(p, day_dir)
            out[rel] = -1 if os.path.islink(p) else os.path.getsize(p)
    return out


def free_gb(path: str) -> float:
    st = os.statvfs(path)
    return st.f_bavail * st.f_frsize / GB


def find_lsof() -> str:
    """lsof from PATH, else from the system's default command path (os.confstr CS_PATH): a run started with a short
    PATH still sees open files."""
    dirs = os.environ.get("PATH", "").split(os.pathsep) + (os.confstr("CS_PATH") or "").split(os.pathsep)
    for d in dirs:
        p = os.path.join(d, "lsof")
        if d and os.access(p, os.X_OK):
            return p
    return "lsof"


def held_open(paths: list[str]) -> str:
    """The first of these files a running program holds open (lsof on the day's own files), or ''."""
    real = {os.path.realpath(p) for p in paths}
    try:
        r = subprocess.run([find_lsof(), "-n", "-w", "-F", "n", "--", *sorted(real)], capture_output=True, text=True,
                           check=False, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"cannot see which files are open ({exc})"
    if r.returncode not in (0, 1):
        return f"cannot see which files are open (lsof exit {r.returncode})"
    for line in r.stdout.splitlines():
        if line.startswith("n") and os.path.realpath(line[1:]) in real:
            return f"a running program holds {line[1:]} open"
    return ""


def union_waits(receipts: str, day: str, union_name: str) -> int:
    """Earlier runs that gave WAIT for this day's missing union, from the FEEDMOVE receipts (one dataset read)."""
    paths = sorted(os.path.join(receipts, f) for f in os.listdir(receipts)
                   if f.startswith("FEEDMOVE_") and f.endswith(".parquet"))
    if not paths:
        return 0
    t = ds.dataset(paths, format="parquet").to_table(
        columns=["reason"], filter=(ds.field("day") == day) & (ds.field("result") == "WAIT"))
    return sum(1 for r in t.column("reason").to_pylist() if r and union_name in r)


# ---------- L3 checks ----------

def is_day(src: str, day: str) -> bool:
    if len(day) != 8 or not day.isdigit():
        return False
    try:
        datetime.datetime.strptime(day, "%Y%m%d")
    except ValueError:
        return False
    return os.path.lexists(os.path.join(src, f"day={day}"))


def expected_files(day_dir: str, day: str) -> tuple[list[tuple[str, str, str]], list[str]]:
    """Manifest rows and the other files of the day (SEALED .ok files and MANIFEST.tsv); WAIT unless every hour is
    sealed."""
    if not os.path.isfile(os.path.join(day_dir, MANIFEST)):
        raise Stop("WAIT", "MANIFEST.tsv not written yet")
    rows = read_manifest(day_dir, day)
    oks = sorted(f for f in os.listdir(day_dir) if f.startswith(OK_HEAD) and f.endswith(OK_TAIL))
    hours_ok = {f[len(OK_HEAD):-len(OK_TAIL)] for f in oks}
    hours_m = {h for _rel, h, _sha in rows}
    if hours_m != hours_ok:
        unsealed = sorted(hours_m - hours_ok)
        raise Stop("WAIT", f"manifest hours without their SEALED .ok: {unsealed or sorted(hours_ok - hours_m)}")
    return rows, oks + [MANIFEST]


def day_state(cfg: dict, day: str, receipts: str, today: str) -> tuple[list[tuple[str, str, str]], list[str], int]:
    """Rules 1-6 for a real folder day: raises Stop(WAIT/REFUSED); returns manifest rows, other files, day bytes."""
    day_dir = os.path.join(cfg["src"], f"day={day}")
    if day >= today:
        raise Stop("WAIT", "today UTC or later: the day is not finished")
    rows, others = expected_files(day_dir, day)
    if cfg["need_union"]:
        name = f"{UNION_HEAD}{day}_{day}{UNION_TAIL}"
        if not os.path.isfile(os.path.join(cfg["union_dir"], name)):
            reason = f"waits for the union file {name} in union_dir"
            if union_waits(receipts, day, name) + 1 >= UNION_WAIT_RUNS:
                reason += f"; WAIT for the union {UNION_WAIT_RUNS} runs or more, tell LAYERS"
            raise Stop("WAIT", reason)
    have = list_day(day_dir)
    want = [r[0] for r in rows] + others
    missing = [w for w in want if w not in have]
    if missing:
        raise Stop("REFUSED", f"manifest file missing: {missing[0]}")
    unlisted = sorted(set(have) - set(want))
    if unlisted:
        raise Stop("REFUSED", f"file not in the manifest: {unlisted[0]}")
    held = held_open([os.path.join(day_dir, w) for w in want])
    if held:
        raise Stop("WAIT", held)
    total = sum(have[w] for w in want)
    room = free_gb(cfg["dest"]) - total / GB
    if room < cfg["min_free_gb_dest"]:
        raise Stop("REFUSED", f"dest free after the day {room:.3f} GB under min_free_gb_dest")
    return rows, others, total


# ---------- L4 movers ----------

def remove_tree(path: str) -> None:
    """Delete a folder this tool made (a .partial copy, a .moving day after its verified link), links not followed."""
    if os.path.islink(path) or os.path.isfile(path):
        os.unlink(path)
        return
    for root, dirs, files in os.walk(path, topdown=False):
        for name in files:
            os.unlink(os.path.join(root, name))
        for name in dirs:
            p = os.path.join(root, name)
            if os.path.islink(p):
                os.unlink(p)
            else:
                os.rmdir(p)
    os.rmdir(path)


def copy_file(src: str, dst: str, view: memoryview) -> tuple[str, int]:
    """One read of src in 8 MiB blocks that both hashes (sha256) and writes dst; returns (hex, bytes)."""
    h = hashlib.sha256()
    n = 0
    with open(src, "rb") as fi, open(dst, "xb") as fo:
        while True:
            k = fi.readinto(view)
            if not k:
                break
            h.update(view[:k])
            fo.write(view[:k])
            n += k
        fo.flush()
        os.fsync(fo.fileno())
    return h.hexdigest(), n


def hash_nocache(path: str, view: memoryview) -> tuple[str, int]:
    """sha256 and size of a file read with the cache off (F_NOCACHE), so the drive's bytes are what is hashed."""
    h = hashlib.sha256()
    n = 0
    with open(path, "rb", buffering=0) as fh:
        fcntl.fcntl(fh.fileno(), fcntl.F_NOCACHE, 1)
        while True:
            k = fh.readinto(view)
            if not k:
                break
            h.update(view[:k])
            n += k
    return h.hexdigest(), n


def copy_hash(src_dir: str, dst_dir: str, rows: list, others: list[str], view: memoryview) -> dict[str, tuple[str, int]]:
    """Copy every file of the day into dst_dir; REFUSED on a manifest sha16 that the source bytes do not match."""
    sha16 = {rel: s for rel, _h, s in rows}
    got = {}
    os.mkdir(dst_dir)
    for rel in [r[0] for r in rows] + others:
        os.makedirs(os.path.dirname(os.path.join(dst_dir, rel)), exist_ok=True)
        hexd, n = copy_file(os.path.join(src_dir, rel), os.path.join(dst_dir, rel), view)
        if rel in sha16 and hexd[:16] != sha16[rel]:
            raise Stop("REFUSED", f"sha16 mismatch on the source: {rel}")
        got[rel] = (hexd, n)
    return got


def verify_copy(dst_dir: str, got: dict[str, tuple[str, int]], rows: list, view: memoryview) -> int:
    """Same file list, same sizes, same bytes read back with the cache off; returns manifest rows whose sha16 match."""
    if set(list_day(dst_dir)) != set(got):
        raise Stop("REFUSED", "the copy's file list differs")
    sha16 = {rel: s for rel, _h, s in rows}
    checked = 0
    for rel, (hexd, n) in got.items():
        again, m = hash_nocache(os.path.join(dst_dir, rel), view)
        if again != hexd or m != n:
            raise Stop("REFUSED", f"the copy fails verification: {rel}")
        checked += rel in sha16 and again[:16] == sha16[rel]
    return checked


def read_bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()


def free_mac(src_day: str, dest_day: str, moving: str) -> None:
    """Rename the src day aside, link the old path to dest, compare MANIFEST.tsv read through the link, then delete the
    aside copy; any failure before the delete puts the src day back."""
    os.rename(src_day, moving)
    try:
        os.symlink(dest_day, src_day)
        if read_bytes(os.path.join(src_day, MANIFEST)) != read_bytes(os.path.join(moving, MANIFEST)):
            raise Stop("REFUSED", "MANIFEST.tsv read through the link differs")
    except (OSError, Stop):
        if os.path.islink(src_day):
            os.unlink(src_day)
        os.rename(moving, src_day)
        raise
    remove_tree(moving)


def link_ok(src_day: str, dest_day: str) -> bool:
    return os.path.islink(src_day) and os.readlink(src_day) == dest_day and os.path.isdir(dest_day) \
        and not os.path.islink(dest_day) and os.path.isfile(os.path.join(dest_day, MANIFEST))


def recover(cfg: dict, day: str) -> None:
    """Finish or undo a move a crash left: a .moving day beside a working link is deleted, beside no link it goes back;
    a .partial copy is deleted; a dest copy beside a real src day is deleted (the src day is whole and moves again)."""
    src_day = os.path.join(cfg["src"], f"day={day}")
    moving = os.path.join(cfg["src"], f".day={day}.moving")
    dest_day = os.path.join(cfg["dest"], f"day={day}")
    partial = dest_day + ".partial"
    if os.path.isdir(moving) and not os.path.islink(moving):
        if link_ok(src_day, dest_day) and \
                read_bytes(os.path.join(src_day, MANIFEST)) == read_bytes(os.path.join(moving, MANIFEST)):
            remove_tree(moving)
        elif not os.path.lexists(src_day) or os.path.islink(src_day):
            if os.path.islink(src_day):
                os.unlink(src_day)
            os.rename(moving, src_day)
    if os.path.lexists(partial):
        remove_tree(partial)
    if os.path.isdir(src_day) and not os.path.islink(src_day) and os.path.isdir(dest_day) \
            and not os.path.islink(dest_day):
        remove_tree(dest_day)


def skipped_ok(dest_day: str, day: str, verify: bool, view: memoryview) -> None:
    """A day already moved: dest holds every listed file (and, with --verify, every sha16 matches), else REFUSED."""
    rows, others = expected_files(dest_day, day)
    have = list_day(dest_day)
    if set(have) != {r[0] for r in rows} | set(others):
        raise Stop("REFUSED", "src is the link but dest/day does not verify (file list)")
    if verify:
        for rel, _h, sha in rows:
            if hash_nocache(os.path.join(dest_day, rel), view)[0][:16] != sha:
                raise Stop("REFUSED", f"src is the link but dest/day does not verify ({rel})")


def move_day(cfg: dict, day: str, args: argparse.Namespace, today: str, view: memoryview) -> dict:
    """One day of a move run: its receipt row (without the free-space columns)."""
    src_day = os.path.join(cfg["src"], f"day={day}")
    dest_day = os.path.join(cfg["dest"], f"day={day}")
    if not is_day(cfg["src"], day):
        raise Stop("REFUSED", NOT_A_DAY)
    if not args.dry:
        recover(cfg, day)
    if os.path.islink(src_day):
        if os.readlink(src_day) != dest_day:
            raise Stop("REFUSED", f"{NOT_A_DAY}: day={day} is a link not to dest")
        skipped_ok(dest_day, day, args.verify, view)
        return row(day, "SKIPPED")
    if not os.path.isdir(src_day):
        raise Stop("REFUSED", NOT_A_DAY)
    rows, others, total = day_state(cfg, day, args.receipts, today)
    if args.dry:
        return row(day, "MOVED")
    partial = dest_day + ".partial"
    try:
        got = copy_hash(src_day, partial, rows, others, view)
        checked = verify_copy(partial, got, rows, view)
        os.replace(partial, dest_day)
    except (OSError, Stop):
        if os.path.lexists(partial):
            remove_tree(partial)
        raise
    try:
        free_mac(src_day, dest_day, os.path.join(cfg["src"], f".day={day}.moving"))
    except (OSError, Stop):
        if os.path.isdir(src_day) and not os.path.islink(src_day):
            remove_tree(dest_day)
        raise
    return row(day, "MOVED", files=len(got), size=total, sha=checked, freed=total)


def restore_day(cfg: dict, day: str, view: memoryview) -> dict:
    """Put a real, verified folder back at src/day=D from dest/day=D, replacing the link."""
    src_day = os.path.join(cfg["src"], f"day={day}")
    dest_day = os.path.join(cfg["dest"], f"day={day}")
    if len(day) != 8 or not day.isdigit() or not os.path.lexists(src_day):
        raise Stop("REFUSED", NOT_A_DAY)
    if not link_ok(src_day, dest_day):
        raise Stop("REFUSED", "src/day is not the link to a dest/day folder")
    rows, others = expected_files(dest_day, day)
    back = os.path.join(cfg["src"], f".day={day}.restoring")
    if os.path.lexists(back):
        remove_tree(back)
    try:
        got = copy_hash(dest_day, back, rows, others, view)
        checked = verify_copy(back, got, rows, view)
        os.unlink(src_day)
    except (OSError, Stop):
        if os.path.lexists(back):
            remove_tree(back)
        raise
    try:
        os.rename(back, src_day)
    except OSError:
        os.symlink(dest_day, src_day)
        remove_tree(back)
        raise
    return row(day, "RESTORED", files=len(got), size=sum(n for _h, n in got.values()), sha=checked)


# ---------- L4 writers ----------

def row(day: str, result: str, reason: str = "", files: int = 0, size: int = 0, sha: int = 0, freed: int = 0) -> dict:
    return {"day": day, "result": result, "reason": reason, "files": files, "bytes": size, "sha_checked": sha,
            "freed_bytes": freed}


def write_feedmove(receipts: str, rows: list[dict], stamp: str) -> str:
    path = os.path.join(receipts, f"FEEDMOVE_{stamp}.parquet")
    table = pa.Table.from_pylist(rows, schema=COLUMNS)
    pq.write_table(table, path)
    return path


def sha16_of(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def find_receipt_tool() -> str:
    """The lab's receipt tool, searched in the folders above this code and above the working folder."""
    starts = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
    for start in starts:
        d = start
        while True:
            for layout in LAB_LAYOUTS:
                p = os.path.join(d, *layout, *RECEIPT_PARTS)
                if os.path.isfile(p):
                    return p
            up = os.path.dirname(d)
            if up == d:
                break
            d = up
    return ""


def run_receipt(args: argparse.Namespace, rows: list[dict], started: datetime.datetime, run_s: float) -> str:
    """One lab receipt through the receipt tool run as its own command; returns '' or what went wrong."""
    tool = find_receipt_tool()
    if not tool:
        return "receipt tool not found"
    n_fail = sum(r["result"] == "REFUSED" for r in rows)
    at = started.replace(microsecond=0)
    draft = {"tool": CHECK, "tool_fp": sha16_of(os.path.abspath(__file__)), "check": CHECK,
             "input_fp": sha16_of(args.settings), "pass_line": PASS_LINE, "pass_line_utc": at, "started_utc": at,
             "result": "FAIL" if n_fail else "PASS", "n_cases": len(rows), "n_pass": len(rows) - n_fail,
             "n_fail": n_fail, "run_s": run_s}
    path = os.path.join(args.receipts, f".feedmove_draft_{os.getpid()}.part")
    pq.write_table(pa.Table.from_pylist([draft], schema=DRAFT_SCHEMA), path)
    try:
        r = subprocess.run([sys.executable, "-B", tool, path, args.receipts], capture_output=True, text=True,
                           check=False, timeout=120)
    finally:
        os.unlink(path)
    return "" if r.returncode == 0 else f"receipt tool exit {r.returncode}: {r.stderr.strip()[-200:]}"


# ---------- L5 main ----------

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="feed_day_move")
    sub = p.add_subparsers(dest="cmd", required=True)
    mv = sub.add_parser("move")
    rs = sub.add_parser("restore")
    for s in (mv, rs):
        s.add_argument("--settings", required=True)
        s.add_argument("--receipts", required=True)
    which = mv.add_mutually_exclusive_group(required=True)
    which.add_argument("--day", action="append")
    which.add_argument("--auto", action="store_true")
    mv.add_argument("--dry", action="store_true")
    mv.add_argument("--verify", action="store_true")
    rs.add_argument("--day", action="append", required=True)
    return p.parse_args()


def auto_days(src: str) -> list[str]:
    """Every real folder day=YYYYMMDD under src (links are moved days), oldest first."""
    out = []
    for name in os.listdir(src):
        p = os.path.join(src, name)
        if name.startswith("day=") and len(name) == 12 and name[4:].isdigit() and os.path.isdir(p) \
                and not os.path.islink(p):
            out.append(name[4:])
    return sorted(out)


def one_day(cfg: dict, args: argparse.Namespace, day: str, today: str, view: memoryview) -> dict:
    try:
        if args.cmd == "restore":
            r = restore_day(cfg, day, view)
        else:
            r = move_day(cfg, day, args, today, view)
    except Stop as s:
        r = row(day, s.result, s.reason)
    except OSError as exc:
        r = row(day, "REFUSED", f"stopped inside the move, src day kept whole: {exc}")
    r["mac_free_gb_after"] = free_gb(cfg["src"])
    r["dest_free_gb_after"] = free_gb(cfg["dest"])
    return r


def main() -> None:
    args = parse_args()
    try:
        cfg = load_settings(args.settings)
    except BadSettings as exc:
        print(f"feed_day_move: {exc}", file=sys.stderr)
        sys.exit(2)
    if not os.path.isdir(args.receipts):
        print("feed_day_move: the receipts folder does not exist", file=sys.stderr)
        sys.exit(2)
    started = datetime.datetime.now(datetime.timezone.utc)
    today = started.strftime("%Y%m%d")
    view = memoryview(bytearray(BLOCK))
    days = auto_days(cfg["src"]) if args.cmd == "move" and args.auto else args.day
    rows = [one_day(cfg, args, d, today, view) for d in days]
    path = write_feedmove(args.receipts, rows, started.strftime("%Y%m%dT%H%M%SZ"))
    run_s = (datetime.datetime.now(datetime.timezone.utc) - started).total_seconds()
    fault = run_receipt(args, rows, started, run_s)
    if fault:
        print(f"feed_day_move: lab receipt not written: {fault}", file=sys.stderr)
    counts = {}
    for r in rows:
        counts[r["result"]] = counts.get(r["result"], 0) + 1
        print(f"day {r['day']}: {r['result']} {r['reason']}".rstrip())
    said = ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "no day"
    print(f"feed_day_move {args.cmd}{' (dry)' if getattr(args, 'dry', False) else ''}: {len(rows)} days: {said}; "
          f"receipt {os.path.basename(path)}")
    sys.exit(1 if counts.get("REFUSED") else 0)


if __name__ == "__main__":
    main()
