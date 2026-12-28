"""T3 extra tests for sequence_reader_v0_20: the planted-fault run maps only tests that call the imported module, and the
one in-process T2 test checks a single YDAY_HIGH cell. Here the imported module's main runs Example 4 (BTC 2026-01-02 12:05,
-5..24, ask Example 4 / ruling 1) in the pytest process, and every table is held to v0_19 on the same call outside the
LEVELS and CONTEXT cells (ask Accepted when), the four REGFIX rows to the store (ask Job 1) and the place to CONTEXT_V0_2
(ask Job 3). Store reads go through guard_v9g in a child process (ruling sequence_reader_v0_20_5 point 1).
"""
import os

import pandas as pd
import pytest

from test_sequence_reader_v0_20 import (COLS_SCRIPT, CTX2, EX, FOUR, V19, WINS, guard_py, names, need, place_rows,
                                        regfix_rows, run, touched_cols, untouched)


@pytest.fixture(scope="module")
def ctx_cols():
    """CONTEXT_V0_2's column names through the guard (as the T2 fixture of the same name; fixtures are not imported)"""
    got = guard_py(COLS_SCRIPT, CTX2.format(coin="BTC"), "BTC")
    assert got is not None, "guard read of CONTEXT_V0_2 column names failed"
    return [n for n in got if n != "t"]


@pytest.fixture(scope="module")
def pair(tmp_path_factory):
    """v0_20 through the imported module's main (in process) and v0_19 as the card's command, on Example 4's call"""
    import sequence_reader_v0_20 as tool
    base = tmp_path_factory.mktemp("inproc")
    call = EX["ex4"]
    out20 = str(base / "v20")
    os.makedirs(out20, exist_ok=True)
    rc = tool.main(["read", call[0], call[1], call[2], str(call[3]), str(call[4]), "--out", out20])
    r20 = {"call": call, "out": out20, "rc": 0 if rc in (0, None) else rc, "stdout": "", "stderr": ""}
    r19 = run(V19, *call, str(base / "v19"))
    return r20, r19


def test_extra_in_process_untouched_same_as_v0_19(pair, ctx_cols):
    """every table of v0_19, same columns and types; every cell not made from LEVELS or CONTEXT equal, exact; the call has
    LEVELS rows beyond the four (swings, VWAP, walls as stored) so those rows are really compared"""
    r20, r19 = pair
    assert r19["rc"] == 0, r19["stderr"][-300:]
    assert r20["rc"] == 0
    assert names(r20) == names(r19)
    lv19 = need(r19, "LEVELS")
    kinds = set(lv19["type"].astype(str))
    assert kinds - set(FOUR), sorted(kinds)
    drop = list(touched_cols(r19, ctx_cols))
    for name in names(r19):
        a, b = need(r20, name), need(r19, name)
        assert list(a.columns) == list(b.columns) and list(a.dtypes) == list(b.dtypes), name
        ua, ub = untouched(name, a, drop), untouched(name, b, drop)
        if ua is None:
            continue
        assert len(ua) == len(ub) and len(ua) > 0, (name, len(ua), len(ub))
        pd.testing.assert_frame_equal(ua, ub, check_exact=True, obj=f"in-process ex4 {name}")


def test_extra_in_process_levels_and_place_from_stores(pair):
    """the four REGFIX rows equal the store at minute t (sign +1) with a side that agrees with the sign, and LEVELS_MIN
    has one row per minute of the window with the place equal to CONTEXT_V0_2 (recount through the guard)"""
    r20, _ = pair
    lv = need(r20, "LEVELS")
    lv = lv[lv["type"].isin(list(FOUR))]
    lm = need(r20, "LEVELS_MIN")
    mts = sorted(int(x) for x in lm["m_t"])
    assert mts and len(mts) == len(set(mts))
    reg = regfix_rows("BTC", mts[0], mts[-1]).reindex(mts)
    want = {(m, typ): float(reg.loc[m, col]) for m in mts for typ, col in FOUR.items() if pd.notna(reg.loc[m, col])}
    got = {(int(r.m_t), r.type): (float(r.dist_pct), str(r.side)) for r in lv.itertuples()}
    assert set(got) == set(want) and want
    for k, v in want.items():
        d, side = got[k]
        assert abs(d - v) <= 1e-9 * max(1.0, abs(v)), k
        assert side in ("at", "above", "below"), (k, side)
        assert side == "at" or (side == "above") == (d > 0), (k, d, side)
    pl = place_rows("BTC", mts[0], mts[-1]).reindex(mts)
    lm = lm.set_index(lm["m_t"].astype("int64"))
    for w in WINS:
        for m in mts:
            s, h = pl.loc[m, f"coin_{w}_place"], lm.loc[m, f"place_{w}"]
            assert (pd.isna(s) and pd.isna(h)) or abs(float(s) - float(h)) <= 1e-9, (w, m, s, h)
