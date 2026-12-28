"""L2 of metrics_complete_check: read the build list and the key columns of one layer over many days, read only."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from mcc_args import Refused

NEEDED = ["list_id", "kind", "layer", "name", "window"]
KEYS = ["minute_t", "column", "window", "text", "label", "class"]
DICT_KEYS = ["column", "window", "class", "label"]
DAY_KEY = "day"
EMPTY_WORD = "EMPTY"
EMPTY_TEXTS = ("", EMPTY_WORD)
VALUE_WORD = "VALUE"
WORD_TYPE = pa.dictionary(pa.int32(), pa.string())


def read_list(path: Path) -> pa.Table:
    """The build list's five needed columns; Refused when it is unreadable or lacks one."""
    try:
        with pq.ParquetFile(path) as pf:
            lacking = [c for c in NEEDED if c not in pf.schema_arrow.names]
            if lacking:
                raise Refused(f"list {path} lacks column(s) {lacking}")
            return pf.read(columns=NEEDED)
    except (OSError, pa.ArrowException) as e:
        raise Refused(f"list {path} unreadable: {e}") from e


def day_of(p: Path) -> int:
    """The day YYYYMMDD of a layer file, from its day=D folder name."""
    return int(p.parent.name.split("=", 1)[1])


def no_empty_text(pf: pq.ParquetFile) -> bool:
    """True when the footer proves no text is empty: in every row group no null, and no empty word between min and max.

    Without full statistics nothing is proved, and the text is read.
    """
    at = pf.schema.names.index("text")
    for g in range(pf.metadata.num_row_groups):
        s = pf.metadata.row_group(g).column(at).statistics
        if s is None or not (s.has_min_max and s.has_null_count) or s.null_count or any(s.min <= w <= s.max for w in EMPTY_TEXTS):
            return False
    return True


def _text_words(text: pa.ChunkedArray) -> pa.Array:
    """The text column kept only as far as the check needs it: EMPTY for a null, blank or EMPTY text, VALUE for any other."""
    empty = pc.call_function("is_in", [text], pc.SetLookupOptions(pa.array([*EMPTY_TEXTS, None], text.type)))
    codes = empty.combine_chunks().cast(pa.int32())
    return pa.DictionaryArray.from_arrays(codes, pa.array([VALUE_WORD, EMPTY_WORD]))


def _read_one(p: Path) -> pa.Table:
    """The key columns of one layer file (one open, one read, no folder scan) plus its day, from its day=D folder name.

    The text is most of a file's bytes: it is read only when the footer cannot prove that none is empty, and kept as
    EMPTY or VALUE. Where none is empty, label and class (an EMPTY's reason) are not read either and stay null.
    The calling thread does all the reading: pyarrow's own threads would not carry the worker's priority (ruling 9).
    """
    with pq.ParquetFile(p, read_dictionary=DICT_KEYS, pre_buffer=False) as pf:
        full = no_empty_text(pf)
        t = pf.read(columns=[k for k in KEYS if not (full and k in ("text", "label", "class"))], use_threads=False)
    n = t.num_rows
    if full:
        none = pa.nulls(n, WORD_TYPE)
        text = pa.DictionaryArray.from_arrays(pa.array(np.zeros(n, np.int32)), pa.array([VALUE_WORD]))
        made = {"text": text, "label": none, "class": none}
    else:
        made = {"text": _text_words(t.column("text"))}
    made[DAY_KEY] = pa.array(np.full(n, day_of(p), np.int64))
    return pa.table({k: made[k] if k in made else t.column(k) for k in [*KEYS, DAY_KEY]})


def read_layer_days(paths: list[Path]) -> pa.Table | None:
    """The key columns of layer files of several days, each file read once, with the day of each row's file.

    None when any file cannot be read; the caller then reads them one by one (read_layer_each).
    """
    try:
        t = pa.concat_tables([_read_one(p) for p in paths])
    except (OSError, ValueError, pa.ArrowException):
        return None
    return t.unify_dictionaries()


def read_layer_each(paths: list[Path]) -> list[pa.Table]:
    """Fallback after a failed read: each file alone; an unreadable file is named on stdout and its lines count as absent."""
    tables = []
    for p in paths:
        t = read_layer_days([p])
        if t is None:
            print(f"unreadable layer file {p}")
        else:
            tables.append(t)
    return tables
