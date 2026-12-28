"""Stage (L2): the edition as a full copy of a released layer 0 home with the changes of lse_changes in its run_day file, and that file's
new sha16 and size in VENDOR.tsv. All of it or nothing; the base is only read."""

import hashlib
import os
import re
import shutil
import time
from pathlib import Path

import lse_changes

VENDOR = "VENDOR.tsv"
PROGRAM = re.compile(r"(?:.*/)?run_day_v\d+\.py")


class RefusedError(Exception):
    """a refusal of the contract: exit 2, before any write"""


def sha16(data):
    """first 16 hex signs of the sha256 of some bytes"""
    return hashlib.sha256(data).hexdigest()[:16]


def check_folders(base, edition):
    """the refusals about the two folders"""
    if not base.is_dir():
        raise RefusedError(f"--base {base} is not a folder")
    if not (base / VENDOR).is_file():
        raise RefusedError(f"--base {base} has no {VENDOR}")
    if edition == base or base in edition.parents:
        raise RefusedError(f"--edition {edition} lies inside the base")
    if edition.exists() and (not edition.is_dir() or any(edition.iterdir())):
        raise RefusedError(f"--edition {edition} is not an empty folder")
    if not edition.parent.is_dir():
        raise RefusedError(f"--edition {edition}: the folder it goes into is not there")


def find_program(base, rows, wait_limit_s):
    """the one run_day row whose file holds every place to change -> (its row number, its bytes, its new bytes)"""
    fits, why = [], []
    for i, row in enumerate(rows):
        rel = row.split(b"\t")[0].decode("utf-8", "replace")
        if row.startswith(b"#") or not PROGRAM.fullmatch(rel):
            continue
        if len(row.split(b"\t")) != 7 or not (base / rel).is_file():
            why.append(f"{rel}: no file, or not a row of 7 columns")
            continue
        old = (base / rel).read_bytes()
        new, bad = lse_changes.apply(old.decode("utf-8", "replace"), wait_limit_s)
        if bad:
            why.append(f"{rel}: " + " | ".join(bad))
        else:
            fits.append((i, old, new.encode("utf-8")))
    if len(fits) != 1:
        raise RefusedError(f"{len(fits)} run_day rows of {VENDOR} fit the changes, not exactly one. " + " || ".join(why))
    return fits[0]


def copy_writable(base, half):
    """a full copy the owner of the edition can write in (a release is read-only) -> the number of its files"""
    shutil.copytree(base, half, symlinks=True)
    files = 0
    for folder, _, names in os.walk(half):
        Path(folder).chmod(Path(folder).stat().st_mode | 0o200)
        for p in (Path(folder, n) for n in names):
            files += 1
            if not p.is_symlink():
                p.chmod(p.stat().st_mode | 0o200)
    return files


def remove_unfinished(half):
    """take away this run's own unfinished copy; it may still hold read-only folders"""
    for folder, _, _ in os.walk(half):
        Path(folder).chmod(0o700)
    shutil.rmtree(half)


def stage(base, edition, wait_limit_s):
    """makes EDITION_DIR, built beside it and renamed, so that a fault leaves nothing -> the fields of the STAGED line"""
    t0 = time.monotonic()
    base, edition = Path(base).resolve(), Path(edition).resolve()
    check_folders(base, edition)
    rows = (base / VENDOR).read_bytes().split(b"\n")
    i, old, new = find_program(base, rows, wait_limit_s)
    cells = rows[i].split(b"\t")
    program, vendor_sha16 = cells[0].decode("utf-8"), cells[3].decode("utf-8", "replace")
    cells[3:5] = [sha16(new).encode(), str(len(new)).encode()]
    rows[i] = b"\t".join(cells)
    change_s = time.monotonic() - t0
    half = edition.with_name(f"{edition.name}.half_{os.getpid()}")
    if half.exists():
        raise RefusedError(f"{half} is in the way")
    try:
        files = copy_writable(base, half)
        copy_s = time.monotonic() - t0 - change_s
        (half / program).write_bytes(new)
        (half / VENDOR).write_bytes(b"\n".join(rows))
        half.rename(edition)
    finally:
        if half.exists():
            remove_unfinished(half)
    return {
        "base_dir": str(base),
        "edition_dir": str(edition),
        "program": program,
        "base_sha16": sha16(old),
        "edition_sha16": sha16(new),
        "vendor_sha16": vendor_sha16,
        "bytes": len(new),
        "changes": len(lse_changes.CHANGES),
        "files": files,
        "wait_limit_s": wait_limit_s,
        "copy_s": round(copy_s, 3),
        "change_s": round(change_s, 3),
        "total_s": round(time.monotonic() - t0, 3),
    }
