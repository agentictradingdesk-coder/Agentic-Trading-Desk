"""L3 of metrics_complete_check: minutes present per (day, column, window) of one layer file, and the state per item.

Each row's minute is looked at only inside its own file's day D, under the guard edges (d0, d0+86400]. A minute is
present when it has a row with a value or a reasoned EMPTY and no row with an EMPTY without reason (ruling 2 point 4).
Distinct minutes are marked in a bit map per (column, window) line, whole columns at once (numpy, no hashing).
"""
from __future__ import annotations

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc

from mcc_args import DAY_SECS
from mcc_read import EMPTY_WORD

REASON_PREFIX = "EMPTY:"
REASON_CLASS = "empty"
FULL_DAY = DAY_SECS // 60
SCALES = (1, 1_000, 1_000_000, 1_000_000_000)
SLOT = FULL_DAY + 1  # slot 0 takes every row outside the day and is never counted

Counts = dict[tuple[int, object, object], tuple[int, int]]


def _f(name: str, *args: object, options: object = None) -> pa.Array:
    """One pyarrow.compute function by name (CA013)."""
    return pc.call_function(name, list(args), options)


def _dict(arr: pa.ChunkedArray) -> pa.DictionaryArray:
    """A column as one dictionary array (its dictionary unified when read)."""
    one = arr.combine_chunks()
    return one if isinstance(one, pa.DictionaryArray) else _f("dictionary_encode", one)


def _flags(arr: pa.ChunkedArray, test: str, value: str, null_flag: bool) -> np.ndarray:
    """Per row: test(value), worked on the column's distinct words only; a null row gives null_flag."""
    one = _dict(arr)
    words = one.dictionary.cast(pa.string())
    on_words = _f(test, words, options=pc.MatchSubstringOptions(value)) if test == "starts_with" else _f(test, words, pa.scalar(value))
    rows = _f("coalesce", _f("take", on_words, one.indices), pa.scalar(null_flag))
    return np.asarray(rows.to_numpy(zero_copy_only=False), bool)


def no_reason_rows(t: pa.Table) -> np.ndarray:
    """Row numbers whose text is empty (EMPTY as read, or null) while neither label starts EMPTY: nor class is empty."""
    empty = np.flatnonzero(_flags(t.column("text"), "equal", EMPTY_WORD, True))
    why = t.select(["label", "class"]).take(pa.array(empty))
    reason = _flags(why.column("label"), "starts_with", REASON_PREFIX, False) | _flags(why.column("class"), "equal", REASON_CLASS, False)
    return empty[~reason]


def _ints(arr: pa.Array) -> np.ndarray:
    """An int64 pyarrow column as a numpy array (a null becomes 0, which lies outside every day)."""
    return np.asarray(_f("coalesce", arr, pa.scalar(0, pa.int64())).to_numpy(zero_copy_only=False), np.int64)


def minute_slots(arr: pa.ChunkedArray, d0: int) -> np.ndarray:
    """Each row's minute of the day, 1 to 1,440 for (d0, d0+86400], 0 outside it.

    The store unit (s, ms, us or ns) is found from the stored values' size.
    """
    ints = _ints(arr.combine_chunks().cast(pa.int64()))
    top = int(ints.max(initial=0))
    scale = next((sc for sc in SCALES if top // sc < 10_000_000_000), SCALES[-1])
    minute = (ints - d0 * scale + 60 * scale - 1) // (60 * scale)
    minute[(minute < 0) | (minute > FULL_DAY)] = 0
    return minute


def _codes(arr: pa.ChunkedArray) -> tuple[np.ndarray, list[object]]:
    """Dictionary codes (a null gets the last code) and the words of each code."""
    d = _dict(arr)
    words = [*d.dictionary.to_pylist(), None]
    codes = _f("coalesce", d.indices.cast(pa.int64()), pa.scalar(len(words) - 1, pa.int64()))
    return np.asarray(codes.to_numpy(zero_copy_only=False), np.int64), words


def count_day(t: pa.Table, day: int, d0: int) -> Counts:
    """(day, column, window) to (minutes present, minutes with an EMPTY without reason) for the rows of one layer file."""
    ci, cwords = _codes(t.column("column"))
    wi, wwords = _codes(t.column("window"))
    line = ci * len(wwords) + wi
    seen = np.bincount(line, minlength=1) > 0
    lines = np.flatnonzero(seen)
    key = (np.cumsum(seen) - 1)[line] * SLOT + minute_slots(t.column("minute_t"), d0)
    any_map = np.zeros(len(lines) * SLOT, bool)
    bad_map = np.zeros(len(lines) * SLOT, bool)
    any_map[key] = True
    bad_map[key[no_reason_rows(t)]] = True
    present = (any_map & ~bad_map).reshape(len(lines), SLOT)[:, 1:].sum(axis=1)
    bads = bad_map.reshape(len(lines), SLOT)[:, 1:].sum(axis=1)
    out: Counts = {}
    for ln, p, b in zip(lines.tolist(), present.tolist(), bads.tolist(), strict=True):
        out[(day, cwords[ln // len(wwords)], wwords[ln % len(wwords)])] = (p, b)
    return out


def state_of(present: int, bad: int) -> str:
    """D4: an EMPTY without reason in any minute wins; then all, none or some of the 1,440 minutes."""
    if bad:
        return "EMPTY_NO_REASON"
    return "PRESENT" if present == FULL_DAY else "MISSING" if present == 0 else "PARTIAL"
