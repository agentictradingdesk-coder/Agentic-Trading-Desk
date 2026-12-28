"""Input and output boundary shared by the scorecards. UTC clocks are integer seconds."""
import pyarrow as pa

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from pandas.api.types import is_bool_dtype, is_numeric_dtype
from release_support import Refusal


def require(ok, message):
    if not ok:
        raise Refusal("INPUT", message)


def numbers(series):
    require(is_numeric_dtype(series) and not is_bool_dtype(series), f"{series.name}: numeric column required")
    values = series.to_numpy(dtype=float, na_value=np.nan)
    require(np.isfinite(values).all(), f"{series.name}: missing or nonfinite")
    return values


def integers(series):
    values = numbers(series)
    require((values == np.floor(values)).all(), f"{series.name}: integer required")
    return values


def chance(series):
    values = numbers(series)
    require(((values >= 0) & (values <= 1)).all(), f"{series.name}: chance outside [0,1]")


def unique(frame, keys):
    require(len(frame) and not frame[keys].isna().any().any() and not frame.duplicated(keys).any(),
            f"empty roster, missing or duplicate {keys}")


def inspect_parquet(path, columns, clocks, seal):
    # Inspect parquet metadata before materializing any rows. Reject mixed sealed files.
    try:
        f = pq.ParquetFile(path)
    except pa.ArrowInvalid as exc:
        raise Refusal("INPUT", f"invalid parquet: {exc}") from exc
    names = f.schema_arrow.names
    require(len(names) == len(set(names)) and len(names) == len(f.schema), "flat unique columns required")
    require(set(columns).issubset(names), f"{path}: missing {sorted(set(columns)-set(names))}")
    require(f.num_row_groups > 0, "empty parquet")
    for c in clocks:
        dtype = f.schema_arrow.field(c).type
        require(pa.types.is_integer(dtype) or pa.types.is_floating(dtype), f"{c}: numeric clock required")
        i = names.index(c)
        for group in range(f.num_row_groups):
            s = f.metadata.row_group(group).column(i).statistics
            require(s is not None and s.has_min_max and s.null_count == 0 and s.min > 0 and s.max < seal,
                    f"{path}: unavailable or sealed {c}")
    return f


def parquet(path, columns, clocks, seal):
    f = inspect_parquet(path, columns, clocks, seal)
    try:
        df = f.read(columns=columns).to_pandas()
    except pa.ArrowInvalid as exc:
        raise Refusal("INPUT", f"invalid parquet data: {exc}") from exc
    for c in clocks:
        integers(df[c])
    return df


def groups(frame):
    for keys in ([], ["month"], ["coin"], ["month", "coin"]):
        subsets = frame.groupby(keys, sort=True) if keys else [((),frame)]
        for key, group in subsets:
            vals = key if isinstance(key, tuple) else (key,)
            yield {"month":"ALL","coin":"ALL",**dict(zip(keys,vals))}, group


def ratio(n, d):
    return float(n / d) if d else np.nan
