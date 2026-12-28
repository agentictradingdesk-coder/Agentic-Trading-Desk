#!/usr/bin/env python3
"""The journal: every decision, its reason, the data it was made on and what came of it, found by id, date or words, a
year later as on the day, from the working copy or from the archive.

usage: python3 tools/journal.py list [--kind trade|skip|setting|approval|release|trial|lesson] [--json]
       python3 tools/journal.py why <id | YYYY-MM-DD | words>    the entry, its reason, its data fingerprint checked
                                                                 again now, its result
       python3 tools/journal.py check                            every trade's reason was written before its result;
                                                                 a reason written after it is refused (exit 1)
       python3 tools/journal.py note <id> <words>                add the owner's note to an entry with no result yet;
                                                                 refused once its result exists
why: book chapter 52
Nothing is written twice: each decision is read from the record the tool that made it already keeps, and every entry
gives the four parts of an architecture decision record (context, decision, status, consequences, Nygard 2011) as those
records hold them.
  trade, skip   a study's paper ledger (tools/paper.py): the decide line (reason, time, the try's command fingerprint)
                joined with the settle, unsettled or no line that follows it; the data fingerprint joins the command's
                fingerprint and the feed tables' fingerprints in the feed's manifest (work/<study>/feed/.MANIFEST.json)
  setting       every value of team.toml as git committed it: added, changed or removed, with the commit's message;
                a value replaced is kept, marked superseded, never rewritten
  approval      docs/APPROVALS.md (tools/publish_report.py): the report's fingerprint, checked against the report found
  release       released/RELEASES.md (tools/release.py): the commit, checked in git
  trial         docs/trials/*.md: the Decision line, and the git commit that wrote it
  lesson        lessons/LESSONS.md (tools/lessons.py): a lesson the owner adopted or retired, and the commit that wrote it
A reason must come before its result (hindsight: Fischhoff 1975): a trade's reason is the decide line written before its
settle line in the chained ledger, and a later line giving another reason for the same trade is refused, never used.
Every record is looked for in the working copy first, then in the archive (tools/archive.py), read back equal.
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
import subprocess
import sys
import tomllib

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import archive  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)
NOTES = os.path.join(LAB, "docs", "JOURNAL_NOTES.md")
PLAN = re.compile(r"PLAN_[A-Za-z0-9_]+\.md")


def sha_file(p):
    return archive.sha(p)


def seen_sha(paths, rows):
    """The fingerprint paper.py writes into a decide line (feed_seen): sha256 (16 hex) of the first rows[f] data rows of
    each table, header included, in the order of their names. Written again here, not imported, so that the two agree."""
    h = hashlib.sha256()
    for f in sorted(rows):
        with open(paths[f], "rb") as fh:
            data = fh.read().split(b"\n")
        h.update(f.encode() + b"\n" + b"\n".join(data[:1 + rows[f]]) + b"\n")
    return h.hexdigest()[:16]


def git(*args):
    return subprocess.run(["git", "-C", LAB, *args], capture_output=True, text=True)


# ---------- trades, from the paper ledgers (working copy or archive)

def studies():
    found = set()
    for p in glob.glob(os.path.join(LAB, "work", "*", "paper", "LEDGER.jsonl")):
        found.add(os.path.relpath(os.path.dirname(os.path.dirname(p)), LAB))
    for rel in archive.sealed():
        m = re.fullmatch(r"(work/[^/]+)/paper/LEDGER\.jsonl", rel)
        if m:
            found.add(m.group(1))
    return sorted(found)


def read_lines(path):
    out = []
    with open(path) as f:
        for raw in f:
            try:
                out.append(json.loads(raw))
            except ValueError:
                out.append({"type": "unreadable"})
    return out


def trade_entries(study):
    """(entries, problems) of one study's ledger."""
    where, how = archive.find(study + "/paper/LEDGER.jsonl")
    if where is None:
        return [], [f"{study}: ledger not found ({how})"]
    lines = read_lines(where)
    prev, broken, problems = "start", None, []
    for i, l in enumerate(lines, 1):
        body = {k: v for k, v in l.items() if k != "sha"}
        if broken is None and (l.get("prev") != prev or l.get("sha") != hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode()).hexdigest()):
            broken = i
            problems.append(f"{study}: the ledger's chain breaks at line {i}: entries from there on are not trusted")
        prev = l.get("sha", "")
    # the chain is held to the head kept outside the study (tools/paper.py), as paper.py --check does: a ledger cut back
    # to an earlier line, chain and all, is whole but ends where no head says (found by the review)
    import paper
    out = paper._head(paper.outside_head(os.path.dirname(os.path.dirname(where))))
    if lines and (out is None or out.get("n") != len(lines) or out.get("sha") != lines[-1].get("sha")):
        problems.append(f"{study}: the ledger does not end where the head kept outside the study says"
                        + (" (no such head)" if out is None else f" (line {out.get('n')}; the ledger has {len(lines)})")
                        + ": lines were lost or an older copy was restored")
    name = os.path.basename(study)
    decided, results, entries = {}, {}, {}
    for i, l in enumerate(lines, 1):
        key = (l.get("subject"), l.get("when"))
        t = l.get("type")
        if t == "decide":
            if key in decided:
                first = decided[key]
                after = results.get(key)
                problems.append(f"REFUSED {study} line {i}: a second reason for {key[0]} {key[1]} (first given on line "
                                f"{first['n']})" + (f", written after its result (line {after['n']})" if after else "")
                                + ": the reason kept is the one written before the result")
                continue
            decided[key] = l
            kind = "trade" if l.get("take") == "yes" else "skip"
            eid = f"{kind}:{name}:{l['n']}"
            entries[key] = {"id": eid, "kind": kind, "date": l["at"], "study": study, "subject": f"{key[0]} {key[1]}",
                            "context": f"a sharp drop in {key[0]} at {key[1]} (forecast {l.get('forecast', '-')})",
                            "decision": "take the trade" if kind == "trade" else "do not trade",
                            "reason": l.get("reason", ""), "line": l["n"], "cmd_sha": l.get("cmd_sha"), "run": l.get("run"),
                            "source": f"{study}/paper/LEDGER.jsonl line {l['n']} ({how})",
                            "trusted": broken is None or l["n"] < broken, "result": None, "result_line": None,
                            "feed_seen": l.get("feed_seen")}
        elif t in ("settle", "unsettled") and key not in decided:      # a result with no reason before it (found by the review)
            problems.append(f"{study} line {i}: a result for {key[0]} {key[1]} with no reason written before it")
        elif t in ("settle", "unsettled") and key in entries and key not in results:
            results[key] = l
            e = entries[key]
            e["result_line"] = l["n"]
            e["result_at"] = l["at"]
            if t == "settle":
                e["result"] = (f"settled {l['at']}: net {l['net_usd']} usd ({l['net_pct']}% of {l.get('trade_usd')} usd), "
                               + ("stopped" if l.get("stopped") == "yes" else "held to the next hour") + f", exit {l.get('exit')}")
            else:
                e["result"] = f"never settled ({l['at']}): {l.get('reason', '')}"
    for e in entries.values():
        if e["kind"] == "skip":
            e["result"] = "not taken: no money moved"
        elif e["result"] is None:
            e["result"] = "no result yet: the trade is open"
        e["status"] = "closed" if e["result_line"] or e["kind"] == "skip" else "open"
        e["consequences"] = e["result"]
    return list(entries.values()), problems


def trade_data(e):
    """The data fingerprint of a trade decision, checked again now: (fingerprint, lines, all equal)."""
    st, out, ok = e["study"], [], True
    month = e["date"][:7]
    cmd_rel = f"{st}/results/{e['run']}.cmd"
    where, how = archive.find(cmd_rel)
    if where is None:
        out.append(f"command {cmd_rel}: {how}")
        ok = False
    else:
        now = sha_file(where)[:16]
        same = now == e["cmd_sha"]
        ok &= same
        out.append(f"command {cmd_rel}: {now} now, {e['cmd_sha']} in the decide line: {'equal' if same else 'DIFFERENT'} ({how})")
    mrel = f"{st}/feed/.MANIFEST.json"
    mw, mhow = archive.find(mrel)
    tables = []
    if mw is None:
        out.append(f"feed manifest {mrel}: {mhow}")
        ok = False
    else:
        with open(mw) as f:
            files = json.load(f).get("files", {})
        tables = sorted((n, s) for n, s in files.items() if re.search(r"_(\d{4}-\d{2})\.csv$", n) and re.search(r"_(\d{4}-\d{2})\.csv$", n).group(1) <= month)
        bad, places = 0, set()
        for n, s in tables:
            tw, thow = archive.find(f"{st}/feed/{n}")
            if tw is None or sha_file(tw) != s:
                bad += 1
                out.append(f"feed table {n}: {thow if tw is None else 'DIFFERENT from its manifest fingerprint'}")
            else:
                places.add("archive" if "sealed copy" in thow else "working copy")
        ok &= bad == 0 and bool(tables)
        out.append(f"feed: {len(tables) - bad} of {len(tables)} tables up to {month} equal to their manifest fingerprints now "
                   f"(read from the {' and '.join(sorted(places)) or '-'}; manifest: {mhow})")
    seen = e.get("feed_seen")
    if seen:      # the rows the step itself saw, counted out of the grown tables, against the fingerprint in the decide line
        paths, miss = {}, []
        for n in seen["rows"]:
            tw, _ = archive.find(f"{st}/feed/{n}")
            if tw is None:
                miss.append(n)
            else:
                paths[n] = tw
        now = None if miss else seen_sha(paths, seen["rows"])
        same = now == seen["sha"]
        ok &= same
        out.append(f"the feed as the decision saw it: {len(seen['rows'])} tables, the rows each held then, "
                   + (f"{now} now, {seen['sha']} in the decide line: {'equal' if same else 'DIFFERENT'}" if not miss else f"missing {', '.join(miss)}"))
    else:
        out.append("the feed as the decision saw it: not recorded (a decide line written before paper.py kept it); the tables "
                   "above are checked as they stand, later rows included")
    h = hashlib.sha256((f"command {e['cmd_sha']}\n" + "".join(f"{n} {s}\n" for n, s in tables)).encode()).hexdigest()
    return h, out, ok


# ---------- settings, from git's history of team.toml

def flatten(d, pre=""):
    out = {}
    for k, v in d.items():
        key = f"{pre}.{k}" if pre else k
        if isinstance(v, dict):
            out.update(flatten(v, key))
        elif isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
            for i, x in enumerate(v):
                out.update(flatten(x, f"{key}[{i}]"))
        else:
            out[key] = json.dumps(v, sort_keys=True)
    return out


def comment_of(text, key):
    leaf = key.split(".")[-1].split("[")[0]
    m = re.search(rf"^\s*{re.escape(leaf)}\s*=.*?#\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def setting_entries():
    r = git("log", "--reverse", "--format=%H%x09%aI%x09%s", "--", "team.toml")
    if r.returncode != 0:
        return []
    prev, last, out = {}, {}, []
    for row in r.stdout.splitlines():
        c, when, subj = row.split("\t", 2)
        show = git("show", f"{c}:team.toml")
        if show.returncode != 0:
            continue
        try:
            now = flatten(tomllib.loads(show.stdout))
        except tomllib.TOMLDecodeError:
            continue
        body = git("show", "-s", "--format=%B", c).stdout
        for key in sorted(set(prev) | set(now)):
            if prev.get(key) == now.get(key):
                continue
            was, new = prev.get(key), now.get(key)
            what = (f"{key} = {new}" + (f" (was {was})" if was is not None else " (added)")) if new is not None else f"{key} removed (was {was})"
            e = {"id": f"setting:{c[:7]}:{key}", "kind": "setting", "date": when[:19], "subject": key,
                 "context": subj + (f"; the line's note: {comment_of(show.stdout, key)}" if new is not None and comment_of(show.stdout, key) else ""),
                 "decision": what, "reason": subj, "commit": c, "source": f"team.toml at commit {c[:12]}",
                 "plan": ", ".join(sorted(set(PLAN.findall(body + show.stdout.split(key.split('.')[-1].split('[')[0])[0][-400:])))) or "no plan file named",
                 "status": "in force", "consequences": "", "trusted": True, "seq": len(out)}
            if key in last:
                last[key]["status"] = f"superseded on {when[:10]} by {e['id']}"
            if new is None:
                e["status"] = "removed"
            last[key] = e
            out.append(e)
        prev = now
    for e in out:
        e["result"] = e["status"]
        e["consequences"] = "every program that reads team.toml uses it from that commit" + (
            "" if e["status"] == "in force" else f" until it was {e['status']}")
    return out


def setting_data(e):
    blob = git("rev-parse", f"{e['commit']}:team.toml").stdout.strip()
    text = git("cat-file", "-p", blob).stdout if blob else ""
    again = hashlib.sha1(f"blob {len(text.encode())}\0".encode() + text.encode()).hexdigest() if text else ""
    ok = bool(blob) and again == blob
    return blob, [f"team.toml at commit {e['commit'][:12]}: git object {blob[:12] or '?'}, its content hashed again now: "
                  + ("equal" if ok else "DIFFERENT or missing")], ok


# ---------- approvals, releases, trials

def report_folders():
    """Every report folder in the working copy or the archive: (relative folder, where its files are now)."""
    out = {}
    for pat in ("approved/*/*", "work/*/reports/*"):
        for p in glob.glob(os.path.join(LAB, pat)):
            if os.path.isdir(p):
                out[os.path.relpath(p, LAB)] = p
    for rel, r in archive.sealed().items():
        m = re.match(r"((?:approved/[^/]+|work/[^/]+/reports)/[^/]+)/REPORT\.md$", rel)
        if m and m.group(1) not in out:
            out[m.group(1)] = os.path.dirname(os.path.join(LAB, r["copy"]))
    return out


def approval_entries():
    out = []
    where, how = archive.find("docs/APPROVALS.md")
    if where is None:
        return out
    import publish_report
    with open(where) as f:
        text = f.read()
    for l in text.splitlines():
        m = publish_report.LINE.match(l.strip())
        if m:
            d, fp, n, words = m.groups()
            out.append({"id": f"approval:{fp[:12]}", "kind": "approval", "date": d, "subject": f"report {fp[:12]}",
                        "context": f"a trading report with {n} alarm(s) waiting for the owner", "decision": f"approve report {fp[:12]} (alarms {n})",
                        "reason": words, "fp": fp, "source": f"docs/APPROVALS.md ({how})", "status": "approved",
                        "trusted": True, "result": None, "consequences": ""})
    return out


def approval_data(e):
    import publish_report
    hits = []
    for rel, folder in report_folders().items():
        if publish_report.fingerprint(folder) == e["fp"]:
            hits.append(rel)
    pub = [h for h in hits if h.startswith("approved/")]
    e["result"] = (f"published: {pub[0]}" if pub else "not published") + (f"; the report: {', '.join(h for h in hits if not h.startswith('approved/'))}" if any(not h.startswith("approved/") for h in hits) else "")
    return e["fp"], [f"report fingerprint {e['fp'][:16]}: " + (f"found again now in {', '.join(hits)}" if hits else "no report found with it")], bool(hits)


def release_entries():
    out = []
    where, how = archive.find("released/RELEASES.md")
    if where is None:
        return out
    with open(where) as f:
        for l in f:
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) == 6 and re.fullmatch(r"\d+\.\d+\.\d+", c[1]):
                out.append({"id": f"release:{c[0]}:{c[1]}", "kind": "release", "date": c[2][:19], "subject": f"{c[0]} {c[1]}",
                            "context": f"a candidate in {c[3]}", "decision": f"release {c[0]} {c[1]}", "reason": f"its tests: {c[5]}",
                            "commit": c[4], "source": f"released/RELEASES.md ({how})", "status": "released", "trusted": True,
                            "result": f"released/{c[0]}/{c[1]} " + ("exists" if os.path.isdir(os.path.join(LAB, "released", c[0], c[1])) else "is gone"),
                            "consequences": ""})
    return out


def release_data(e):
    r = git("cat-file", "-t", e["commit"])
    ok = r.stdout.strip() == "commit"
    return e["commit"], [f"commit {e['commit']}: " + ("in git now" if ok else "NOT in git")], ok


def trial_entries():
    out = []
    for p in sorted(glob.glob(os.path.join(LAB, "docs", "trials", "*.md"))):
        name = os.path.basename(p)[:-3]
        if name.startswith("_"):
            continue
        with open(p) as f:
            text = f.read()
        dec = text.split("## Decision")[-1].strip().splitlines()
        m = re.match(r"(adopt|refuse|repeat):\s*(.*)", dec[0] if dec else "")
        if not m:
            continue
        first = git("log", "--reverse", "--format=%H%x09%aI", "-S", m.group(2)[:60], "--", os.path.relpath(p, LAB)).stdout.splitlines()
        c, when = (first[0].split("\t") if first else ("", ""))
        q = re.search(r"(?ms)^## (?:Question|Why|The change)[^\n]*\n(.*?)(?=^## )", text)
        out.append({"id": f"trial:{name}", "kind": "trial", "date": when[:19], "subject": name,
                    "context": (q.group(1).strip().splitlines()[0] if q else f"the trial in docs/trials/{name}.md"),
                    "decision": m.group(1), "reason": m.group(2), "commit": c, "file": os.path.relpath(p, LAB),
                    "source": f"docs/trials/{name}.md", "status": m.group(1), "trusted": True,
                    "result": f"{m.group(1)}: {m.group(2)[:120]}", "consequences": ""})
    return out


def trial_data(e):
    if not e.get("commit"):
        return "", ["the Decision line is not in any commit yet"], False
    shown = git("show", f"{e['commit']}:{e['file']}").stdout
    ok = e["reason"][:60] in shown
    return e["commit"], [f"docs/trials at commit {e['commit'][:12]}: " + ("holds the Decision line" if ok else "does NOT hold it")], ok


def lesson_entries():
    """Lessons the owner adopted or retired (lessons/LESSONS.md, tools/lessons.py): the decision and its words as the line
    holds them, and the git commit that first wrote that status."""
    out = []
    where, how = archive.find("lessons/LESSONS.md")
    if where is None:
        return out
    with open(where) as f:
        for l in f:
            m = re.match(r"- (L-\d{3}) \| ([\d-]+) \| ([\w.-]+) \| (\w+) \| (adopted|retired) \((\d{4}-\d{2}-\d{2}): ([^)]*)\) \| (.+?) \|", l.strip())
            if not m:
                continue
            lid, status, when, words, text = m.group(1), m.group(5), m.group(6), m.group(7), m.group(8)
            first = git("log", "--reverse", "--format=%H", "-G", f"{lid} .*{status} \\({when}", "--", "lessons/LESSONS.md").stdout.split()
            out.append({"id": f"lesson:{lid}", "kind": "lesson", "date": when, "subject": f"{lid} ({m.group(3)}, {m.group(4)})",
                        "context": f"the lesson {lid} filed from {m.group(3)}: {text[:120]}", "decision": f"{ {'adopted': 'adopt', 'retired': 'retire'}[status]} lesson {lid}",
                        "reason": words, "commit": first[0] if first else "", "line": l.strip(), "source": f"lessons/LESSONS.md ({how})",
                        "status": status, "trusted": True, "result": f"{status} on {when}", "consequences": ""})
    return out


def lesson_data(e):
    if not e.get("commit"):
        return "", ["the lesson's status is not in any commit yet"], False
    shown = git("show", f"{e['commit']}:lessons/LESSONS.md").stdout
    ok = e["line"].split(" | evidence:")[0] in shown
    return e["commit"], [f"lessons/LESSONS.md at commit {e['commit'][:12]}: " + ("holds the line" if ok else "does NOT hold it")], ok


# ---------- the journal

def entries():
    out, problems = [], []
    for st in studies():
        es, ps = trade_entries(st)
        out += es
        problems += ps
    out += setting_entries() + approval_entries() + release_entries() + trial_entries() + lesson_entries()
    return sorted(out, key=lambda e: (e["date"], e.get("seq", 0), e["id"])), problems      # two commits in one second: git's order


def data_of(e):
    return {"trade": trade_data, "skip": trade_data, "setting": setting_data, "approval": approval_data,
            "release": release_data, "trial": trial_data, "lesson": lesson_data}[e["kind"]](e)


def notes_for(eid):
    if not os.path.isfile(NOTES):
        return []
    with open(NOTES) as f:
        return [l.strip() for l in f if f" {eid}: " in l]


def show(e):
    fp, lines, ok = data_of(e)
    print(f"{e['id']}  ({e['kind']}, {e['date']})")
    print(f"  context:      {e['context']}")
    print(f"  decision:     {e['decision']}")
    print(f"  reason:       {e['reason']}")
    print(f"  data:         {fp[:16] or '-'}  " + ("checked again now: equal" if ok else "checked again now: NOT equal or not found"))
    for l in lines:
        print(f"                {l}")
    print(f"  result:       {e['result']}")
    print(f"  status:       {e['status']}")
    if e.get("plan"):
        print(f"  plan:         {e['plan']}")
    print(f"  source:       {e['source']}" + ("" if e.get("trusted", True) else "  (after a break in the chain: NOT trusted)"))
    for n in notes_for(e["id"]):
        print(f"  note:         {n}")
    return ok


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("list", "why", "check", "note"):
        sys.exit(__doc__)
    es, problems = entries()
    if a[0] == "list":
        kind = a[a.index("--kind") + 1] if "--kind" in a else None
        sel = [e for e in es if kind is None or e["kind"] == kind]
        if "--json" in a:
            for e in sel:
                print(json.dumps({k: v for k, v in e.items()}, sort_keys=True))
        else:
            for e in sel:
                print(f"{e['date'][:19]}  {e['id']:<44}  {e['decision'][:60]}  -> {str(e['result'])[:60]}")
            print(f"{len(sel)} entries")
    elif a[0] == "why":
        q = " ".join(a[1:]).strip()
        hit = [e for e in es if e["id"] == q]
        if not hit and re.fullmatch(r"\d{4}-\d{2}-\d{2}", q):
            hit = [e for e in es if e["date"].startswith(q) and e["kind"] != "skip"] or [e for e in es if e["date"].startswith(q)]
        if not hit:
            words = q.lower().split()
            hit = [e for e in es if all(w in json.dumps(e).lower() for w in words)]
        if not hit:
            sys.exit(f"no entry for {q!r}")
        if len(hit) > 1:
            for e in hit[:40]:
                print(f"{e['date'][:19]}  {e['id']:<44}  {e['decision'][:60]}")
            print(f"{len(hit)} entries match; ask again with one id")
            return
        sys.exit(0 if show(hit[0]) else 1)
    elif a[0] == "check":
        trades = [e for e in es if e["kind"] == "trade"]
        late = [e for e in trades if e["result_line"] and (e["result_line"] < e["line"] or e.get("result_at", "") < e["date"])]
        for p in problems:
            print(p if p.startswith("REFUSED") else "FAIL  " + p)
        for e in late:
            print(f"FAIL  {e['id']}: its result (line {e['result_line']}) comes before its reason (line {e['line']})")
        before = sum(1 for e in trades if e["result_line"] and e["result_line"] > e["line"] and e.get("result_at", "") >= e["date"])
        closed = sum(1 for e in trades if e["result_line"])
        print(f"{len(trades)} trade decisions, {closed} with a result: the reason written before the result in {before} of {closed}; "
              f"{sum(1 for p in problems if p.startswith('REFUSED'))} later reason(s) refused")
        sys.exit(1 if problems or late else 0)
    else:
        if len(a) < 3:
            sys.exit(__doc__)
        eid, words = a[1], " ".join(a[2:])
        e = next((x for x in es if x["id"] == eid), None)
        if e is None:
            sys.exit(f"REFUSED: no entry {eid}")
        if e["kind"] in ("trade", "skip") and e["status"] == "closed":
            sys.exit(f"REFUSED: {eid} has its result ({e['result'][:60]}); a reason written now would be written after it. "
                     "The reason is the one written before: " + e["reason"])
        if e["kind"] != "trade" and e["kind"] != "skip" and e.get("result") and e["status"] not in ("in force",):
            sys.exit(f"REFUSED: {eid} has its result ({str(e['result'])[:60]}); a note now would be written after it")
        with open(NOTES, "a") as f:
            f.write(f"- {dt.date.today().isoformat()} {eid}: {words}\n")
        print(f"noted in {os.path.relpath(NOTES, LAB)}")


if __name__ == "__main__":
    main()
