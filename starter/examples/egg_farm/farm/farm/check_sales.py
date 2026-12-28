"""Is the till's file whole? python3 farm/check_sales.py <file>. A till that is switched off in the middle of a line leaves half a line."""
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    rows = [line.rstrip("\n").split(",") for line in fh]
for n, row in enumerate(rows, 1):
    if len(row) != 3:
        sys.exit(f"line {n} is not whole: {','.join(row)}")
if rows[-1][0] != "end of the day":
    sys.exit("the last line is not the end of the day")
