"""openlog_pack (OPENLOG_PACK_V1_2): pack each finished UTC hour of the guard's open log into one parquet and one
verified tar.zst; an hour may hold 13-column .parquet files, old 11-column .parquet files (packed with run_id and guard
null), .parquet files pyarrow cannot open (set aside: kept only in the tar, named in the ledger) and hourly .jsonl files.

One command (answers.toml):
    openlog_pack.py pack --hour HOUR --settings SETTINGS [--now YYYYMMDDTHHMMSSZ]
HOUR is YYYYMMDDTHH or all. SETTINGS is a KEY=VALUE text file with LOG_DIR, PACK_DIR, TAR_DIR and MIN_AGE_H.

Layers (calls go down only):
    L1 settings  read_settings
    L2 readers   list_hours, read_hour_files, rows_of, widen_old, rows_of_jsonl, value_fits, same_types, to_schema,
                 read_ledger
    L3 compute   hour_of, rows_field, due_hours, read_tar_members, verify_hour
    L4 writers   write_tar, write_pack, move_aside, append_ledger, remove_quiet
    L5 entry     parse_args, check_call, ledger_row, pack_hour, main
Outputs: PACK_DIR/day=YYYYMMDD/hour=HH.parquet, TAR_DIR/OPENLOG_V9_YYYYMMDDTHH.tar.zst, PACK_DIR/PACK_LEDGER.parquet.
Exit 0 when every hour is PACKED or WAIT, 1 on any FAIL, 2 on REFUSED, a bad call or bad settings.
"""
import argparse
import hashlib
import io
import json
import os
import re
import sys
import tarfile
import time
from datetime import datetime, timedelta, timezone
from typing import IO, Callable, Iterator, cast

import pyarrow as pa
import pyarrow.parquet as pq
import zstandard

LOG_NAME = "OPENLOG_V9"  # the only folder this tool packs (the ask: Not its job)
SETTING_KEYS = ("LOG_DIR", "PACK_DIR", "TAR_DIR", "MIN_AGE_H")
OLD_COLS = ["utc", "program", "program_sha16", "pid", "file", "coin", "day", "allowed", "refused", "reason", "via"]
NEW_COLS = ["run_id", "guard"]  # absent from the guard's older edition (ASK.md Job point 1)
GUARD_COLS = OLD_COLS + NEW_COLS
GUARD_KEYS = frozenset(GUARD_COLS)
OLD_KEYS = frozenset(OLD_COLS)
# the guard's parquet types (answers.toml input): pid int64, allowed and refused bool, every other column text
JSONL_SCHEMA = pa.schema([(c, pa.int64() if c == "pid" else pa.bool_() if c in ("allowed", "refused") else pa.string())
                          for c in GUARD_COLS])
ASIDE_REASON = "unreadable parquet"  # ruling 1 decision 3
RX_HOUR = re.compile(r"_(\d{8}T\d{2})\d{4}Z_")
RX_HOUR_JSONL = re.compile(r"_(\d{8}T\d{2})_(\d+)\.jsonl$")  # openlog_pack_jsonl ruling 1 decision 1
RX_ASKED_HOUR = re.compile(r"^\d{8}T\d{2}$")
HOUR_FMT = "%Y%m%dT%H"
NOW_FMT = "%Y%m%dT%H%M%SZ"
AT_FMT = "%Y-%m-%dT%H:%M:%SZ"
LEDGER_NAME = "PACK_LEDGER.parquet"
CONCAT_BATCH = 8192
ZSTD_LEVEL = 3
LIST_COLS = ("aside_files", "aside_reasons", "aside_members")
LEDGER_SCHEMA = pa.schema([
    ("hour", pa.string()), ("n_files", pa.int64()), ("n_rows", pa.int64()), ("bytes_in", pa.int64()),
    ("pack_bytes", pa.int64()), ("tar_bytes", pa.int64()), ("tar_listing_equal", pa.bool_()),
    ("rows_equal", pa.bool_()), ("sha_equal", pa.bool_()), ("moved", pa.bool_()), ("status", pa.string()),
    ("at_utc", pa.string()), ("reason", pa.string())] + [(c, pa.list_(pa.string())) for c in LIST_COLS])
READ_ERRORS = (pa.ArrowException, OSError, ValueError, EOFError)


class Refused(Exception):
    """a bad call, bad settings or a folder that is not OPENLOG_V9: exit 2."""


class HourFail(Exception):
    """an hour that cannot be packed (other column set, bad jsonl line, a check differs): FAIL, nothing moved."""


# ---------------------------------------------------------------- L1 settings
def read_settings(path: str) -> dict[str, str]:
    """settings file (KEY=VALUE text, # comments) -> {LOG_DIR, PACK_DIR, TAR_DIR, MIN_AGE_H}.
    Refuses a missing file, a line without '=', an unknown or missing key, or a MIN_AGE_H that is not a number >= 0."""
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as e:
        raise Refused("settings file not readable: %s (%s)" % (path, e)) from e
    got: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise Refused("settings line is not KEY=VALUE: %r" % line)
        key, value = line.split("=", 1)
        key = key.strip()
        if key not in SETTING_KEYS:
            raise Refused("unknown settings key %r (allowed: %s)" % (key, ", ".join(SETTING_KEYS)))
        got[key] = value.strip()
    missing = [k for k in SETTING_KEYS if not got.get(k)]
    if missing:
        raise Refused("settings miss %s" % ", ".join(missing))
    try:
        age = float(got["MIN_AGE_H"])
    except ValueError as e:
        raise Refused("MIN_AGE_H is not a number: %r" % got["MIN_AGE_H"]) from e
    if age < 0:
        raise Refused("MIN_AGE_H is below 0: %r" % got["MIN_AGE_H"])
    return got


# ---------------------------------------------------------------- L3 compute (pure)
def hour_of(name: str) -> str | None:
    """file base name -> YYYYMMDDTHH: of the second stamp of a .parquet name, of the hour in a
    PROGRAM_YYYYMMDDTHH_PID.jsonl name; None for any other name."""
    if name.endswith(".parquet"):
        m = RX_HOUR.search(name)
    elif name.endswith(".jsonl"):
        m = RX_HOUR_JSONL.search(name)
    else:
        return None
    return m.group(1) if m else None


def rows_field(name: str, data: bytes, aside: bool = False) -> int:
    """the expected rows of a file: 0 for a set-aside file, the ROWS field of PROGRAM_STAMP_PID_NS_ROWS.parquet (-1 when
    not a whole number), or the line count of a .jsonl file (the final newline ends the last line)."""
    if aside:
        return 0
    if name.endswith(".jsonl"):
        if not data:
            return 0
        return data.count(b"\n") + (0 if data.endswith(b"\n") else 1)
    tail = name[:-len(".parquet")].rsplit("_", 1)[-1]
    return int(tail) if tail.isdigit() else -1


def due_hours(hours: list[str], now: datetime, min_age_h: float) -> dict[str, bool]:
    """hours (YYYYMMDDTHH) -> {hour: due}; due when now >= hour start + 1 h + MIN_AGE_H (age from the hour's end)."""
    out: dict[str, bool] = {}
    for h in hours:
        start = datetime.strptime(h, HOUR_FMT).replace(tzinfo=timezone.utc)
        out[h] = now >= start + timedelta(hours=1.0 + min_age_h)
    return out


# ---------------------------------------------------------------- L2 readers
def list_hours(log_dir: str) -> dict[str, list[str]]:
    """LOG_DIR listed once with os.scandir -> {hour: [base names of both kinds sorted]}; names without an hour are
    left out."""
    groups: dict[str, list[str]] = {}
    with os.scandir(log_dir) as it:
        for e in it:
            h = hour_of(e.name)
            if h is not None:
                groups.setdefault(h, []).append(e.name)
    for names in groups.values():
        names.sort()
    return groups


def read_hour_files(log_dir: str, names: list[str]) -> Iterator[tuple[str, bytes, int]]:
    """each file of the hour read once as bytes, in name order -> (name, bytes, mtime seconds). Unreadable: HourFail."""
    for name in names:
        try:
            with open(os.path.join(log_dir, name), "rb") as fh:
                mtime = int(os.fstat(fh.fileno()).st_mtime)
                data = fh.read()
        except OSError as e:
            raise HourFail("file not readable: %s (%s)" % (name, e)) from e
        yield name, data, mtime


def rows_of(name: str, data: bytes) -> pa.Table | None:
    """the parquet rows of one file, from its bytes -> table of the 13 guard columns as stored (an 11-column file widened
    by widen_old), or None when pyarrow cannot open the bytes as parquet (set aside, ruling 1 decision 2). A readable
    file of any other column set is HourFail (ruling 1 decision 1)."""
    try:
        pf = pq.ParquetFile(pa.BufferReader(data))
        names = set(pf.schema_arrow.names)
    except READ_ERRORS:
        return None
    if names not in (GUARD_KEYS, OLD_KEYS):
        raise HourFail("file columns are neither the 13 guard columns nor the 11 old ones: %s %r"
                       % (name, sorted(names)))
    try:
        table = pf.read()
    except READ_ERRORS:
        return None
    table = table.replace_schema_metadata(None)
    if names == OLD_KEYS:
        return widen_old(table.select(OLD_COLS))
    return table.select(GUARD_COLS)


def widen_old(table: pa.Table) -> pa.Table:
    """an 11-column table -> the 13 guard columns, run_id and guard appended as null text (never guessed)."""
    for c in NEW_COLS:
        table = table.append_column(c, pa.nulls(table.num_rows, pa.string()))
    return table


def rows_of_jsonl(name: str, data: bytes) -> pa.Table:
    """the lines of one .jsonl file, from its bytes -> table of the 13 guard columns in JSONL_SCHEMA, one row per line
    in line order. The empty piece after the final newline is not a line. Any line that is not UTF-8 JSON, not an
    object, not exactly the 13 keys, or holds a value that does not fit its type is HourFail naming the file and line."""
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    cols: dict[str, list[object]] = {c: [] for c in GUARD_COLS}
    for i, raw in enumerate(lines, start=1):
        try:
            obj = json.loads(raw.decode("utf-8"))
        except ValueError as e:
            raise HourFail("jsonl line %d is not JSON: %s (%s)" % (i, name, e)) from e
        if not isinstance(obj, dict):
            raise HourFail("jsonl line %d is not a JSON object: %s" % (i, name))
        keys = set(cast(dict[str, object], obj))
        if keys != GUARD_KEYS:
            raise HourFail("jsonl line %d keys differ from the 13 guard keys: %s (missing %s, extra %s)"
                           % (i, name, sorted(GUARD_KEYS - keys), sorted(keys - GUARD_KEYS)))
        for c in GUARD_COLS:
            v = obj[c]
            want = JSONL_SCHEMA.field(c).type
            if v is not None and not value_fits(v, want):
                raise HourFail("jsonl line %d value of %s does not fit %s: %s" % (i, c, want, name))
            cols[c].append(v)
    try:
        return pa.table({c: pa.array(cols[c], JSONL_SCHEMA.field(c).type) for c in GUARD_COLS}, schema=JSONL_SCHEMA)
    except (pa.ArrowException, ValueError, TypeError, OverflowError) as e:
        raise HourFail("jsonl values do not fit the guard types: %s (%s)" % (name, e)) from e


def value_fits(v: object, want: pa.DataType) -> bool:
    """a JSON value fits its guard type: an integer (never true/false) for int64, true/false for bool, text for text."""
    if want == pa.int64():
        return isinstance(v, int) and not isinstance(v, bool)
    if want == pa.bool_():
        return isinstance(v, bool)
    return isinstance(v, str)


def same_types(name: str, table: pa.Table, first_schema: list[pa.Schema]) -> pa.Table:
    """keep every file of an hour in the types of its first parquet file by name (the real log mixes string and
    large_string for the same text column). Only a cast between string and large_string is made, which keeps every
    value as stored; any other type difference is HourFail. first_schema holds the first parquet's schema once set."""
    if not first_schema:
        first_schema.append(table.schema)
        return table
    want = first_schema[0]
    if table.schema.equals(want):
        return table
    for got_f, want_f in zip(table.schema, want, strict=True):
        if got_f.type == want_f.type:
            continue
        texts = (pa.string(), pa.large_string())
        if got_f.type not in texts or want_f.type not in texts:
            raise HourFail("file column %s is %s, the hour's first file has %s: %s"
                           % (got_f.name, got_f.type, want_f.type, name))
    return table.cast(want)


def to_schema(name: str, table: pa.Table, want: pa.Schema) -> pa.Table:
    """a table (jsonl rows, or the pieces held before the hour's first parquet) cast to the first parquet's types, so
    jsonl rows sit in the types as stored in the parquet files (answers.toml input); a value that cannot: HourFail."""
    if table.schema.equals(want):
        return table
    try:
        return table.cast(want)
    except (pa.ArrowException, ValueError, TypeError) as e:
        raise HourFail("rows of %s do not fit the stored parquet types (%s)" % (name, e)) from e


def read_ledger(pack_dir: str) -> pa.Table:
    """PACK_DIR/PACK_LEDGER.parquet -> table in LEDGER_SCHEMA, empty when there is none yet; an older ledger without
    reason or the aside columns is read with those columns null."""
    path = os.path.join(pack_dir, LEDGER_NAME)
    if not os.path.isfile(path):
        return LEDGER_SCHEMA.empty_table()
    table = pq.ParquetFile(path).read()
    cols = []
    for f in LEDGER_SCHEMA:
        if f.name in table.column_names:
            cols.append(table.column(f.name).cast(f.type))
        else:
            cols.append(pa.nulls(table.num_rows, f.type))
    return pa.Table.from_arrays(cols, schema=LEDGER_SCHEMA)


# ---------------------------------------------------------------- L4 writers
def write_tar(tar_tmp: str, files: Iterator[tuple[str, bytes, int]],
              on_file: Callable[[str, bytes], None]) -> None:
    """stream every (name, bytes, mtime) into a zstd tar at tar_tmp, members named by base name, byte for byte;
    on_file(name, bytes) is called for each file so its rows and sha256 come from the same bytes (read once)."""
    cctx = zstandard.ZstdCompressor(level=ZSTD_LEVEL)
    with open(tar_tmp, "wb") as fh:
        with cctx.stream_writer(fh, closefd=False) as zw:
            with tarfile.open(fileobj=cast(IO[bytes], zw), mode="w|", format=tarfile.PAX_FORMAT) as tf:
                for name, data, mtime in files:
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    info.mtime = mtime
                    info.mode = 0o644
                    tf.addfile(info, io.BytesIO(data))
                    on_file(name, data)


def write_pack(table: pa.Table, pack_tmp: str) -> None:
    """the hour's table -> parquet zstd at pack_tmp (renamed by the caller after verify)."""
    pq.write_table(table, pack_tmp, compression="zstd")


def move_aside(log_dir: str, names: list[str]) -> None:
    """remove the hour's originals (set-aside ones too) from LOG_DIR; called only after the verified tar holds them."""
    for name in names:
        os.unlink(os.path.join(log_dir, name))


def append_ledger(pack_dir: str, rows: list[dict[str, object]]) -> None:
    """add rows to PACK_DIR/PACK_LEDGER.parquet (an older ledger rewritten in the new schema), as .tmp then renamed."""
    old = read_ledger(pack_dir)
    new = pa.Table.from_pylist(rows, schema=LEDGER_SCHEMA)
    path = os.path.join(pack_dir, LEDGER_NAME)
    tmp = path + ".tmp"
    pq.write_table(pa.concat_tables([old, new]), tmp, compression="zstd")
    os.replace(tmp, path)


def remove_quiet(paths: list[str]) -> None:
    """remove the given .tmp files if present, and an empty day folder left by them."""
    for p in paths:
        if os.path.exists(p):
            os.unlink(p)
        d = os.path.dirname(p)
        if os.path.basename(d).startswith("day=") and os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)


# ---------------------------------------------------------------- L3 compute (from disk)
def read_tar_members(tar_path: str) -> list[tuple[str, int, str]]:
    """the tar.zst re-read from disk -> [(member name, size, sha256 hex)] in tar order."""
    out: list[tuple[str, int, str]] = []
    with open(tar_path, "rb") as fh:
        reader = zstandard.ZstdDecompressor().stream_reader(fh)
        with tarfile.open(fileobj=cast(IO[bytes], reader), mode="r|") as tf:
            for m in tf:
                got = tf.extractfile(m) if m.isfile() else None
                data = got.read() if got is not None else b""
                out.append((m.name, m.size, hashlib.sha256(data).hexdigest()))
    return out


def verify_hour(pack_tmp: str, tar_tmp: str, files: list[tuple[str, int, str, int, int, bool]]) -> dict[str, bool]:
    """pack and tar re-read from disk against what was read; files are (name, size, sha256, rows read, expected rows,
    set aside). -> rows_equal (pack rows = sum of expected rows = rows read, src_file = the files not set aside),
    tar_listing_equal (tar names and sizes = every file, in order), sha_equal (pack src_sha256 of the packed files and
    every tar member's sha256, set-aside ones included, = the bytes read)."""
    pf = pq.ParquetFile(pack_tmp)
    n_pack = pf.metadata.num_rows
    src = pf.read(columns=["src_file", "src_sha256"])
    src_files = src.column("src_file").to_pylist()
    src_shas = src.column("src_sha256").to_pylist()
    good = [f for f in files if not f[5]]
    read_rows = sum(f[3] for f in files)
    field_rows = sum(f[4] for f in files)
    rows_equal = (n_pack == read_rows == field_rows and all(f[3] == f[4] for f in files)
                  and len(set(src_files)) == len(good) and set(src_files) == {f[0] for f in good})
    pack_sha = dict(zip(src_files, src_shas, strict=True))
    members = read_tar_members(tar_tmp)
    all_sha = {f[0]: f[2] for f in files}
    tar_listing_equal = [(m[0], m[1]) for m in members] == [(f[0], f[1]) for f in files]
    sha_equal = (pack_sha == {f[0]: f[2] for f in good}
                 and len(members) == len(files) and all(all_sha.get(m[0]) == m[2] for m in members))
    return {"rows_equal": rows_equal, "tar_listing_equal": tar_listing_equal, "sha_equal": sha_equal}


# ---------------------------------------------------------------- L5 one hour
def ledger_row(hour: str, status: str, **vals: object) -> dict[str, object]:
    """one ledger row: counts 0, flags false, reason empty and aside lists empty unless given; at_utc is the UTC clock
    now."""
    row: dict[str, object] = {"hour": hour, "n_files": 0, "n_rows": 0, "bytes_in": 0, "pack_bytes": 0, "tar_bytes": 0,
                              "tar_listing_equal": False, "rows_equal": False, "sha_equal": False, "moved": False,
                              "status": status, "at_utc": datetime.now(timezone.utc).strftime(AT_FMT), "reason": "",
                              "aside_files": [], "aside_reasons": [], "aside_members": []}
    row.update(vals)
    return row


def pack_hour(cfg: dict[str, str], hour: str, names: list[str]) -> dict[str, object]:
    """pack one due hour: tar and rows from one read of each file (an unreadable .parquet set aside: tar only), pack
    written, both verified from disk, then the originals removed -> its ledger row (PACKED or FAIL). On FAIL the .tmp
    files are removed and nothing moves."""
    log_dir, pack_dir, tar_dir = cfg["LOG_DIR"], cfg["PACK_DIR"], cfg["TAR_DIR"]
    day_dir = os.path.join(pack_dir, "day=%s" % hour[:8])
    pack_path = os.path.join(day_dir, "hour=%s.parquet" % hour[9:11])
    tar_path = os.path.join(tar_dir, "%s_%s.tar.zst" % (LOG_NAME, hour))
    pack_tmp, tar_tmp = pack_path + ".tmp", tar_path + ".tmp"
    if not names:
        reason = "no file of this hour in LOG_DIR"
        print("FAIL %s: %s" % (hour, reason), file=sys.stderr)
        return ledger_row(hour, "FAIL", reason=reason)
    files: list[tuple[str, int, str, int, int, bool]] = []
    pieces: list[pa.Table] = []
    chunks: list[pa.Table] = []
    src_file: list[str] = []
    src_bytes: list[int] = []
    src_sha: list[str] = []
    first_schema: list[pa.Schema] = []

    def on_file(name: str, data: bytes) -> None:
        sha = hashlib.sha256(data).hexdigest()
        if name.endswith(".jsonl"):
            table = rows_of_jsonl(name, data)
            if first_schema:
                table = to_schema(name, table, first_schema[0])
        else:
            got = rows_of(name, data)
            if got is None:
                files.append((name, len(data), sha, 0, rows_field(name, data, aside=True), True))
                return
            had = bool(first_schema)
            table = same_types(name, got, first_schema)
            if not had:
                # jsonl rows read before the hour's first parquet take its stored types too
                pieces[:] = [to_schema(name, t, first_schema[0]) for t in pieces]
                chunks[:] = [to_schema(name, t, first_schema[0]) for t in chunks]
        k = table.num_rows
        files.append((name, len(data), sha, k, rows_field(name, data), False))
        pieces.append(table)
        src_file.extend([name] * k)
        src_bytes.extend([len(data)] * k)
        src_sha.extend([sha] * k)
        if len(pieces) >= CONCAT_BATCH:
            chunks.append(pa.concat_tables(pieces, promote_options="default").combine_chunks())
            pieces.clear()

    def counts() -> dict[str, object]:
        aside = [f[0] for f in files if f[5]]
        return {"n_files": len(files), "n_rows": sum(f[3] for f in files), "bytes_in": sum(f[1] for f in files),
                "aside_files": aside, "aside_reasons": [ASIDE_REASON] * len(aside), "aside_members": aside}

    try:
        os.makedirs(day_dir, exist_ok=True)
        write_tar(tar_tmp, read_hour_files(log_dir, names), on_file)
        if pieces:
            chunks.append(pa.concat_tables(pieces, promote_options="default").combine_chunks())
            pieces.clear()
        if not chunks:
            raise HourFail("no readable file in this hour: every file is an unreadable parquet")
        table = pa.concat_tables(chunks, promote_options="default")
        table = table.append_column("src_file", pa.array(src_file, pa.string()))
        table = table.append_column("src_bytes", pa.array(src_bytes, pa.int64()))
        table = table.append_column("src_sha256", pa.array(src_sha, pa.string()))
        write_pack(table, pack_tmp)
        flags = verify_hour(pack_tmp, tar_tmp, files)
    except (HourFail, OSError, pa.ArrowException, ValueError, tarfile.TarError, zstandard.ZstdError) as e:
        remove_quiet([pack_tmp, tar_tmp])
        print("FAIL %s: %s" % (hour, e), file=sys.stderr)
        return ledger_row(hour, "FAIL", **counts(), reason=str(e))
    if not all(flags.values()):
        remove_quiet([pack_tmp, tar_tmp])
        reason = "check differs: %s" % ", ".join(k for k, v in flags.items() if not v)
        print("FAIL %s: %s" % (hour, reason), file=sys.stderr)
        return ledger_row(hour, "FAIL", **counts(), **flags, reason=reason)
    os.replace(pack_tmp, pack_path)
    os.replace(tar_tmp, tar_path)
    sizes = {"pack_bytes": os.path.getsize(pack_path), "tar_bytes": os.path.getsize(tar_path)}
    try:
        move_aside(log_dir, names)
    except OSError as e:
        reason = "originals not all removed after a verified pack: %s" % e
        print("FAIL %s: %s" % (hour, reason), file=sys.stderr)
        return ledger_row(hour, "FAIL", **counts(), **sizes, **flags, reason=reason)
    return ledger_row(hour, "PACKED", **counts(), **sizes, **flags, moved=True)


# ---------------------------------------------------------------- L5 entry
def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """the one command: pack --hour HOUR --settings SETTINGS [--now YYYYMMDDTHHMMSSZ]; argparse exits 2 on a bad call."""
    ap = argparse.ArgumentParser(prog="openlog_pack", description="pack finished hours of OPENLOG_V9")
    ap.add_argument("command", choices=["pack"])
    ap.add_argument("--hour", required=True, help="YYYYMMDDTHH or all")
    ap.add_argument("--settings", required=True, help="KEY=VALUE settings file")
    ap.add_argument("--now", default=None, help="YYYYMMDDTHHMMSSZ, for tests only")
    return ap.parse_args(argv)


def check_call(cfg: dict[str, str], hour: str, now_text: str | None) -> datetime:
    """refuse a bad HOUR, a bad --now or a LOG_DIR that is not an OPENLOG_V9 folder -> the run clock."""
    log_dir = cfg["LOG_DIR"]
    if os.path.basename(os.path.normpath(log_dir)) != LOG_NAME:
        raise Refused("only %s is packed; LOG_DIR is %s" % (LOG_NAME, log_dir))
    if not os.path.isdir(log_dir):
        raise Refused("LOG_DIR is not a folder: %s" % log_dir)
    if hour != "all":
        if not RX_ASKED_HOUR.match(hour):
            raise Refused("HOUR must be YYYYMMDDTHH or all, got %r" % hour)
        try:
            datetime.strptime(hour, HOUR_FMT)
        except ValueError as e:
            raise Refused("HOUR is not a real UTC hour: %r" % hour) from e
    if now_text is None:
        return datetime.now(timezone.utc)
    try:
        return datetime.strptime(now_text, NOW_FMT).replace(tzinfo=timezone.utc)
    except ValueError as e:
        raise Refused("--now must be YYYYMMDDTHHMMSSZ, got %r" % now_text) from e


def main(argv: list[str] | None = None) -> int:
    """run the one command -> exit 0 (all PACKED or WAIT), 1 (any FAIL), 2 (REFUSED, bad call or settings)."""
    t0 = time.perf_counter()
    args = parse_args(argv)
    try:
        cfg = read_settings(args.settings)
    except Refused as e:
        print("REFUSED: %s" % e)
        return 2
    os.makedirs(cfg["PACK_DIR"], exist_ok=True)
    try:
        now = check_call(cfg, args.hour, args.now)
    except Refused as e:
        append_ledger(cfg["PACK_DIR"], [ledger_row(args.hour, "REFUSED", reason=str(e))])
        print("REFUSED: %s" % e)
        return 2
    os.makedirs(cfg["TAR_DIR"], exist_ok=True)
    ledger = read_ledger(cfg["PACK_DIR"])
    packed = {h for h, s in zip(ledger.column("hour").to_pylist(), ledger.column("status").to_pylist(),
                                         strict=True)
              if s == "PACKED"}
    groups = list_hours(cfg["LOG_DIR"])
    hours = sorted(groups) if args.hour == "all" else [args.hour]
    todo = [h for h in hours if h not in packed]
    due = due_hours(todo, now, float(cfg["MIN_AGE_H"]))
    seen = {"PACKED": 0, "WAIT": 0, "FAIL": 0}
    for h in todo:
        names = groups.get(h, [])
        row = pack_hour(cfg, h, names) if due[h] else ledger_row(h, "WAIT", n_files=len(names))
        append_ledger(cfg["PACK_DIR"], [row])
        seen[str(row["status"])] += 1
    print("openlog_pack: PACKED %d, WAIT %d, FAIL %d, skipped already PACKED %d, in %.1f s; ledger %s"
          % (seen["PACKED"], seen["WAIT"], seen["FAIL"], len(hours) - len(todo), time.perf_counter() - t0,
             os.path.join(cfg["PACK_DIR"], LEDGER_NAME)))
    return 1 if seen["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
