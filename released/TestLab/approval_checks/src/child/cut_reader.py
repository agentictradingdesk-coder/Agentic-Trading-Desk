"""What a rule gets as onefmt_open: the real reader's calls, every value stamped after LAB_CUT_S handed on as nothing.

A call or name with no stamp to cut by is listed as uncut and refused. The store's step k of a day is stamped day start
+ k x step; a price bin, a minute and a row of a minute table at their ends.
"""
import datetime as _datetime
import importlib as _importlib
import importlib.util as _util
import os as _os
from typing import Any

import numpy as _np

_lab = _importlib.import_module("sitecustomize")
_CUT = int(_os.environ["LAB_CUT_S"])
_US = 1_000_000
_DAY_S = 86400
_NO_WORD, _NO_GRADE = -1, -128
_PASSED = ("COINS", "OPEN_COINS", "PARTS", "FIRST", "LAST", "Refused")
_counts = {"withheld": 0}


def _load(path: str) -> Any:
    """The real reader, and the folders it names as its own."""
    spec = _util.spec_from_file_location("the_real_reader", path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = _util.module_from_spec(spec)
    with _lab.at_work():
        spec.loader.exec_module(module)
    for name, value in vars(module).items():
        for text in [value] if isinstance(value, str) else value if isinstance(value, list | tuple) else []:
            if name.isupper() and isinstance(text, str) and _os.path.isabs(text) and len(text) > 1 and _os.path.isdir(text):
                _lab.note("folder", _os.path.realpath(text))
    return module


_real = _load(_os.environ["LAB_READER_PATH"])


def withheld() -> int:
    """How many values this process was not given."""
    return _counts["withheld"]


def _uncut(name: str) -> AttributeError:
    """A call that cannot be cut: listed, so that the check is told."""
    _lab.note("uncut", name)
    return AttributeError(f"cannot be cut: {name}")


def _ask(name: str, *args: Any, **more: Any) -> Any:
    """A call of the real reader."""
    with _lab.at_work():
        return getattr(_real, name)(*args, **more)


def _day_start(day: Any) -> int:
    """The unix second a day YYYYMMDD starts."""
    return int(_datetime.datetime.strptime(str(int(day)), "%Y%m%d").replace(tzinfo=_datetime.UTC).timestamp())


def _nothing(kind: _np.dtype, field: str) -> Any:
    """The store's own empty value of a field."""
    if kind.kind == "f":
        return _np.nan
    if kind.kind == "O":
        return None
    if field in ("w", "band"):
        return _NO_WORD if field == "w" else _NO_GRADE
    return _np.iinfo(kind).min if kind.kind == "i" else _np.iinfo(kind).max


def _full(values: _np.ndarray) -> int:
    """How many of the values are not empty."""
    if values.dtype.kind == "f":
        return int(_np.isfinite(values).sum())
    return sum(x not in (None, "") for x in values.ravel()) if values.dtype.kind == "O" else values.size


def _cut_steps(values: Any, day: Any, every: int, field: str) -> _np.ndarray:
    """The array (coins, steps) with every step stamped after the cut emptied."""
    out = _np.array(values)
    keep = min(out.shape[1], max(0, (_CUT - _day_start(day)) // every + 1))
    _counts["withheld"] += _full(out[:, keep:])
    out[:, keep:] = _nothing(out.dtype, field)
    return out


def _clock(call: str, code: str, day: Any, values: Any) -> int:
    """The seconds between two steps of a day's array; uncut when the array is not one day of even steps."""
    shape = _np.shape(values)
    if len(shape) != 2 or not shape[1] or _DAY_S % shape[1]:
        raise _uncut(call)
    every = _DAY_S // shape[1]
    try:
        told = _ask("step", code, day)
    except Exception:  # a candidate reading is not in the index of the store
        return every
    if told != every:
        raise _uncut(call)
    return every


def read(code: str, field: str, day: Any, coins: Any) -> _np.ndarray:
    """A clock reading, cut."""
    values = _ask("read", code, field, day, coins)
    return _cut_steps(values, day, _clock("read", code, day, values), field)


def candidate(code: str, field: str, day: Any, coins: Any) -> _np.ndarray:
    """A candidate reading, cut."""
    values = _ask("candidate", code, field, day, coins)
    return _cut_steps(values, day, _clock("candidate", code, day, values), field)


def text(code: str, day: Any, coins: Any) -> _np.ndarray:
    """A word reading, cut."""
    values = _ask("text", code, day, coins)
    return _cut_steps(values, day, _clock("text", code, day, values), "text")


def band(code: str, day: Any, coins: Any) -> _np.ndarray:
    """A reading's percent band, cut."""
    values = _ask("band", code, day, coins)
    return _cut_steps(values, day, _clock("band", code, day, values), "band")


def at(code: str, day: Any, coins: Any, step: int = 60) -> dict[str, _np.ndarray]:
    """A rows reading as known at each step, cut."""
    return {f: _cut_steps(x, day, int(step), f) for f, x in _ask("at", code, day, coins, step).items()}


def price_bins(day: Any, coins: Any, fields: Any = None) -> dict[str, dict[str, Any]]:
    """The 3 s price bins that end at or before the cut."""
    coins = list(coins)
    whole = _ask("price_bins", day, coins) if fields is None else _ask(
        "price_bins", day, coins, fields=("te", *(f for f in fields if f != "te")))
    out = {}
    for coin, arrays in whole.items():
        known = _np.asarray(arrays["te"]) <= _CUT * _US
        _counts["withheld"] += int((~known).sum())
        out[coin] = {f: _np.asarray(arrays[f])[known] for f in (arrays if fields is None else fields)}
    return out


def minute_close(day: Any, coin: str) -> Any:
    """The minute closes, empty for a minute that ends after the cut."""
    series = _ask("minute_close", day, coin).copy()
    late = _np.asarray(series.index) > _CUT
    _counts["withheld"] += int(series[late].notna().sum())
    series[late] = _np.nan
    return series


def _cut_frame(call: str, frame: Any) -> Any:
    """The rows of a minute table stamped (t, or as_of_utc, the minute's end) at or before the cut."""
    if "t" in frame.columns:
        ends = frame["t"]
    elif "as_of_utc" in frame.columns:
        pd = _importlib.import_module("pandas")
        ends = (pd.to_datetime(frame["as_of_utc"], utc=True) - pd.Timestamp(0, tz="UTC")) / pd.Timedelta(seconds=1)
    else:
        raise _uncut(call)
    known = ends <= _CUT
    _counts["withheld"] += int((~known).sum())
    return frame[known]


def hl_minutes(day: Any, coin: str) -> Any:
    """The minute file of the other exchange, cut."""
    return _cut_frame("hl_minutes", _ask("hl_minutes", day, coin))


def slim(coin: str) -> Any:
    """The alarm-size minutes, cut."""
    return _cut_frame("slim", _ask("slim", coin))


def step(code: str, day: Any) -> Any:
    """The clock of a reading: no reading's value."""
    return _ask("step", code, day)


def kind(code: str, day: Any) -> Any:
    """The kind of a reading: no reading's value."""
    return _ask("kind", code, day)


def codes(day: Any) -> Any:
    """The readings of a day: no reading's value."""
    return _ask("codes", day)


def __getattr__(name: str) -> Any:
    """The reader's plain names; any other call or name of it cannot be cut."""
    if name in _PASSED:
        return getattr(_real, name)
    if name.startswith("__"):
        raise AttributeError(name)
    raise _uncut(name)
