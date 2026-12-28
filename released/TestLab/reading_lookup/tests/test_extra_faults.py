"""Extra tests of reading_lookup (tester8, T3, 2026-12-10): the lines T2 left out, and what is printed and written, exactly."""
import contextlib
import io
import runpy
import sys
import types

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import reading_lookup as tool
import test_reading_lookup as T

lab = T.lab
DAY = T.DAY

# the made-up reader of T2, with more refusals, an event reading that is EMPTY for two reasons, and a fuller percent table
MORE = '''
STORE += ("T.BLOCK", "T.KIND", "T.LAW", "T.ROWE")
_open0, at0, candidate0 = _open, at, candidate
RAISES = {"T.BLOCK": BlockChanged, "T.KIND": WrongKind, "T.LAW": LawRefused}


def _open(code, day, coins):
    if code in RAISES:
        raise RAISES[code]("no to " + code)
    return _open0(code, day, coins)


def at(code, day, coins, step=60):
    got = at0(code, day, coins, step)
    if code == "T.ROWE":
        got["v"][:] = np.nan
        got["text"][:] = ""
    return got


def candidate(code, field, day, coins):
    if field != "v":
        raise ValueError("a candidate's field is v")
    return candidate0(code, field, day, coins)


def pct(name, day):
    if name != "PCTT" or not __file__.endswith("more_open.py"):
        raise ValueError("no such table")
    return pa.table({"owner": ["HYPE", "BTC", "HYPE", None], "metric": ["m1", "m1", "m2", "m3"],
                     "side": ["up", "up", "down", "up"], "window": [14, 14, None, 1], "c.dot": [1, 9, None, 4],
                     "w": ["HI", "LO", None, "X"]})
'''
PCT = [T.row(f"PCTT.{c}", f"column {c}", c, "a cut", scope="table") for c in ("c.dot", "w", "nope")]
EXTRA = [*(T.row(c, f"name {c}", "s", "m") for c in ("T.BLOCK", "T.KIND", "T.LAW", "T.ROWE")), *PCT,
         T.row("PCT9", "no dot", "nodot", "m", build="CANDIDATE")]


def settings_of(folder, register, reader, **cells):
    pq.write_table(pa.table({"register": [str(register)], "reader": [str(reader)], "census_coin": ["HYPE"],
                             **{k: [v] for k, v in cells.items()}}), folder / "settings.parquet")
    return folder


@pytest.fixture
def more(tmp_path):
    home = tmp_path / "more"
    home.mkdir()
    (home / "more_open.py").write_text(T.FAKE + MORE, encoding="utf-8")
    T.write_register(home / "REG.tsv", T.ROWS + EXTRA)
    return settings_of(home, home / "REG.tsv", home / "more_open.py")


def by_code(*codes):
    return [r for c in codes for r in T.ROWS if r["code"] == c]


# ---- lines no T2 test ran ----

def test_census_outside_the_open_days_is_refused(lab):
    for days in (["2026-06-01"], [DAY, "2026-06-01"]):
        rc, out, err = T.run(lab.base, "census", *[x for d in days for x in ("--day", d)])
        assert (rc, out) == (2, "")
        assert err == "refused: REFUSED: day 20260601 is outside the open days 20251010..20260531\n"


@pytest.mark.parametrize("words,code", [(["find", "T.NUM"], 0), (["read", "NOSUCH", "HYPE", DAY], 2)])
def test_run_as_a_program(lab, monkeypatch, words, code):
    monkeypatch.setattr(sys, "argv", ["reading_lookup.py", *words, "--settings", str(lab.base)])
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()), pytest.raises(SystemExit) as end:
        runpy.run_path(tool.__file__, run_name="__main__")
    assert (end.value.code or 0) == code


# ---- what read prints ----

AT = "known at 2026-03-15T12:00:00 UTC"


@pytest.mark.parametrize("code,when,lines", [
    ("T.NUM", DAY, ["T.NUM HYPE 2026-03-15 | mark premium over index, bp | unit bps",
                    "first 11.25 at 2026-03-15T00:00:00 UTC, last 22.75 at 2026-03-15T23:59:00 UTC, smallest -303.5, largest 404.125",
                    "1440 steps, 37 EMPTY; the reader holds no value: 37"]),
    ("T.WORD", DAY, ["T.WORD HYPE 2026-03-15 | direction | unit word",
                     "first UP at 2026-03-15T00:00:00 UTC, last DOWN at 2026-03-15T23:59:00 UTC, "
                     "steps of each word: DOWN 540, UP 897",
                     "1440 steps, 3 EMPTY; the reader holds no value: 3"]),
    ("T.ROWS", DAY, ["T.ROWS HYPE 2026-03-15 | an event value | unit bps",
                     "first 5060.0 at 2026-03-15T01:00:00 UTC, last 6439.0 at 2026-03-15T23:59:00 UTC, "
                     "smallest 5060.0, largest 6439.0", "1440 steps, 60 EMPTY; NO_ROW_KNOWN: 60"]),
    ("T.ROWE", DAY, ["T.ROWE HYPE 2026-03-15 | name T.ROWE | unit bps",
                     "1440 steps, 1440 EMPTY; NO_ROW_KNOWN: 60; the reader holds no value: 1380"]),
    ("T.GONE", DAY + "T12:00", ["T.GONE HYPE 2026-03-15T12:00 | gone_short | unit -", f"191.25, {AT}"]),
    ("T.CAND", DAY + "T12:00", ["T.CAND HYPE 2026-03-15T12:00 | maybe one | unit bps | CANDIDATE", f"3720.5, {AT}"]),
    ("T.EMPTY", DAY + "T12:00", ["T.EMPTY HYPE 2026-03-15T12:00 | nothing there | unit bps",
                                 f"EMPTY: the reader holds no value, {AT}"]),
    ("PCTT.c.dot", DAY, ["PCTT.c.dot HYPE 2026-03-15 | column c.dot | unit bps", "2 rows", "  metric m1, side up, window 14: 1.0",
                         "  metric m2, side down, window None: EMPTY: the reader holds no value"]),
    ("PCTT.w", DAY + "T12:00", ["PCTT.w HYPE 2026-03-15T12:00 | column w | unit bps", "2 rows",
                                "  metric m1, side up, window 14: HI",
                                "  metric m2, side down, window None: EMPTY: the reader holds no value"])])
def test_read_prints(more, code, when, lines):
    assert T.run(more, "read", code, "HYPE", when) == (0, "\n".join(lines) + "\n", "")


def test_read_percent_table_of_a_coin_with_no_rows(more, tmp_path):
    rc, out, _ = T.run(more, "read", "PCTT.w", "SOL", DAY)
    assert (rc, out.splitlines()[1:]) == (0, ["0 rows, EMPTY: the reader holds no value"])
    s = T.table(more, tmp_path / "o.parquet", "read", "PCTT.w", "SOL", DAY)
    assert s.num_rows == 0 and s.schema.names == [*T.READ_COLS, "metric", "side", "window"]
    assert s.schema.field("known_at").type == pa.int64() and s.schema.field("value").type == pa.float64()
    assert all(T.is_text(f.type) for f in s.schema if f.name not in ("known_at", "value"))


def test_read_percent_table_cells(more, tmp_path):
    t = T.table(more, tmp_path / "o.parquet", "read", "PCTT.w", "HYPE", DAY)
    assert [(r["word"], r["value"], r["known_at"], r["window"], r["empty_reason"]) for r in t.to_pylist()] == [
        ("HI", None, None, "14", None), (None, None, None, None, T.NO_VALUE)]
    assert t.schema.field("known_at").type == pa.int64()
    t = T.table(more, tmp_path / "p.parquet", "read", "PCTT.c.dot", "HYPE", DAY)
    assert t.column("value").to_pylist() == [1.0, None]


def test_read_writes_an_empty_unit_as_null(lab, tmp_path):
    t = T.table(lab.base, tmp_path / "o.parquet", "read", "T.GONE", "HYPE", DAY + "T12:00")
    assert t.column("unit").to_pylist() == [None] and T.is_text(t.schema.field("unit").type)


# ---- refusals and faults, word for word ----

@pytest.mark.parametrize("argv,line", [
    (("T.BLOCK", "HYPE", DAY), "no to T.BLOCK (the register's build word: BUILT)"),
    (("T.KIND", "HYPE", DAY), "no to T.KIND (the register's build word: BUILT)"),
    (("T.LAW", "HYPE", DAY), "no to T.LAW (the register's build word: BUILT)"),
    (("PCTT.nope", "HYPE", DAY), "the percent table has no such column: PCTT.nope (the register's build word: BUILT)"),
    (("T.NB", "HYPE", DAY), "not built: T.NB, never made (the register's build word: NOT_BUILT)"),
    (("NOSUCH", "HYPE", DAY), "no reading of that code: NOSUCH"),
    (("T.NUM", "HYPE", "yesterday"), "not a day or a minute in UTC: yesterday"),
    (("T.NUM", "HYPE", "2026-13-01"), "not a day or a minute in UTC: 2026-13-01")])
def test_refusal_words(more, argv, line):
    assert T.run(more, "read", *argv) == (2, "", f"refused: {line}\n")


def test_census_takes_days_only(lab):
    assert T.run(lab.base, "census", "--day", DAY + "T12:00") == (2, "", f"refused: not a day or a minute in UTC: {DAY}T12:00\n")


def test_fault_words(lab):
    where = lab([T.BOOM])
    assert T.run(where, "read", "T.BOOM", "HYPE", DAY) == (3, "", "failed: ValueError: disk gone\n")


def test_settings_refusals(lab, tmp_path):
    path = tmp_path / "settings.parquet"
    assert T.run(tmp_path, "find", "x") == (2, "", f"refused: no settings file {path}\n")
    asks = f"refused: {path} must hold one row with the keys register, reader, census_coin\n"
    with pq.ParquetFile(lab.base / "settings.parquet") as f:
        good = f.read()
    for bad in (pa.concat_tables([good, good]), good.slice(0, 0), good.drop_columns(["reader"])):
        pq.write_table(bad, path)
        assert T.run(tmp_path, "find", "T.NUM") == (2, "", asks)


def test_settings_may_hold_more_keys(lab, tmp_path):
    settings_of(tmp_path, lab.base / "REG.tsv", lab.path, more="yes")
    assert T.run(tmp_path, "find", "T.NUM")[0] == 0


def test_settings_of_the_tool_home_when_not_given(lab, tmp_path, monkeypatch):
    (tmp_path / "settings").mkdir()
    settings_of(tmp_path / "settings", lab.base / "REG.tsv", lab.path)
    monkeypatch.setattr(tool, "__file__", str(tmp_path / "src" / "reading_lookup.py"))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert tool.main(["find", "T.MKT"]) == 0
    assert "T.MKT" in out.getvalue()


# ---- the register ----

def test_register_without_two_columns(lab):
    where = lab(head=[c for c in T.HEAD if c not in ("unit", "scope")])
    assert T.run(where, "find", "x") == (2, "", "refused: the register has no column unit, scope\n")


def test_register_blank_and_comment_lines_are_skipped(lab, tmp_path):
    where = lab(by_code("T.NUM", "T.SLOW"))
    path = where / "REG.tsv"
    path.write_text(path.read_text(encoding="utf-8").replace("T.SLOW\t", "\n# T.FIVE\tno\nT.SLOW\t", 1), encoding="utf-8")
    assert T.table(where, tmp_path / "f.parquet", "find", "slow").column("code").to_pylist() == ["T.SLOW"]


def test_register_short_line_is_a_fault(lab):
    where = lab(by_code("T.NUM"))
    path = where / "REG.tsv"
    path.write_text(path.read_text(encoding="utf-8") + "T.BAD\tonly two\n", encoding="utf-8")
    rc, out, err = T.run(where, "find", "T.NUM")
    assert (rc, out) == (3, "") and err.startswith("failed: ValueError: ")


# ---- find ----

def test_find_prints(lab):
    lines = ["2 readings", "code | name | meaning | unit | scope | step | build | status | first | last | where",
             "T.GONE | gone_short | not on the last day | - | coin | 1 min | BUILT | IN_FORCE | 20250910 | 20260309"
             " | not in the store that day",
             "T.NB | never made | planned | - | coin | 1 min | NOT_BUILT | IN_FORCE | - | - | not built"]
    where = lab(by_code("T.GONE", "T.NB"))
    assert T.run(where, "find", "n") == (0, "\n".join(lines) + "\n", "")


@pytest.mark.parametrize("word", ["xx", "qqq"])
def test_find_nothing_prints_and_writes_no_rows(lab, tmp_path, word):
    assert T.run(lab.base, "find", word) == (0, "0 readings\n", "")
    t = T.table(lab.base, tmp_path / "f.parquet", "find", word)
    assert t.num_rows == 0 and t.schema.names == T.FIND_COLS and all(T.is_text(f.type) for f in t.schema)


def test_find_a_code_like_a_percent_table(more, tmp_path):
    assert T.table(more, tmp_path / "f.parquet", "find", "PCT9").column("where").to_pylist() == ["candidate"]


def test_find_exact_code_of_several_words(lab, tmp_path):
    where = lab([T.row("A", "B C", "s", "m"), T.row("B C", "x", "s", "m")])
    assert T.table(where, tmp_path / "f.parquet", "find", "B", "C").column("code").to_pylist() == ["B C", "A"]


# ---- census ----

class Clock:
    """perf_counter for the tool: each pair of calls takes the next of the given seconds"""

    def __init__(self, finds, reads):
        self.steps = [x for s in finds for x in (s, 0.0)] + [0.0] + [x for s in reads for x in (s, 0.0)]
        self.now = 100.0

    def perf_counter(self):
        now = self.now
        self.now += self.steps.pop(0) if self.steps else 0.0
        return now


def test_census_prints(lab, monkeypatch):
    where = lab([*by_code("T.NUM", "T.EMPTY", "T.NB"), T.LOST, *by_code("T.CREF")])
    clock = Clock([0.25, 0.25, 0.25, 0.5, 0.25, 0.25, 0.25, 0.25, 0.25, 0.25], [0.25, 0.75, 0.25, 0.25, 0.25])
    monkeypatch.setattr(tool, "time", types.SimpleNamespace(perf_counter=clock.perf_counter))
    lines = ["2026-03-15: 5 readings, 1.75 seconds",
             "BUILT: found 3, read 2, refused 0, missing 1",
             "NOT_BUILT: found 1, read 0, refused 1, missing 0",
             "CANDIDATE: found 1, read 0, refused 1, missing 0",
             'slowest find 0.5000 s, by "T.EMPTY"',
             'slowest read 0.7500 s, by "T.EMPTY"',
             "empty 1 (a part of read: the reader answered, with no value at any step)",
             "missing T.LOST (lost reading): REFUSED: no candidate reading T.LOST on 20260315 | BUILT",
             "refused T.NB (never made): not built: T.NB, never made | NOT_BUILT",
             "refused T.CREF (maybe none): REFUSED: no candidate reading T.CREF on 20260315 | CANDIDATE",
             "empty T.EMPTY (nothing there): the reader holds no value | BUILT"]
    assert T.run(where, "census", "--day", DAY) == (1, "\n".join(lines) + "\n", "")


def test_census_empty_for_two_reasons(more):
    out = T.run(more, "census", "--day", DAY)[1]
    assert "empty T.ROWE (name T.ROWE): NO_ROW_KNOWN, the reader holds no value | BUILT" in out.splitlines()


def test_census_percent_table_with_no_rows_is_empty(more):
    settings_of(more, more / "REG.tsv", more / "more_open.py", census_coin="SOL")
    out = T.run(more, "census", "--day", DAY)[1]
    assert "empty PCTT.w (column w): the reader holds no value | BUILT" in out.splitlines()


def test_census_reads_for_the_coin_of_the_settings(lab, tmp_path):
    where = lab(by_code("T.NUM", "T.MKT"))
    assert T.census_counts(T.run(where, "census", "--day", DAY)[1], "BUILT") == [[2, 2, 0, 0]]
    settings_of(tmp_path, where / "REG.tsv", lab.path, census_coin="ADA")             # held back: only the market reading is read
    rc, out, _ = T.run(tmp_path, "census", "--day", DAY)
    assert rc == 1 and T.census_counts(out, "BUILT") == [[2, 1, 0, 1]] and "held back: ADA" in out


def test_census_missing_on_the_first_day_only(lab):
    assert T.run(lab.base, "census", "--day", "2026-05-31", "--day", DAY)[0] == 1


@pytest.mark.parametrize("lost", ["T.SLOW", "slow one"])
def test_census_counts_a_reading_not_found_by_code_or_by_name(lab, monkeypatch, lost):
    true = tool.find_rows
    monkeypatch.setattr(tool, "find_rows", lambda at, typed: [] if typed == lost else true(at, typed))
    out = T.run(lab(by_code("T.NUM", "T.SLOW", "T.FIVE")), "census", "--day", DAY)[1]
    assert T.census_counts(out, "BUILT") == [[2, 3, 0, 0]]


# ---- the command line ----

@pytest.mark.parametrize("argv", [[], ["find"], ["read", "T.NUM", "HYPE"], ["census"], ["list"],
                                  ["census", "--day", DAY, "--out", "x.parquet"]])
def test_words_missing_or_unknown(argv):
    err = io.StringIO()
    with contextlib.redirect_stderr(err), pytest.raises(SystemExit) as end:
        tool.main(argv)
    assert end.value.code == 2 and err.getvalue().startswith("usage: reading_lookup")


@pytest.mark.parametrize("argv,words", [(["--help"], ["usage: reading_lookup", *tool.__doc__.strip().splitlines()]),
                                        (["find", "--help"], ["WORD [WORD ...]", "--out FILE.parquet", "--settings"]),
                                        (["read", "--help"], ["code coin when", "--out FILE.parquet", "--settings"]),
                                        (["census", "--help"], ["--day", "--settings"])])
def test_help(argv, words):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), pytest.raises(SystemExit):
        tool.main(argv)
    assert [w for w in words if w not in out.getvalue()] == []
