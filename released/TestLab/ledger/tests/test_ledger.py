"""ledger: the tests before the code (T2). Claims C1 to C18 of answers.toml; printed forms as ARCHITECTURE 6.9 and ideas.py.

Every test writes in pytest's own temporary folder, never at a placed DB_PATH (ask: Hazards).
"""

import hashlib
import importlib
import inspect
import io
import os
import random
import re
import sqlite3
import subprocess
import sys
import time
from contextlib import closing, redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, NamedTuple

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

SCRIPT = Path(__file__).resolve().parents[1] / "src" / "ledger.py"
TEXT = pa.string()
SCHEMA = {
    "settings": pa.schema([("key", TEXT), ("value", TEXT)]),
    "tables": pa.schema([("table", TEXT), ("parent", TEXT), ("id_form", TEXT)]),
    "columns": pa.schema(
        [
            ("table", TEXT),
            ("column", TEXT),
            ("order", pa.int64()),
            ("choices", TEXT),
            ("least_letters", pa.int64()),
            ("needs_digit", pa.bool_()),
            ("unique", pa.bool_()),
            ("refusal", TEXT),
        ]
    ),
    "sources": pa.schema([("path", TEXT), ("split", TEXT)]),
    "same": pa.schema([("group", pa.int64()), ("word", TEXT)]),
}
IDEA = "forced selling (holders closed out against their will)"
WAY = ("buy", "buy once the sellers are out", "count it first")
TRY = ("LEAD", "14 coins, 116 days", "160 trades, 0.5 %", "plan 21.396", "test April")
FOUND = [
    "N1.01  LEAD        tried 1x  buy   buy once the sellers are out",
    "        result: 160 trades, 0.5 %",
    "        receipt: plan 21.396",
    "        next: test April",
]
SPLIT = r"(#+ |21\.\d+[ (])"


class Said(NamedTuple):
    code: int
    text: str

    @property
    def lines(self) -> list[str]:
        return [x.rstrip() for x in self.text.rstrip().split("\n")] if self.text.strip() else []


class World(NamedTuple):
    folder: Path
    db: Path


# ---------- running the tool ----------
def tool() -> Any:
    try:
        return importlib.import_module("ledger")
    except ImportError:
        return None


def run(folder: Path, *words: str) -> Said:
    """The one command inside this process, so that its lines are counted at T3."""
    return run_raw("--settings", str(folder), *words)


def run_raw(*argv: str) -> Said:
    module = tool()
    assert module is not None, "there is no src/ledger.py"
    out, kept = io.StringIO(), sys.argv
    sys.argv = [str(SCRIPT), *argv]
    try:
        with redirect_stdout(out), redirect_stderr(out):
            try:
                code = module.main(list(argv)) if inspect.signature(module.main).parameters else module.main()
            except SystemExit as end:
                code = end.code
    finally:
        sys.argv = kept
    if isinstance(code, str):
        out.write(code + "\n")
        code = 1
    return Said(int(code or 0), out.getvalue())


def command(folder: Path, *words: str) -> list[str]:
    assert SCRIPT.exists(), "there is no src/ledger.py"
    return [sys.executable, "-B", str(SCRIPT), "--settings", str(folder), *words]


def child(folder: Path, *words: str) -> Said:
    done = subprocess.run(command(folder, *words), capture_output=True, text=True, timeout=280)
    return Said(done.returncode, done.stdout + done.stderr)


# ---------- settings folders ----------
def col(table: str, column: str, order: int, refusal: str, **rule: Any) -> dict[str, Any]:
    plain = {"choices": "", "least_letters": 0, "needs_digit": False, "unique": False}
    return {"table": table, "column": column, "order": order, "refusal": refusal} | plain | rule


def ideas_spec(db: Path, sources: tuple[tuple[str, str], ...] = ()) -> dict[str, list[dict[str, Any]]]:
    return {
        "settings": [
            {"key": "DB_PATH", "value": str(db)},
            {"key": "STATE_COLUMN", "value": "try.status"},
            {"key": "STATE_NONE", "value": "NEVER TRIED"},
            {"key": "OPEN", "value": "LEAD,NEVER TRIED"},
        ],
        "tables": [
            {"table": "idea", "parent": "", "id_form": "N{n}"},
            {"table": "way", "parent": "idea", "id_form": "{parent}.{n:02d}"},
            {"table": "try", "parent": "way", "id_form": ""},
        ],
        "columns": [
            col("idea", "name", 1, "say who trades at a bad price, once", least_letters=20, unique=True),
            col("way", "side", 1, "buy, sell or both", choices="buy,sell,both"),
            col("way", "way", 2, "the way, in new words", least_letters=10, unique=True),
            col("way", "first", 3, "what to try first, in words", least_letters=10),
            col("try", "status", 1, "WORKS, LEAD or NO", choices="WORKS,LEAD,NO"),
            col("try", "tried", 2, "what was tried, and where", least_letters=10),
            col("try", "result", 3, "a result has a number", needs_digit=True),
            col("try", "receipt", 4, "the file or the plan line", least_letters=5),
            col("try", "next", 5, "what is left to try", least_letters=2),
        ],
        "sources": [{"path": p, "split": s} for p, s in sources],
        "same": [
            {"group": 1, "word": "buy"},
            {"group": 1, "word": "bounce"},
            {"group": 2, "word": "sell"},
            {"group": 2, "word": "short"},
        ],
    }


def decisions_spec(db: Path) -> dict[str, list[dict[str, Any]]]:
    return {
        "settings": [
            {"key": "DB_PATH", "value": str(db)},
            {"key": "STATE_COLUMN", "value": "decision.status"},
            {"key": "STATE_NONE", "value": "none"},
            {"key": "OPEN", "value": "open"},
        ],
        "tables": [{"table": "decision", "parent": "", "id_form": "D{n}"}],
        "columns": [
            col("decision", "topic", 1, "a topic", least_letters=3),
            col("decision", "words", 2, "the words of it", least_letters=5),
            col("decision", "status", 3, "open, decided or replaced", choices="open,decided,replaced"),
            col("decision", "replaced by", 4, "by which one"),
        ],
        "sources": [],
        "same": [],
    }


def place(folder: Path, spec: dict[str, list[dict[str, Any]]], cut: tuple[str, str] = ("", "")) -> Path:
    """Write the five files; cut = (file, column) leaves that column out."""
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in spec.items():
        table = pa.Table.from_pylist(rows, schema=SCHEMA[name])
        if cut[0] == name:
            table = table.drop_columns([cut[1]])
        pq.write_table(table, folder / f"{name}.parquet")
    return folder


def new_world(root: Path, sources: tuple[tuple[str, str], ...] = ()) -> World:
    db = root / "ledger.db"
    return World(place(root / "settings_ideas", ideas_spec(db, sources)), db)


def add(w: World, *words: str) -> str:
    said = run(w.folder, *words)
    assert said.code == 0, said.text
    return said.text.strip()


@pytest.fixture
def empty(tmp_path: Path) -> World:
    return new_world(tmp_path)


@pytest.fixture
def one(tmp_path: Path) -> World:
    """Example 1's ledger."""
    w = new_world(tmp_path)
    assert add(w, "idea", IDEA) == "N1"
    assert add(w, "way", "N1", *WAY) == "N1.01"
    assert add(w, "try", "N1.01", *TRY) == "written"
    return w


@pytest.fixture
def five(one: World) -> World:
    """Example 1 and two lines more: 1 idea N1, 2 way N1.01, 3 try 1, 4 way N1.02, 5 try 2."""
    assert add(one, "way", "N1", "sell", "sell the first fall of all", "look at volume") == "N1.02"
    add(one, "try", "N1.01", "NO", "bought 60 s later, 14 coins", "-0.1 % on 90 trades", "plan 21.1", "nothing left")
    return one


def rows(db: Path, sql: str) -> list[tuple[Any, ...]]:
    with closing(sqlite3.connect(db)) as c:
        return c.execute(sql).fetchall()


def dump(w: World) -> list[list[tuple[Any, ...]]]:
    if not w.db.exists():
        return []
    there = {x[0] for x in rows(w.db, "select name from sqlite_master where type='table'")}
    return [rows(w.db, f'select * from "{t}"') for t in ("idea", "way", "try", "decision", "line_order") if t in there]


def refused(said: Said, *words: str) -> None:
    assert said.code == 1, said.text
    assert len(said.lines) == 1, said.text
    assert said.text.startswith("REFUSED: "), said.text
    for x in words:
        assert x in said.text, said.text


def break_in(db: Path, *sqls: str) -> None:
    """Round the tool: every trigger dropped, then the statements."""
    with closing(sqlite3.connect(db)) as c:
        for (name,) in c.execute("select name from sqlite_master where type='trigger'").fetchall():
            c.execute(f'drop trigger "{name}"')
        for x in sqls:
            c.execute(x)
        c.commit()


# ---------- C1, C2, C3: the ask's examples ----------
def test_known_example_1_ids_and_find(one: World) -> None:
    said = run(one.folder, "find", "sellers")
    assert said.code == 0
    assert said.lines == ["IDEAS: 1 found", *FOUND]


def test_known_example_2_words_that_mean_the_same(one: World) -> None:
    assert run(one.folder, "find", "bounce").lines == ["IDEAS: 1 found", *FOUND]
    assert run(one.folder, "find", "squeeze").lines == ["IDEAS: none"]


def test_planted_example_3_result_without_number(one: World) -> None:
    before = dump(one)
    refused(run(one.folder, "try", "N1.01", "NO", "14 coins, 116 days", "it lost", "plan 21.1", "nothing"), "a result has a number")
    assert dump(one) == before
    assert run(one.folder, "find", "sellers").lines == ["IDEAS: 1 found", *FOUND]


def test_known_ids_run_on_by_table_and_parent(one: World) -> None:
    assert add(one, "idea", "another crowd that has to sell") == "N2"
    assert add(one, "way", "N2", "sell", "sell before them all", "count it first") == "N2.01"
    assert add(one, "way", "N1", "both", "wait a whole hour", "count it first") == "N1.02"
    assert rows(one.db, 'select id from "try"')[0][0] in ("1", 1)


def test_known_fields_stored_as_given_and_time_is_utc(empty: World) -> None:
    name = "tab\there, line\nend, é, 'one' \"two\" \\ ; -- and enough letters"
    add(empty, "idea", name)
    ((at, stored),) = rows(empty.db, "select at, name from idea")
    assert stored == name
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\dZ", at)
    then = datetime.strptime(at, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    assert abs(datetime.now(timezone.utc) - then) < timedelta(minutes=3)
    assert run(empty.folder).lines[0] == "N1  tab here, line end, é, 'one' \"two\" \\ ; -- and enough letters"


def test_known_field_that_starts_with_a_dash(one: World) -> None:
    assert add(one, "try", "N1.01", "NO", "bought 60 s later", "-0.1 % on 90 trades", "plan 21.1", "nothing left") == "written"
    assert rows(one.db, "select result from try where status='NO'") == [("-0.1 % on 90 trades",)]


def test_known_state_is_that_of_the_last_try(five: World) -> None:
    assert run(five.folder, "find", "sellers").lines[1] == "N1.01  NO          tried 2x  buy   buy once the sellers are out"


def test_known_never_tried_shows_its_own_last_column(five: World) -> None:
    assert run(five.folder, "find", "fall").lines == [
        "IDEAS: 1 found",
        "N1.02  NEVER TRIED tried 0x  sell  sell the first fall of all",
        "        next: look at volume",
    ]


# ---------- C4, C5, C6: refusals ----------
BAD_LINES = [
    (("idea", "too short"), "say who trades"),
    (("idea", IDEA.upper()), "say who trades"),
    (("way", "N1", "hold", "a way of its own", "count it first"), "buy, sell or both"),
    (("way", "N1", "BUY", "a way of its own", "count it first"), "buy, sell or both"),
    (("way", "N1", "sell", WAY[1].upper(), "count it first"), "the way, in new words"),
    (("way", "N1", "buy", "short", "count it first"), "the way, in new words"),
    (("way", "N1", "buy", "a way of its own", "short"), "what to try first"),
    (("try", "N1.01", "MAYBE", "14 coins, 116 days", "1 %", "plan 21", "nothing"), "WORKS, LEAD or NO"),
    (("try", "N1.01", "NO", "here", "1 %", "plan 21", "nothing"), "what was tried"),
    (("try", "N1.01", "NO", "14 coins, 116 days", "1 %", "p", "nothing"), "the file or the plan line"),
    (("try", "N1.01", "NO", "14 coins, 116 days", "1 %", "plan 21", "x"), "what is left to try"),
    (("way", "N9", "buy", "a way of its own", "count it first"), "N9"),
    (("try", "N1.09", "NO", "14 coins, 116 days", "1 %", "plan 21", "nothing"), "N1.09"),
    (("idea",), ""),
    (("idea", IDEA + " again", "more"), ""),
    (("way", "N1", "buy"), ""),
    (("show", "N9"), "N9"),
    (("show", "N1.09"), "N1.09"),
    (("update", "N1", "x"), "update"),
    (("delete", "N1"), "delete"),
    (("find",), ""),
    (("find", "the"), "give words"),
]


@pytest.mark.parametrize(("words", "says"), BAD_LINES, ids=[" ".join(b[0])[:30] + str(n) for n, b in enumerate(BAD_LINES)])
def test_planted_wrong_line_is_refused(one: World, words: tuple[str, ...], says: str) -> None:
    before = dump(one)
    refused(run(one.folder, *words), says)
    assert dump(one) == before


def test_known_same_words_under_another_parent_are_taken(one: World) -> None:
    add(one, "idea", "another crowd that has to sell")
    assert add(one, "way", "N2", *WAY) == "N2.01"


def test_known_a_field_at_its_least_length_is_taken(empty: World) -> None:
    refused(run(empty.folder, "idea", "a" * 19), "say who trades")
    assert add(empty, "idea", "a" * 20) == "N1"


@pytest.mark.parametrize("name", ["settings", "tables", "columns", "sources", "same"])
def test_planted_settings_file_missing(empty: World, name: str) -> None:
    (empty.folder / f"{name}.parquet").unlink()
    refused(run(empty.folder, "idea", IDEA), name)
    assert not empty.db.exists()


CUTS = [(f, str(c)) for f, s in SCHEMA.items() for c in s.names]


@pytest.mark.parametrize("cut", CUTS, ids=["_".join(c) for c in CUTS])
def test_planted_settings_column_missing(tmp_path: Path, cut: tuple[str, str]) -> None:
    db = tmp_path / "ledger.db"
    place(tmp_path / "s", ideas_spec(db), cut)
    refused(run(tmp_path / "s", "idea", IDEA), cut[1])
    assert not db.exists()


@pytest.mark.parametrize("key", ["DB_PATH", "STATE_COLUMN", "STATE_NONE", "OPEN"])
def test_planted_settings_key_missing(tmp_path: Path, key: str) -> None:
    spec = ideas_spec(tmp_path / "ledger.db")
    spec["settings"] = [r for r in spec["settings"] if r["key"] != key]
    refused(run(place(tmp_path / "s", spec), "idea", IDEA), key)
    assert not (tmp_path / "ledger.db").exists()


WRONG: list[tuple[str, str, int, str, str, str]] = [
    ("unknown key", "settings", 3, "key", "COLOUR", "COLOUR"),
    ("state table unknown", "settings", 1, "value", "tale.status", "tale"),
    ("state field unknown", "settings", 1, "value", "try.mood", "mood"),
    ("relative db", "settings", 0, "value", "here/ledger.db", "here/ledger.db"),
    ("db folder not there", "settings", 0, "value", "/nowhere_at_all/ledger.db", "nowhere_at_all"),
    ("parent unknown", "tables", 1, "parent", "plan", "plan"),
    ("ring of parents", "tables", 0, "parent", "try", ""),
    ("id form without n", "tables", 0, "id_form", "Nx", ""),
    ("parent in the form of a first table", "tables", 0, "id_form", "{parent}.{n}", ""),
    ("column of an unknown table", "columns", 0, "table", "plan", "plan"),
    ("table named as a verb", "tables", 0, "table", "find", "find"),
    ("column named as the tool's own", "columns", 0, "column", "mark", "mark"),
    ("column named at", "columns", 3, "column", "at", "at"),
]


@pytest.mark.parametrize("wrong", WRONG, ids=[w[0] for w in WRONG])
def test_planted_settings_value_unknown(tmp_path: Path, wrong: tuple[str, str, int, str, str, str]) -> None:
    _, name, row, column, value, says = wrong
    spec = ideas_spec(tmp_path / "ledger.db")
    if value == "find":  # the whole ledger calls its first table so, and is right but for that
        spec["tables"][1]["parent"] = spec["columns"][0]["table"] = "find"
    if value == "COLOUR":  # one key more than the four
        spec[name].append({"key": "", "value": "red"})
    spec[name][-1 if value == "COLOUR" else row][column] = value
    refused(run(place(tmp_path / "s", spec), "idea", IDEA), says)
    assert not (tmp_path / "ledger.db").exists()


def test_planted_settings_split_no_pattern(tmp_path: Path) -> None:
    w = new_world(tmp_path, ((str(tmp_path / "a.md"), "(unclosed"),))
    refused(run(w.folder, "find", "sellers"), "(unclosed")


def test_planted_settings_folder_not_there(tmp_path: Path) -> None:
    refused(run(tmp_path / "no_such_folder"))
    assert not (tmp_path / "no_such_folder").exists()
    said = run_raw("find", "sellers")
    assert said.code == 1
    assert said.text.startswith("REFUSED: ")


@pytest.mark.parametrize("table", ["idea", "way", "try"])
@pytest.mark.parametrize("what", ["update {} set at='x'", "update {} set mark='x'", "delete from {}"])
def test_planted_the_database_refuses_change(one: World, table: str, what: str) -> None:
    before = dump(one)
    with closing(sqlite3.connect(one.db)) as c, pytest.raises(sqlite3.DatabaseError):
        c.execute(what.format(f'"{table}"'))
    assert dump(one) == before


# ---------- C7, C8: the chain and check ----------
def test_known_check_passes_on_an_untouched_ledger(five: World) -> None:
    said = run(five.folder, "check")
    newest = rows(five.db, "select mark from line_order order by n desc limit 1")[0][0]
    assert said.code == 0
    assert said.text.startswith("PASS"), said.text
    assert re.search(r"\b5\b", said.text), said.text
    assert newest in said.text


BREAKS: list[tuple[str, str, str]] = [
    ("field of a way", "update way set way='buy once the sellers are gone' where id='N1.01'", r"\bN1\.01\b"),
    ("field of an idea", "update idea set name='another crowd altogether, for a reason'", r"\bN1\b"),
    ("field of a try", "update try set result='260 trades' where id='1'", r"\btry\b.*\b1\b"),
    ("field of the newest", "update try set next='all of it' where id='2'", r"\btry\b.*\b2\b"),
    ("time", "update way set at='2020-01-01T00:00Z' where id='N1.02'", r"\bN1\.02\b"),
    ("parent", "update try set parent='N1.02' where id='1'", r"\btry\b.*\b1\b"),
    ("mark", "update way set mark='0123456789abcdef' where id='N1.01'", r"\bN1\.01\b"),
    ("mark in the order", "update line_order set mark='0123456789abcdef' where n=4", r"\bN1\.02\b"),
    ("id", "update way set id='N1.07' where id='N1.02'", r"\bN1\.0[27]\b"),
    ("deleted in the middle", "delete from way where id='N1.02'", r"\bN1\.02\b"),
    ("deleted at the end", "delete from try where id='2'", r"\btry\b.*\b2\b"),
    ("deleted at the end with its order", "delete from try where id='2'; delete from line_order where n=5", r"\b5\b"),
    ("deleted from the order", "delete from line_order where n=2", r"\b2\b|N1\.01"),
    ("put in", "insert into idea(id, at, name, mark) values('N9','2026-12-01T00:00Z','a line put in by hand','0123456789abcdef')", r"\bN9\b"),
    ("two, the first is named", "update way set first='something else'", r"\bN1\.01\b(?!.*N1\.02)"),
    ("all the lines", "delete from idea; delete from way; delete from try", r"\bN1\b"),
    ("all the lines and the order", "delete from idea; delete from way; delete from try; delete from line_order", r"\b[15]\b"),
]


@pytest.mark.parametrize(("sqls", "named"), [b[1:] for b in BREAKS], ids=[b[0] for b in BREAKS])
def test_planted_change_in_the_database_is_named_by_check(five: World, sqls: str, named: str) -> None:
    break_in(five.db, *sqls.split("; "))
    said = run(five.folder, "check")
    assert said.code == 1, said.text
    assert said.text.startswith("FAIL"), said.text
    assert re.search(named, said.text), said.text


def test_planted_field_moved_into_the_next_is_found(five: World) -> None:
    """The letters of the line stay the same, only the border of two fields moves."""
    break_in(five.db, "update try set receipt='plan 21.39', next='6test April' where id='1'")
    assert run(five.folder, "check").code == 1


def test_planted_line_replaced_round_the_triggers(five: World) -> None:
    with closing(sqlite3.connect(five.db)) as c:
        try:
            c.execute("insert or replace into idea(id, at, name, mark) select id, at, 'a name nobody gave it, replaced', mark from idea")
            c.commit()
        except sqlite3.DatabaseError:
            c.rollback()
    if rows(five.db, "select name from idea") != [(IDEA,)]:
        said = run(five.folder, "check")
        assert (said.code, said.text[:4]) == (1, "FAIL")
    else:
        assert run(five.folder, "check").code == 0


@pytest.mark.parametrize("sql", ["update seek set own='zebra' where id='N1.01'", "delete from seek where id='N1.02'", "update seek set around='zebra'"])
def test_planted_search_index_not_that_of_the_lines(five: World, sql: str) -> None:
    break_in(five.db, sql)
    said = run(five.folder, "check")
    assert (said.code, said.text[:4]) == (1, "FAIL")


def test_planted_search_index_words_wrong_behind_right_text(five: World) -> None:
    """The text of the index reads right and its words are those of another text: fts5's own integrity check."""
    with closing(sqlite3.connect(five.db)) as c:
        right = c.execute("select * from seek_content").fetchall()
        c.execute("update seek set own='zebra' where id='N1.01'")
        c.execute("delete from seek_content")
        c.executemany(f"insert into seek_content values({','.join('?' * len(right[0]))})", right)
        c.commit()
    said = run(five.folder, "check")
    assert (said.code, said.text[:4]) == (1, "FAIL")


def test_recount_marks_are_one_chain_over_all_tables(five: World) -> None:
    """ARCHITECTURE 6.3: each part as its length, a colon and its text."""
    assert tool() is not None
    fields = {"idea": ["name"], "way": ["side", "way", "first"], "try": ["status", "tried", "result", "receipt", "next"]}
    order = rows(five.db, "select n, table_name, id, mark from line_order order by n")
    assert [x[0] for x in order] == [1, 2, 3, 4, 5]
    before = ""
    for _, table, line, mark in order:
        names = ["id", *(["parent"] if table != "idea" else []), "at", *fields[table], "mark"]
        quoted = ", ".join(f'"{x}"' for x in names)
        ((*values, kept),) = rows(five.db, f"select {quoted} from \"{table}\" where cast(id as text)='{line}'")
        parts = [before, table, str(values[0]), *([] if table != "idea" else [""]), *map(str, values[1:])]
        before = hashlib.sha256("".join(f"{len(p)}:{p}" for p in parts).encode()).hexdigest()[:16]
        assert (mark, kept) == (before, before)


# ---------- C9: two writers ----------
def test_planted_two_programs_write_at_the_same_second(empty: World) -> None:
    jobs = [subprocess.Popen(command(empty.folder, "idea", f"a crowd that has to sell, number {n}"), stdout=subprocess.PIPE, text=True) for n in range(8)]
    ids = []
    for j in jobs:
        out, _ = j.communicate(timeout=60)
        assert j.returncode == 0
        ids.append(out.strip())
    assert sorted(ids) == [f"N{n}" for n in range(1, 9)]
    assert len(rows(empty.db, "select distinct name from idea")) == 8
    more = [subprocess.Popen(command(empty.folder, "way", "N1", "buy", f"buy it in way number {n}", "count it first"), stdout=subprocess.PIPE, text=True) for n in range(6)]
    assert sorted(j.communicate(timeout=60)[0].strip() for j in more) == [f"N1.0{n}" for n in range(1, 7)]
    assert run(empty.folder, "check").code == 0


# ---------- C10: another ledger ----------
def test_known_ledger_of_decisions_on_settings_only(tmp_path: Path) -> None:
    folder = place(tmp_path / "settings_decisions", decisions_spec(tmp_path / "d.db"))
    w = World(folder, tmp_path / "d.db")
    assert add(w, "decision", "speed", "find in one second", "open", "-") == "D1"
    assert add(w, "decision", "size", "twenty thousand lines", "replaced", "D1") == "D2"
    refused(run(folder, "decision", "size", "twenty thousand lines", "perhaps", "-"), "open, decided or replaced")
    assert [" ".join(x.split()) for x in run(folder, "find", "second").lines] == ["IDEAS: 1 found", "D1 open speed find in one second"]
    assert [" ".join(x.split()) for x in run(folder, "find", "twenty").lines] == ["IDEAS: 1 found", "D2 replaced size twenty thousand lines", "replaced by: D1"]
    assert run(folder).lines == ["D1  speed", "D2  size"]
    assert [x[:2] for x in run(folder, "open").lines] == ["D1"]
    assert run(folder, "show", "D2").lines[0] == "size"
    assert rows(w.db, 'select "replaced by" from decision order by id') == [("-",), ("D1",)]
    assert run(folder, "check").code == 0
    refused(run(folder, "idea", IDEA), "idea")


def test_known_ledger_with_no_state(tmp_path: Path) -> None:
    spec = decisions_spec(tmp_path / "f.db")
    spec["settings"][1]["value"] = ""
    w = World(place(tmp_path / "s", spec), tmp_path / "f.db")
    add(w, "decision", "speed", "find in one second", "open", "-")
    said = run(w.folder, "find", "second")
    assert said.lines[0] == "IDEAS: 1 found"
    assert said.lines[1].startswith("D1  ")
    assert run(w.folder, "check").code == 0


def test_planted_no_word_of_a_ledger_in_the_code() -> None:
    module = tool()
    assert module is not None
    text = Path(module.__file__).read_text()
    for word in ("NEVER TRIED", "WORKS", "LEAD", "LEARNINGS", "LESSONS", "ideas.db", "/Volumes", "/Users", "bounce", "receipt:", "environ"):
        assert word not in text, word


# ---------- C12, C13: the search ----------
ODD = ['"', "*", "AND", "OR", "NOT", "-", "--", "''", '"sellers', "sellers*", "sell-ers", "NEAR(sellers once)", "own:sellers", "^sellers", "(", ")", "+", "sellers AND", "{}", "%s", ";drop table idea", "-sellers", "--sellers", "\\", "é", "日本"]


@pytest.mark.parametrize("word", ODD, ids=[f"odd{n}" for n in range(len(ODD))])
def test_planted_odd_words_never_break_the_search(one: World, word: str) -> None:
    said = run(one.folder, "find", word)
    if said.code:
        refused(said)
    else:
        assert said.text.startswith("IDEAS: "), said.text
    if "sellers" in word:
        assert FOUND[0] in said.lines


def test_known_all_the_words_else_any(five: World) -> None:
    assert run(five.folder, "find", "sellers", "once").lines[0] == "IDEAS: 1 found"
    said = run(five.folder, "find", "sellers", "fall")
    assert said.lines[0] == "IDEAS: none has all the words; the nearest:"
    assert {x[:5] for x in said.lines[1:] if x.startswith("N1")} == {"N1.01", "N1.02"}
    assert run(five.folder, "find", "zebra").lines == ["IDEAS: none"]
    assert run(five.folder, "find", "the", "SELLER").lines[:2] == ["IDEAS: 1 found", run(five.folder, "find", "sellers").lines[1]]


def test_known_find_reads_the_lines_above_and_under(five: World) -> None:
    assert run(five.folder, "find", "closed").lines[0] == "IDEAS: 2 found"
    assert run(five.folder, "find", "april").lines[1][:5] == "N1.01"
    assert run(five.folder, "find", "21.396").lines[1][:5] == "N1.01"


def test_known_eight_ideas_at_most_and_own_words_first(empty: World) -> None:
    add(empty, "idea", IDEA)
    for n in range(10):
        add(empty, "way", "N1", "buy", f"buy the giraffe number {n}", "count it first")
    add(empty, "way", "N1", "buy", "buy the number of nothing", "count it first")
    add(empty, "try", "N1.11", "NO", "a giraffe over there", "1 trade", "plan 2", "no")
    said = run(empty.folder, "find", "giraffe")
    assert said.lines[0] == "IDEAS: 8 found"
    shown = [x[:5] for x in said.lines if re.match(r"N1\.\d\d  ", x)]
    assert len(shown) == 8
    assert "N1.11" not in shown


# ---------- C14: the sources ----------
MD = "before the first, quokka\n# One\nalpha wombat\n21.5 (Two) plan\nbeta wombat\nsecond line\n"
TSV = "id\trule\twhy\nL-1\tzebra rule\tone\nL-2\twombat rule\ttwo\n"


@pytest.fixture
def noted(tmp_path: Path) -> World:
    (tmp_path / "a.md").write_text(MD)
    (tmp_path / "b.tsv").write_text(TSV)
    return new_world(tmp_path, ((str(tmp_path / "a.md"), SPLIT), (str(tmp_path / "b.tsv"), ""), (str(tmp_path / "gone.md"), SPLIT)))


def note_titles(said: Said) -> list[str]:
    return [re.sub(r"^note \d+  ", "", x) for x in said.lines if re.match(r"note \d+  ", x)]


def test_known_notes_are_cut_by_their_pattern(noted: World) -> None:
    said = run(noted.folder, "find", "wombat")
    assert "NOTES: the 3 nearest" in said.lines
    assert sorted(note_titles(said)) == ["# One", "21.5 (Two) plan", "L-2"]
    assert note_titles(run(noted.folder, "find", "quokka")) == ["before the first, quokka"]
    assert note_titles(run(noted.folder, "find", "zebra")) == ["L-1"]


def test_known_note_is_shown_whole(noted: World) -> None:
    said = run(noted.folder, "find", "beta")
    (number,) = [x.split()[1] for x in said.lines if x.startswith("note ")]
    whole = run(noted.folder, "note", number)
    assert whole.code == 0
    assert whole.text.startswith(str(noted.db.parent / "a.md"))
    assert " ".join(whole.text.split()).endswith("21.5 (Two) plan beta wombat second line")
    none = run(noted.folder, "note", "9999")
    assert (none.code, none.lines) == (0, ["no such note"])


def test_planted_source_not_there_is_named(noted: World) -> None:
    said = run(noted.folder, "find", "wombat")
    assert said.code == 0
    assert [x for x in said.lines if "gone.md" in x] == [f"source not there: {noted.db.parent / 'gone.md'}"]
    (noted.db.parent / "b.tsv").unlink()
    later = run(noted.folder, "find", "wombat")
    assert f"source not there: {noted.db.parent / 'b.tsv'}" in later.lines
    assert sorted(note_titles(later)) == ["# One", "21.5 (Two) plan"]


def test_known_a_changed_source_is_read_again(noted: World) -> None:
    run(noted.folder, "find", "wombat")
    (noted.db.parent / "a.md").write_text("# Three\nokapi and a wombat\n")
    assert note_titles(run(noted.folder, "find", "okapi")) == ["# Three"]
    assert sorted(note_titles(run(noted.folder, "find", "wombat"))) == ["# Three", "L-2"]


def test_planted_an_unchanged_source_is_not_read_again(noted: World) -> None:
    """The letters change, the size and the time do not: the first reading still answers."""
    path = noted.db.parent / "a.md"
    run(noted.folder, "find", "wombat")
    was = path.stat()
    path.write_text(MD.replace("alpha", "gamma"))
    os.utime(path, ns=(was.st_atime_ns, was.st_mtime_ns))
    assert note_titles(run(noted.folder, "find", "alpha")) == ["# One"]
    os.utime(path, ns=(was.st_atime_ns, was.st_mtime_ns + 5_000_000_000))
    assert note_titles(run(noted.folder, "find", "gamma")) == ["# One"]


def test_known_five_notes_at_most_and_sources_never_written(tmp_path: Path) -> None:
    path = tmp_path / "m.md"
    path.write_text("".join(f"# head {n}\nwombat {n}\n" for n in range(9)))
    w = new_world(tmp_path, ((str(path), SPLIT),))
    was = (path.read_bytes(), path.stat().st_mtime_ns)
    said = run(w.folder, "find", "wombat")
    assert "NOTES: the 5 nearest" in said.lines
    assert len(note_titles(said)) == 5
    assert (path.read_bytes(), path.stat().st_mtime_ns) == was


def test_known_notes_stand_after_the_ideas(noted: World) -> None:
    add(noted, "idea", IDEA)
    add(noted, "way", "N1", "buy", "buy the wombat at once", "count it first")
    lines = run(noted.folder, "find", "wombat").lines
    assert lines[0] == "IDEAS: 1 found"
    assert lines.index("NOTES: the 3 nearest") > lines.index("N1.01  NEVER TRIED tried 0x  buy   buy the wombat at once")
    assert run(noted.folder, "check").code == 0


# ---------- C15: an empty ledger; C18: no path from the environment ----------
def test_known_empty_ledger_shows_nothing(empty: World) -> None:
    said = run(empty.folder, "find", "sellers")
    assert said.code == 0
    assert "empty" in said.text
    assert "NOTES" not in said.text
    assert not re.search(r"^(note )?N?\d", said.text, re.M)
    for verb in ((), ("open",)):
        assert run(empty.folder, *verb) == Said(0, "")
    no_ledger(empty)
    assert not empty.db.exists()


def no_ledger(w: World) -> None:
    """Ruling 5, decision 1: check on a ledger that is not there fails, names the path and makes no file."""
    was = sorted(w.db.parent.iterdir())
    check = run(w.folder, "check")
    assert (check.code, check.lines) == (1, [f"FAIL  no ledger at {w.db}"])
    assert sorted(w.db.parent.iterdir()) == was


def test_planted_a_ledger_taken_away_whole_fails_check(five: World) -> None:
    """Ruling 5: the database file of a ledger with lines is gone, or comes back with no table in it."""
    assert run(five.folder, "check").code == 0
    five.db.rename(five.db.with_name("taken_away"))
    no_ledger(five)
    assert not five.db.exists()
    with closing(sqlite3.connect(five.db)) as c:  # a real database, every table of it dropped
        c.execute("create table zoo(a)")
        c.execute("drop table zoo")
        c.commit()
    assert five.db.stat().st_size > 0
    no_ledger(five)
    five.db.unlink()
    five.db.with_name("taken_away").rename(five.db)
    assert run(five.folder, "check").text.startswith("PASS")


def test_planted_no_variable_of_the_environment_moves_it(one: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    other = tmp_path / "other.db"
    for name in ("IDEAS_DB", "LEDGER_DB", "DB_PATH", "DB", "SETTINGS"):
        monkeypatch.setenv(name, str(other))
    assert add(one, "idea", "another crowd that has to sell") == "N2"
    assert run(one.folder, "find", "sellers").lines == ["IDEAS: 1 found", *FOUND]
    assert not other.exists()


# ---------- C16: load ----------
def file_of(path: Path, lines: list[dict[str, Any]]) -> str:
    names = list(lines[0])
    pq.write_table(pa.Table.from_pylist(lines, schema=pa.schema([(x, TEXT) for x in names])), path)
    return str(path)


OLD = [
    {"id": "F2", "at": "2026-01-02T10:00Z", "name": "the second crowd that must sell"},
    {"id": "F1", "at": "2026-01-03T10:00Z", "name": "short name"},
    {"id": "N5", "at": "2026-01-01T10:00Z", "name": "the fifth crowd that must sell"},
]


def test_known_load_keeps_id_and_time_and_names_a_bad_line(empty: World, tmp_path: Path) -> None:
    said = run(empty.folder, "load", "idea", file_of(tmp_path / "i.parquet", OLD))
    assert said.code == 0
    assert said.lines[-1] == "loaded 3"
    assert len(said.lines) == 2
    assert said.lines[0].startswith("idea F1: ")
    assert "say who trades" in said.lines[0]
    assert sorted(rows(empty.db, "select id, at, name from idea")) == sorted(tuple(x.values()) for x in OLD)
    assert [x for x in run(empty.folder).lines if not x.startswith(" ")] == ["N5  the fifth crowd that must sell", "F2  the second crowd that must sell", "F1  short name"]
    assert add(empty, "idea", "a new crowd, and it is forced") == "N6"
    ways = [{"id": "F2.07", "parent": "F2", "at": "2026-01-04T10:00Z", "side": "sell", "way": "sell before the crowd", "first": "count the crowd"}]
    assert run(empty.folder, "load", "way", file_of(tmp_path / "w.parquet", ways)).lines == ["loaded 1"]
    assert add(empty, "way", "F2", "buy", "buy after the crowd", "count the crowd") == "F2.08"
    tries = [{"parent": "F2.07", "at": f"2026-01-0{n}T10:00Z", "status": s, "tried": "14 coins, 116 days", "result": "1 %", "receipt": "plan 2", "next": "April"} for n, s in ((5, "LEAD"), (6, "WORKS"))]
    assert run(empty.folder, "load", "try", file_of(tmp_path / "t.parquet", tries)).lines == ["loaded 2"]
    assert run(empty.folder, "find", "before").lines[1] == "F2.07  WORKS       tried 2x  sell  sell before the crowd"
    assert run(empty.folder, "check").code == 0


def test_planted_load_names_a_line_without_its_parent(empty: World, tmp_path: Path) -> None:
    ways = [{"id": "F9.01", "parent": "F9", "at": "2026-01-04T10:00Z", "side": "sell", "way": "sell before the crowd", "first": "count the crowd"}]
    said = run(empty.folder, "load", "way", file_of(tmp_path / "w.parquet", ways))
    assert said.lines[0].startswith("way F9.01: ")
    assert said.lines[-1] == "loaded 1"


LOADS = {
    "id twice": [OLD[0], OLD[0] | {"name": "the other crowd that must sell"}],
    "id missing": [OLD[0], OLD[1] | {"id": None}],
    "column missing": [{"id": "F2", "at": "2026-01-02T10:00Z"}],
    "time missing": [{"id": "F2", "name": "the second crowd that must sell"}],
    "id column missing": [{"at": "2026-01-02T10:00Z", "name": "the second crowd that must sell"}],
}


@pytest.mark.parametrize("kind", LOADS)
def test_planted_load_is_refused_whole(empty: World, tmp_path: Path, kind: str) -> None:
    refused(run(empty.folder, "load", "idea", file_of(tmp_path / "i.parquet", LOADS[kind])))
    assert "N1" not in run(empty.folder).text + run(empty.folder, "check").text
    assert run(empty.folder).lines == []
    assert add(empty, "idea", IDEA) == "N1"


def test_planted_load_only_into_an_empty_table(one: World, tmp_path: Path) -> None:
    before = dump(one)
    refused(run(one.folder, "load", "idea", file_of(tmp_path / "i.parquet", OLD)))
    refused(run(one.folder, "load", "plan", file_of(tmp_path / "i.parquet", OLD)), "plan")
    refused(run(one.folder, "load", "idea", str(tmp_path / "not_there.parquet")))
    assert dump(one) == before


# ---------- C17: the list, show and open, and a plain model of all of it ----------
def test_known_list_show_open_speak_as_ideas_py(five: World) -> None:
    second = ["N1.02  NEVER TRIED tried 0x  sell  sell the first fall of all", "        next: look at volume"]
    first = ["N1.01  NO          tried 2x  buy   buy once the sellers are out", "        result: -0.1 % on 90 trades", "        receipt: plan 21.1", "        next: nothing left"]
    assert run(five.folder).lines == [f"N1  {IDEA}", "     2 ways: 1 NO, 1 NEVER TRIED"]
    assert run(five.folder, "show", "N1").lines == [IDEA, *first, *second]
    assert run(five.folder, "open").lines == second
    said = run(five.folder, "show", "N1.01").lines
    assert said[:5] == [IDEA, *first]
    assert [re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\dZ", "AT", x) for x in said[5:]] == [
        "   try 1  AT  LEAD  tried: 14 coins, 116 days  result: 160 trades, 0.5 %  receipt: plan 21.396  next: test April",
        "   try 2  AT  NO  tried: bought 60 s later, 14 coins  result: -0.1 % on 90 trades  receipt: plan 21.1  next: nothing left",
    ]


def test_known_a_next_of_a_dash_is_left_out(one: World) -> None:
    spec = ideas_spec(one.db)
    spec["columns"][-1]["least_letters"] = 0
    place(one.folder, spec)
    for left in ("-", ""):
        add(one, "try", "N1.01", "NO", "14 coins, 116 days", "1 %", "plan 21", left)
        assert run(one.folder, "show", "N1").lines[-1] == "        receipt: plan 21"


def test_known_the_same_words_print_the_same_lines(five: World) -> None:
    for words in ((), ("find", "sellers", "fall"), ("show", "N1"), ("open",)):
        assert run(five.folder, *words) == run(five.folder, *words)


STATES = ("WORKS", "LEAD", "NO", "NEVER TRIED")


class Model:
    """A plain ledger of ideas in memory, its lines printed as ideas.py prints them."""

    def __init__(self) -> None:
        self.ideas: dict[str, str] = {}
        self.ways: dict[str, tuple[str, str, str, str]] = {}
        self.tries: dict[str, list[tuple[str, ...]]] = {}

    def add(self, table: str, f: tuple[str, ...]) -> str:
        """The new id, "written", or "" for a refusal."""
        if table == "idea":
            if len(f[0]) < 20 or f[0].lower() in [x.lower() for x in self.ideas.values()]:
                return ""
            new = f"N{len(self.ideas) + 1}"
            self.ideas[new] = f[0]
            return new
        if table == "way":
            mates = [x[2].lower() for x in self.ways.values() if x[0] == f[0]]
            if f[0] not in self.ideas or f[1] not in ("buy", "sell", "both") or min(len(f[2]), len(f[3])) < 10 or f[2].lower() in mates:
                return ""
            new = f"{f[0]}.{len(mates) + 1:02d}"
            self.ways[new] = (f[0], f[1], f[2], f[3])
            return new
        good = f[0] in self.ways and f[1] in STATES[:3] and len(f[2]) >= 10 and re.search(r"\d", f[3]) and len(f[4]) >= 5 and len(f[5]) >= 2
        if good:
            self.tries.setdefault(f[0], []).append(f[1:])
        return "written" if good else ""

    def state(self, way: str) -> str:
        return self.tries[way][-1][0] if way in self.tries else "NEVER TRIED"

    def shown(self, way: str) -> list[str]:
        _, side, text, first = self.ways[way]
        t = self.tries.get(way, [])
        out = [f"{way}  {self.state(way):<11} tried {len(t)}x  {side:<4}  {text}"]
        out += [f"        result: {t[-1][2]}", f"        receipt: {t[-1][3]}"] if t else []
        return out + [f"        next: {t[-1][4] if t else first}"]

    def listed(self) -> list[str]:
        out = []
        for i in sorted(self.ideas):
            k = [self.state(w) for w in self.ways if w.startswith(i + ".")]
            out += [f"{i}  {self.ideas[i]}", f"     {len(k)} ways: " + ", ".join(f"{k.count(s)} {s}" for s in STATES if s in k)]
        return out

    def opened(self) -> list[str]:
        pairs = sorted((self.state(w), w) for w in self.ways)
        return [x for s, w in pairs if s in ("LEAD", "NEVER TRIED") for x in self.shown(w)]


def plain(lines: list[str]) -> list[str]:
    return [re.sub(r"[\n\t]", " ", x).rstrip() for x in lines]


LETTERS = st.text(alphabet="abcAB 19é\n\t'\"*-", max_size=12)
FIELD = st.builds(lambda a, b: a + b, st.sampled_from(["forced selling by the holders ", "wait 5 hours ", ""]), LETTERS)
WAYS_ID = st.sampled_from(["N1.01", "N1.02", "N2.01", "N7.01"])
LINE = st.one_of(
    st.tuples(st.just("idea"), FIELD),
    st.tuples(st.just("way"), st.sampled_from(["N1", "N2", "N8"]), st.sampled_from(["buy", "sell", "both", "hold"]), FIELD, FIELD),
    st.tuples(st.just("try"), WAYS_ID, st.sampled_from([*STATES[:3], "MAYBE"]), FIELD, FIELD, FIELD, FIELD),
)
SLOW = settings(max_examples=25, deadline=None, suppress_health_check=list(HealthCheck))


@SLOW
@given(st.lists(LINE, max_size=7))
def test_property_random_lines_beside_a_plain_model(tmp_path_factory: pytest.TempPathFactory, lines: list[tuple[str, ...]]) -> None:
    w, model = new_world(tmp_path_factory.mktemp("model")), Model()
    start = [("idea", IDEA), ("way", "N1", *WAY)]
    for words in [*start, *lines]:
        expected, said = model.add(words[0], words[1:]), run(w.folder, *words)
        if expected:
            assert (said.code, said.text.strip()) == (0, expected)
        else:
            refused(said)
    assert run(w.folder).lines == plain(model.listed())
    assert run(w.folder, "open").lines == plain(model.opened())
    for i in model.ideas:
        under = [x for k in sorted(model.ways) if k.startswith(i + ".") for x in model.shown(k)]
        assert run(w.folder, "show", i).lines == plain([model.ideas[i], *under])
    check = run(w.folder, "check")
    assert (check.code, check.text[:4]) == (0, "PASS")
    total = len(model.ideas) + len(model.ways) + sum(map(len, model.tries.values()))
    assert re.search(rf"\b{total}\b", check.text), check.text


@settings(max_examples=60, deadline=None, suppress_health_check=list(HealthCheck))
@given(words=st.lists(st.text(alphabet=st.characters(exclude_categories=["Cs"], exclude_characters="\x00"), max_size=12), min_size=1, max_size=3))
def test_property_any_words_never_break_the_search(one: World, words: list[str]) -> None:
    said = run(one.folder, "find", *words)
    if said.code:
        assert said.code == 1
        assert said.text.startswith("REFUSED: ")
    else:
        assert said.text.startswith("IDEAS: ")


# ---------- C11: speed ----------
@pytest.fixture(scope="module")
def big(tmp_path_factory: pytest.TempPathFactory) -> World:
    """20,000 lines (1,000 ideas, 4,000 ways, 15,000 tries) and 5 MB of one source, made by the command alone."""
    root, rng = tmp_path_factory.mktemp("big"), random.Random(7)
    vocabulary = [f"{a}{b}{c}" for a in "bdfgklmnpr" for b in "aeiou" for c in ("lon", "mir", "tas", "ved", "zub", "kor", "pim", "gat")]

    def some(n: int) -> str:
        return " ".join(rng.choices(vocabulary, k=n))

    source = root / "big.md"
    with source.open("w") as f:
        size = 0
        while size < 5_000_000:
            size += f.write((f"# part {size} {some(3)}\n" if rng.random() < 0.05 else some(15) + "\n"))
    w = new_world(root, ((str(source), SPLIT),))
    at = "2026-01-01T00:00Z"
    ideas = [{"id": f"N{n}", "at": at, "name": f"crowd {n} {some(5)}"} for n in range(1, 1001)]
    ways = [{"id": f"N{n}.0{k}", "parent": f"N{n}", "at": at, "side": "buy", "way": f"way {k} {some(6)}", "first": some(4)} for n in range(1, 1001) for k in range(1, 5)]
    tries = [{"parent": ways[n % 4000]["id"], "at": at, "status": "NO", "tried": some(8), "result": f"{n} trades", "receipt": f"plan {n}", "next": some(3)} for n in range(15000)]
    for table, lines in (("idea", ideas), ("way", ways), ("try", tries)):
        said = child(w.folder, "load", table, file_of(root / f"{table}.parquet", lines))
        assert (said.code, said.lines) == (0, [f"loaded {len(lines)}"])
    assert child(w.folder, "find", "balon", "demir").code == 0
    return w


def seconds(w: World, *words: str) -> float:
    start = time.perf_counter()
    said = child(w.folder, *words)
    took = time.perf_counter() - start
    assert said.code == 0, said.text
    return took


def test_speed_find_on_20000_lines_in_one_second(big: World) -> None:
    assert min(seconds(big, "find", "balon", "demir") for _ in range(3)) < 1.0


def test_speed_find_after_a_source_changed_in_three_seconds(big: World) -> None:
    took = []
    for n in range(2):
        with (big.db.parent / "big.md").open("a") as f:
            f.write(f"# added {n}\nplatypus{n} here\n")
        took.append(seconds(big, "find", f"platypus{n}"))
    assert min(took) < 3.0


def test_speed_add_in_half_a_second(big: World) -> None:
    assert min(seconds(big, "try", "N7.01", "NO", "14 coins, 116 days", f"{n} trades", "plan 21", "nothing") for n in range(3)) < 0.5


def test_known_check_passes_on_20000_lines(big: World) -> None:
    said = child(big.folder, "check")
    assert (said.code, said.text[:4]) == (0, "PASS")
    assert re.search(r"\b20[,]?0\d\d\b", said.text), said.text


# ---------- the real sources, read where they live ----------
REAL = {"${HOME_DIR}/dev/AI_Trading_Team/lessons/LESSONS.tsv": "", "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/LEARNINGS.md": SPLIT}


def words_of(path: str) -> dict[str, list[str]]:
    """Each plain word of the file, with the lines it stands in."""
    out: dict[str, list[str]] = {}
    with Path(path).open(errors="replace") as f:
        for text in f.read().splitlines():
            for x in re.findall(r"[^\W_]+", text.lower()):
                out.setdefault(x, []).append(text)
    return out


@pytest.mark.parametrize("path", REAL, ids=["lessons", "learnings"])
def test_real_rare_words_of_a_line_find_its_note(tmp_path: Path, path: str) -> None:
    """A recount by other code: the four rarest words of a line of the file find a note that holds all four."""
    assert tool() is not None
    book = words_of(path)
    lines = list(dict.fromkeys(x for where in book.values() for x in where))
    long = [x for x in lines if len(set(re.findall(r"\b[a-z]{7,}\b", x))) >= 6]
    assert len(long) >= 3
    w = new_world(tmp_path, ((path, REAL[path]),))
    add(w, "idea", IDEA)
    for line in (long[len(long) // 4], long[len(long) // 2], long[3 * len(long) // 4]):
        four = sorted(set(re.findall(r"\b[a-z]{7,}\b", line)), key=lambda x: (len(book[x]), x))[:4]
        said = run(w.folder, "find", *four)
        numbers = [x.split()[1] for x in said.lines if re.match(r"note \d+  ", x)]
        assert f"NOTES: the {len(numbers)} nearest" in said.lines
        assert 1 <= len(numbers) <= 5
        wholes = [run(w.folder, "note", n).text for n in numbers]
        assert all(x.startswith(path) for x in wholes)
        assert any(set(four) <= set(re.findall(r"[^\W_]+", x.lower())) for x in wholes), four
    assert run(w.folder, "check").code == 0


def test_real_both_sources_are_searched_and_a_blind_ledger_sees_none(tmp_path: Path) -> None:
    seeing, blind = new_world(tmp_path / "a", tuple(REAL.items())), new_world(tmp_path / "b")
    assert "NOTES: the 5 nearest" in run(seeing.folder, "find", "minute", "price", "test").lines
    assert "NOTES" not in run(blind.folder, "find", "minute", "price", "test").text
