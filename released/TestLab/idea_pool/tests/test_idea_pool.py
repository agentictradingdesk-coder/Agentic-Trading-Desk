"""Tests of idea_pool, written before its code (T2) from ASK.md, rulings 1 to 3, the B5 contract and ARCHITECTURE.md.

Every test runs the tool through main(argv), with a planted settings folder, so every test fails while there is no code.
"""
import contextlib
import datetime
import hashlib
import inspect
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from pathlib import Path
from unittest import mock

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

RELEASE = Path("${HOME_DIR}/volat_release/TestLab")
PROVENANCE = RELEASE / "provenance/PROVENANCE_V1_0/src/provenance.py"
RECEIPT_LIB = RELEASE / "strategy_receipt/STRATEGY_RECEIPT_V1_0/src/strategy_receipt.py"
PLANS = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/PLAN.md")
CARDS_FILE = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/IDEA_CARDS.md")
DECISIONS = Path("${HOME_DIR}/volat_lab/SEATS/STRATEGY/DECISIONS_STRATEGY.tsv")

# The contract's output_row, answers.toml.
COLUMNS = {
    "idea_id": pa.string(), "mechanism": pa.string(), "if_false": pa.string(), "other_explanation": pa.string(),
    "rough_size_vs_fee": pa.float64(), "rough_size_source": pa.string(), "sources": pa.string(),
    "status": pa.string(), "step_reached": pa.int64(), "result_link": pa.string(), "same_as": pa.string(),
    "what_is_new": pa.string(), "written_at": pa.string(),
}
CARD_COLUMNS = ["mechanism", "if_false", "other_explanation", "rough_size_vs_fee", "rough_size_source", "sources",
                "same_as", "what_is_new"]
STATUSES = ["NEW", "IN WALK", "SHOWN", "NOT SHOWN", "CANNOT TELL"]
RESULTS = ["SHOWN", "NOT SHOWN", "CANNOT TELL"]

PLANS_TEXT = """# A made-up plan file
## 1. Question
### 21.100 MONDAY PRICES, THE RESULT
some words, 21.555 among them
21.241 (2026-12-10T15:23Z, a dated entry)
0.79 / 0.89).
10.1111/mafi.12345 a paper
5.5 percent of the cases
  21.77 (2026-12-10T15:24Z, not at the start of its line)
### see 21.66 for more
### 21a400 a heading whose number holds a letter
"""
# D151's words hold one lone quote mark: the file is plain tab-separated text, so it must not swallow the next rows.
DECISIONS_TEXT = (
    "id\tutc\ttopic\twords\tstatus\treplaced_by\n"
    "D001\t2026-11-22T22:36:02Z\tmonths\tuse all the data\tin force\t\n"
    "D151\t2026-12-09T10:00:00Z\tquote\t\"he said so, as D888\tin force\t\n"
    "D152\t2026-12-09T11:00:00Z\tpatterns\tno pattern pays after fees\tin force\t\n"
    "D153\t2026-12-09T12:00:00Z\tD777\tsee D777\treplaced\tD778\n"
)

SEED_A = {"mechanism": "holders are slow to read good results so price should drift on for days"}
SEED_B = {"mechanism": "weekend sellers push Monday prices down so buyers pay less then"}
SEED_C = {"mechanism": "chart patterns repeat because many chart traders act alike"}
FOURTH = {"mechanism": "exchange maintenance windows push market makers to pull quotes"}


def toml_text(card):
    lines = []
    for key, value in card.items():
        if key == "sources" and isinstance(value, list):
            rows = []
            for source in value:
                rows.append("{" + ", ".join(f"{k} = {json.dumps(v, ensure_ascii=False)}"
                                            for k, v in source.items()) + "}")
            lines.append(f"sources = [{', '.join(rows)}]")
        else:
            lines.append(f"{key} = {json.dumps(value, ensure_ascii=False)}")
    return "\n".join(lines) + "\n"


def full_card(**over):
    card = {
        "mechanism": "some holders are forced to sell and price should come back",
        "if_false": "price keeps falling after the selling ends",
        "other_explanation": "the whole market rose at the same time",
        "rough_size_vs_fee": 2.5,
        "rough_size_source": "a made-up study",
        "sources": [{"link": "https://example.org/a", "verified": True},
                    {"link": "https://example.org/b", "verified": False}],
    }
    card.update(over)
    return {k: v for k, v in card.items() if v is not None}


def call_main(argv):
    """The tool's main, in this process: its exit code, stdout and stderr."""
    import idea_pool

    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
            mock.patch.object(sys, "argv", ["idea_pool.py", *argv]):
        try:
            code = idea_pool.main(argv) if inspect.signature(idea_pool.main).parameters else idea_pool.main()
        except SystemExit as exc:
            code = exc.code
    return 0 if code is None else code, out.getvalue(), err.getvalue()


def tool_file():
    import idea_pool

    return Path(idea_pool.__file__).resolve()


def fp16(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def plant_lib(root):
    """A copy of the released strategy_receipt with its own planted settings and step list."""
    lib = root / "lib" / "src" / "strategy_receipt.py"
    lib.parent.mkdir(parents=True)
    shutil.copyfile(RECEIPT_LIB, lib)
    conf = root / "lib" / "settings"
    conf.mkdir()
    pq.write_table(pa.table({"allowed_roots": [[str(root / "editions")]], "requests_root": [str(root)],
                             "run_limit_s": [120.0], "provenance_path": [str(PROVENANCE)]}),
                   conf / "settings.parquet")
    pq.write_table(pa.table({"step": ["1", "1"], "need_kind": ["table", "number"],
                             "need_name": ["idea row", "ideas in pool"]}), conf / "steps.parquet")
    return lib


class World:
    """A pool of its own under one temp folder."""

    def __init__(self, root, plans=None, decisions=None, lib=None):
        self.root = Path(root).resolve()
        self.pool, self.ledger = self.root / "IDEA_POOL", self.root / "IDEA_POOL_LEDGER"
        self.conf = self.root / "conf"
        self.conf.mkdir()
        self.lib = lib or plant_lib(self.root)
        if plans is None:
            plans = self.root / "plans.md"
            plans.write_text(PLANS_TEXT, encoding="utf-8")
        if decisions is None:
            decisions = self.root / "decisions.tsv"
            decisions.write_text(DECISIONS_TEXT, encoding="utf-8")
        self.settings = {"pool_dir": str(self.pool), "ledger_dir": str(self.ledger), "plans_file": str(plans),
                         "decisions_file": str(decisions), "provenance_path": str(PROVENANCE),
                         "receipt_lib": str(self.lib), "look_alike": 0.6}
        self.save_settings(self.settings)
        self.calls = 0
        self.cards = 0
        self.stage = self.root

    def save_settings(self, values):
        pq.write_table(pa.table({k: [v] for k, v in values.items()}), self.conf / "settings.parquet")

    def run(self, *argv, sealed=True):
        self.calls += 1
        self.stage = self.root / f"stage_{self.calls}"
        self.stage.mkdir()
        env = {"STRATEGY_RECEIPT_STAGE": str(self.stage) if sealed else ""}
        with mock.patch.dict(os.environ, env):
            return call_main([*argv, "--settings", str(self.conf)])

    def init(self):
        assert self.run("init")[0] == 0
        return self

    def card_file(self, card):
        self.cards += 1
        path = self.root / f"card_{self.cards}.toml"
        path.write_text(card if isinstance(card, str) else toml_text(card), encoding="utf-8")
        return path

    def add(self, card, **kw):
        return self.run("add", "--card", str(self.card_file(card)), **kw)

    def status(self, idea, status, step, link, **kw):
        return self.run("status", "--id", idea, "--status", status, "--step", str(step), "--result-link", link, **kw)

    def must_add(self, card):
        before = len(self.parts())
        code, out, err = self.add(card)
        assert code == 0, (out, err)
        assert len(self.parts()) == before + 1
        return self.rows()[-1]["idea_id"]

    def must_status(self, *args):
        code, out, err = self.status(*args)
        assert code == 0, (out, err)

    def parts(self):
        found = {}
        for path in self.pool.iterdir():
            match = re.fullmatch(r"part_([1-9][0-9]*)\.parquet", path.name)
            assert match, path.name
            found[int(match.group(1))] = path
        assert sorted(found) == list(range(1, len(found) + 1))
        return [found[n] for n in sorted(found)]

    def rows(self):
        """Every stored row, part by part: the recount's own reader."""
        stored = []
        for path in self.parts():
            with pq.ParquetFile(path) as pf:
                schema = pf.schema_arrow
                assert {n: schema.field(n).type for n in schema.names} == COLUMNS
                rows = pf.read(columns=list(COLUMNS)).to_pylist()
            assert len(rows) == 1
            stored.append(rows[0])
        return stored

    def latest(self):
        return {r["idea_id"]: r for r in self.rows()}

    def snapshot(self):
        return {str(p): p.read_bytes() for d in (self.pool, self.ledger) for p in sorted(d.rglob("*")) if p.is_file()}

    def stamps(self):
        stored = []
        for path in sorted(self.ledger.glob("*.parquet")):
            with pq.ParquetFile(path) as pf:
                rows = pf.read(columns=["output_path", "output_fp", "program_path", "version", "run_id"]).to_pylist()
            stored.append((path, rows))
        return stored

    def stamp_of(self, part):
        found = [p for p, rows in self.stamps() if rows[0]["output_path"] == str(part)]
        assert len(found) == 1, found
        return found[0]

    def receipt(self):
        names = ["kind", "name", "value", "text", "path", "fp"]
        with pq.ParquetFile(self.stage / "receipt.parquet") as pf:
            return pf.read(columns=names).to_pylist()


@pytest.fixture
def world(tmp_path):
    return World(tmp_path).init()


def refused(world, words, done):
    """One refusal: exit 2, one plain line, and nothing written by the call."""
    code, out, err = done
    assert (code, out, err) == (2, "", f"REFUSED: {words}\n")


def refuse_add(world, card, words):
    before = world.snapshot()
    refused(world, words, world.add(card))
    assert world.snapshot() == before


def refuse_status(world, words, *args):
    before = world.snapshot()
    refused(world, words, world.status(*args))
    assert world.snapshot() == before


def seed(world, cards_file, entry="21.100", decision="D152"):
    """Example 1, with the values of ruling 1."""
    ids = [world.must_add(full_card(**c)) for c in (SEED_A, SEED_B, SEED_C)]
    world.must_status(ids[0], "IN WALK", 12, str(cards_file))
    world.must_status(ids[1], "NOT SHOWN", 1, entry)
    world.must_status(ids[2], "NOT SHOWN", 1, decision)
    return ids


def assert_seeded(world, cards_file):
    latest = world.latest()
    assert list(latest) == ["I0001", "I0002", "I0003"]
    got = [(r["status"], r["step_reached"], r["result_link"]) for r in latest.values()]
    assert got == [("IN WALK", 12, str(cards_file)), ("NOT SHOWN", 1, "21.100"), ("NOT SHOWN", 1, "D152")]
    assert [r["mechanism"] for r in latest.values()] == [c["mechanism"] for c in (SEED_A, SEED_B, SEED_C)]


# ---------- known answers ----------

def test_known_init_makes_both_folders_and_changes_nothing(tmp_path):
    w = World(tmp_path).init()
    assert w.pool.is_dir() and w.ledger.is_dir()
    w.must_add(full_card())
    before = w.snapshot()
    assert w.run("init")[0] == 0
    assert w.snapshot() == before


def test_known_one_add_is_one_full_row(world):
    start = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    assert world.must_add(full_card()) == "I0001"
    end = datetime.datetime.now(datetime.timezone.utc)
    row = world.rows()[0]
    written = row.pop("written_at")
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", written)
    when = datetime.datetime.strptime(written, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    assert start <= when <= end
    assert row == {
        "idea_id": "I0001", "mechanism": "some holders are forced to sell and price should come back",
        "if_false": "price keeps falling after the selling ends",
        "other_explanation": "the whole market rose at the same time", "rough_size_vs_fee": 2.5,
        "rough_size_source": "a made-up study",
        "sources": "https://example.org/a | verified\nhttps://example.org/b | not verified",
        "status": "NEW", "step_reached": 1, "result_link": None, "same_as": None, "what_is_new": None,
    }


def test_known_example_1_the_three_seed_ideas(world):
    cards_file = world.root / "CONCEPT_CARDS.md"
    cards_file.write_text("cards", encoding="utf-8")
    seed(world, cards_file)
    assert len(world.rows()) == 6
    assert_seeded(world, cards_file)


def test_known_examples_2_and_3_then_the_fourth_card_is_i0005(world):
    cards_file = world.root / "CONCEPT_CARDS.md"
    cards_file.write_text("cards", encoding="utf-8")
    seed(world, cards_file)
    repeat = full_card(**SEED_B, same_as="I0002")
    refuse_add(world, repeat, "idea I0002 already has a result NOT SHOWN: say what is new")
    refuse_add(world, full_card(**SEED_B, rough_size_vs_fee=None), "rough size against the fee is empty")
    new = "the same question by size of company"
    assert world.must_add({**repeat, "what_is_new": new}) == "I0004"
    row = world.latest()["I0004"]
    assert (row["status"], row["step_reached"], row["result_link"]) == ("NEW", 1, None)
    assert (row["same_as"], row["what_is_new"]) == ("I0002", new)
    assert world.latest()["I0002"]["status"] == "NOT SHOWN"
    assert world.must_add(full_card(**FOURTH)) == "I0005"
    assert world.latest()["I0005"]["result_link"] is None
    code, out, _ = world.run("check")
    assert code == 0 and "PASS" in out and "FAIL" not in out


def test_known_same_as_an_idea_with_no_result_needs_no_what_is_new(world):
    world.must_add(full_card())
    assert world.must_add(full_card(same_as="I0001")) == "I0002"
    assert world.latest()["I0002"]["same_as"] == "I0001"


@pytest.mark.parametrize("link", ["21.100", "21.241", "D152", "D001", "D153"])
def test_known_links_that_exist_are_written_as_typed(world, link):
    world.must_add(full_card())
    world.must_status("I0001", "SHOWN", 14, link)
    row = world.latest()["I0001"]
    assert (row["status"], row["step_reached"], row["result_link"]) == ("SHOWN", 14, link)


@pytest.mark.parametrize("status", STATUSES)
@pytest.mark.parametrize("step", [1, 14])
def test_known_every_status_is_written_as_typed(world, status, step):
    world.must_add(full_card())
    world.must_status("I0001", status, step, "21.100")
    row = world.latest()["I0001"]
    assert (row["status"], row["step_reached"]) == (status, step)


def test_known_newest_row_past_ten_parts(world):
    world.must_add(full_card())
    for step in range(1, 13):
        world.must_status("I0001", "IN WALK", step, "21.100")
    assert [r["step_reached"] for r in world.rows()] == [1, *range(1, 13)]
    code, out, _ = world.run("show")
    assert code == 0 and "I0001" in out and "12" in out
    world.must_status("I0001", "SHOWN", 13, "21.100")
    refuse_add(world, full_card(same_as="I0001"), "idea I0001 already has a result SHOWN: say what is new")


def test_known_show_prints_the_pool_or_one_idea_and_writes_nothing(world):
    world.must_add(full_card(**SEED_A))
    world.must_add(full_card(**SEED_B))
    world.must_status("I0002", "CANNOT TELL", 7, "D152")
    before = world.snapshot()
    code, out, _ = world.run("show")
    assert code == 0 and "I0001" in out and "I0002" in out and "CANNOT TELL" in out and "D152" in out
    code, out, _ = world.run("show", "--id", "I0002")
    assert code == 0 and "I0002" in out and "I0001" not in out and SEED_B["mechanism"] in out
    assert world.snapshot() == before


def test_known_each_write_adds_one_part_and_one_idea_pool_stamp(world):
    world.must_add(full_card())
    first = world.snapshot()
    world.must_status("I0001", "IN WALK", 3, "D152")
    second = world.snapshot()
    assert {k: second[k] for k in first} == first
    assert len(second) == len(first) + 2
    assert sum(len(second[k]) for k in second if k not in first) < 50 * 1024
    for part in world.parts():
        with pq.ParquetFile(world.stamp_of(part)) as pf:
            rows = pf.read(columns=["output_fp", "program_path", "version", "run_id"]).to_pylist()
        assert {(r["output_fp"], r["program_path"]) for r in rows} == {(fp16(part), str(tool_file()))}
        assert all(r["version"].strip() and r["run_id"].strip() for r in rows)


def test_known_receipt_of_add_and_status(world):
    for card in (SEED_A, SEED_B):
        world.must_add(full_card(**card))
    card_rows = world.receipt()
    assert [r["name"] for r in card_rows if r["kind"] == "input"] == ["card"]
    assert [r["path"] for r in card_rows if r["kind"] == "input"][0].endswith(".toml")
    held = world.parts()[0]
    world.must_status("I0001", "IN WALK", 2, "21.100")
    status_rows = world.receipt()
    assert [(r["name"], r["path"], r["fp"]) for r in status_rows if r["kind"] == "input"] == [
        ("idea part", str(held), fp16(held))]
    with pq.ParquetFile(world.stage / "tables" / "idea row.parquet") as pf:
        assert pf.read(columns=list(COLUMNS)).to_pylist() == [world.rows()[-1]]
    for rows in (card_rows, status_rows):
        assert {r["name"]: (r["value"], r["text"]) for r in rows if r["kind"] == "scope"} == {
            "coins": (0.0, None), "first_day": (None, None), "last_day": (None, None), "days": (0.0, None),
            "rows": (1.0, None)}
        assert [r["name"] for r in rows if r["kind"] == "left_out"] == ["none"]
        assert [r["name"] for r in rows if r["kind"] == "table"] == ["idea row"]
        assert [(r["name"], r["value"]) for r in rows if r["kind"] == "number"] == [("ideas in pool", 2.0)]
        assert not [r for r in rows if r["kind"] in ("coin", "result", "verdict", "meta")]


def test_known_under_the_real_seal(world):
    tool = world.root / "editions" / "IDEA_POOL_V9_9" / "src" / "idea_pool.py"
    tool.parent.mkdir(parents=True)
    shutil.copyfile(tool_file(), tool)
    run = world.root / "run"
    run.mkdir()
    env = {**os.environ, "MUTANT_UNDER_TEST": ""}

    def lib(*args):
        return subprocess.run([sys.executable, "-B", str(world.lib), *args], capture_output=True, text=True,
                              env=env, timeout=120, check=False)

    def seal(*args):
        return lib("seal", "--run", str(run), "--step", "1", "--tool", str(tool), "--", sys.executable, "-B",
                   str(tool), *args, "--settings", str(world.conf))

    assert lib("init", "--run", str(run)).returncode == 0
    card = str(world.card_file(full_card()))
    done = seal("add", "--card", card)
    assert done.returncode == 0, done.stderr
    done = seal("status", "--id", "I0001", "--status", "NOT SHOWN", "--step", "1", "--result-link", "D152")
    assert done.returncode == 0, done.stderr
    before = world.snapshot()
    done = seal("add", "--card", str(world.card_file(full_card(same_as="I0001"))))
    assert done.returncode == 3
    assert "idea I0001 already has a result NOT SHOWN: say what is new" in done.stderr
    assert world.snapshot() == before
    assert len(list((run / "receipts").glob("*.parquet"))) == 2
    assert lib("get", "--run", str(run), "--name", "ideas in pool").stdout.count("ideas in pool: 1 ") == 2
    checked = lib("check", "--run", str(run))
    assert checked.returncode == 0, checked.stdout


# ---------- planted refusals ----------

EMPTY_WORDS = {"mechanism": "mechanism is empty", "if_false": "if false is empty",
               "other_explanation": "other explanation is empty",
               "rough_size_vs_fee": "rough size against the fee is empty",
               "rough_size_source": "rough size source is empty", "sources": "sources is empty"}


@pytest.mark.parametrize("field", list(EMPTY_WORDS))
@pytest.mark.parametrize("empty", [None, "", "   "])
def test_planted_empty_field(world, field, empty):
    if field == "sources" and empty is not None:
        empty = []
    refuse_add(world, full_card(**{field: empty}), EMPTY_WORDS[field])


@pytest.mark.parametrize("bad", ["2.5", "about two costs", True, False])
def test_planted_rough_size_that_is_no_number(world, bad):
    refuse_add(world, full_card(rough_size_vs_fee=bad), "rough size against the fee is not a number")


@pytest.mark.parametrize("bad", ["nan", "inf", "-inf"])
def test_planted_rough_size_that_is_not_finite(world, bad):
    card = toml_text(full_card(rough_size_vs_fee=None)) + f"rough_size_vs_fee = {bad}\n"
    refuse_add(world, card, "rough size against the fee is not a number")


def test_known_whole_number_rough_size_is_stored_as_float(world):
    world.must_add(full_card(rough_size_vs_fee=3))
    assert world.rows()[0]["rough_size_vs_fee"] == 3.0


@pytest.mark.parametrize("source", [{"link": "https://x.org/b"}, {"link": "https://x.org/b", "verified": "yes"}])
def test_planted_source_with_no_verified_mark(world, source):
    card = full_card(sources=[{"link": "https://x.org/a", "verified": True}, source])
    refuse_add(world, card, "source https://x.org/b has no verified mark")


def test_planted_card_that_is_not_toml(world):
    before = world.snapshot()
    code, out, err = world.add("mechanism = = broken\n")
    assert code == 2 and out == "" and err.startswith("REFUSED: ") and err.count("\n") == 1
    assert world.snapshot() == before


def test_planted_same_as_that_is_not_in_the_pool(world):
    world.must_add(full_card())
    refuse_add(world, full_card(same_as="I0009", what_is_new="all of it"), "idea I0009 is not in the pool")


@pytest.mark.parametrize("status", RESULTS)
@pytest.mark.parametrize("new", [None, "", "  "])
def test_planted_repeat_with_nothing_new(world, status, new):
    world.must_add(full_card())
    world.must_status("I0001", status, 9, "D152")
    refuse_add(world, full_card(same_as="I0001", what_is_new=new),
               f"idea I0001 already has a result {status}: say what is new")


def test_planted_look_alike_just_under_at_and_over_the_line(world):
    world.must_add(full_card(mechanism="Alpha bravo, charlie DELTA echo"))
    # 4 shared of 6 words, 0.667; capitals and commas do not count, and a word said twice counts once
    words = "looks like idea I0001: name same_as"
    refuse_add(world, full_card(mechanism="alpha Bravo charlie-delta foxtrot alpha"), words)
    # 3 shared of 5 words, 0.6 exactly
    refuse_add(world, full_card(mechanism="alpha bravo charlie"), words)
    # 4 shared of 7 words, 0.571
    assert world.must_add(full_card(mechanism="alpha bravo charlie delta golf hotel")) == "I0002"


def test_planted_look_alike_names_the_closest_and_the_lowest_on_a_tie(world):
    world.must_add(full_card(mechanism="a1 a2 a3 a4 a5 a6"))
    world.must_add(full_card(mechanism="a1 a2 a3 a4 a5 b6 b7 b8 b9", same_as="I0001"))
    refuse_add(world, full_card(mechanism="a1 a2 a3 a4 a5 b6 b7 b8"), "looks like idea I0002: name same_as")
    world.must_add(full_card(mechanism="a1 a2 a3 a4 a5 a6", same_as="I0001"))
    refuse_add(world, full_card(mechanism="a1 a2 a3 a4 a5 a6"), "looks like idea I0001: name same_as")


def test_planted_look_alike_line_comes_from_settings(world):
    world.save_settings({**world.settings, "look_alike": 0.9})
    world.must_add(full_card(mechanism="a b c d e"))
    assert world.must_add(full_card(mechanism="a b c d f")) == "I0002"


def test_planted_status_of_an_idea_that_is_not_there(world):
    world.must_add(full_card())
    refuse_status(world, "idea I0002 is not in the pool", "I0002", "IN WALK", 2, "D152")


@pytest.mark.parametrize("status", ["new", "DONE", "IN_WALK", ""])
def test_planted_status_not_one_of_the_five(world, status):
    world.must_add(full_card())
    refuse_status(world, f"status {status} is not one of NEW, IN WALK, SHOWN, NOT SHOWN, CANNOT TELL",
                  "I0001", status, 2, "D152")


@pytest.mark.parametrize("step", [0, 15, -1])
def test_planted_step_outside_1_to_14(world, step):
    world.must_add(full_card())
    refuse_status(world, f"step {step} is outside 1 to 14", "I0001", "IN WALK", step, "D152")


@pytest.mark.parametrize("link", [
    "21.10", "21.1000", "1.100", "21.24", "0.79", "10.1111", "5.5", "21.555", "21.77", "21.66", "21.400",
    "D15", "D1520", "D777", "D778", "D888", "d152", "/no/such/file.md", "the night of 10 Dec"])
def test_planted_link_that_points_at_nothing(world, link):
    world.must_add(full_card())
    refuse_status(world, f"result link {link} is not a path, a plan entry or a decision id",
                  "I0001", "SHOWN", 14, link)


def test_planted_add_and_status_outside_seal(world):
    world.must_add(full_card())
    before = world.snapshot()
    for done in (world.add(full_card(**FOURTH), sealed=False),
                 world.status("I0001", "IN WALK", 2, "D152", sealed=False)):
        assert done[0] == 2 and "not run under strategy_receipt seal" in done[2]
    assert world.snapshot() == before


@pytest.mark.parametrize("key", ["pool_dir", "ledger_dir", "plans_file", "decisions_file", "provenance_path",
                                 "receipt_lib", "look_alike"])
def test_planted_settings_key_missing(world, key):
    world.save_settings({k: v for k, v in world.settings.items() if k != key})
    before = world.snapshot()
    assert world.add(full_card())[0] == 2
    assert world.snapshot() == before


def test_planted_no_settings_and_no_pool_folder(tmp_path):
    w = World(tmp_path)
    assert w.add(full_card())[0] == 2
    assert not w.pool.exists()
    (w.conf / "settings.parquet").unlink()
    assert w.run("init")[0] == 2
    assert not w.pool.exists()


# ---------- check: one planted fault each ----------

def stray_file(w):
    (w.pool / "notes.md").write_text("by hand", encoding="utf-8")


def hidden_file(w):
    (w.pool / ".DS_Store").write_text("x", encoding="utf-8")


def changed_part(w):
    part = w.parts()[1]
    row = w.rows()[1]
    row["status"] = "SHOWN"
    pq.write_table(pa.Table.from_pylist([row], schema=pa.schema(list(COLUMNS.items()))), part)


def missing_stamp(w):
    w.stamp_of(w.parts()[1]).unlink()


def stamp_by_hand(w, part, program):
    """One stamp file in the ledger form of PROVENANCE_V1_0, written without the tool."""
    old = w.stamps()[0][0]
    with pq.ParquetFile(old) as pf:
        schema = pf.schema_arrow
        row = pf.read(columns=schema.names).to_pylist()[0]
    row.update(output_path=str(part), output_fp=fp16(part), program_path=str(program), program_fp=fp16(program),
               time_utc=datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0))
    pq.write_table(pa.Table.from_pylist([row], schema=schema), w.ledger / f"stamp_hand_{part.stem}.parquet")


def foreign_stamp(w):
    part = w.parts()[1]
    w.stamp_of(part).unlink()
    other = w.root / "other_writer.py"
    other.write_text("x = 1\n", encoding="utf-8")
    stamp_by_hand(w, part, other)


def lost_last_part(w):
    w.parts()[-1].unlink()


def gap_in_parts(w):
    part = w.parts()[1]
    w.stamp_of(part).unlink()
    part.unlink()


def gap_in_ids(w):
    row = {**w.rows()[-1], "idea_id": "I0005"}
    part = w.pool / f"part_{len(w.parts()) + 1}.parquet"
    pq.write_table(pa.Table.from_pylist([row], schema=pa.schema(list(COLUMNS.items()))), part)
    stamp_by_hand(w, part, tool_file())


@pytest.mark.parametrize("fault", [stray_file, hidden_file, changed_part, missing_stamp, foreign_stamp,
                                   lost_last_part, gap_in_parts, gap_in_ids])
def test_planted_fault_that_check_must_find(world, fault):
    for card in (SEED_A, SEED_B, SEED_C):
        world.must_add(full_card(**card))
    code, out, _ = world.run("check")
    assert code == 0 and "PASS" in out and "FAIL" not in out
    fault(world)
    before = world.snapshot()
    code, out, _ = world.run("check")
    assert code == 1 and "FAIL" in out and "PASS" not in out
    assert world.snapshot() == before


def test_known_check_of_an_empty_pool_passes(world):
    code, out, _ = world.run("check")
    assert code == 0 and "PASS" in out and "FAIL" not in out


# ---------- random inputs, beside a plain dictionary ----------

TEXT = st.text(st.characters(exclude_categories=("Cc", "Cs", "Zl", "Zp")), min_size=1, max_size=30).map(
    str.strip).filter(bool)
MOVES = st.lists(st.tuples(st.booleans(), st.integers(0, 99), st.sampled_from(STATUSES), st.integers(1, 14),
                           st.sampled_from(["21.100", "21.241", "D152"])), min_size=1, max_size=7)
QUIET = settings(max_examples=20, deadline=None, suppress_health_check=list(HealthCheck))


@QUIET
@given(MOVES)
def test_property_pool_equals_a_plain_dictionary_after_every_command(moves):
    with tempfile.TemporaryDirectory() as folder:
        w = World(folder).init()
        model = {}
        before = {}
        for k, (is_add, which, status, step, link) in enumerate(moves):
            if is_add or not model:
                card = full_card(mechanism=f"u{k}a u{k}b u{k}c", rough_size_vs_fee=float(which))
                idea = f"I{len(model) + 1:04d}"
                assert w.must_add(card) == idea
                model[idea] = (card["mechanism"], float(which), "NEW", 1, None)
            else:
                idea = sorted(model)[which % len(model)]
                w.must_status(idea, status, step, link)
                model[idea] = (*model[idea][:2], status, step, link)
            got = {i: (r["mechanism"], r["rough_size_vs_fee"], r["status"], r["step_reached"], r["result_link"])
                   for i, r in w.latest().items()}
            assert got == model
            now = w.snapshot()
            assert {p: now[p] for p in before} == before
            before = now
        assert w.run("check")[0] == 0


@QUIET
@given(TEXT, TEXT, TEXT, TEXT, TEXT, st.booleans(),
       st.floats(allow_nan=False, allow_infinity=False, min_value=-1e6, max_value=1e6).map(lambda x: round(x, 4)))
def test_property_a_status_row_keeps_every_card_field(mech, false, other, source, link, verified, size):
    with tempfile.TemporaryDirectory() as folder:
        w = World(folder).init()
        w.must_add({"mechanism": mech, "if_false": false, "other_explanation": other, "rough_size_vs_fee": size,
                    "rough_size_source": source, "sources": [{"link": link, "verified": verified}]})
        w.must_status("I0001", "CANNOT TELL", 5, "D152")
        want = [mech, false, other, size, source, f"{link} | {'verified' if verified else 'not verified'}", None, None]
        for row in w.rows():
            assert [row[c] for c in CARD_COLUMNS] == want


WORDS = st.lists(st.sampled_from([f"w{n}" for n in range(8)]), min_size=3, max_size=8)


@QUIET
@given(WORDS, WORDS)
def test_recount_look_alike_by_exact_fractions(one, two):
    union = len(set(one) | set(two))
    like = Fraction(len(set(one) & set(two)), union) >= Fraction(3, 5)
    with tempfile.TemporaryDirectory() as folder:
        w = World(folder).init()
        w.must_add(full_card(mechanism=" ".join(one)))
        if like:
            refuse_add(w, full_card(mechanism=", ".join(two)), "looks like idea I0001: name same_as")
        else:
            assert w.must_add(full_card(mechanism=", ".join(two))) == "I0002"


def test_recount_ideas_in_pool_by_counting_ids_in_the_files(world):
    for k, idea in enumerate(["add", "add", "I0001", "add", "I0003", "I0001"]):
        if idea == "add":
            world.must_add(full_card(mechanism=f"v{k}x v{k}y v{k}z"))
        else:
            world.must_status(idea, "IN WALK", k + 1, "D152")
        numbers = [r["value"] for r in world.receipt() if r["kind"] == "number"]
        assert numbers == [float(len({r["idea_id"] for r in world.rows()}))]


# ---------- speed ----------

def test_speed_one_add_to_a_pool_of_three_hundred_parts(world):
    world.must_add(full_card(mechanism="first idea of them all"))
    row = world.rows()[0]
    schema = pa.schema(list(COLUMNS.items()))
    for n in range(2, 301):
        one = {**row, "idea_id": f"I{n:04d}", "mechanism": f"p{n}a p{n}b p{n}c"}
        pq.write_table(pa.Table.from_pylist([one], schema=schema), world.pool / f"part_{n}.parquet")
    took = []
    for k in range(3):
        start = time.perf_counter()
        code, out, err = world.add(full_card(mechanism=f"q{k}a q{k}b q{k}c"))
        took.append(time.perf_counter() - start)
        assert code == 0, (out, err)
    assert min(took) < 1.0


# ---------- the real files ----------

@pytest.fixture
def real_world(tmp_path):
    """The plans file, the decisions file and the receipt edition the lab uses; only the pool is in a temp folder."""
    return World(tmp_path, plans=PLANS, decisions=DECISIONS, lib=RECEIPT_LIB).init()


def test_real_example_1_with_the_lab_files(real_world):
    seed(real_world, CARDS_FILE)
    assert_seeded(real_world, CARDS_FILE)
    assert real_world.run("check")[0] == 0


def test_real_links_by_a_separate_read(real_world):
    real_world.must_add(full_card())
    ids = re.findall(r"^(D\d+)\t", DECISIONS.read_text(encoding="utf-8"), re.M)
    heads = re.findall(r"^#+ +(\d+\.\d+) ", PLANS.read_text(encoding="utf-8"), re.M)
    dated = re.findall(r"^(\d+\.\d+) \(20", PLANS.read_text(encoding="utf-8"), re.M)
    assert len(ids) > 150 and heads and dated
    for link in (ids[0], "D152", ids[-1], heads[0], heads[-1], dated[0], dated[-1], "21.241"):
        real_world.must_status("I0001", "IN WALK", 2, link)
        assert real_world.latest()["I0001"]["result_link"] == link
    for link in ("D999999", "0.79", "10.1111"):
        refuse_status(real_world, f"result link {link} is not a path, a plan entry or a decision id",
                      "I0001", "IN WALK", 2, link)
