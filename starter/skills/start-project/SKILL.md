---
name: start-project
description: Starts a new project with a small crew of AI agents, designed from the owner's own brief: asks the ten questions only the owner can answer, designs the team, shows it for a yes, builds the folder and checks it. Use when someone wants to start a project, set up a team or crew of agents, or build an agentic lab for any subject.
---
# Start a project

Read `${CLAUDE_PLUGIN_ROOT}/GUIDE.md` first: its rules hold here, and part 2 is the way. The kit is `${CLAUDE_PLUGIN_ROOT}/kit`.

1. Work in a folder the owner names. Write BRIEF.md with `python3 ${CLAUDE_PLUGIN_ROOT}/kit/tools/team_design.py brief BRIEF.md`.
2. Ask the ten answers one at a time. Say what each is for. Never fill one in. Check with `check-brief`.
3. First the jobs without names, and for each the first that fits: a program, a box, a helper for an hour, an agent of its own (GUIDE.md part 2, step 2).
   Look up how people do this work today, with sources. Design two to four roles in TEAM_DESIGN.md, in the shape of
   `${CLAUDE_PLUGIN_ROOT}/examples/flower_stall/TEAM_DESIGN.md`. Check with `check`.
4. Show the page that `proposal` makes, ask its open questions, and wait for the owner's yes. Build nothing before it.
5. Build with `python3 ${CLAUDE_PLUGIN_ROOT}/kit/tools/new_team.py`. It must end with "check_setup: all PASS"; if not, show the FAIL
   lines and stop. Then `python3 tools/who.py check` in the new folder: ask the owner for each line it names, and call a wish a wish.
   Then `python3 tools/knock.py`, which tries every locked door for each agent, and the sheet, docs/SHEET.toml: the rooms from what comes in to what
   goes out, and what must never happen. The owner draws, and `python3 tools/sheet.py build` says what stands. Nearly everything is planned, and that is right.
6. Go through docs/OWNER_TODO.md together. Then GUIDE.md part 5, with the owner: the fifteen questions (docs/AGENT_NEEDS.tsv), a card for
   each number, and for the first task what is still missing, as a number (YARDSTICK.toml).
7. The first task with the owner watching (GUIDE.md part 2, step 7).

Finish with three lines: where the project is, what the first task is, and what nobody has tried yet.
