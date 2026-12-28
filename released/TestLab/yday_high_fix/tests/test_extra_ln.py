"""yday_high_fix T3 extra tests (tester4, 9 Dec 2026): the lines no T2 test ran.

Each test names the source lines it runs: the guard loaded from src/settings.json (41-50), a bad --days text (83-84), a day
with no price at all (115), the reason "no price today yet" (175), a guard that cannot be loaded (224-226), a coin with no
allowed day (230), a write that fails (238-240) and the file run as a script (245).
"""

import json
import math
import runpy
import sys
import types

import numpy as np
import pyarrow.parquet as pq
import pytest
from test_yday_high_fix import D16, D17, E17, World, args_of, run_tool

import yday_high_fix as tool


@pytest.fixture
def no_guard(monkeypatch):
    """no guard_v9g in sys.modules for the test, put back after"""
    monkeypatch.delitem(sys.modules, "guard_v9g", raising=False)
    yield
    sys.modules.pop("guard_v9g", None)


def test_extra_ln_guard_loaded_from_settings_folder(tmp_path, monkeypatch, no_guard):
    gdir = tmp_path / "gfolder"
    gdir.mkdir()
    (gdir / "guard_v9g.py").write_text("MARK = 'planted guard file'\n")
    sdir = tmp_path / "src"
    sdir.mkdir()
    (sdir / "settings.json").write_text(json.dumps({"guard": str(gdir)}))
    monkeypatch.setattr(tool, "HERE", str(sdir))
    g = tool.load_guard()
    assert g.MARK == "planted guard file"
    assert sys.modules["guard_v9g"] is g
    # a second call gives the one already loaded
    assert tool.load_guard() is g


def test_extra_ln_guard_folder_missing_refused(tmp_path, monkeypatch, no_guard):
    sdir = tmp_path / "src"
    sdir.mkdir()
    (sdir / "settings.json").write_text(json.dumps({"other": "x"}))
    monkeypatch.setattr(tool, "HERE", str(sdir))
    with pytest.raises(ImportError):
        tool.load_guard()
    out = tmp_path / "out"
    assert tool.main(["--coin", "HYPE", "--out", str(out)]) == 2
    assert not out.exists()


def test_extra_ln_bad_day_text_refused(tmp_path):
    w = World(tmp_path, [D16, D17])
    assert run_tool(w, args_of(w, ["2026-02-3x"])) == 2
    assert not w.out.exists() or not any(w.out.iterdir())


def test_extra_ln_day_levels_with_no_price():
    hi, lo = tool.day_levels(np.array([np.nan, np.nan]))
    assert math.isnan(hi) and math.isnan(lo)
    hi, lo = tool.day_levels(np.array([], dtype=np.float64))
    assert math.isnan(hi) and math.isnan(lo)
    assert tool.day_levels(np.array([2.0, np.nan, 1.0, 3.0])) == (3.0, 1.0)


def test_extra_ln_why_texts():
    assert tool.why_of(True, False, False) == ""
    assert tool.why_of(True, False, True) == tool.WHY_TODAY
    assert tool.why_of(False, True, True) == "; ".join([tool.WHY_MID, tool.WHY_PREV, tool.WHY_TODAY])


def test_extra_ln_first_minute_without_price_today(tmp_path):
    # every 3-second bin of 17 Feb's first two minutes is NaN: those minutes have no today level and say why
    w = World(tmp_path, [D16, D17], nan_ends=list(range(E17 + 3, E17 + 121, 3)))
    assert run_tool(w, args_of(w, [D17])) == 0
    by_t = {r["t"]: r for r in pq.ParquetFile(w.out / f"{w.coin}.parquet").read().to_pylist()}
    for t in (E17 + 60, E17 + 120):
        r = by_t[t]
        assert math.isnan(r["today_high"]) and math.isnan(r["C11.S01"]) and math.isnan(r["C11.S02"])
        assert tool.WHY_TODAY in r["why"]
        assert not math.isnan(r["C11.S06"])
    assert not math.isnan(by_t[E17 + 180]["today_high"]) and by_t[E17 + 180]["why"] == ""
    rec = pq.ParquetFile(w.out / f"{w.coin}_receipt.parquet").read().to_pylist()[0]
    assert rec["nan_rows"] == 2 and tool.WHY_TODAY in rec["nan_reasons"]


def test_extra_ln_coin_with_no_allowed_day_refused(tmp_path):
    w = World(tmp_path, [D16, D17])
    w.guard.ALLOWED_CD = frozenset(cd for cd in w.allowed if cd[0] != w.coin)
    assert w.coin in w.guard.COINS
    assert run_tool(w, args_of(w, None)) == 2
    assert not w.out.exists() or not any(w.out.iterdir())


def test_extra_ln_write_failure_exit_3(tmp_path):
    w = World(tmp_path, [D16, D17])
    blocker = tmp_path / "a_file"
    blocker.write_text("not a folder")
    assert run_tool(w, args_of(w, [D17], out=blocker)) == 3
    assert blocker.read_text() == "not a folder"


def test_extra_ln_run_as_script(tmp_path, monkeypatch):
    w = World(tmp_path, [D16, D17])
    monkeypatch.setitem(sys.modules, "guard_v9g", w.guard)
    monkeypatch.setattr(sys, "argv", ["yday_high_fix.py", "--coin", "DOGE", "--out", str(w.out)])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(tool.__file__, run_name="__main__")
    assert stop.value.code == 2
    assert isinstance(w.guard, types.ModuleType)
