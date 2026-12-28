"""ledger: the verb top TABLE COLUMN WORD BY (lab owner ruling 2, testlab/rulings/ledger_2.md), tests before the code.

Refusals of a table or column that is not there have their own check here: the ruling gives them exit 2 (all other
refusals keep exit 1, test_ledger.refused). The ledger has no chance input: chance_line is N/A in answers.toml.

Not tested, as the ruling reads two ways: whether WORD must have the same capitals as the field, and at which letter
a long field is cut (only that it is cut, and starts as it was written).
"""

from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from test_ledger import IDEA, SLOW, Said, World, add, col, decisions_spec, dump, file_of, ideas_spec, place, refused, run, run_raw

AT = "2026-01-01T00:00Z"


def score_world(root: Path, ways: int = 8) -> World:
    """The ledger of ideas with one table more: points on a way, as ideas.py's scores. One idea, its ways loaded."""
    root.mkdir(parents=True, exist_ok=True)
    db = root / "ledger.db"
    spec = ideas_spec(db)
    spec["tables"].append({"table": "score", "parent": "way", "id_form": ""})
    spec["columns"] += [
        col("score", "verdict", 1, "KEPT or OUT", choices="KEPT,OUT"),
        col("score", "points", 2, "the points"),
        col("score", "why", 3, "why, in words"),
        col("score", "note", 4, "a note"),
    ]
    w = World(place(root / "settings_ideas", spec), db)
    add(w, "idea", IDEA)
    lines = [
        {"id": f"N1.{n:02d}", "parent": "N1", "at": AT, "side": "buy", "way": f"a way of its own, number {n}", "first": "count it first"}
        for n in range(1, ways + 1)
    ]
    assert run(w.folder, "load", "way", file_of(root / "ways.parquet", lines)).lines == [f"loaded {ways}"]
    return w


@pytest.fixture
def scored(tmp_path: Path) -> World:
    return score_world(tmp_path)


def score(w: World, way: str, verdict: str, points: str, why: str = "a reason", note: str = "-") -> None:
    assert add(w, "score", way, verdict, points, why, note) == "written"


def load_scores(w: World, scores: list[tuple[str, str, str]]) -> None:
    lines = [{"parent": a, "at": AT, "verdict": v, "points": p, "why": "a reason", "note": "-"} for a, v, p in scores]
    said = run(w.folder, "load", "score", file_of(w.db.parent / "scores.parquet", lines))
    assert (said.code, said.lines) == (0, [f"loaded {len(lines)}"])


def top(w: World, *words: str) -> Said:
    return run(w.folder, "top", *(words or ("score", "verdict", "OUT", "points")))


def ids(said: Said) -> list[str]:
    """The first word of each line; a score's id is the number of its line, as its table has no id form."""
    assert said.code == 0, said.text
    return [x.split()[0] for x in said.lines if not x.startswith("and ") and x != "nothing"]


# ---------- the order ----------
def test_known_top_largest_number_first(scored: World) -> None:
    """10 stands before 9 (numbers, not letters), 2.5 and -3 are numbers, equal ones and those with no number by line order."""
    points = ("9", "10", "9", "unknown", "2.5", "-3", "unknown")
    for n, p in enumerate(points, 1):
        score(scored, f"N1.0{n}", "OUT", p)
    score(scored, "N1.08", "KEPT", "99")
    assert ids(top(scored)) == ["2", "1", "3", "5", "6", "4", "7"]
    assert ids(top(scored, "score", "verdict", "KEPT", "points")) == ["8"]


def test_known_top_equal_numbers_written_unlike_stand_by_line_order(scored: World) -> None:
    for n, p in enumerate(("2.0", "2", "2.00"), 1):
        score(scored, f"N1.0{n}", "OUT", p)
    assert ids(top(scored)) == ["1", "2", "3"]


def test_known_top_reads_a_number_in_groups_of_three_whole(scored: World) -> None:
    """Ruling 5, decision 2: 1,000 is 1000 and -12,500.5 is -12500.5; any other comma ends the number, so 12,5 is 12 and 1,0000 is 1."""
    for n, p in enumerate(("999", "1,000", "12,5", "12.1", "12", "-12,500.5", "1,0000", "-12,500"), 1):
        score(scored, f"N1.0{n}", "OUT", p)
    assert ids(top(scored)) == ["2", "1", "4", "3", "5", "7", "8", "6"]


def test_known_top_reads_every_group_of_a_long_number(scored: World) -> None:
    for n, p in enumerate(("999,999", "1,000,000", "1000000.5", "unknown"), 1):
        score(scored, f"N1.0{n}", "OUT", p)
    said = top(scored)
    assert ids(said) == ["3", "2", "1", "4"]
    assert [x.split()[2] for x in said.lines] == ["1000000.5", "1,000,000", "999,999", "unknown"]  # shown as written


# ---------- the newest line of a parent ----------
def test_known_top_only_the_newest_line_of_a_parent(scored: World) -> None:
    """N1.01 is scored down from 9 to 3; N1.03, once OUT, is KEPT now and so is no longer among those that are OUT."""
    for way, verdict, points in (("N1.01", "OUT", "9"), ("N1.02", "OUT", "5"), ("N1.01", "OUT", "3"), ("N1.03", "OUT", "8"), ("N1.03", "KEPT", "8")):
        score(scored, way, verdict, points)
    assert ids(top(scored)) == ["2", "3"]
    assert ids(top(scored, "score", "verdict", "KEPT", "points")) == ["5"]


def test_known_top_of_a_table_with_no_parent(tmp_path: Path) -> None:
    """Every line counts; a column's name may hold a space."""
    w = World(place(tmp_path / "s", decisions_spec(tmp_path / "d.db")), tmp_path / "d.db")
    for topic, status, number in (("speed", "open", "3"), ("size", "open", "7"), ("shape", "decided", "9")):
        add(w, "decision", topic, "the words of it", status, number)
    said = top(w, "decision", "status", "open", "replaced by")
    assert [x.split()[:2] for x in said.lines] == [["D2", "7"], ["D1", "3"]]
    assert "size" in said.lines[0]
    assert "the words of it" in said.lines[0]


# ---------- the printed line ----------
def test_known_top_prints_id_parent_number_then_the_rest(scored: World) -> None:
    score(scored, "N1.02", "OUT", "7", "too small\tto\npay", "seen twice")
    (line,) = top(scored).lines
    assert line.split()[:3] == ["1", "N1.02", "7"]
    assert "too small to pay" in line
    assert line.index("too small to pay") < line.index("seen twice")


def test_known_top_cuts_a_long_field(scored: World) -> None:
    score(scored, "N1.01", "OUT", "7", "w" * 1000)
    (line,) = top(scored).lines
    assert "w" * 50 in line
    assert "w" * 1000 not in line


@pytest.mark.parametrize(("ways", "last"), [(40, ""), (41, "and 1 more"), (45, "and 5 more")])
def test_known_top_forty_lines_then_how_many_more(tmp_path: Path, ways: int, last: str) -> None:
    w = score_world(tmp_path, ways)
    load_scores(w, [(f"N1.{n:02d}", "OUT", str(n)) for n in range(1, ways + 1)])
    said = top(w)
    assert ids(said) == [str(n) for n in range(ways, ways - 40, -1)]
    assert [x for x in said.lines if x.startswith("and ")] == ([last] if last else [])
    assert len(said.lines) == 40 + bool(last)
    if last:
        assert said.lines[-1] == last


# ---------- nothing, and the refusals ----------
def test_known_top_with_no_line_says_nothing(scored: World) -> None:
    assert top(scored) == Said(0, "nothing\n")
    score(scored, "N1.01", "OUT", "7")
    for word in ("OU", "%", "OUT ", "'", "*"):  # exactly WORD, and a word is data
        said = top(scored, "score", "verdict", word, "points")
        assert (said.code, said.lines) == (0, ["nothing"]), word


def test_known_top_on_a_ledger_that_is_not_there(tmp_path: Path) -> None:
    w = World(place(tmp_path / "s", ideas_spec(tmp_path / "ledger.db")), tmp_path / "ledger.db")
    said = top(w, "try", "status", "NO", "result")
    assert (said.code, said.lines) == (0, ["nothing"])
    assert not w.db.exists()


NOT_THERE = [
    (("plan", "verdict", "OUT", "points"), "plan"),
    (("score", "mood", "OUT", "points"), "mood"),
    (("score", "verdict", "OUT", "weight"), "weight"),
    (("score", "status", "OUT", "points"), "status"),
    (("score", "verdict", "OUT", "result"), "result"),
    (('score"; drop table idea; --', "verdict", "OUT", "points"), "drop table idea"),
]


@pytest.mark.parametrize(("words", "name"), NOT_THERE, ids=["table", "column", "by", "column of another table", "by of another table", "sql"])
def test_planted_top_names_a_table_or_column_not_there(scored: World, words: tuple[str, ...], name: str) -> None:
    score(scored, "N1.01", "OUT", "7")
    before = dump(scored)
    said = top(scored, *words)
    assert said.code == 2, said.text
    assert len(said.lines) == 1, said.text
    assert said.text.startswith("REFUSED: "), said.text
    assert name in said.text
    assert dump(scored) == before


@pytest.mark.parametrize("words", [("score",), ("score", "verdict", "OUT"), ("score", "verdict", "OUT", "points", "more")], ids=["one", "three", "five"])
def test_planted_top_with_the_wrong_number_of_words(scored: World, words: tuple[str, ...]) -> None:
    """The contract's refusal of a verb that is written wrong (exit 1), not one of the ruling's two."""
    refused(top(scored, *words))


def test_planted_top_is_a_verb_so_no_table_has_its_name(tmp_path: Path) -> None:
    spec = ideas_spec(tmp_path / "ledger.db")
    spec["tables"].append({"table": "top", "parent": "way", "id_form": ""})
    spec["columns"].append(col("top", "points", 1, "the points"))
    refused(run_raw("--settings", str(place(tmp_path / "s", spec)), "idea", IDEA), "top")


def test_planted_top_writes_nothing(scored: World) -> None:
    score(scored, "N1.01", "OUT", "7")
    before = (dump(scored), run(scored.folder).lines)
    assert top(scored) == top(scored)
    assert (dump(scored), run(scored.folder).lines) == before
    assert run(scored.folder, "check").code == 0


# ---------- beside a plain recount ----------
POINTS = st.sampled_from(["1", "2", "9", "10", "2.0", "-1", "0.5", "unknown"])
SCORES = st.lists(st.tuples(st.sampled_from(["N1.01", "N1.02", "N1.03", "N1.04"]), st.sampled_from(["OUT", "KEPT"]), POINTS), min_size=1, max_size=10)


def counted(scores: list[tuple[str, str, str]], word: str) -> list[list[str]]:
    """The same by other code: the last line of each way, those that hold the word, put in their order one by one."""
    last: dict[str, tuple[int, tuple[str, str, str]]] = {s[0]: (n, s) for n, s in enumerate(scores, 1)}
    left = [(n, s) for n, s in sorted(last.values()) if s[1] == word]
    out: list[list[str]] = []
    while left:
        best = left[0]
        for x in left[1:]:
            here, there = x[1][2], best[1][2]
            if here != "unknown" and (there == "unknown" or float(here) > float(there)):
                best = x
        left.remove(best)
        out.append([str(best[0]), best[1][0], best[1][2]])
    return out


@SLOW
@given(scores=SCORES)
def test_property_top_beside_a_plain_recount(tmp_path_factory: pytest.TempPathFactory, scores: list[tuple[str, str, str]]) -> None:
    w = score_world(tmp_path_factory.mktemp("top"), 4)
    load_scores(w, scores)
    for word in ("OUT", "KEPT"):
        said: Any = top(w, "score", "verdict", word, "points")
        expected = counted(scores, word)
        assert said.code == 0
        if expected:
            assert [x.split()[:3] for x in said.lines] == expected
        else:
            assert said.lines == ["nothing"]
