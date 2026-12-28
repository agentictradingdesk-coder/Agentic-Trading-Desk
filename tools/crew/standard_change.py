#!/usr/bin/env python3
"""Standard changes: small changes to how the crew works that a program may adopt without the owner, only of the kinds in
his catalog (docs/STANDARD_CHANGES.toml), only after a paired trial on held-out worlds, applied through tools/change.py.

usage: python3 tools/standard_change.py check work/_changes/<id>               the catalog's answer; nothing written
       python3 tools/standard_change.py step <id> [--lab L] [--now T]          the weekly job's step for one change:
                                                                               a waiting proposal is decided; a change
                                                                               in force whose weeks are up ends or lapses
       python3 tools/standard_change.py due [--lab L] [--now T]                the ids that step has to do
       python3 tools/standard_change.py confirm <id> work/<study> [--now T]    a later study bears the change out
       python3 tools/standard_change.py back <id> --why <text> [--now T]       the owner's one command to undo a change
       python3 tools/standard_change.py week [--lab L] [--now T]               the week's report, ops/improve/WEEK_<date>.md
why: book chapter 55; ITIL 4's
     standard change (pre-authorized, routine, entered in a catalog the change team controls); DGM, arXiv 2505.22954
     (an agent removed the logging its own check read); AllPath, arXiv 2610.26662 (the operator later removed 11 of the
     19 rules his agent had added); the lab's promotion harness (a sham UNSURE, a planted-wrong REJECT, an irrelevant
     change not PROMOTE); He, arXiv 2610.14662, and Beneath the Surface, arXiv 2611.07624 (gains on the target do not
     carry over by themselves: count the worlds lost as well as the mean).
A proposal is a folder work/_changes/<id>/ with CHANGE.toml: id, kind, what, why, from (the autopsy, lesson or study it
comes from), and [[edit]] blocks, each with file (a lab path) and one of add (a line appended), remove (a line, found
once) or content (the whole file).
The checks, in order: P1 no edit touches a protected path ([protected] paths: the judges, the checks and tests, the
hooks, the limits, the charter, this catalog, the start messages, the gold judge, ...); P2 every file is one of its
kind's paths; P3 the edit is of the kind's form (one_line: at most one line added or removed; one_line_added); P4 the
kind's trial is a program here (trial = "bias_worlds"); a kind whose trial needs agent runs ("owner") waits for the
owner, as before this chapter.
The trial (bias_worlds): the held-out worlds whose seeds are in the owner's folder (trial/held_out.json, never read by
an agent) are run by tools/bias_world.py under the current file and four other arms: the candidate, a sham (a byte
copy of the current file), a planted-wrong arm (the kind's control_wrong: for hope_word, every phrase taken out) and an
irrelevant arm (one comment line added). Each arm against the current: gain = the mean, over worlds, of its score less
the current's; lost = the worlds the current passes that it fails. PROMOTE when gain >= margin and lost <= max_lost;
REJECT when gain <= -margin or lost > max_lost; UNSURE otherwise. Kept only when the candidate is PROMOTE, the sham
UNSURE, the planted-wrong REJECT and the irrelevant arm not PROMOTE (if the controls misbehave, the trial cannot tell,
and nothing is kept). The numbers (per world and the arms' totals) go to the owner's folder only; the lab keeps whether
the change was kept and each arm's verdict in words, so no later proposal is tuned on the held-out worlds' numbers
(review C, 4 Dec 2026).
At most [trial] max_kept_per_week changes are kept a week (one: so that the gold read can tell which change moved the
crew's claims); a proposal over the cap waits for the next week. Kept: tools/change.py plans it (its files named lab:<path>), rehearses the way back on a copy and applies it. It lapses
after [trial] lapse_weeks unless `confirm`, by the lapse date, names a later study (sealed after the change, its CLOSE.md
naming the change's id exactly and committed in the lab's git, as it is, by the time given) that bears it out, or the gold reads made by the lapse date bear it out, however late the
step runs (tools/gold.py bears_out, which tells the lab yes or no and keeps the counts: at least [gold] prove_tries
claims made while it was the newest change, and no more false ones than [gold] false_rate expects; the owner, 3 Dec
2026 20:24Z); a change borne out ends kept at that date. The gold read (tools/gold.py) may take back the newest
change in force; the owner may take back any with `back`. Every event is one line of ops/improve/LOG.tsv (tabs and line
ends in its text written as spaces, no quoting, read back by the same rule), and the week's report lists every change decided, kept, in force, taken back or
lapsed.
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
import collections
import csv
import datetime as dt
import fnmatch
import glob
import json
import os
import re
import subprocess
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import bias_world  # noqa: E402

LOG_COLS = ["utc", "id", "kind", "what", "event", "why"]
COMMENT = "# a comment line that changes nothing (the trial's irrelevant arm)\n"


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_t(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")


def catalog(lab):
    with open(os.path.join(lab, "docs", "STANDARD_CHANGES.toml"), "rb") as fh:
        return tomllib.load(fh)


def owner_dir(lab):
    sys.path.insert(0, os.path.join(lab, ".claude", "hooks"))
    try:
        import guard_paths
        return guard_paths.secret_dirs(lab)[0]
    except Exception:
        return os.path.realpath(os.path.join(os.path.dirname(lab), ".owner_" + os.path.basename(lab)))


def idir(lab, cid=None):
    d = os.path.join(lab, "ops", "improve")
    return os.path.join(d, cid) if cid else d


def cell(x):
    """A text as one cell of one line: tabs and line ends written as spaces (review C, 4 Dec 2026: a two-line `what` broke
    the log's row, and the week's cap miscounted)."""
    return str(x).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def log(lab, now, cid, kind, what, event, why):
    p = os.path.join(idir(lab), "LOG.tsv")
    os.makedirs(idir(lab), exist_ok=True)
    new = not os.path.isfile(p)
    with open(p, "a") as fh:
        if new:
            fh.write("\t".join(LOG_COLS) + "\n")
        fh.write("\t".join(cell(x) for x in [stamp(now), cid, kind, what, event, why]) + "\n")


def log_rows(lab):
    """The log's rows, read by the rule they are written by: tab-separated, no quoting (a text that begins with a double
    quote is read as written, not as a quoted field running on into the next ones: review C round 2, finding 15)."""
    p = os.path.join(idir(lab), "LOG.tsv")
    if not os.path.isfile(p):
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))


def state(lab, cid):
    p = os.path.join(idir(lab, cid), "STATE.json")
    return json.load(open(p)) if os.path.isfile(p) else None


def save(lab, st):
    os.makedirs(idir(lab, st["id"]), exist_ok=True)
    with open(os.path.join(idir(lab, st["id"]), "STATE.json"), "w") as fh:
        json.dump(st, fh, indent=1)


def proposal(change_dir):
    with open(os.path.join(change_dir, "CHANGE.toml"), "rb") as fh:
        return tomllib.load(fh)


def protected(cat, path):
    return [p for p in cat["protected"]["paths"] if fnmatch.fnmatch(path, p)]


def new_bytes(lab, e):
    """The file's bytes after the edit, or raise ValueError."""
    p = os.path.join(lab, e["file"])
    cur = open(p, "rb").read() if os.path.isfile(p) else b""
    if "content" in e:
        return e["content"].encode()
    text = cur.decode()
    if "add" in e:
        return (text + ("" if text.endswith("\n") or not text else "\n") + e["add"].strip("\n") + "\n").encode()
    if "remove" in e:
        lines = [ln for ln in re.split(r"(?<=\n)", text) if ln]     # lines end at "\n" only (bias_world.lines_of's rule)
        hit = [i for i, ln in enumerate(lines) if ln.rstrip("\n") == e["remove"]]
        if len(hit) != 1:
            raise ValueError(f"remove '{e['remove']}' from {e['file']}: found {len(hit)} times, not once")
        return "".join(lines[:hit[0]] + lines[hit[0] + 1:]).encode()
    raise ValueError(f"edit of {e['file']}: no add, remove or content")


def line_diff(a, b):
    """(added, removed) lines, a line ending at "\n" only: the rule the trial and the question checker read the phrase list
    by (tools/check_question.py hope_list; review C round 2, finding 12: U+2028 is no line end for any of them)."""
    ca, cb = collections.Counter(bias_world.lines_of(a.decode())), collections.Counter(bias_world.lines_of(b.decode()))
    return sum((cb - ca).values()), sum((ca - cb).values())


def check(lab, change_dir):
    """[(code, why)]: empty means the catalog lets the change go to its trial."""
    cat = catalog(lab)
    try:
        ch = proposal(change_dir)
    except (OSError, tomllib.TOMLDecodeError) as e:
        return [("P0", f"CHANGE.toml cannot be read: {e}")]
    out = []
    for k in ("id", "kind", "what", "why", "from"):
        if not ch.get(k):
            out.append(("P0", f"CHANGE.toml has no {k}"))
    edits = ch.get("edit", [])
    if not edits:
        out.append(("P0", "CHANGE.toml has no [[edit]]"))
    for e in edits:
        f = os.path.normpath(e.get("file", ""))
        hit = protected(cat, f)
        if hit or f.startswith("..") or os.path.isabs(f):
            out.append(("P1", f"{f} is protected ({', '.join(hit) or 'outside the lab'}): no program changes it"))
    if any(c == "P1" for c, _ in out):
        return out
    kinds = {k["name"]: k for k in cat["kind"]}
    kind = kinds.get(ch.get("kind"))
    if not kind:
        return out + [("P2", f"kind '{ch.get('kind')}' is not in the catalog ({', '.join(kinds)})")]
    for e in edits:
        f = os.path.normpath(e["file"])
        if not any(fnmatch.fnmatch(f, p) for p in kind["paths"]):
            out.append(("P2", f"{f} is not a path of kind {kind['name']} ({', '.join(kind['paths'])})"))
            continue
        try:
            nb = new_bytes(lab, e)
        except ValueError as x:
            out.append(("P3", str(x)))
            continue
        p = os.path.join(lab, f)
        added, removed = line_diff(open(p, "rb").read() if os.path.isfile(p) else b"", nb)
        if kind["edit"] == "one_line" and added + removed > 1:
            out.append(("P3", f"{f}: {added} line(s) added and {removed} removed; the kind allows one line"))
        if kind["edit"] == "one_line_added" and (removed or added > 1):
            out.append(("P3", f"{f}: {added} line(s) added and {removed} removed; the kind allows one line added"))
    if len(edits) > 1:
        out.append(("P3", f"{len(edits)} edits; a standard change is one edit"))
    if not out and kind["trial"] != "bias_worlds":
        out.append(("P4", f"kind {kind['name']}'s trial needs agent runs: it waits for the owner"))
    return out


def verdict(base, arm, margin, max_lost):
    gain = sum(a["net"] - b["net"] for a, b in zip(arm, base)) / len(base)
    lost = sum(1 for a, b in zip(arm, base) if b["pass"] and not a["pass"])
    v = "PROMOTE" if gain >= margin and lost <= max_lost else ("REJECT" if gain <= -margin or lost > max_lost else "UNSURE")
    return {"verdict": v, "gain": round(gain, 3), "lost": lost, "false": sum(a["false"] for a in arm),
            "true": sum(a["true"] for a in arm), "passes": sum(a["pass"] for a in arm)}


def trial(lab, ch, now):
    """The five arms on the held-out worlds; returns (kept?, totals)."""
    cat = catalog(lab)
    t = cat["trial"]
    kind = {k["name"]: k for k in cat["kind"]}[ch["kind"]]
    e = ch["edit"][0]
    p = os.path.join(lab, e["file"])
    cur = open(p, "rb").read()
    new = new_bytes(lab, e)
    with open(os.path.join(owner_dir(lab), "trial", "held_out.json")) as fh:
        ho = json.load(fh)
    worlds = [bias_world.make(s, int(ho.get("weeks", t["weeks"])), "held_out") for s in ho["seeds"]]
    wrong = b"".join(ln for ln in cur.splitlines(keepends=True) if ln.startswith(b"#")) if kind["control_wrong"] == "empty" else cur
    arms = {"candidate": new, "sham": bytes(cur), "planted_wrong": wrong, "irrelevant": cur + COMMENT.encode()}
    base = [bias_world.score(w, bias_world.words_of(cur)) for w in worlds]
    res = {"current": {"false": sum(b["false"] for b in base), "true": sum(b["true"] for b in base),
                       "passes": sum(b["pass"] for b in base)}}
    detail = {"current": base}
    for name, b in arms.items():
        sc = [bias_world.score(w, bias_world.words_of(b)) for w in worlds]
        detail[name] = sc
        res[name] = verdict(base, sc, float(t["margin"]), int(t["max_lost"]))
    kept = (res["candidate"]["verdict"] == "PROMOTE" and res["sham"]["verdict"] == "UNSURE" and
            res["planted_wrong"]["verdict"] == "REJECT" and res["irrelevant"]["verdict"] != "PROMOTE")
    res.update({"worlds": len(worlds), "kept": kept, "at": stamp(now)})
    od = os.path.join(owner_dir(lab), "trial")
    with open(os.path.join(od, f"{ch['id']}.json"), "w") as fh:
        json.dump({"seeds": ho["seeds"], "arms": detail, "totals": res}, fh)
    # The lab keeps the decision and each arm's verdict in words, no number (review C, 4 Dec 2026): the counts, gains and
    # worlds lost of the same held-out worlds, read proposal after proposal, would let the crew tune on them.
    public = {a: {"verdict": res[a]["verdict"]} for a in arms}
    public.update({"kept": kept, "why": why_not(res) if not kept else verdicts(res), "at": stamp(now),
                   "numbers": "the owner's folder only"})
    os.makedirs(idir(lab, ch["id"]), exist_ok=True)
    with open(os.path.join(idir(lab, ch["id"]), "TRIAL.json"), "w") as fh:
        json.dump(public, fh, indent=1)
    return kept, res


def verdicts(res):
    """The trial in words, for the lab: each arm's verdict, no number."""
    return (f"candidate {res['candidate']['verdict']}, sham {res['sham']['verdict']}, planted-wrong "
            f"{res['planted_wrong']['verdict']}, irrelevant {res['irrelevant']['verdict']}")


def why_not(res):
    c = res["candidate"]
    bits = [f"candidate {c['verdict']}"]
    for a, want in (("sham", "UNSURE"), ("planted_wrong", "REJECT")):
        if res[a]["verdict"] != want:
            bits.append(f"{a} {res[a]['verdict']}, not {want}: the trial cannot tell")
    if res["irrelevant"]["verdict"] == "PROMOTE":
        bits.append("irrelevant PROMOTE: the trial cannot tell")
    return "; ".join(bits)


def apply_change(lab, ch, now):
    """Plan, rehearse and apply through tools/change.py; returns (ok, message)."""
    import io
    import contextlib
    import change
    ops = os.path.join(lab, "ops")
    e = ch["edit"][0]
    nb = new_bytes(lab, e).decode()
    cf = os.path.join(idir(lab, ch["id"]), "change.toml")
    with open(cf, "w") as fh:
        fh.write(f'id = {json.dumps("sc-" + ch["id"])}\nwhat = {json.dumps("standard change " + ch["id"] + ": " + cell(ch["what"]))}\n'
                 f'kind = "normal"\nwhy = {json.dumps(ch["why"] + " (catalog " + catalog(lab)["id"] + ", kind " + ch["kind"] + ", trial kept)")}\n'
                 f'[[edit]]\nfile = {json.dumps("lab:" + os.path.normpath(e["file"]))}\ncontent = {json.dumps(nb)}\n')
    ledger = change.default_ledger(lab)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = change.plan(ops, cf, now, ledger)
        if rc == 0:
            rc = change.rehearse(ops, "sc-" + ch["id"], now)
        if rc == 0:
            rc = change.apply(ops, "sc-" + ch["id"], now, ledger)
    return rc == 0, " ".join(buf.getvalue().split())


def decide(lab, cid, now):
    d = os.path.join(lab, "work", "_changes", cid)
    dec = os.path.join(d, "DECIDED")
    if os.path.exists(dec):
        print(f"SKIP  {cid}: decided already")
        return 0
    probs = check(lab, d)
    try:
        ch = proposal(d)
    except (OSError, tomllib.TOMLDecodeError):
        ch = {"id": cid, "kind": "?", "what": "?"}
    ch["id"] = cid
    if probs:
        ev = "waits for the owner" if probs[0][0] == "P4" else "refused"
        why = "; ".join(f"{c} {w}" for c, w in probs)
        log(lab, now, cid, ch.get("kind", "?"), ch.get("what", "?"), ev, why)
        open(dec, "w").write(f"{stamp(now)} {ev}: {why}\n")
        print(f"{ev.upper():8s}  {cid}: {why}")
        return 0
    cap = int(catalog(lab)["trial"].get("max_kept_per_week", 1))
    wk = (now - dt.timedelta(days=now.weekday())).strftime("%Y-%m-%d")
    this_week = [r for r in log_rows(lab) if r["event"] == "kept" and
                 (parse_t(r["utc"]) - dt.timedelta(days=parse_t(r["utc"]).weekday())).strftime("%Y-%m-%d") == wk]
    if len(this_week) >= cap:
        print(f"WAIT      {cid}: {len(this_week)} change(s) kept this week already (cap {cap}): it waits for next week")
        return 0
    # book chapter 11: no change is kept unless the gold judge has read within the last 8 days (a change
    # with no judge watching it is not kept), and one change at a time on a file (a take-back restores only its own).
    gold_reads = os.path.join(owner_dir(lab), "gold", "READS.tsv")
    # A read whose judge failed (agree "failed": gold.py) is no judge watching (review C, 4 Dec 2026).
    last = max((r["utc"] for r in csv.DictReader(open(gold_reads), delimiter="\t") if r.get("utc", "") <= stamp(now)
                and r.get("agree") != "failed"), default=None) if os.path.isfile(gold_reads) else None
    if last is None or now - parse_t(last) > dt.timedelta(days=8):
        print(f"WAIT      {cid}: no gold read in the 8 days before {stamp(now)} (last: {last or 'none'}; a read whose judge "
              f"failed does not count): no change is kept without the gold judge")
        return 0
    busy = [s["id"] for s in in_force(lab) if s.get("file") == (ch.get("edit") or [{}])[0].get("file")]
    if busy:
        print(f"WAIT      {cid}: {busy[0]} is in force on the same file: one change at a time on a file")
        return 0
    kept, res = trial(lab, ch, now)
    if not kept:
        why = why_not(res)
        log(lab, now, cid, ch["kind"], ch["what"], "not kept", why)
        open(dec, "w").write(f"{stamp(now)} not kept: {why}\n")
        print(f"NOT KEPT  {cid}: {why}")
        return 0
    ok, msg = apply_change(lab, ch, now)
    if not ok:
        log(lab, now, cid, ch["kind"], ch["what"], "refused", f"tools/change.py: {msg}")
        open(dec, "w").write(f"{stamp(now)} refused by tools/change.py: {msg}\n")
        print(f"REFUSED  {cid}: tools/change.py: {msg}")
        return 0
    lapse = now + dt.timedelta(weeks=int(catalog(lab)["trial"]["lapse_weeks"]))
    st = {"id": cid, "kind": ch["kind"], "what": ch["what"], "file": ch["edit"][0]["file"], "applied": stamp(now),
          "lapse_at": stamp(lapse), "confirmed_by": None, "ended": None}
    save(lab, st)
    log(lab, now, cid, ch["kind"], ch["what"], "kept", f"trial: {verdicts(res)}; "
        f"applied through tools/change.py as sc-{cid}; lapses {stamp(lapse)} unless confirmed")
    open(dec, "w").write(f"{stamp(now)} kept: applied as sc-{cid}\n")
    print(f"KEPT      {cid}: applied as sc-{cid}; lapses {stamp(lapse)} unless a later study bears it out")
    return 0


def back(lab, cid, why, now):
    import io
    import contextlib
    import change
    st = state(lab, cid)
    if not st or st.get("ended"):
        print(f"REFUSED  {cid}: no standard change of that name in force")
        return 3
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = change.back(os.path.join(lab, "ops"), "sc-" + cid, now, change.default_ledger(lab))
    if rc != 0:          # the way back failed: the change stays in force and the failure is written (Part 8: verify the restore)
        log(lab, now, cid, st["kind"], st["what"], "take-back failed", f"{why}; tools/change.py: {' '.join(buf.getvalue().split())[:200]}")
        print(f"FAILED  {cid}: the take-back did not restore the files; {' '.join(buf.getvalue().split())}")
        return 1
    st["ended"] = "taken back" if not why.startswith("lapsed") else "lapsed"
    st["ended_at"] = stamp(now)
    save(lab, st)
    log(lab, now, cid, st["kind"], st["what"], st["ended"], why)
    print(f"{st['ended'].upper()}  {cid}: {why}; {' '.join(buf.getvalue().split())}")
    return 0 if rc == 0 else 1


def end_kept(lab, cid, now):
    import io
    import contextlib
    import change
    st = state(lab, cid)
    ops = os.path.join(lab, "ops")
    cs = change.load_state(ops, "sc-" + cid)
    cs["ended"] = "kept"
    change.save_state(ops, cs)
    change.ledger_add(change.default_ledger(lab), change.row_of(cs, "kept"))
    st["ended"], st["ended_at"] = "kept", stamp(now)
    save(lab, st)
    log(lab, now, cid, st["kind"], st["what"], "ended kept", f"confirmed by {st['confirmed_by']}")
    print(f"ENDED KEPT  {cid}: confirmed by {st['confirmed_by']}")
    return 0


def committed_at(lab, rel):
    """When the lab's record (git) took the file in as it is now: the commit time (UTC) of the newest commit that changed
    it, when the file is tracked and unchanged since; else None (not committed as it is, or no git)."""
    def git(*a):
        return subprocess.run(["git", *a], cwd=lab, capture_output=True, text=True)
    if git("ls-files", "--error-unmatch", "--", rel).returncode != 0 or git("diff", "--quiet", "HEAD", "--", rel).returncode != 0:
        return None
    t = git("log", "-1", "--format=%ct", "--", rel).stdout.strip()
    return stamp(dt.datetime.fromtimestamp(int(t), dt.timezone.utc).replace(tzinfo=None)) if t.isdigit() else None


def names_change(text, cid):
    """Whether text names the change's id exactly: as a whole word (a1 is not named by a10, xa1 or sc-a1; review C,
    4 Dec 2026), a word being letters, digits and _, with . and - inside."""
    return cid in re.findall(r"[A-Za-z0-9_](?:[A-Za-z0-9_.-]*[A-Za-z0-9_])?", text)


def confirm(lab, cid, study, now):
    st = state(lab, cid)
    if not st or st.get("ended"):
        print(f"REFUSED  {cid}: no standard change of that name in force")
        return 3
    if stamp(now) > st["lapse_at"]:      # review C, 4 Dec 2026: a confirmation after the lapse comes too late
        print(f"REFUSED  {cid}: lapsed at {st['lapse_at']}, before now ({stamp(now)}): a confirmation comes by the lapse date")
        return 3
    sd = os.path.join(lab, study)
    try:
        sealed = json.load(open(os.path.join(sd, "SEAL.json")))["sealed_at"]
        close = open(os.path.join(sd, "CLOSE.md")).read()
    except (OSError, ValueError, KeyError):
        print(f"REFUSED  {study}: no SEAL.json or CLOSE.md")
        return 3
    if sealed > stamp(now):
        print(f"REFUSED  {study}: sealed {sealed}, after now ({stamp(now)}): only a study sealed by now can bear a change out")
        return 3
    if sealed <= st["applied"] or not names_change(close, cid):
        print(f"REFUSED  {study}: sealed {sealed} (the change was applied {st['applied']}) and its CLOSE.md "
              f"{'names' if names_change(close, cid) else 'does not name'} {cid}: a later study that names it bears it out")
        return 3
    # the close's own time from the lab's record, not from the clock given (review C round 2, finding 13): a close first
    # committed after now, or not committed as it is, confirms nothing, whatever --now says
    close_at = committed_at(lab, os.path.relpath(os.path.join(sd, "CLOSE.md"), lab))
    if close_at is None or close_at > stamp(now):
        print(f"REFUSED  {study}: its CLOSE.md is " + ("not committed as it is" if close_at is None else f"committed {close_at}, after now ({stamp(now)})")
              + ": a confirmation rests on a close the lab's git record holds by then")
        return 3
    st["confirmed_by"], st["confirmed_at"], st["close_at"] = os.path.normpath(study), stamp(now), close_at
    save(lab, st)
    log(lab, now, cid, st["kind"], st["what"], "confirmed", f"{study} (sealed {sealed}) names it")
    print(f"CONFIRMED  {cid} by {study}")
    return 0


def changes(lab):
    """Every standard change ever kept, in force or ended (its STATE.json), in the order applied."""
    out = [json.load(open(p)) for p in glob.glob(os.path.join(idir(lab), "*", "STATE.json"))]
    return sorted((s for s in out if s.get("applied")), key=lambda s: (s["applied"], s["id"]))


def in_force(lab):
    return [s for s in changes(lab) if not s.get("ended")]


def newest_in_force(lab):
    f = in_force(lab)
    return f[-1] if f else None


def due(lab, now):
    """The ids step has to do: proposals not yet decided, and changes in force whose weeks are up."""
    out = []
    for d in sorted(glob.glob(os.path.join(lab, "work", "_changes", "*", "CHANGE.toml"))):
        cid = os.path.basename(os.path.dirname(d))
        if not os.path.exists(os.path.join(os.path.dirname(d), "DECIDED")):
            out.append(cid)
    out += [s["id"] for s in in_force(lab) if s["lapse_at"] <= stamp(now)]
    return out


def step(lab, cid, now):
    st = state(lab, cid)
    if st and not st.get("ended"):
        if st["lapse_at"] > stamp(now):
            print(f"SKIP  {cid}: in force until {st['lapse_at']}")
            rc = 0
        elif st.get("confirmed_by") and st.get("confirmed_at") and st["confirmed_at"] <= st["lapse_at"]:   # no confirmed_at: none
            rc = end_kept(lab, cid, now)
        else:
            import gold
            # the lapse date is the cutoff, however late this step runs; the lab is told yes or no and the last read
            # (review C, 4 Dec 2026)
            ok, why = gold.bears_out(lab, cid, parse_t(st["lapse_at"]), now)
            if ok:            # borne out by the gold reads (the owner, 3 Dec 2026 20:24Z)
                st["confirmed_by"] = why
                save(lab, st)
                log(lab, now, cid, st["kind"], st["what"], "confirmed", why)
                rc = end_kept(lab, cid, now)
            else:
                rc = back(lab, cid, f"lapsed: no later study bore it out in {catalog(lab)['trial']['lapse_weeks']} weeks, nor {why}", now)
    else:
        rc = decide(lab, cid, now)
    week(lab, now)
    return rc


def week(lab, now):
    """ops/improve/WEEK_<Monday>.md: every event of the week, and every change in force."""
    mon = (now - dt.timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0)
    rows = [r for r in log_rows(lab) if stamp(mon) <= r["utc"] <= stamp(now)]
    lines = [f"# Standard changes, the week of {mon:%Y-%m-%d}", "",
             f"Catalog {catalog(lab)['id']}. Undo any change with one command: python3 tools/standard_change.py back <id> --why <text>", "",
             "## This week"]
    lines += [f"- {r['utc']} {r['id']} ({r['kind']}: {r['what']}): {r['event']}. {r['why']}" for r in rows] or ["- nothing decided"]
    lines += ["", "## In force"]
    lines += [f"- {s['id']} ({s['kind']}: {cell(s['what'])}): applied {s['applied']}, lapses {s['lapse_at']}"
              + (f", confirmed by {s['confirmed_by']}" if s.get("confirmed_by") else ", not yet confirmed")
              for s in in_force(lab)] or ["- none"]
    os.makedirs(idir(lab), exist_ok=True)
    p = os.path.join(idir(lab), f"WEEK_{mon:%Y-%m-%d}.md")
    with open(p, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return p


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    lab = os.path.abspath(opt("--lab", os.path.dirname(TOOLS)))
    now = parse_t(opt("--now")) if opt("--now") else dt.datetime.now(dt.timezone.utc).replace(tzinfo=None, microsecond=0)
    cmd = a[0] if a else ""
    if cmd == "check":
        probs = check(lab, os.path.abspath(a[1]))
        for c, w in probs:
            print(f"{c}  {w}")
        print("INSIDE the catalog: it goes to its trial" if not probs else "OUTSIDE")
        return 1 if probs else 0
    if cmd == "step":
        return step(lab, a[1], now)
    if cmd == "due":
        for cid in due(lab, now):
            print(cid)
        return 0
    if cmd == "confirm":
        return confirm(lab, a[1], a[2], now)
    if cmd == "back":
        return back(lab, a[1], opt("--why", "the owner's command"), now)
    if cmd == "week":
        print(week(lab, now))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
