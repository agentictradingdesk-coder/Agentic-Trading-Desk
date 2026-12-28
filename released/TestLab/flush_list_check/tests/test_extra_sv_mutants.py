"""flush_list_check T3 extra tests, round 2 (tester4, 8 Dec 2026): one test per planted fault that survived the
19:39Z k check. Each runs one function in process with tiny planted objects; known answers come from the contract
(C2 look rows per minute with forced dollars per part, words per part and price in costs from t0; 5 drawn flushes
besides the named; C5 fails a row whose room differs; C6 minute_missing rows; episodes joined at 5 min or less)."""

import argparse
import importlib
import random
import subprocess

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

DAY = 86400
MIN = 60
D = 19700
T0 = D * DAY + 12 * 3600
LN0 = 4.6
COST = 0.13
VL_TEXT = "last minute recorded very large, recorded in 15 of 52 measured coins (a minority)"


def tool():
    return importlib.import_module("flush_list_check")


class CoinStore:
    """closes and forced dollars for one coin only; any other coin (or None) has nothing"""

    def __init__(self, coin, fn, nums=None):
        self.coin = coin
        self.fn = fn
        self.nums = nums or {}
        self.allowed = {(coin, D)}

    def close(self, coin, t):
        return self.fn(t) if coin == self.coin else None

    def numbers_at(self, coin, t):
        return self.nums if coin == self.coin else None


class LookWorld:
    def __init__(self, store, coin, words=None, minutes=None):
        self.store = store
        self.words = {coin: words or {}}
        self.minutes = {coin: minutes or []}

    def episode_of(self, coin, t):
        return [t]


def climb(t):
    """ln close rising 0.00013 per minute from t0: 0.013 percent = 0.1 cost of a 0.13 coin per minute"""
    return LN0 + 0.00013 * ((t - T0) // MIN)


# ---------------------------------------------------------------- readers
def test_extra_sv_by_id_keys_rows_by_their_flush_id(tmp_path):
    p = tmp_path / "room.parquet"
    pq.write_table(pa.table({"flush_id": ["A_1", "B_2"], "room_before": [0.5, 0.7]}), p)
    got = tool().by_id(str(p), ["flush_id", "room_before"])
    assert set(got) == {"A_1", "B_2"}
    assert got["B_2"]["room_before"] == 0.7


def test_extra_sv_numbers_at_refusal_names_the_coin():
    t = tool()
    guard = argparse.Namespace(ALLOWED_CD=[], NUM="nowhere")
    store = t.Store(guard)
    late = t.CUTOFF_DAY * DAY + 600
    with pytest.raises(t.Refused, match="BTC"):
        store.numbers_at("BTC", late)


# ---------------------------------------------------------------- episodes and room
def test_extra_sv_episodes_join_to_the_last_episode():
    t = tool()
    assert t.episodes([0, 60]) == [[0, 60]]
    assert t.episodes([0, 600, 1200, 1260]) == [[0], [600], [1200, 1260]]


def test_extra_sv_room_before_reads_the_closes_of_its_own_coin():
    store = CoinStore("BTC", lambda t: LN0 + (0.0001 if (t // MIN) % 2 else 0.0))
    got = tool().room_before(store, "BTC", T0, COST)
    assert got == pytest.approx(0.01 / COST, rel=1e-6)


# ---------------------------------------------------------------- C2 look rows
def test_extra_sv_c2_look_row_has_each_part_dollars_words_and_price_in_costs():
    nums = {"bn_l.v1": 1.0, "hl_l.v1": 2.0, "mk_l.v1": 3.0}
    store = CoinStore("HYPE", climb, nums)
    words = {T0: {"sell_bn": "large", "sell_hl": VL_TEXT, "mkt_sell": "huge, recorded in 12 of 52 measured coins"}}
    world = LookWorld(store, "HYPE", words=words, minutes=[T0])
    fl = [{"flush_id": "HYPE_321", "coin": "HYPE", "t0": T0, "cost": COST}]
    look, verdict = tool().c2_look(world, fl, random.Random(1), {})
    rows = {r["m"]: r for r in look}
    assert sorted(rows) == list(range(-10, 6))
    r0 = rows[0]
    assert (r0["usd_bn"], r0["usd_hl"], r0["usd_mkt"]) == (1.0, 2.0, 3.0)
    assert (r0["word_bn"], r0["word_hl"], r0["word_mkt"]) == ("large", "very large", "huge")
    assert r0["price_costs"] == pytest.approx(0.0, abs=1e-9)
    assert rows[5]["price_costs"] == pytest.approx(0.5, rel=1e-6)
    assert rows[-10]["price_costs"] == pytest.approx(-1.0, rel=1e-6)
    assert len(verdict) == 1 and verdict[0]["drawn"] is False


def test_extra_sv_c2_draws_5_flushes_besides_the_named():
    store = CoinStore("BTC", climb)
    ts = [T0 + k * 3600 for k in range(6)]
    world = LookWorld(store, "BTC", minutes=ts)
    fl = [{"flush_id": f"BTC_{k}", "coin": "BTC", "t0": t, "cost": COST} for k, t in enumerate(ts)]
    _, verdict = tool().c2_look(world, fl, random.Random(7), {})
    assert len(verdict) == 5
    assert all(v["drawn"] is True for v in verdict)


# ---------------------------------------------------------------- C6 missing minute
def test_extra_sv_c6_minute_missing_row_has_its_status():
    fl = [{"flush_id": "X_1", "coin": "X"}]
    own = {("X_1", m): 1.0 for m in range(-10, 2)}  # m = 2 has no row
    rows = tool().c6_keep(fl, own, {})
    assert len(rows) == 1
    assert rows[0]["status"] == "minute_missing"
    assert rows[0]["own3_recount"] is None


# ---------------------------------------------------------------- compute's summary and phases
def test_extra_sv_compute_counts_c5_room_fails_and_names_each_phase(monkeypatch, capsys):
    t = tool()
    c5 = [{"room_pass": True, "rescue_pass": None}, {"room_pass": True, "rescue_pass": None},
          {"room_pass": False, "rescue_pass": None}, {"room_pass": True, "rescue_pass": True}]
    for name, val in (("check_sha16", None), ("read_flushes", []), ("by_id", {}), ("read_eventclock", {}),
                      ("read_bands", []), ("load_guard", None)):
        monkeypatch.setattr(t, name, lambda *a, v=val: v)
    monkeypatch.setattr(t, "Store", lambda guard: None)
    monkeypatch.setattr(t, "World", lambda store, fl: None)
    monkeypatch.setattr(t, "c1_rebuild", lambda *a: [])
    monkeypatch.setattr(t, "c2_look", lambda *a: ([], []))
    monkeypatch.setattr(t, "c3_missing", lambda *a: [])
    monkeypatch.setattr(t, "c4_size", lambda *a: [])
    monkeypatch.setattr(t, "c5_room", lambda *a: c5)
    monkeypatch.setattr(t, "c6_keep", lambda *a: [])
    args = argparse.Namespace(flushes="f", room_list="r", eventclock="e", keep_list="k", word_bands=None,
                              guard="g", seed=1)
    got = {r["check"]: r for r in t.compute(args)["summary"]}
    assert (got["C5"]["n_cases"], got["C5"]["n_fail"], got["C5"]["result"]) == (4, 1, "FAIL")
    err = capsys.readouterr().err
    for name in ("C1", "C2", "C3", "C4", "C5", "C6"):
        assert f"phase {name}:" in err, name


# ---------------------------------------------------------------- receipt tool
def test_extra_sv_find_receipt_tool_none_found_gives_the_nearest_try(tmp_path):
    start = tmp_path / "nowhere"
    assert tool().find_receipt_tool([start]) == start / "receipt" / "src" / "receipt.py"


def test_extra_sv_write_receipt_stops_a_hung_receipt_tool(tmp_path, monkeypatch):
    t = tool()
    hung = tmp_path / "hung_receipt.py"
    hung.write_text("import time\ntime.sleep(4)\n")
    monkeypatch.setattr(t, "RECEIPT_TOOL", str(hung))
    monkeypatch.setattr(t, "RECEIPT_LIMIT_S", 0.5)
    out = tmp_path / "out"
    out.mkdir()
    row = t.summary_row("C1", 3, 0)
    with pytest.raises(subprocess.TimeoutExpired):
        t.write_receipt(argparse.Namespace(out=str(out)), row, 1_765_000_000, 0.0)
