---
name: import-piece
description: Takes one piece of the lab's infrastructure into a project that exists already (limits for agents, mail between agents, a keeper that checks and repairs steps, a minute clock, a card for every number, a page for where a job stands and a count of what is still missing, questions and reports that can be recounted, fair tests, lessons, disk rules, tool releases, model exams, a signed page and a door for weeks without the owner), without changing any file that is there. Use when someone wants agents in their project to talk, run unattended, stay inside limits, understand the project's own numbers, pick up where they stopped, stop repeating mistakes, or wants parts of this kit.
---
# Take a piece into a project

Read `${CLAUDE_PLUGIN_ROOT}/GUIDE.md` first: its rules hold here, and part 3 is the way.

1. Ask what goes wrong today, and choose the piece with the table in part 1. One piece at a time: the smallest that ends the trouble.
2. Look at the project: rules page, .claude/, tools/, what runs on a clock. Say in five lines what you found.
3. `python3 ${CLAUDE_PLUGIN_ROOT}/import_piece.py show <piece>`, then `<piece> --into <folder>`: nothing is written yet. Show the owner
   what would be copied and what is IN THE WAY.
4. After the owner's yes, the same with `--write`. Join by hand what was in the way (part 3, step 3), and show the result.
5. Do every line under "yours to fit" with the owner: the settings are in team.toml (part 4 says what to ask for each).
6. Go through part 5 for the agents that use it: what they need to know, and when it reaches them.
7. Prove it (part 7): the piece's own check, then break one thing on purpose.

Finish with three lines: what works now, what was joined by hand, and what nobody has tried yet.
