#!/usr/bin/env python3
"""The stale-data drill: stop the live feed under a running screen and watch what the Live tab says, every 5 seconds.

usage: python3 tools/stale_drill.py --out <folder> [--edition <screen folder>] [--lab <lab>] [--watch-s 600] [--every-s 5]
                                    [--pause-s 60] [--no-browser]
       python3 tools/stale_drill.py --regrade <a drill's out folder> --out <folder>
why: book chapter 49; the real
lab's Live tab showed old numbers as current for about 50 hours, and nothing on it said so.
On a made-up store (tools/screen_world.py tables; tools/live_feed.py for the live record) it serves the edition with its
live helper and runs, in order:
  S1 the feed stopped at a recorded second: at every poll every reading on the tab with its age; every reading LATE at
     every poll after the stop + its limit, the first such poll no later than the limit + 5 s; no age over its limit shown
     as anything but LATE; page_check's page checks P1-P3 at every poll;
  S4 the feed restarted: every reading ON_TIME again within 30 s; for each reading its own gap row covering the
     stop, listed on the tab with its from and to; no feed row inside a gap;
  S2 one reading (SOL volume_usd) paused: at every poll every other reading ON_TIME, the paused one LATE after its limit
     (and LATE exactly when its age is over it); ON_TIME again after it resumes, with a gap row covering the pause;
  S3 the helper killed: the health line says DOWN within 60 s;
  K  at every poll (the owner's words of 3 Dec 2026 20:24Z, docs/OWNER_CALLS_P5_20261203.md; first written: count from
     the newest feed row holding the value shown): every reading on the tab with its value and its age, naming the feed
     row it counts from (data-known); that row is in the feed (that coin and reading, at or before the page's time,
     holding the value shown); the age shown equals the page's time minus its known_at, within 1 s; and it is never newer
     than the row the page should have read, the newest at the live helper's last read (its heartbeat, read at each poll;
     never later than the kill), within the same 1 s. An older row holding the same value passes (the safe side: older,
     never fresher); K lists each such cell.
With the owner's browser (team.toml [screen] browser_python) it also opens /live, /day and /chat just before the stop and
leaves them open: at the end of S1 each must have reloaded by itself, counted its ages on between reloads, and say the
feed stopped (what a person who left the tab open would see).
Writes <out>/DRILL.json (verdicts, the times of the stop, restart, pause, resume and kill, and the edition's fingerprint),
<out>/polls.jsonl (every poll), <out>/pages/ (a few pages as drawn), <out>/held_tab_*.json and <out>/store_live/ (the
feed and gap rows the verdicts were drawn from, so they can be counted again).
Exit 0 when every rule passed, 1 otherwise. It never touches the lab's data: everything runs in a temporary folder.
--regrade grades K again from a drill's saved polls.jsonl and store_live/ (the helper's last read: each poll's recorded
heartbeat when it has one, and the kill, DRILL.json S3_kill_at, from the kill on); writes <out>/REGRADE_K.json; exit 0
when K passes, 1 otherwise.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import argparse
import csv
import datetime as dt
import glob
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
import urllib.request

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import page_check  # noqa: E402
from screen_gate import tree_fingerprint  # noqa: E402

COLS = ["price", "volume_usd", "funding_bp"]
UNIT = {"price": "price", "volume_usd": "usd", "funding_bp": "bp"}
ROW = re.compile(r'<tr><th scope="row">(\w+)</th>(.*?)</tr>', re.S)
TD = re.compile(r"<td>(.*?)</td>", re.S)
NUM = re.compile(r'<span class="num" data-src="snapshot\.csv\|(\w+)\|(\w+)"[^>]*>([^<]*)</span>')
AGE = re.compile(r'<span class="age"[^>]*data-kind="age"[^>]*>(-?\d+)</span>')
WORD = re.compile(r'<span class="status [^"]*">\S+ ([A-Z_]+)</span>')
HEALTH = re.compile(r'<p id="health-line"[^>]*>(.*?)</p>', re.S)
NOW = re.compile(r'<body data-now="([^"]+)"')
KNOWN = re.compile(r'data-known="([^"]+)"')
HELD_ROUTES = ["/live", "/day", "/chat"]

HELD_TAB = r'''
import json, sys, time
from playwright.sync_api import sync_playwright
url, wait, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True)
    pg = b.new_page()
    loads = []
    pg.on("load", lambda: loads.append(time.time()))
    pg.goto(url, wait_until="load")
    t0 = time.time()
    first = pg.inner_text("body")
    # wait with the page's own timer, never time.sleep: the sync API hands events (each load) to this script only while one
    # of its calls runs, so a sleep would stamp every load with the time of the next call (drill 3 of the book, 3 Dec 2026)
    pg.wait_for_timeout(max(0.0, wait - 6) * 1000)
    pair = None
    for _ in range(4):                  # two reads 1.5 s apart with no reload between: do the ages count on by themselves?
        n0, a = len(loads), pg.inner_text("body")
        pg.wait_for_timeout(1500)
        c = pg.inner_text("body")
        if len(loads) == n0:
            pair = [a, c]
            break
    pg.wait_for_timeout(max(0.0, wait - (time.time() - t0)) * 1000)
    last = pg.inner_text("body")
    json.dump({"opened_at": t0, "read_after_s": round(time.time() - t0, 1), "loads": len(loads), "reloads": len(loads) - 1,
               "load_times_s": [round(x - t0, 1) for x in loads], "first": first, "last": last, "count_pair": pair}, open(out, "w"))
    b.close()
'''


def utc():
    return dt.datetime.now(dt.timezone.utc)


def parse_t(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))          # whole seconds or fractions


def fmt(v, unit):
    return f"{v:,.0f}" if unit == "usd" else f"{v:.2f}"


def fetch(port, path):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as r:
            return r.status, r.read().decode()
    except Exception as e:  # a page that does not answer is recorded, not hidden
        return 0, f"no answer: {type(e).__name__}: {e}"


def read_live(body):
    """{(coin, column): {value, age, word, known}} and the health line, from the Live tab's HTML."""
    cells = {}
    for coin, row in ROW.findall(body):
        for col, td in zip(COLS, TD.findall(row)):
            n, a, w, k = NUM.search(td), AGE.search(td), WORD.search(td), KNOWN.search(td)
            cells[(coin, col)] = {"value": n.group(3) if n else None, "age": int(a.group(1)) if a else None,
                                  "word": w.group(1) if w else None, "known": k.group(1) if k else None}
    h = HEALTH.search(body)
    m = NOW.search(body)
    return cells, re.sub(r"<[^>]+>", "", h.group(1)).strip() if h else "", m.group(1) if m else ""


def feed_rows(store, live="live"):
    """{(coin, reading): [(known_at, value)]} from <store>/<live>/feed_*.csv (a drill's saved copy: live="store_live",
    store its out folder)"""
    rows = {}
    for p in sorted(glob.glob(os.path.join(store, live, "feed_*.csv"))):
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                rows.setdefault((r["coin"], r["reading"]), []).append((r["known_at"], float(r["value"])))
    return rows


def gap_rows(store):
    gaps = []
    for p in sorted(glob.glob(os.path.join(store, "live", "gaps_*.csv"))):
        with open(p, newline="") as f:
            gaps += list(csv.DictReader(f))
    return gaps


def clock_check(cells, page_now, rows, keys, read_by=None):
    """the clock rule K at one poll, in the owner's words of 3 Dec 2026 20:24Z (docs/OWNER_CALLS_P5_20261203.md): every one
    of the expected readings is on the tab with its value and its age and names the feed row it counts from (data-known);
    (1) that row is in the feed: a row of that coin and reading, at or before the page's time, holding the value shown;
    (2) the age shown equals the page's time minus that row's known_at, within 1 s;
    (3) never fresher: that row is no newer than the helper's last read of the feed (read_by: its heartbeat, or the kill),
        within the same 1 s; a row written after it is one the page cannot have read.
    An older row holding the same value passes (the safe side; older_than_newest lists it). Only NOT_YET and BREAK may show
    no value. Returns the disagreements."""
    bad = []
    now = parse_t(page_now)
    read_by = parse_t(read_by) if isinstance(read_by, str) else read_by
    for key in keys:
        c = cells.get(key)
        coin, col = key
        if c is None:
            bad.append(f"{coin} {col}: not on the tab")
            continue
        if c["value"] is None:
            if c.get("word") not in ("NOT_YET", "BREAK"):
                bad.append(f"{coin} {col}: {c.get('word')} shown with no value")     # only NOT_YET or BREAK carry no number
            continue
        if c["age"] is None:
            bad.append(f"{coin} {col}: value {c['value']} shown with no age")
            continue
        if not c.get("known"):
            bad.append(f"{coin} {col}: value {c['value']} shown with no data-known (the row its age counts from)")
            continue
        named = parse_t(c["known"])
        if not any(parse_t(k) == named and fmt(v, UNIT[col]) == c["value"] for k, v in rows.get(key, []) if parse_t(k) <= now):
            bad.append(f"{coin} {col}: the page counts from {c['known']}, a row not in the feed holding {c['value']} at or before the page's time")
            continue
        want = (now - named).total_seconds()
        if abs(c["age"] - want) > 1:
            bad.append(f"{coin} {col}: age shown {c['age']} s, the row it names ({c['known']}) gives {want:.1f} s")
        if read_by is not None and (named - read_by).total_seconds() > 1:
            bad.append(f"{coin} {col}: the page counts from {c['known']}, newer than the helper's last read "
                       f"({read_by:%Y-%m-%dT%H:%M:%S.%f}"[:-3] + "Z): a row it cannot have read")
    return bad


def older_than_newest(cells, page_now, rows, keys):
    """the safe side, listed (not a failure): cells counting from an existing row holding the value shown while a newer row
    holding the same value is in the feed at or before the page's time (the case the first words of K refused)"""
    out = []
    now = parse_t(page_now)
    for key in keys:
        c = cells.get(key) or {}
        if c.get("value") is None or not c.get("known"):
            continue
        hits = sorted(parse_t(k) for k, v in rows.get(key, []) if fmt(v, UNIT[key[1]]) == c["value"] and parse_t(k) <= now)
        named = parse_t(c["known"])
        if named in hits and hits[-1] > named:
            out.append({"cell": f"{key[0]} {key[1]}", "named": c["known"], "newest": f"{hits[-1]:%Y-%m-%dT%H:%M:%S}Z",
                        "s_older": int((hits[-1] - named).total_seconds())})
    return out


def read_by_at(t, heartbeat, kill_t):
    """the helper's last read of the feed as known at a poll at t: its heartbeat (helper.json written_at), and never later
    than the kill once it happened; None when neither is known"""
    c = [parse_t(heartbeat)] if heartbeat else []
    if kill_t is not None and t >= kill_t:
        c.append(kill_t)
    return min(c) if c else None


def regrade(folder):
    """K graded again from a drill's saved polls.jsonl and store_live/ feed rows (the owner's words of 3 Dec 2026)."""
    drill = json.load(open(os.path.join(folder, "DRILL.json")))
    kill_t = parse_t(drill["S3_kill_at"]) if drill.get("S3_kill_at") else None
    rows = feed_rows(folder, "store_live")
    polls = [json.loads(line) for line in open(os.path.join(folder, "polls.jsonl"))]
    keys = sorted({tuple(k.split(" ", 1)) for rec in polls for k in rec.get("cells", {})})   # every reading any poll showed
    bad, older, n = [], [], 0
    for rec in polls:
        n += 1
        cells = {tuple(k.split(" ", 1)): v for k, v in rec.get("cells", {}).items()}
        t = parse_t(rec["t"])
        tag = f"{rec.get('phase')} {t:%H:%M:%S}"
        if not rec.get("page_now"):
            bad.append(f"{tag}: no page")
            continue
        rb = read_by_at(t, rec.get("helper_heartbeat"), kill_t)
        bad += [f"{tag}: {b}" for b in clock_check(cells, rec["page_now"], rows, keys, read_by=rb)]
        older += [dict(o, poll=tag) for o in older_than_newest(cells, rec["page_now"], rows, keys)]
    return {"source": os.path.abspath(folder), "words": "the owner's words of 2026-12-03T20:24Z (docs/OWNER_CALLS_P5_20261203.md)",
            "graded_at": utc().strftime("%Y-%m-%dT%H:%M:%SZ"), "kill_at": drill.get("S3_kill_at"),
            "helper_read_from": "each poll's helper_heartbeat when recorded; the kill from the kill on",
            "polls_checked": n, "readings": len(keys), "disagreements": bad[:20], "n_disagreements": len(bad), "older_than_newest": older[:20],
            "n_older_than_newest": len(older), "margin_s": 1, "first_words_K": drill.get("K", {}).get("pass"),
            "pass": n > 0 and bool(keys) and not bad}


def coverage(polls, start_t, length_s, every_s):
    """the written rules poll every every_s seconds for length_s seconds: the polls must start within every_s (+2 s), end
    within every_s (+2 s) of the end, and never leave more than twice every_s between two polls (round 2 of the review)."""
    ts = [(parse_t(r["t"]) - start_t).total_seconds() for r in polls]
    if not ts:
        return ["no polls"]
    bad = []
    if ts[0] > every_s + 2:
        bad.append(f"the first poll came {ts[0]:.1f} s after the start, not within {every_s} s")
    if ts[-1] < length_s - every_s - 2:
        bad.append(f"the last poll came {ts[-1]:.1f} s after the start; the rule watches {length_s} s")
    step = max((b - a for a, b in zip(ts, ts[1:])), default=0)
    if step > 2 * every_s:
        bad.append(f"{step:.1f} s between two polls (the rule polls every {every_s} s)")
    return bad


def grade_s1(polls, stop_t, fresh, keys, watch_s=600, every_s=5):
    """rule 1 on the polls after the stop: at EVERY poll every reading is there with its age; every reading whose limit has
    passed since the stop says LATE (so LATE at the first poll after stop + limit, and from then on); that first poll comes
    no later than stop + limit + 5 s; no age over its limit shown as anything but LATE; P1-P3 pass at every poll."""
    missing, no_age, not_late, fresh_after, pc_fail, first_late, first_due = [], [], [], [], [], {}, {}
    for rec in polls:
        since = (parse_t(rec["t"]) - stop_t).total_seconds()
        for k in keys:
            key = f"{k[0]} {k[1]}"
            c = rec["cells"].get(key)
            lim = fresh[k[1]]["max_age_s"]
            if c is None or c.get("value") is None:
                missing.append((rec["t"], key))
                continue
            if c.get("age") is None:
                no_age.append((rec["t"], key))
            if since > lim:
                first_due.setdefault(key, round(since, 1))
                if c.get("word") != "LATE":
                    not_late.append((rec["t"], key, c.get("age"), c.get("word")))
            if c.get("age") is not None and c["age"] > lim and c.get("word") != "LATE":
                fresh_after.append((rec["t"], key, c["age"], c.get("word")))
            if c.get("word") == "LATE":
                first_late.setdefault(key, round(since, 1))
        pc_fail += [(rec["t"], c) for c, ok in rec["page_checks"] if not ok]
        pc_fail += [(rec["t"], c + " not run") for c in ("P1", "P2", "P3") if c not in {x for x, _ in rec.get("page_checks", [])}]
    keys_s = [f"{k[0]} {k[1]}" for k in keys]
    cov = coverage(polls, stop_t, watch_s, every_s)
    too_late = [k for k in keys_s if k not in first_due or first_due[k] > fresh[k.split(" ")[1]]["max_age_s"] + 5]
    return {"polls": len(polls), "first_late_s_after_stop": first_late, "first_poll_after_limit_s": first_due,
            "missing_cells": missing[:10], "n_missing_cells": len(missing), "numbers_without_age": len(no_age),
            "not_late_after_limit": not_late[:10], "n_not_late_after_limit": len(not_late),
            "shown_fresh_after_limit": fresh_after[:10], "n_fresh_after_limit": len(fresh_after),
            "no_poll_within_limit_plus_5": too_late, "page_check_fails": pc_fail[:10], "coverage": cov,
            "pass": bool(polls) and not missing and not no_age and not not_late and not fresh_after and not too_late and not pc_fail
            and not cov}


def grade_s2(polls, pause_t, resume_t, back_s, one, fresh, keys, gaps, pause_s=60, every_s=5):
    """rule 2: at every poll of the pause every reading is there; every other reading ON_TIME; the paused one LATE at every
    poll after pause + its limit, and LATE exactly when its age is over the limit; ON_TIME again after it resumes; a gap row
    for it whose gap covers the pause (from at or before the pause to at or after the resume)."""
    lim = fresh[one.split(" ")[1]]["max_age_s"]
    missing, others_bad, one_bad, states = [], [], [], []
    for rec in polls:
        since = (parse_t(rec["t"]) - pause_t).total_seconds()
        for k in keys:
            key = f"{k[0]} {k[1]}"
            c = rec["cells"].get(key)
            if c is None or c.get("value") is None:
                missing.append((rec["t"], key))
                continue
            if key == one:
                states.append((round(since, 1), c.get("age"), c.get("word")))
                if (since > lim and c.get("word") != "LATE") or ((c.get("word") == "LATE") != (c.get("age") is not None and c["age"] > lim)):
                    one_bad.append((rec["t"], c.get("age"), c.get("word")))
            elif c.get("word") != "ON_TIME" or c.get("age") is None or c["age"] > fresh[k[1]]["max_age_s"]:
                others_bad.append((rec["t"], key, c.get("age"), c.get("word")))      # ON_TIME means within its limit
    resume0 = resume_t.replace(microsecond=0)
    cover = [g for g in gaps if f'{g["coin"]} {g["reading"]}' == one and parse_t(g["gap_from"]) <= pause_t and parse_t(g["gap_to"]) >= resume0]
    cov = coverage(polls, pause_t, pause_s, every_s)
    return {"reading": one, "polls": len(polls), "states": states, "late_from_s_after_pause": next((s for s, _, w in states if w == "LATE"), None),
            "missing_cells": missing[:10], "n_missing_cells": len(missing), "one_wrong": one_bad[:10],
            "others_not_on_time": others_bad[:10], "n_others_not_on_time": len(others_bad), "back_on_time_s": back_s,
            "gap_covering_pause": cover[:2], "coverage": cov,
            "pass": bool(polls) and not missing and not one_bad and any(w == "LATE" for _, _, w in states) and not others_bad
            and back_s is not None and len(cover) >= 1 and not cov}


def grade_s4(stop_t, restart_t, took, keys, gaps, rows, page_text):
    """rule 4: every reading ON_TIME again within 30 s; for EACH reading its own gap row covering the stop, listed
    on the tab with its own from and to; no feed row inside any gap."""
    restart0 = restart_t.replace(microsecond=0)
    cover = {}
    for g in gaps:
        if parse_t(g["gap_from"]) <= stop_t and parse_t(g["gap_to"]) >= restart0:
            cover.setdefault((g["coin"], g["reading"]), []).append(g)
    no_gap = [f"{c} {r}" for c, r in keys if (c, r) not in cover]
    twice = [f"{c} {r}" for (c, r), gs in cover.items() if len(gs) != 1]          # the rule: ONE row per reading
    unlisted = [f"{c} {r}" for (c, r), gs in cover.items()
                if not any(f'{c} {r}: from {g["gap_from"]} to {g["gap_to"]}' in page_text for g in gs)]
    filled = [(g["coin"], g["reading"], kk) for gs in cover.values() for g in gs for kk, _ in rows.get((g["coin"], g["reading"]), [])
              if g["gap_from"] < kk < g["gap_to"]]
    return {"all_on_time_after_s": took, "readings_with_a_gap_covering_stop": len(cover), "readings_without": no_gap,
            "not_listed_on_tab": unlisted, "rows_inside_a_gap": filled[:5], "readings_with_more_than_one_row": twice,
            "gap_seconds": sorted({int(g["seconds"]) for gs in cover.values() for g in gs})[:3],
            "pass": took is not None and took <= 30 and not no_gap and len(cover) == len(keys) and not unlisted and not filled
            and not twice}


class Drill:
    def __init__(self, a):
        self.a, self.lab = a, os.path.abspath(a.lab)
        with open(os.path.join(self.lab, "team.toml"), "rb") as f:
            t = tomllib.load(f)
        self.fresh = t["screen"]["freshness"]
        self.coins = t["question"]["subjects"]
        self.keys = [(c, col) for c in self.coins for col in COLS]
        self.golden = next(r["golden"] for r in t["screen"]["route"] if r["path"] == "/live")
        self.out = os.path.abspath(a.out)
        os.makedirs(os.path.join(self.out, "pages"), exist_ok=True)
        self.tmp = tempfile.mkdtemp(prefix="stale_drill_")
        self.store, self.state = os.path.join(self.tmp, "store"), os.path.join(self.tmp, "state")
        self.control = os.path.join(self.tmp, "feed_control.json")
        self.polls = open(os.path.join(self.out, "polls.jsonl"), "w")
        self.feed = self.server = None
        self.kill_bad, self.older, self.kill_t = [], [], None

    def start_feed(self):
        self.feed = subprocess.Popen([sys.executable, os.path.join(TOOLS, "live_feed.py"), "--lab", self.lab, "--data", self.store,
                                      "--control", self.control], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def start(self):
        subprocess.run([sys.executable, os.path.join(TOOLS, "screen_world.py"), self.store, "--seed", "5"], check=True, capture_output=True)
        shutil.rmtree(os.path.join(self.store, "live"))
        os.makedirs(os.path.join(self.store, "live"))
        self.start_feed()
        self.server = subprocess.Popen([sys.executable, os.path.join(self.a.edition, "server.py"), "--lab", self.lab, "--data", self.store,
                                        "--state", self.state, "--port", "0"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        line = self.server.stdout.readline()
        self.port = int(re.search(r":(\d+)\s*$", line.strip()).group(1))

    def stop(self):
        for p in (self.feed, self.server):
            if p and p.poll() is None:
                p.terminate()
                try:
                    p.wait(10)
                except subprocess.TimeoutExpired:
                    p.kill()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def heartbeat(self):
        """the helper's own last read of the feed (helper.json written_at), read by the drill, not from the page"""
        try:
            return json.load(open(os.path.join(self.state, "helper.json"))).get("written_at")
        except (OSError, ValueError):
            return None

    def poll(self, phase, keep=None):
        t = utc()
        status, body = fetch(self.port, "/live")
        hb = self.heartbeat()                   # read after the page: never earlier than the read the page was drawn from
        cells, health, page_now = read_live(body) if status == 200 else ({}, "", "")
        checks = page_check.check_page(body, status, self.golden)
        rows = feed_rows(self.store)
        bad = (clock_check(cells, page_now, rows, self.keys, read_by=read_by_at(t, hb, self.kill_t)) if page_now
               else ["no page"])
        self.kill_bad += [f"{phase} {t:%H:%M:%S}: {b}" for b in bad]
        if page_now:
            self.older += [dict(o, poll=f"{phase} {t:%H:%M:%S}") for o in older_than_newest(cells, page_now, rows, self.keys)]
        rec = {"phase": phase, "t": t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z", "status": status, "page_now": page_now,
               "health": health, "helper_heartbeat": hb, "page_checks": [[c, ok] for c, ok, _ in checks],
               "cells": {f"{k[0]} {k[1]}": v for k, v in cells.items()}, "clock_bad": bad}
        self.polls.write(json.dumps(rec) + "\n")
        self.polls.flush()
        if keep:
            open(os.path.join(self.out, "pages", keep + ".html"), "w").write(body)
        return rec, t

    def wait_until(self, phase, cond, limit_s, every_s=1.0):
        t0 = time.time()
        while time.time() - t0 < limit_s:
            rec, _ = self.poll(phase)
            if cond(rec):
                return rec, time.time() - t0
            time.sleep(every_s)
        return None, None

    def control_set(self, paused):
        with open(self.control + ".part", "w") as f:
            json.dump({"paused": paused}, f)
        os.replace(self.control + ".part", self.control)

    def n_readings(self):
        """every coin of the project, with each of its live readings"""
        return len(self.coins) * len(self.fresh)

    def all_on_time(self, rec):
        return len(rec["cells"]) == self.n_readings() and all(c["word"] == "ON_TIME" for c in rec["cells"].values())

    def every(self, phase, seconds, keep=None):
        """poll every every_s seconds for `seconds`; returns the records"""
        recs, k, t_end = [], 0, time.time() + seconds
        while time.time() < t_end:
            k += 1
            rec, t = self.poll(phase, keep=keep(k) if keep else None)
            recs.append(rec)
            time.sleep(max(0.0, self.a.every_s - (time.time() - t.timestamp())))
        return recs

    def run(self):
        a = self.a
        res = {"started": utc().strftime("%Y-%m-%dT%H:%M:%SZ"), "edition": os.path.realpath(a.edition),
               "edition_fingerprint": tree_fingerprint(a.edition),
               "limits": {k: v["max_age_s"] for k, v in self.fresh.items()}, "every_s": a.every_s, "watch_s": a.watch_s}
        self.start()
        rec, took = self.wait_until("warmup", self.all_on_time, 60)
        res["warmup_s"] = round(took, 1) if took is not None else None
        if rec is None:
            res["error"] = f"the warm-up never reached {self.n_readings()} numbers ON_TIME"
            return res
        # the held tabs: opened just before the stop, never reloaded by hand (/live, and /day and /chat for the health line)
        held = {}
        py = page_check.browser_python(self.lab)
        if py and not a.no_browser:
            for route in HELD_ROUTES:
                held[route] = subprocess.Popen([py, "-c", HELD_TAB, f"http://127.0.0.1:{self.port}{route}", str(a.watch_s),
                                                os.path.join(self.out, f"held_tab{route.replace('/', '_')}.json")],
                                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
            time.sleep(4)
        self.poll("before_stop", keep="S1_before_stop")
        # S1: the feed stopped at a known second
        self.feed.send_signal(signal.SIGTERM)
        self.feed.wait(10)
        stop_t = utc()
        res["S1_stop_at"] = stop_t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"
        last_k = a.watch_s // a.every_s
        s1 = self.every("S1", a.watch_s, keep=lambda k: ("S1_poll_%03d" % k) if k in (1, 2, 4, 6, 12, last_k) else None)
        res["S1"] = grade_s1(s1, stop_t, self.fresh, self.keys, a.watch_s, a.every_s)
        res["S1"]["last_health"] = s1[-1]["health"] if s1 else ""
        res["held_tabs"] = {}
        for route, proc in held.items():
            proc.wait(120)
            try:
                h = json.load(open(os.path.join(self.out, f"held_tab{route.replace('/', '_')}.json")))
                res["held_tabs"][route] = held_verdict(route, h, a.watch_s)
            except (OSError, ValueError) as e:
                res["held_tabs"][route] = {"error": f"{e}; {proc.stderr.read()[-300:] if proc.stderr else ''}", "pass": False}
        if not held:
            res["held_tabs"] = {"not run": "no browser (team.toml [screen] browser_python) or --no-browser"}
        res["held_tab"] = res["held_tabs"].get("/live", {})          # the Live tab, as before (release_screen reads it)
        # S4: the feed restarted
        restart_t = utc()
        res["S4_restart_at"] = restart_t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"
        self.start_feed()
        rec, took = self.wait_until("S4", self.all_on_time, 30)
        time.sleep(2)
        self.poll("S4_after", keep="S4_after_restart")
        page_text = re.sub(r"<[^>]+>", "", open(os.path.join(self.out, "pages", "S4_after_restart.html")).read())
        res["S4"] = grade_s4(stop_t, restart_t, round(took, 1) if took is not None else None, self.keys,
                             gap_rows(self.store), feed_rows(self.store), page_text)
        # S2: one reading stops
        one = "SOL volume_usd"
        self.control_set([one])
        pause_t = utc()
        res["S2_pause_at"] = pause_t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"
        s2 = self.every("S2", a.pause_s)
        self.control_set([])
        resume_t = utc()
        res["S2_resume_at"] = resume_t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"
        rec, back = self.wait_until("S2_back", lambda r: r["cells"].get(one, {}).get("word") == "ON_TIME", 30)
        res["S2"] = grade_s2(s2, pause_t, resume_t, round(back, 1) if back is not None else None, one, self.fresh, self.keys,
                             gap_rows(self.store), a.pause_s, a.every_s)
        # S3: the helper dies
        hpid = json.load(open(os.path.join(self.state, "helper.json")))["pid"]
        os.kill(int(hpid), signal.SIGKILL)
        k_t = self.kill_t = utc()                # from here the helper's last read is never later than the kill
        res["S3_kill_at"] = k_t.strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"
        down_after, n3, first_rec = None, 0, None
        while (utc() - k_t).total_seconds() < 75:
            rec, t = self.poll("S3")
            n3 += 1
            if "DOWN" in rec["health"]:
                down_after = round((t - k_t).total_seconds(), 1)
                first_rec = rec
                break
            time.sleep(max(0.0, a.every_s - (time.time() - t.timestamp())))
        if first_rec:
            open(os.path.join(self.out, "pages", "S3_down.html"), "w").write(fetch(self.port, "/live")[1])
        res["S3"] = {"helper_pid": hpid, "down_after_s": down_after, "polls": n3, "health": first_rec["health"] if first_rec else rec["health"],
                     "pass": down_after is not None and down_after <= 60}
        res["K"] = {"words": "the owner's words of 2026-12-03T20:24Z (docs/OWNER_CALLS_P5_20261203.md)",
                    "polls_checked": sum(1 for _ in open(os.path.join(self.out, "polls.jsonl"))), "disagreements": self.kill_bad[:20],
                    "n_disagreements": len(self.kill_bad), "older_than_newest": self.older[:20],
                    "n_older_than_newest": len(self.older), "margin_s": 1, "pass": not self.kill_bad}
        # the record the verdicts were drawn from, kept beside them so anyone can count again (the feed and its gaps)
        shutil.copytree(os.path.join(self.store, "live"), os.path.join(self.out, "store_live"), dirs_exist_ok=True)
        res["pass"] = overall_pass(res)
        res["finished"] = utc().strftime("%Y-%m-%dT%H:%M:%SZ")
        return res


def overall_pass(res):
    """the drill passes only when every rule passed and, when the browser ran, every tab left open passed too (R6, R7;
    round 4 of the book's review: a failed open tab still gave PASS and exit 0)."""
    held = [v for v in (res.get("held_tabs") or {}).values() if isinstance(v, dict)]
    return all(res[r]["pass"] for r in ("S1", "S2", "S3", "S4", "K")) and all(v.get("pass") for v in held)


def held_verdict(route, h, watch_s):
    """a tab left open: it must have reloaded by itself, its ages must count on between reloads, and at the end it must
    say the feed stopped (LATE beside every live number on /live; the health line LATE on the others)."""
    pair = h.get("count_pair") or []
    ages = [[int(x) for x in re.findall(r"(\d+) s old", t)] for t in pair]
    counted = len(ages) == 2 and bool(ages[0]) and len(ages[0]) == len(ages[1]) and all(b > a for a, b in zip(ages[0], ages[1]))
    last = h.get("last", "")
    said = ("LATE" in last and "ON_TIME" not in last) if route == "/live" else ("feed has stopped" in last and "LATE" in last)
    want_reloads = int(watch_s // 10) - 1               # every tab reloads at least every 10 s
    return {"read_after_s": h.get("read_after_s"), "loads": h.get("loads"), "reloads": h.get("reloads"),
            "first_has_late": "LATE" in h.get("first", ""), "last_has_late": "LATE" in last, "last_says_stopped": said,
            "last_on_time_words": last.count("ON_TIME"), "ages_counted_between_reloads": counted, "count_pair_ages": ages,
            "last_text": last[:1200], "pass": said and counted and (h.get("reloads") or 0) >= want_reloads}


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lab", default=os.path.dirname(TOOLS))
    ap.add_argument("--edition")
    ap.add_argument("--watch-s", type=int, default=600)
    ap.add_argument("--every-s", type=float, default=5)
    ap.add_argument("--pause-s", type=int, default=60)
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--regrade", help="a drill's out folder: grade K again from its saved polls and feed rows")
    a = ap.parse_args()
    if a.regrade:
        res = regrade(a.regrade)
        os.makedirs(a.out, exist_ok=True)
        with open(os.path.join(a.out, "REGRADE_K.json"), "w") as f:
            json.dump(res, f, indent=1)
        print(f"{'PASS' if res['pass'] else 'FAIL'}  K graded again: {json.dumps({k: res[k] for k in ('polls_checked', 'n_disagreements', 'disagreements', 'n_older_than_newest')})[:600]}")
        print(f"stale_drill --regrade: {'PASS' if res['pass'] else 'FAIL'}; written {os.path.abspath(a.out)}/REGRADE_K.json")
        return 0 if res["pass"] else 1
    a.edition = os.path.abspath(a.edition or os.path.join(a.lab, "screen"))
    d = Drill(a)
    try:
        res = d.run()
    finally:
        d.stop()
    res["ended"] = utc().strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(os.path.join(d.out, "DRILL.json"), "w") as f:
        json.dump(res, f, indent=1)
    for r in ("S1", "S4", "S2", "S3", "K"):
        if r in res:
            print(f"{'PASS' if res[r]['pass'] else 'FAIL'}  {r}: {json.dumps({k: v for k, v in res[r].items() if k not in ('states', 'pass')})[:400]}")
    for route, h in res.get("held_tabs", {}).items():
        print(f"held tab {route}:", json.dumps({k: v for k, v in h.items() if k != "last_text"} if isinstance(h, dict) else h))
    print(f"stale_drill: {'PASS' if res.get('pass') else 'FAIL'}; written {d.out}/DRILL.json")
    return 0 if res.get("pass") else 1


if __name__ == "__main__":
    sys.exit(main())
