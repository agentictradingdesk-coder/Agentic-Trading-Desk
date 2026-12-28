"""T2 tests of openlog_pack_v1_2 (OPENLOG_PACK_V1_2), written before the code (tester3, 9 Dec 2026).

Sources of every rule (named beside each test too):
- the ask: testlab/tools/openlog_pack_v1_2/ASK.md (Job points 1 and 2, Examples 1 to 4, Not its job, Accepted when, Speed
  budget, Meanings decided)
- answers.toml (the card): command, input, output_row, key_columns, claims, real_days
- ruling 1 of this tool (testlab/rulings/openlog_pack_v1_2_1.md): decisions 1 to 4
- the parent's rules kept (ask Accepted when: every V1_1 test still passes except those that expect these hours to fail):
  openlog_pack_jsonl ruling 1 (hour from the name, jsonl lines, due rule) and its T2 tests, copied here and changed only
  where V1_2 changes the answer (an unreadable .parquet is now set aside, 11-column files now pack, the ledger has 4 more
  columns).

How the tool is called: the one command of answers.toml, "pack --hour HOUR --settings SETTINGS [--now ...]", given to
openlog_pack.main(argv) on the imported module (tests/conftest.py puts src/ on the path); an argparse refusal (SystemExit)
is read as the exit code. 13-column files are written as guard_v9g.flush() writes them (pd.DataFrame(rows).to_parquet, name
PROGRAM_YYYYMMDDTHHMMSSZ_PID_NS_ROWS.parquet); 11-column files the same without run_id and guard (ask Job point 1); .jsonl
as PROGRAM_YYYYMMDDTHH_PID.jsonl. Unreadable files: bytes pyarrow cannot open as parquet (ruling 1 decision 2: no footer,
bad magic, a torn file). Only test_real_* read the real OPENLOG_V9 (the keeper's real_sample): they COPY named real files
into a folder OPENLOG_V9 in tmp_path and never pack the real folder (answers.toml command).
"""
import hashlib
import io
import json
import os
import re
import shutil
import tarfile
import tempfile
import time
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import zstandard
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

REAL_LOG = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9")  # card real_sample, ask Data it reads
OLD_COLS = ["utc", "program", "program_sha16", "pid", "file", "coin", "day", "allowed", "refused", "reason", "via"]
GUARD_COLS = OLD_COLS + ["run_id", "guard"]  # answers.toml input; ask Job point 1 (the 11 old ones)
SRC_COLS = ["src_file", "src_bytes", "src_sha256"]  # answers.toml output_row
LEDGER_INT = ["n_files", "n_rows", "bytes_in", "pack_bytes", "tar_bytes"]  # answers.toml output_row (int64)
LEDGER_BOOL = ["tar_listing_equal", "rows_equal", "sha_equal", "moved"]  # answers.toml output_row (bool)
LEDGER_LISTS = ["aside_files", "aside_reasons", "aside_members"]  # answers.toml output_row, new in V1_2
ASIDE_REASON = "unreadable parquet"  # ask Job point 2, ruling 1 decision 3
RX_PARQ = re.compile(r"_(\d{8}T\d{2})\d{4}Z_")  # answers.toml input (old names)
RX_JSONL = re.compile(r"_(\d{8}T\d{2})_(\d+)\.jsonl$")  # answers.toml input (new names)
RX_AT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")  # answers.toml output_row at_utc
NOW = "20261209T104500Z"  # hours up to 20261209T07 are due (MIN_AGE_H=2, as V1_1)


# ---------------------------------------------------------------- planted files
def guard_rows(prog, n, hour="20261209T02", run_id="p4242_1765245600000000000"):
    """n rows shaped as the guard logs them (13 columns; pid int, allowed/refused bool, empty text cells on odd rows)."""
    hh = "%s-%s-%sT%s" % (hour[:4], hour[4:6], hour[6:8], hour[9:11])
    rows = []
    for i in range(n):
        rows.append(dict(utc="%s:%02d:%02dZ" % (hh, (i // 60) % 60, i % 60), program=prog + ".py",
                         program_sha16="0123456789abcdef", pid=4242 + i, file="/x/ONE_PLACE/TABLE/coin=BTC/day=20260105",
                         coin="BTC" if i % 2 == 0 else "", day="2026-01-05" if i % 2 == 0 else "",
                         allowed=i % 3 != 2, refused=i % 3 == 2, reason="allowed coin-day" if i % 3 != 2 else "r %d" % i,
                         via=("raw", "guard", "header")[i % 3], run_id=run_id, guard="guard_v9g"))
    return rows


def old_rows(prog, n, hour="20261209T02"):
    """n rows of the guard's older edition: the 11 old columns only (ask Job point 1)."""
    rows = guard_rows(prog, n, hour=hour)
    for r in rows:
        del r["run_id"]
        del r["guard"]
    return rows


def put_parquet(log_dir, prog, stamp, rows, pid=4242, ns=1765245600123456789, rows_in_name=None):
    """a .parquet file as guard_v9g flush() writes it; stamp YYYYMMDDTHHMMSSZ; the columns are the rows' keys."""
    n = len(rows) if rows_in_name is None else rows_in_name
    p = Path(log_dir) / ("%s_%s_%d_%d_%d.parquet" % (prog, stamp, pid, ns, n))
    pd.DataFrame(rows).to_parquet(p, index=False)
    return p


def put_bad_parquet(log_dir, prog, stamp, kind, pid=99, ns=1765245600999999999):
    """an unreadable .parquet (ruling 1 decision 2): 'torn' = the first half of a real-shaped parquet (no footer),
    'magic' = bytes that are no parquet at all, 'empty' = 0 bytes. Named _1 as the guard names a 1-row file."""
    p = Path(log_dir) / ("%s_%s_%d_%d_1.parquet" % (prog, stamp, pid, ns))
    if kind == "torn":
        buf = io.BytesIO()
        pd.DataFrame(guard_rows(prog, 3)).to_parquet(buf, index=False)
        b = buf.getvalue()
        p.write_bytes(b[: len(b) // 2])
    elif kind == "magic":
        p.write_bytes(b"PAR1 this is not a parquet file")
    else:
        p.write_bytes(b"")
    return p


def put_jsonl(log_dir, prog, hour, rows, pid=777, lines=None):
    """a new file PROGRAM_YYYYMMDDTHH_PID.jsonl, one JSON object per line; lines= plants raw text lines instead."""
    p = Path(log_dir) / ("%s_%s_%d.jsonl" % (prog, hour, pid))
    body = lines if lines is not None else [json.dumps(r) for r in rows]
    p.write_bytes(("".join(x + "\n" for x in body)).encode("utf-8"))
    return p


class Lab:
    """a temp lab: LOG_DIR (named OPENLOG_V9 unless told), PACK_DIR, TAR_DIR and the settings file."""

    def __init__(self, root, log_name="OPENLOG_V9", extra=None):
        self.root = Path(root)
        self.log = self.root / log_name
        self.pack = self.root / "pack"
        self.tar = self.root / "tar"
        for d in (self.log, self.pack, self.tar):
            d.mkdir(parents=True, exist_ok=True)
        self.settings = self.root / "openlog_pack.env"
        lines = ["LOG_DIR=%s" % self.log, "PACK_DIR=%s" % self.pack, "TAR_DIR=%s" % self.tar, "MIN_AGE_H=2"]
        self.settings.write_text("\n".join(lines + list(extra or [])) + "\n")

    def run(self, hour, now=NOW):
        argv = ["pack", "--hour", hour, "--settings", str(self.settings)]
        if now is not None:
            argv += ["--now", now]
        return run_tool(argv)

    def pack_path(self, hour):
        return self.pack / ("day=%s" % hour[:8]) / ("hour=%s.parquet" % hour[9:11])

    def tar_path(self, hour):
        return self.tar / ("OPENLOG_V9_%s.tar.zst" % hour)

    def ledger(self):
        p = self.pack / "PACK_LEDGER.parquet"
        assert p.is_file(), "no PACK_LEDGER.parquet in PACK_DIR (answers.toml output_row)"
        return pq.ParquetFile(p).read()

    def ledger_rows(self):
        return self.ledger().to_pylist()

    def names(self):
        return sorted(e.name for e in os.scandir(self.log))

    def out_files(self):
        """every file under PACK_DIR and TAR_DIR except the ledger"""
        found = []
        for base in (self.pack, self.tar):
            for d, _, fs in os.walk(base):
                for f in fs:
                    rel = os.path.relpath(os.path.join(d, f), self.root)
                    if rel != os.path.join("pack", "PACK_LEDGER.parquet"):
                        found.append(rel)
        return sorted(found)


def run_tool(argv):
    """openlog_pack.main(argv) in-process -> (exit code, printed text)."""
    import openlog_pack
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            rc = openlog_pack.main(argv)
        except SystemExit as e:
            rc = e.code
    if rc is None:
        rc = 0
    return int(rc), out.getvalue() + "\n" + err.getvalue()


# ---------------------------------------------------------------- the separate recount (different code)
def hour_of_name(name):
    m = RX_JSONL.search(name) if name.endswith(".jsonl") else RX_PARQ.search(name)
    return m.group(1) if m else None


def recount_files(paths):
    """per file in name order: name, size, sha256, rows (list of dicts) and schema read from the bytes by this test's own
    code; a .parquet pyarrow cannot open is marked aside (ruling 1 decision 2) with no rows."""
    got = []
    for p in sorted(paths, key=lambda q: Path(q).name):
        b = Path(p).read_bytes()
        aside, schema = False, None
        if Path(p).name.endswith(".jsonl"):
            rows = [json.loads(x) for x in b.decode("utf-8").split("\n") if x != ""]
        else:
            try:
                t = pq.ParquetFile(pa.BufferReader(b)).read()
                rows, schema = t.to_pylist(), t.schema
            except Exception:  # the recount's own test of "pyarrow cannot open the bytes"
                rows, aside = [], True
        got.append(dict(name=Path(p).name, size=len(b), sha=hashlib.sha256(b).hexdigest(), rows=rows, schema=schema,
                        aside=aside))
    return got


def read_tar(path):
    """members of a tar.zst in order: [(name, size, sha256 hex)]"""
    out = []
    with open(path, "rb") as fh:
        reader = zstandard.ZstdDecompressor().stream_reader(fh)
        with tarfile.open(fileobj=reader, mode="r|") as tf:
            for m in tf:
                data = tf.extractfile(m).read() if m.isfile() else b""
                out.append((m.name, m.size, hashlib.sha256(data).hexdigest()))
    return out


def is_text(t):
    return pa.types.is_string(t) or pa.types.is_large_string(t)


def is_text_list(t):
    return (pa.types.is_list(t) or pa.types.is_large_list(t)) and is_text(t.value_type)


def plain(t):
    """a type with large_string read as string (the real store mixes them, answers.toml input)"""
    return pa.string() if pa.types.is_large_string(t) else t


def empty_text(v):
    return v in ("", None)


def check_hour_packed(lab, hour, rec):
    """the whole recount of one PACKED hour: pack values and types (run_id and guard null on 11-column rows), tar (every
    file, set-aside ones included), ledger row (aside columns), LOG_DIR (claims 1 to 3, ruling 1 decisions 1 to 3)."""
    good = [r for r in rec if not r["aside"]]
    aside = [r for r in rec if r["aside"]]
    n_rows = sum(len(r["rows"]) for r in good)
    pp = lab.pack_path(hour)
    assert pp.is_file(), "no pack at %s" % pp
    pack = pq.ParquetFile(pp).read()
    assert sorted(pack.column_names) == sorted(GUARD_COLS + SRC_COLS)
    assert pack.num_rows == n_rows
    stored = [r["schema"] for r in good if r["schema"] is not None]
    for c in GUARD_COLS:
        t = pack.schema.field(c).type
        kinds = {s.field(c).type for s in stored if c in s.names}
        if len(kinds) == 1:
            assert plain(t) == plain(next(iter(kinds))), "column %s not in the stored parquet type" % c
        if c == "pid":
            assert t == pa.int64()
        elif c in ("allowed", "refused"):
            assert t == pa.bool_(), c
        else:
            assert is_text(t), c
        want = []
        for r in good:
            want += [row.get(c) for row in r["rows"]]  # an 11-column row has no run_id/guard: null, never guessed
        assert pack.column(c).to_pylist() == want, "column %s differs from the rows/lines as stored" % c
    want_f, want_b, want_s = [], [], []
    for r in good:
        k = len(r["rows"])
        want_f += [r["name"]] * k
        want_b += [r["size"]] * k
        want_s += [r["sha"]] * k
    assert pack.schema.field("src_bytes").type == pa.int64()
    assert pack.column("src_file").to_pylist() == want_f
    assert pack.column("src_bytes").to_pylist() == want_b
    assert pack.column("src_sha256").to_pylist() == want_s
    tp = lab.tar_path(hour)
    assert tp.is_file(), "no tar at %s" % tp
    assert sorted(read_tar(tp)) == sorted((r["name"], r["size"], r["sha"]) for r in rec)
    rows = [x for x in lab.ledger_rows() if x["hour"] == hour and x["status"] == "PACKED"]
    assert len(rows) == 1, "one PACKED ledger row per hour"
    row = rows[0]
    assert row["n_files"] == len(rec), "n_files counts every file of the hour, set-aside ones included"
    assert row["n_rows"] == n_rows
    if aside:
        assert row["bytes_in"] in (sum(r["size"] for r in good), sum(r["size"] for r in rec))
    else:
        assert row["bytes_in"] == sum(r["size"] for r in rec)
    assert row["pack_bytes"] == pp.stat().st_size
    assert row["tar_bytes"] == tp.stat().st_size
    for c in LEDGER_BOOL:
        assert row[c] is True, c
    assert RX_AT.match(row["at_utc"])
    assert empty_text(row["reason"]), "reason is empty on a PACKED hour"
    names = sorted(r["name"] for r in aside)
    assert list(row["aside_files"] or []) == names
    assert list(row["aside_reasons"] or []) == [ASIDE_REASON] * len(names)
    assert list(row["aside_members"] or []) == names, "the tar member of a set-aside file is its base name"
    assert [n for n in lab.names() if hour_of_name(n) == hour] == [], "files of hour %s left in LOG_DIR" % hour


def no_out(lab):
    """nothing written but the ledger: no pack, no tar, no .tmp left"""
    assert lab.out_files() == []


def fail_row(lab, hour):
    rows = [x for x in lab.ledger_rows() if x["hour"] == hour]
    assert [(x["status"], x["moved"]) for x in rows] == [("FAIL", False)], rows
    assert not empty_text(rows[0]["reason"]), "a FAIL hour has its reason in the ledger (answers.toml output_row)"
    return rows[0]


def sha_all(lab):
    return {n: hashlib.sha256((lab.log / n).read_bytes()).hexdigest() for n in lab.names()}


# ---------------------------------------------------------------- known answers: the V1_2 examples
def test_known_example2_mixed_old_and_new_parquet(tmp_path):
    """ask Example 2, claim 2, ruling 1 decision 1: two 11-column files of 1 row and one 13-column file of 1 row -> 3 rows,
    n_files 3, 2 rows with run_id and guard null, 1 row with guard as in its file; every other value as stored; exit 0."""
    lab = Lab(tmp_path)
    a = put_parquet(lab.log, "-c", "20261209T020500Z", old_rows("-c", 1), pid=1)
    b = put_parquet(lab.log, "count_v9once", "20261209T021000Z", old_rows("count_v9once", 1), pid=2)
    c = put_parquet(lab.log, "gate_v3f", "20261209T023000Z", guard_rows("gate_v3f", 1), pid=3)
    assert len(pq.ParquetFile(a).schema_arrow.names) == 11 and len(pq.ParquetFile(c).schema_arrow.names) == 13
    rec = recount_files([a, b, c])
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)
    pack = pq.ParquetFile(lab.pack_path("20261209T02")).read().to_pylist()
    assert len(pack) == 3
    old = [r for r in pack if r["guard"] is None]
    assert sorted(r["src_file"] for r in old) == sorted([a.name, b.name])
    assert all(r["run_id"] is None for r in old)
    new = [r for r in pack if r["guard"] is not None]
    assert [(r["src_file"], r["guard"], r["run_id"]) for r in new] == [(c.name, "guard_v9g", "p4242_1765245600000000000")]
    row = [x for x in lab.ledger_rows() if x["hour"] == "20261209T02"][0]
    assert (row["status"], row["n_files"], row["n_rows"]) == ("PACKED", 3, 3)


def test_known_old_only_hour_packs_13_columns(tmp_path):
    """ask Job point 1, Example 1 made-up: an hour of only 11-column files (3, 2 and 1 rows) packs 6 rows in the one
    13-column schema (run_id and guard text columns, every cell null), n_rows = 6 = sum of the files' rows."""
    lab = Lab(tmp_path)
    fs = [put_parquet(lab.log, "-c", "20261209T02%02d00Z" % (10 * i), old_rows("-c", n), pid=i + 1)
          for i, n in enumerate((3, 2, 1))]
    rec = recount_files(fs)
    rc, text = lab.run("all")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)
    pack = pq.ParquetFile(lab.pack_path("20261209T02")).read()
    assert pack.num_rows == 6
    assert pack.column("run_id").null_count == 6 and pack.column("guard").null_count == 6
    assert is_text(pack.schema.field("run_id").type) and is_text(pack.schema.field("guard").type)


def test_known_example3_unreadable_set_aside(tmp_path):
    """ask Example 3, claim 3, ruling 1 decision 3: an hour with a torn .parquet (no footer), a 13-column file and an
    11-column file -> PACKED, exit 0; the torn file is a tar member under its base name with its sha256, adds no rows, is
    named in the ledger with reason "unreadable parquet" and its tar member, and has left LOG_DIR like the others."""
    lab = Lab(tmp_path)
    bad = put_bad_parquet(lab.log, "statepay", "20261209T021608Z", "torn")
    g = put_parquet(lab.log, "gate_v3f", "20261209T020001Z", guard_rows("gate_v3f", 2))
    o = put_parquet(lab.log, "-c", "20261209T024000Z", old_rows("-c", 1), pid=7)
    rec = recount_files([bad, g, o])
    assert [r["aside"] for r in rec if r["name"] == bad.name] == [True]
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)
    pack = pq.ParquetFile(lab.pack_path("20261209T02")).read()
    assert bad.name not in pack.column("src_file").to_pylist()
    assert pack.num_rows == 3
    assert not bad.exists()


def test_known_unreadable_kinds_all_set_aside_in_name_order(tmp_path):
    """ruling 1 decision 2 (no footer, bad magic, a torn file) and output_row (aside lists in name order): three unreadable
    files (bad magic, empty, torn) beside one good jsonl -> PACKED with the three in the aside lists, sorted by name."""
    lab = Lab(tmp_path)
    fs = [put_bad_parquet(lab.log, "zz_magic", "20261209T020100Z", "magic"),
          put_bad_parquet(lab.log, "aa_empty", "20261209T020200Z", "empty"),
          put_bad_parquet(lab.log, "mm_torn", "20261209T020300Z", "torn")]
    j = put_jsonl(lab.log, "news_x", "20261209T02", guard_rows("news_x", 2), pid=5)
    rec = recount_files(fs + [j])
    assert sum(r["aside"] for r in rec) == 3
    rc, text = lab.run("all")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)
    row = [x for x in lab.ledger_rows() if x["hour"] == "20261209T02"][0]
    assert list(row["aside_files"]) == sorted(p.name for p in fs)
    assert (row["n_files"], row["n_rows"]) == (4, 2)


def test_known_v1_1_unreadable_parquet_beside_jsonl_now_set_aside(tmp_path):
    """V1_1's test of an unreadable .parquet beside a jsonl expected FAIL; V1_2 changes it (ask Accepted when, Job point
    2): the hour is PACKED, exit 0, the jsonl rows packed, the bad file only in the tar and the aside lists."""
    lab = Lab(tmp_path)
    j = put_jsonl(lab.log, "gate_v3f", "20261209T02", guard_rows("gate_v3f", 2), pid=1)
    bad = Path(lab.log) / "gate_v3f_20261209T022000Z_99_1765245600999999999_1.parquet"
    bad.write_bytes(b"PAR1 this is not a parquet file")
    rec = recount_files([j, bad])
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)


def test_known_ledger_columns_and_types(tmp_path):
    """answers.toml output_row: the ledger holds hour, status, at_utc, reason (text), the counts int64, the flags bool,
    and aside_files, aside_reasons, aside_members as lists of text (empty lists when none)."""
    lab = Lab(tmp_path)
    put_jsonl(lab.log, "gate_v3f", "20261209T02", guard_rows("gate_v3f", 1), pid=1)
    put_bad_parquet(lab.log, "statepay", "20261209T031608Z", "torn")
    put_parquet(lab.log, "-c", "20261209T030444Z", old_rows("-c", 1, hour="20261209T03"))
    put_jsonl(lab.log, "gate_v3f", "20261209T10", guard_rows("gate_v3f", 1, hour="20261209T10"), pid=1)
    rc, text = lab.run("all")
    assert rc == 0, text
    led = lab.ledger()
    assert set(["hour", "status", "at_utc", "reason"] + LEDGER_INT + LEDGER_BOOL + LEDGER_LISTS) <= set(led.column_names)
    for c in LEDGER_INT:
        assert led.schema.field(c).type == pa.int64(), c
    for c in LEDGER_BOOL:
        assert led.schema.field(c).type == pa.bool_(), c
    for c in ("hour", "status", "at_utc", "reason"):
        assert is_text(led.schema.field(c).type), c
    for c in LEDGER_LISTS:
        assert is_text_list(led.schema.field(c).type), c
    by = {x["hour"]: x for x in led.to_pylist()}
    assert sorted(x["status"] for x in by.values()) == ["PACKED", "PACKED", "WAIT"]
    assert list(by["20261209T02"]["aside_files"]) == []
    assert list(by["20261209T03"]["aside_reasons"]) == [ASIDE_REASON]


def test_known_old_ledger_read_and_rewritten(tmp_path):
    """answers.toml output_row: an existing V1_1 ledger (12 columns, no reason or aside columns) is read with the new
    columns empty and rewritten in the new schema; its PACKED hour is skipped (no new row), the new hour added."""
    lab = Lab(tmp_path)
    old = pa.table({"hour": ["20261209T01"], "n_files": pa.array([2], pa.int64()), "n_rows": pa.array([5], pa.int64()),
                    "bytes_in": pa.array([100], pa.int64()), "pack_bytes": pa.array([50], pa.int64()),
                    "tar_bytes": pa.array([60], pa.int64()), "tar_listing_equal": [True], "rows_equal": [True],
                    "sha_equal": [True], "moved": [True], "status": ["PACKED"], "at_utc": ["2026-12-09T05:00:00Z"]})
    pq.write_table(old, lab.pack / "PACK_LEDGER.parquet")
    late = put_jsonl(lab.log, "gate_v3f", "20261209T01", guard_rows("gate_v3f", 1, hour="20261209T01"), pid=9)
    o = put_parquet(lab.log, "-c", "20261209T020444Z", old_rows("-c", 2))
    rec = recount_files([o])
    rc, text = lab.run("all")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)
    led = lab.ledger()
    assert set(LEDGER_LISTS + ["reason"]) <= set(led.column_names)
    r1 = [x for x in led.to_pylist() if x["hour"] == "20261209T01"]
    assert len(r1) == 1 and r1[0]["status"] == "PACKED" and r1[0]["n_rows"] == 5
    assert empty_text(r1[0]["reason"])
    for c in LEDGER_LISTS:
        assert not r1[0][c], c
    assert late.is_file()


# ---------------------------------------------------------------- known answers kept from V1_1 (ask Accepted when)
def test_known_v1_1_example1_mixed_hour(tmp_path):
    """V1_1 Example 1 kept: 3 one-row 13-column .parquet files and one 4-line .jsonl of hour 20261209T02 -> 7 rows,
    4 distinct src_file, n_files 4, the jsonl rows carry the jsonl file's size and sha256; exit 0."""
    lab = Lab(tmp_path)
    fs = [put_parquet(lab.log, "gate_v3f", "20261209T020001Z", guard_rows("gate_v3f", 1)),
          put_parquet(lab.log, "proof_sequence_reader_v0_18", "20261209T023000Z",
                      guard_rows("proof_sequence_reader_v0_18", 1), pid=5),
          put_parquet(lab.log, "keeper", "20261209T025959Z", guard_rows("keeper", 1), pid=9)]
    j = put_jsonl(lab.log, "news_class_v1_6", "20261209T02", guard_rows("news_class_v1_6", 4), pid=31337)
    rec = recount_files(fs + [j])
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)
    pack = pq.ParquetFile(lab.pack_path("20261209T02")).read()
    assert pack.num_rows == 7
    assert len(set(pack.column("src_file").to_pylist())) == 4
    jrec = [x for x in rec if x["name"] == j.name][0]
    js = [r for r in pack.to_pylist() if r["src_file"] == j.name]
    assert len(js) == 4
    assert {(r["src_bytes"], r["src_sha256"]) for r in js} == {(jrec["size"], jrec["sha"])}


def test_known_v1_1_jsonl_only(tmp_path):
    """V1_1 Example 2 kept: two .jsonl files of 1000 and 1 lines -> 1001 rows, n_files 2, PACKED."""
    lab = Lab(tmp_path)
    a = put_jsonl(lab.log, "gate_v3f", "20261209T02", guard_rows("gate_v3f", 1000), pid=100)
    b = put_jsonl(lab.log, "gate_v3f", "20261209T02", guard_rows("gate_v3f", 1), pid=200)
    rec = recount_files([a, b])
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)
    row = [x for x in lab.ledger_rows() if x["hour"] == "20261209T02"][0]
    assert (row["status"], row["n_files"], row["n_rows"]) == ("PACKED", 2, 1001)


def test_known_jsonl_hour_from_name_with_underscores(tmp_path):
    """openlog_pack_jsonl ruling 1 decision 1 kept: a_b_c_20261209T03_42.jsonl belongs to hour 20261209T03."""
    lab = Lab(tmp_path)
    j3 = put_jsonl(lab.log, "a_b_c", "20261209T03", guard_rows("a_b_c", 3, hour="20261209T03"), pid=42)
    j2 = put_jsonl(lab.log, "a_b_c", "20261209T02", guard_rows("a_b_c", 2), pid=42)
    r3, r2 = recount_files([j3]), recount_files([j2])
    rc, text = lab.run("all")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T03", r3)
    check_hour_packed(lab, "20261209T02", r2)
    assert pq.ParquetFile(lab.pack_path("20261209T03")).read().column("program").to_pylist() == ["a_b_c.py"] * 3


def test_known_jsonl_types_cast_to_guard_types(tmp_path):
    """answers.toml input kept: a jsonl-only hour packs pid int64, allowed and refused bool, values equal to the lines."""
    lab = Lab(tmp_path)
    rows = guard_rows("gate_v3f", 6)
    j = put_jsonl(lab.log, "gate_v3f", "20261209T02", rows, pid=1)
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    pack = pq.ParquetFile(lab.pack_path("20261209T02")).read()
    assert pack.schema.field("pid").type == pa.int64()
    assert pack.schema.field("allowed").type == pa.bool_()
    assert pack.schema.field("refused").type == pa.bool_()
    assert pack.column("pid").to_pylist() == [r["pid"] for r in rows]
    assert pack.column("allowed").to_pylist() == [r["allowed"] for r in rows]
    assert pack.column("refused").to_pylist() == [r["refused"] for r in rows]
    assert not j.exists()


def test_known_mixed_pack_same_types_as_parquet(tmp_path):
    """answers.toml input kept: in a hour of 13-column parquet, 11-column parquet and jsonl the pack's 13 guard column types
    equal the 13-column file's stored types (string read as string; run_id and guard from the 13-column file)."""
    lab = Lab(tmp_path)
    p = put_parquet(lab.log, "gate_v3f", "20261209T021500Z", guard_rows("gate_v3f", 2))
    stored = pq.ParquetFile(p).schema_arrow
    put_parquet(lab.log, "-c", "20261209T021600Z", old_rows("-c", 2), pid=8)
    put_jsonl(lab.log, "gate_v3f", "20261209T02", guard_rows("gate_v3f", 3), pid=9)
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    pack = pq.ParquetFile(lab.pack_path("20261209T02")).schema_arrow
    assert [(c, plain(pack.field(c).type)) for c in GUARD_COLS] == [(c, plain(stored.field(c).type)) for c in GUARD_COLS]


def test_known_final_newline_not_a_row(tmp_path):
    """V1_1 kept: a 4-line jsonl ending with a newline gives 4 rows, never a 5th row of nulls."""
    lab = Lab(tmp_path)
    j = put_jsonl(lab.log, "gate_v3f", "20261209T02", guard_rows("gate_v3f", 4), pid=3)
    assert j.read_bytes().endswith(b"\n")
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    row = [x for x in lab.ledger_rows() if x["hour"] == "20261209T02"][0]
    assert (row["status"], row["n_rows"]) == ("PACKED", 4)
    pack = pq.ParquetFile(lab.pack_path("20261209T02")).read()
    assert None not in pack.column("utc").to_pylist()


def test_known_empty_text_kept_old_and_jsonl(tmp_path):
    """design Never recompute: empty coin and day cells of jsonl lines and of 11-column rows are kept as "", never filled
    and never turned null."""
    lab = Lab(tmp_path)
    rows = guard_rows("gate_v3f", 4)
    put_jsonl(lab.log, "gate_v3f", "20261209T02", rows, pid=3)
    olds = old_rows("-c", 4)
    put_parquet(lab.log, "-c", "20261209T020444Z", olds)
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    pack = pq.ParquetFile(lab.pack_path("20261209T02")).read().to_pylist()
    olds_got = [r for r in pack if r["program"] == "-c.py"]
    assert [r["coin"] for r in olds_got] == [r["coin"] for r in olds]
    assert [r["day"] for r in olds_got] == [r["day"] for r in olds]
    assert "" in [r["coin"] for r in pack]


def test_known_wait_hour(tmp_path):
    """V1_1 due rule kept: at 10:45Z hour 20261209T08 (due 11:00Z) is WAIT, nothing written or moved, even with an
    unreadable file in it; the due 20261209T07 of 11-column files is PACKED; exit 0."""
    lab = Lab(tmp_path)
    o7 = put_parquet(lab.log, "-c", "20261209T070444Z", old_rows("-c", 2, hour="20261209T07"))
    j8 = put_jsonl(lab.log, "gate_v3f", "20261209T08", guard_rows("gate_v3f", 2, hour="20261209T08"), pid=1)
    b8 = put_bad_parquet(lab.log, "statepay", "20261209T081608Z", "torn")
    rec = recount_files([o7])
    rc, text = lab.run("all")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T07", rec)
    assert [(x["status"], x["moved"]) for x in lab.ledger_rows() if x["hour"] == "20261209T08"] == [("WAIT", False)]
    assert j8.is_file() and b8.is_file()
    assert not lab.pack_path("20261209T08").exists() and not lab.tar_path("20261209T08").exists()


def test_known_rerun_skips_packed_hour(tmp_path):
    """V1_1 kept: an hour already PACKED (here with a set-aside file) is skipped; a later file of that hour stays."""
    lab = Lab(tmp_path)
    put_parquet(lab.log, "-c", "20261209T020444Z", old_rows("-c", 2))
    put_bad_parquet(lab.log, "statepay", "20261209T021608Z", "torn")
    rc, text = lab.run("all")
    assert rc == 0, text
    before = lab.pack_path("20261209T02").read_bytes()
    late = put_jsonl(lab.log, "gate_v3f", "20261209T02", guard_rows("gate_v3f", 2), pid=2)
    rc, text = lab.run("all", "20261209T114500Z")
    assert rc == 0, text
    assert [x["status"] for x in lab.ledger_rows() if x["hour"] == "20261209T02"] == ["PACKED"]
    assert late.is_file()
    assert lab.pack_path("20261209T02").read_bytes() == before


def test_known_same_pack_every_time_mixed(tmp_path):
    """ARCHITECTURE N5 and 6.7: the same files of every kind give the same pack and the same aside lists; files sorted by
    name, rows in file order."""
    packs, asides = [], []
    for k in ("a", "b"):
        lab = Lab(tmp_path / k)
        put_jsonl(lab.log, "zeta", "20261209T02", guard_rows("zeta", 3), pid=1)
        put_parquet(lab.log, "alpha", "20261209T025000Z", guard_rows("alpha", 2), pid=2)
        put_parquet(lab.log, "-c", "20261209T024000Z", old_rows("-c", 2), pid=4)
        put_bad_parquet(lab.log, "statepay", "20261209T021608Z", "torn")
        put_jsonl(lab.log, "beta", "20261209T02", guard_rows("beta", 2), pid=3)
        rc, text = lab.run("20261209T02")
        assert rc == 0, text
        packs.append(pq.ParquetFile(lab.pack_path("20261209T02")).read())
        asides.append([list(x["aside_files"]) for x in lab.ledger_rows()])
    assert packs[0].equals(packs[1])
    assert asides[0] == asides[1]
    files = packs[0].column("src_file").to_pylist()
    assert files == sorted(files)
    assert packs[0].column("pid").to_pylist()[-3:] == [4242, 4243, 4244]


def test_known_folder_not_openlog_v9_refused(tmp_path):
    """V1_1 kept: LOG_DIR VIEWERS_LOG -> exit 2, nothing packed or moved, one REFUSED row 'all' with its reason."""
    lab = Lab(tmp_path, log_name="VIEWERS_LOG")
    o = put_parquet(lab.log, "-c", "20261209T020444Z", old_rows("-c", 1))
    rc, text = lab.run("all")
    assert rc == 2, text
    assert "OPENLOG_V9" in text, text
    assert o.is_file()
    no_out(lab)
    rows = lab.ledger_rows()
    assert [(x["hour"], x["status"], x["moved"]) for x in rows] == [("all", "REFUSED", False)]
    assert not empty_text(rows[0]["reason"])


# ---------------------------------------------------------------- the cut-off (MIN_AGE_H from the hour's end, as V1_1)
def test_cutoff_old_hour_exactly_due(tmp_path):
    """V1_1 due rule: hour 20261209T07 is due at 07:00 + 1 h + 2 h = 10:00:00Z -> PACKED then (11-column and unreadable
    files in it)."""
    lab = Lab(tmp_path)
    o = put_parquet(lab.log, "-c", "20261209T075959Z", old_rows("-c", 2, hour="20261209T07"))
    b = put_bad_parquet(lab.log, "statepay", "20261209T070000Z", "magic")
    rec = recount_files([o, b])
    rc, text = lab.run("20261209T07", "20261209T100000Z")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T07", rec)


def test_cutoff_old_hour_one_second_before(tmp_path):
    """V1_1 due rule: one second before -> WAIT, nothing written or moved, exit 0."""
    lab = Lab(tmp_path)
    o = put_parquet(lab.log, "-c", "20261209T075959Z", old_rows("-c", 2, hour="20261209T07"))
    b = put_bad_parquet(lab.log, "statepay", "20261209T070000Z", "magic")
    rc, text = lab.run("20261209T07", "20261209T095959Z")
    assert rc == 0, text
    assert [(x["hour"], x["status"], x["moved"]) for x in lab.ledger_rows()] == [("20261209T07", "WAIT", False)]
    assert o.is_file() and b.is_file()
    no_out(lab)


def test_cutoff_jsonl_exactly_due_and_one_second_before(tmp_path):
    """openlog_pack_jsonl ruling 1 decision 4 kept: a jsonl hour 20261209T07 is WAIT at 09:59:59Z, PACKED at 10:00:00Z."""
    lab = Lab(tmp_path)
    j = put_jsonl(lab.log, "gate_v3f", "20261209T07", guard_rows("gate_v3f", 2, hour="20261209T07"), pid=1)
    rec = recount_files([j])
    rc, text = lab.run("20261209T07", "20261209T095959Z")
    assert rc == 0, text
    assert j.is_file()
    rc, text = lab.run("20261209T07", "20261209T100000Z")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T07", rec)


# ---------------------------------------------------------------- planted wrong inputs (ask Example 4, Job point 2)
def planted_columns(tmp_path, rows):
    """an hour of one good 11-column file, one unreadable file and one .parquet with the given rows' columns."""
    lab = Lab(tmp_path)
    put_parquet(lab.log, "-c", "20261209T020444Z", old_rows("-c", 1), pid=1)
    put_bad_parquet(lab.log, "statepay", "20261209T021608Z", "torn")
    bad = put_parquet(lab.log, "odd", "20261209T023000Z", rows, pid=3)
    return lab, bad


def assert_column_fail(lab, bad, rc, text, before):
    """ask Example 4, ruling 1 decisions 1 and 2: exit 1, the hour FAIL, nothing packed, tarred or moved (the unreadable
    file too), no .tmp, the reason in the ledger, the file named (ledger reason or printed run)."""
    assert rc == 1, text
    assert sha_all(lab) == before
    no_out(lab)
    row = fail_row(lab, "20261209T02")
    assert bad.name in (row["reason"] or "") + " " + text


def test_planted_example4_twelve_columns(tmp_path):
    """ask Example 4: the 11 old columns plus one other -> the hour FAIL (a readable wrong set is not unreadable)."""
    rows = old_rows("odd", 1)
    rows[0]["extra"] = "x"
    lab, bad = planted_columns(tmp_path, rows)
    before = sha_all(lab)
    rc, text = lab.run("20261209T02")
    assert_column_fail(lab, bad, rc, text, before)


def test_planted_ten_old_columns(tmp_path):
    """ruling 1 decision 1 (exactly the 11): the old columns without via -> FAIL."""
    rows = old_rows("odd", 1)
    del rows[0]["via"]
    lab, bad = planted_columns(tmp_path, rows)
    before = sha_all(lab)
    rc, text = lab.run("20261209T02")
    assert_column_fail(lab, bad, rc, text, before)


def test_planted_eleven_columns_not_the_old_ones(tmp_path):
    """ruling 1 decision 1 (exactly the 11 old ones): 11 columns, but guard in place of via -> FAIL."""
    rows = old_rows("odd", 1)
    del rows[0]["via"]
    rows[0]["guard"] = "guard_v9g"
    lab, bad = planted_columns(tmp_path, rows)
    before = sha_all(lab)
    rc, text = lab.run("20261209T02")
    assert_column_fail(lab, bad, rc, text, before)


def test_planted_twelve_of_the_thirteen(tmp_path):
    """ruling 1 decision 1: the 13 guard columns without guard (12) -> FAIL."""
    rows = guard_rows("odd", 1)
    del rows[0]["guard"]
    lab, bad = planted_columns(tmp_path, rows)
    before = sha_all(lab)
    rc, text = lab.run("20261209T02")
    assert_column_fail(lab, bad, rc, text, before)


def test_planted_example4_other_hours_go_on(tmp_path):
    """ask Example 4 "other hours go on": a 12-column file in 02, good hours 01 (11-column) and 03 (13-column plus an
    unreadable file) -> 01 and 03 PACKED, 02 FAIL with nothing written or moved, exit 1."""
    lab = Lab(tmp_path)
    g1 = [put_parquet(lab.log, "-c", "20261209T010444Z", old_rows("-c", 2, hour="20261209T01"))]
    g3 = [put_parquet(lab.log, "gate_v3f", "20261209T031500Z", guard_rows("gate_v3f", 1, hour="20261209T03")),
          put_bad_parquet(lab.log, "statepay", "20261209T031608Z", "torn")]
    rows = old_rows("odd", 1, hour="20261209T02")
    rows[0]["extra"] = "x"
    bad = put_parquet(lab.log, "odd", "20261209T023000Z", rows)
    r1, r3 = recount_files(g1), recount_files(g3)
    rc, text = lab.run("all")
    assert rc == 1, text
    check_hour_packed(lab, "20261209T01", r1)
    check_hour_packed(lab, "20261209T03", r3)
    assert bad.is_file()
    assert not lab.pack_path("20261209T02").exists() and not lab.tar_path("20261209T02").exists()
    fail_row(lab, "20261209T02")


def planted_bad_line(tmp_path, bad_line):
    """an hour of one 11-column parquet, one unreadable parquet and a 4-line jsonl whose THIRD line is bad_line."""
    lab = Lab(tmp_path)
    put_parquet(lab.log, "-c", "20261209T021500Z", old_rows("-c", 1))
    put_bad_parquet(lab.log, "statepay", "20261209T021608Z", "torn")
    lines = [json.dumps(r) for r in guard_rows("news_x", 4)]
    lines[2] = bad_line
    j = put_jsonl(lab.log, "news_x", "20261209T02", None, pid=55, lines=lines)
    return lab, j, sha_all(lab)


def assert_failed_whole(lab, j, before, rc, text):
    """ruling 1 decision 4 (openlog_pack_jsonl ruling 1): exit 1, the hour FAIL, nothing packed, tarred or moved, the
    unreadable file not set aside either, no .tmp, the reason names the file and line 3 (ledger or printed run)."""
    assert rc == 1, text
    assert sha_all(lab) == before
    no_out(lab)
    row = fail_row(lab, "20261209T02")
    said = " ".join(str(v) for v in row.values() if isinstance(v, str)) + " " + text
    assert j.name in said, said
    rest = said.replace(j.name, " ")
    assert re.search(r"(?<![\w.])3(?![\w.])", rest), "line number 3 not named: %s" % said


def test_planted_jsonl_third_line_not_json(tmp_path):
    """ruling 1 decision 4: a bad .jsonl line still fails the whole hour, unreadable parquet or not."""
    lab, j, before = planted_bad_line(tmp_path, "this is not json {")
    rc, text = lab.run("20261209T02")
    assert_failed_whole(lab, j, before, rc, text)


def test_planted_jsonl_line_is_json_array(tmp_path):
    """openlog_pack_jsonl ruling 1 kept: a line that is JSON but not an object -> FAIL."""
    lab, j, before = planted_bad_line(tmp_path, json.dumps(list(GUARD_COLS)))
    rc, text = lab.run("20261209T02")
    assert_failed_whole(lab, j, before, rc, text)


def test_planted_jsonl_line_of_the_11_old_keys(tmp_path):
    """ruling 1 decision 4 (only an 11-column .parquet is widened, a jsonl line needs the 13 keys): a line of the 11 old
    keys -> FAIL."""
    r = old_rows("news_x", 1)[0]
    lab, j, before = planted_bad_line(tmp_path, json.dumps(r))
    rc, text = lab.run("20261209T02")
    assert_failed_whole(lab, j, before, rc, text)


def test_planted_jsonl_line_extra_key(tmp_path):
    """openlog_pack_jsonl ruling 1 kept (exactly the 13 keys): a line of 14 keys -> FAIL."""
    r = guard_rows("news_x", 1)[0]
    r["extra"] = "x"
    lab, j, before = planted_bad_line(tmp_path, json.dumps(r))
    rc, text = lab.run("20261209T02")
    assert_failed_whole(lab, j, before, rc, text)


def test_planted_jsonl_line_value_cannot_cast(tmp_path):
    """openlog_pack_jsonl ruling 1 kept: pid "not a number" -> FAIL."""
    r = guard_rows("news_x", 1)[0]
    r["pid"] = "not a number"
    lab, j, before = planted_bad_line(tmp_path, json.dumps(r))
    rc, text = lab.run("20261209T02")
    assert_failed_whole(lab, j, before, rc, text)


def test_planted_jsonl_empty_middle_line(tmp_path):
    """openlog_pack_jsonl ruling 1 kept: an empty third line inside the file -> FAIL."""
    lab, j, before = planted_bad_line(tmp_path, "")
    rc, text = lab.run("20261209T02")
    assert_failed_whole(lab, j, before, rc, text)


def test_planted_rows_field_differs_old_file(tmp_path):
    """V1_1 kept: a readable 11-column .parquet named _2 holding 1 row makes the hour FAIL, exit 1."""
    lab = Lab(tmp_path)
    put_jsonl(lab.log, "gate_v3f", "20261209T02", guard_rows("gate_v3f", 2), pid=1)
    f = put_parquet(lab.log, "-c", "20261209T021500Z", old_rows("-c", 1), rows_in_name=2)
    rc, text = lab.run("20261209T02")
    assert rc == 1, text
    assert f.is_file()
    no_out(lab)
    fail_row(lab, "20261209T02")


def test_planted_bad_hour_text_and_settings(tmp_path):
    """V1_1 kept: HOUR 2026120902 is a bad call and an unknown settings key is refused: exit 2, nothing packed or moved."""
    lab = Lab(tmp_path / "a")
    o = put_parquet(lab.log, "-c", "20261209T020444Z", old_rows("-c", 1))
    rc, text = lab.run("2026120902")
    assert rc == 2, text
    assert o.is_file()
    no_out(lab)
    lab2 = Lab(tmp_path / "b", extra=["DELETE_AFTER=1"])
    b2 = put_bad_parquet(lab2.log, "statepay", "20261209T021608Z", "torn")
    rc, text = lab2.run("20261209T02")
    assert rc == 2, text
    assert b2.is_file()
    no_out(lab2)


def test_planted_name_without_hour_not_packed(tmp_path):
    """V1_1 kept: a .jsonl or unreadable .parquet whose name has no hour stamp belongs to no hour: it stays in LOG_DIR,
    in no pack, tar or aside list; the good file of the hour is PACKED alone."""
    lab = Lab(tmp_path)
    o = put_parquet(lab.log, "-c", "20261209T020444Z", old_rows("-c", 2))
    odd = Path(lab.log) / "gate_v3f_20261209T0215_1.jsonl"
    odd.write_bytes(b"")
    odd2 = Path(lab.log) / "statepay_2026120902_1.parquet"
    odd2.write_bytes(b"not a parquet")
    rec = recount_files([o])
    rc, text = lab.run("all")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)
    assert odd.is_file() and odd2.is_file()


# ---------------------------------------------------------------- recount by separate code
def test_recount_two_hours_every_kind_many_programs(tmp_path):
    """claims 1 to 3: several programs (underscores, '-c'), every kind of file (13-column, 11-column, jsonl, unreadable),
    two hours: a separate recount of every value, size and sha256 per file equals the pack, the tar and the ledger of each
    hour; LOG_DIR empty after."""
    lab = Lab(tmp_path)
    by_hour = {"20261208T14": [], "20261207T13": []}
    progs = ["proof_sequence_reader_v0_18", "gate_v3f", "-c", "x"]
    for h in by_hour:
        for i, prog in enumerate(progs):
            stamp = "%s%02d%02dZ" % (h, (i * 13) % 60, (i * 7) % 60)
            rows = guard_rows(prog, i + 1, hour=h, run_id="r%d" % i) if i % 2 == 0 else old_rows(prog, i + 1, hour=h)
            by_hour[h].append(put_parquet(lab.log, prog, stamp, rows, pid=10 + i, ns=1765000000000000000 + i))
            by_hour[h].append(put_jsonl(lab.log, prog, h, guard_rows(prog, 2 * i + 1, hour=h), pid=20 + i))
        by_hour[h].append(put_bad_parquet(lab.log, "statepay", h + "1608Z", "torn"))
    recs = {h: recount_files(fs) for h, fs in by_hour.items()}
    rc, text = lab.run("all")
    assert rc == 0, text
    for h, rec in recs.items():
        check_hour_packed(lab, h, rec)
    assert lab.names() == []


def test_recount_unicode_and_quotes_kept(tmp_path):
    """design Never recompute: text with quotes, backslashes and non-ASCII in an 11-column file and a jsonl line is
    packed exactly as stored."""
    lab = Lab(tmp_path)
    rows = guard_rows("gate_v3f", 3)
    rows[0]["reason"] = 'refused "x" \\ y'
    rows[1]["file"] = "/x/ONE_PLACE/TABLE/coin=BTC/day=20260105/é ü 字"
    j = put_jsonl(lab.log, "gate_v3f", "20261209T02", rows, pid=1)
    olds = old_rows("-c", 2)
    olds[1]["reason"] = 'é "q" \\'
    o = put_parquet(lab.log, "-c", "20261209T020444Z", olds)
    rec = recount_files([j, o])
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)


# ---------------------------------------------------------------- rules that always hold (hypothesis)
HOUR0 = datetime(2026, 12, 9, 0, 0, 0, tzinfo=timezone.utc)
PROGS = ["gate_v3f", "proof_sequence_reader_v0_18", "a", "-c", "count_v9once"]
KINDS = ["new", "old", "jsonl", "torn", "magic", "empty"]


def put_kind(log, kind, prog, t, n, i):
    hour = t.strftime("%Y%m%dT%H")
    stamp = t.strftime("%Y%m%dT%H%M%SZ")
    ns = 1765000000000000000 + i
    if kind == "jsonl":
        return put_jsonl(log, prog, hour, guard_rows(prog, n, hour=hour), pid=1000 + i)
    if kind == "new":
        return put_parquet(log, prog, stamp, guard_rows(prog, n, hour=hour), pid=1000 + i, ns=ns)
    if kind == "old":
        return put_parquet(log, prog, stamp, old_rows(prog, n, hour=hour), pid=1000 + i, ns=ns)
    return put_bad_parquet(log, prog, stamp, kind, pid=1000 + i, ns=ns)


@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(plan=st.lists(st.tuples(st.integers(0, 5), st.integers(0, 3599), st.integers(1, 4), st.sampled_from(PROGS),
                               st.sampled_from(KINDS)), min_size=1, max_size=8),
       now_min=st.integers(150, 600))
def test_property_any_mix_due_hours_packed_rest_wait(plan, now_min):
    """ruling 1 decisions 1 to 3 and the V1_1 due rule: for any mix of 13-column, 11-column, jsonl and unreadable files and
    any now, an hour with a readable file is PACKED exactly when now >= its end + 2 h, holding every readable row (old rows
    with run_id and guard null), every file in its tar, every unreadable one in its aside lists; other hours WAIT with
    their files in place."""
    now = HOUR0 + timedelta(minutes=now_min)
    with tempfile.TemporaryDirectory() as d:
        lab = Lab(d)
        files = {}
        for i, (h, sec, n, prog, kind) in enumerate(plan):
            t = HOUR0 + timedelta(hours=h, seconds=sec)
            hour = t.strftime("%Y%m%dT%H")
            if hour not in files:
                kind = ("new", "old", "jsonl")[i % 3]  # the first file of an hour is readable: the hour has rows
            files.setdefault(hour, []).append(put_kind(lab.log, kind, prog, t, n, i))
        recs = {h: recount_files(fs) for h, fs in files.items()}
        rc, text = lab.run("all", now.strftime("%Y%m%dT%H%M%SZ"))
        assert rc == 0, text
        led = lab.ledger_rows()
        for h, fs in files.items():
            start = datetime.strptime(h, "%Y%m%dT%H").replace(tzinfo=timezone.utc)
            if now >= start + timedelta(hours=3):
                check_hour_packed(lab, h, recs[h])
            else:
                assert [x["status"] for x in led if x["hour"] == h] == ["WAIT"]
                assert all(p.is_file() for p in fs)
                assert not lab.pack_path(h).exists()


@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(name=st.text(alphabet="abcdefghijklmnopqrstuvwxyz_-0123456789", min_size=1, max_size=30).filter(
    lambda s: not s.startswith("_") and not s.endswith("_")),
    n=st.integers(1, 40), pid=st.integers(1, 99999999), sec=st.integers(0, 3599))
def test_property_any_old_file_packed_whole(name, n, pid, sec):
    """ruling 1 decision 1: any program name, pid, stamp second and row count of an 11-column file is packed whole under
    the hour of its name: rows = the file's rows, every old value as stored, run_id and guard null."""
    t = datetime(2026, 12, 9, 2, 0, 0, tzinfo=timezone.utc) + timedelta(seconds=sec)
    with tempfile.TemporaryDirectory() as d:
        lab = Lab(d)
        p = put_parquet(lab.log, name, t.strftime("%Y%m%dT%H%M%SZ"), old_rows(name, n), pid=pid)
        rec = recount_files([p])
        rc, text = lab.run("all")
        assert rc == 0, text
        check_hour_packed(lab, "20261209T02", rec)


# ---------------------------------------------------------------- speed
def test_speed_old_hour_at_the_design_rate(tmp_path):
    """ask Speed budget (as V1_1: the 240137-row hour in 300 s, openlog_pack ruling 1 point 1): at that rate 200
    11-column files of 100 rows plus 5 unreadable files (20000 rows) must be packed, tarred and verified within
    300 * 20000 / 240137 = 25.0 s; best of 2 fresh labs."""
    n_files, n_rows = 200, 100
    limit = 300.0 * n_files * n_rows / 240137
    times = []
    for k in range(2):
        lab = Lab(tmp_path / ("run%d" % k))
        rows = old_rows("-c", n_rows)
        for i in range(n_files):
            put_parquet(lab.log, "-c", "20261209T02%02d%02dZ" % (i // 60, i % 60), rows, pid=1000 + i)
        for i in range(5):
            put_bad_parquet(lab.log, "statepay", "20261209T0259%02dZ" % i, "torn", pid=i)
        t0 = time.perf_counter()
        rc, text = lab.run("20261209T02")
        times.append(time.perf_counter() - t0)
        assert rc == 0, text
        row = lab.ledger_rows()[0]
        assert (row["status"], row["n_files"], row["n_rows"]) == ("PACKED", n_files + 5, n_files * n_rows)
    assert min(times) <= limit, "best of 2 took %.2f s, limit %.2f s" % (min(times), limit)


# ---------------------------------------------------------------- real hours (real_sample, copied into tmp_path)
# Real file names: the 11-column and unreadable ones from Tidy's log ops/tidy/openlog_pack/run_jsonl_20261209T193026Z.log
# lines 2 to 5 (the ask's Requester and Examples 1 and 3); the 13-column ones of 20261207T13 and T14 from the V1_1 T2 tests
# (a capped os.scandir by tester4, 9 Dec ~18:20Z). A scan of the 2.3 million names is too slow for each run, so the tests
# copy these named real files; a name that has left the store fails the test loudly.
REAL_OLD = {
    "20261207T12": "-c_20261207T125949Z_70331_1796648389888721000_1.parquet",
    "20261207T13": "-c_20261207T130444Z_88384_1796648684999926000_1.parquet",
    "20261207T14": "count_v9once_20261207T140110Z_34449_1796652070697690000_1.parquet",
}
REAL_UNREADABLE = {"20261207T17": "statepay_20261207T171608Z_79484_1796663768188507000_1.parquet"}
REAL_NAMES = {
    "20261207T13": [
        "convention_measure_v2_20261207T131818Z_21804_1796649498172408000_1.parquet",
        "gate_load_writer_20261207T133202Z_92742_1796650322052126000_1.parquet",
        "gate_load_writer_20261207T133202Z_92742_1796650322561298000_1.parquet",
        "gate_load_writer_20261207T133217Z_92742_1796650337149460000_1.parquet",
        "gate_load_writer_20261207T133323Z_92742_1796650403363192000_1.parquet",
        "laned_stretch_v10_20261207T131650Z_13432_1796649410377470000_1.parquet",
        "nonum_check_receipt_e3_20261207T131003Z_8167_1796649003913495000_1.parquet",
        "nonum_check_receipt_e3_20261207T131604Z_24748_1796649364531347000_1.parquet",
        "planted_d_open_20261207T134513Z_53087_1796651113325645000_1.parquet",
        "tool3_e4_v3_20261207T133644Z_16630_1796650604693719000_1.parquet",
        "tool3_e4_v3_20261207T133724Z_16630_1796650644245214000_1.parquet",
        "tool3_e4_v3_20261207T133733Z_16631_1796650653994660000_1.parquet",
        "tool3_e4_v3_20261207T133741Z_16630_1796650661831558000_1.parquet",
        "tool3_e4_v3_20261207T133800Z_16631_1796650680175493000_1.parquet",
        "tool3_e4_v3_20261207T133923Z_16630_1796650763496507000_1.parquet",
    ],
    "20261207T14": [
        "census_manifest_v1_20261207T142635Z_47725_1796653595475055000_1.parquet",
        "census_manifest_v1_20261207T142645Z_47724_1796653605933068000_1.parquet",
        "events_v10_build_20261207T142114Z_23623_1796653274474678000_1.parquet",
    ],
}


def copy_real(names, dst):
    """copy named real files into dst, byte for byte; every name must still be in the real folder."""
    assert REAL_LOG.is_dir(), "the real OPENLOG_V9 is not there: %s" % REAL_LOG
    gone = [n for n in names if not (REAL_LOG / n).is_file()]
    assert not gone, "real files left the store: %s" % gone[:3]
    out = []
    for n in names:
        shutil.copyfile(REAL_LOG / n, Path(dst) / n)
        out.append(Path(dst) / n)
    return out


def test_real_example1_hour_20261207T13(tmp_path):
    """ask Example 1 on the real store: the real 11-column file of 20261207T13 and the named real 13-column files of that
    hour pack: every row 13 columns, the 11-column file's rows with run_id and guard null, n_rows = the sum of the files'
    rows (separate recount), pack, tar and ledger equal the recount, no file left. The planted 11- and 13-column files of
    the other tests have the real files' columns and types (REAL DATA rule; string and large_string read alike)."""
    lab = Lab(tmp_path)
    fs = copy_real([REAL_OLD["20261207T13"]] + REAL_NAMES["20261207T13"], lab.log)
    rec = recount_files(fs)
    old = [r for r in rec if r["name"] == REAL_OLD["20261207T13"]][0]
    assert sorted(old["schema"].names) == sorted(OLD_COLS), "the real old file is not the 11 old columns: %s" % (
        old["schema"].names)
    news = [r for r in rec if r["schema"] is not None and sorted(r["schema"].names) == sorted(GUARD_COLS)]
    assert news, "no named real file of 20261207T13 holds the 13 guard columns"
    po = put_parquet(tmp_path, "-c", "20261209T020001Z", old_rows("-c", 2))
    pn = put_parquet(tmp_path, "gate_v3f", "20261209T020002Z", guard_rows("gate_v3f", 2))
    so, sn = pq.ParquetFile(po).schema_arrow, pq.ParquetFile(pn).schema_arrow
    po.unlink()
    pn.unlink()
    assert [(c, plain(so.field(c).type)) for c in OLD_COLS] == [(c, plain(old["schema"].field(c).type)) for c in OLD_COLS]
    assert [(c, plain(sn.field(c).type)) for c in GUARD_COLS] == \
        [(c, plain(news[0]["schema"].field(c).type)) for c in GUARD_COLS]
    rc, text = lab.run("all")
    assert rc == 0, text
    check_hour_packed(lab, "20261207T13", rec)
    pack = pq.ParquetFile(lab.pack_path("20261207T13")).read().to_pylist()
    olds = [r for r in pack if r["src_file"] == REAL_OLD["20261207T13"]]
    assert olds and all(r["run_id"] is None and r["guard"] is None for r in olds)
    row = [x for x in lab.ledger_rows() if x["hour"] == "20261207T13"][0]
    assert (row["n_files"], row["n_rows"]) == (len(fs), sum(len(r["rows"]) for r in rec))
    assert lab.names() == []


def test_real_example3_unreadable_statepay_20261207T17(tmp_path):
    """ask Example 3 on the real store: the real statepay file of 20261207T17 (no parquet footer) and a planted 13-column
    file of that hour -> PACKED, exit 0; the statepay file is a tar member whose sha256 equals the original's, adds no
    rows, and the ledger row names it with reason "unreadable parquet" and its tar member."""
    lab = Lab(tmp_path)
    fs = copy_real([REAL_UNREADABLE["20261207T17"]], lab.log)
    g = put_parquet(lab.log, "gate_v3f", "20261207T171000Z", guard_rows("gate_v3f", 2, hour="20261207T17"))
    rec = recount_files(fs + [g])
    sp = [r for r in rec if r["name"] == REAL_UNREADABLE["20261207T17"]][0]
    assert sp["aside"], "the real statepay file reads as parquet: the ask's Example 3 no longer holds"
    real_sha = hashlib.sha256((REAL_LOG / sp["name"]).read_bytes()).hexdigest()
    assert sp["sha"] == real_sha
    rc, text = lab.run("20261207T17")
    assert rc == 0, text
    check_hour_packed(lab, "20261207T17", rec)
    assert (sp["name"], sp["size"], real_sha) in read_tar(lab.tar_path("20261207T17"))
    row = [x for x in lab.ledger_rows() if x["hour"] == "20261207T17"][0]
    assert (list(row["aside_files"]), list(row["aside_reasons"]), list(row["aside_members"])) == \
        ([sp["name"]], [ASIDE_REASON], [sp["name"]])
    assert row["n_rows"] == 2
    assert (REAL_LOG / sp["name"]).is_file(), "the real store must never be touched"


def test_real_hour_edge_tidy_hours_12_13_14(tmp_path):
    """answers.toml real_days (a log: the hour edge, not the guard day edge) and the V1_1 due rule, on Tidy's real 11-column
    hours: at 20261207T160000Z hour 12 (due 15:00) and hour 13 (due exactly 16:00:00) are PACKED, hour 14 (due 17:00) is
    WAIT with its files in place, no pack or tar for it; at 17:00:00 hour 14 is PACKED too."""
    lab = Lab(tmp_path)
    r12 = recount_files(copy_real([REAL_OLD["20261207T12"]], lab.log))
    r13 = recount_files(copy_real([REAL_OLD["20261207T13"]], lab.log))
    f14 = copy_real([REAL_OLD["20261207T14"]] + REAL_NAMES["20261207T14"], lab.log)
    r14 = recount_files(f14)
    rc, text = lab.run("all", "20261207T160000Z")
    assert rc == 0, text
    check_hour_packed(lab, "20261207T12", r12)
    check_hour_packed(lab, "20261207T13", r13)
    assert all(p.is_file() for p in f14)
    assert not lab.pack_path("20261207T14").exists() and not lab.tar_path("20261207T14").exists()
    assert [x["status"] for x in lab.ledger_rows() if x["hour"] == "20261207T14"] == ["WAIT"]
    rc, text = lab.run("all", "20261207T170000Z")
    assert rc == 0, text
    check_hour_packed(lab, "20261207T14", r14)


def test_real_files_with_planted_jsonl_same_hour_20261207T13(tmp_path):
    """V1_1 real test kept, now without leaving the 11-column file out: the real 11-column and 13-column files of
    20261207T13, a planted 3-line jsonl and a planted unreadable file of that hour pack together; n_files = all files."""
    lab = Lab(tmp_path)
    fs = copy_real([REAL_OLD["20261207T13"]] + REAL_NAMES["20261207T13"][:5], lab.log)
    j = put_jsonl(lab.log, "gate_v3f", "20261207T13", guard_rows("gate_v3f", 3, hour="20261207T13"), pid=31337)
    b = put_bad_parquet(lab.log, "statepay", "20261207T131608Z", "magic")
    rec = recount_files(fs + [j, b])
    rc, text = lab.run("20261207T13")
    assert rc == 0, text
    check_hour_packed(lab, "20261207T13", rec)
    row = [x for x in lab.ledger_rows() if x["hour"] == "20261207T13"][0]
    assert (row["n_files"], row["n_rows"]) == (len(fs) + 2, sum(len(r["rows"]) for r in rec))
