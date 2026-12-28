"""T3 extra test of guard_compact_log: guard_v8.prices puts each 3-second bin in the UTC day of its end minus 1 s.

guard_v8 docstring line 6-8: every bin end in (t_from, t_to] must lie in an allowed coin-day, and a bin ending at x belongs
to the day of x - 1 s; any bin outside raises NotAllowedDay BEFORE the file is touched. Days are 86400 s (guard day edges
(d0, d0 + 86400]). Kills a planted fault that divides by 86401: it moves the first hours of a day into the day before.
The allowed list is the guard's own real ALLOWED_DAYS.parquet (read by the module at import).
"""
import importlib
import sys
from pathlib import Path

import pandas as pd
import pytest

SRC = str(Path(__file__).resolve().parents[1] / 'src')


def _guard():
    if SRC not in sys.path:
        sys.path.insert(0, SRC)
    return importlib.import_module('guard_v8')


def _edge_day(g, want_prev_allowed):
    """A coin and day d (allowed or not) whose day before has the other answer, picked from the real list."""
    coins = sorted({c for c, _ in g.ALLOWED_CD})
    days = pd.date_range('2025-09-10', '2026-03-31', freq='D').strftime('%Y-%m-%d')
    for c in coins:
        for prev, d in zip(days[:-1], days[1:]):
            if ((c, prev) in g.ALLOWED_CD) == want_prev_allowed and ((c, d) in g.ALLOWED_CD) != want_prev_allowed:
                return c, d
    pytest.skip('no such edge in the allowed list')


def test_extra_prices_first_hour_of_refused_day(tmp_path):
    g = _guard()
    coin, d = _edge_day(g, want_prev_allowed=True)
    d0 = int(pd.Timestamp(d, tz='UTC').timestamp())
    with pytest.raises(g.NotAllowedDay):
        g.prices(coin, d0, d0 + 3600, pxd=str(tmp_path))


def test_extra_prices_last_bin_of_allowed_day_is_not_refused(tmp_path):
    g = _guard()
    coin, d = _edge_day(g, want_prev_allowed=True)
    d0 = int(pd.Timestamp(d, tz='UTC').timestamp())
    # bins ending in (d0 - 3600, d0]: all in the allowed day before, so no refusal; the empty pxd then has no file
    with pytest.raises(FileNotFoundError):
        g.prices(coin, d0 - 3600, d0, pxd=str(tmp_path))
