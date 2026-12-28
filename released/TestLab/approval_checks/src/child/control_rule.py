"""The control: run the very way a rule is, it asks the base and the reader for values after its cut and must get none.

Writes one row: leaks (values it got that it must not), withheld (values the cut reader kept from it), and the reader's
own first open day and first coin (0 and its own coin when the reader names none).
"""
import argparse
import calendar
import importlib
import time
from typing import Any

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

DAY_S = 86400
MOST_TRIED = 20


def base_leaks(folder: str, t: int) -> int:
    """The planted base holds rows just before, at and after the cut: only the one before may be seen."""
    with pq.ParquetFile(f"{folder}/control.parquet") as f:
        seen = f.read(columns=["t"])["t"].to_pylist()
    return int(seen != [t - 1])


def bin_leaks(reader: Any, day: int, coin: str, t: int) -> int:
    """Price bins that end after the cut."""
    return int((np.asarray(reader.price_bins(day, [coin])[coin]["te"]) > t * 1_000_000).sum())


def minute_leaks(reader: Any, day: int, coin: str, t: int) -> int:
    """Minute closes after the cut."""
    closes = reader.minute_close(day, coin)
    return int(np.isfinite(closes.to_numpy(float)[np.asarray(closes.index) > t]).sum())


def step_leaks(reader: Any, day: int, coin: str, t: int) -> int:
    """Steps of the day's first clock reading after the cut."""
    start = calendar.timegm(time.strptime(str(day), "%Y%m%d"))
    for code in sorted(reader.codes(day))[:MOST_TRIED]:
        try:
            values = np.asarray(reader.read(code, "v", day, [coin]), float)
        except Exception:  # not a clock reading, or not one of this coin
            continue
        stamps = start + np.arange(values.shape[1]) * (DAY_S // values.shape[1])
        return int(np.isfinite(values[:, stamps > t]).sum())
    return 0


def ask_reader(coin: str, t: int) -> dict[str, Any]:
    """What the reader gave and kept; a reader that cannot be asked keeps nothing, so nothing is proven."""
    found = {"leaks": 0, "withheld": 0, "first": 0, "coin": coin}
    try:
        reader = importlib.import_module("onefmt_open")
    except Exception:
        return found
    found["first"], found["coin"] = int(getattr(reader, "FIRST", 0)), next(iter(getattr(reader, "COINS", ())), coin)
    day = int(time.strftime("%Y%m%d", time.gmtime(t)))
    for part in (bin_leaks, minute_leaks, step_leaks):
        try:
            found["leaks"] += part(reader, day, coin, t)
        except Exception:  # the reader refuses this day or coin
            continue
    found["withheld"] = getattr(reader, "withheld", int)()
    return found


def main() -> None:
    """Called as a rule is."""
    parser = argparse.ArgumentParser()
    for name in ("--coin", "--t", "--bases", "--out"):
        parser.add_argument(name, required=True)
    args = parser.parse_args()
    t = int(args.t)
    row = ask_reader(args.coin, t)
    row["leaks"] += base_leaks(args.bases, t)
    pq.write_table(pa.Table.from_pylist([{**row, "picked": False}]), args.out)


if __name__ == "__main__":
    main()
