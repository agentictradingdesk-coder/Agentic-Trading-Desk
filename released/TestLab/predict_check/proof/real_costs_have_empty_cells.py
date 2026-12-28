"""Proof: the real cuts of 20251014 hold empty cost cells on minutes whose move is not empty.

test_real_cost_table_from_the_real_costs keeps every row with a move (real_table), then its own recount adds
buy[key] + sell[exit_key] with no check for an empty cost, so it raises TypeError (float + None) inside the test,
after the tool has already exited 0. No code in src/ can change that: the failing line is in the test's helper.
"""

from pathlib import Path

import pyarrow.parquet as pq

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
CUTS = LAB / "testlab" / "real_cases" / "cuts"


def main() -> None:
    """Count, per cut of the day, rows kept by real_table whose buy or sell cost is empty."""
    total = 0
    for path in sorted(CUTS.glob("CUT_*_20251014.parquet")):
        rows = pq.ParquetFile(path).read(columns=["minute_t", "move_1m_pct", "cost_buy_10k", "cost_sell_10k"])
        kept = [r for r in rows.to_pylist() if r["move_1m_pct"] is not None]
        empty = [r["minute_t"] for r in kept if r["cost_buy_10k"] is None or r["cost_sell_10k"] is None]
        total += len(empty)
        print(f"{path.name}: rows kept {len(kept)}, with an empty cost {len(empty)}, first {empty[:3]}")
    if total:
        print(f"{total} kept rows have an empty real cost, so the test's recount does float + None (TypeError).")
    else:
        print("no empty cost found: this proof does not hold")


if __name__ == "__main__":
    main()
