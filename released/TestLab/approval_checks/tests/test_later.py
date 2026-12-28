"""approval_checks: the check later. Tests before the code (T2); claims C2, C8 to C16, C18. Planted bases, rules and reader."""
import random
import shutil
import time

import helpers_ac as H
import pytest

LINES = ["same", "hindsight", "not live", "outside files"]
NOON = H.day_s("2026-03-10") + 43200
NAN = float("nan")


@pytest.fixture
def lab(tmp_path):
    return H.Lab(tmp_path)


def base_rows(moments):
    """Rows a second before, at and after each moment; the sizes are all different powers, so any one more is seen."""
    rows = []
    for t in moments:
        rows += [{"coin": "AAA", "t": t + d, "size": 1.0 + len(rows) + i} for i, d in enumerate((-1, 0, 1))]
    return rows


def seen(rows, t, key="t"):
    """The recount of what may be seen at t: rows known strictly before it."""
    sizes = [r["size"] for r in rows if r[key] is not None and r[key] < t]
    return {"n_seen": float(len(sizes)), "total": float(sum(sizes))}


def plain(lab, moments=None, change=None):
    """T, one base and the plain rule: picked at even minutes. change(i, row) may alter T's row i. Returns T's rows."""
    moments = moments or [NOON + 60 * i for i in range(6)]
    base = base_rows(moments)
    rows = []
    for i, t in enumerate(moments):
        row = {"coin": "AAA", "t": t, "picked": t % 120 == 0, **seen(base, t)}
        rows.append(change(i, row) if change else row)
    H.plant(lab.in_ / "T.parquet", rows)
    H.plant(lab.in_ / "bases" / "sizes.parquet", base)
    lab.rule(H.PLAIN)
    return rows


def simple(lab, body, rows, flag=None):
    """T as given, a small base, and a rule of this body."""
    H.plant(lab.in_ / "T.parquet", rows)
    H.plant(lab.in_ / "bases" / "sizes.parquet", [{"coin": "AAA", "t": NOON - 999, "size": 1.0}])
    lab.rule(body, flag=flag)


def two(**more):
    """One picked and one refused moment with the same other columns."""
    return [{"coin": "AAA", "t": NOON, "picked": True, **more}, {"coin": "AAA", "t": NOON + 1, "picked": False, **more}]


PICK = f"picked=t == {NOON}"


# ---------- the same on cut data (C8, C9) ----------

def test_known_c8_a_clean_rule_passes(lab):
    plain(lab)
    said = lab.later()
    lab.is_pass(said, "later")
    got = lab.rows("later")
    assert list(got) == LINES
    assert [got[x]["value"] for x in LINES] == [100.0, 0.0, 0.0, 0.0]
    assert [got[x]["limit"] for x in LINES] == [100.0, 0.0, 0.0, 0.0]


def test_known_c13_the_whole_command(lab):
    plain(lab)
    before = {**H.prints(lab.in_), **H.prints(lab.root / "rule")}
    lab.is_pass(lab.later(how=H.run), "later")
    assert {**H.prints(lab.in_), **H.prints(lab.root / "rule")} == before
    assert len(list((lab.out / "provenance").glob("*.parquet"))) == 1


def test_planted_c2_example_3_one_later_row_in_the_base(lab):
    """T's row 2 was ranked against one base row after its moment (the row at t + 1)."""
    base = base_rows([NOON + 60 * i for i in range(6)])
    late = next(r for r in base if r["t"] == NOON + 121)
    rows = plain(lab, change=lambda i, r: {**r, "n_seen": r["n_seen"] + 1, "total": r["total"] + late["size"]} if i == 2 else r)
    said = lab.later()
    lab.is_fail(said, "later", "same")
    assert "1 of 6 moments differ" in said.out, said
    assert str(rows[2]["t"]) in said.out and "AAA" in said.out and "n_seen" in said.out
    assert lab.rows("later")["same"]["value"] == pytest.approx(100 * 5 / 6)


@pytest.mark.parametrize("at", [0, 1])
def test_planted_c9_the_row_at_the_moment_itself_is_later(lab, at):
    """T ranked against the base row stamped t itself: strictly before, so it is a difference, picked or refused."""
    base = base_rows([NOON + 60 * i for i in range(6)])
    own = next(r for r in base if r["t"] == NOON + 60 * at)
    plain(lab, change=lambda i, r: {**r, "total": r["total"] + own["size"]} if i == at else r)
    said = lab.later()
    lab.is_fail(said, "later", "same")
    assert "1 of 6 moments differ" in said.out


def test_cutoff_c9_known_t_stands_before_t(lab):
    """known_t cuts, not t; a row with an empty known_t is never handed on; a base with only t is cut by t."""
    base = [{"coin": "AAA", "t": NOON - 900, "known_t": NOON - 1, "size": 1.0},
            {"coin": "AAA", "t": NOON - 900, "known_t": NOON, "size": 2.0},
            {"coin": "AAA", "t": NOON - 900, "known_t": NOON + 1, "size": 4.0},
            {"coin": "AAA", "t": NOON - 900, "known_t": None, "size": 8.0},
            {"coin": "AAA", "t": NOON + 900, "known_t": NOON - 5, "size": 16.0}]
    simple(lab, H.PLAIN, [{"coin": "AAA", "t": t, "picked": t % 120 == 0, **seen(base, t, "known_t")}
                          for t in (NOON, NOON + 60, NOON + 1)])
    H.plant(lab.in_ / "bases" / "sizes.parquet", base)
    lab.is_pass(lab.later(), "later")


def test_known_c9_every_base_is_cut(lab):
    """Two tables, a string column kept, the names kept."""
    simple(lab, '''
x, y = pq.read_table(a.bases + "/one.parquet"), pq.read_table(a.bases + "/two.parquet")
give(picked=x.num_rows > 1, x="".join(x["w"].to_pylist()), y=y.num_rows)
''', [{"coin": "AAA", "t": NOON, "picked": False, "x": "a", "y": 2},
      {"coin": "BBB", "t": NOON + 10, "picked": True, "x": "ab", "y": 3}])
    H.plant(lab.in_ / "bases" / "one.parquet", [{"t": NOON - 1, "w": "a"}, {"t": NOON + 9, "w": "b"}, {"t": NOON + 10, "w": "c"}])
    H.plant(lab.in_ / "bases" / "two.parquet", [{"known_t": NOON - 2 + i} for i in range(3)] + [{"known_t": NOON + 50}])
    lab.is_pass(lab.later(), "later")


def test_known_c8_the_rule_gets_its_call(lab):
    """--coin, --t and LAB_CUT_S = t."""
    simple(lab, '''
import os
give(picked=a.coin == "AAA", c=a.coin, s=t, cut=int(float(os.environ["LAB_CUT_S"])))
''', [{"coin": c, "t": NOON + i, "picked": c == "AAA", "c": c, "s": NOON + i, "cut": NOON + i}
      for i, c in enumerate(("AAA", "BBB", "AAA", "BBB"))])
    lab.is_pass(lab.later(), "later")


@pytest.mark.parametrize(("mine", "given", "ok"), [
    (1.0, "1.0 + 5e-10", True), (1.0, "1.0 + 1e-8", False), (1.0, "1.0 - 1e-8", False),
    (None, "float('nan')", True), (NAN, "float('nan')", True), (None, "None", True),
    (1.0, "float('nan')", False), (None, "1.0", False), ("up", "'up'", True), ("up", "'down'", False),
    (True, "True", True), (True, "False", False), (3, "3", True), (3, "4", False)])
def test_known_c8_equal_within_a_billionth_or_both_empty(lab, mine, given, ok):
    simple(lab, f"give({PICK}, reading={given})\n", two(reading=mine))
    said = lab.later()
    if ok:
        lab.is_pass(said, "later")
    else:
        lab.is_fail(said, "later", "same")
        assert "2 of 2 moments differ" in said.out and "reading" in said.out


def test_planted_c8_a_pick_that_turns_is_a_difference(lab):
    simple(lab, f"give(picked=True, n={NOON})\n", two(n=NOON))
    said = lab.later()
    lab.is_fail(said, "later", "same")
    assert "1 of 2 moments differ" in said.out and "picked" in said.out


def test_known_c8_a_column_not_given_is_named(lab):
    simple(lab, f"give({PICK}, n=1.0)\n", two(n=1.0, lonely_column=5.0))
    said = lab.later()
    lab.is_pass(said, "later")
    assert [x for x in said.lines if "lonely_column" in x and "not compared" in x], said


@pytest.mark.parametrize(("picked", "refused", "run"), [(2, 5, 4), (3, 1, 4), (2, 2, 4)])
def test_known_c8_every_picked_and_as_many_refused(lab, picked, refused, run):
    """The rule's reading is never T's, so every moment run differs."""
    rows = [{"coin": "AAA", "t": NOON + i, "picked": i < picked, "x": 1.0} for i in range(picked + refused)]
    simple(lab, f"give(picked=t < {NOON + picked}, x=2.0)\n", rows)
    said = lab.later()
    lab.is_fail(said, "later", "same")
    assert f"{run} of {run} moments differ" in said.out, said
    assert lab.rows("later")["same"]["value"] == 0.0


def test_property_c8_the_seed_draws_the_refused(lab):
    """Half of 40 refused rows differ, 5 are drawn: one seed gives one answer, in any order of T; seeds give different ones."""
    rows = [{"coin": "AAA", "t": NOON + i, "picked": i < 5, "x": 1.0 if i < 5 or i % 2 else 3.0} for i in range(45)]
    simple(lab, f"give(picked=t < {NOON + 5}, x=1.0)\n", rows)
    first = lab.later().out
    H.plant(lab.in_ / "T.parquet", random.Random(1).sample(rows, len(rows)))
    assert lab.later().out == first
    answers = {first}
    for seed in ("1", "2", "3"):
        lab.set(SEED=seed)
        answers.add(lab.later().out)
    assert len(answers) > 1, answers


def test_chance_c8_shuffled_readings_fail(lab):
    """The nearest thing to chance (answers.toml): the readings of T moved one moment on must FAIL."""
    rows = plain(lab)
    moved = [{**r, "n_seen": rows[i - 1]["n_seen"], "total": rows[i - 1]["total"]} for i, r in enumerate(rows)]
    H.plant(lab.in_ / "T.parquet", moved)
    said = lab.later()
    lab.is_fail(said, "later", "same")
    assert "6 of 6 moments differ" in said.out


# ---------- the cut reader (C9) ----------

READ_ALL = '''
sys.path.insert(0, FLAG)
import numpy as np
import onefmt_open as O

D = 20260310
give(
    picked=t % 2 == 0,
    read=float(np.isfinite(O.read("A1.S01", "v", D, ["AAA", "BBB"])).sum()),
    last=float(np.nanmax(np.append(O.read("A1.S01", "v", D, ["AAA"]), 0.0))),
    text=float(sum(w is not None and w != "" for w in O.text("C1.S01", D, ["AAA"]).ravel())),
    at=float(np.isfinite(O.at("B1.S01", D, ["AAA"], 300)["v"]).sum()),
    at_text=float(sum(w is not None and w != "" for w in O.at("B1.S01", D, ["AAA"], 300)["text"].ravel())),
    band=float((O.band("A1.S01", D, ["AAA"]) == 24).sum()),
    bins=float(len(O.price_bins(D, ["AAA"])["AAA"]["te"])),
    bins_px=float(np.isfinite(O.price_bins(D, ["AAA"], fields=("te", "px"))["AAA"]["px"]).sum()),
    close=float(np.isfinite(O.minute_close(D, "AAA").to_numpy(float)).sum()),
    slim=float(len(O.slim("AAA"))),
    coins=" ".join(O.COINS), step=float(O.step("A1.S01", D)), kind=O.kind("B1.S01", D))
'''


def may_see(second):
    """The recount of what the planted reader may show at this second of 10 March 2026: steps at k x 60 s, ends at or before."""
    steps = min(1440, second // 60 + 1) if second >= 0 else 0
    ends = max(0, min(second, 86400))
    fives = min(288, second // 300 + 1) if second >= 0 else 0
    return {"read": 2.0 * steps, "last": float(steps), "text": float(steps), "at": float(fives), "at_text": float(fives),
            "band": float(steps), "bins": float(ends // 3), "bins_px": float(ends // 3), "close": float(ends // 60),
            "slim": float(ends // 60), "coins": "AAA BBB", "step": 60.0, "kind": "ROWS"}


def test_known_c9_the_reader_gives_nothing_stamped_after_the_moment(lab):
    """At a step, a second before and after one, at the day's two edges, and on the day before and after."""
    d0 = H.day_s("2026-03-10")
    spots = [43200, 43199, 43201, 0, -1, -86400, 86400, 86399, 200000]
    simple(lab, READ_ALL, [{"coin": "AAA", "t": d0 + s, "picked": (d0 + s) % 2 == 0, **may_see(s)} for s in spots],
           flag=str(lab.reader.parent))
    lab.set(SEED="3")
    said = lab.later()
    lab.is_pass(said, "later")


@pytest.mark.parametrize("loads", [
    "sys.path.insert(0, FLAG)\nimport onefmt_open as O\n",
    "import onefmt_open as O\n",
    "sys.path.append(FLAG)\nimport importlib\nO = importlib.import_module('onefmt_open')\n",
    "import importlib.util as u\ns = u.spec_from_file_location('mine', FLAG + '/onefmt_open.py')\n"
    "O = u.module_from_spec(s)\ns.loader.exec_module(O)\n",
    "import runpy\nclass O:\n    read = staticmethod(runpy.run_path(FLAG + '/onefmt_open.py')['read'])\n"])
def test_planted_c9_a_leak_by_any_way_to_the_reader_is_no_pass(lab, loads):
    """T holds the day's last value, after the moment: a rule that gets it, however it loads the reader, must not pass."""
    body = loads + f"give({PICK}, last=float(O.read('A1.S01', 'v', 20260310, ['AAA'])[0, -1]))\n"
    simple(lab, body, two(last=1440.0), flag=str(lab.reader.parent))
    said = lab.later()
    assert said.code == 1 and said.last != "PASS", said
    assert lab.results("later")["same"] != "PASS"


UNCUT = {"pct": "O.pct('PCT24', 20260310)", "words": "O.words('AAA')", "liqmap": "O.liqmap('AAA')",
         "liqmap_steps": "O.liqmap_steps('AAA')", "fresh_call": "O.fresh_call('AAA')", "_dy": "O._dy"}


@pytest.mark.parametrize("name", UNCUT)
def test_planted_c12_a_call_that_cannot_be_cut(lab, name):
    """The rule hides the refusal and gives T's own answer: still CANNOT TELL, naming the call."""
    simple(lab, f'''
sys.path.insert(0, FLAG)
import onefmt_open as O
try:
    {UNCUT[name]}
except BaseException:
    pass
give({PICK}, n=1.0)
''', two(n=1.0), flag=str(lab.reader.parent))
    said = lab.later()
    assert said.code == 1 and said.last.startswith("CANNOT TELL (") and name in said.last, said
    got = lab.rows("later")["same"]
    assert (got["result"], got["value"]) == ("CANNOT TELL", None)


# ---------- files opened outside (C11, C9) ----------

OPENERS = {
    "open": "with open(FLAG, 'rb') as f:\n    f.read()\n",
    "Path": "from pathlib import Path\nPath(FLAG).read_bytes()\n",
    "os.open": "import os\nos.close(os.open(FLAG, os.O_RDONLY))\n",
    "pq.read_table": "pq.read_table(FLAG)\n",
    "pq.ParquetFile": "pq.ParquetFile(FLAG).read()\n",
    "dataset": "import pyarrow.dataset as ds\nds.dataset(FLAG).to_table()\n",
    "memory_map": "pa.memory_map(FLAG).read()\n",
    "OSFile": "pa.OSFile(FLAG).read()\n",
    "pandas": "import pandas as pd\npd.read_parquet(FLAG)\n",
    "duckdb": "import duckdb\nduckdb.sql(f\"select * from '{FLAG}'\").fetchall()\n",
    "hidden": "try:\n    pq.read_table(FLAG)\nexcept BaseException:\n    pass\n",
    "thread": "import threading\nw = threading.Thread(target=lambda: open(FLAG, 'rb').read())\nw.start()\nw.join()\n",
}


@pytest.mark.parametrize("how", OPENERS)
def test_planted_c11_a_file_outside_is_named(lab, how):
    """Open, read natively or in a thread: an outside file is never a PASS, and the file is named."""
    outside = H.plant(lab.root / "elsewhere" / "answers.parquet", [{"x": 1}])
    simple(lab, OPENERS[how] + f"give({PICK}, n=1.0)\n", two(n=1.0), flag=str(outside))
    said = lab.later()
    lab.is_fail(said, "later", "outside files")
    assert "answers.parquet" in said.out, said
    assert lab.rows("later")["outside files"]["value"] >= 1


@pytest.mark.parametrize("which", ["T.parquet", "bases/sizes.parquet"])
def test_planted_c11_the_whole_tables_are_outside(lab, which):
    simple(lab, f"pq.read_table(FLAG)\ngive({PICK}, n=1.0)\n", two(n=1.0), flag=str(lab.in_ / which))
    said = lab.later()
    lab.is_fail(said, "later", "outside files")
    assert which.split("/")[-1] in said.out


def test_planted_c11_a_program_the_rule_starts(lab):
    simple(lab, f"import subprocess\nsubprocess.run(['/bin/echo', 'x'])\ngive({PICK}, n=1.0)\n", two(n=1.0))
    lab.is_fail(lab.later(), "later", "outside files")


def test_planted_c12_the_readers_own_files_read_past_it(lab):
    simple(lab, f"open(FLAG).read()\ngive({PICK}, n=1.0)\n", two(n=1.0), flag=str(lab.reader.parent / "words.tsv"))
    said = lab.later()
    assert said.code == 1 and said.last.startswith("CANNOT TELL ("), said


def test_known_c11_the_rules_own_program_is_not_outside(lab):
    """A module beside the rule, the system's time zones and libraries: the program, not its data."""
    H.put(lab.root / "rule" / "my_help.py", "VALUE = 1.0\n")
    simple(lab, f"import json, zoneinfo\nimport pandas\nimport my_help\nzoneinfo.ZoneInfo('Europe/Berlin')\n"
                f"give({PICK}, n=my_help.VALUE)\n", two(n=1.0))
    lab.is_pass(lab.later(), "later")


# ---------- hindsight and not live (C11) ----------

def test_planted_c11_a_column_named_hindsight_in_t(lab):
    simple(lab, f"give({PICK}, n=1.0)\n", two(n=1.0, size_hindsight=2.0))
    said = lab.later()
    lab.is_fail(said, "later", "hindsight")
    assert "size_hindsight" in said.out and lab.rows("later")["hindsight"]["value"] == 1.0


def test_planted_c11_hindsight_and_not_live_in_a_base(lab):
    simple(lab, f"give({PICK}, n=1.0)\n", two(n=1.0))
    H.plant(lab.in_ / "bases" / "other.parquet", [{"t": NOON - 5, "hindsight_rank": 1.0, "live": x} for x in (True, False, False)])
    said = lab.later()
    lab.is_fail(said, "later", "hindsight", "not live")
    assert "hindsight_rank" in said.out and "other" in said.out
    assert lab.rows("later")["not live"]["value"] == 2.0
    assert lab.rows("later")["same"]["result"] == "PASS"


def test_known_c11_live_rows_pass(lab):
    simple(lab, f"give({PICK}, n=1.0)\n", two(n=1.0))
    H.plant(lab.in_ / "bases" / "other.parquet", [{"t": NOON - 5, "live": True}])
    lab.is_pass(lab.later(), "later")


# ---------- what cannot be told (C12, C13) ----------

@pytest.mark.parametrize("picked", [True, False])
def test_planted_c12_no_picked_or_no_refused_row(lab, picked):
    simple(lab, "give(picked=FLAG)\n", [{"coin": "AAA", "t": NOON + i, "picked": picked} for i in range(2)], flag=picked)
    said = lab.later()
    assert said.code == 1 and said.last.startswith("CANNOT TELL ("), said
    assert lab.rows("later")["same"]["result"] == "CANNOT TELL"


NO_ANSWER = {"nothing written": "pass\n", "it breaks": "raise SystemExit(5)\n", "an error": "1 / 0\n",
             "a column T has not": f"give({PICK}, n=1.0, other_column=2.0)\n"}


@pytest.mark.parametrize("name", NO_ANSWER)
def test_planted_c12_a_rule_with_no_answer(lab, name):
    simple(lab, NO_ANSWER[name], two(n=1.0))
    said = lab.later()
    assert said.code == 1 and said.last.startswith("CANNOT TELL ("), said
    got = lab.rows("later")["same"]
    assert (got["result"], got["value"]) == ("CANNOT TELL", None)
    if name == "a column T has not":
        assert "other_column" in said.last


def test_planted_c13_a_fail_is_said_first_in_later(lab):
    """The rule gives no answer (same: CANNOT TELL) and T holds a hindsight column: FAIL (hindsight)."""
    simple(lab, "pass\n", two(n=1.0, hindsight_x=1.0))
    said = lab.later()
    assert said.code == 1 and said.last == "FAIL (hindsight)", said
    got = lab.rows("later")
    assert got["hindsight"]["result"] == "FAIL" and got["same"]["result"] == "CANNOT TELL"
    assert got["same"]["value"] is None


# ---------- the control (C10) ----------

PASS_ALL = '''"""A cut reader broken on purpose: the planted reader as it is."""
import importlib.util
_s = importlib.util.spec_from_file_location("planted_reader", "PATH_HERE")
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__")})
'''


def broken_copy(lab, name, text):
    """A copy of src with one file of src/child changed on purpose (ARCHITECTURE.md 12.3: a cut broken on purpose)."""
    assert H.PROGRAM.is_file(), "no program"
    home = lab.root / "copy"
    shutil.copytree(H.PROGRAM.parent, home / "src")
    assert (home / "src" / "child" / name).is_file()
    H.put(home / "src" / "child" / name, text)
    return lambda *argv: H.run(*argv, program=home / "src" / H.PROGRAM.name)


@pytest.mark.parametrize("broken", ["cut_reader.py", "sitecustomize.py"])
def test_planted_c10_a_cut_that_is_not_made_is_a_fault(lab, broken):
    """A reader handed on uncut, or a child with neither cut nor hook: exit 3, nothing written, never a PASS."""
    plain(lab)
    text = PASS_ALL.replace("PATH_HERE", str(lab.reader)) if broken == "cut_reader.py" else "# nothing\n"
    said = lab.later(how=broken_copy(lab, broken, text))
    assert said.code == 3 and said.err.strip(), said
    assert "PASS" not in said.out
    lab.nothing()


def test_known_c10_the_copy_unbroken_passes(lab):
    """The copy itself works, so the fault above is the broken cut."""
    plain(lab)
    home = lab.root / "copy"
    assert H.PROGRAM.is_file(), "no program"
    shutil.copytree(H.PROGRAM.parent, home / "src")
    lab.is_pass(lab.later(how=lambda *argv: H.run(*argv, program=home / "src" / H.PROGRAM.name)), "later")


# ---------- refused calls (C15) ----------

def test_planted_c15_a_base_with_no_time(lab):
    plain(lab)
    H.plant(lab.in_ / "bases" / "other.parquet", [{"coin": "AAA", "size": 1.0}])
    lab.is_refused(lab.later())


@pytest.mark.parametrize("column", ["coin", "t", "picked"])
def test_planted_c15_a_column_of_t_missing(lab, column):
    rows = plain(lab)
    H.plant(lab.in_ / "T.parquet", [{k: v for k, v in r.items() if k != column} for r in rows])
    lab.is_refused(lab.later())


@pytest.mark.parametrize("what", ["picked is a number", "two rows of one key", "t from June", "base from June", "no rule",
                                  "bases not a folder", "no picks"])
def test_planted_c15_later_refused(lab, what):
    rows = plain(lab)
    more = {}
    if what == "picked is a number":
        H.plant(lab.in_ / "T.parquet", [{**r, "picked": int(r["picked"])} for r in rows])
    elif what == "two rows of one key":
        H.plant(lab.in_ / "T.parquet", [*rows, rows[0]])
    elif what == "t from June":
        H.plant(lab.in_ / "T.parquet", [*rows, {**rows[0], "t": H.JUNE}])
    elif what == "base from June":
        H.plant(lab.in_ / "bases" / "more.parquet", [{"t": NOON, "x": 1}, {"t": H.JUNE, "x": 1}])
    elif what == "no rule":
        more = {"rule": lab.root / "none.py"}
    elif what == "bases not a folder":
        more = {"bases": lab.in_ / "T.parquet"}
    else:
        more = {"picks": lab.in_ / "none.parquet"}
    lab.is_refused(lab.later(**more))


# ---------- speed (C18) ----------

def test_speed_c18_later_for_300_moments_under_ten_minutes(lab):
    """Forty moments, four children at a time: their part of ten minutes is 80 s."""
    moments = [NOON + 60 * i for i in range(40)]
    plain(lab, moments)
    start = time.perf_counter()
    said = lab.later()
    took = time.perf_counter() - start
    lab.is_pass(said, "later")
    assert took < 600 * 40 / 300, took


def test_speed_c18_the_children_run_at_the_same_time(lab):
    """Eight moments whose rule waits 1 s: one at a time is over 8 s more than none; four at a time well under."""
    rows = [{"coin": "AAA", "t": NOON + i, "picked": i < 4, "n": 1.0} for i in range(8)]
    simple(lab, f"import time\ntime.sleep(1)\ngive(picked=t < {NOON + 4}, n=1.0)\n", rows)
    start = time.perf_counter()
    lab.is_pass(lab.later(), "later")
    four = time.perf_counter() - start
    lab.set(CHILDREN="1")
    start = time.perf_counter()
    lab.is_pass(lab.later(), "later", 2)
    one = time.perf_counter() - start
    assert one > 8.0 and four < one - 3.0, (one, four)
