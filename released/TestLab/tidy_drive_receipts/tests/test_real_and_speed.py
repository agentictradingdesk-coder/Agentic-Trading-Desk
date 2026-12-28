"""tidy_drive_receipts on the lab's own receipts (read only, packed only as copies), with their size and time limits.

The real sample: ${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/receipts/PURGE_20261212T144802Z.tsv and HOLD_20261212T144802Z.tsv."""
import csv
import gzip
import hashlib
import itertools
import os
import subprocess
import time

import pytest
import tidy_drive
from helpers_tdr import HOLD_COLS, NEW_COLS, OLD_COLS, PREFIX, Lab, old_rows, read_packed, read_rows, sha
from standin_tdr import find_up

REAL = "20261212T144802Z"
MEASURED = "20261213T152800Z"          # the request counted the receipts over 10 MB on 13 Dec 2026, 15:28Z


def real_receipts():
    return find_up(f"ops/tidy/receipts/HOLD_{REAL}.tsv").parent


def clone(src, dst):
    """A copy that shares its blocks with the original until one of them changes (cp -c), so 3 GB cost no disk."""
    subprocess.run(["cp", "-c", str(src), str(dst)], check=True)


def root_of(hold_file, original):
    """The drive of an old row: its hold_file is drive, hold folder, original."""
    return hold_file[:-len(original)].removesuffix("/" + PREFIX + REAL)


def test_real_first_200000_lines_are_small_and_lose_nothing(tmp_path):
    """Accepted when, 2. The real rows go through purge's own writer: the part that deletes is replaced by one that hands
    over the real rows, in the form the design keeps for it (out.append of hold_file, original, bytes, status). The real
    drive's name is exchanged for a planted drive's, so that no real drive is in reach, and back before the comparison."""
    with open(real_receipts() / f"PURGE_{REAL}.tsv", newline="", encoding="utf-8") as fh:
        lines = list(itertools.islice(fh, 200_000))
    real = list(csv.reader(lines, delimiter="\t"))
    assert real[0] == OLD_COLS and len(real) > 199_000
    real = real[1:]
    roots = sorted({root_of(h, o) for h, o, _, _ in real})
    lab = Lab(tmp_path / "real", drives=len(roots))
    planted = dict(zip(roots, map(str, lab.drives), strict=True))
    back = {v: k for k, v in planted.items()}
    by_drive = {d: [] for d in back}
    for h, o, size, status in real:
        d = planted[root_of(h, o)]
        new = d + o[len(back[d]):]
        by_drive[d].append([f"{d}/{PREFIX}{REAL}{new}", new, int(size), status])
    lab.plant_hold({f"{d}/held.bin": 1 for d in by_drive}, st=REAL)

    def hand_over(r, *args, **kwargs):
        out = next(x for x in [*args, *kwargs.values()] if hasattr(x, "append"))
        for row in by_drive[os.path.dirname(r["path"])]:
            out.append(row)

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(tidy_drive, "purge_row", hand_over)
        code, _ = lab.run("purge")
    assert code == 0
    size_now = lab.purge_file(REAL).stat().st_size
    assert size_now < 2_000_000, f"{size_now} bytes for {sum(len(x.encode()) for x in lines)}"
    folders, header, rows = read_packed(lab.purge_file(REAL))
    assert header == NEW_COLS
    got = []
    for h, o, size, status in old_rows(folders, rows):
        root = back[root_of(h, o)]
        o = root + o[len(planted[root]):]
        got.append([f"{root}/{PREFIX}{REAL}{o}", o, size, status])
    assert sorted(got) == sorted(real)


def test_real_hold_receipt_is_read_as_it_stands():
    header, rows = read_rows(real_receipts() / f"HOLD_{REAL}.tsv")
    assert header == HOLD_COLS                              # the columns the planted holds copy
    assert any(r[9] == "HELD" for r in rows)
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(tidy_drive, "OPS", str(real_receipts().parent))
        reach = sorted({r[1].split("/" + PREFIX)[0] for r in rows})
        got = tidy_drive.hold_rows(REAL, {"reach": reach})[1]
    assert [(r["path"], r["hold_path"], r["status"]) for r in got] == [(r[0], r[1], r[9]) for r in rows]


def test_real_15_large_receipts_pack_without_loss_in_time(tmp_path):
    """Accepted when, 4, and the design's 300 s for the 3.41 GB of 13 Dec: the 15 receipts over 10 MB of that time."""
    names = [p for p in sorted(real_receipts().glob("PURGE_*.tsv")) if p.stat().st_size > 10_000_000 and p.name[6:-4] < MEASURED]
    assert len(names) == 15, [(p.name, p.stat().st_size) for p in names]
    lab = Lab(tmp_path / "pack")
    sums = {}
    for p in names:
        clone(p, lab.receipts / p.name)
        sums[p.name] = sha(p)
    before = sum(p.stat().st_size for p in names)
    t0 = time.monotonic()
    code, _ = lab.run("pack-receipts")
    seconds = time.monotonic() - t0
    assert code == 0
    assert sorted(os.listdir(lab.receipts)) == [p.name + ".gz" for p in names]
    after = sum(f.stat().st_size for f in lab.receipts.iterdir())
    assert after < 0.05 * before, f"{after} of {before} bytes"
    for p in names:
        h = hashlib.sha256()
        with gzip.open(lab.receipts / (p.name + ".gz"), "rb") as fh:
            while piece := fh.read(1 << 22):
                h.update(piece)
        assert h.hexdigest() == sums[p.name]
    assert seconds < 300, f"{seconds:.0f} s for {before} bytes at load {os.getloadavg()[0]:.0f}"
