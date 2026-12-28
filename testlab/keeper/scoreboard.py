#!/usr/bin/env python3
"""The test lab's scoreboard.
One row per tool, in the order the tools were opened: minutes from open to last tick, member runs and dollars, check runs
and failed checks, refused actions, refused stops, send-backs, disputes, blocks. Read only: the keeper's state and hook log
of each tool, and the members' run records (work/inbox-<member>-<stamp>/records/, cost from the run's own cost line).
A run is counted for the tool on which its member's hook log has the most actions inside the run's time.
usage: scoreboard.py [--out <file.parquet>]"""
import datetime
import glob
import json
import os
import sys

KDIR = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(KDIR)
LAB = os.path.dirname(TL)


def ts(x):
    return datetime.datetime.strptime(x, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()


def runs():
    out = []
    for d in glob.glob(os.path.join(LAB, "work", "inbox-*-*", "records")):
        name = os.path.basename(os.path.dirname(d))
        who, stamp = name.split("-")[1], name.split("-")[2]
        if who not in ("builder", "tester"):
            continue
        start = datetime.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
        for f in glob.glob(os.path.join(d, "*.jsonl")):
            cost = 0.0
            with open(f, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if '"cost-state"' in line or "totalCostUSD" in line:
                        try:
                            c = json.loads(line).get("totalCostUSD")
                            cost = float(c) if c is not None else cost
                        except ValueError:
                            pass
            out.append({"who": who, "start": start, "end": os.path.getmtime(f), "usd": cost})
    return out


def main(a):
    rows, rr = [], runs()
    logs = {}
    for h in sorted(glob.glob(os.path.join(TL, "tools", "*", ".keeper", "state.json"))):
        tool = h.split(os.sep)[-3]
        with open(h) as fh:
            s = json.load(fh)
        hl = os.path.join(os.path.dirname(h), "hook_log.jsonl")
        ev = [json.loads(x) for x in open(hl)] if os.path.exists(hl) else []
        logs[tool] = ev
        op = [ts(v["opened"]) for v in s["steps"].values() if v.get("opened")]
        cl = [ts(v["closed"]) for v in s["steps"].values() if v.get("closed")]
        rows.append({"tool": tool, "opened": min(op) if op else None, "last_tick": max(cl) if cl else None,
                     "steps_done": len(cl), "steps": len(s["steps"]) or 12,
                     "check_runs": len(s["runs"]), "checks_failed": sum(1 for r in s["runs"] if not r["ok"]),
                     "refused_actions": sum(1 for e in ev if not e["allowed"]),
                     "refused_stops": sum(json.load(open(p)).get(k, 0) for p in glob.glob(os.path.join(os.path.dirname(h), "stops_*.json"))
                                          for k in json.load(open(p))),
                     "sendbacks": max(0, s.get("round", 1) - 1), "disputes": len(s.get("rulings", [])),
                     "blocks": sum(1 for r in s["runs"] if r.get("check") == "blocked") + (1 if s.get("blocked") else 0),
                     "runs_builder": 0, "runs_tester": 0, "usd": 0.0})
    by = {r["tool"]: r for r in rows}
    for r in rr:
        n = {t: sum(1 for e in ev if e["who"] == r["who"] and r["start"] - 5 <= ts(e["at"]) <= r["end"] + 5) for t, ev in logs.items()}
        t = max(n, key=lambda k: n[k]) if n and max(n.values()) > 0 else None
        if t:
            by[t][f"runs_{r['who']}"] += 1
            by[t]["usd"] += r["usd"]
    rows.sort(key=lambda r: r["opened"] or 9e18)
    for r in rows:
        r["minutes"] = round((r["last_tick"] - r["opened"]) / 60, 1) if r["opened"] and r["last_tick"] else None
        r["usd"] = round(r["usd"], 2)
        for k in ("opened", "last_tick"):
            r[k] = datetime.datetime.fromtimestamp(r[k], datetime.timezone.utc).strftime("%H:%MZ") if r[k] else ""
    cols = ["tool", "opened", "steps_done", "minutes", "runs_builder", "runs_tester", "usd", "check_runs", "checks_failed",
            "refused_actions", "refused_stops", "sendbacks", "disputes", "blocks"]
    print("  ".join(f"{c:>{max(len(c), 6)}}" for c in cols))
    for r in rows:
        print("  ".join(f"{str(r[c]):>{max(len(c), 6)}}" for c in cols))
    if "--out" in a:
        import pyarrow as pa
        import pyarrow.parquet as pq
        pq.write_table(pa.Table.from_pylist([{c: r[c] for c in cols} for r in rows]), a[a.index("--out") + 1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
