"""T3 extra tests for the planted faults that survived the first full run: a refused trades file, the columns read,
and the help text names (mutants x_run__mutmut_28, x_load_columns__mutmut_11, x_parse_args__mutmut_42 and _79)."""
import argparse
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import cost_model


def write_cut(path: Path) -> str:
    pq.write_table(pa.table({"coin": pa.array(["BTC"]), "minute_t": pa.array([1748736000], type=pa.int64()),
                             "move_1m_pct": pa.array([0.1]), "cost_buy_10k": pa.array([3.0]),
                             "cost_sell_10k": pa.array([5.0]), "extra_col": pa.array([7.0])}), path)
    return str(path)


def test_extra_run_refuses_trades_with_a_missing_column(tmp_path: Path) -> None:
    trades = tmp_path / "trades.parquet"
    pq.write_table(pa.table({"coin": pa.array(["BTC"]), "minute_t": pa.array([1748736000], type=pa.int64()),
                             "side": pa.array([1], type=pa.int8())}), trades)
    args = argparse.Namespace(trades=str(trades), cuts=[write_cut(tmp_path / "cut.parquet")], maker=None,
                              horizon=None, net_cost="fixed", fixed_pct=0.17, fixed_own={}, taker_fee_pct=0.09,
                              out=str(tmp_path))
    with pytest.raises(cost_model.Refused) as exc:
        cost_model.run(args)
    assert exc.value.code == 2
    assert "no column size_usd" in str(exc.value)


def test_extra_load_columns_reads_only_coin_and_wanted(tmp_path: Path) -> None:
    table, faults = cost_model.load_columns(write_cut(tmp_path / "cut.parquet"), cost_model.CUT_TYPES, "cut")
    assert faults == []
    assert table is not None
    assert table.column_names == ["coin", *cost_model.CUT_TYPES]


def test_extra_help_names_the_metavars(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        cost_model.parse_args(["--help"])
    text = capsys.readouterr().out
    assert "--horizon N" in text
    assert "--fixed-pct-coin COIN=PCT" in text
