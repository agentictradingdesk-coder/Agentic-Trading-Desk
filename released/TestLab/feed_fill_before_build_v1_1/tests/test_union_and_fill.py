"""union (day files by the nightly's programs, then the receipts) and fill / check (passed on to edition 1.0).

The nightly's programs are stand-ins with the arguments of FEEDDAY_V3.job.sh lines 57 to 82; they note how they were called.
The real programs on a real day belong to the judge (Accepted when 4)."""
import json
import os
import sys

import ffb_world as w
import pytest
from ffb_world import A, B, World, at

D, DAY = "20261211", "2026-12-11"
KINDS = sorted(w.KIND_OF)
NOTE = '''
import json, os, sys
def note(name):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calls.jsonl"), "a") as f:
        f.write(json.dumps([name] + sys.argv[1:]) + "\\n")
def arg(name):
    return sys.argv[sys.argv.index(name) + 1]
'''
BOOK = NOTE + '''
if __name__ == "__main__":
    note("%s")
    if "%s" == "feedbook_v3" and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "REFUSE")):
        sys.exit(2)
    os.makedirs(arg("--out"), exist_ok=True)
    with open(os.path.join(arg("--out"), "book.txt"), "w") as f:
        f.write(arg("--coins"))
'''
UNION = NOTE + '''
def coins_of(feed, D):
    return ["AAAUSDT", "BBBUSDT"]
if __name__ == "__main__":
    note("feedunion_v2")
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "BREAK")):
        print("planted end of the union"); sys.exit(5)
    out, D = arg("--out"), sys.argv[1]
    os.makedirs(os.path.join(out, "binance-futures"), exist_ok=True)
    for kind in ("trades", "book_ticker", "liquidations", "derivative_ticker", "book_snapshot_25", "quotes"):
        for coin in coins_of(None, D):
            name = "%s_%s_%s-%s-%s.csv.gz" % (kind, coin, D[:4], D[4:6], D[6:])
            with open(os.path.join(out, "binance-futures", name), "w") as f:
                f.write(kind)
    with open(os.path.join(out, "UNION_%s_%s.tsv" % (D, D)), "w") as f:
        f.write("planted\\n")
'''


def nightly(base):
    """A folder of stand-ins and the settings file that names them."""
    tools = os.path.join(str(base), "tools")
    files = {"feedunion_v1/feedunion_v2.py": UNION, "feedbook_v1/feedbook_v3.py": BOOK % ("feedbook_v3", "feedbook_v3"),
             "feedbook_v1/feedbook_v2.py": BOOK % ("feedbook_v2", "feedbook_v2"),
             "feedpack_v1/feedpack_derivative_ticker_v1.py": "", "feedpack_v1/feedpack_hl_v1.py": NOTE + 'note("feedpack_hl_v1")\n',
             "feedcommon_v1/feedcommon_v1.py": ""}
    for rel, text in files.items():
        path = os.path.join(tools, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
    os.makedirs(os.path.join(str(base), "code"))
    with open(os.path.join(str(base), "ROSTER.csv"), "w") as f:
        f.write("symbol\n")
    keys = {"NIGHTLY_TOOLS": tools, "HOME_CODE": os.path.join(str(base), "code"), "ROSTER": os.path.join(str(base), "ROSTER.csv"),
            "PYTHON": sys.executable}
    return keys, write_settings(base, keys)


def write_settings(base, keys):
    path = os.path.join(str(base), "settings.env")
    with open(path, "w") as f:
        f.write("# planted\n" + "".join("%s=%s\n" % kv for kv in keys.items()))
    return path


def finished(base):
    """A finished late day: A has a late trade and B a lost one; B's bookTicker has a late part; A's depth5 a late row."""
    world = World(base)
    world.many("trade", A, at(D, "05:10:00"), 25)
    world.add("trade", A, at(D, "05:20:00"), 30.0)
    world.lose(B, at(D, "05:40:00"))
    world.many("bookTicker", B, at(D, "17:10:00"), 25)
    world.add("bookTicker", B, at(D, "17:20:00"), 0.2, part="2026121118")
    world.many("depth5", A, at(D, "08:10:00"), 25)
    world.add("depth5", A, at(D, "08:20:00"), 4.0)
    world.seal().fill(D)
    world.late_ok(D)
    return world


def union(world, settings, root):
    return w.run("union", D, "--out-root", world.out, "--union-root", root, "--settings", settings)


def receipt(root, name):
    with open(os.path.join(root, name)) as f:
        lines = f.read().splitlines()
    rows = [ln.split("\t") for ln in lines if not ln.startswith("#")]
    return lines, [dict(zip(rows[0], r)) for r in rows[1:]]


def test_known_union_receipts_and_day_files(tmp_path):
    """Design step 7 with rulings 1 (3g, 4) and 3 (1): status, counts and the estimate line, for every kind."""
    world = finished(tmp_path / "w")
    keys, settings = nightly(tmp_path)
    root = str(tmp_path / "fu_late")
    before = w.tree(world.base)
    code, out, err = union(world, settings, root)
    assert code == 0, (out, err)
    assert w.tree(world.base) == before
    assert set(os.listdir(os.path.join(root, "binance-futures"))) == {
        "%s_%s_%s.csv.gz" % (k, c, DAY) for k in KINDS for c in (A, B)}
    assert set(os.listdir(root)) == {"binance-futures", "UNION_%s_%s.tsv" % (D, D), "FILL_%s_trades.tsv" % D,
                                     "FILL_%s_book_ticker.tsv" % D} | {"LATE_%s_%s.tsv" % (D, k) for k in KINDS}
    fixed = {("trades", A), ("book_ticker", B), ("book_snapshot_25", A), ("quotes", A)}
    cells = w.load_rows(world.done(D, "LATE_%s.parquet" % D)).to_pylist()
    for kind in KINDS:
        lines, rows = receipt(root, "LATE_%s_%s.tsv" % (D, kind))
        assert lines[0].startswith("#") and "estimate" in lines[0].lower(), kind
        assert [(r["stream"], r["symbol"]) for r in rows] == [(kind, A), (kind, B)]
        for r in rows:
            assert r["status"] == ("FIXED" if (kind, r["symbol"]) in fixed else "NO_LATE"), (kind, r)
            own = [c for c in cells if c["symbol"] == r["symbol"] and c["stream"] in w.KIND_OF[kind]]
            for name in ("rows", "late", "changed", "kept", "filled", "folded", "double"):
                assert int(r[name]) == sum(c[name] for c in own), (kind, r["symbol"], name)
            for when in ("before", "after"):
                worst = max(c[w.lag_name(c, "worst", when)] for c in own)
                assert abs(float(r[w.lag_name(r, "worst", when)]) - worst) < 0.01, (kind, r["symbol"], when)
                assert w.lag_name(r, "median", when)
    lines, _ = receipt(root, "LATE_%s_derivative_ticker.tsv" % D)
    assert [ln for ln in lines if ln.startswith("#") and "open_interest of a moved row is the newest received by its new arrival" in ln]
    for name, want in (("trades", {A: "NO_GAP", B: "FILLED"}), ("book_ticker", {A: "NOT_FILLED", B: "NOT_FILLED"})):
        lines, rows = receipt(root, "FILL_%s_%s.tsv" % (D, name))
        assert lines[0].startswith("#") and "estimate" in lines[0].lower()
        assert {r["symbol"]: r["status"] for r in rows} == want and {r["stream"] for r in rows} == {name}
    assert "feedunion_v2" in out and "feedbook_v3" in out


def calls_of(keys):
    with open(os.path.join(keys["NIGHTLY_TOOLS"], "calls.jsonl")) as f:
        return [json.loads(ln) for ln in f]


def test_known_union_calls_the_nightly_as_the_nightly_does(tmp_path):
    """Four book groups at most, all on late_(D)/feed, then one union with --derivative and the roster and without --hl."""
    world = finished(tmp_path / "w")
    keys, settings = nightly(tmp_path)
    assert union(world, settings, str(tmp_path / "fu_late"))[0] == 0
    calls, feed = calls_of(keys), world.done(D, "feed")
    books = [c for c in calls if c[0] == "feedbook_v3"]
    assert sorted(x for c in books for x in c[c.index("--coins") + 1].split(",")) == ["AAA", "BBB"] and len(books) <= 4
    for c in books:
        assert c[1] == D and "--no-pack" in c
        assert [c[c.index(k) + 1] for k in ("--feed", "--home-code", "--quote", "--depth5")] == [
            feed, keys["HOME_CODE"], "USDT", os.path.join(feed, "sealed")]
    (last,) = [c for c in calls if c[0] == "feedunion_v2"]
    assert calls[-1] == last and "--derivative" in last and "--hl" not in last and last[1] == D
    assert [last[last.index(k) + 1] for k in ("--feed", "--roster", "--home-code")] == [feed, keys["ROSTER"], keys["HOME_CODE"]]
    assert {c[0] for c in calls} == {"feedbook_v3", "feedunion_v2"}


def test_planted_a_refused_book_group_goes_to_feedbook_v2(tmp_path):
    """As the nightly: exit 2 of feedbook_v3, and only that, hands the group to feedbook_v2."""
    world = finished(tmp_path / "w")
    keys, settings = nightly(tmp_path)
    with open(os.path.join(keys["NIGHTLY_TOOLS"], "feedbook_v1", "REFUSE"), "w") as f:
        f.write("x")
    assert union(world, settings, str(tmp_path / "fu_late"))[0] == 0
    calls = calls_of(keys)
    groups = [sorted(c[c.index("--coins") + 1] for c in calls if c[0] == name) for name in ("feedbook_v3", "feedbook_v2")]
    assert groups[0] == groups[1] and groups[0]


def test_planted_a_failed_nightly_program_ends_with_3(tmp_path):
    """ARCHITECTURE.md 6.5: the program is named, its last lines are shown, and no union root stands there."""
    world = finished(tmp_path / "w")
    keys, settings = nightly(tmp_path)
    with open(os.path.join(keys["NIGHTLY_TOOLS"], "feedunion_v1", "BREAK"), "w") as f:
        f.write("x")
    root = str(tmp_path / "fu_late")
    code, _, err = union(world, settings, root)
    assert code == 3 and "feedunion_v2" in err and "planted end of the union" in err
    assert not os.path.exists(root) or os.listdir(root) == []


@pytest.fixture(scope="module")
def late_day(tmp_path_factory):
    """One finished late day for the refusals, which write nothing; None when there is no code yet."""
    try:
        return finished(tmp_path_factory.mktemp("shared") / "w")
    except AssertionError:
        return None


@pytest.mark.parametrize("key", ["NIGHTLY_TOOLS", "HOME_CODE", "ROSTER", "PYTHON"])
def test_planted_settings_without_a_key_or_its_path_name_the_key(tmp_path, late_day, key):
    """Ruling 2 point 2: a missing key, or a path that is not there, is REFUSED by name."""
    assert late_day is not None, "no finished late day"
    keys, _ = nightly(tmp_path)
    for bad in ({k: v for k, v in keys.items() if k != key}, dict(keys, **{key: str(tmp_path / "nowhere")})):
        settings = write_settings(tmp_path, bad)
        before = w.tree(tmp_path)
        code, _, err = union(late_day, settings, str(tmp_path / "fu_late"))
        assert code == 2 and "REFUSED" in err and key in err, err
        assert w.tree(tmp_path) == before


@pytest.mark.parametrize("case", ["live_union", "not_empty", "half_done", "unknown_key", "late_not_finished"])
def test_planted_union_refusals_write_nothing(tmp_path, late_day, case):
    """ASK.md example 3 and ARCHITECTURE.md 6.5: exit 2 and the disk as it was."""
    assert late_day is not None, "no finished late day"
    keys, settings = nightly(tmp_path)
    root, world = str(tmp_path / "fu_late"), late_day
    if case == "live_union":
        root = str(tmp_path / "feed_union_y26" / "fu_late")
        os.makedirs(os.path.dirname(root))
    elif case == "not_empty":
        os.makedirs(os.path.join(root, "binance-futures"))
    elif case == "half_done":
        os.makedirs(root + ".part")
    elif case == "unknown_key":
        settings = write_settings(tmp_path, dict(keys, SOMETHING_ELSE="1"))
    else:
        world = World(tmp_path / "w", quiet=False).seal().fill(D)
    before = w.tree(tmp_path)
    code, _, err = union(world, settings, root)
    assert code == 2 and "REFUSED" in err, err
    assert w.tree(tmp_path) == before


# ---------- fill and check ----------
EDITION = '''
import json, os, sys
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "seen.json"), "w") as f:
    json.dump(sys.argv[1:], f)
print("the edition speaks")
sys.exit(%d)
'''


def edition(base, folder, code):
    path = os.path.join(str(base), folder, "feed_fill_before_build.py")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(EDITION % code)
    return path


@pytest.mark.parametrize("code", [0, 2, 3, 7])
def test_known_fill_and_check_pass_everything_on(tmp_path, code):
    """Ruling 2 point 2: --fill-tool is taken out, all else goes on unchanged, edition 1.0's --settings too; its exit code comes
    back and the sha16 of the called program is printed."""
    tool = edition(tmp_path, "FEED_FILL_BEFORE_BUILD_V1_0", code)
    fill = ["fill", D, "--out-root", "/planted/out", "--feed", "/planted/feed_v2", "--refill-tool", "/planted/refill.sh",
            "--settings", "/planted/SETTINGS env", "--now", "2026-12-12T09:00:00Z"]
    for args in (fill, ["check", D, "--out-root", "/planted/out", "--now", "2026-12-12T09:00:00Z"]):
        for place in (2, len(args)):
            got, out, err = w.run(*args[:place], "--fill-tool", tool, *args[place:])
            with open(os.path.join(os.path.dirname(tool), "seen.json")) as f:
                assert json.load(f) == args
            assert got == code and w.sha16(tool) in out + err


def test_planted_fill_tool_through_current_is_refused(tmp_path):
    """Ruling 2 point 2: a version folder, never through current; and a program that is not there."""
    edition(tmp_path, "FEED_FILL_BEFORE_BUILD_V1_0", 0)
    os.symlink(str(tmp_path / "FEED_FILL_BEFORE_BUILD_V1_0"), str(tmp_path / "current"))
    before = w.tree(tmp_path)
    for path in (tmp_path / "current" / "feed_fill_before_build.py", tmp_path / "FEED_FILL_BEFORE_BUILD_V1_0" / "nowhere.py"):
        code, _, err = w.run("check", D, "--out-root", str(tmp_path / "out"), "--fill-tool", path)
        assert code == 2 and "REFUSED" in err, err
    assert w.tree(tmp_path) == before
