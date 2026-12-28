"""news_watch T3 extra tests (tester, 8 Dec 2026): two planted faults that survived the k check of 21:4xZ.

- summarize: a BEFORE item with moves_market yes that is not recent or not strong gives news_driven "cannot tell", never "no"
  (answers.toml claims: "no when no BEFORE item has moves_market yes, cannot tell otherwise").
- read_store: an empty level in a sealed news_class class.csv is null in the output, never empty text
  (answers.toml output_row: "level (string, news_class's values as stored, null when news_class gives none)").
Both call the imported module (main(argv) or its functions), never runpy.
"""
import datetime as dt
import time

import pyarrow.parquet as pq

import news_watch
from test_extra_lines import CLASS_H, FEED_H, class_us, live, write_csv
from test_news_watch import M, make_guard, rows


def test_extra_summary_cannot_tell_on_old_yes():
    """a yes item known 2 h before, strength small, no schedule -> cannot tell, deciding item named"""
    before = [dict(item_id="a", moves_market="yes", strength="small", known_utc=M - 7200),
              dict(item_id="b", moves_market="cannot tell", strength="small", known_utc=M - 60)]
    nd, dec, mins = news_watch.summarize(before, [], M)
    assert (nd, dec, mins) == ("cannot tell", "a", 120.0)


def test_extra_summary_no_without_yes():
    """no BEFORE item with moves_market yes and no schedule -> no"""
    before = [dict(item_id="b", moves_market="cannot tell", strength="large", known_utc=M - 60)]
    assert news_watch.summarize(before, [], M) == ("no", None, None)


def test_extra_live_empty_level_is_null(tmp_path):
    """sealed class.csv: one item with level P3, one with an empty level -> that one's level is null"""
    us = class_us()
    now = int(time.time())
    known = now - 20 * 60
    day = dt.datetime.fromtimestamp(known, dt.timezone.utc).strftime("%Y%m%d")
    feed = [dict(item_id=f"L{i}", source=f"s{i}.com", published_utc=(known - 300) * us, known_at_utc=known * us,
                 title=f"t{i}", url=f"https://s{i}.com/{i}") for i in range(2)]
    cls = [dict(item_id="L0", coin="BTC", stream="CRYPTO", kind="news", level="P3", cluster_id="c0", n_sources=1),
           dict(item_id="L1", coin="BTC", stream="CRYPTO", kind="news", level="", cluster_id="c1", n_sources=1)]
    fr, cr = tmp_path / "feed", tmp_path / "class"
    write_csv(fr / "sealed" / f"day={day}" / "items.csv", FEED_H, feed)
    write_csv(cr / "sealed" / f"day={day}" / "class_001" / "class.csv", CLASS_H, cls)
    g = make_guard(tmp_path, {("BTC", "2026-01-14")})
    code, err = live(tmp_path, g, fr, cr)
    assert code == 0, err
    df = pq.ParquetFile(tmp_path / "out" / "news_watch_live_BTC.parquet").read().to_pandas()
    b = rows(df, "BEFORE").set_index("item_id")
    assert len(b) == 2
    assert b.loc["L0", "level"] == "P3"
    assert b.loc["L1", "level"] is None
