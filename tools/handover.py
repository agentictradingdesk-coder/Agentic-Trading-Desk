#!/usr/bin/env python3
"""The team's account switch (lab owner, TESTLAB seat, 9 Dec 2026): the handover procedure, so the agents hand over to a new
account and the whole team restarts in one go under the new coordinator, each agent with the full context of where it is, resuming
its tasks.

Procedure: ${DATA_DRIVE}/LAB_DATA/SEATS/RESTART_TEAM.md (written by this tool; read it first).

  python3 tools/handover.py check      every thread seat: is its RESUME_<SEAT>.md there, complete and fresh? rc 1 if any is not;
                                       it also writes the restart page again
  python3 tools/handover.py page       writes SEATS/RESTART_TEAM.md: the steps and one start message per thread
  python3 tools/handover.py login      which login the crew's own runs use now (team.toml [inbox] claude_config_dir)

Usage can end with no warning, so nothing is written at the switch: each thread keeps its RESUME_<SEAT>.md current after every
finished piece. A RESUME is complete when it has the six sections of RESUME_SECTIONS, each filled, and fresh when no other file
of the seat (its SEATS folder, or ops/<seat>/) changed more than STALE_MIN minutes after it.
"""
import datetime
import glob
import os
import re
import sys
import tomllib

TEAM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEATS = "${DATA_DRIVE}/LAB_DATA/SEATS"
PAGE = os.path.join(SEATS, "RESTART_TEAM.md")
NOTES = os.path.join(SEATS, "COORDINATOR_NOTES.md")   # the coordinator's standing notes, refreshed before each switch
STALE_MIN = 45
RC_FOLDER = "${DATA_DRIVE}"
FOLDER = {"baker": "${HOME_DIR}/dev", "tidy": "${HOME_DIR}/volat_release"}   # the coordinator, 9 Dec 08:00Z: where each RC session runs
RESUME_SECTIONS = ("Doing now", "Open tasks", "Waiting on the owner", "Running in the background", "Next step", "Read first")
# the threads the owner runs, in the order the coordinator starts them; seat folder and start message (each member has its
# own thread)
THREADS = [
    ("labowner", "TESTLAB", "Lab owner (TESTLAB): the test lab, its keeper, procedures and the crew's tools", "START_PROMPT_LABOWNER.md"),
    ("sleuth", "STRATEGY", "Sleuth: study flush cases", "START_PROMPT_SLEUTH.md"),
    ("sleuth2", "STRATEGY2", "Sleuth 2: step one of the corner loop", "START_PROMPT_SLEUTH2.md"),
    ("sleuth3", "STRATEGY3", "Sleuth 3: build a CUSUM trigger for quiet months", "START_PROMPT_SLEUTH3.md"),
    ("scribe", "SCRIBE", "Scribe: watch live services and the UI", "START_PROMPT_SCRIBE.md"),
    ("tidy", "TIDY", "Tidy: keep the Mac and drives healthy", "START_PROMPT_TIDY.md"),
    ("baker", "BAKER", "Baker: run the daily build", "START_PROMPT_BAKER.md"),
]
# members with no thread of their own today: their clock runs need no takeover; a thread only when the owner opens one
NO_THREAD = [("archie", "ARCHIE", "Archie: curate the lessons", "START_PROMPT_ARCHIE.md"),
             ("maestro", "MAESTRO", "Maestro: how the crew works", "START_PROMPT_MAESTRO.md")]


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def sections(text):
    out, cur = {}, None
    for ln in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", ln)
        if m:
            cur = m.group(1)
            out[cur] = ""
        elif cur:
            out[cur] += ln + "\n"
    return out


def newest_other(member, seat):
    best = 0.0
    for p in glob.glob(os.path.join(SEATS, seat, "*")) + glob.glob(os.path.join(TEAM, "ops", member, "**", "*"), recursive=True):
        b = os.path.basename(p)
        if os.path.isfile(p) and ".pre_" not in b and not b.startswith("RESUME_"):
            best = max(best, os.path.getmtime(p))
    return best


def check_one(member, seat):
    p = os.path.join(SEATS, seat, f"RESUME_{seat}.md")
    if not os.path.exists(p):
        return "MISSING", f"no {p}"
    s = sections(open(p, encoding="utf-8", errors="replace").read())
    gaps = [h for h in RESUME_SECTIONS if not any(k.lower().startswith(h.lower()) and v.strip() for k, v in s.items())]
    age = (now().timestamp() - os.path.getmtime(p)) / 60
    lag = (newest_other(member, seat) - os.path.getmtime(p)) / 60
    if gaps:
        return "INCOMPLETE", f"empty or missing: {', '.join(gaps)} (written {age:.0f} min ago)"
    bg = next((v for k, v in s.items() if k.lower().startswith("running in the background")), "")
    if re.search(r"/private/tmp|/tmp/|scratchpad", bg) or re.search(r"\.\.\.\s*[`;)]", bg):
        return "INCOMPLETE", "'Running in the background' points into a session's scratchpad or a cut command: a new thread cannot run it"
    if len(open(p, encoding="utf-8").read().splitlines()) > 80:
        return "INCOMPLETE", "longer than 80 lines: a takeover must be fast"
    if lag > STALE_MIN:
        return "STALE", f"written {age:.0f} min ago; other files of the seat changed {lag:.0f} min after it"
    return "READY", f"written {age:.0f} min ago"


def cmd_check():
    bad = 0
    for member, seat, title, sp in THREADS:
        st, why = check_one(member, seat)
        bad += st != "READY"
        print(f"{st:10s} {seat:9s} {why}")
    if os.path.exists(NOTES):
        print(f"{'READY':10s} {'COORD':9s} coordinator notes written {(now().timestamp() - os.path.getmtime(NOTES)) / 60:.0f} min ago")
    else:
        bad += 1
        print(f"{'MISSING':10s} {'COORD':9s} no {NOTES}")
    cmd_page(quiet=True)                               # the restart page always shows the last check
    return 1 if bad else 0


def login():
    with open(os.path.join(TEAM, "team.toml"), "rb") as fh:
        return tomllib.load(fh).get("inbox", {}).get("claude_config_dir", "") or "(the default login)"


def cmd_page(quiet=False):
    rows = []
    for member, seat, title, sp in THREADS:
        st, why = check_one(member, seat)
        rows.append(f"| {len(rows) + 1} | {title} | `{FOLDER.get(member, RC_FOLDER)}` | `{SEATS}/{seat}/{sp}` | {st}: {why} |")
    text = f"""# Restart the team on another account (V1, written by tools/handover.py at {now():%Y-%m-%d %H:%MZ})

A new account opens, the agents are launched, and each catches up from its own page as if nothing changed.

Everything an agent needs is on this Mac, not in the old account: each seat's folder in {SEATS}/<SEAT>/ (RESUME first),
the lab in {TEAM}, the shared memory in ${{HOME_DIR}}/.claude/projects/-Volumes-WDBLACK/memory/. The scheduled work (the
daily build, the recorder, the keepers, the crew's own runs) keeps running by the clock through the switch: it needs no agent.

## The owner: the switch, in order
1. Optional, any time before: `python3 {TEAM}/tools/handover.py check` says which seats are READY. Every thread keeps its RESUME
   current after each finished piece, so nothing has to be written at the switch.
2. The crew's own runs (Tidy, Baker, Scribe, Archie, Maestro, builders, testers started by the clock) use the login in
   `{TEAM}/team.toml` [inbox] claude_config_dir, now `{login()}`. If that account is the one out of usage: log the new account in
   once in a terminal with `CLAUDE_CONFIG_DIR=$HOME/.claude-<letter> ~/.local/bin/claude` (then /login), and set claude_config_dir to that
   folder. The next minute's tick uses it.
3. In the new account's project, paste this to the coordinator:

   > Restart the team: read {PAGE}. Set its "Once per account" text as this project's instructions if they differ, save its
   > "Project context" to your memory, and read {NOTES} (the last coordinator's notes). Then start one thread per row of its
   > table, in order, each in the folder it names, with the start message of "Start each thread". Do not summarise or change
   > the start messages.

## Once per account: the project's settings, memory and context
Set these once in each account's project. They only point to this Mac, so they never need updating after a switch: what
changes lives in this file and the seats' RESUME pages.
- **What do you want to work on?** paste exactly:

  > The owner's crypto trading lab on his Mac, run by a crew of agents (Lab owner, Sleuth, Scribe, Tidy, Baker, Archie, Maestro).
  > The project's context, rules and members are kept on the Mac, not here: before anything else read
  > {PAGE} ("Project context"), and each thread's own page {SEATS}/<SEAT>/RESUME_<SEAT>.md.
  > When the owner says "restart the team", follow that page: one thread per row, with its start message. Write to the owner in plain,
  > short English, result first, at most one question, Berlin time. Only money and live trading need his yes.

- **Models:** Coordinator Opus 5.5; Threads Opus 5.5, Medium (as in the first account). **Continue threads automatically when
  usage limits reset:** on.
- **Folders for Remote Control:** approve these Mac folders in the new account (it asks the first time a thread starts in each):
  ${{DATA_DRIVE}}, ${{HOME_DIR}}/dev, ${{HOME_DIR}}/volat_release, ${{HOME_DIR}}/volat_store, ${{HOME_DIR}}/volat_env (and volat_lab or
  SEAGATE8 if Archie or Maestro get threads). One Remote Control session per folder.
- **Connectors:** add the same ones as the first account: Alpha Vantage, Scite, alphaXiv (Google and GitHub only if used).
- **Project files** are not copied between accounts: anything a coordinator needs is kept on the Mac (this page, COORDINATOR_NOTES).
- **Memory:** nothing to copy by hand. The paste-in below tells the new coordinator to set the instructions itself, write this
  page's "Project context" into its memory and read {NOTES} (the coordinator's own notes, kept current by the coordinator); the agents' own memory is on the Mac (${{HOME_DIR}}/.claude/projects/-Volumes-WDBLACK/memory/), shared by every
  account.

## Project context (the source for every coordinator; each account's project memory is its own, so a new one starts here)
- **The project**: the owner's crypto trading lab on this Mac. The lab: {TEAM} (rules every agent reads: AGENTS.md; members and
  settings: team.toml). Data and seat homes: ${{DATA_DRIVE}}/LAB_DATA (SEATS/README.md says what each seat folder holds).
- **The crew** (team.toml [crew_split]): Lab owner (TESTLAB by day, the labowner run at night), Sleuth (the STRATEGY seat), Scribe,
  Tidy, Baker, Archie, Maestro. Abilities, not members: builder and tester (the lab owner's), doc, scout, nitpick, tally (Sleuth's),
  pixel (Scribe's). Each member: folder {SEATS}/<SEAT>/ with START_PROMPT_<NAME>.md, RESUME_<SEAT>.md, MEMBER_<NAME>.md, NOW, DECISIONS, JOURNAL.
- **Folder each thread runs in** (Remote Control on this Mac): the table's column; most run in {RC_FOLDER}.
- **Standing rules** (the owner's; the full list: ${{HOME_DIR}}/.claude/projects/-Volumes-WDBLACK/memory/MEMORY.md):
  - Write to the owner in plain, short English: the result first, no jargon, at most one question, times in Berlin (UTC+1).
  - Only money and live trading need his yes; everything else is the lab's call (8 Dec 11:11Z). Approval comes only from him.
  - Nothing is deleted: a twin `<file>.pre_<SEAT>_<UTC>` before any change; move aside, never rm; raw data is untouchable.
  - Data from 7 June 2026 on is closed (1-6 June were already read): never read or name it; use only the allowed days.
  - One heavy job at a time, with memory and time caps; quiet window 23:20-00:15Z.
  - Times come from the clock (`date -u` in the same command), never typed.
  - Agents do not commit to git; no sudo or passwords; the Tardis key is never printed or copied.
  - Every tool through the lab's procedure (testlab/PROCEDURE_TOOL_V1.md); every procedure change through the lab's gate
    (testlab/PROCEDURE_CHANGE_V1.md); code review: testlab/PROCEDURE_REVIEW_V1.md.

## Start each thread
The coordinator starts one thread per row, titled as shown, with this message (put the row's file in it):

   > You are taking over this seat from a thread in another account; the owner switched accounts and nothing else changed. Read
   > <the row's start file> and do what it says, then {SEATS}/<SEAT>/RESUME_<SEAT>.md. Re-arm what its "Running in the
   > background" lists, then continue its "Next step". Post one line to the owner: what you are resuming, and his open question if
   > there is one. Keep RESUME_<SEAT>.md current after every finished piece.

| # | thread | folder it runs in | start file | ready at the last check ({now():%H:%MZ}; `handover.py check` again for now) |
|---|---|---|---|---|
""" + "\n".join(rows) + f"""

Archie and Maestro have no thread today: their runs by the clock need no takeover. If the owner opens one, use
`{SEATS}/ARCHIE/START_PROMPT_ARCHIE.md` or `{SEATS}/MAESTRO/START_PROMPT_MAESTRO.md` the same way.

## What a RESUME holds (every thread, after every finished piece; at most 60 lines)
`{SEATS}/<SEAT>/RESUME_<SEAT>.md`, with these sections, each filled:
- **Doing now**: the task and where it stands, with file paths.
- **Open tasks**: the checklist (done, in progress, not started), each with its request (the owner's words and UTC time).
- **Waiting on the owner**: each open question, word for word, with its time; "none" if none.
- **Running in the background**: watches, background jobs, scheduled checks this thread started, and how to start them again.
- **Next step**: the one thing to do first.
- **Read first**: the files with the rest (NOW, DECISIONS, procedures).
A RESUME is STALE when the seat's other files changed more than {STALE_MIN} minutes after it.
"""
    if os.path.exists(PAGE):
        os.replace(PAGE, PAGE + ".prev")
    with open(PAGE, "w", encoding="utf-8") as fh:
        fh.write(text)
    if not quiet:
        print(f"wrote {PAGE}")
    return 0


def main(a):
    if a == ["check"]:
        return cmd_check()
    if a == ["page"]:
        return cmd_page()
    if a == ["login"]:
        print(login())
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
