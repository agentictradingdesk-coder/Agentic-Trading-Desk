"""T3 extra tests (tester, 2026-12-13): the branches of the code search that no other test ran in its own process.

Each case holds the exact answer, so that a planted fault in the branch fails it. The shell cases follow the shell's own
reading of a word (rulings 1 and 3 of ASK.md).
"""
import pytest
from helpers_tdp import T, need, sha16, write

LOOK = "/zz/drive/lab/look"
DEEP = 800                                                              # brackets nested past Python's recursion limit


def answer(tmp_path, name, text):
    """search_file's answer for one planted file and the folder LOOK."""
    need()
    fp = write(tmp_path / name, text)
    return T.search_file(T.PathFinder([LOOK], []), str(tmp_path), fp, T.CODE_MAX_BYTES, lambda: False), fp


def row(tmp_path, name, text):
    """(kind, line, text) of the one row, or None for no row; the rest of the answer checked."""
    (rows, sha, error, stopped), fp = answer(tmp_path, name, text)
    assert (error, stopped) == ("", False)
    if not rows:
        return None
    assert sha == sha16(fp) and len(rows) == 1 and rows[0][0] == LOOK
    return tuple(rows[0][1:])


def window(buf, lo, hi):
    return T.Window(buf, lo, hi, 0, b"", True)


# ---------- brace lists ----------

@pytest.mark.parametrize(("line", "kind"), [
    ("ls /zz/drive/lab/look{,_v2}/x", "READER"),                        # one name of the list is the folder's own
    ("ls /zz/drive/lab/look{_v2,}/x", "READER"),
    ("ls /zz/drive/lab/look{/a,/b}", "READER"),
    ("ls /zz/drive/lab/look{_a,_b}/x", None),                           # every name is a longer one
    ("ls /zz/drive/lab/look{,{_a,_b}}/x", "UNSURE"),                    # a list inside a list
    ("ls /zz/drive/other/look{,{_a,_b}}/x", None),
    ("ls /zz/drive/lab/{look,see}_v2", None),                           # look_v2
    ("ls /zz/drive/lab/my_{look,see}", None),                           # my_look
    ("ls /zz/drive/lab/{look,see}/x", "READER"),
])
def test_extra_brace_list_beside_the_name(tmp_path, line, kind):
    got = row(tmp_path, "a.sh", "true\n" + line + "\n")
    assert got == ((kind, 2, line) if kind else None)


def test_extra_brace_lists_of_a_word():
    need()
    assert T.brace_lists(r"{a\,b,c}") == [(0, 8, [5])]                  # a comma with a backslash parts nothing
    assert T.brace_lists("{a,b}") == [(0, 5, [2])]
    assert T.brace_lists("${a,b}") == []


def test_extra_out_of_list():
    need()
    assert T.out_of_list("ls $(pwd)/{see,", "}/x") == [("ls $(pwd)/", "/x")]
    assert T.out_of_list("ls {a,{b,", "}}") == []                       # a list inside a list, no path round it
    assert T.out_of_list("ls /p/", "/x") == [("ls /p/", "/x")]


def test_extra_list_after():
    need()
    assert T.list_after("/p/", "{,_v2}/x") == ("/p/", "/x")
    assert T.list_after("/p/", "{_a,_b}/x") is None
    assert T.list_after("/p/", "{see}/x") == ("/p/", "{see}/x")         # no comma: no list
    assert T.list_after("/p/", "{a,{b,c}}/x") == ("/p/{}", "/x")
    assert T.list_after("'", "{a,{b,c}}/x") is None                     # no path before the name
    most = "{" + "," * (T.MOST_VALUES - 1) + "}/x"
    assert T.list_after("/p/", most) == ("/p/", "/x")                   # 64 names are worked out, 65 are not
    assert T.list_after("/p/", "{," + most[1:]) == ("/p/{}", "/x")


def test_extra_fields_inside_braces():
    need()
    assert T.fields("{a{b}}") == "{a\0b\0}"


# ---------- values and joins ----------

def test_extra_values_that_are_none():
    need()
    assert T.operand("") is None
    assert T.operand("   ") is None
    assert T.operand("x'") is None                                      # a quote that was never opened
    assert T.expression("") == T.MISSING
    assert T.expression("+ 'a'") == T.MISSING
    assert T.joined_before("x, ", "/") is None                          # an argument whose bracket is not in the text


def test_extra_read_back_stops():
    need()
    assert T.read_back('"\\n/p/', 6, []) == ("/p/", 3)                  # "\n/p/: a new line, then the path
    assert T.read_back("f(a)/", 5, []) == ("/", 4)                      # a call's end is no part of a word


def test_extra_written_paths_forms():
    need()
    assert T.written_paths('P = B/"lab/', '"', []) == (["\0B\0/lab/", "B/lab/"], False)
    assert T.written_paths("ls ${B-/p/", "}", []) == (["/p/"], False)
    assert T.written_paths('x = "/p/My Dir/', '"', []) == (["/p/My Dir/", "Dir/"], False)


def test_extra_statement_with_an_open_quote():
    need()
    assert T.statement("a 'b\nc") == "a"


def test_extra_brackets_nested_too_deep():
    need()
    text = "P = " + "(" * DEEP + "B" + ")" * DEEP + ' + "/'
    assert T.written_place(text, '"', []) == ([T.MISSING], False)
    buf = b"B = " + b"(" * DEEP + b"'/p'" + b")" * DEEP
    s = T.FileSettings(True)
    s.collect(window(buf, 0, len(buf)))
    assert s.got == {"B": {T.MISSING: None}}


# ---------- settings ----------

def test_extra_name_before():
    need()
    long = b"a" * 300                                                   # longer than the first 256 bytes looked at
    assert T.name_before(long, 0, 300) == (long, 0)
    assert T.name_before(b";" + long, 0, 301) == (long, 1)
    assert T.name_before(b"1a.b", 0, 4) == (b"a.b", 1)                  # a name starts with no digit
    assert T.name_before(b"x..b", 0, 4) == (b"b", 3)
    assert T.name_before(b"; ", 0, 2) is None


@pytest.mark.parametrize(("buf", "hi"), [(b"${A:-/p} ${B:-/q}", 5), (b"A=/p;B=/q", 3)])
def test_extra_settings_past_the_window_wait_for_the_next(buf, hi):
    need()
    s = T.FileSettings(False)
    s.collect(window(buf, 0, hi))
    assert s.got == {"A": {"/p": None}}
    s.collect(window(buf, hi, len(buf)))
    assert s.got == {"A": {"/p": None}, "B": {"/q": None}}


def test_extra_too_many_values_are_one_missing_value():
    need()
    s = T.FileSettings(False)
    s.add("A", [f"/a{i}" for i in range(9)])
    s.add("B", [f"b{i}" for i in range(9)])
    s.add("C", [f"c{i}" for i in range(7)])
    assert s.expand("/r\0A\0/\0B\0/look") == ["/r\0/look"]              # 81 paths
    assert s.expand("\0A\0/\0C\0") == [f"/a{i}/c{k}" for i in range(9) for k in range(7)]      # 63 paths


# ---------- the places of a file ----------

def test_extra_written_words_stop_at_the_window():
    need()
    assert list(T.written_words(window(b"a/b c/d", 0, 2))) == [b"a/b"]
    assert list(T.written_words(window(b"a/b c/d", 0, 7))) == [b"a/b", b"c/d"]


def test_extra_kept_answers_are_let_go():
    need()
    finder = T.PathFinder([LOOK], [])
    finder.patterns = dict.fromkeys(range(10_001), [])
    assert finder.places_of([LOOK]) == [(b"look", [LOOK])]
    assert list(finder.patterns) == [(LOOK,)]
    finder.links = dict.fromkeys(map(str, range(50_001)), "")
    assert finder.leads("/") == "/"
    assert finder.links == {"/": "/"}


def test_extra_relative_starts():
    need()
    finder = T.PathFinder([LOOK], [])
    assert finder.may_be("\0../../lab/look", LOOK) is True
    assert finder.may_be("\0../other/look", LOOK) is False
    assert T.FileSearch.start_of("../../lab/look", LOOK) == "/zz/drive"
    assert T.FileSearch.start_of("../other/look", LOOK) == ""


def test_extra_a_variable_with_a_relative_value(tmp_path):
    use = "ls $B/look/x"
    assert row(tmp_path, "a.sh", f"B=lab\ncd /zz/drive\n{use}\n") == ("UNSURE", 3, use)
    assert row(tmp_path, "b.sh", f"B=lab\ncd /zz/other\n{use}\n") is None


# ---------- the older parts and the walk ----------

def test_extra_named_in_judges_only_up_to_the_end():
    need()
    finder = T.NameFinder([LOOK, "/zz/drive/lab/see"])
    assert finder.named_in("'look' 'see'", 3) == {LOOK}
    assert finder.named_in("'look' 'see'") == {LOOK, "/zz/drive/lab/see"}


def test_extra_keep_list_row_round_the_path():
    need()
    keep = "/zz/ops/tidy/KEEP_a.tsv"
    text = "path\twhy\n/zz/other\tx\n/zz/drive/lab/\tx\n"
    assert T.use_reason(LOOK, {}, opened=[], texts=[(keep, text)]) == f"a keep list keeps /zz/drive/lab ({keep})"
    assert T.keep_row(LOOK + "/", keep, LOOK + "/below\tx\n") == LOOK + "/below"
    assert T.keep_row(LOOK, keep, "path\twhy\n/zz/other\tx\n") == ""
    for other in ("/zz/ops/tidy/LIST_a.tsv", "/zz/ops/tidy/KEEP_a.txt", "/zz/ops/KEEP_a.tsv"):
        assert T.keep_row(LOOK, other, text) == ""


def test_extra_one_file_in_code_skip_paths(tmp_path):
    need()
    d = str(tmp_path)
    walk = T.CodeWalk([d], {"code_skip_paths": [d + "/a.py"]}, [LOOK], lambda: False)
    assert walk.keep(d, d, [], ["a.py", "b.py", "c.npy"]) == [(d, d + "/b.py")]
    assert (walk.records, walk.errors) == (0, [])


def test_extra_the_worker_command_reads_no_settings(monkeypatch):
    need()

    def no_settings():
        raise AssertionError("team.toml was read")

    monkeypatch.setattr(T, "settings", no_settings)
    monkeypatch.setattr(T, "cmd_search_worker", lambda: 7)
    assert T.main(["search-worker"]) == 7
