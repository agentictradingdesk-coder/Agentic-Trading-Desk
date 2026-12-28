"""T3 extra tests (tester, 2026-12-13): the brace list of lab owner ruling 3, the file over three windows of ruling 4, and more
of the written forms of the design (ASK.md step 3, ARCHITECTURE.md 6.2). Planted files only."""
import os
from unittest import mock

import pytest
from helpers_tdp import R, T, kinds, refusal, search, table, write, yes

LAB = "/zz/drive/lab"
LOOK = LAB + "/look"
LIMIT = 2_000_000                                                      # decisions.toml: one window
SET = f"B={LAB}\n"
MANY = ",".join(f"n{i}" for i in range(70))                            # with one more name: over 64 paths from one place
FULL = ",".join(f"n{i}" for i in range(63))                            # with one more name: 64

# text -> (kind, line) or None, from ruling 3
BRACES = {
    f"ls {LAB}/{{look,see}}/x\n": ("READER", 1), f"ls {LAB}/{{see,look}}\n": ("READER", 1),
    "ls /zz/drive/{lab,other}/look/x\n": ("READER", 1), "ls /zz/drive/{other,lab}/look\n": ("READER", 1),
    SET + "ls $B/{see,look}\n": ("READER", 2), SET + "ls ${B}/{look,see}/x\n": ("READER", 2),
    "ls /zz/{drive,d2}/{lab,other}/look\n": ("READER", 1), f"ls {LAB}/{{a,look,b}}/x\n": ("READER", 1),
    "ls /zz/drive/other/{look,see}\n": None, "ls /zz/drive/{other,more}/look\n": None, f"ls {LAB}/{{look2,see}}\n": None,
    "ls /zz/drive/{lab,other}/look2/x\n": None, f"ls {LAB}/{{see,more}}/look\n": None,
    "ls /zz/drive/{lab}/look\n": ("UNSURE", 1),                        # no comma: a value that cannot be worked out, as before
    "ls /mnt/{lab}/look\n": None,
    "ls /zz/drive/${lab,other}/look\n": ("UNSURE", 1),                 # a $ right before it: no brace list
    "ls /zz/drive/{lab,{a,b}}/look\n": ("UNSURE", 1), f"ls {LAB}/{{look,{{a,b}}}}/x\n": ("UNSURE", 1),
    "ls /mnt/else/{lab,{a,b}}/look\n": None,
    f"ls /zz/drive/{{lab,{MANY}}}/look\n": ("UNSURE", 1), f"ls /mnt/{{lab,{MANY}}}/look\n": None,
    f"ls /zz/drive/{{lab,{FULL}}}/look\n": ("READER", 1)}

A, OTHER = 'B = "/zz/drive/lab"\n', 'B = "/mnt/else"\n'
FORMS = {
    A + 'P = "/".join([B, "look"])\n': ("READER", 2), A + 'P = Path(B, "look")\n': ("READER", 2),
    "const B = '/zz/drive/lab'\nconst p = `${B}/look`\n": ("READER", 2), "const B = '/zz/drive/lab'\nconst p = path.join(B, 'look')\n": ("READER", 2),
    'P = "/zz/drive" + "/lab/look"\n': ("READER", 1), 'self.base = "/zz/drive/lab"\nP = os.path.join(self.base, "look")\n': ("READER", 2),
    SET + 'ls "$B"/look\n': ("READER", 2), "A=/mnt B=/zz/drive/lab\nls $B/look\n": ("READER", 2),
    'B = "/zz/drive/lab" if x else y\nP = B + "/look"\n': ("READER", 2),
    'B = B0 = 1\nB = ("/zz/drive/lab")\nP = B + "/look"\n': ("READER", 3), 'P = ("/zz/drive/lab"\n     "/look")\n': None,
    'P = "{}/look".format(x)\n': ("UNSURE", 1), 'P = "%s/look" % x\n': ("UNSURE", 1), "ls ~/look\n": ("UNSURE", 1),
    'P += "/look"\n': ("UNSURE", 1), "ls $(dirname x)/../look\n": ("UNSURE", 1), 'P = f"/zz/{d}/lab/look"\n': ("UNSURE", 1),
    'P = f"/mnt/{d}/look"\n': None, "B=`find x`\nls $B/look\n": ("UNSURE", 2),
    f"cd {LAB}\nfor x in look see; do\n  ls $x\ndone\n": ("UNSURE", 2), f"cd {LAB}\nX=(look see)\n": ("UNSURE", 2),
    "for x in look see; do\n  ls $x\ndone\n": None,
    OTHER + "from conf import B\nP = B + '/look'\n": ("UNSURE", 3), OTHER + "def f(B):\n    return B + '/look'\n": ("UNSURE", 3),
    OTHER + "for B in xs:\n    P = B + '/look'\n": ("UNSURE", 3), OTHER + "with f() as B:\n    P = B + '/look'\n": ("UNSURE", 3),
    OTHER + "g = lambda B: B + '/look'\n": ("UNSURE", 2), OTHER + "B, C = f()\nP = B + '/look'\n": ("UNSURE", 3),
    OTHER + "B += x\nP = B + '/look'\n": ("UNSURE", 3), "B=/mnt/else\nread B\nls $B/look\n": ("UNSURE", 3),
    OTHER + "P = B + '/look'\n": None,
    "".join(f"B=/mnt/d{i}\n" for i in range(70)) + "ls $B/look\n": ("UNSURE", 71)}


@pytest.mark.parametrize("forms", [BRACES, FORMS], ids=["braces", "forms"])
def test_extra_every_form_gets_its_kind_and_line(tmp_path, forms):
    names = {}
    for i, text in enumerate(forms):
        names[LOOK, write(tmp_path / f"f{i:03d}{'.sh' if forms is BRACES else '.py'}", text)] = text
    got = kinds([LOOK], [tmp_path], reach=["/zz/drive"])
    wrong = {text[-90:]: (forms[text], got.get(k)) for k, text in names.items() if forms[text] != got.get(k)}
    assert wrong == {}


def test_extra_a_brace_list_over_the_real_window_edge(tmp_path):
    want = {}
    for j, text in enumerate((f"ls {LAB}/{{look,see}}/x", "ls /zz/drive/{lab,other}/look/x", SET + "ls $B/{see,look}")):
        for back in (4, len(text) - 12, len(text)):
            fill = ("# filler 0123456789\n" * 110_000)[:LIMIT - back - 1] + "\n"
            fp = write(tmp_path / f"e{j}_{back}.sh", fill + text + "\n# end\n")
            want[LOOK, fp] = ("READER", (fill + text).count("\n") + 1)
    assert len(want) == 9 and kinds([LOOK], [tmp_path]) == want


def test_extra_hold_refuses_a_brace_reader_and_an_unsettled_list_in_a_list():
    with R.planted() as lab:
        look = R.folder(lab, "lab", "look")
        home = os.path.dirname(look)
        fp = R.program(lab, "b.sh", f"ls {home}/{{look,see}}/x\n")
        h = lab.run("hold", yes(lab, [(look, "")]))
        assert h.returncode == 1 and lab.holds() == [] and refusal(h, look) == f"code names it ({fp})"
        assert [(r["kind"], r["line"], r["text"]) for r in table(lab)] == [("READER", "1", f"ls {home}/{{look,see}}/x")]
        R.program(lab, "b.sh", f"ls {home}/{{look,{{a,b}}}}/x\n")
        h = lab.run("hold", yes(lab, [(look, "")]))
        assert h.returncode == 1 and lab.holds() == [] and refusal(h, look) == "UNSURE: " + fp


@pytest.mark.parametrize("head,use,kind", [
    (SET, "ls $B/look/x", "READER"), ("B=/mnt/else\n", "ls $B/look/x", None), ("B=/mnt/else\nread B\n", "ls $B/look/x", "UNSURE"),
    (f"cd {LAB}\n", "ls look/x", "UNSURE"), ("A=/zz/drive\nB=$A/lab\n", "ls $B/{see,look}", "READER")])
def test_extra_a_file_over_three_windows_gives_the_row_of_one_window(tmp_path, head, use, kind):
    """Ruling 4: the setting in the first window, its use in the last one."""
    fill = "# filler 0123456789\n" * 210_000
    fp = write(tmp_path / "x.sh", head + fill + use + "\n")
    assert os.path.getsize(fp) > 2 * LIMIT

    def rows():
        found, unknown, last = search([LOOK], [tmp_path])
        assert (unknown, last) == ({}, "")
        return [(str(r), r.kind, r.line, r.text, r.sha16) for r in found.get(LOOK, [])]
    three = rows()
    with mock.patch.object(T, "CODE_MAX_BYTES", 10 * LIMIT):
        assert rows() == three
    assert [r[1:4] for r in three] == ([(kind, (head + fill).count("\n") + 1, use)] if kind else [])
