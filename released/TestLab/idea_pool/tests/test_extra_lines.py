"""Extra tests of idea_pool (T3): the refusal and failure branches, and the exact texts, beside the locked tests."""
import argparse
import hashlib
import io
import re
import types
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from test_idea_pool import COLUMNS, FOURTH, SEED_A, SEED_B, SEED_C, World, call_main, full_card, toml_text


@pytest.fixture
def pool_world(tmp_path):
    return World(tmp_path).init()


@pytest.fixture
def tool():
    import idea_pool

    return idea_pool


def says(done, code, text):
    assert done == (code, "", text)


def refuse_card(w, card, words):
    before = w.snapshot()
    says(w.add(card), 2, f"REFUSED: {words}\n")
    assert w.snapshot() == before


def put_part(w, number, rows):
    table = pa.Table.from_pylist(rows, schema=pa.schema(list(COLUMNS.items())))
    pq.write_table(table, w.pool / f"part_{number}.parquet")


def a_row(**over):
    row = {"idea_id": "I0001", "mechanism": "m", "if_false": "f", "other_explanation": "o", "rough_size_vs_fee": 1.0,
           "rough_size_source": "s", "sources": "l | verified", "status": "NEW", "step_reached": 1,
           "result_link": None, "same_as": None, "what_is_new": None, "written_at": "2026-12-10T00:00:00Z"}
    return {**row, **over}


# ---------- the command line ----------

STATUS_FLAGS = {"--id": "I0001", "--status": "NEW", "--step": "1", "--result-link": "D152"}


@pytest.mark.parametrize("flag", list(STATUS_FLAGS))
def test_extra_status_needs_every_flag(pool_world, flag):
    argv = [x for k, v in STATUS_FLAGS.items() if k != flag for x in (k, v)]
    says(pool_world.run("status", *argv), 2, f"REFUSED: the following arguments are required: {flag}\n")


def test_extra_wrong_commands_are_refused_in_one_line(pool_world):
    says(pool_world.run("add"), 2, "REFUSED: the following arguments are required: --card\n")
    says(pool_world.run("show", "--bogus"), 2, "REFUSED: unrecognized arguments: --bogus\n")
    says(call_main([]), 2, "REFUSED: the following arguments are required: cmd\n")
    argv = [x for k, v in {**STATUS_FLAGS, "--step": "x"}.items() for x in (k, v)]
    says(pool_world.run("status", *argv), 2, "REFUSED: argument --step: invalid int value: 'x'\n")


def test_extra_no_flag_may_be_shortened(pool_world):
    says(call_main(["init", "--sett", "x"]), 2, "REFUSED: unrecognized arguments: --sett x\n")
    assert pool_world.run("--hel", "init")[0] == 2


def test_extra_help_names_the_tool():
    code, out, err = call_main(["--help"])
    assert (code, err) == (0, "") and out.startswith("usage: idea_pool ")


def test_extra_say_is_one_line(tool, capsys):
    tool.say("FAILED", "one\ntwo")
    assert capsys.readouterr().err == "FAILED: one two\n"


# ---------- settings ----------

def test_extra_settings_texts(pool_world):
    w, path = pool_world, pool_world.conf / "settings.parquet"
    w.save_settings({k: v for k, v in w.settings.items() if k not in ("ledger_dir", "look_alike")})
    says(w.run("show"), 2, f"REFUSED: settings miss ledger_dir, look_alike: {path}\n")
    for key, bad in (("look_alike", "0.6"), ("look_alike", 1), ("pool_dir", ""), ("plans_file", 5)):
        w.save_settings({**w.settings, key: bad})
        says(w.run("show"), 2, f"REFUSED: settings hold no good {key}: {path}\n")
    pq.write_table(pa.table({k: [v, v] for k, v in w.settings.items()}), path)
    says(w.run("show"), 2, f"REFUSED: settings must hold one row: {path}\n")
    path.write_bytes(b"not parquet at all")
    code, out, err = w.run("show")
    assert (code, out) == (2, "") and err.startswith(f"REFUSED: settings cannot be read: {path}: ")
    assert "None" not in err
    path.unlink()
    says(w.run("show"), 2, f"REFUSED: settings missing: {path}\n")


def test_extra_settings_beside_src_are_the_default(pool_world, tool, monkeypatch):
    home = pool_world.root / "home"
    (home / "src").mkdir(parents=True)
    (home / "settings").mkdir()
    pq.write_table(pa.table({k: [v] for k, v in pool_world.settings.items()}), home / "settings" / "settings.parquet")
    monkeypatch.setattr(tool, "THIS_FILE", home / "src" / "idea_pool.py")
    assert tool.load_settings(None) == pool_world.settings
    assert call_main(["show"]) == (0, "", "")


def test_extra_folders_must_be_there(tmp_path):
    w = World(tmp_path)
    for name in ("show", "check"):
        says(w.run(name), 2, f"REFUSED: pool_dir is not there, run init first: {w.pool}\n")
    w.pool.mkdir()
    for name in ("show", "check"):
        says(w.run(name), 2, f"REFUSED: ledger_dir is not there, run init first: {w.ledger}\n")


def test_extra_module_that_is_not_there(pool_world, tool):
    w = pool_world
    gone = w.root / "gone.py"
    w.save_settings({**w.settings, "receipt_lib": str(gone)})
    refuse_card(w, full_card(), f"strategy_receipt is not there: {gone}")
    w.save_settings({**w.settings, "provenance_path": str(gone)})
    refuse_card(w, full_card(), f"provenance is not there: {gone}")
    says(w.run("check"), 2, f"REFUSED: provenance is not there: {gone}\n")
    words = w.root / "words.txt"
    words.write_text("x = 1\n", encoding="utf-8")
    with pytest.raises(tool.Refused, match=f"^lib cannot be imported: {re.escape(str(words))}$"):
        tool.load_module(str(words), "lib")


def test_extra_module_is_run_under_its_name(tool, tmp_path):
    path = tmp_path / "some.py"
    path.write_text("HERE = __name__\n", encoding="utf-8")
    assert tool.load_module(str(path), "lib").HERE == "lib"


# ---------- the pool as stored ----------

@pytest.mark.parametrize("rows", [[], [a_row(), a_row(idea_id="I0002")]])
def test_extra_part_that_does_not_hold_one_row(pool_world, rows):
    put_part(pool_world, 1, [a_row()])
    put_part(pool_world, 2, rows)
    words = "FAILED: the pool cannot be read: a part does not hold one row\n"
    says(pool_world.run("show"), 3, words)
    says(pool_world.run("check"), 3, words)


def test_extra_two_rows_and_none_is_still_not_one_row_each(pool_world):
    put_part(pool_world, 1, [a_row(), a_row(idea_id="I0002")])
    put_part(pool_world, 2, [])
    says(pool_world.run("show"), 3, "FAILED: the pool cannot be read: a part does not hold one row\n")


def test_extra_part_with_an_empty_field(pool_world):
    put_part(pool_world, 1, [a_row()])
    put_part(pool_world, 2, [a_row(mechanism=None, step_reached=None)])
    says(pool_world.run("show"), 3, "FAILED: the pool cannot be read: part_2 has no mechanism, step_reached\n")


def test_extra_part_that_is_not_parquet(pool_world):
    (pool_world.pool / "part_1.parquet").write_bytes(b"rubbish")
    code, out, err = pool_world.run("show")
    assert (code, out) == (3, "") and err.startswith("FAILED: ") and err.count("\n") == 1


def test_extra_names_that_are_not_parts(pool_world):
    for name in ("part_0.parquet", "part_01.parquet", "xpart_1.parquet", "part_1.parquet.bak", "part_1xparquet"):
        (pool_world.pool / name).write_bytes(b"x")
    (pool_world.pool / "part_2.parquet").mkdir()
    assert pool_world.run("show") == (0, "", "")
    code, out, _ = pool_world.run("check")
    assert (code, out.splitlines()[-1]) == (1, "FAIL: 0 ideas, 0 parts, 6 faults")


def test_extra_id_number_and_next_id(tool):
    assert [tool.id_number(i) for i in ("I0007", "I12345", "I007", "I0007x", "x", "")] == [7, 12345, 0, 0, 0, 0]
    assert tool.next_id({}) == "I0001"
    assert tool.next_id({"I0002": (1, {}), "I0009": (2, {}), "odd": (3, {})}) == "I0010"
    assert tool.next_id({"I9999": (1, {})}) == "I10000"


# ---------- the card ----------

@pytest.mark.parametrize(("field", "words"), [
    ("mechanism", "mechanism"), ("if_false", "if false"), ("other_explanation", "other explanation"),
    ("rough_size_source", "rough size source"), ("same_as", "same_as"), ("what_is_new", "what_is_new")])
def test_extra_field_that_is_not_text(pool_world, field, words):
    refuse_card(pool_world, full_card(**{field: 5}), f"{words} is not text")


@pytest.mark.parametrize(("sources", "words"), [
    ('"https://x.org"', "sources is not a list of link and verified"),
    ("5", "sources is not a list of link and verified"),
    ('["https://x.org"]', "source https://x.org has no verified mark"),
    ('["  "]', "sources is empty"),
    ('[{link = " ", verified = true}]', "sources is empty"),
    ("[{verified = true}]", "sources is empty"),
    ("[{link = 5, verified = true}]", "source 5 is not text"),
    ('[{link = "a", verified = true}, {link = 7, verified = false}]', "source 7 is not text"),
])
def test_extra_sources_of_a_wrong_form(pool_world, sources, words):
    refuse_card(pool_world, toml_text(full_card(sources=None)) + f"sources = {sources}\n", words)


def test_extra_rough_size_too_long_for_a_float(pool_world):
    refuse_card(pool_world, full_card(rough_size_vs_fee=10 ** 400), "rough size against the fee is not a number")


def test_extra_rough_size_of_zero_or_below_is_a_number(pool_world):
    pool_world.must_add(full_card(**SEED_A, rough_size_vs_fee=0))
    pool_world.must_add(full_card(**SEED_B, rough_size_vs_fee=-1.5))
    assert [r["rough_size_vs_fee"] for r in pool_world.rows()] == [0.0, -1.5]


def test_extra_card_that_is_not_there(pool_world):
    code, out, err = pool_world.run("add", "--card", "/no/such/card.toml")
    assert (code, out) == (2, "") and err.startswith("REFUSED: card cannot be read: /no/such/card.toml: ")
    assert "None" not in err


def test_extra_blank_same_as_is_stored_as_none(pool_world):
    pool_world.must_add(full_card(same_as=" ", what_is_new=""))
    row = pool_world.rows()[0]
    assert (row["same_as"], row["what_is_new"]) == (None, None)


def test_extra_mechanisms_of_no_words_never_look_alike(pool_world, tool):
    pool_world.must_add(full_card(mechanism="!!!"))
    assert pool_world.must_add(full_card(mechanism="???")) == "I0002"
    assert tool.word_set("One_two, THREE!") == {"one", "two", "three"}


# ---------- links ----------

def test_extra_decisions_file_with_no_id_column(pool_world):
    w = pool_world
    w.must_add(full_card())
    path = Path(w.settings["decisions_file"])
    path.write_text("utc\twords\nx\tD152\n", encoding="utf-8")
    says(w.status("I0001", "SHOWN", 2, "D152"), 3, f"FAILED: the decisions file has no column id: {path}\n")


def test_extra_id_may_be_the_last_column_and_bytes_may_be_odd(pool_world):
    w = pool_world
    w.must_add(full_card())
    Path(w.settings["decisions_file"]).write_bytes(b"utc\tid\n\xff\tD1\nshort\nx\tD152\n")
    Path(w.settings["plans_file"]).write_bytes(b"\xff odd\n# 21.100 head\n")
    for link in ("D152", "D1", "21.100"):
        w.must_status("I0001", "SHOWN", 2, link)
    for link in ("short", "utc", "x"):
        assert w.status("I0001", "SHOWN", 2, link)[0] == 2


def test_extra_files_are_read_as_utf8_with_bad_bytes_replaced(tool, monkeypatch):
    seen = []

    def fake_open(path, **kw):
        seen.append((path, kw))
        return io.StringIO("id\nD1\n")

    monkeypatch.setattr(tool, "open", fake_open, raising=False)
    assert tool.decision_has("d", "D1") and not tool.plan_has("p", "1.1")
    want = {"encoding": "utf-8", "errors": "replace"}
    assert seen == [("d", want), ("p", want)]


# ---------- the writers ----------

class FakeProvenance:
    def __init__(self, taken=False, print_now=None):
        self.taken, self.print_now, self.stamps = taken, print_now, []

    def write_new(self, table, path):
        if self.taken:
            raise FileExistsError(path)
        pq.write_table(table, path)

    def fingerprint(self, path):
        return self.print_now or hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]

    def stamp(self, *args):
        self.stamps.append(args)


def write_with(tool, monkeypatch, tmp_path, fake):
    asked = []

    def fake_load(path, name):
        asked.append((path, name))
        return fake

    monkeypatch.setattr(tool, "load_module", fake_load)
    table = pa.Table.from_pylist([a_row()], schema=tool.SCHEMA)
    conf = {"provenance_path": "prov.py", "pool_dir": str(tmp_path), "ledger_dir": "ledger"}
    try:
        tool.write_part(conf, 7, table, "source")
    finally:
        assert asked == [("prov.py", "provenance")]


def test_extra_part_taken_by_another_write(tool, monkeypatch, tmp_path):
    fake = FakeProvenance(taken=True)
    with pytest.raises(tool.Failed, match="^part_7 was taken by another write: run it again$"):
        write_with(tool, monkeypatch, tmp_path, fake)
    assert fake.stamps == []


def test_extra_part_not_written_whole_is_not_stamped(tool, monkeypatch, tmp_path):
    fake = FakeProvenance(print_now="0" * 16)
    with pytest.raises(tool.Failed, match="^part_7 was not written whole$"):
        write_with(tool, monkeypatch, tmp_path, fake)
    assert fake.stamps == []


def test_extra_stamp_of_a_whole_part(tool, monkeypatch, tmp_path):
    fake = FakeProvenance()
    write_with(tool, monkeypatch, tmp_path, fake)
    ((ledger, path, program, version, run_id, sources),) = fake.stamps
    assert (ledger, path, program) == ("ledger", tmp_path / "part_7.parquet", tool.THIS_FILE)
    assert (version, sources) == ("V0.1", ["source"])
    assert re.fullmatch(r"part_7:[0-9]{16,}", run_id)


def test_extra_receipt_calls(tool):
    calls = []

    class Receipt:
        def __getattr__(self, name):
            return lambda *args: calls.append((name, args))

    table = pa.table({"x": [1]})
    tool.stage_receipt(Receipt(), "file", "card", table, 4)
    assert calls == [("input", ("file", "card")), ("scope", ([], [], 1)), ("nothing_left_out", ()),
                     ("table", ("idea row", table)), ("number", ("ideas in pool", 4, "ideas", None, None)),
                     ("done", ())]


# ---------- show and check, to the letter ----------

def test_extra_show_to_the_letter(pool_world):
    w = pool_world
    w.must_add(full_card(**SEED_A))
    w.must_add(full_card(**SEED_B, same_as="I0001"))
    w.must_status("I0001", "CANNOT TELL", 7, "D152")
    assert w.run("show") == (0, f"I0001 | CANNOT TELL | step 7 | D152 | {SEED_A['mechanism']}\n"
                                f"I0002 | NEW | step 1 | no result link | {SEED_B['mechanism']}\n", "")
    row = w.latest()["I0002"]
    want = "".join(f"{k}: {'none' if row[k] is None else row[k]}\n" for k in COLUMNS)
    assert "result_link: none\nsame_as: I0001\nwhat_is_new: none\n" in want
    assert w.run("show", "--id", "I0002") == (0, want, "")
    says(w.run("show", "--id", "I0009"), 2, "REFUSED: idea I0009 is not in the pool\n")
    says(w.run("show", "--id", ""), 2, "REFUSED: idea  is not in the pool\n")


def test_extra_check_to_the_letter(pool_world):
    w = pool_world
    for card in (SEED_A, SEED_B, SEED_C, FOURTH):
        w.must_add(full_card(**card))
    w.must_status("I0001", "IN WALK", 2, "D152")
    assert w.run("check") == (0, "PASS: 4 ideas, 5 parts, 0 faults\n", "")
    one, two, three, four, five = w.parts()
    (w.pool / "notes.md").write_text("x", encoding="utf-8")
    (w.pool / "a.md").write_text("x", encoding="utf-8")
    w.stamp_of(one).unlink()
    pq.write_table(pa.Table.from_pylist([a_row(idea_id="I0002")], schema=pa.schema(list(COLUMNS.items()))), two)
    four.unlink()
    lines = ["not a part of the pool: a.md", "not a part of the pool: notes.md", "part_1.parquet has no stamp",
             "part_2.parquet changed after its stamp", f"stamped but not in the pool: {four}",
             "part numbers do not run from 1 with no gap", "FAIL: 3 ideas, 4 parts, 6 faults"]
    assert w.run("check") == (1, "".join(f"{x}\n" for x in lines), "")
    three.unlink()
    out = w.run("check")[1].splitlines()
    assert out[-1] == "FAIL: 2 ideas, 3 parts, 7 faults"
    assert out[4:7] == [f"stamped but not in the pool: {p}" for p in (three, four)] + [lines[5]]
    two.unlink()
    put_part(w, 2, [a_row(idea_id="I0005")])
    assert "idea ids do not run from 1 with no gap" in w.run("check")[1].splitlines()
    assert five.exists()


def stamp(path, time, program="/x/idea_pool.py", fp="f"):
    return {"output_path": path, "time_utc": time, "program_path": program, "output_fp": fp}


def test_extra_only_the_newest_stamps_count(tool):
    faults = tool.stamp_faults
    old_bad = stamp("/p/a", 1, program="/x/other.py", fp="g")
    good = stamp("/p/a", 2)
    assert faults({"/p/a": "f"}, [good, old_bad]) == []
    assert faults({"/p/a": "f"}, [old_bad, good]) == []
    assert faults({"/p/a": "f"}, [good, stamp("/p/a", 3, fp="g")]) == ["a changed after its stamp"]
    assert faults({"/p/a": "f"}, [good, stamp("/p/a", 2, fp="g")]) == ["a changed after its stamp"]
    assert faults({"/p/a": "f"}, [stamp("/p/a", 2, fp="g"), good]) == ["a changed after its stamp"]
    other = ["a was stamped by another program"]
    assert faults({"/p/a": "f"}, [good, stamp("/p/a", 2, program="/x/other.py")]) == other
    assert faults({"/p/a": "f"}, [stamp("/p/a", 5, program="/x/other.py"), good]) == other
    assert faults({"/p/a": "f"}, []) == ["a has no stamp"]
    assert faults({}, [stamp("/p/b", 1), stamp("/p/a", 2)]) == [
        "stamped but not in the pool: /p/a", "stamped but not in the pool: /p/b"]


def test_extra_run_fault(tool):
    assert tool.run_fault([], "x") == tool.run_fault([2, 1], "x") == []
    for numbers in ([0], [2], [1, 1], [1, 3]):
        assert tool.run_fault(numbers, "x") == ["x do not run from 1 with no gap"]


def test_extra_status_faults_in_order(tool):
    ideas = {"I0001": (1, {})}

    def fault(idea, status, step):
        return tool.status_fault(argparse.Namespace(id=idea, status=status, step=step), ideas)

    assert fault("I0002", "bad", 0) == "idea I0002 is not in the pool"
    assert fault("I0001", "bad", 0) == "status bad is not one of NEW, IN WALK, SHOWN, NOT SHOWN, CANNOT TELL"
    assert fault("I0001", "NEW", 15) == "step 15 is outside 1 to 14"
    assert fault("I0001", "NEW", 1) is fault("I0001", "NEW", 14) is None


def test_extra_unexpected_errors_end_with_3(tool, monkeypatch):
    for error in (OSError("x"), ValueError("x"), pa.ArrowInvalid("x")):
        def run(_conf, _args, error=error):
            raise error

        monkeypatch.setattr(tool, "load_settings", lambda _folder: {})
        monkeypatch.setattr(tool, "RUNS", {"show": run, "add": run, "status": run})
        says(call_main(["show"]), 3, "FAILED: x\n")


def test_extra_module_with_no_loader(tool, monkeypatch, tmp_path):
    path = tmp_path / "some.py"
    path.write_text("x = 1\n", encoding="utf-8")
    monkeypatch.setattr(tool.importlib.util, "spec_from_file_location",
                        lambda *_args: types.SimpleNamespace(loader=None))
    with pytest.raises(tool.Refused, match="^lib cannot be imported: "):
        tool.load_module(str(path), "lib")
