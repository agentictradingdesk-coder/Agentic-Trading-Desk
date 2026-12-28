"""T3 extra tests for predict_check (tester, 8 Dec 2026): the same claims as the T2 tests, but calling the
imported module's main(argv), so lines run and planted faults can be mapped to tests (the T2 tests run the
tool as its own command, which the line count and mutmut never see). Claims: answers.toml of this tool;
helpers and their sources: tests/test_predict_check.py.
"""

import hashlib
import math
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import predict_check
from test_predict_check import (COINS, DAY, JUNE_1_2026, all_allowed, by_coin, by_q, cost_case, ic_at,
                                make_table, noise_reading, perfect_case, planted_guard, random_moves, read,
                                receipts, recount_by_coin, recount_ic)

PASS_LINE = "PASS when every coin-day was allowed and both files were written"  # answers.toml receipt


def sha16(data):
    return hashlib.sha256(data).hexdigest()[:16]


def argv(root, table, horizons="1", grid=1, quantiles=5, guard=None, out=None, reading="reading",
         time_col="minute_t", extra=()):
    out = out or root / "out"
    return ["--input", str(table), "--reading", reading, "--move", "move", "--horizons", horizons,
            "--grid", str(grid), "--coin", "coin", "--time", time_col,
            "--guard", str(guard or planted_guard(root / "g", all_allowed())), "--out", str(out),
            "--quantiles", str(quantiles), *extra]


def one_receipt(out):
    found = receipts(out)
    assert len(found) == 1, found
    return read(found[0])[0]


# ------------------------------------------------------------------ known answers, direct
def test_extra_perfect_reading_ic_1_spread_and_receipt(tmp_path, capsys):
    path = perfect_case(tmp_path, 3, 1)
    out = tmp_path / "out"
    assert predict_check.main(argv(tmp_path, path, horizons="3")) == 0
    printed = capsys.readouterr().out
    assert str(out / "by_quantile.parquet") in printed and str(out / "by_coin.parquet") in printed
    assert math.isclose(ic_at(out, 3), 1.0, abs_tol=1e-9)
    rows = sorted(by_q(out), key=lambda r: r["quantile"])
    assert [r["quantile"] for r in rows] == [1, 2, 3, 4, 5]
    assert all(r["horizon"] == 3 for r in rows)
    assert all(rows[i]["mean_return"] < rows[i + 1]["mean_return"] for i in range(4))
    for r in rows:  # the ask's spread: top quantile minus bottom, not alphalens' half
        assert math.isclose(r["spread"], rows[-1]["mean_return"] - rows[0]["mean_return"], rel_tol=1e-6,
                            abs_tol=1e-12)
    want = recount_by_coin(path, 3, 1)
    got = {r["coin"]: r for r in by_coin(out)}
    assert sorted(got) == sorted(COINS)
    for c, (rho, n) in want.items():
        assert got[c]["n"] == n and got[c]["horizon"] == 3 and math.isclose(got[c]["rho"], 1.0, abs_tol=1e-9)
        assert math.isclose(rho, 1.0, abs_tol=1e-9)
    names = pq.ParquetFile(out / "by_quantile.parquet").schema_arrow
    assert names.names == ["horizon", "quantile", "mean_return", "turnover", "ic_mean", "ic_std", "spread",
                           "rank_autocorr", "n_dates"]
    assert str(names.field("horizon").type) == "int64" and str(names.field("n_dates").type) == "int64"
    assert pq.ParquetFile(out / "by_coin.parquet").schema_arrow.names == ["coin", "horizon", "rho", "n"]
    rc = one_receipt(out)
    assert rc["result"] == "PASS" and rc["check"] == "predict_check" and rc["tool"] == "predict_check"
    assert rc["n_cases"] == 1 and rc["n_pass"] == 1 and rc["n_fail"] == 0
    assert rc["pass_line"] == PASS_LINE
    assert rc["input_fp"] == sha16(path.read_bytes())
    assert rc["tool_fp"] == sha16(Path(predict_check.__file__).read_bytes())
    assert 0 <= rc["run_s"] < 600
    assert not (out / "predict_check_draft.parquet").exists()


def test_extra_negated_reading_ic_minus_1(tmp_path):
    path = perfect_case(tmp_path, 2, -1)
    assert predict_check.main(argv(tmp_path, path, horizons="2")) == 0
    out = tmp_path / "out"
    assert math.isclose(ic_at(out, 2), -1.0, abs_tol=1e-9)
    for r in by_coin(out):
        assert math.isclose(r["rho"], -1.0, abs_tol=1e-9), r


def test_extra_recount_grid_5_and_repeated_horizon_counted_once(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 400, random_moves(21), noise_reading(21))
    assert predict_check.main(argv(tmp_path, path, horizons="3,3,", grid=5)) == 0
    out = tmp_path / "out"
    ics = recount_ic(path, 3, 5)
    rows = by_q(out)
    assert len(rows) == 5 and {r["horizon"] for r in rows} == {3}
    for row in rows:
        assert row["n_dates"] == len(ics)
        assert math.isclose(row["ic_mean"], float(np.mean(ics)), abs_tol=1e-9)
        assert math.isclose(row["ic_std"], float(np.std(ics, ddof=1)), abs_tol=1e-9)
        assert -1 <= row["rank_autocorr"] <= 1 and 0 <= row["turnover"] <= 1
    want = recount_by_coin(path, 3, 5)
    got = {r["coin"]: (r["rho"], r["n"]) for r in by_coin(out)}
    assert set(got) == set(want) == set(COINS)
    for c, (rho, n) in want.items():
        assert got[c][1] == n and math.isclose(got[c][0], rho, abs_tol=1e-9), (c, got[c], rho, n)
    rc = one_receipt(out)
    assert rc["n_cases"] == 1 and rc["n_pass"] == 1


def test_extra_rows_sorted_by_horizon_quantile_and_coin(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 200, random_moves(3), noise_reading(3))
    assert predict_check.main(argv(tmp_path, path, horizons="15,1,5", quantiles=4)) == 0
    out = tmp_path / "out"
    assert [(r["horizon"], r["quantile"]) for r in by_q(out)] == [(h, q) for h in (1, 5, 15) for q in (1, 2, 3, 4)]
    assert [(r["coin"], r["horizon"]) for r in by_coin(out)] == [(c, h) for c in sorted(COINS) for h in (1, 5, 15)]
    for h in (1, 5, 15):
        ics = recount_ic(path, h, 1)
        assert math.isclose(ic_at(out, h), float(np.mean(ics)), abs_tol=1e-9), h
    rc = one_receipt(out)
    assert rc["n_cases"] == 3 and rc["n_pass"] == 3 and rc["n_fail"] == 0


def test_extra_fixed_cost_default_0017_and_named_hype(tmp_path):
    gross = {"AAA": 0.0012, "BBB": 0.0030, "CCC": -0.0020, "DDD": 0.0050, "HYPE": 0.0010}
    net = {c: (g, g - (0.0013 if c == "HYPE" else 0.0017)) for c, g in gross.items()}
    path = cost_case(tmp_path, net)
    # decisions D4, ruling predict_check_1: --round-trip-coin HYPE=0.0013; every other coin the ask's 0.0017
    assert predict_check.main(argv(tmp_path, path, out=tmp_path / "o1",
                                   extra=["--cost", "fixed", "--round-trip-coin", " HYPE =0.0013"])) == 0
    assert math.isclose(ic_at(tmp_path / "o1", 1), 1.0, abs_tol=1e-9)
    assert predict_check.main(argv(tmp_path, path, out=tmp_path / "o2")) == 0
    assert ic_at(tmp_path / "o2", 1) < 0.99
    # --round-trip replaces the default for every unnamed coin
    net2 = {c: (g, g - (0.0013 if c == "HYPE" else 0.0040)) for c, g in gross.items()}
    (tmp_path / "x").mkdir()
    path2 = cost_case(tmp_path / "x", net2)
    assert predict_check.main(argv(tmp_path, path2, out=tmp_path / "o3",
                                   extra=["--cost", "fixed", "--round-trip", "0.0040",
                                          "--round-trip-coin", "HYPE=0.0013"])) == 0
    assert math.isclose(ic_at(tmp_path / "o3", 1), 1.0, abs_tol=1e-9)


def test_extra_table_cost_buy_now_plus_sell_at_exit_over_10000(tmp_path):
    gross = {"AAA": 0.0010, "BBB": 0.0030, "CCC": -0.0020, "DDD": 0.0050, "HYPE": 0.0012}
    side = {"AAA": 0.0, "BBB": 0.0, "CCC": 0.0, "DDD": 0.0, "HYPE": 2.5}  # dollars per side per 10k
    net = {c: (g, g - 2 * side[c] / 10000) for c, g in gross.items()}
    path = cost_case(tmp_path, net, {"cbuy": lambda c, k: side[c], "csell": lambda c, k: side[c]})
    assert predict_check.main(argv(tmp_path, path, out=tmp_path / "o1",
                                   extra=["--cost", "table", "--cost-buy", "cbuy", "--cost-sell", "csell"])) == 0
    assert math.isclose(ic_at(tmp_path / "o1", 1), 1.0, abs_tol=1e-9)
    assert predict_check.main(argv(tmp_path, path, out=tmp_path / "o2", extra=["--cost", "none"])) == 0
    assert ic_at(tmp_path / "o2", 1) < 0.99


def test_extra_table_cost_sell_side_is_read_h_minutes_later(tmp_path):
    """Buy cost at the reading minute, sell cost at the exit minute t + h (claims: buy now, sell at exit).
    HYPE's reading is minus its sell cost h minutes later, so its own rho is 1 only when the sell side is
    read at t + h; any other shift mismatches the two."""
    h = 2
    moves = random_moves(12)

    def sell(c, k):  # HYPE pays 30 dollars per 10k to sell on every third minute
        return 30.0 if c == "HYPE" and k % 3 == 0 else 0.0

    def buy(c, k):  # HYPE pays 7 dollars per 10k to buy on minutes 1, 3 and 4 of every 5
        return 7.0 if c == "HYPE" and k % 5 in (1, 3, 4) else 0.0

    def reading(c, k):
        return -(sell(c, k + h) + buy(c, k)) if c == "HYPE" else moves(c, k)
    path = make_table(tmp_path / "in.parquet", COINS, 90, lambda c, k: 0.0005 if c == "HYPE" else moves(c, k),
                      reading, {"cbuy": buy, "csell": sell})
    assert predict_check.main(argv(tmp_path, path, horizons=str(h), grid=1,
                                   extra=["--cost", "table", "--cost-buy", "cbuy", "--cost-sell", "csell"])) == 0
    hype = next(r for r in by_coin(tmp_path / "out") if r["coin"] == "HYPE")
    assert hype["n"] == 90 - h and math.isclose(hype["rho"], 1.0, abs_tol=1e-9), hype


def test_extra_time_column_as_timestamp_gives_the_same_answer(tmp_path):
    path = make_table(tmp_path / "in.parquet", COINS, 150, random_moves(8), noise_reading(8))
    assert predict_check.main(argv(tmp_path, path, horizons="1,5", out=tmp_path / "oi")) == 0
    t = pq.ParquetFile(path).read()
    for unit in ("s", "ms"):
        ts = pa.compute.multiply(t.column("minute_t"), 1000 if unit == "ms" else 1).cast(pa.timestamp(unit, "UTC"))
        p2 = tmp_path / f"ts_{unit}.parquet"
        pq.write_table(t.drop(["minute_t"]).append_column("minute_t", ts), p2)
        assert predict_check.main(argv(tmp_path, p2, horizons="1,5", out=tmp_path / f"o_{unit}")) == 0
        assert by_q(tmp_path / f"o_{unit}") == by_q(tmp_path / "oi")
        assert by_coin(tmp_path / f"o_{unit}") == by_coin(tmp_path / "oi")


def test_extra_horizon_past_the_data_and_one_row_coin(tmp_path):
    """A horizon longer than the data has no forward return: no quantile rows, NaN rho, n 0; not a pass."""
    path = make_table(tmp_path / "in.parquet", COINS, 30, random_moves(9), noise_reading(9))
    code = predict_check.main(argv(tmp_path, path, horizons="1,40"))
    out = tmp_path / "out"
    assert code == 0
    assert {r["horizon"] for r in by_q(out)} == {1}
    c40 = [r for r in by_coin(out) if r["horizon"] == 40]
    assert len(c40) == len(COINS) and all(r["n"] == 0 and math.isnan(r["rho"]) for r in c40)
    rc = one_receipt(out)
    assert rc["n_cases"] == 2 and rc["n_pass"] == 1 and rc["n_fail"] == 1


# ------------------------------------------------------------------ refusals, direct
def table_float_time(path):
    t = pq.ParquetFile(path).read()
    pq.write_table(t.set_column(t.column_names.index("minute_t"), "minute_t",
                                t.column("minute_t").cast(pa.float64())), path)


def table_text_reading(path):
    t = pq.ParquetFile(path).read()
    pq.write_table(t.set_column(t.column_names.index("reading"), "reading",
                                pa.array(["x"] * t.num_rows, pa.string())), path)


def table_empty(path):
    t = pq.ParquetFile(path).read()
    pq.write_table(t.slice(0, 0), path)


def table_late(path):
    t = pq.ParquetFile(path).read()
    rows = t.to_pylist()
    pq.write_table(pa.Table.from_pylist(rows + [dict(rows[0], minute_t=JUNE_1_2026)], schema=t.schema), path)


def table_constant_reading(path):
    t = pq.ParquetFile(path).read()
    pq.write_table(t.set_column(t.column_names.index("reading"), "reading",
                                pa.array([1.0] * t.num_rows, pa.float64())), path)


REFUSALS = [
    ("horizon_text", {"horizons": "1,x"}, None, 2, "--horizons must be whole minutes"),
    ("horizon_zero", {"horizons": "0"}, None, 2, "1 minute or more"),
    ("horizon_none", {"horizons": ","}, None, 2, "1 minute or more"),
    ("grid_3", {"grid": 3}, None, 2, "--grid must be 1 or 5"),
    ("grid_text", {"grid": "a"}, None, 2, "whole numbers"),
    ("quantiles_0", {"quantiles": 0}, None, 2, "--quantiles must be 1 or more"),
    ("cost_word", {"extra": ["--cost", "maybe"]}, None, 2, "--cost must be none, fixed or table"),
    ("cost_table_alone", {"extra": ["--cost", "table", "--cost-buy", "move"]}, None, 2, "needs --cost-buy and"),
    ("rt_coin_text", {"extra": ["--round-trip-coin", "HYPE=abc"]}, None, 2, "COIN=FRACTION"),
    ("rt_coin_nameless", {"extra": ["--round-trip-coin", " =0.1"]}, None, 2, "COIN=FRACTION"),
    ("missing_column", {"reading": "not_there"}, None, 2, "column not_there is not in the input"),
    ("text_reading", {}, table_text_reading, 2, "column reading is not numeric"),
    ("float_time", {}, table_float_time, 2, "neither unix seconds nor a time column"),
    ("empty", {}, table_empty, 2, "the input has no rows"),
    ("cutoff", {}, table_late, 3, "cut-off"),
]


@pytest.mark.parametrize("err", ["ValueError", "KeyError", "IndexError", "MaxLossExceededError"])
def test_extra_alphalens_refusal_exits_4_with_no_result(tmp_path, monkeypatch, capsys, err):
    """Claims: exit 4 = alphalens refused; a refused run writes only a FAIL receipt."""
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    kind = {"ValueError": ValueError, "KeyError": KeyError, "IndexError": IndexError,
            "MaxLossExceededError": predict_check.utils.MaxLossExceededError}[err]

    def refuse(*a, **k):
        raise kind("planted refusal")
    monkeypatch.setattr(predict_check.utils, "get_clean_factor", refuse)
    out = tmp_path / "out"
    assert predict_check.main(argv(tmp_path, path)) == 4
    err_text = capsys.readouterr().err
    assert f"alphalens refused: {err}" in err_text, err_text
    assert not (out / "by_quantile.parquet").exists() and not (out / "by_coin.parquet").exists()
    assert one_receipt(out)["result"] == "FAIL"


def test_extra_constant_reading_ranks_nothing_and_passes_no_horizon(tmp_path):
    """A reading equal on every coin has no quantiles: no quantile rows, NaN rho, n_pass 0 (max_loss 1)."""
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    table_constant_reading(path)
    out = tmp_path / "out"
    assert predict_check.main(argv(tmp_path, path, horizons="1,2")) == 0
    assert by_q(out) == []
    rows = by_coin(out)
    assert len(rows) == 2 * len(COINS) and all(math.isnan(r["rho"]) and r["n"] > 0 for r in rows)
    rc = one_receipt(out)
    assert rc["n_cases"] == 2 and rc["n_pass"] == 0 and rc["n_fail"] == 2


@pytest.mark.parametrize("name,kw,spoil,code,words", REFUSALS, ids=[r[0] for r in REFUSALS])
def test_extra_refused_with_code_words_and_a_fail_receipt(tmp_path, capsys, name, kw, spoil, code, words):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    if spoil:
        spoil(path)
    guard = planted_guard(tmp_path / "g", all_allowed(days=(DAY, "2026-06-01")))
    out = tmp_path / "out"
    assert predict_check.main(argv(tmp_path, path, guard=guard, **kw)) == code
    err = capsys.readouterr().err
    assert err.startswith("REFUSED: ") and words in err, err
    assert not (out / "by_quantile.parquet").exists() and not (out / "by_coin.parquet").exists()
    rc = one_receipt(out)
    assert rc["result"] == "FAIL" and rc["n_pass"] == 0 and rc["n_fail"] == rc["n_cases"]
    assert rc["input_fp"] == sha16(path.read_bytes())


def test_extra_disallowed_coin_day_named_and_refused(tmp_path, capsys):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    guard = planted_guard(tmp_path / "g2", all_allowed(coins=COINS[:-1]))
    out = tmp_path / "out"
    assert predict_check.main(argv(tmp_path, path, horizons="1,5", guard=guard)) == 3
    err = capsys.readouterr().err
    assert "the guard refused the input (exit 3)" in err and f"HYPE|{DAY}" in err, err
    assert "AAA|" not in err
    rc = one_receipt(out)
    assert rc["result"] == "FAIL" and rc["n_cases"] == 2 and rc["n_pass"] == 0 and rc["n_fail"] == 2


def test_extra_minute_ending_0000_is_the_day_before(tmp_path):
    """Guard day edges (d0, d0 + 1 day]: minutes ending 00:00 of day 2 ask the guard for day 1 only."""
    path = make_table(tmp_path / "in.parquet", COINS, 1440, random_moves(2), noise_reading(2))
    assert pq.ParquetFile(path).read().column("minute_t").to_pylist()[-1] % 86400 == 0
    assert predict_check.main(argv(tmp_path, path, horizons="1")) == 0
    nxt = make_table(tmp_path / "n.parquet", COINS, 1441, random_moves(2), noise_reading(2))
    assert predict_check.main(argv(tmp_path, nxt, horizons="1", out=tmp_path / "o2")) == 3


def test_extra_output_already_there_is_never_overwritten(tmp_path, capsys):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    out = tmp_path / "out"
    out.mkdir()
    (out / "by_coin.parquet").write_bytes(b"keep")
    assert predict_check.main(argv(tmp_path, path)) == 3
    assert "never overwritten" in capsys.readouterr().err
    assert (out / "by_coin.parquet").read_bytes() == b"keep"
    assert not (out / "by_quantile.parquet").exists()
    assert one_receipt(out)["result"] == "FAIL"


def test_extra_missing_input_fingerprint_is_of_its_name(tmp_path):
    missing = tmp_path / "nothing_here.parquet"
    assert predict_check.main(argv(tmp_path, missing, horizons="bad")) == 2
    rc = one_receipt(tmp_path / "out")
    assert rc["input_fp"] == sha16(str(missing).encode("utf-8"))
    assert rc["n_cases"] == 0


def test_extra_receipt_tool_not_found_refuses_with_3(tmp_path, monkeypatch, capsys):
    path = make_table(tmp_path / "in.parquet", COINS, 60, random_moves(1), noise_reading(1))
    nowhere = tmp_path / "far" / "src"
    nowhere.mkdir(parents=True)
    monkeypatch.setattr(predict_check, "__file__", str(nowhere / "predict_check.py"))
    monkeypatch.chdir(nowhere)
    assert predict_check.main(argv(tmp_path, path)) == 3
    err = capsys.readouterr().err
    assert err.count("lab tool receipt not found") == 2, err
    assert receipts(tmp_path / "out") == []
