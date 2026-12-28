#!/usr/bin/env python3
"""The test lab's scheduler (TESTLAB, 8 Dec 2026).

Tools are built five at a time, by five builders in parallel, and tested in parallel by the testers; a batch takes at
most an hour, then the next five. Each tool, unless there are many mistakes, is built within an hour.

What it fixes (measured 8 Dec 14:40Z with k times): a step done by a free member takes 1 to 11 minutes (B1-B6 and J1 of
tick_step_lines); the same steps waited 1.5 to 3.5 hours elsewhere (R0 83-104 min, T2 213, B7 211, J1 152, B6 197) because
about 30 tools were open at once and every member had several of them.

The rule
- SEATS tools at a time (schedule.toml). A tool in the batch has its own builder and its own tester: neither has another tool
  in the batch. Every other open tool waits in the queue: nobody is woken for it, and k take refuses it.
- A tool leaves the batch when it is finished, waits for the owner (Y1), is HELD, or stays blocked BLOCK_GRACE_MIN minutes. The
  next tool of the queue enters in the same minute: nobody waits for the slowest of the batch.
- The queue's order: schedule.toml "first", then the tool with the fewest steps left, then the oldest.
- Entering, a tool keeps its own builder and tester when they are free; otherwise it gets a free one. The member whose step is
  open is woken at once.
- A clock runs for every tool from the minute it enters. A step open STEP_SLOW_MIN minutes is logged (STEP_SLOW); past
  LATE_MIN minutes in the batch, one case goes to the lab owner (flow guard S13) with the step and each step's minutes.
- Machine work does not need a seat: the T3 runner does the batch's requests first and the queue's when it has nothing else,
  so a tool that waited at T3 passes it at once when it enters.

Run by the flow guard every minute, only when schedule.toml exists (the flow drill's worlds have none: every tool moves there).
usage: scheduler.py [show]      the batch with its clocks, then the queue (changes nothing)
       scheduler.py tick [--dry]
Writes ops/scheduler/batch.json (the batch; keeper.py reads it) and ops/scheduler/log.tsv (ENTER, LEAVE, STEP_SLOW, LATE).
"""
import datetime
import importlib.util
import json
import os
import sys
import tomllib

KDIR = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(KDIR)
LAB = os.path.dirname(TL)
CFG = os.path.join(KDIR, "schedule.toml")
D = os.path.join(LAB, "ops", "scheduler")
BATCH = os.path.join(D, "batch.json")
LOG = os.path.join(D, "log.tsv")
FMT = "%Y-%m-%dT%H:%M:%SZ"
MEMBER_STEPS = ("builder", "tester")


def cfg():
    with open(CFG, "rb") as fh:
        c = tomllib.load(fh)
    return {"seats": int(c.get("seats", 5)), "first": list(c.get("first", [])),
            "block_grace_min": float(c.get("block_grace_min", 20)), "late_min": float(c.get("late_min", 60)),
            "step_slow_min": float(c.get("step_slow_min", 20))}


def on():
    return os.path.exists(CFG)


def keeper():
    spec = importlib.util.spec_from_file_location("keeper_for_scheduler", os.path.join(KDIR, "keeper.py"))
    k = importlib.util.module_from_spec(spec)
    saved = sys.argv
    sys.argv = ["k"]
    try:
        spec.loader.exec_module(k)
    finally:
        sys.argv = saved
    return k


def card_safe(k):
    """The crew's tick runs the guard with a Python that has no polars (8 Dec stopped
    the scheduler after it wrote cutoff's crew and before it woke tester5). The state is written first by keeper.save, so a
    card that cannot be written is left for the member's next save."""
    if getattr(k, "_card_safe", False):
        return
    w = k.write_card

    def wc(h, s):
        try:
            w(h, s)
        except ImportError:
            pass
    k.write_card, k._card_safe = wc, True


def ts(x):
    return datetime.datetime.strptime(x, FMT).replace(tzinfo=datetime.timezone.utc)


def mins(a, b):
    return (b - ts(a)).total_seconds() / 60


def read_batch():
    try:
        with open(BATCH, encoding="utf-8") as fh:
            b = json.load(fh)
        return b if isinstance(b.get("active"), dict) else {"active": {}}
    except (OSError, ValueError):
        return {"active": {}}


def write_batch(b, dry):
    if dry:
        return
    os.makedirs(D, exist_ok=True)
    tmp = BATCH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(b, fh, indent=1)
    os.replace(tmp, BATCH)


def log(now, event, tool, detail, dry):
    line = f"{now:%Y-%m-%dT%H:%M:%SZ}\t{event}\t{tool}\t{detail}"
    if dry:
        print("DRY " + line)
        return
    os.makedirs(D, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def tools(k):
    """Every tool the keeper opened, with what the scheduler needs to know about it."""
    out = {}
    d = os.path.join(TL, "tools")
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        h = os.path.join(d, n)
        if not os.path.exists(k.spath(h)):
            continue
        try:
            s = k.load(h)
            f = k.flow(s)
        except (OSError, ValueError):
            continue
        cur = k.current(s, f)
        b = str(s.get("blocked") or "")
        opened = min((v.get("opened") or "9") for v in s.get("steps", {}).values()) if s.get("steps") else "9"
        out[n] = {"h": h, "s": s, "cur": cur, "done": cur is None, "held": b.startswith(("HELD", "WAIT UNTIL ")),   # 19:03Z TESTLAB: a
                  "blocked": bool(b) and not b.startswith(("HELD", "WAIT UNTIL ")),                    # timed wait (k waituntil) holds no seat
                  "owner": bool(cur) and cur["who"] in ("owner", "door") and cur["id"] == "Y1",
                  "left": len(f["step"]) - s.get("pos", 0), "opened": opened,
                  "step_opened": ((s.get("steps", {}).get(cur["id"]) or {}).get("opened") if cur else None)}
    return out


def why_out(t, rec, now, c):
    """Why a tool in the batch leaves it now, or None when it stays."""
    if t is None:
        return "gone from testlab/tools"
    if t["done"]:
        return "finished"
    if t["held"]:
        return "HELD"
    if t["owner"]:
        return "waits for the owner's yes (Y1)"
    if t["blocked"] and rec.get("blocked_since") and mins(rec["blocked_since"], now) >= c["block_grace_min"]:
        return f"blocked {c['block_grace_min']:.0f}+ min (the lab owner's case stays open; it comes back first when answered)"
    return None


def order(names, ts_, c):
    first = c["first"]
    return sorted(names, key=lambda n: (first.index(n) if n in first else len(first), ts_[n]["left"], ts_[n]["opened"], n))


def tick(k=None, now=None, dry=False):
    """One minute of the scheduler. Returns {case key: text} for the tools over LATE_MIN in the batch (flow guard S13)."""
    if not on():
        return {}
    k = k or keeper()
    card_safe(k)
    now = now or datetime.datetime.now(datetime.timezone.utc)
    c = cfg()
    b = read_batch()
    act = b["active"]
    ts_ = tools(k)
    # 1. who leaves
    for n in list(act):
        t = ts_.get(n)
        rec = act[n]
        if t is not None and t["blocked"] and not rec.get("blocked_since"):
            rec["blocked_since"] = f"{now:%Y-%m-%dT%H:%M:%SZ}"
        elif t is not None and not t["blocked"]:
            rec["blocked_since"] = None
        why = why_out(t, rec, now, c)
        if why:
            log(now, "LEAVE", n, f"{why}; {mins(rec['entered'], now):.0f} min in the batch; step "
                f"{t['cur']['id'] if t and t['cur'] else '-'}", dry)
            b.setdefault("left", []).append({"tool": n, "entered": rec["entered"], "left": f"{now:%Y-%m-%dT%H:%M:%SZ}",
                                             "why": why, "minutes": round(mins(rec["entered"], now), 1)})
            b["left"] = b["left"][-200:]
            del act[n]
    # 2. who enters: a free seat, a tool that can move, a free builder and a free tester
    cand = [n for n, t in ts_.items() if n not in act and not (t["done"] or t["held"] or t["owner"] or t["blocked"])]
    entered = []
    for n in order(cand, ts_, c):
        if len(act) >= c["seats"]:
            break
        used_b = {r["builder"] for r in act.values()}
        used_t = {r["tester"] for r in act.values()}
        s = ts_[n]["s"]
        own_b, own_t = k.assignee(s, "builder"), k.assignee(s, "tester")
        bb = own_b if own_b in k.BUILDERS and own_b not in used_b else next((x for x in k.BUILDERS if x not in used_b), None)
        tt = own_t if own_t in k.TESTERS and own_t not in used_t else next((x for x in k.TESTERS if x not in used_t), None)
        if bb is None or tt is None:
            log(now, "NO_CREW", n, "no free builder or tester for a free seat", dry)
            break
        act[n] = {"entered": f"{now:%Y-%m-%dT%H:%M:%SZ}", "builder": bb, "tester": tt, "blocked_since": None,
                  "slow": [], "late": None}
        entered.append((n, bb, tt, own_b, own_t))
    b["seats"], b["updated"] = c["seats"], f"{now:%Y-%m-%dT%H:%M:%SZ}"
    write_batch(b, dry)                    # first the batch, so the keeper's notify below sees the tool in it
    for n, bb, tt, own_b, own_t in entered:
        t = ts_[n]
        log(now, "ENTER", n, f"builder {bb}{'' if bb == own_b else ' (was ' + own_b + ')'}, tester {tt}"
            f"{'' if tt == own_t else ' (was ' + own_t + ')'}; step {t['cur']['id']}; {t['left']} steps left", dry)
        if dry:
            continue
        s = k.load(t["h"])                  # fresh: a member may have written it since
        s["crew"] = {"builder": bb, "tester": tt}
        k.save(t["h"], s)
        cur = k.current(s)
        if cur and cur["who"] in MEMBER_STEPS:
            try:
                k.notify(t["h"], s, "scheduler")
            except Exception as e:          # one tool that cannot be told never stops the others; the guard's S2 tells again
                log(now, "WAKE_FAILED", n, repr(e)[:200], dry)
    # 3. the clocks
    cases = {}
    for n, rec in act.items():
        t = ts_.get(n)
        if t is None or t["cur"] is None:
            continue
        sid = t["cur"]["id"]
        since = max(rec["entered"], t["step_opened"] or rec["entered"])
        if mins(since, now) >= c["step_slow_min"] and sid not in rec.setdefault("slow", []):
            rec["slow"].append(sid)
            log(now, "STEP_SLOW", n, f"step {sid} open {mins(since, now):.0f} min (the {k.assignee(t['s'], t['cur']['who'])}'s)", dry)
        m = mins(rec["entered"], now)
        if m >= c["late_min"]:
            if not rec.get("late"):
                rec["late"] = f"{now:%Y-%m-%dT%H:%M:%SZ}"
                log(now, "LATE", n, f"{m:.0f} min in the batch, at step {sid}", dry)
            steps = ", ".join(f"{x} {mins(max(v['opened'], rec['entered']), ts(v['closed']) if v.get('closed') else now):.0f}"   # 8 Dec 2026 TESTLAB (labowner note 183538Z): since it entered, as STEP_SLOW
                              for x, v in t["s"].get("steps", {}).items() if v.get("opened") and (v.get("closed") or "9") >= rec["entered"])
            cases[f"{n}: over {c['late_min']:.0f} min in the batch"] = (
                f"Tool {n} entered the batch at {rec['entered']} and is not finished after {m:.0f} min (the target is "
                f"{c['late_min']:.0f}). It is at step {sid}, the {k.assignee(t['s'], t['cur']['who'])}'s. Minutes per step since it "
                f"entered: {steps}. Find what is slow (testlab/k times with KEEPER_HOME={t['h']}; ops/scheduler/log.tsv) and "
                f"fix the cause; a fault of the lab is the lab owner's to fix.")
    write_batch(b, dry)
    return cases


def show():
    if not on():
        print("The scheduler is off (no testlab/keeper/schedule.toml): every open tool moves.")
        return 0
    k = keeper()
    now = datetime.datetime.now(datetime.timezone.utc)
    c = cfg()
    b = read_batch()
    ts_ = tools(k)
    print(f"The batch: {len(b['active'])} of {c['seats']} seats (each tool has its own builder and tester; target "
          f"{c['late_min']:.0f} min a tool)")
    for n, rec in sorted(b["active"].items(), key=lambda x: x[1]["entered"]):
        t = ts_.get(n)
        cur = t["cur"] if t else None
        print(f"  {n:<24} {mins(rec['entered'], now):>5.0f} min  step {cur['id'] if cur else '-':<3} "
              f"({'the ' + k.assignee(t['s'], cur['who']) + chr(39) + 's' if cur else 'done'})  builder {rec['builder']}, "
              f"tester {rec['tester']}{'  BLOCKED' if t and t['blocked'] else ''}{'  LATE' if rec.get('late') else ''}")
    cand = [n for n, t in ts_.items() if n not in b["active"] and not t["done"]]
    print("The queue, in order:")
    for n in order(cand, ts_, c):
        t = ts_[n]
        state = ("HELD" if t["held"] else "waits for the owner's yes (Y1)" if t["owner"] else "blocked: the lab owner"
                 if t["blocked"] else "waits for a seat")
        print(f"  {n:<24} step {t['cur']['id'] if t['cur'] else '-':<3} {t['left']:>2} steps left  {state}")
    done = [x for x in b.get("left", []) if x["why"] == "finished"]
    if done:
        print("Finished in the batch: " + ", ".join(f"{x['tool']} {x['minutes']:.0f} min" for x in done[-10:]))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["tick"]:
        for key, text in tick(dry="--dry" in a).items():
            print(f"CASE {key}: {text}")
        sys.exit(0)
    sys.exit(show())
