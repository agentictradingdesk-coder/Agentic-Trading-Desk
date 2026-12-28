"""T2 real tests of tidy_drive_notes_only (tester5, 2026-12-10): the tool on the real_sample stores as they are.

real_sample (B5): ${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/receipts/HOLD_20261209T174835Z.tsv and
${HOME_DIR}/dev/AI_Trading_Team/approved/tidy/YES_owner_20261209T174835Z.tsv. Both are read byte for byte (the YES file's
"# owner's yes ..." first line, the HOLD receipt's ten columns with no keep column). Only the am3 row is kept and the drive
prefix ${DATA_DRIVE} is swapped for the planted drive, so nothing touches ${DATA_DRIVE} (card R6).
"""
import os

from test_tidy_drive_notes_only import ARCH, OLD, PARQ, Lab, read_tsv, status_of

REAL_HOLD = "${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/receipts/HOLD_20261209T174835Z.tsv"
REAL_YES = "${HOME_DIR}/dev/AI_Trading_Team/approved/tidy/YES_owner_20261209T174835Z.tsv"
REAL_STAMP = "20261209T174835Z"
DRIVE = "${DATA_DRIVE}"
AM3 = "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/am3"


def real_lines(path, keep=None):
    """The real file's lines: every # line and the header, then the am3 row only; keep appended when given."""
    with open(path) as f:
        lines = f.read().splitlines()
    out, head_seen = [], False
    for x in lines:
        if x.startswith("#"):
            out.append(x)
        elif not head_seen:
            head_seen = True
            out.append(x + ("\tkeep" if keep is not None else ""))
        elif x.split("\t")[0] == AM3:
            out.append(x + (f"\t{keep}" if keep is not None else ""))
    return out


def remap(lines, lab, stamp=None):
    txt = "\n".join(lines) + "\n"
    if stamp:
        txt = txt.replace(REAL_STAMP + "/", stamp + "/").replace("_HOLD_TIDY_" + REAL_STAMP, "_HOLD_TIDY_" + stamp)
    return txt.replace(DRIVE, lab.drv)


def test_real_yes_file_columns_as_stored():
    lines = real_lines(REAL_YES)
    assert lines[0].startswith("#")
    assert lines[1].split("\t") == ["path", "owner", "said_utc", "said_by", "source"]
    assert len(lines) == 3 and lines[2].split("\t")[2] == "2026-12-09T17:48Z"
    head = real_lines(REAL_HOLD)[0].split("\t")
    assert head == ["path", "hold_path", "bytes", "files", "newest_utc", "owner", "said_utc", "said_by", "yes_file", "status"]
    lab = Lab()   # the tool must exist for a real test to pass
    lab.done()


def real_yes_in_lab(lab, keep=None):
    name = os.path.basename(REAL_YES)
    p = os.path.join(lab.lab, "approved", "tidy", name)
    with open(p, "w") as f:
        f.write(remap(real_lines(REAL_YES, keep=keep), lab))
    return p


def test_real_yes_file_with_keep_notes_holds_and_purges_notes_only():
    lab = Lab()
    try:
        lab.plant_examples()
        y = real_yes_in_lab(lab, keep="notes")
        h = lab.run("hold", y)
        assert h.returncode == 0, h.stdout[-800:] + h.stderr[-800:]
        rows = [r for r in lab.hold_rows() if r["path"] == lab.am3]
        assert len(rows) == 1 and rows[0]["keep"] == "notes" and rows[0]["said_utc"] == "2026-12-09T17:48Z"
        lab.age_holds()
        p = lab.run("purge")
        assert p.returncode == 0, p.stdout[-800:]
        pr = lab.purge_rows()
        assert status_of(pr, os.path.join(lab.am3, PARQ)).startswith("DELETED")
        assert status_of(pr, os.path.join(lab.am3, ARCH)) == "PUT_BACK"
        assert "keep = notes rows: 1 small files deleted" in p.stdout
    finally:
        lab.done()


def test_real_yes_file_as_stored_puts_back_as_today():
    lab = Lab()
    try:
        lab.plant_examples()
        y = real_yes_in_lab(lab)
        h = lab.run("hold", y)
        assert h.returncode == 0, h.stdout[-800:] + h.stderr[-800:]
        rows = [r for r in lab.hold_rows() if r["path"] == lab.am3]
        assert len(rows) == 1 and rows[0].get("keep", "") == ""
        lab.age_holds()
        assert lab.run("purge").returncode == 0
        pr = lab.purge_rows()
        assert status_of(pr, os.path.join(lab.am3, PARQ)) == "PUT_BACK"
        assert status_of(pr, os.path.join(lab.am3, ARCH)) == "PUT_BACK"
    finally:
        lab.done()


def plant_real_hold(lab, keep=None):
    """The real HOLD receipt (am3 row), stamp made old, and its hold folder planted with the two example files."""
    real_yes_in_lab(lab)
    hold = os.path.join(lab.drv, "_HOLD_TIDY_" + OLD) + lab.am3
    os.makedirs(os.path.dirname(os.path.join(hold, ARCH)))
    with open(os.path.join(hold, PARQ), "wb") as f:
        f.write(b"\x01" * 9_952)
    with open(os.path.join(hold, ARCH), "w") as f:
        f.write("x" * 6_537)
    os.makedirs(lab.receipts())
    with open(os.path.join(lab.receipts(), f"HOLD_{OLD}.tsv"), "w") as f:
        f.write(remap(real_lines(REAL_HOLD, keep=keep), lab, stamp=OLD))
    rows = read_tsv(os.path.join(lab.receipts(), f"HOLD_{OLD}.tsv"))
    assert len(rows) == 1 and rows[0]["hold_path"] == hold and rows[0]["status"] == "HELD"


def test_real_old_hold_receipt_without_keep_puts_back_both():
    lab = Lab()
    try:
        plant_real_hold(lab)
        p = lab.run("purge")
        assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
        pr = lab.purge_rows()
        assert status_of(pr, os.path.join(lab.am3, PARQ)) == "PUT_BACK"
        assert status_of(pr, os.path.join(lab.am3, ARCH)) == "PUT_BACK"
        assert os.path.getsize(os.path.join(lab.am3, PARQ)) == 9_952
        assert "keep = notes rows" not in p.stdout
    finally:
        lab.done()


def test_real_hold_receipt_with_keep_notes_deletes_the_parquet():
    lab = Lab()
    try:
        plant_real_hold(lab, keep="notes")
        p = lab.run("purge")
        assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
        pr = lab.purge_rows()
        assert status_of(pr, os.path.join(lab.am3, PARQ)).startswith("DELETED")
        assert status_of(pr, os.path.join(lab.am3, ARCH)) == "PUT_BACK"
        assert not os.path.exists(os.path.join(lab.am3, PARQ))
    finally:
        lab.done()
