"""L4 of metrics_complete_check: the COMPLETE parquet, one file per coin, written once."""
from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def write_complete(out: Path, coin: str, days: list[int], list_id: pa.ChunkedArray, states: list[str], minutes: list[int]) -> Path:
    """Write OUT/COMPLETE_COIN_FIRST_LAST.parquet: one row per list_id per day, list order, days ascending."""
    n_items = len(list_id)
    day_col = [d for d in days for _ in range(n_items)]
    ids = list_id.take(pa.array([i for _ in days for i in range(n_items)], pa.int64()))
    table = pa.table(
        {
            "coin": pa.array([coin] * len(day_col), pa.string()),
            "day": pa.array(day_col, pa.int32()),
            "list_id": ids,
            "state": pa.array(states, pa.string()),
            "minutes_present": pa.array(minutes, pa.int32()),
        }
    )
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"COMPLETE_{coin}_{days[0]}_{days[-1]}.parquet"
    pq.write_table(table, path)
    return path
