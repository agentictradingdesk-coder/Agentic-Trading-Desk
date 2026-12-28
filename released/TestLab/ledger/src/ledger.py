"""ledger V0.1: writes into and searches any ledger of the lab. A ledger is a settings folder; a line is never changed.

ledger.py --settings DIR [find WORDS | show ID | open | note N | top TABLE COLUMN WORD BY | TABLE FIELDS... |
load TABLE FILE | check]. No words: the list. What each verb means is in ARCHITECTURE section 6; the layers below are
in its order: settings, store, meaning, verbs, entry.
"""

import hashlib
import re
import sqlite3
import sys
import time
from collections.abc import Callable, Iterable
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, NamedTuple

import pyarrow.parquet as pq

VERBS = ("find", "show", "open", "note", "top", "load", "check")
OWN_TABLES = {"line_order", "seek", "seek_data", "seek_idx", "seek_content", "seek_docsize", "seek_config"}
OWN_COLUMNS = {"id", "parent", "at", "mark", "n", "rowid", "oid", "_rowid_"}
FILES: dict[str, dict[str, type]] = {
    "settings": {"key": str, "value": str},
    "tables": {"table": str, "parent": str, "id_form": str},
    "columns": {
        "table": str,
        "column": str,
        "order": int,
        "choices": str,
        "least_letters": int,
        "needs_digit": bool,
        "unique": bool,
        "refusal": str,
    },
    "sources": {"path": str, "split": str},
    "same": {"group": int, "word": str},
}
KEYS = ("DB_PATH", "STATE_COLUMN", "STATE_NONE", "OPEN")
SMALL_WORDS = set("the a of and in to is we what was".split())
IDEAS_AT_MOST, NOTES_AT_MOST, TOP_AT_MOST = 8, 5, 40
TITLE_CUT, FIELD_CUT = 100, 230
WAIT_SECONDS = 20
INDENT = " " * 8

Row = dict[str, str]


class Refused(Exception):
    """What the tool will not do, in words, and its exit code."""

    def __init__(self, words: str, code: int = 1) -> None:
        super().__init__(words)
        self.code = code


class Column(NamedTuple):
    name: str
    choices: tuple[str, ...]
    least_letters: int
    needs_digit: bool
    unique: bool
    refusal: str


class Form(NamedTuple):
    """An id form: what stands before its number, how the number is written, what stands after it."""

    head: str
    digits: str
    tail: str


class Table(NamedTuple):
    name: str
    parent: str
    form: Form | None
    columns: tuple[Column, ...]

    @property
    def names(self) -> list[str]:
        """The columns of the table in the database."""
        return ["id", *(["parent"] if self.parent else []), "at", *(k.name for k in self.columns), "mark"]


class Settings(NamedTuple):
    db: Path
    tables: dict[str, Table]
    state_table: str
    state_column: str
    state_none: str
    open_states: tuple[str, ...]
    found: tuple[str, ...]
    sources: dict[str, str]
    same: dict[str, list[str]]

    @property
    def notes(self) -> Path:
        return Path(f"{self.db}.notes")

    @property
    def states(self) -> list[str]:
        """The states a line can have, in the order they are counted."""
        table = self.tables.get(self.state_table)
        choices = [x for k in table.columns if k.name == self.state_column for x in k.choices] if table else []
        return [*choices, self.state_none]

    def children(self, table: Table) -> list[Table]:
        return [t for t in self.tables.values() if t.parent == table.name]


# ---------- L1: the settings ----------
def parts(text: str) -> tuple[str, ...]:
    return tuple(x.strip() for x in text.split(",") if x.strip())


def read_settings_file(folder: Path, name: str) -> list[dict[str, Any]]:
    path, columns = folder / f"{name}.parquet", FILES[name]
    if not path.is_file():
        raise Refused(f"no settings file {path}")
    try:
        with pq.ParquetFile(path) as file:
            there = file.schema_arrow.names
            odd = [x for x in columns if x not in there] + [x for x in there if x not in columns]
            if odd:
                raise Refused(f"{path}: column missing or unknown: {', '.join(odd)}")
            rows = file.read(columns=list(columns)).to_pylist()
    except (OSError, ValueError) as error:
        raise Refused(f"{path} cannot be read: {error}") from error
    for row in rows:
        for column, kind in columns.items():
            if type(row[column]) is not kind:
                raise Refused(f"{path}: column {column} holds {row[column]!r}, not a {kind.__name__}")
    return rows


def read_form(table: str, parent: str, text: str) -> Form | None:
    if not text:
        return None
    number = re.fullmatch(r"([^{}]*(?:\{parent\}[^{}]*)*)\{n(?::(0[0-9]+d))?\}((?:[^{}]|\{parent\})*)", text)
    if not number or ("{parent}" in text and not parent):
        raise Refused(f"tables.parquet: id_form {text} of {table} is not a form")
    return Form(number[1], number[2] or "d", number[3])


def read_columns(rows: list[dict[str, Any]], tables: list[str]) -> dict[str, tuple[Column, ...]]:
    out: dict[str, list[Column]] = {t: [] for t in tables}
    for r in sorted(rows, key=lambda x: x["order"]):
        table, name = r["table"], r["column"]
        if table not in out:
            raise Refused(f"columns.parquet: no table {table}")
        if not name or name.lower() in OWN_COLUMNS | {k.name.lower() for k in out[table]}:
            raise Refused(f"columns.parquet: {table} cannot have a column {name!r}: it is taken")
        out[table].append(Column(name, parts(r["choices"]), r["least_letters"], r["needs_digit"], r["unique"], r["refusal"]))
    bare = [t for t in tables if not out[t]]
    if bare:
        raise Refused(f"columns.parquet: no column of {', '.join(bare)}")
    return {t: tuple(k) for t, k in out.items()}


def read_tables(rows: list[dict[str, Any]], column_rows: list[dict[str, Any]]) -> dict[str, Table]:
    names = [r["table"] for r in rows]
    if not names:
        raise Refused("tables.parquet has no table")
    for n, name in enumerate(names):
        low = name.lower()
        taken = low in OWN_TABLES or low in VERBS or low.startswith("sqlite_") or low in [x.lower() for x in names[:n]]
        if not name or taken:
            raise Refused(f"tables.parquet: a table cannot be called {name!r}: it is taken")
    parent = {r["table"]: r["parent"] for r in rows}
    for name in names:
        seen = [name]
        while parent[seen[-1]]:
            above = parent[seen[-1]]
            if above not in parent:
                raise Refused(f"tables.parquet: no table {above}, the parent of {seen[-1]}")
            if above in seen:
                raise Refused(f"tables.parquet: {name} is its own parent, by way of {seen[-1]}")
            seen.append(above)
    columns = read_columns(column_rows, names)
    return {r["table"]: Table(r["table"], r["parent"], read_form(r["table"], r["parent"], r["id_form"]), columns[r["table"]]) for r in rows}


def read_keys(rows: list[dict[str, Any]]) -> dict[str, str]:
    keys = [r["key"] for r in rows]
    missing = [k for k in KEYS if k not in keys]
    odd = [k for n, k in enumerate(keys) if k not in KEYS or k in keys[:n]]
    if missing or odd:
        raise Refused(f"settings.parquet: key missing, unknown or there twice: {', '.join(missing + odd)}")
    return {r["key"]: r["value"] for r in rows}


def depth(tables: dict[str, Table], table: Table) -> int:
    return 1 + depth(tables, tables[table.parent]) if table.parent else 0


def found_tables(tables: dict[str, Table], state_table: str) -> tuple[str, ...]:
    """The tables whose lines find prints: the parent of the state's table, else the deepest."""
    above = tables[state_table].parent if state_table else ""
    if above:
        return (above,)
    deepest = max(depth(tables, t) for t in tables.values())
    return tuple(n for n, t in tables.items() if depth(tables, t) == deepest)


def read_settings(folder: Path) -> Settings:
    files = {name: read_settings_file(folder, name) for name in FILES}
    keys = read_keys(files["settings"])
    tables = read_tables(files["tables"], files["columns"])
    db = Path(keys["DB_PATH"])
    if not db.is_absolute() or not db.parent.is_dir():
        raise Refused(f"settings.parquet: DB_PATH {db} is not a whole path in a folder that is there")
    states = {f"{t.name}.{k.name}": (t.name, k) for t in tables.values() for k in t.columns}
    state = keys["STATE_COLUMN"]
    if state and state not in states:
        raise Refused(f"settings.parquet: STATE_COLUMN {state} is not a column")
    table, column = states[state] if state else ("", None)
    open_states = parts(keys["OPEN"])
    if column and column.choices:
        odd = [x for x in open_states if x not in (*column.choices, keys["STATE_NONE"])]
        if odd:
            raise Refused(f"settings.parquet: OPEN holds {', '.join(odd)}, no state of {state}")
    for r in files["sources"]:
        try:
            re.compile(r["split"])
        except re.error as error:
            raise Refused(f"sources.parquet: split {r['split']} is not a pattern: {error}") from error
    groups: dict[int, list[str]] = {}
    for r in files["same"]:
        groups.setdefault(r["group"], []).append(r["word"].lower())
    same: dict[str, list[str]] = {}
    for words in groups.values():
        for word in words:
            same.setdefault(word, sorted(words))
    sources = {r["path"]: r["split"] for r in files["sources"]}
    found = found_tables(tables, table)
    return Settings(db, tables, table, column.name if column else "", keys["STATE_NONE"], open_states, found, sources, same)


# ---------- L2: the store ----------
def quoted(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def connect(path: Path, mode: str) -> sqlite3.Connection:
    """mode rw: a file that is there; rwc: made when it is not. Nothing is kept before a commit of its own."""
    return sqlite3.connect(f"{path.as_uri()}?mode={mode}", uri=True, timeout=WAIT_SECONDS, isolation_level=None)


def has_tables(c: sqlite3.Connection, s: Settings) -> bool:
    """Whether the ledger's tables are made; refuses a database that is another's."""
    there = {x[0] for x in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite\\_%' escape '\\'")}
    if not there:
        return False
    odd = sorted(there ^ (OWN_TABLES | set(s.tables)))
    for t in s.tables.values():
        if [x[0] for x in c.execute("select name from pragma_table_info(?)", (t.name,))] != t.names:
            odd.append(t.name)
    if odd:
        raise Refused(f"the database {s.db} is not that of the settings: {', '.join(dict.fromkeys(odd))}")
    return True


def make(c: sqlite3.Connection, s: Settings) -> None:
    if has_tables(c, s):
        return
    c.execute("create table line_order(n integer primary key autoincrement, table_name text, id text, mark text)")
    c.execute("create index line_order_id on line_order(table_name, id)")
    c.execute("create virtual table seek using fts5(id unindexed, table_name unindexed, own, around, tokenize='porter unicode61')")
    for t in s.tables.values():
        columns = ", ".join(f"{quoted(x)} text{' primary key' if x == 'id' else ''}" for x in t.names)
        c.execute(f"create table {quoted(t.name)}({columns})")
        if t.parent:
            c.execute(f"create index {quoted(t.name + ' by parent')} on {quoted(t.name)}(parent)")
    for name in ("line_order", *s.tables):
        for what in ("update", "delete"):
            c.execute(
                f"create trigger {quoted(name + ' ' + what)} before {what} on {quoted(name)} "
                "begin select raise(abort, 'an old line is never changed'); end"
            )


def rows_of(c: sqlite3.Connection, t: Table, column: str = "", value: str = "") -> list[Row]:
    """The lines of a table in the order they were written; with a column, those that hold the value."""
    sql = f"select {', '.join(map(quoted, t.names))} from {quoted(t.name)}"
    where = f" where {quoted(column)}=?" if column else ""
    found = c.execute(sql + where + " order by rowid", (value,) if column else ())
    return [dict(zip(t.names, x, strict=True)) for x in found]


def row_of(c: sqlite3.Connection, t: Table, line: str) -> Row | None:
    return next(iter(rows_of(c, t, "id", line)), None)


def order_number(c: sqlite3.Connection, t: Table, line: str) -> int:
    got = c.execute("select n from line_order where table_name=? and id=?", (t.name, line)).fetchone()
    return got[0] if got else 0


def last_mark(c: sqlite3.Connection) -> str:
    got = c.execute("select mark from line_order order by n desc limit 1").fetchone()
    return got[0] if got else ""


def insert(c: sqlite3.Connection, t: Table, row: Row, before: str) -> str:
    """Write one line and its place in the order; its mark."""
    mark = mark_of(before, t, row)
    values = [*(row[x] for x in t.names[:-1]), mark]
    c.execute(f"insert into {quoted(t.name)} values({','.join('?' * len(values))})", values)
    c.execute("insert into line_order(table_name, id, mark) values(?, ?, ?)", (t.name, row["id"], mark))
    return mark


def put_seek(c: sqlite3.Connection, s: Settings, t: Table, row: Row) -> None:
    """The search row of a found line made anew; its number is the line's number in the order."""
    n = order_number(c, t, row["id"])
    c.execute("delete from seek where rowid=?", (n,))
    c.execute("insert into seek(rowid, id, table_name, own, around) values(?, ?, ?, ?, ?)", (n, row["id"], t.name, *search_text(c, s, t, row)))


# ---------- L2: the notes ----------
def cut_notes(text: str, split: str) -> list[tuple[str, str]]:
    """(title, whole text) of each note of a source."""
    lines = text.splitlines()
    if not split:
        return [(x.split("\t")[0], x) for x in lines[1:] if x.strip()]
    blocks: list[list[str]] = []
    for x in lines:
        if not blocks or re.match(split, x):
            blocks.append([])
        blocks[-1].append(x)
    return [(b[0], "\n".join(b)) for b in blocks]


def read_sources(c: sqlite3.Connection, sources: dict[str, str]) -> list[str]:
    """Bring the notes up to the files, reading only those that changed; the paths that cannot be read."""
    c.execute("create table if not exists sources(path text primary key, stamp text)")
    c.execute("create virtual table if not exists notes using fts5(path unindexed, title, body, tokenize='porter unicode61')")
    had = dict(c.execute("select path, stamp from sources"))
    stamps: dict[str, str] = {}
    fresh: dict[str, list[tuple[str, str]]] = {}
    gone = []
    for path, split in sources.items():
        try:
            stat = Path(path).stat()
            stamp = f"{stat.st_size} {stat.st_mtime_ns} {split}"
            if had.get(path) != stamp:
                fresh[path] = cut_notes(Path(path).read_text(encoding="utf-8", errors="replace"), split)
            stamps[path] = stamp
        except OSError:
            gone.append(path)
    stale = [p for p in had if had[p] != stamps.get(p)]
    if stale or fresh:
        c.execute("begin immediate")
        for path in dict.fromkeys([*stale, *fresh]):
            c.execute("delete from notes where path=?", (path,))
            c.execute("delete from sources where path=?", (path,))
        for path, notes in fresh.items():
            c.executemany("insert into notes(path, title, body) values(?, ?, ?)", [(path, *x) for x in notes])
            c.execute("insert into sources values(?, ?)", (path, stamps[path]))
        c.execute("commit")
    return gone


def in_notes(s: Settings, mode: str, job: Callable[[sqlite3.Connection], list[str]]) -> list[str]:
    """Run a job on the notes index; a damaged one is refused by its path."""
    try:
        with closing(connect(s.notes, mode)) as c:
            return job(c)
    except sqlite3.DatabaseError as error:
        if is_busy(error):
            raise
        raise Refused(f"the notes index cannot be read; delete it, find makes it again: {s.notes}") from error


# ---------- L3: the meanings ----------
def mark_of(before: str, t: Table, row: Row) -> str:
    values = [before, t.name, row["id"], row.get("parent", ""), row["at"], *(row[k.name] for k in t.columns)]
    return hashlib.sha256("".join(f"{len(str(x))}:{x}" for x in values).encode()).hexdigest()[:16]


def next_id(c: sqlite3.Connection, t: Table, parent: str) -> str:
    if not t.form:
        return str(c.execute(f"select count(*) from {quoted(t.name)}").fetchone()[0] + 1)
    head, tail = (x.replace("{parent}", parent) for x in (t.form.head, t.form.tail))
    of_parent = "{parent}" in t.form.head + t.form.tail
    where = " where parent=?" if of_parent else ""
    ids = c.execute(f"select id from {quoted(t.name)}{where}", (parent,) if of_parent else ())
    numbers = [re.fullmatch(f"{re.escape(head)}([0-9]+){re.escape(tail)}", x[0]) for x in ids]
    return f"{head}{1 + max((int(x[1]) for x in numbers if x), default=0):{t.form.digits}}{tail}"


def broken_rule(t: Table, row: Row, taken: dict[str, set[str]]) -> str:
    """The refusal of the first field that breaks its rule, or nothing; taken = what the unique columns hold already."""
    for k in t.columns:
        x = row[k.name]
        good = (
            (not k.choices or x in k.choices)
            and len(x) >= k.least_letters
            and (not k.needs_digit or re.search(r"\d", x))
            and (not k.unique or x.lower() not in taken.get(k.name, set()))
        )
        if not good:
            return k.refusal or f"{t.name} {k.name}: the field breaks its rule"
    return ""


def above(c: sqlite3.Connection, s: Settings, t: Table, row: Row) -> list[tuple[Table, Row]]:
    """The lines above a line, its parent first."""
    out: list[tuple[Table, Row]] = []
    while t.parent:
        parent = s.tables[t.parent]
        line = row_of(c, parent, row["parent"])
        if line is None:
            break
        t, row = parent, line
        out.append((t, row))
    return out


def under(c: sqlite3.Connection, s: Settings, t: Table, row: Row) -> list[tuple[Table, Row]]:
    """Every line under a line."""
    out: list[tuple[Table, Row]] = []
    for child in s.children(t):
        for line in rows_of(c, child, "parent", row["id"]):
            out += [(child, line), *under(c, s, child, line)]
    return out


def found_under(c: sqlite3.Connection, s: Settings, t: Table, row: Row) -> list[tuple[Table, Row]]:
    """The found lines under a line (or itself), by id."""
    lines = [(t, row), *under(c, s, t, row)]
    return sorted((x for x in lines if x[0].name in s.found), key=lambda x: x[1]["id"])


def holds_children_state(s: Settings, t: Table) -> bool:
    return bool(s.state_table) and s.tables[s.state_table].parent == t.name


def state_of(c: sqlite3.Connection, s: Settings, t: Table, row: Row) -> str:
    if t.name == s.state_table:
        return row[s.state_column]
    if holds_children_state(s, t):
        lines = rows_of(c, s.tables[s.state_table], "parent", row["id"])
        return lines[-1][s.state_column] if lines else s.state_none
    return ""


def search_text(c: sqlite3.Connection, s: Settings, t: Table, row: Row) -> tuple[str, str]:
    own = " ".join(row[k.name] for k in t.columns)
    around = [*above(c, s, t, row), *under(c, s, t, row)]
    return own, " ".join(r[k.name] for a, r in around for k in a.columns)


def question_words(words: Iterable[str]) -> list[str]:
    found = re.findall(r"[^\W_]+(?:\.[0-9]+)?", " ".join(words).lower())
    out = [x for x in found if x not in SMALL_WORDS]
    if not out:
        raise Refused("give words")
    return out


def nearest(c: sqlite3.Connection, s: Settings, sql: str, words: list[str]) -> tuple[str, str, list[Any]]:
    """The hits of all the words, else of any: how they were joined, the question, the hits."""
    groups = ["(" + " OR ".join(f'"{x}"' for x in s.same.get(w, [w])) + ")" for w in words]
    how = question = ""
    hits: list[Any] = []
    for how in ("AND", "OR"):
        question = f" {how} ".join(groups)
        hits = c.execute(sql, (question,)).fetchall()
        if hits:
            break
    return how, question, hits


def padded(row: Row, columns: Iterable[Column]) -> list[str]:
    return [f"{row[k.name]:<{max(map(len, k.choices), default=0)}}" for k in columns]


def found_line(c: sqlite3.Connection, s: Settings, t: Table, row: Row) -> list[str]:
    """A found line as find, show and open print it."""
    state, width = state_of(c, s, t, row), max(map(len, s.states))
    columns = [k for k in t.columns if (t.name, k.name) != (s.state_table, s.state_column)]
    tail = [(k.name, row[k.name]) for k in columns[-1:]]
    head = row["id"]
    if holds_children_state(s, t):
        child = s.tables[s.state_table]
        lines = rows_of(c, child, "parent", row["id"])
        last = [k.name for k in child.columns if k.name != s.state_column][-3:]
        head += f"  {state:<{width}} tried {len(lines)}x"
        if lines:
            tail = [(x, lines[-1][x]) for x in last]
        elif last:
            tail = [(last[-1], x) for _, x in tail]
    elif t.name == s.state_table:
        head += f"  {state:<{width}}"
    if tail and tail[-1][1] in ("", "-"):
        tail.pop()
    return ["  ".join([head, *padded(row, columns[:-1])]), *(f"{INDENT}{name}: {x}" for name, x in tail)]


def number_in(text: str) -> float | None:
    """The first number written in a field; commas are part of it only when they set off groups of three (1,000)."""
    got = re.search(r"-?(?:[1-9][0-9]{0,2}(?:,[0-9]{3})+(?!,?[0-9])|[0-9]+)(?:\.[0-9]+)?", text)
    return float(got[0].replace(",", "")) if got else None


# ---------- L4: the verbs ----------
def reading(s: Settings, job: Callable[[sqlite3.Connection], list[str]], empty: list[str]) -> list[str]:
    """Run a job on the ledger; on one with no line yet, the words of an empty one. Reading makes no file."""
    if not s.db.exists():
        return empty
    with closing(connect(s.db, "rw")) as c:
        c.execute("begin")
        if not has_tables(c, s) or not last_mark(c):
            return empty
        return job(c)


def add(s: Settings, t: Table, words: list[str]) -> list[str]:
    names = ["parent"] * bool(t.parent) + [k.name for k in t.columns]
    if len(words) != len(names):
        said = ", ".join([f"the id of the {t.parent}"] * bool(t.parent) + [k.name for k in t.columns])
        raise Refused(f"{t.name} takes {len(names)} fields: {said}")
    row = dict(zip(names, words, strict=True))
    with closing(connect(s.db, "rwc")) as c:
        c.execute("begin immediate")
        make(c, s)
        parent = row.get("parent", "")
        if t.parent and row_of(c, s.tables[t.parent], parent) is None:
            raise Refused(f"no {t.parent} {parent}: add it first")
        mates = rows_of(c, t, "parent", parent) if t.parent else rows_of(c, t)
        wrong = broken_rule(t, row, {k.name: {x[k.name].lower() for x in mates} for k in t.columns if k.unique})
        if wrong:
            raise Refused(wrong)
        row |= {"id": next_id(c, t, parent), "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
        insert(c, t, row, last_mark(c))
        for a, line in [(t, row), *above(c, s, t, row)]:
            if a.name in s.found:
                put_seek(c, s, a, line)
        c.execute("commit")
    return [row["id"] if t.form else "written"]


def read_load(t: Table, path: Path) -> list[Row]:
    """The lines of an older ledger, all text, with their ids."""
    names = [x for x in t.names[:-1] if x != "id" or t.form]
    try:
        with pq.ParquetFile(path) as file:
            missing = [x for x in names if x not in file.schema_arrow.names]
            if missing:
                raise Refused(f"{path}: no column {', '.join(missing)}")
            rows = file.read(columns=names).to_pylist()
    except (OSError, ValueError) as error:
        raise Refused(f"{path} cannot be read: {error}") from error
    for n, row in enumerate(rows, 1):
        odd = [x for x in names if not isinstance(row[x], str) or (x == "id" and not row[x])]
        if odd:
            raise Refused(f"{path}: line {n} has no text in {', '.join(odd)}")
        row.setdefault("id", str(n))
    ids: set[str] = set()
    for row in rows:
        if row["id"] in ids:
            raise Refused(f"{path}: the id {row['id']} is there twice")
        ids.add(row["id"])
    return rows


def load(s: Settings, words: list[str]) -> list[str]:
    if len(words) != 2:
        raise Refused("load takes a TABLE and a FILE")
    t = s.tables.get(words[0])
    if t is None:
        raise Refused(f"no table {words[0]}")
    rows, out = read_load(t, Path(words[1])), []
    with closing(connect(s.db, "rwc")) as c:
        c.execute("begin immediate")
        make(c, s)
        if rows_of(c, t):
            raise Refused(f"{t.name} has lines already: load takes an empty table")
        parents = {x["id"] for x in rows_of(c, s.tables[t.parent])} if t.parent else {""}
        taken: dict[str, dict[str, set[str]]] = {}
        mark = last_mark(c)
        for row in rows:
            parent = row.get("parent", "")
            mates = taken.setdefault(parent, {k.name: set() for k in t.columns})
            wrong = broken_rule(t, row, mates) if parent in parents else f"no {t.parent} {parent}"
            if wrong:
                out.append(f"{t.name} {row['id']}: {wrong}")
            for name, held in mates.items():
                held.add(row[name].lower())
            mark = insert(c, t, row, mark)
        c.execute("delete from seek")
        for name in s.found:
            for line in rows_of(c, s.tables[name]):
                put_seek(c, s, s.tables[name], line)
        c.execute("commit")
    return [*out, f"loaded {len(rows)}"]


def find(s: Settings, words: list[str]) -> list[str]:
    asked = question_words(words)

    def ideas(c: sqlite3.Connection) -> list[str]:
        sql = f"select id, table_name from seek where seek match ? order by bm25(seek, 0, 0, 3, 1), rowid limit {IDEAS_AT_MOST}"
        how, _, hits = nearest(c, s, sql, asked)
        if not hits:
            return ["IDEAS: none"]
        out = [f"IDEAS: {len(hits)} found" if how == "AND" else "IDEAS: none has all the words; the nearest:"]
        for line, name in hits:
            row = row_of(c, s.tables[name], line)
            if row:
                out += found_line(c, s, s.tables[name], row)
        return out

    def notes(c: sqlite3.Connection) -> list[str]:
        out = [f"source not there: {x}" for x in read_sources(c, s.sources)]
        sql = f"select rowid from notes where notes match ? order by bm25(notes, 0, 2, 1), rowid limit {NOTES_AT_MOST}"
        _, question, hits = nearest(c, s, sql, asked)
        out.append(f"NOTES: the {len(hits)} nearest")
        piece = "select title, snippet(notes, 2, '', '', ' ... ', 24) from notes where notes match ? and rowid=?"
        for (n,) in hits:
            title, text = c.execute(piece, (question, n)).fetchone()
            out += [f"note {n}  {title[:TITLE_CUT]}", INDENT + " ".join(text.split())[:FIELD_CUT]]
        return out

    return reading(s, ideas, ["IDEAS: none", "the ledger is empty"]) + (in_notes(s, "rwc", notes) if s.sources else [])


def note(s: Settings, words: list[str]) -> list[str]:
    if len(words) != 1:
        raise Refused("note takes one number")
    if not re.fullmatch(r"[0-9]{1,18}", words[0]) or not s.notes.exists():
        return ["no such note"]

    def whole(c: sqlite3.Connection) -> list[str]:
        got = c.execute("select path, body from notes where rowid=?", (int(words[0]),)).fetchone()
        return [got[0], *got[1].split("\n")] if got else ["no such note"]

    return in_notes(s, "rw", whole)


def list_all(s: Settings) -> list[str]:
    def job(c: sqlite3.Connection) -> list[str]:
        out: list[str] = []
        for t in (x for x in s.tables.values() if not x.parent):
            for row in sorted(rows_of(c, t), key=lambda x: (x["at"], x["id"])):
                out.append(f"{row['id']}  {row[t.columns[0].name]}")
                if t.name not in s.found:
                    out += counted(c, s, found_under(c, s, t, row))
        return out

    return reading(s, job, [])


def counted(c: sqlite3.Connection, s: Settings, lines: list[tuple[Table, Row]]) -> list[str]:
    """How many found lines there are, by state."""
    out = []
    for name in s.found:
        states = [state_of(c, s, t, row) for t, row in lines if t.name == name]
        order = [*s.states, *sorted(set(states) - set(s.states) - {""})]
        out.append(f"     {len(states)} {name}s: " + ", ".join(f"{states.count(x)} {x}" for x in order if x in states))
    return out


def show(s: Settings, words: list[str]) -> list[str]:
    if len(words) != 1:
        raise Refused("show takes one ID")

    def job(c: sqlite3.Connection) -> list[str]:
        lines = ((t, row_of(c, t, words[0])) for t in s.tables.values() if t.form)
        for t, row in lines:
            if row:
                return show_line(c, s, t, row)
        raise Refused(f"no line {words[0]}")

    out = reading(s, job, [])
    if not out:
        raise Refused(f"no line {words[0]}: the ledger is empty")
    return out


def show_line(c: sqlite3.Connection, s: Settings, t: Table, row: Row) -> list[str]:
    chain = [(t, row), *above(c, s, t, row)]
    top_table, top_row = chain[-1]
    out = [top_row[top_table.columns[0].name]]
    found = next((x for x in chain if x[0].name in s.found), None)
    if found is None:
        return out + [x for a, line in found_under(c, s, t, row) for x in found_line(c, s, a, line)]
    out += found_line(c, s, *found)
    count: dict[str, int] = {}
    for a, line in sorted(under(c, s, *found), key=lambda x: order_number(c, x[0], x[1]["id"])):
        count[a.name] = count.get(a.name, 0) + 1
        state = [line[s.state_column]] if a.name == s.state_table else []
        fields = [f"{k.name}: {line[k.name]}" for k in a.columns if not (state and k.name == s.state_column)]
        out.append("  ".join([f"   {a.name} {count[a.name]}", line["at"], *state, *fields]))
    return out


def show_open(s: Settings) -> list[str]:
    def job(c: sqlite3.Connection) -> list[str]:
        lines = [(state_of(c, s, s.tables[n], row), row["id"], s.tables[n], row) for n in s.found for row in rows_of(c, s.tables[n])]
        still = sorted((x for x in lines if x[0] in s.open_states), key=lambda x: x[:2])
        return [x for _, _, t, row in still for x in found_line(c, s, t, row)]

    return reading(s, job, [])


def top(s: Settings, words: list[str]) -> list[str]:
    if len(words) != 4:
        raise Refused("top takes TABLE COLUMN WORD BY")
    name, column, word, by = words
    t = s.tables.get(name)
    if t is None:
        raise Refused(f"no table {name}", 2)
    names = [k.name for k in t.columns]
    for x in (column, by):
        if x not in names:
            raise Refused(f"{name} has no column {x}", 2)

    def job(c: sqlite3.Connection) -> list[str]:
        newest = {x["parent"] if t.parent else x["id"]: x for x in rows_of(c, t)}
        numbers = {x["id"]: number_in(x[by]) for x in newest.values()}
        order = {x["id"]: order_number(c, t, x["id"]) for x in newest.values()}

        def place(x: Row) -> tuple[bool, float, int]:
            number = numbers[x["id"]]
            return number is None, -(number or 0.0), order[x["id"]]

        lines = sorted((x for x in newest.values() if x[column] == word), key=place)
        shown = ["id", *["parent"] * bool(t.parent), by, *(k for k in names if k != by)]
        out = ["  ".join(" ".join(x[k].split())[:FIELD_CUT] for k in shown) for x in lines[:TOP_AT_MOST]]
        if len(lines) > TOP_AT_MOST:
            out.append(f"and {len(lines) - TOP_AT_MOST} more")
        return out

    return reading(s, job, []) or ["nothing"]


def first_wrong(c: sqlite3.Connection, s: Settings) -> str:
    """The first thing in the database that is not as it was written, or nothing."""
    order = c.execute("select n, table_name, id, mark from line_order order by n").fetchall()
    given = c.execute("select seq from sqlite_sequence where name='line_order'").fetchone()
    highest, numbers = max([x[0] for x in order] + [given[0] if given else 0]), {x[0] for x in order}
    for n in range(1, highest + 1):
        if n not in numbers:
            return f"line {n} of the order is not there"
    lines = {(t.name, row["id"]): row for t in s.tables.values() for row in rows_of(c, t)}
    before = ""
    for _, table, line, mark in order:
        row = lines.get((table, line))
        if row is None:
            return f"{table} {line}: the line is not there"
        before = mark_of(before, s.tables[table], row)
        if not before == mark == row["mark"]:
            return f"{table} {line}: its mark does not fit its fields"
    known = {(table, line): n for n, table, line, _ in order}
    for table, line in lines:
        if (table, line) not in known:
            return f"{table} {line}: the line was put in round the tool"
    return wrong_search(c, s, lines, known)


def wrong_search(c: sqlite3.Connection, s: Settings, lines: dict[tuple[str, str], Row], known: dict[tuple[str, str], int]) -> str:
    there = {x[0]: x[1:] for x in c.execute("select rowid, id, table_name, own, around from seek")}
    for (table, line), row in lines.items():
        if table in s.found:
            right = (line, table, *search_text(c, s, s.tables[table], row))
            if there.pop(known[table, line], None) != right:
                return f"{table} {line}: the search index is not that of the line"
    if there:
        return f"the search index holds a line that is not there: {next(iter(there.values()))[0]}"
    try:
        c.execute("insert into seek(seek) values('integrity-check')")
    except sqlite3.DatabaseError as error:
        if not str(getattr(error, "sqlite_errorname", "")).startswith("SQLITE_CORRUPT"):
            raise
        return "the search index does not hold the words of its lines"
    return ""


def check(s: Settings) -> tuple[list[str], int]:
    start, lines, mark, wrong = time.perf_counter(), 0, "", f"no ledger at {s.db}"
    if s.db.exists():
        with closing(connect(s.db, "rw")) as c:
            c.execute("begin immediate")
            if has_tables(c, s):
                wrong = first_wrong(c, s)
                lines = c.execute("select count(*) from line_order").fetchone()[0]
                mark = last_mark(c)
    if wrong:
        return [f"FAIL  {wrong}"], 1
    return [f"PASS  {lines} lines, newest mark {mark or 'none'}, {time.perf_counter() - start:.2f} s"], 0


# ---------- L5: the entry ----------
def is_busy(error: sqlite3.Error) -> bool:
    return str(getattr(error, "sqlite_errorname", "")).startswith("SQLITE_BUSY")


def flat(text: str) -> str:
    """A line end or a tab inside a field, shown as a space."""
    return re.sub(r"[\t\n\v\f\r\x1c-\x1e\x85  ]", " ", text)


def answer(argv: list[str]) -> tuple[list[str], int]:
    if len(argv) < 2 or argv[0] != "--settings":
        raise Refused("say --settings DIR first, the folder of the ledger")
    if any("\ud800" <= x <= "\udfff" for word in argv for x in word):
        raise Refused("a word is not text")
    s = read_settings(Path(argv[1]))
    if len(argv) == 2:
        return list_all(s), 0
    verb, words = argv[2], argv[3:]
    if verb in s.tables:
        return add(s, s.tables[verb], words), 0
    with_words = {"find": find, "show": show, "note": note, "top": top, "load": load}
    if verb in with_words:
        return with_words[verb](s, words), 0
    if verb not in VERBS or words:
        raise Refused(f"no such verb: {' '.join(argv[2:])}. Verbs: {', '.join([*VERBS, *s.tables])}")
    return check(s) if verb == "check" else (show_open(s), 0)


def main(argv: list[str] | None = None) -> int:
    try:
        lines, code = answer(sys.argv[1:] if argv is None else argv)
        sys.stdout.write("".join(flat(x) + "\n" for x in lines))
        return code
    except Refused as refusal:
        why, code = str(refusal), refusal.code
    except sqlite3.Error as error:
        why, code = "the ledger is busy" if is_busy(error) else f"the database of the ledger: {error}", 1
    sys.stderr.write(f"REFUSED: {flat(why)}\n")
    return code


if __name__ == "__main__":  # pragma: no cover: runs only as a program of its own, which the in-process count cannot see
    sys.exit(main())
