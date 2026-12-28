"""T3 extra: the tool's helpers called in this process, each refusal with its exact text (planted faults that wrap a
message must die), and the __main__ line run by runpy."""
import datetime
import pathlib
import runpy
import sys
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

HOME = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = HOME / "src" / "perf_report.py"


def pr():
    import perf_report  # src/ is put on the path by the keeper
    return perf_report


def args(**kw):
    base = ["--input", "in.parquet", "--kind", "daily", "--time", "day", "--ret", "r", "--guard", "g.py",
            "--out", "out"]
    for k, v in kw.items():
        base += [f"--{k.replace('_', '-')}", v]
    return pr().parse(base)


def free_guard(folder, body="    return None\n"):
    """A guard folder whose guard_v8.check runs body (the tool runs guard_v8 when it is beside --guard)."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "guard_v9g.py").write_text("raise RuntimeError('guard_v9g must not be imported')\n")
    (folder / "guard_v8.py").write_text(f"def check(d, what='', coin=None):\n{body}")
    return folder / "guard_v9g.py"


# ------------------------------------------------------------------ parse and columns


def test_extra_parse_defaults_and_per_coin():
    a = args(round_trip_coin=" HYPE = 0.0013")
    assert a.round_trip == 0.0017
    assert a.per_coin == {"HYPE": 0.0013}
    assert a.gross is False
    assert a.coin is None


@pytest.mark.parametrize("bad", ["HYPE", "=0.1", "HYPE=x", " =0.2"])
def test_extra_parse_refuses_bad_round_trip_coin(bad, capsys):
    with pytest.raises(SystemExit) as e:
        args(round_trip_coin=bad)
    assert e.value.code == 2
    assert f"--round-trip-coin wants COIN=FRACTION, got {bad!r}" in capsys.readouterr().err


@pytest.mark.parametrize("one", [{"cost_buy": "b"}, {"cost_sell": "s"}])
def test_extra_parse_cost_columns_go_together(one, capsys):
    with pytest.raises(SystemExit) as e:
        args(**one)
    assert e.value.code == 2
    assert "--cost-buy and --cost-sell go together" in capsys.readouterr().err


@pytest.mark.parametrize("missing", ["--input", "--kind", "--time", "--ret", "--guard", "--out"])
def test_extra_parse_required(missing):
    base = ["--input", "i", "--kind", "daily", "--time", "t", "--ret", "r", "--guard", "g", "--out", "o"]
    i = base.index(missing)
    with pytest.raises(SystemExit):
        pr().parse(base[:i] + base[i + 2:])


def test_extra_parse_kind_choices_and_float():
    with pytest.raises(SystemExit):
        pr().parse(["--input", "i", "--kind", "weekly", "--time", "t", "--ret", "r", "--guard", "g", "--out", "o"])
    a = args(round_trip="0.002")
    assert isinstance(a.round_trip, float) and a.round_trip == 0.002


def test_extra_wanted_columns_order_and_no_repeat():
    a = args(coin="c", cost_buy="b", cost_sell="s")
    assert pr().wanted_columns(a) == ["day", "r", "c", "b", "s"]
    a = pr().parse(["--input", "i", "--kind", "daily", "--time", "x", "--ret", "x", "--coin", "x", "--guard", "g",
                    "--out", "o"])
    assert pr().wanted_columns(a) == ["x"]


# ------------------------------------------------------------------ values


def test_extra_utc_day_every_kind():
    m = pr()
    assert m.utc_day(1_700_000_000) == datetime.date(2023, 11, 14)
    assert m.utc_day(datetime.date(2025, 10, 3)) == datetime.date(2025, 10, 3)
    assert m.utc_day(datetime.datetime(2025, 10, 3, 23, 30)) == datetime.date(2025, 10, 3)
    plus5 = datetime.timezone(datetime.timedelta(hours=5))
    assert m.utc_day(datetime.datetime(2025, 10, 4, 2, 0, tzinfo=plus5)) == datetime.date(2025, 10, 3)
    with pytest.raises(m.Refused) as e:
        m.utc_day("2025-10-03")
    assert str(e.value) == "time value '2025-10-03' is not a date, a timestamp or unix seconds"
    with pytest.raises(m.Refused):
        m.utc_day(1.5e9)


@pytest.mark.parametrize("col", [pa.array([0.1, None]), pa.array([False, True]), pa.array(["1.0", "2.0"])])
def test_extra_numbers_refuses_non_numbers(col):
    m = pr()
    tab = pa.table({"r": col})
    with pytest.raises(m.Refused) as e:
        m.numbers(tab, "r")
    assert str(e.value) == "column r holds an empty or non-numeric value"


def test_extra_numbers_ints_become_floats():
    out = pr().numbers(pa.table({"r": pa.array([1, -2], type=pa.int64())}), "r")
    assert out == [1.0, -2.0] and all(type(x) is float for x in out)


def test_extra_cost_of_every_branch():
    m = pr()
    tab = pa.table({"b": pa.array([3.0, 1.0]), "s": pa.array([5.0, 2.0])})
    a = args(cost_buy="b", cost_sell="s")
    assert m.cost_of(a, tab, []) == [0.0008, 0.0003]
    g = pr().parse(["--input", "i", "--kind", "trades", "--time", "t", "--ret", "r", "--guard", "g", "--out", "o",
                    "--gross", "--round-trip-coin", "HYPE=0.0013"])
    assert m.cost_of(g, tab, ["HYPE", "SOL"]) == [0.0013, 0.0017]
    with pytest.raises(m.Refused) as e:
        m.cost_of(g, tab, [])
    assert str(e.value) == "--gross needs --coin: the round trip depends on the coin"
    assert m.cost_of(args(), tab, []) == [0.0, 0.0]


def test_extra_check_cutoff_edge_and_count():
    m = pr()
    m.check_cutoff([datetime.date(2026, 5, 31)])
    with pytest.raises(m.Refused) as e:
        m.check_cutoff([datetime.date(2026, 6, 1), datetime.date(2026, 6, 1), datetime.date(2026, 7, 2),
                        datetime.date(2026, 5, 1)])
    assert str(e.value) == "2 day(s) on or after the cut-off: nothing from that day on is read (R12)"


def test_extra_daily_series_sorts_and_refuses_repeats():
    m = pr()
    d1, d2, d3 = datetime.date(2025, 10, 3), datetime.date(2025, 10, 1), datetime.date(2025, 10, 2)
    s = m.daily_series([d1, d2, d3], [0.3, 0.1, 0.2], "trades")
    assert [x.date() for x in s.index] == [d2, d3, d1]
    assert s.tolist() == [0.1, 0.2, 0.3]
    for kind, what in (("trades", "trades"), ("daily", "rows")):
        with pytest.raises(m.Refused) as e:
            m.daily_series([d1, d1], [0.1, 0.2], kind)
        assert str(e.value) == (f"several {what} on one UTC day: how they combine is open for the judge "
                                "(ARCHITECTURE.md 19)")


# ------------------------------------------------------------------ guard, receipt, files


def test_extra_guard_module_paths():
    m = pr()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    with pytest.raises(m.Refused) as e:
        m.guard_module(str(tmp / "nope.py"))
    assert str(e.value) == f"--guard {tmp / 'nope.py'} is not a file"
    (tmp / "alone.py").write_text("")
    assert m.guard_module(str(tmp / "alone.py")) == (tmp.resolve(), "alone")
    g = free_guard(tmp / "both")
    assert m.guard_module(str(g)) == ((tmp / "both").resolve(), "guard_v8")


def test_extra_run_guard_refusal_texts_and_pairs():
    m = pr()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    days = [datetime.date(2025, 10, 2), datetime.date(2025, 10, 1)]
    g = free_guard(tmp / "loud", "    raise ValueError(f'first {coin} {d}')\n")
    with pytest.raises(m.Refused) as e:
        m.run_guard(str(g), days, ["SOL", "BTC"])
    assert str(e.value) == "the guard refused a day: ValueError: first BTC 2025-10-01"
    with pytest.raises(m.Refused) as e:
        m.run_guard(str(g), days, [])
    assert str(e.value) == "the guard refused a day: ValueError: first None 2025-10-01"
    q = free_guard(tmp / "quiet", "    raise SystemExit(3)\n")
    with pytest.raises(m.Refused) as e:
        m.run_guard(str(q), days, [])
    assert str(e.value) == "the guard refused a day: no message"
    m.run_guard(str(free_guard(tmp / "free")), days, ["SOL", "SOL"])


def test_extra_sha16_file_and_missing_file():
    m = pr()
    import hashlib
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    (tmp / "a").write_bytes(b"abc")
    assert m.sha16_file(tmp / "a") == hashlib.sha256(b"abc").hexdigest()[:16]
    gone = tmp / "gone"
    assert m.sha16_file(gone) == hashlib.sha256(str(gone).encode()).hexdigest()[:16]


def test_extra_receipt_tool_found_and_not_found(monkeypatch):
    m = pr()
    assert m.receipt_tool().parts[-5:] == m.RECEIPT_PARTS
    monkeypatch.setattr(m, "RECEIPT_PARTS", ("no", "such", "receipt.py"))
    with pytest.raises(FileNotFoundError) as e:
        m.receipt_tool()
    assert str(e.value) == "the receipt tool testlab/tools/receipt was not found"


def test_extra_write_receipt_failure(monkeypatch):
    m = pr()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    bad = tmp / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('boom\\n')\nsys.exit(1)\n")
    monkeypatch.setattr(m, "receipt_tool", lambda: bad)
    with pytest.raises(RuntimeError) as e:
        m.write_receipt(tmp, tmp / "in", 0.0, "FAIL", (0, 0, 0))
    assert str(e.value) == "the receipt tool failed: boom"


def daily_case(tmp, days, rets):
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / "out").mkdir()
    pq.write_table(pa.table({"day": pa.array(days, type=pa.date32()), "r": pa.array(rets, type=pa.float64())}),
                   tmp / "t.parquet")
    g = free_guard(tmp / "guard")
    return ["--input", str(tmp / "t.parquet"), "--kind", "daily", "--time", "day", "--ret", "r", "--guard", str(g),
            "--out", str(tmp / "out")]


def receipt_row(out):
    found = sorted(out.rglob("receipt_*.parquet"))
    assert len(found) == 1
    return pq.ParquetFile(found[0]).read().to_pylist()[0]


def test_extra_main_pass_counts_and_files(capsys):
    m = pr()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    days = [datetime.date(2025, 10, 1), datetime.date(2025, 10, 2), datetime.date(2025, 11, 3)]
    argv = daily_case(tmp, days, [0.02, -0.01, 0.0])
    assert m.main(argv) == 0
    assert capsys.readouterr().err == ""
    met = pq.ParquetFile(tmp / "out" / "metrics.parquet").read()
    assert met.schema.field("n_days").type == pa.int64()
    assert met.column("n_days").to_pylist() == [3] * 5
    mon = pq.ParquetFile(tmp / "out" / "monthly.parquet").read()
    assert mon.column("year").to_pylist() == [2025, 2025]
    assert mon.column("month").to_pylist() == [10, 11]
    rec = receipt_row(tmp / "out")
    assert (rec["result"], rec["n_cases"], rec["n_pass"], rec["n_fail"]) == ("PASS", 3, 1, 2)
    assert rec["check"] == "perf_report" and rec["tool"] == "perf_report"


def test_extra_main_quantstats_refused(monkeypatch, capsys):
    m = pr()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    argv = daily_case(tmp, [datetime.date(2025, 10, 1)], [0.01])

    def boom(s):
        raise ValueError("x")
    monkeypatch.setattr(m, "metrics_table", boom)
    assert m.main(argv) == 2
    assert capsys.readouterr().err == "REFUSED: quantstats refused the series: x\n"
    assert not (tmp / "out" / "metrics.parquet").exists()
    rec = receipt_row(tmp / "out")
    assert (rec["result"], rec["n_cases"], rec["n_pass"], rec["n_fail"]) == ("FAIL", 0, 0, 0)


@pytest.mark.parametrize("exc", [ZeroDivisionError, KeyError, StopIteration])
def test_extra_main_quantstats_other_errors(monkeypatch, capsys, exc):
    m = pr()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    argv = daily_case(tmp, [datetime.date(2025, 10, 1)], [0.01])

    def boom(s):
        raise exc("y")
    monkeypatch.setattr(m, "monthly_table", boom)
    assert m.main(argv) == 2
    assert capsys.readouterr().err.startswith("REFUSED: quantstats refused the series: ")


def test_extra_main_missing_input_is_refused(capsys):
    m = pr()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    argv = daily_case(tmp, [datetime.date(2025, 10, 1)], [0.01])
    argv[1] = str(tmp / "absent.parquet")
    assert m.main(argv) == 2
    assert capsys.readouterr().err.startswith("REFUSED: ")
    assert receipt_row(tmp / "out")["result"] == "FAIL"


def test_extra_main_missing_column_and_empty_texts(capsys):
    m = pr()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    argv = daily_case(tmp / "a", [datetime.date(2025, 10, 1)], [0.01])
    argv[argv.index("--ret") + 1] = "zz"
    assert m.main(argv) == 2
    assert capsys.readouterr().err == "REFUSED: named column(s) not in the table: ['zz']\n"
    argv = daily_case(tmp / "b", [], [])
    assert m.main(argv) == 2
    assert capsys.readouterr().err == "REFUSED: the table has no row\n"


def test_extra_run_as_main_by_runpy(monkeypatch):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="perf_extra_"))
    argv = daily_case(tmp, [datetime.date(2025, 10, 1)], [0.01])
    argv[1] = str(tmp / "absent.parquet")
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), *argv])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    assert e.value.code == 2
