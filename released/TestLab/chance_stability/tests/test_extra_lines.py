"""T3 extra tests for chance_stability (tester6, 8 Dec 2026): every refusal and failure path, run in-process.

Claims: answers.toml input (bad tables refused with exit 2 and nothing written), command (N and the receipt come
from their tools run as their own commands; a child that fails is exit 3), output_row (a run whose chance draws
cannot be made writes a FAIL receipt and exits non-zero). Tables copy the real cuts' types through the T2 helper.
"""

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import chance_stability as cs
from test_chance_stability import CHECK, QUESTION, d0, ledger, nothing_written, receipts, table  # noqa: F401

FAIL_SCRIPT = "import sys\nsys.exit(1)\n"


def argv(tables, out, ledger_path, event="ev", result="move_1m_pct", time_col="minute_t", draw="shuffle",
         draws=20, measure="mean"):
    a = []
    for t in tables:
        a += ["--table", str(t)]
    return a + ["--time-col", time_col, "--coin-col", "coin", "--result-col", result, "--event", event,
                "--measure", measure, "--observed", "1.0", "--side", "above", "--draw", draw, "--draws", str(draws),
                "--seed", "7", "--ledger", str(ledger_path), "--check", CHECK, "--question", QUESTION,
                "--out", str(out)]


def two_days(path):
    """Coin A on two days, eight minutes each, one event a day."""
    rows = []
    for day in (d0(2026, 1, 10), d0(2026, 1, 11)):
        for j in range(1, 9):
            rows.append(("A", day + 60 * j, float(j), j == 3))
    return table(path, rows)


def test_extra_draws_below_one_refused(tmp_path):
    t = two_days(tmp_path / "t.parquet")
    with pytest.raises(SystemExit) as e:
        cs.main(argv([t], tmp_path / "out", tmp_path / "none.parquet", draws=0))
    assert e.value.code == 2
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("event,result,time_col,why", [
    ("ev01>5", "move_1m_pct", "coin", "time column text"),
    ("coin", "move_1m_pct", "minute_t", "event flag column text"),
    ("coin>1", "move_1m_pct", "minute_t", "event rule column text"),
    ("ev", "coin", "minute_t", "result column text"),
])
def test_extra_wrong_column_types_refused(tmp_path, event, result, time_col, why):
    t = two_days(tmp_path / "t.parquet")
    out = tmp_path / "out"
    assert cs.main(argv([t], out, tmp_path / "none.parquet", event=event, result=result, time_col=time_col)) == 2, why
    assert not out.exists()


def test_extra_event_flag_not_0_1_refused(tmp_path):
    rows = [("A", d0(2026, 1, 10) + 60 * j, 1.0, False) for j in range(1, 5)]
    t = table(tmp_path / "t.parquet", rows)
    # the event named by a 0/1 integer column that holds a 2: refused
    tab = pq.ParquetFile(t).read()
    tab = tab.set_column(tab.schema.get_field_index("ev01"), "ev01", pa.array([0, 2, 0, 1], pa.int64()))
    pq.write_table(tab, t)
    out = tmp_path / "out"
    assert cs.main(argv([t], out, tmp_path / "none.parquet", event="ev01")) == 2
    assert not out.exists()


def test_extra_time_with_empty_values_refused(tmp_path):
    t = two_days(tmp_path / "t.parquet")
    tab = pq.ParquetFile(t).read()
    col = pa.array([None] + tab.column("minute_t").to_pylist()[1:], tab.schema.field("minute_t").type)
    pq.write_table(tab.set_column(tab.schema.get_field_index("minute_t"), "minute_t", col), t)
    out = tmp_path / "out"
    assert cs.main(argv([t], out, tmp_path / "none.parquet")) == 2
    assert not out.exists()


def test_extra_no_event_refused(tmp_path):
    rows = [("A", d0(2026, 1, 10) + 60 * j, 1.0, False) for j in range(1, 5)]
    t = table(tmp_path / "t.parquet", rows)
    out = tmp_path / "out"
    assert cs.main(argv([t], out, tmp_path / "none.parquet")) == 2
    assert not out.exists()


def test_extra_span_of_too_many_days_refused(tmp_path):
    far = -9_000_000_000  # int64 seconds about 104000 days before the next row, still before the cut-off
    rows = [("A", far, 1.0, True), ("A", far + 60, 2.0, False),
            ("A", d0(2026, 1, 10) + 60, 1.0, True), ("A", d0(2026, 1, 10) + 120, 2.0, False)]
    t = table(tmp_path / "t.parquet", rows)
    out = tmp_path / "out"
    assert cs.main(argv([t], out, tmp_path / "none.parquet")) == 2
    assert not out.exists()


def test_extra_control_two_days_runs(tmp_path, ledger):  # noqa: F811
    """The control for the failure paths below: the same table and ledger with the real tools pass."""
    out = tmp_path / "out"
    assert cs.main(argv([two_days(tmp_path / "t.parquet")], out, ledger, draw="clock")) == 0
    assert (out / "chance_stability.parquet").exists()
    assert receipts(out)


def test_extra_ledger_tool_fails_exit_3(tmp_path, ledger, monkeypatch):  # noqa: F811
    bad = tmp_path / "bad_ledger.py"
    bad.write_text(FAIL_SCRIPT)
    monkeypatch.setattr(cs, "LEDGER_TOOL", str(bad))
    out = tmp_path / "out"
    assert cs.main(argv([two_days(tmp_path / "t.parquet")], out, ledger)) == 3
    assert not (out / "chance_stability.parquet").exists()


def test_extra_receipt_tool_fails_exit_3(tmp_path, ledger, monkeypatch):  # noqa: F811
    bad = tmp_path / "bad_receipt.py"
    bad.write_text(FAIL_SCRIPT)
    monkeypatch.setattr(cs, "RECEIPT_TOOL", str(bad))
    out = tmp_path / "out"
    assert cs.main(argv([two_days(tmp_path / "t.parquet")], out, ledger)) == 3
    assert not receipts(out)


def test_extra_clock_draw_impossible_fail_receipt(tmp_path, ledger, capsys):  # noqa: F811
    """One day only: a clock draw has no other day to move an event to, so no draw is made: FAIL, exit 3."""
    rows = [("A", d0(2026, 1, 10) + 60 * j, float(j), j == 3) for j in range(1, 9)]
    out = tmp_path / "out"
    assert cs.main(argv([table(tmp_path / "t.parquet", rows)], out, ledger, draw="clock")) == 3
    assert "could not be made" in capsys.readouterr().err
    rec = pq.ParquetFile(receipts(out)[0]).read().to_pylist()[0]
    assert rec["result"] == "FAIL" and rec["n_pass"] == 0 and rec["n_fail"] == 20
    summ = [r for r in pq.ParquetFile(out / "chance_stability.parquet").read().to_pylist()
            if r["split"] == "summary"][0]
    assert summ["p_chance"] is None and summ["largest_coin"] is None and summ["chance_mean"] is None
