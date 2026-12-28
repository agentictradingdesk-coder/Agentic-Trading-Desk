"""news_watch T3 extra tests (tester, 8 Dec 2026): planted faults that survived the first T3 run.

Each test names the survivor it is written for. Every test calls main(argv) of the imported module through the T2 helper
run() (or a function of the imported module), never runpy. Sources: ask = ASK.md, answers.toml output_row / claims,
D5-D7 = decisions.toml (within 60 min), news_class DATA_DICTIONARY (calendar.json, expiry rules).
"""
import datetime as dt
import importlib
import sys
import time

import pyarrow.parquet as pq

from test_extra_lines import CLASS_H, FEED_H, class_us, live, live_case, write_csv, write_jsonl
from test_news_watch import (CLASS_CODE, M, history, item, make_case, make_guard, rows, run, run_case, story, summary,
                             utc)


def test_extra_refusal_names_cutoff_only_when_past_it(tmp_path):
    """x_check_day 9: a day before 2026-06-01 that is not allowed is refused (exit 2) without the cut-off words; a day
    on or after it names the cut-off (ask Example 3, design step 1, R12)"""
    g = make_guard(tmp_path, {("BTC", "2026-01-13")})
    a = tmp_path / "a"
    a.mkdir()
    code, err = history(tmp_path, "BTC", M, g, str(a))
    assert code == 2 and "2026-01-14" in err
    assert "cut-off" not in err
    code, err = history(tmp_path, "BTC", utc(2026, 6, 15, 10), g, str(a))
    assert code == 2 and "2026-06-15" in err and "cut-off" in err


def test_extra_why_names_level_p1(tmp_path):
    """x_judge 26: a news_class P1 item is moves_market yes and its why names the P1 rule (output_row: why = the rule)"""
    df = run_case(tmp_path, [item("p1", M - 600, level="P1")])
    r = rows(df, "BEFORE").set_index("item_id").loc["p1"]
    assert r["moves_market"] == "yes"
    assert "level P1" in r["why"]


def test_extra_background_story_is_large(tmp_path):
    """x_judge 82: a 10-source story known 90 min before is strength large exactly (claims: more than 60 min before ->
    at most large; 10 sources would be very large)"""
    df = run_case(tmp_path, story("bg", M - 90 * 60, 10, 0.0))
    b = rows(df, "BEFORE")
    assert len(b) == 10
    assert (b["strength"] == "large").all()
    assert (b["moves_market"] == "yes").all()


def deribit_event(month_first, month_last):
    if CLASS_CODE not in sys.path:
        sys.path.insert(0, CLASS_CODE)
    cal = importlib.import_module("nc_l3_calendar")
    us = int(importlib.import_module("nc_l0_base").US)
    evs = [x for x in cal.expiry_events(month_first, month_last) if x["source"] == "deribit"]
    assert len(evs) == 1
    return evs[0], us


def test_extra_scheduled_at_exactly_60_min(tmp_path):
    """x_summarize 28 and x_scheduled 39/67/91: a scheduled expiry exactly 60 min before the moment makes news_driven yes
    (D5-D7: within 60 min, 60 included); the SCHEDULED row keeps news_class's stream and impact (level), direction none"""
    ev, us = deribit_event("20260101", "20260131")
    t = int(ev["release_us"]) // us
    moment = t + 3600
    df = run_case(tmp_path, [], moment=moment)
    s = rows(df, "SCHEDULED").set_index("item_id")
    assert ev["item_id"] in s.index
    r = s.loc[ev["item_id"]]
    assert r["known_utc"] == t and r["minutes_before"] == 60.0
    assert r["stream"] == ev["stream"] and r["level"] == ev["impact"]
    assert r["direction"] == "none" and r["moves_market"] == "yes" and r["strength"] == "small"
    sm = summary(df)
    assert sm["news_driven"] == "yes" and sm["deciding_item_id"] == ev["item_id"]
    assert sm["minutes_since_known"] == 60.0


def test_extra_summary_scheduled_boundary_direct():
    """x_summarize 28: the imported summarize() at 60 min and at 61 min (D5-D7)"""
    import news_watch
    at = [dict(item_id="E", known_utc=M - 3600)]
    assert news_watch.summarize([], at, M) == ("yes", "E", 60.0)
    past = [dict(item_id="E", known_utc=M - 3660)]
    assert news_watch.summarize([], past, M)[0] == "cannot tell"


def test_extra_flush_id_without_list_names_it(tmp_path):
    """x_run_history 3: FLUSH_ID without --flush-list -> exit 3, stderr names the missing --flush-list (contract: stderr
    names what cannot be read)"""
    g, a = make_case(tmp_path, [])
    code, err = run(["history", "BTC_810", "--guard", g, "--archive", a, "--class-code", CLASS_CODE,
                     "--out", tmp_path / "out"])
    assert code == 3 and "--flush-list" in err


def test_extra_other_table_lines_ignored(tmp_path):
    """x_z_words 6: the MAIN table holds other register lines at the moment too; only Z1.S01-Z1.S05 and Z2.S02 are
    printed, the others never break the run (output_row, ruling news_watch_1 point 2)"""
    words = {("BTC", "2026-01-14"): {(M, "Z1.S01"): "w1", (M, "A9.S09"): "other line", (M, "Z1.S06"): "not asked"}}
    df = run_case(tmp_path, [], words=words)
    sm = summary(df)
    assert sm["z1_s01"] is not None and "w1" in sm["z1_s01"]
    assert "other line" not in sm["z1_s01"] and "not asked" not in sm["z1_s01"]
    for c in ("z1_s02", "z1_s03", "z1_s04", "z1_s05", "z2_s02"):
        assert sm[c] is None or sm[c] != sm[c]


def test_extra_live_item_values(tmp_path):
    """x_live_rows 42/96/112/119: live rows keep the feed url, the class kind; an item news_class has not classed yet is
    still listed with null class columns; an empty published time stays null (output_row: as the source gives them)"""
    us = class_us()
    now = int(time.time())
    fr, cr = live_case(tmp_path, now, us, calendar_events=False)
    known = now - 15 * 60
    day = dt.datetime.fromtimestamp(known, dt.timezone.utc).strftime("%Y%m%d")
    write_jsonl(fr / "live" / f"day={day}" / "seg_0002.jsonl",
                [dict(item_id="NOCLASS", source="n.com", published_utc="", known_at_utc=known * us, title="unclassed",
                      url="https://n.com/x")])
    write_csv(fr / "sealed" / f"day={day}" / "items.csv", FEED_H,
              [dict(item_id="NOPUB", source="p.com", published_utc="", known_at_utc=known * us, title="nopub",
                    url="https://p.com/y")])
    write_csv(cr / "sealed" / f"day={day}" / "class_002" / "class.csv", CLASS_H,
              [dict(item_id="NOPUB", coin="BTC", stream="CRYPTO", kind="post", level="P3", cluster_id="clP",
                    n_sources=1)])
    g = make_guard(tmp_path, {("BTC", "2026-01-14"), ("ETH", "2026-01-14")})
    code, err = live(tmp_path, g, fr, cr)
    assert code == 0, err
    df = pq.ParquetFile(tmp_path / "out" / "news_watch_live_BTC.parquet").read().to_pandas()
    b = rows(df, "BEFORE").set_index("item_id")
    assert "NOCLASS" in b.index and "NOPUB" in b.index
    nc = b.loc["NOCLASS"]
    assert nc["url"] == "https://n.com/x" and nc["title"] == "unclassed"
    assert nc["kind"] is None and nc["level"] is None and nc["stream"] is None
    assert nc["published_utc"] != nc["published_utc"] or nc["published_utc"] is None
    np_ = b.loc["NOPUB"]
    assert np_["kind"] == "post" and np_["url"] == "https://p.com/y"
    assert np_["published_utc"] != np_["published_utc"] or np_["published_utc"] is None
    lrow = b.loc["L7"]
    assert lrow["url"] == "https://s7.com/7" and lrow["kind"] == "news"
