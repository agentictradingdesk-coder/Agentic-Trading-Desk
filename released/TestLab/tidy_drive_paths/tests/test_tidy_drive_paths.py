"""T2 tests of tidy_drive_paths (tester, 2026-12-13), from ASK.md (request, design), SCOPE.md, answers.toml, decisions.toml
and ARCHITECTURE.md sections 5 to 7 and 10. Planted folders only; helpers in helpers_tdp.py.

Left out on purpose, because two sources differ (ops/tester/20261213T093640Z_inbox.md): a path with a READER while a root
cannot be read, and the record count on the search line when reader_skip_records is empty.
"""
import os
import re
import sys
import tempfile
import time
from unittest import mock

import pytest
from helpers_tdp import (H, P, R, T, checks_dir, kinds, need, newest, refusal, search, sha16, short, table, write, yes)
from hypothesis import HealthCheck, Phase, given, settings
from hypothesis import strategies as st

LOOK = "/zz/drive/lab/look"
REACH = ["/zz/drive"]
FEW = settings(max_examples=60, deadline=None, database=None, phases=(Phase.generate,),
               suppress_health_check=list(HealthCheck))
A, B, C, D, E, F, TREE = "a.py", "b.sh", "c.py", "d.py", "e.py", "f.sh", "TREE.tsv"


# ---------------- the three examples of the request ----------------

def example(lab, *names):
    """The ask's planted files under the planted drive; returns the asked folder and {name: file}."""
    home = os.path.join(lab.drv, "lab")
    look = R.folder(lab, "lab", "look")
    texts = {A: (lab.code, f'P = "{look}/minute/x.parquet"\n'),
             B: (lab.code, f"B={home}\nls $B/look\n"),
             C: (os.path.join(home, "tools"), 'open("../look/x.tsv")\n'),
             D: (lab.code, 'from base import BASE\nF = os.path.join(BASE, "look")\n'),
             E: (lab.code, 'n = row["look"]\nwords = ["look", "see"]\n'),
             F: (lab.code, f"B={home}_v5\nT=$B/look/minute\n"),
             TREE: (os.path.join(lab.code, "trees_daily"), f"path\tgb\n{look}\t1.0\n")}
    os.makedirs(os.path.join(home, "tools"), exist_ok=True)
    H.set_roots(lab, lab.code, os.path.join(home, "tools"))
    lab.toml_lines.append(f'reader_skip_records = ["{lab.code}/trees_daily"]')
    lab.write_toml()
    return look, {n: write(os.path.join(texts[n][0], n), texts[n][1]) for n in names}


def test_known_example1_three_readers_one_unsure():
    with R.planted() as lab:
        look, fp = example(lab, A, B, C, D, E, F, TREE)
        a = R.ask(lab, look)
        assert a.returncode == 1
        want = [(look, fp[A], "READER", "1"), (look, fp[B], "READER", "2"), (look, fp[C], "READER", "1"), (look, fp[D], "UNSURE", "2")]
        rows = table(lab)
        assert [(r["path"], r["reader"], r["kind"], r["line"]) for r in rows] == sorted(want)
        assert {r["sha16"] for r in rows} == {sha16(fp[n]) for n in (A, B, C, D)}
        assert {r["text"] for r in rows} == {f'P = "{look}/minute/x.parquet"', "ls $B/look", 'open("../look/x.tsv")',
                                             'F = os.path.join(BASE, "look")'}
        assert R.asked(lab)[look]["readers"] == "; ".join(sorted([fp[A], fp[B], fp[C]]) + ["UNSURE " + fp[D]])
        m = P.SEARCH_LINE.search(a.stdout)
        assert m and m.group(1, 2, 4) == ("2", "6", "0")
        assert [x for x in a.stdout.splitlines() if x.startswith("code search:")][0].endswith(" skipped, 1 record files left out")
        h = lab.run("hold", R.yes_notes(lab, look))
        assert h.returncode == 1 and lab.holds() == [] and os.path.isdir(look)
        assert refusal(h, look) == "code names it (" + "; ".join(sorted([fp[A], fp[B], fp[C]])) + ")"


def test_known_example2_unsure_refuses_until_its_readers_file_is_named():
    with R.planted() as lab:
        look, fp = example(lab, D, E, F, TREE)
        h = lab.run("hold", yes(lab, [(look, "")]))
        assert h.returncode == 1 and lab.holds() == []
        assert refusal(h, look) == "UNSURE: " + fp[D]
        assert short(lab) == [(D, "UNSURE", "2")]
        seen = newest(lab)
        h = lab.run("hold", yes(lab, [(look, seen)]))
        assert h.returncode == 0, h.stdout
        assert len(lab.holds()) == 1 and not os.path.isdir(look)
        row = lab.hold_rows()[0]
        assert list(row)[-2:] == ["keep", "unsure_seen"] and (row["status"], row["unsure_seen"]) == ("HELD", seen)


def test_planted_example3_no_yes_passes_a_reader_or_a_changed_file():
    with R.planted() as lab:
        look, fp = example(lab, A, B, C, D, E, F, TREE)
        R.ask(lab, look)
        y = yes(lab, [(look, newest(lab))])
        h = lab.run("hold", y)
        assert h.returncode == 1 and lab.holds() == []
        assert refusal(h, look) == "code names it (" + "; ".join(sorted([fp[A], fp[B], fp[C]])) + ")"
        for n in (A, B, C, E, F, TREE):
            os.remove(fp[n])
        with open(fp[D], "a", encoding="utf-8") as fh:
            fh.write("x = 1\n")
        h = lab.run("hold", y)
        assert h.returncode == 1 and lab.holds() == [] and os.path.isdir(look)
        assert refusal(h, look) == fp[D] + " changed after it was settled"


# ---------------- what a file's text means (design step 3), one file per form ----------------

SET = 'B = "/zz/drive/lab"\n'
SH = "B=/zz/drive/lab\n"
READERS = {                                                            # text -> the line that names the folder
    'P = "/zz/drive/lab/look"\n': 1, "P = '/zz/drive/lab/look/minute/x.parquet'\n": 1, "ls /zz/drive/lab/look/minute\n": 1,
    "# kept in /zz/drive/lab/look\n": 1, "x = 1\n\nP = '/zz/drive/lab/look'": 3,
    SH + "ls $B/look\n": 2, SH + "ls ${B}/look/x\n": 2, "export " + SH + "ls $B/look\n": 2, 'B="/zz/drive/lab"\nls "$B/look"\n': 2,
    SET + 'F = B + "/look"\n': 2, SET + 'F = f"{B}/look/a.npy"\n': 2, SET + 'F = os.path.join(B, "look")\n': 2,
    SET + 'F = os.path.join(B, "look", "a.npy")\n': 2, SET + 'F = Path(B) / "look"\n': 2, SET + 'F = Path(B).joinpath("look")\n': 2,
    'B = "/zz/drive"\nF = os.path.join(B, "lab", "look")\n': 2, "ls ${B:-/zz/drive/lab}/look\n": 1,
    "A=/zz/drive\nB=$A/lab\nls $B/look\n": 3, "A=/zz\nB=$A/drive\nC=$B/lab\nls $C/look\n": 4,
    "if x; then\n  B=/mnt/else\nelse\n  B=/zz/drive/lab\nfi\nls $B/look\n": 6,
    "see lab/look here\n": 1, "open('lab/look/x.tsv')\n": 1}          # tried from the drive root in reach
UNSURES = {
    'from base import BASE\nF = os.path.join(BASE, "look")\n': 2, 'F = BASE + "/look"\n': 1, 'F = f"{BASE}/look/x"\n': 1,
    "ls $B/look\n": 1, "ls ${B}/look\n": 1, 'F = Path(BASE) / "look"\n': 1, 'F = BASE.joinpath("look")\n': 1,
    "ls $B/lab/look\n": 1, 'F = os.path.join(BASE, "lab", "look")\n': 1, "ls $(base_of x)/look\n": 1,
    "B = find_base()\nF = os.path.join(B, 'look')\n": 2,
    "if x; then\n  B=/mnt/else\nelse\n  B=$UNSET\nfi\nls $B/look\n": 6,      # one value missing, the other gives another folder
    "".join(f"V{i}=$V{i + 1}\n" for i in range(9)) + "V9=/zz/drive/lab\nls $V0/look\n": 11,      # nine deep: past five
    'D = "/zz/drive/lab"\nfor n in ["look", "see"]:\n    read(n)\n': 2}                          # the parent is named
NOTHING = [
    'n = row["look"]\nwords = ["look", "see"]\n', "# the look of it\n", 'P = "/look"\n', 'P = "/other/lab/look"\n',
    'P = "x/look"\n', "ls other/look\n", 'P = "/zz/drive/lab/look2"\n', 'P = "/zz/drive/lab/look_old/x"\n',
    'P = "/zz/drive/lab/look.txt"\n', 'P = "/zz/drive/lab/look-x"\n', 'P = "/zz/drive/lab/MY_look"\n', 'F = BASE + "/look2"\n',
    "B=/zz/drive/lab_v5\nls $B/look/minute\n", 'B = "/mnt/else"\nF = os.path.join(B, "look")\n', "ls $B/other/look\n",
    'F = os.path.join(BASE, "other", "look")\n', 'P = "/zz/drive/lab"\n', "cd /zz; ls look\n"]


def test_known_every_written_form_gets_its_kind_and_line(tmp_path):
    want, texts = {}, {}
    for kind, forms in (("READER", READERS), ("UNSURE", UNSURES), (None, dict.fromkeys(NOTHING, 0))):
        for text, line in forms.items():
            fp = write(tmp_path / f"f{len(texts):03d}.py", text)
            texts[LOOK, fp] = text
            if kind:
                want[LOOK, fp] = (kind, line)
    got = kinds([LOOK], [tmp_path], reach=REACH)
    wrong = {texts[k]: (want.get(k), got.get(k)) for k in texts if want.get(k) != got.get(k)}
    assert wrong == {} and len(got) == len(READERS) + len(UNSURES)


def test_known_the_parent_inside_another_asked_name_does_not_count(tmp_path):
    """Design 3d: outside any other asked name."""
    fp = write(tmp_path / "x.py", 'P = "/zz/drive/lab/see/a.npy"\nwords = ["look"]\n')
    see = "/zz/drive/lab/see"
    assert kinds([LOOK, see], [tmp_path]) == {(see, fp): ("READER", 1)}


@pytest.mark.parametrize("where,text,hit", [
    ("code/pkg/look", "open('look/x')", True), ("code/pkg/sub/look", "open('./look/x')", True), ("code/look", "open('look/x')", True),
    ("code/pkg/look", "open('../look/x')", True), ("look", "open('look/x')", False), ("code/pkg/sub/deep/look", "open('look/x')", False),
    ("code/pkg/sub/look", "open('look')", False)])
def test_known_relative_path_from_the_files_folder_up_to_the_root(tmp_path, where, text, hit):
    fp = write(tmp_path / "code" / "pkg" / "sub" / "x.py", text + "\n")
    path = str(tmp_path / where)
    assert kinds([path], [tmp_path / "code"]) == ({(path, fp): ("READER", 1)} if hit else {})


def test_known_same_last_name_on_two_drives(tmp_path):
    one, two = "/zz/d1/lab/READER", "/zz/d2/lab/READER"
    full = write(tmp_path / "full.py", f"P = '{two}/x'\n")
    var = write(tmp_path / "var.sh", "B=/zz/d1/lab\nls $B/READER\n")
    both = write(tmp_path / "both.py", "P = os.path.join(ROOT, 'READER')\n")
    assert kinds([one, two], [tmp_path]) == {(two, full): ("READER", 1), (one, var): ("READER", 2),
                                             (one, both): ("UNSURE", 1), (two, both): ("UNSURE", 1)}


def test_known_a_name_that_starts_another_and_one_with_a_blank(tmp_path):
    short_name, blank = "/zz/drive/AB", "/zz/drive/My Folder"
    write(tmp_path / "longer.py", "P = '/zz/drive/ABC'\nQ = '/zz/drive/AB_2'\n")
    fp = write(tmp_path / "blank.py", "x = 1\nP = '/zz/drive/My Folder/x'\n")
    assert kinds([short_name, blank], [tmp_path]) == {(blank, fp): ("READER", 2)}


def test_known_file_inside_a_folder_counts_for_the_others_only(tmp_path):
    a, b = str(tmp_path / "AAA"), str(tmp_path / "BBB")
    fa = write(os.path.join(a, "in_a.py"), f"P = '{a}'; Q = '{b}'\n")
    fb = write(os.path.join(b, "in_b.py"), f"P = '{a}'; Q = '{b}'\n")
    assert kinds([a, b], [tmp_path]) == {(a, fb): ("READER", 1), (b, fa): ("READER", 1)}


# ---------------- the READERS and ASK files ----------------

def test_known_first_line_of_the_kind_text_and_sha16():
    with R.planted() as lab:
        look = R.folder(lab, "lab", "look")
        long = f'P = "{look}"\t# ' + "z" * 300
        fp = R.program(lab, "x.py", 'F = os.path.join(BASE, "look")\ny = 1\n' + long + f'\nQ = "{look}"\n')
        assert R.ask(lab, look).returncode == 1
        assert table(lab) == [{"path": look, "reader": fp, "kind": "READER", "line": "3",
                               "text": long[:160].replace("\t", " "), "sha16": sha16(fp)}]


def test_known_none_and_unknown_rows_have_empty_cells():
    with R.planted() as lab:
        look = R.folder(lab, "lab", "look")
        H.quiet(lab)
        assert R.ask(lab, look).returncode == 0
        empty = {"line": "", "text": "", "sha16": ""}
        assert table(lab) == [dict(empty, path=look, reader="-", kind="NONE")] and R.asked(lab)[look]["readers"] == "-"
        shut = R.program(lab, "shut.py", "x = 1\n")
        os.chmod(shut, 0)
        a = R.ask(lab, look)
        cell = R.asked(lab)[look]["readers"]
        assert a.returncode == 1 and cell == f"UNKNOWN: cannot read {shut}: Permission denied (1 not searched)"
        assert table(lab) == [dict(empty, path=look, reader=cell, kind="UNKNOWN")]


def test_known_ask_shows_five_readers_first_then_unsure():
    with R.planted() as lab:
        look = R.folder(lab, "lab", "look")
        unsure = [R.program(lab, f"a{i}.py", 'F = BASE + "/look"\n') for i in range(3)]
        sure = [R.program(lab, f"b{i}.py", f"P = '{look}'\n") for i in range(4)]
        a = R.ask(lab, look)
        assert a.returncode == 1 and "1 paths have readers or UNKNOWN (hold will refuse them)" in a.stdout
        assert R.asked(lab)[look]["readers"] == "; ".join([*sure, "UNSURE " + unsure[0]]) + "; +2 more"
        assert list(R.asked(lab)[look]) == R.ASK_COLUMNS
        assert [(r["reader"], r["kind"]) for r in table(lab)] == [(x, "UNSURE") for x in unsure] + [(x, "READER") for x in sure]


def test_known_ask_with_only_an_unsure_reader_exits_1():
    with R.planted() as lab:
        look = R.folder(lab, "lab", "look")
        fp = R.program(lab, "d.py", 'F = BASE + "/look"\n')
        assert R.ask(lab, look).returncode == 1 and R.asked(lab)[look]["readers"] == "UNSURE " + fp


# ---------------- the new settings ----------------

def test_known_records_skip_data_files_only(tmp_path):
    """Meaning 6: under an entry (a folder, a pattern, one file) a data file is a record; anything else is searched."""
    text = f"{LOOK}\n"
    want = set()
    for n in ("a.tsv", "a.json", "a.csv", "a.ipynb", "a.py", "a.sh", "a.toml", "a.yaml", "a.yml", "a.plist", "a.js", "a.mjs"):
        fp = write(tmp_path / "trees" / "sub" / n, text)
        if n.split(".")[1] not in ("tsv", "json", "csv", "ipynb"):
            want.add(fp)
    write(tmp_path / "inv" / "INV_1.tsv", text)
    write(tmp_path / "LEDGER.tsv", text)
    want |= {write(tmp_path / "inv" / "OTHER.tsv", text), write(tmp_path / "trees_2" / "a.tsv", text)}
    entries = [str(tmp_path / x) for x in ("trees", "inv/INV_*.tsv", "LEDGER.tsv")]
    exts = [".tsv", ".json", ".csv", ".ipynb", ".py", ".sh", ".toml", ".yaml", ".yml", ".plist", ".js", ".mjs"]   # .csv is no default
    assert {f for _, f in kinds([LOOK], [tmp_path], reader_skip_records=entries, code_ext=exts)} == want
    assert len(kinds([LOOK], [tmp_path], code_ext=exts)) == 16         # no such key: no record list


def test_known_code_skip_paths_leave_out_all_below(tmp_path):
    write(tmp_path / "old" / "runner" / "in" / "x.py", LOOK)
    kept = write(tmp_path / "old" / "runner2" / "x.py", LOOK)
    other = write(tmp_path / "new" / "runner" / "x.py", LOOK)
    got = kinds([LOOK], [tmp_path], code_skip_paths=[str(tmp_path / "old" / "runner")])
    assert {f for _, f in got} == {kept, other}


@pytest.mark.parametrize("line", ['reader_skip_records = ["trees_daily"]', 'code_skip_paths = ["old"]', 'code_skip_paths = "/zz/old"',
                                  "code_search_workers = 0", 'code_search_workers = "8"'])
def test_planted_wrong_settings_refuse_before_the_search(line):
    with R.planted() as lab:
        look = R.folder(lab, "lab", "look")
        H.quiet(lab)
        lab.toml_lines.append(line)
        lab.write_toml()
        for args in (("ask", "labowner", "--why", "w", "--keep", "notes", look), ("hold", yes(lab, [(look, "")]))):
            r = lab.run(*args)
            assert r.returncode == 1 and "REFUSED" in r.stdout and line.split(" = ")[0] in r.stdout
            assert "code search:" not in r.stdout
        assert R.readers_files(lab) == [] and lab.holds() == [] and os.path.isdir(look)


# ---------------- settling an UNSURE reader ----------------

def unsure_lab(lab, *names):
    """The look folder with one UNSURE file per name, and the READERS file of an ask."""
    look = R.folder(lab, "lab", "look")
    files = [R.program(lab, n, 'from base import BASE\nF = os.path.join(BASE, "look")\n') for n in names]
    assert R.ask(lab, look).returncode == 1
    return look, files, newest(lab)


@pytest.mark.parametrize("case", ["no_such_file", "two_columns", "not_a_readers_name", "a_path", "other_folder"])
def test_planted_a_name_that_settles_nothing(case):
    with R.planted() as lab:
        look, files, seen = unsure_lab(lab, "d.py")
        with open(os.path.join(checks_dir(lab), seen), encoding="utf-8") as fh:
            whole = fh.read()
        name = "READERS_20261213T064447Z.tsv"
        if case == "two_columns":                                      # a file from before this edition
            write(os.path.join(checks_dir(lab), name), f"path\treader\n{look}\t{files[0]}\n")
        if case == "not_a_readers_name":
            name = "MINE.tsv"
            write(os.path.join(checks_dir(lab), name), whole)
        if case == "a_path":
            name = os.path.join(checks_dir(lab), seen)
        if case == "other_folder":
            write(os.path.join(checks_dir(lab), name), whole.replace(look + "\t", look + "2\t"))
        h = lab.run("hold", yes(lab, [(look, name)]))
        assert h.returncode == 1 and lab.holds() == [] and os.path.isdir(look)
        why = refusal(h, look)
        assert why.startswith("UNSURE: " + files[0]), why
        if case in ("no_such_file", "not_a_readers_name", "a_path"):
            assert name in why


@pytest.mark.parametrize("column,value", [("line", "1"), ("sha16", "0" * 16), ("kind", "READER")])
def test_planted_a_row_that_differs_is_a_changed_reader(column, value):
    with R.planted() as lab:
        look, files, seen = unsure_lab(lab, "d.py")
        row = dict(table(lab)[0], **{column: value})
        write(os.path.join(checks_dir(lab), seen), "\t".join(row) + "\n" +
              "\t".join('"' + v.replace('"', '""') + '"' for v in row.values()) + "\n")
        h = lab.run("hold", yes(lab, [(look, seen)]))
        assert h.returncode == 1 and lab.holds() == [] and refusal(h, look) == files[0] + " changed after it was settled"


def test_planted_every_unsure_reader_must_be_settled():
    with R.planted() as lab:
        look, _, seen = unsure_lab(lab, "d.py")
        late = R.program(lab, "late.py", 'F = BASE + "/look"\n')
        h = lab.run("hold", yes(lab, [(look, seen)]))
        assert h.returncode == 1 and lab.holds() == [] and refusal(h, look).startswith("UNSURE: ") and late in refusal(h, look)
        assert lab.run("hold", yes(lab, [(look, newest(lab))])).returncode == 0 and len(lab.holds()) == 1


def test_known_a_settled_and_a_free_row_in_one_hold_then_restore():
    """The receipt's last column is empty for the free row; restore still reads the receipt."""
    with R.planted() as lab:
        look, _, seen = unsure_lab(lab, "d.py")
        free = R.folder(lab, "lab", "free")
        h = lab.run("hold", yes(lab, [(look, seen), (free, "")]))
        assert h.returncode == 0 and {r["path"]: r["unsure_seen"] for r in lab.hold_rows()} == {look: seen, free: ""}
        stamp = lab.holds()[0][len("_HOLD_TIDY_"):]
        assert lab.run("restore", stamp).returncode == 0 and os.path.isdir(look) and os.path.isdir(free)


def test_planted_hold_dry_refuses_the_same_and_keeps_the_readers_file():
    with R.planted() as lab:
        look, files, _ = unsure_lab(lab, "d.py")
        h = lab.run("hold", yes(lab, [(look, "")]), "--dry")
        assert h.returncode == 1 and refusal(h, look) == "UNSURE: " + files[0] and newest(lab) in h.stdout


def test_planted_unknown_beats_a_settled_unsure_reader():
    """decisions.toml: a settled reader never lets a folder go while some code was not read."""
    with R.planted() as lab:
        look, _, seen = unsure_lab(lab, "d.py")
        os.chmod(R.program(lab, "shut.py", "x = 1\n"), 0)
        h = lab.run("hold", yes(lab, [(look, seen)]))
        assert h.returncode == 1 and lab.holds() == [] and refusal(h, look).startswith("readers UNKNOWN (cannot read ")
        assert [r["kind"] for r in table(lab)] == ["UNKNOWN"]


# ---------------- workers and windows: the same rows ----------------

def many(tmp_path, n):
    """A tree of n files; every 50th is a READER, every 70th after it UNSURE."""
    want = {}
    for i in range(n):
        text, kind = "x = 1\n", None
        if i % 50 == 0:
            text, kind = f"x = 1\nP = '{LOOK}/{i}'\n", ("READER", 2)
        elif i % 70 == 0:
            text, kind = "F = BASE + '/look'\n", ("UNSURE", 1)
        fp = write(tmp_path / f"p{i // 40}" / f"m{i}.py", text)
        if kind:
            want[LOOK, fp] = kind
    return want


def test_known_one_worker_and_eight_give_the_same_rows(tmp_path):
    want = many(tmp_path, 900)
    one, eight = (search([LOOK], [tmp_path], code_search_workers=w) for w in (1, 8))
    assert one == eight and {(LOOK, str(r)): (r.kind, r.line) for r in eight[0][LOOK]} == want
    assert [r.sha16 for r in one[0][LOOK]] == [r.sha16 for r in eight[0][LOOK]] == [sha16(r) for r in eight[0][LOOK]]
    assert kinds([LOOK], [tmp_path]) == want                           # the key missing: 8


def test_planted_workers_that_end_badly_give_unknown_never_none(tmp_path):
    for i in range(900):
        write(tmp_path / f"p{i // 40}" / f"m{i}.py", "x = 1\n")
    need()
    with mock.patch.object(sys, "executable", "/usr/bin/false"):
        found, unknown, last = search([LOOK], [tmp_path], code_search_workers=2)
    assert found == {} and "not searched)" in unknown[LOOK]
    assert re.match(r"code search NOT WHOLE: \d+ files not searched, first ", last)


def test_known_path_and_its_variable_over_a_window_edge(tmp_path):
    """Files above 2,000,000 bytes: the setting in the first window, the place over the edge."""
    limit, want = 2_000_000, {}
    for back in (0, 1, 4, 8, 20):
        head = "B=/zz/drive/lab\n"
        fill = ("# filler line 0123456789\n" * 90_000)[:limit - back - len(head) - 1] + "\n"
        fp = write(tmp_path / f"v{back}.sh", head + fill + "ls $B/look\n" + "# end\n" * 50)
        want[LOOK, fp] = ("READER", (head + fill).count("\n") + 1)
    assert kinds([LOOK], [tmp_path]) == want


PART = st.sampled_from(["look", "lab/look", "/zz/drive/lab/look", "/zz/drive/lab", "$B/look", "${B}/look", "B=/zz/drive/lab\n",
                        "B=/mnt\n", "B = find()\n", '"look"', "'look'", "BASE + '/look'", "f'{B}/look'", "look2", "/", "x", " ", "\n", "\n",
                        "\r\n", "é", "\udcff", "\x00", "see", "'/zz/drive/lab/see'", "os.path.join(B, 'look')", "z" * 40])


@FEW
@given(parts=st.lists(PART, min_size=1, max_size=40), size=st.integers(40, 300))
def test_property_any_window_size_gives_the_same_rows(parts, size):
    need()
    with tempfile.TemporaryDirectory() as d:
        root = os.path.realpath(d)
        write(os.path.join(root, "p.sh"), "".join(parts))
        paths = [LOOK, "/zz/drive/lab/see"]
        whole = kinds(paths, [root], reach=REACH)
        with mock.patch.object(T, "CODE_MAX_BYTES", size):
            assert kinds(paths, [root], reach=REACH) == whole


# ---------------- property and recount: one meaning, every way to write it ----------------

NAMES = st.from_regex(r"[A-Za-z0-9]([A-Za-z0-9_+()\[\]^. -]{0,6}[A-Za-z0-9_])?", fullmatch=True)
WAYS = {"literal": 'P = "{b}/{n}"\n', "sum": 'B = "{b}"\nP = B + "/{n}"\n', "field": 'B = "{b}"\nP = f"{{B}}/{n}"\n',
        "join": 'B = "{b}"\nP = os.path.join(B, "{n}")\n', "path": 'B = "{b}"\nP = Path(B) / "{n}"\n',
        "shell": 'B={b}\nls "$B/{n}"\n', "relative": 'P = "lab/{n}"\n'}


@FEW
@given(name=NAMES, tail=st.sampled_from(["", "/x.npy"]), longer=st.sampled_from(["2", "_old", "-x", "Q"]))
def test_property_every_way_to_write_one_path_is_a_reader_and_a_longer_name_never(name, tail, longer):
    need()
    with tempfile.TemporaryDirectory() as d:
        root, want = os.path.realpath(d), {}
        path = "/zz/drive/lab/" + name
        for way, text in WAYS.items():
            fp = write(os.path.join(root, way + ".py"), text.format(b="/zz/drive/lab", n=name + tail))
            want[path, fp] = ("READER", text.count("\n"))
            write(os.path.join(root, way + "_longer.py"), text.format(b="/zz/drive/lab", n=name + longer + tail))
            write(os.path.join(root, way + "_else.py"), text.replace("lab/", "els/").format(b="/zz/drive/els", n=name + tail))
        assert kinds([path], [root], reach=REACH) == want


def recount(settings_, written):
    """Design step 3b again by plain string work. settings_: the values B gets (None: a call); written: the names after B."""
    folder = LOOK.split("/")[1:]
    for v in settings_:
        if v and (v.split("/")[1:] + written)[:len(folder)] == folder:
            return "READER"
    if None in settings_ or not settings_:
        upto = written[:written.index("look") + 1] if "look" in written else []
        if upto and folder[-len(upto):] == upto:
            return "UNSURE"
    return None


@FEW
@given(cases=st.lists(st.tuples(
    st.lists(st.sampled_from(["/zz/drive/lab", "/zz/drive", "/mnt/else", "/zz/drive/lab_v5", None]), max_size=3),
    st.sampled_from([["look"], ["look", "x"], ["lab", "look"], ["els", "look"], ["look2"], ["lab"], ["els", "look", "y"]]),
    st.sampled_from(["join", "shell", "field"])), min_size=1, max_size=12))
def test_recount_variable_paths_equal_a_second_count(cases):
    need()
    with tempfile.TemporaryDirectory() as d:
        root, want = os.path.realpath(d), {}
        for i, (values, written, form) in enumerate(cases):
            if form == "shell":
                text = "".join(f"B={v}\n" if v else "B=$(find_it)\n" for v in values) + "ls $B/" + "/".join(written) + "\n"
            else:
                text = "".join(f'B = "{v}"\n' if v else "B = find_it()\n" for v in values)
                text += ("P = os.path.join(B, " + ", ".join(f'"{w}"' for w in written) + ")\n" if form == "join"
                         else 'P = f"{B}/' + "/".join(written) + '"\n')
            fp = write(os.path.join(root, f"f{i}.py"), text)
            kind = recount(values, written)
            if kind:
                want[LOOK, fp] = (kind, len(values) + 1)
        assert kinds([LOOK], [root]) == want


# ---------------- speed ----------------

def test_speed_3000_files_ten_folders_and_one_walk(tmp_path):
    """A planted tree far smaller than the real one (533,723 files in under 300 s, ASK.md): 20 s is wide of its share."""
    want = many(tmp_path, 3000)
    paths = [LOOK] + [f"/zz/drive/set{i}/CACHE_{i}" for i in range(9)]
    t0 = time.monotonic()
    got = kinds(paths, [tmp_path])
    assert time.monotonic() - t0 < 20 and got == want
