"""row_count_print V0.1: the rows per distinct value of one column of one parquet table, printed on the screen.

Usage: python -B src/row_count_print.py --table TABLE.parquet --column NAME [--print] [--out OUT_DIR]
--print: one line per value (value, tab, n_rows; a missing value is NULL, last), then TOTAL, tab, the table's rows.
--out: what the released row_count V1_0 writes, written by it. At least one of the two is given.
The count, the sort and the refusals are V1_0's. Exit 0 = done, 2 = refused, with --out also V1_0's 3.
"""
import argparse
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

# ---------- L1 settings ----------

RELEASED = Path.home() / "volat_release/TestLab/row_count/ROW_COUNT_V1_0/src/row_count.py"
MISSING = "NULL"
ONE_SPACE = str.maketrans("\t\n\r", "   ")


# ---------- L4 writer ----------

def count_lines(values: list[object], n_rows: list[int], total: int) -> list[str]:
    """One line per value with its count, in the order given, then the TOTAL line."""
    shown = [MISSING if value is None else str(value).translate(ONE_SPACE) for value in values]
    return [f"{value}\t{n}\n" for value, n in zip([*shown, "TOTAL"], [*n_rows, total], strict=True)]


# ---------- L5 entry ----------

def load_row_count() -> ModuleType:
    """The released row_count V1_0, loaded from its file."""
    spec = importlib.util.spec_from_file_location("row_count", RELEASED)
    assert spec is not None and spec.loader is not None
    released = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(released)
    return released


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="row_count_print")
    p.add_argument("--table", required=True)
    p.add_argument("--column", required=True)
    p.add_argument("--print", action="store_true")
    p.add_argument("--out")
    args = p.parse_args(argv)
    if not args.print and args.out is None:
        p.error("give at least one of --print and --out")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    released = load_row_count()
    if args.out is not None:
        code = released.main(["--table", args.table, "--column", args.column, "--out", args.out])
        if code != 0 or not args.print:
            return code
    try:
        table = released.load_column(Path(args.table), args.column)
    except released.Refused as exc:
        return released.refuse(2, str(exc))
    counts = released.count_values(table, args.column)
    values, n_rows = counts.column(args.column).to_pylist(), counts.column("n_rows").to_pylist()
    sys.stdout.write("".join(count_lines(values, n_rows, table.num_rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
