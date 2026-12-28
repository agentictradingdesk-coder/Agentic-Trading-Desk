#!/usr/bin/env python3
"""Start any project: the owner's brief, a team designed from the job, and the team built from that design.

usage: python3 tools/team_design.py brief <BRIEF.md>                     write an empty brief (the owner's ten answers)
       python3 tools/team_design.py check-brief <BRIEF.md>               the brief is complete and in its shape
       python3 tools/team_design.py check <TEAM_DESIGN.md> <BRIEF.md>    the design is complete, small and judged
       python3 tools/team_design.py proposal <TEAM_DESIGN.md> <BRIEF.md>  the one page the owner reads and answers first
       python3 tools/team_design.py apply <TEAM_DESIGN.md> <BRIEF.md> <team folder>   used by tools/new_team.py --design
why: book chapter 19
The owner decides only what only the owner can decide (the brief: ten answers). Everything else is designed from research
and written in TEAM_DESIGN.md, where every role has a goal, the tools it may use, where it may write, what it reads, what it
must never do, whom it hands its work to, who judges it, and the source the role came from (a named firm, project or
paper, or "my opinion"). Every first task names its role and its pass rule, written before it starts. The design also says
which parts of the lab's machinery the job needs, and why: records (Part 4), the research desk (Part 5), decisions with
money (Part 6). A role is never its own judge, the team is small (2 to 9 roles of its own: AutoAgents and Team Topologies),
and a reviewer outside the builders judges something. apply writes each role as a role file, a notebook and a start
message, keeps only the template roles the design names, writes the first tasks, and adds the design to the template's
register of designs (docs/TEAM_DESIGNS.md), so the next design can read what earlier ones did. When the brief keeps
money, a connector whose tools (given as '[tools: a, b]' in its reason) place or change an order, trade or pay fails,
whatever its read or write label.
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
import datetime
import json
import os
import re
import shutil
import sys
import tomllib

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team as team_page  # noqa: E402

HERE = team_page.template(os.path.dirname(os.path.dirname(_TOOLFILE)))      # the project a new team is made from
BRIEF_FIELDS = [
    ("project", "the project's name"),
    ("goal", "what the team must achieve, in one or two sentences"),
    ("expertise", "how well you know this work (none, some, expert), and in which parts you are strong and weak"),
    ("parts", "how many parts or phases you see the project in, and what each delivers; or 'propose them'"),
    ("audience", "who the work is for"),
    ("budget", "money a month for agents and services, in dollars (a number), and the most one task may spend"),
    ("deadline", "the first result by (YYYY-MM-DD)"),
    ("owner keeps", "what only the owner does or decides (approvals, money, publishing, hiring)"),
    ("may publish", "what the team may put out in public without the owner's yes: nothing, drafts only, ... (a list)"),
    ("success looks like", "how the owner will know the first month worked, in a number or a thing he can see"),
]
ROLE_FIELDS = ["goal", "tools", "writes", "reads", "never", "hands to", "judged by", "connectors", "skills", "source"]
ALLOWED_TOOLS = {"Read", "Grep", "Glob", "Bash", "Write", "Edit", "WebFetch", "WebSearch"}
def template_roles(root=HERE):
    """The roles the project this tool lives in has today (the template's crew, or a project's own)."""
    d = os.path.join(root, ".claude", "agents")
    return sorted(f[:-3] for f in os.listdir(d) if f.endswith(".md")) if os.path.isdir(d) else []
MACHINERY = ["records (Part 4)", "research desk (Part 5)", "decisions with money (Part 6)"]
MODEL = "claude-opus-5-6"


def fields(block):
    """'- key: answer' lines; a line that continues the one before it (a wrapped answer: not blank, not a new '- ' item,
    heading or table row) is part of that answer, never dropped."""
    out, last = {}, None
    for line in block.splitlines():
        m = re.match(r"^- ([a-z][A-Za-z0-9 ()']*):\s*(.*)$", line)
        if m:
            last = m.group(1).strip()
            out[last] = m.group(2).strip()
        elif last and line.strip() and not line.lstrip().startswith(("- ", "#", "|")):
            out[last] = (out[last] + " " + line.strip()).strip()
        else:
            last = None
    return out


# a tool name that places or changes an order, trades or moves money (its words, split at _ - and capitals)
MONEY_WORDS = {"trade", "trades", "trading", "buy", "sell", "transfer", "withdraw", "withdrawal", "pay", "payment", "payments",
               "payout", "swap", "deposit"}
ORDER_VERBS = {"place", "submit", "create", "new", "cancel", "modify", "replace", "amend", "close", "edit", "update", "send", "make"}


def money_tool(name):
    w = {x.lower() for x in re.split(r"[_\-\s]+|(?<=[a-z])(?=[A-Z])", name) if x}
    return bool(w & MONEY_WORDS) or bool(w & {"order", "orders"} and w & ORDER_VERBS)


def tools_of(why):
    """The tool list a connector's reason gives ('... [tools: a, b]'), or [] when none is given."""
    m = re.search(r"\[tools:\s*([^\]]*)\]", why)
    return [t.strip() for t in m.group(1).split(",") if t.strip()] if m else []


def read_brief(path):
    return fields(open(path).read())


def brief_problems(path):
    if not os.path.isfile(path):
        return [f"{path} does not exist"]
    b, bad = read_brief(path), []
    for k, _ in BRIEF_FIELDS:
        v = b.get(k, "")
        if not v or v.startswith("<"):
            bad.append(f"the brief does not answer '{k}'")
    if b.get("budget") and not re.search(r"\d", b["budget"]):
        bad.append("the budget has no number in dollars")
    if b.get("expertise") and not re.match(r"^(none|some|expert)\b", b["expertise"].lower()):
        bad.append("the expertise answer starts with none, some or expert, then says in which parts")
    if b.get("deadline") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", b["deadline"]):
        bad.append("the deadline is not a date YYYY-MM-DD")
    hope = os.path.join(HERE, "tools", "hope_words.txt")
    words = [w.strip().lower() for w in open(hope).read().splitlines() if w.strip() and not w.startswith("#")] if os.path.isfile(hope) else []
    text = " ".join(b.get(k, "") for k in ("goal", "success looks like")).lower()
    for w in words:
        if re.search(rf"\b{re.escape(w)}\b", text):
            bad.append(f"the goal or success line hopes ('{w}'): say what must be true, not what you wish")
    return bad


def slug(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def read_design(path):
    text = open(path).read()
    sec = {m.group(1).strip(): m.group(2) for m in re.finditer(r"^## (.+?)\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)}
    roles = {}
    for m in re.finditer(r"^### (.+?)\s*$(.*?)(?=^### |^## |\Z)", sec.get("Roles", ""), re.M | re.S):
        roles[m.group(1).strip()] = fields(m.group(2))
    tasks = []
    for line in sec.get("First tasks", "").splitlines():
        m = re.match(r"^- (T\d+): (.+?) \| role: (.+?) \| pass if: (.+?)(?: \| after: (.+))?$", line.strip())
        if m:
            tasks.append({"id": m.group(1), "task": m.group(2).strip(), "role": m.group(3).strip(), "pass": m.group(4).strip(),
                          "after": [x.strip() for x in (m.group(5) or "").split(",") if x.strip()]})
        elif line.strip().startswith("- "):
            tasks.append({"bad": line.strip()})
    top = fields(text.split("## ", 1)[0])
    mach = fields(sec.get("Machinery", ""))
    top["_considered"] = [l.strip()[2:] for l in sec.get("Considered roles", "").splitlines() if l.strip().startswith("- ")]
    top["_questions"] = [l.strip()[2:] for l in sec.get("Questions for the owner", "").splitlines() if l.strip().startswith("- ")]
    top["_parts"] = [l.strip()[2:] for l in sec.get("Parts", "").splitlines() if l.strip().startswith("- ")]
    top["_plan"] = [l.strip()[2:] for l in sec.get("Plan per member", "").splitlines() if l.strip().startswith("- ")]
    return top, roles, tasks, mach


def connectors_of(f):
    """[(name, access, why)] from 'name (read|write): why; ...', or [] for 'none'; a line in another shape -> (None, text, '')."""
    v = f.get("connectors", "").strip()
    if v.lower() == "none":
        return []
    out = []
    for part in [x.strip() for x in v.split(";") if x.strip()]:
        m = re.fullmatch(r"([a-z0-9_-]+) \((read|write)\): (.+)", part)
        out.append((m.group(1), m.group(2), m.group(3).strip()) if m else (None, part, ""))
    return out


def skills_of(f):
    v = f.get("skills", "").strip()
    return [] if v.lower() == "none" else [x.strip() for x in v.split(",") if x.strip()]


def design_problems(path, brief_path):
    bad = brief_problems(brief_path)
    if not os.path.isfile(path):
        return bad + [f"{path} does not exist"]
    top, roles, tasks, mach = read_design(path)
    keep = [k.strip() for k in top.get("keep from the template", "").split(",") if k.strip() and k.strip() != "none"]
    have = template_roles()
    for k in keep:
        if k not in have:
            bad.append(f"'{k}' is not a template role ({', '.join(have)})")
    if not 2 <= len(roles) <= 9:
        bad.append(f"the design has {len(roles)} roles of its own: a team is 2 to 9")
    names = set(roles) | set(keep) | {"owner", "skeptic"}
    slugs = [slug(r) for r in roles]
    if len(set(slugs)) != len(slugs) or set(slugs) & set(have + ["skeptic", "owner"]):
        bad.append("two roles share a name, or a role takes the name of a template role, the owner or Skeptic")
    bb = read_brief(brief_path) if os.path.isfile(brief_path) else {}
    money_kept = bool(re.search(r"money|trade|order", bb.get("owner keeps", "").lower()))
    for r, f in roles.items():
        for k in ROLE_FIELDS:
            if not f.get(k) or f[k].startswith("<"):
                bad.append(f"{r}: '{k}' is not written")
        tools = [t.strip() for t in f.get("tools", "").split(",") if t.strip()]
        if any(t not in ALLOWED_TOOLS for t in tools):
            bad.append(f"{r}: a tool outside {', '.join(sorted(ALLOWED_TOOLS))}")
        judges = [j.strip() if j.strip() in roles else j.strip().lower() if j.strip().lower() in ("owner", "skeptic") else j.strip() for j in f.get("judged by", "").split(",") if j.strip()]
        if r in judges or slug(r) in [slug(j) for j in judges]:
            bad.append(f"{r}: judges its own work")
        for j in judges:
            if j.startswith("check:") and not os.path.isfile(os.path.join(HERE, "tools", j[6:].strip() + ".py")):
                bad.append(f"{r}: judged by '{j}', a program the template does not have (tools/{j[6:].strip()}.py)")
            if j not in names and not j.startswith("check:"):
                bad.append(f"{r}: judged by '{j}', who is not in the team (a role, a kept template role, Skeptic, the owner, or check:<program>)")
        for h in [x.strip() for x in f.get("hands to", "").split(",") if x.strip()]:
            if h not in names:
                bad.append(f"{r}: hands its work to '{h}', who is not in the team")
        for name_, access, why in connectors_of(f):
            if name_ is None:
                bad.append(f"{r}: a connector in another shape: '{access[:50]}' (write 'name (read): why' or 'name (write): why, owner approves each use')")
            elif len(why) < 10:
                bad.append(f"{r}: connector {name_} has no reason")
            elif access == "write" and "owner approves" not in why.lower():
                bad.append(f"{r}: connector {name_} can change things outside: its reason must say the owner approves each use")
            elif money_kept and any(money_tool(t) for t in tools_of(why)):
                bad.append(f"{r}: connector {name_} offers {', '.join(t for t in tools_of(why) if money_tool(t))}, which can place an order "
                           f"or move money, and the brief keeps money with the owner: no connector whose tools trade, order or pay, "
                           f"whatever its read or write label")
            elif access == "write" and money_kept and re.search(r"\b(trade|trades|trading|buy|sell|broker|brokerage|transfer|payment|pay|place an order|placing orders)\b", (name_ + " " + why).lower()):
                bad.append(f"{r}: connector {name_} could place an order or move money, and the brief keeps money with the owner: no write connector to a broker or a payment service")
        for sk in skills_of(f):
            drafted = os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(path)), "skills", sk, "SKILL.md"))
            if not os.path.isdir(os.path.join(HERE, ".claude", "skills", sk)) and not drafted:
                bad.append(f"{r}: skill '{sk}' is neither in the template's .claude/skills/ nor drafted beside the design (skills/{sk}/SKILL.md): the designer writes the skills its roles need")
        if f.get("writes") and any(p.strip().startswith(("/", "..")) or p.strip() in ("*", "**") for p in f["writes"].split(",")):
            bad.append(f"{r}: writes outside the project or everywhere")
    if not any("skeptic" in [j.strip() for j in f.get("judged by", "").split(",")] or "owner" in f.get("judged by", "") for f in roles.values()):
        bad.append("nobody outside the builders judges anything: name Skeptic or the owner as a judge of at least one role")
    for mname in MACHINERY:
        v = mach.get(mname, "")
        if not re.match(r"^(yes|no), because .{10,}", v):
            bad.append(f"machinery '{mname}': write 'yes, because ...' or 'no, because ...'")
    b = read_brief(brief_path) if os.path.isfile(brief_path) else {}
    if re.match(r"^yes", mach.get("decisions with money (Part 6)", "")) and "money" not in b.get("owner keeps", "").lower():
        bad.append("the job moves money, and the brief does not say the owner keeps the money decisions")
    if len(top.get("owner's expertise used", "")) < 20:
        bad.append("the design does not say how it uses the owner's expertise (- owner's expertise used: where the owner judges, and which role or check covers what he does not know)")
    if not top["_considered"]:
        bad.append("no '## Considered roles': list the roles you thought of adding, each '- Name: own role | merged into Role | left out, because ...'")
    for c in top["_considered"]:
        m = re.match(r"^(.+?): (own role|merged into (.+?)|left out), because (.{10,})$", c)
        if not m:
            bad.append(f"a considered role in another shape: '{c[:60]}'")
        elif m.group(2) == "own role" and m.group(1).strip() not in roles:
            bad.append(f"considered role '{m.group(1).strip()}' is called its own role but is not in ## Roles")
        elif m.group(3) and m.group(3).strip() not in roles and m.group(3).strip() not in keep:
            bad.append(f"considered role '{m.group(1).strip()}' is merged into '{m.group(3).strip()}', which is not in the team")
    part_ids = []
    if not top["_parts"]:
        bad.append("no '## Parts': the project's parts or phases, each '- P1: name: what it delivers | roles: Role, Role'")
    for pl in top["_parts"]:
        m = re.match(r"^(P\d+): (.+?) \| roles: (.+)$", pl)
        if not m:
            bad.append(f"a part in another shape: '{pl[:60]}'")
            continue
        part_ids.append(m.group(1))
        for r_ in [x.strip() for x in m.group(3).split(",") if x.strip()]:
            if r_ not in roles and r_ not in keep:
                bad.append(f"part {m.group(1)} names '{r_}', who is not in the team")
    planned = {}
    for pl in top["_plan"]:
        m = re.match(r"^(.+?): (.{10,})$", pl)
        if m:
            planned[m.group(1).strip()] = m.group(2)
            for pid in re.findall(r"\b(P\d+)\b", m.group(2)):
                if pid not in part_ids:
                    bad.append(f"the plan for {m.group(1).strip()} names part {pid}, which is not in ## Parts")
    for r in roles:
        if r not in planned:
            bad.append(f"no plan for {r} in '## Plan per member' ('- {r}: P1: what it does; P2: ...')")
    if not top["_questions"]:
        bad.append("no '## Questions for the owner': what you still need from him (or '- none, because ...')")
    if not tasks:
        bad.append("no first tasks")
    for t in tasks:
        if "bad" in t:
            bad.append(f"a first task in another shape: {t['bad'][:60]} (write '- T1: what | role: Name | pass if: rule')")
        elif t["role"] not in roles and t["role"] not in keep:
            bad.append(f"{t['id']}: role '{t['role']}' is not in the design")
        else:
            earlier = [x["id"] for x in tasks[:tasks.index(t)] if "id" in x]
            for a_ in t["after"]:
                if a_ not in earlier:
                    bad.append(f"{t['id']}: comes after '{a_}', which is not an earlier first task")
    return bad


def role_file(name, f):
    s = slug(name)
    return (f"---\nname: {s}\ndescription: {name}. {f['goal']}\ntools: {f['tools']}\nmodel: {MODEL}\nmemory: project\n---\n"
            f"You are {name}, of the team.\nJob: {f['goal']}\nReads: {f['reads']}\nWrites: {f['writes']}, and your notebook.\n"
            f"Never: {f['never']}; open data/hidden/; change a check, a test, a role file or anything in tools/; mark your own work.\n"
            f"Hands to: {f['hands to']}. Judged by: {f['judged by']}.\n"
            f"Connectors: {f['connectors']} (only those the owner has connected and named for you in team.toml). Skills: {f['skills']}.\n"
            + ("" if "Bash" in f["tools"] else f"Answers to messages: you have no shell, so write each as a file in {outbox_of(f)}/ (prompts/start_inbox.md, step 4).\n") +
            f"End: the stop routine in AGENTS.md. Your work is done when the one who judges it says it passes, not before.\n"
            f"Why this role: {f['source']}\n")


def start_message(name, f):
    return (f"You are starting as {name}. Read AGENTS.md, your role file (.claude/agents/{slug(name)}.md), docs/BRIEF.md and "
            f"docs/TEAM_DESIGN.md, then the task named below and its PROGRESS.md if there is one.\n"
            f"1. Say back in three lines what the task asks, what you will hand to {f['hands to']}, and how {f['judged by']} will judge it.\n"
            f"2. Do the next open item of the task's checklist, within your limits.\n"
            f"3. Stop with the stop routine in AGENTS.md.\nTask: work/<task>/TASK.md\n")


def outbox_of(f):
    """Where a role with no shell leaves its answers for the mail program: a folder of its own, inside its first place to write."""
    first = f["writes"].split(",")[0].strip()
    return (first.split("*")[0].rstrip("/") or "notes") + "/outbox"


def mail_for(t, keep, new, carriers=()):
    """team.toml with the mail for this team: its members, no box for a role that left, and who takes what is stuck; and
    [state] members: the roles that carry a job over several runs (tools/job_state.py looks before each of theirs)."""
    t = re.sub(r"^(\[state\][^\[]*?^members\s*=\s*)\[[^\]]*\]", lambda m: m.group(1) + json.dumps(sorted(set(carriers))), t, count=1, flags=re.M | re.S)
    if "inbox" not in tomllib.loads(t):
        return t
    box = tomllib.loads(t)["inbox"]
    members = keep + [slug(n) for n in new]
    lead = "maestro" if "maestro" in keep else "owner"
    outbox = {m: p for m, p in box.get("outbox", {}).items() if m in members}
    outbox.update({slug(n): outbox_of(f) for n, f in new.items() if "Bash" not in f["tools"] and f["writes"].strip()})
    for key, value in (("members", json.dumps(members)), ("flow_to", json.dumps(lead)),
                       ("outbox", "{" + ", ".join(f"{m} = {json.dumps(p)}" for m, p in outbox.items()) + "}")):
        t = re.sub(rf"^({key}\s*=\s*)(\[[^\]]*\]|\{{[^}}]*\}}|\"[^\"]*\")", lambda m: m.group(1) + value, t, count=1, flags=re.M)
    return t


def apply(path, brief_path, team):
    bad = design_problems(path, brief_path)
    if bad:
        sys.exit("REFUSED: the design does not pass its check:\n  " + "\n  ".join(bad))
    top, roles, tasks, mach = read_design(path)
    keep = [k.strip() for k in top.get("keep from the template", "").split(",") if k.strip() and k.strip() != "none"]
    agents = os.path.join(team, ".claude", "agents")
    for r in template_roles(team):                # the template roles the design does not keep leave the team
        if r not in keep:
            for p in (os.path.join(agents, r + ".md"), os.path.join(team, "prompts", f"start_{r}.md")):
                if os.path.isfile(p):
                    os.remove(p)
            shutil.rmtree(os.path.join(team, ".claude", "agent-memory", r), ignore_errors=True)
    for name, f in roles.items():
        s = slug(name)
        open(os.path.join(agents, s + ".md"), "w").write(role_file(name, f))
        os.makedirs(os.path.join(team, ".claude", "agent-memory", s), exist_ok=True)
        open(os.path.join(team, ".claude", "agent-memory", s, "MEMORY.md"), "w").write(f"# {name}: notebook\n\nWhat {name} learned that the next session must know. One line each, dated.\n")
        open(os.path.join(team, "prompts", f"start_{s}.md"), "w").write(start_message(name, f))
    # team.toml: [crew.writes] and [crew.forbidden_tools] for the roles the team has now
    p = os.path.join(team, "team.toml"); t = open(p).read()
    # a kept role's line is read with tomllib and written again whole: an entry may run over several lines (6 Dec 2026:
    # archie's two-line writes were cut by a one-line match, and team.toml stopped loading)
    had = tomllib.loads(t).get("crew", {})
    writes = "".join(f"{r} = {json.dumps(had['writes'][r])}\n" for r in keep if r in had.get("writes", {}))
    writes += "".join(f'{slug(n)} = [' + ", ".join(f'"{w.strip()}"' for w in f["writes"].split(",") if w.strip()) + "]\n" for n, f in roles.items())
    t = re.sub(r"(^\[crew\.writes\][^\n]*\n)(.*?)(?=^\s*$|^\[)", lambda m: m.group(1) + writes, t, count=1, flags=re.M | re.S)
    forb = "".join(f"{r} = {json.dumps(had['forbidden_tools'][r])}\n" for r in keep if r in had.get("forbidden_tools", {}))
    forb += "".join(f'{slug(n)} = ["Agent"]\n' for n in roles)
    t = re.sub(r"(^\[crew\.forbidden_tools\][^\n]*\n)(.*?)(?=^\s*$|^\[)", lambda m: m.group(1) + forb, t, count=1, flags=re.M | re.S)
    t = mail_for(t, keep, roles, [slug(tk["role"]) for tk in tasks])
    open(p, "w").write(t)
    sk_src = os.path.join(os.path.dirname(os.path.abspath(path)), "skills")
    if os.path.isdir(sk_src):                      # the skills the designer drafted, installed as DRAFT until the owner adopts them
        for sk in sorted(os.listdir(sk_src)):
            if os.path.isfile(os.path.join(sk_src, sk, "SKILL.md")):
                dst = os.path.join(team, ".claude", "skills", sk)
                shutil.copytree(os.path.join(sk_src, sk), dst, dirs_exist_ok=True)
                open(os.path.join(dst, "STATUS.md"), "w").write("DRAFT: written by the team's designer. Not adopted: the owner adopts a skill after its paired test (book chapter 13).\n")
    open(os.path.join(team, "docs", "PROPOSAL.md"), "w").write(proposal(path, brief_path))
    shutil.copyfile(brief_path, os.path.join(team, "docs", "BRIEF.md"))
    shutil.copyfile(path, os.path.join(team, "docs", "TEAM_DESIGN.md"))
    for tk in tasks:
        d = os.path.join(team, "work", f"{tk['id'].lower()}-{slug(tk['task'])[:40]}")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "TASK.md"), "w").write(f"# {tk['id']}: {tk['task']}\n\n- role: {tk['role']}\n- pass if: {tk['pass']}\n"
                                                    f"- after: {', '.join(tk['after']) or 'nothing: it can start first'}\n"
                                                    "- written: before the task started; never edited after\n")
        for form in ("PROGRESS.md", "YARDSTICK.toml"):       # where it stands, and what the owner counts (book chapters 17 and 18)
            src = os.path.join(team, "work", "_template", form)
            if os.path.isfile(src):
                with open(src, encoding="utf-8") as f, open(os.path.join(d, form), "w", encoding="utf-8") as g:
                    g.write(f.read().replace("<study>", os.path.basename(d)))
    # what only the owner can do before the team starts: connect the services and add the skills the design names
    conns, skills = {}, {}
    used = {}
    for n, f in roles.items():
        for name_, access, why in connectors_of(f):
            used.setdefault(name_, set()).add(access)
    for n, f in roles.items():
        for name_, access, why in connectors_of(f):
            # one block per service and access: a role given read access never inherits another role's write access
            key = name_ if len(used[name_]) == 1 else f"{name_}-{access}"
            c = conns.setdefault(key, {"access": access, "roles": [], "why": []})
            c["roles"].append(slug(n)); c["why"].append(why)
        for sk in skills_of(f):
            skills.setdefault(sk, []).append(n)
    todo = ["# Before the team starts: what only the owner does", "",
            "The design names these outside services and skills. Connecting a service or installing a skill is the owner's",
            "decision: nothing below is done for you. For each service, add the server to .mcp.json and this block to",
            "team.toml, then list the tools each role uses in its role file (tools: ..., mcp__<server>__<tool>; book chapter 22).",
            "A service some roles read and others change appears twice (name-read, name-write): connect it as two servers, so",
            "a role given read access cannot change anything.", ""]
    for name_, c in sorted(conns.items()):
        todo += [f"## Connector: {name_} ({c['access']})", "```", f"[connectors.{name_}]", f'access = "{c["access"]}"',
                 "roles = [" + ", ".join(f'"{r}"' for r in sorted(set(c["roles"]))) + "]", f'why = "{"; ".join(c["why"])[:200]}"', "```", ""]
    for sk, who in sorted(skills.items()):
        todo.append(f"- skill {sk}: for {', '.join(who)}: installed in .claude/skills/{sk}/; "
                    + ("adopted in the template" if os.path.isdir(os.path.join(HERE, ".claude", "skills", sk)) else "a DRAFT by the designer: run its paired test, then adopt it or drop it (chapter 5)"))
    qs = top.get("_questions", [])
    if qs:
        todo += ["", "## Questions the designer still has for you", ""] + [f"- {q}" for q in qs]
    if not conns and not skills:
        todo.append("Nothing: the design names no outside service and no skill.")
    open(os.path.join(team, "docs", "OWNER_TODO.md"), "w").write("\n".join(todo) + "\n")
    reg = os.environ.get("TEAM_DESIGNS_REGISTER") or os.path.join(HERE, "docs", "TEAM_DESIGNS.md")     # the template's register (a test passes its own)
    if not os.access(reg if os.path.isfile(reg) else os.path.dirname(reg), os.W_OK):
        return                                     # the empty project is read-only here: the design itself is in the new project
    if not os.path.isfile(reg):
        open(reg, "w").write("# Team designs\n\nEvery team built from a design, and how its pilot went. Read before designing the next team.\n\n"
                             "| date | project | roles | template roles kept | machinery | pilot result |\n|---|---|---|---|---|---|\n")
    with open(reg, "a") as fh:
        fh.write(f"| {datetime.date.today()} | {read_brief(brief_path)['project']} | {', '.join(roles)} | {', '.join(keep) or 'none'} | "
                 f"{'; '.join(k.split(' (')[0] + ': ' + mach[k].split(',')[0] for k in MACHINERY)} | (to fill after the pilot) |\n")


# ---------- crew/WHO.toml, the page that says who is in the crew and why (tools/who.py; book chapter 20) ----------
HALF_A_YEAR = datetime.timedelta(days=182)
OPEN_LINES = """
## What only you know about your agents

crew/WHO.toml says of every agent what it is for, and what keeps each of its lines. The design does not know all of it. python3 tools/who.py check
names what is still open: what wakes each one, what it may decide alone, and what keeps it from doing what it must never do. A line that nothing
keeps is a wish: build a lock for it, or write "a wish", so that you know.
"""


def who_block(name, job, f):
    """The lines that a design knows already. What it does not know stays empty, and the check asks for it."""
    q = json.dumps
    return "\n".join([f"[agent.{name}]", f"job = {q(job)}", f"for = [{q(f['goal'])}, \"you\"]", 'wakes = ["", ""]          # a clock, its mail, or you?',
                      f"sees = [{q(f['reads'])}, \"\"]", f"may_use = [{q(f['tools'])}, \"tools/start_agent.sh\"]", f"writes = [{q(f['writes'])}, \".claude/hooks/guard_paths.py\"]",
                      f"never = [{q(f['never'])}, \"\"]", 'decides_alone = ["", ""]  # and what not?', 'stops = ["After 40 turns, or when a run has cost too much", "tools/start_agent.sh"]',
                      f"looked_at_by = [{q(f['judged by'])}, \"\"]", f"goes = {datetime.date.today() + HALF_A_YEAR}"]) + "\n"


def who_jobs(a):
    job = a.get("job", [])
    return [job] if isinstance(job, str) else list(job)


def put_before(text, mark, new):
    """The new blocks at the end of their part of the page, before the heading of the next one."""
    i = text.find(mark)
    return text[:i] + new + text[i:] if i >= 0 else text.rstrip("\n") + "\n\n" + new


def who_page(text, design):
    """The page for a design: the agents that are not kept leave it, and the new ones come with what the design knows about them."""
    top, roles, *_ = read_design(design)
    keep = [k.strip() for k in top.get("keep from the template", "").split(",")]
    page = tomllib.loads(text)
    left = [n for n in page.get("agent", {}) if n not in keep]
    lost = {j for n in left for j in who_jobs(page["agent"][n])}
    parts = re.split(r"(?m)^(?=\[)", text)
    out = []
    for part in parts:
        head = part.split("\n", 1)[0]
        name = re.match(r"\[agent\.([\w-]+)\]", head)
        after = re.search(r"(?:\n|#[^\n]*\n)*\Z", part)[0]            # the words before the next block stay, also when this block goes
        if name and name[1] in left:
            out.append(after.lstrip("\n"))
            continue
        if head == "[jobs]":
            part = "\n".join(x for x in part.split("\n") if not any(x.startswith(json.dumps(j)) for j in lost)).rstrip("\n")
            part += "".join(f"\n{json.dumps(job)} = {json.dumps(f['goal'])}" for job, f in roles.items()) + "\n\n"
        if head == "[[apart]]":
            p = tomllib.loads(part)["apart"][0]
            others = p.get("from")
            still = others if others == "all" else [o for o in others if o not in lost]
            if p["job"] in lost or not still:
                out.append(after.lstrip("\n"))
                continue
            if still != others:
                part = part.replace(next(x for x in part.split("\n") if x.startswith("from")), f"from = {json.dumps(still)}")
        out.append(part)
    does = {n: who_jobs(page["agent"][n])[0] for n in page.get("agent", {}) if n in keep} | {slug(job): job for job in roles}
    judged = [(does[j], job) for job, f in roles.items() for j in map(slug, f["judged by"].split(",")) if j in does]       # who judges it is a pair as well
    new = put_before("".join(out), "# ---------- 3.", "".join(f'[[apart]]\njob = {json.dumps(a)}\nfrom = [{json.dumps(b)}]\nwhy = "fresh eyes"\nbecause = "It looks at that work"\n\n' for a, b in judged))
    new = put_before(new, "# ---------- 4.", "".join(who_block(slug(job), job, f) + "\n" for job, f in roles.items()))
    return new


def who_begins(folder, design=None):
    """A new project (tools/new_team.py): every agent is asked again in half a year, and the crew is that of the design."""
    path = os.path.join(folder, "crew", "WHO.toml")
    with open(path, encoding="utf-8") as fh:
        text = re.sub(r"(?m)^goes = [\d-]+", f"goes = {datetime.date.today() + HALF_A_YEAR}", fh.read())
    if design:
        text = who_page(text, design)
    tomllib.loads(text)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    todo = os.path.join(folder, "docs", "OWNER_TODO.md")
    if design and os.path.isfile(todo):
        with open(todo, "a", encoding="utf-8") as fh:
            fh.write(OPEN_LINES)


def proposal(path, brief_path):
    """The one page the owner reads and answers before anything is built."""
    top, roles, tasks, mach = read_design(path)
    b = read_brief(brief_path)
    keep = [k.strip() for k in top.get("keep from the template", "").split(",") if k.strip() and k.strip() != "none"]
    out = [f"# Proposal: a team for {b.get('project', '?')}", "", f"Goal: {b.get('goal', '')}", "",
           "What you know, and how the team uses it: " + top.get("owner's expertise used", ""), "", "## The parts of the project", ""]
    out += [f"- {p}" for p in top["_parts"]] + ["", "## The team", ""]
    out += [f"- **{n}**: {f['goal'].rstrip('.')}. Judged by {f['judged by']}." for n, f in roles.items()]
    out += [f"- kept from the template: {', '.join(keep) or 'none'}", "", "## Roles considered, and what was decided", ""]
    out += [f"- {c}" for c in top["_considered"]] + ["", "## Connectors you need to install (only you can)", ""]
    grouped = {}
    for n, f in roles.items():
        for c in connectors_of(f):
            g = grouped.setdefault((c[0], c[1]), {"roles": [], "why": c[2]})
            g["roles"].append(n)
    out += [f"- {k[0]} ({'can change things' if k[1] == 'write' else 'read only'}) for {', '.join(g['roles'])}: {g['why']}" for k, g in grouped.items()] or ["- none"]
    out += ["", "## Skills (written by the designer as drafts; you adopt each after its test)", ""]
    sk = [(n, x) for n, f in roles.items() for x in skills_of(f)]
    out += [f"- {x} for {n}" for n, x in sk] or ["- none"]
    out += ["", "## The plan for each team member", ""] + [f"- {p}" for p in top["_plan"]]
    out += ["", "## The first tasks", ""] + [f"- {t['id']} ({t['role']}): {t['task']}. Pass if {t['pass']}." + (f" After {', '.join(t['after'])}." if t.get('after') else "") for t in tasks if "id" in t]
    out += ["", "## Machinery", ""] + [f"- {k}: {v}" for k, v in mach.items()]
    out += ["", "## Questions for you before the team is built", ""] + [f"- {q}" for q in top["_questions"]]
    return "\n".join(out) + "\n"


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "brief":
        if os.path.exists(a[1]):
            sys.exit(f"REFUSED: {a[1]} exists")
        open(a[1], "w").write("# Brief\n\nThe owner's answers. Everything else is designed from research.\n\n" +
                              "".join(f"- {k}: <{h}>\n" for k, h in BRIEF_FIELDS))
        print(f"written: {a[1]}")
        return
    if a[0] == "check-brief":
        bad = brief_problems(a[1])
    elif a[0] == "check":
        bad = design_problems(a[1], a[2])
    elif a[0] == "proposal":
        bad = design_problems(a[1], a[2])
        if bad:
            sys.exit("REFUSED: the design does not pass its check:\n  " + "\n  ".join(bad))
        text = proposal(a[1], a[2])
        dest = os.path.join(os.path.dirname(os.path.abspath(a[1])), "PROPOSAL.md")
        open(dest, "w").write(text)
        print(text)
        print(f"written: {dest}")
        return
    elif a[0] == "apply":
        apply(a[1], a[2], a[3])
        print(f"applied: {a[1]} to {a[3]}")
        return
    else:
        sys.exit(__doc__)
    for b in bad:
        print("FAIL  " + b)
    print("PASS" if not bad else f"{len(bad)} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
