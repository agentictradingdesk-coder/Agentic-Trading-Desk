#!/usr/bin/env python3
"""The desk's records: every ledger line, every trade and the hourly prices of a study, as three read-only tables rebuilt
by program, read only through read(), which never returns a row dated on or after the line and logs every read.

usage: python3 tools/records.py build <study> [--feed <folder>]   (re)build <study>/desk/tables/ from the ledger and feed
       python3 tools/records.py log <study>                        the access log: each read, rows given, rows held back
from Python: records.read(study, "trades" | "lines" | "prices", question_id) -> rows (dicts), dated before the line
why: book chapter 52
A question about the past is answered from the records of the past: records dated on or after the lab's line are held back
(team.hold_back_line: team.toml [desk] hold_back_line, else the first day after working_last; 1 June 2026 here), so read() leaves them out whatever is asked and counts them in the access log
(<study>/desk/ACCESS.log), where a reviewer sees that none was read. The tables are rebuilt whenever the ledger changes
(their manifest holds the ledger's fingerprint); nothing else writes them. A trade's date is the later of its decision and
its result (a settle line, or the unsettled line that says it never will): a trade whose result came on or after the line
is held back whole.
  lines.csv   one row per ledger line: n, type, at, when, subject, take, reason, forecast, net_usd, net_pct, stopped, exit
  trades.csv  one row per trade taken (a decide line with take "yes") joined with its result line, and the costs it carried
  prices.csv  one row per coin and hour of the feed: time, coin, price, low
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
import csv
import datetime as dt
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team  # noqa: E402

LINE = team.hold_back_line() + "T00:00:00"
LINE_COLS = ["n", "type", "at", "when", "subject", "take", "reason", "forecast", "net_usd", "net_pct", "stopped", "exit"]
TRADE_COLS = ["subject", "decided", "decided_n", "status", "settled", "settled_n", "stopped", "entry_price", "sigma", "exit",
              "net_usd", "net_pct", "trade_usd", "fee_pct", "half_spread_pct", "stop_slip_pct", "stop_sigmas", "worst_known_pct"]
PRICE_COLS = ["time", "coin", "price", "low"]
# a trade is dated by the latest thing the records know of it: its decision, its settlement, or the line that said it can
# never settle (an unsettled trade keeps that line's time in "exit"); a May trade found unsettled in June is held back whole
DATE_OF = {"lines": lambda r: r["at"],
           "trades": lambda r: max(r["decided"], r["settled"] or "", r["exit"] if r.get("status") == "unsettled" else ""),
           "prices": lambda r: r["time"]}


def tables_dir(study):
    return os.path.join(study, "desk", "tables")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def feed_of(study, feed=None):
    return feed or os.path.join(study, "feed")


def state(study, feed=None):
    led = os.path.join(study, "paper", "LEDGER.jsonl")
    tabs = sorted(glob.glob(os.path.join(feed_of(study, feed), "prices_*.csv")))
    return {"ledger": sha(led) if os.path.isfile(led) else None, "prices": {os.path.basename(p): sha(p) for p in tabs}}


def build(study, feed=None):
    d = tables_dir(study)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(study, "paper", "LEDGER.jsonl")) as f:
        lines = [json.loads(x) for x in f]
    trades, by_key = [], {}
    for l in lines:
        if l["type"] == "decide" and l.get("take") == "yes":
            c = l.get("costs", {})
            t = {"subject": l["subject"], "decided": l["when"], "decided_n": l["n"], "status": "open", "settled": "", "settled_n": "",
                 "stopped": "", "entry_price": l.get("entry_price", ""), "sigma": l.get("sigma", ""), "exit": "", "net_usd": "",
                 "net_pct": "", "trade_usd": c.get("trade_usd", ""), "fee_pct": c.get("fee_pct", ""), "half_spread_pct": c.get("half_spread_pct", ""),
                 "stop_slip_pct": c.get("stop_slip_pct", ""), "stop_sigmas": c.get("stop_sigmas", ""), "worst_known_pct": ""}
            by_key[(l["subject"], l["when"])] = t
            trades.append(t)
        elif l["type"] in ("settle", "unsettled") and (l.get("subject"), l.get("when")) in by_key:
            t = by_key[(l["subject"], l["when"])]
            t.update(status="settled" if l["type"] == "settle" else "unsettled", settled=l["at"] if l["type"] == "settle" else "",
                     settled_n=l["n"], stopped=l.get("stopped", ""), exit=l.get("exit", ""), net_usd=l.get("net_usd", ""),
                     net_pct=l.get("net_pct", ""), worst_known_pct=l.get("worst_known_pct", ""))
            if l["type"] == "unsettled":
                t["settled"] = ""
                t["exit"] = l["at"]
    for name, cols, rows in (("lines.csv", LINE_COLS, [{k: l.get(k, "") for k in LINE_COLS} for l in lines]),
                             ("trades.csv", TRADE_COLS, trades)):
        with open(os.path.join(d, name), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
    with open(os.path.join(d, "prices.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(PRICE_COLS)
        for p in sorted(glob.glob(os.path.join(feed_of(study, feed), "prices_*.csv"))):
            with open(p, newline="") as g:
                for r in csv.DictReader(g):
                    w.writerow([r.get(k, "") for k in PRICE_COLS])
    with open(os.path.join(d, "MANIFEST.json"), "w") as f:
        json.dump(state(study, feed), f, sort_keys=True)
    return d


def ensure(study, feed=None):
    m = os.path.join(tables_dir(study), "MANIFEST.json")
    try:
        with open(m) as f:
            if json.load(f) == state(study, feed):
                return
    except (OSError, ValueError):
        pass
    build(study, feed)


def log(study, question, table, given, held, newest):
    p = os.path.join(study, "desk", "ACCESS.log")
    new = not os.path.isfile(p)
    with open(p, "a") as f:
        if new:
            f.write("utc\tquestion\ttable\trows_given\trows_held_back\tnewest_given\n")
        f.write(f"{dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')}\t{question}\t{table}\t{given}\t{held}\t{newest}\n")


def read(study, table, question, feed=None):
    """The table's rows dated before the line; rows on or after it are counted, logged and never returned."""
    ensure(study, feed)
    rows, held = [], 0
    with open(os.path.join(tables_dir(study), table + ".csv"), newline="") as f:
        for r in csv.DictReader(f):
            if DATE_OF[table](r) >= LINE:
                held += 1
            else:
                rows.append(r)
    newest = max((DATE_OF[table](r) for r in rows), default="")
    log(study, question, table, len(rows), held, newest)
    return rows, held


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("build", "log"):
        sys.exit(__doc__)
    study = a[1]
    if a[0] == "build":
        d = build(study, a[a.index("--feed") + 1] if "--feed" in a else None)
        print(f"built {d}: " + ", ".join(f"{t} {sum(1 for _ in open(os.path.join(d, t + '.csv'))) - 1} rows" for t in ("lines", "trades", "prices")))
    else:
        p = os.path.join(study, "desk", "ACCESS.log")
        rows = list(csv.DictReader(open(p), delimiter="\t")) if os.path.isfile(p) else []
        late = [r for r in rows if r["newest_given"] >= LINE]
        for r in rows[-20:]:
            print("\t".join(r.values()))
        print(f"{len(rows)} reads; rows dated on or after {LINE[:10]} given: {sum(int(r['rows_given']) for r in late)} "
              f"(in {len(late)} reads); rows held back: {sum(int(r['rows_held_back']) for r in rows)}")
        sys.exit(1 if late else 0)


if __name__ == "__main__":
    main()
