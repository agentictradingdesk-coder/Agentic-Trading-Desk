"""ledger T3: the refusals, forms and printed lines the locked tests do not reach, each said word for word."""

import re
import sqlite3
import sys
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from test_ledger import IDEA, SPLIT, TEXT, TRY, WAY, World, add, break_in, col, decisions_spec, file_of, ideas_spec, new_world, place, run, tool

Spec = dict[str, list[dict[str, Any]]]
AT = "2026-01-02T10:00Z"
WAY_TRIED = ["N1.01  LEAD        tried 1x  buy   buy once the sellers are out", "        result: 160 trades, 0.5 %", "        receipt: plan 21.396", "        next: test April"]
TRY_1 = "   try 1  AT  LEAD  tried: 14 coins, 116 days  result: 160 trades, 0.5 %  receipt: plan 21.396  next: test April"
NO = ("NO", "bought 60 s later", "-0.1 % on 90 trades", "plan 21.1", "nothing left")
TRY_2 = "   try 2  AT  NO  tried: bought 60 s later  result: -0.1 % on 90 trades  receipt: plan 21.1  next: nothing left"


def made(root: Path, change: Callable[[Spec], object] = lambda _: None, spec: Callable[..., Spec] = ideas_spec) -> World:
    rows = spec(root / "ledger.db")
    change(rows)
    return World(place(root / "s", rows), root / "ledger.db")


def filled(w: World) -> World:
    add(w, "idea", IDEA)
    add(w, "way", "N1", *WAY)
    add(w, "try", "N1.01", *TRY)
    return w


@pytest.fixture
def one(tmp_path: Path) -> World:
    return filled(new_world(tmp_path))


def says(w: World, words: tuple[str, ...], text: str) -> None:
    said = run(w.folder, *words)
    assert (said.code, said.text) == (1, f"REFUSED: {text}\n")


def no_time(lines: list[str]) -> list[str]:
    return [re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\dZ", "AT", x) for x in lines]


# ---------- the settings, refused by name ----------
def put(file: str, row: int, column: str, value: Any) -> Callable[[Spec], object]:
    return lambda s: s[file][row].update({column: value})


SETTINGS: list[tuple[Callable[[Spec], object], str]] = [
    (lambda s: s["tables"].clear(), "tables.parquet has no table"),
    (put("tables", 0, "table", "find"), "tables.parquet: a table cannot be called 'find': it is taken"),
    (put("tables", 0, "table", "Seek"), "tables.parquet: a table cannot be called 'Seek': it is taken"),
    (put("tables", 0, "table", "SQLITE_a"), "tables.parquet: a table cannot be called 'SQLITE_a': it is taken"),
    (put("tables", 2, "table", "IDEA"), "tables.parquet: a table cannot be called 'IDEA': it is taken"),
    (put("tables", 0, "table", ""), "tables.parquet: a table cannot be called '': it is taken"),
    (put("tables", 1, "parent", "plan"), "tables.parquet: no table plan, the parent of way"),
    (put("tables", 0, "parent", "try"), "tables.parquet: idea is its own parent, by way of way"),
    (put("tables", 0, "id_form", "Nx"), "tables.parquet: id_form Nx of idea is not a form"),
    (put("tables", 0, "id_form", "{parent}.{n}"), "tables.parquet: id_form {parent}.{n} of idea is not a form"),
    (put("columns", 0, "table", "plan"), "columns.parquet: no table plan"),
    (put("columns", 0, "column", "mark"), "columns.parquet: idea cannot have a column 'mark': it is taken"),
    (put("columns", 2, "column", "SIDE"), "columns.parquet: way cannot have a column 'SIDE': it is taken"),
    (put("columns", 0, "column", ""), "columns.parquet: idea cannot have a column '': it is taken"),
    (lambda s: s["columns"].__delitem__(slice(0, 4)), "columns.parquet: no column of idea, way"),
    (put("settings", 3, "key", "COLOUR"), "settings.parquet: key missing, unknown or there twice: OPEN, COLOUR"),
    (lambda s: s["settings"].append({"key": "OPEN", "value": "NO"}), "settings.parquet: key missing, unknown or there twice: OPEN"),
    (put("settings", 0, "value", "here/l.db"), "settings.parquet: DB_PATH here/l.db is not a whole path in a folder that is there"),
    (put("settings", 0, "value", "/no_folder_so/l.db"), "settings.parquet: DB_PATH /no_folder_so/l.db is not a whole path in a folder that is there"),
    (put("settings", 1, "value", "try.mood"), "settings.parquet: STATE_COLUMN try.mood is not a column"),
    (put("settings", 3, "value", "LEAD,OLD,MILD"), "settings.parquet: OPEN holds OLD, MILD, no state of try.status"),
    (lambda s: s["sources"].append({"path": "/a", "split": "(un"}), "sources.parquet: split (un is not a pattern: missing ), unterminated subpattern at position 0"),
]


@pytest.mark.parametrize(("change", "text"), SETTINGS, ids=[str(n) for n in range(len(SETTINGS))])
def test_extra_settings_refused_word_for_word(tmp_path: Path, change: Callable[[Spec], object], text: str) -> None:
    says(made(tmp_path, change), (), text)


def test_extra_settings_files_odd(tmp_path: Path) -> None:
    w = made(tmp_path)
    path = w.folder / "same.parquet"
    pq.write_table(pa.table({"word": ["a"], "colour": ["red"], "size": ["big"]}), path)
    says(w, (), f"{path}: column missing or unknown: group, colour, size")
    pq.write_table(pa.table({"group": ["1"], "word": ["a"]}), path)
    says(w, (), f"{path}: column group holds '1', not a int")
    path.write_bytes(b"this is no parquet file")
    said = run(w.folder)
    assert said.code == 1
    assert said.text.startswith(f"REFUSED: {path} cannot be read: ")
    path.unlink()
    says(w, (), f"no settings file {path}")


def test_extra_settings_read_in_any_order_with_spaces(tmp_path: Path) -> None:
    def change(s: Spec) -> None:
        s["columns"].reverse()
        s["columns"][-2]["choices"] = " buy , sell,,both "
        s["settings"][3]["value"] = " LEAD , NEVER TRIED "
        s["same"] += [{"group": 3, "word": "Sellers"}, {"group": 3, "word": "DUMP"}, {"group": 4, "word": "dump"}, {"group": 4, "word": "zebra"}]

    w = filled(made(tmp_path, change))
    assert run(w.folder, "find", "Dump").lines == ["IDEAS: 1 found", *WAY_TRIED]
    assert run(w.folder, "open").lines == WAY_TRIED


def test_extra_id_forms(tmp_path: Path) -> None:
    def change(s: Spec) -> None:
        for n, form in enumerate(("A{n:03d}", "W{n}of{parent}", "{parent}-t{n}x")):
            s["tables"][n]["id_form"] = form

    w = made(tmp_path, change)
    assert add(w, "idea", IDEA) == "A001"
    assert add(w, "idea", IDEA + " again") == "A002"
    assert add(w, "way", "A001", *WAY) == "W1ofA001"
    assert add(w, "way", "A001", "sell", "sell before them", "count it first") == "W2ofA001"
    assert add(w, "way", "A002", *WAY) == "W1ofA002"
    assert add(w, "try", "W1ofA001", *TRY) == "W1ofA001-t1x"
    assert add(w, "try", "W1ofA001", *NO) == "W1ofA001-t2x"
    shown = [IDEA, "W1ofA001  NO          tried 2x  buy   buy once the sellers are out", "        result: -0.1 % on 90 trades", "        receipt: plan 21.1", "        next: nothing left", TRY_1, TRY_2]
    assert no_time(run(w.folder, "show", "W1ofA001-t2x").lines) == shown
    assert run(w.folder, "check").code == 0


def test_extra_id_form_without_the_parent_runs_over_all(tmp_path: Path) -> None:
    w = made(tmp_path, put("tables", 1, "id_form", "W{n}"))
    add(w, "idea", IDEA)
    add(w, "idea", IDEA + " again")
    assert [add(w, "way", "N1", *WAY), add(w, "way", "N2", *WAY)] == ["W1", "W2"]


# ---------- words refused ----------
REFUSED = [
    (("idea",), "idea takes 1 fields: name"),
    (("way", "N1"), "way takes 4 fields: the id of the idea, side, way, first"),
    (("try", "N1.09", *TRY), "no way N1.09: add it first"),
    (("load", "idea"), "load takes a TABLE and a FILE"),
    (("load", "plan", "/a"), "no table plan"),
    (("note",), "note takes one number"),
    (("note", "1", "2"), "note takes one number"),
    (("show",), "show takes one ID"),
    (("show", "N9"), "no line N9"),
    (("find", "the", "A", "of"), "give words"),
    (("find", "\ud800"), "a word is not text"),
    (("find", "x\udfff"), "a word is not text"),
    (("check", "now"), "no such verb: check now. Verbs: find, show, open, note, top, load, check, idea, way, try"),
    (("update", "N1"), "no such verb: update N1. Verbs: find, show, open, note, top, load, check, idea, way, try"),
]


@pytest.mark.parametrize(("words", "text"), REFUSED, ids=[str(n) for n in range(len(REFUSED))])
def test_extra_words_refused_word_for_word(one: World, words: tuple[str, ...], text: str) -> None:
    says(one, words, text)


def test_extra_first_word_and_refusal_to_stderr(one: World, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    for argv in ([], ["--settings"], ["--folder", str(one.folder)]):
        assert tool().main(argv) == 1
        assert capsys.readouterr() == ("", "REFUSED: say --settings DIR first, the folder of the ledger\n")
    monkeypatch.setattr(sys, "argv", ["ledger.py", "--settings", str(one.folder)])
    assert tool().main() == 0
    assert capsys.readouterr() == (f"N1  {IDEA}\n     1 ways: 1 LEAD\n", "")


def test_extra_field_without_refusal_words(tmp_path: Path) -> None:
    w = made(tmp_path, put("columns", 0, "refusal", ""))
    says(w, ("idea", "short"), "idea name: the field breaks its rule")


def test_extra_show_on_an_empty_ledger(tmp_path: Path) -> None:
    says(made(tmp_path), ("show", "N1"), "no line N1: the ledger is empty")


def test_extra_every_line_end_is_a_space(tmp_path: Path) -> None:
    ends = "\t\n\v\f\r\x1c\x1d\x1e\x85\u2028\u2029"
    w = made(tmp_path)
    add(w, "idea", "a crowd that sells late" + ends + "end")
    assert run(w.folder).text == "N1  a crowd that sells late" + " " * len(ends) + "end\n     0 ways: \n"


# ---------- the database ----------
def test_extra_a_file_with_no_line(tmp_path: Path) -> None:
    w = made(tmp_path)
    w.db.touch()
    for has_tables in (False, True):  # ruling 5: the empty load makes the tables
        assert run(w.folder).text == ""
        assert run(w.folder, "find", "sellers").lines == ["IDEAS: none", "the ledger is empty"]
        check = run(w.folder, "check")
        if has_tables:
            assert check.code == 0
            assert re.fullmatch(r"PASS  0 lines, newest mark none, 0\.\d\d s\n", check.text)
        else:
            assert (check.code, check.text) == (1, f"FAIL  no ledger at {w.db}\n")
        none = pa.table({x: pa.array([], TEXT) for x in ("id", "at", "name")})
        pq.write_table(none, tmp_path / "none.parquet")
        assert run(w.folder, "load", "idea", str(tmp_path / "none.parquet")).lines == ["loaded 0"]


def test_extra_a_database_of_other_tables(one: World) -> None:
    break_in(one.db, "create table zoo(a)")
    says(one, (), f"the database {one.db} is not that of the settings: zoo")
    break_in(one.db, "drop table way")
    says(one, ("idea", IDEA + " again"), f"the database {one.db} is not that of the settings: way, zoo")


def test_extra_a_database_of_other_columns(one: World) -> None:
    spec = ideas_spec(one.db)
    spec["columns"].append(col("try", "mood", 6, ""))
    place(one.folder, spec)
    says(one, ("check",), f"the database {one.db} is not that of the settings: try")


def test_extra_a_database_that_is_none(one: World) -> None:
    one.db.write_bytes(b"garbage " * 300)
    says(one, ("check",), "the database of the ledger: file is not a database")


def test_extra_busy_ledger(one: World, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tool(), "WAIT_SECONDS", 0)
    with closing(sqlite3.connect(one.db, isolation_level=None)) as c:
        c.execute("begin immediate")
        for words in (("idea", IDEA + " again"), ("check",)):
            says(one, words, "the ledger is busy")
        c.execute("rollback")


def test_extra_a_folder_with_odd_letters(tmp_path: Path) -> None:
    root = tmp_path / "a b#c%20?d"
    root.mkdir()
    w = filled(new_world(root))
    assert w.db.exists()
    assert run(w.folder, "check").code == 0


# ---------- check ----------
WRONG = [
    ("update way set at='x'", "way N1.01: its mark does not fit its fields"),
    ("delete from try", "try 1: the line is not there"),
    ("delete from line_order where n=2", "line 2 of the order is not there"),
    ("delete from line_order where n=3", "line 3 of the order is not there"),
    ("delete from line_order", "line 1 of the order is not there"),
    ("insert into idea(id, at, name, mark) values('N9','x','y','z')", "idea N9: the line was put in round the tool"),
    ("update seek set around='zebra'", "way N1.01: the search index is not that of the line"),
    ("delete from seek", "way N1.01: the search index is not that of the line"),
    ("insert into seek(rowid, id, table_name, own, around) values(99,'N7','way','a','b')", "the search index holds a line that is not there: N7"),
]


@pytest.mark.parametrize(("sql", "text"), WRONG, ids=[str(n) for n in range(len(WRONG))])
def test_extra_check_names_what_is_wrong(one: World, sql: str, text: str) -> None:
    break_in(one.db, sql)
    said = run(one.folder, "check")
    assert (said.code, said.text) == (1, f"FAIL  {text}\n")


def test_extra_check_passes_with_its_mark_and_seconds(one: World) -> None:
    with closing(sqlite3.connect(one.db)) as c:
        (mark,) = c.execute("select mark from line_order where n=3").fetchone()
    said = run(one.folder, "check")
    assert re.fullmatch(rf"PASS  3 lines, newest mark {mark}, \d\.\d\d s\n", said.text), said.text


def words_wrong(db: Path) -> None:
    with closing(sqlite3.connect(db)) as c:
        right = c.execute("select * from seek_content").fetchall()
        c.execute("update seek set own='zebra'")
        c.execute("delete from seek_content")
        c.executemany(f"insert into seek_content values({','.join('?' * len(right[0]))})", right)
        c.commit()


def test_extra_check_of_the_words_of_the_index(one: World, monkeypatch: pytest.MonkeyPatch) -> None:
    class Full(sqlite3.Connection):
        def execute(self, sql: str, *more: Any) -> sqlite3.Cursor:
            if "integrity-check" in sql:
                raise sqlite3.OperationalError("the disk is full")
            return super().execute(sql, *more)

    with monkeypatch.context() as m:
        m.setattr(tool(), "connect", lambda path, _: sqlite3.connect(path, factory=Full, isolation_level=None))
        says(one, ("check",), "the database of the ledger: the disk is full")
    words_wrong(one.db)
    assert run(one.folder, "check").text == "FAIL  the search index does not hold the words of its lines\n"


# ---------- load ----------
def way(line: str, parent: str, text: str) -> dict[str, Any]:
    return {"id": line, "parent": parent, "at": AT, "side": "sell", "way": text, "first": "count the crowd"}


def test_extra_load_names_each_bad_line(tmp_path: Path) -> None:
    w = made(tmp_path)
    ideas = [{"id": x, "at": AT, "name": f"the crowd {x} that must sell"} for x in ("B2", "B1")]
    assert run(w.folder, "load", "idea", file_of(tmp_path / "i", ideas)).lines == ["loaded 2"]
    ways = [way("B1.02", "B1", "sell BEFORE it"), way("B1.01", "B1", "sell before it"), way("B2.01", "B2", "sell before it"), way("B9.01", "B9", "sell after it")]
    said = run(w.folder, "load", "way", file_of(tmp_path / "w", ways))
    assert (said.code, said.lines) == (0, ["way B1.01: the way, in new words", "way B9.01: no idea B9", "loaded 4"])
    tries = [{"parent": "B1.01", "at": AT, "status": "MAYBE", "tried": "14 coins, 116 days", "result": "1 %", "receipt": "plan 2", "next": "April"}]
    assert run(w.folder, "load", "try", file_of(tmp_path / "t", tries)).lines == ["try 1: WORKS, LEAD or NO", "loaded 1"]
    assert run(w.folder).lines == ["B1  the crowd B1 that must sell", "     2 ways: 1 NEVER TRIED, 1 MAYBE", "B2  the crowd B2 that must sell", "     1 ways: 1 NEVER TRIED"]
    assert run(w.folder, "show", "B1").lines[1:] == [
        "B1.01  MAYBE       tried 1x  sell  sell before it",
        "        result: 1 %",
        "        receipt: plan 2",
        "        next: April",
        "B1.02  NEVER TRIED tried 0x  sell  sell BEFORE it",
        "        next: count the crowd",
    ]
    assert [x[:5] for x in run(w.folder, "open").lines if x[0] != " "] == ["B1.02", "B2.01", "B9.01"]
    assert run(w.folder, "check").code == 0


def test_extra_load_refused_word_for_word(one: World, tmp_path: Path) -> None:
    good = {"id": "F2", "at": AT, "name": "the second crowd"}
    cases: list[tuple[list[dict[str, Any]], str]] = [
        ([good, good], "the id F2 is there twice"),
        ([good, good | {"id": ""}], "line 2 has no text in id"),
        ([good | {"at": None, "name": None}], "line 1 has no text in at, name"),
        ([{"id": "F2"}], "no column at, name"),
    ]
    for n, (lines, text) in enumerate(cases):
        path = file_of(tmp_path / f"{n}.parquet", lines)
        says(one, ("load", "idea", path), f"{path}: {text}")
    says(one, ("load", "idea", file_of(tmp_path / "g", [good])), "idea has lines already: load takes an empty table")
    bad = tmp_path / "bad.parquet"
    bad.write_bytes(b"this is no parquet file")
    assert run(one.folder, "load", "idea", str(bad)).text.startswith(f"REFUSED: {bad} cannot be read: ")


# ---------- what is printed ----------
def test_extra_lines_under_a_line_in_the_order_written(tmp_path: Path) -> None:
    def change(s: Spec) -> None:
        s["tables"].insert(2, {"table": "remark", "parent": "way", "id_form": ""})
        s["columns"].append(col("remark", "said", 1, ""))

    w = filled(made(tmp_path, change))
    assert add(w, "remark", "N1.01", "hm") == "written"
    add(w, "try", "N1.01", *NO)
    assert no_time(run(w.folder, "show", "N1.01").lines)[5:] == [TRY_1, "   remark 1  AT  said: hm", TRY_2]


def test_extra_a_state_with_no_other_column(tmp_path: Path) -> None:
    def spec(db: Path) -> Spec:
        keys = {"DB_PATH": str(db), "STATE_COLUMN": "vote.status", "STATE_NONE": "none", "OPEN": "none"}
        return {
            "settings": [{"key": k, "value": v} for k, v in keys.items()],
            "tables": [{"table": "item", "parent": "", "id_form": "I{n}"}, {"table": "vote", "parent": "item", "id_form": ""}],
            "columns": [col("item", "name", 1, ""), col("item", "why", 2, ""), col("vote", "status", 1, "", choices="yes,no")],
            "sources": [],
            "same": [],
        }

    w = made(tmp_path, spec=spec)
    add(w, "item", "lamp", "dark here")
    assert run(w.folder, "show", "I1").lines == ["lamp", "I1  none tried 0x  lamp", "        why: dark here"]
    add(w, "vote", "I1", "yes")
    assert no_time(run(w.folder, "show", "I1").lines) == ["lamp", "I1  yes  tried 1x  lamp", "   vote 1  AT  yes"]
    assert run(w.folder).lines == ["I1  lamp"]
    assert run(w.folder, "open").lines == []


def test_extra_no_state_finds_the_deepest_tables(tmp_path: Path) -> None:
    def change(s: Spec) -> None:
        s["settings"][1]["value"] = ""
        s["tables"].append({"table": "remark", "parent": "way", "id_form": ""})
        s["columns"].append(col("remark", "said", 1, ""))

    w = filled(made(tmp_path, change))
    add(w, "remark", "N1.01", "a zebra")
    assert run(w.folder, "find", "coins").lines[:3] == ["IDEAS: 1 found", "1  LEAD   14 coins, 116 days  160 trades, 0.5 %  plan 21.396", "        next: test April"]
    assert run(w.folder, "find", "zebra").lines == ["IDEAS: 1 found", "1", "        said: a zebra"]
    assert run(w.folder).lines == [f"N1  {IDEA}", "     1 trys:", "     1 remarks:"]


def test_extra_a_line_that_holds_its_own_state(tmp_path: Path) -> None:
    w = made(tmp_path, spec=decisions_spec)
    add(w, "decision", "speed", "find in one second", "open", "-")
    add(w, "decision", "size", "many lines", "replaced", "D1")
    assert run(w.folder, "find", "second").lines == ["IDEAS: 1 found", "D1  open      speed  find in one second"]
    assert run(w.folder, "show", "D2").lines == ["size", "D2  replaced  size  many lines", "        replaced by: D1"]


def test_extra_own_words_before_those_under(one: World) -> None:
    add(one, "try", "N1.01", "NO", "a giraffe over there", "1 trade", "plan 2", "no")
    add(one, "way", "N1", "sell", "sell the giraffe", "count it first")
    assert [x[:5] for x in run(one.folder, "find", "giraffe").lines if x[0] == "N"] == ["N1.02", "N1.01"]
    assert run(one.folder, "find", "sellers_once").lines[0] == "IDEAS: 1 found"
    assert run(one.folder, "find", "giraffe", "zebra").lines[0] == "IDEAS: none has all the words; the nearest:"


# ---------- the notes ----------
def noted(root: Path, *texts: str, split: str = SPLIT) -> World:
    paths = [root / f"{n}.md" for n in range(len(texts))]
    for path, text in zip(paths, texts, strict=True):
        path.write_text(text)
    return new_world(root, tuple((str(p), split) for p in paths))


def test_extra_a_note_as_printed(tmp_path: Path) -> None:
    w = noted(tmp_path, "# head one\nalpha  beta\n")
    found = ["IDEAS: none", "the ledger is empty", "NOTES: the 1 nearest", "note 1  # head one", "        # head one alpha beta"]
    for _ in range(2):
        assert run(w.folder, "find", "alpha").lines == found
    assert run(w.folder, "note", "1").lines == [str(tmp_path / "0.md"), "# head one", "alpha  beta"]
    for n in ("2", "x", "-1", "9" * 18, "9" * 19):
        assert run(w.folder, "note", n).lines == ["no such note"]
    assert run(w.folder, "find", "zebra").lines[2:] == ["NOTES: the 0 nearest"]


def test_extra_no_note_before_the_first_find(tmp_path: Path) -> None:
    w = noted(tmp_path, "# one\n")
    assert run(w.folder, "note", "1").lines == ["no such note"]
    assert not Path(f"{w.db}.notes").exists()


def test_extra_long_notes_are_cut(tmp_path: Path) -> None:
    w = noted(tmp_path, f"# {'x' * 150}\nalpha {'y' * 200}\n", "# many\n" + " ".join(f"w{n}" for n in range(90)))
    assert run(w.folder, "find", "alpha").lines[3:] == [f"note 1  # {'x' * 98}", f"        # {'x' * 150} alpha {'y' * 71}"]
    piece = run(w.folder, "find", "w45").lines[4].split()
    assert (piece[0], piece[-1], len(piece)) == ("...", "...", 26)
    assert "w45" in piece


def test_extra_title_words_first_and_any_of_the_words(tmp_path: Path) -> None:
    w = noted(tmp_path, "# beta here\nalpha words\n# alpha here\nother words\n")
    assert [x[8:] for x in run(w.folder, "find", "alpha").lines if x.startswith("note ")] == ["# alpha here", "# beta here"]
    assert run(w.folder, "find", "alpha", "zebra").lines[2] == "NOTES: the 2 nearest"


def test_extra_tab_table_and_odd_bytes(tmp_path: Path) -> None:
    w = noted(tmp_path, "", split="")
    (tmp_path / "0.md").write_bytes("id\twhy\nL-1\tcafé wombat\n \nL-2\twombat ".encode() + b"\xff end\n")
    said = run(w.folder, "find", "wombat").lines
    assert [x[8:] for x in said if x.startswith("note ")] == ["L-1", "L-2"]
    assert "        L-2 wombat \ufffd end" in said
    assert run(w.folder, "find", "café").lines[2] == "NOTES: the 1 nearest"
    assert run(w.folder, "find", "why").lines[2] == "NOTES: the 0 nearest"


def test_extra_a_new_pattern_cuts_again_and_a_source_left_out_goes(tmp_path: Path) -> None:
    w = noted(tmp_path, "# one\nwombat\n## two\nwombat\n", "# three\nwombat\n")
    assert run(w.folder, "find", "wombat").lines[2] == "NOTES: the 3 nearest"
    place(w.folder, ideas_spec(w.db, ((str(tmp_path / "0.md"), "# "),)))
    for _ in range(2):
        said = run(w.folder, "find", "wombat").lines
        assert [x.split("  ")[1] for x in said if x.startswith("note ")] == ["# one"]
        assert said[2] == "NOTES: the 1 nearest"


def test_extra_a_damaged_notes_index_is_named(tmp_path: Path) -> None:
    w = noted(tmp_path, "# one\nwombat\n")
    path = Path(f"{w.db}.notes")
    path.write_bytes(b"garbage " * 300)
    for words in (("find", "wombat"), ("note", "1")):
        says(w, words, f"the notes index cannot be read; delete it, find makes it again: {path}")


def test_extra_busy_notes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    w = noted(tmp_path, "# one\nwombat\n")
    run(w.folder, "find", "wombat")
    (tmp_path / "0.md").write_text("# one\nwombat and okapi\n")
    monkeypatch.setattr(tool(), "WAIT_SECONDS", 0)
    with closing(sqlite3.connect(f"{w.db}.notes", isolation_level=None)) as c:
        c.execute("begin immediate")
        says(w, ("find", "wombat"), "the ledger is busy")
        c.execute("rollback")
