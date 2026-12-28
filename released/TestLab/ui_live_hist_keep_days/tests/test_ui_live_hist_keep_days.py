"""Tests of ui_live_hist_keep_days (T2, TESTER8, 2026-12-12), written before the code, from SCOPE.md, answers.toml, ruling 2 and
ARCHITECTURE.md. Two files are under test: src/u2_livehist.py (the keeper) and src/u2_settings.py (the settings loader).

How they run: World builds a scratch history, export stores, Live cache and a copy of the real settings file, loads that copy with the
tool's own u2_settings.load, and calls the tool's main(DIR) with the name `time` in the tool's module replaced by Clock, so a walk over
midnight UTC takes no real time. Every sleep of the keeper's loop runs the next planned step. The released modules (u2_readers) come from
UI2_V2_119; the released keeper and loader are loaded under other names, only to compare.

The daily log line, as read here: "<UTC> deleted <piece>, <piece>", a deleted day is the piece "day=YYYYMMDD G.GG GB", and a day that is
left has its reason word in the same piece as its name ("day=YYYYMMDD SKIP_UNKNOWN").

The real history folder is only listed: names and sizes. Every delete runs on a scratch copy (ruling 2)."""
import calendar
import contextlib
import datetime
import fcntl
import importlib.util
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

sys.dont_write_bytecode = True          # nothing may be written in the released folder
REL = Path("${HOME_DIR}/volat_release/UI/UI2/UI2_V2_119")
REAL_SETTINGS = REL / "settings" / "ui2_settings.json"                          # real_sample 1
REAL_HIST = Path("${DATA_DRIVE}/research/current/ui2_live_hist")             # real_sample 2: listed only, never changed
REAL_COIN = Path("${HOME_DIR}/volat_store/livelayer_shadow/export_coin")       # real_sample 3: listed only


def by_path(name, path, package=None):
    """a module from its file, under a name of our choice; sys.path is put back (the released files add their own folder to it)"""
    kept = list(sys.path)
    spec = importlib.util.spec_from_file_location(name, path, submodule_search_locations=package)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    if package:
        sys.modules[name] = mod
    spec.loader.exec_module(mod)
    sys.path[:] = kept
    return mod


# only the released package u2_readers is put in reach, never the released code folder: with no code in src, `import u2_livehist`
# must fail and not find the released file of the same name
by_path("u2_readers", REL / "code" / "u2_readers" / "__init__.py", [str(REL / "code" / "u2_readers")])

import u2_livehist as K  # noqa: E402
import u2_settings as S  # noqa: E402

RK = by_path("released_livehist", REL / "code" / "u2_livehist.py")
RS = by_path("released_settings", REL / "code" / "u2_settings.py")
KEEPER = Path(str(K.__file__))
LOADER = Path(str(S.__file__))

TODAY = "20261213"                      # ask, Example 1
AT = "20261213T000007"                  # the clock time of the contract's example line
STAMP = "2026-12-13T00:00:07Z"
STORES = ("inputs", "coin", "ctxm")     # contract, input (2)
ABSENT = object()                       # the setting is not in the file


def back(n, today=TODAY):
    d = datetime.datetime.strptime(today, "%Y%m%d") - datetime.timedelta(days=n)
    return d.strftime("%Y%m%d")


def sized(path, n):
    """a file of n bytes, holes only, so a 1.79 GB day costs no disk"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.truncate(n)


def plant_day(root, day, size=3000):
    """a day folder as the keeper writes it (contract, input 2), `size` bytes in all"""
    p = root / f"day={day}"
    small = 10 if size >= 1000 else 0
    for s in STORES:
        sized(p / s / "codes.tsv", small)
        sized(p / s / "words.tsv", small)
        sized(p / s / "state.json", small)
    sized(p / "coin" / "BTC.bin", size - 9 * small)
    return p


def tree(root):
    """every entry under root: path -> size, 'dir' or the link's target; the lock file is left out"""
    out = {}
    for r, ds, fs in os.walk(root):
        for n in ds + fs:
            p = os.path.join(r, n)
            rel = os.path.relpath(p, root)
            if n == ".keeper.lock":
                continue
            out[rel] = "link " + os.readlink(p) if os.path.islink(p) else "dir" if os.path.isdir(p) else os.path.getsize(p)
    return out


def days_in(folder):
    return sorted(n[4:] for n in os.listdir(folder) if n.startswith("day=")) if os.path.isdir(folder) else []


class Clock:
    """stands in for the module `time` inside the keeper"""

    def __init__(self, at, on_sleep):
        self.set(at)
        self.on_sleep = on_sleep

    def set(self, at):
        self.now = float(calendar.timegm(time.strptime(at, "%Y%m%dT%H%M%S")))

    def time(self):
        return self.now

    def time_ns(self):
        return int(self.now * 1e9)

    def gmtime(self, secs=None):
        return time.gmtime(self.now if secs is None else secs)

    def strftime(self, fmt, t=None):
        return time.strftime(fmt, self.gmtime() if t is None else t)

    def sleep(self, _secs):
        self.on_sleep()

    def __getattr__(self, name):
        return getattr(time, name)


@contextlib.contextmanager
def environment(env):
    kept = {k: v for k, v in os.environ.items() if k.startswith("U2_")}
    for k in kept:
        del os.environ[k]
    os.environ.update(env)
    try:
        yield
    finally:
        for k in [k for k in os.environ if k.startswith("U2_")]:
            del os.environ[k]
        os.environ.update(kept)


class World:
    """one scratch copy of everything the keeper meets"""

    def __init__(self, root, keep: object = "2", allowed=True, hist=None):
        self.root = Path(root)
        self.hist = Path(hist) if hist else self.root / "hist"
        self.old = self.hist / "_old"
        self.dir = self.root / "run"
        self.cache = self.root / "cache"
        self.sealed = self.root / "sealed"
        self.exports = {s: self.root / f"export_{s}" for s in STORES}
        self.allowed = allowed
        for p in [self.root / "hist", self.cache, self.sealed, *self.exports.values()]:
            p.mkdir(parents=True, exist_ok=True)
        self.file = self.root / "ui2_settings.json"
        data = json.loads(REAL_SETTINGS.read_text())          # a copy of the real settings, its folders moved to scratch
        data["paths"].update({
            "U2_LIVE_HIST": str(self.hist), "U2_LIVE_CACHE": str(self.cache), "U2_LAB_DAYS_LIVE": str(self.sealed),
            "U2_API_LOG_DIR": str(self.root / "api_log"),
            "U2_LIVE_INPUTS": str(self.exports["inputs"]), "U2_LIVE_COIN": str(self.exports["coin"]),
            "U2_LIVE_CTXM": str(self.exports["ctxm"])})
        assert data["paths"]["U2_TRIM_KEEP_DAYS"] == "7"      # the released setting, which stays (SCOPE, Not its job)
        if keep is not ABSENT:
            data["paths"]["U2_HIST_KEEP_DAYS"] = keep
        self.file.write_text(json.dumps(data))

    def export(self, *days, stores=STORES):
        for s in stores:
            for d in days:
                (self.exports[s] / f"day={d}").mkdir(exist_ok=True)

    def env(self):
        """the U2_* values the server hands its keeper: the settings copy through the tool's loader. A keeper that may not delete is a
        test server's: its Live cache is another folder than the settings file's own (released live_keeper_only)"""
        env = {} if self.allowed else {"U2_LIVE_CACHE": str(self.root / "cache_of_a_test_server")}
        S.load(str(self.file), env)
        return env

    def run(self, at=AT, steps=(), mod=K):
        """the keeper's main from `at`: one pass, then one more pass after each step; -> its exit code"""
        left = list(steps)
        asked = self.dir / "hist.asked"

        def on_sleep():
            assert left, "the keeper did not end although nobody asked for over 1800 s"
            left.pop(0)(clock)
            t = clock.now if left else clock.now - 4000
            os.utime(asked, (t, t))

        clock = Clock(at, on_sleep)
        if left:
            self.dir.mkdir(exist_ok=True)
            asked.write_text("")
            os.utime(asked, (clock.now, clock.now))
        real = vars(mod)["time"]
        vars(mod)["time"] = clock
        try:
            with environment(self.env()):
                rc = mod.main(str(self.dir))
        finally:
            vars(mod)["time"] = real
        assert not left, "the keeper ended before the planned passes"
        return rc

    def log(self):
        p = self.dir / "hist_moves.log"
        return p.read_text().splitlines() if p.exists() else []

    def daily(self):
        """the log lines of the history trim, without the released trim lines"""
        return [x for x in self.log() if " trim " not in x]


def gone(line):
    """the deleted days of a log line with their size as written, in the line's order; _old/day= names are not deleted ones"""
    return re.findall(r"(?<!/)day=(\d{8}) (\d+\.\d\d) GB", line)


def reason(line, day):
    """the pieces of a log line that name this day (outside _old)"""
    return " | ".join(x for x in re.split(r"[,;] ", line) if re.search(rf"(?<!/)day={day}\b", x))


# ---------------------------------------------------------------- known answers

def test_known_example_1_the_day_before_yesterday_is_deleted_and_logged(tmp_path):
    w = World(tmp_path)
    plant_day(w.hist, "20261213", 5000)
    plant_day(w.hist, "20261212", 6000)
    plant_day(w.hist, "20261211", 1_790_000_000)
    w.export("20261211", "20261212", "20261213")
    exports = [tree(p) for p in w.exports.values()]
    assert w.run() == 0
    assert days_in(w.hist) == ["20261212", "20261213"]
    assert not w.old.exists()
    assert w.log() == [f"{STAMP} deleted day=20261211 1.79 GB", f"{STAMP} trim _old keep 7 days: nothing", f"{STAMP} trim cache keep 7 days: nothing"]
    assert [tree(p) for p in w.exports.values()] == exports
    with open(w.dir / "hist.json") as f:
        told = json.load(f)
    assert sorted(told) == ["hist", "made_ns", "ms", "read"] and told["hist"] == str(w.hist)


def test_known_several_days_in_one_line_oldest_first(tmp_path):
    w = World(tmp_path)
    for day, size in (("20261213", 1000), ("20261211", 250_000_000), ("20261209", 1_004_000_000), ("20261210", 1_006_000_000)):
        plant_day(w.hist, day, size)
    w.export("20261212", "20261213")
    assert w.run() == 0
    assert w.log()[0] == f"{STAMP} deleted day=20261209 1.00 GB, day=20261210 1.01 GB, day=20261211 0.25 GB"
    assert days_in(w.hist) == ["20261212", "20261213"]


def test_known_nothing_older_is_deleted_nothing(tmp_path):
    w = World(tmp_path)
    plant_day(w.hist, "20261213")
    plant_day(w.hist, "20261212")
    before = tree(w.hist)
    assert w.run() == 0
    assert w.log()[0] == f"{STAMP} deleted nothing"
    assert tree(w.hist) == before


def test_known_an_older_day_with_no_files_is_deleted(tmp_path):
    w = World(tmp_path)
    (w.hist / "day=20261210" / "coin").mkdir(parents=True)
    assert w.run() == 0
    assert w.log()[0] == f"{STAMP} deleted day=20261210 0.00 GB"
    assert not (w.hist / "day=20261210").exists()


WRONG = [ABSENT, "1", "0", "-3", "", "two", "3.5", 1, 0, -4, 3.5, None, True, [5], {"days": 5}]


@pytest.mark.parametrize("keep", WRONG, ids=lambda k: "absent" if k is ABSENT else repr(k))
def test_known_example_2_missing_wrong_or_below_2_gives_2(tmp_path, keep):
    w = World(tmp_path, keep)
    for n in range(7):
        plant_day(w.hist, back(n))
    assert w.run() == 0
    assert days_in(w.hist) == ["20261212", "20261213"]
    assert [d for d, _ in gone(w.log()[0])] == [back(n) for n in (6, 5, 4, 3, 2)]


@pytest.mark.parametrize("keep", ["4", 4], ids=["text", "bare number"])
def test_known_text_and_bare_number_are_the_same_setting(tmp_path, keep):
    w = World(tmp_path, keep)
    for n in range(7):
        plant_day(w.hist, back(n))
    assert w.run() == 0
    assert days_in(w.hist) == [back(3), back(2), back(1), back(0)]


@pytest.mark.parametrize("keep", ["1", "2", "3", "10"])
@pytest.mark.parametrize("held", [1, 2, 3, 10])
def test_known_walk_over_midnight_utc(tmp_path, held, keep):
    """Design, Generic: histories with 1, 2, 3 and 10 days. After each day change the folders are the newest N UTC days there were"""
    w = World(tmp_path, keep)
    for n in range(held):
        plant_day(w.hist, back(n))
    w.export(back(1), back(0))
    seen = []

    def to(at, new=None):
        def step(clock):
            seen.append(days_in(w.hist))
            clock.set(at)
            if new:
                w.export(new)           # the live layer opens the new day; the keeper makes the day's folder from it
        return step

    steps = [to("20261213T235959"), to("20261214T000000", "20261214"), to("20261215T000003", "20261215"), to("20261216T120000", "20261216")]
    assert w.run(steps=steps) == 0
    seen.append(days_in(w.hist))
    n = max(2, int(keep))
    first = min(back(held - 1), back(1))          # the keeper itself makes yesterday from the export
    for got, today in zip(seen, ["20261213", "20261213", "20261214", "20261215", "20261216"], strict=True):
        want = sorted(d for d in (back(i, today) for i in range(n)) if d >= first)
        assert got == want, today
    assert len(w.daily()) == 4                    # 13, 14, 15 and 16 December: one line a day, none at 23:59:59
    assert [x[:20] for x in w.daily()] == [STAMP, "2026-12-14T00:00:00Z", "2026-12-15T00:00:03Z", "2026-12-16T12:00:00Z"]
    assert not w.old.exists()


def test_known_the_step_runs_once_a_day(tmp_path):
    w = World(tmp_path)
    plant_day(w.hist, "20261210")
    later = [lambda c: c.set("20261213T080000"), lambda c: c.set("20261213T235959")]
    assert w.run(steps=later) == 0
    assert len(w.daily()) == 1 and len(w.log()) == 3


# ---------------------------------------------------------------- the settings loader

def test_known_loader_hands_the_key_on_and_the_environment_wins(tmp_path):
    w = World(tmp_path, "3")
    env = {}
    used = S.load(str(w.file), env)
    assert env["U2_HIST_KEEP_DAYS"] == "3" and used["U2_HIST_KEEP_DAYS"] == ("3", "file")
    env = {"U2_HIST_KEEP_DAYS": "5"}
    used = S.load(str(w.file), env)
    assert env["U2_HIST_KEEP_DAYS"] == "5" and used["U2_HIST_KEEP_DAYS"] == ("5", "env")
    env = {}
    used = S.load(str(World(tmp_path / "bare", 3).file), env)
    assert env["U2_HIST_KEEP_DAYS"] == "3" and used["U2_HIST_KEEP_DAYS"] == ("3", "file")


def test_recount_loader_equals_the_released_one_on_every_other_key(tmp_path):
    """the same file without the key gives the same environment; with it, only that key more"""
    plain, keyed = World(tmp_path / "p", ABSENT), World(tmp_path / "k", "3")
    got, want = {}, {}
    home = os.path.dirname(os.path.dirname(os.path.abspath(LOADER)))      # links not resolved, as the released loader does

    def same_home(used):
        return {k: (v[0].replace(home, "HOME").replace(str(REL), "HOME"), v[1]) for k, v in used.items()}

    assert same_home(S.load(str(plain.file), got)) == same_home(RS.load(str(plain.file), want))
    assert "U2_HIST_KEEP_DAYS" not in got
    assert sorted(got) == sorted(want) and got["U2_SETTINGS_FILE"] == str(plain.file)
    env = {}
    S.load(str(keyed.file), env)
    assert sorted(set(env) - set(got)) == ["U2_HIST_KEEP_DAYS"]


def change(paths, key, value):
    if value is ABSENT:
        del paths[key]
    else:
        paths[key] = value


@pytest.mark.parametrize("key,value", [("U2_NO_SUCH_KEY", "x"), ("U2_TRIM_KEEP_DAYS", ""), ("U2_TRIM_KEEP_DAYS", 7), ("U2_LIVE_HIST", None),
                                       ("U2_LAB_DAYS", "relative/folder"), ("U2_LAB_DAYS", ABSENT)])
def test_planted_wrong_other_keys_are_refused_as_released(tmp_path, key, value):
    """only the new key is forgiven: every other wrong key gives the released loader's own refusal, word for word"""
    w = World(tmp_path, ABSENT)
    data = json.loads(w.file.read_text())
    change(data["paths"], key, value)
    w.file.write_text(json.dumps(data))
    with pytest.raises(RS.SettingsRefused) as want:
        RS.load(str(w.file), {})
    with pytest.raises(S.SettingsRefused) as got:
        S.load(str(w.file), {})
    assert str(got.value) == str(want.value)


# ---------------------------------------------------------------- planted cases

@pytest.mark.parametrize("how", ["itself", "through a link"])
def test_planted_example_3_a_history_folder_that_is_old_is_refused(tmp_path, monkeypatch, capsys, how):
    old = tmp_path / "real_hist" / "_old"
    for n in (2, 5, 9):
        plant_day(old, back(n))
    hist = old
    if how == "through a link":
        hist = tmp_path / "link_to_old"
        hist.symlink_to(old)
    w = World(tmp_path, "2", hist=hist)
    w.export(back(0), back(1))
    before = tree(tmp_path)
    monkeypatch.setattr(sys, "argv", [str(KEEPER), "--serve", str(w.dir)])
    with environment(w.env()), pytest.raises(SystemExit) as end:
        runpy.run_path(str(KEEPER), run_name="__main__")
    assert end.value.code == 2
    assert "REFUSED" in capsys.readouterr().err
    assert tree(tmp_path) == before and not w.dir.exists()
    assert not (old / ".keeper.lock").exists()                   # nothing is made in it, not even the lock


def test_planted_days_already_in_old_are_not_touched(tmp_path):
    """ages 2 to 6 in _old: under the released 7 day rule, so nothing may take them; 8 days old goes by the released trim"""
    w = World(tmp_path)
    for n in (2, 3, 6, 8):
        plant_day(w.old, back(n), 4000)
    plant_day(w.hist, back(4))
    kept = {d: tree(w.old / f"day={d}") for d in (back(2), back(3), back(6))}
    assert w.run() == 0
    assert days_in(w.old) == sorted(kept)
    assert {d: tree(w.old / f"day={d}") for d in kept} == kept
    assert [d for d, _ in gone(w.log()[0])] == [back(4)]
    assert w.log()[1] == f"{STAMP} trim _old keep 7 days: day={back(8)} DELETED 0.00 GB"


def test_planted_a_day_also_in_old_is_deleted_outside_only(tmp_path):
    w = World(tmp_path)
    plant_day(w.hist, back(3), 500_000_000)
    plant_day(w.old, back(3), 7000)
    inside = tree(w.old)
    assert w.run() == 0
    assert days_in(w.hist) == [] and tree(w.old) == inside
    line = w.log()[0]
    assert gone(line) == [(back(3), "0.50")] and f"_old/day={back(3)}" in line


def test_planted_names_and_links_that_are_not_day_folders_stay(tmp_path):
    w = World(tmp_path)
    outside = plant_day(tmp_path / "elsewhere", back(5), 9000)
    (w.hist / f"day={back(5)}").symlink_to(outside)
    sized(w.hist / f"day={back(6)}", 100)                                         # a file, not a folder
    for name in ("day=20261399", "day=20260230", "day=2026120", "day=20261201_copy", "20261201", "notes"):
        sized(w.hist / name / "coin" / "BTC.bin", 50)
    plant_day(w.hist / "notes", back(7))                                          # a true day, but not directly under the history
    before, there = tree(w.hist), tree(outside)
    plant_day(w.hist, back(4), 20_000_000)
    assert w.run() == 0
    assert tree(w.hist) == before and tree(outside) == there
    assert gone(w.log()[0]) == [(back(4), "0.02")]


def note(p):
    sized(p / "REVIEW_note.md", 5)


def note_in_store(p):
    sized(p / "coin" / "draft.txt", 5)


def nested(p):
    sized(p / "coin" / "more" / "BTC.bin", 5)


def link_in_store(p):
    (p / "coin" / "ETH.bin").symlink_to(p / "coin" / "BTC.bin")


@pytest.mark.parametrize("plant", [note, note_in_store, nested, link_in_store])
def test_planted_unknown_content_stays_and_is_named(tmp_path, plant):
    w = World(tmp_path)
    plant(plant_day(w.hist, back(3)))
    plant_day(w.hist, back(2), 30_000_000)
    before = tree(w.hist / f"day={back(3)}")
    assert w.run() == 0
    assert days_in(w.hist) == [back(3)] and tree(w.hist / f"day={back(3)}") == before and not w.old.exists()
    line = w.log()[0]
    assert "SKIP_UNKNOWN" in reason(line, back(3)) and gone(line) == [(back(2), "0.03")]


def test_planted_a_day_the_keeper_would_make_again_waits(tmp_path):
    """just after midnight the live layer has not opened the new day: 11 December is still one of the two newest export days"""
    w = World(tmp_path)
    plant_day(w.hist, "20261211", 480_000_000)
    w.export("20261210", "20261211", "20261212")
    seen = []

    def wait(c):
        seen.append((days_in(w.hist), len(w.log())))
        c.set("20261213T000017")

    def opens(c):
        wait(c)
        c.set("20261213T000127")
        w.export("20261213")

    def after(c):
        wait(c)
        c.set("20261213T000137")

    assert w.run(steps=[wait, opens, after]) == 0
    assert seen == [(["20261211", "20261212"], 3), (["20261211", "20261212"], 3), (["20261212", "20261213"], 4)]
    first, second = w.daily()
    assert first.startswith(f"{STAMP} ") and "WAIT_EXPORT" in reason(first, "20261211") and gone(first) == []
    assert second == "2026-12-13T00:01:27Z deleted day=20261211 0.48 GB"
    assert not w.old.exists() and len(w.log()) == 4               # the released trims ran once


def test_planted_one_store_behind_is_enough_to_wait_and_each_day_goes_alone(tmp_path):
    w = World(tmp_path)
    plant_day(w.hist, "20261210", 10_000_000)
    plant_day(w.hist, "20261211", 20_000_000)
    w.export("20261212", "20261213", stores=("inputs", "coin"))
    w.export("20261210", "20261211", stores=("ctxm",))
    seen = []

    def opens(day, at):
        def step(c):
            seen.append(days_in(w.hist))
            c.set(at)
            w.export(day, stores=("ctxm",))
        return step

    assert w.run(steps=[opens("20261212", "20261213T000100"), opens("20261213", "20261213T000200")]) == 0
    assert seen == [["20261210", "20261211", "20261212", "20261213"], ["20261211", "20261212", "20261213"]]
    assert days_in(w.hist) == ["20261212", "20261213"]
    lines = w.daily()
    assert "WAIT_EXPORT" in reason(lines[0], "20261210") and "WAIT_EXPORT" in reason(lines[0], "20261211")
    assert [gone(x) for x in lines] == [[], [("20261210", "0.01")], [("20261211", "0.02")]]


def test_planted_a_failed_delete_is_logged_and_never_stops_the_keeper(tmp_path):
    w = World(tmp_path)
    plant_day(w.hist, back(4))
    plant_day(w.hist, back(3), 40_000_000)
    stuck = [w.hist / f"day={back(4)}" / s for s in STORES]
    for p in stuck:
        p.chmod(0o500)                                            # nothing in it can be deleted
    states = []

    def next_day(c):
        states.append((days_in(w.hist), (w.dir / "hist.json").exists()))
        for p in stuck:
            p.chmod(0o700)
        c.set("20261214T000005")

    try:
        assert w.run(steps=[next_day]) == 0
    finally:
        for p in stuck:
            if p.is_dir():
                p.chmod(0o700)
    assert states == [([back(4)], True)]
    first, second = w.daily()
    why = reason(first, back(4))
    assert "FAILED" in why and "PermissionError" in why and gone(first) == [(back(3), "0.04")]
    assert [d for d, _ in gone(second)] == [back(4)] and second.startswith("2026-12-14T00:00:05Z ")
    assert days_in(w.hist) == [] and len(w.log()) == 6            # the released trim lines followed both days


def test_planted_a_second_keeper_on_the_same_history_does_nothing(tmp_path):
    w = World(tmp_path)
    plant_day(w.hist, back(5))
    with open(w.hist / ".keeper.lock", "a") as held:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert w.run() == 0
    assert days_in(w.hist) == [back(5)] and w.log() == []


def test_planted_wrong_arguments_give_the_released_usage_line(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [str(KEEPER), "--trim"])
    with pytest.raises(SystemExit) as end:
        runpy.run_path(str(KEEPER), run_name="__main__")
    assert end.value.code == 2
    assert capsys.readouterr().out == "USE: python3 -B u2_livehist.py --serve <dir>\n"


def test_cutoff_days_after_today_change_nothing(tmp_path):
    """the trim looks at no later day: folders dated after today stay, and the days that go are the same with and without them"""
    lines = []
    for name, later in (("without", ()), ("with", (-1, -2, -30))):
        w = World(tmp_path / name)
        for n in (*later, 0, 1, 2, 3):
            plant_day(w.hist, back(n))
        assert w.run() == 0
        assert days_in(w.hist) == sorted(back(n) for n in (*later, 0, 1))
        lines.append(w.log()[0])
    assert lines[0] == lines[1]


# ---------------------------------------------------------------- recount by separate code

def whole_number(text):
    return int(text) if isinstance(text, str) and re.fullmatch(r"[0-9]+", text) else 2


def recount(plan, keep, allowed, exports):
    """separate code for the end state, from what stood before the step. plan: age -> (outside, in_old, unknown, size) as planted.
    -> (ages outside after, ages in _old after, {age: word or size text} of the history line)"""
    newest = set()
    for ages in exports.values():
        newest |= set(sorted(ages)[:2])                           # the two newest days are the two smallest ages
    outside = {a for a, p in plan.items() if p[0]} | newest       # the keeper makes those before its daily step
    in_old = {a for a, p in plan.items() if p[1]}
    unknown = {a for a, p in plan.items() if p[2]}
    if not allowed:
        moved = {a for a in outside if a >= 2 and a not in in_old}
        return outside - moved, in_old | moved, {}
    words = {}
    for a in outside:
        if a >= max(2, whole_number(keep)):
            size = plan[a][3] if a in plan and plan[a][0] else 0
            words[a] = "WAIT_EXPORT" if a in newest else "SKIP_UNKNOWN" if a in unknown else f"{size / 1e9:.2f}"
    stay = {a for a in outside if words.get(a, "WAIT_EXPORT") in ("WAIT_EXPORT", "SKIP_UNKNOWN")}
    return stay, {a for a in in_old if a < 7 or a in unknown}, words   # _old: the released 7 day trim


PLANS = st.dictionaries(st.integers(0, 12), st.tuples(st.booleans(), st.booleans(), st.booleans(), st.integers(1000, 3_000_000_000)), max_size=7)
KEEPS = st.sampled_from(["1", "2", "3", "5", "9", "40", "", "x"])
EXPORTS = st.fixed_dictionaries({s: st.sets(st.integers(0, 12), max_size=3) for s in STORES})


@settings(max_examples=60, deadline=None)
@given(plan=PLANS, keep=KEEPS, allowed=st.booleans(), exports=EXPORTS)
def test_property_every_day_folder_ends_where_the_recount_says(plan, keep, allowed, exports):
    """the stamped measure: every day folder, its place and its word or size in the log"""
    with tempfile.TemporaryDirectory() as tmp:
        w = World(tmp, keep, allowed)
        for a, (out, old, unknown, size) in plan.items():
            for root, there in ((w.hist, out), (w.old, old)):
                if there:
                    p = plant_day(root, back(a), size)
                    if unknown:
                        sized(p / "note.md", 0)
        for s, ages in exports.items():
            w.export(*[back(a) for a in ages], stores=(s,))
        assert w.run() == 0
        stay, old_after, words = recount(plan, keep, allowed, exports)
        assert days_in(w.hist) == sorted(back(a) for a in stay)
        assert days_in(w.old) == sorted(back(a) for a in old_after)
        line = w.log()[0]
        if not allowed:
            assert " moved " in line and " deleted " not in line
            return
        sizes = {a: x for a, x in words.items() if x[0].isdigit()}
        assert gone(line) == [(back(a), sizes[a]) for a in sorted(sizes, reverse=True)]
        for a, x in words.items():
            if a not in sizes:
                assert x in reason(line, back(a))
        for a, p in plan.items():
            assert (f"_old/day={back(a)}" in line) == (a in sizes and p[1])


def no_roots(text, w):
    return text.replace(str(w.root), "ROOT")


def twin(tmp_path, plant, at=AT, **kw):
    """the same world twice: the tool's keeper on one, the released keeper on the other"""
    out = []
    for name, mod in (("tool", K), ("released", RK)):
        w = World(tmp_path / name, **kw)
        plant(w)
        rc = w.run(at, mod=mod)
        told = json.loads((w.dir / "hist.json").read_text())
        out.append((rc, {k: v for k, v in tree(w.root).items() if not k.startswith("run") and k != "ui2_settings.json"},
                    [no_roots(x, w) for x in w.log()], told["read"], no_roots(told["hist"], w)))
    return out


def a_busy_world(w):
    """days outside and in _old, one name in both, an unknown file, cache days with and without a sealed day, one hour of export rows"""
    for n in (0, 1, 2, 3, 9):
        plant_day(w.hist, back(n), 10_000_000 * (n + 1))
    note(w.hist / f"day={back(9)}")
    for n in (3, 5, 8, 20):
        plant_day(w.old, back(n))
    cache_days(w)
    w.export(back(0), back(1))
    d0 = calendar.timegm(time.strptime(TODAY, "%Y%m%d")) * 1_000_000
    rows = [f"C1\tBTC\t{d0 + i * 1_000_000}\t{d0 + i * 1_000_000 + 5000}\t{i}.5\t0\t\t" for i in range(6)]
    (w.exports["coin"] / f"day={TODAY}" / "export_00.tsv").write_text("".join(x + "\n" for x in rows))


def cache_days(w):
    for n in (0, 1, 6, 7, 11):
        sized(w.cache / back(n) / "px" / "BTC.bin", 100)
        sized(w.cache / back(n) / "ml.bin", 7)
    for n in (6, 7):
        sized(w.sealed / f"day={back(n)}" / "PRICE" / "index.json", 3)


def test_recount_a_keeper_that_may_not_delete_equals_the_released_one(tmp_path):
    """ruling 2, point 4: the same folders, the same log, the same hist.json as the released keeper; older days move, nothing is deleted"""
    tool, released = twin(tmp_path, a_busy_world, keep="5", allowed=False)
    assert tool == released
    assert tool[2][0] == f"{STAMP} moved day={back(9)} 0.10 GB, day={back(2)} 0.03 GB"
    assert "trim off: not the live cache" in tool[2][1] and len(tool[2]) == 2
    assert tool[3]["coin"] > 0


def test_recount_the_released_trims_and_the_rows_are_unchanged(tmp_path):
    """the live keeper with nothing older outside _old: all is as released, so the day picker's cache days too; one word changes"""
    def plant(w):
        a_busy_world(w)
        for n in (2, 3, 9):
            shutil.rmtree(w.hist / f"day={back(n)}")

    tool, released = twin(tmp_path, plant, keep="2")
    assert released[2][0] == f"{STAMP} moved nothing" and tool[2][0] == f"{STAMP} deleted nothing"
    assert tool[2][1:] == released[2][1:] and len(tool[2]) == 3
    assert (tool[0], tool[1], *tool[3:]) == (released[0], released[1], *released[3:])
    assert sorted(k for k in tool[1] if re.fullmatch(r"cache/\d{8}", k)) == [f"cache/{back(n)}" for n in (11, 6, 1, 0)]


def test_recount_no_history_folder_set_is_as_released(tmp_path):
    def plant(w):
        data = json.loads(w.file.read_text())
        del data["paths"]["U2_LIVE_HIST"]
        w.file.write_text(json.dumps(data))

    tool, released = twin(tmp_path, plant)
    assert tool == released and tool[2] == [] and tool[4] == ""


def test_known_the_command_itself_on_the_real_clock(tmp_path):
    """the card's command as its own process, the released readers through PYTHONPATH (contract, command)"""
    w = World(tmp_path, "3")
    today = time.strftime("%Y%m%d", time.gmtime())
    for n in (0, 1, 5, 6):                                        # none near the edge, so a midnight during the test changes nothing
        plant_day(w.hist, back(n, today), 60_000_000)
    env = {k: v for k, v in os.environ.items() if not k.startswith("U2_")}
    env.update(w.env(), PYTHONPATH=str(REL / "code"), PYTHONDONTWRITEBYTECODE="1")
    got = subprocess.run([sys.executable, "-B", str(KEEPER), "--serve", str(w.dir)], env=env, capture_output=True, text=True, timeout=60)
    assert (got.returncode, got.stdout, got.stderr) == (0, "", "")
    assert days_in(w.hist) == [back(1, today), today] and not w.old.exists()
    assert gone(w.log()[0]) == [(back(6, today), "0.06"), (back(5, today), "0.06")]


# ---------------------------------------------------------------- speed (Design, Speed budget: one day change under 5 s)

def test_speed_one_day_change_under_5_s(tmp_path):
    """one older day of 3 stores with 800 coin files each (more coins than any venue lists), two days kept, six days in _old"""
    w = World(tmp_path)
    for root, ages in ((w.hist, (0, 1, 2)), (w.old, (3, 4, 5, 6))):
        for n in ages:
            p = plant_day(root, back(n))
            for s in STORES if n <= 2 else ():
                for i in range(800):
                    sized(p / s / f"C{i}.bin", 2_000_000)
    w.export(back(0), back(1))
    t0 = time.perf_counter()
    assert w.run() == 0
    took = time.perf_counter() - t0
    assert days_in(w.hist) == [back(1), back(0)]
    assert took < 5.0, f"one day change took {took:.2f} s"


# ---------------------------------------------------------------- real data (names and sizes only)

def mirror(src, dst):
    """the real folder's names and sizes as empty-hole files in scratch; the real one is only listed"""
    dst.mkdir(parents=True, exist_ok=True)
    for r, ds, fs in os.walk(src):
        here = dst / os.path.relpath(r, src)
        for d in ds:
            (here / d).mkdir(parents=True, exist_ok=True)
        for f in fs:
            try:
                n = os.path.getsize(os.path.join(r, f))
            except FileNotFoundError:
                continue                                          # state.json.tmp of the live keeper, gone between the two calls
            if not f.endswith(".tmp") and f != ".keeper.lock":
                sized(here / f, n)


def real_copy(tmp_path):
    """-> (the world holding the copy, its day folders outside _old, the newest of them)"""
    assert REAL_HIST.is_dir(), f"{REAL_HIST} is not there: is the drive in?"
    w = World(tmp_path)
    mirror(REAL_HIST, w.hist)
    days = days_in(w.hist)
    assert days, "the real history holds no day folder"
    return w, days, days[-1]


def test_real_history_copy_over_the_day_edge(tmp_path):
    """the real day folders, copied by name and size: at the last second of the newest day nothing newer than its yesterday goes, and at
    00:00:00 UTC that yesterday goes; the sizes in the log equal a recount of the real sizes"""
    w, days, newest = real_copy(tmp_path)
    size = {d: sum(v for v in tree(w.hist / f"day={d}").values() if isinstance(v, int)) for d in days}
    in_old = {d: tree(w.old / f"day={d}") for d in days_in(w.old)}
    tomorrow = back(-1, newest)
    w.export(back(1, newest), newest)
    before = []

    def midnight(c):
        before.append(days_in(w.hist))
        c.set(f"{tomorrow}T000000")
        w.export(tomorrow)

    assert w.run(f"{newest}T235959", steps=[midnight]) == 0
    assert before == [[back(1, newest), newest]]
    assert days_in(w.hist) == [newest, tomorrow]
    first, second = w.daily()
    assert gone(first) == [(d, f"{size[d] / 1e9:.2f}") for d in days if d < back(1, newest)]
    assert gone(second) == [(back(1, newest), f"{size.get(back(1, newest), 0) / 1e9:.2f}")]
    for d, held in in_old.items():                                # _old gains none and loses only what the released 7 day trim takes
        if d > back(6, newest):
            assert tree(w.old / f"day={d}") == held
    assert set(days_in(w.old)) <= set(in_old)
    assert (REAL_HIST / f"day={newest}").is_dir()


def test_real_one_day_is_still_in_the_export_folders(tmp_path):
    """Meanings decided: a deleted day is a display copy. A real history day with rows has its hour files in the real export store"""
    w, days, newest = real_copy(tmp_path)
    held = [d for d in days if any(n.startswith("export_") for n in os.listdir(REAL_COIN / f"day={d}"))]
    assert newest in held
    w.export(*[n[4:] for n in os.listdir(REAL_COIN) if re.fullmatch(r"day=\d{8}", n)], stores=("coin",))
    last_two = days_in(w.exports["coin"])[-2:]
    assert w.run(f"{back(-5, newest)}T000000") == 0               # five days on, the live layer standing still: its two newest days wait
    assert days_in(w.hist) == last_two
    for d in last_two:
        assert "WAIT_EXPORT" in reason(w.log()[0], d)


def edition(root, loader):
    """the released edition with this loader in its place, the rest linked, as Scribe would install it"""
    code = root / "code"
    code.mkdir(parents=True)
    for p in REL.iterdir():
        if p.name != "code":
            (root / p.name).symlink_to(p)
    for p in (REL / "code").iterdir():
        if p.name not in ("u2_settings.py", "u2_livehist.py", "u2_server.py", "__pycache__"):
            (code / p.name).symlink_to(p)
    shutil.copy(REL / "code" / "u2_server.py", code)
    shutil.copy(loader, code / "u2_settings.py")
    shutil.copy(KEEPER, code)
    return code


def start_server(code, settings_file, out):
    """the server as ui2.sh starts it, on a free port, with one face; -> what it printed, and its exit code or None when it was serving"""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("U2_", "PYTHON"))}
    env.update(U2_SETTINGS=str(settings_file), U2_FACES="livemetrics", PYTHONDONTWRITEBYTECODE="1")
    python = json.loads(REAL_SETTINGS.read_text())["python"]
    with open(out, "w") as f:
        p = subprocess.Popen([python, "-B", "u2_server.py", "0"], cwd=code, env=env, stdout=f, stderr=subprocess.STDOUT)
        end = time.monotonic() + 90
        while p.poll() is None and "pyarrow" not in out.read_text() and time.monotonic() < end:
            time.sleep(0.1)
        with contextlib.suppress(subprocess.TimeoutExpired):
            p.wait(1.0)
        rc = p.poll()
        p.kill()
        p.wait()
    return out.read_text(), rc


def test_real_server_starts_with_the_key_and_the_released_loader_refuses_it(tmp_path):
    """ruling 2, point 8: a copy of the real settings with the key"""
    w = World(tmp_path / "w", "2")
    said, rc = start_server(edition(tmp_path / "next", LOADER), w.file, tmp_path / "next.txt")
    assert "UI2 spine -> " in said and "SettingsRefused" not in said, said[-600:]
    assert rc is None or "PermissionError" in said, said[-600:]   # inside the agents' sandbox a port cannot be opened; all else ran
    said, rc = start_server(edition(tmp_path / "back", REL / "code" / "u2_settings.py"), w.file, tmp_path / "back.txt")
    assert rc == 1 and "SETTINGS_UNKNOWN_KEY U2_HIST_KEEP_DAYS" in said and "UI2 spine" not in said
