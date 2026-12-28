#!/usr/bin/env python3
"""Incidents: declared, written down as they happen, closed only with a postmortem when one is owed; and the money an
outage cost the paper desk's open trades, reported apart from the paper record.

usage: python3 tools/incident.py open "<title>" --ops <ops> [--now T] [--found-by check|person] [--runbook <name>]
       python3 tools/incident.py note <id> "<text>" --ops <ops> [--now T] [--flag money|data|intervened]
       python3 tools/incident.py close <id> --ops <ops> [--now T] [--postmortem <file>]
       python3 tools/incident.py list --ops <ops>
       python3 tools/incident.py gap <study> --feed <feed>        open trades at an outage: what the gap cost
       (T is YYYY-MM-DDTHH:MM:SSZ, default now)
why: book chapter 59; Google SRE, "Managing Incidents" (declare, roles, one state document, stop the damage, keep the
     evidence) and "Postmortem Culture" (the triggers decided in advance); RTS 6 Art 12 (stop everything at once: here
     ops/HALT) and Art 14 (continuity scenarios).
An incident is ops/incidents/<id>/STATE.md (the one state document: who leads, what is known, the timeline, each line
with its time) and STATE.json (the same, for programs). The owner leads; Scribe writes its notes beside it (ops/incidents/
is the one folder Scribe and Baker may write). A postmortem is owed when any of the five triggers, fixed before any
incident, is met:
  T1 money   a decision or settlement made on a value the trust rules refuse, or an open trade caught by an outage
  T2 data    an hour lost, or a gap left without its mark
  T3 intervened  the owner had to act on the running system: ops/HALT set, or a change taken back
  T4 long    declared to closed in more than 4 hours
  T5 person  found by a person, not by a check (the watch failed)
close refuses an incident that meets any trigger unless --postmortem names a file with the five headings: what
happened, impact, timeline, cause (or "not seen"), what we change. A cause is written only with a log line behind it.
gap: every taken trade left unsettled because its exit value was missing or not trusted, marked at the first trusted
value after its exit hour (its stop could not work while the exchange was down or wrong: a fall through the stop is
sold at that value less the stop's slip), in percent and in dollars on the trade's size. The paper ledger is not
changed: the trade stays unsettled there; this is the separate report the runbooks ask for.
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
import json
import math
import os
import re
import sys

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import heartbeat as hb  # noqa: E402

TRIGGERS = {"T1": "money", "T2": "data", "T3": "intervened", "T4": "long", "T5": "person"}
LONG_HOURS = 4
HEADINGS = ["what happened", "impact", "timeline", "cause", "what we change"]


def idir(ops, iid):
    return os.path.join(ops, "incidents", iid)


def load(ops, iid):
    p = os.path.join(idir(ops, iid), "STATE.json")
    if not os.path.isfile(p):
        sys.exit(f"REFUSED  no incident {iid}")
    with open(p) as fh:
        return json.load(fh)


def save(ops, st):
    d = idir(ops, st["id"])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "STATE.json"), "w") as fh:
        json.dump(st, fh, indent=1)
    lines = [f"# {st['id']}: {st['title']}", "",
             f"- declared: {st['declared']} (found by {st['found_by']})",
             f"- leads: the owner; notes: Scribe (ops/incidents/{st['id']}/)",
             f"- runbook: {st.get('runbook') or 'none named'}",
             f"- state: {'closed ' + st['closed'] if st.get('closed') else 'open'}",
             f"- triggers met: {', '.join(f'{k} {TRIGGERS[k]}' for k in triggers(st)) or 'none so far'}", "", "## Timeline", ""]
    lines += [f"- {e['at']}  {e['text']}" + (f"  [{e['flag']}]" if e.get("flag") else "") for e in st["timeline"]]
    with open(os.path.join(d, "STATE.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")


def triggers(st, now=None):
    """The triggers this incident meets (now: the closing time, for T4)."""
    flags = {e.get("flag") for e in st["timeline"]}
    out = [k for k, f in (("T1", "money"), ("T2", "data"), ("T3", "intervened")) if f in flags]
    end = now or (hb.parse(st["closed"]) if st.get("closed") else None)
    if end is not None and (end - hb.parse(st["declared"])).total_seconds() > LONG_HOURS * 3600:
        out.append("T4")
    if st["found_by"] == "person":
        out.append("T5")
    return sorted(out)


def postmortem_problems(path):
    if not path or not os.path.isfile(path):
        return ["no postmortem file"]
    with open(path) as fh:
        text = fh.read().lower()
    heads = [h.strip("# ").strip() for h in re.findall(r"^#+ .*$", text, re.M)]
    return [f"the postmortem has no heading '{h}'" for h in HEADINGS if not any(x.startswith(h) for x in heads)]


def open_(ops, title, now, found_by, runbook):
    os.makedirs(os.path.join(ops, "incidents"), exist_ok=True)
    n = 1 + sum(1 for d in os.listdir(os.path.join(ops, "incidents")) if d.startswith("INC"))
    st = {"id": f"INC{n:03d}", "title": title, "declared": hb.stamp(now), "found_by": found_by, "runbook": runbook,
          "timeline": [{"at": hb.stamp(now), "text": f"declared: {title}"}]}
    save(ops, st)
    print(f"OPEN     {st['id']}: {title} (declared {st['declared']}, found by {found_by})")
    return st["id"]


def note(ops, iid, text, now, flag):
    st = load(ops, iid)
    if st.get("closed"):
        sys.exit(f"REFUSED  {iid} is closed")
    st["timeline"].append({"at": hb.stamp(now), "text": text, "flag": flag})
    save(ops, st)
    print(f"NOTE     {iid} {hb.stamp(now)} {text}" + (f" [{flag}]" if flag else ""))


def close(ops, iid, now, postmortem):
    st = load(ops, iid)
    if st.get("closed"):
        sys.exit(f"REFUSED  {iid} is already closed")
    tr = triggers(st, now)
    probs = postmortem_problems(postmortem) if tr else []
    if probs:
        print(f"REFUSED  {iid} meets {', '.join(f'{k} {TRIGGERS[k]}' for k in tr)}: a postmortem is owed ({'; '.join(probs)})")
        return 3
    st["closed"] = hb.stamp(now)
    st["postmortem"] = postmortem if tr else None
    st["timeline"].append({"at": hb.stamp(now), "text": "closed" + (f"; postmortem {postmortem}" if tr else "; no trigger met")})
    save(ops, st)
    print(f"CLOSED   {iid} at {st['closed']}" + (f" with its postmortem ({', '.join(tr)})" if tr else " (no trigger met)"))
    return 0


def gap(study, feed):
    """[{subject, when, exit, why, reopen, reopen_value, net_pct, net_usd}] for every taken trade left unsettled."""
    import paper
    import measures
    led = paper.read_ledger(study)
    prices = measures.read_rows([feed], "prices")
    pa = {(r["coin"], r["time"]): r for r in prices}
    vb = {(r["coin"], r["time"]): measures.number(r.get("price")) for r in measures.read_rows([feed], "venueb")}
    lim = paper.trust_limits({})
    times = sorted({r["time"] for r in prices})
    dec = {(l["subject"], l["when"]): l for l in led if l["type"] == "decide" and l.get("take") == "yes"}
    out = []
    for l in led:
        if l["type"] != "unsettled":
            continue
        d = dec.get((l["subject"], l["when"]))
        if d is None:
            continue
        t1 = measures.hour_after(l["when"])
        re_t, re_v = None, None
        for t in times:
            if t > t1 and (not vb or paper.value_ok(pa, vb, l["subject"], t, lim)[0]) and measures.number(pa.get((l["subject"], t), {}).get("price")):
                re_t, re_v = t, measures.number(pa[(l["subject"], t)]["price"])
                break
        row = {"subject": l["subject"], "when": l["when"], "exit": t1, "why": l.get("reason", ""), "reopen": re_t, "reopen_value": re_v}
        if re_v is not None:
            c = d["costs"]
            hs, fee, slip = c["half_spread_pct"] / 100, c["fee_pct"] / 100, c["stop_slip_pct"] / 100
            entry = d["entry_price"] * (1 + hs)
            stop = entry * math.exp(-c["stop_sigmas"] * d["sigma"])
            sold = (re_v * (1 - slip) if re_v <= stop else re_v) * (1 - hs)      # tools/trade.py fill's costs, at the reopen value
            net = sold / entry * (1 - fee) - 1 - fee
            row.update({"stop": round(stop, 6), "through_stop": re_v <= stop, "net_pct": round(100 * net, 4),
                        "net_usd": round(net * c["trade_usd"], 2), "trade_usd": c["trade_usd"]})
        out.append(row)
    return out


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("open", "note", "close", "list", "gap"):
        sys.exit(__doc__)

    def opt(k, default=None):
        return a[a.index(k) + 1] if k in a else default
    if a[0] == "gap":
        rows = gap(a[1], opt("--feed"))
        for r in rows:
            print(json.dumps(r))
        tot = sum(r.get("net_usd", 0) for r in rows)
        print(f"{len(rows)} trade(s) caught by the outage; marked at the first trusted value after it: {tot:+.2f} dollars "
              f"(the paper ledger leaves them unsettled)")
        return 0
    ops = opt("--ops")
    if not ops:
        sys.exit(__doc__)
    now = hb.parse(opt("--now")) if "--now" in a else hb.utc_now()
    if a[0] == "open":
        open_(ops, a[1], now, opt("--found-by", "check"), opt("--runbook"))
        return 0
    if a[0] == "note":
        note(ops, a[1], a[2], now, opt("--flag"))
        return 0
    if a[0] == "close":
        return close(ops, a[1], now, opt("--postmortem"))
    for d in sorted(os.listdir(os.path.join(ops, "incidents"))) if os.path.isdir(os.path.join(ops, "incidents")) else []:
        if d.startswith("INC"):
            st = load(ops, d)
            print(f"{d}  {st['declared']}  {'closed ' + st['closed'] if st.get('closed') else 'OPEN'}  {st['title']}  "
                  f"triggers: {','.join(triggers(st, None if st.get('closed') else now)) or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
