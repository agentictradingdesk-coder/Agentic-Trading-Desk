"""approval_checks T3: what runs inside a rule's own process (src/child), called here in pytest's process.

The planted reader is that of helpers_ac.py; its cut is noon of 10 March 2026, so every count below is worked out by hand.
"""
import importlib
import json
import runpy
import sys
import types
from pathlib import Path

import helpers_ac as H
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

DAY = 20260310
D0 = H.day_s("2026-03-10")
NOON = D0 + 43200
CONTROL = H.PROGRAM.parent / "child" / "control_rule.py"


class Site:
    """child/sitecustomize.py, loaded with its list in tmp_path, its audit hook caught and its finder in a copy."""

    def __init__(self, monkeypatch, folder, active=True):
        self.path, self.hooks = folder / "opened", []
        if active:
            monkeypatch.setenv("LAB_OPENED_LIST", str(self.path))
        else:
            monkeypatch.delenv("LAB_OPENED_LIST", raising=False)
        monkeypatch.setattr(sys, "addaudithook", self.hooks.append)
        monkeypatch.setattr(sys, "meta_path", list(sys.meta_path))
        monkeypatch.delitem(sys.modules, "child.sitecustomize", raising=False)
        self.it = importlib.import_module("child.sitecustomize")
        monkeypatch.setitem(sys.modules, "sitecustomize", self.it)

    def lines(self):
        """The list, without its mark."""
        got = [json.loads(x) for x in self.path.read_bytes().splitlines()]
        assert got[0] == ["mark", ""]
        return got[1:]


@pytest.fixture
def site(monkeypatch, tmp_path):
    return Site(monkeypatch, tmp_path)


@pytest.fixture
def cut(monkeypatch, tmp_path, site):
    """A maker of the cut reader: cut(second, reader text) gives the module."""
    def make(second=NOON, text=H.READER):
        path = H.put(tmp_path / "reader" / "onefmt_open.py", text)
        monkeypatch.setenv("LAB_CUT_S", str(second))
        monkeypatch.setenv("LAB_READER_PATH", str(path))
        monkeypatch.delitem(sys.modules, "child.cut_reader", raising=False)
        return importlib.import_module("child.cut_reader")
    return make


# ---------- the list and the hook ----------

def test_extra_site_places_itself(site):
    assert site.hooks == [site.it.hook]
    assert type(sys.meta_path[0]).__name__ == "Finder"
    assert site.lines() == []


def test_extra_site_does_nothing_without_a_list(monkeypatch, tmp_path):
    quiet = Site(monkeypatch, tmp_path, active=False)
    assert quiet.hooks == [] and type(sys.meta_path[0]).__name__ != "Finder"
    quiet.it.note("open", "/x")
    assert not quiet.path.exists()


def test_extra_site_notes_each_thing_once(site):
    for _ in range(2):
        site.it.note("open", "/café")
    site.it.note("start", "/café")
    assert site.lines() == [["open", "/café"], ["start", "/café"]]


def test_extra_site_note_path(site, tmp_path):
    (tmp_path / "real").write_text("x", encoding="utf-8")
    (tmp_path / "link").symlink_to(tmp_path / "real")
    for given in (tmp_path / "link", str(tmp_path / "two"), str(tmp_path / "three").encode(), 7, None):
        site.it.note_path(given)
    root = Path(tmp_path).resolve()
    assert site.lines() == [["open", str(root / x)] for x in ("real", "two", "three")]


def test_extra_site_at_work_nests(site):
    """Two levels deep the opens are the reader's; only once both are left are they the rule's."""
    with site.it.at_work():
        with site.it.at_work():
            site.it.note_path("/one")
        site.it.note_path("/two")
        site.it.hook("subprocess.Popen", ("/bin/three",))
    site.it.note_path("/four")
    assert site.lines() == [["open", "/four"]]


@pytest.mark.parametrize(("event", "args", "want"), [
    ("open", ("/a", "r", 0), [["open", "/a"]]),
    ("sqlite3.connect", ("/b",), [["open", "/b"]]),
    ("sqlite3.connect", (":memory:",), []),
    ("import", ("json",), []),
    ("subprocess.Popen", ("/bin/echo", []), [["start", "/bin/echo"]]),
    ("os.system", (b"ls",), [["start", "b'ls'"]]),
    ("os.exec", ("/bin/a",), [["start", "/bin/a"]]),
    ("os.posix_spawn", ("/bin/b",), [["start", "/bin/b"]]),
    ("os.spawn", (1, "/bin/c"), [["start", "1"]]),
    ("pty.spawn", (["sh"],), [["start", "['sh']"]]),
    ("os.fork", (), [["start", "os.fork"]])])
def test_extra_site_hook(site, event, args, want):
    site.it.hook(event, args)
    assert site.lines() == want


def test_extra_site_note_named(site, tmp_path):
    root = tmp_path.resolve() / "data"
    for name in ("a.parquet", "b.parquet", "c.parquet", "d.parquet", "e1.csv", "e2.csv"):
        H.put(root / name, "x")
    site.it.note_named([str(root / "a.parquet"), [f"file://{root}/b.parquet"], 5, None, str(root / "gone"),
                        f"select * from '{root}/c.parquet' join \"{root}/d.parquet\"", (str(root / "e*.csv").encode(),)])
    assert sorted(site.lines()) == [["open", str(root / x)] for x in
                                    ("a.parquet", "b.parquet", "c.parquet", "d.parquet", "e1.csv", "e2.csv")]


@pytest.mark.parametrize("pattern", ["?1.txt", "[f]1.txt", "f*.txt"])
def test_extra_site_note_named_patterns(site, tmp_path, pattern):
    path = H.put(tmp_path.resolve() / "f1.txt", "x")
    site.it.note_named([str(path.parent / pattern)])
    assert site.lines() == [["open", str(path)]]


def test_extra_site_watch(site, tmp_path):
    one, two = (H.put(tmp_path.resolve() / x, "x") for x in ("one", "two"))

    def add(a, b="", c=1):
        """Said."""
        return (a, b, c)
    seen = site.it.watch(add)
    assert seen(str(one), b=str(two), c=3) == (str(one), str(two), 3)
    assert (seen.__name__, seen.__doc__) == ("add", "Said.")
    assert site.lines() == [["open", str(one)], ["open", str(two)]]


class Plain:
    """A class of Python's."""

    def __init__(self, path, more=None):
        self.path, self.more = path, more


def test_extra_site_watched_class_of_python(site, tmp_path):
    one, two = (H.put(tmp_path.resolve() / x, "x") for x in ("one", "two"))
    mine = type("Mine", (Plain,), {})
    assert site.it.watched_class(mine) is mine
    made = mine(str(one), more=str(two))
    assert (made.path, made.more) == (str(one), str(two))
    assert site.lines() == [["open", str(one)], ["open", str(two)]]


def test_extra_site_watched_class_native(site, tmp_path):
    """A class whose methods cannot be set gets one of its own, under its name."""
    one = H.put(tmp_path.resolve() / "one", "x")
    got = site.it.watched_class(frozenset)
    assert got is not frozenset and issubclass(got, frozenset) and got.__name__ == "frozenset"
    assert list(got([str(one)])) == [str(one)]
    assert site.lines() == [["open", str(one)]]


class Stiff:
    """An owner with one call that cannot be set, one that can, a hidden one, a value and a class."""

    value = 3
    kind = Plain

    @property
    def locked(self):
        return str

    def free(self, path):
        return path

    def _hidden(self, path):
        return path


def test_extra_site_watch_all(site, tmp_path):
    one, two = (H.put(tmp_path.resolve() / x, "x") for x in ("one", "two"))
    owner = Stiff()
    site.it.watch_all(owner)
    assert owner.free(str(one)) == str(one) and owner._hidden(str(two)) == str(two)
    assert (owner.value, owner.kind) == (3, Plain)
    assert site.lines() == [["open", str(one)]]


def test_extra_site_watch_all_goes_on_after_one_that_cannot_be_set(site, tmp_path):
    one = H.put(tmp_path.resolve() / "one", "x")

    class Owner:
        def zeta(self, path):
            return path

        @property
        def alpha(self):
            return len
    owner = Owner()
    site.it.watch_all(owner)
    assert owner.zeta(str(one)) == str(one) and site.lines() == [["open", str(one)]]


def test_extra_site_watch_module(site, tmp_path):
    one, two, three = (H.put(tmp_path.resolve() / x, "x") for x in ("one", "two", "three"))
    mod = types.SimpleNamespace(read=lambda p: p, Opener=type("Opener", (Plain,), {}), other=lambda p: p)
    site.it.watch_module(mod, ("gone", "read", "Opener"))
    mod.read(str(one))
    mod.Opener(str(two))
    mod.other(str(three))
    assert site.lines() == [["open", str(one)], ["open", str(two)]]


def test_extra_site_watch_module_whole(site, tmp_path):
    """With no names, every public call of the module and of its connection and relation."""
    paths = [H.put(tmp_path.resolve() / x, "x") for x in ("one", "two", "three")]
    con, rel = (type(n, (), {"go": lambda self, p: p}) for n in ("DuckDBPyConnection", "DuckDBPyRelation"))
    mod = types.SimpleNamespace(sql=lambda p: p, DuckDBPyConnection=con, DuckDBPyRelation=rel)
    site.it.watch_module(mod, ())
    mod.sql(str(paths[0]))
    con().go(str(paths[1]))
    rel().go(str(paths[2]))
    assert site.lines() == [["open", str(p)] for p in paths]
    site.it.watch_module(types.SimpleNamespace(), ())


def test_extra_site_finder(site, tmp_path, monkeypatch):
    finder = sys.meta_path[0]
    assert isinstance(finder, site.it.Finder) and finder.find_spec("json") is None
    placed = finder.find_spec("onefmt_open")
    assert placed.name == "onefmt_open" and placed.origin == str(H.PROGRAM.parent.resolve() / "child" / "cut_reader.py")
    one, two = (H.put(tmp_path.resolve() / x, "x") for x in ("one", "two"))
    H.put(tmp_path / "mods" / "native_lib.py", "def read(p):\n    return p\n\n\ndef other(p):\n    return p\n")
    monkeypatch.syspath_prepend(str(tmp_path / "mods"))
    monkeypatch.setitem(site.it.NATIVE, "native_lib", ("read",))
    monkeypatch.setitem(site.it.NATIVE, "no_such_native_lib", ("read",))
    assert finder.find_spec("no_such_native_lib") is None
    monkeypatch.delitem(sys.modules, "native_lib", raising=False)
    got = importlib.import_module("native_lib")
    monkeypatch.delitem(sys.modules, "native_lib")
    assert got.read(str(one)) == str(one) and got.other(str(two)) == str(two)
    assert site.lines() == [["open", str(one)]]


def test_extra_site_finder_hands_on_the_package_path(site, tmp_path, monkeypatch):
    """A module inside a package is found by the package's path."""
    H.put(tmp_path / "mods" / "inner_one.py", "def read(p):\n    return p\n")
    monkeypatch.setitem(site.it.NATIVE, "pack.inner_one", ("read",))
    spec = sys.meta_path[0].find_spec("pack.inner_one", [str(tmp_path / "mods")])
    assert spec is not None and spec.origin == str(tmp_path / "mods" / "inner_one.py")


# ---------- the cut reader ----------

def test_extra_cut_read(cut):
    """Noon: steps 0 to 720 are stamped at or before it; 719 of each coin are withheld."""
    got = cut()
    values = got.read("A1.S01", "v", DAY, ["AAA", "BBB"])
    assert values.shape == (2, 1440)
    assert (values[:, :721] == np.arange(721) + 1.0).all() and np.isnan(values[:, 721:]).all()
    assert got.withheld() == 2 * 719
    assert np.isfinite(got.candidate("A1.S01", "v", DAY, ["AAA"])).sum() == 721
    assert got.withheld() == 3 * 719
    whole = got.read("A1.S01", "i", DAY, ["AAA"])
    assert whole[0, 720] == 721 and set(whole[0, 721:]) == {np.iinfo("i8").min}


@pytest.mark.parametrize(("second", "kept"), [(D0 - 1, 0), (D0, 1), (D0 + 59, 1), (D0 + 60, 2), (D0 + 86400, 1440),
                                              (D0 - 90000, 0), (D0 + 900000, 1440)])
def test_extra_cut_read_edges(cut, second, kept):
    got = cut(second)
    assert np.isfinite(got.read("A1.S01", "v", DAY, ["AAA"])).sum() == kept
    assert got.withheld() == 1440 - kept


def test_extra_cut_words_and_bands(cut):
    got = cut()
    words = got.text("C1.S01", DAY, ["AAA"])
    assert list(words[0, :721]) == ["word"] * 721 and set(words[0, 721:]) == {None}
    assert got.withheld() == 719
    bands = got.band("A1.S01", DAY, ["AAA"])
    assert set(bands[0, :721]) == {24} and set(bands[0, 721:]) == {-128}
    assert got.withheld() == 2 * 719


def test_extra_cut_at(cut):
    """300 s steps: 145 at or before noon, 143 after; of the six arrays the empty words count for nothing."""
    got = cut()
    rows = got.at("B1.S01", DAY, ["AAA"], 300)
    assert set(rows) == {"v", "text", "a", "reason", "o", "k"}
    assert np.isfinite(rows["v"]).sum() == 145 and [x for x in rows["text"][0] if x] == ["5.0"] * 145
    assert set(rows["a"][0, 145:]) == {np.iinfo("i4").min} and set(rows["a"][0, :145]) == {1}
    assert got.withheld() == 5 * 143
    assert np.isfinite(got.at("B1.S01", DAY, ["AAA"])["v"]).sum() == 721


@pytest.mark.parametrize(("kind", "field", "want"), [("f8", "w", None), ("O", "v", None), ("i8", "w", -1), ("i8", "band", -128),
                                                     ("i2", "v", -32768), ("u1", "v", 255)])
def test_extra_cut_nothing(cut, kind, field, want):
    got = cut()._nothing(np.dtype(kind), field)
    if kind == "f8":
        assert np.isnan(got)
    else:
        assert got == want


def test_extra_cut_full(cut):
    full = cut()._full
    assert full(np.array([1.0, np.nan, np.inf, 0.0])) == 2
    assert full(np.array([["a", "", None]], dtype=object)) == 1
    assert full(np.zeros((2, 3), "i4")) == 6


ODD = H.READER + '''

def odd(shape):
    return np.ones(shape)


SHAPES = {"flat": (1440,), "none": (1, 0), "uneven": (1, 7), "hour": (1, 24), "event": (1, 1440)}


def read(code, field, day, coins):
    return odd(SHAPES[code])


def step(code, day):
    if code == "hour":
        return 3600
    raise KeyError(code)


candidate = read


def text(code, day, coins):
    return odd(SHAPES[code])


band = text
'''


@pytest.mark.parametrize("call", ["read", "candidate", "text", "band"])
@pytest.mark.parametrize("code", ["flat", "none", "uneven"])
def test_extra_cut_an_array_of_no_even_steps(cut, site, call, code):
    got = cut(text=ODD)
    args = (code, "v", DAY, ["AAA"]) if call in ("read", "candidate") else (code, DAY, ["AAA"])
    with pytest.raises(AttributeError, match=f"cannot be cut: {call}"):
        getattr(got, call)(*args)
    assert ["uncut", call] in site.lines()


@pytest.mark.parametrize(("code", "kept"), [("hour", 13), ("event", 721)])
def test_extra_cut_the_clock_is_that_of_the_array(cut, code, kept):
    """An hourly reading: 00:00 to 12:00; one whose clock the store does not know: by its own steps."""
    assert np.isfinite(cut(text=ODD).read(code, "v", DAY, ["AAA"])).sum() == kept


@pytest.mark.parametrize("call", ["read", "candidate"])
def test_extra_cut_another_clock_than_the_store_says(cut, site, call):
    got = cut()
    with pytest.raises(AttributeError, match="cannot be cut"):
        getattr(got, call)("B1.S01", "v", DAY, ["AAA"])
    assert ["uncut", call] in site.lines()


@pytest.mark.parametrize("call", ["text", "band"])
def test_extra_cut_another_clock_of_words_and_bands(cut, site, call):
    with pytest.raises(AttributeError, match="cannot be cut"):
        getattr(cut(), call)("B1.S01", DAY, ["AAA"])
    assert ["uncut", call] in site.lines()


def test_extra_cut_price_bins(cut):
    got = cut()
    whole = got.price_bins(DAY, ("AAA", "BBB"))
    assert set(whole) == {"AAA", "BBB"} and set(whole["AAA"]) == {"te", "tl", "px", "hi", "lo", "n", "buy", "sell"}
    assert len(whole["AAA"]["te"]) == 14400 and whole["AAA"]["te"][-1] == NOON * 1_000_000
    assert len(whole["BBB"]["px"]) == 14400 and got.withheld() == 2 * 14400
    some = got.price_bins(DAY, ["AAA"], fields=("px", "te"))["AAA"]
    assert list(some) == ["px", "te"] and len(some["px"]) == 14400
    assert list(got.price_bins(DAY, ["AAA"], fields=("px",))["AAA"]) == ["px"]


def test_extra_cut_minute_close(cut):
    got = cut()
    series = got.minute_close(DAY, "AAA")
    assert len(series) == 1440 and series.notna().sum() == 720 and series[NOON] == 9.0 and np.isnan(series[NOON + 60])
    assert got.withheld() == 720


def test_extra_cut_minute_tables(cut):
    got = cut()
    assert list(got.slim("AAA")["t"])[-1] == NOON and len(got.slim("AAA")) == 720
    assert got.withheld() == 2 * 720
    assert len(got.hl_minutes(DAY, "AAA")) == 720
    assert got.withheld() == 3 * 720


def test_extra_cut_frame_by_the_minutes_end_in_words(cut):
    got = cut()
    ends = pd.to_datetime([NOON - 60, NOON, NOON + 1, NOON + 60], unit="s", utc=True)
    for column in (ends, ends.strftime("%Y-%m-%d %H:%M:%S")):
        assert list(got._cut_frame("slim", pd.DataFrame({"as_of_utc": column, "x": [1, 2, 3, 4]}))["x"]) == [1, 2]
    assert got.withheld() == 4


@pytest.mark.parametrize("call", ["slim", "hl_minutes"])
def test_extra_cut_a_minute_table_with_no_time(cut, site, call):
    got = cut(text=H.READER.replace('pd.DataFrame({"t": t, ', 'pd.DataFrame({"when": t, '))
    with pytest.raises(AttributeError, match=f"cannot be cut: {call}"):
        getattr(got, call)(*((DAY, "AAA") if call == "hl_minutes" else ("AAA",)))
    assert ["uncut", call] in site.lines()


def test_extra_cut_the_plain_names(cut, site):
    got = cut()
    assert (got.COINS, got.OPEN_COINS, got.PARTS) == (("AAA", "BBB"), ("AAA", "BBB", "MARKET"), ("PRICE", "BASE"))
    assert (got.FIRST, got.LAST) == (20251010, 20260531) and issubclass(got.Refused, Exception)
    assert (got.step("B1.S01", DAY), got.kind("B1.S01", DAY), got.kind("A1.S01", DAY)) == ("event", "ROWS", "CLOCK")
    assert set(got.codes(DAY)) == {"A1.S01", "B1.S01", "C1.S01"}
    with pytest.raises(AttributeError, match="__nothing__"):
        got.__getattr__("__nothing__")
    assert [x for x in site.lines() if x[0] == "uncut"] == []
    with pytest.raises(AttributeError, match="cannot be cut: pct"):
        getattr(got, "pct")  # noqa: B009
    assert [x for x in site.lines() if x[0] == "uncut"] == [["uncut", "pct"]]


def test_extra_cut_the_readers_folders(cut, site, tmp_path):
    """Folders named in capitals, alone or in a list; not a missing one, a relative one, the root or one in small letters."""
    for name in ("one", "two", "three", "four"):
        (tmp_path / name).mkdir()
    root = str(tmp_path.resolve())
    cut(text=H.READER + f'\nONE = "{root}/one"\nMANY = ["{root}/two", 5, ("{root}/three",)]\nBOTH = ("{root}/three",)\n'
                        f'GONE = "{root}/gone"\nREL = "."\nTOP = "/"\nsmall = "{root}/four"\nNUMBER = 4\n')
    folders = {text for kind, text in site.lines() if kind == "folder"}
    assert folders == {f"{root}/{x}" for x in ("one", "two", "three", "reader")}


def test_extra_cut_reader_at_work_is_not_listed(cut, site, tmp_path):
    """While the real reader loads and works, the opens are its own."""
    got = cut(text=H.READER + '\nimport sitecustomize as _s\n_s.note_path("/loading")\n\n\ndef kind(code, day):\n'
                              '    _s.note_path("/working")\n    return "X"\n')
    assert got.kind("A1.S01", DAY) == "X"
    assert [x for x in site.lines() if x[0] == "open"] == []


def test_extra_cut_a_reader_that_is_no_program(monkeypatch, site, cut, tmp_path):
    got = cut()
    path = H.put(tmp_path / "reader.txt", "x")
    with pytest.raises(ImportError, match="reader.txt"):
        got._load(str(path))


# ---------- the control ----------

@pytest.fixture
def control():
    return importlib.import_module("child.control_rule")


@pytest.mark.parametrize(("times", "want"), [([-1], 0), ([-1, 0], 1), ([], 1), ([-1, 0, 1], 1), ([0], 1)])
def test_extra_control_base(control, tmp_path, times, want):
    H.plant(tmp_path / "control.parquet", [{"t": NOON + x, "x": 1} for x in times] or [{"t": None, "x": 1}])
    assert control.base_leaks(str(tmp_path), NOON) == want


def raw_reader(tmp_path):
    """The planted reader itself, uncut."""
    path = H.put(tmp_path / "raw" / "onefmt_open.py", H.READER)
    return types.SimpleNamespace(**runpy.run_path(str(path)))


def test_extra_control_counts_what_an_uncut_reader_leaks(control, tmp_path, monkeypatch):
    """At noon: 14400 price bins, 720 minutes and 719 steps are later."""
    raw = raw_reader(tmp_path)
    assert control.bin_leaks(raw, DAY, "AAA", NOON) == 14400
    assert control.minute_leaks(raw, DAY, "AAA", NOON) == 720
    assert control.step_leaks(raw, DAY, "AAA", NOON) == 719
    monkeypatch.setitem(sys.modules, "onefmt_open", raw)
    assert control.ask_reader("ZZZ", NOON) == {"leaks": 14400 + 720 + 719, "withheld": 0, "first": 20251010, "coin": "AAA"}


def test_extra_control_gets_nothing_from_the_cut_reader(control, cut, monkeypatch):
    monkeypatch.setitem(sys.modules, "onefmt_open", cut())
    assert control.ask_reader("ZZZ", NOON) == {"leaks": 0, "withheld": 14400 + 720 + 719, "first": 20251010, "coin": "AAA"}


def test_extra_control_a_reader_that_names_or_gives_nothing(control, monkeypatch):
    monkeypatch.setitem(sys.modules, "onefmt_open", types.SimpleNamespace())
    assert control.ask_reader("ZZZ", NOON) == {"leaks": 0, "withheld": 0, "first": 0, "coin": "ZZZ"}
    monkeypatch.setitem(sys.modules, "onefmt_open", None)
    assert control.ask_reader("ZZZ", NOON) == {"leaks": 0, "withheld": 0, "first": 0, "coin": "ZZZ"}


@pytest.mark.parametrize(("broken", "want"), [(0, 719), (19, 719), (20, 0)])
def test_extra_control_tries_twenty_readings(control, broken, want):
    """Those that are no clock reading are passed over, up to the twentieth; the first that answers is the one counted."""
    asked = []

    def read(code, field, day, coins):
        asked.append((code, field, day, coins))
        if len(asked) <= broken:
            raise KeyError(code)
        return np.ones((1, 1440))
    reader = types.SimpleNamespace(codes=lambda day: {f"Z{i:02d}": 1 for i in reversed(range(30))}, read=read)
    assert control.step_leaks(reader, DAY, "AAA", NOON) == want
    assert asked == [(f"Z{i:02d}", "v", DAY, ["AAA"]) for i in range(min(broken + 1, 20))]


@pytest.mark.parametrize("as_program", [True, False])
def test_extra_control_called_as_a_rule(control, tmp_path, monkeypatch, as_program):
    """The base handed on whole is a leak, beside those of the reader; the row says no to its moment."""
    H.plant(tmp_path / "control.parquet", [{"t": NOON + x} for x in (-1, 0, 1)])
    monkeypatch.setitem(sys.modules, "onefmt_open", raw_reader(tmp_path))
    out = tmp_path / "answer.parquet"
    monkeypatch.setattr(sys, "argv", ["control_rule.py", "--coin", "BBB", "--t", str(NOON), "--bases", str(tmp_path),
                                      "--out", str(out)])
    if as_program:
        runpy.run_path(str(CONTROL), run_name="__main__")
    else:
        control.main()
    with pq.ParquetFile(out) as f:
        rows = f.read().to_pylist()
    assert rows == [{"leaks": 15840, "withheld": 0, "first": 20251010, "coin": "AAA", "picked": False}]


@pytest.mark.parametrize("gone", ["--coin", "--t", "--bases", "--out"])
def test_extra_control_needs_its_whole_call(control, monkeypatch, gone):
    call = [x for name in ("--coin", "--t", "--bases", "--out") if name != gone for x in (name, "1")]
    monkeypatch.setattr(sys, "argv", ["control_rule.py", *call])
    with pytest.raises(SystemExit) as stop:
        control.main()
    assert stop.value.code == 2
