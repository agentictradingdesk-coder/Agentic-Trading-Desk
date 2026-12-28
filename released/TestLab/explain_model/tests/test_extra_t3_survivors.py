"""T3 extra tests for explain_model (tester2, 8 Dec 2026): the planted faults that survived the 18:3xZ run.

- coin_days on the second just after midnight: the guard edges (d0, d0+86400] put it on day d0 (x_coin_days 9);
- each time refusal names the argument it came from, --rows or --background (x_compute 25, 31);
- a background coin-day that is also explained is refused with a message saying so (x_compute 37);
- counts: a row is a pass only when EVERY named reading has a finite SHAP value, the first one too (x_counts 6, 10);
- --model and --readings are required arguments (x_parse 9, 26).
"""

import argparse
import math

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

DAY = 86_400
OCT14_END = 1_760_486_400  # 2025-10-15 00:00:00 UTC, the last minute end of the SOL 14 Oct 2025 day


def _cut(path, coin, times):
    pq.write_table(pa.table({"coin": pa.array([coin] * len(times), type=pa.string()),
                             "minute_t": pa.array(times, type=pa.int64()),
                             "a": pa.array([float(i) for i in range(len(times))], type=pa.float64())}), path)
    return path


def _ns(tmp_path, rows, bg):
    return argparse.Namespace(model=str(tmp_path / "never_loaded.pkl"), rows=str(rows), background=str(bg),
                              readings="a", out=str(tmp_path / "out"))


def test_extra_coin_days_second_after_midnight_is_that_day():
    import explain_model
    tab = pa.table({"coin": pa.array(["SOL", "SOL"], type=pa.string()),
                    "minute_t": pa.array([OCT14_END, OCT14_END + 1], type=pa.int64())})
    d = OCT14_END // DAY
    assert explain_model.coin_days(tab) == {("SOL", d - 1), ("SOL", d)}


def test_extra_cutoff_refusal_names_rows(tmp_path):
    import explain_model
    rows = _cut(tmp_path / "rows.parquet", "SOL", [1_780_272_000])
    bg = _cut(tmp_path / "bg.parquet", "SOL", [OCT14_END])
    with pytest.raises(explain_model.Refused, match=r"^--rows: minute_t 1780272000 "):
        explain_model.compute(_ns(tmp_path, rows, bg))


def test_extra_cutoff_refusal_names_background(tmp_path):
    import explain_model
    rows = _cut(tmp_path / "rows.parquet", "SOL", [OCT14_END])
    bg = _cut(tmp_path / "bg.parquet", "SOL", [1_780_272_060])
    with pytest.raises(explain_model.Refused, match=r"^--background: minute_t 1780272060 "):
        explain_model.compute(_ns(tmp_path, rows, bg))


def test_extra_shared_coin_day_refusal_message(tmp_path):
    import explain_model
    rows = _cut(tmp_path / "rows.parquet", "SOL", [OCT14_END - 60])
    bg = _cut(tmp_path / "bg.parquet", "SOL", [OCT14_END])
    with pytest.raises(explain_model.Refused, match=r"^--background holds 1 explained coin-day\(s\), first "):
        explain_model.compute(_ns(tmp_path, rows, bg))


def test_extra_counts_first_reading_not_finite_fails_the_row():
    import explain_model
    rows = [("SOL", 60, "a", 0, math.nan, 0.0, None), ("SOL", 60, "b", 0, 1.0, 0.0, None),
            ("SOL", 120, "a", 0, 1.0, 0.0, None), ("SOL", 120, "b", 0, 2.0, 0.0, None)]
    assert explain_model.counts(rows) == (2, 1, 1)


def test_extra_counts_key_is_coin_and_minute():
    import explain_model
    rows = [("BTC", 60, "a", 0, math.nan, 0.0, None), ("BTC", 60, "b", 0, 1.0, 0.0, None),
            ("SOL", 60, "a", 0, 1.0, 0.0, None), ("SOL", 60, "b", 0, 1.0, 0.0, None)]
    assert explain_model.counts(rows) == (2, 1, 1)


@pytest.mark.parametrize("drop", ["--model", "--readings"])
def test_extra_parse_requires_model_and_readings(drop):
    import explain_model
    full = {"--model": "m.pkl", "--rows": "r.parquet", "--background": "b.parquet", "--readings": "a", "--out": "o"}
    argv = [x for k, v in full.items() if k != drop for x in (k, v)]
    with pytest.raises(SystemExit) as e:
        explain_model.parse(argv)
    assert e.value.code == 2
