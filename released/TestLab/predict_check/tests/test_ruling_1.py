"""T2 tests for lab ruling predict_check_1 (tester5, 8 Dec 2026).

Ruling: testlab/rulings/predict_check_1.md. With --cost fixed the round trips come from arguments:
--round-trip FRACTION (default 0.0017) for every coin not named, --round-trip-coin COIN=FRACTION
(repeatable) for one coin, and no coin name in the code. The cost is taken off each forward return, so a
reading equal in rank to the net return gives ic_mean 1 only when every coin's own round trip is used.
Helpers come from tests/test_predict_check.py (locked T2 file of the same tool).
"""

import math

from test_predict_check import cost_case, ic_at, ok, run


def gross_net(gross, cost):
    return {c: (g, g - cost[c]) for c, g in gross.items()}


def test_known_round_trip_coin_names_a_coin_other_than_hype(tmp_path):
    """AAA=0.0005 named, the rest at the default 0.0017: the code holds no coin name."""
    gross = {"AAA": 0.0010, "BBB": 0.0020, "CCC": -0.0020, "DDD": 0.0050, "HYPE": 0.0008}
    cost = {c: (0.0005 if c == "AAA" else 0.0017) for c in gross}
    path = cost_case(tmp_path, gross_net(gross, cost))
    ok(run(tmp_path, path, horizons="1", cost="fixed", out=tmp_path / "o1",
           extra=["--round-trip-coin", "AAA=0.0005"]))
    ok(run(tmp_path, path, horizons="1", cost="fixed", out=tmp_path / "o2"))
    assert math.isclose(ic_at(tmp_path / "o1", 1), 1.0, abs_tol=1e-9)
    assert ic_at(tmp_path / "o2", 1) < 0.99


def test_known_round_trip_sets_every_coin_not_named(tmp_path):
    """--round-trip 0.0001 for the unnamed coins, AAA=0.0030 named."""
    gross = {"AAA": 0.0040, "BBB": 0.0020, "CCC": -0.0020, "DDD": 0.0050, "HYPE": 0.0008}
    cost = {c: (0.0030 if c == "AAA" else 0.0001) for c in gross}
    path = cost_case(tmp_path, gross_net(gross, cost))
    ok(run(tmp_path, path, horizons="1", cost="fixed", out=tmp_path / "o1",
           extra=["--round-trip", "0.0001", "--round-trip-coin", "AAA=0.0030"]))
    ok(run(tmp_path, path, horizons="1", cost="fixed", out=tmp_path / "o2",
           extra=["--round-trip-coin", "AAA=0.0030"]))
    assert math.isclose(ic_at(tmp_path / "o1", 1), 1.0, abs_tol=1e-9)
    assert ic_at(tmp_path / "o2", 1) < 0.99


def test_known_round_trip_coin_repeated_names_two_coins(tmp_path):
    """The lab command's HYPE=0.0013 beside AAA=0.0005: each named coin takes its own round trip."""
    gross = {"AAA": 0.0010, "BBB": 0.0016, "CCC": -0.0020, "DDD": 0.0050, "HYPE": 0.0013}
    cost = {"AAA": 0.0005, "BBB": 0.0017, "CCC": 0.0017, "DDD": 0.0017, "HYPE": 0.0013}
    path = cost_case(tmp_path, gross_net(gross, cost))
    both = ["--round-trip-coin", "AAA=0.0005", "--round-trip-coin", "HYPE=0.0013"]
    ok(run(tmp_path, path, horizons="1", cost="fixed", out=tmp_path / "o1", extra=both))
    ok(run(tmp_path, path, horizons="1", cost="fixed", out=tmp_path / "o2", extra=both[:2]))
    ok(run(tmp_path, path, horizons="1", cost="fixed", out=tmp_path / "o3", extra=both[2:]))
    assert math.isclose(ic_at(tmp_path / "o1", 1), 1.0, abs_tol=1e-9)
    assert ic_at(tmp_path / "o2", 1) < 0.99
    assert ic_at(tmp_path / "o3", 1) < 0.99
