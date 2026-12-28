"""approval_checks T3: the ways to read a file that no list can hold, refused to the rule's own program (claims C9, C11).

The rule's program is a text run under a file name of its folder, in pytest's own process.
"""
import builtins
import importlib
import sys
import threading
import types

import helpers_ac as H
import pytest
from test_extra_child import Site


class FileSystem:
    """Named as arrow names its own."""

    def __iter__(self):
        return iter(())


class AbstractFileSystem:
    """Named as fsspec names its own."""


class Local(FileSystem):
    """One that only its parent's name tells."""


@pytest.fixture
def rules(tmp_path):
    return tmp_path.resolve() / "rules"


@pytest.fixture
def site(monkeypatch, tmp_path, rules):
    """The module with the rule's folder known; what it puts in place of Python's imports is put back after."""
    monkeypatch.setattr(builtins, "__import__", builtins.__import__)
    monkeypatch.setattr(importlib, "import_module", importlib.import_module)
    monkeypatch.setenv("LAB_RULE_FOLDER", str(rules))
    return Site(monkeypatch, tmp_path)


def run_as(path, text, **names):
    """The text run as the program at path; its names."""
    names["__file__"] = str(path)
    exec(compile(text, str(path), "exec"), names)  # noqa: S102
    return names


def frame_of(path):
    return run_as(path, "import sys\nframe = sys._getframe()\n")["frame"]


# ---------- whose frame it is ----------

@pytest.mark.parametrize(("where", "want"), [
    ("rules/rule.py", True), ("rules/deep/rule.py", True), ("rule.py", False), ("rules2/rule.py", False),
    ("rules/site-packages/lib.py", False), ("rules/lib/x.py", False), ("rules/../rule.py", False)])
def test_extra_unseen_whose_frame(site, tmp_path, rules, monkeypatch, where, want):
    monkeypatch.setattr(site.it, "LIBRARIES", (f"{rules}/lib/",))
    assert site.it.is_rules(frame_of(tmp_path.resolve() / where)) is want


def test_extra_unseen_frame_through_a_link(site, tmp_path, rules):
    H.put(rules / "rule.py", "x")
    H.put(tmp_path / "other.py", "x")
    (rules / "out.py").symlink_to(tmp_path / "other.py")
    (tmp_path / "in.py").symlink_to(rules / "rule.py")
    assert site.it.is_rules(frame_of(tmp_path / "in.py")) is True
    assert site.it.is_rules(frame_of(rules / "out.py")) is False


@pytest.mark.parametrize("names", [{}, {"__file__": None}])
def test_extra_unseen_frame_with_no_file_name(site, rules, names):
    exec(compile("import sys\nframe = sys._getframe()\n", str(rules / "rule.py"), "exec"), names)  # noqa: S102
    assert site.it.is_rules(names["frame"]) is True


def test_extra_unseen_no_rule_folder(site, rules, monkeypatch):
    monkeypatch.setattr(site.it, "RULE_FOLDER", "")
    assert site.it.is_rules(frame_of(rules / "rule.py")) is False


def test_extra_unseen_the_reader_at_work_is_not_the_rule(site, rules):
    frame = frame_of(rules / "rule.py")
    with site.it.at_work():
        assert site.it.is_rules(frame) is False
    assert site.it.is_rules(frame) is True


def test_extra_unseen_in_a_thread_of_the_rule(site, rules):
    """A thread starts with no reader at work."""
    frame, got = frame_of(rules / "rule.py"), []

    def both():
        got.append(site.it.is_rules(frame))
        site.it.hook("subprocess.Popen", ("/bin/one",))
    for work in (lambda: got.append(site.it.is_rules(frame)), lambda: site.it.note_path("/two"),
                 lambda: site.it.hook("os.system", ("three",)), both):
        thread = threading.Thread(target=work)
        thread.start()
        thread.join()
    assert got == [True, True]
    assert site.lines() == [["open", "/two"], ["start", "three"], ["start", "/bin/one"]]


# ---------- the imports ----------

def test_extra_unseen_refusal_is_listed(site):
    error = site.it.unseen("a way")
    assert type(error) is RuntimeError and str(error) == "cannot be seen: a way"
    assert site.lines() == [["unseen", "a way"]]


@pytest.mark.parametrize(("name", "want"), [
    ("polars", ["polars"]), ("polars.io.parquet", ["polars"]), ("duckdb", ["duckdb"]), ("ctypes.util", ["ctypes"]),
    ("cffi", ["cffi"]), ("subprocess", ["subprocess"]), ("json", []), ("mine.polars", []), ("polars2", [])])
def test_extra_unseen_imports(site, tmp_path, rules, name, want):
    asked = []

    def bring(*args, **more):
        """Brings."""
        asked.append((args, more))
        return "brought"
    importing = site.it.watch_imports(bring)
    assert (importing.__name__, importing.__doc__) == ("bring", "Brings.")
    text = f"got = bring({name!r}, 1, level=2)\n"
    assert run_as(tmp_path / "library.py", text, bring=importing)["got"] == "brought" and site.lines() == []
    assert run_as(rules / "rule.py", text, bring=importing)["got"] == "brought"
    assert asked == [((name, 1), {"level": 2})] * 2
    assert site.lines() == [["unseen", x] for x in want]


@pytest.mark.parametrize("text", ["import ctypes\n", "from ctypes import util\n",
                                  "import importlib\nimportlib.import_module('ctypes')\n"])
def test_extra_unseen_imports_of_python_itself(site, tmp_path, rules, text):
    run_as(tmp_path / "library.py", text)
    assert site.lines() == []
    run_as(rules / "rule.py", text)
    assert site.lines() == [["unseen", "ctypes"]]


# ---------- the file systems ----------

@pytest.mark.parametrize(("args", "more", "refused"), [
    ((FileSystem(),), {}, True), (("x", Local()), {}, True), ((AbstractFileSystem(),), {}, True),
    ((), {"filesystem": 5}, True), (("x",), {"filesystem": None}, False), (("x", 5), {"columns": ["a"]}, False), ((), {}, False)])
def test_extra_unseen_a_file_system_handed_on(site, tmp_path, rules, args, more, refused):
    made = []

    def read(*args, **more):
        made.append((args, more))
    names = {"read": site.it.watch(read), "args": args, "more": more}
    run_as(tmp_path / "library.py", "read(*args, **more)\n", **names)
    assert made == [(args, more)] and site.lines() == []
    if not refused:
        run_as(rules / "rule.py", "read(*args, **more)\n", **names)
        assert made == [(args, more)] * 2 and site.lines() == []
        return
    with pytest.raises(RuntimeError, match="^cannot be seen: filesystem$"):
        run_as(rules / "rule.py", "read(*args, **more)\n", **names)
    assert len(made) == 1 and site.lines() == [["unseen", "filesystem"]]


@pytest.mark.parametrize("text", ["kind(system)\n", "kind.__init__(kind(), filesystem=5)\n"])
def test_extra_unseen_a_file_system_handed_to_a_native_class(site, tmp_path, rules, text):
    names = {"kind": site.it.watched_class(frozenset), "system": FileSystem()}
    run_as(tmp_path / "library.py", text, **names)
    assert site.lines() == []
    with pytest.raises(RuntimeError, match="^cannot be seen: filesystem$"):
        run_as(rules / "rule.py", text, **names)
    assert site.lines() == [["unseen", "filesystem"]]


def test_extra_unseen_a_native_class_given_its_path_by_name(site, tmp_path):
    one = H.put(tmp_path.resolve() / "one", "x")
    assert site.it.watched_class(str)(object=str(one)) == str(one)
    assert site.lines() == [["open", str(one)]]


@pytest.mark.parametrize("use", [lambda c: c(), lambda c: c("/x", a=1), lambda c: c.from_uri, lambda c: c.from_uri("/x")])
def test_extra_unseen_the_stand_in_refuses_every_use(site, use):
    stand = site.it.stand_in("pyarrow.fs.Some")
    assert isinstance(stand, type) and stand.__name__ == "pyarrow.fs.Some" and site.lines() == []
    with pytest.raises(RuntimeError, match=r"^cannot be seen: pyarrow\.fs\.Some$"):
        use(stand)
    assert site.lines() == [["unseen", "pyarrow.fs.Some"]]


def test_extra_unseen_arrow_file_systems(site, tmp_path, rules):
    """Wrapped by the module's name: a library gets the real thing, the rule a stand-in, other names stay."""
    one = H.put(tmp_path.resolve() / "one", "x")
    real, other = types.ModuleType("pyarrow.fs"), types.ModuleType("pyarrow.csv")
    real.LocalFileSystem, real.copy_files, real.FileSystemHandler = 7, (lambda p: p), 9
    site.it.watch_module(real, ("copy_files",))
    site.it.watch_module(other, ("read_csv",))
    assert type(real) is site.it.FileSystems and type(other) is types.ModuleType
    text = "got = fs.LocalFileSystem\nhandler = fs.FileSystemHandler\ncopied = fs.copy_files(one)\n"
    assert run_as(tmp_path / "library.py", text, fs=real, one="")["got"] == 7
    got = run_as(rules / "rule.py", text, fs=real, one=str(one))
    assert (got["handler"], got["copied"]) == (9, str(one)) and site.lines() == [["open", str(one)]]
    with pytest.raises(RuntimeError, match=r"^cannot be seen: pyarrow\.fs\.LocalFileSystem$"):
        got["got"]()
    assert site.lines()[-1] == ["unseen", "pyarrow.fs.LocalFileSystem"]


def test_extra_unseen_the_module_folder_is_a_library(site):
    """The reader's own folder is never the rule's."""
    assert site.it.HERE + "/" in site.it.LIBRARIES
    assert sys.prefix and not site.it.is_rules(sys._getframe())
