#!/usr/bin/env python3
"""One character in a day of prices is changed. Who notices when the file is opened?

needs: nothing
takes: 10 s
came out: a text file opens without a word in 400 of 400 cases, and one of its numbers is wrong. A Parquet file as it is usually written lets 295 pass (every version of the library writes slightly other bytes, so with yours it may be a few more or less); with its check sums switched on, none. The file's fingerprint finds 400 of 400
A table of 20,000 made-up lines about ten names, written as text (CSV) and as Parquet. 400 times one byte is changed at a random place, in the text always a digit into
another digit, and the file is opened in the usual way.
"""
import hashlib
import io
import random

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

NAMES = ["Bitcoin", "Ether", "Solana", "Hyperliquid", "Zcash", "Thistlewick", "Marrowby", "Copperfen", "Lanternhill", "Quillstone"]
LINES, TIMES, DIGITS = 20000, 400, "0123456789"
COLUMNS = ["minute", "name", "price", "size"]
dice, numbers = random.Random(23), np.random.default_rng(23)


def a_day():
    return pd.DataFrame({"minute": np.arange(LINES) // 10, "name": np.tile(NAMES, LINES // 10), "price": np.round(numbers.uniform(8, 60000, LINES), 2),
                         "size": numbers.integers(1, 500, LINES)})


def as_files(day):
    """{kind of file: its bytes}"""
    out = {"text": day.to_csv(index=False).encode()}
    for kind, sums in (("Parquet", False), ("Parquet with check sums", True)):
        file = io.BytesIO()
        pq.write_table(pa.Table.from_pandas(day), file, write_page_checksum=sums)
        out[kind] = file.getvalue()
    return out


def opened(kind, data):
    if kind == "text":
        return pd.read_csv(io.BytesIO(data), usecols=COLUMNS)
    return pq.read_table(pa.BufferReader(data), columns=COLUMNS, page_checksum_verification=kind.endswith("sums")).to_pandas()


def one_byte_changed(kind, data):
    i = dice.randrange(len(data))
    if kind == "text":
        while chr(data[i]) not in DIGITS:
            i = dice.randrange(len(data))
        new = ord(dice.choice([d for d in DIGITS if d != chr(data[i])]))
    else:
        new = data[i] ^ 1 << dice.randrange(8)
    return data[:i] + bytes([new]) + data[i + 1:]


def main():
    day = a_day()
    print(f"{'of ' + str(TIMES):<26}{'does not open':>15}{'opens, wrong':>15}{'opens, right':>15}{'fingerprint differs':>22}")
    for kind, data in as_files(day).items():
        ends = {"does not open": 0, "wrong": 0, "right": 0, "fingerprint": 0}
        for _ in range(TIMES):
            changed = one_byte_changed(kind, data)
            ends["fingerprint"] += hashlib.sha256(changed).digest() != hashlib.sha256(data).digest()
            try:
                ends["right" if opened(kind, changed).equals(day) else "wrong"] += 1
            except Exception:                     # whatever the reader calls it: it has noticed
                ends["does not open"] += 1
        print(f"{kind:<26}{ends['does not open']:>15}{ends['wrong']:>15}{ends['right']:>15}{ends['fingerprint']:>22}")


if __name__ == "__main__":
    main()
