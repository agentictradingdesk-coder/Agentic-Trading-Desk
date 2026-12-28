"""news_watch T3 extra tests (tester, 8 Dec 2026): the lines the T2 tests never ran.

Failure paths (exit 3, nothing written: ARCHITECTURE 6.5), the GDELT day fetch when an archive day file is missing (design
step 2, answers.toml input (3)), live mode on news_feed / news_class stores (ask Output, live), and the __main__ line.
Every test calls main(argv) of the imported module through the T2 helper run(), never runpy, except the one __main__ test.
The network is never reached: urllib.request.urlopen is replaced by a stand-in.
"""
import datetime as dt
import importlib.util
import io
import json
import runpy
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import pyarrow.parquet as pq

from test_news_watch import (CLASS_CODE, FLUSH, M, history, item, make_case, make_guard, read_out, rows, run, summary,
                             write_archive)


def no_output(out):
    return not Path(out).exists() or not any(Path(out).iterdir())


def class_us():
    spec = importlib.util.spec_from_file_location("nc_l0_base_t3", Path(CLASS_CODE) / "nc_l0_base.py")
    assert spec is not None and spec.loader is not None
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return int(m.US)


# ---------------------------------------------------------------- failure paths, exit 3, nothing written
def test_extra_guard_raises_on_load(tmp_path):
    """ARCHITECTURE 6.5: a guard file that fails on import -> exit 3"""
    g = tmp_path / "bad_guard_t3a.py"
    g.write_text("raise RuntimeError('broken guard')\n")
    a = write_archive(tmp_path, [], ["20260114"])
    code, err = history(tmp_path, "BTC", M, str(g), a)
    assert code == 3 and "FAILED" in err
    assert no_output(tmp_path / "out")
    assert "bad_guard_t3a" not in sys.modules


def test_extra_guard_not_python(tmp_path):
    """a guard path that is no python module -> exit 3"""
    g = tmp_path / "guard.txt"
    g.write_text("x\n")
    code, _ = history(tmp_path, "BTC", M, str(g), write_archive(tmp_path, [], ["20260114"]))
    assert code == 3
    assert no_output(tmp_path / "out")


def test_extra_class_code_missing(tmp_path):
    """news_class code folder missing -> exit 3"""
    g, a = make_case(tmp_path, [])
    code, err = run(["history", "--coin", "BTC", "--moment", M, "--guard", g, "--archive", a, "--class-code",
                     tmp_path / "no_code", "--out", tmp_path / "out"])
    assert code == 3 and "no_code" in err
    assert no_output(tmp_path / "out")


def test_extra_flush_list_unreadable(tmp_path):
    """flush list that is no parquet -> exit 3"""
    f = tmp_path / "flush.parquet"
    f.write_bytes(b"not parquet")
    g = make_guard(tmp_path, {("BTC", "2026-01-14")})
    code, err = run(["history", "BTC_810", "--flush-list", f, "--guard", g, "--archive", tmp_path / "a",
                     "--class-code", CLASS_CODE, "--out", tmp_path / "out"])
    assert code == 3 and "flush" in err
    assert no_output(tmp_path / "out")


def test_extra_history_missing_arguments(tmp_path):
    """history needs FLUSH_ID with --flush-list, or --coin and --moment, and --archive: each missing one -> exit 3"""
    g, a = make_case(tmp_path, [])
    base = ["--guard", g, "--class-code", CLASS_CODE, "--out", tmp_path / "out"]
    assert run(["history", "BTC_810"] + base + ["--archive", a])[0] == 3
    assert run(["history", "--coin", "BTC"] + base + ["--archive", a])[0] == 3
    assert run(["history", "--moment", M] + base + ["--archive", a])[0] == 3
    assert run(["history", "--coin", "BTC", "--moment", M] + base)[0] == 3
    assert no_output(tmp_path / "out")
    assert run(["history", "BTC_810", "--flush-list", FLUSH] + base + ["--archive", a])[0] == 2, "BTC_810 day not allowed here"


def test_extra_guard_table_unreadable(tmp_path):
    """the guard cannot open the day's MAIN table -> exit 3, never null words"""
    g, a = make_case(tmp_path, [item("a", M - 600)])
    (tmp_path / "TABLE" / "coin=BTC" / "day=20260114" / "MAIN.parquet").unlink()
    code, err = history(tmp_path, "BTC", M, g, a)
    assert code == 3 and "guard" in err
    assert no_output(tmp_path / "out")


# ---------------------------------------------------------------- the GDELT day fetch (archive day file missing)
class Resp:
    def __init__(self, raw):
        self.raw = raw

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return self.raw


def gkg_line(rid, date, domain, url, themes, tone, title):
    f = [""] * 27
    f[0], f[1], f[3], f[4], f[7], f[15] = rid, date, domain, url, themes, tone
    f[26] = f"<PAGE_TITLE>{title}</PAGE_TITLE>" if title else ""
    return "\t".join(f)


def gkg_zip(lines):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("x.gkg.csv", "\n".join(lines) + "\n")
    return b.getvalue()


def test_extra_gkg_fetch_builds_archive(tmp_path, monkeypatch):
    """design step 2: a missing archive day is fetched from the GKG 15-min files (file time = batch end = known time, D2),
    only crypto lines kept, published from GKG DATE (or the batch when empty), tone = first tone field; 404 batches skipped"""
    stamp = "20260114050000"
    b = 1768366800                                               # 2026-01-14 05:00 UTC
    lines = [gkg_line("g1", "20260114044500", "x.com", "https://x.com/1", "ECON", "-4.5,1,2", "Bitcoin falls"),
             gkg_line("g2", "", "y.com", "https://y.com/ethereum-news", "", "", ""),
             gkg_line("g3", "20260114044500", "z.com", "https://z.com/3", "SPORTS", "1.0", "Football results")]
    calls = []

    def fake(url, timeout=None):
        calls.append(url)
        if stamp in url:
            return Resp(gkg_zip(lines))
        raise urllib.error.HTTPError(url, 404, "nf", None, None)

    monkeypatch.setattr(urllib.request, "urlopen", fake)
    g, _ = make_case(tmp_path, [])
    a = tmp_path / "arch_empty"
    a.mkdir()
    code, err = history(tmp_path, "BTC", M, g, str(a))
    assert code == 0, err
    assert len(calls) == 96, "one UTC day = 96 batches"
    arch = pq.ParquetFile(a / "day=20260114.parquet").read().to_pandas()
    assert sorted(arch["item_id"]) == ["g1", "g2"]
    r = arch.set_index("item_id")
    assert r.loc["g1", "batch_utc"] == b and r.loc["g1", "published_utc"] == b - 900 and r.loc["g1", "tone"] == -4.5
    assert r.loc["g1", "title"] == "Bitcoin falls" and r.loc["g1", "source"] == "x.com"
    assert r.loc["g2", "published_utc"] == b and r.loc["g2", "tone"] != r.loc["g2", "tone"]
    assert not list(a.glob("*.part"))
    df = read_out(tmp_path / "out", "BTC", M)
    bf = rows(df, "BEFORE").set_index("item_id")
    assert sorted(bf.index) == ["g1", "g2"]
    assert (bf["known_utc"] == b).all() and (bf["minutes_before"] == 60.0).all()
    assert bf.loc["g1", "direction"] == "down" and bf.loc["g2", "direction"] == "none"


def test_extra_gkg_fetch_http_error(tmp_path, monkeypatch):
    """a fetch error other than 404 -> exit 3, nothing written, no archive day file"""
    def fake(url, timeout=None):
        raise urllib.error.HTTPError(url, 500, "server", None, None)

    monkeypatch.setattr(urllib.request, "urlopen", fake)
    g, _ = make_case(tmp_path, [])
    a = tmp_path / "arch_empty"
    a.mkdir()
    code, _ = history(tmp_path, "BTC", M, g, str(a))
    assert code == 3
    assert no_output(tmp_path / "out") and not any(a.iterdir())


def test_extra_gkg_fetch_network_down(tmp_path, monkeypatch):
    """no network -> exit 3, nothing written"""
    def fake(url, timeout=None):
        raise OSError("no route")

    monkeypatch.setattr(urllib.request, "urlopen", fake)
    g, _ = make_case(tmp_path, [])
    a = tmp_path / "arch_empty"
    a.mkdir()
    code, err = history(tmp_path, "BTC", M, g, str(a))
    assert code == 3 and "gdelt" in err.lower()
    assert no_output(tmp_path / "out")


# ---------------------------------------------------------------- live mode
def write_csv(p, header, recs):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(",".join(header) + "\n" + "".join(",".join(str(r.get(h, "")) for h in header) + "\n" for r in recs))


def write_jsonl(p, recs):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r) + "\n" for r in recs) + "\n")


FEED_H = ["item_id", "source", "published_utc", "known_at_utc", "title", "url"]
CLASS_H = ["item_id", "coin", "stream", "kind", "level", "cluster_id", "n_sources"]


def live_case(tmp, now, us, calendar_events=True):
    known = now - 20 * 60
    day = dt.datetime.fromtimestamp(known, dt.timezone.utc).strftime("%Y%m%d")
    feed = [dict(item_id=f"L{i}", source=f"s{i}.com", published_utc=(known - 300) * us, known_at_utc=known * us,
                 title=f"t{i}", url=f"https://s{i}.com/{i}") for i in range(12)]
    feed.append(dict(item_id="OLD", source="o.com", published_utc="", known_at_utc=(now - 10 * 3600) * us, title="old",
                     url="https://o.com"))
    feed.append(dict(item_id="ETHX", source="e.com", published_utc=known * us, known_at_utc=known * us, title="eth",
                     url="https://e.com"))
    cls = [dict(item_id=f"L{i}", coin="BTC", stream="CRYPTO", kind="news", level="P3", cluster_id="clL", n_sources=12)
           for i in range(12)]
    cls[0]["n_sources"] = ""
    cls.append(dict(item_id="ETHX", coin="ETH", stream="CRYPTO", kind="news", level="P1", cluster_id="clE", n_sources=1))
    fr, cr = tmp / "feed", tmp / "class"
    write_csv(fr / "sealed" / f"day={day}" / "items.csv", FEED_H, feed[:6])
    write_jsonl(fr / "live" / f"day={day}" / "seg_0001.jsonl", feed[6:])
    write_csv(cr / "sealed" / f"day={day}" / "class_001" / "class.csv", CLASS_H, cls[:6])
    write_jsonl(cr / "live" / f"day={day}" / "seg_0001.jsonl", cls[6:])
    if calendar_events:
        (cr / "state").mkdir(parents=True)
        (cr / "state" / "calendar.json").write_text(json.dumps(
            {"macro": [{"event_id": "EV1", "name": "CPI", "time_utc": (now - 600) * us, "impact": "high"}],
             "crypto": [{"event_id": "EV2", "name": "far", "time_utc": (now + 10 * 3600) * us}]}))
    return fr, cr


def live(tmp, g, fr, cr, coin="BTC"):
    return run(["live", "--coin", coin, "--feed-root", fr, "--class-root", cr, "--guard", g, "--class-code", CLASS_CODE,
                "--out", tmp / "out"])


def test_extra_live_reads_stores(tmp_path):
    """live: news_feed and news_class stores (sealed csv and live jsonl), times in the stores' clock (us), other coins' items
    left out, the class calendar in SCHEDULED within 4 h; a 12-source story 20 min old -> news_driven yes"""
    us = class_us()
    now = int(time.time())
    fr, cr = live_case(tmp_path, now, us)
    g = make_guard(tmp_path, {("BTC", "2026-01-14"), ("ETH", "2026-01-14")})
    code, err = live(tmp_path, g, fr, cr)
    assert code == 0, err
    p = tmp_path / "out" / "news_watch_live_BTC.parquet"
    df = pq.ParquetFile(p).read().to_pandas()
    b = rows(df, "BEFORE")
    assert sorted(b["item_id"]) == sorted(f"L{i}" for i in range(12)), "OLD out of the window, ETH's item left out"
    assert (b["known_utc"] == now - 1200).all() and (b["published_utc"] == now - 1500).all()
    assert (b["moves_market"] == "yes").all() and (b["strength"] == "very large").all()
    assert (b["direction"] == "none").all(), "live has no tone"
    assert len(rows(df, "AFTER")) == 0
    s = rows(df, "SCHEDULED")
    assert "EV1" in set(s["item_id"]) and "EV2" not in set(s["item_id"])
    ev = s[s["item_id"] == "EV1"].iloc[0]
    assert ev["known_utc"] == now - 600 and ev["title"] == "CPI" and ev["kind"] == "CALENDAR"
    sm = summary(df)
    assert sm["news_driven"] == "yes"
    assert sm["z1_s01"] is None or sm["z1_s01"] != sm["z1_s01"]


def test_extra_live_no_calendar_no_items(tmp_path):
    """live with empty stores and no calendar file: no BEFORE rows, news_driven not yes"""
    (tmp_path / "feed").mkdir()
    (tmp_path / "class").mkdir()
    g = make_guard(tmp_path, {("BTC", "2026-01-14")})
    code, err = live(tmp_path, g, tmp_path / "feed", tmp_path / "class")
    assert code == 0, err
    df = pq.ParquetFile(tmp_path / "out" / "news_watch_live_BTC.parquet").read().to_pandas()
    assert len(rows(df, "BEFORE")) == 0 and len(summary(df)) > 0
    assert summary(df)["news_driven"] != "yes"


def test_extra_live_unreadable_store(tmp_path):
    """a broken live segment -> exit 3, nothing written"""
    us = class_us()
    now = int(time.time())
    fr, cr = live_case(tmp_path, now, us, calendar_events=False)
    day = dt.datetime.fromtimestamp(now - 1200, dt.timezone.utc).strftime("%Y%m%d")
    (fr / "live" / f"day={day}" / "seg_0002.jsonl").write_text("{not json\n")
    g = make_guard(tmp_path, {("BTC", "2026-01-14")})
    code, _ = live(tmp_path, g, fr, cr)
    assert code == 3
    assert no_output(tmp_path / "out")


def test_extra_live_missing_arguments(tmp_path):
    """live needs --coin, --feed-root and --class-root -> exit 3"""
    g = make_guard(tmp_path, {("BTC", "2026-01-14")})
    code, _ = run(["live", "--coin", "BTC", "--guard", g, "--class-code", CLASS_CODE, "--out", tmp_path / "out"])
    assert code == 3
    assert no_output(tmp_path / "out")


def test_extra_main_line(tmp_path, monkeypatch):
    """run as a script: the exit code reaches the shell (sys.exit(main()))"""
    import news_watch
    g = make_guard(tmp_path, {("BTC", "2026-01-14")})
    monkeypatch.setattr(sys, "argv", ["news_watch.py", "live", "--guard", g, "--class-code", CLASS_CODE,
                                      "--out", str(tmp_path / "out")])
    try:
        runpy.run_path(news_watch.__file__, run_name="__main__")
        code = 0
    except SystemExit as e:
        code = e.code
    assert code == 3
