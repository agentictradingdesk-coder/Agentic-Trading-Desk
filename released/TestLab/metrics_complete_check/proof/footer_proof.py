"""Does skipping the text column ever hide an empty text? proof/footer_proof.parquet, exit 1 when it does.

Every layer file of every 11th stored day: the whole text column is read and its null, blank and EMPTY rows are counted
by separate code. A file whose footer is said to prove no empty text must have none; for the others, the reader's
EMPTY rows must be as many as counted here.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import pyarrow.compute as pc  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

import mcc_read  # noqa: E402
import speed_parts as sp  # noqa: E402

STEP = 11


def count_true(arr: object) -> int:
    """True values of a boolean column, nulls left out."""
    return int(pc.call_function("sum", [arr]).as_py() or 0)


def main() -> int:
    """One row per layer."""
    days = sorted(p for p in sp.COIN_DIR.iterdir() if p.name[4:].isdigit() and int(p.name[4:]) <= sp.LAST_DAY)[::STEP]
    tally: dict[str, list[int]] = {}
    for f in (f for d in days for f in sorted(d.glob("*.parquet"))):
        with pq.ParquetFile(f) as pf:
            proven = mcc_read.no_empty_text(pf)
            text = pf.read(columns=["text"]).column("text")
        true_empty = text.null_count + sum(count_true(pc.call_function("equal", [text, w])) for w in ("", "EMPTY"))
        read = mcc_read.read_layer_days([f])
        if read is None:
            raise SystemExit(f"unreadable {f}")
        got = count_true(pc.call_function("equal", [read.column("text").cast("string"), "EMPTY"]))
        row = tally.setdefault(f.stem, [0, 0, 0, 0])
        for i, v in enumerate((1, int(proven), true_empty, int(got != true_empty or (proven and true_empty > 0)))):
            row[i] += v
    rows: list[dict[str, object]] = [
        {"layer": k, "files": v[0], "files_proven": v[1], "empty_rows": v[2], "files_wrong": v[3], "days": len(days)} for k, v in sorted(tally.items())
    ]
    (HERE / "footer_proof.parquet").unlink(missing_ok=True)
    sp.save(HERE / "footer_proof.parquet", rows)
    for r in rows:
        print(r)
    return int(any(v[3] for v in tally.values()))


if __name__ == "__main__":
    raise SystemExit(main())
