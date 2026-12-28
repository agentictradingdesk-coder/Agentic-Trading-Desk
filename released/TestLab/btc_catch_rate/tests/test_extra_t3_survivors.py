"""T3 extra: tests for the planted faults that survived the first T3 check (contract: command, input, output_row).

- the day guard refuses non-digit or non-8-long days by itself, whatever the date parser accepts (ask Input);
- main reads the argv it is given, never the process's own;
- --root and --symbol are required, and the help names each argument;
- only the contract's columns are read: symbol, a, f, l and symbol, t (answers.toml input, R15b).
"""

import importlib
import sys

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

DAY = "20261207"
HOUR = 16


def tool():
    """The tool's module (src/ is on the path at T3)."""
    return importlib.import_module("btc_catch_rate")


class LenientNumpy:
    """numpy, except that datetime64 accepts any text and prints it back unchanged."""

    def __getattr__(self, name):
        return getattr(np, name)

    @staticmethod
    def datetime64(text, unit):
        return LenientDay(text)


class LenientDay:
    """A parsed day whose text is exactly the text it was given."""

    def __init__(self, text):
        self.text = text

    def __str__(self):
        return self.text


@pytest.mark.parametrize("day", ["2026120a", "202612070", "-0261207", "2026127"])
def test_extra_day_guard_is_the_tools_own(monkeypatch, day):
    """A day that is not 8 digits is refused before any parser sees it: 'unknown: bad argument day DAY', exit 2."""
    mod = tool()
    monkeypatch.setattr(mod, "np", LenientNumpy())
    with pytest.raises(mod.Unknown) as stop:
        mod.check_day(day)
    assert stop.value.line == f"unknown: bad argument day {day}"
    assert stop.value.code == 2
    assert mod.check_day(DAY) == DAY


def plant_hour(root, extra=True):
    """A sealed hour 20261207 16 with 2 BTCUSDT aggregates (5 trades) and 3 caught ids; an extra column on each side."""
    folder = root / f"day={DAY}"
    (folder / "aggTrade").mkdir(parents=True)
    (folder / "trade").mkdir(parents=True)
    (folder / f"SEALED_{DAY}{HOUR:02d}.ok").write_text("")
    agg = {
        "symbol": pa.array(["BTCUSDT", "BTCUSDT"], pa.string()),
        "a": pa.array([1, 2], pa.int64()),
        "f": pa.array([10, 13], pa.int64()),
        "l": pa.array([12, 14], pa.int64()),
    }
    trade = {"symbol": pa.array(["BTCUSDT"] * 3, pa.string()), "t": pa.array([10, 11, 14], pa.int64())}
    if extra:
        agg["p"] = pa.array([1.5, 2.5], pa.float64())
        trade["q"] = pa.array([0.1, 0.2, 0.3], pa.float64())
    pq.write_table(pa.table(agg), folder / "aggTrade" / f"hour={HOUR:02d}.parquet")
    pq.write_table(pa.table(trade), folder / "trade" / f"hour={HOUR:02d}.parquet")
    return root


def argv_for(root):
    """The contract's command arguments for the planted hour."""
    return ["--root", str(root), "--symbol", "BTCUSDT", DAY, str(HOUR)]


def test_extra_main_reads_given_argv(tmp_path, monkeypatch, capsys):
    """main(argv) counts the hour named in argv, whatever sys.argv holds."""
    root = plant_hour(tmp_path)
    monkeypatch.setattr(sys, "argv", ["btc_catch_rate.py", "--nothing-like-this"])
    assert tool().main(argv_for(root)) == 0
    line = "20261207 16 made=5 caught=3 missed=2 pct=60.0 late=no late_files=0"
    assert capsys.readouterr().out == line + "\n"


@pytest.mark.parametrize("drop", ["--root", "--symbol"])
def test_extra_root_and_symbol_required(tmp_path, capsys, drop):
    """A command without --root or without --symbol is refused by the argument reader, exit 2, naming the option."""
    argv = argv_for(tmp_path)
    at = argv.index(drop)
    del argv[at : at + 2]
    with pytest.raises(SystemExit) as stop:
        tool().parse_args(argv)
    assert stop.value.code == 2
    assert drop in capsys.readouterr().err


def test_extra_help_names_each_argument(monkeypatch, capsys):
    """--help prints the help of each argument as written in the tool."""
    monkeypatch.setenv("COLUMNS", "300")
    with pytest.raises(SystemExit) as stop:
        tool().parse_args(["--help"])
    assert stop.value.code == 0
    out = capsys.readouterr().out
    for text in (
        "the recorder's sealed folder",
        "the symbol, as stored in the files",
        "also read the hour's late files, on both sides",
        "UTC day, YYYYMMDD",
        "UTC hour, 0-23",
    ):
        assert text in out, text


class SpyParquet:
    """pyarrow.parquet with ParquetFile wrapped so each read's columns are written down."""

    def __init__(self):
        self.reads = []

    def __getattr__(self, name):
        return getattr(pq, name)

    def ParquetFile(self, path):  # noqa: N802 - the name pyarrow.parquet uses
        spy = self

        class File:
            def read(self, columns=None):
                spy.reads.append(columns)
                return pq.ParquetFile(path).read(columns=columns)

        return File()


def test_extra_reads_only_contract_columns(tmp_path, monkeypatch, capsys):
    """Each file is read with only its contract columns: symbol, a, f, l and symbol, t (R15b)."""
    mod = tool()
    spy = SpyParquet()
    monkeypatch.setattr(mod, "pq", spy)
    assert mod.main(argv_for(plant_hour(tmp_path))) == 0
    assert capsys.readouterr().out.startswith("20261207 16 made=5 caught=3 ")
    assert spy.reads == [["symbol", "a", "f", "l"], ["symbol", "t"]]
