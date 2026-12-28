"""T3 extra test for sequence_reader_v0_20: levels() on a real window (Example 4's coin-day, BTC 2026-01-02, ruling 1), with
two planted store faults put on top of the guard's real reads: one minute missing from REG_UNIT and CONTEXT_V0_2, and the
swing prices of another minute made NaN while their swing times stay. The window keeps one row per minute (LEVELS_MIN has
one row per minute, as v0_18 and v0_19), and a swing whose price is not known gets no line (Design step 2: a NaN level is
skipped as v0_18 skips it).
"""
import calendar

import numpy as np
import pytest


@pytest.fixture(scope="module")
def chain():
    """the imported module with its chain loaded (v0_18, which loads guard_v9g)"""
    import sequence_reader_v0_20 as tool
    assert tool.load()
    return tool


def test_extra_gaps_minute_kept_and_unknown_swing_left_out(chain, monkeypatch):
    """a minute missing from REG_UNIT and CONTEXT_V0_2 stays in the minute table; a swing with NaN price gets no line"""
    tool = chain
    V14 = tool.Chain.v18.V14
    real = V14.numbers_window
    t0 = calendar.timegm((2026, 1, 2, 12, 5, 0))
    a, b = t0 - 300, t0 + 600
    gap, nan_min = a + 180, a + 420
    swing_cols = [(f"{f}_px_{k}", f"{f}_t_{k}") for k in V14.SIZES for _, f in V14.SWING_POINTS]
    planted = []

    def fake(path, coin, a_, b_, columns=None):
        df = real(path, coin, a_, b_, columns)
        if "/REG_" in path or "/CONTEXT_V0_2/" in path:
            assert (df["t"] == gap).any(), path
            return df[df["t"] != gap].reset_index(drop=True)
        if "/SWINGS_V0_1/" in path:
            df = df.copy()
            at = df["t"] == nan_min
            for px, pt in swing_cols:
                live = at & np.isfinite(df[pt].to_numpy(float)) & (df[pt].to_numpy(float) > 0)
                planted.append(int(live.sum()))
                df.loc[at, px] = np.nan
        return df

    monkeypatch.setattr(V14, "numbers_window", fake)
    L, N = tool.levels("BTC", a, b)
    assert sum(planted) > 0, "no swing with a known time at the planted minute"
    want = list(range(a, b + 1, 60))
    assert [int(x) for x in N["m_t"]] == want
    swing_types = {typ for typ, _ in V14.SWING_POINTS}
    at_nan = L[(L["m_t"] == nan_min) & L["type"].isin(list(swing_types))]
    assert len(at_nan) == 0, at_nan
    assert L["level_px"][L["type"].isin(list(swing_types))].notna().all()
    assert len(L[L["type"].isin(list(swing_types))]) > 0
