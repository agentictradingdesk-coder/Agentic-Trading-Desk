"""T3 extra tests: the COIN=PCT refusals (lines 79, 82-83) and exact answers for the small functions, in-process."""
import argparse

import pyarrow as pa
import pytest

import cost_model


def make_args(**kw: object) -> argparse.Namespace:
    base = {"taker_fee_pct": 0.09, "fixed_pct": 0.17, "fixed_own": {}, "net_cost": "fixed", "horizon": None,
            "maker": None}
    base.update(kw)
    return argparse.Namespace(**base)


def test_extra_coin_pct_good() -> None:
    assert cost_model.coin_pct("ETH=0.2") == ("ETH", 0.2)


@pytest.mark.parametrize("text", ["ETH0.2", "=0.2"])
def test_extra_coin_pct_not_coin_eq_pct(text: str) -> None:
    with pytest.raises(argparse.ArgumentTypeError, match="is not COIN=PCT"):
        cost_model.coin_pct(text)


def test_extra_coin_pct_not_a_number() -> None:
    with pytest.raises(argparse.ArgumentTypeError, match="is not a number"):
        cost_model.coin_pct("ETH=abc")


def test_extra_parse_args_coin_override() -> None:
    args = cost_model.parse_args(["--trades", "t", "--cuts", "c", "--taker-fee-pct", "0.09", "--out", "o",
                                  "--fixed-pct-coin", "ETH=0.3"])
    assert args.fixed_own == {"ETH": 0.3}
    assert cost_model.fixed_of("ETH", args) == 0.3
    assert cost_model.fixed_of("BTC", args) == 0.17
    assert args.net_cost == "fixed"


def test_extra_parse_args_bad_coin_pct_exits() -> None:
    with pytest.raises(SystemExit):
        cost_model.parse_args(["--trades", "t", "--cuts", "c", "--taker-fee-pct", "0.09", "--out", "o",
                               "--fixed-pct-coin", "ETH"])


def test_extra_trade_costs_book() -> None:
    row = cost_model.trade_costs("BTC", 60, False, make_args(), {("BTC", 60): (3.0, 5.0)})
    assert row["source"] == "book" and row["leg"] == "taker"
    assert row["book_pct"] == pytest.approx(0.08)
    assert row["total_pct"] == pytest.approx(0.09 + 0.08)
    assert row["fixed_pct"] is None


def test_extra_trade_costs_fixed_when_one_side_empty() -> None:
    row = cost_model.trade_costs("BTC", 60, False, make_args(), {("BTC", 60): (3.0, float("nan"))})
    assert row["source"] == "fixed" and row["fee_pct"] is None
    assert row["total_pct"] == pytest.approx(0.17)


def test_extra_trade_costs_maker() -> None:
    row = cost_model.trade_costs("BTC", 60, True, make_args(), {("BTC", 60): (3.0, 5.0)})
    assert row["source"] == "maker" and row["leg"] == "maker"
    assert row["total_pct"] == pytest.approx(0.03)
    assert row["book_pct"] is None


def test_extra_forward_gross() -> None:
    move = {("BTC", 120): 0.5, ("BTC", 180): -0.2}
    assert cost_model.forward_gross("BTC", 60, -1, 2, move) == pytest.approx(-0.3)
    assert cost_model.forward_gross("BTC", 60, 1, 3, move) is None
    assert cost_model.forward_gross("BTC", 60, 1, 2, {("BTC", 120): 0.5, ("BTC", 180): float("nan")}) is None


def test_extra_net_of() -> None:
    book_row = {"source": "book", "total_pct": 0.2}
    fixed_row = {"source": "fixed", "total_pct": 0.17}
    assert cost_model.net_of(1.0, "BTC", book_row, make_args()) == pytest.approx(0.83)
    assert cost_model.net_of(1.0, "BTC", book_row, make_args(net_cost="book")) == pytest.approx(0.8)
    assert cost_model.net_of(1.0, "BTC", fixed_row, make_args(net_cost="book")) is None
    assert cost_model.net_of(None, "BTC", book_row, make_args()) is None


def test_extra_coin_summary() -> None:
    rows = [{"total_usd": 1.0, "net_pct": 0.5}, {"total_usd": 2.0, "net_pct": -0.1},
            {"total_usd": 4.0, "net_pct": None}, {"total_usd": 8.0}]
    out = cost_model.coin_summary(["B", "B", "B", "A"], rows).to_pylist()
    assert [r["coin"] for r in out] == ["A", "B"]
    assert out[0] == {"coin": "A", "n_trades": 1, "total_usd": 8.0, "total_net_pct": None, "mean_net_pct": None,
                      "n_net_above_0": 0}
    assert out[1]["n_trades"] == 3 and out[1]["total_usd"] == 7.0
    assert out[1]["total_net_pct"] == pytest.approx(0.4)
    assert out[1]["mean_net_pct"] == pytest.approx(0.2)
    assert out[1]["n_net_above_0"] == 1


def test_extra_type_faults() -> None:
    schema = pa.schema([("coin", pa.string()), ("minute_t", pa.int32())])
    faults = cost_model.type_faults(schema, {"minute_t": pa.int64(), "side": pa.int8()}, "the trades")
    assert faults == ["the trades has no column side", "the trades column minute_t is int32, must be int64"]


def test_extra_late_minutes() -> None:
    t = pa.table({"minute_t": pa.array([cost_model.CUTOFF_T - 60, cost_model.CUTOFF_T], type=pa.int64())})
    assert cost_model.late_minutes(t) == [cost_model.CUTOFF_T]
    assert cost_model.late_minutes(None) == []
