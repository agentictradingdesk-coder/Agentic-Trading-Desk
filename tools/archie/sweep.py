"""Archie's nightly sweep of every agent's notebook (lab owner, TESTLAB seat, 9 Dec 2026; docs/procedures/ARCHIE_PROCEDURES.md P1).

This program does the part with no judgement: it reads every notebook and lists each entry that is new since
the last sweep that was finished, so nothing can be skipped. Archie curates the list; tools/archie/curate_check.py tests it.

usage: python3 tools/archie/sweep.py run [--day YYYYMMDD] [--root DIR] [--state FILE] [--out DIR] [--messages GLOB]
           writes <out>/<day>/CANDIDATES.tsv and SWEEP.json; changes nothing else (the state moves only at commit)
       python3 tools/archie/sweep.py commit <out>/<day> [--state FILE] [--journal FILE]
           marks the day's candidates seen, only when the journal has a line naming every candidate id; else exit 3
       python3 tools/archie/sweep.py status [--root DIR] [--state FILE]
           notebooks found, entries, how many not yet seen

An entry is one top-level bullet of a notebook (dated "- YYYY-MM-DD: ..." or not, with the indented lines under it) or one
paragraph (front matter, headings and lines under 20 characters left out). Its id is the sha16 of member, file and text, so an
entry whose text changed is new again. A notebook is one folder under the root (one per agent).
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import re
import sys

TEAM = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.join(TEAM, ".claude", "agent-memory")
STATE = os.path.join(TEAM, "work", "archie", "sweep_state.json")   # work/archie: Archie may write there
OUT = os.path.join(TEAM, "work", "archie")
MESSAGES = os.path.join(TEAM, "work", "inbox-archie-{day}T*", "messages", "*.md")
DATED = re.compile(r"^\s*[-*]\s+\**(\d{4}-\d{2}-\d{2})")
PATH = re.compile(r"(?<![\w.])((?:/|~/|\.?[A-Za-z0-9_.\-]+/)[A-Za-z0-9_.\-/]*[A-Za-z0-9_\-]\.[A-Za-z0-9]{1,8})(?::(\d+))?")
LESSONS = os.path.join(TEAM, "lessons", "LESSONS.tsv")
# 14 Dec 2026 (labowner ruling 20261214T202140Z_labowner_1f799a, cut at the source): set-up and worked bullets are not candidates,
# nor a bullet whose text equals an earlier batch's candidate or a lesson's wrong/rule cell exactly (lower case, white space collapsed)
SETUP = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+\**\s*SET-UP:", re.I); WORKED = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+\**\s*WORKED:", re.I)
def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"^\s*(?:[-*]|\d+[.)])\s+", "", s)).strip().lower()
def known_texts(out, day, lessons):
    "texts of every earlier batch's candidates and of the lessons table's wrong and rule cells, normalised"
    k = set()
    for p in glob.glob(os.path.join(out, "*", "CANDIDATES.tsv")):
        if os.path.basename(os.path.dirname(p)) == day: continue
        with open(p, encoding="utf-8", errors="replace") as fh:
            h = fh.readline().rstrip("\n").split("\t"); i = h.index("text") if "text" in h else None
            for l in fh:
                c = l.rstrip("\n").split("\t")
                if i is not None and i < len(c): k.add(norm(c[i]))
    if lessons and os.path.exists(lessons):
        with open(lessons, encoding="utf-8", errors="replace") as fh:
            h = fh.readline().rstrip("\n").split("\t"); ix = [h.index(x) for x in ("wrong", "rule") if x in h]
            for l in fh:
                c = l.rstrip("\n").split("\t")
                for i in ix:
                    if i < len(c) and c[i].strip(): k.add(norm(c[i]))
    k.discard(""); return k
COLS = ["cand_id", "member", "file", "line", "date", "kind", "text", "paths"]


def sha16(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def clean(s):
    return re.sub(r"\s+", " ", s.replace("\t", " ")).strip()


def entries_of(member, rel, text):
    """[(line_no, date, kind, text)] of one notebook file."""
    lines = text.split("\n")
    i0 = 0
    if lines and lines[0].strip() == "---":                      # front matter
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                i0 = j + 1
                break
    body = lines[i0:]
    # 9 Dec 2026: every top-level bullet is an entry (dated or not: a standing rule without a date is a learning too), with
    # the indented lines under it; every paragraph that is not a heading is an entry; nothing in a notebook is skipped.
    out, cur = [], None
    for k, x in enumerate(body, start=i0 + 1):
        s = x.strip()
        if not s:
            if cur:
                out.append(cur)
            cur = None
            continue
        if re.match(r"^(?:[-*]|\d+[.)])\s", x):
            if cur:
                out.append(cur)
            m = DATED.match(x)
            cur = [k, m.group(1) if m else "", "dated" if m else "bullet", s]
        elif x.startswith((" ", "\t")) and cur:
            cur[3] += " " + s
        elif s.startswith("#"):
            if cur:
                out.append(cur)
            cur = None
        elif cur and cur[2] == "paragraph":
            cur[3] += " " + s
        else:
            if cur:
                out.append(cur)
            cur = [k, "", "paragraph", s]
    if cur:
        out.append(cur)
    return [(a, b, c, clean(d)) for a, b, c, d in out if len(clean(d)) >= 20]


def notebooks(root):
    return sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and not d.startswith("."))


def scan(root):
    """(notebooks, files_read, [row dict], notebooks walked)"""
    rows, nfiles, read = [], 0, set()
    nbs = notebooks(root)
    for nb in nbs:
        read.add(nb)
        for dp, dns, fns in os.walk(os.path.join(root, nb)):
            dns[:] = sorted(d for d in dns if not d.startswith("."))
            for fn in sorted(fns):
                if not fn.endswith((".md", ".txt")) or ".pre_" in fn:
                    continue
                p = os.path.join(dp, fn)
                rel = os.path.relpath(p, root)
                with open(p, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
                nfiles += 1
                for ln, date, kind, t in entries_of(nb, rel, text):
                    rows.append({"cand_id": sha16(f"{nb}|{rel}|{t}"), "member": nb, "file": rel, "line": ln, "date": date,
                                 "kind": kind, "text": t,
                                 "paths": ";".join(sorted({m.group(1) for m in PATH.finditer(t)}))})
    return nbs, nfiles, rows, read


def extras(team):
    """9 Dec 2026 (incident files, keeper cases and guard refusals hold lessons too): each incident file
    (ops/incidents/*.md, member = the one it says wrote it, else scribe), each keeper case (ops/<member>/cases/*.md;
    reports/cases/*.md is maestro's) one entry; each distinct guard refusal (ops/GUARD_LOG.tsv: member and reason) one entry
    with its count. The id leaves the count out, so a refusal is new once, not at every further refusal."""
    rows = []
    names = set()
    try:
        import tomllib
        t = tomllib.load(open(os.path.join(team, "team.toml"), "rb"))
        names = set(t.get("crew", {}).get("writes", {})) | set(t.get("inbox", {}).get("members", []))
    except (OSError, ValueError, ImportError):
        pass

    def one(p, member, kind):
        with open(p, encoding="utf-8", errors="replace") as fh:
            text = clean(fh.read())[:4000]
        rel = os.path.relpath(p, team)
        m = re.search(r"(\d{4})-?(\d{2})-?(\d{2})", os.path.basename(p))
        rows.append({"cand_id": sha16(f"{kind}|{rel}|{text}"), "member": member, "file": rel, "line": 1,
                     "date": f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else "", "kind": kind, "text": text,
                     "paths": ";".join(sorted({x.group(1) for x in PATH.finditer(text)}))})
    for p in sorted(glob.glob(os.path.join(team, "ops", "incidents", "*.md"))):
        if ".pre_" in p:
            continue
        head = open(p, encoding="utf-8", errors="replace").read(600).lower()
        who = [n for n in sorted(names) if re.search(rf"\bby {n}\b|\({n}\b|\b{n},", head)]
        one(p, who[0] if who else "scribe", "incident")
    for p in sorted(glob.glob(os.path.join(team, "ops", "*", "cases", "*.md"))):
        if ".pre_" not in p:
            one(p, p.split(os.sep)[-3], "case")
    for p in sorted(glob.glob(os.path.join(team, "reports", "cases", "*.md"))):
        if ".pre_" not in p:
            one(p, "maestro", "case")
    g = os.path.join(team, "ops", "GUARD_LOG.tsv")
    if os.path.exists(g):
        seen = {}
        for ln in open(g, encoding="utf-8", errors="replace"):
            c = ln.rstrip("\n").split("\t")
            if len(c) >= 5 and c[0].startswith("20"):
                k = (c[1], clean(c[4]))
                s = seen.setdefault(k, {"n": 0, "first": c[0], "last": c[0], "cmd": clean(c[3])[:200]})
                s["n"] += 1
                s["last"] = c[0]
        for (member, why), s in sorted(seen.items()):
            text = f"{s['n']} refusals of {member} ({s['first']} to {s['last']}): {why} (e.g. {s['cmd']})"
            rows.append({"cand_id": sha16(f"refusal|{member}|{why}"), "member": member, "file": "ops/GUARD_LOG.tsv",
                         "line": 1, "date": s["last"][:10], "kind": "refusal", "text": text, "paths": ""})
    return rows


def load_state(p):
    if not os.path.exists(p):
        return {"seen": {}}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def write_tsv(p, rows):
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("\t".join(COLS) + "\n")
        for r in rows:
            fh.write("\t".join(clean(str(r[c])) for c in COLS) + "\n")


def cmd_run(a):
    day = a.day or datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
    st = load_state(a.state)
    nbs, nfiles, rows, read = scan(a.root)
    ext = extras(a.sources) if a.sources else []
    ids = {r["cand_id"] for r in rows}
    new = [r for r in rows if r["cand_id"] not in st["seen"]]
    setup = [r for r in new if SETUP.match(r["text"]) or norm(r["text"]).startswith("set-up:")]
    worked = [r for r in new if r not in setup and (WORKED.match(r["text"]) or norm(r["text"]).startswith("worked:"))]
    known = known_texts(a.out, day, a.lessons); left = [r for r in new if r not in setup and r not in worked]
    rep_ = [r for r in left if norm(r["text"]) in known]; new = [r for r in left if norm(r["text"]) not in known]
    newx = [r for r in ext if r["cand_id"] not in st["seen"]]
    gone = [k for k in st["seen"] if k not in ids and not st["seen"][k].get("message")]
    msgs = []
    for p in sorted(glob.glob(a.messages.replace("{day}", day))):
        with open(p, encoding="utf-8", errors="replace") as fh:
            t = clean(fh.read())
        frm = re.search(r"from[:\s]+([a-z][a-z0-9]*)", t[:400])
        r = {"cand_id": sha16(f"message|{os.path.basename(p)}|{t}"), "member": frm.group(1) if frm else "?", "file": p,
             "line": 1, "date": f"{day[:4]}-{day[4:6]}-{day[6:8]}", "kind": "message", "text": t[:4000],
             "paths": ";".join(sorted({m.group(1) for m in PATH.finditer(t)}))}
        if r["cand_id"] not in st["seen"]:
            msgs.append(r)
    d = os.path.join(a.out, day)
    os.makedirs(d, exist_ok=True)
    write_tsv(os.path.join(d, "CANDIDATES.tsv"), new + newx + msgs)
    with open(os.path.join(d, "SETUP.tsv"), "w", encoding="utf-8") as fh:
        fh.write("notebook\tfile\tline\ttext\n")
        for r in setup: fh.write("\t".join(clean(str(x)) for x in (r["member"], r["file"], r["line"], r["text"])) + "\n")
    per = {nb: {"entries": sum(1 for r in rows if r["member"] == nb), "new": sum(1 for r in new if r["member"] == nb)} for nb in nbs}
    rec = {"day": day, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "root": a.root,
           "notebooks_found": len(nbs), "notebooks_read": len(read),
           "files_read": nfiles, "entries": len(rows), "new": len(new), "gone": len(gone), "messages": len(msgs),
           "candidates": len(new) + len(newx) + len(msgs), "setup_routed": len(setup), "worked_skipped": len(worked), "exact_repeats": len(rep_), "other_sources": len(ext), "other_new": len(newx), "per_notebook": per}
    with open(os.path.join(d, "SWEEP.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1)
    print(f"sweep {day}: {rec['notebooks_read']} of {rec['notebooks_found']} notebooks, {nfiles} files, {len(rows)} entries, "
          f"{len(new)} new, {len(newx)} new from incidents, cases and refusals, {len(msgs)} messages, {len(gone)} gone -> {d}/CANDIDATES.tsv")
    return 0


def cmd_commit(a):
    cand = os.path.join(a.dir, "CANDIDATES.tsv")
    with open(cand, encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        rows = [dict(zip(head, x.rstrip("\n").split("\t"))) for x in fh if x.strip()]
    day = os.path.basename(os.path.normpath(a.dir))
    jp = a.journal or os.path.join(TEAM, "lessons", "JOURNAL", f"{day[:4]}-{day[4:6]}-{day[6:8]}.md")
    jt = open(jp, encoding="utf-8").read() if os.path.exists(jp) else ""
    missing = [r["cand_id"] for r in rows if r["cand_id"] not in jt]
    if missing:
        print(f"REFUSED: {len(missing)} of {len(rows)} candidates have no journal line in {jp} (first: {missing[:3]}); nothing marked seen")
        return 3
    st = load_state(a.state)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for r in rows:
        st["seen"][r["cand_id"]] = {"member": r["member"], "file": r["file"], "at": now, **({"message": True} if r["kind"] in ("message", "incident", "case", "refusal") else {})}
    os.makedirs(os.path.dirname(a.state), exist_ok=True)
    tmp = a.state + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=0)
    os.replace(tmp, a.state)
    with open(os.path.join(a.dir, "DONE.txt"), "w", encoding="utf-8") as fh:   # 9 Dec 2026: the batch is closed
        fh.write(f"committed {len(rows)} candidates at {now}\n")
    print(f"committed {len(rows)} candidates of {day}; {len(st['seen'])} entries seen in all")
    return 0


def cmd_status(a):
    st = load_state(a.state)
    nbs, nfiles, rows, read = scan(a.root)
    print(f"{len(nbs)} notebooks, {nfiles} files, {len(rows)} entries, {sum(1 for r in rows if r['cand_id'] not in st['seen'])} not yet seen")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(prog="sweep.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--day")
    r.add_argument("--root", default=ROOT)
    r.add_argument("--state", default=STATE)
    r.add_argument("--out", default=OUT)
    r.add_argument("--messages", default=MESSAGES)
    r.add_argument("--lessons", default=LESSONS, help="the lessons table: a bullet equal to a wrong or rule cell is not a candidate")
    r.add_argument("--sources", help="the team folder: also read its incident files, keeper cases and guard refusals")
    c = sub.add_parser("commit")
    c.add_argument("dir")
    c.add_argument("--state", default=STATE)
    c.add_argument("--journal")
    s = sub.add_parser("status")
    s.add_argument("--root", default=ROOT)
    s.add_argument("--state", default=STATE)
    a = ap.parse_args(argv)
    return {"run": cmd_run, "commit": cmd_commit, "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
