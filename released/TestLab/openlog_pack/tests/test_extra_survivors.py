"""T3 extra tests of openlog_pack: the planted faults the first T3 check left alive (tester, 9 Dec 2026).

Each test names the rule it proves: answers.toml output_row (ledger columns int64 and bool, counts 0 and flags false
when nothing was packed, one printed line saying what the run did, REFUSED on bad settings), decisions.toml (an hour
that cannot be packed is FAIL), the ask Example 2 (an hour not yet due is WAIT, exit 0) and the claims (sha_equal only
when the pack AND the tar both match the bytes). Tools are called on the imported module.
"""
import hashlib

import pyarrow as pa
import pyarrow.parquet as pq
from test_openlog_pack import Lab, guard_rows, put_file

import openlog_pack

HOUR = "20261209T02"  # ask Example 2 hour
STAMP = "20261209T021500Z"
NOW_EX2 = "20261209T104500Z"  # ask Example 2, ruling 1 point 2
LEDGER_INT = ["n_files", "n_rows", "bytes_in", "pack_bytes", "tar_bytes"]  # answers.toml output_row (int64)
LEDGER_BOOL = ["tar_listing_equal", "rows_equal", "sha_equal", "moved"]  # answers.toml output_row (bool)


def test_extra_wait_row_counts_zero_flags_false(tmp_path):
    """answers.toml output_row, L-028: a WAIT hour writes nothing, so its ledger row has bytes_in, pack_bytes and
    tar_bytes 0 (int64, never empty) and every check flag false (bool, never empty)."""
    lab = Lab(tmp_path)
    put_file(lab.log, "gate_v3f", "20261209T091500Z", guard_rows("gate_v3f", 1))
    rc, text = lab.run("20261209T09", NOW_EX2)
    assert rc == 0, text
    rows = lab.ledger_rows()
    assert len(rows) == 1 and rows[0]["status"] == "WAIT"
    row = rows[0]
    assert row["n_files"] == 1
    for c in ("n_rows", "bytes_in", "pack_bytes", "tar_bytes"):
        assert row[c] == 0 and isinstance(row[c], int), c
    for c in LEDGER_BOOL:
        assert row[c] is False, c


def test_extra_refused_row_counts_zero_flags_false(tmp_path):
    """ask Example 3, answers.toml output_row: a REFUSED run has one ledger row with every count 0 and every flag false."""
    lab = Lab(tmp_path, log_name="VIEWERS_LOG")
    rc, text = lab.run("all", NOW_EX2)
    assert rc == 2, text
    rows = lab.ledger_rows()
    assert len(rows) == 1 and rows[0]["status"] == "REFUSED"
    for c in LEDGER_INT:
        assert rows[0][c] == 0 and isinstance(rows[0][c], int), c
    for c in LEDGER_BOOL:
        assert rows[0][c] is False, c


def test_extra_asked_hour_without_files_not_due_waits(tmp_path):
    """ask Example 2, ruling 1 point 2: an asked hour that is not due is WAIT with exit 0, even when LOG_DIR holds no
    file of it; its row has n_files 0."""
    lab = Lab(tmp_path)
    rc, text = lab.run("20261209T10", NOW_EX2)
    assert rc == 0, text
    rows = lab.ledger_rows()
    assert [(r["hour"], r["status"], r["n_files"]) for r in rows] == [("20261209T10", "WAIT", 0)]


def test_extra_bad_settings_prints_refused(tmp_path):
    """answers.toml output_row: exit 2 on bad settings, and the printed line says REFUSED."""
    lab = Lab(tmp_path)
    lab.settings.write_text("LOG_DIR=%s\nPACK_DIR=%s\nTAR_DIR=%s\n" % (lab.log, lab.pack, lab.tar))
    rc, text = lab.run(HOUR)
    assert rc == 2, text
    assert "REFUSED" in text, text


def test_extra_fail_row_counts_are_numbers(tmp_path):
    """answers.toml output_row: bytes_in is int64 on every row, a FAIL from an unreadable file too; it counts the bytes
    of the files read before the failure, never more than the bytes of the hour."""
    lab = Lab(tmp_path)
    good = put_file(lab.log, "a_prog", STAMP, guard_rows("a_prog", 2))
    bad = lab.log / "b_prog_20261209T022000Z_99_1765245600999999999_1.parquet"
    bad.write_bytes(b"PAR1 this is not a parquet file")
    rc, text = lab.run(HOUR)
    assert rc == 1, text
    rows = lab.ledger_rows()
    assert len(rows) == 1 and rows[0]["status"] == "FAIL"
    b = rows[0]["bytes_in"]
    assert isinstance(b, int), b
    assert good.stat().st_size <= b <= good.stat().st_size + bad.stat().st_size


def test_extra_check_differs_is_said(tmp_path):
    """answers.toml output_row: the printed text says what the run did; a FAIL from a check names the check that
    differs (a ROWS field of 2 on a 1-row file: rows_equal, decisions.toml when the originals may leave)."""
    lab = Lab(tmp_path)
    put_file(lab.log, "gate_v3f", STAMP, guard_rows("gate_v3f", 1), rows_in_name=2)
    rc, text = lab.run(HOUR)
    assert rc == 1, text
    assert "rows_equal" in text, text


def test_extra_sha_equal_needs_pack_and_tar(tmp_path):
    """claims 1 and 2: sha_equal is true only when the pack's src_sha256 AND every tar member equal the file bytes; a
    pack with a wrong src_sha256 beside a right tar gives sha_equal false."""
    name = "gate_v3f_%s_4242_1765245600123456789_1.parquet" % STAMP
    data = b"planted bytes of one file"
    sha = hashlib.sha256(data).hexdigest()
    tar_tmp = str(tmp_path / "t.tar.zst.tmp")
    openlog_pack.write_tar(tar_tmp, iter([(name, data, 0)]), lambda _n, _d: None)
    pack_tmp = str(tmp_path / "p.parquet.tmp")
    pq.write_table(pa.table({"src_file": [name], "src_sha256": ["0" * 64]}), pack_tmp)
    files = [(name, len(data), sha, 1, 1)]
    flags = openlog_pack.verify_hour(pack_tmp, tar_tmp, files)
    assert flags["tar_listing_equal"] is True and flags["rows_equal"] is True
    assert flags["sha_equal"] is False
    pq.write_table(pa.table({"src_file": [name], "src_sha256": [sha]}), pack_tmp)
    assert openlog_pack.verify_hour(pack_tmp, tar_tmp, files)["sha_equal"] is True
