"""T2 tests of openlog_pack, written before the code (tester, 9 Dec 2026).

Sources of every rule (named beside each test too):
- the ask: testlab/tools/openlog_pack/ASK.md (Output, Examples 1 to 3, design Steps 1 to 7, Generic, Speed budget)
- answers.toml: command, input, output_row, key_columns, claims
- decisions.toml: when an hour may be packed, which folder, when the originals may leave, which hours get a ledger row,
  how a file is given its hour, what the pack and the tar hold
- ruling 1 (testlab/rulings/openlog_pack_1.md): point 1 the Example 1 counts, point 2 age counted from the hour's end
- ARCHITECTURE.md 6.7: files sorted by name inside an hour, pack rows in that order and file row order

How the tool is called: the one command of answers.toml, "pack --hour HOUR --settings SETTINGS [--now ...]", given to
openlog_pack.main(argv) on the imported module (tests/conftest.py puts src/ on the path); an argparse refusal
(SystemExit) is read as the exit code. Planted files are written the way guard_v9g.flush() writes them
(pd.DataFrame(rows).to_parquet(path, index=False), name PROGRAM_YYYYMMDDTHHMMSSZ_PID_NS_ROWS.parquet), and one test
checks their schema against the keeper's receipts/real_sample_schema.parquet. Only the test_real_* tests read the real
OPENLOG_V9 (a scan capped per hour, never the whole listing or a whole hour, ruling 7 point 1 and ruling 8; they COPY files
into tmp_path; the real folder is never packed: answers.toml command).
"""
import hashlib
import io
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
import pytest
import zstandard
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

REAL_LOG = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/"
                "MODEL1/tool_v4/OPENLOG_V9")  # answers.toml real_days
GUARD_COLS = ["utc", "program", "program_sha16", "pid", "file", "coin", "day", "allowed", "refused", "reason", "via",
              "run_id", "guard"]  # answers.toml input, ruling 1 point 1
SRC_COLS = ["src_file", "src_bytes", "src_sha256"]  # answers.toml output_row
LEDGER_INT = ["n_files", "n_rows", "bytes_in", "pack_bytes", "tar_bytes"]  # answers.toml output_row (int64)
LEDGER_BOOL = ["tar_listing_equal", "rows_equal", "sha_equal", "moved"]  # answers.toml output_row (bool)
RX_HOUR = re.compile(r"_(\d{8}T\d{2})\d{4}Z_")  # decisions.toml how a file is given its hour
RX_AT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")  # answers.toml output_row at_utc
NOW_EX2 = "20261209T104500Z"  # ask Example 2, ruling 1 point 2


# ---------------------------------------------------------------- helpers: planted log files (guard_v9g flush style)
def guard_rows(prog, n, run_id="p4242_1765245600000000000", coin="BTC"):
    """n rows shaped as guard_v9g._log makes them (13 columns, types as stored)."""
    rows = []
    for i in range(n):
        rows.append(dict(utc="2026-12-09T02:15:%02dZ" % (i % 60), program=prog + ".py",
                         program_sha16="0123456789abcdef", pid=4242 + i, file="/x/ONE_PLACE/TABLE/coin=BTC/day=20260105",
                         coin=coin if i % 2 == 0 else "", day="2026-01-05" if i % 2 == 0 else "",
                         allowed=i % 3 != 2, refused=i % 3 == 2, reason="allowed coin-day" if i % 3 != 2 else "r %d" % i,
                         via=("raw", "guard", "header")[i % 3], run_id=run_id, guard="guard_v9g"))
    return rows


def put_file(log_dir, prog, stamp, rows, pid=4242, ns=1765245600123456789, rows_in_name=None):
    """write one planted log file; stamp YYYYMMDDTHHMMSSZ; rows_in_name plants a wrong ROWS field."""
    n = len(rows) if rows_in_name is None else rows_in_name
    p = Path(log_dir) / ("%s_%s_%d_%d_%d.parquet" % (prog, stamp, pid, ns, n))
    pd.DataFrame(rows).to_parquet(p, index=False)
    return p


class Lab:
    """a temp lab: LOG_DIR (named OPENLOG_V9 unless told), PACK_DIR, TAR_DIR and the settings file."""

    def __init__(self, root, log_name="OPENLOG_V9", extra=None, min_age="2"):
        self.root = Path(root)
        self.log = self.root / log_name
        self.pack = self.root / "pack"
        self.tar = self.root / "tar"
        for d in (self.log, self.pack, self.tar):
            d.mkdir(parents=True, exist_ok=True)
        self.settings = self.root / "openlog_pack.env"
        lines = ["LOG_DIR=%s" % self.log, "PACK_DIR=%s" % self.pack, "TAR_DIR=%s" % self.tar, "MIN_AGE_H=%s" % min_age]
        lines += list(extra or [])
        self.settings.write_text("\n".join(lines) + "\n")

    def run(self, hour, now=NOW_EX2):
        argv = ["pack", "--hour", hour, "--settings", str(self.settings)]
        if now is not None:
            argv += ["--now", now]
        return run_tool(argv)

    def pack_path(self, hour):
        """answers.toml output_row: PACK_DIR/day=YYYYMMDD/hour=HH.parquet"""
        return self.pack / ("day=%s" % hour[:8]) / ("hour=%s.parquet" % hour[9:11])

    def tar_path(self, hour):
        """answers.toml output_row: TAR_DIR/OPENLOG_V9_YYYYMMDDTHH.tar.zst"""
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
        """every file under PACK_DIR and TAR_DIR except the ledger (relative names)"""
        found = []
        for base in (self.pack, self.tar):
            for d, _, fs in os.walk(base):
                for f in fs:
                    rel = os.path.relpath(os.path.join(d, f), self.root)
                    if rel != os.path.join("pack", "PACK_LEDGER.parquet"):
                        found.append(rel)
        return sorted(found)


def run_tool(argv):
    """openlog_pack.main(argv) in-process (imported lazily so a planted check runs first) -> (exit code, text)."""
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


# ---------------------------------------------------------------- helpers: the separate recount (different code)
def recount_files(paths):
    """per file, in name order: base name, bytes, sha256 hex, and its rows read from the bytes."""
    got = []
    for p in sorted(paths, key=lambda q: Path(q).name):
        b = Path(p).read_bytes()
        t = pq.ParquetFile(pa.BufferReader(b)).read()
        got.append(dict(name=Path(p).name, size=len(b), sha=hashlib.sha256(b).hexdigest(), table=t))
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


def check_hour_packed(lab, hour, rec):
    """the whole recount of one PACKED hour: pack, tar, ledger row, LOG_DIR (claims 1 to 3)."""
    n_rows = sum(r["table"].num_rows for r in rec)
    # pack (answers.toml output_row, ARCHITECTURE 6.7 order)
    pp = lab.pack_path(hour)
    assert pp.is_file(), "no pack at %s" % pp
    pack = pq.ParquetFile(pp).read()
    assert sorted(pack.column_names) == sorted(GUARD_COLS + SRC_COLS)
    assert pack.num_rows == n_rows
    for c in GUARD_COLS:
        src_type = rec[0]["table"].schema.field(c).type
        assert pack.schema.field(c).type == src_type, "column %s not as stored" % c
        want = []
        for r in rec:
            want += r["table"].column(c).to_pylist()
        assert pack.column(c).to_pylist() == want, "column %s differs from the rows as stored" % c
    want_f, want_b, want_s = [], [], []
    for r in rec:
        k = r["table"].num_rows
        want_f += [r["name"]] * k
        want_b += [r["size"]] * k
        want_s += [r["sha"]] * k
    assert pack.schema.field("src_bytes").type == pa.int64()
    assert pack.column("src_file").to_pylist() == want_f
    assert pack.column("src_bytes").to_pylist() == want_b
    assert pack.column("src_sha256").to_pylist() == want_s
    assert len(set(pack.column("src_file").to_pylist())) == len(rec)
    # tar (claim 2)
    tp = lab.tar_path(hour)
    assert tp.is_file(), "no tar at %s" % tp
    members = read_tar(tp)
    assert sorted(members) == sorted((r["name"], r["size"], r["sha"]) for r in rec)
    # ledger row (claim 3)
    rows = [x for x in lab.ledger_rows() if x["hour"] == hour and x["status"] == "PACKED"]
    assert len(rows) == 1, "one PACKED ledger row per hour"
    row = rows[0]
    assert row["n_files"] == len(rec)
    assert row["n_rows"] == n_rows
    assert row["bytes_in"] == sum(r["size"] for r in rec)
    assert row["pack_bytes"] == pp.stat().st_size
    assert row["tar_bytes"] == tp.stat().st_size
    for c in LEDGER_BOOL:
        assert row[c] is True, c
    assert RX_AT.match(row["at_utc"])
    # originals gone (claim 3)
    left = []
    for n in lab.names():
        m = RX_HOUR.search(n)
        if m and m.group(1) == hour:
            left.append(n)
    assert left == [], "files of hour %s left in LOG_DIR" % hour


def no_out(lab):
    """nothing written but the ledger: no pack, no tar, no .tmp left"""
    assert lab.out_files() == []


@pytest.fixture
def lab(tmp_path):
    return Lab(tmp_path)


# ---------------------------------------------------------------- known answers
def test_known_planted_hour_counts(lab):
    """claim 1, ask Example 1 shape: 3 files of hour 20261209T02 with 1, 2 and 1 rows -> n_files 3, n_rows 4, PACKED."""
    files = [put_file(lab.log, "gate_v3f", "20261209T020001Z", guard_rows("gate_v3f", 1)),
             put_file(lab.log, "proof_sequence_reader_v0_18", "20261209T023000Z",
                      guard_rows("proof_sequence_reader_v0_18", 2), pid=777),
             put_file(lab.log, "keeper", "20261209T025959Z", guard_rows("keeper", 1), pid=9)]
    rec = recount_files(files)
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T02", rec)
    row = [x for x in lab.ledger_rows() if x["hour"] == "20261209T02"][0]
    assert (row["n_files"], row["n_rows"]) == (3, 4)
    assert lab.names() == []


def test_known_example2_pack_all_at_1045(lab):
    """ask Example 2, ruling 1 point 2 and ruling 2: pack all at 10:45Z packs hours up to and including 20261209T07;
    08, 09 and 10 are WAIT, nothing written or moved for them; exit 0."""
    hours = ["20261209T05", "20261209T06", "20261209T07", "20261209T08", "20261209T09", "20261209T10"]
    files = {}
    for i, h in enumerate(hours):
        files[h] = [put_file(lab.log, "gate_v3f", h + "1200Z", guard_rows("gate_v3f", 1), pid=100 + i)]
    recs = {h: recount_files(files[h]) for h in hours}
    rc, text = lab.run("all", NOW_EX2)
    assert rc == 0, text
    for h in hours[:3]:
        check_hour_packed(lab, h, recs[h])
    led = lab.ledger_rows()
    for h in hours[3:]:
        st_h = [x["status"] for x in led if x["hour"] == h]
        assert st_h == ["WAIT"], (h, st_h)
        assert [x["moved"] for x in led if x["hour"] == h] == [False]
        assert not lab.pack_path(h).exists() and not lab.tar_path(h).exists()
        assert files[h][0].is_file()
    assert sorted(x["hour"] for x in led) == sorted(hours)


def test_known_current_hour_wait(lab):
    """ask Example 2: pack <the current UTC hour> and the hour before -> WAIT, nothing written or moved, exit 0."""
    a = put_file(lab.log, "gate_v3f", "20261209T101500Z", guard_rows("gate_v3f", 1))
    b = put_file(lab.log, "gate_v3f", "20261209T091500Z", guard_rows("gate_v3f", 1), pid=5)
    for h in ("20261209T10", "20261209T09"):
        rc, text = lab.run(h, NOW_EX2)
        assert rc == 0, text
    led = lab.ledger_rows()
    assert sorted((x["hour"], x["status"]) for x in led) == [("20261209T09", "WAIT"), ("20261209T10", "WAIT")]
    assert a.is_file() and b.is_file()
    no_out(lab)


def test_known_example3_refused(tmp_path):
    """ask Example 3, decisions.toml which folder: LOG_DIR VIEWERS_LOG -> REFUSED, a message saying only OPENLOG_V9 is
    packed, exit 2, nothing packed or moved, one REFUSED ledger row with the asked hour value (answers.toml output_row)."""
    lab = Lab(tmp_path, log_name="VIEWERS_LOG")
    f = put_file(lab.log, "gate_v3f", "20261209T021500Z", guard_rows("gate_v3f", 1))
    rc, text = lab.run("all", NOW_EX2)
    assert rc == 2, text
    assert "OPENLOG_V9" in text and "only" in text.lower(), text
    assert f.is_file()
    no_out(lab)
    led = lab.ledger_rows()
    assert [(x["hour"], x["status"], x["moved"]) for x in led] == [("all", "REFUSED", False)]


def test_known_rerun_skips_packed_hour(lab):
    """decisions.toml which hours get a ledger row, ARCHITECTURE F7: an hour already PACKED is skipped by a later run with
    no new ledger row; a later file with that hour stamp is left in place and the pack is not rewritten."""
    put_file(lab.log, "gate_v3f", "20261209T021500Z", guard_rows("gate_v3f", 1))
    rc, text = lab.run("all", NOW_EX2)
    assert rc == 0, text
    pack_bytes = lab.pack_path("20261209T02").read_bytes()
    late = put_file(lab.log, "gate_v3f", "20261209T024500Z", guard_rows("gate_v3f", 2), pid=6)
    rc, text = lab.run("all", "20261209T114500Z")
    assert rc == 0, text
    assert [x["status"] for x in lab.ledger_rows() if x["hour"] == "20261209T02"] == ["PACKED"]
    assert late.is_file()
    assert lab.pack_path("20261209T02").read_bytes() == pack_bytes


def test_known_same_pack_every_time(tmp_path):
    """ARCHITECTURE N5 and 6.7: the same files give the same pack rows in the same order (files sorted by name)."""
    packs = []
    for k in ("a", "b"):
        lab = Lab(tmp_path / k)
        put_file(lab.log, "zeta_tool", "20261209T020500Z", guard_rows("zeta_tool", 2), pid=1)
        put_file(lab.log, "alpha_tool", "20261209T025000Z", guard_rows("alpha_tool", 3), pid=2)
        rc, text = lab.run("20261209T02")
        assert rc == 0, text
        packs.append(pq.ParquetFile(lab.pack_path("20261209T02")).read())
    assert packs[0].equals(packs[1])
    assert packs[0].column("src_file").to_pylist()[0].startswith("alpha_tool_")


def test_known_hour_edges_by_name_stamp(lab):
    """decisions.toml how a file is given its hour, answers.toml real_days: HH:59:59 belongs to HH, HH+1:00:00 to the
    next hour; 23:59:59 of 8 Dec lands in day=20261208/hour=23 and 00:00:00 of 9 Dec stays as its own (WAIT) hour."""
    last = put_file(lab.log, "a_b_c", "20261208T235959Z", guard_rows("a_b_c", 1))
    first = put_file(lab.log, "a_b_c", "20261209T000000Z", guard_rows("a_b_c", 1), pid=2)
    rec = recount_files([last])
    rc, text = lab.run("all", "20261209T020000Z")  # 23:00 + 1 h + 2 h = 02:00 (due); 00 is due at 03:00
    assert rc == 0, text
    check_hour_packed(lab, "20261208T23", rec)
    assert first.is_file()
    assert not lab.pack_path("20261209T00").exists()
    assert [x["status"] for x in lab.ledger_rows() if x["hour"] == "20261209T00"] == ["WAIT"]


# ---------------------------------------------------------------- the cut-off (MIN_AGE_H from the hour's end)
def test_cutoff_exactly_due(lab):
    """ruling 1 point 2: hour 20261209T07 is due when now >= 07:00 + 1 h + 2 h = 10:00:00Z -> PACKED at 10:00:00Z."""
    f = put_file(lab.log, "gate_v3f", "20261209T075959Z", guard_rows("gate_v3f", 1))
    rec = recount_files([f])
    rc, text = lab.run("20261209T07", "20261209T100000Z")
    assert rc == 0, text
    check_hour_packed(lab, "20261209T07", rec)


def test_cutoff_one_second_before(lab):
    """ruling 1 point 2: one second before the hour's end + 2 h -> WAIT, nothing written or moved (a WAIT is not a case,
    L-028: no pack, no tar)."""
    f = put_file(lab.log, "gate_v3f", "20261209T070000Z", guard_rows("gate_v3f", 1))
    rc, text = lab.run("20261209T07", "20261209T095959Z")
    assert rc == 0, text
    assert [(x["hour"], x["status"], x["moved"]) for x in lab.ledger_rows()] == [("20261209T07", "WAIT", False)]
    assert f.is_file()
    no_out(lab)


# ---------------------------------------------------------------- planted wrong inputs
def test_planted_unreadable_file_fails_hour(lab):
    """design Generic, SCOPE Not its job, answers.toml output_row: an hour holding an unreadable file is FAIL, exit 1,
    nothing moved, no pack or tar or .tmp left."""
    good = put_file(lab.log, "gate_v3f", "20261209T021500Z", guard_rows("gate_v3f", 1))
    bad = Path(lab.log) / "gate_v3f_20261209T022000Z_99_1765245600999999999_1.parquet"
    bad.write_bytes(b"PAR1 this is not a parquet file")
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (good, bad)}
    rc, text = lab.run("20261209T02")
    assert rc == 1, text
    after = {n: hashlib.sha256((lab.log / n).read_bytes()).hexdigest() for n in lab.names()}
    assert after == before
    no_out(lab)
    led = lab.ledger_rows()
    assert [(x["hour"], x["status"], x["moved"]) for x in led] == [("20261209T02", "FAIL", False)]


def test_planted_rows_field_differs_fails(lab):
    """decisions.toml when the originals may leave: pack rows must equal the sum of the ROWS field of the names; a file
    named _2 that holds 1 row makes the hour FAIL, nothing moved, exit 1."""
    f = put_file(lab.log, "gate_v3f", "20261209T021500Z", guard_rows("gate_v3f", 1), rows_in_name=2)
    rc, text = lab.run("20261209T02")
    assert rc == 1, text
    assert f.is_file()
    no_out(lab)
    assert [x["status"] for x in lab.ledger_rows()] == ["FAIL"]


def test_planted_bad_hour_beside_good_hour(lab):
    """claims 3 and 4: in pack all a FAIL hour does not stop a good hour; the good one is PACKED, the bad one moves
    nothing, exit 1 (answers.toml output_row: 1 on any FAIL)."""
    good = put_file(lab.log, "gate_v3f", "20261209T011500Z", guard_rows("gate_v3f", 2))
    bad = Path(lab.log) / "gate_v3f_20261209T021500Z_99_1765245600999999999_1.parquet"
    bad.write_bytes(b"\x00" * 64)
    rec = recount_files([good])
    rc, text = lab.run("all")
    assert rc == 1, text
    check_hour_packed(lab, "20261209T01", rec)
    assert bad.is_file()
    assert not lab.pack_path("20261209T02").exists() and not lab.tar_path("20261209T02").exists()
    assert [x["status"] for x in lab.ledger_rows() if x["hour"] == "20261209T02"] == ["FAIL"]


def test_planted_other_folder_name_refused_even_if_empty(tmp_path):
    """decisions.toml which folder: any base name but OPENLOG_V9 (here OPENLOG_V8) is REFUSED, exit 2."""
    lab = Lab(tmp_path, log_name="OPENLOG_V8")
    f = put_file(lab.log, "gate_v3f", "20261209T021500Z", guard_rows("gate_v3f", 1))
    rc, text = lab.run("20261209T02")
    assert rc == 2, text
    assert f.is_file()
    no_out(lab)
    assert [x["status"] for x in lab.ledger_rows()] == ["REFUSED"]


def test_planted_bad_hour_text_exit_2(lab):
    """answers.toml command and output_row: HOUR is YYYYMMDDTHH or all; anything else is a bad call, exit 2."""
    f = put_file(lab.log, "gate_v3f", "20261209T021500Z", guard_rows("gate_v3f", 1))
    rc, text = lab.run("2026120902")
    assert rc == 2, text
    assert f.is_file()
    no_out(lab)


def test_planted_unknown_settings_key_exit_2(tmp_path):
    """ARCHITECTURE 10 (unknown keys refused) and answers.toml output_row (2 on bad settings): nothing packed or moved."""
    lab = Lab(tmp_path, extra=["DELETE_AFTER=1"])
    f = put_file(lab.log, "gate_v3f", "20261209T021500Z", guard_rows("gate_v3f", 1))
    rc, text = lab.run("20261209T02")
    assert rc == 2, text
    assert f.is_file()
    no_out(lab)


# ---------------------------------------------------------------- recount by separate code
def test_recount_two_hours_many_programs(lab):
    """claims 1, 2 and 7: files of several programs (underscores, many rows) over two hours: a separate recount of rows,
    sizes and sha256 per file equals the pack, the tar and the ledger of each hour."""
    by_hour = {"20261208T14": [], "20261207T13": []}
    progs = ["proof_sequence_reader_v0_18", "gate_v3f", "news_class_v1_6", "x"]
    for h in by_hour:
        for i, prog in enumerate(progs):
            stamp = "%s%02d%02dZ" % (h, (i * 13) % 60, (i * 7) % 60)
            by_hour[h].append(put_file(lab.log, prog, stamp, guard_rows(prog, i + 1, run_id="r%d" % i), pid=10 + i,
                                       ns=1765000000000000000 + i))
    recs = {h: recount_files(fs) for h, fs in by_hour.items()}
    rc, text = lab.run("all")
    assert rc == 0, text
    for h, rec in recs.items():
        check_hour_packed(lab, h, rec)
    assert lab.names() == []


def test_recount_empty_text_cells_kept(lab):
    """ARCHITECTURE 5.4, ask Never recompute: empty guard text cells (coin, day) are kept as stored, never filled."""
    rows = guard_rows("gate_v3f", 4)
    f = put_file(lab.log, "gate_v3f", "20261209T021500Z", rows)
    rc, text = lab.run("20261209T02")
    assert rc == 0, text
    pack = pq.ParquetFile(lab.pack_path("20261209T02")).read()
    assert pack.column("coin").to_pylist() == [r["coin"] for r in rows]
    assert pack.column("day").to_pylist() == [r["day"] for r in rows]
    assert "" in pack.column("coin").to_pylist()
    assert not f.exists()


# ---------------------------------------------------------------- rules that always hold (hypothesis)
HOUR0 = datetime(2026, 12, 9, 0, 0, 0, tzinfo=timezone.utc)
PROGS = ["gate_v3f", "proof_sequence_reader_v0_18", "a", "news_drift_v1_1", "k"]


@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(plan=st.lists(st.tuples(st.integers(0, 5), st.integers(0, 3599), st.integers(1, 3), st.sampled_from(PROGS)),
                     min_size=1, max_size=8),
       now_min=st.integers(150, 600))
def test_property_due_hours_packed_rest_wait(plan, now_min):
    """ruling 1 point 2 and decisions.toml: for any files and any now, an hour is PACKED exactly when now >= its end +
    2 h, and then holds all its rows and leaves no file; every other hour is WAIT with its files in place; exit 0."""
    now = HOUR0 + timedelta(minutes=now_min)
    with tempfile.TemporaryDirectory() as d:
        lab = Lab(d)
        files = {}
        for i, (h, sec, n, prog) in enumerate(plan):
            t = HOUR0 + timedelta(hours=h, seconds=sec)
            stamp = t.strftime("%Y%m%dT%H%M%SZ")
            p = put_file(lab.log, prog, stamp, guard_rows(prog, n), pid=1000 + i, ns=1765000000000000000 + i)
            files.setdefault(t.strftime("%Y%m%dT%H"), []).append(p)
        recs = {h: recount_files(fs) for h, fs in files.items()}
        rc, text = lab.run("all", now.strftime("%Y%m%dT%H%M%SZ"))
        assert rc == 0, text
        led = lab.ledger_rows()
        for h, fs in files.items():
            start = datetime.strptime(h, "%Y%m%dT%H").replace(tzinfo=timezone.utc)
            due = now >= start + timedelta(hours=3)
            if due:
                check_hour_packed(lab, h, recs[h])
            else:
                assert [x["status"] for x in led if x["hour"] == h] == ["WAIT"]
                assert all(p.is_file() for p in fs)
                assert not lab.pack_path(h).exists()


@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(name=st.text(alphabet="abcdefghijklmnopqrstuvwxyz_", min_size=1, max_size=30).filter(
    lambda s: not s.startswith("_") and not s.endswith("_")),
    n=st.integers(1, 5))
def test_property_any_program_name_packed_whole(name, n):
    """decisions.toml how a file is given its hour: any program name (underscores too) and any row count is packed whole
    under the hour of its stamp, with its program cell as stored."""
    with tempfile.TemporaryDirectory() as d:
        lab = Lab(d)
        f = put_file(lab.log, name, "20261209T024242Z", guard_rows(name, n))
        rec = recount_files([f])
        rc, text = lab.run("all")
        assert rc == 0, text
        check_hour_packed(lab, "20261209T02", rec)


# ---------------------------------------------------------------- speed
def test_speed_planted_hour_at_the_design_rate(lab):
    """ask Speed budget: 300 s for one hour of 240137 files (ruling 1 point 1); at that same rate 4800 one-row files
    must be packed, tarred and verified within 300 * 4800 / 240137 = 6.0 s.
    Ruling 12 (testlab/rulings/openlog_pack_12.md): the timed part runs 3 times, each on a fresh planted lab, and the
    fastest of the 3 is held to the unchanged limit; every run must still pack the whole hour."""
    n = 4800
    one = put_file(lab.log, "gate_v3f", "20261209T020000Z", guard_rows("gate_v3f", 1), pid=1, ns=1)
    data = one.read_bytes()
    one.unlink()
    limit = 300.0 * n / 240137
    times = []
    for k in range(3):  # ruling 12: best of 3
        this = lab if k == 0 else Lab(lab.root / ("again%d" % k))
        for i in range(n):
            stamp = "20261209T02%02d%02dZ" % ((i // 60) % 60, i % 60)
            (this.log / ("gate_v3f_%s_%d_%d_1.parquet" % (stamp, 100000 + i, 1765000000000000000 + i))).write_bytes(data)
        t0 = time.perf_counter()
        rc, text = this.run("20261209T02")
        times.append(time.perf_counter() - t0)
        assert rc == 0, text
        row = this.ledger_rows()[0]
        assert (row["status"], row["n_files"], row["n_rows"]) == ("PACKED", n, n)
    took = min(times)
    assert took <= limit, "best of 3 took %.2f s (all: %s), limit %.2f s" % (
        took, ", ".join("%.2f" % t for t in times), limit)


# ---------------------------------------------------------------- ledger schema
def test_known_ledger_columns_and_types(lab):
    """answers.toml output_row: the ledger columns and types (hour, status, at_utc text; counts int64; flags bool)."""
    put_file(lab.log, "gate_v3f", "20261209T021500Z", guard_rows("gate_v3f", 1))
    put_file(lab.log, "gate_v3f", "20261209T101500Z", guard_rows("gate_v3f", 1), pid=2)
    rc, text = lab.run("all")
    assert rc == 0, text
    led = lab.ledger()
    names = set(led.column_names)
    assert names == set(["hour", "status", "at_utc"] + LEDGER_INT + LEDGER_BOOL)
    for c in LEDGER_INT:
        assert led.schema.field(c).type == pa.int64(), c
    for c in LEDGER_BOOL:
        assert led.schema.field(c).type == pa.bool_(), c
    for c in ("hour", "status", "at_utc"):
        assert pa.types.is_string(led.schema.field(c).type) or pa.types.is_large_string(led.schema.field(c).type), c
    assert sorted(x["status"] for x in led.to_pylist()) == ["PACKED", "WAIT"]


# ---------------------------------------------------------------- real hours (copied into tmp_path, never packed in place)


REAL_CAP = 2000  # ruling 7 point 2 (the cap of the 2,000-file real test, below by ruling 9)


def capped_real_names(hours, cap=REAL_CAP):
    """ruling 7 point 1 and ruling 8: never the whole OPENLOG_V9 listing. os.scandir that keeps at most cap names of
    each asked hour and stops once every asked hour has cap; the names of each hour sorted (ARCHITECTURE 6.7)."""
    assert REAL_LOG.is_dir(), "the real OPENLOG_V9 is not there: %s" % REAL_LOG
    got = {h: [] for h in hours}
    with os.scandir(REAL_LOG) as it:
        for e in it:
            m = RX_HOUR.search(e.name)
            if m and m.group(1) in got and e.name.endswith(".parquet") and len(got[m.group(1)]) < cap:
                got[m.group(1)].append(e.name)
                if all(len(v) >= cap for v in got.values()):
                    break
    return {h: sorted(v) for h, v in got.items()}


def copy_real(names, dst):
    out = []
    for n in names:
        shutil.copyfile(REAL_LOG / n, Path(dst) / n)
        out.append(Path(dst) / n)
    return out


def rows_field(name):
    return int(name[:-len(".parquet")].rsplit("_", 1)[1])


def test_real_example1_hour_20261209T02(tmp_path):
    """ask Example 1 at the size ruling 7 point 2 allows. Ruling 8 asked this test removed, and the keeper refuses a
    dropped test in a reopened file (k check 9 Dec 13:5xZ), so it is changed instead: 2,000 real files of hour
    20261209T02 (capped scan, ruling 7 points 1-2), packed at 10:45Z: PACKED with n_files and n_rows 2000 and bytes_in
    the sum of their sizes, rows, sha and tar listing equal, the pack 2000 rows of 2000 distinct src_file, the tar the
    same names and sizes, no file of the hour left. The whole-hour counts 240137 / 240137 / 1901303061 and the 300 s an
    hour are checked at V1 only (ruling 7 point 3)."""
    lab = Lab(tmp_path)
    names = capped_real_names(("20261209T02",))["20261209T02"]
    assert len(names) == REAL_CAP, "only %d files of hour 20261209T02 found" % len(names)
    copied = copy_real(names, lab.log)
    sizes = {p.name: p.stat().st_size for p in copied}
    rc, text = lab.run("20261209T02", NOW_EX2)
    assert rc == 0, text
    row = [x for x in lab.ledger_rows() if x["hour"] == "20261209T02"][0]
    assert (row["n_files"], row["n_rows"], row["bytes_in"]) == (REAL_CAP, REAL_CAP, sum(sizes.values()))
    assert (row["rows_equal"], row["sha_equal"], row["tar_listing_equal"], row["moved"]) == (True, True, True, True)
    assert row["status"] == "PACKED"
    pf = pq.ParquetFile(lab.pack_path("20261209T02"))
    assert pf.metadata.num_rows == REAL_CAP
    assert len(set(pf.read(columns=["src_file"]).column("src_file").to_pylist())) == REAL_CAP
    members = read_tar(lab.tar_path("20261209T02"))
    assert sorted((m[0], m[1]) for m in members) == sorted(sizes.items())
    assert not [n for n in lab.names() if re.search(r"_20261209T02\d{4}Z_", n)]


def test_real_generic_hours_20261208T14_20261207T13(tmp_path):
    """design Generic: the two real hours outside the examples, at most 2,000 files of each (ruling 7 points 1-2, ruling 8:
    no whole listing, no whole hour) copied into tmp_path/OPENLOG_V9;
    a separate recount of rows, columns as stored, sizes and sha256 equals the pack, tar and ledger of each hour.
    Probe at T2 (9 Dec 12:5xZ, this test's listing): 20261208T14 holds 8403 files and 20261207T13 15171, every file
    1 row by its ROWS field, and no proof_sequence_reader_v0_18 file, though the design's Generic names both; so the
    real test asks only for a program name with underscores (as stored, e.g. gate_v3f) and the file of more than 1 row
    and proof_sequence_reader_v0_18 are covered by the planted tests (test_recount_two_hours_many_programs).
    Dispute 9 Dec 12:53Z (builder, proof/real_hour_20261207T13_first_file_has_11_columns.py): 20261207T13 also holds
    files of 11 columns (no run_id, no guard; an older guard wrote them). decisions.toml 'what the pack and the tar hold'
    names only the 13 guard columns, and nothing says what to do with an 11-column file: that is the owner's question,
    so this test copies whole only the real files that hold all 13 guard columns (as stored, any string type)."""
    lab = Lab(tmp_path)
    recs = {}
    picked_all = []
    real = capped_real_names(("20261208T14", "20261207T13"))
    for h in ("20261208T14", "20261207T13"):
        names = real[h]
        assert names, "no real file of hour %s" % h
        rec_all = recount_files(copy_real(names, lab.log))
        rec = []
        for r in rec_all:
            if set(GUARD_COLS) <= set(r["table"].column_names):
                rec.append(r)
            else:
                (lab.log / r["name"]).unlink()  # a file older than the 13 guard columns: not in this test (dispute)
        assert rec, "no real file of hour %s holds the 13 guard columns" % h
        picked_all += [r["name"] for r in rec]
        recs[h] = rec
    progs = set(n[:RX_HOUR.search(n).start()] for n in picked_all)
    assert any("_" in p for p in progs), "no real program name with underscores: %r" % sorted(progs)[:20]
    # the planted files of the other tests copy the real schema (the REAL DATA rule): same names and types as a real file
    real_schema = recs["20261208T14"][0]["table"].schema
    planted = put_file(tmp_path, "gate_v3f", "20261209T020001Z", guard_rows("gate_v3f", 2))
    planted_schema = pq.ParquetFile(planted).schema_arrow
    assert [(f.name, f.type) for f in planted_schema] == [(f.name, f.type) for f in real_schema]
    planted.unlink()
    rc, text = lab.run("all", NOW_EX2)
    assert rc == 0, text
    for h, rec in recs.items():
        check_hour_packed(lab, h, rec)
    assert lab.names() == []


def test_real_day_edge_20261208T23_20261209T00(tmp_path):
    """answers.toml real_days (the hour, not the guard day edge, applies to a log): 50 real files of hour
    20261208T23 and 50 of 20261209T00 (the first 50 of each the capped scan meets, sorted: ruling 7 point 1 and
    ruling 8 refuse the whole listing a "last 50" would need); pack all at 20261209T020000Z packs 23 into
    day=20261208/hour=23 (due exactly at 02:00) and leaves 00 WAIT (due at 03:00) with its files in place."""
    lab = Lab(tmp_path)
    real = capped_real_names(("20261208T23", "20261209T00"), cap=50)
    late = real["20261208T23"]
    early = real["20261209T00"]
    assert late and early, "the real hours 20261208T23 and 20261209T00 are needed"
    rec = recount_files(copy_real(late, lab.log))
    kept = copy_real(early, lab.log)
    rc, text = lab.run("all", "20261209T020000Z")
    assert rc == 0, text
    check_hour_packed(lab, "20261208T23", rec)
    assert all(p.is_file() for p in kept)
    assert not lab.pack_path("20261209T00").exists()
    assert [x["status"] for x in lab.ledger_rows() if x["hour"] == "20261209T00"] == ["WAIT"]


# ---------------------------------------------------------------- ruling 7 real test, moved here unchanged by ruling 9
# Source: testlab/rulings/openlog_pack_7.md point 2, moved from tests/test_real_ruling7.py by
# testlab/rulings/openlog_pack_9.md point 1 (and ruling 10). A full name order of the whole hour would need the full
# listing that point 1 refuses, so "the first 2,000 in name order" is read as: the first 2,000 names of the hour the scan
# meets, then sorted by name (ARCHITECTURE 6.7 order).
HOUR = "20261209T02"  # ask Example 1, ruling 7 point 2
CAP = 2000  # ruling 7 point 2


def first_names_of_hour(hour, cap):
    """os.scandir over the real OPENLOG_V9 that stops once cap names of the hour are found (ruling 7 point 2)."""
    got = []
    with os.scandir(REAL_LOG) as it:
        for e in it:
            m = RX_HOUR.search(e.name)
            if m and m.group(1) == hour and e.name.endswith(".parquet"):
                got.append(e.name)
                if len(got) >= cap:
                    break
    return sorted(got)


def test_real_ruling7_first_2000_files_of_20261209T02(tmp_path):
    """ruling 7 point 2: 2,000 real files of hour 20261209T02 copied into tmp_path/OPENLOG_V9 and packed at 10:45Z
    (ask Example 2 now, so the hour is due): PACKED with n_files 2000, n_rows 2000, bytes_in the sum of their sizes,
    every file readable with the 13 columns of ruling 1 point 1, and pack, tar and ledger equal to the separate recount."""
    assert REAL_LOG.is_dir(), "the real OPENLOG_V9 is not there: %s" % REAL_LOG
    names = first_names_of_hour(HOUR, CAP)
    assert len(names) == CAP, "only %d files of hour %s found" % (len(names), HOUR)
    lab = Lab(tmp_path)
    copied = []
    for n in names:
        shutil.copyfile(REAL_LOG / n, lab.log / n)
        copied.append(Path(lab.log) / n)
    rec = recount_files(copied)  # 0 unreadable: every file reads with pyarrow here
    assert len(rec) == CAP
    for r in rec:
        assert r["table"].column_names == GUARD_COLS, (r["name"], r["table"].column_names)  # ruling 1 point 1
    want_rows = sum(r["table"].num_rows for r in rec)
    want_bytes = sum(r["size"] for r in rec)
    assert want_rows == CAP  # ruling 7 point 2: n_rows 2000 (every real file of this hour holds 1 row, ruling 1)
    rc, text = lab.run(HOUR, NOW_EX2)
    assert rc == 0, text
    check_hour_packed(lab, HOUR, rec)
    row = [x for x in lab.ledger_rows() if x["hour"] == HOUR][0]
    assert row["status"] == "PACKED"
    assert (row["n_files"], row["n_rows"], row["bytes_in"]) == (CAP, CAP, want_bytes)
    assert (row["rows_equal"], row["sha_equal"], row["tar_listing_equal"], row["moved"]) == (True, True, True, True)
    assert len(read_tar(lab.tar_path(HOUR))) == CAP
    assert lab.names() == []
