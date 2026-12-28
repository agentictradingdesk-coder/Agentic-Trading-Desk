#!/usr/bin/env python3
"""A strategy's life on paper: in, up, down and out, one chained line per move, written only by this program.

usage: python3 tools/lifecycle.py step [--now YYYY-MM-DDTHH:MM:SSZ]     every strategy moved by the rule that holds now
       python3 tools/lifecycle.py due <strategy> [--now ...]           the conductor's job: one strategy moved by its rule
       python3 tools/lifecycle.py move <strategy> <to> --rule <R> --evidence <file> [--now ...]
                                                                       one move asked for by name: refused unless its rule holds
       python3 tools/lifecycle.py check                                the chain, and every move against the ladder
       python3 tools/lifecycle.py status                               each strategy's state, and the owner's queue
why: book chapter 60; SR 26-2 (use only
     after validation, outcomes watched, a model that stops performing adjusted or taken out); RTS 6 Art 5 and 8 (tested
     before deployment, caps set before); the SRE canary (a new version beside the current, on the same hours, one at a
     time); Part 6's stop line (tools/stop_rule.py: a line written from the promise before the trades it judges).
A strategy is a study whose PROPOSAL.md claims a kind. Its states: proposed, admitted, paper-small, paper-full,
live-candidate, retired. The ladder, every number from docs/CHARTER.toml [ladder]:
  R-propose  (none) -> proposed         a study sealed (the owner's or the charter's), its proposal claiming yes
  R-admit    proposed -> admitted       the forward referee's line for it in docs/FORWARD.md is a PASS
  R-fail     proposed -> retired        the forward referee's line for it is a FAIL (it judges a proposal once)
  R-start    admitted -> paper-small    room in the account, every active strategy counted at its stage's risk, within
                                        ops/LIMITS.toml (risk_pct times max_open): room for this one at risk_full_pct,
                                        so a strategy that earns its way up is never blocked (a canary: at
                                        risk_small_pct, since it goes up only in its strategy's place)
  R-up       paper-small -> paper-full  paper_small_months of paper trades in paper-small that make money, room in the
                                        account at risk_full_pct, and the stop line saved from them (the promise)
                                        before any paper-full trade; the line is set for a watch as long as the
                                        paper-full months (the promise's trades per month times paper_full_months)
  R-queue    paper-full -> live-candidate  paper_full_months in paper-full and the stop line not crossed: a line in
                                        ops/LIVE_QUEUE.tsv for the owner; nothing else changes (Part 8 goes no further)
  R-down     paper-full or live-candidate -> paper-small   the stop line crossed by the paper-full trades (a live
                                        candidate keeps its paper-full trades until the owner decides; crossing the
                                        line takes it off his queue)
  R-retire   paper-small -> retired     the stop line crossed again after a move down, or the paper-small months end
                                        without making money (after a move down too: then, money made and the line
                                        not crossed again, R-up may move it up once more, with a new line)
  R-finding  any -> retired             tools/findings.py retired the study's finding (a live candidate leaves the
                                        owner's queue with a line)
  R-replaced paper-full or paper-small -> retired   its canary went up by R-up (the canary takes its place)
A canary is a study whose PROPOSAL.md says "- canary of: <strategy>": it starts like any strategy, only while no other
canary of that strategy is active, and goes up only by the same R-up. A retired strategy comes back only as a new study.
Each line: utc, strategy, from, to, rule, evidence, evidence_sha16, prev_sha16, sha16 (the line's own fingerprint over
the rest and the line before). The paper desk's settled trades are read from work/<study>/paper/TRADES.csv (when,
stage, net_pct, worst_known_pct) or, without it, from tools/paper.py's paper/LEDGER.jsonl: only its certified part (the
lines up to its head, passing paper's own check; a ledger that fails it holds the strategy where it is), each trade given
the stage the ladder held at its entry hour and read only by a decision at or after the hour its settlement was written
('at'). The file read is a move's evidence. This program never writes them. It writes only ops/LIFECYCLE.tsv,
ops/LIVE_QUEUE.tsv and work/<study>/paper/LINE.json (the stop line, saved at R-up).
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
import re
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
COLS = ["utc", "strategy", "from", "to", "rule", "evidence", "evidence_sha16", "prev_sha16", "sha16"]
MOVES = {("-", "proposed"): "R-propose", ("proposed", "admitted"): "R-admit", ("proposed", "retired"): "R-fail",
         ("admitted", "paper-small"): "R-start",
         ("paper-small", "paper-full"): "R-up", ("paper-full", "live-candidate"): "R-queue",
         ("paper-full", "paper-small"): "R-down", ("live-candidate", "paper-small"): "R-down",
         ("paper-small", "retired"): "R-retire"}
ANY_TO_RETIRED = ("R-finding", "R-replaced")
ACTIVE = ("admitted", "paper-small", "paper-full")


class Refused(Exception):
    pass


def lab_of(lab=None):
    return os.path.abspath(lab or os.path.dirname(TOOLS))


def ladder(lab):
    with open(os.path.join(lab, "docs", "CHARTER.toml"), "rb") as fh:
        return tomllib.load(fh)["ladder"]


def limits(lab):
    with open(os.path.join(lab, "ops", "LIMITS.toml"), "rb") as fh:
        return tomllib.load(fh)


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def file_sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def ledger_path(lab):
    return os.path.join(lab, "ops", "LIFECYCLE.tsv")


def head_path(lab):
    """The ledger's head, kept beside it: the number of moves and the last line's fingerprint, rewritten with every move,
    so a last line removed (or the ledger cut short) shows (book chapter 60)."""
    return os.path.join(lab, "ops", "LIFECYCLE_HEAD.json")


def raw_lines(lab):
    """The ledger file's lines as written, line ends taken off."""
    p = ledger_path(lab)
    if not os.path.isfile(p):
        return []
    with open(p, newline="") as fh:
        return [ln[:-1] if ln.endswith("\n") else ln for ln in fh]


def cells(lab):
    """The ledger's rows as their fields, every field kept: every line after the first, the header (check refuses a first
    line that is not the exact header, and any later line of other than nine fields, a header-like one too: review C
    round 2, finding 10)."""
    return [ln.split("\t") for ln in raw_lines(lab)[1:] if ln.strip()]


def lines(lab):
    return [dict(zip(COLS, c)) for c in cells(lab)]


def states(lab):
    out = {}
    for r in lines(lab):
        out[r["strategy"]] = r["to"]
    return out


def since(lab, strategy, state):
    t = None
    for r in lines(lab):
        if r["strategy"] == strategy and r["to"] == state:
            t = r["utc"]
    return dt.datetime.strptime(t, "%Y-%m-%dT%H:%M:%SZ") if t else None


def count_moves(lab, strategy, rule):
    return sum(1 for r in lines(lab) if r["strategy"] == strategy and r["rule"] == rule)


def proposal(lab, study):
    p = os.path.join(lab, "work", study, "PROPOSAL.md")
    if not os.path.isfile(p):
        return {}
    return dict(re.findall(r"(?m)^- (claim|kind|try|tries|canary of): (.+?)\s*$", open(p).read()))


def forward_newest(lab, study, now=None):
    """The newest forward verdict on the study written at or before now (a line from after the decision is not read)."""
    p = os.path.join(lab, "docs", "FORWARD.md")
    if not os.path.isfile(p):
        return None
    got = []
    for ln in open(p):
        m = re.match(rf"^\| ([0-9-]+ [0-9:]+) \| {re.escape(study)} \|", ln)
        if m and (now is None or dt.datetime.strptime(m.group(1)[:16], "%Y-%m-%d %H:%M") <= now):
            got.append(ln)
    return got[-1].rstrip().rstrip("|").rsplit("|", 1)[-1].strip() if got else None


def stage_at(lab, study, when):
    """The strategy's state at a moment, from the ledger."""
    st = None
    for r in lines(lab):
        if r["strategy"] == study and dt.datetime.strptime(r["utc"], "%Y-%m-%dT%H:%M:%SZ") <= when:
            st = r["to"]
    return "paper-full" if st == "live-candidate" else st


def paper_file(lab, study):
    """The file the strategy's settled paper trades are read from, and so the evidence of a move judged on them:
    work/<study>/paper/TRADES.csv where the paper desk writes one, else tools/paper.py's paper/LEDGER.jsonl."""
    p = os.path.join(lab, "work", study, "paper", "TRADES.csv")
    return p if os.path.isfile(p) else os.path.join(lab, "work", study, "paper", "LEDGER.jsonl")


def paper_rows(lab, study):
    """The strategy's settled paper trades: work/<study>/paper/TRADES.csv (when, stage, net_pct, worst_known_pct) where
    the paper desk writes one, else the settle lines of the certified part of tools/paper.py's paper/LEDGER.jsonl (the
    lines up to its head, which pass paper's own check: a line past the head was written by a step that stopped partway),
    each given the stage the ladder held at its entry hour and 'at', the hour its settlement was written. None when the
    ledger cannot be certified (no head, a head it does not reach, a failed check): the ladder then waits (review C,
    findings 12 and 13)."""
    p = os.path.join(lab, "work", study, "paper", "TRADES.csv")
    if os.path.isfile(p):
        with open(p, newline="") as fh:
            return list(csv.DictReader(fh))
    import paper
    sd = os.path.join(lab, "work", study)
    if not os.path.isfile(paper.ledger_path(sd)):
        return []
    led, head = paper.read_ledger(sd), paper._head(paper.head_path(sd))
    n = head.get("n") if isinstance(head, dict) else None
    if not isinstance(n, int) or not 0 <= n <= len(led) or (n and led[n - 1].get("sha") != head.get("sha")):
        return None
    snap = led[:n]
    if paper.problems(sd, snap)[1]:       # whatever the row count: a zero-row head beside a ledger with lines is a head
        return None                       # disagreement, and the ladder waits (review C round 2, finding 8)
    out = []
    for r in snap:
        if r.get("type") == "settle":
            w = dt.datetime.fromisoformat(r["when"].replace("Z", ""))
            out.append({"when": r["when"], "at": r["at"], "stage": stage_at(lab, study, w), "net_pct": r["net_pct"],
                        "worst_known_pct": r["worst_known_pct"]})
    return out


def trades(lab, study, stage, t0, t1):
    """[(when, result in risk units, net_pct)] of the strategy's paper trades in that stage, entered t0 <= when < t1 and,
    for a ledger line, settled at or before t1 (the decision's time): a result written after the decision is not read."""
    out = []
    for r in paper_rows(lab, study) or []:
        w = dt.datetime.fromisoformat(r["when"].replace("Z", ""))
        if r.get("at") and dt.datetime.fromisoformat(r["at"].replace("Z", "")) > t1:
            continue
        if r["stage"] == stage and t0 <= w < t1 and float(r["worst_known_pct"]) > 0:
            out.append((r["when"], float(r["net_pct"]) / float(r["worst_known_pct"]), float(r["net_pct"])))
    return sorted(out)


def months_after(t0, n):
    """The same day n months on; a day the month lacks becomes its last day (31 July + 2 months = 30 September)."""
    import calendar
    y, m = t0.year, t0.month + n
    y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return t0.replace(year=y, month=m, day=min(t0.day, calendar.monthrange(y, m)[1]))


def risk_of(state, ld):
    """The paper risk a strategy in this state holds (a live candidate keeps trading at paper-full)."""
    return {"paper-small": ld["risk_small_pct"], "paper-full": ld["risk_full_pct"], "live-candidate": ld["risk_full_pct"]}.get(state, 0.0)


def cap_of(lab):
    """The most paper risk the account may hold at once: ops/LIMITS.toml's risk per position times positions open."""
    lim = limits(lab)
    return float(lim["position"]["risk_pct"]) * int(lim["position"]["max_open"])


def room(lab, strategy, at):
    """Is there room for this strategy at the risk 'at', every other active strategy counted at once?"""
    ld, cap = ladder(lab), cap_of(lab)
    used = sum(risk_of(s, ld) for k, s in states(lab).items() if k != strategy)
    return used + at <= cap + 1e-9, used, cap


def judge(lab, strategy, now):
    """(to, rule, evidence path, why) the ladder asks for now, or None. Everything is read from files."""
    ld = ladder(lab)
    st = states(lab).get(strategy, "-")
    study = strategy
    prop = proposal(lab, study)
    fd = os.path.join(lab, "docs", "FINDINGS.md")
    if st not in ("-", "retired") and os.path.isfile(fd):          # a live candidate too (review C, finding 15)
        for ln in open(fd):
            c = [x.strip() for x in ln.strip().strip("|").split("|")]
            if len(c) >= 6 and c[2] == study and c[5] == "retired":
                return "retired", "R-finding", fd, "its finding was retired"
    if st == "-":
        seal = os.path.join(lab, "work", study, "SEAL.json")
        if prop.get("claim") == "yes" and os.path.isfile(seal):
            return "proposed", "R-propose", os.path.join(lab, "work", study, "PROPOSAL.md"), "a sealed study claims a kind"
        return None
    if st == "proposed":
        v = forward_newest(lab, study, now)
        if v == "FAIL":
            return "retired", "R-fail", os.path.join(lab, "docs", "FORWARD.md"), "the forward referee failed it"
        return ("admitted", "R-admit", os.path.join(lab, "docs", "FORWARD.md"), "the forward referee passed it") if v == "PASS" else None
    if st == "admitted":
        canary = prop.get("canary of")
        if canary and any(s in ACTIVE for k, s in states(lab).items() if k != strategy and proposal(lab, k).get("canary of") == canary):
            return None
        ok, used, cap = room(lab, strategy, ld["risk_small_pct"] if canary else ld["risk_full_pct"])
        return ("paper-small", "R-start", ledger_path(lab), f"paper risk {used + ld['risk_small_pct']:.2f}% of {cap:.2f}%"
                + ("" if canary else f", room kept for {ld['risk_full_pct']:.2f}%")) if ok else None
    if paper_rows(lab, study) is None:     # a paper ledger that cannot be certified: no move judged on it, until it can
        return None
    ev = paper_file(lab, study)
    t_in = since(lab, strategy, st)
    if st == "paper-small":
        downs = count_moves(lab, strategy, "R-down")
        if downs:          # back in paper-small after a move down: the saved line still judges it
            line = json.load(open(os.path.join(lab, "work", study, "paper", "LINE.json")))
            hit = watch(trades(lab, study, "paper-small", t_in, now), line)
            if hit:
                return "retired", "R-retire", ev, f"the stop line crossed again at {hit}"
        ready, tr = up_ready(lab, study, now)
        if ready is None:
            return None
        if not ready:
            return "retired", "R-retire", ev, \
                f"{ld['paper_small_months']} paper months without making money ({sum(n for _, _, n in tr):+.2f}% over {len(tr)} trades)"
        ok, used, cap = room(lab, strategy, ld["risk_full_pct"])
        if not ok:        # it keeps trading in paper-small until there is room
            return None
        return "paper-full", "R-up", ev, f"{len(tr)} trades, {sum(n for _, _, n in tr):+.2f}%"
    if st in ("paper-full", "live-candidate"):
        t_full = since(lab, strategy, "paper-full")
        line = json.load(open(os.path.join(lab, "work", study, "paper", "LINE.json")))
        hit = watch(trades(lab, study, "paper-full", t_full, now), line)
        if hit:
            return "paper-small", "R-down", ev, f"the stop line crossed at {hit}"
        if st == "paper-full" and now >= months_after(t_in, ld["paper_full_months"]):
            return "live-candidate", "R-queue", ev, "the paper-full months passed, the line never crossed"
    return None


def up_ready(lab, s, now):
    """(None, []) before paper_small_months in paper-small; else (True if its paper-small trades make money, trades)."""
    ld = ladder(lab)
    t_in = since(lab, s, "paper-small")
    if states(lab).get(s) != "paper-small" or t_in is None or now < months_after(t_in, ld["paper_small_months"]):
        return None, []
    tr = trades(lab, s, "paper-small", t_in, now)
    return bool(tr) and sum(n for _, _, n in tr) > 0, tr


def going_up(lab, canary, now):
    """A canary whose R-up holds now but for the room its strategy holds (first time in paper-small, months done, money made)."""
    return count_moves(lab, canary, "R-down") == 0 and up_ready(lab, canary, now)[0] is True


def watch(tr, line):
    import stop_rule
    hit = stop_rule.watch([(w, r) for w, r, _ in tr], line["h"], line["k"])
    return tr[hit[0]][0] if hit else None


def save_line(lab, study, t_in, now):
    import stop_rule
    ld = ladder(lab)
    tr = trades(lab, study, "paper-small", t_in, now)
    horizon = max(1, round(len(tr) * ld["paper_full_months"] / ld["paper_small_months"]))     # the watch: the paper-full months, at the promise's pace
    h, k = stop_rule.line([(w, r) for w, r, _ in tr], false=ld["stop_false"], horizon=horizon, paths=ld.get("stop_paths", 1000))
    p = os.path.join(lab, "work", study, "paper", "LINE.json")
    with open(p, "w") as fh:
        json.dump({"h": h, "k": k, "promise_trades": len(tr), "horizon_trades": horizon, "promise_last": tr[-1][0], "written": stamp(now)}, fh, indent=1)
        fh.write("\n")


def write_line(lab, now, strategy, frm, to, rule, evidence):
    p = ledger_path(lab)
    old = lines(lab)
    prev = old[-1]["sha16"] if old else "-"
    ev = os.path.relpath(evidence, lab)
    body = [stamp(now), strategy, frm, to, rule, ev, file_sha(evidence), prev]
    new = not os.path.isfile(p) or os.path.getsize(p) == 0
    with open(p, "a") as fh:
        if new:
            fh.write("\t".join(COLS) + "\n")
        fh.write("\t".join(body + [sha("\t".join(body))]) + "\n")
    rows = lines(lab)
    with open(head_path(lab), "w") as fh:
        json.dump({"moves": len(rows), "last_sha16": rows[-1]["sha16"]}, fh)


def move(lab, strategy, to, rule, evidence, now):
    """One move asked for by name: refused unless the ladder allows it from the current state and its rule holds now."""
    lab = lab_of(lab)
    frm = states(lab).get(strategy, "-")
    if frm == "retired":
        raise Refused(f"{strategy} is retired: a retired strategy comes back only as a new study")
    allowed = MOVES.get((frm, to)) == rule or (to == "retired" and rule in ANY_TO_RETIRED and frm not in ("-", "retired"))
    if not allowed:
        raise Refused(f"{strategy}: {frm} -> {to} by {rule} is not a move of the ladder")
    if not evidence or not os.path.isfile(evidence):
        raise Refused(f"{strategy}: no evidence file for {rule} ({evidence})")
    if rule == "R-replaced":
        want = None
        for k, s in states(lab).items():
            if proposal(lab, k).get("canary of") == strategy and going_up(lab, k, now):
                want = k
        if not want:
            raise Refused(f"{strategy}: no canary of it is going up by R-up now")
    else:
        j = judge(lab, strategy, now)
        if not j or (j[0], j[1]) != (to, rule):
            raise Refused(f"{strategy}: the rule {rule} does not hold now (the ladder says: {j[1] + ' -> ' + j[0] if j else 'no move'})")
        if os.path.realpath(evidence) != os.path.realpath(j[2]):
            raise Refused(f"{strategy}: {rule}'s evidence is {os.path.relpath(j[2], lab)}, not {evidence}")
    if rule == "R-up":
        save_line(lab, strategy, since(lab, strategy, "paper-small"), now)
    write_line(lab, now, strategy, frm, to, rule, evidence)
    if rule == "R-queue" or frm == "live-candidate":          # a live candidate leaving by any rule leaves the owner's queue
        q = os.path.join(lab, "ops", "LIVE_QUEUE.tsv")
        new = not os.path.isfile(q)
        off = {"R-down": "its paper-full trades crossed the stop line", "R-finding": "its finding was retired",
               "R-replaced": "its canary took its place"}
        with open(q, "a") as fh:
            if new:
                fh.write("utc\tstrategy\twhat\n")
            fh.write(f"{stamp(now)}\t{strategy}\t" + ("a live candidate for the owner: nothing changes until he decides\n" if rule == "R-queue"
                     else f"off the queue: {off.get(rule, rule)}\n"))
    return frm, to


def strategies(lab):
    out = set(states(lab))
    for p in glob.glob(os.path.join(lab, "work", "*", "PROPOSAL.md")):
        name = p.split(os.sep)[-2]
        if not name.startswith("_"):
            out.add(name)
    return sorted(out)


def due(lab, s, now):
    """One strategy moved by the rule that holds now (at most one move); a canary going up retires its strategy first,
    so its risk is free."""
    lab = lab_of(lab)
    done = []
    canary = proposal(lab, s).get("canary of")
    if canary and states(lab).get(canary) in ("paper-small", "paper-full", "live-candidate") and going_up(lab, s, now):
        move(lab, canary, "retired", "R-replaced", ledger_path(lab), now)
        done.append((canary, "retired", "R-replaced", f"its canary {s} goes up"))
    j = judge(lab, s, now)
    if j:
        to, rule, ev, why = j
        move(lab, s, to, rule, ev, now)
        done.append((s, to, rule, why))
    return done


def moves_due(lab, now):
    """The strategies a rule moves now (the conductor's work list), a canary going up in its strategy's place included."""
    lab = lab_of(lab)
    out = []
    for s in strategies(lab):
        c = proposal(lab, s).get("canary of")
        if judge(lab, s, now) or (c and states(lab).get(c) in ("paper-small", "paper-full", "live-candidate") and going_up(lab, s, now)):
            out.append(s)
    return out


def step(lab, now):
    """Every strategy moved by the rule that holds now, at most one move each."""
    lab = lab_of(lab)
    done = []
    for s in strategies(lab):
        done += due(lab, s, now)
    return done


def check(lab):
    """Every way the ledger fails: a broken chain, a move the ladder does not allow, a move from a state it was not in."""
    lab = lab_of(lab)
    fails, prev, cur = [], "-", {}
    raw = raw_lines(lab)
    if raw and raw[0] != "\t".join(COLS):   # the exact header, once, as the first line (review C round 2, finding 10)
        fails.append(f"line 1: not the ledger's header ({', '.join(COLS)}): a header changed by hand")
    for i, ln in enumerate(raw[1:], 2):
        row = ln.split("\t")              # every line after the header, whatever it begins with
        if len(row) != len(COLS):         # a field added or removed: zip would hide it (review C, finding 16)
            fails.append(f"line {i}: {len(row)} fields, not the ledger's {len(COLS)} (a line changed by hand)")
        r = dict(zip(COLS, row + [""] * (len(COLS) - len(row))))
        body = [r[c] for c in COLS[:-1]]
        if r["prev_sha16"] != prev or sha("\t".join(body)) != r["sha16"]:
            fails.append(f"line {i}: the chain is broken (a line edited, removed or added out of turn)")
        prev = r["sha16"]
        frm = cur.get(r["strategy"], "-")
        if r["from"] != frm:
            fails.append(f"line {i}: {r['strategy']} moves from {r['from']} but was {frm}")
        ok = MOVES.get((r["from"], r["to"])) == r["rule"] or (r["to"] == "retired" and r["rule"] in ANY_TO_RETIRED and r["from"] not in ("-", "retired"))
        if not ok:
            fails.append(f"line {i}: {r['from']} -> {r['to']} by {r['rule']} is not a move of the ladder")
        cur[r["strategy"]] = r["to"]
    rows = lines(lab)
    hp = head_path(lab)
    if rows and not os.path.isfile(hp):
        fails.append("the ledger has no head (ops/LIFECYCLE_HEAD.json): its end cannot be checked")
    elif os.path.isfile(hp):
        try:
            h = json.load(open(hp))
        except (OSError, ValueError):
            h = {}
        if h.get("moves") != len(rows) or h.get("last_sha16") != (rows[-1].get("sha16") if rows else None):
            fails.append(f"the ledger's end differs from its head: {len(rows)} moves, the head says {h.get('moves')} (a last line removed or added)")
    return fails


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("step", "due", "move", "check", "status"):
        sys.exit(__doc__)
    lab = lab_of(a[a.index("--lab") + 1]) if "--lab" in a else lab_of()
    now = dt.datetime.strptime(a[a.index("--now") + 1], "%Y-%m-%dT%H:%M:%SZ") if "--now" in a else dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    if a[0] in ("step", "due"):
        for s, to, rule, why in (step(lab, now) if a[0] == "step" else due(lab, a[1], now)):
            print(f"{s}: {to} ({rule}: {why})")
        return
    if a[0] == "move":
        if len(a) < 3 or "--rule" not in a or "--evidence" not in a:
            sys.exit(__doc__)
        try:
            frm, to = move(lab, a[1], a[2], a[a.index("--rule") + 1], os.path.abspath(a[a.index("--evidence") + 1]), now)
        except Refused as e:
            sys.exit(f"REFUSED: {e}")
        print(f"{a[1]}: {frm} -> {to}")
        return
    if a[0] == "check":
        f = check(lab)
        print("\n".join(f) if f else f"PASS  {len(lines(lab))} moves; the chain holds; every move is a move of the ladder")
        sys.exit(1 if f else 0)
    now_there = sorted(states(lab).items())
    print("\n".join(f"{s:30s} {st}" for s, st in now_there) or "no strategy yet")
    q = os.path.join(lab, "ops", "LIVE_QUEUE.tsv")
    if os.path.isfile(q):
        print("\nthe owner's queue:\n" + open(q).read())


if __name__ == "__main__":
    main()
