#!/usr/bin/env python3
"""How good are the alerts: precision, recall, detection time and reset time, against a key of planted faults; and the
alerts that have stood open for a day.

usage: python3 tools/alert_audit.py --ops <ops folder> --key <faults.csv> [--now YYYY-MM-DDTHH:MM:SSZ]
       python3 tools/alert_audit.py --ops <ops folder> --standing [--now ...]      alerts open longer than a day
why: book chapter 54;
     Google SRE Workbook, "Alerting on SLOs": an alert is judged by precision, recall, detection time and reset time.
The key (one row per planted fault): id, kind, start (UTC), end (UTC or empty), alerts (the alert keys that would be a true
report of it, separated by ';': id and subject, as the ledger writes them, such as A1:build or A9:floor; a key ending in *
names every key that starts so, such as A7:seal:*). A bare alert id (A1) is refused: an alert about another job, file or
exchange that shares the id is not a report of this fault. An opened alert (ops/alerts/ALERTS.csv, level page or ticket)
is TRUE when its key is one the fault lists and it opened at or after the fault's start and no later than an hour after
its end; otherwise it is FALSE. precision = true opened alerts / all opened alerts; recall = faults with a true alert /
faults; detection = the first true alert's time minus the fault's start, against detect_minutes of that alert in
MORNING.toml; reset = the last of its alerts' clears (each key's first clear after its last true opening) minus the
fault's end, against [watch] reset_minutes (an alert still open has no reset: not in time). A log-level alert is not
counted: nobody is told.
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
import json
import os
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import alerts  # noqa: E402
import heartbeat as hb  # noqa: E402


def read_key(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def key_matches(want, key):
    """True when an alert's key is the key the fault names (a trailing * names every key that starts so)."""
    return key.startswith(want[:-1]) if want.endswith("*") else key == want


def audit(ops, key, conf):
    """The audit as a dict: every opened alert judged, every fault's detection and reset, and the totals."""
    det = {a["id"]: a["detect_minutes"] for a in conf.get("alert", [])}
    reset_lim = conf.get("watch", {}).get("reset_minutes")
    led = alerts.rows(ops)
    opened = [r for r in led if r["state"] == "open" and r["level"] in ("page", "ticket")]
    clears = {}
    for r in led:
        if r["state"] == "clear":
            clears.setdefault(r["key"], []).append(hb.parse(r["utc"]))
    faults = []
    for f in key:
        s = hb.parse(f["start"])
        e = hb.parse(f["end"]) if f.get("end") else None
        keys = [x.strip() for x in f["alerts"].split(";") if x.strip()]
        bare = [k for k in keys if ":" not in k]
        if bare:
            raise SystemExit(f"REFUSED  fault {f['id']} names alert(s) {', '.join(bare)} without a subject: name the alert's "
                             "key (A1:build), so that an alert about something else cannot count as a report of this fault")
        faults.append({"id": f["id"], "kind": f["kind"], "start": s, "end": e, "keys": keys, "true": []})
    judged = []
    for r in opened:
        t = hb.parse(r["utc"])
        match = [f for f in faults if any(key_matches(k, r["key"]) for k in f["keys"]) and t >= f["start"]
                 and (f["end"] is None or t <= f["end"] + dt.timedelta(hours=1))]
        for f in match:
            f["true"].append(r)
        judged.append(dict(r, verdict="TRUE" if match else "FALSE", fault=";".join(f["id"] for f in match)))
    out_f = []
    for f in faults:
        first = min(f["true"], key=lambda r: r["utc"]) if f["true"] else None
        d = (hb.parse(first["utc"]) - f["start"]).total_seconds() / 60 if first else None
        lim = det.get(first["alert"]) if first else None
        reset = None
        if f["end"] is not None and f["true"]:
            last_open = {}
            for r in f["true"]:
                last_open[r["key"]] = max(last_open.get(r["key"], r["utc"]), r["utc"])
            firsts = [min((c for c in clears.get(k, []) if c >= hb.parse(u)), default=None) for k, u in last_open.items()]
            if firsts and None not in firsts:
                reset = (max(firsts) - f["end"]).total_seconds() / 60
        out_f.append({"id": f["id"], "kind": f["kind"], "found": first is not None,
                      "first_alert": first["alert"] if first else "", "first_key": first["key"] if first else "",
                      "level": first["level"] if first else "",
                      "detection_min": None if d is None else round(d, 1), "detect_limit_min": lim,
                      "in_time": d is not None and lim is not None and d <= lim,
                      "reset_min": None if reset is None else round(reset, 1), "reset_limit_min": reset_lim,
                      "reset_in_time": None if f["end"] is None else (reset is not None and reset_lim is not None and reset <= reset_lim)})
    tp = sum(1 for j in judged if j["verdict"] == "TRUE")
    return {"opened": len(judged), "true": tp, "false": len(judged) - tp,
            "precision": round(tp / len(judged), 4) if judged else None,
            "faults": len(out_f), "found": sum(f["found"] for f in out_f),
            "recall": round(sum(f["found"] for f in out_f) / len(out_f), 4) if out_f else None,
            "in_time": sum(f["in_time"] for f in out_f), "per_fault": out_f, "alerts": judged}


def standing(ops, now, hours):
    return [(k, r) for k, r in sorted(alerts.open_now(ops).items()) if (now - hb.parse(r["utc"])).total_seconds() >= hours * 3600]


def main():
    a = sys.argv[1:]
    if "--ops" not in a:
        sys.exit(__doc__)
    ops = a[a.index("--ops") + 1]
    with open(os.path.join(ops, "MORNING.toml"), "rb") as fh:
        conf = tomllib.load(fh)
    now = hb.parse(a[a.index("--now") + 1]) if "--now" in a else hb.utc_now()
    if "--standing" in a:
        st = standing(ops, now, conf["watch"]["standing_after_hours"])
        for k, r in st:
            print(f"STANDING  {k} open since {r['utc']} ({r['level']}): {r['detail']}")
        print(f"{len(st)} alert(s) open longer than {conf['watch']['standing_after_hours']} hours")
        return
    if "--key" not in a:
        sys.exit(__doc__)
    res = audit(ops, read_key(a[a.index("--key") + 1]), conf)
    for f in res["per_fault"]:
        print(f"{f['id']:<6} {f['kind']:<18} {'FOUND' if f['found'] else 'MISSED':<6} {f['first_alert']:<4} {f['level']:<6} "
              f"detection {f['detection_min']} min (limit {f['detect_limit_min']}) {'in time' if f['in_time'] else 'LATE or missed'}"
              + ("" if f["reset_in_time"] is None else f"; reset {f['reset_min']} min (limit {f['reset_limit_min']}) "
               + ("in time" if f["reset_in_time"] else ("LATE" if f["reset_min"] is not None else "NOT CLEARED"))))
    print(json.dumps({k: res[k] for k in ("opened", "true", "false", "precision", "faults", "found", "recall", "in_time")}))


if __name__ == "__main__":
    main()
