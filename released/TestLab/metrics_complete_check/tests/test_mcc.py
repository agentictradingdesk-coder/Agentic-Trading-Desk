"""T2 tests of metrics_complete_check (tester3, 2026-12-12), written before the code.

Claims are from SCOPE.md, answers.toml and ASK.md rulings 1 and 2, never from src.
Every planted table copies the real schemas at run time: the list is a subset of the real
FULL_BUILD_LIST_V1.parquet (its own schema), and each planted layer file uses the schema of a
real TABLE/coin=BTC/day=20251015 layer file, with minute_t in the type and unit stored there.
The tool is called in process: metrics_complete_check.main(argv) -> exit code (argparse refusals
may raise SystemExit, read as the exit code).
"""
from __future__ import annotations

import calendar
import datetime as dt
import functools
import os
import tempfile
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

LIST_REAL = Path("${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet")
ROOT_REAL = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE")
DAY_REAL = 20251015
DAY_DIR_REAL = ROOT_REAL / "coin=BTC" / f"day={DAY_REAL}"
KEYS = ["minute_t", "column", "window", "text", "label", "class"]
TABLE_KIND = "table line"
STATES = {"PRESENT", "PARTIAL", "MISSING", "EMPTY_NO_REASON", "NOT_IN_STORE"}
DAY_SECS = 86400
LAST_TEST_DAY = 20260531  # ARCHITECTURE 3.3: no data from 1 Jun 2026 on in the build's own tests
PD = 20251015  # planted day (a planted root, real schema)
PD2 = 20251016


# ---------------------------------------------------------------- real schema, read at run time
def _read(path: Path, columns: list[str] | None = None) -> pa.Table:
    """Read a parquet file with ParquetFile (CA023)."""
    return pq.ParquetFile(path).read(columns=columns)


@functools.cache
def _real_list() -> pa.Table:
    """The real build list, all columns as stored (read once per session)."""
    return _read(LIST_REAL)


@functools.cache
def _real_layer_file() -> Path:
    """The first real layer file of the real day that the list names."""
    lst = _real_list()
    for kind, layer in zip(lst.column("kind").to_pylist(), lst.column("layer").to_pylist(), strict=True):
        if kind == TABLE_KIND and (DAY_DIR_REAL / f"{layer}.parquet").is_file():
            return DAY_DIR_REAL / f"{layer}.parquet"
    raise AssertionError("no real layer file of the list found under the real day")


@functools.cache
def _layer_schema() -> pa.Schema:
    """The schema of a real layer file (15 columns as stored)."""
    return pq.ParquetFile(_real_layer_file()).schema_arrow


@functools.cache
def _scale() -> int:
    """Store units per second of minute_t, from the stored type (timestamp unit or int magnitude)."""
    t = _layer_schema().field("minute_t").type
    if pa.types.is_timestamp(t):
        return {"s": 1, "ms": 1000, "us": 1_000_000, "ns": 1_000_000_000}[t.unit]
    first = _read(_real_layer_file(), ["minute_t"]).column("minute_t").to_pylist()[0]
    v = int(first)
    for sc in (1, 1000, 1_000_000, 1_000_000_000):
        if v // sc < 10_000_000_000:
            return sc
    raise AssertionError(f"minute_t unit unknown: {v}")


def _secs(arr: pa.ChunkedArray | pa.Array) -> list[int]:
    """minute_t as python int seconds, by separate code from the tool."""
    a = arr.combine_chunks() if isinstance(arr, pa.ChunkedArray) else arr
    if pa.types.is_timestamp(a.type):
        a = a.cast(pa.int64())
    sc = _scale()
    return [int(x) // sc for x in a.to_pylist()]


def _d0(day: int) -> int:
    """Unix seconds of day D at 00:00 UTC."""
    d = dt.date(day // 10000, day // 100 % 100, day % 100)
    return calendar.timegm(d.timetuple())


def _store_minutes(secs: list[int]) -> pa.Array:
    """Seconds into minute_t as the real store holds it."""
    t = _layer_schema().field("minute_t").type
    return pa.array([s * _scale() for s in secs], pa.int64()).cast(t)


# ---------------------------------------------------------------- planted list and layer files
def _planted_list(n_layers: int = 2, per_layer: int = 3) -> pa.Table:
    """A subset of the real list (its own schema): per_layer table lines of n_layers layers plus one other item."""
    lst = _real_list()
    kinds = lst.column("kind").to_pylist()
    layers = lst.column("layer").to_pylist()
    names = lst.column("name").to_pylist()
    wins = lst.column("window").to_pylist()
    picked: list[int] = []
    count: dict[str, int] = {}
    other = None
    for i, kind in enumerate(kinds):
        if kind != TABLE_KIND:
            other = i if other is None else other
            continue
        lay = layers[i]
        if names[i] is None or wins[i] is None or lay is None:
            continue
        if lay not in count and len(count) >= n_layers:
            continue
        if count.get(lay, 0) < per_layer:
            count[lay] = count.get(lay, 0) + 1
            picked.append(i)
    assert other is not None and len(count) == n_layers
    return lst.take(sorted([*picked, other]))


def _lines(lst: pa.Table) -> list[tuple[str, object, object]]:
    """(layer, name, window) of each table line of a list, in list order."""
    out = []
    for kind, lay, name, win in zip(*(lst.column(c).to_pylist() for c in ("kind", "layer", "name", "window")), strict=True):
        if kind == TABLE_KIND:
            out.append((lay, name, win))
    return out


def _rows(name: object, win: object, secs: list[int], text: str, label: str | None, klass: str | None) -> dict[str, list]:
    """Key column values of one line over the given minutes."""
    n = len(secs)
    return {"secs": secs, "column": [name] * n, "window": [win] * n, "text": [text] * n, "label": [label] * n, "class": [klass] * n}


def _write_layer(path: Path, parts: list[dict[str, list]]) -> None:
    """Write a layer file with the real 15-column schema; non-key columns are nulls."""
    schema = _layer_schema()
    keyv: dict[str, list] = {k: [] for k in ("secs", "column", "window", "text", "label", "class")}
    for p in parts:
        for k in keyv:
            keyv[k].extend(p[k])
    n = len(keyv["secs"])
    arrays = []
    for f in schema:
        if f.name == "minute_t":
            arrays.append(_store_minutes(keyv["secs"]))
        elif f.name in keyv:
            arrays.append(pa.array(keyv[f.name]).cast(f.type) if n else pa.array([], f.type))
        else:
            arrays.append(pa.nulls(n, f.type))
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_arrays(arrays, schema=schema), path)


def _full(day: int) -> list[int]:
    """The 1,440 minute ends of day D under the guard edges (d0, d0+86400]."""
    d0 = _d0(day)
    return [d0 + 60 * k for k in range(1, 1441)]


def _plant_day(root: Path, lst: pa.Table, day: int, change: dict | None = None) -> None:
    """Plant a complete day for every table line; change maps (name, window) to a parts list replacing it."""
    change = change or {}
    by_layer: dict[str, list[dict[str, list]]] = {}
    for lay, name, win in _lines(lst):
        parts = change.get((name, win), [_rows(name, win, _full(day), "1.5", None, None)])
        by_layer.setdefault(lay, []).extend(parts)
    for lay, parts in by_layer.items():
        _write_layer(root / "coin=BTC" / f"day={day}" / f"{lay}.parquet", parts)


def _run(argv: list[str]) -> int:
    """Call the tool in process; an argparse refusal is read from SystemExit.

    Imported here, after the scene is planted, so a test shows its planting works on the real schema.
    """
    import metrics_complete_check as mcc

    try:
        code = mcc.main(argv)
    except SystemExit as e:
        code = e.code
    return int(code or 0)


def _argv(root: Path, lst_path: Path, out: Path, days: str, coins: str = "BTC") -> list[str]:
    """The one command's arguments."""
    return ["--kind", "table", "--root", str(root), "--coins", coins, "--days", days, "--list", str(lst_path), "--out", str(out)]


def _scene(tmp: Path, lst: pa.Table | None = None) -> tuple[Path, Path, Path, pa.Table]:
    """A planted root, list file and out folder."""
    lst = lst if lst is not None else _planted_list()
    root, out = tmp / "TABLE", tmp / "OUT"
    root.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    lp = tmp / "LIST.parquet"
    pq.write_table(lst, lp)
    return root, lp, out, lst


def _result(out: Path, first: int, last: int, coin: str = "BTC") -> pa.Table:
    """The COMPLETE parquet the tool wrote."""
    p = out / f"COMPLETE_{coin}_{first}_{last}.parquet"
    assert p.is_file(), f"no output {p.name}"
    return _read(p)


def _by_id(res: pa.Table, day: int) -> dict[object, tuple[str, int]]:
    """list_id -> (state, minutes_present) for one day."""
    out = {}
    for d, lid, s, m in zip(*(res.column(c).to_pylist() for c in ("day", "list_id", "state", "minutes_present")), strict=True):
        if d == day:
            out[lid] = (s, m)
    return out


def _ids(lst: pa.Table, layer: str | None = None, table_only: bool = True) -> list[object]:
    """list_ids of the list (table lines, optionally of one layer), in list order."""
    out = []
    for lid, kind, lay in zip(*(lst.column(c).to_pylist() for c in ("list_id", "kind", "layer")), strict=True):
        if (not table_only or kind == TABLE_KIND) and (layer is None or lay == layer):
            out.append(lid)
    return out


def _other_ids(lst: pa.Table) -> list[object]:
    """list_ids of the model input / form / word items."""
    return [lid for lid, k in zip(lst.column("list_id").to_pylist(), lst.column("kind").to_pylist(), strict=True) if k != TABLE_KIND]


# ---------------------------------------------------------------- separate recount
def _is_empty(text: object) -> bool:
    """Ruling 2 point 4: text empty (or null) or the word EMPTY."""
    return text is None or text == "" or text == "EMPTY"


def _has_reason(label: object, klass: object) -> bool:
    """Ruling 2 point 4: label starts 'EMPTY:' or class is 'empty'."""
    return (isinstance(label, str) and label.startswith("EMPTY:")) or klass == "empty"


def _recount_layer(path: Path, day: int) -> dict[tuple[object, object], tuple[set[int], int]]:
    """(column, window) -> (present minutes, no-reason minute count) inside (d0, d0+86400]."""
    d0 = _d0(day)
    t = _read(path, KEYS)
    secs = _secs(t.column("minute_t"))
    acc: dict[tuple[object, object], tuple[set[int], set[int]]] = {}
    cols = [t.column(c).to_pylist() for c in ("column", "window", "text", "label", "class")]
    for s, col, win, text, label, klass in zip(secs, *cols, strict=True):
        if not d0 < s <= d0 + DAY_SECS:
            continue
        pres, bad = acc.setdefault((col, win), (set(), set()))
        if _is_empty(text) and not _has_reason(label, klass):
            bad.add(s)
        else:
            pres.add(s)
    return {k: (p - b, len(b)) for k, (p, b) in acc.items()}


def _recount_state(pres: int, bad: int) -> str:
    """D4: an EMPTY without reason wins; then all, none or some minutes."""
    if bad:
        return "EMPTY_NO_REASON"
    return "PRESENT" if pres == 1440 else "MISSING" if pres == 0 else "PARTIAL"


def _recount(root: Path, lst: pa.Table, day: int, coin: str = "BTC") -> dict[object, tuple[str, int]]:
    """Expected (state, minutes_present) per list_id for one coin-day, by separate code."""
    cache: dict[str, dict] = {}
    out = {}
    for lid, kind, lay, name, win in zip(*(lst.column(c).to_pylist() for c in ("list_id", "kind", "layer", "name", "window")), strict=True):
        if kind != TABLE_KIND:
            out[lid] = ("NOT_IN_STORE", 0)
            continue
        if lay not in cache:
            p = root / f"coin={coin}" / f"day={day}" / f"{lay}.parquet"
            try:
                cache[lay] = _recount_layer(p, day) if p.is_file() else {}
            except (OSError, pa.ArrowException):
                cache[lay] = {}
        pres, bad = cache[lay].get((name, win), (set(), 0))
        out[lid] = (_recount_state(len(pres), bad), len(pres))
    return out


# ---------------------------------------------------------------- known answers
def test_known_example1_complete_day(tmp_path: Path) -> None:
    """F1 F2 Example 1: a complete planted day: exit 0, table lines PRESENT 1,440, other items NOT_IN_STORE 0."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    assert _run(_argv(root, lp, out, str(PD))) == 0
    res = _result(out, PD, PD)
    assert res.num_rows == lst.num_rows
    assert res.column("list_id").to_pylist() == lst.column("list_id").to_pylist()
    got = _by_id(res, PD)
    for lid in _ids(lst):
        assert got[lid] == ("PRESENT", 1440)
    for lid in _other_ids(lst):
        assert got[lid] == ("NOT_IN_STORE", 0)
    assert set(res.column("coin").to_pylist()) == {"BTC"}


def test_known_output_columns_and_types(tmp_path: Path) -> None:
    """F1: columns coin string, day int32 YYYYMMDD, list_id as stored, state string, minutes_present int32."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    _run(_argv(root, lp, out, str(PD)))
    sch = _result(out, PD, PD).schema
    assert sch.names == ["coin", "day", "list_id", "state", "minutes_present"]
    assert pa.types.is_string(sch.field("coin").type) or pa.types.is_large_string(sch.field("coin").type)
    assert sch.field("day").type == pa.int32()
    assert sch.field("list_id").type == lst.schema.field("list_id").type
    assert pa.types.is_string(sch.field("state").type) or pa.types.is_large_string(sch.field("state").type)
    assert sch.field("minutes_present").type == pa.int32()


def test_known_example2_empty_with_reason(tmp_path: Path) -> None:
    """F3 Example 2: lines written EMPTY with a reason (label 'EMPTY: ...' or class 'empty') are PRESENT, exit 0."""
    root, lp, out, lst = _scene(tmp_path)
    lines = _lines(lst)
    (_, n1, w1), (_, n2, w2) = lines[0], lines[1]
    change = {
        (n1, w1): [_rows(n1, w1, _full(PD), "EMPTY", "EMPTY: input X1.HLFLOWX missing", None)],
        (n2, w2): [_rows(n2, w2, _full(PD), "", None, "empty")],
    }
    _plant_day(root, lst, PD, change)
    assert _run(_argv(root, lp, out, str(PD))) == 0
    got = _by_id(_result(out, PD, PD), PD)
    assert all(got[lid] == ("PRESENT", 1440) for lid in _ids(lst))


def test_known_example3_deleted_layer(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """F4 Example 3: one layer file deleted: exit 1, table written, that layer's lines MISSING 0, others PRESENT."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    gone = _lines(lst)[0][0]
    (root / "coin=BTC" / f"day={PD}" / f"{gone}.parquet").unlink()
    assert _run(_argv(root, lp, out, str(PD))) == 1
    got = _by_id(_result(out, PD, PD), PD)
    for lid in _ids(lst):
        lay_ids = _ids(lst, gone)
        assert got[lid] == (("MISSING", 0) if lid in lay_ids else ("PRESENT", 1440))
    text = capsys.readouterr().out
    for lid in _ids(lst, gone):
        assert str(lid) in text


def test_known_partial_minutes(tmp_path: Path) -> None:
    """F5: a line with 100 minutes cut is PARTIAL with 1,340; exit 1."""
    root, lp, out, lst = _scene(tmp_path)
    _, n, w = _lines(lst)[0]
    _plant_day(root, lst, PD, {(n, w): [_rows(n, w, _full(PD)[100:], "2", None, None)]})
    assert _run(_argv(root, lp, out, str(PD))) == 1
    got = _by_id(_result(out, PD, PD), PD)
    assert got[_ids(lst)[0]] == ("PARTIAL", 1340)


def test_known_empty_no_reason(tmp_path: Path) -> None:
    """F5 D4: one minute 'EMPTY' with no reason gives EMPTY_NO_REASON (wins over PARTIAL), exit 1."""
    root, lp, out, lst = _scene(tmp_path)
    _, n, w = _lines(lst)[0]
    full = _full(PD)
    parts = [_rows(n, w, full[1:], "3", None, None), _rows(n, w, full[:1], "EMPTY", None, None)]
    _plant_day(root, lst, PD, {(n, w): parts})
    assert _run(_argv(root, lp, out, str(PD))) == 1
    assert _by_id(_result(out, PD, PD), PD)[_ids(lst)[0]][0] == "EMPTY_NO_REASON"


def test_known_blank_text_no_reason(tmp_path: Path) -> None:
    """F5: a blank text with a label not starting 'EMPTY:' and another class is EMPTY_NO_REASON."""
    root, lp, out, lst = _scene(tmp_path)
    _, n, w = _lines(lst)[1]
    _plant_day(root, lst, PD, {(n, w): [_rows(n, w, _full(PD), "", "no reason here", "value")]})
    assert _run(_argv(root, lp, out, str(PD))) == 1
    assert _by_id(_result(out, PD, PD), PD)[_ids(lst)[1]][0] == "EMPTY_NO_REASON"


def test_known_day_folder_absent_two_days(tmp_path: Path) -> None:
    """F1 F4: two days asked, the second day folder absent: rows of both days ascending, day 2 MISSING 0, exit 1."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    assert _run(_argv(root, lp, out, f"{PD}-{PD2}")) == 1
    res = _result(out, PD, PD2)
    assert res.num_rows == 2 * lst.num_rows
    assert res.column("day").to_pylist() == [PD] * lst.num_rows + [PD2] * lst.num_rows
    assert res.column("list_id").to_pylist() == lst.column("list_id").to_pylist() * 2
    got2 = _by_id(res, PD2)
    assert all(got2[lid] == ("MISSING", 0) for lid in _ids(lst))
    assert all(got2[lid] == ("NOT_IN_STORE", 0) for lid in _other_ids(lst))


def test_known_rerun_same_bytes(tmp_path: Path) -> None:
    """N5: a re-run writes byte-identical output."""
    root, lp, out, lst = _scene(tmp_path)
    _, n, w = _lines(lst)[0]
    _plant_day(root, lst, PD, {(n, w): [_rows(n, w, _full(PD)[7:], "4", None, None)]})
    _run(_argv(root, lp, out, str(PD)))
    first = (out / f"COMPLETE_BTC_{PD}_{PD}.parquet").read_bytes()
    out2 = tmp_path / "OUT2"
    out2.mkdir()
    _run(_argv(root, lp, out2, str(PD)))
    assert (out2 / f"COMPLETE_BTC_{PD}_{PD}.parquet").read_bytes() == first


def test_known_rows_of_other_lines_ignored(tmp_path: Path) -> None:
    """A row of a column/window not in the list, or a listed name under another window, does not count."""
    root, lp, out, lst = _scene(tmp_path)
    _, n, w = _lines(lst)[0]
    other_win = f"{w}_not_this" if isinstance(w, str) else w
    parts = [_rows(n, other_win, _full(PD), "5", None, None), _rows("NOT_A_LISTED_COLUMN", w, _full(PD), "5", None, None)]
    _plant_day(root, lst, PD, {(n, w): parts})
    assert _run(_argv(root, lp, out, str(PD))) == 1
    assert _by_id(_result(out, PD, PD), PD)[_ids(lst)[0]] == ("MISSING", 0)


def test_known_duplicate_rows_count_once(tmp_path: Path) -> None:
    """minutes_present counts distinct minutes: a doubled row does not lift it above 1,440."""
    root, lp, out, lst = _scene(tmp_path)
    _, n, w = _lines(lst)[0]
    full = _full(PD)
    _plant_day(root, lst, PD, {(n, w): [_rows(n, w, full, "6", None, None), _rows(n, w, full[:50], "6", None, None)]})
    assert _run(_argv(root, lp, out, str(PD))) == 0
    assert _by_id(_result(out, PD, PD), PD)[_ids(lst)[0]] == ("PRESENT", 1440)


# ---------------------------------------------------------------- cut-off: the guard's day edges
def test_cutoff_day_edge_planted(tmp_path: Path) -> None:
    """F7: minutes shifted one minute early (00:00 of D in, 00:00 of D+1 out) give 1,439 PARTIAL; rows of other days are not counted."""
    root, lp, out, lst = _scene(tmp_path)
    (_, n1, w1), (_, n2, w2) = _lines(lst)[0], _lines(lst)[1]
    early = [s - 60 for s in _full(PD)]
    outside = [_d0(PD) - 3600, _d0(PD) + DAY_SECS + 60, _d0(PD) + 2 * DAY_SECS]
    change = {
        (n1, w1): [_rows(n1, w1, early, "7", None, None)],
        (n2, w2): [_rows(n2, w2, _full(PD), "7", None, None), _rows(n2, w2, outside, "EMPTY", None, None)],
    }
    _plant_day(root, lst, PD, change)
    assert _run(_argv(root, lp, out, str(PD))) == 1
    got = _by_id(_result(out, PD, PD), PD)
    ids = _ids(lst)
    assert got[ids[0]] == ("PARTIAL", 1439)
    assert got[ids[1]] == ("PRESENT", 1440)


def test_cutoff_minute_at_day_end_belongs_to_day(tmp_path: Path) -> None:
    """F7: only the 00:00 minute ending day D (d0+86400) present gives 1 minute for D, none for D+1's file."""
    root, lp, out, lst = _scene(tmp_path)
    _, n, w = _lines(lst)[0]
    _plant_day(root, lst, PD, {(n, w): [_rows(n, w, [_d0(PD) + DAY_SECS], "8", None, None)]})
    _plant_day(root, lst, PD2, {(n, w): [_rows(n, w, [_d0(PD2)], "8", None, None)]})
    assert _run(_argv(root, lp, out, f"{PD}-{PD2}")) == 1
    res = _result(out, PD, PD2)
    lid = _ids(lst)[0]
    assert _by_id(res, PD)[lid] == ("PARTIAL", 1)
    assert _by_id(res, PD2)[lid] == ("MISSING", 0)


# ---------------------------------------------------------------- planted wrong inputs
def _refused(tmp_path: Path, argv: list[str]) -> None:
    """Exit 2 and no COMPLETE file written."""
    out = Path(argv[argv.index("--out") + 1])
    assert _run(argv) == 2
    assert not list(out.glob("COMPLETE_*"))


def test_planted_unknown_coin(tmp_path: Path) -> None:
    """F8: no coin=COIN folder under ROOT: exit 2, no table."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    _refused(tmp_path, _argv(root, lp, out, str(PD), coins="NOSUCHCOIN"))


def test_planted_bad_day_text(tmp_path: Path) -> None:
    """F8: a day not YYYYMMDD: exit 2, no table."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    _refused(tmp_path, _argv(root, lp, out, "2025-10-15"))


def test_planted_impossible_date(tmp_path: Path) -> None:
    """F8: a YYYYMMDD that is no date (month 13): exit 2, no table."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    _refused(tmp_path, _argv(root, lp, out, "20251301"))


def test_planted_first_after_last(tmp_path: Path) -> None:
    """F8: first day after last: exit 2, no table."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    _refused(tmp_path, _argv(root, lp, out, f"{PD2}-{PD}"))


def test_planted_root_missing(tmp_path: Path) -> None:
    """F8: ROOT missing: exit 2, no table."""
    _, lp, out, _ = _scene(tmp_path)
    _refused(tmp_path, _argv(tmp_path / "NO_ROOT", lp, out, str(PD)))


def test_planted_list_unreadable(tmp_path: Path) -> None:
    """F8: a list file that is not parquet: exit 2, no table."""
    root, _, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    bad = tmp_path / "BAD_LIST.parquet"
    bad.write_bytes(b"not a parquet file")
    _refused(tmp_path, _argv(root, bad, out, str(PD)))


def test_planted_list_missing_file(tmp_path: Path) -> None:
    """F8: a list path that does not exist: exit 2, no table."""
    root, _, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    _refused(tmp_path, _argv(root, tmp_path / "NO_LIST.parquet", out, str(PD)))


@pytest.mark.parametrize("col", ["list_id", "kind", "layer", "name", "window"])
def test_planted_list_lacks_column(tmp_path: Path, col: str) -> None:
    """F8: a list lacking a needed column: exit 2, no table."""
    root, _, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    bad = tmp_path / "LIST_NO_COL.parquet"
    pq.write_table(lst.drop_columns([col]), bad)
    _refused(tmp_path, _argv(root, bad, out, str(PD)))


def test_planted_kind_wparts_refused(tmp_path: Path) -> None:
    """F8 D1: --kind wparts before its reader exists: exit 2, no table."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    argv = _argv(root, lp, out, str(PD))
    argv[argv.index("table")] = "wparts"
    _refused(tmp_path, argv)


def test_planted_unreadable_layer_file(tmp_path: Path) -> None:
    """6.5: a layer file present but unreadable: its lines MISSING 0, table written, exit 1."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    lay = _lines(lst)[0][0]
    (root / "coin=BTC" / f"day={PD}" / f"{lay}.parquet").write_bytes(b"garbage, not parquet")
    assert _run(_argv(root, lp, out, str(PD))) == 1
    got = _by_id(_result(out, PD, PD), PD)
    assert all(got[lid] == ("MISSING", 0) for lid in _ids(lst, lay))


def test_planted_writes_nothing_into_store(tmp_path: Path) -> None:
    """SCOPE: its only output is the COMPLETE parquet; the store is left as it was."""
    root, lp, out, lst = _scene(tmp_path)
    _plant_day(root, lst, PD)
    before = sorted((str(p), p.stat().st_size) for p in root.rglob("*"))
    _run(_argv(root, lp, out, str(PD)))
    assert sorted((str(p), p.stat().st_size) for p in root.rglob("*")) == before
    assert [p.name for p in out.iterdir()] == [f"COMPLETE_BTC_{PD}_{PD}.parquet"]


# ---------------------------------------------------------------- properties (hypothesis)
@settings(max_examples=15, deadline=None)
@given(
    cut=st.lists(st.integers(min_value=0, max_value=1439), max_size=60, unique=True),
    bad=st.lists(st.integers(min_value=0, max_value=1439), max_size=3, unique=True),
    reason=st.sampled_from(["label", "class", "none"]),
)
def test_property_state_follows_counts(cut: list[int], bad: list[int], reason: str) -> None:
    """For any cut minutes and empties: minutes_present = kept minutes, and the state follows the rule of ruling 1 point 4."""
    with tempfile.TemporaryDirectory() as td:
        root, lp, out, lst = _scene(Path(td))
        _, n, w = _lines(lst)[0]
        full = _full(PD)
        bad_set = set(bad) - set(cut)
        keep = [s for i, s in enumerate(full) if i not in set(cut) and i not in bad_set]
        empties = [full[i] for i in sorted(bad_set)]
        lab, kl = {"label": ("EMPTY: planted", None), "class": (None, "empty"), "none": (None, None)}[reason]
        parts = [_rows(n, w, keep, "9", None, None), _rows(n, w, empties, "EMPTY", lab, kl)]
        _plant_day(root, lst, PD, {(n, w): parts})
        code = _run(_argv(root, lp, out, str(PD)))
        state, mins = _by_id(_result(out, PD, PD), PD)[_ids(lst)[0]]
        reasoned = reason != "none"
        exp_mins = len(keep) + (len(empties) if reasoned else 0)
        exp_state = _recount_state(exp_mins, 0 if reasoned else len(empties))
        assert (state, mins) == (exp_state, exp_mins)
        assert 0 <= mins <= 1440
        assert code == (0 if exp_state == "PRESENT" else 1)


@settings(max_examples=10, deadline=None)
@given(drop=st.lists(st.integers(min_value=0, max_value=5), max_size=6, unique=True))
def test_property_one_row_per_list_id_and_exit_rule(drop: list[int]) -> None:
    """Whatever lines are dropped: one row per list_id in list order, states in the five words, exit 0 iff all PRESENT/NOT_IN_STORE."""
    with tempfile.TemporaryDirectory() as td:
        root, lp, out, lst = _scene(Path(td))
        lines = _lines(lst)
        change = {(lines[i][1], lines[i][2]): [] for i in drop if i < len(lines)}
        _plant_day(root, lst, PD, change)
        code = _run(_argv(root, lp, out, str(PD)))
        res = _result(out, PD, PD)
        assert res.column("list_id").to_pylist() == lst.column("list_id").to_pylist()
        states = res.column("state").to_pylist()
        assert set(states) <= STATES
        ok = all(s in ("PRESENT", "NOT_IN_STORE") for s in states)
        assert code == (0 if ok else 1)


# ---------------------------------------------------------------- recount by separate code
def test_recount_planted_mixed_faults(tmp_path: Path) -> None:
    """Measure: on a planted day with every fault at once, each row equals the separate recount."""
    root, lp, out, lst = _scene(tmp_path, _planted_list(n_layers=3, per_layer=3))
    lines = _lines(lst)
    full = _full(PD)
    (_, a, wa), (_, b, wb), (_, c, wc) = lines[0], lines[1], lines[2]
    change = {
        (a, wa): [_rows(a, wa, full[::2], "1", None, None)],
        (b, wb): [_rows(b, wb, full[:-1], "1", None, None), _rows(b, wb, full[-1:], "", None, None)],
        (c, wc): [_rows(c, wc, full, "EMPTY", "EMPTY: reason", None)],
    }
    _plant_day(root, lst, PD, change)
    (root / "coin=BTC" / f"day={PD}" / f"{lines[-1][0]}.parquet").unlink()
    _run(_argv(root, lp, out, str(PD)))
    assert _by_id(_result(out, PD, PD), PD) == _recount(root, lst, PD)


# ---------------------------------------------------------------- speed
def _stored_days(coin: str) -> list[int]:
    """Stored days of a coin up to the last test day."""
    days = []
    for name in os.listdir(ROOT_REAL / f"coin={coin}"):
        if name.startswith("day=") and name[4:].isdigit() and int(name[4:]) <= LAST_TEST_DAY:
            days.append(int(name[4:]))
    return sorted(days)


def test_speed_full_coin_all_days(tmp_path: Path) -> None:
    """N1 Accepted when 2, as set by lab owner rulings 3, 10 and 11: BTC over all its stored days (to 31 May 2026)
    in at most 150 s (ruling 11) with --workers 8 (ruling 10), measured cold (the tool's first run here), real list."""
    days = _stored_days("BTC")
    assert days
    out = tmp_path / "OUT"
    out.mkdir()
    t0 = time.perf_counter()
    code = _run([*_argv(ROOT_REAL, LIST_REAL, out, f"{days[0]}-{days[-1]}"), "--workers", "8"])
    secs = time.perf_counter() - t0
    assert code in (0, 1)
    assert secs <= 150.0, f"{secs:.1f} s for {len(days)} days with 8 workers, over the 150 s of ruling 11"
    res = _result(out, days[0], days[-1])
    assert res.num_rows == _real_list().num_rows * len(_all_dates(days[0], days[-1]))


def test_speed_one_coin_day_one_worker(tmp_path: Path) -> None:
    """N1 Accepted when 2, as set by lab owner ruling 3: one real coin-day (BTC, the real sample day)
    in at most 2 s with --workers 1, real list."""
    out = tmp_path / "OUT"
    out.mkdir()
    t0 = time.perf_counter()
    code = _run([*_argv(ROOT_REAL, LIST_REAL, out, f"{DAY_REAL}-{DAY_REAL}"), "--workers", "1"])
    secs = time.perf_counter() - t0
    assert code in (0, 1)
    assert secs <= 2.0, f"{secs:.2f} s for one coin-day with 1 worker"
    res = _result(out, DAY_REAL, DAY_REAL)
    assert res.num_rows == _real_list().num_rows


def _all_dates(first: int, last: int) -> list[int]:
    """Every calendar day from first to last as YYYYMMDD."""
    d = dt.date(first // 10000, first // 100 % 100, first % 100)
    end = dt.date(last // 10000, last // 100 % 100, last % 100)
    out = []
    while d <= end:
        out.append(d.year * 10000 + d.month * 100 + d.day)
        d += dt.timedelta(days=1)
    return out


# ---------------------------------------------------------------- real stores (REAL GATE)
def test_real_btc_20251015_rows_and_recount(tmp_path: Path) -> None:
    """F1 F9: the real list on the real BTC 20251015 day: 1,312 rows in list order, every row equals the separate recount."""
    out = tmp_path / "OUT"
    out.mkdir()
    lst = _real_list()
    assert lst.num_rows == 1312
    code = _run(_argv(ROOT_REAL, LIST_REAL, out, str(DAY_REAL)))
    res = _result(out, DAY_REAL, DAY_REAL)
    assert res.num_rows == 1312
    assert res.column("list_id").to_pylist() == lst.column("list_id").to_pylist()
    assert set(res.column("day").to_pylist()) == {DAY_REAL}
    got = _by_id(res, DAY_REAL)
    exp = _recount(ROOT_REAL, lst, DAY_REAL)
    diff = [(k, got[k], exp[k]) for k in exp if got[k] != exp[k]]
    assert not diff, f"{len(diff)} rows differ from the recount, first {diff[:3]}"
    ok = all(s in ("PRESENT", "NOT_IN_STORE") for s, _ in got.values())
    assert code == (0 if ok else 1)
    assert sum(1 for s, _ in got.values() if s == "NOT_IN_STORE") == 77


def test_real_day_edge_shifted_copy(tmp_path: Path) -> None:
    """F7 guard day edge on real rows: a real layer file copied with every minute_t one minute early puts the 00:00 of D in and
    D+1 00:00 out; the tool's counts equal the recount, and no line keeps more minutes than the real file gives inside (d0, d0+86400]."""
    src = _real_layer_file()
    lay = src.stem
    real = _read(src)
    secs = _secs(real.column("minute_t"))
    shifted = _store_minutes([s - 60 for s in secs])
    idx = real.schema.get_field_index("minute_t")
    copy = real.set_column(idx, real.schema.field("minute_t"), shifted)
    root = tmp_path / "TABLE"
    dest = root / "coin=BTC" / f"day={DAY_REAL}" / f"{lay}.parquet"
    dest.parent.mkdir(parents=True)
    pq.write_table(copy, dest)
    full = _real_list()
    keep = [i for i, (k, l) in enumerate(zip(full.column("kind").to_pylist(), full.column("layer").to_pylist(), strict=True)) if k != TABLE_KIND or l == lay]
    lst = full.take(keep)
    lp = tmp_path / "LIST.parquet"
    pq.write_table(lst, lp)
    out = tmp_path / "OUT"
    out.mkdir()
    _run(_argv(root, lp, out, str(DAY_REAL)))
    got = _by_id(_result(out, DAY_REAL, DAY_REAL), DAY_REAL)
    exp_shift = _recount(root, lst, DAY_REAL)
    assert got == exp_shift
    exp_real = _recount(ROOT_REAL, lst, DAY_REAL)
    d0 = _d0(DAY_REAL)
    has_next = any(s == d0 + DAY_SECS + 60 for s in secs)
    for lid in _ids(lst):
        assert got[lid][1] <= exp_real[lid][1] + (1 if has_next else 0)
        assert got[lid][1] <= 1440
