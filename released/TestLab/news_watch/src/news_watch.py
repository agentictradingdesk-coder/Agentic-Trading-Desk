"""news_watch: for one coin and one moment, the news we could have known before it, with published and known times, and a
fixed-rule judgement (V1) of whether a market-moving story was driving the market (ARCHITECTURE.md, answers.toml).

history: news_watch.py history FLUSH_ID --flush-list F --guard G --archive A --class-code C [--look-back-min N] --out O
         news_watch.py history --coin X --moment T --guard G --archive A --class-code C [--look-back-min N] --out O
live:    news_watch.py live --coin X --feed-root R --class-root K --guard G --class-code C [--look-back-min N] --out O
Exit 0 written; 2 refused before any read; 3 an input could not be read or fetched (nothing written)."""
import argparse
import datetime
import importlib
import importlib.util
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

DAY = 86400
HOUR = 3600
AFTER_MIN = 240                       # design step 2: items to moment + 240 min
SCHED_S = 4 * HOUR                    # ask Output: SCHEDULED from 4 hours before to 4 hours after
RECENT_S = 60 * 60                    # D5, D6, D7: "within 60 min"
CUTOFF = datetime.date(2026, 6, 1)    # design step 1, R12: no data from this day on
ZCOLS = ["Z1.S01", "Z1.S02", "Z1.S03", "Z1.S04", "Z1.S05", "Z2.S02"]
GKG_URL = "http://data.gdeltproject.org/gdeltv2/{}.gkg.csv.zip"
GKG_USE = ["f0", "f1", "f3", "f4", "f7", "f15", "f26"]   # GKG 2.1: record id, date, domain, url, themes, tone, extras
LIVE_USE = ["item_id", "source", "published_utc", "known_at_utc", "title", "url", "coin", "stream", "kind", "level",
            "cluster_id", "n_sources"]               # news_feed and news_class DATA_DICTIONARY columns this tool uses
GKG_KEEP = ("crypto", "bitcoin", "ethereum", "blockchain", "stablecoin")   # GKG lines kept in the archive (title, url, themes)
ARCH_COLS = ["item_id", "batch_utc", "published_utc", "source", "title", "url", "tone", "coin", "stream", "kind", "level",
             "rule", "cluster_id", "n_sources"]
ARCH_SCHEMA = pa.schema([("item_id", pa.string()), ("batch_utc", pa.int64()), ("published_utc", pa.int64()),
                         ("source", pa.string()), ("title", pa.string()), ("url", pa.string()), ("tone", pa.float64()),
                         ("coin", pa.string()), ("stream", pa.string()), ("kind", pa.string()), ("level", pa.string()),
                         ("rule", pa.string()), ("cluster_id", pa.string()), ("n_sources", pa.int64())])
OUT_SCHEMA = pa.schema([("moment", pa.int64()), ("block", pa.string()), ("item_id", pa.string()),
                        ("published_utc", pa.int64()), ("known_utc", pa.int64()), ("minutes_before", pa.float64()),
                        ("source", pa.string()), ("title", pa.string()), ("url", pa.string()), ("stream", pa.string()),
                        ("kind", pa.string()), ("level", pa.string()), ("moves_market", pa.string()),
                        ("direction", pa.string()), ("strength", pa.string()), ("why", pa.string()),
                        ("news_driven", pa.string()), ("deciding_item_id", pa.string()),
                        ("minutes_since_known", pa.float64()), ("z1_s01", pa.string()), ("z1_s02", pa.string()),
                        ("z1_s03", pa.string()), ("z1_s04", pa.string()), ("z1_s05", pa.string()), ("z2_s02", pa.string())])


class Refused(Exception):
    """exit 2: refused before any read"""


class Unreadable(Exception):
    """exit 3: a needed input could not be read or fetched"""


# ------------------------------------------------------------------ loading the guard and news_class code
def load_module(path):
    p = Path(path)
    name = p.stem
    have = sys.modules.get(name)
    if have is not None and Path(getattr(have, "__file__", "") or "").resolve() == p.resolve():
        return have
    spec = importlib.util.spec_from_file_location(name, p)
    if spec is None or spec.loader is None:
        raise Unreadable(f"cannot load {p}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    try:
        spec.loader.exec_module(mod)
    except Exception as e:
        del sys.modules[name]
        raise Unreadable(f"cannot load {p}: {e}") from e
    return mod


def load_class_code(code_dir):
    if not Path(code_dir).is_dir():
        raise Unreadable(f"news_class code not found: {code_dir}")
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)
    return importlib.import_module("nc_l3_calendar"), importlib.import_module("nc_l0_base").US


# ------------------------------------------------------------------ days
def guard_day(t):
    """the guard's day edges (d0, d0+86400]: a minute ending at 00:00 belongs to the day before"""
    return datetime.datetime.fromtimestamp(t - 1, datetime.timezone.utc).date()


def utc_date(t):
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date()


def date_span(t_lo, t_hi):
    d, e, out = utc_date(t_lo), utc_date(t_hi), []
    while d <= e:
        out.append(d)
        d += datetime.timedelta(days=1)
    return out


def check_day(guard, coin, moment):
    d = guard_day(moment)
    if d >= CUTOFF or (coin, d.isoformat()) not in guard.ALLOWED_CD:
        raise Refused(f"REFUSED: the day {d.isoformat()} is not one of the allowed days (guard_v9g ALLOWED_CD) for {coin}"
                      + (", and it is on or after the data cut-off" if d >= CUTOFF else ""))


# ------------------------------------------------------------------ inputs
def flush_lookup(path, flush_id):
    try:
        t = pq.ParquetFile(path).read(columns=["flush_id", "coin", "t0"])
    except Exception as e:
        raise Unreadable(f"cannot read the flush list {path}: {e}") from e
    t = t.filter(pc.call_function("equal", [t["flush_id"], pa.scalar(flush_id)]))
    if t.num_rows == 0:
        raise Unreadable(f"flush_id {flush_id} not in {path}")
    return str(t["coin"][0].as_py()), int(t["t0"][0].as_py())


def gkg_rows(raw):
    """one GKG zip -> rows of GKG_USE as text; bytes that are not UTF-8 become U+FFFD (ruling 4 decision 1)"""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        data = z.read(z.namelist()[0])
    tab = pacsv.open_csv(io.BytesIO(data), read_options=pacsv.ReadOptions(autogenerate_column_names=True),
                         parse_options=pacsv.ParseOptions(delimiter="\t", quote_char=False,
                                                          invalid_row_handler=lambda _row: "skip"),
                         convert_options=pacsv.ConvertOptions(column_types={c: pa.binary() for c in GKG_USE},
                                                              include_columns=GKG_USE))
    return [{c: (v.decode("utf-8", "replace") if v is not None else None) for c, v in row.items()}
            for row in tab.read_all().to_pylist()]


def gkg_fetch_day(day, dest):
    """one UTC day of GDELT 2.0 GKG 15-minute files (batches 00:00 .. 23:45, the file time = the batch end) -> one parquet"""
    cols = {c: [] for c in ARCH_COLS}
    t0 = int(datetime.datetime(day.year, day.month, day.day, tzinfo=datetime.timezone.utc).timestamp())
    for k in range(DAY // 900):
        b = t0 + 900 * k
        stamp = datetime.datetime.fromtimestamp(b, datetime.timezone.utc).strftime("%Y%m%d%H%M%S")
        try:
            with urllib.request.urlopen(GKG_URL.format(stamp), timeout=60) as r:
                raw = r.read()
        except urllib.request.HTTPError as e:
            if e.code == 404:                                   # GDELT has missing batches
                continue
            raise Unreadable(f"cannot fetch {GKG_URL.format(stamp)}: {e}") from e
        except Exception as e:
            raise Unreadable(f"cannot fetch from data.gdeltproject.org ({stamp}): {e}") from e
        try:
            rows = gkg_rows(raw)
        except Exception as e:                                  # ruling 4 decision 2: bad zip or CSV -> exit 3
            raise Unreadable(f"cannot read {GKG_URL.format(stamp)}: {e}") from e
        for row in rows:
            extra = row["f26"] or ""
            title = extra.split("<PAGE_TITLE>")[1].split("</PAGE_TITLE>")[0] if "<PAGE_TITLE>" in extra else ""
            text = " ".join([title, row["f4"] or "", row["f7"] or ""]).lower()
            if not any(w in text for w in GKG_KEEP):
                continue
            pub = row["f1"] or stamp
            tone = (row["f15"] or "").split(",")[0]
            cols["item_id"].append(row["f0"])
            cols["batch_utc"].append(b)
            cols["published_utc"].append(int(datetime.datetime.strptime(pub[:14], "%Y%m%d%H%M%S").replace(
                tzinfo=datetime.timezone.utc).timestamp()))
            cols["source"].append(row["f3"])
            cols["title"].append(title)
            cols["url"].append(row["f4"])
            cols["tone"].append(float(tone) if tone else None)
            for c in ARCH_COLS[7:]:
                cols[c].append(None)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    pq.write_table(pa.table(cols, schema=ARCH_SCHEMA), tmp)
    tmp.replace(dest)


def read_archive(archive, t_lo, t_hi):
    parts = []
    for d in date_span(t_lo, t_hi):
        p = Path(archive) / f"day={d.strftime('%Y%m%d')}.parquet"
        if not p.exists():
            gkg_fetch_day(d, p)
        try:
            t = pq.ParquetFile(p).read(columns=ARCH_COLS).cast(ARCH_SCHEMA)
        except Exception as e:
            raise Unreadable(f"cannot read the archive day file {p}: {e}") from e
        k = t["batch_utc"]
        keep = pc.call_function("and", [pc.call_function("greater_equal", [k, pa.scalar(t_lo)]),
                                        pc.call_function("less_equal", [k, pa.scalar(t_hi)])])
        parts.append(t.filter(keep))
    rows = pa.concat_tables(parts).to_pylist()
    for r in rows:
        r["known_utc"] = r["batch_utc"]                         # D2: known = the end of the batch that first holds it
    return rows


def z_words(guard, coin, moment):
    """the table's Z1/Z2 words at minute_t = moment, as the guard returns them (never recomputed, never filled in)"""
    try:
        df = guard.open_table(coin, guard_day(moment).isoformat(), layer="MAIN",
                              columns=["minute_t", "row_t", "column", "text"], filters=[("column", "in", ZCOLS)])
        t = pa.Table.from_pandas(df, preserve_index=False)
    except Exception as e:
        raise Unreadable(f"cannot read the table through the guard for {coin} at {moment}: {e}") from e
    out = {c: [] for c in ZCOLS}
    for r in t.to_pylist():
        if r["minute_t"] == moment and r["row_t"] <= moment and r["text"] is not None:
            out[r["column"]].append(r["text"])
    return {c: (" | ".join(v) if v else None) for c, v in out.items()}


def scheduled(cal, us, moment, extra=()):
    lo, hi = moment - SCHED_S, moment + SCHED_S
    evs = cal.expiry_events(utc_date(lo).strftime("%Y%m%d"), utc_date(hi).strftime("%Y%m%d"))
    out = []
    for x in list(evs) + list(extra):
        t = int(x["release_us"]) // us
        if lo <= t <= hi:
            out.append(dict(item_id=x.get("item_id") or x.get("event_id"), published_utc=t, known_utc=t,
                            source=x.get("source"), title=x.get("title") or x.get("name"), url=x.get("url") or None,
                            stream=x.get("stream"), kind=x.get("family", "CALENDAR"), level=x.get("impact"),
                            moves_market="yes", direction="none", strength="small",
                            why="V1: scheduled release or expiry within 4 h -> moves_market yes; one source -> small"))
    return out


# ------------------------------------------------------------------ the V1 fixed rules
def story_sources(rows):
    """per item: distinct sources of its story (news_class cluster_id) known in the 60 min up to its own known time"""
    by = {}
    for r in rows:
        if r.get("cluster_id"):
            by.setdefault(r["cluster_id"], []).append(r)
    out = {}
    for r in rows:
        mates = by.get(r.get("cluster_id"), [r]) if r.get("cluster_id") else [r]
        k = r["known_utc"]
        out[id(r)] = len({m["source"] for m in mates if k - RECENT_S <= m["known_utc"] <= k})
    return out


def judge(r, k, moment):
    tone = r.get("tone")
    level = r.get("level")
    why = []
    if level == "P1" or k >= 3:
        mm = "yes"
        why.append("news_class level P1" if level == "P1" else f"story in {k} sources within 60 min")
    else:
        mm = "cannot tell"
        why.append(f"level {level}, story in {k} source(s) within 60 min: no V1 rule says yes")
    if tone is None or tone != tone:
        direction = "none"
        why.append("no tone -> none")
    else:
        direction = "down" if tone <= -3 else ("up" if tone >= 3 else "none")
        why.append(f"tone {tone:g} -> {direction}")
    strength = "small" if k <= 2 else ("large" if k <= 9 else "very large")
    if strength == "very large" and moment - r["known_utc"] > RECENT_S:
        strength = "large"
        why.append("known more than 60 min before: background, at most large")
    why.append(f"{k} source(s) -> {strength}")
    return mm, direction, strength, "; ".join(why)


def summarize(before, sched, moment):
    yes = [r for r in before if r["moves_market"] == "yes" and r["strength"] in ("large", "very large")
           and 0 <= moment - r["known_utc"] <= RECENT_S]
    yes += [r for r in sched if abs(moment - r["known_utc"]) <= RECENT_S]
    signal = [r for r in before if r["moves_market"] == "yes"] + sched
    pick = yes or signal
    if not pick:
        return "no", None, None
    best = min(pick, key=lambda r: (abs(moment - r["known_utc"]), str(r["item_id"])))
    return ("yes" if yes else "cannot tell"), best["item_id"], (moment - best["known_utc"]) / 60


def build(rows, sched, moment, coin, coins, look_back_min, words):
    lo = moment - look_back_min * 60
    rows = [r for r in rows if not (r.get("coin") in coins and r.get("coin") != coin)]
    ks = story_sources(rows)
    listed = []
    for r in rows:
        if not lo <= r["known_utc"] <= moment + AFTER_MIN * 60:
            continue
        mm, d, s, why = judge(r, ks[id(r)], moment)
        listed.append(dict(r, block="BEFORE" if r["known_utc"] <= moment else "AFTER", moves_market=mm, direction=d,
                           strength=s, why=why))
    listed.sort(key=lambda r: (r["block"], r["known_utc"], str(r["item_id"])))
    sched = [dict(r, block="SCHEDULED") for r in sched]
    nd, dec, mins = summarize([r for r in listed if r["block"] == "BEFORE"], sched, moment)
    out = []
    for r in listed + sched:
        out.append({f.name: r.get(f.name) for f in OUT_SCHEMA} | {"moment": moment,
                                                                    "minutes_before": (moment - r["known_utc"]) / 60})
    srow = {f.name: None for f in OUT_SCHEMA} | {"moment": moment, "block": "SUMMARY", "news_driven": nd,
                                                  "deciding_item_id": dec, "minutes_since_known": mins}
    for c in ZCOLS:
        srow[c.lower().replace(".", "_")] = words.get(c)
    out.append(srow)
    return pa.Table.from_pylist(out, schema=OUT_SCHEMA)


def write_out(table, out_dir, name):
    d = Path(out_dir)
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / (name + ".part")
    pq.write_table(table, tmp)
    tmp.replace(d / name)


# ------------------------------------------------------------------ live inputs (news_feed and news_class stores)
def read_store(root, days, seg_glob, sealed_glob):
    out = {}
    for d in days:
        base = Path(root)
        for p in sorted(base.glob(f"sealed/day={d}/{sealed_glob}")):
            opts = pacsv.ConvertOptions(strings_can_be_null=True, include_columns=LIVE_USE, include_missing_columns=True,
                                        column_types={c: pa.string() for c in LIVE_USE})
            for r in pacsv.open_csv(p, convert_options=opts).read_all().to_pylist():
                out[str(r["item_id"])] = r
        for p in sorted(base.glob(f"live/day={d}/{seg_glob}")):
            for line in p.read_text().splitlines():
                if line.strip():
                    r = json.loads(line)
                    out[str(r["item_id"])] = r
    return out


def live_rows(feed_root, class_root, us, t_lo, t_hi):
    days = [d.strftime("%Y%m%d") for d in date_span(t_lo, t_hi)]
    try:
        feed = read_store(feed_root, days, "seg_*.jsonl", "items.csv")
        cls = read_store(class_root, days, "seg_*.jsonl", "class_*/class.csv")
    except Exception as e:
        raise Unreadable(f"cannot read the live news stores: {e}") from e
    rows = []
    for iid, f in feed.items():
        c = cls.get(iid, {})
        known = int(f["known_at_utc"]) // us
        if not t_lo <= known <= t_hi:
            continue
        n = c.get("n_sources")
        rows.append(dict(item_id=iid, published_utc=int(f["published_utc"]) // us if f.get("published_utc") else None,
                         known_utc=known, source=f.get("source"), title=f.get("title"), url=f.get("url"), tone=None,
                         coin=c.get("coin"), stream=c.get("stream"), kind=c.get("kind"), level=c.get("level"),
                         cluster_id=c.get("cluster_id"), n_sources=int(n) if n not in (None, "") else None))
    return rows


def live_calendar(class_root):
    p = Path(class_root) / "state" / "calendar.json"
    if not p.exists():
        return []
    cal = json.loads(p.read_text())
    return [dict(x, release_us=x["time_utc"], item_id=x.get("event_id"), title=x.get("name"), family="CALENDAR")
            for k in ("macro", "crypto") for x in cal.get(k, [])]


# ------------------------------------------------------------------ main
def parse(argv):
    ap = argparse.ArgumentParser(prog="news_watch")
    ap.add_argument("mode", choices=["history", "live"])
    ap.add_argument("flush_id", nargs="?")
    ap.add_argument("--flush-list")
    ap.add_argument("--coin")
    ap.add_argument("--moment", type=int)
    ap.add_argument("--guard", required=True)
    ap.add_argument("--archive")
    ap.add_argument("--feed-root")
    ap.add_argument("--class-root")
    ap.add_argument("--class-code", required=True)
    ap.add_argument("--look-back-min", type=int, default=240)
    ap.add_argument("--out", required=True)
    return ap.parse_args(argv)


def run_history(a):
    if a.flush_id:
        if not a.flush_list:
            raise Unreadable("history FLUSH_ID needs --flush-list")
        coin, moment = flush_lookup(a.flush_list, a.flush_id)
    elif a.coin and a.moment is not None:
        coin, moment = a.coin, a.moment
    else:
        raise Unreadable("history needs FLUSH_ID or --coin and --moment")
    guard = load_module(a.guard)
    check_day(guard, coin, moment)
    if not a.archive:
        raise Unreadable("history needs --archive")
    cal, us = load_class_code(a.class_code)
    lo = moment - a.look_back_min * 60
    rows = read_archive(a.archive, lo - RECENT_S, moment + AFTER_MIN * 60)
    words = z_words(guard, coin, moment)
    coins = {c for c, _ in guard.ALLOWED_CD}
    table = build(rows, scheduled(cal, us, moment), moment, coin, coins, a.look_back_min, words)
    write_out(table, a.out, f"news_watch_{coin}_{moment}.parquet")


def run_live(a):
    if not (a.coin and a.feed_root and a.class_root):
        raise Unreadable("live needs --coin, --feed-root and --class-root")
    moment = int(datetime.datetime.now(datetime.timezone.utc).timestamp()) // 60 * 60
    guard = load_module(a.guard)
    cal, us = load_class_code(a.class_code)
    lo = moment - a.look_back_min * 60
    rows = [r for r in live_rows(a.feed_root, a.class_root, us, lo - RECENT_S, moment) if r["known_utc"] <= moment]
    coins = {c for c, _ in guard.ALLOWED_CD}
    table = build(rows, scheduled(cal, us, moment, live_calendar(a.class_root)), moment, a.coin, coins,
                  a.look_back_min, {})
    write_out(table, a.out, f"news_watch_live_{a.coin}.parquet")


def main(argv=None):
    a = parse(sys.argv[1:] if argv is None else argv)
    try:
        if a.mode == "history":
            run_history(a)
        else:
            run_live(a)
    except Refused as e:
        print(str(e), file=sys.stderr)
        return 2
    except Unreadable as e:
        print(f"FAILED: {e}", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
