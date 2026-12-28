"""approval_checks T3: the lines the T2 tests do not run in pytest's own process, each refusal and fault with its words."""
import itertools
import re
import runpy
import sys
import time
import types
from pathlib import Path

import approval_checks
import approval_parts as parts
import helpers_ac as H
import later
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

NOON = H.day_s("2026-03-10") + 43200
GOOD_LATE = {0: (4, 4), 3: (4, 4), 9: (3, 3), 30: (3, 3), 60: (2, 2)}


@pytest.fixture
def lab(tmp_path):
    return H.Lab(tmp_path)


def two(**more):
    """One picked and one refused moment."""
    return [{"coin": "AAA", "t": NOON, "picked": True, **more}, {"coin": "AAA", "t": NOON + 1, "picked": False, **more}]


def simple(lab, body, rows, flag=None):
    """T, a small base and a rule of this body."""
    H.plant(lab.in_ / "T.parquet", rows)
    H.plant(lab.in_ / "bases" / "sizes.parquet", [{"coin": "AAA", "t": NOON - 999, "size": 1.0}])
    lab.rule(body, flag=flag)


# ---------- settings and the program ----------

@pytest.mark.parametrize(("change", "words"), [
    ({"CHILDREN": "0"}, "CHILDREN is less than 1"), ({"AGE_MAX_S": "inf"}, "AGE_MAX_S is not a number: inf"),
    ({"SHARE_LATE": "nan"}, "SHARE_LATE is not a number: nan"), ({"SHARE_CLIFF": "x"}, "SHARE_CLIFF is not a number: x"),
    ({"CLIFF_STEP": "x"}, "CLIFF_STEP is not a number: x"), ({"CLOCKS_OVER_ZERO": "x"}, "CLOCKS_OVER_ZERO is not a number: x"),
    ({"SEED": "1.5"}, "SEED is not a whole number: 1.5"), ({"HALF_DAY": "20260202"}, "HALF_DAY is not a day: 20260202"),
    ({"HALF_DAY": None, "SEED": " "}, "settings.parquet has no HALF_DAY, SEED"),
    ({"READER_PATH": "/no/such"}, "READER_PATH is not there: /no/such"),
    ({"PROVENANCE_PATH": "/no/such"}, "PROVENANCE_PATH holds no provenance.py: /no/such")])
def test_extra_settings_refused(lab, change, words):
    lab.set(**change)
    said = lab.check("late", H.late_rows(GOOD_LATE))
    lab.is_refused(said)
    assert said.err == f"REFUSED CALL: {words}\n"


def test_extra_settings_key_twice(lab):
    rows = [{"key": k, "value": v} for k, v in {**H.KEYS, "READER_PATH": str(lab.reader)}.items()]
    H.plant(lab.settings / "settings.parquet", [*rows, {"key": "SEED", "value": "8"}], H.KEY_SCHEMA)
    said = lab.check("late", H.late_rows(GOOD_LATE))
    lab.is_refused(said)
    assert "two rows of one key" in said.err


def test_extra_the_program_itself(lab, monkeypatch, capsys):
    table = lab.table("late", H.late_rows(GOOD_LATE))
    monkeypatch.setattr(sys, "argv", ["approval_checks.py", "late", "--table", str(table), "--out", str(lab.out),
                                      "--settings", str(lab.settings)])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(str(H.PROGRAM), run_name="__main__")
    assert stop.value.code == 0
    assert capsys.readouterr().out.splitlines()[-1] == "PASS"


def test_extra_the_settings_of_the_home_when_none_is_given():
    got = approval_checks.parse_args(["later", "--picks", "a", "--rule", "b", "--bases", "c", "--out", "d"])
    assert got.settings == H.PROGRAM.parents[1] / "settings" and (got.picks, got.rule, got.bases, got.out) == tuple(map(Path, "abcd"))
    assert approval_checks.parse_args(["late", "--table", "a", "--out", "d"]).settings == H.PROGRAM.parents[1] / "settings"


def test_extra_short_options_are_refused(lab):
    table = lab.table("late", H.late_rows(GOOD_LATE))
    lab.is_refused(H.call("late", "--tab", table, "--out", lab.out, "--settings", lab.settings))


# ---------- the receipt ----------

def fake_provenance(stamp, taken=()):
    """A provenance whose stamp is given, and for which some numbers are just taken by another run."""
    def write_new(table, path):
        if path.name in taken:
            raise FileExistsError(path)
        pq.write_table(table, path)
    return types.SimpleNamespace(write_new=write_new, stamp=stamp)


def test_extra_a_number_taken_meanwhile(lab, monkeypatch):
    calls = []
    monkeypatch.setattr(approval_checks, "load_provenance",
                        lambda folder: fake_provenance(lambda *a: calls.append(a), ("approval_late_1.parquet",)))
    said = lab.check("late", H.late_rows(GOOD_LATE))
    lab.is_pass(said, "late", 2)
    (ledger, path, program, version, run_id, inputs), = calls
    assert (ledger, path) == (lab.out / "provenance", lab.out / "approval_late_2.parquet")
    assert (program, version) == (H.PROGRAM, "V0.1")
    assert re.fullmatch(r"late 2, \d{1,2}\.\d\d s", run_id), run_id
    assert inputs == [lab.in_ / "late.parquet", lab.settings / "settings.parquet"]


def test_extra_a_stamp_that_fails_takes_the_receipt_away(lab, monkeypatch):
    def stamp(*_):
        raise OSError("no stamp")
    monkeypatch.setattr(approval_checks, "load_provenance", lambda folder: fake_provenance(stamp))
    said = lab.check("late", H.late_rows(GOOD_LATE))
    assert (said.code, said.out, said.err) == (3, "", "FAULT: OSError: no stamp\n")
    lab.nothing()


# ---------- tables ----------

@pytest.mark.parametrize("day", ["soon", "2026-1-10", "", None])
def test_extra_not_a_day(lab, day):
    rows = H.late_rows(GOOD_LATE)
    rows[0] = {**rows[0], "day": day}
    said = lab.check("late", rows)
    lab.is_refused(said)
    assert "a day" in said.err  # "soon" is read as a day after May: refused all the same


def test_extra_a_table_that_is_no_table(lab):
    path = H.put(lab.in_ / "late.parquet", "not a table")
    said = H.call("late", "--table", path, "--out", lab.out, "--settings", lab.settings)
    lab.is_refused(said)
    assert "late.parquet cannot be read" in said.err


def test_extra_a_column_of_another_kind(lab):
    rows = [{**r, "r": "much", "t": float(r["t"])} for r in H.late_rows(GOOD_LATE)]
    path = H.plant(lab.in_ / "late.parquet", rows)
    said = H.call("late", "--table", path, "--out", lab.out, "--settings", lab.settings)
    lab.is_refused(said)
    assert "t is not a whole number" in said.err and "r is not a number" in said.err


def test_extra_an_empty_key(lab):
    rows = H.late_rows(GOOD_LATE)
    rows[0] = {**rows[0], "coin": None}
    said = lab.check("late", rows)
    lab.is_refused(said)
    assert "a row with no coin" in said.err


def test_extra_words_held_as_a_dictionary(lab):
    table = pa.Table.from_pylist(H.late_rows(GOOD_LATE), schema=H.LATE_SCHEMA)
    for name in ("coin", "day"):
        table = table.set_column(table.schema.get_field_index(name), name, table[name].dictionary_encode())
    path = lab.in_ / "late.parquet"
    path.parent.mkdir()
    pq.write_table(table, path)
    lab.is_pass(H.call("late", "--table", path, "--out", lab.out, "--settings", lab.settings), "late")


def test_extra_no_row_at_all(lab):
    for check, rows, schema in (("late", [], H.LATE_SCHEMA), ("clocks", [], H.CLOCK_SCHEMA)):
        path = H.plant(lab.in_ / f"{check}.parquet", rows, schema)
        said = H.call(check, "--table", path, "--out", lab.out, "--settings", lab.settings)
        lab.cannot_tell(said, check, "missing")


def test_extra_cliff_with_no_cut_at_all(lab):
    path = H.plant(lab.in_ / "cliff.parquet", [], H.CLIFF_SCHEMA)
    said = H.call("cliff", "--table", path, "--out", lab.out, "--settings", lab.settings)
    assert said.code == 1 and said.last == "CANNOT TELL (no cut in the table)", said


@pytest.mark.parametrize(("kind", "want", "ok"), [
    (pa.int32(), parts.WHOLE, True), (pa.float64(), parts.WHOLE, False), (pa.bool_(), parts.FLAG, True),
    (pa.int8(), parts.FLAG, False), (pa.large_string(), parts.WORD, True), (pa.int8(), parts.WORD, False),
    (pa.null(), parts.NUMBER, True), (pa.int8(), parts.NUMBER, True), (pa.string(), parts.NUMBER, False),
    (pa.dictionary(pa.int32(), pa.string()), parts.WORD, True), (pa.dictionary(pa.int32(), pa.string()), parts.WHOLE, False)])
def test_extra_kinds(kind, want, ok):
    assert parts.is_kind(kind, want) is ok


@pytest.mark.parametrize(("value", "want"), [(None, "none"), (2.1, "2.1"), (100.0, "100"), (0.0, "0"), (-0.0, "0"),
                                             (1e-12, "1e-12"), (-1.5, "-1.5"), (0.6666666667, "0.6666666667"), (-1.23456e-12, "-1.23e-12")])
def test_extra_numbers_as_printed(value, want):
    assert parts.number_text(value) == want


def test_extra_named():
    assert parts.named(["a  b", "c", "a  b"]) == "a b, c"
    assert parts.named("abcde") == "a, b, c, d, e"
    assert parts.named("abcdefg") == "a, b, c, d, e, and 2 more"


@pytest.mark.parametrize(("column", "value", "ok"), [("day", "20260601", False), ("day", "2026-05-31", True), ("day", None, True),
                                                     ("known_t", H.JUNE, False), ("known_t", H.JUNE - 1, True), ("t", H.JUNE, False),
                                                     ("t", float(H.JUNE), False)])
def test_extra_days_of_a_base(column, value, ok):
    table = pa.Table.from_pylist([{column: value, "x": 1}])
    if ok:
        parts.check_days(table, "base")
    else:
        with pytest.raises(parts.RefusedCall, match=f"base holds a {column} from 2026-06-01 on"):
            parts.check_days(table, "base")


# ---------- later: inputs ----------

def test_extra_later_a_row_with_no_picked(lab):
    simple(lab, "pass\n", [*two(), {"coin": "AAA", "t": NOON + 2, "picked": None}])
    said = lab.later()
    lab.is_refused(said)
    assert "a row with no picked" in said.err


@pytest.mark.parametrize("column", ["t", "known_t"])
def test_extra_later_a_base_time_in_words(lab, column):
    simple(lab, "pass\n", two())
    H.plant(lab.in_ / "bases" / "other.parquet", [{column: "noon", "x": 1}])
    said = lab.later()
    lab.is_refused(said)
    assert f"other.parquet: {column} is not a number of seconds" in said.err


def test_extra_later_hidden_files_and_other_kinds_are_no_base(lab):
    """The Mac's own ._ files and a text file beside the tables are passed over."""
    simple(lab, f"import os\ngive(picked=t == {NOON}, n=float(len(os.listdir(a.bases))))\n", two(n=1.0))
    H.put(lab.in_ / "bases" / "._sizes.parquet", "x")
    H.put(lab.in_ / "bases" / "notes.txt", "x")
    lab.is_pass(lab.later(), "later")


def test_extra_later_a_rule_that_is_not_there(lab):
    simple(lab, "pass\n", two())
    said = lab.later(rule=lab.root / "none.py")
    assert said.code == 2 and said.err.startswith("REFUSED CALL: no such rule: "), said


def test_extra_later_no_refused_row_says_so(lab):
    simple(lab, "pass\n", [r for r in two() if r["picked"]])
    said = lab.later()
    assert said.last == "CANNOT TELL (no refused row)", said
    assert lab.results("later") == {"same": "CANNOT TELL", "hindsight": "PASS", "not live": "PASS", "outside files": "CANNOT TELL"}
    simple(lab, "pass\n", [r for r in two() if not r["picked"]])
    assert lab.later().last == "CANNOT TELL (no picked row)"


# ---------- later: one child ----------

def child(lab, body, limit=600, monkeypatch=None):
    """One answer of a rule of this body."""
    if monkeypatch:
        monkeypatch.setattr(later, "CHILD_LIMIT_S", limit)
    return later.run_child(lab.rule(body), later.Moment("AAA", NOON), [], lab.reader)


@pytest.mark.parametrize(("body", "why"), [
    ("raise SystemExit(5)\n", "exit 5"), ("pass\n", "exit 0"), ("give(x=1.0)\n", "no picked in its row"),
    ("with open(a.out, 'w') as f:\n    f.write('junk')\n", "exit 0"),
    ("pq.write_table(pa.table({'picked': [True, False]}), a.out)\n", "exit 0"),
    ("give(picked=True)\nraise SystemExit(4)\n", "exit 4")])
def test_extra_child_with_no_answer(lab, body, why):
    got = child(lab, body)
    assert (got.row, got.why) == (None, why)
    assert got.notes[0] == ["mark", ""] and not got.folder.exists()


def test_extra_child_that_takes_too_long(lab, monkeypatch):
    got = child(lab, "import time\ntime.sleep(60)\n", 4, monkeypatch)
    assert (got.row, got.why) == (None, "over 4 s")


def test_extra_child_with_an_answer(lab):
    got = child(lab, "import os, sys\ngive(picked=True, cwd=os.getcwd() == os.path.dirname(a.bases), tmp=os.environ['TMPDIR'], "
                     "read=os.environ['LAB_READER_PATH'], none=sys.stdin.read())\n")
    assert got.row == {"picked": True, "cwd": True, "tmp": str(got.folder), "read": str(lab.reader), "none": ""}
    assert got.moment == later.Moment("AAA", NOON)


def test_extra_child_environment(lab, monkeypatch, tmp_path):
    monkeypatch.setenv("PYTHONPATH", "/mine")
    got = later.child_env(tmp_path, 7, lab.reader)
    assert got["PYTHONPATH"] == f"{H.PROGRAM.parent / 'child'}:/mine"
    assert (got["LAB_CUT_S"], got["PYTHONDONTWRITEBYTECODE"], got["LAB_OPENED_LIST"]) == ("7", "1", str(tmp_path / "opened"))
    monkeypatch.delenv("PYTHONPATH")
    assert later.child_env(tmp_path, 7, lab.reader)["PYTHONPATH"] == str(H.PROGRAM.parent / "child")


@pytest.mark.parametrize("text", [None, "", '["open", "/x"]\n'])
def test_extra_notes_without_the_mark(tmp_path, text):
    if text is not None:
        H.put(tmp_path / "opened", text)
    with pytest.raises(parts.Fault, match="a child ran without its cut"):
        later.read_notes(tmp_path / "opened")


def test_extra_notes(tmp_path):
    H.put(tmp_path / "opened", '["mark", ""]\n["open", "/x"]\n')
    assert later.read_notes(tmp_path / "opened") == [["mark", ""], ["open", "/x"]]


# ---------- later: the control ----------

def answer(row, why="", notes=(), t=NOON, mine=None):
    """One planted answer."""
    return later.Answer(later.Moment("AAA", t, mine or {}), row, why, [list(x) for x in notes], Path("/folder/of/it"))


def test_extra_control_that_gives_no_answer(lab, monkeypatch):
    monkeypatch.setattr(later, "run_child", lambda *a: answer(None, "exit 5"))
    with pytest.raises(parts.Fault, match=r"the control gave no answer \(exit 5\)"):
        later.run_control(later.Moment("AAA", NOON), lab.reader)


def test_extra_control_that_gets_a_later_value(lab, monkeypatch):
    monkeypatch.setattr(later, "run_child", lambda *a: answer({"leaks": 1, "withheld": 5, "first": 0, "coin": "AAA"}))
    with pytest.raises(parts.Fault, match="the control got a value from after its cut"):
        later.run_control(later.Moment("AAA", NOON), lab.reader)


def test_extra_a_leaking_control_ends_the_check(lab, monkeypatch):
    simple(lab, f"give(picked=t == {NOON})\n", two())
    monkeypatch.setattr(later, "run_child", lambda *a: answer({"leaks": 1, "withheld": 5, "first": 0, "coin": "AAA"}))
    said = lab.later()
    assert (said.code, said.out) == (3, "") and said.err == "FAULT: Fault: the control got a value from after its cut\n"
    lab.nothing()


@pytest.mark.parametrize(("rows", "proven", "asked"), [
    ([{"withheld": 3, "first": 20251010}], True, [("AAA", NOON)]),
    ([{"withheld": 0, "first": 0}], False, [("AAA", NOON)]),
    ([{"withheld": 0, "first": 20251010}, {"withheld": 2, "first": 20251010}], True,
     [("AAA", NOON), ("BBB", H.day_s("2025-10-10") + 43200)]),
    ([{"withheld": 0, "first": 20251010}, {"withheld": 0, "first": 20251010}], False,
     [("AAA", NOON), ("BBB", H.day_s("2025-10-10") + 43200)])])
def test_extra_control_goes_to_the_first_open_day(lab, monkeypatch, rows, proven, asked):
    calls, left = [], iter(rows)

    def run(rule, moment, bases, reader):
        calls.append((moment.coin, moment.t))
        assert rule == later.CONTROL and reader == lab.reader
        (base,) = bases
        assert (base.name, base.known) == ("control.parquet", "t")
        assert base.table["t"].to_pylist() == [moment.t - 1, moment.t, moment.t + 1]
        return answer({"leaks": 0, "coin": "BBB", **next(left)})
    monkeypatch.setattr(later, "run_child", run)
    found, answers = later.control(later.Moment("AAA", NOON), lab.reader)
    assert (found, len(answers), calls) == (proven, len(rows), asked)


def test_extra_a_reader_the_control_cannot_ask(lab):
    """A reader that breaks when it is loaded keeps nothing back: the cut is not proven, and no PASS."""
    simple(lab, f"give(picked=t == {NOON}, n=1.0)\n", two(n=1.0))
    H.put(lab.reader, "raise ImportError('no store')\n")
    said = lab.later()
    assert said.code == 1 and said.last == "CANNOT TELL (the cut of the reader is not proven: the control had nothing withheld)"
    assert lab.results("later")["same"] == "CANNOT TELL"


def test_extra_a_fault_starts_no_other_child(lab, monkeypatch):
    calls = []

    def run(rule, moment, bases, reader):
        calls.append(moment.t)
        if len(calls) == 1:
            raise parts.Fault("a child ran without its cut")
        time.sleep(0.5)
        return answer({})
    monkeypatch.setattr(later, "run_child", run)
    known = types.SimpleNamespace(children=1, reader=lab.reader)
    with pytest.raises(parts.Fault, match="without its cut"):
        later.run_moments(Path("rule"), [later.Moment("AAA", NOON + i) for i in range(8)], [], known)
    assert len(calls) < 5


# ---------- later: judging ----------

@pytest.mark.parametrize(("mine", "given", "same"), [(1.0, 1.0 + 9e-10, True), (1.0, 1.0 + 2e-9, False), (float("inf"), float("inf"), True),
                                                     (None, None, True), (None, 0.0, False), ("a", "a", True), ("a", 1.0, False),
                                                     (True, 1, True), (float("nan"), None, True)])
def test_extra_is_same(mine, given, same):
    assert later.is_same(mine, given) is same and later.is_same(given, mine) is same


@pytest.mark.parametrize(("path", "want"), [
    ("/folder/of/it/bases/x.parquet", "allowed"), ("/usr/lib/x", "allowed"), ("/usr/share/zoneinfo/UTC", "allowed"),
    ("/work/rule/pick", "allowed"), ("/work/rule/help.py", "allowed"), ("/work/rule/help.pyc", "allowed"),
    ("/work/rule/__pycache__/help.cpython-312.pyc", "allowed"), ("/work/rule/data.parquet", "outside"),
    ("/work/rule/deep/help.py", "outside"), ("/work/__pycache__/x.pyc", "outside"), ("/folder/of/other", "outside"),
    ("/reader/words.tsv", "past"), ("/reader2/words.tsv", "past"), ("/reader3/words.tsv", "outside")])
def test_extra_taken_as(path, want):
    got = later.taken_as(Path(path), answer({}), Path("/work/rule/pick"), {Path("/reader"), Path("/reader2")})
    assert got == want


def test_extra_sort_files():
    notes = [("mark", ""), ("open", "/z"), ("open", "/reader/b"), ("open", "/usr/lib/x"), ("start", "/bin/echo"), ("uncut", "pct"),
             ("folder", "/reader")]
    past, outside = later.sort_files([answer({}, notes=notes), answer({}, notes=[("open", "/z"), ("open", "/a")])],
                                     Path("/work/rule/pick.py"), {Path("/reader")})
    assert (past, outside) == (["/reader/b"], ["/a", "/z", "the program /bin/echo"])


def test_extra_why_not_told():
    answers = [answer({"picked": True, "x": 1}, notes=[("uncut", "words"), ("uncut", "pct")]),
               answer(None, "exit 5", notes=[("uncut", "pct")], t=NOON + 1)]
    assert later.why_not_told(answers, ["/reader/b"], ["picked"]) == [
        "the reader call pct cannot be cut", "the reader call words cannot be cut", "the reader's file /reader/b is read past its cut",
        "the rule gives x, which the picks have not", f"the rule gives no answer at AAA {NOON + 1}, exit 5"]


def test_extra_same_line():
    good, bad = answer({"x": 1.0}, mine={"x": 1.0}), answer({"x": 2.0, "y": 1}, mine={"x": 1.0, "y": 2}, t=NOON + 5)
    got = later.same_line([good, bad, answer(None)], ["why"])
    assert (got.value, got.limit, got.result) == (50.0, 100.0, "FAIL")
    assert got.detail == f"1 of 2 moments differ, the first AAA {NOON + 5} in x, y"
    assert [later.same_line([good], x).result for x in ([], ["why"])] == ["PASS", "CANNOT TELL"]


def test_extra_not_compared():
    answers = [answer({"picked": True, "x": 1}), answer({"picked": True}), answer(None)]
    assert later.not_compared(answers, ["coin", "t", "picked", "x", "y"]) == ["not compared, as the rule does not give it: x, y"]
    assert later.not_compared([answer(None)], ["coin", "t", "picked"]) == []
    assert later.not_compared(answers, ["coin", "t", "picked"]) == []


def test_extra_name_lines():
    base = later.Base("b.parquet", pa.table({"Hindsight_x": [1, 2, 3], "live": [False, None, True]}), "t")
    hind, dead = later.name_lines(Path("/in/T.parquet"), ["coin", "my_hindsight"], [base])
    assert (hind.value, hind.result, hind.detail) == (2.0, "FAIL", "my_hindsight of T.parquet, Hindsight_x of b.parquet")
    assert (dead.value, dead.result, dead.detail) == (1.0, "FAIL", "1 rows of b.parquet")


def test_extra_the_seed_draws_in_order():
    rows = [{"coin": c, "t": t, "picked": t == 1} for c, t in itertools.product("BA", range(6))]
    got = later.draw(rows, 3)
    assert [(m.coin, m.t) for m in got] == sorted((m.coin, m.t) for m in got) and len(got) == 4
    assert sum(m.row["picked"] for m in got) == 2 and got == later.draw(rows, 3)
