"""The tests a curated lesson must pass before it goes on its topic page (lab owner, TESTLAB seat, 9 Dec 2026;
docs/procedures/ARCHIE_PROCEDURES.md, "The tests").

usage: python3 tools/archie/curate_check.py check <work/archie/YYYYMMDD> [--no-agent] [--agent-cmd CMD] [--batch N]
           reads CURATED.tsv (written by Archie), runs C1-C5 on every LESSON row, writes RESULTS.tsv and PASSED.tsv
       python3 tools/archie/curate_check.py file <work/archie/YYYYMMDD> [--pages-dir DIR] [--lessons-dir DIR] [--journal FILE]
           files every PASSED row in the lessons table (lessons/LESSONS.tsv, through tools/lessons.py: a new row, never a
           changed one) under its topic page's section of the night, prints the pages, and writes one journal line per candidate
       python3 tools/archie/curate_check.py inform <work/archie/YYYYMMDD> [--send-cmd CMD]
           one note per notebook owner (FEEDBACK_<member>.md): each entry held (page id), did not hold (which test, why),
           or not a lesson (why); sent to the owner through the inbox

CURATED.tsv columns: cand_id, decision (LESSON / NOTEBOOK ONLY / SET-UP / DUPLICATE), topic, wrong, rule, evidence_file,
evidence_line, member, date, why (Archie's reason for a row that is not a LESSON).
C4 asks one fresh agent (no tools, no memory of the night) about a batch of rows: does the rule follow from the evidence
line and make sense, and which topic is it. --agent-cmd replaces the agent with a program that reads the same prompt on
stdin and prints the same JSON (the drill uses it); --no-agent fails C4 for every row (nothing is filed without it).
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

TEAM = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGES = {"coding": "CODING_LESSONS.md", "testing": "TESTING_LESSONS.md", "disk": "DISK_LESSONS.md",
         "live": "LIVE_LESSONS.md", "nightly": "NIGHTLY_LESSONS.md", "research": "RESEARCH_LESSONS.md"}
PREFIX = {"coding": "CA", "testing": "TA", "disk": "DA", "live": "LA", "nightly": "NA", "research": "RA"}
WORDS = {   # C5: a rule fits its topic when it holds one of these stems (or the fresh agent names the same topic)
    "coding": ["code", "build", "parquet", "column", "read", "write", "function", "script", "format", "path", "import", "python",
               "type", "file", "argument", "output", "input", "schema", "cache", "speed", "memory", "pandas", "pyarrow", "tool"],
    "testing": ["test", "check", "proof", "assert", "mutant", "mutmut", "fault", "trial", "recount", "lock", "keeper", "verify",
                "coverage", "pytest", "expected", "example", "drill"],
    "disk": ["disk", "drive", "space", "folder", "move", "hold", "purge", "delete", "byte", "gb", "tb", "memory", "ram", "swap",
             "heavy", "seagate", "wdblack", "expansion", "free"],
    "live": ["live", "recorder", "stream", "websocket", "ui", "server", "service", "restart", "lag", "feed", "book", "layer",
             "paste", "switch", "port"],
    "nightly": ["night", "build", "day", "tick", "chain", "download", "tardis", "zip", "seal", "hour", "runner", "job", "lane",
                "swap", "restart", "baker", "holes", "feed"],
    "research": ["price", "market", "coin", "reading", "flush", "model", "minute", "signal", "news", "alarm", "trade", "cost",
                 "look-ahead", "lookahead", "volume", "volatility", "case", "story", "pattern", "chance", "label"],
}
STOP = set("the a an and or of to in on for with by at from is are was were be been it its this that these those as not no "
           "never every each one all any when then than into out up so if but only once also do does did has have had".split())
COLS = ["cand_id", "decision", "topic", "wrong", "rule", "evidence_file", "evidence_line", "member", "date", "why", "applies_to",
        "repeat_of"]
REPEAT_TESTS = ("C1 evidence", "R2 known", "R3 form", "C4 sense")   # 9 Dec 2026: catch repeats at each check
MONTHS = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def row_date(line):
    """the date a page row was learned: "(2026-12-08, baker)" or "(7 Dec 2026, owner)"; "" when it names none"""
    m = re.search(r"\((\d{4}-\d{2}-\d{2})", line)
    if m:
        return m.group(1)
    m = re.search(r"\((\d{1,2}) ([A-Z][a-z]{2}) (\d{4})", line)
    return f"{m.group(3)}-{MONTHS.get(m.group(2), 0):02d}-{int(m.group(1)):02d}" if m and m.group(2) in MONTHS else ""


def lib():
    """tools/crew/lessons.py: the lessons table's only reader and writer (9 Dec 2026: the lessons in one table)"""
    import importlib.util
    sp = importlib.util.spec_from_file_location("crew_lessons", os.path.join(TEAM, "tools", "crew", "lessons.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def table_rows(lessons_dir=None):
    """the topic pages' table rows of the lessons table (lessons/LESSONS.tsv), each with its topic key (coding, ...)"""
    keys = {f.split("_")[0]: t for t, f in PAGES.items()}
    return [dict(r, topic_key=keys[r["page"]]) for r in lib().read_table(lessons_dir or os.path.join(TEAM, "lessons"))
            if r.get("page") in keys and r.get("line", "").startswith("| ")]


def page_lines(pages_dir, lessons_dir=None):
    """{id: (topic, the whole table line)} of every row on the six pages (read from the lessons table)"""
    return {r["id"]: (r["topic_key"], r["line"].strip()) for r in table_rows(lessons_dir)}


def clean(s):
    return re.sub(r"\s+", " ", str(s or "").replace("\t", " ")).strip()


def words(s):
    return {w for w in re.findall(r"[a-z][a-z0-9_\-]{2,}", s.lower()) if w not in STOP}


def read_tsv(p):
    """rows as dicts; a short row is padded (empty last fields left out); a row with MORE tab fields than the header is
    refused with file and line (14 Dec 2026, lab owner ruling: a stray tab shifts every later field)"""
    with open(p, encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        out = []
        for n, x in enumerate(fh, 2):
            if not x.strip():
                continue
            f = x.rstrip("\n").split("\t")
            if len(f) > len(head):
                sys.exit(f"read_tsv: {p} line {n}: {len(f)} tab fields, the header has {len(head)}")
            out.append(dict(zip(head, (f + [""] * len(head))[:len(head)])))
        return out


def page_rules(pages_dir, lessons_dir=None):
    """[(page, id, rule)] of every live table row on the six pages (rule, then what went wrong), from the lessons table;
    retired rows (status retired: the weekly clean-up) are left out."""
    return [(r["topic_key"], r["id"], r["rule"] + " " + r["why"]) for r in table_rows(lessons_dir) if r.get("status") != "retired"]


def evidence_ok(row):
    f = clean(row["evidence_file"])
    line = clean(row["evidence_line"])
    if not f or not line:
        return False, "no evidence file or line"
    p = os.path.expanduser(f if os.path.isabs(os.path.expanduser(f)) else os.path.join(TEAM, f))
    if "/data/hidden" in p:
        return False, "evidence under data/hidden (never opened)"
    if "/.claude/agent-memory/" in os.path.abspath(p) or "/agent-memory/" in p:
        return False, "the evidence is a notebook itself: a lesson needs the file that shows it (a log, a receipt, code)"
    try:
        with open(p, encoding="utf-8", errors="replace") as fh:
            text = clean(fh.read())
    except FileNotFoundError:
        return False, f"no file {p}"
    except (PermissionError, IsADirectoryError, OSError) as e:
        return False, f"cannot read {p}: {e.__class__.__name__}"
    if line not in text:
        return False, f"the line is not in {p} word for word"
    return True, p


def overlap(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def form_ok(row):
    faults = []
    if row["topic"] not in PAGES:
        faults.append(f"topic '{row['topic']}' is not one of {sorted(PAGES)}")
    rule = clean(row["rule"])
    n = len(rule.split())
    if not rule or n > 40:
        faults.append(f"rule of {n} words (1 to 40)")
    if len(re.findall(r"[.!?]\s+[A-Z]", rule)) > 0:
        faults.append("rule of more than one sentence")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", clean(row["date"])):
        faults.append("no date YYYY-MM-DD")
    if not clean(row["member"]):
        faults.append("no member")
    if not clean(row["wrong"]):
        faults.append("no 'what went wrong'")
    return (not faults), "; ".join(faults) or "ok"


def applies_vocab():
    """where a lesson applies: all, a member, member:duty (team.toml), builder:STEP or tester:STEP (the keeper's steps)"""
    import tomllib
    try:
        t = tomllib.load(open(os.path.join(TEAM, "team.toml"), "rb"))
    except (OSError, ValueError):
        return set()
    mem = set(t.get("crew", {}).get("writes", {})) | set(t.get("inbox", {}).get("members", []))
    v = {"all"} | mem | {f"{d['member']}:{d['name']}" for d in t.get("inbox", {}).get("duty", [])}
    for s in "R0 B1 B2 B3 B4 B5 B6 J1 T2 Y1 B7 T3 V1 X1 B8".split():
        v |= {f"builder:{s}", f"tester:{s}"}
    return v


def applies_ok(x):
    v = applies_vocab()
    return not v or all(p.strip() in v for p in x.split(","))


def agent_prompt(rows):
    items = [{"id": r["cand_id"], "kind": "repeat" if r.get("_known") else "lesson",
              "rule": clean(r.get("_known") or r["rule"]), "what_went_wrong": clean(r["wrong"]),
              "evidence_line": clean(r["evidence_line"])[:600]} for r in rows]
    return ("You review lessons a team of AI agents learned while building and testing tools for a crypto research lab. "
            "For each item you see the rule, what went wrong, and one line of the evidence file it rests on. You have seen "
            "nothing else. For each item answer: verdict 'agree' when the rule follows from the evidence line and makes sense "
            "as a rule another agent should follow, else 'disagree'; and the topic it belongs to, one of coding, testing, disk, "
            "live, nightly, research (coding = building tools and code; testing = tests, checks, proofs; disk = drives, space, "
            "memory and heavy jobs; live = recorder, live services, UI; nightly = the daily build, downloads, the night chain; "
            "research = market meaning, readings, cases, models). An item of kind 'repeat' names a rule the team already had: "
            "for it, verdict 'agree' only when the evidence line shows the same mistake the rule warns against happened again "
            "(topic: the rule's topic). Reply with ONE JSON list and nothing else: "
            '[{"id": "...", "verdict": "agree" or "disagree", "topic": "...", "why": "<one sentence>"}]\n\n'
            + json.dumps(items, ensure_ascii=False, indent=0))


def ask_agent(rows, cmd, prompt_text=None):
    prompt = prompt_text or agent_prompt(rows)
    if cmd:
        r = subprocess.run(cmd, shell=True, input=prompt, capture_output=True, text=True, timeout=900)
        said = r.stdout
    else:
        sys.path.insert(0, os.path.join(TEAM, "testlab", "keeper"))
        import door                                    # the lab's one way to run a fresh agent, its credit and its record
        ks = door.credit_settings(None)
        c = [door.CLAUDE, "-p", "--model", "opus", "--settings", ks, "--max-budget-usd", "3", "--setting-sources", "project",
             "--strict-mcp-config", "--disable-slash-commands",
             "--disallowedTools", "Bash,Write,Edit,Read,Grep,Glob,WebSearch,WebFetch,Agent",
             "--output-format", "json", "--max-turns", "2"]
        tmp = tempfile.mkdtemp(prefix="archie_sense_")
        try:
            r = subprocess.run(c, input=prompt, capture_output=True, text=True, cwd=tmp, env=door.env(tmp), timeout=900)
        finally:
            os.remove(ks)
            shutil.rmtree(tmp, ignore_errors=True)
        try:
            o = json.loads(r.stdout)
        except ValueError:
            o = {"result": (r.stdout + r.stderr)[-300:]}
        door.record("archie_sense", o)
        said = str(o.get("result") or "")
    m = re.search(r"\[.*\]", said, flags=re.S)
    try:
        got = json.loads(m.group(0)) if m else []
    except ValueError:
        got = []
    return {str(x.get("id")): x for x in got if isinstance(x, dict)}, said[-300:]


def cmd_check(a):
    rows = read_tsv(os.path.join(a.dir, "CURATED.tsv"))
    cand = read_tsv(os.path.join(a.dir, "CANDIDATES.tsv"))
    cids = {r["cand_id"] for r in cand}
    pages = page_rules(a.pages_dir, a.lessons_dir)
    known = page_lines(a.pages_dir, a.lessons_dir)
    res, lessons, repeats = [], [], []
    for r in rows:
        if r["decision"] == "REPEAT":
            repeats.append(r)
        elif r["decision"] == "LESSON":
            # 9 Dec 2026: a lesson whose
            # rule a page row already says, from an entry dated after that row and not from that row's own evidence, is the
            # same mistake made again: a repeat of that row, not a new lesson and not a plain duplicate
            w = words(r["rule"] + " " + r["wrong"])
            hit = [(i, known.get(i, ("", ""))[1]) for t_, i, x in pages if overlap(w, words(x)) >= 0.6]
            later = [(i, ln) for i, ln in hit if row_date(ln) and clean(r["date"]) > row_date(ln)
                     and clean(r["evidence_file"]) and clean(r["evidence_file"]) not in ln]
            if later:
                r["repeat_of"] = later[0][0]
                res.append((r["cand_id"], "R0 kind", True, f"Archie wrote LESSON; its rule says what {later[0][0]} says and "
                            f"the entry ({clean(r['date'])}) is dated after that row ({row_date(later[0][1])}): a repeat"))
                repeats.append(r)
            else:
                lessons.append(r)
    for r in repeats:
        i = clean(r.get("repeat_of"))
        ln = known.get(i, ("", ""))[1]
        r["_known"] = ([x for t_, j, x in pages if j == i] or [""])[0]
        ok1, why1 = evidence_ok(r)
        res.append((r["cand_id"], "C1 evidence", ok1, why1))
        if not ln:
            ok2, why2 = False, f"no page row with id '{i}'"
        elif clean(r["evidence_file"]) and clean(r["evidence_file"]) in ln:
            ok2, why2 = False, f"the evidence is {i}'s own: the first time, not a repeat"
        elif row_date(ln) and clean(r["date"]) and clean(r["date"]) <= row_date(ln):
            ok2, why2 = False, f"the entry ({clean(r['date'])}) is not after {i} was learned ({row_date(ln)})"
        else:
            ok2, why2 = True, f"{i}: {ln[:160]}"
        res.append((r["cand_id"], "R2 known", ok2, why2))
        f3 = [k for k in ("date", "member", "wrong") if not clean(r.get(k))]
        if r["cand_id"] not in cids:
            f3.append("not a candidate of this sweep")
        res.append((r["cand_id"], "R3 form", not f3, "missing " + ", ".join(f3) if f3 else "ok"))
    seen_words = []
    for r in lessons:
        ok1, why1 = evidence_ok(r)
        res.append((r["cand_id"], "C1 evidence", ok1, why1))
        w = words(r["rule"] + " " + r["wrong"])
        dup = [(t, i) for t, i, x in pages if overlap(w, words(x)) >= 0.6] + [("tonight", c) for c, x in seen_words if overlap(w, x) >= 0.6]
        res.append((r["cand_id"], "C2 new", not dup, f"says what {dup[0][0]} {dup[0][1]} says" if dup else "new"))
        seen_words.append((r["cand_id"], w))
        ok3, why3 = form_ok(r)
        if clean(r.get("applies_to")) and not applies_ok(clean(r.get("applies_to"))):
            ok3, why3 = False, (why3 if not ok3 else "") + f" applies_to '{clean(r.get('applies_to'))}' is not all, a member, member:duty or builder/tester:STEP"
        if r["cand_id"] not in cids:
            ok3, why3 = False, "not a candidate of this sweep"
        res.append((r["cand_id"], "C3 form", ok3, why3))
    verdicts, tail = {}, ""
    if a.no_agent:
        pass
    else:
        ask = lessons + repeats
        for i in range(0, len(ask), a.batch):
            got, tail = ask_agent(ask[i:i + a.batch], a.agent_cmd)
            verdicts.update(got)
    unanswered = [r["cand_id"] for r in lessons + repeats if r["cand_id"] not in verdicts]
    if unanswered and not a.no_agent:
        # 9 Dec 2026: no answer is not a "did not hold": nothing is tested, nothing filed, nobody told; the keeper tries again
        pp = os.path.join(a.dir, "PASSED.tsv")
        if os.path.exists(pp):
            os.replace(pp, pp + ".stale")
        print(f"STOPPED: the fresh agent gave no answer for {len(unanswered)} of {len(lessons) + len(repeats)} lessons and repeats "
              f"(first {unanswered[:3]}; it said: {clean(tail)[-200:] if lessons else ''}); nothing tested")
        return 4
    for r in lessons:
        v = verdicts.get(r["cand_id"])
        ok4 = bool(v) and str(v.get("verdict", "")).lower() == "agree"
        res.append((r["cand_id"], "C4 sense", ok4, clean(v.get("why")) if v else "no answer from the fresh agent"))
        stems = WORDS.get(r["topic"], [])
        text = (r["rule"] + " " + r["wrong"]).lower()
        ok5 = any(s in text for s in stems) or (bool(v) and str(v.get("topic", "")).lower() == r["topic"])
        res.append((r["cand_id"], "C5 topic", ok5, f"agent says {v.get('topic')}" if v else "words only"))
    for r in repeats:
        v = verdicts.get(r["cand_id"])
        ok4 = bool(v) and str(v.get("verdict", "")).lower() == "agree"
        res.append((r["cand_id"], "C4 sense", ok4, clean(v.get("why")) if v else "no answer from the fresh agent"))
    with open(os.path.join(a.dir, "RESULTS.tsv"), "w", encoding="utf-8") as fh:
        fh.write("cand_id\ttest\tpass\twhy\n")
        for c, t, ok, why in res:
            fh.write(f"{c}\t{t}\t{'yes' if ok else 'no'}\t{clean(why)}\n")
    failed = {c for c, t, ok, why in res if not ok}
    passed = [r for r in lessons if r["cand_id"] not in failed]
    prep = [dict(r, decision="REPEAT") for r in repeats if r["cand_id"] not in failed]
    with open(os.path.join(a.dir, "PASSED.tsv"), "w", encoding="utf-8") as fh:
        fh.write("\t".join(COLS) + "\n")
        for r in passed + prep:
            fh.write("\t".join(clean(r.get(k)) for k in COLS) + "\n")
    print(f"check {a.dir}: {len(rows)} curated rows, {len(lessons)} lessons, {len(passed)} passed every test, "
          f"{len(lessons) - len(passed)} failed; {len(repeats)} repeats, {len(prep)} held; RESULTS.tsv, PASSED.tsv")
    return 0


def next_id(text, prefix):
    n = [int(x) for x in re.findall(rf"^\| {prefix}(\d+) \|", text, flags=re.M)]
    return max(n, default=0) + 1


def cmd_file(a):
    rows = read_tsv(os.path.join(a.dir, "CURATED.tsv"))
    cand = read_tsv(os.path.join(a.dir, "CANDIDATES.tsv"))
    res = read_tsv(os.path.join(a.dir, "RESULTS.tsv"))
    passed = {r["cand_id"]: r for r in read_tsv(os.path.join(a.dir, "PASSED.tsv"))}
    fails = {}
    for x in res:
        if x["pass"] != "yes":
            fails.setdefault(x["cand_id"], []).append(f"{x['test']}: {x['why']}")
    for c, r in passed.items():          # PASSED.tsv must agree with RESULTS.tsv: all its tests present and passed
        tests = {x["test"] for x in res if x["cand_id"] == c and x["pass"] == "yes"}
        if (r["decision"] == "REPEAT" and not set(REPEAT_TESTS) <= tests) or (r["decision"] != "REPEAT" and len(tests - {"R0 kind"}) != 5):
            print(f"REFUSED: {c} is in PASSED.tsv but RESULTS.tsv shows {sorted(tests)}")
            return 3
    have = {r["cand_id"] for r in rows}
    uncur = [c["cand_id"] for c in cand if c["cand_id"] not in have]
    if uncur:
        print(f"REFUSED: Archie curated {len(cand) - len(uncur)} of {len(cand)} candidates (first without a row: {uncur[:3]}); nothing filed")
        return 3
    day = os.path.basename(os.path.normpath(a.dir))
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    ld = a.lessons_dir or os.path.join(TEAM, "lessons")
    os.makedirs(ld, exist_ok=True)
    L = lib()
    if not os.path.isfile(L.paths(ld)[0]):
        print(f"REFUSED: no lessons table {L.paths(ld)[0]} (python3 tools/lessons.py convert --out lessons); nothing filed")
        return 3
    kept = {}
    for t in PAGES:
        mine = [r for r in passed.values() if r["topic"] == t and r["decision"] != "REPEAT"]
        if not mine:
            continue
        sec = f"Curated by Archie from the agents' notebooks ({day[:4]}-{day[4:6]}-{day[6:8]}{' ' + day[9:11] + ':' + day[11:13] + 'Z' if len(day) >= 13 else ''})"
        for r in mine:            # 9 Dec 2026: the table is the one place; its rows go on the page when the page is printed
            i = f"{PREFIX[t]}{L.next_page_id(PREFIX[t], ld):03d}"
            kept[r["cand_id"]] = (PAGES[t], i)
            L.new_page_row(PAGES[t].split("_")[0], sec, i, f"({clean(r['date'])}, {clean(r['member'])}) {clean(r['wrong'])}",
                           clean(r["rule"]), f"WORDS (evidence {clean(r['evidence_file'])})", member=clean(r["member"]),
                           applies_to=clean(r.get("applies_to")) or clean(r["member"]), evidence=clean(r["evidence_file"]),
                           filed=stamp, ld=ld, pd=a.pages_dir)
    reps = [r for r in passed.values() if r["decision"] == "REPEAT"]
    rp = os.path.join(ld, "REPEATS.tsv")
    if reps:
        new = not os.path.exists(rp)
        with open(rp, "a", encoding="utf-8") as fh:
            if new:
                fh.write("filed_utc\tpage_id\tmember\tdate\tcand_id\tevidence_file\tevidence_line\twhat\n")
            for r in reps:
                fh.write("\t".join([stamp, clean(r["repeat_of"]), clean(r["member"]), clean(r["date"]), r["cand_id"],
                                    clean(r["evidence_file"]), clean(r["evidence_line"])[:300], clean(r["wrong"])[:300]]) + "\n")
                kept[r["cand_id"]] = ("REPEAT", clean(r["repeat_of"]))
    held = [(c, pg, i) for c, (pg, i) in kept.items() if pg != "REPEAT"]   # where each applies: the table's applies_to
    jp = a.journal or os.path.join(TEAM, "lessons", "JOURNAL", f"{day[:4]}-{day[4:6]}-{day[6:8]}.md")
    os.makedirs(os.path.dirname(jp), exist_ok=True)
    by = {r["cand_id"]: r for r in rows}
    lines = [f"\n## Notebook sweep {day} (tools/archie/curate_check.py file, {stamp})"]
    for c in cand:
        r = by.get(c["cand_id"])
        if r is None:
            lines.append(f"- NOT CURATED {c['cand_id']} {c['member']} {c['file']}:{c['line']}: Archie wrote no row")
        elif c["cand_id"] in kept and kept[c["cand_id"]][0] == "REPEAT":
            lines.append(f"- REPEAT {c['cand_id']} {r['member']} of {kept[c['cand_id']][1]}: {clean(r['wrong'])[:200]}")
        elif c["cand_id"] in kept:
            pg, i = kept[c["cand_id"]]
            lines.append(f"- KEPT {c['cand_id']} {r['member']} -> {pg} {i}: {clean(r['rule'])[:200]}")
        elif r["decision"] in ("LESSON", "REPEAT"):
            lines.append(f"- DROPPED {c['cand_id']} {r['member']}: {'; '.join(fails.get(c['cand_id'], ['not tested']))[:300]}")
        else:
            lines.append(f"- {r['decision']} {c['cand_id']} {r['member']}: {clean(r.get('why'))[:200]}")
    with open(jp, "a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    with open(os.path.join(a.dir, "KEPT.tsv"), "w", encoding="utf-8") as fh:
        fh.write("cand_id\tpage\tid\n" + "".join(f"{c}\t{pg}\t{i}\n" for c, (pg, i) in kept.items()))
    print(f"filed {len(held)} lessons in the lessons table and its pages, {len(reps)} repeats in {rp}; {len(cand)} journal lines in {jp}")
    return 0


TESTS = {"C1 evidence": "the evidence line is in the file, word for word", "C2 new": "no page or register row says it already",
         "C3 form": "one topic of six, one rule of at most 40 words, date and member", "C4 sense": "a fresh agent agreed",
         "C5 topic": "the rule fits its topic", "R2 known": "the rule it repeats is on a page, and this is a later, other time",
         "R3 form": "date, member and what went wrong"}


def cmd_inform(a):
    """. One note per notebook owner, and one inbox message to it."""
    rows = {r["cand_id"]: r for r in read_tsv(os.path.join(a.dir, "CURATED.tsv"))}
    cand = read_tsv(os.path.join(a.dir, "CANDIDATES.tsv"))
    res = read_tsv(os.path.join(a.dir, "RESULTS.tsv")) if os.path.exists(os.path.join(a.dir, "RESULTS.tsv")) else []
    kp = os.path.join(a.dir, "KEPT.tsv")
    if not os.path.exists(kp):
        print(f"REFUSED: no {kp}: run file first")
        return 3
    kept = {r["cand_id"]: r for r in read_tsv(kp)}
    day = os.path.basename(os.path.normpath(a.dir))
    ld = a.lessons_dir or os.path.join(TEAM, "lessons")
    counts = {}
    rp = os.path.join(ld, "REPEATS.tsv")
    for x in (read_tsv(rp) if os.path.exists(rp) else []):
        counts[x["page_id"]] = counts.get(x["page_id"], 0) + 1
    rules = {i: x for t_, i, x in page_rules(a.pages_dir, ld)}
    by = {}
    for c in cand:
        by.setdefault(c["member"], []).append(c)
    sent = 0
    for m, cs in sorted(by.items()):
        if m == "archie":
            continue
        held, failed, notl, again = [], [], [], []
        for c in cs:
            r = rows.get(c["cand_id"], {})
            what = f"{c['file']} line {c['line']}: \"{clean(c['text'])[:180]}\""
            rr = [x for x in res if x["cand_id"] == c["cand_id"]]
            if c["cand_id"] in kept and kept[c["cand_id"]]["page"] == "REPEAT":
                i = kept[c["cand_id"]]["id"]
                n = counts.get(i, 1)
                kind = next((x["why"] for x in rr if x["test"] == "R0 kind"), "Archie marked it a repeat")
                sense = next((x["why"] for x in rr if x["test"] == "C4 sense"), "")
                again.append(f"- {what}\n  MADE AGAIN: rule {i} already said this: \"{clean(rules.get(i, ''))[:200]}\". This is time {n} "
                             f"it was broken (lessons/REPEATS.tsv). Why it counts: {kind}; the line \"{clean(r.get('evidence_line'))[:120]}\" "
                             f"is in {clean(r.get('evidence_file'))}; a fresh agent agreed it is the same mistake: {sense}")
            elif c["cand_id"] in kept:
                k = kept[c["cand_id"]]
                sense = next((x["why"] for x in rr if x["test"] == "C4 sense"), "")
                held.append(f"- {what}\n  HELD -> {k['page']} {k['id']}: \"{clean(r.get('rule'))}\" (topic {r.get('topic')}). Why: it passed "
                            f"all five tests: the line \"{clean(r.get('evidence_line'))[:120]}\" is in {clean(r.get('evidence_file'))}; no page "
                            f"said it yet; one clear rule; a fresh agent agreed: {sense}")
            elif r.get("decision") in ("LESSON", "REPEAT"):
                why = "; ".join(f"{x['test']} failed ({TESTS.get(x['test'], '')}): {x['why']}" for x in rr if x["pass"] != "yes")
                failed.append(f"- {what}\n  DID NOT HOLD as \"{clean(r.get('rule'))}\". Why: {why or 'not tested'}")
            else:
                notl.append(f"- {what}\n  NOT A LESSON ({r.get('decision', 'not curated')}). Why: {clean(r.get('why'))}")
        text = (f"# What held from your notebook (Archie's sweep {day})\n\nArchie read {len(cs)} new or changed entries of your "
                f"notebook. Each one below: what it was, what was decided, and why. A lesson holds only when it passes five tests: "
                + "; ".join(f"{k} = {v}" for k, v in TESTS.items()) + ".\n\n"
                f"## Made again: a rule we already had ({len(again)})\n" + ("\n".join(again) or "- none") + "\n\n"
                f"## Held: now on the topic pages ({len(held)})\n" + ("\n".join(held) or "- none") + "\n\n"
                f"## Did not hold ({len(failed)})\n" + ("\n".join(failed) or "- none") + "\n\n"
                f"## Not a lesson ({len(notl)})\n" + ("\n".join(notl) or "- none") + "\n\n"
                "What to do: read the held rules on their pages and follow them. A rule that did not hold can come back: write the "
                "entry again in your notebook with the file and line that show it (a changed entry is read again the next night). "
                "Write in your notebook what you take from this note, one dated line.\n")
        fp = os.path.join(a.dir, f"FEEDBACK_{m}.md")
        with open(fp, "w", encoding="utf-8") as fh:
            fh.write(text)
        cmd = a.send_cmd.format(member=m, file=fp, subject=f"lessons: what held from your notebook ({day})")
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        ok = r.returncode == 0
        sent += ok
        print(f"{m}: {len(held)} held, {len(failed)} did not hold, {len(notl)} not lessons; note {fp}; "
              f"{'sent' if ok else 'NOT SENT: ' + (r.stdout + r.stderr).strip()[-160:]}")
    print(f"informed {sent} of {len([m for m in by if m != 'archie'])} notebook owners")
    # 9 Dec 2026: a rule broken twice or more goes to the owner of the step where it applies, as a change
    # that step (a line in its instructions or a guard in its check), never a new program
    where = {r["id"]: r.get("applies_to", "") for r in table_rows(ld)}
    for i in sorted({k["id"] for k in kept.values() if k["page"] == "REPEAT"}):
        if counts.get(i, 0) < 2:
            continue
        ap = where.get(i, "")
        owner = "labowner"   # 9 Dec 2026: the lab owns every procedure (testlab/PROCEDURE_CHANGE_V1.md)
        ev = [x for x in read_tsv(rp) if x["page_id"] == i]
        text = (f"# Procedure change request: rule {i} broken {counts[i]} times\n"
                "(testlab/templates/PROCEDURE_CHANGE_REQUEST.md; the lab makes the change: testlab/PROCEDURE_CHANGE_V1.md)\n\n"
                f"from: archie, {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%MZ}\n"
                f"file: the step where rule {i} applies ({ap or 'not named: an older row'}); the lab owner names the procedure file\n"
                f"why: rule {i} (\"{clean(rules.get(i, ''))}\") was broken {counts[i]} times after it was written, so its step does not "
                "stop the mistake\n"
                "evidence: " + " ".join(sorted({x["evidence_file"] for x in ev if x["evidence_file"]})) + " lessons/REPEATS.tsv\n"
                "what changes: the rule, or a guard, in the procedure or step where the mistake happens; not a program per lesson "
                ". A change only to the wording of a duty text the lab owner may pass to Maestro "
                "(tools/crew_change.py)\n"
                "how we will know it works: a test that fails on the step as it is now and passes after the change; the next "
                "sweeps find no new repeat of this rule\n\nEach time (lessons/REPEATS.tsv):\n"
                + "\n".join(f"- {x['date']} {x['member']}: {x['what']} (evidence {x['evidence_file']}: \"{x['evidence_line'][:160]}\")" for x in ev)
                + "\n")
        fp = os.path.join(a.dir, f"REPEAT_{i}.md")
        with open(fp, "w", encoding="utf-8") as fh:
            fh.write(text)
        cmd = a.send_cmd.format(member=owner, file=fp, subject=f"lessons: rule {i} broken {counts[i]} times, change its step")
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        print(f"rule {i}: broken {counts[i]} times; sent to {owner}: {'sent' if r.returncode == 0 else 'NOT SENT'}")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(prog="curate_check.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("dir")
    c.add_argument("--pages-dir", default=os.path.join(TEAM, "docs"))
    c.add_argument("--no-agent", action="store_true")
    c.add_argument("--agent-cmd")
    c.add_argument("--batch", type=int, default=25)
    c.add_argument("--lessons-dir")
    f = sub.add_parser("file")
    f.add_argument("dir")
    f.add_argument("--pages-dir", default=os.path.join(TEAM, "docs"))
    f.add_argument("--journal")
    f.add_argument("--lessons-dir")
    i = sub.add_parser("inform")
    i.add_argument("dir")
    i.add_argument("--pages-dir", default=os.path.join(TEAM, "docs"))
    i.add_argument("--lessons-dir")
    i.add_argument("--send-cmd", default="python3 " + os.path.join(TEAM, "tools", "inbox.py") + " send archie {member} '{subject}' --file {file}")
    a = ap.parse_args(argv)
    return {"check": cmd_check, "file": cmd_file, "inform": cmd_inform}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
