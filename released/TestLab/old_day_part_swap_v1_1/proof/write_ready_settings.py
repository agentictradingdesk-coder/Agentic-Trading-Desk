"""Write proof/ready_settings_real.tsv from ruling 8 decision 3.

Ruling: testlab/rulings/old_day_part_swap_v1_1_8.md. Writes the 15 rows
(name TAB value) in the ruling's order, checks every path value with
os.path.exists and that k differs from kf. Exit 2 names a missing value.
"""

import os
import sys
from pathlib import Path

WD = "${DATA_DRIVE}"
YEAR_V1 = WD + "/judge_scratch/work_LAYERS/year_v1"
L0 = "${HOME_DIR}/volat_release/Metric_Production/layer0/LAYER0_V1_2_4/tree"
CODE = L0 + "/testbed/value_audit/code/L0_y52f11/value_audit/code"

ROWS = [
    ("producers", YEAR_V1 + "/y_20274507/run/20261212/READY_PRODUCERS.txt"),
    ("reader-map", L0 + "/testbed/value_audit/registers/L0B_READER_MAP_V4.tsv"),
    ("for", YEAR_V1 + "/root_year52b/volat-agent/forensics"),
    ("k", WD + "/volat_year_20250910/packs"),
    ("kf", WD + "/volat_year_20250910/packs/fill"),
    ("seller", WD + "/feed_union_y26/binance-futures"),
    ("ext", WD + "/judge_scratch/extcheck"),
    ("first-day", "20250910"),
    ("day-build", CODE + "/day_build_v58.py"),
    ("pk", L0 + "/team/ARCH/tools/pk_year_v1"),
    ("fire-reader", CODE + "/prod_reader_fire_list_v1.py"),
    ("fill", CODE + "/build_trades_packs_v2.py"),
    ("workers", "12"),
    ("fire-kinds", "engine"),
    ("py", "/Library/Frameworks/Python.framework/Versions/3.11/bin/python3"),
]
NOT_PATHS = {"first-day", "workers", "fire-kinds"}


def main() -> int:
    """Check the values, then write the file; return the exit code."""
    n_ok = 0
    for name, value in ROWS:
        if name in NOT_PATHS:
            continue
        if not os.path.exists(value):
            print(f"MISSING {name}: {value}")
            return 2
        print(f"OK {name}: {value}")
        n_ok += 1
    values = dict(ROWS)
    if os.path.realpath(values["k"]) == os.path.realpath(values["kf"]):
        print("REFUSED: k and kf are the same folder")
        return 2
    out = Path(__file__).resolve().parent / "ready_settings_real.tsv"
    out.write_text("".join(f"{n}\t{v}\n" for n, v in ROWS), encoding="utf-8")
    print(f"{n_ok} paths OK, {len(ROWS)} rows written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
