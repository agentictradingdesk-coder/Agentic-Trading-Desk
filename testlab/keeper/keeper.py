#!/usr/bin/env python3
"""The step keeper, V2 (7 Dec 2026; a trial for the owner, not a released tool). No AI in it: it keeps the order.
V2: lives in the team's folder (testlab/); a member takes a tool (K take), the keeper finds the tool from the member's desk
(testlab/.desk/<member>), messages the member whose step opens through the team's inbox, and runs a dispute about a wrong
test (K dispute / K keep) without the owner unless the two members disagree.

It holds the steps of one tool (keeper/flow.toml) and, in the tool's home, which steps are ticked. An agent answers a
step through the commands below; `check` looks at what the step left and ticks it, or says what is missing. The hooks
(keeper/hook.py) ask this program which step the tool is on before every action of an agent.

usage (K = testlab/k, from the team's folder; the member is KEEPER_WHO, set by tools/start_agent.sh):
  K take <tool>                    work on this tool (refused unless its open step is yours)
  K tools                          every tool: its open step and whose it is
  K dispute <tests/file.py> "<why>" proof/<name>.py     the builder (step B7): a locked test is wrong; the proof shows it
  K keep "<why>"                   the tester (a dispute): the test is right; the tool then waits for the owner
  K status                         the step the tool is on, whose it is, and what to give
  K set <field> "<value>"          an answer of the current step (kept in the tool's card)
  K row <place> "<searched>" "<found>" have|adapt|build      one look-up row (step B3)
  K libs <word> | K base           installed libraries matching a word | the shared base's functions
  K test                           run the tests now (prints the end of pytest's output)
  K show <name>                    one planted fault that survived (after K check at step T3)
  K sendback "<why>"               the tester sends the tool back to the builder (step T3)
  K check                          look at the current step: tick it, or say what is missing
  K blocked "<reason>"             the agent cannot go on: the tool waits for the owner
  K waituntil <UTC> "<what for>"   the step waits for a time (data of a day not yet whole): the tool leaves the batch and
                                   the step's member is woken at that time; UTC like 2026-12-09T10:00Z, within 48 h
  K page                           the card as a page for a person
  K times                          minutes per step and per check
The card is card.parquet, the receipts receipts/receipts.parquet, the lab's index TOOLS_INDEX.parquet.
"""
import ast
import datetime
import glob
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import tomllib

KDIR = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(KDIR)
ENVBIN = os.path.dirname(sys.executable)
TEMPLATE = os.path.expanduser("~/volat_release/Templates/ARCHITECTURE_TEMPLATE_V1.md")
LESSONS = os.path.expanduser("~/.claude/skills/lessons-learned/LESSONS_BUILD_V1.tsv")   # the seats' register (not readable in the team's sandbox)
TEAM_LESSONS = [os.path.join(os.path.dirname(TL), "docs", f) for f in ("CODING_LESSONS.md", "TESTING_LESSONS.md")]


def lessons():
    """{id: rule}: the team's coding and testing lessons (rows | CL01 | ... | rule | held by |), and the seats' register when readable."""
    out = {}
    for p in TEAM_LESSONS:
        for m in re.finditer(r"^\| ((?:CL|TL)\d+) \| [^|]* \| ([^|]*) \|", read(p) if os.path.exists(p) else "", flags=re.M):
            out[m.group(1)] = m.group(2).strip()
    reg = os.path.join(os.path.dirname(TL), "lessons", "LESSONS.md")
    for m in re.finditer(r"^- (L-\d{3}) \| [\d-]+ \| (builder|tester) \| \w+ \| (provisional|adopted)[^|]* \| ([^|]+) \|",
                         read(reg) if os.path.exists(reg) else "", flags=re.M):
        out[m.group(1)] = f"({m.group(3)}, from the {m.group(2)}) {m.group(4).strip()}"
    try:
        rows = [line.split("\t") for line in read(LESSONS).splitlines()]
        col = rows[0].index("rule_now") if "rule_now" in rows[0] else 1
        out.update({c[0]: (c[col] if len(c) > col else "") for c in rows[1:] if c and re.fullmatch(r"BL\d+", c[0])})
    except (OSError, IndexError):
        pass
    return out
PLACES = ("lab_tools", "shared_base", "libraries", "outside")
KINDS = ("known", "planted", "property", "recount", "speed", "real")   # real: , see REAL GATE below
COINS = ("BTC", "ETH", "SOL", "HYPE", "XRP", "DOGE", "BNB", "USDT")
TEXT_OUT = (".txt", ".csv", ".tsv", ".json", ".md")
MAX_ROUNDS = 3
MAX_DISPUTES = 2
K = os.path.join(TL, "k")
KS = "testlab/k"                                       # how the members call it, from the team's folder
LAB = os.path.dirname(TL)
INBOX = os.path.join(LAB, "tools", "inbox.py")
TOOLNAME = r"[a-z][a-z0-9_]{1,40}"


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


TWO = "flow_two.toml"      # 8 Dec 2026 (PROCEDURE_TOOL_V1): flow_one with the fresh reader R0 first, for a request pack
ONES = ("flow_one.toml", TWO)
ONE = "flow_one.toml"       # the one step list for every tool opened from 7 Dec 2026 14:45Z (the owner, 14:36:38Z)


def flow(s=None):
    """The step list a tool follows: its state names it (a tool opened before the one list keeps flow.toml)."""
    with open(os.path.join(KDIR, (s or {}).get("flow", "flow.toml")), "rb") as fh:
        return tomllib.load(fh)


AS = None   # "@<member>" as the first word: a seat outside the crew (its own hook checks that the name is its own)


def who():
    return AS or os.environ.get("KEEPER_WHO", "")


BUILDERS = ("builder", "builder2", "builder3", "builder4", "builder5", "builder6", "builder7", "builder8", "builder9")    # ;    # ): two builders
TESTERS = ("tester", "tester2", "tester3", "tester4", "tester5", "tester6", "tester7", "tester8")
PINNED_TESTERS = ("tester3", "tester4")   # 7 Dec 20:59Z: they test only STRATEGY's tools (priority 1); balance_tester sends them nothing    # tester3: 18:46Z, for STRATEGY's tools;       # 


def role(w):
    """builder2 does the builder's steps: the role is the member's name without its number."""
    return re.sub(r"\d+$", "", w or "")


def assignee(s, r):
    """The member who does role r's steps on this tool (state "crew"; a tool without one has the plain role)."""
    return (s.get("crew") or {}).get(r, r)


def desk(w):
    return os.path.join(TL, ".desk", w)


SCHED_CFG = os.path.join(KDIR, "schedule.toml")
SCHED_BATCH = os.path.join(LAB, "ops", "scheduler", "batch.json")


def batch():
    """The tools in the batch (testlab/keeper/scheduler.py), or None when the scheduler is off: then every open tool moves, as before."""
    if not os.path.exists(SCHED_CFG):
        return None
    try:
        with open(SCHED_BATCH, encoding="utf-8") as fh:
            return set(json.load(fh).get("active", {}))
    except (OSError, ValueError, AttributeError):
        return None


def queued(tool):
    """A tool waiting in the scheduler's queue: nobody is woken for it and k take refuses it."""
    b = batch()
    return b is not None and tool not in b


def home():
    """The tool's home: KEEPER_HOME, else the tool on the member's desk, else none (a member that took no tool)."""
    if os.environ.get("KEEPER_HOME"):
        return os.environ["KEEPER_HOME"]
    w = who()
    if w and os.path.exists(desk(w)):
        with open(desk(w), encoding="utf-8") as fh:
            return os.path.join(TL, "tools", fh.read().strip())
    return None


QUEUE = os.path.join(TL, "QUEUE.toml")


TEMPLATES = os.path.join(TL, "templates")
MARK = re.compile(r"<[A-Za-z][^<>\n]{0,120}>")
APATH = re.compile(r"(/(?:Users|Volumes|private)/[^\s|`'\"<>()\[\],;]+)")


def sections(text):
    """'## heading' -> the text under it (to the next '## ')."""
    out, cur = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip()
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def check_pack(folder):
    """The request pack of PROCEDURE_TOOL_V1 (8 Dec 2026): what is missing, as a list (empty = complete)."""
    faults = []
    for name, tpl in (("REQUEST.md", "REQUEST_TEMPLATE.md"), ("DESIGN.md", "DESIGN_TEMPLATE.md")):
        p = os.path.join(folder, name)
        if not os.path.isfile(p):
            faults.append(f"{name} is missing")
            continue
        tpl_text = read(os.path.join(TEMPLATES, tpl))
        text, want = read(p), sections(tpl_text)
        got = sections(text)
        tpl_marks = set(MARK.findall(tpl_text))       # a mark is the template's own <...> text left unchanged
        for h in want:
            if h not in got:
                faults.append(f"{name}: section '## {h}' is missing")
            elif not got[h]:
                faults.append(f"{name}: section '## {h}' is empty")
        for m in sorted(set(MARK.findall(text)) & tpl_marks)[:10]:
            faults.append(f"{name}: template mark left: {m}")
        # the paths that must exist: what the tool reads (REQUEST "Data it reads", each example's "- Input:" line) and what it
        # reuses (DESIGN "Reuses"); a must-refuse example may name a missing file; a path with a pattern (YYYYMMDD, <...>) is a form
        checked = "\n".join([got.get("Data it reads", ""), got.get("Reuses", "")] + [
            ln for ln in re.sub(r"(?ms)^### [^\n]*refuse.*?(?=^### |^## |\Z)", "", got.get("Examples", "")).splitlines()
            if re.match(r"\s*- *Input:", ln)])
        for x in sorted(set(APATH.findall(checked))):
            x = x.rstrip(".:")
            if re.search(r"YYYY|MMDD|HH\b|\.\.\.", x):
                continue
            if not os.path.exists(x):
                faults.append(f"{name}: path does not exist: {x}")
        if name == "REQUEST.md":
            ex = re.split(r"(?m)^### ", got.get("Examples", ""))[1:]
            if len(ex) < 3:
                faults.append(f"REQUEST.md: {len(ex)} examples, three are needed (normal, edge, must refuse)")
            for e in ex:
                title = e.splitlines()[0].strip()
                exp = re.search(r"(?mi)^- *Expected: *(\S.*)$", e)
                if not exp:
                    faults.append(f"REQUEST.md: example '{title}' has no expected answer")
                if not re.search(r"(?mi)^- *Worked by: *\S", e):
                    faults.append(f"REQUEST.md: example '{title}' does not say how the answer was worked")
        else:
            if re.search(r"\bOPEN\b", got.get("Meanings decided", "")):
                faults.append("DESIGN.md: a meaning is still OPEN")
    return faults


def code_of_pack(folder):
    """9 Dec 2026: the code a review brings, from REQUEST.md's '## The code' (the first existing path).
    (path or None, faults)."""
    got = sections(read(os.path.join(folder, "REQUEST.md"))) if os.path.isfile(os.path.join(folder, "REQUEST.md")) else {}
    txt = got.get("The code", "")
    if not txt:
        return None, ["REQUEST.md: section '## The code' is missing or empty (a review names the folder or file of the code)"]
    paths = [x.rstrip(".:,") for x in APATH.findall(txt)]
    have = [x for x in paths if os.path.exists(x)]
    if not have:
        return None, [f"REQUEST.md: '## The code' names no existing path ({', '.join(paths) or 'none'})"]
    c = have[0]
    n = sum(1 for dp, dn, fn in os.walk(c) for f in fn if f.endswith(".py")) if os.path.isdir(c) else int(c.endswith(".py"))
    if not n:
        return None, [f"REQUEST.md: {c} holds no .py file"]
    return c, []


REVIEW_WORDS = {
    "R0": "Do not open the brought code: the expected answers come from the request alone.",
    "J1": "Do not open the brought code before T2 is ticked: the judge comes from the request, not from the code.",
    "T2": "Do not open the brought code before this step is ticked: the tests come from the request, so they do not just "
          "repeat what the code already does.",
    "B1": "SCOPE.md from the request; say where the brought code does more or less than the request.",
    "B2": "Check the brought code against the coding rules and lessons; list each rule it breaks.",
    "B3": "How to prove the brought code right: the research of the proof method, as for a new tool.",
    "B4": "Does the brought code repeat an existing tool or library? What should it reuse instead? Name each by path.",
    "B5": "The contract of the brought code as it should be: generic, inputs and outputs named.",
    "B6": "ARCHITECTURE.md of the brought code as it is, and what must change, before any change.",
    "B7": "Copy the brought code into src/ as your start. Change only what a failing test or a broken rule needs, and list each "
          "change with the test or rule that asked for it in CHANGES_FROM_BROUGHT.md (the requester reads it).",
}


def review_block(s, st):
    """The review words for this step when the tool came in by 'k review' (s['review'] = the brought code)."""
    if not s.get("review"):
        return []
    w = REVIEW_WORDS.get(st["id"], "The verdict covers the brought code as changed; CHANGES_FROM_BROUGHT.md goes to the requester with it.")
    return [f"\nREVIEW of code that already exists (brought: testlab/{s['review']}): {w}"]


def pull_queue():
    """Open the next tool of testlab/QUEUE.toml when no open tool waits on the builder (V2: the builder never sits idle
    while the tester tests). A tool already in testlab/tools/ is skipped."""
    if not os.path.exists(QUEUE):
        return
    d = os.path.join(TL, "tools")
    busy, load_of = set(), {b: 0 for b in BUILDERS}
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if os.path.exists(spath(os.path.join(d, n))):
            x = load(os.path.join(d, n))
            st = current(x)
            if st and st["who"] == "builder" and not x.get("blocked"):
                busy.add(assignee(x, "builder"))
            if st and not x.get("blocked") and assignee(x, "builder") in load_of:
                load_of[assignee(x, "builder")] += 1      # 8 Dec 09:05Z: every open tool counts, so new tools spread out
    idle = sorted((b for b in BUILDERS if b not in busy), key=lambda b: load_of[b])
    if not idle:
        return
    with open(QUEUE, "rb") as fh:
        q = tomllib.load(fh).get("tool", [])
    for item in q:
        if not os.path.exists(os.path.join(d, item["name"])):
            new(item["name"], os.path.join(TL, item["ask"]), idle[0])
            if item.get("env") == "analysis" and os.path.isdir(os.path.join(d, item["name"], ".keeper")):
                with open(os.path.join(d, item["name"], ".keeper", "env"), "w", encoding="utf-8") as fh:
                    fh.write("analysis\n")       # its tests and checks run in testlab/.venv_analysis (tool_env_bin)
            return


def balance_tester(h, s):
    """A tool whose open step is the tester's goes to the tester with the fewest other tools open at a tester's step, when
    that is fewer than its own tester has (the two testers share the work)."""
    st = current(s)
    if st is None or st["who"] != "tester" or s.get("blocked") or s.get("pinned"):
        return                                         # pinned (7 Dec 20:59Z): STRATEGY's tools keep their own tester
    if batch() is not None:
        return                                         # 8 Dec 14:45Z: the scheduler gives each tool of the batch its own tester
    d = os.path.join(TL, "tools")
    load_of = {w: 0 for w in TESTERS if w not in PINNED_TESTERS}
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        if p != h and os.path.exists(spath(p)):
            x = load(p)
            y = current(x)
            if y and y["who"] == "tester" and not x.get("blocked") and assignee(x, "tester") in load_of:
                load_of[assignee(x, "tester")] += 1
    mine = assignee(s, "tester")
    least = min(load_of, key=lambda w: load_of[w])
    if load_of[least] < load_of.get(mine, 0):          # the tester with fewer open tester's steps takes it
        s.setdefault("crew", {"builder": assignee(s, "builder"), "tester": mine})["tester"] = least
        save(h, s)


def retro(h, s):
    """A finished tool: the builder and the tester each write what cost time on it and send it to Archie at once (the
    owner, 7 Dec 2026, 14:14Z: each new tool makes fewer mistakes than the one before)."""
    tool = os.path.basename(h)
    nums = (f"checks run {len(s['runs'])}, failed {sum(1 for r in s['runs'] if not r['ok'])}, rounds {s['round']}, "
            f"steps {', '.join(f'{k} {v.get(chr(99) + chr(104) + chr(101) + chr(99) + chr(107) + chr(115), 0)}' for k, v in s['steps'].items())}")
    for w in (assignee(s, "builder"), assignee(s, "tester")):
        d = os.path.join(h, ".keeper", "notes")
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, f"retro_{w}.md")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(f"The tool {tool} is finished (all 12 steps). Its numbers: {nums}. The times: {KS} times (with KEEPER_HOME={h}).\n"
                     f"Before your next step, write what cost time or was a mistake on {tool}, one learning per line, each with the file "
                     f"that shows it (the tool's .keeper/hook_log.jsonl and receipts, your answers in ops/{w}/), in "
                     f".claude/agent-memory/{w}/review_{tool}.md, then send it with this one command:\n"
                     f"python3 tools/inbox.py send {w} archie \"learnings: {w} {tool}\" --file .claude/agent-memory/{w}/review_{tool}.md\n"
                     f"A learning about the set-up (sandbox, permissions, the keeper) is marked SET-UP: it goes to the owner, not to the lessons.\n")
        r = subprocess.run([sys.executable, INBOX, "send", "keeper", w, f"{tool}: finished, your learnings", "--file", p],
                           capture_output=True, text=True, cwd=LAB)
        s.setdefault("sent", []).append({"at": now(), "to": w, "subject": "retro", "rc": r.returncode, "out": (r.stdout + r.stderr).strip()[-200:]})


def reopen_queued(tool, locks):
    """The files of a reopen the lab owner queued for this tool (testlab/rulings/drafts/reopen_pending.tsv, run by the flow
    guard's S12) that has not run yet and whose files are still locked; '' when there is none. Same key as flow_guard S12."""
    d = os.path.join(TL, "rulings", "drafts")
    p, donep = os.path.join(d, "reopen_pending.tsv"), os.path.join(d, "reopen_done.tsv")
    if not os.path.exists(p):
        return ""
    done = set()
    if os.path.exists(donep):
        with open(donep, encoding="utf-8", errors="replace") as fh:
            done = {line.rstrip("\n").split("\t", 1)[1] for line in fh if "\t" in line}
    with open(p, encoding="utf-8", errors="replace") as fh:
        rows = [line.rstrip("\n").split("\t") for line in fh if line.strip() and not line.startswith("#")]
    for f in rows:
        dm = re.match(r"\s*ruling\s+([a-z][a-z0-9_]{1,40}__[A-Z][A-Z0-9]{0,3}__\d{8}T\d{6}Z)", f[2]) if len(f) >= 3 else None
        if dm and os.path.exists(os.path.join(d, "refused", dm.group(1) + ".md")):
            continue                                   # as flow_guard S12: a refused draft's reopen never runs, so never queued
        if len(f) >= 3 and f[0] == tool and "ruling" in f[2].lower() and f"{f[0]}|{f[1]}|{f[2][:120]}" not in done \
                and all(x in locks for x in f[1].split(",")):
            return f[1]
    return ""


def notify(h, s, before):
    """Tell the member whose step is now open, through the team's inbox, when it is not the one before. The message is a
    file in the tool's home (.keeper/notes/); a failed send is kept in the state and shown by K tools."""
    st = current(s)
    if st is None and not s.get("retro_sent"):
        s["retro_sent"] = now()
        retro(h, s)
        save(h, s)
    balance_tester(h, s)
    w = "owner" if s.get("blocked") else (assignee(s, st["who"]) if st else "owner")
    if before != "builder" or st is None or st["who"] != "builder":
        pull_queue()
    if st is None and not s.get("blocked"):
        return
    if queued(os.path.basename(h)) and not s.get("blocked"):
        return                                         # 8 Dec 14:45Z: a tool in the scheduler's queue wakes nobody; the
                                                       # scheduler wakes its member when it enters the batch
    if w == "door":
        return                                         # 8 Dec 16:22Z, TESTLAB: the door tick runs X1 itself; the owner got
                                                       # "waits for the owner: step X1" for every finished tool, nothing to do
    if w == "owner" and (s.get("blocked") or not st or st["id"] != "Y1"):
        w = "labowner"                                 # 8 Dec 16:22Z, TESTLAB: , only money
                                                       # live trading go to him; a block or a dispute is the lab owner's.
                                                       # Only Y1 (his yes before real days) still goes to the owner.
    if (role(w) == before and w == "owner") or not os.path.exists(INBOX):
        return                                         # 8 Dec 07:15Z: a member whose next step is its own is told too; its run
                                                       # ends after one step, and with no message the step sat (builder6, B6)
    tool = os.path.basename(h)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    d = os.path.join(h, ".keeper", "notes")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f"{stamp}_{w}.md")
    if w in ("owner", "labowner"):
        who_w = "the owner" if w == "owner" else "the lab owner"
        body = (f"The tool {tool} waits for {who_w}: {s.get('blocked') or 'step ' + (st['id'] if st else 'done')}.\n"
                f"The page: {KS} page (from the team's folder, with KEEPER_HOME={h}).\n")
        subj = f"{tool}: waits for {who_w}"
    elif st:
        body = (f"The tool {tool} is on step {st['id']} ({st['name']}), and it is yours.\n"
                f"1. {KS} take {tool}\n2. {KS} status\n3. Do the step exactly as \"What to do\" says, then {KS} check.\n"
                + ("\nWhat the last check sent back:\n" + "\n".join("- " + x for x in s["failures"]) + "\n" if s.get("failures") else ""))
        subj = f"{tool}: step {st['id']} is yours"
    else:
        return
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(body)
    r = subprocess.run([sys.executable, INBOX, "send", "keeper", w, subj, "--file", p], capture_output=True, text=True, cwd=LAB)
    s.setdefault("sent", []).append({"at": now(), "to": w, "subject": subj, "rc": r.returncode,
                                     "out": (r.stdout + r.stderr).strip()[-200:]})
    save(h, s)


def reopen(h, s, f, file, ruling, by):
    """A locked test opened again for the tester: on the owner's word (by = owner) or in a dispute (by = builder)."""
    fs = [x for x in file.split(",") if x]          # 17:34Z TESTLAB: a ruling may reopen several locked files at once
    s["reopen"] = {"file": file, "files": fs, "ruling": ruling, "at": now(), "return_to": "B7", "closed": None, "by": by,
                   "names_before": test_names(h)[0]}   # (feed_fill_before_build: two real tests on one false premise)
    for x in fs:
        del s["locks"][x]
    s["pos"] = [x["id"] for x in f["step"]].index("T2")
    s.setdefault("snap", {})["T2"] = snapshot(h)   # a step opened again: its writes count from now
    s["steps"]["T2"]["closed"] = None
    s["steps"]["T2"]["checks"] = 0                 # 8 Dec 11:25Z: the checks count again from the reopen (flow guard S5)
    s["failures"] = [("The owner reopened " if by == "owner" else "The builder disputes ") + f"{file}: {ruling}"]
    s["blocked"] = None


def spath(h):
    return os.path.join(h, ".keeper", "state.json")


def load(h):
    if not os.path.exists(spath(h)):
        return {"pos": 0, "steps": {}, "card": {}, "rows": {}, "locks": {}, "round": 1, "failures": [], "blocked": None,
                "runs": [], "stops": {}}
    with open(spath(h), encoding="utf-8") as fh:
        s = json.load(fh)
    # 9 Dec 2026 12:1xZ TESTLAB (labowner note ops/labowner/20261209T120619Z_for_testlab.md): a ruling sent openlog_pack back
    # from B5 to B3 and its B5 review_pending stayed; the hook then refused every B3 command ("That step is not yours") and
    # _review never matched: a deadlock. A pending review of another step than the current one is dropped on load.
    rp = s.get("review_pending")
    if rp:
        try:
            st = current(s)
        except Exception:                          # no flow to read: keep it (never drop on a doubt)
            st = {"id": rp.get("step")}
        if st is None or rp.get("step") != st["id"]:
            s.pop("review_pending")
            s.setdefault("dropped_reviews", []).append(dict(rp, dropped=now()))
    return s


def save(h, s):
    os.makedirs(os.path.join(h, ".keeper"), exist_ok=True)
    tmp = spath(h) + f".tmp{os.getpid()}"          # 8 Dec 2026 21:4xZ TESTLAB: one temp file per process (two savers never share it)
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=1)
    os.replace(tmp, spath(h))
    write_card(h, s)


def needs_review(s, st):
    """Design steps (parts 1 to 7 of the one list) are ticked only after an independent review (design rule of 7 Dec 2026)."""
    return s.get("flow") in ONES and st.get("part", 99) <= 7 and st["who"] in ("builder", "tester")


def tick_reviewed(h, s, f, st):
    """Tick a step the reviewer agreed with (its program check passed before the review), as K check would."""
    s["steps"][st["id"]]["closed"] = now()
    s["failures"] = []
    s["pos"] += 1
    nxt = current(s, f)
    if nxt:
        open_step(h, s, nxt)
    while nxt and auto_step(s, nxt) and not CHECKS[nxt["id"]](h, s):
        s["steps"][nxt["id"]]["closed"] = now()
        receipt(h, s, nxt["id"], "the keeper's own step", True, 0.0, auto_detail(s, nxt))
        s["pos"] += 1
        nxt = current(s, f)
        if nxt:
            open_step(h, s, nxt)
    save(h, s)
    notify(h, s, "")                     # always: the member ended its turn to wait for the review, so it must be woken
    print(f"TICKED step {st['id']} after the review." + (f" Next: step {nxt['id']}, for the {assignee(s, nxt['who']).upper()}." if nxt else ""))
    return 0


def board(h, s):
    """The status page of one tool for the owner: one line per step, passed or not, with its receipt (14:47Z, 14:48Z)."""
    f = flow(s)
    cur = current(s, f)
    out = [f"# {os.path.basename(h)}: status ({now()})", "",
           f"Step list: {s.get('flow', 'flow.toml')}. " + (f"BLOCKED, waits for the owner: {s['blocked']}" if s.get("blocked") else
                                                         "All steps passed: the tool may be used." if cur is None else
                                                         f"Open step: {cur['id']}. The tool may not be used yet."), "",
           "| step | part | what | who | passed | when | receipt |", "|---|---|---|---|---|---|---|"]
    for i, st in enumerate(f["step"]):
        x = s["steps"].get(st["id"], {})
        rs = [r for r in s["runs"] if r["step"] == st["id"]]
        last = rs[-1] if rs else None
        passed = "yes" if x.get("closed") and i < s["pos"] else ("open now" if i == s["pos"] else "no")
        rec = (f"receipts/receipts.parquet row {s['runs'].index(last)}: {last['check']}, {'ok' if last['ok'] else 'NOT ok'}, {last['at']}"
               if last else "none")
        out.append(f"| {st['id']} | {st.get('part', '')} | {st['name']} | {assignee(s, st['who'])} | {passed} | {x.get('closed') or ''} | {rec} |")
    return "\n".join(out) + "\n"


def gate(h):
    """exit 0 only when every step of the tool has passed and it waits for no one: nothing may use the tool before."""
    if not os.path.exists(spath(h)):
        return 1, f"REFUSED: {os.path.basename(h)} is not a tool of the keeper"
    s = load(h)
    st = current(s)
    if s.get("blocked"):
        return 1, f"REFUSED: {os.path.basename(h)} waits for the owner: {s['blocked'][:150]}"
    if st is not None:
        return 1, f"REFUSED: {os.path.basename(h)} has not passed every step (open step {st['id']})"
    return 0, f"PASS: {os.path.basename(h)} passed all {len(s['steps'])} steps; its status page is {os.path.join(h, 'STATUS.md')}"


def write_card(h, s):
    """The card every tool and agent reads: one parquet, rows (kind, key, value)."""
    import polars as pl
    rows = [("answer", k, v) for k, v in s["card"].items()]
    rows += [("lookup", p, json.dumps(r)) for p, r in s["rows"].items()]
    rows += [("step", k, json.dumps(v)) for k, v in s["steps"].items()]
    rows += [("lock", k, v) for k, v in s["locks"].items()]
    pl.DataFrame({"kind": [r[0] for r in rows], "key": [r[1] for r in rows], "value": [str(r[2]) for r in rows]},
                 schema={"kind": pl.Utf8, "key": pl.Utf8, "value": pl.Utf8}).write_parquet(os.path.join(h, "card.parquet"))
    with open(os.path.join(h, "STATUS.md"), "w", encoding="utf-8") as fh:   # for the owner to read (a page, made from the state)
        fh.write(board(h, s))


def receipt(h, s, step, check, ok, secs, detail):
    """One row per check run. (Bootstrap: the lab's own receipt tool is what this trial builds.)"""
    import polars as pl
    s["runs"].append({"step": step, "check": check, "ok": ok, "secs": round(secs, 2), "detail": detail[:300], "at": now(),
                      "round": s["round"]})
    os.makedirs(os.path.join(h, "receipts"), exist_ok=True)
    pl.DataFrame(s["runs"]).write_parquet(os.path.join(h, "receipts", "receipts.parquet"))


def names_ruling(txt, n):
    """True when the text names ruling n: "ruling n", or n in a list or range after "rulings" ("rulings 10, 11 and 12",
    "rulings 10 to 12", "rulings 10-12"). 8 Dec 2026 21:1xZ TESTLAB: the night lab owner's day_recount draft said "rulings
    10, 11 and 12" and "rulings 10 to 12", and k _rule refused it twice (20:49:30Z, 21:10:30Z) for not naming ruling 12."""
    if re.search(r"\bruling\s+" + str(n) + r"\b", txt, flags=re.I):
        return True
    for m in re.finditer(r"\brulings\s+(\d+(?:\s*(?:,|\band\b|\bor\b|\bto\b|\bthrough\b|-|\u2013)\s*\d+)+)", txt, flags=re.I):
        tok = re.findall(r"\d+|\bto\b|\bthrough\b|-|\u2013", m.group(1), flags=re.I)
        got = set()
        for i, t in enumerate(tok):
            if t.isdigit():
                got.add(int(t))
            elif 0 < i < len(tok) - 1 and tok[i - 1].isdigit() and tok[i + 1].isdigit() and int(tok[i + 1]) - int(tok[i - 1]) < 100:
                got.update(range(int(tok[i - 1]), int(tok[i + 1]) + 1))
        if n in got:
            return True
    return False


def ruled_fp(s):
    """What a lab owner ruling, a reopen or a wait changes in a tool's state: its step, its block and its ask (every ruling
    appends to ASK.md, which the card's ask copies). A long k check compares it before and after its step check."""
    return (s.get("pos"), s.get("blocked"), hashlib.sha256(str((s.get("card") or {}).get("ask", "")).encode()).hexdigest()[:16])


def current(s, f=None):
    f = f or flow(s)
    return f["step"][s["pos"]] if s["pos"] < len(f["step"]) else None


KEEPER_OWN = (".keeper/", "receipts/", "card.parquet", "ASK.md", "tests/conftest.py", "STATUS.md", "scratch/v1_")
# scratch/v1_ (16:38Z, TESTLAB, labowner note ops/labowner/20261208T163647Z_for_testlab.md): the V1 judge the keeper runs outside
# writes its jobs there (echo_share judge/recount_real.py l.218); they are the keeper's run, not a step's writes
CACHES = ("__pycache__", ".pytest_cache", ".hypothesis", "mutants", ".ruff_cache")
MAY_WRITE = {"R0": ("READ_BACK.md",), "B1": ("SCOPE.md", "decisions.toml"), "B2": ("answers.toml", "decisions.toml"), "B3": ("answers.toml", "decisions.toml"),
             "B4": ("answers.toml", "decisions.toml"), "B5": ("answers.toml", "decisions.toml"),   # as the hook (15:01Z): decisions from B1
             "B6": ("ARCHITECTURE.md", "decisions.toml"), "J1": ("answers.toml",), "T1": ("answers.toml",), "T2": ("tests/", "judge/", "answers.toml"),
             "B7": ("src/", "proof/", "decisions.toml"), "T3": ("tests/test_extra_", "answers.toml"), "V1": ("answers.toml", "judge/"), "B8": ("ARCHITECTURE.md",)}


def snapshot(h):
    out = {}
    for d, dirs, names in os.walk(h):
        dirs[:] = [x for x in dirs if x not in CACHES]
        for n in names:
            p = os.path.join(d, n)
            rel = os.path.relpath(p, h)
            if not rel.startswith(KEEPER_OWN) and not n.endswith(".pyc"):
                out[rel] = sha(p)
    return out


def written_outside(h, s, st):
    """The enforcer: every file that changed in the tool's home
    since this step opened must be one this step may write, whoever or whatever wrote it (a hook sees only the agent's own
    actions; a script run by the agent is caught here)."""
    snap = s.get("snap", {}).get(st["id"])
    if snap is None:
        return []
    now_ = snapshot(h)
    changed = sorted(f for f in set(snap) | set(now_) if snap.get(f) != now_.get(f))
    ok = MAY_WRITE.get(st["id"], ())
    return [f"{f} changed during step {st['id']}, which may not write it (it writes only: {', '.join(ok) or 'nothing'})"
            for f in changed if not f.startswith(ok)]


def open_step(h, s, st):
    sr = s.setdefault("snap_round", {})
    # 7 Dec 2026 20:05Z, TESTLAB: every opening of a step takes a new snapshot. Before, a step opened again in the same round
    # (speed_check: T2 reopened, then B7 again) kept its old one and blocked the builder for a file the tester had changed.
    s.setdefault("snap", {})[st["id"]] = snapshot(h)
    sr[st["id"]] = s.get("round")
    s["steps"].setdefault(st["id"], {"opened": now(), "closed": None, "checks": 0})
    if st["id"] == "T2":                               # so that "import <module>" finds src/<module>.py wherever pytest starts
        write_conftest(h)


CONFTEST = (
    "import os\nimport sys\n\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), \"src\"))\n"
    "\n\n# The keeper's file. Under mutation testing (KEEPER_MUTATION=1) every property test runs at most 3 examples, whatever\n"
    "# its own @settings says: the suite runs once per mutant, so it must be cheap (7 Dec 2026: compare's 42 tests took 182 s,\n"
    "# 140 s of it in three property tests, and mutmut could not finish in 900 s). The normal run keeps each test's own count.\n"
    "def pytest_collection_modifyitems(config, items):\n"
    "    if os.environ.get(\"KEEPER_MUTATION\") != \"1\":\n        return\n"
    "    # 7 Dec 2026 20:45Z: speed tests time the tool, they catch no planted fault; under mutation they are left out.\n"
    "    items[:] = [it for it in items if not it.name.startswith(\"test_speed_\")]\n"
    "    try:\n        from hypothesis import settings\n    except ImportError:\n        return\n"
    "    for it in items:\n"
    "        f = getattr(it, \"obj\", None)\n"
    "        s = getattr(f, \"_hypothesis_internal_use_settings\", None)\n"
    "        if s is not None:\n"
    "            f._hypothesis_internal_use_settings = settings(s, max_examples=min(s.max_examples, 3), deadline=None)\n")


def write_conftest(h):
    p = os.path.join(h, "tests", "conftest.py")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p) or open(p, encoding="utf-8").read() != CONFTEST:
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(CONFTEST)


def sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def files(h, sub, ext=".py"):
    out = []
    for d, _, names in os.walk(os.path.join(h, sub)):
        if "__pycache__" in d or ".pytest_cache" in d:
            continue
        out += [os.path.join(d, n) for n in sorted(names) if n.endswith(ext)]
    return sorted(out)


def tool_env_bin(cwd):
    """7 Dec 2026 20:50Z (import the desk's analysis packages and make them work): a tool whose
    .keeper/env holds the word "analysis" runs its tests, checks and mutation in testlab/.venv_analysis (alphalens,
    statsmodels, ruptures, vectorbt, quantstats, tick, pyunicorn, shap), so the tools already built keep their own env."""
    d = os.path.abspath(cwd)
    while d.startswith(os.path.join(TL, "tools") + os.sep):
        p = os.path.join(d, ".keeper", "env")
        if os.path.isfile(p) and read(p).strip() == "analysis":
            return os.path.join(TL, ".venv_analysis", "bin")
        d = os.path.dirname(d)
    return ENVBIN


def run(cmd, cwd, timeout=600):
    eb = tool_env_bin(cwd)
    if eb != ENVBIN:
        cmd = [os.path.join(eb, "python") if c == sys.executable else (c.replace(ENVBIN, eb, 1) if c.startswith(ENVBIN + os.sep) else c)
               for c in cmd]
    env = dict(os.environ, ARROW_DEFAULT_MEMORY_POOL="system", PYTHONDONTWRITEBYTECODE="1",
               PATH=eb + ":/opt/homebrew/bin:/usr/bin:/bin")
    t = time.time()
    rc, out = run_group(cmd, cwd, timeout, env)
    return rc, (out if rc != 124 else f"timed out after {timeout} s"), time.time() - t


def run_group(cmd, cwd, timeout, env):
    """(rc, stdout + stderr) of cmd in its own process group; at the time limit the WHOLE group is stopped and rc is 124.
    8 Dec 2026 18:44Z TESTLAB: subprocess.run stops only its child: four runs of flush_list_check's tool, started by the
    test_real_ fixture under a pytest the limit had stopped, kept running with no parent (3.2 GB and one CPU each, 8 to
    56 min old), and every later run was slower for it."""
    import signal
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env, start_new_session=True)
    try:
        o, e = p.communicate(timeout=timeout)
        return p.returncode, o + e
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            p.kill()
        o, e = p.communicate()
        return 124, (o or "") + (e or "")


def hook_log(h, since):
    p = os.path.join(h, ".keeper", "hook_log.jsonl")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    return [r for r in rows if r.get("at", "") >= since and r.get("allowed")]


def sections(text):
    """{heading: body} for '## ' headings."""
    out, head = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            head = line[3:].strip()
            out[head] = []
        elif head is not None:
            out[head].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def locks_changed(h, s):
    bad = [f for f, x in s["locks"].items() if not os.path.exists(os.path.join(h, f)) or sha(os.path.join(h, f)) != x]
    extra = [os.path.relpath(p, h) for p in files(h, "tests") if os.path.relpath(p, h) not in s["locks"]]
    return [f"locked test file changed or gone: {f}" for f in bad] + [f"test file added after the lock: {f}" for f in extra]


def locks_changed_b7(h, s):
    """As locks_changed, except a tests/test_extra_*.py the tester added at T3 (the step allows it): T3 locks it at its own
    check, so a send-back to B7 before that must not refuse it (8 Dec 2026: cutoff stuck at B7 from 7 Dec 17:21Z, its
    builder refused for two test_extra files the send-back itself named). A changed locked file is still refused."""
    return [m for m in locks_changed(h, s) if not (m.startswith("test file added after the lock: ")
                                                   and os.path.basename(m.split(": ", 1)[1]).startswith("test_extra_"))]


# ---------------------------------------------------------------- the checks, one per step: a list of what is missing
def check_B1(h, s):
    p = os.path.join(h, "SCOPE.md")
    if not os.path.exists(p):
        return ["SCOPE.md does not exist"]
    sec = sections(read(p))
    miss = [f"SCOPE.md has no filled section '## {k}'" for k in ("Job", "Not its job", "Who calls it") if not sec.get(k)]
    if sec.get("Job") and len(re.findall(r"[.!?](\s|$)", sec["Job"])) > 1:
        miss.append("'## Job' must be ONE sentence (a second job is a second tool)")
    return miss


def check_B2(h, s):
    rules = set(re.findall(r"^(?:#+[ \t]*)?(R\d+[a-z]?)\.", read(os.path.join(KDIR, "RULES.md")),   # 8 Dec: also the headed
                           flags=re.M))                                                                # R15, R15b, R16
    got = [x.strip() for x in s["card"].get("rules", "").split(",") if x.strip()]
    miss = []
    if len(got) < 3:
        miss.append('K set rules "R..,R..,R..": at least 3 rules that apply to this tool')
    miss += [f"rule {x} is not in the rules page" for x in got if x not in rules]
    les = s["card"].get("lessons", "")
    if not les:
        miss.append('K set lessons "CL..,TL..": ids from the lessons pages (K status lists them), or "none: why"')
    elif not les.lower().startswith("none:"):
        known = set(lessons())
        miss += [f"lesson {x.strip()} is not in the lessons register" for x in les.split(",") if x.strip() not in known]
    return miss


def check_B3(h, s):
    f = flow(s)
    miss, log = [], hook_log(h, s["steps"]["B3"]["opened"])
    seen = {
        "lab_tools": any("where_v2" in r["what"] or "INDEX.md" in r["what"] or "TOOLS_INDEX" in r["what"] for r in log),
        "shared_base": any(re.search(r"/k base\b", r["what"]) for r in log),
        "libraries": any(re.search(r"/k libs\b", r["what"]) for r in log),
        "outside": any(r["tool"] in ("WebSearch", "WebFetch") for r in log),
    }
    seen["proof"] = seen["outside"]
    for p in f.get("places", PLACES):
        r = s["rows"].get(p)
        if not r:
            miss.append(f"no look-up row for '{p}'")
            continue
        if not seen[p]:
            miss.append(f"'{p}': no search was run for it in this step (the hook's log shows none)")
        if p == "libraries" and r["decision"] in ("have", "adapt"):
            mods = [m for m in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", r["found"]) if importlib.util.find_spec(m)]
            if not mods:
                miss.append("'libraries' says have/adapt but 'found' names no module installed in the lab's environment")
    links = set(re.findall(r"https?://\S+", " ".join(s["rows"].get(p, {}).get("found", "") for p in ("outside", "proof"))))
    if len(links) < f.get("links_min", 0):
        miss.append(f"the rows outside and proof name {len(links)} link(s); at least {f['links_min']} (how others build it AND prove it)")
    return miss


def check_B4(h, s):
    v = s["card"].get("imports", "")
    if not v:
        return ['K set imports "<module>,<module>" (or "none: why")']
    if v.lower().startswith("none:"):
        lib = s["rows"].get("libraries", {})
        return ["step B3 found a library to use, so imports cannot be none"] if lib.get("decision") in ("have", "adapt") else []
    mods = [m.strip() for m in v.split(",") if m.strip()]
    # 7 Dec 21:40Z: a lab module (guard_v9g, the big table reader, another lab tool) is named by its absolute path; it must exist
    labm = [m for m in mods if m.startswith("/")]
    mods = [m for m in mods if not m.startswith("/")]
    bad = [f"lab module {m}: not an existing absolute path" for m in labm if not os.path.exists(m)]
    if bad:
        return bad
    if not mods:
        return []
    if tool_env_bin(h) != ENVBIN:                      # 7 Dec 20:55Z: an analysis tool's modules are looked up in its own env
        rc, out, _ = run([sys.executable, "-c", "import importlib.util, sys; print(' '.join(m for m in sys.argv[1:] "
                          "if not importlib.util.find_spec(m)))"] + mods, h, 60)
        missing = out.split() if rc == 0 else mods
        return [f"module '{m}' is not installed in the tool's environment ({tool_env_bin(h)})" for m in missing]
    return [f"module '{m}' is not installed in the lab's environment" for m in mods if not importlib.util.find_spec(m)]


def check_B5(h, s):
    c = s["card"]
    miss = [f'K set {k} "..." is missing' for k in ("command", "input", "output_row", "key_columns", "receipt_fields") if not c.get(k)]
    if c.get("command") and "src/" not in c["command"]:
        miss.append("the command must run a file under src/")
    if c.get("input") and c.get("output_row") and "parquet" not in (c["input"] + c["output_row"]).lower():
        miss.append("input and output are parquet (rule R3): say so in input or output_row")
    if s.get("flow") in ONES and not re.match(r"(yes|no):\s*\S", c.get("real_days", ""), flags=re.I):
        miss.append("real_days = 'yes: <which days, from where>' or 'no: <why it reads no real day>'")
    return miss


def real_days(s):
    return s["card"].get("real_days", "").lower().startswith("yes")


def owner_needed(s):
    """Steps 3 and 7 need the owner's own yes (the owner, 7 Dec 2026, 14:47Z) for a strategy tool and for any tool on real
    days. A test-lab check tool on no real day has the owner's ask as its target (a queued order)."""
    return real_days(s) or (s.get("crew") or {}).get("builder", "").startswith("strategy")


def lab_owner_ruling(text):
    """A ruling kept by k _rule whose heading says it is the lab owner's: the lab owner defines meanings and only money and live
    trading go to the owner, so it needs no owner message. Owner message ids are no longer written in lab files; an older ruling
    that cites one is still taken."""
    first = text.split("\n", 1)[0].lower()
    return ("ruling on" in first and "(lab owner)" in first) or bool(re.search(r"cmsg_\w{20,}", text))


def check_decisions(h, s):
    """Every design decision (a threshold, which inputs, a window, a sort) names its source: a judge receipt (receipts row R<n>
    that passed, at J1, T2 or V1) or the owner's message id (cmsg_...). A test-lab check tool on no real day may also name
    its ask (ask: <the line>), as ordered on 7 Dec 2026."""
    p = os.path.join(h, "decisions.toml")
    if not os.path.exists(p):
        return ["decisions.toml is missing: one [[decision]] per design decision (what, value, source)"]
    try:
        with open(p, "rb") as fh:
            rows = tomllib.load(fh).get("decision", [])
    except tomllib.TOMLDecodeError as e:
        return [f"decisions.toml is not valid TOML: {e}"]
    miss = [] if rows else ["decisions.toml holds no [[decision]]"]
    for n, r in enumerate(rows, 1):
        src = str(r.get("source", "")).strip()
        if "ruling: testlab/rulings/" in src:          # "cmsg_..., ruling: testlab/rulings/x.md": the ruling is the source
            src = src[src.index("ruling: testlab/rulings/"):].rstrip(" ,;.")
        if not r.get("what") or "value" not in r:
            miss.append(f"decision {n}: what and value are both needed")
        m = re.fullmatch(r"R(\d+)", src)
        if m:
            i = int(m.group(1))
            if i >= len(s["runs"]) or not s["runs"][i]["ok"] or s["runs"][i]["step"] not in ("J1", "T2", "V1"):
                miss.append(f"decision {n} ({r.get('what')}): {src} is not a passed judge receipt (J1, T2 or V1)")
        elif re.fullmatch(r"cmsg_\w{20,}", src):
            pass
        elif src.startswith("ask:") and len(src) > 8 and not owner_needed(s):
            pass
        elif (src.startswith("ruling: testlab/rulings/") and os.path.isfile(rf := os.path.join(LAB, src.split(":", 1)[1].strip().split()[0]))
              and (not owner_needed(s) or lab_owner_ruling(read(rf)))):
            pass                                      # the keeper's technical ruling on a dispute (the owner, 16:20Z: never ask him), or a
                                                      # lab owner ruling citing the owner's word (8 Dec 2026 06:50Z: the lab owner defines)
        else:
            # 8 Dec 2026: the message now names every source the check accepts (midnight_gap_check's builder blocked at B6,
            # not knowing a lab owner ruling is one)
            miss.append(f"decision {n} ({r.get('what')}): no source. Name a judge receipt (R<n>), the owner's message id (cmsg_...)"
                        + (", or a lab owner ruling that cites the owner's message: 'ruling: testlab/rulings/<tool>_<n>.md' "
                           "(ask the lab owner for one with K block)" if owner_needed(s) else
                           ", 'ask: <the line of ASK.md>', or 'ruling: testlab/rulings/<tool>_<n>.md'"))
    if not miss:
        import polars as pl
        pl.DataFrame([{"what": str(r["what"]), "value": str(r["value"]), "source": str(r["source"])} for r in rows]).write_parquet(
            os.path.join(h, "receipts", "decisions.parquet"))
    return miss


def check_J1(h, s):
    """The judge, defined and stamped: from here on its fields never change (answers are read for the open step only)."""
    c = s["card"]
    miss = check_T1(h, s)
    for k in ("measure", "chance_line", "halves", "target_source", "judge"):
        if not c.get(k):
            miss.append(f"{k} is missing")
    if real_days(s) and c.get("halves", "").upper().startswith("N/A"):
        miss.append("the tool reads real days (B5), so the verdict runs on both halves: halves = 'Oct-Dec 2025 // Jan-Mar 2026' "
                    "for a tool on the research stores; a tool that reads other real days (the recorder's sealed hours, the "
                    "kept built days) splits its own real days in two by time: halves = '<first stretch> // <second stretch>', "
                    "each with its first and last day (rulings midnight_gap_check_4, btc_catch_rate_3)")
    # 8 Dec 2026 19:4xZ TESTLAB (midnight_gap_check blocked at J1: its target is the lab owner's design, which the owner's messages
    # AA5rd and TefRD start but do not define, so naming them would be a false source; and 'ask' is refused on a real-day tool).
    # : the lab owner defines, the abilities implement
    # 11:11Z: only money and live trading go to him. So, as for the design decisions at B6, a lab owner ruling of this tool
    # that cites the owner's message may be the target's source.
    ts = c.get("target_source") or ""
    mr = re.fullmatch(r"ruling: testlab/rulings/(" + re.escape(os.path.basename(os.path.abspath(h))) + r"_\d+\.md)", ts)
    rp = os.path.join(TL, "rulings", mr.group(1)) if mr else ""
    ruling_ok = bool(mr) and os.path.isfile(rp) and lab_owner_ruling(read(rp))
    if ts and not (re.fullmatch(r"cmsg_\w{20,}|ask", ts) or ruling_ok):
        miss.append("target_source is the owner's message id (cmsg_...), 'ask', or a lab owner ruling of this tool that cites the "
                    "owner's message: 'ruling: testlab/rulings/<tool>_<n>.md'" + (f" ({rp} is not there or cites no cmsg_)" if mr else ""))
    if owner_needed(s) and ts == "ask":
        miss.append("a tool on real days needs its target defined by the owner's own message (target_source = 'cmsg_...') or by a "
                    "lab owner ruling of this tool that cites it (target_source = 'ruling: testlab/rulings/<tool>_<n>.md'; ask the "
                    "lab owner for one with K blocked)")
    if c.get("judge", "tests") != "tests":
        if not re.match(r"judge/\w+\.py", c["judge"]):
            miss.append("judge = 'tests' (the locked tests are the judge) or 'judge/<name>.py: <what it scores>'")
        for k in ("judge_line", "chance_band"):
            if not re.fullmatch(r"-?[\d.]+(,-?[\d.]+)?", c.get(k, "")):
                miss.append(f"{k} is a number ('judge_line' = the least a planted list must score; 'chance_band' = 'lo,hi' for a shuffled list)")
    if not miss:
        c["judge_stamped"] = now()
        c["judge_sha"] = hashlib.sha256(json.dumps({k: c.get(k) for k in FIELDS["J1"]}, sort_keys=True).encode()).hexdigest()[:16]
    return miss


def judge_run(h, s, kind):
    """Run the judge on a planted or shuffled list (T2) or on the tool's real output (V1); the score is the mean of the
    column 'score' (or 'ok') of the parquet it names."""
    import polars as pl
    cmd = s["card"].get(kind, "")
    if not re.match(r"python3? (-B )?judge/\w+\.py", cmd):
        return None, (f"{kind} = 'python3 judge/<name>.py ...' (it writes receipts/{kind.upper()}.parquet with a column score or ok). "   # 17:29Z TESTLAB: 5 V1 blocks asked this
                      "The tool needs no ok column: you write the judge (judge/recount_real.py runs the card's command on the half's "
                      "real days, a scratch copy for a tool that writes a live store, recounts the stamped measure, one row per check "
                      "with ok); see the V1 step text. Settled by rulings change_points_4 and what_matters_3: not a question.")
    out_p = os.path.join(h, "receipts", f"{kind.upper()}.parquet")
    if os.path.exists(out_p):
        os.remove(out_p)
    rc, out, secs = run([sys.executable, "-B"] + cmd.split()[1:] + [out_p], h, 900)
    if rc != 0 or not os.path.exists(out_p):
        receipt(h, s, s["card"].get("_step", ""), f"judge {kind}", False, secs, out[-250:])
        return None, f"{kind}: the judge did not run or wrote no {os.path.relpath(out_p, h)} (exit {rc}): {out.strip()[-300:]}"
    d = pl.read_parquet(out_p)
    col = "score" if "score" in d.columns else "ok" if "ok" in d.columns else None
    if col is None or d.height == 0:
        return None, f"{kind}: {os.path.relpath(out_p, h)} has no rows or no column score / ok"
    m = d.select(pl.col(col).cast(pl.Float64).mean()).item()
    v = float(m) if m is not None else 0.0
    return (v, secs), ""


def v1_key(h, s):
    """The V1 judge run's identity: the code (src, tests), every judge file and the two commands."""
    import hashlib
    d = hashlib.sha256(code_hash(h).encode())
    for p in sorted(files(h, "judge")):
        d.update(p.encode()); d.update(open(p, "rb").read())
    d.update((s["card"].get("real_first", "") + "|" + s["card"].get("real_second", "")).encode())
    return d.hexdigest()[:16]


def check_Y1(h, s):
    if Y1_OFF or not owner_needed(s):                  # Y1 removed by the owner (see Y1_OFF)
        return []
    for p in (os.path.join(TL, "owner_yes", os.path.basename(h) + ".txt"), os.path.join(h, ".keeper", "owner_yes.txt")):
        if os.path.exists(p) and re.search(r"cmsg_\w{20,}", read(p)):   # the first is written by the owner himself (TextEdit)
            return []
    return ["the owner's yes is not there yet (the owner's session writes it: testlab/k _yes <tool> <his message id> \"<his words>\")"]


def check_V1(h, s):
    if not real_days(s):
        return []
    if s.get("verdict_failed"):
        return [f"A FAIL stays a FAIL: {s['verdict_failed']}"]
    miss = []
    outside = None
    if not guard_log_writable():                       # 8 Dec 2026 14:17Z, TESTLAB: as test_real_ at B7 (trade_sim's V1 block):
        rr = os.path.join(h, ".keeper", "v1_run.json")  # a judge that reads the lab's prices opens the guard's log on
        key = v1_key(h, s)                              # WDBLACK, which a member's sandbox may not write; the keeper's
        r0 = json.load(open(rr)) if os.path.exists(rr) else {}   # runner (real_runner.py) runs it outside and leaves
        if r0.get("key") != key:                        # .keeper/v1_run.json for this exact code, judge and commands
            with open(os.path.join(h, ".keeper", "v1_run_request"), "w") as fh:
                json.dump({"key": key, "real_first": s["card"].get("real_first", ""),
                           "real_second": s["card"].get("real_second", "")}, fh)
            return ["WAIT: the V1 judge is run by the keeper outside the sandbox (the guard's open log): asked now, ready "
                    "within about 15 minutes; the runner wakes you, then k check again (a wait, not a failed round)"]
        outside = r0.get("results", {})
    for kind in ("real_first", "real_second"):
        if outside is not None:
            o = outside.get(kind) or {}
            r, err = ((o["v"], o.get("secs", 0)), "") if o.get("v") is not None else (None, o.get("err") or f"{kind}: no result")
        else:
            r, err = judge_run(h, s, kind)
        if r is None:
            miss.append(err)
            continue
        v, secs = r
        line = float(s["card"].get("judge_line", "1").split(",")[0]) if s["card"].get("judge", "tests") != "tests" else 1.0
        ok = v >= line
        receipt(h, s, "V1", f"verdict on real days, {kind}", ok, secs, f"score {v:.4f}, line {line}")
        if not ok:
            s["verdict_failed"] = f"{kind}: score {v:.4f} below the stamped line {line}"
            s["blocked"] = f"V1: FAIL on real days ({s['verdict_failed']}). A FAIL stays a FAIL; the owner reads it."
            miss.append(s["verdict_failed"])
    return miss


def check_B6(h, s):
    return check_architecture(h, s) + (check_decisions(h, s) if s.get("flow") in ONES else [])


def check_architecture(h, s):
    p = os.path.join(h, "ARCHITECTURE.md")
    if not os.path.exists(p):
        return ["ARCHITECTURE.md does not exist"]
    text, tpl = read(p), read(TEMPLATE)
    want = [line[3:].split("(")[0].strip() for line in tpl.splitlines() if re.match(r"## \d+\. ", line)]
    have = [line[3:].split("(")[0].strip() for line in text.splitlines() if re.match(r"## \d+\. ", line)]
    miss = []
    if have != want:
        gone = [w for w in want if w not in have]
        miss.append("the 20 section headings of the template must all be there, in order" + (f"; missing: {gone}" if gone else "; order differs"))
    if "<!--" in text:
        miss.append("a comment block of the template is still there")
    tpl_lines = {line.strip() for line in tpl.splitlines() if "<" in line and ">" in line and len(line.strip()) > 12}
    left = [line.strip()[:60] for line in text.splitlines() if line.strip() in tpl_lines]
    if left:
        miss.append(f"{len(left)} template line(s) with a <placeholder> are unfilled, first: {left[0]!r}")
    sec = sections(text)
    empty = [k for k, v in sec.items() if re.match(r"\d+\. ", k) and not v]
    if empty:
        miss.append(f"empty section(s): {empty} (fill, or write 'N/A: why')")
    return miss


def check_T1(h, s):
    claims = [c.strip() for c in s["card"].get("claims", "").split("//") if c.strip()]
    return [] if len(claims) >= 3 else ['K set claims "<claim> // <claim> // <claim>": at least 3 things the tool promises']


def test_names(h):
    names, hyp = [], False
    for p in files(h, "tests"):
        src = read(p)
        hyp = hyp or "hypothesis" in src
        try:
            names += [n.name for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
        except SyntaxError as e:
            names.append(f"SYNTAX ERROR in {os.path.basename(p)}: {e}")
    return names, hyp


def home_files(h):
    """Every file in a tool's home outside the keeper's own folders and caches."""
    out = set()
    for root, dirs, fs in os.walk(h):
        dirs[:] = [d for d in dirs if d not in CACHES and d not in (".keeper", "receipts", ".git")]
        out.update(os.path.relpath(os.path.join(root, f), h) for f in fs)
    return {x for x in out if not x.startswith("scratch/v1_")}   # 16:38Z: the keeper's own V1 judge runs (a test run in the
                                                                   # meantime removed echo_share's out_11..16 as left behind)


def pytest(h, k=None, timeout=300):
    if k is None and not guard_log_writable():      # 8 Dec: real tests then run in the keeper's runner (run_real_tests)
        k = "not test_real_"
    cmd = [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"] + (["-k", k] if k else [])
    before = home_files(h)
    rc, out, secs = run(cmd, h, timeout)
    left = sorted(home_files(h) - before)
    for x in left:                                     # : they clean up after themselves (rule R16)
        try:
            os.remove(os.path.join(h, x))
        except OSError:
            pass
    if left:
        out = (f"LEFT BEHIND by the tests and removed by the keeper (rule R16: tests write only in pytest's tmp_path): "
               f"{', '.join(left[:10])}" + (" ..." if len(left) > 10 else "") + "\n") + out   # first, so the summary stays the last line
    m = re.search(r"(\d+) passed", out)
    f = re.search(r"(\d+) (failed|error)", out)
    return rc, int(m.group(1)) if m else 0, bool(f) or rc not in (0, 5), out, secs


def junit(p):
    """(test name, passed, message) for each test of a pytest junit file; a parametrized test counts once per case."""
    import xml.etree.ElementTree as ET
    if not os.path.exists(p):
        return []
    out = []
    for c in ET.parse(p).getroot().iter("testcase"):
        bad = c.find("failure") if c.find("failure") is not None else c.find("error")
        if c.find("skipped") is not None:
            continue
        out.append((c.get("name", ""), bad is None, "" if bad is None else (bad.get("message") or "")))
    return out


def check_reopen(h, s):
    """A locked test reopened on the owner's word: only that file may change; then it is locked again."""
    r = s["reopen"]
    names, hyp = test_names(h)
    miss = [n for n in names if n.startswith("SYNTAX")]
    rfs = r.get("files") or [r["file"]]
    added = [os.path.relpath(p, h) for p in files(h, "tests") if os.path.relpath(p, h) not in s["locks"] and os.path.relpath(p, h) not in rfs]
    # 8 Dec 2026 11:30Z (predict_check blocked at T2): a ruling's NEW contract gets its tests in a new tests/test_<name>.py, as in
    # any later round; the reopen takes them too. They must fail on the code as it is (the builder has not built it yet).
    new_tests = [f for f in added if f.startswith("tests" + os.sep) and os.path.basename(f).startswith("test_") and f.endswith(".py")]
    miss += [f"only {r['file']} was reopened, and new tests go in tests/test_<name>.py; this file is not one: {f}"
             for f in added if f not in new_tests]
    miss += [m for m in locks_changed(h, s) if "added after the lock" not in m]
    miss += [f"no test named test_{k}_* any more" for k in KINDS if not any(n.startswith(f"test_{k}_") for n in names)]
    gone_ok = ruled_lines(h, "tests withdrawn")     # a kept lab owner ruling may withdraw named tests ("tests withdrawn: a, b")
    miss += [f"a reopened file may change a test, never drop one: {n} is gone" for n in r.get("names_before", [])
             if n not in names and n not in gone_ok and n.split("::")[-1] not in gone_ok]
    if not miss and new_tests:
        k = None if guard_log_writable() else "not test_real_"
        rc, out, secs = run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"] + new_tests + (["-k", k] if k else []), h, 300)
        passed = int(m.group(1)) if (m := re.search(r"(\d+) passed", out)) else 0
        receipt(h, s, "T2", "the reopen's new tests fail on the old code", passed == 0 and rc not in (0, 5), secs, out[-200:])
        if rc == 5:
            miss.append(f"the new files {new_tests} hold only real tests, which this check cannot run: add at least one test of "
                        f"the new contract that does not need the guard and fails on the old code")
        elif passed or rc == 0:
            miss.append(f"{passed} new test(s) in {new_tests} pass on the old code: a test of the new contract must fail before "
                        f"the builder changes the code")
    if not miss:
        rc, passed, failed, out, secs = pytest(h)
        receipt(h, s, "T2", f"reopened test {r['file']} runs", True, secs, out.strip().splitlines()[-1][:200] if out.strip() else "")
        for x in rfs:
            if os.path.exists(os.path.join(h, x)):     # a file a ruling withdrew whole is gone: nothing to lock
                s["locks"][x] = sha(os.path.join(h, x))
        for f_ in new_tests:
            s["locks"][f_] = sha(os.path.join(h, f_))
        s.setdefault("rulings", []).append(r)
        s["reopen"] = None
    return miss


def check_T2(h, s):
    if s.get("reopen"):
        return check_reopen(h, s)
    names, hyp = test_names(h)
    miss = [n for n in names if n.startswith("SYNTAX")]
    for k in KINDS:
        if not any(n.startswith(f"test_{k}_") for n in names):
            miss.append(f"no test named test_{k}_*")
    if not hyp:
        miss.append("test_property_* must use hypothesis (random inputs)")
    if not any(n.startswith("test_cutoff_") for n in names) and not s["card"].get("cutoff", "").lower().startswith("n/a:"):
        miss.append('no test_cutoff_* (or K set cutoff "N/A: why")')
    one = s.get("flow") in ONES
    if one and not s["card"].get("chance_line", "").upper().startswith("N/A") and not any(n.startswith("test_chance_") for n in names):
        miss.append("no test_chance_* (J1 named a chance line: a shuffled input must sit at it)")
    if one and s["card"].get("judge", "tests") != "tests" and not miss:
        s["card"]["_step"] = "T2"
        lo_hi = [float(x) for x in s["card"]["chance_band"].split(",")]
        line = float(s["card"]["judge_line"])
        for kind, good in (("judge_planted", lambda v: v >= line), ("judge_shuffled", lambda v: lo_hi[0] <= v <= lo_hi[-1])):
            r, err = judge_run(h, s, kind)
            if r is None:
                miss.append(err)
                continue
            v, secs = r
            receipt(h, s, "T2", f"the judge proven: {kind}", good(v), secs, f"score {v:.4f}; line {line}, chance band {lo_hi}")
            if not good(v):
                miss.append(f"{kind} scored {v:.4f}: " + (f"below the stamped line {line}" if kind == "judge_planted" else f"outside the chance band {lo_hi}"))
    if miss:
        return miss
    old = s.get("locks") or {}
    same = bool(old) and s.get("locks_round", 0) == s.get("round", 1) and bool(files(h, "src"))   # 8 Dec 2026 (old_day_part_swap,
    # ruling 4: back to B4, "no test changes"; T2 came again with the B7 code there, and "tests fail before the code exists" could
    # never pass): in the same round, with the code there, the locks stand when no locked test changed; a new test file is judged
    # as in a later round (it must fail on the code as it is)
    if old and (s.get("locks_round", 0) < s.get("round", 1) or same):   # 8 Dec 2026, lab owner: a LATER round judges only its NEW test files (the
        cur = {os.path.relpath(p, h): sha(p) for p in files(h, "tests") + files(h, "judge")}   # locked ones pass on the old code by design)
        changed = [x for x in old if x in cur and cur[x] != old[x]]
        if changed:
            return [f"a locked test changed without a reopen: {x}" for x in changed]
        new = [x for x in cur if x not in old and x.endswith(".py") and os.path.basename(x).startswith("test_")]
        if not new:
            if same:
                receipt(h, s, "T2", "the locked tests stand (same round, none changed, the code is there)", True, 0.0,
                        f"{len(old)} locked files, locked in round {s.get('locks_round')}")
                return []
            if str(s.get("round", 1)) in ruled_lines(h, "no new tests in round"):   # a lab owner ruling: this round changes no
                receipt(h, s, "T2", "the locked tests stand (a ruling: no new tests this round)", True, 0.0,   # contract (renames,
                        f"{len(old)} locked files, round {s.get('round')}")                                    # withdrawals, judge)
                return []
            return ["no new test file this round: the new contract's tests go in a new tests/test_<name>.py"]
        k = None if guard_log_writable() else "not test_real_"
        rc, out, secs = run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"] + new + (["-k", k] if k else []), h, 300)
        passed = int(m.group(1)) if (m := re.search(r"(\d+) passed", out)) else 0
        if rc == 5:
            return [f"the new files {new} hold only real tests, which this check cannot run: add at least one test of the new contract "
                    f"that does not need the guard (made-up input is fine beside the real ones) and fails on the old code"]
        receipt(h, s, "T2", "the new tests fail on the old code", passed == 0 and rc != 0, secs, out[-200:])
        if passed or rc == 0:
            return [f"{passed} new test(s) pass on the old code: a test of the new contract must fail before the builder changes the code"]
        s["locks"] = cur
        s["locks_round"] = s.get("round", 1)
        s["card"]["pass_lines"] = json.dumps(flow(s)["pass_lines"])
        s["card"]["pass_lines_stamped"] = now()
        return []
    rc, passed, failed, out, secs = pytest(h)
    receipt(h, s, "T2", "tests fail before the code exists", passed == 0 and rc != 0, secs, out[-200:])
    if passed or rc == 0:
        return [f"{passed} test(s) pass although there is no code yet: a test that passes on nothing tests nothing"]
    s["locks"] = {os.path.relpath(p, h): sha(p) for p in files(h, "tests") + files(h, "judge")}
    s["locks_round"] = s.get("round", 1)
    s["card"]["pass_lines"] = json.dumps(flow(s)["pass_lines"])
    s["card"]["pass_lines_stamped"] = now()
    return []


READS = ("read_parquet", "read_table", "scan_parquet", "open_numbers", "open_table")   # ParquetFile opens only the footer: fine per file


# 9 Dec 2026 TESTLAB (labowner note 20261209T042741Z, sequence_reader_v0_18 rulings 8 and 9): a tool's own settings file of
# paths (settings.json) is configuration, not data, so R15b lets its json.load pass like a store's metadata.
META_JSON = re.compile(r"(^|[/\\])(index|FORMAT|settings|manifest[^/]*|RELEASE_[^/]*|[^/]*REPORT[^/]*|[^/]*meta[^/]*)\.json$", re.I)
# 8 Dec 2026 (labowner note ops/labowner/20261208T165538Z_for_testlab.md): R15b is about data tables; a lab3 part's index.json
# (read as stored, copied byte for byte) and feed_refill's REFILL_REPORT_<day>.json are a store's metadata and a tool's report


def scan_speed(h):
    """Rule R15 (read and write as fast as possible), what a parser can see in src/: a parquet read
    that names no columns, a read inside a loop, a Python loop over rows."""
    miss = []
    # 9 Dec 2026 TESTLAB (sequence_reader_v0_18 B7 block, ruling 10): guard_v9g reads ONE file of ONE allowed coin-day per call and
    # has no many-file read; reading around it is refused (R12). So its open_numbers / open_table in a loop over days or files is
    # not the R15 "several files in ONE call" fault. The names the guard module is imported as, in any file of src/:
    g_mods, g_funcs = set(), set()
    for p in files(h, "src"):
        try:
            t0 = ast.parse(read(p))
        except SyntaxError:
            continue
        for n in ast.walk(t0):
            if isinstance(n, ast.Import):
                g_mods |= {(a.asname or a.name).split(".")[-1] for a in n.names if a.name.split(".")[-1] == "guard_v9g"}
            elif isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[-1] == "guard_v9g":
                g_funcs |= {a.asname or a.name for a in n.names}

    def guard_read(c):
        f = c.func
        if isinstance(f, ast.Name):
            return f.id in g_funcs
        if isinstance(f, ast.Attribute):
            v = f.value
            return (isinstance(v, ast.Name) and v.id in g_mods) or (isinstance(v, ast.Attribute) and v.attr in g_mods)
        return False
    for p in files(h, "src"):
        rel = os.path.relpath(p, h)
        try:
            tree = ast.parse(read(p))
        except SyntaxError:
            continue                                   # scan_code reports it
        loops = [n for n in ast.walk(tree) if isinstance(n, (ast.For, ast.While, ast.comprehension, ast.ListComp, ast.DictComp, ast.GeneratorExp))]
        in_loop = {id(c) for lp in loops for c in ast.walk(lp) if c is not lp}
        meta_in = set()                                # 8 Dec 2026 (old_day_part_swap B7, labowner note 165538Z): a json read
        for fdef in [x for x in ast.walk(tree) if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))]:   # in a function
            if any(isinstance(c, ast.Constant) and isinstance(c.value, str) and META_JSON.search(c.value) for c in ast.walk(fdef)):
                meta_in |= {id(c) for c in ast.walk(fdef)}   # that names a store's metadata or a tool's report is not data
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call):
                continue
            fn = n.func.attr if isinstance(n.func, ast.Attribute) else n.func.id if isinstance(n.func, ast.Name) else ""
            kw = {k.arg for k in n.keywords}
            if fn in ("iterrows", "itertuples"):
                miss.append(f"{rel}:{n.lineno}: {fn}() loops over rows in Python (rule R15: whole columns at once)")
            if fn == "apply" and any(k.arg == "axis" and isinstance(k.value, ast.Constant) and k.value.value in (1, "columns") for k in n.keywords):
                miss.append(f"{rel}:{n.lineno}: apply(axis=1) loops over rows in Python (rule R15)")
            if fn in ("read_parquet", "read_table", "scan_parquet") and "columns" not in kw and not (fn == "scan_parquet"):
                miss.append(f"{rel}:{n.lineno}: {fn}() reads every column: name the columns it needs (columns=..., rule R15)")
            if (fn in ("read_csv", "read_json", "loadtxt", "genfromtxt", "read_table_csv") or (fn == "load" and isinstance(n.func, ast.Attribute)
                    and isinstance(n.func.value, ast.Name) and n.func.value.id == "json")) and not (fn in ("load", "read_json") and id(n) in meta_in):
                miss.append(f"{rel}:{n.lineno}: {fn}() reads data from text: data is parquet only; a text source is turned into "
                            f"parquet once, at the door (rule R15b). A json that is a store's own metadata or another tool's "
                            f"report is not data: name it in the same function (index.json, FORMAT.json, manifest*.json, "
                            f"RELEASE_*.json, *REPORT*.json, *meta*.json)")
            if fn in READS and id(n) in in_loop and not (fn in ("open_numbers", "open_table") and guard_read(n)):
                miss.append(f"{rel}:{n.lineno}: {fn}() inside a loop: read each input once, and several files in ONE call (pyarrow.dataset.dataset(paths) or read_table on the list), which reads them in parallel (rule R15)")
        for fdef in [x for x in ast.walk(tree) if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))]:
            seen = {}                                  # R15b: the same source read twice in one function
            for n in ast.walk(fdef):
                if isinstance(n, ast.Call) and (n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")) in READS and n.args:
                    key = ast.dump(n.args[0])
                    if guard_read(n):                  # 9 Dec (ruling 10): a guard read's file is its arguments together:
                        # open_table (coin, day, layer), open_numbers (path, coin, day); the first alone is not the file
                        key = ast.dump(ast.Tuple(elts=list(n.args[:3]) + [k.value for k in n.keywords if k.arg == "layer"], ctx=ast.Load()))
                    if key in seen:
                        miss.append(f"{rel}:{n.lineno}: the same source is read again in {fdef.name}() (first at line {seen[key]}): "
                                    f"read it once and make every output from that read (rule R15b)")
                    seen.setdefault(key, n.lineno)
    return miss


def scan_code(h):
    """What a parser can see in src/: text outputs, coin names, dates, machine paths."""
    miss = []
    for p in files(h, "src"):
        rel = os.path.relpath(p, h)
        try:
            tree = ast.parse(read(p))
        except SyntaxError as e:
            miss.append(f"{rel}: does not compile: {e}")
            continue
        for n in ast.walk(tree):                       # R3 is about what the tool WRITES: a tool may read documents and text
            if isinstance(n, ast.Call):
                fn = n.func.attr if isinstance(n.func, ast.Attribute) else n.func.id if isinstance(n.func, ast.Name) else ""
                mode = next((a.value for a in n.args[1:2] if isinstance(a, ast.Constant)), None) or next(
                    (k.value.value for k in n.keywords if k.arg == "mode" and isinstance(k.value, ast.Constant)), "r")
                writes = fn in ("write_csv", "write_json", "write_ndjson", "to_csv", "to_json", "write_text", "savetxt", "dump") or (
                    fn == "open" and isinstance(mode, str) and any(c in mode for c in "wax"))
                for a in list(n.args) + [k.value for k in n.keywords]:
                    if writes and isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.lower().endswith(TEXT_OUT):
                        miss.append(f"{rel}:{n.lineno}: writes a text file {a.value!r} (rule R3: parquet only)")
                if writes and fn in ("write_csv", "write_json", "write_ndjson", "to_csv", "to_json", "savetxt"):
                    miss.append(f"{rel}:{n.lineno}: writes text with {fn}() (rule R3: parquet only)")
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                v = n.value
                if re.fullmatch(r"(%s)(USDT|USD)?" % "|".join(COINS), v):
                    miss.append(f"{rel}:{n.lineno}: a coin name {v!r} in the code (rule R7)")
                if re.search(r"\b20(25|26)[-]?[01]\d[-]?[0-3]\d\b", v):
                    miss.append(f"{rel}:{n.lineno}: a date {v!r} in the code (rule R7)")
                if re.match(r"/(Users|Volumes|home)/", v):
                    miss.append(f"{rel}:{n.lineno}: a machine path {v!r} in the code (rule R13)")
            if isinstance(n, ast.ExceptHandler) and n.type is None:
                miss.append(f"{rel}:{n.lineno}: a bare except (rule R13)")
    return miss


def imported(h):
    mods = set()
    for p in files(h, "src"):
        try:
            for n in ast.walk(ast.parse(read(p))):
                if isinstance(n, ast.Import):
                    for a in n.names:
                        parts = a.name.split(".")
                        mods |= {".".join(parts[:i]) for i in range(1, len(parts) + 1)}
                elif isinstance(n, ast.ImportFrom) and n.module:
                    parts = n.module.split(".")
                    mods |= {".".join(parts[:i]) for i in range(1, len(parts) + 1)}
                    mods |= {n.module + "." + a.name for a in n.names}
        except SyntaxError:
            pass
    return mods


def ruled_lines(h, key):
    """Names that kept lab owner rulings of this tool list on a line "<key>: <n>, <n>"."""
    out = set()
    for p in glob.glob(os.path.join(TL, "rulings", os.path.basename(os.path.abspath(h)) + "_*.md")):
        with open(p, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        if lab_owner_ruling(text):
            for m in re.findall(r"(?m)^" + re.escape(key) + r": (.+)$", text):
                out |= {x.strip() for x in m.split(",") if x.strip()}
    return out


def ruled_dropped_imports(h):
    """Modules that a kept lab owner ruling of this tool dropped from B4's list, with a line "imports dropped: <m>, <m>"."""
    out = set()
    for p in glob.glob(os.path.join(TL, "rulings", os.path.basename(os.path.abspath(h)) + "_*.md")):
        with open(p, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        if lab_owner_ruling(text):
            for m in re.findall(r"(?m)^imports dropped: (.+)$", text):
                out |= {x.strip() for x in m.split(",") if x.strip()}
    return out


def check_B7(h, s):
    if not files(h, "src"):
        return ["no code under src/ yet"]
    miss = locks_changed_b7(h, s) + scan_code(h) + (scan_speed(h) if s.get("flow") == TWO else []) + (check_decisions(h, s) if s.get("flow") in ONES else [])
    want = s["card"].get("imports", "")
    if want and not want.lower().startswith("none:"):
        have = imported(h)                       # full dotted names and their first part (pyarrow.parquet counts as pyarrow too)
        have |= ruled_dropped_imports(h)        # a lab owner ruling of this tool may drop a module B4 named ("imports dropped: a, b")
        miss += [f"step B4 said the code imports '{m.strip()}', and it does not" for m in want.split(",")   # 8 Dec 2026 (cost_model):
                 if m.strip() and "/" not in m and not m.strip().endswith(".py") and m.strip() not in have]  # a file path is a lab tool
                                                 # read or run by subprocess (rulings say never import guard_v9g), never a module
    rc, out, secs = run([os.path.join(ENVBIN, "ruff"), "check", "--isolated", "--no-cache", "--select", "F,E9,B",
                         "--output-format", "concise", "src"], h)
    receipt(h, s, "B7", "level 1 ruff (F, E9, B)", rc == 0, secs, out[-250:])
    if rc != 0:
        miss.append("ruff: " + " | ".join(out.strip().splitlines()[:6]))
    rc, out, secs = run([os.path.join(ENVBIN, "pyright"), "--pythonpath", sys.executable, "src"], h)
    receipt(h, s, "B7", "level 1 pyright", rc == 0, secs, out[-250:])
    if rc != 0:
        miss.append("pyright: " + " | ".join(line.strip() for line in out.strip().splitlines()[-7:]))
    return miss


MUT_LEAVE_OUT_MAX = 30   # 9 Dec 2026 TESTLAB: tests left out of the planted-fault copy because they fail there before any fault
MUT_SAMPLE = 60   # 8 Dec 2026 14:25Z, TESTLAB: planted faults run one
                  # tool at a time in the lab, and explain_model planted 560 faults at ~23 s each (3.6 h). Each tool now runs a
                  # fixed random sample of at most this many, drawn with the code hash as seed (the same code, the same sample).
                  # 15:51Z: the seed is src_hash (src/ only), so a tester's new tests keep the same sample.


def mut_meta_keys(work):
    out = []
    for p in glob.glob(os.path.join(work, "mutants", "**", "*.meta"), recursive=True):
        try:
            out += list((json.load(open(p)).get("exit_code_by_key") or {}).keys())
        except (OSError, ValueError):
            pass
    return sorted(out)


def src_hash(h):
    """The seed of the planted-fault sample: src/ only. 8 Dec 2026 15:51Z, TESTLAB, from the labowner note
    ops/labowner/20261208T154943Z_for_testlab.md: the seed was code_hash (src and tests), so every test a tester added to
    kill a round's survivors drew a new sample of 60 with new survivors, and T3 never settled (lesson_drill: 3 survived at
    15:16Z, 12 other ones at 15:47Z). The faults are made from src/ only, so the same src keeps the same 60 faults; new
    tests are still run against all 60 every round (the run itself stays keyed to code_hash)."""
    import hashlib
    d = hashlib.sha256()
    for p in sorted(files(h, "src")):
        d.update(p.encode()); d.update(open(p, "rb").read())
    return d.hexdigest()[:16]


def mut_sample(h, work, hh):
    """The planted faults this run checks: [] = all of them (MUT_SAMPLE or fewer); else a fixed random sample. A first
    pass on a fresh copy makes the faults (and mutmut's map of which tests reach them) and ends at a name that matches
    nothing; mutmut keeps both in the copy, so the real run starts from them. The sample is keyed to src_hash(h), not
    to hh (see src_hash)."""
    hh = src_hash(h)
    sp = os.path.join(h, ".keeper", "mut_sample.txt")
    old = []
    if os.path.isfile(sp):
        lines = read(sp).split("\n")
        if lines[0].strip() == hh:
            return [x for x in lines[1:] if x.strip()]
        old = [x for x in lines[1:] if x.strip()]
    keys = mut_meta_keys(work)
    if not keys:
        run([sys.executable, "-B", os.path.join(KDIR, "mutmut_run.py"), "run", "--max-children", MUT_WORKERS,
             "keeper_list_only_no_such_fault"], work, 1800)
        keys = mut_meta_keys(work)
    if len(old) == MUT_SAMPLE and len(keys) > MUT_SAMPLE and set(old) <= set(keys):
        names = sorted(old)     # 15:51Z: a sample whose every fault still exists in this src is kept (also carries the samples
                                # drawn before src_hash over, so the testers' last round still counts)
    else:
        names = [] if len(keys) <= MUT_SAMPLE else sorted(random.Random(int(hh, 16)).sample(keys, MUT_SAMPLE))
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write(hh + "\n" + "\n".join(names) + ("\n" if names else ""))
    return names


def leave_out(work, names):
    """In the planted-fault copy only: the keeper's conftest leaves these tests out under mutation (both the copy's tests/
    and mutmut's mutants/tests/). False when the conftest is not the keeper's (nothing changed then)."""
    sel = 'it.name.startswith(("test_speed_", "test_real_"))'
    done = False
    for c in (os.path.join(work, "tests", "conftest.py"), os.path.join(work, "mutants", "tests", "conftest.py")):
        if not os.path.exists(c):
            continue
        txt = read(c)
        if "(" + sel + " or it.name in {" in txt:
            txt = re.sub(r"it\.name in \{[^}]*\}\)", lambda m: "it.name in " + repr(set(names)) + ")", txt)
        elif sel in txt:
            txt = txt.replace(sel, "(" + sel + " or it.name in " + repr(set(names)) + ")")   # inside "not (...)"
        else:
            continue
        with open(c, "w", encoding="utf-8") as fh:
            fh.write(txt)
        done = True
    return done


def mutants(h, s):
    """Planted faults in a COPY of the tool (never in the tool itself)."""
    work = os.path.join(h, ".keeper", "mut_copy")
    # 8 Dec 2026 13:3xZ (explain_model timed out at 2700 s with 547 faults planted and none checked, twice): a run that is
    # stopped by the time limit keeps its copy, stamped with the code it was made from; the next run on the same code goes
    # on where it stopped (mutmut 3 keeps each fault's result in the copy and checks only the ones not yet checked: toy
    # test, 8 of 18 checked when stopped, the next run checked only the other 10). Other code: a fresh copy.
    stamp = os.path.join(h, ".keeper", "mut_resume")
    hh = code_hash(h)
    # 8 Dec 2026 18:17Z TESTLAB (lead_lag 26 of 27 and explain_model "timeout"): mutmut forks each worker from its own
    # process, which has run the whole suite, so polars' threads are already started there; a forked worker then hangs on
    # a lock held by a thread that no longer exists, until mutmut's wall limit (~3 min each), and "timeout" counts as
    # caught. Proven: lead_lag x_moves__mutmut_6 and _29, forked = timeout and timeout; started fresh ("spawn") =
    # survived and killed, 4 faults in 41 s. So every worker starts fresh, where ps works (mutmut_run.py's watcher caps
    # them); where ps gives nothing (a member's sandbox) workers stay forked, because only a fork gets the self-cap.
    # A copy made with the other way is not resumed: its timeouts may be false.
    iso = "spawn" if ps_works() else "fork"
    cfg_p = os.path.join(work, "setup.cfg")
    resume = (os.path.isdir(os.path.join(work, "mutants")) and os.path.isfile(stamp) and read(stamp).strip() == hh
              and os.path.isfile(cfg_p) and f"process_isolation={iso}" in read(cfg_p))
    if not resume:
        shutil.rmtree(work, ignore_errors=True)
        if os.path.exists(stamp):
            os.remove(stamp)
        os.makedirs(work)
        for sub in ("src", "tests"):
            shutil.copytree(os.path.join(h, sub), os.path.join(work, sub), ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        # 17:49Z TESTLAB (tick_step_lines sent back 3 times: mutmut's clean run failed on two tests that read
        # daily_chain_tick_v24.sh from the tool's home, which the copy did not hold; all 60 faults "not checked"): the home's
        # own top-level files go into the copy too, so a test sees the same home as in the normal run; mutmut runs the tests
        # in mutants/, which holds only src/ and tests/ unless also_copy names more (proven 17:53Z: without it the clean run
        # still failed there on test_known_v24_keeps_every_v23_line)
        top = sorted(f_ for f_ in os.listdir(h) if os.path.isfile(os.path.join(h, f_)) and not f_.startswith(".") and f_ != "setup.cfg")
        for f_ in top:
            shutil.copy2(os.path.join(h, f_), os.path.join(work, f_))
        with open(os.path.join(work, "setup.cfg"), "w", encoding="utf-8") as fh:
            fh.write(f"[mutmut]\npaths_to_mutate=src\ntests_dir=tests\nprocess_isolation={iso}\n" + ("also_copy=\n" + "".join(f"    {f_}\n" for f_ in top) if top else ""))
        # 7 Dec 23:35Z: in the COPY only, the real-store tests are left out of mutation (they read whole real days and do not
        # test the planted faults; they run on their own at B7 and T3). line_census hit 2700 s after they were added.
        cf = os.path.join(work, "tests", "conftest.py")
        if os.path.exists(cf):
            txt = open(cf, encoding="utf-8").read()
            txt = txt.replace('it.name.startswith("test_speed_")', 'it.name.startswith(("test_speed_", "test_real_"))')
            open(cf, "w", encoding="utf-8").write(txt)
    os.environ["KEEPER_MUTATION"] = "1"                 # the keeper's conftest: 10 examples per property test under mutation
    try:
        # 8 Dec 00:50Z: ten mutation runs at once (each a pool of workers) froze WDBLACK reads for every seat (load ~39).
        # A waiting run holds its turn up to 25 min; each run at most 3 workers.
        # 8 Dec 09:42Z: ONE slot for the whole lab (the owner's rule: one heavy job at a time). At 09:35Z two runs at once, one
        # mutant worker at 25 GB and growing, pushed swap from 2 to 25 GB and took 30 GB of the Mac's disk; the owner stopped it.
        # Each worker is also capped in memory and time by mutmut_run.py.
        import fcntl
        slot, t0 = None, time.time()
        # 8 Dec 2026 14:29Z, TESTLAB: only the keeper's own runner
        # waits for the slot. A member's check tries once: busy -> at once the runner is asked (slot_wait) and the member's
        # run ends, instead of sitting up to 25 min inside it (49 times at T3 on 7-8 Dec).
        max_wait = 1500 if os.path.basename(sys.argv[0]) == "t3_runner.py" else 0
        while slot is None:
            for i in range(1, MUT_SLOTS + 1):
                fh = open(os.path.join(KDIR, f".mutation_slot_{i}"), "rb")   # read-only: a member's sandbox may not write here (8 Dec 07:10Z);
                                                                                 # flock works on a read-only file
                try:
                    fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    slot = fh
                    break
                except OSError:
                    fh.close()
            if slot is None:
                if time.time() - t0 >= max_wait:
                    break
                time.sleep(15)
        if slot is None:
            return 0, [], [], ["the lab's planted-fault slot stayed busy (held by another tool's run)" if max_wait == 0 else "the lab's planted-fault slot stayed busy for 25 min (one run at a time); k check again"], 0, 1, ""
        try:
            names = mut_sample(h, work, hh)
            # 17:55Z TESTLAB (tick_step_lines sent back 3 times, every fault "not checked"): mutmut's clean run (it collects which
            # tests reach which line, in mutants/, with src/ rewritten) failed on tests that cannot pass in a copy: one compares
            # the delivered script, which holds the home's own path; one runs the tool's file in a child process, where the
            # rewritten src/ does not run. Such a test fails before any fault is planted, so it catches none: it is left out of
            # the copy only (named in the result; it still runs in the normal T3 run), and the run is made again. At most
            # MUT_LEAVE_OUT_MAX; beyond that the run stays failed and says so. The clean run stops at the first failure, so one
            # name per try. 9 Dec 2026 05:41Z TESTLAB (sequence_reader_v0_19: 24 tests run the tool as a child process under an
            # interpreter without mutmut, so all 24 fail in the copy; the old cap of 5 stopped the run after 3.4 s with every
            # fault "not checked"): the cap is MUT_LEAVE_OUT_MAX (each try is a clean run that stops at its first failure, a few
            # seconds when the failing test is a child-process one), and the clean run's own words are kept in
            # .keeper/mut_last_out.txt, because the copy is removed after the run.
            lo = os.path.join(work, "LEFT_OUT_OF_COPY.txt")
            left_out = read(lo).split() if os.path.exists(lo) else []
            for _try in range(MUT_LEAVE_OUT_MAX + 1):
                rc, out, secs = run([sys.executable, "-B", os.path.join(KDIR, "mutmut_run.py"), "run", "--max-children", MUT_WORKERS] + names,
                                    work, 2700)   # 900 s timed out on compare, doc_check, cutoff (7 Dec 20:45Z)
                bad = [x for x in dict.fromkeys(re.findall(r"^FAILED tests/\S+?::(\w+)", out, flags=re.M)) if x not in left_out]
                if "failed to collect stats" not in out or not bad or len(left_out) + len(bad) > MUT_LEAVE_OUT_MAX or not leave_out(work, left_out + bad):
                    break
                left_out += bad
                with open(lo, "w", encoding="utf-8") as fh:
                    fh.write("\n".join(left_out))
            if names:
                out += f"\nplanted faults: a fixed random sample of {len(names)} of {len(mut_meta_keys(work))} (seed: the hash of src/, so new tests keep the same sample)"
            lo = os.path.join(work, "LEFT_OUT_OF_COPY.txt")
            if os.path.exists(lo):
                out += "\nleft out of the planted-fault copy (they fail in a copy before any fault, tied to the home's place; they run in the normal run): " + ", ".join(read(lo).split())
            with open(os.path.join(h, ".keeper", "mut_last_out.txt"), "w", encoding="utf-8") as fh:
                fh.write(out[-20000:])
        finally:
            slot.close()
    finally:
        os.environ.pop("KEEPER_MUTATION", None)
    rc2, res, _ = run([sys.executable, "-B", os.path.join(KDIR, "mutmut_run.py"), "results"], work, 120)
    if rc == 124:
        rc3, allres, _ = run([sys.executable, "-B", os.path.join(KDIR, "mutmut_run.py"), "results", "--all", "true"], work, 120)
        pick = set(mut_sample(h, work, hh))
        st = [b for a, b in re.findall(r"^\s*(\S+__mutmut_\d+): (.+?)\s*$", allres, flags=re.M) if not pick or a in pick]
        left = sum(1 for x in st if x == "not checked")
        with open(stamp, "w") as fh:
            fh.write(hh)
        return 0, [], [], [f"{MUT_GOES_ON}: {len(st) - left} of {len(st)} planted faults checked when the "
                           f"{int(secs)} s limit stopped it; the next run on the same code goes on from there"], secs, rc, out[-300:]
    if os.path.exists(stamp):
        os.remove(stamp)
    surv = sorted(m.group(1) for m in re.finditer(r"^\s*(\S+): survived\s*$", res, flags=re.M))
    # 8 Dec 2026 (trade_sim's tester, 10:5xZ: "k show still fails with no mut_copy"): the copy is removed just below, so
    # each surviving fault's change is kept first as a small text file, which K show reads.
    keep = os.path.join(h, ".keeper", "survivors")
    shutil.rmtree(keep, ignore_errors=True)
    if surv:
        run([sys.executable, "-B", os.path.join(KDIR, "mutmut_run.py"), "_keep", keep, *surv], work, 300)
    shutil.rmtree(work, ignore_errors=True)            # : clean up after themselves (the results are read)
    untested = sorted(m.group(1) for m in re.finditer(r"^\s*(\S+): no tests\s*$", res, flags=re.M))
    pick = set(mut_sample(h, work, hh)) if os.path.isfile(os.path.join(h, ".keeper", "mut_sample.txt")) else set()
    other = sorted(m.group(1) + ": " + m.group(2) for m in re.finditer(r"^\s*(\S+__mutmut_\d+): (?!survived|no tests)(.+?)\s*$", res, flags=re.M)
                   if not pick or m.group(1) in pick)
    total = re.findall(r"(\d+)/(\d+)", out)
    n = int(total[-1][1]) if total else 0
    if pick and n:                                     # a sampled run: the count is the sample, so "caught" means caught of those
        n = len(pick)
    return n, surv, untested, other, secs, rc, out[-300:]


def show_survivor(h, name):
    """(rc, text): one surviving planted fault's change, from the copy kept by the last K check (8 Dec 2026: the
    planted-fault copy itself is removed after each check, so its survivors are kept as text first)."""
    keep = os.path.join(h, ".keeper", "survivors")
    p = os.path.join(keep, f"{name}.txt")
    if os.path.isfile(p):
        return 0, read(p)[-3000:]
    work = os.path.join(h, ".keeper", "mut_copy")
    if os.path.isdir(work):
        rc, out, _ = run([sys.executable, "-B", os.path.join(KDIR, "mutmut_run.py"), "show", name], work, 60)
        return rc, out[-3000:]
    kept = sorted(f[:-4] for f in os.listdir(keep) if f.endswith(".txt")) if os.path.isdir(keep) else []
    return 1, (f"{name} is not among the surviving planted faults of the last K check" +
               (f"; they are: {', '.join(kept[:30])}" + (f" and {len(kept) - 30} more" if len(kept) > 30 else "")
                if kept else "; none is kept: K check at step T3 keeps them"))


def ps_works():
    """True where ps sees this very process (outside the members' sandbox): mutmut_run.py's watcher caps the workers there."""
    try:
        out = subprocess.run(["/bin/ps", "-p", str(os.getpid()), "-o", "pid="], capture_output=True, text=True, timeout=10).stdout
        return out.strip() == str(os.getpid())
    except (OSError, subprocess.SubprocessError):
        return False


WAIT_RE = r"(\d{4}-\d\d-\d\dT\d\d:\d\dZ)"
WAIT_MAX_H = 48
T3_LIMIT_OUTSIDE = 1800
T3_TIME_ROW = "the_whole_test_run_time_limit"


def t3_measure(h):
    """The T3 run: every test once under coverage, a result per test (junit) and the coverage report. Run in place by
    check_T3, or outside the sandbox by t3_runner.py, where the guard can write and test_real_* run too."""
    # 8 Dec 2026 18:11Z TESTLAB (feed_fill_before_build T3 at 18:09Z): its whole run passed the 600 s limit (two real-day
    # tests take ~7 min outside) and wrote no junit or coverage, so the PREVIOUS run's files were read as this run's
    # ("26 tests, 0 failed, 55 lines missed" from older code). The old files go first; outside the sandbox, where the
    # real-day tests run too, the limit is 1800 s; a run stopped by its limit is one failed row that says so.
    for f_ in ("junit.xml", "cov"):
        if os.path.exists(os.path.join(h, ".keeper", f_)):
            os.remove(os.path.join(h, ".keeper", f_))
    outside_sb = guard_log_writable()
    lim = T3_LIMIT_OUTSIDE if outside_sb else 600
    rc, out, secs = run([sys.executable, "-B", "-m", "coverage", "run", "--source=src", "--data-file=.keeper/cov", "-m", "pytest",
                         "-q", "-p", "no:cacheprovider", "--durations=8", "--junitxml=.keeper/junit.xml", "tests"]
                        + ([] if outside_sb else ["-k", "not test_real_"]), h, lim)
    if rc == 124:
        return {"res": [(T3_TIME_ROW, False, f"the whole test run passed its {lim} s limit and was stopped, so nothing was "
                          "measured: make the slowest tests faster (a real-day test may run the tool on one hour, not the whole day)")],
                "out": out, "secs": secs, "rep": f"no line count: the whole test run passed its {lim} s limit"}
    res = junit(os.path.join(h, ".keeper", "junit.xml"))
    rc2, rep, _ = run([sys.executable, "-B", "-m", "coverage", "report", "--data-file=.keeper/cov", "--show-missing"], h)
    return {"res": res, "out": out, "secs": secs, "rep": rep}


def zero_cover(rep):
    """the src files the coverage report shows at 0% with statements in them"""
    out = []
    for x in rep.splitlines():
        f = x.split()
        if len(f) >= 4 and f[0].startswith("src") and f[1].isdigit() and int(f[1]) > 0 and f[3] == "0%":
            out.append(f[0])
    return out


def cov_missed(rep):
    m = re.search(r"^TOTAL\s+\d+\s+(\d+)\s+(\d+)%", rep, flags=re.M)
    return int(m.group(1)) if m else -1


def sandbox_hit(m):
    """True when tests failed only because this sandbox refused the guard's open log (OPENLOG_V9)."""
    if guard_log_writable():
        return False
    bad = [msg for _, ok, msg in m["res"] if not ok]
    return bool(bad) and ("OPENLOG_V9" in m["out"] or any("OPENLOG_V9" in x for x in bad))


def outside_t3(h):
    """The T3 run made outside the sandbox on this very code (hash of src and tests), or a WAIT after asking for it."""
    p = os.path.join(h, ".keeper", "t3_outside.json")
    hh = code_hash(h)
    r = json.load(open(p)) if os.path.exists(p) else {}
    # 8 Dec 2026 18:32Z TESTLAB (labowner note 20261208T183132Z): a record written by the old runner after its run was
    # stopped at 600 s holds the run before's results on the same code hash; it is no record: run again
    stale = str(r.get("out", "")).startswith("timed out after") and not any(x and x[0] == T3_TIME_ROW for x in r.get("res", []))
    if r.get("hash") != hh or stale:
        open(os.path.join(h, ".keeper", "t3_run_request"), "w").write(hh)
        return ["WAIT: the keeper runs T3 outside your session (every test under coverage, then a sample of planted faults; "
                "one tool at a time in the lab): asked now. A wait is not a block: end your turn; the runner wakes you when "
                "the run is written, then k check again"]
    r["res"] = [tuple(x) for x in r["res"]]
    if r.get("mut"):
        r["mut"] = tuple(r["mut"])
    return r


# 8 Dec 2026 15:08Z, TESTLAB: one planted-fault slot per seat of the batch, 2 workers each, every worker capped at
# MUTMUT_MEM_CAP_GB (4) by mutmut_run.py: at most 10 workers, 40 GB, on the 64 GB Mac (the 09:42Z rule was one slot).
MUT_SLOTS = 5
MUT_WORKERS = "2"
SLOT_BUSY = "planted-fault slot stayed busy"
MUT_GOES_ON = "planted-fault run goes on"


def slot_busy():
    """True when every planted-fault slot of the lab is held by a run now (flock test, released at once)."""
    import fcntl
    for i in range(1, MUT_SLOTS + 1):
        fh = open(os.path.join(KDIR, f".mutation_slot_{i}"), "rb")
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fh, fcntl.LOCK_UN)
            return False
        except OSError:
            pass
        finally:
            fh.close()
    return True


def outside_mut(h):
    """The planted-fault run the keeper's runner made on this very code (t3_outside.json with its faults), else None."""
    p = os.path.join(h, ".keeper", "t3_outside.json")
    try:
        r = json.load(open(p))
    except (OSError, ValueError):
        return None
    if r.get("hash") != code_hash(h) or not r.get("mut"):
        return None
    r["res"] = [tuple(x) for x in r.get("res", [])]
    r["mut"] = tuple(r["mut"])
    return r


def slot_wait(h, why=None):
    """Ask the keeper's runner for this tool's planted-fault run, and say the check waits (8 Dec 2026, TESTLAB)."""
    open(os.path.join(h, ".keeper", "t3_run_request"), "w").write(code_hash(h))
    return ("WAIT: " + (why or "the lab's one planted-fault slot is busy with another tool's run") + "; the keeper's runner "
            "makes this tool's run in turn, outside your session (one run at a time, up to about 45 minutes each); k check "
            "again later (a wait, not a failed round)")


def check_T3(h, s):
    for p in files(h, "tests"):                      # the tester may ADD tests/test_extra_*.py (never change a locked one)
        rel = os.path.relpath(p, h)
        if rel not in s["locks"] and os.path.basename(p).startswith("test_extra_"):
            s["locks"][rel] = sha(p)
    fails = locks_changed(h, s)
    if fails:
        return fails
    # One run of every test, under coverage, with a result per test (V2: the trial ran the tests five times per check).
    outside = None
    if not guard_log_writable():
        # 8 Dec 2026 14:33Z, TESTLAB: a member's check never runs
        # T3 inside its own run. Builders and testers share five API slots, and a run held its slot while its tests and
        # planted faults ran (up to 45 min; tester5's run held slot 1 for an hour). The keeper's runner makes the whole T3
        # run outside (one tool at a time) and wakes the member; the member's run ends at once.
        outside = outside_t3(h)
        if isinstance(outside, list):
            return outside
        m = outside
    else:
        m = t3_measure(h)
    if outside is None and sandbox_hit(m):
        # 8 Dec 2026 11:10Z (same_readings blocked at T3, labowner note 20261208T105815Z): tests that start the real guard
        # (not only test_real_*) cannot run in a member's sandbox, which refuses the guard's open log. Then the whole T3 run
        # and its planted faults are made outside the sandbox by t3_runner.py (started by the flow guard) on the same code.
        outside = outside_t3(h)
        if isinstance(outside, list):
            return outside
        m = outside
    res, out, secs, rep = m["res"], m["out"], m["secs"], m["rep"]
    if any(n == T3_TIME_ROW for n, _, _ in res):          # 8 Dec 2026 TESTLAB: one plain failure, not a page of empty levels
        receipt(h, s, "T3", "the whole test run within its time limit", False, secs, res[0][2][:200])
        return ["TESTER: " + res[0][2]]
    levels = (("level 2 known answers and planted inputs", ("known", "planted", "cutoff", "extra")), ("level 3 random inputs", ("property",)),
              ("level 4 equal to the separate recount", ("recount",)), ("speed", ("speed",)))
    if s.get("flow") in ONES and not s["card"].get("chance_line", "").upper().startswith("N/A"):
        levels += (("chance: shuffled input sits at the chance line", ("chance",)),)
    for name, kinds in levels:
        mine = [(n, ok, msg) for n, ok, msg in res if any(n.startswith(f"test_{k}_") for k in kinds)]
        bad = [(n, msg) for n, ok, msg in mine if not ok]
        good = bool(mine) and not bad
        receipt(h, s, "T3", name, good, secs / len(levels), f"{len(mine) - len(bad)} of {len(mine)} passed")
        if not good:
            fails.append(f"{name}: not passed. " + (" | ".join(f"FAILED {n}: {m[:160]}" for n, m in bad[:8]) if bad else "no test of this level ran: " + out.strip()[-200:]))
    other = [n for n, ok, msg in res if not ok and not any(n.startswith(f"test_{k}_") for _, ks in levels for k in ks)]
    if other:
        fails.append("tests outside the levels failed: " + ", ".join(other[:8]))
    missed = cov_missed(rep)
    receipt(h, s, "T3", "lines of src/ run by a test" + (" (run outside the sandbox)" if outside else ""), missed == 0, 0.0,
            rep.strip()[-250:])
    nocover = [f"{os.path.relpath(p, h)}:{i}" for p in files(h, "src") for i, line in enumerate(read(p).splitlines(), 1)
               if re.search(r"pragma:\s*no cover", line) and not re.search(r"pragma:\s*no cover\s*[:-]\s*\w+.{8,}", line)]
    if nocover:
        fails.append("a line left out of the count needs its reason on the line ('# pragma: no cover: <why no test can reach it>'): " + ", ".join(nocover[:8]))
    if missed != 0:
        fails.append("TESTER: lines not run by any test (add tests/test_extra_*.py, or K sendback \"<why this is the builder's>\"): " + " | ".join(x for x in rep.splitlines() if x.startswith("src") and not x.rstrip().endswith("100%")))
        zero = zero_cover(rep)
        if zero:                                       # 8 Dec 2026 19:5xZ TESTLAB (together_check: 31 tests passed, 266 of 266
            fails.append("TESTER: " + ", ".join(zero) + " ran 0% although tests passed: the tests start the tool as a "  # lines
                         "separate program (subprocess), and the line count sees only code run inside pytest. Also import "  # missed)
                         "the module in a test and call its functions there (for example tests/test_extra_direct.py of "
                         "predict_check); the subprocess tests stay.")
    if not fails and outside is None:
        # 8 Dec 2026 13:2xZ (trade_sim blocked twice at T3, "mutmut planted no fault" with no reason: each check had waited
        # 25 min for the lab's one planted-fault slot, held by explain_model's run): a check never waits for the slot. The
        # runner's run on this very code is read; else the faults are planted here when the slot is free; else the runner
        # is asked and the check is a WAIT.
        done = outside_mut(h)
        if done is not None:
            outside = done
        elif slot_busy():
            return [slot_wait(h)]
    if not fails and outside is not None and not outside.get("mut"):
        fails.append("the run outside the sandbox planted no faults (it plants them only when every test passed and every "
                     "line ran there): k check again")
        os.remove(os.path.join(h, ".keeper", "t3_outside.json"))
    if not fails:
        n, surv, untested, other, secs, rc, tail = outside["mut"] if outside is not None else mutants(h, s)
        if n == 0 and any(SLOT_BUSY in o for o in other):
            return [slot_wait(h)]
        if n == 0 and any(MUT_GOES_ON in o for o in other):
            return [slot_wait(h, next(o for o in other if MUT_GOES_ON in o))]
        reasons = s["card"].get("survivor_reasons", "")
        unnamed = [x for x in surv if x not in reasons]
        killed = n - len(surv) - len(untested)
        s["last_killed"] = killed
        floor = s.get("killed_floor")
        ok = n > 0 and not unnamed and not untested and (floor is None or killed >= floor)
        if floor is not None and killed < floor:
            fails.append(f"TESTER: {killed} planted faults caught, fewer than the {floor} caught before the dispute: the changed test lets faults through")
        receipt(h, s, "T3", "level 5 planted faults in the code", ok, secs,
                f"{n} planted; {len(surv)} survived ({len(surv) - len(unnamed)} named); {len(untested)} in untested code; {len(other)} other")
        if n == 0:
            fails.append("TESTER: mutmut planted no fault: " + (tail.strip() or "; ".join(other)[:300] or f"no output, exit {rc}"))
        if untested:
            fails.append(f"TESTER: {len(untested)} planted fault(s) sit in functions no test calls (add tests/test_extra_*.py), first: {untested[:4]}")
        if unnamed:
            s["card"]["survivors"] = " // ".join(surv)
            fails.append(f"TESTER: {len(unnamed)} planted fault(s) survived: {unnamed[:8]}. See one with: K show <name>. Then add a "
                         f"test that catches it (tests/test_extra_*.py), or name it with its reason: K set survivor_reasons "
                         f"\"<name>: <reason> // ...\"")
    return fails


def check_B8(h, s):
    p = os.path.join(h, "ARCHITECTURE.md")
    text = read(p) if os.path.exists(p) else ""
    miss = [f"ARCHITECTURE.md does not name the file {os.path.relpath(f, h)}" for f in files(h, "src")
            if os.path.relpath(f, h) not in text and os.path.basename(f) != "__init__.py"]
    cmd = s["card"].get("command", "")
    if cmd and cmd not in text:
        miss.append("ARCHITECTURE.md does not hold the card's one command, word for word")
    miss += check_architecture(h, s) + locks_changed(h, s)
    if flow(s).get("report_check"):
        for f_ in ("ARCHITECTURE.md", "README.md"):
            p_ = os.path.join(h, f_)
            for i, line in enumerate(read(p_).splitlines() if os.path.exists(p_) else [], 1):
                if re.search(r"\bproven\b", line, flags=re.I) and not (re.search(r"\b(B\d|T\d|J1|V1|X1)\b", line) and "receipt" in line.lower()):
                    miss.append(f"{f_}:{i} says proven without its step and receipt: {line.strip()[:100]}")
    if not miss:
        import polars as pl
        idx = os.path.join(TL, "TOOLS_INDEX.parquet")
        row = {"tool": os.path.basename(h), "path": h, "src_sha16": hashlib.sha256("".join(sha(f) for f in files(h, "src")).encode()).hexdigest()[:16],
               "job": sections(read(os.path.join(h, "SCOPE.md"))).get("Job", ""), "command": cmd, "receipts": len(s["runs"]),
               "checks_seconds": round(sum(r["secs"] for r in s["runs"]), 1), "registered": now(), "state": "TRIAL, not reviewed"}
        old = pl.read_parquet(idx).filter(pl.col("tool") != row["tool"]) if os.path.exists(idx) else None
        new = pl.DataFrame([row])
        (pl.concat([old, new]) if old is not None else new).write_parquet(idx)
    return miss



# REAL GATE.
# 1. B5: the card's real_sample names the real input exactly as the lab stores it (absolute paths of the lab's own stores,
#    "; " between them): never a folder made by hand, never inside the tool's home or a scratch folder. The keeper reads
#    each parquet file and keeps its columns, types and 5 real rows as receipts (real_sample_schema/rows.parquet).
# 2. T2 and T3: tests named test_real_* must exist; they read the real_sample stores themselves (a path or its file name
#    appears in the test file), and for a tool on real days they touch the guard's day edge (open_numbers, 86400 or 00:00).
# 3. B7 and T3: the keeper runs the test_real_* tests: at least one passes, none fails or is skipped.
HANDMADE = ("/scratch/", "/tmp/", "/private/tmp/", "/.keeper/", "_DAYMAP", "daymap")


def real_paths(s):
    return [x.strip() for x in re.split(r"[;,\n]", s["card"].get("real_sample", "")) if x.strip()]


def check_real_sample(h, s):
    ps = real_paths(s)
    if not ps:
        return ['K set real_sample "<absolute path of the real input store>, <another>" (the lab\'s own stores as they are; '
                'no hand-made folder) - the REAL GATE, the owner']
    miss, schema, rows = [], [], []
    for x in ps:
        q = os.path.abspath(x)
        if not os.path.isabs(x) or not os.path.exists(q):
            miss.append(f"real_sample {x}: not an existing absolute path")
        elif q.startswith(os.path.abspath(h) + os.sep) or any(k.lower() in q.lower() for k in HANDMADE):
            miss.append(f"real_sample {x}: a hand-made or scratch place; name the lab's own store")
        elif q.endswith(".parquet") and os.path.isfile(q):
            try:
                import pyarrow.parquet as pq
                f = pq.ParquetFile(q)
                schema += [{"path": q, "column": fl.name, "type": str(fl.type)} for fl in f.schema_arrow]
                b = next(f.iter_batches(batch_size=5)).to_pylist() if f.metadata.num_rows else []
                rows += [{"path": q, "row": i, "values": json.dumps(r, default=str)[:2000]} for i, r in enumerate(b)]
            except Exception as e:                       # an unreadable store is a fault of the input, said plainly
                miss.append(f"real_sample {x}: could not be read as parquet ({type(e).__name__}: {e})"[:300])
    if not miss and schema:
        import polars as pl
        os.makedirs(os.path.join(h, "receipts"), exist_ok=True)
        pl.DataFrame(schema).write_parquet(os.path.join(h, "receipts", "real_sample_schema.parquet"))
        pl.DataFrame(rows or [{"path": "", "row": -1, "values": ""}]).write_parquet(os.path.join(h, "receipts", "real_sample_rows.parquet"))
    return miss


def check_real_tests(h, s):
    miss = check_real_sample(h, s)
    ps = real_paths(s)
    srcs = [read(p) for p in files(h, "tests") if "def test_real_" in read(p)]
    if not srcs:
        return miss + ["no test_real_*: a test must run the tool on the real_sample stores as they are (real columns, real "
                       "types, the guard's clock) - the REAL GATE, the owner"]
    if ps and not any(any(x in src or os.path.basename(x.rstrip("/")) in src for x in ps) for src in srcs):
        miss.append("the test_real_* tests do not read any real_sample store (no path or file name of it in the test file)")
    if real_days(s) and not any(re.search(r"open_numbers|86400|00:00", src) for src in srcs):
        miss.append("a tool on real days: a test_real_* test must touch the guard's day edge (a minute ending at 00:00 "
                    "belongs to the day before, as guard_v9g.open_numbers returns)")
    return miss


GUARD_LOG = "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/guard_log/OPENLOG_V9"  # moved to guard_log 9 Dec 2026 11:49Z


def code_hash(h):
    import hashlib
    d = hashlib.sha256()
    for p in sorted(files(h, "src") + files(h, "tests")):
        d.update(p.encode()); d.update(open(p, "rb").read())
    return d.hexdigest()[:16]


def guard_log_writable():
    try:
        x = os.path.join(GUARD_LOG, f".w_{os.getpid()}")
        open(x, "w").close(); os.remove(x)
        return True
    except OSError:
        return False


def real_run_stale(h, r):
    """True when a FAILED real run on file is older than a lab owner ruling of this tool (testlab/rulings/<tool>_<n>.md), so it is
    run again rather than reused. 9 Dec 2026 01:04Z, TESTLAB: the keeper keyed a real run on the code alone, and news_drift's B7
    check of 01:03Z reused the run of 8 Dec 23:30:12Z, made before the news class store was complete; ruling news_drift_7 (01:02Z)
    said the store was complete and no code changed, so the builder was shown the old "day=20260217 missing" again. A passed run,
    a run with no time and a run newer than every ruling are reused as before."""
    if r.get("ok") or not r.get("at"):
        return False
    try:
        t = datetime.datetime.fromisoformat(str(r["at"]).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return True
    tool = os.path.basename(os.path.normpath(h))
    rd = os.path.join(TL, "rulings")
    pat = re.compile(re.escape(tool) + r"_\d+\.md$")
    try:
        names = [n for n in os.listdir(rd) if pat.match(n)]
    except OSError:
        return False
    return any(os.path.getmtime(os.path.join(rd, n)) > t for n in names)


def run_real_tests(h, s):
    # 8 Dec 00:10Z: the guard writes its open log on WDBLACK, which a member's sandbox may not write. Then the keeper's
    # runner (testlab/keeper/real_runner.py, run by the TESTLAB seat outside the sandbox) runs test_real_* on the same
    # code (hash of src and tests) and leaves .keeper/real_run.json; this check reads it.
    if not guard_log_writable():
        rr = os.path.join(h, ".keeper", "real_run.json")
        hh = code_hash(h)
        r = json.load(open(rr)) if os.path.exists(rr) else {}
        if r.get("hash") != hh or real_run_stale(h, r):
            open(os.path.join(h, ".keeper", "real_run_request"), "w").write(hh)
            return ["WAIT: test_real_* run by the keeper outside the sandbox (the guard's open log): asked now, ready within "
                    "about 10 minutes; k check again then (a wait, not a failed round)"]
        receipt(h, s, s["steps"] and current(s)["id"], "real sample: test_real_* on the lab's own stores (keeper's runner)",
                bool(r.get("ok")), r.get("secs", 0), r.get("line", "")[:200])
        return [] if r.get("ok") else ["test_real_* on the real stores: " + r.get("line", "")[:200]
                                       + "".join("\n  " + f for f in r.get("failed", [])[:10])
                                       + (f"\n  whole output: {r['log']}" if r.get("log") else "")]
    rc, passed, failed, out, secs = pytest(h, "test_real_", 600)
    skipped = re.search(r"(\d+) skipped", out)
    ok = passed > 0 and not failed and not skipped
    receipt(h, s, s["steps"] and current(s)["id"], "real sample: test_real_* on the lab's own stores", ok, secs,
            out.strip().splitlines()[-1][:200] if out.strip() else "")
    return [] if ok else ["test_real_* on the real stores: " + (out.strip().splitlines()[-1][:200] if out.strip() else "no output")]


def _real_gated(fn, *extra):
    def g(h, s):
        miss = fn(h, s)
        if s.get("flow") in ONES:
            for e in extra:
                miss = miss + e(h, s)
        return miss
    g.__name__ = fn.__name__
    return g


check_B5 = _real_gated(check_B5, check_real_sample)
check_T2 = _real_gated(check_T2, check_real_tests)
check_T3 = _real_gated(check_T3, check_real_tests, run_real_tests)
def b7_real(h, s):
    # a tool whose T2 ticked before the gate (21:10Z) has no test_real_* yet and the builder may not write tests:
    # at B7 it needs real_sample; the tester adds test_real_* at T3, where the keeper runs them
    if not any("def test_real_" in read(p) for p in files(h, "tests")):
        return check_real_sample(h, s)
    return check_real_tests(h, s) + run_real_tests(h, s)


check_B7 = _real_gated(check_B7, b7_real)

def expected_of(text):
    """'### Example ...' title -> the facts of its '- Expected:' lines: every number and every result word in capitals
    (MOVED, WAIT, ...), so a reader's answer is compared on what it says, not on its wording."""
    out = {}
    for e in re.split(r"(?m)^### ", text)[1:]:
        k = re.match(r"\s*Example\s*(\d+)", e, flags=re.I)
        if not k:
            continue
        lines = " ".join(m.group(1) for m in re.finditer(r"(?mis)^- *Expected: *(.*?)(?=^\s*- |^### |\Z)", e))
        lines = re.sub(r"\S*/\S*", " ", lines)             # paths are where, not what: left out
        toks = {t.replace(",", "") for t in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?:e\d+)?(?![\w])", lines)}
        toks |= set(re.findall(r"\b[A-Z]{4,}\b", lines)) - {"UTC", "WDBLACK", "YYYYMMDD", "MANIFEST", "TRUE", "FALSE"}
        out[k.group(1)] = toks if lines.strip() else set()
    return out


def check_R0(h, s):
    """The fresh reader (PROCEDURE_TOOL_V1): the tester's answers to the examples, worked out from the request alone, equal the
    requester's. On a pass the hidden answers go back into ASK.md."""
    full = os.path.join(h, ".keeper", "ASK_FULL.md")
    rb = os.path.join(h, "READ_BACK.md")
    if not os.path.isfile(rb):
        return ["READ_BACK.md is missing: one '### Example N: <title>' section per example, each with '- Expected:' and '- Worked by:'"]
    want, got = expected_of(read(full)), expected_of(read(rb))
    miss = []
    for k in sorted(want):
        if k not in got or not got[k]:
            miss.append(f"Example {k}: no '- Expected:' answer in READ_BACK.md")
        elif not want[k] <= got[k]:
            miss.append(f"Example {k}: your answer differs from the requester's ({len(want[k] - got[k])} of its {len(want[k])} facts, numbers "
                        f"or result words, are not in yours). Check your working; if the request itself is unclear "
                        f"or wrong, do not guess: {KS} blocked \"pack: example {k}: <the question>\" (it goes to the lab owner)")
    if not miss:                                      # the full ask back, with the lab owner's rulings made during R0 kept
        cur = read(os.path.join(h, "ASK.md"))
        i = cur.find("\n\n## Lab owner ruling ")
        with open(os.path.join(h, "ASK.md"), "w", encoding="utf-8") as fh:
            fh.write(read(full).rstrip("\n") + "\n" + (cur[i:] if i >= 0 else ""))
        s["card"]["ask"] = read(os.path.join(h, "ASK.md")).strip()
    return miss


CHECKS = {"R0": check_R0, "B1": check_B1, "B2": check_B2, "B3": check_B3, "B4": check_B4, "B5": check_B5, "B6": check_B6, "T1": check_T1,
          "J1": check_J1, "T2": check_T2, "Y1": check_Y1, "B7": check_B7, "T3": check_T3, "V1": check_V1, "B8": check_B8}
FIELDS = {"B2": ("rules", "lessons"), "B4": ("imports", "runs"),   # runs (7 Dec 21:05Z): lab tools run as their own commands, not imported;
          "B5": ("command", "input", "output_row", "key_columns", "receipt_fields", "real_days", "real_sample"),
          "B7": ("real_sample",),
          "T1": ("claims",), "J1": ("claims", "measure", "chance_line", "halves", "target_source", "judge", "judge_line", "chance_band"),
          "T2": ("cutoff", "judge_planted", "judge_shuffled", "real_sample"), "T3": ("survivor_reasons", "real_sample"), "V1": ("real_first", "real_second")}
AUTO = ("Y1",)            # the keeper's own steps: checked as soon as they open (V1 too when the tool reads no real day)
# Y1 removed by the owner (8 Dec 2026): the 'your yes before real days' step no longer waits for anyone.
# The step stays in the flow (every tool keeps its positions) and passes by itself, naming his message.
Y1_OFF = "cmsg_01BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB"


def auto_step(s, nxt):
    """A step the keeper ticks by itself as soon as it opens: Y1 (removed by the owner), V1 on no real day."""
    return (nxt["id"] in AUTO and (bool(Y1_OFF) or not owner_needed(s))) or (nxt["id"] == "V1" and not real_days(s))


def auto_detail(s, nxt):
    if nxt["id"] == "Y1" and Y1_OFF:
        return f"Y1 removed by the owner ({Y1_OFF}, the owner)"
    return "real days: " + s["card"].get("real_days", "")[:120]


def where_block(member, role, step):
    """9 Dec 2026: the held
    lessons Archie placed on this step (lessons/LESSONS.tsv, applies_to: builder:B7, tester:T2, the member, or all), shown with the step's
    own text. Never stops the keeper: any fault gives no block."""
    try:
        import importlib.util
        sp = importlib.util.spec_from_file_location("archie_where", os.path.join(LAB, "tools", "archie", "where.py"))
        w = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(w)
        b = w.block([f"{role}:{step}", role, member])
        return ["\n" + b.rstrip("\n")] if b else []
    except Exception:
        return []


def status(h, s):
    f = flow(s)
    st = current(s, f)
    if s["blocked"]:
        return f"BLOCKED, waits for the owner: {s['blocked']}"
    if st is None:
        return "All steps are ticked."
    out = [f"STEP {st['id']} ({s['pos'] + 1} of {len(f['step'])}), for the {assignee(s, st['who']).upper()}: {st['name']}."
           + (f" Part {st['part']} of the one list: {st['part_name']}." if st.get("part") else ""),
           "What to do: " + st["how"].replace("K ", KS + " "),
           "Then: " + KS + " check"]
    out += review_block(s, st)
    out += where_block(assignee(s, st["who"]), st["who"], st["id"])
    if st["id"] == "B2":
        out.append("\n" + read(os.path.join(KDIR, "RULES.md")) + "\nLessons register (id, rule):")
        out += ["  " + k + ": " + v[:150] for k, v in lessons().items()]
    if st["id"] == "T2" and s.get("reopen"):
        r = s["reopen"]
        if r.get("by") == "builder":
            out.append(f"\nDISPUTE by the builder ({r['at']}): it says a locked test in {r['file']} is wrong.\n{r['ruling']}\n"
                       f"If the builder is right: change only what the dispute covers in {r['file']}; every test name stays; then {KS} check.\n"
                       f"If the test is right: {KS} keep \"<why, with what the proof missed>\" (the tool then waits for the owner).")
        else:
            out.append(f"\nREOPENED on the owner's word ({r['at']}): only {r['file']} may change. The ruling: {r['ruling']}\n"
                       f"Change only what the ruling covers; every kind of test must stay. Then: {KS} check")
    if st["id"] == "B7" and s["failures"]:
        out.append(f"\nRound {s['round']}. The tester's run sent this back; fix the code (the tests stay locked):")
        out += ["  - " + x for x in s["failures"]]
    if st["id"] == "B7":
        left = MAX_DISPUTES - len([r for r in s.get("rulings", []) if r.get("by") == "builder"])
        out.append(f"\nA locked test you can show is wrong (it asks what no code can give): write the proof as proof/<name>.py "
                   f"(it must run and print why), then {KS} dispute <tests/file.py> \"<why>\" proof/<name>.py. Disputes left: {left}.")
    return "\n".join(out)


def page(h, s):
    c = s["card"]
    out = [f"# Card: {os.path.basename(h)}", ""]
    out += [f"- **{k}**: {v}" for k, v in c.items()]
    out += ["", "## Look-up"] + [f"- {p}: searched {r['searched']!r}; found {r['found']!r}; decision {r['decision']}" for p, r in s["rows"].items()]
    return "\n".join(out)


def times(h, s):
    out = ["step  opened                closed                minutes  checks"]
    for k, v in s["steps"].items():
        a = datetime.datetime.strptime(v["opened"], "%Y-%m-%dT%H:%M:%SZ")
        b = datetime.datetime.strptime(v["closed"] or now(), "%Y-%m-%dT%H:%M:%SZ")
        out.append(f"{k:<5} {v['opened']}  {v['closed'] or 'open':<20}  {(b - a).total_seconds() / 60:>6.1f}  {v['checks']}")
    out.append("\ncheck runs (seconds):")
    out += [f"  {r['step']} r{r['round']} {r['check']:<44} {'ok ' if r['ok'] else 'NOT'} {r['secs']:>7.2f}" for r in s["runs"]]
    return "\n".join(out)


def tools_list():
    out = []
    d = os.path.join(TL, "tools")
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not os.path.exists(spath(os.path.join(d, n))) and os.path.isdir(os.path.join(d, n)):
            out.append(f"{n:<20} NOT BUILT by the keeper (a folder made by hand; the gate refuses it)")
        if os.path.exists(spath(os.path.join(d, n))):
            s = load(os.path.join(d, n))
            st = current(s)
            out.append(f"{n:<20} " + (f"BLOCKED: {s['blocked'][:120]}" if s.get("blocked") else
                                      ("QUEUED (waits for a seat in the batch; not to be worked now): " if st and queued(n) else "")
                                      + (f"step {st['id']} ({st['name']}), the {assignee(s, st['who']).upper()}'s" if st else "all steps ticked")))
    return "\n".join(out) or "no tool yet"


def take(tool):
    w = who()
    h = os.path.join(TL, "tools", tool)
    if not re.fullmatch(TOOLNAME, tool) or not os.path.exists(spath(h)):
        print(f"REFUSED: no tool {tool!r} in testlab/tools. The tools:\n" + tools_list())
        return 1
    s = load(h)
    st = current(s)
    if s.get("blocked") or st is None or assignee(s, st["who"]) != w:
        print(f"REFUSED: {tool} is not on a step of yours ({w or 'no member named'}). The tools:\n" + tools_list())
        return 1
    if queued(tool):                                   # 8 Dec 14:45Z: the lab works a few tools at a time (the scheduler)
        print(f"REFUSED: {tool} waits in the queue: the lab works a few tools at a time, each with its own builder and tester "
              f"({KS} batch). It is not yours to work now; the scheduler wakes you when it enters. The tools:\n" + tools_list())
        return 1
    os.makedirs(os.path.dirname(desk(w)), exist_ok=True)
    with open(desk(w), "w", encoding="utf-8") as fh:
        fh.write(tool)
    print(f"Taken: {tool}. Now: {KS} status")
    return 0


HIDDEN = "(hidden until the fresh reader's step R0 is ticked)"


def hide_for_reader(text):
    """What the fresh reader (R0) may see of a pack: everything but the answers. In each example the "- Input:" bullets stay;
    an "- Expected:" bullet (with its indented lines) becomes HIDDEN; a "- Worked by:" bullet goes; any other bullet is cut at
    the word "Expected". The body of "## Accepted when" becomes HIDDEN (it restates the answers). 8 Dec 07:45Z: the first
    version hid only the first line of a multi-line answer, and tester3 saw two answers."""
    out, sec, drop = [], "", False
    for line in text.split("\n"):
        if line.startswith("#"):
            drop = False
            sec = "example" if re.match(r"(?i)#+\s*example", line) else ("accept" if re.match(r"(?i)#+\s*accepted when", line) else "")
            out.append(line)
            if sec == "accept":
                out.append(HIDDEN)
            continue
        if sec == "accept":
            continue
        if sec != "example":
            out.append(line)
            continue
        if line.startswith("- "):
            drop = False
            if re.match(r"(?i)- *expected:", line):
                out.append("- Expected: " + HIDDEN)
                drop = True
            elif re.match(r"(?i)- *worked by:", line):
                drop = True
            else:
                m = re.search(r"(?i)\bexpected\b", line)
                out.append(line[:m.start()] + "Expected: " + HIDDEN if m else line)
                drop = bool(m)
            continue
        if drop and (line.startswith(" ") or line.startswith("\t")):
            continue
        if line.strip() == "":
            drop = False
        if not drop:
            m = re.search(r"(?i)\bexpected\b", line)
            if m:
                out.append(line[:m.start()] + "Expected: " + HIDDEN)
                drop = True
            else:
                out.append(line)
    return "\n".join(out)


def new(tool, ask, builder="builder", tester="tester"):
    """The owner (or his session) opens a new tool: its home, its ask, and a message to the builder."""
    h = os.path.join(TL, "tools", tool)
    if not re.fullmatch(TOOLNAME, tool) or os.path.exists(h) or not os.path.isfile(ask):
        print(f"REFUSED: {tool!r} must be a new name (a-z, 0-9, _) and {ask!r} a file")
        return 1
    os.makedirs(h)
    pack = os.path.isdir(os.path.join(TL, "asks", tool + "_pack"))
    if pack:                                          # PROCEDURE_TOOL_V1: the fresh reader works the examples out blind
        os.makedirs(os.path.join(h, ".keeper"), exist_ok=True)
        shutil.copy(ask, os.path.join(h, ".keeper", "ASK_FULL.md"))
        with open(os.path.join(h, "ASK.md"), "w", encoding="utf-8") as fh:
            fh.write(hide_for_reader(read(ask)))
    else:
        shutil.copy(ask, os.path.join(h, "ASK.md"))
    s = load(h)
    s["crew"] = {"builder": builder, "tester": tester}
    s["flow"] = TWO if pack else ONE
    if pack and os.path.isdir(os.path.join(TL, "asks", tool + "_pack", "brought")):
        s["review"] = f"asks/{tool}_pack/brought"     # 9 Dec 2026: a review, the same one list with the code brought
    open_step(h, s, current(s))
    s["card"]["ask"] = read(os.path.join(h, "ASK.md")).strip()
    save(h, s)
    notify(h, s, "")
    print(f"opened {tool}; {builder} is told through the inbox")
    return 0


def main(a):
    global AS
    if a and a[0].startswith("@") and re.fullmatch(r"@[a-z][a-z0-9_]{1,30}", a[0]):
        AS, a = a[0][1:], a[1:]
    cmd = a[0] if a else ""
    if cmd == "tools":
        print(tools_list())
        return 0
    if cmd == "batch":                                 # 8 Dec 14:45Z: the scheduler's batch, its clocks and the queue
        spec = importlib.util.spec_from_file_location("scheduler_for_k", os.path.join(KDIR, "scheduler.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m.show()
    if cmd == "gate" and len(a) == 2 and re.fullmatch(TOOLNAME, a[1]):
        rc, msg = gate(os.path.join(TL, "tools", a[1]))
        print(msg)
        return rc
    if cmd == "board" and len(a) == 2 and re.fullmatch(TOOLNAME, a[1]):
        h = os.path.join(TL, "tools", a[1])
        if not os.path.exists(spath(h)):
            print(f"# {a[1]}: NOT BUILT by the keeper\n\nNo step of the one list has passed: the keeper never opened this tool"
                  + (" (a folder made by hand)." if os.path.isdir(h) else ".") + " The gate refuses it.")
            return 1
        print(board(h, load(h)))
        return 0
    if cmd == "ask" and len(a) == 3 and re.fullmatch(TOOLNAME, a[1]) and os.path.isfile(a[2]):
        print("REFUSED: a request is now a folder holding REQUEST.md (the requester's) and DESIGN.md (the lab owner's), "
              "from testlab/templates/: see testlab/PROCEDURE_TOOL_V1.md ")
        return 1
    if cmd == "ask" and len(a) == 3 and re.fullmatch(TOOLNAME, a[1]) and os.path.isdir(a[2]):   # anyone: hand a tool to the keeper
        if os.path.exists(os.path.join(TL, "tools", a[1])) or os.path.exists(os.path.join(TL, "asks", a[1] + ".md")):
            print(f"REFUSED: a tool or an ask named {a[1]} exists already")
            return 1
        faults = check_pack(a[2])
        if faults:
            print(f"REFUSED: the request pack for {a[1]} is not complete ({len(faults)}):")
            for f in faults:
                print("  - " + f)
            return 1
        os.makedirs(os.path.join(TL, "asks"), exist_ok=True)
        shutil.copytree(a[2], os.path.join(TL, "asks", a[1] + "_pack"))
        with open(os.path.join(TL, "asks", a[1] + ".md"), "w", encoding="utf-8") as fh:
            fh.write(read(os.path.join(a[2], "REQUEST.md")).rstrip() + "\n\n" + read(os.path.join(a[2], "DESIGN.md")).rstrip() + "\n")
        with open(QUEUE, "a", encoding="utf-8") as fh:
            fh.write(f'[[tool]]\nname = "{a[1]}"\nask = "asks/{a[1]}.md"\nhanded_at = "{now()}"\n')
        pull_queue()                                   # 8 Dec 08:52Z: an idle builder takes it now, not at the next tick of another tool
        print(f"handed to the keeper: {a[1]} is in the queue; its builder and tester build it step by step. Where it is: {KS} board {a[1]}")
        return 0
    if cmd == "review" and len(a) == 3 and re.fullmatch(TOOLNAME, a[1]) and os.path.isdir(a[2]):   # anyone: code for review
        if os.path.exists(os.path.join(TL, "tools", a[1])) or os.path.exists(os.path.join(TL, "asks", a[1] + ".md")):
            print(f"REFUSED: a tool or an ask named {a[1]} exists already")
            return 1
        code, cf = code_of_pack(a[2])
        faults = check_pack(a[2]) + cf
        if faults:
            print(f"REFUSED: the review pack for {a[1]} is not complete ({len(faults)}):")
            for f in faults:
                print("  - " + f)
            return 1
        os.makedirs(os.path.join(TL, "asks"), exist_ok=True)
        dst = os.path.join(TL, "asks", a[1] + "_pack")
        shutil.copytree(a[2], dst)
        b = os.path.join(dst, "brought")
        if os.path.isdir(code):
            shutil.copytree(code, b, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pre_*"))
        else:
            os.makedirs(b)
            shutil.copy2(code, b)
        with open(os.path.join(TL, "asks", a[1] + ".md"), "w", encoding="utf-8") as fh:
            fh.write(read(os.path.join(a[2], "REQUEST.md")).rstrip() + "\n\n" + read(os.path.join(a[2], "DESIGN.md")).rstrip() + "\n")
        with open(QUEUE, "a", encoding="utf-8") as fh:
            fh.write(f'[[tool]]\nname = "{a[1]}"\nask = "asks/{a[1]}.md"\nhanded_at = "{now()}"\nreview = "{code}"\n')
        pull_queue()
        print(f"handed to the keeper for review: {a[1]} (code {code}, kept as testlab/asks/{a[1]}_pack/brought); the same one "
              f"list as a new tool, the tests from the request before anyone reads the code. Where it is: {KS} board {a[1]}")
        return 0
    if cmd == "take" and len(a) == 2:
        return take(a[1])
    if cmd == "_new" and len(a) in (3, 4):                 # the owner's session only (refused to members by the hook)
        return new(*a[1:])
    if cmd == "_yes" and len(a) == 4 and re.fullmatch(r"cmsg_\w{20,}", a[2]):   # the owner's session only: his yes before real days
        h = os.path.join(TL, "tools", a[1])
        s = load(h)
        os.makedirs(os.path.join(h, ".keeper"), exist_ok=True)
        with open(os.path.join(h, ".keeper", "owner_yes.txt"), "w", encoding="utf-8") as fh:
            fh.write(f"{a[2]}\t{now()}\t{a[3]}\n")
        st = current(s)
        if st and st["id"] == "Y1":
            s["steps"]["Y1"]["closed"] = now()
            receipt(h, s, "Y1", "the owner's yes", True, 0.0, a[2])
            s["pos"] += 1
            nxt = current(s)
            if nxt:
                open_step(h, s, nxt)
            save(h, s)
            notify(h, s, "owner")
        print(f"{a[1]}: the owner's yes kept ({a[2]})")
        return 0
    if cmd == "_y1off" and len(a) == 2 and re.fullmatch(TOOLNAME, a[1]) and Y1_OFF:   # 16:36Z: the flow guard (S6), Y1 removed by the owner
        h = os.path.join(TL, "tools", a[1])
        s = load(h)
        st = current(s)
        if not (st and st["id"] == "Y1"):
            print(f"{a[1]}: not at Y1, nothing done")
            return 1
        s["steps"]["Y1"]["closed"] = now()
        receipt(h, s, "Y1", "the keeper's own step", True, 0.0, auto_detail(s, st))
        s["pos"] += 1
        nxt = current(s)
        if nxt:
            open_step(h, s, nxt)
        save(h, s)
        notify(h, s, "owner")
        print(f"{a[1]}: Y1 passed by itself (removed by the owner, {Y1_OFF})")
        return 0
    if cmd == "_waituntil" and len(a) == 4 and re.fullmatch(TOOLNAME, a[1]):   # 8 Dec 2026 19:1xZ TESTLAB: the lab owner turns a block
        h = os.path.join(TL, "tools", a[1])       # that only waits for a time (tester3's feed_fill V1 block: "wake tester3 at or after
        if not os.path.isfile(spath(h)):          # 2026-12-09T10:00Z") into a timed wait; refused to agents by the hook (not in MINE)
            print(f"REFUSED: no tool {a[1]}")
            return 1
        s = load(h)
        st = current(s, flow(s))
        m = re.fullmatch(WAIT_RE, a[2])
        until = datetime.datetime.strptime(m.group(1)[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=datetime.timezone.utc) if m else None
        t_now = datetime.datetime.now(datetime.timezone.utc)
        if st is None or until is None or not (t_now < until <= t_now + datetime.timedelta(hours=WAIT_MAX_H)) or len(a[3].strip()) < 10:
            print(f"REFUSED: {KS} _waituntil <tool, with an open step> <UTC like 2026-12-09T10:00Z, within {WAIT_MAX_H} h> \"<what the step waits for>\"")
            return 1
        was = s.get("blocked")
        s["blocked"] = f"WAIT UNTIL {a[2]}: {st['id']}: {a[3].strip()}" + (f" (the lab owner turned this block into the wait: {was[:300]})" if was else "")
        save(h, s)
        print(f"{a[1]}: waits until {a[2]} (step {st['id']}) and leaves the batch; then the flow guard wakes the step's member."
              + (f" Block replaced: {was[:200]}" if was else ""))
        return 0
    if cmd == "_rule" and len(a) in (3, 4) and re.fullmatch(TOOLNAME, a[1]) and os.path.isfile(a[2]):   # the lab owner (TESTLAB) only
        h = os.path.join(TL, "tools", a[1])       # : the lab owner defines, the abilities implement
        s = load(h)
        f = flow(s)
        ids = [x["id"] for x in f["step"]]
        if len(a) == 4 and a[3] not in ids:
            print(f"REFUSED: {a[3]} is not a step of {a[1]} ({ids})")
            return 1
        was = s.get("blocked")
        if was and not re.search(r"block|question", read(a[2]), flags=re.I):   # 8 Dec 2026 (lesson L-044): a ruling once
            print(f"REFUSED: {a[1]} has an open block, and this ruling does not answer it (it names no block and no "   # cleared
                  f"question). Read it first, then answer it in the ruling:\n  {was}")                     # a block it never read
            return 1
        # 8 Dec 2026 19:2xZ, TESTLAB's own keeper part 2: two of TESTLAB's rulings that
        # day crossed the night lab owner's (written before the other's ruling was filed, never naming it). A ruling filed
        # after this draft was last written must be named in it (its file name or "ruling N"), so the newer one was read.
        os.makedirs(os.path.join(TL, "rulings"), exist_ok=True)
        dtxt = read(a[2])
        unread = []
        for x in sorted(os.listdir(os.path.join(TL, "rulings"))):
            mm = re.fullmatch(re.escape(a[1]) + r"_(\d+)\.md", x)
            if mm and os.path.getmtime(os.path.join(TL, "rulings", x)) > os.path.getmtime(a[2]) and x[:-3] not in dtxt \
                    and not names_ruling(dtxt, int(mm.group(1))):
                unread.append(x)
        if unread:
            print(f"REFUSED: filed after this draft was last written: {', '.join('testlab/rulings/' + x for x in unread)}. "
                  f"Read each; then name each in the draft (its file name, or 'ruling N') and file again.")
            return 1
        # 8 Dec 2026 20:4xZ TESTLAB (day_recount rulings 8 and 9: the night lab owner filed ruling 8 at 20:41:55Z; TESTLAB wrote
        # ruling 9 at 20:43Z from what it had read before 20:41Z, so the check above never saw ruling 8, and the two answered
        # one block two ways): the draft must name this tool's newest ruling, so its writer has read the latest one.
        own = sorted((int(mm.group(1)), x) for mm, x in ((re.fullmatch(re.escape(a[1]) + r"_(\d+)\.md", x), x)
                     for x in os.listdir(os.path.join(TL, "rulings"))) if mm)
        if own:
            top_n, top = own[-1]
            if top[:-3] not in dtxt and not names_ruling(dtxt, top_n):
                print(f"REFUSED: the draft does not name this tool's newest ruling, testlab/rulings/{top}. Read it (and any "
                      f"other filed since you looked); then name it in the draft (its file name, or 'ruling {top_n}') and file again.")
                return 1
        n = 1 + max([int(mm.group(1)) for mm in (re.fullmatch(re.escape(a[1]) + r"_(\d+)\.md", x)   # 8 Dec 19:2xZ: this tool's own
                     for x in os.listdir(os.path.join(TL, "rulings"))) if mm], default=0)    # numbers only (a longer tool name
        dst = os.path.join(TL, "rulings", f"{a[1]}_{n}.md")                                   # counted too); never an old number
        shutil.copy(a[2], dst)
        with open(os.path.join(h, "ASK.md"), "a", encoding="utf-8") as fh:
            fh.write(f"\n\n## Lab owner ruling {n} ({now()}; testlab/rulings/{a[1]}_{n}.md)\n" + read(a[2]).strip() + "\n"
                     + (f"\n(This ruling answers the block: {was[:600]})\n" if was else ""))
        s["card"]["ask"] = read(os.path.join(h, "ASK.md")).strip()
        if len(a) == 4:
            s["pos"] = ids.index(a[3])
            s.setdefault("snap", {})[a[3]] = snapshot(h)
            s["steps"].setdefault(a[3], {"opened": now(), "closed": None, "checks": 0})["closed"] = None
            if a[3] == "V1" and s.get("verdict_failed"):   # 8 Dec 2026 20:1xZ TESTLAB (flush_list_check: V1 "FAIL" 5 of 7 was its
                # judge stopping on a missing file, ruling 7 reopened V1, and k check still answered "A FAIL stays a FAIL"): a
                # lab owner ruling that reopens V1 is the owner reading the FAIL; the FAIL is kept in
                # verdicts_cleared with the ruling, and its receipts stay; the halves then run again on the changed judge or code.
                s.setdefault("verdicts_cleared", []).append({"verdict": s["verdict_failed"], "ruling": os.path.relpath(dst, TL), "at": now()})
                s["verdict_failed"] = None
        s["blocked"] = None
        s["failures"] = [f"Lab owner ruling {n}: read the end of ASK.md first"]
        cur_r = current(s, f)
        if cur_r:                                      # 8 Dec 07:38Z: the checks count again from the ruling (flow guard S5)
            s["steps"].setdefault(cur_r["id"], {"opened": now(), "closed": None, "checks": 0})["checks"] = 0
        save(h, s)
        notify(h, s, "owner")
        print(f"{a[1]}: ruling {n} kept ({dst}); open step {current(s)['id'] if current(s) else 'none'}"
              + (f"; block answered: {was[:200]}" if was else ""))
        return 0
    if cmd == "_assign" and len(a) == 4 and a[3] in BUILDERS + TESTERS:   # the owner's session only: who does a role's steps
        h = os.path.join(TL, "tools", a[1])
        s = load(h)
        s.setdefault("crew", {})[a[2]] = a[3]
        save(h, s)
        notify(h, s, "")
        print(f"{a[1]}: the {a[2]}'s steps are done by {a[3]}")
        return 0
    h = home()
    if h is None or not os.path.isdir(h):
        print(f"No tool taken. The tools:\n{tools_list()}\nTake the one whose step is yours: {KS} take <tool>")
        return 1
    s = load(h)
    f = flow(s)
    st = current(s, f)
    if st:
        open_step(h, s, st)
    before = "owner" if s.get("blocked") else (st["who"] if st else "owner")
    if cmd == "status":
        save(h, s)
        print(status(h, s))
        return 0
    if cmd == "page":
        print(page(h, s))
        return 0
    if cmd == "times":
        print(times(h, s))
        return 0
    if cmd == "libs":
        w = (a[1] if len(a) > 1 else "").lower()
        hits = sorted({d.metadata["Name"] + " " + d.version for d in importlib.metadata.distributions() if w in (d.metadata["Name"] or "").lower()})
        print("\n".join(hits[:40]) or f"no installed library matches {w!r}")
        return 0
    if cmd == "base":
        b = files(TL, "base")
        print("\n".join(os.path.relpath(x, TL) for x in b) or "the shared base (testlab/base) holds no function yet")
        return 0
    if cmd == "test":
        rc, passed, failed, out, secs = pytest(h, a[1] if len(a) > 1 else None)
        print("\n".join(out.strip().splitlines()[-40:]))
        return rc
    if cmd == "show" and len(a) == 2 and re.fullmatch(r"[\w.]+", a[1]):
        rc, out = show_survivor(h, a[1])
        print(out)
        return rc
    if cmd == "_reopen" and len(a) == 3:                            # the owner's word only: the door runs it (refused to agents by the hook)
        if not a[1] or any(x not in s["locks"] for x in a[1].split(",")):   # one file, or several joined by commas
            print(f"not a locked test: {a[1]}")
            return 1
        reopen(h, s, f, a[1], a[2], "owner")
        save(h, s)
        notify(h, s, before)
        print(f"reopened {a[1]} for the tester (step T2)")
        return 0
    if st is None or s["blocked"]:
        print(status(h, s))
        return 1
    if cmd == "dispute" and len(a) == 4 and st["id"] == "B7":
        n = len([r for r in s.get("rulings", []) if r.get("by") == "builder"])
        if a[1] not in s["locks"] or not re.fullmatch(r"proof/\w+\.py", a[3]) or not os.path.isfile(os.path.join(h, a[3])):
            print("REFUSED: K dispute <a locked tests/file.py> \"<why>\" proof/<name>.py (the proof file must exist)")
            return 1
        if n >= MAX_DISPUTES:
            s["blocked"] = f"B7: a third dispute ({a[1]}: {a[2][:150]}); two per tool, then the owner"
            save(h, s)
            notify(h, s, before)
            print("Recorded. Two disputes were used: the tool waits for the owner.")
            return 0
        rc, out, secs = run([sys.executable, "-B", a[3]], h, 120)
        receipt(h, s, "B7", f"dispute proof {a[3]}", rc == 0, secs, out.strip()[-250:])
        if rc != 0:
            save(h, s)
            print(f"REFUSED: the proof did not run (exit {rc}):\n{out[-1500:]}")
            return 1
        s["killed_floor"] = s.get("last_killed")
        reopen(h, s, f, a[1], f"Why: {a[2]}\nThe proof ({a[3]}) printed:\n{out.strip()[-1200:]}", "builder")
        save(h, s)
        notify(h, s, before)
        print(f"Dispute recorded. {a[1]} is open for the TESTER (step T2), who fixes only that or keeps it.")
        return 0
    if cmd == "keep" and len(a) == 2 and st["id"] == "T2" and (s.get("reopen") or {}).get("by") == "builder":
        r = s["reopen"]
        for x in r.get("files") or [r["file"]]:
            s["locks"][x] = sha(os.path.join(h, x))
        r["closed"], r["kept"] = now(), a[1]
        s.setdefault("rulings", []).append(r)
        s["reopen"] = None
        s["blocked"] = f"T2: the builder and the tester disagree on {r['file']}. Builder: {r['ruling'][:300]} Tester: {a[1][:300]}"
        save(h, s)
        notify(h, s, before)
        print("Recorded: the test stays; the tool waits for the owner, who reads both.")
        return 0
    if cmd == "sendback" and len(a) == 2 and st["id"] == "T3":
        s["round"] += 1
        s["failures"] = ["the tester sends back: " + a[1]]
        if s["round"] > MAX_ROUNDS:
            s["blocked"] = f"T3: sent back after {MAX_ROUNDS} rounds: {a[1][:200]}"
        else:
            s["pos"] = [x["id"] for x in f["step"]].index("B7")
            s.setdefault("snap", {})["B7"] = snapshot(h)   # a step opened again: its writes count from now
            s.setdefault("snap_round", {})["B7"] = s["round"]
            s["steps"]["B7"]["closed"] = None
        save(h, s)
        notify(h, s, before)
        print("Sent back to the BUILDER (step B7).")
        return 0
    if cmd == "waituntil" and len(a) == 3:              # 8 Dec 2026 19:03Z TESTLAB (feed_fill_before_build V1 needs day 20261208
        m = re.fullmatch(WAIT_RE, a[1])                 # whole, so not before 9 Dec 10:00Z; the keeper had no waiting state and
        until = datetime.datetime.strptime(m.group(1)[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=datetime.timezone.utc) if m else None
        t_now = datetime.datetime.now(datetime.timezone.utc)   # the tool held a batch seat all night): the tool leaves the
        if until is None or not (t_now < until <= t_now + datetime.timedelta(hours=WAIT_MAX_H)) or len(a[2].strip()) < 10:
            print(f"REFUSED: {KS} waituntil <UTC like 2026-12-09T10:00Z, within {WAIT_MAX_H} h> \"<what the step waits for>\"")
            return 1                                    # batch and no case is raised; at that time the flow guard clears it
        s["blocked"] = f"WAIT UNTIL {a[1]}: {st['id']}: {a[2].strip()}"   # and the step's member is woken (S15)
        save(h, s)
        print(f"Recorded: {os.path.basename(h)} waits until {a[1]} and leaves the batch; then the flow guard wakes the "
              f"member of step {st['id']}. Go on with your next tool.")
        return 0
    if cmd == "blocked" and len(a) > 1 and st["id"] in ("B7", "T3") and not re.match(r"\s*(keeper|pack):", a[1], flags=re.I):
        print("REFUSED: at this step the members settle it between them. " + (
            f"The builder: a test that asks what no code can give is a dispute ({KS} dispute ...); a test that fails is fixed in the code."
            if st["id"] == "B7" else
            f"The tester: what only the builder can answer (a line no test can reach, a fault in the code) is sent back: "
            f"{KS} sendback \"<what and why>\". After {MAX_ROUNDS} rounds the keeper itself stops and calls the owner.") +
              f" A fault of the keeper itself (it crashes, or refuses what the step asks): {KS} blocked \"keeper: <what>\"; it goes to the lab owner.")
        return 1
    if cmd == "blocked" and len(a) > 1 and st["id"] in ("B7", "T3", "V1") and any(
            os.path.exists(os.path.join(h, ".keeper", f)) for f in ("t3_run_request", "real_run_request", "v1_run_request")):
        print("REFUSED: not a block. The keeper's runner is making this tool's run outside your session (one run at a time "   # 8 Dec
              "in the lab). It wakes you through the inbox when the run is written; then " + KS + " check. End your turn now.")  # 14:05Z
        return 1                                       # (job_slow_check: tester8 blocked twice on a WAIT, so the wake went to the owner)
    if cmd == "blocked" and len(a) > 1 and st["id"] == "T2" and reopen_queued(os.path.basename(h), s.get("locks", {})):
        # 8 Dec 2026 20:3xZ TESTLAB (day_recount T2, 20:31Z): ruling 5 queued a reopen of two locked tests; tester5 reached T2 and
        # blocked "the files are still locked" a moment before the flow guard (S12, once a minute) reopened them, so the tool
        # waited for the lab owner with nothing left to answer. A queued reopen is not a block: _reopen wakes the tester.
        print(f"REFUSED: not a block. The lab owner's reopen of {reopen_queued(os.path.basename(h), s.get('locks', {}))} is queued "
              f"(testlab/rulings/drafts/reopen_pending.tsv). The flow guard runs it within about a minute of the tool reaching "
              f"T2, and the keeper then wakes you through the inbox with the files open. End your turn now.")
        return 1
    if cmd == "blocked" and len(a) > 1 and s.get("review_pending"):
        print("REFUSED: the step waits for the independent reviewer, which is not a block. End your turn; the answer "
              "comes through the inbox.")
        return 1
    if cmd == "blocked" and len(a) > 1:
        s["blocked"] = f"{st['id']}: {a[1]}"
        save(h, s)
        notify(h, s, before)
        print("Recorded. The tool waits for the lab owner (TESTLAB), who answers or asks the requester. Go on with your next tool.")
        return 0
    if cmd == "set" and len(a) == 3:
        if a[1] not in FIELDS.get(st["id"], ()):
            print(f"REFUSED: '{a[1]}' is not an answer of step {st['id']}. Its answers: {FIELDS.get(st['id'], ())}")
            return 1
        s["card"][a[1]] = a[2]
        save(h, s)
        print(f"kept: {a[1]}")
        return 0
    if cmd == "row" and len(a) == 5:
        places = tuple(f.get("places", PLACES))
        if st["id"] != "B3" or a[1] not in places or a[4] not in ("have", "adapt", "build"):
            print(f"REFUSED: rows belong to step B3; place is one of {places}; decision is have, adapt or build")
            return 1
        s["rows"][a[1]] = {"searched": a[2], "found": a[3], "decision": a[4]}
        save(h, s)
        print(f"kept: look-up row {a[1]}")
        return 0
    if cmd == "check":
        try:                                           # 8 Dec 2026: below the daily build (its workers run at nice 20; Baker's
            os.nice(20)                                # slow-build case): every test, planted fault and run of a check inherits it
        except OSError:
            pass
        if st["who"] == "door":
            print("This step is run by the door, not by an agent.")
            return 1
        fp0 = ruled_fp(load(h))                        # 8 Dec 2026 21:4xZ TESTLAB (night lab owner note 20261208T213545Z: ruling
        s["steps"][st["id"]]["checks"] += 1           # news_watch_4 reopened T2 while tester's check ran; the check then ticked T2)
        ap = os.path.join(h, "answers.toml")            # V2: a step's answers may be written in a file (no shell quoting)
        if os.path.exists(ap):
            try:
                with open(ap, "rb") as fh:
                    got = tomllib.load(fh)
            except tomllib.TOMLDecodeError as e:
                print(f"NOT TICKED: answers.toml is not valid TOML: {e}")
                return 1
            for k in FIELDS.get(st["id"], ()):
                if isinstance(got.get(k), str) and got[k].strip():
                    s["card"][k] = got[k].strip()
        t0 = time.time()
        miss = written_outside(h, s, st) + CHECKS[st["id"]](h, s)
        if ruled_fp(load(h)) != fp0:                   # a ruling, a reopen or a wait landed while the check ran: its state wins
            print(f"NOT TICKED: while this check of step {st['id']} ran, the lab owner or the flow guard changed this tool (a ruling, "
                  f"a reopen or a wait). Nothing of this check was kept. Read the end of ASK.md and {KS} board, then {KS} check again.")
            return 1
        receipt(h, s, st["id"], f"step check {st['id']}: {st['name']}", not miss, time.time() - t0,
                "passed" if not miss else " | ".join(miss)[:300])
        if miss:
            # 8 Dec 07:30Z: a WAIT (the real runner asked) is not a failed round; line_census was blocked by three waits
            if st["id"] == "T3" and any(not m.startswith("WAIT:") for m in miss) and \
                    not any(m.startswith("TESTER:") or "locked test" in m for m in miss):
                s["round"] += 1
                s["failures"] = miss
                if s["round"] > MAX_ROUNDS:
                    s["blocked"] = f"T3: still failing after {MAX_ROUNDS} rounds: {miss[0][:200]}"
                else:
                    s["steps"]["T3"]["closed"] = None
                    s["pos"] = [x["id"] for x in f["step"]].index("B7")
                    s.setdefault("snap", {})["B7"] = snapshot(h)   # a step opened again: its writes count from now
                    s["steps"]["B7"]["closed"] = None
                save(h, s)
                notify(h, s, before)
                print("NOT TICKED. Back to the BUILDER (step B7), with:\n  - " + "\n  - ".join(miss))
                return 1
            save(h, s)
            print(f"NOT TICKED, step {st['id']} ({st['name']}):\n  - " + "\n  - ".join(miss))
            return 1
        if needs_review(s, st) and (s.get("reviewed") or {}).get(st["id"]) != s["round"]:
            s["review_pending"] = {"step": st["id"], "at": now(), "who": assignee(s, st["who"])}
            save(h, s)
            print(f"PROGRAM CHECK PASSED for step {st['id']}. Before it is ticked, an independent reviewer (a fresh agent that sees "
                  f"only the research and this step's output) reads it; you hear back through the inbox. End your turn now.")
            return 0
        reopened = st["id"] == "T2" and bool(s.get("rulings")) and s["rulings"][-1].get("closed") is None
        s["steps"][st["id"]]["closed"] = now()
        if st["id"] == "B7":
            s["failures"] = []
        if reopened:                                   # back to where the tool was when the test was reopened
            s["rulings"][-1]["closed"] = now()
            s["pos"] = [x["id"] for x in f["step"]].index(s["rulings"][-1]["return_to"])
            s.setdefault("snap", {})[s["rulings"][-1]["return_to"]] = snapshot(h)   # a step opened again: its writes count from now
            s["steps"][s["rulings"][-1]["return_to"]]["closed"] = None
            s["blocked"] = None
            save(h, s)
            notify(h, s, before)
            print(f"TICKED: {s['rulings'][-1]['file']} is locked again. Next: step {s['rulings'][-1]['return_to']}, for the BUILDER.")
            return 0
        s["pos"] += 1
        nxt = current(s, f)
        if nxt:
            open_step(h, s, nxt)
        while nxt and auto_step(s, nxt) and not CHECKS[nxt["id"]](h, s):
            s["steps"][nxt["id"]]["closed"] = now()
            receipt(h, s, nxt["id"], "the keeper's own step", True, 0.0, auto_detail(s, nxt))
            s["pos"] += 1
            nxt = current(s, f)
            if nxt:
                open_step(h, s, nxt)
        save(h, s)
        notify(h, s, before)
        print(f"TICKED step {st['id']}." + (f" Next: step {nxt['id']}, for the {assignee(s, nxt['who']).upper()}: {nxt['name']}." if nxt else " All steps are ticked."))
        return 0
    if cmd == "_review" and len(a) == 3 and (s.get("review_pending") or {}).get("step") == st["id"]:   # the door's reviewer (owner side)
        s.pop("review_pending")
        receipt(h, s, st["id"], f"independent review of step {st['id']}", a[1] == "agree", 0.0, a[2])
        if a[1] == "agree":
            s.setdefault("reviewed", {})[st["id"]] = s["round"]
            save(h, s)
            print(f"{os.path.basename(h)}: the reviewer agrees with step {st['id']}")
            return tick_reviewed(h, s, f, st)
        s["failures"] = ["the independent reviewer disagrees: " + a[2][:1500]]
        save(h, s)
        notify(h, s, "")
        print(f"{os.path.basename(h)}: the reviewer disagrees with step {st['id']}; it stays open")
        return 0
    if cmd == "_door" and len(a) == 3 and st["who"] == "door":      # the door's own tick (refused to agents by the hook)
        receipt(h, s, st["id"], "trial by a fresh agent", a[1] == "ok", 0.0, a[2])
        if a[1] == "ok":
            s["steps"][st["id"]]["closed"] = now()
            s["pos"] += 1
            if current(s, f):
                open_step(h, s, current(s, f))
        else:
            s["blocked"] = f"{st['id']}: the fresh agent's trial failed: {a[2][:200]}"
        save(h, s)
        notify(h, s, "door")    # 7 Dec 2026 19:44Z, TESTLAB: row_count passed X1 and its builder was never told B8 was open
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
