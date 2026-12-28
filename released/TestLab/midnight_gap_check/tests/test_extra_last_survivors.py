"""T3 extra tests: the last survivors of the planted-fault run (to_utc key, row-group skip by statistics)."""
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

import midnight_gap_check as m

D0_NS = 1_764_633_600 * 1_000_000_000  # 2025-12-02 00:00:00Z, a planted day start


def test_row_writes_to_utc_column(tmp_path: Path) -> None:
    """A gap row written to the parquet keeps its to_utc text (the ISO of to_us), not null."""
    r = m.row("20251202", "trades", "BTC", (1_764_633_600_000_000, 1_764_633_601_500_000), 1.5, 3, "NEW", "s")
    assert r["to_utc"] == "2025-12-02T00:00:01.500000Z"
    path, _ = m.write_table([r], tmp_path, "20251202")
    t = pq.ParquetFile(path).read(columns=["from_utc", "to_utc"]).to_pydict()
    assert t["to_utc"] == ["2025-12-02T00:00:01.500000Z"]
    assert t["from_utc"] == ["2025-12-02T00:00:00.000000Z"]


def test_read_late_columns_skips_row_groups_before_midnight(tmp_path: Path) -> None:
    """A row group whose largest receipt is before D 00:00 is not read; the late group is."""
    early = [D0_NS - 5_000_000_000, D0_NS - 1]
    late = [D0_NS - 2, D0_NS + 7]
    tbl = pa.table({"symbol": pa.array(["BTC"] * 4, pa.string()),
                    "recv_wall_ns": pa.array(early + late, pa.int64())})
    p = tmp_path / "h23.parquet"
    pq.write_table(tbl, p, row_group_size=2)
    assert pq.ParquetFile(p).metadata.num_row_groups == 2
    got = m.read_late_columns(p, D0_NS)
    assert got["recv_wall_ns"] == late
