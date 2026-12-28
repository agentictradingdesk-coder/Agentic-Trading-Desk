"""Stage (L2): the edition as a full copy of a layer 0 home with the changes of rn8_changes in its run_day file, and that file's new sha16 and
size in VENDOR.tsv. All of it or nothing; the base is only read. The folder checks, the copy and the fingerprint are those of the released
lse_stage.py (ruling 2, point 1); its find_program and stage apply the other tool's changes, so this tool has its own."""

import importlib
import os
import sys
import time
from pathlib import Path

import rn8_changes

LSE_SRC = Path.home() / "volat_release/TestLab/layer0_selftest_events/LAYER0_SELFTEST_EVENTS_V1_0/src"


class RefusedError(Exception):
    """a refusal of the contract: exit 2, before any write"""


def load_lse():
    """the released lse_stage module; it imports its own lse_changes, so its folder is on the path while it loads"""
    if not (LSE_SRC / "lse_stage.py").is_file():
        raise FileNotFoundError(f"{LSE_SRC}/lse_stage.py is not there")
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True  # nothing may be written beside a release
    sys.path.insert(0, str(LSE_SRC))
    try:
        return importlib.import_module("lse_stage")
    finally:
        sys.path.remove(str(LSE_SRC))
        sys.dont_write_bytecode = keep


def find_program(lse, base, rows):
    """the one run_day row whose file holds every place to change -> (its row number, its bytes, its new bytes)"""
    fits, why = [], []
    for i, row in enumerate(rows):
        cells = row.split(b"\t")
        rel = cells[0].decode("utf-8", "replace")
        if not lse.PROGRAM.fullmatch(rel):
            continue
        if len(cells) != 7 or not (base / rel).is_file():
            why.append(f"{rel}: no file, or not a row of 7 columns")
            continue
        old = (base / rel).read_bytes()
        try:
            new, bad = rn8_changes.apply(old.decode("utf-8"))
        except UnicodeDecodeError:
            new, bad = "", ["not UTF-8 text"]
        if bad:
            why.append(f"{rel}: " + " | ".join(bad))
        else:
            fits.append((i, old, new.encode("utf-8")))
    if len(fits) != 1:
        raise RefusedError(f"{len(fits)} run_day rows of {lse.VENDOR} fit the changes, not exactly one. " + " || ".join(why))
    return fits[0]


def stage(base, edition):
    """makes EDITION_DIR, built beside it and renamed, so that a fault leaves nothing -> the fields of the STAGED line"""
    t0 = time.monotonic()
    lse = load_lse()
    base, edition = Path(base).resolve(), Path(edition).resolve()
    try:
        lse.check_folders(base, edition)
    except lse.RefusedError as e:
        raise RefusedError(str(e)) from e
    rows = (base / lse.VENDOR).read_bytes().split(b"\n")
    i, old, new = find_program(lse, base, rows)
    cells = rows[i].split(b"\t")
    program, vendor_sha16 = cells[0].decode("utf-8"), cells[3].decode("utf-8", "replace")
    cells[3:5] = [lse.sha16(new).encode(), str(len(new)).encode()]
    rows[i] = b"\t".join(cells)
    change_s = time.monotonic() - t0
    half = edition.with_name(f"{edition.name}.half_{os.getpid()}")
    if half.exists():
        raise RefusedError(f"{half} is in the way")
    try:
        files = lse.copy_writable(base, half)
        copy_s = time.monotonic() - t0 - change_s
        (half / program).write_bytes(new)
        (half / lse.VENDOR).write_bytes(b"\n".join(rows))
        half.rename(edition)
    finally:
        if half.exists():
            lse.remove_unfinished(half)
    return {
        "base_dir": str(base),
        "edition_dir": str(edition),
        "program": program,
        "base_sha16": lse.sha16(old),
        "edition_sha16": lse.sha16(new),
        "vendor_sha16": vendor_sha16,
        "bytes": len(new),
        "changes": len(rn8_changes.CHANGES),
        "files": files,
        "copy_s": round(copy_s, 3),
        "change_s": round(change_s, 3),
        "total_s": round(time.monotonic() - t0, 3),
    }
