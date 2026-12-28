"""news_watch T2 tests (tester, 8 Dec 2026), written before the code from ASK.md, SCOPE.md, answers.toml, decisions.toml and
ARCHITECTURE.md; src/ was never read.

Sources named beside each rule: ask = ASK.md (request), design = ASK.md design part, D1-D8 = decisions.toml / ARCHITECTURE 17,
ruling 1 = testlab/rulings/news_watch_1.md, claims = answers.toml claims (J1).

How the tool is run: main(argv) of the imported module (import news_watch), argv as the answers.toml command, history mode.
Non-real tests give --guard a stand-in module file (written per test into tmp_path, unique name) that offers guard_v9g's
names used for this tool with guard_v9g's signatures: ALLOWED_CD (frozenset of (coin, 'YYYY-MM-DD'), as guard_v8), ALLOWED,
NotAllowedDay, check(d, what='', coin=None), path(c, d, layer='SIZESPEED', root=None) and
open_table(c, d, layer='SIZESPEED', columns=None, filters=None, root=None). Its layer MAIN table copies the real MAIN schema
read through guard_v8 on 8 Dec 2026 (minute_t int64, part, row_t int64, tool, dim, edition, source_file, column, label, window,
class, text, offset int64, availability, causal; register lines in column 'column', words in 'text', three rows per line and
minute). The archive day files copy answers.toml input (3). --class-code is always the real news_class code.
test_real_* use the real guard_v9g, the real flush list and the real news_class code.
"""
import calendar
import contextlib
import datetime as dt
import importlib.util
import io
import random
import time
import uuid
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

FLUSH = "${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/EVENTCLOCK_MAG.parquet"
GUARD = ("${HOME_DIR}/volat_release/TestLab/day_guard/current/src/"
         "guard_v9g.py")
CLASS_CODE = "${HOME_DIR}/volat_release/Live/news_class/current/code"
ZCOLS = ["Z1.S01", "Z1.S02", "Z1.S03", "Z1.S04", "Z1.S05", "Z2.S02"]
ZOUT = ["z1_s01", "z1_s02", "z1_s03", "z1_s04", "z1_s05", "z2_s02"]  # answers.toml output_row
H = 3600


def utc(y, mo, d, h=0, mi=0):
    return calendar.timegm((y, mo, d, h, mi, 0))


# a plain Wednesday, far from any month-end Friday expiry and from US macro hours (window 02:00-10:00 UTC)
M = utc(2026, 1, 14, 6, 0)


# ---------------------------------------------------------------- stand-ins written per test
FAKE_GUARD = '''
import pyarrow as pa, pyarrow.parquet as pq
ALLOWED_CD = frozenset({allowed!r})
ALLOWED = frozenset(d for _, d in ALLOWED_CD)
class NotAllowedDay(Exception):
    pass
_MAIN = {main!r}
_ROOT = {root!r}
def check(d, what='', coin=None):
    if (coin, str(d)) not in ALLOWED_CD:
        raise NotAllowedDay('REFUSED: not one of the allowed days')
    return True
def path(c, d, layer='SIZESPEED', root=None):
    check(d, '', c)
    return _ROOT + '/coin=' + c + '/day=' + str(d).replace('-', '') + '/' + layer + '.parquet'
def open_table(c, d, layer='SIZESPEED', columns=None, filters=None, root=None):
    p = path(c, d, layer, root)
    import os
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    import pyarrow.dataset as ds
    f = pq.filters_to_expression(filters) if filters else None
    return ds.dataset(p).to_table(columns=columns, filter=f).to_pandas()
'''

MAIN_SCHEMA = pa.schema([("minute_t", pa.int64()), ("part", pa.string()), ("row_t", pa.int64()), ("tool", pa.string()),
                         ("dim", pa.string()), ("edition", pa.string()), ("source_file", pa.string()), ("column", pa.string()),
                         ("label", pa.string()), ("window", pa.string()), ("class", pa.string()), ("text", pa.string()),
                         ("offset", pa.int64()), ("availability", pa.string()), ("causal", pa.string())])

ARCH_SCHEMA = pa.schema([("item_id", pa.string()), ("batch_utc", pa.int64()), ("published_utc", pa.int64()),
                         ("source", pa.string()), ("title", pa.string()), ("url", pa.string()), ("tone", pa.float64()),
                         ("coin", pa.string()), ("stream", pa.string()), ("kind", pa.string()), ("level", pa.string()),
                         ("rule", pa.string()), ("cluster_id", pa.string()), ("n_sources", pa.int64())])


def guard_day(t):
    """guard day edges (d0, d0+86400]: a minute ending at 00:00 belongs to the day before (REAL DATA rule)"""
    return dt.datetime.fromtimestamp(t - 1, dt.timezone.utc).strftime("%Y-%m-%d")


def write_main(root, coin, day, words):
    """words: {(minute_t, column): text} -> a MAIN table of the real schema, three rows per line and minute as the real one"""
    rows = {f.name: [] for f in MAIN_SCHEMA}
    for (m, col), text in words.items():
        for win, t in (("now", "now " + text), ("last", "last minute " + text), ("ladder", "10m before " + text)):
            vals = dict(minute_t=m, part="INTO", row_t=m, tool="register", dim="known event", edition="REGISTER_NOW_V0_4",
                        source_file="x", column=col, label="lbl", window=win, **{"class": "not classed"}, text=t, offset=-1,
                        availability="SHOWN_UNPROVEN", causal="UNPROVEN")
            for k in rows:
                rows[k].append(vals[k])
    p = Path(root) / f"coin={coin}" / f"day={day.replace('-', '')}"
    p.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table(rows, schema=MAIN_SCHEMA), p / "MAIN.parquet")


def make_guard(tmp, allowed, words=None):
    """a stand-in guard module file; words = {(coin, day): {(minute_t, column): text}}"""
    root = tmp / "TABLE"
    root.mkdir(exist_ok=True)
    for (coin, day), w in (words or {}).items():
        write_main(root, coin, day, w)
    for coin, day in allowed:
        if (coin, day) not in (words or {}):
            write_main(root, coin, day, {})
    g = tmp / f"fake_guard_{uuid.uuid4().hex[:10]}.py"
    g.write_text(FAKE_GUARD.format(allowed=sorted(allowed), main={}, root=str(root)))
    return str(g)


def item(iid, known, source="a.com", tone=0.0, cluster=None, n=1, level="P3", published=None, title=None, coin="BTC"):
    return dict(item_id=iid, batch_utc=int(known), published_utc=int(known - 600 if published is None else published),
                source=source, title=title or f"title {iid}", url=f"https://{source}/{iid}", tone=tone, coin=coin,
                stream="CRYPTO", kind="news", level=level, rule="r", cluster_id=cluster or f"c_{iid}", n_sources=int(n))


def story(prefix, known, k, tone, level="P3"):
    """one story (one cluster_id) in k distinct domains, all in the same 15-minute batch, n_sources = k"""
    return [item(f"{prefix}{i}", known, source=f"s{i}.{prefix}.com", tone=tone, cluster=f"cl_{prefix}", n=k, level=level)
            for i in range(k)]


def write_archive(tmp, items, days):
    """ARCHIVE_DIR/day=YYYYMMDD.parquet (answers.toml input (3)); every day in days gets a file, so nothing is fetched"""
    a = tmp / "archive"
    a.mkdir(exist_ok=True)
    by = {d: [] for d in days}
    for x in items:
        d = dt.datetime.fromtimestamp(x["batch_utc"], dt.timezone.utc).strftime("%Y%m%d")
        by.setdefault(d, []).append(x)
    for d, xs in by.items():
        cols = {f.name: [x[f.name] for x in xs] for f in ARCH_SCHEMA}
        pq.write_table(pa.table(cols, schema=ARCH_SCHEMA), a / f"day={d}.parquet")
    return str(a)


def days_around(t, before=1, after=1):
    d0 = dt.datetime.fromtimestamp(t, dt.timezone.utc).date()
    return [(d0 + dt.timedelta(days=k)).strftime("%Y%m%d") for k in range(-before, after + 1)]


def run(argv):
    """-> (exit code, stderr text); main(argv) may return the code or raise SystemExit"""
    import news_watch
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        try:
            code = news_watch.main([str(a) for a in argv])
        except SystemExit as e:
            code = e.code
    return (0 if code is None else code), err.getvalue()


def history(tmp, coin, moment, guard, archive, look_back=240, out=None):
    out = out or (tmp / "out")
    return run(["history", "--coin", coin, "--moment", moment, "--guard", guard, "--archive", archive,
                "--class-code", CLASS_CODE, "--look-back-min", look_back, "--out", out])


def read_out(out, coin, moment):
    p = Path(out) / f"news_watch_{coin}_{moment}.parquet"  # answers.toml output_row file name
    assert p.exists(), f"no output {p}"
    return pq.ParquetFile(p).read().to_pandas()


def make_case(tmp, items, moment=M, coin="BTC", words=None, extra_days=()):
    days = days_around(moment)
    allowed = {(coin, f"{d[:4]}-{d[4:6]}-{d[6:]}") for d in days} | set(extra_days)
    g = make_guard(tmp, allowed, words)
    a = write_archive(tmp, items, days)
    return g, a


def run_case(tmp, items, look_back=240, moment=M, coin="BTC", words=None):
    g, a = make_case(tmp, items, moment, coin, words)
    code, err = history(tmp, coin, moment, g, a, look_back)
    assert code == 0, err
    df = read_out(tmp / "out", coin, moment)
    return df


def rows(df, block):
    return df[df["block"] == block]


def summary(df):
    s = rows(df, "SUMMARY")
    assert len(s) == 1, "one SUMMARY row per moment (answers.toml output_row)"
    return s.iloc[0]


def no_sched_near(df, moment, minutes=60):
    s = rows(df, "SCHEDULED")
    assert not ((s["known_utc"] - moment).abs() <= minutes * 60).any(), "precondition: no scheduled event within 60 min"


# ---------------------------------------------------------------- known answers
def test_known_blocks_and_minutes(tmp_path):
    """D2, D3, ask Not its job item 2: BEFORE only on known_utc <= moment, AFTER otherwise, window
    [moment - look_back*60, moment + 240*60], minutes_before = (moment - known_utc)/60"""
    its = [item("a", M - 30 * 60),                               # BEFORE, 30.0
           item("b", M + 15 * 60, published=M - 3600),            # published before, known after: AFTER, -15.0
           item("c", M),                                          # known exactly at the moment: BEFORE, 0.0
           item("d", M - 300 * 60),                               # before the 240 min look-back: not listed
           item("e", M + 300 * 60)]                               # after moment + 240 min: not listed
    df = run_case(tmp_path, its)
    b, a = rows(df, "BEFORE"), rows(df, "AFTER")
    assert sorted(b["item_id"]) == ["a", "c"]
    assert sorted(a["item_id"]) == ["b"]
    mb = dict(zip(df["item_id"], df["minutes_before"]))
    assert mb["a"] == 30.0 and mb["c"] == 0.0 and mb["b"] == -15.0
    assert (df["moment"] == M).all()
    kn = dict(zip(df["item_id"], df["known_utc"]))
    assert kn["b"] == M + 15 * 60, "known_utc is the batch end, never the published time (D2)"
    pub = dict(zip(df["item_id"], df["published_utc"]))
    assert pub["b"] == M - 3600


def test_known_look_back_other_than_240(tmp_path):
    """D3, design Generic: look_back_min other than 240 is honoured"""
    its = [item("d", M - 300 * 60), item("f", M - 100 * 60)]
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    df = run_case(tmp_path / "a", its, look_back=360)
    assert sorted(rows(df, "BEFORE")["item_id"]) == ["d", "f"]
    df2 = run_case(tmp_path / "b", its, look_back=60)
    assert len(rows(df2, "BEFORE")) == 0


def test_known_very_large_down_story_drives(tmp_path):
    """D5: story in 10+ sources within 60 min -> moves_market yes, strength very large; tone <= -3 -> down.
    D6: news_driven yes on it, minutes since known 20"""
    its = story("w", M - 20 * 60, 12, -5.0)
    df = run_case(tmp_path, its)
    no_sched_near(df, M)
    b = rows(df, "BEFORE")
    assert len(b) == 12
    assert (b["moves_market"] == "yes").all() and (b["direction"] == "down").all() and (b["strength"] == "very large").all()
    assert b["why"].map(lambda s: isinstance(s, str) and len(s) > 0).all()
    s = summary(df)
    assert s["news_driven"] == "yes"
    assert s["deciding_item_id"] in set(b["item_id"])
    assert s["minutes_since_known"] == 20.0


def test_known_large_up_story(tmp_path):
    """D5: 3-9 sources -> large; tone >= +3 -> up; D6 yes (large within 60 min)"""
    df = run_case(tmp_path, story("u", M - 45 * 60, 4, 4.0))
    no_sched_near(df, M)
    b = rows(df, "BEFORE")
    assert (b["moves_market"] == "yes").all() and (b["direction"] == "up").all() and (b["strength"] == "large").all()
    assert summary(df)["news_driven"] == "yes"


def test_known_background_cap(tmp_path):
    """D7: an item known more than 60 min before the moment has strength at most large; D6: then not yes"""
    df = run_case(tmp_path, story("o", M - 120 * 60, 12, -6.0))
    no_sched_near(df, M)
    b = rows(df, "BEFORE")
    assert len(b) == 12
    assert not (b["strength"] == "very large").any()
    assert summary(df)["news_driven"] != "yes"


def test_known_no_news(tmp_path):
    """D5 tone in (-3, 3) -> none; D6: no BEFORE item with moves_market yes -> news_driven no"""
    its = [item(f"q{i}", M - (i + 1) * 15 * 60, source=f"q{i}.com", tone=0.5, level="P3") for i in range(5)]
    df = run_case(tmp_path, its)
    no_sched_near(df, M)
    b = rows(df, "BEFORE")
    assert len(b) == 5
    assert not (b["moves_market"] == "yes").any()
    assert (b["direction"] == "none").all()
    assert (b["strength"] == "small").all(), "D5: 1-2 sources -> small"
    assert summary(df)["news_driven"] == "no"


def test_known_p1_moves_market(tmp_path):
    """D5: news_class level P1 -> moves_market yes; one source -> small; D6 then not yes (not large)"""
    df = run_case(tmp_path, [item("p", M - 10 * 60, level="P1", tone=-1.0)])
    no_sched_near(df, M)
    b = rows(df, "BEFORE").iloc[0]
    assert b["moves_market"] == "yes" and b["strength"] == "small" and b["direction"] == "none"
    assert b["level"] == "P1", "news_class words as stored (design Never recompute)"
    assert summary(df)["news_driven"] != "yes"


def test_known_after_never_used(tmp_path):
    """ask Output block, D3: AFTER rows are labelled but never used by the summary"""
    its = story("z", M + 15 * 60, 12, -8.0) + [item("k", M - 30 * 60, tone=0.0)]
    df = run_case(tmp_path, its)
    no_sched_near(df, M)
    a = rows(df, "AFTER")
    assert len(a) == 12 and (a["moves_market"] == "yes").all()
    s = summary(df)
    assert s["news_driven"] == "no"
    assert s["deciding_item_id"] not in set(a["item_id"])


def test_known_z_words_unchanged(tmp_path):
    """ask Not its job, ruling 1 point 2: the summary prints the guard's Z1/Z2 words at minute_t = moment unchanged, null
    when the guard gives none, never filled in"""
    w = {(M, "Z1.S01"): "2880", (M, "Z1.S04"): "OPEX_DERIBIT", (M, "Z2.S02"): "usual (5)",
         (M - 60, "Z1.S01"): "9999"}
    day = guard_day(M)
    df = run_case(tmp_path, [], words={("BTC", day): w})
    s = summary(df)
    for col, out in zip(ZCOLS, ZOUT):
        mine = [t for (m, c), t in w.items() if m == M and c == col]
        if mine:
            v = s[out]
            assert isinstance(v, str)
            for t in ("now " + mine[0], "last minute " + mine[0], "10m before " + mine[0]):
                assert t in v, f"{out}: the guard's text '{t}' unchanged"
            assert "9999" not in v, "only minute_t = moment"
        else:
            assert s[out] is None or s[out] != s[out], f"{out}: null when the guard gives none"


def test_known_example1_expiry_scheduled(tmp_path):
    """ask Example 1, ruling 1 point 3: BTC at 1774607880 (Fri 27 Mar 2026 10:38 UTC): SCHEDULED holds the quarterly option
    expiry of 08:00 UTC (1774598400), minutes_before 158, moves_market yes; news_driven never no"""
    m = 1774607880
    df = run_case(tmp_path, [], moment=m)
    s = rows(df, "SCHEDULED")
    hit = s[s["known_utc"] == 1774598400]
    assert len(hit) >= 1
    assert (hit["minutes_before"] == 158.0).all() and (hit["moves_market"] == "yes").all()
    assert ((s["known_utc"] - m).abs() <= 240 * 60).all(), "SCHEDULED only from 4 h before to 4 h after (D4)"
    assert summary(df)["news_driven"] in ("yes", "cannot tell")


# ---------------------------------------------------------------- planted inputs
def test_planted_refuse_day_not_allowed(tmp_path):
    """ask Example 3, D8: a day not in ALLOWED_CD -> exit 2 before any read, stderr names the day, no output"""
    m = utc(2026, 1, 20, 10)                                     # 2026-01-20, left out of the stand-in's allowed days
    g = make_guard(tmp_path, {("BTC", "2026-01-14")})
    code, err = history(tmp_path, "BTC", m, g, str(tmp_path / "no_archive_here"))
    assert code == 2
    assert "2026-01-20" in err
    assert not (tmp_path / "out").exists() or not any((tmp_path / "out").iterdir())
    assert not (tmp_path / "no_archive_here").exists(), "refused before any read or fetch"


def test_planted_coin_day_pairs(tmp_path):
    """ALLOWED_CD holds (coin, day) pairs: a day allowed for ETH only is refused for BTC (exit 2)"""
    m = utc(2026, 1, 14, 6)
    g = make_guard(tmp_path, {("ETH", "2026-01-13"), ("ETH", "2026-01-14"), ("ETH", "2026-01-15")})
    a = write_archive(tmp_path, [], days_around(m))
    code, _ = history(tmp_path, "BTC", m, g, a)
    assert code == 2


def test_planted_day_edge_fake(tmp_path):
    """guard day edges (d0, d0+86400]: moment 00:00 belongs to the day before"""
    allowed = {("BTC", "2026-01-14")}
    g = make_guard(tmp_path, allowed)
    a = write_archive(tmp_path, [], ["20260113", "20260114", "20260115"])
    code, err = history(tmp_path, "BTC", utc(2026, 1, 15, 0, 0), g, a)   # ends day 2026-01-14: allowed
    assert code == 0, err
    code2, err2 = history(tmp_path, "BTC", utc(2026, 1, 14, 0, 0), g, a, out=tmp_path / "out2")  # day 2026-01-13: refused
    assert code2 == 2
    assert "2026-01-13" in err2


def test_planted_missing_flush_id(tmp_path):
    """ARCHITECTURE 6.5: flush_id not found -> exit 3, nothing written"""
    g = make_guard(tmp_path, {("BTC", "2026-01-14")})
    code, _ = run(["history", "NO_SUCH_99999", "--flush-list", FLUSH, "--guard", g, "--archive", str(tmp_path / "a"),
                   "--class-code", CLASS_CODE, "--look-back-min", 240, "--out", tmp_path / "out"])
    assert code == 3
    assert not (tmp_path / "out").exists() or not any((tmp_path / "out").iterdir())


def test_planted_unreadable_archive(tmp_path):
    """ARCHITECTURE 5.1, 6.5: an archive day file that cannot be read -> exit 3, nothing written, never 'no news'"""
    g, a = make_case(tmp_path, [item("a", M - 600)])
    (Path(a) / "day=20260114.parquet").write_bytes(b"not a parquet file")
    code, _ = history(tmp_path, "BTC", M, g, a)
    assert code == 3
    assert not (tmp_path / "out").exists() or not any((tmp_path / "out").iterdir())


# ---------------------------------------------------------------- the cut-off (R12, ask Example 3)
def test_cutoff_refuses_june_2026(tmp_path):
    """design step 1, R12, D8: a day on or after 2026-06-01 is refused even when the guard would allow it"""
    m = 1781517600                                               # 2026-06-15 10:00 UTC, ask Example 3
    g = make_guard(tmp_path, {("BTC", "2026-06-14"), ("BTC", "2026-06-15"), ("BTC", "2026-06-16")})
    a = write_archive(tmp_path, [], days_around(m))
    code, err = history(tmp_path, "BTC", m, g, a)
    assert code == 2
    assert "2026-06-15" in err
    assert not (tmp_path / "out").exists() or not any((tmp_path / "out").iterdir())


# ---------------------------------------------------------------- recounts by separate code
def my_blocks(items, moment, look_back):
    out = {}
    for x in items:
        k = x["batch_utc"]
        if moment - look_back * 60 <= k <= moment + 240 * 60:
            out[x["item_id"]] = ("BEFORE" if k <= moment else "AFTER", (moment - k) / 60)
    return out


def test_recount_blocks(tmp_path):
    """D2, D3: block, known_utc and minutes_before of 300 items recounted from the archive rows"""
    r = random.Random(7)
    its = [item(f"r{i}", M + 900 * r.randint(-30, 30), source=f"d{r.randint(0, 50)}.com", tone=r.uniform(-8, 8))
           for i in range(300)]
    its = [x for x in its if x["batch_utc"] % 86400 != 0]
    df = run_case(tmp_path, its, look_back=300)
    want = my_blocks(its, M, 300)
    got = df[df["block"].isin(["BEFORE", "AFTER"])]
    assert len(got) == len(want)
    for iid, blk, mb in zip(got["item_id"], got["block"], got["minutes_before"]):
        assert want[iid] == (blk, mb)


def last_friday(y, m):
    d = dt.date(y, m, calendar.monthrange(y, m)[1])
    while d.weekday() != 4:
        d -= dt.timedelta(days=1)
    return d


def test_recount_scheduled_expiries(tmp_path):
    """D4, design meaning 3: Deribit expiry, last Friday of the month 08:00 UTC, in SCHEDULED when within 4 h, with
    moves_market yes; recounted with a separate last-Friday rule"""
    for k, (y, mo, hh, mi) in enumerate(((2025, 12, 10, 0), (2026, 1, 9, 30), (2026, 2, 5, 0))):
        f = last_friday(y, mo)
        exp = utc(f.year, f.month, f.day, 8, 0)
        m = utc(f.year, f.month, f.day, hh, mi)
        sub = tmp_path / f"c{k}"
        sub.mkdir()
        df = run_case(sub, [], moment=m)
        s = rows(df, "SCHEDULED")
        hit = s[s["known_utc"] == exp]
        assert len(hit) >= 1, f"expiry {exp} missing for moment {m}"
        assert (hit["minutes_before"] == (m - exp) / 60).all() and (hit["moves_market"] == "yes").all()
        assert summary(df)["news_driven"] != "no"


# ---------------------------------------------------------------- rules that always hold
offsets = st.integers(min_value=-27, max_value=27).filter(lambda k: k != -24)   # batch ends, never exactly 00:00


@st.composite
def item_sets(draw):
    its, n = [], draw(st.integers(min_value=0, max_value=6))
    for c in range(n):
        k = draw(st.sampled_from([1, 1, 2, 3, 5, 10, 12]))
        known = M + 900 * draw(offsets)
        tone = draw(st.sampled_from([None, -6.0, -3.0, -2.9, 0.0, 2.9, 3.0, 7.0]))
        level = draw(st.sampled_from(["P3", "P3", "P2", "P1"]))
        for i in range(k):
            its.append(item(f"h{c}_{i}", known, source=f"s{i}.h{c}.com", tone=tone, cluster=f"cl{c}", n=k, level=level))
    return its


def tone_dir(t):
    if t is None or t != t:
        return None
    return "down" if t <= -3 else ("up" if t >= 3 else "none")


@settings(max_examples=25, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(its=item_sets(), look_back=st.sampled_from([60, 240, 400]))
def test_property_rules_hold(tmp_path_factory, its, look_back):
    """claims 1, 2, 4, 5: blocks by known time, window, minutes_before, labels by the fixed rules, the background cap, the
    summary rule; on stories in one batch, so every reading of 'within 60 min' agrees"""
    tmp = tmp_path_factory.mktemp("p")
    df = run_case(tmp, its, look_back=look_back)
    no_sched_near(df, M)
    want = my_blocks(its, M, look_back)
    byid = {x["item_id"]: x for x in its}
    it = df[df["block"].isin(["BEFORE", "AFTER"])]
    assert sorted(it["item_id"]) == sorted(want)
    assert (rows(df, "BEFORE")["known_utc"] <= M).all() and (rows(df, "AFTER")["known_utc"] > M).all()
    recent_big = False
    any_yes_signal = False
    for _, r in it.iterrows():
        x = byid[r["item_id"]]
        assert (r["block"], r["minutes_before"]) == want[r["item_id"]]
        assert r["moves_market"] in ("yes", "no", "cannot tell")
        assert r["direction"] in ("down", "up", "none") and r["strength"] in ("small", "large", "very large")
        if x["level"] == "P1":
            assert r["moves_market"] == "yes", "D5: P1 -> yes"
        d = tone_dir(x["tone"])
        if d is not None:
            assert r["direction"] == d, "D5 tone rule"
        age = M - x["batch_utc"]   # "within 60 min" includes 60 (ask Example 2: "known from 16:11 to 17:11 UTC")
        if age > 3600:
            assert r["strength"] != "very large", "D7 background cap"
        if 0 <= age <= 3600:
            k = x["n_sources"]
            assert r["strength"] == ("small" if k <= 2 else "large" if k <= 9 else "very large"), "D5 strength"
            if k >= 3:
                assert r["moves_market"] == "yes", "D5: 3 or more sources within 60 min"
                if r["block"] == "BEFORE":
                    recent_big = True
        if r["block"] == "BEFORE" and (x["level"] == "P1" or x["n_sources"] >= 3):
            any_yes_signal = True
    s = summary(df)
    if recent_big:
        assert s["news_driven"] == "yes"
    else:
        assert s["news_driven"] != "yes"
    if not any_yes_signal:
        assert s["news_driven"] == "no"


# ---------------------------------------------------------------- speed
def test_speed_one_moment(tmp_path):
    """design Speed budget: one unit (one moment) under 2 s; 2000 archive items around it"""
    r = random.Random(3)
    its = [item(f"s{i}", M + 900 * r.randint(-30, 30), source=f"d{r.randint(0, 80)}.com", cluster=f"k{r.randint(0, 300)}",
                n=r.randint(1, 12), tone=r.uniform(-8, 8)) for i in range(2000)]
    its = [x for x in its if x["batch_utc"] % 86400 != 0]
    g, a = make_case(tmp_path, its)
    t0 = time.perf_counter()
    code, err = history(tmp_path, "BTC", M, g, a)
    el = time.perf_counter() - t0
    assert code == 0, err
    assert el < 2.0, f"{el:.2f} s"


# ---------------------------------------------------------------- real stores (REAL GATE)
def real_guard():
    spec = importlib.util.spec_from_file_location("guard_v9g", GUARD)
    assert spec is not None and spec.loader is not None
    import sys
    if "guard_v9g" in sys.modules:
        return sys.modules["guard_v9g"]
    g = importlib.util.module_from_spec(spec)
    sys.modules["guard_v9g"] = g
    spec.loader.exec_module(g)
    return g


def guard_words(g, coin, moment):
    """a separate read of the Z1/Z2 lines through guard_v9g at minute_t = moment (ruling 1 point 2)"""
    t = g.open_table(coin, guard_day(moment), layer="MAIN", columns=["minute_t", "row_t", "column", "text"],
                     filters=[("column", "in", ZCOLS)])
    t = t[(t["minute_t"] == moment) & (t["row_t"] <= moment)]
    return {c: list(t[t["column"] == c]["text"]) for c in ZCOLS}


def flush_row(fid):
    t = pq.ParquetFile(FLUSH).read(columns=["flush_id", "coin", "t0"]).to_pandas()
    r = t[t["flush_id"] == fid].iloc[0]
    return str(r["coin"]), int(r["t0"])


def real_run(tmp, fid, look_back=240):
    coin, t0 = flush_row(fid)
    a = write_archive(tmp, [], days_around(t0))                  # archive days present (no items yet), so nothing is fetched
    code, err = run(["history", fid, "--flush-list", FLUSH, "--guard", GUARD, "--archive", a, "--class-code", CLASS_CODE,
                     "--look-back-min", look_back, "--out", tmp / "out"])
    assert code == 0, err
    return coin, t0, read_out(tmp / "out", coin, t0)


def check_words(df, coin, t0):
    want = guard_words(real_guard(), coin, t0)
    s = summary(df)
    for col, out in zip(ZCOLS, ZOUT):
        if want[col]:
            assert isinstance(s[out], str)
            for t in want[col]:
                assert t in s[out], f"{out}: guard text '{t}' unchanged"
        else:
            assert s[out] is None or s[out] != s[out]


def test_real_btc_810_example1(tmp_path):
    """ask Example 1 on the real flush list, guard and news_class code: coin BTC, moment 1774607880, expiry 158 min,
    Z words as the guard gives them (Z2.S02 printed as the guard gives it, never filled in), news_driven never no"""
    coin, t0, df = real_run(tmp_path, "BTC_810")
    assert (coin, t0) == ("BTC", 1774607880)
    s = rows(df, "SCHEDULED")
    hit = s[s["known_utc"] == 1774598400]
    assert len(hit) >= 1 and (hit["minutes_before"] == 158.0).all() and (hit["moves_market"] == "yes").all()
    assert (rows(df, "BEFORE")["known_utc"] <= t0).all()
    assert summary(df)["news_driven"] in ("yes", "cannot tell")
    check_words(df, coin, t0)


def test_real_eth_794_example2(tmp_path):
    """ask Example 2: ETH at 1771348260; no BEFORE row after the moment; Z words word for word"""
    coin, t0, df = real_run(tmp_path, "ETH_794")
    assert (coin, t0) == ("ETH", 1771348260)
    assert (rows(df, "BEFORE")["known_utc"] <= t0).all()
    check_words(df, coin, t0)


def test_real_other_flush_ids(tmp_path):
    """design Generic: two flush ids not in the examples (other coins, other days) and look_back_min 120"""
    for fid in ("SOL_478", "HYPE_316"):
        sub = tmp_path / fid
        sub.mkdir()
        coin, t0, df = real_run(sub, fid, look_back=120)
        assert coin == fid.split("_")[0]
        assert (df["moment"] == t0).all()
        check_words(df, coin, t0)


def test_real_example3_refused(tmp_path):
    """ask Example 3: BTC at 1781517600 (2026-06-15) refused before any read: exit 2, the day on stderr, no output"""
    code, err = run(["history", "--coin", "BTC", "--moment", 1781517600, "--guard", GUARD, "--archive",
                     tmp_path / "none", "--class-code", CLASS_CODE, "--look-back-min", 240, "--out", tmp_path / "out"])
    assert code == 2
    assert "2026-06-15" in err
    assert not (tmp_path / "out").exists() or not any((tmp_path / "out").iterdir())
    assert not (tmp_path / "none").exists()


def test_real_day_edge(tmp_path):
    """REAL GATE day edge, guard edges (d0, d0+86400]: for a coin-day D allowed with D+1 not allowed, the moment D+1 00:00
    belongs to D (run, Z words from D's table); for D allowed with D-1 not allowed, the moment D 00:00 belongs to D-1
    (refused, exit 2)"""
    g = real_guard()
    acd = set(g.ALLOWED_CD)

    def nxt(day, k):
        return (dt.date.fromisoformat(day) + dt.timedelta(days=k)).isoformat()

    coin, d = sorted((c, x) for c, x in acd if (c, nxt(x, 1)) not in acd)[0]
    m = calendar.timegm(dt.date.fromisoformat(nxt(d, 1)).timetuple())
    a = write_archive(tmp_path, [], days_around(m))
    code, err = history(tmp_path, coin, m, GUARD, a)
    assert code == 0, err
    df = read_out(tmp_path / "out", coin, m)
    check_words(df, coin, m)
    coin2, d2 = sorted((c, x) for c, x in acd if (c, nxt(x, -1)) not in acd)[0]
    m2 = calendar.timegm(dt.date.fromisoformat(d2).timetuple())
    code2, err2 = history(tmp_path, coin2, m2, GUARD, a, out=tmp_path / "out2")
    assert code2 == 2
    assert nxt(d2, -1) in err2
