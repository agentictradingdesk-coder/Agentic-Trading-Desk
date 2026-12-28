"""T3 extra tests for reading_finder (tester4, 2026-12-10): each small function's exact answer and exact refusal."""
import argparse
import importlib
import pathlib

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

rf = importlib.import_module("reading_finder")
ROW = {"lookup_path": "/a/lookup.py", "receipt_lib": "/a/receipt.py", "last_allowed_day": "2026-05-31"}
ODD = "the lookup printed a line this tool does not know: "
FIND = ["find", "--words", "w", "--scope", "coin", "--run-last-day", "2026-05-31"]


def why(fn, *args):
    """The whole text of the refusal."""
    with pytest.raises(rf.Refused) as stop:
        fn(*args)
    return str(stop.value)


def blank(**cells):
    return {**dict.fromkeys(rf.SCHEMA.names), **cells}


def save(folder, **columns):
    pq.write_table(pa.table({k: pa.array(v, pa.string()) for k, v in columns.items()}), folder / "settings.parquet")


def script(folder, *lines):
    path = folder / "planted.py"
    path.write_text("\n".join(("import sys", *lines)) + "\n")
    return str(path)


# ---------- settings ----------

def test_extra_sv_settings(tmp_path):
    path = tmp_path / "settings.parquet"
    assert why(rf.load_settings, tmp_path) == f"settings missing: {path}"
    save(tmp_path, lookup_path=["/a"])
    assert why(rf.load_settings, tmp_path) == "settings key missing: receipt_lib, last_allowed_day"
    save(tmp_path, **{k: [v, v] for k, v in ROW.items()})
    assert why(rf.load_settings, tmp_path) == f"settings must hold one row, not 2: {path}"
    save(tmp_path, **{**{k: [v] for k, v in ROW.items()}, "lookup_path": [""], "receipt_lib": [None]})
    assert why(rf.load_settings, tmp_path) == "settings key empty: lookup_path, receipt_lib"
    save(tmp_path, **{k: [v] for k, v in ROW.items()}, note=["more"])
    assert rf.load_settings(tmp_path) == ROW


# ---------- the modules and the lookup ----------

def test_extra_sv_load_module(tmp_path):
    path = script(tmp_path, "X = 5")
    mod = rf.load_module("planted_name", path)
    assert (mod.X, mod.__name__, mod.__file__) == (5, "planted_name", path)
    gone = str(tmp_path / "gone.py")
    assert why(rf.load_module, "n", gone) == f"file missing: {gone}"
    text = tmp_path / "words.txt"
    text.write_text("words\n")
    assert why(rf.load_module, "n", str(text)) == f"not a python file: {text}"


def test_extra_sv_register_paths(tmp_path):
    names = [str(tmp_path / n) for n in ("reading_finder_lookup", "b", "c", "d")]
    path = script(tmp_path, "import pathlib", "H = pathlib.Path(__file__).parent", "METRICS = str(H / __name__)",
                  "METRICS2 = str(H / 'b')", "TRAPS = str(H / 'c')", "CATALOGS = [str(H / 'd'), METRICS]")
    assert why(rf.register_paths, path) == "register file missing: " + ", ".join(names)
    for n in names:
        pathlib.Path(n).write_text("x\n")
    assert rf.register_paths(path) == names


def test_extra_sv_ask_lookup(tmp_path):
    path = script(tmp_path, "print('== A.B  ' + str(sys.flags.dont_write_bytecode) + '|'.join(sys.argv[1:]))")
    assert rf.ask_lookup(path, ["--grep", "two words"], "w") == [blank(code="A.B", name="1--grep|two words")]
    path = script(tmp_path, "print('nothing matched')")
    assert rf.ask_lookup(path, [], "my words") == [rf.missing_row(None, "my words")]


@pytest.mark.parametrize("lines, text", [
    (["sys.stderr.write('a one\\n  the last  \\n \\n')", "sys.exit(4)"], "the lookup ended with 4: the last"),
    (["sys.exit(1)"], "the lookup ended with 1: nothing on its stderr"),
    (["sys.stderr.write('odd words\\n')", "print(' ')"], "the lookup printed nothing: odd words"),
    ([], "the lookup printed nothing: nothing on its stderr"),
])
def test_extra_sv_ask_lookup_refuses(tmp_path, lines, text):
    assert why(rf.ask_lookup, script(tmp_path, *lines), [], "w") == text


# ---------- the print as rows ----------

def test_extra_sv_parse():
    new = {"status": "NOT FOUND", "usable": False, "why_excluded": "NEW: w"}
    assert rf.parse("nothing matched\n", "w") == rf.parse("nothing matched", "w") == [blank(**new)]
    text = ("== A.B  a  name\n   STATUS: ONE: two\n   UNIT: \n   RULE: x: y\n== NO: NOT FOUND in z\n== C  \n"
            "== D  e: NOT FOUND in z\n")
    assert rf.parse(text, "w") == [blank(code="A.B", name="a  name", status="ONE: two", flag="RULE: x: y"),
                                   blank(code="NO", **new), blank(code="C"), blank(code="D", name="e: NOT FOUND in z")]


@pytest.mark.parametrize("text, line", [
    ("   STATUS: before any reading", "STATUS: before any reading"),
    ("== A", "== A"),
    ("==   no code ", "==   no code"),
    ("== A  b\n    STATUS: four spaces", "STATUS: four spaces"),
    ("== A  b\nxx STATUS: no indent", "xx STATUS: no indent"),
    ("== A  b\n   STATUS", "STATUS"),
    ("== A  b\n   STATUS: x\n   STATUS: y", "STATUS: y"),
    ("== A  b\n   STOP: x\n   RULE: y", "RULE: y"),
    ("== A  b\n\n", ""),
])
def test_extra_sv_parse_refuses(text, line):
    assert why(rf.parse, text, "w") == ODD + line


# ---------- the split ----------

def test_extra_sv_is_day():
    assert [rf.is_day(x) for x in ("20260531", "2026053", "202605311", "2026053x", "²²²²²²²²", "", None)] == \
        [True] + [False] * 6


@pytest.mark.parametrize("cells, text", [
    ({}, None),
    ({"flag": "STOP: a: b", "status": "x"}, "a: b"),
    ({"flag": "RULE: STOP: x"}, None),
    ({"flag": "CAUTION: not in the nightly build", "status": "S"}, "S"),
    ({"flag": "CAUTION: not in the nightly build"}, "CAUTION: not in the nightly build"),
    ({"flag": "CAUTION: x: never the basis of a claim"}, "x: never the basis of a claim"),
    ({"status": "NO_CARD x", "may_use": "NONE: x"}, "NO_CARD"),
    ({"card": "NO_CARD x", "may_use": "NONE: x"}, "NO_CARD"),
    ({"card": "NO_CARD x"}, None),
    ({"may_use": "NONE: x"}, None),
    ({"card": "see NO_CARD", "may_use": "NONE"}, None),
    ({"first_day": "20260601"}, "no day inside the run: FIRST DAY 20260601"),
    ({"first_day": "20260531"}, None),
    ({"first_day": "tomorrow"}, None),
])
def test_extra_sv_reason(cells, text):
    row = blank(**cells)
    assert rf.reason(row, "20260531") == text
    done = rf.judge(row, "coin", "20260531")
    assert (done["usable"], done["why_excluded"]) == (text is None, text)


@pytest.mark.parametrize("last, to", [("20260601", "20260531"), ("20260531", "20260531"), ("20260530", "20260530"),
                                      ("still running", "still running"), (None, None)])
def test_extra_sv_judge_runs_to(last, to):
    row = blank(code="A", scope_text="per coin", last_day=last)
    want = {**row, "usable": True, "scope_match": True, "runs_to": to}
    assert rf.judge(row, "coin", "20260531") == want
    assert rf.judge(row, "market", "20260531") == {**want, "scope_match": False}


def test_extra_sv_judge_leaves_a_missing_reading():
    row = rf.missing_row("A", "w")
    assert rf.judge(row, "coin", "20260531") == row


def test_extra_sv_merged():
    a, b, c = ({"code": x, "n": i} for i, x in enumerate("ABA"))
    assert rf.merged([b, a], [c, {"code": None}]) == [b, a, {"code": None}]


# ---------- the writers ----------

class Recorder:
    """A receipt that keeps every call."""

    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        return lambda *args: self.calls.append((name, *args))


def test_extra_sv_write_receipt():
    late = rf.judge(blank(code="L", first_day="20260601"), "coin", "20260531")
    rows = [rf.judge(blank(code="A"), "coin", "20260531"), late, rf.missing_row("N", "w")]
    receipt = Recorder()
    rf.write_receipt(receipt, ["/x", "/y"], rows, 2, "2026-05-31")
    table = next(c for c in receipt.calls if c[0] == "table")
    assert table[1] == "readings" and table[2].schema == rf.SCHEMA and table[2].to_pylist() == rows
    assert [c for c in receipt.calls if c is not table] == [
        ("input", "/x", "register"), ("input", "/y", "register"), ("scope", [], [], 0),
        ("left_out", "rule", "readings that start after the run last day 2026-05-31", 1,
         "FIRST DAY is after the run last day"),
        ("number", "found", 2, "readings", 2, None), ("number", "usable", 1, "readings", 3, None), ("done",)]


@pytest.mark.parametrize("cells, line", [
    ({"usable": True}, "USABLE - | ? to ?"),
    ({"usable": True, "code": "A", "name": "n  m", "status": "S\x0bT", "first_day": "1", "runs_to": "2", "flag": "F"},
     "USABLE A n m | S T | 1 to 2 | F"),
    ({"usable": False, "code": "A", "name": "n", "status": "S", "flag": "F", "why_excluded": "W"},
     "EXCLUDED A n | S | W"),
])
def test_extra_sv_shown(cells, line):
    assert rf.shown(blank(**cells)) == line


# ---------- the command ----------

def test_extra_sv_parse_args():
    a = rf.parse_args([*FIND, "--code", "A", "B", "--code", "C", "--settings", "/s"])
    assert vars(a) == {"command": "find", "words": "w", "scope": "coin", "run_last_day": "2026-05-31",
                       "code": ["A", "B", "C"], "settings": "/s"}
    a = rf.parse_args(FIND)
    home = pathlib.Path(str(rf.__file__)).resolve().parents[1]
    assert (a.code, a.settings) == ([], str(home / "settings"))


@pytest.mark.parametrize("argv, text", [
    ([], "the following arguments are required: command"),
    (["find"], "the following arguments are required: --words, --scope, --run-last-day"),
    ([*FIND, "--sett", "/s"], "unrecognized arguments: --sett /s"),
    ([*FIND, "--code"], "argument --code: expected at least one argument"),
    (["--hel"], "the following arguments are required: command"),
])
def test_extra_sv_parse_args_refuses(argv, text):
    assert why(rf.parse_args, argv) == text


def test_extra_sv_help_names_the_tool(capsys):
    with pytest.raises(SystemExit):
        rf.parse_args(["-h"])
    assert "reading_finder" in capsys.readouterr().out.split("\n")[0].split()


@pytest.mark.parametrize("cells, text", [
    ({"words": " "}, "words are empty"),
    ({"scope": "planet"}, "scope is not coin or market: planet"),
    ({"run_last_day": "soon"}, "run last day is not a date YYYY-MM-DD: soon"),
    ({"run_last_day": "20260531"}, "run last day is not a date YYYY-MM-DD: 20260531"),
    ({"run_last_day": "2026-06-01"}, "run last day 2026-06-01 is after 2026-05-31"),
    ({"code": ["A", " "]}, "a code is empty"),
])
def test_extra_sv_check_args(cells, text):
    good = {"words": "w", "scope": "coin", "run_last_day": "2026-05-31", "code": ["A"]}
    rf.check_args(argparse.Namespace(**good), "2026-05-31")
    assert why(rf.check_args, argparse.Namespace(**{**good, **cells}), "2026-05-31") == text
    assert why(rf.check_args, argparse.Namespace(**good), "bad") == "last_allowed_day is not a date YYYY-MM-DD: bad"


def test_extra_sv_run_find(tmp_path, monkeypatch, capsys):
    save(tmp_path, **{k: [v] for k, v in ROW.items()})
    receipt, loaded, asked = Recorder(), [], []
    receipt.open_receipt = lambda: receipt

    def load(name, path):
        loaded.append((name, path))
        return receipt

    def ask(lookup, args, words):
        asked.append((lookup, args, words))
        if args == ["C"]:
            return [blank(code="C", last_day="20270101")]
        return [rf.missing_row(None, words), blank(code="A", first_day="20260601"), blank(code="B")]

    monkeypatch.setattr(rf, "load_module", load)
    monkeypatch.setattr(rf, "register_paths", lambda lookup: [lookup + ".tsv"])
    monkeypatch.setattr(rf, "ask_lookup", ask)
    rf.run_find(rf.parse_args([*FIND, "--code", "C", "--settings", str(tmp_path)]))
    assert loaded == [("reading_finder_receipt", "/a/receipt.py")]
    assert asked == [("/a/lookup.py", ["--grep", "w"], "w"), ("/a/lookup.py", ["C"], "w")]
    inputs = [c[1] for c in receipt.calls if c[0] == "input"]
    assert inputs == ["/a/lookup.py", "/a/lookup.py.tsv"]
    rows = next(c[2] for c in receipt.calls if c[0] == "table").to_pylist()
    assert [(r["code"], r["usable"], r["runs_to"]) for r in rows] == [
        ("B", True, None), ("C", True, "20260531"), (None, False, None), ("A", False, None)]
    assert ("number", "found", 2, "readings", 2, None) in receipt.calls
    assert capsys.readouterr().out.split("\n") == [
        "USABLE B | ? to ?", "USABLE C | ? to 20260531", "EXCLUDED - | NOT FOUND | NEW: w",
        "EXCLUDED A | no day inside the run: FIRST DAY 20260601", ""]


def test_extra_sv_main(monkeypatch, capsys):
    seen = []
    monkeypatch.setattr(rf, "run_find", lambda a: seen.append(a.words))
    monkeypatch.setattr(rf.sys, "argv", ["reading_finder", *FIND])
    assert rf.main() == 0 and rf.main([]) == 2 and rf.main(FIND) == 0 and seen == ["w", "w"]
    assert capsys.readouterr().err == "REFUSED: the following arguments are required: command\n"


@pytest.mark.parametrize("fault, code, text", [
    (rf.Refused("one\ntwo"), 2, "REFUSED: one two\n"),
    (OSError("disk"), 3, "FAILED: OSError: disk\n"),
    (ValueError("value"), 3, "FAILED: ValueError: value\n"),
    (AttributeError("name"), 3, "FAILED: AttributeError: name\n"),
])
def test_extra_sv_main_faults(monkeypatch, capsys, fault, code, text):
    def fail(_):
        raise fault

    monkeypatch.setattr(rf, "run_find", fail)
    assert rf.main(FIND) == code
    said = capsys.readouterr()
    assert (said.out, said.err) == ("", text)
