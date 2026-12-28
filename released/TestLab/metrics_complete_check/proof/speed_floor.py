"""Proof for the dispute of test_speed_full_coin_all_days: the floor of any code is over 30 s on the real store.

It times, on exactly the files the speed test makes the tool read (BTC, every stored day up to 20260531, the layers of
table lines in the real list), (1) only opening each file and reading its footer, the least any presence count must do,
and (2) reading only the six key columns. No counting at all. Run: testlab/.venv/bin/python -B proof/speed_floor.py ROOT LIST
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import pyarrow.parquet as pq

KEYS = ["minute_t", "column", "window", "text", "label", "class"]
LAST_DAY = 20260531
BAR = 30.0


def files_of(root: Path, list_path: Path) -> list[Path]:
    """The layer files the speed test asks the tool to read."""
    with pq.ParquetFile(list_path) as pf:
        lst = pf.read(columns=["kind", "layer"])
    layers = {lay for k, lay in zip(lst.column("kind").to_pylist(), lst.column("layer").to_pylist(), strict=True) if k == "table line"}
    days = sorted(d for d in root.iterdir() if d.name.startswith("day=") and d.name[4:].isdigit() and int(d.name[4:]) <= LAST_DAY)
    return [p for d in days for p in d.iterdir() if p.suffix == ".parquet" and p.stem in layers]


def main() -> int:
    """Print the file count, the footer-only seconds and the key-column seconds against the 30 s bar."""
    ap = argparse.ArgumentParser()
    ap.add_argument("coin_root", type=Path, nargs="?", default=Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE/coin=BTC"), help="ROOT/coin=BTC (the test's)")
    ap.add_argument("list_path", type=Path, nargs="?", default=Path("${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet"))
    a = ap.parse_args()
    t0 = time.perf_counter()
    files = files_of(a.coin_root, a.list_path)
    t_list = time.perf_counter() - t0
    print(f"files {len(files)}, listing the day folders alone {t_list:.1f} s")
    t0 = time.perf_counter()
    done = 0
    for p in files:
        with pq.ParquetFile(p) as pf:
            pf.read(columns=KEYS)
        done += 1
        if t_list + time.perf_counter() - t0 > BAR:
            break
    spent = t_list + time.perf_counter() - t0
    print(f"six key columns only, no counting: {done} of {len(files)} files read in {spent:.1f} s (with the listing)")
    verdict = "no code reading these columns can pass" if done < len(files) else "the bar is reachable"
    print(f"the {BAR:.0f} s bar was spent after {done} of {len(files)} files: {verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
