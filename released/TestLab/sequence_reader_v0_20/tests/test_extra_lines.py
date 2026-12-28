"""T3 extra tests for sequence_reader_v0_20: the lines the T2 suite leaves not run (usage refusals, a missing lab chain,
a refused coin-day, a bad minute, a missing LEGS/TEXT2 table, the __main__ line) and main's own wiring, all in-process
on the imported module with a planted v0_18/v0_19 chain (no guard, no store read). Sources: the card's command
(read COIN DAY HH:MM LO HI --out OUT_DIR, exit 2 on usage, 3 on a missing input; SCOPE.md and the module's USAGE),
the refused coin-day "guard text, exit 2, nothing written" (module docstring = Design).
"""
import os
import runpy
import sys
import types

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import sequence_reader_v0_20 as tool

GOOD = ["read", "BTC", "2026-01-05", "10:30", "-5", "24", "--out"]


class PlantedInputError(Exception):
    pass


def planted_chain(tmp_path, read_fails=False, refuse_code=2, refuse_raises=True):
    """a stand-in v0_18 and v0_19 that record what main sets and calls"""
    seen = {"run": [], "refused": [], "read": []}

    def refuse(coin, day):
        seen["refused"].append((coin, day))
        sys.stderr.write("guard: refused\n")
        if refuse_raises:
            raise SystemExit(refuse_code)

    def run(coin, t0, lo, hi, tag):
        seen["run"].append((coin, t0, lo, hi, tag))

    def read_named(path, need):
        seen["read"].append((os.path.basename(path), need))
        if read_fails:
            raise PlantedInputError(f"missing {os.path.basename(path)}")
        return {"path": path}

    def legs3_table(legs, dh):
        seen["legs3"] = (legs, dh)
        return pa.table({"a": [1, 2]}), ["r1", "r2"]

    def text3_table(text2, rows, dh):
        seen["text3"] = (text2, rows, dh)
        return pa.table({"b": ["x"]})

    v18 = types.SimpleNamespace(
        G=types.SimpleNamespace(COINS=("BTC", "ETH"), ALLOWED_CD={("BTC", "2026-01-05"), ("BTC", "2026-13-01")}),
        DEF_HASH="h18", TOOL="sequence_reader_v0_18", OUTDIR=None,
        V14=types.SimpleNamespace(levels=None), V5=types.SimpleNamespace(BASEDIR=None),
        refuse=refuse, run=run)
    v19 = types.SimpleNamespace(
        HASH_NOTES=["n1", "n2"], TOOL="sequence_reader_v0_19", LEGS_NEED=("legs",), TEXT2_NEED=("text2",),
        InputError=PlantedInputError, read_named=read_named, legs3_table=legs3_table, text3_table=text3_table)
    return v18, v19, seen


@pytest.fixture
def chain(monkeypatch, tmp_path):
    def plant(**kw):
        v18, v19, seen = planted_chain(tmp_path, **kw)
        monkeypatch.setattr(tool.Chain, "v18", v18)
        monkeypatch.setattr(tool.Chain, "v19", v19)
        return v18, v19, seen
    return plant


# ---------------------------------------------------------------- usage (card's command)
@pytest.mark.parametrize("argv", [
    [],
    ["read", "BTC", "2026-01-05", "10:30", "-5", "24", "--out"],
    ["show", "BTC", "2026-01-05", "10:30", "-5", "24", "--out", "o"],
    ["read", "BTC", "2026-01-05", "10:30", "-5", "24", "--dir", "o"],
    ["read", "BTC", "2026-01-05", "10:30", "a", "24", "--out", "o"],
    ["read", "BTC", "2026-01-05", "10:30", "-5", "x", "--out", "o"],
    ["read", "BTC", "2026-01-05", "10:30", "0", "24", "--out", "o"],
    ["read", "BTC", "2026-01-05", "10:30", "5", "24", "--out", "o"],
    ["read", "BTC", "2026-01-05", "10:30", "-5", "-1", "--out", "o"],
])
def test_usage_refused_exit2(argv, capsys, chain):
    _, _, seen = chain()
    assert tool.main(argv) == 2
    assert capsys.readouterr().err == tool.USAGE
    assert seen["run"] == []


def test_parse_good_and_edges(tmp_path):
    out = str(tmp_path / "o")
    assert tool.parse(GOOD + [out]) == ("BTC", "2026-01-05", "10:30", -5, 24, os.path.abspath(out))
    assert tool.parse(["read", "B", "d", "h", "-1", "0", "--out", "o"])[3:5] == (-1, 0)
    assert tool.parse(["read", "B", "d", "h", "0", "0", "--out", "o"]) is None


def test_minute_end_known():
    assert tool.minute_end("2026-01-05", "10:30") == 1767571200 + 10 * 3600 + 30 * 60
    assert tool.minute_end("2026-01-05", "00:00") == 1767571200


def test_def_hash_known_shape_and_inputs():
    h = tool.def_hash_of("h18", ["n1", "n2"])
    assert len(h) == 12 and all(c in "0123456789abcdef" for c in h)
    assert h == tool.def_hash_of("h18", ["n1", "n2"])
    assert h != tool.def_hash_of("h19", ["n1", "n2"])
    assert h != tool.def_hash_of("h18", ["n1"])


# ---------------------------------------------------------------- the lab chain
def test_missing_chain_exit3(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(tool.Chain, "v18", None)
    monkeypatch.setattr(tool.Chain, "v19", None)
    monkeypatch.setattr(tool, "find_lab_src", lambda: None)
    assert tool.main(GOOD + [str(tmp_path / "o")]) == 3
    assert "were not found" in capsys.readouterr().err
    assert not os.path.exists(tmp_path / "o")


def test_find_lab_src_walks_to_root_and_finds_nothing(monkeypatch, tmp_path):
    monkeypatch.setattr(tool, "LAB_SRC", (os.path.join("no_such_x", "src"), os.path.join("no_such_y", "src")))
    monkeypatch.setattr(tool, "__file__", str(tmp_path / "a" / "tool.py"))
    monkeypatch.chdir(tmp_path)
    assert tool.find_lab_src() is None


def test_find_lab_src_finds_both_above(monkeypatch, tmp_path):
    for rel in tool.LAB_SRC:
        os.makedirs(tmp_path / rel)
    deep = tmp_path / "x" / "y"
    os.makedirs(deep)
    monkeypatch.setattr(tool, "__file__", str(deep / "tool.py"))
    monkeypatch.chdir(deep)
    assert tool.find_lab_src() == [str(tmp_path / rel) for rel in tool.LAB_SRC]


def test_find_lab_src_one_missing_is_none(monkeypatch, tmp_path):
    os.makedirs(tmp_path / tool.LAB_SRC[0])
    monkeypatch.setattr(tool, "__file__", str(tmp_path / "tool.py"))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(tool, "LAB_SRC", (tool.LAB_SRC[0], os.path.join("no_such_y", "src")))
    assert tool.find_lab_src() is None


def test_load_puts_found_dirs_on_path(monkeypatch, tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    os.makedirs(a)
    os.makedirs(b)
    (a / "sequence_reader_v0_18.py").write_text("X = 18\n")
    (b / "sequence_reader_v0_19.py").write_text("X = 19\n")
    monkeypatch.setattr(tool.Chain, "v18", None)
    monkeypatch.setattr(tool.Chain, "v19", None)
    monkeypatch.setattr(tool, "find_lab_src", lambda: [str(a), str(b)])
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.delitem(sys.modules, "sequence_reader_v0_18", raising=False)
    monkeypatch.delitem(sys.modules, "sequence_reader_v0_19", raising=False)
    assert tool.load() is True
    assert str(a) in sys.path and str(b) in sys.path
    assert tool.Chain.v18.X == 18 and tool.Chain.v19.X == 19
    sys.modules.pop("sequence_reader_v0_18", None)
    sys.modules.pop("sequence_reader_v0_19", None)


# ---------------------------------------------------------------- refused coin-day: guard text, exit 2, nothing written
@pytest.mark.parametrize("coin, day", [("DOGE", "2026-01-05"), ("ETH", "2026-01-05"), ("BTC", "2026-01-06")])
def test_refused_coin_day(coin, day, chain, tmp_path, capsys):
    _, _, seen = chain()
    out = tmp_path / "o"
    assert tool.main(["read", coin, day, "10:30", "-5", "24", "--out", str(out)]) == 2
    assert seen["refused"] == [(coin, day)]
    assert seen["run"] == []
    assert "guard: refused" in capsys.readouterr().err
    assert not os.path.exists(out)


def test_refused_keeps_guard_exit_code(chain, tmp_path):
    chain(refuse_code=7)
    assert tool.main(["read", "DOGE", "2026-01-05", "10:30", "-5", "24", "--out", str(tmp_path)]) == 7


def test_refused_text_code_gives_2(chain, tmp_path):
    chain(refuse_code="refused")
    assert tool.main(["read", "DOGE", "2026-01-05", "10:30", "-5", "24", "--out", str(tmp_path)]) == 2


def test_refuse_that_returns_still_2(chain, tmp_path):
    _, _, seen = chain(refuse_raises=False)
    assert tool.main(["read", "DOGE", "2026-01-05", "10:30", "-5", "24", "--out", str(tmp_path)]) == 2
    assert seen["run"] == []


# ---------------------------------------------------------------- bad minute or day
@pytest.mark.parametrize("day, hhmm", [("2026-01-05", "xx:30"), ("2026-01-05", "1030"), ("2026-13-01", "10:30")])
def test_bad_minute_usage(day, hhmm, chain, tmp_path, capsys):
    _, _, seen = chain()
    assert tool.main(["read", "BTC", day, hhmm, "-5", "24", "--out", str(tmp_path / "o")]) == 2
    assert capsys.readouterr().err == tool.USAGE
    assert seen["run"] == []


# ---------------------------------------------------------------- the run's wiring
def test_good_run_wires_chain_and_writes_legs3_text3(chain, tmp_path):
    v18, v19, seen = chain()
    out = str(tmp_path / "o")
    os.makedirs(out)
    assert tool.main(GOOD + [out]) == 0
    dh = tool.def_hash_of("h18", ["n1", "n2"])
    tag = "BTC_2026-01-05_1030"
    assert seen["run"] == [("BTC", tool.minute_end("2026-01-05", "10:30"), -5, 24, tag)]
    assert v18.V14.levels is tool.levels
    assert v18.TOOL == tool.TOOL == "sequence_reader_v0_20" and v18.DEF_HASH == dh
    assert v18.OUTDIR == out and v18.V5.BASEDIR == os.path.join(out, "BASE")
    assert v19.TOOL == "sequence_reader_v0_20"
    assert seen["read"] == [(f"{tag}_LEGS.parquet", ("legs",)), (f"{tag}_TEXT2.parquet", ("text2",))]
    assert seen["legs3"] == ({"path": os.path.join(out, f"{tag}_LEGS.parquet")}, dh)
    assert seen["text3"] == ({"path": os.path.join(out, f"{tag}_TEXT2.parquet")}, ["r1", "r2"], dh)
    l3 = pq.ParquetFile(os.path.join(out, f"{tag}_LEGS3.parquet")).read()
    t3 = pq.ParquetFile(os.path.join(out, f"{tag}_TEXT3.parquet")).read()
    assert l3.column("a").to_pylist() == [1, 2]
    assert t3.column("b").to_pylist() == ["x"]
    assert sorted(os.listdir(out)) == [f"{tag}_LEGS3.parquet", f"{tag}_TEXT3.parquet"]


def test_missing_legs_exit3(chain, tmp_path, capsys):
    _, _, seen = chain(read_fails=True)
    out = str(tmp_path / "o")
    os.makedirs(out)
    assert tool.main(GOOD + [out]) == 3
    assert "missing BTC_2026-01-05_1030_LEGS.parquet" in capsys.readouterr().err
    assert os.listdir(out) == []
    assert "legs3" not in seen


def test_main_line_exits_with_main(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["sequence_reader_v0_20.py"])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(tool.__file__, run_name="__main__")
    assert e.value.code == 2
    assert capsys.readouterr().err == tool.USAGE
