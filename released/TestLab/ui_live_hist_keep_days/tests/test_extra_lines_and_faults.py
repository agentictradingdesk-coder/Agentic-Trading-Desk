"""Extra tests of ui_live_hist_keep_days (T3, TESTER8, 2026-12-12): the failure paths and exact texts the locked T2 file leaves open.
Every delete runs in a scratch world of the T2 file (World); no real folder is named here."""
import json
import os
import shutil

import pytest
import test_ui_live_hist_keep_days as T

K, S, RS = T.K, T.S, T.RS
back, STAMP = T.back, T.STAMP


# ---------------------------------------------------------------- the keeper

def test_x_the_whole_line_names_each_left_day_with_its_reason(tmp_path, monkeypatch):
    w = T.World(tmp_path)
    T.plant_day(w.hist, back(6), 500_000_000)
    T.plant_day(w.old, back(6))
    T.note(T.plant_day(w.hist, back(5)))
    T.plant_day(w.hist, back(4))
    T.plant_day(w.hist, back(3))
    T.plant_day(w.hist, back(2), 20_000_000)
    w.export(back(4))
    real = shutil.rmtree

    def rmtree(p, *a, **k):
        if str(p).endswith(back(3)):
            raise PermissionError("planted")
        real(p, *a, **k)

    monkeypatch.setattr(shutil, "rmtree", rmtree)
    assert w.run() == 0
    assert w.log()[0] == (f"{STAMP} deleted day={back(6)} 0.50 GB, day={back(2)} 0.02 GB; left _old/day={back(6)}, "
                          f"day={back(5)} SKIP_UNKNOWN, day={back(4)} WAIT_EXPORT, day={back(3)} FAILED PermissionError")
    assert T.days_in(w.hist) == [back(5), back(4), back(3)]


def test_x_nothing_deleted_but_a_day_left(tmp_path):
    w = T.World(tmp_path)
    T.note(T.plant_day(w.hist, back(5)))
    assert w.run() == 0
    assert w.log()[0] == f"{STAMP} deleted nothing; left day={back(5)} SKIP_UNKNOWN"


def test_x_trim_hist_gives_bytes_and_words_and_never_takes_yesterday(tmp_path):
    for n in range(6):
        T.plant_day(tmp_path, back(n), 4000 + n)
    T.note(tmp_path / f"day={back(5)}")
    got = K.trim_hist(str(tmp_path), T.TODAY, 0, {back(4)})
    assert got == [(back(5), 0, "SKIP_UNKNOWN"), (back(4), 0, "WAIT_EXPORT"), (back(3), 4003, "DELETED"), (back(2), 4002, "DELETED")]
    assert T.days_in(tmp_path) == [back(5), back(4), back(1), back(0)]


def test_x_trim_hist_only_the_days_asked(tmp_path):
    for n in (2, 3, 4):
        T.plant_day(tmp_path, back(n), 4000)
    assert K.trim_hist(str(tmp_path), T.TODAY, 2, set(), {back(3)}) == [(back(3), 4000, "DELETED")]
    assert T.days_in(tmp_path) == [back(4), back(2)]


def test_x_digits_that_are_not_plain_ones_are_no_day_name(tmp_path):
    name = "day=" + "".join(chr(0x0660 + int(c)) for c in back(5))      # int() reads these digits too
    T.sized(tmp_path / name / "coin" / "BTC.bin", 10)
    T.plant_day(tmp_path, back(3))
    assert K.older_days(str(tmp_path), T.TODAY, 2) == [back(3)]


def test_x_keep_days_without_the_setting_or_with_odd_digits(monkeypatch):
    monkeypatch.delenv("U2_HIST_KEEP_DAYS", raising=False)
    assert K.keep_days() == 2
    for text, want in (("\u00b3", 2), ("\u0665", 2), ("2", 2), ("3", 3), ("12", 12)):
        monkeypatch.setenv("U2_HIST_KEEP_DAYS", text)
        assert K.keep_days() == want, text


def test_x_days_made_again_takes_two_true_names_per_store_and_skips_a_missing_store(tmp_path, monkeypatch):
    w = T.World(tmp_path)
    w.export("20261209", "20261210", "20261211", stores=("ctxm",))
    for name in ("day=2026121", "day=20261212_copy", "dax=20261213", "zzz"):
        (w.exports["ctxm"] / name).mkdir()
    w.exports["inputs"].rmdir()                                         # the first store is missing, the last one still counts
    here = tmp_path / "here"
    (here / "day=20261201").mkdir(parents=True)
    monkeypatch.chdir(here)                                             # a store with no setting must not become the current folder
    env = w.env()
    del env["U2_LIVE_COIN"]
    with T.environment(env):
        assert K.days_made_again() == {"20261210", "20261211"}


def test_x_a_missing_store_does_not_stop_the_daily_step(tmp_path):
    w = T.World(tmp_path)
    w.exports["inputs"].rmdir()
    T.plant_day(w.hist, back(3), 10_000_000)
    assert w.run() == 0
    assert w.log()[0] == f"{STAMP} deleted day={back(3)} 0.01 GB"


def test_x_a_waiting_day_stays_while_the_keeper_may_not_delete(tmp_path):
    w = T.World(tmp_path)
    T.plant_day(w.hist, back(2), 10_000_000)
    w.export(back(2), back(1))
    own = w.file.read_text()
    seen = []

    def not_live(c):
        data = json.loads(own)
        data["paths"]["U2_LIVE_CACHE"] = str(tmp_path / "another_cache")
        w.file.write_text(json.dumps(data))
        w.export(back(0))
        c.set("20261213T000100")

    def live_again(c):
        seen.append((T.days_in(w.hist), len(w.log())))
        w.file.write_text(own)
        c.set("20261213T000200")

    assert w.run(steps=[not_live, live_again]) == 0
    assert seen == [([back(2), back(1), back(0)], 3)]
    assert T.days_in(w.hist) == [back(1), back(0)] and not w.old.exists()
    assert w.daily()[1:] == [f"2026-12-13T00:02:00Z deleted day={back(2)} 0.01 GB"]


def test_x_a_failed_released_trim_is_logged_and_the_keeper_goes_on(tmp_path, monkeypatch):
    def broken(*_a):
        raise ValueError("planted")

    monkeypatch.setattr(K.T, "trim_hist_old", broken)
    w = T.World(tmp_path)
    T.plant_day(w.hist, back(3), 10_000_000)
    assert w.run() == 0
    assert w.log() == [f"{STAMP} deleted day={back(3)} 0.01 GB", f"{STAMP} trim FAILED ValueError: planted"]
    assert (w.dir / "hist.json").is_file()


def test_x_the_loop_reads_each_store_tells_its_time_and_sleeps_only_when_idle(tmp_path, monkeypatch):
    calls, slept = [], []

    def keep_once(*a, **k):
        calls.append((a, k))
        vars(K)["time"].now += 0.5                                      # the scratch clock of World.run
        return 7 if len(calls) == 2 else 0                              # rows in the first pass only

    def sleep(clock, secs):
        slept.append((secs, len(calls)))
        clock.on_sleep()

    monkeypatch.setattr(K.H, "keep_once", keep_once)
    monkeypatch.setattr(T.Clock, "sleep", sleep)
    w = T.World(tmp_path)
    w.dir = tmp_path / "not" / "there" / "run"
    w.dir.mkdir(parents=True)
    assert w.run(steps=[lambda _c: None]) == 0
    one_pass = [((str(w.exports[s]), str(w.hist), s), {"max_bytes": 64_000_000}) for s in ("inputs", "coin", "ctxm")]
    assert sorted(map(str, calls[:3])) == sorted(map(str, one_pass)) and len(calls) == 9
    assert slept == [(10.0, 6)]                                         # none after the pass with rows, one after the idle pass
    told = json.loads((w.dir / "hist.json").read_text())
    start = T.calendar.timegm((2026, 12, 13, 0, 0, 7))
    assert told == {"made_ns": int((start + 4.5) * 1e9), "read": {"inputs": 0, "coin": 0, "ctxm": 0}, "ms": 1500, "hist": str(w.hist)}


def test_x_it_ends_only_after_more_than_1800_s(tmp_path):
    w = T.World(tmp_path)
    w.dir.mkdir()
    asked = w.dir / "hist.asked"
    asked.write_text("")
    now = T.calendar.timegm((2026, 12, 13, 0, 0, 7))
    os.utime(asked, (now - 1800, now - 1800))
    with pytest.raises(AssertionError, match="did not end"):
        w.run()
    os.utime(asked, (now - 1801, now - 1801))
    assert w.run() == 0


def test_x_folders_are_made_and_the_names_written_are_exact(tmp_path):
    """the lab disk finds a name in any case, so the folders are listed"""
    w = T.World(tmp_path, hist=tmp_path / "deep" / "er" / "hist")
    w.dir = tmp_path / "not" / "there" / "run"
    assert w.run() == 0
    assert sorted(os.listdir(w.dir)) == ["hist.json", "hist_moves.log"]
    assert os.listdir(w.hist) == [".keeper.lock"]


def test_x_the_refusal_names_the_folder(tmp_path, capsys):
    old = tmp_path / "h" / "_old"
    T.plant_day(old, back(5))
    w = T.World(tmp_path, hist=old)
    assert w.run() == 2
    said = capsys.readouterr()
    assert (said.out, said.err) == ("", f"REFUSED U2_LIVE_HIST is an _old folder: {old}\n")
    assert T.days_in(old) == [back(5)]


# ---------------------------------------------------------------- the settings loader: every refusal is the released one, word for word

def both_refuse(path, env=None):
    said = []
    for mod in (S, RS):
        with pytest.raises(mod.SettingsRefused) as no:
            mod.load(path, dict(env or {}))
        said.append(str(no.value))
    assert said[0] == said[1]
    return said[0]


@pytest.mark.parametrize("text,word", [("{", "SETTINGS_UNREADABLE "), ("[1]", "SETTINGS_NO_PATHS "), ('{"paths": 5}', "SETTINGS_NO_PATHS "),
                                       ("{}", "SETTINGS_NO_PATHS ")])
def test_x_a_settings_file_of_the_wrong_shape_is_refused(tmp_path, text, word):
    p = tmp_path / "s.json"
    p.write_text(text)
    assert both_refuse(str(p)).startswith(f"{word}{p}")


def test_x_a_missing_settings_file_is_refused(tmp_path):
    p = tmp_path / "none.json"
    assert both_refuse(str(p)).startswith(f"SETTINGS_UNREADABLE {p}: ")


def test_x_every_unknown_and_every_missing_key_is_named(tmp_path):
    w = T.World(tmp_path)
    data = json.loads(w.file.read_text())
    del data["paths"]["U2_HIST_KEEP_DAYS"]                              # the released loader would name it as unknown too
    for k in ("U2_LAB_DAYS", "U2_FEED_ROOT"):
        del data["paths"][k]
    w.file.write_text(json.dumps(data))
    assert both_refuse(str(w.file)) == "SETTINGS_MISSING_KEY U2_FEED_ROOT, U2_LAB_DAYS"
    data["paths"].update(U2_B="x", U2_A="x")
    w.file.write_text(json.dumps(data))
    assert both_refuse(str(w.file)) == "SETTINGS_UNKNOWN_KEY U2_A, U2_B"


def test_x_home_path_parts():
    assert S.home_path("U2_LIVE_CLASSPATH", "tree/a::/abs/b:tree/../c") == f"{S.HOME}/tree/a:/abs/b:{S.HOME}/c"


def test_x_where_the_settings_file_is_looked_for(tmp_path, monkeypatch):
    """the path given, then U2_SETTINGS, then the home's own file; an environment value wins, an empty one does not"""
    files = {}
    for name, keep in (("given", "3"), ("named", "4"), ("home", "5")):
        files[name] = T.World(tmp_path / name, keep).file
    monkeypatch.setattr(S, "DEFAULT", str(files["home"]))
    for path, env, want in ((str(files["given"]), {"U2_SETTINGS": str(files["named"])}, "3"),
                            (None, {"U2_SETTINGS": str(files["named"])}, "4"), (None, {}, "5")):
        S.load(path, env)
        assert env["U2_HIST_KEEP_DAYS"] == want
    env = {"U2_LAB_DAYS": "/from/env", "U2_FEED_ROOT": "", "U2_HIST_KEEP_DAYS": ""}
    used = S.load(str(files["given"]), env)
    paths = json.loads(files["given"].read_text())["paths"]
    assert used["U2_LAB_DAYS"] == ("/from/env", "env") and env["U2_LAB_DAYS"] == "/from/env"
    assert used["U2_FEED_ROOT"] == (paths["U2_FEED_ROOT"], "file") and env["U2_FEED_ROOT"] == paths["U2_FEED_ROOT"]
    assert used["U2_HIST_KEEP_DAYS"] == ("3", "file") and env["U2_HIST_KEEP_DAYS"] == "3"
    monkeypatch.chdir(files["given"].parent)
    env = {}
    S.load(files["given"].name, env)
    assert env["U2_SETTINGS_FILE"] == os.path.join(os.getcwd(), files["given"].name)


def test_x_apply_once_fills_the_environment_one_time(tmp_path, monkeypatch):
    w = T.World(tmp_path, "6")
    monkeypatch.setattr(S, "USED", None)
    with T.environment({"U2_SETTINGS": str(w.file)}):
        first = S.apply_once()
        assert os.environ["U2_HIST_KEEP_DAYS"] == "6" and first["U2_HIST_KEEP_DAYS"] == ("6", "file")
        os.environ["U2_HIST_KEEP_DAYS"] = "9"
        assert S.apply_once() is first
