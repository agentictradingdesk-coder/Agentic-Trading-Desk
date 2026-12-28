"""passthrough: the tool given the planted column; copies its input table to its output table unchanged.

Usage: python -B src/passthrough.py IN.parquet OUT.parquet
"""
import sys

import pyarrow.parquet as pq


def main(argv: list[str]) -> int:
    """Read IN.parquet whole and write it to OUT.parquet; exit 2 on wrong arguments."""
    if len(argv) != 2:
        sys.stderr.write("usage: python -B src/passthrough.py IN.parquet OUT.parquet\n")
        return 2
    with pq.ParquetFile(argv[0]) as pf:
        table = pf.read(columns=pf.schema_arrow.names)
    pq.write_table(table, argv[1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
