"""approval_checks, what its files share: the settings, the lines of a check, its outcome, and the reader of a table."""
import datetime
import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

PASS, FAIL, CANNOT = "PASS", "FAIL", "CANNOT TELL"
FIRST_REFUSED = datetime.date(2026, 6, 1)  # the lab's fixed law, not a setting
REFUSED_S = int(datetime.datetime(2026, 6, 1, tzinfo=datetime.UTC).timestamp())
NOISE = 1e-9
MOST_NAMED = 5
WHOLE, NUMBER, WORD, FLAG = "whole number", "number", "word", "yes or no"

Rows = list[dict[str, Any]]


class RefusedCall(Exception):
    """The call, the settings or an input is wrong: exit 2, nothing written."""


class Fault(Exception):
    """The check itself cannot be trusted: exit 3, nothing written."""


@dataclass(frozen=True)
class Settings:
    """The values of settings.parquet, each read as its type."""

    half_day: str
    seed: int
    age_max_s: float
    share_clocks: float
    clocks_over_zero: float
    share_late: float
    share_cliff: float
    cliff_step: float
    children: int
    reader: Path
    provenance: Path


@dataclass(frozen=True)
class Line:
    """One pass line; detail is printed after the result."""

    name: str
    value: float | None
    limit: float | None
    result: str
    detail: str = ""


@dataclass(frozen=True)
class Outcome:
    """What a check found: its lines, more printed lines, why it cannot be told (empty when it can), the files read."""

    lines: list[Line]
    inputs: list[Path]
    said: list[str] = field(default_factory=list)
    why: list[str] = field(default_factory=list)

    def last_line(self) -> str:
        """PASS, FAIL (the lines) or CANNOT TELL (why)."""
        failed = [x.name for x in self.lines if x.result == FAIL]
        if failed:
            return f"{FAIL} ({', '.join(failed)})"
        return f"{CANNOT} ({named(self.why)})" if self.why else PASS


def named(texts: Iterable[str]) -> str:
    """The texts on one line, each once, the first few and how many more."""
    kept = [" ".join(x.split()) for x in dict.fromkeys(texts)]
    more = [f"and {len(kept) - MOST_NAMED} more"] if len(kept) > MOST_NAMED else []
    return ", ".join(kept[:MOST_NAMED] + more)


def is_empty(value: Any) -> bool:
    """No value: null or not a number."""
    return value is None or (isinstance(value, float) and math.isnan(value))


def number_text(value: float | None) -> str:
    """A number as it is printed, with at most ten decimals; none when there is no value."""
    if value is None:
        return "none"
    text = f"{value:.10f}".rstrip("0").rstrip(".")
    if float(text) == 0:
        return f"{value:.3g}" if value else "0"
    return text


def is_kind(kind: pa.DataType, want: str) -> bool:
    """Whether a column's type is of the kind the contract names."""
    if pa.types.is_dictionary(kind):
        kind = kind.value_type
    if want == WHOLE:
        return pa.types.is_integer(kind)
    if want == FLAG:
        return pa.types.is_boolean(kind)
    if want == WORD:
        return pa.types.is_string(kind) or pa.types.is_large_string(kind)
    return pa.types.is_integer(kind) or pa.types.is_floating(kind) or pa.types.is_null(kind)


def load_columns(path: Path, kinds: dict[str, str], optional: dict[str, str], every: bool = False) -> pa.Table:
    """The columns of kinds, those of optional that are there, or every column; refused when one is missing or of
    another type, and when a t or day is from the first refused day on."""
    if not path.is_file():
        raise RefusedCall(f"no such file: {path}")
    try:
        with pq.ParquetFile(path) as f:
            names = f.schema_arrow.names
            gone = [c for c in kinds if c not in names]
            if gone:
                raise RefusedCall(f"{path.name} has no column {', '.join(gone)}")
            want = {**kinds, **{c: k for c, k in optional.items() if c in names}}
            table = f.read(columns=names if every else list(want))
    except pa.ArrowException as exc:
        raise RefusedCall(f"{path.name} cannot be read: {exc}") from exc
    wrong = [c for c, kind in want.items() if not is_kind(table.schema.field(c).type, kind)]
    if wrong:
        raise RefusedCall(f"{path.name}: {', '.join(f'{c} is not a {want[c]}' for c in wrong)}")
    check_days(table, path.name)
    return table


def check_days(table: pa.Table, name: str) -> None:
    """Refused when a t, known_t or day of the table is from the first refused day on."""
    for column in ("t", "known_t"):
        kind = table.schema.field(column).type if column in table.column_names else None
        if kind is None or not (pa.types.is_integer(kind) or pa.types.is_floating(kind)):
            continue
        last = pc.call_function("max", [table[column]]).as_py()
        if last is not None and last >= REFUSED_S:
            raise RefusedCall(f"{name} holds a {column} from {FIRST_REFUSED} on")
    if "day" in table.column_names:
        days = [str(d).replace("-", "")[:8] for d in table["day"].unique().to_pylist() if d is not None]
        if days and max(days) >= FIRST_REFUSED.strftime("%Y%m%d"):
            raise RefusedCall(f"{name} holds a day from {FIRST_REFUSED} on")


def check_keys(table: pa.Table, keys: tuple[str, ...], name: str) -> None:
    """Refused when a key is empty or two rows have one key."""
    empty = [k for k in keys if table[k].null_count]
    if empty:
        raise RefusedCall(f"{name}: a row with no {', '.join(empty)}")
    if len(set(zip(*(table[k].to_pylist() for k in keys), strict=True))) < table.num_rows:
        raise RefusedCall(f"{name}: two rows of one {', '.join(keys)}")
