---
name: keep-it-running
description: Lets a project made with this kit run by itself, and keeps it running: jobs at fixed times, a check and a repair for each step, the minute clock, the alarm to the owner, a signed page and a door for weeks without the owner, and what to do with a case the keeper could not repair. Use when someone wants their agents to work at night, unattended or while they are away, asks whether an agent may do something without asking, a scheduled step failed or was missed, everything runs and nothing comes of it, or the owner wants to know why something stopped.
---
# Keep it running

Read `${CLAUDE_PLUGIN_ROOT}/GUIDE.md` part 6 and the project's docs/procedures/CARETAKER_PROCEDURES.md. Without tools/inbox.py and
tools/proc/ in the project, start with the skill import-piece (the pieces mail, keeper, clock).

**To let it run**
1. List with the owner what must happen, by when, and how a program can see that it did. That list is the work.
2. One [[inbox.duty]] for each job of an agent; one [[procedure]] with its check for each step; a repair only where a program can
   do it, with its planted case. Run the drill: `python3 -B tools/proc/proc_drill_caretaker.py`.
3. Each job that goes over several nights has its yardstick (GUIDE.md part 5), so a run that goes nowhere stops and asks.
4. Set [alarm] and try it. Fill in docs/BUTTON.toml with the owner: what stops, what goes on, and why (GUIDE.md part 6, step 6).
5. Then the owner, not you, runs `python3 tools/clock.py install`, and presses the big button once: `python3 tools/big_button.py press "the first try"`.

**When the owner goes away**
GUIDE.md part 8, all ten steps, with the owner: why it may run alone (docs/ALONE.toml), the door, what each job brings (docs/BRINGS.toml). The
signature is the owner's. When they are back: `python3 tools/brought.py home`, and read it together from the last question to the first.

**When something stopped**
1. `python3 tools/clock.py status`: does the clock run? `python3 tools/big_button.py`: is the big button pressed, by whom, and why?
2. `python3 tools/inbox.py list` and the last lines of ops/inbox/LEDGER.tsv: who failed, what came back.
3. `python3 -B tools/proc/proc_keeper.py status` and ops/proc/log.tsv: which step, since when, which repair was tried.
4. `python3 tools/job_state.py show work/<job>`: a job that is shut says why, and `go-on work/<job> "<why>"` is the owner's to type.
5. Say the cause with its file and line, or "not found" with what you ruled out. Never restart something that writes data, pays or
   publishes without the owner's yes.
6. If a program could have repaired it, add the repair and its planted case, so it does next time.
