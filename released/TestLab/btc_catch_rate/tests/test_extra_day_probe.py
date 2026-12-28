"""T3 extra: a day whose parsed calendar form differs from its text is refused, exit 2 (ask Input: a real calendar day).

numpy 2 refuses every out-of-calendar day itself (ValueError), so no plain text reaches the tool's round-trip
check; a day parser that rolls over (as other libraries do, e.g. 20230230 -> 2023-03-02) is put in its place.
"""

import importlib

import numpy as np
import pytest


class RollingNumpy:
    """numpy, except that datetime64 rolls Feb 30 over to Mar 2 instead of refusing it."""

    def __getattr__(self, name):
        return getattr(np, name)

    @staticmethod
    def datetime64(text, unit):
        if text == "2023-02-30":
            return np.datetime64("2023-03-02", unit)
        return np.datetime64(text, unit)


def test_extra_probe_day_text():
    """No 8-digit day numpy accepts prints differently (why the rolling parser is needed below)."""
    odd = []
    for year in ("0000", "1970", "2023", "2024", "9999"):
        for month in range(0, 14):
            for day in range(0, 33):
                text = f"{year}-{month:02d}-{day:02d}"
                try:
                    parsed = np.datetime64(text, "D")
                except ValueError:
                    continue
                if str(parsed) != text:
                    odd.append(text)
    assert odd == [], odd


def test_extra_rolled_day_refused(monkeypatch):
    """A rolled-over day is refused with 'unknown: bad argument day 20230230', exit 2."""
    mod = importlib.import_module("btc_catch_rate")
    monkeypatch.setattr(mod, "np", RollingNumpy())
    with pytest.raises(mod.Unknown) as stop:
        mod.check_day("20230230")
    assert stop.value.line == "unknown: bad argument day 20230230"
    assert stop.value.code == 2
    assert mod.check_day("20230228") == "20230228"
