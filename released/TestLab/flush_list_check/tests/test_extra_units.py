"""flush_list_check T3 extra tests (tester4, 8 Dec 2026): the lines no T2 test ran, each called in process with a
small planted store or world. Known answers are worked out by hand in each test from the contract's rules
(room_before = mean of 60 one-minute moves in percent over cost, kept = room >= 0.35 or a 3-cost move within 3 min,
episodes joined at a gap of 5 min or less, C6 small = own3 below the coin's 10th percentile, late = a minute before t0
above t0)."""

import importlib
from pathlib import Path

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


def lab_root():
    for p in Path(__file__).resolve().parents:
        if (p / "testlab" / "keeper").is_dir():
            return p
    raise AssertionError("lab root not found above the test file")


class FakeStore:
    """allowed coin-days and a close per minute end, as the tool's Store gives them"""

    def __init__(self, fn, allowed=None):
        self.fn = fn
        self.allowed = {("BTC", D)} if allowed is None else allowed

    def close(self, coin, t):
        return self.fn(t)


def small_wave(t):
    """closes moving 0.01 percent each minute: room = 0.01 / 0.13 = 0.0769 costs"""
    return LN0 + (0.0001 if (t // MIN) % 2 else 0.0)


def bare_world(store, cost=COST):
    w = object.__new__(tool().World)
    w.store = store
    w.cost = {"BTC": cost}
    return w


# ---------------------------------------------------------------- readers
def test_extra_as_secs_reads_a_millisecond_timestamp_as_unix_seconds():
    col = pa.chunked_array([pa.array([1_700_000_000_000, None], pa.timestamp("ms", tz="UTC"))])
    assert tool().as_secs(col) == [1_700_000_000, None]


def test_extra_read_bands_reads_word_and_ratio_columns(tmp_path):
    p = tmp_path / "bands.parquet"
    pq.write_table(pa.table({"word": ["large", "very large"], "ratio_from": [2.0, 4.0], "ratio_to": [4.0, 8.0]}), p)
    assert tool().read_bands(str(p)) == [("large", 2.0, 4.0), ("very large", 4.0, 8.0)]
    assert tool().read_bands(None) == []


def test_extra_load_guard_missing_file_is_an_os_error(tmp_path):
    with pytest.raises(OSError):
        tool().load_guard(str(tmp_path / "guard_v9g.py"))


# ---------------------------------------------------------------- flush minute rule
@pytest.mark.parametrize("words, want", [
    ({"mkt_sell": "very large, recorded in 3 of 52 measured coins", "sell_bn": "large"}, True),
    ({"mkt_sell": "very large, recorded in 3 of 52 measured coins", "sell_hl": "large"}, True),
    ({"mkt_sell": "very large, recorded in 12 of 52 measured coins"}, True),
    ({"mkt_sell": "huge, recorded in 10 of 52 measured coins"}, True),
    ({"mkt_sell": "very large, recorded in 9 of 52 measured coins"}, False),
    ({"mkt_sell": "very large"}, False),
    ({"mkt_sell": "large, recorded in 40 of 52 measured coins", "sell_bn": "large"}, False),
    ({"sell_hl": "extreme"}, True),
    ({"sell_bn": "large", "sell_hl": "large"}, False),
])
def test_extra_flush_minute_rule_market_word_needs_a_venue_word_or_10_coins(words, want):
    assert tool().is_flush_minute(words) is want


# ---------------------------------------------------------------- room, rescue, kept
def test_extra_room_before_missing_close_is_none():
    store = FakeStore(lambda t: None if t == T0 - 30 * MIN else small_wave(t))
    assert tool().room_before(store, "BTC", T0, COST) is None


def test_extra_room_before_small_moves_known_answer():
    got = tool().room_before(FakeStore(small_wave), "BTC", T0, COST)
    assert got == pytest.approx(0.01 / COST, rel=1e-6)


def test_extra_rescue_none_when_no_move_reaches_3_costs():
    assert tool().rescue_t(FakeStore(small_wave), "BTC", T0, COST) is None


def test_extra_rescue_exactly_3_costs_counts_and_just_below_does_not():
    def jump(size):
        return lambda t: LN0 + (size if t >= T0 + 2 * MIN else 0.0)
    assert tool().rescue_t(FakeStore(jump(3 * COST / 100 * 1.000001)), "BTC", T0, COST) == T0 + 2 * MIN
    assert tool().rescue_t(FakeStore(jump(3 * COST / 100 * 0.999)), "BTC", T0, COST) is None


def test_extra_rescue_minute_4_is_too_late():
    store = FakeStore(lambda t: LN0 + (0.05 if t >= T0 + 4 * MIN else 0.0))
    assert tool().rescue_t(store, "BTC", T0, COST) is None


def test_extra_why_not_kept_window_on_a_closed_day():
    w = bare_world(FakeStore(small_wave, allowed=set()))
    assert w.why_not_kept("BTC", T0) == "window touches a closed day"


def test_extra_why_not_kept_window_reaching_the_day_before():
    t0 = D * DAY + 30 * MIN  # look-back t0 - 61 min is in day D - 1
    w = bare_world(FakeStore(small_wave, allowed={("BTC", D)}))
    assert w.why_not_kept("BTC", t0) == "window touches a closed day"
    w2 = bare_world(FakeStore(small_wave, allowed={("BTC", D), ("BTC", D - 1)}))
    assert w2.why_not_kept("BTC", t0) != "window touches a closed day"


def test_extra_why_not_kept_low_room_rescued_is_kept():
    store = FakeStore(lambda t: small_wave(t) + (0.01 if t >= T0 + 2 * MIN else 0.0))
    assert bare_world(store).why_not_kept("BTC", T0) == ""


def test_extra_why_not_kept_low_room_not_rescued_gives_the_room():
    why = bare_world(FakeStore(small_wave)).why_not_kept("BTC", T0)
    assert why.startswith("room_before 0.0769") and why.endswith("< 0.35")


def test_extra_why_not_kept_room_at_the_bar_is_kept():
    step = 0.35 * COST / 100
    store = FakeStore(lambda t: LN0 + (step * 1.000001 if (t // MIN) % 2 else 0.0))
    assert bare_world(store).why_not_kept("BTC", T0) == ""


def test_extra_why_not_kept_missing_close_says_missing():
    store = FakeStore(lambda t: None if t < T0 else LN0)
    assert bare_world(store).why_not_kept("BTC", T0) == "room_before missing"


# ---------------------------------------------------------------- C1 reasons
class FakeWorld:
    def __init__(self, eps, kept=None):
        self.eps_of = eps
        self.kept_eps = kept or {}

    def kept(self):
        return self.kept_eps

    def episode_of(self, coin, t):
        return self.eps_of.get((coin, t))

    def why_not_kept(self, coin, t0):
        return "room_before 0.1 < 0.35"


def test_extra_c1_reason_inside_an_unkept_episode_and_first_minute_not_kept():
    t1, t2 = T0, T0 + 3600
    world = FakeWorld({("BTC", t1): [t1 - 2 * MIN, t1], ("BTC", t2): [t2]})
    fl = [{"coin": "BTC", "t0": t1, "flush_id": "BTC_1"}, {"coin": "BTC", "t0": t2, "flush_id": "BTC_2"}]
    rows = {r["flush_id"]: r for r in tool().c1_rebuild(world, fl)}
    assert rows["BTC_1"]["status"] == "only_in_list"
    assert rows["BTC_1"]["reason"] == f"t0 is inside the episode that starts at {t1 - 2 * MIN}"
    assert rows["BTC_2"]["status"] == "only_in_list"
    assert rows["BTC_2"]["reason"] == "room_before 0.1 < 0.35"
    assert rows["BTC_1"]["t0_rebuilt"] is None


def test_extra_c1_listed_t0_later_than_the_kept_start():
    t1 = T0
    ep = [t1 - 2 * MIN, t1]
    world = FakeWorld({("BTC", t1): ep}, kept={("BTC", ep[0]): ep})
    rows = tool().c1_rebuild(world, [{"coin": "BTC", "t0": t1, "flush_id": "BTC_1"}])
    assert len(rows) == 1
    assert rows[0]["status"] == "t0_differs" and rows[0]["t0_rebuilt"] == t1 - 2 * MIN
    assert "2 min before" in rows[0]["reason"]


# ---------------------------------------------------------------- C4 with word bands
class FakeNumbers:
    def numbers_at(self, coin, t):
        return {f"{p}_l.{c}": v for p in ("bn", "hl", "mk") for c, v in
                (("v1", 500.0), ("p10", 10.0), ("p90", 100.0), ("mark", ""))}


class FakeWords:
    def __init__(self, words):
        self.words = words


def test_extra_c4_with_bands_agrees_by_ratio_and_notes_hype_321():
    fl = [{"flush_id": "HYPE_321", "coin": "HYPE", "t0": T0}]
    words = FakeWords({"HYPE": {T0: {"sell_bn": VL_TEXT, "sell_hl": "large"}}})
    bands = [("large", 2.0, 4.0), ("very large", 4.0, 8.0)]
    rows = {r["part"]: r for r in tool().c4_size(FakeNumbers(), fl, bands, words)}
    assert set(rows) == {"bn", "hl", "mk"}
    bn, hl, mk = rows["bn"], rows["hl"], rows["mk"]
    assert bn["word"] == "very large" and bn["agrees"] is True
    assert (bn["band_from"], bn["band_to"]) == (4.0, 8.0)
    assert hl["word"] == "large" and hl["agrees"] is False and "disagrees" in hl["note"]
    assert mk["word"] == "" and mk["agrees"] is False and mk["band_from"] is None
    for r in rows.values():
        assert "HYPE_321: 500 dollars at t0" in r["note"] and "p10 10.0 .. p90 100.0" in r["note"]
    assert "no word definition given" not in bn["note"]


def test_extra_c4_band_upper_edge_is_open():
    fl = [{"flush_id": "BTC_1", "coin": "BTC", "t0": T0}]
    words = FakeWords({"BTC": {T0: {"sell_bn": VL_TEXT}}})
    rows = {r["part"]: r for r in tool().c4_size(FakeNumbers(), fl, [("very large", 4.0, 5.0)], words)}
    assert rows["bn"]["agrees"] is False
    rows = {r["part"]: r for r in tool().c4_size(FakeNumbers(), fl, [("very large", 5.0, 6.0)], words)}
    assert rows["bn"]["agrees"] is True and rows["bn"]["note"] is None


# ---------------------------------------------------------------- C6 rows on one side only
def test_extra_c6_flush_without_keep_row_and_keep_row_without_flush():
    fl = [{"flush_id": "X_1", "coin": "X"}, {"flush_id": "X_2", "coin": "X"}]
    own = {(fid, m): v for fid, v in (("X_1", 1.0), ("X_2", 2.0)) for m in range(-10, 3)}
    keep = {"X_1": {"coin": "X", "own3": 3.0, "small": True, "late": False, "keep": False},
            "Y_9": {"coin": "Y", "own3": 7.5, "small": False, "late": True, "keep": False}}
    rows = {r["flush_id"]: r for r in tool().c6_keep(fl, own, keep)}
    assert list(rows) == ["X_1", "X_2", "Y_9"]
    a, b, c = rows["X_1"], rows["X_2"], rows["Y_9"]
    assert a["floor_recount"] == pytest.approx(3.3) and a["small_recount"] is True and a["status"] == "same"
    assert b["status"] == "only_in_flushes" and b["reason"] == "no row in the keep list"
    assert b["own3_recount"] == 6.0 and b["keep_recount"] is True and b["small_list"] is None
    assert c["status"] == "only_in_keep_list" and c["reason"] == "not in the flush list"
    assert c["coin"] == "Y" and c["own3_list"] == 7.5
    assert (c["small_list"], c["late_list"], c["keep_list"]) == (False, True, False)
    assert c["own3_recount"] is None


def test_extra_c6_late_and_differs_reason():
    fl = [{"flush_id": "X_1", "coin": "X"}]
    own = {("X_1", m): (5.0 if m == -4 else 1.0) for m in range(-10, 3)}
    keep = {"X_1": {"coin": "X", "own3": 3.0, "small": False, "late": False, "keep": True}}
    r = tool().c6_keep(fl, own, keep)[0]
    assert r["late_recount"] is True and r["keep_recount"] is False
    assert r["status"] == "differs" and r["reason"] == "differs on late, keep"


# ---------------------------------------------------------------- main's exit codes
def handoff_args(guard, out):
    h = lab_root() / "work" / "strategy_handoff" / "flush10_20261207"
    return ["--flushes", str(h / "EVENTCLOCK_MAG.parquet"), "--guard", str(guard),
            "--eventclock", str(h / "EVENTCLOCK.parquet"), "--room-list", str(h / "FLUSHALL_ROOM2.parquet"),
            "--floor-rule", str(h / "FLOOR_RULE_20261207T203258Z.txt"),
            "--keep-list", str(h / "FLUSH_KEEP_V2_20261207T203258Z.parquet"), "--seed", "1", "--out", str(out)]


def test_extra_main_missing_guard_exits_2_with_no_tables(tmp_path):
    out = tmp_path / "out"
    assert tool().main(handoff_args(tmp_path / "no_guard" / "guard_v9g.py", out)) == 2
    assert not any((out / f"{n}.parquet").exists() for n in tool().TABLES)


def test_extra_main_receipt_tool_failure_exits_3(tmp_path, monkeypatch, capsys):
    t = tool()
    tables = {n: [] for n in t.TABLES}
    tables["summary"] = [t.summary_row("C1", 4, 1)]
    monkeypatch.setattr(t, "compute", lambda args: tables)
    bad = tmp_path / "receipt_fails.py"
    bad.write_text("import sys\nsys.stderr.write('planted receipt failure\\n')\nsys.exit(1)\n")
    monkeypatch.setattr(t, "RECEIPT_TOOL", str(bad))
    out = tmp_path / "out"
    assert t.main(handoff_args(tmp_path / "g.py", out)) == 3
    for n in t.TABLES:
        assert (out / f"{n}.parquet").exists(), n
    assert not (out / t.DRAFT).exists()
    got = capsys.readouterr()
    assert "C1 FAIL 1 of 4 failed" in got.out
    assert "planted receipt failure" in got.err
