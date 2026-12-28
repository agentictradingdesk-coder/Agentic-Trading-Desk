"""The time and size limits of tidy_drive_receipts on planted holds (the request's point 5, the design's speed budget)."""
import os
import time

import pytest
import tidy_drive
from helpers_tdr import Lab, put, read_rows
from standin_tdr import live_module


def test_speed_hold_of_34000_small_files(tmp_path):
    """Accepted when, 5: under 300 s and under 100 MB of receipts written. A whole write of the HOLD receipt is seen as a
    new file time at the next move; each counts with its full size, and the log with its largest size."""
    lab = Lab(tmp_path / "many")
    paths = [lab.drive / f"d{i // 1000:02d}" / f"small_{i:05d}.bin" for i in range(34_000)]
    for p in paths:
        put(p, b"x")
    yes = lab.yes(paths)
    real_rename, writes, log = os.rename, {}, [0]

    def look():
        for f in os.scandir(lab.receipts):
            st = f.stat()
            if f.name.startswith("HOLDLOG_"):
                log[0] = max(log[0], st.st_size)
            elif f.name.startswith("HOLD_"):
                writes[st.st_mtime_ns] = st.st_size

    def rename(a, b, *x, **k):
        if "/small_" in str(a):
            look()
        return real_rename(a, b, *x, **k)

    t0 = time.monotonic()
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(tidy_drive.os, "rename", rename)
        code, _ = lab.run("hold", yes)
    seconds = time.monotonic() - t0
    look()
    assert code == 0 and len(read_rows(lab.receipts / f"HOLD_{lab.hold_stamp()}.tsv")[1]) == 34_000
    written = sum(writes.values()) + log[0]
    assert len(writes) == 2 and written < 100_000_000, f"{len(writes)} whole writes, {written} bytes"
    assert seconds < 300, f"{seconds:.0f} s at load {os.getloadavg()[0]:.0f}"


def test_speed_purge_of_100000_files_against_the_live_file(tmp_path):
    """Design, speed budget: at most 10 % longer than today for 100,000 planted files. Each tool purges 5 times 20,000
    files, turn by turn, and its best turn counts, so that load from other programs does not decide it."""
    live, best = live_module(), {}
    for turn in range(5):
        order = [("live", live), ("new", tidy_drive)]
        for name, mod in order if turn % 2 else order[::-1]:
            lab = Lab(tmp_path / f"{name}{turn}", mod=mod)
            lab.plant_hold({lab.drive / "old": {f"d{i // 500:02d}/f{i:05d}.{'md' if i % 2 else 'bin'}": b"x"
                                                for i in range(20_000)}}, keep="small")
            t0 = time.monotonic()
            code, out = lab.run("purge")
            seconds = time.monotonic() - t0
            assert code == 0 and "10000 files deleted" in out
            best[name] = min(best.get(name, 1e9), seconds)
    assert best["new"] <= 1.10 * best["live"], f"{best} at load {os.getloadavg()[0]:.0f}"
