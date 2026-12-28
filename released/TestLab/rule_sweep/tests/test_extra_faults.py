"""T3 extra tests for rule_sweep, written for the planted faults that survived the first T3 check (16:23Z 8 Dec 2026):
the receipt's two fingerprints, a price table without cost columns, trades.parquet's types when no rule enters, and
main() reading sys.argv when no argv is given. Cases are built with test_rule_sweep's helpers (real cut types)."""
import hashlib
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import test_rule_sweep as T

HOME = Path(__file__).resolve().parent.parent
if str(HOME / "src") not in sys.path:
    sys.path.append(str(HOME / "src"))  # the keeper puts src/ first; this is only the fallback

import rule_sweep  # noqa: E402

PX = [100, 99.5, 103, 104, 104, 104]


def sha16(path):
    """Separate code: the first 16 hex of the sha256 of a file's bytes."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def args_of(c, price_col="px"):
    return [str(a) for a in ("--prices", c.prices, "--rules", c.rules, "--price-col", price_col,
                             "--guard", T.GUARD, "--out", c.out)]


@pytest.fixture(autouse=True)
def lab_cwd(monkeypatch):
    monkeypatch.chdir(T.LAB)


def test_extra_receipt_fingerprints(capsys):
    """C9: the receipt's tool_fp is the tool file's sha16 and input_fp the prices file's, never the same one twice."""
    c = T.Case(T.prices_table("SOL", T.minutes(T.SOL_DAY, len(PX)), PX, [1, 0, 0, 0, 0, 0]),
               [T.rule("A", 0.01, 0.02, 4)])
    try:
        assert rule_sweep.main(args_of(c)) == 0, capsys.readouterr().err
        rec = c.receipts()
        assert len(rec) == 1
        assert rec[0]["tool_fp"] == sha16(rule_sweep.__file__)
        assert rec[0]["input_fp"] == sha16(c.prices)
        assert rec[0]["tool_fp"] != rec[0]["input_fp"]
    finally:
        c.done()


def test_extra_prices_without_cost_columns(capsys):
    """C6 D4: without --cost-from-table the cost columns are not needed; a table without them runs at the round trip."""
    tab = T.prices_table("SOL", T.minutes(T.SOL_DAY, len(PX)), PX, [1, 0, 0, 0, 0, 0])
    tab = tab.drop_columns([rule_sweep.COST_BUY, rule_sweep.COST_SELL])
    c = T.Case(tab, [T.rule("A", 0.01, 0.02, 4)])
    try:
        rc = rule_sweep.main(args_of(c))
        assert rc == 0, capsys.readouterr().err
        gross = (99.5 / 100 - 1) + (103 / 99.5 - 1)
        assert abs(c.trade("A", "long")["net_after_cost"] - (gross - T.COST)) < T.TOL
    finally:
        c.done()


def test_extra_no_trade_keeps_column_types(capsys):
    """C5 C7: a rule that never enters gives an empty trades.parquet whose columns keep their types (first is text)."""
    c = T.Case(T.prices_table("SOL", T.minutes(T.SOL_DAY, len(PX)), PX, [1, 0, 0, 0, 0, 0]),
               [T.rule("Z", 0.01, 0.02, 4, level=99.0)])
    try:
        assert rule_sweep.main(args_of(c)) == 0, capsys.readouterr().err
        schema = pq.read_schema(c.out / "trades.parquet")
        assert schema.names == T.TRADE_COLS
        assert schema.field("first").type == pa.string()
        assert schema.field("rule_id").type == pa.string()
        assert schema.field("net_after_cost").type == pa.float64()
        assert schema.field("time_to_target_min").type == pa.int64()
        assert c.trades() == []
    finally:
        c.done()


def test_extra_main_reads_sys_argv(capsys, monkeypatch, tmp_path):
    """main() with no argv reads sys.argv after the program name: a bad OUT_DIR is the tool's own exit 2."""
    monkeypatch.setattr(sys, "argv", ["rule_sweep.py", "--prices", "p", "--rules", "r", "--price-col", "px",
                                      "--guard", str(T.GUARD), "--out", str(tmp_path / "none")])
    assert rule_sweep.main() == 2
    assert "OUT_DIR is not a folder" in capsys.readouterr().err
