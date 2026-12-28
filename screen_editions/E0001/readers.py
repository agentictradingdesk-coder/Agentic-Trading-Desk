"""The screen's readers: one reader per store, each returns stored values as they are. Nothing here computes a number.

why: ~/volat_lab/ONE_PLACE/plans/PLAN_BOOK_PART5_WHAT_PEOPLE_SEE_PRO_PRACTICE_20261203.md (Part 5)
Stores: <data>/tables/day_YYYY-MM.csv (tools/build_day.py), <state>/snapshot.csv and <state>/helper.json (the live helper),
<data>/live/gaps_YYYY-MM-DD.csv (the feed marks its own gaps; never filled), <lab>/chat/THREAD.jsonl (the chat's answers).
"""
import csv
import datetime as dt
import glob
import json
import os

READINGS = ["price", "volume_usd", "funding_bp"]


def day_table(data, day):
    """(file name, rows of that day by coin) or (file name, {}) when the day has no row."""
    name = f"day_{day[:7]}.csv"
    path = os.path.join(data, "tables", name)
    if not os.path.isfile(path):
        return name, {}
    with open(path, newline="") as f:
        return name, {r["coin"]: r for r in csv.DictReader(f) if r["day"] == day}


def last_day(data):
    files = sorted(glob.glob(os.path.join(data, "tables", "day_*.csv")))
    if not files:
        return None
    with open(files[-1], newline="") as f:
        days = [r["day"] for r in csv.DictReader(f)]
    return max(days) if days else None


def snapshot(state):
    """rows of the live snapshot by coin ({} when the helper has written none)."""
    path = os.path.join(state or "", "snapshot.csv")
    if not state or not os.path.isfile(path):
        return {}
    with open(path, newline="") as f:
        return {r["coin"]: r for r in csv.DictReader(f)}


def helper(state):
    path = os.path.join(state or "", "helper.json")
    if not state:
        return {}
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def pid_alive(pid):
    try:
        os.kill(int(pid), 0)
    except (OSError, ValueError, TypeError):
        return False
    return True


def gaps(data, day):
    name = f"gaps_{day}.csv"
    path = os.path.join(data, "live", name)
    if not os.path.isfile(path):
        return name, []
    with open(path, newline="") as f:
        return name, list(csv.DictReader(f))


def chat_thread(lab):
    path = os.path.join(lab, "chat", "THREAD.jsonl")
    if not os.path.isfile(path):
        return []
    out = []
    with open(path) as f:
        for line in f:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def parse_time(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
