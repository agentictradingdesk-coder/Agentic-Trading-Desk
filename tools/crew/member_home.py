#!/usr/bin/env python3
"""Each crew member's home: one folder with its one page (who it is, its scheduled tasks, every ability with its
procedure, keeper and settings), its notes, its start prompt for its own thread, and links to its files.

usage: python3 tools/member_home.py build [<member> ...]   build (or rebuild) the homes; all members by default
       python3 tools/member_home.py check                  exit 1 when a home is missing or its page is older than its sources
       python3 tools/member_home.py show <member>          print the page it would write, write nothing
why: book chapter 20: whoever opens a member's folder finds its job, its tasks and its notes in one place.
Sources, never edited here: team.toml [crew_split] (members, homes, abilities, settings) and [inbox] (duties);
tools/proc/procedures/<id>.toml (the keeper's procedures); docs/procedures/*.md (their meaning). The page
MEMBER_<NAME>.md is written whole from them each build (never edit it: edit a source and build again). NOW, DECISIONS,
JOURNAL and ROUNDS are the member's own: created once when missing, never overwritten.
"""
import datetime
import hashlib
import os
import re
import sys
import tomllib

LAB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))      # tools/crew/member_home.py
SEATS = os.environ.get("MEMBER_HOME_SEATS", "${DATA_DRIVE}/LAB_DATA/SEATS")   # tests: a scratch folder
TEAM = os.environ.get("MEMBER_HOME_TEAM", os.path.join(LAB, "team.toml"))        # tests: a staged team.toml
ZONE_NOTE = "the owner's time is UTC+1 (Europe/Berlin)"

LESSONS = {"baker": ["docs/NIGHTLY_LESSONS.md"], "tidy": ["docs/DISK_LESSONS.md"], "scribe": ["docs/LIVE_LESSONS.md"],
           "sleuth": ["docs/RESEARCH_LESSONS.md"], "labowner": ["docs/CODING_LESSONS.md", "docs/TESTING_LESSONS.md"],
           "archie": ["lessons/"], "maestro": []}
PAGES = {"baker": ["docs/procedures/BAKER_PROCEDURES.md"], "tidy": ["docs/procedures/TIDY_PROCEDURES.md"],
         "maestro": ["docs/procedures/MAESTRO_PROCEDURES.md"],
         "labowner": ["testlab/PROCEDURE_TOOL_V1.md", "testlab/FLOW.md"]}
# 8 Dec 2026 19:2xZ TESTLAB: the lab owner's own
# keeper, apart from the keepers that check the builders and testers
KEEPERS_OWN = ["testlab/keeper/lab_install.py (a lab program goes live only with a test that passes and a proof; every install "
               "a row in testlab/keeper/INSTALLS.tsv; `python3 testlab/keeper/lab_install.py check`)",
               "testlab/keeper/flow_guard.py S16 (every minute: a lab program changed without the install is written to "
               "testlab/keeper/LIVE_EDITS.tsv and is a lab owner case until put back or installed)",
               "testlab/keeper/keeper.py `_rule` (a ruling is refused unless it names every ruling on its tool filed after it was written)"]
KEEPERS_LAB = ["testlab/keeper/keeper.py (the step keeper, `testlab/k`)", "testlab/keeper/flow_guard.py (S1-S16, every minute)",
               "testlab/keeper/scheduler.py (the batch of 5, `testlab/k batch`)", "testlab/keeper/t3_runner.py (fault checks, one per tool)",
               "testlab/keeper/real_runner.py (real-day tests and V1)", "testlab/keeper/hook.py (a member's stop while its step is open)"]
HOW = {
    "sleuth": "You work with the owner on analysing the market. "
              "You have no clock of your own: the owner is your schedule. You call your abilities for one job each.",
    "maestro": "Every morning the owner checks in with you and sets the team's goals. "
               "You turn his goals into each member's work and follow "
               "them through the day.",
}


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def berlin(hhmm):
    h, m = (int(x) for x in hhmm.split(":"))
    return f"{(h + 1) % 24:02d}:{m:02d}"


def load_team():
    with open(TEAM, "rb") as fh:
        return tomllib.load(fh)


def procs(mid):
    p = os.path.join(LAB, "tools", "proc", "procedures", mid + ".toml")
    if not os.path.isfile(p):
        return []
    with open(p, "rb") as fh:
        return tomllib.load(fh).get("procedure", [])


def page_procs(member):
    """The procedures its own page names, in page order: (id, name, when). Two formats are read: a heading
    "## P3 Day built right (daily at 09:30Z, once D is built)" and a table row "| P2 | machine and drives watch | keeper,
    every hour at :05 | ... |"."""
    out = []
    for pg in PAGES.get(member, []):
        p = os.path.join(LAB, pg)
        if not os.path.isfile(p):
            continue
        for line in open(p, encoding="utf-8"):
            m = re.match(r"^## ([PG]\d+) ([^(]+?)(?: \((.*)\))?\s*$", line)
            if m:
                out.append((m.group(1), m.group(2).strip(), (m.group(3) or "").strip()))
                continue
            m = re.match(r"^\| ([PGC]\d+) \| ([^|]+?) \| ([^|]+?) \|", line)
            if m:
                out.append((m.group(1), m.group(2).strip(), m.group(3).strip()))
    seen, uniq = set(), []
    for x in out:
        if x[0] not in seen:
            seen.add(x[0])
            uniq.append(x)
    return uniq


def clock(pr):
    e = pr.get("every", "")
    if e == "minute":
        return "every minute"
    if e == "hour":
        return f"every hour at :{int(pr.get('at_minute', 0)):02d}" + (f" from {pr['from_hour']:02d}Z" if "from_hour" in pr else "")
    if e == "day":
        return f"daily {pr.get('at', '?')}Z ({berlin(pr['at'])} the owner)" if pr.get("at") else "daily"
    if e == "week":
        return f"weekly, day {pr.get('weekday', '?')} at {pr.get('at', '?')}Z"
    return "when needed"


def duties(team, mid):
    out = []
    for d in team["inbox"].get("duty", []):
        if d.get("member") != mid:
            continue
        if "daily_at" in d:
            when = f"daily {d['daily_at']}Z ({berlin(d['daily_at'])} the owner)"
        elif "every_hour_at" in d:
            when = f"every hour at :{int(d['every_hour_at']):02d}"
        else:
            when = "?"
        out.append(f"{d.get('title', d['name'])}: {when} (team.toml [[inbox.duty]] name = \"{d['name']}\")")
    return out


def abilities_of(split, team, member):
    """The former members this member calls: (inbox ids, job) grouped by base name."""
    out = []
    for base, who in split.get("ability_of", {}).items():
        if who != member:
            continue
        ids = [m for m in team["inbox"]["members"] if m.rstrip("0123456789") == base]
        out.append((base, split.get("ability_name", {}).get(base, base), ids))
    return out


def sources_hash(team, member, mid, called):
    h = hashlib.sha256()
    h.update(repr(team.get("crew_split", {})).encode())
    h.update(repr([d for d in team["inbox"].get("duty", []) if d.get("member") in [mid] + [i for _, _, ids in called for i in ids]]).encode())
    for x in [mid] + [b for b, _, _ in called]:
        p = os.path.join(LAB, "tools", "proc", "procedures", x + ".toml")
        if os.path.isfile(p):
            h.update(open(p, "rb").read())
    for pg in PAGES.get(member, []):
        if os.path.isfile(os.path.join(LAB, pg)):
            h.update(open(os.path.join(LAB, pg), "rb").read())
    h.update(open(__file__, "rb").read())
    return h.hexdigest()[:16]


def page(team, member, t):
    split = team["crew_split"]
    name = split.get("names", {}).get(member, member.capitalize())
    mid = split.get("inbox_id", {}).get(member, member)          # the inbox name (sleuth reads as strategy)
    home = os.path.join(SEATS, split["home"][member])
    called = abilities_of(split, team, member)
    src = sources_hash(team, member, mid, called)
    L = [f"# {name}: the member's one page",
         "",
         f"Written {stamp(t)} by tools/member_home.py from its sources (sources {src}). Never edit this page: edit a source "
         "(team.toml [crew_split] or [inbox], tools/proc/procedures/<id>.toml, the procedures pages) and run "
         f"`python3 tools/member_home.py build {member}` in {LAB}.",
         "",
         "the owner: \"each team member should have its own thread from now on so I can communicate directly "
         "with each one of them and each member should have a home folder with all the things included as any other member "
         "with their abilities with keepers and settings\". His rule, 15:23:53Z: \"Team members should be actively working and "
         "have scheduled tasks. If one team member has no active scheduled tasks then it becomes an ability of another member "
         "that is only triggered when needed.\" And 15:24:49Z: every job on a member's list is an ability.",
         "",
         "## Who",
         f"- Name: {name}. Inbox name: `{mid}`. Home: `{home}`. Its thread: its own thread in the project.",
         f"- Seat: {split.get('seat', {}).get(member, 'a crew member started by the crew tick (tools/inbox.py)')}.",
         ]
    if member in split.get("works_with_owner", []):
        L.append(f"- Works with the owner: {HOW.get(member, 'yes')}")
    L += ["", "## Scheduled tasks (UTC; " + ZONE_NOTE + ")"]
    sched = duties(team, mid)
    sched += [f"{p['id']} {p['name']}: {clock(p)} (procedure keeper)" for p in procs(mid) if p.get("every") in ("minute", "hour", "day", "week")]
    if member == "labowner":
        sched += ["the flow guard every minute wakes the night run when a case waits 20 min (testlab/keeper/flow_guard.py)",
                  "the scheduler every minute keeps 5 tools in the batch (testlab/keeper/scheduler.py)"]
    L += [f"- {s}" for s in sched] or ["- none: " + ("the owner is its schedule" if member in split.get("works_with_owner", []) else "under the owner's rule this member must get one or become an ability")]
    L += ["", "## Its own abilities (each one job; its procedure, and the keeper that checks it)"]
    own = procs(mid)
    kp = {p["id"]: p for p in own}
    listed = set()
    for pid, pname, when in page_procs(member):
        k = kp.get(pid)
        L.append(f"- {pid} {pname} ({when or (clock(k) if k else 'when needed')})"
                 + (f"; keeper checks {', '.join(k.get('checks', [])) or 'none'} in tools/proc/seats/{mid}.py" if k else ""))
        listed.add(pid)
    for p in own:
        if p["id"] not in listed:
            L.append(f"- {p['id']} {p['name']} ({clock(p)}); keeper checks {', '.join(p.get('checks', [])) or 'none'} in tools/proc/seats/{mid}.py")
    L.append(("- G2 ask for a new tool" if "G1" in listed or "G1" in kp else "- G1 clean up after itself, G2 ask for a new tool")
             + " (every member: docs/procedures/EVERY_SEAT.md)")
    if member == "labowner":
        L += ["- run the batch of 5 tools: `testlab/k batch`, `testlab/k list`",
              "- rule on a block: write the ruling, then `testlab/k _rule <tool> <ruling.md> [step]`",
              "- park a tool that waits for a time (a day not yet whole): `testlab/k _waituntil <tool> <UTC> \"<why>\"` (flow guard S15 wakes its member then)",
              "- reopen a locked test once the tool stands at T2: a row in testlab/rulings/drafts/reopen_pending.tsv (flow guard S12)",
              "- change a lab program: stage it, test the staged copy, write the proof, then "
              "`python3 testlab/keeper/lab_install.py install <staged> <live> <proof> <label> -- <test command>`",
              "- Y1 (the owner's yes) is removed since 8 Dec 16:35Z; `testlab/k _yes` stays his own word, run by the door, never by an agent",
              "- release a finished tool: testlab/keeper/release_testlab.py",
              "- assign a role's steps: `testlab/k _assign <tool> builder|tester <member>`"]
    if member == "sleuth":
        L += ["- research with the owner: the STRATEGY seat's work (its NOW_STRATEGY.md says where it stands)",
              "- its skills, each one job: the-round, model-build-and-test, find-what-is-wrong, market-reading-protocol, "
              "market-curves, adding-groups-to-a-model, reading-metrics, design-the-scoring-first, pro-practice-first, "
              "research-learning-loop"]
    for pg in PAGES.get(member, ["docs/procedures/CREW_PROCEDURES.md"]):
        L.append(f"- What each one means: `{LAB}/{pg}`")
    L += ["", "## The abilities it calls (former members: each does one job when called)"]
    if not called:
        L.append("- none")
    for base, job, ids in called:
        ds = [d for i in ids[:1] for d in duties(team, i)]
        L.append(f"- {base.capitalize()} ({job}): inbox {', '.join(ids)}; role `.claude/agents/{ids[0]}.md`"
                 + (f"; keeper `tools/proc/seats/{base}.py` with `tools/proc/procedures/{base}.toml`" if procs(base) else
                    "; keeper: the test-lab keeper and flow guard" if base in ("builder", "tester") else "")
                 + (f"; scheduled: {'; '.join(ds)}" if ds else ""))
        L.append(f"  call it: `python3 tools/inbox.py send {mid} {ids[0]} \"<the job>\" --file <brief.md>`")
    L += ["", "## Keepers (programs, no AI, that check its procedures on their clocks)"]
    if member == "labowner":
        L += ["- Its own (they check the lab owner itself):"]
        L += [f"  - `{LAB}/{k.split(' ', 1)[0]}` {k.split(' ', 1)[1]}" for k in KEEPERS_OWN]
        L += ["- They check the builders, the testers and the tools:"]
        L += [f"  - `{LAB}/{k.split(' ', 1)[0]}` {k.split(' ', 1)[1]}" for k in KEEPERS_LAB]
    elif own:
        L += [f"- `{LAB}/tools/proc/proc_keeper.py` runs `tools/proc/procedures/{mid}.toml` with `tools/proc/seats/{mid}.py`; "
              f"every check, fix and case is a line in `ops/proc/log.tsv`; now: `python3 -B tools/proc/proc_keeper.py status`"]
    else:
        L.append("- none of its own" + ("; its abilities have theirs (above)" if called else ""))
    L += ["", "## Settings"]
    st = split.get("settings", {}).get(member, [])
    L += [f"- {s}" for s in st] or ["- none of its own"]
    L.append("- shared by every member: team.toml [crew.writes], [crew.forbidden_tools], [inbox] (starts, turns, hops), [usage] (spend per run)")
    L += ["", "## Where its files are (also linked in links/ here)"]
    for label, path in links(member, mid):
        L.append(f"- {label}: `{path}`")
    L += ["", "## Its own notes in this home",
          f"- NOW, DECISIONS, JOURNAL, ROUNDS, HANDOVER (the seat-takeover skill); START_PROMPT_{name.upper().replace(' ', '')}.md starts its thread."]
    return "\n".join(L) + "\n", src


def links(member, mid):
    out = []
    role = os.path.join(LAB, ".claude", "agents", mid + ".md")
    if os.path.isfile(role):
        out.append(("role file", role))
    nb = os.path.join(LAB, ".claude", "agent-memory", mid)
    if os.path.isdir(nb):
        out.append(("notebook", nb))
    ib = os.path.join(LAB, "ops", "inbox", mid)
    if os.path.isdir(ib):
        out.append(("inbox", ib))
    od = os.path.join(LAB, "ops", mid)
    if os.path.isdir(od):
        out.append(("outputs", od))
    for pg in PAGES.get(member, ["docs/procedures/CREW_PROCEDURES.md"]):
        out.append(("procedures page", os.path.join(LAB, pg)))
    pt = os.path.join(LAB, "tools", "proc", "procedures", mid + ".toml")
    if os.path.isfile(pt):
        out.append(("keeper procedures", pt))
        out.append(("keeper checks", os.path.join(LAB, "tools", "proc", "seats", mid + ".py")))
    for x in LESSONS.get(member, []):
        out.append(("lessons", os.path.join(LAB, x)))
    return out


def prompt(team, member):
    split = team["crew_split"]
    name = split.get("names", {}).get(member, member.capitalize())
    mid = split.get("inbox_id", {}).get(member, member)
    folder = split["home"][member]
    home = os.path.join(SEATS, folder)
    lines = [f"You are {name}, a member of the owner's crew, and this is your own thread (the owner: \"each team "
             "member should have its own thread from now on so I can communicate directly with each one of them\").",
             "",
             f"Start: read `{home}/MEMBER_{name.upper().replace(' ', '')}.md` (who you are, your scheduled tasks, every ability "
             f"with its procedure, keeper and settings), then `NOW_{folder}.md`, `DECISIONS_{folder}.tsv`, the last entry of "
             f"`JOURNAL_{folder}.md` and the newest `HANDOVER_{folder}_*.md` in the same folder. The lab is `{LAB}`.",
             ""]
    if member in split.get("works_with_owner", []):
        lines += [HOW.get(member, ""), ""]
    if member != "sleuth" and member != "labowner":
        lines += [f"Your scheduled runs keep running by the clock: the crew tick starts `{mid}` with each duty and the procedure "
                  "keeper checks your procedures. You are the same member. Before you do one of your abilities by hand, check "
                  f"that no run of yours is working: a live pid in `{LAB}/ops/run_locks/{mid}.lock/`. If one is, wait for it or "
                  "work on something else.", ""]
    lines += ["the owner talks to you here. Answer him in very short plain English: the result first, no jargon, at most one "
              "question, times in his time (UTC+1). "
              + ("You work with him: your standing rules are in your NOW and DECISIONS, and they hold (the months that are "
                 "closed stay closed; no new downloads, targets or stops without his word)."
                 if member in split.get("works_with_owner", []) else
                 "Only money and live trading need his yes; everything else in your area is your call."),
              "",
              "Your own procedures, keepers and settings are yours to change: make a twin first (`<file>.pre_"
              f"{name.upper().replace(' ', '')}_<UTC>`), change a staged copy, run the keeper's drill "
              "(`python3 -B tools/proc/proc_drill_crew.py` or your own drill), then install with cp and mv, and write the "
              f"reason with the owner's words in `DECISIONS_{folder}.tsv`. Then rebuild your page: `python3 tools/member_home.py "
              f"build {member}`. Another member's things: ask that member in its thread. Nothing is deleted. Raw data is "
              "never touched. Every time you write comes from the clock (`date -u`).",
              "",
              f"Before you stop: update `NOW_{folder}.md` and add your entry to `JOURNAL_{folder}.md`."]
    return "\n".join(lines) + "\n"


NOTES = {
    "NOW": "# NOW_{F} ({N}'s one page; update after every round) (template V2, seat-takeover)\n\nHome: `{H}`. Its page: MEMBER_{U}.md.\n\n"
           "## 1. GOAL\n## 2. WORK ON\n## 3. CLOSED\n## 4. WHERE WE ARE\n## 4b. RUNNING and waiting\n## 5. NEXT STEP\n"
           "## 6. MISREADINGS TO AVOID\n## 7. IF BLOCKED\nAsk the owner in your thread.\n",
    "DECISIONS": "utc\twho\twords\tsource\n",
    "JOURNAL": "# JOURNAL_{F} (one entry per session: AIM, DONE, LEARNED, MISTAKES, OWNER, FILES, NEXT)\n",
    "ROUNDS": "round\tutc_start\tutc_end\taim\tdone\tresult\tverdict\tfiles\tnext\n",
}


def build(team, member, t):
    split = team["crew_split"]
    name = split.get("names", {}).get(member, member.capitalize())
    folder = split["home"][member]
    home = os.path.join(SEATS, folder)
    os.makedirs(home, exist_ok=True)
    up = name.upper().replace(" ", "")
    text, src = page(team, member, t)
    for fname, body in ((f"MEMBER_{up}.md", text), (f"START_PROMPT_{up}.md", prompt(team, member))):
        p = os.path.join(home, fname)
        tmp = p + f".{os.getpid()}.tmp"
        with open(tmp, "w") as fh:
            fh.write(body)
        os.replace(tmp, p)
    for kind, body in NOTES.items():
        ext = "tsv" if kind in ("DECISIONS", "ROUNDS") else "md"
        p = os.path.join(home, f"{kind}_{folder}.{ext}")
        if not os.path.exists(p):
            with open(p, "w") as fh:
                fh.write(body.format(F=folder, N=name, H=home, U=up))
    ld = os.path.join(home, "links")
    os.makedirs(ld, exist_ok=True)
    for label, path in links(member, split.get("inbox_id", {}).get(member, member)):
        ln = os.path.join(ld, label.replace(" ", "_") + "__" + os.path.basename(path.rstrip("/")))
        if not os.path.lexists(ln) and os.path.exists(path):
            os.symlink(path, ln)
    return home, src


def check(team):
    bad = []
    t = now()
    for m in team["crew_split"]["members"]:
        split = team["crew_split"]
        name = split.get("names", {}).get(m, m.capitalize()).upper().replace(" ", "")
        p = os.path.join(SEATS, split["home"][m], f"MEMBER_{name}.md")
        if not os.path.exists(p):
            bad.append(f"{m}: no page {p}")
            continue
        _, src = page(team, m, t)
        if f"(sources {src})" not in open(p).read():
            bad.append(f"{m}: page older than its sources: python3 tools/member_home.py build {m}")
    return bad


def main(a):
    team = load_team()
    if "crew_split" not in team or "home" not in team["crew_split"]:
        print("REFUSED: team.toml [crew_split] has no home table")
        return 2
    members = team["crew_split"]["members"]
    if a[:1] == ["build"]:
        which = a[1:] or members
        bad = [m for m in which if m not in members]
        if bad:
            print(f"REFUSED: not a member: {', '.join(bad)} (members: {', '.join(members)})")
            return 2
        t = now()
        for m in which:
            home, src = build(team, m, t)
            print(f"{m}: home {home} built (sources {src})")
        return 0
    if a == ["check"]:
        bad = check(team)
        print("\n".join(bad) if bad else f"every home current ({len(members)} members)")
        return 1 if bad else 0
    if len(a) == 2 and a[0] == "show" and a[1] in members:
        print(page(team, a[1], now())[0])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
