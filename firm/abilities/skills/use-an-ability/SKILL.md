---
name: use-an-ability
description: Does a job with one of the abilities that are ready, step by step, and lets the keeper look at every step. Use when somebody asks for something an ability does (check prices, take numbers out of a report, write the morning page, say what is going on with a share or coin, or any ability of their own), names an ability, or wants to go on with open work.
---
# Use an ability

The program is `python3 "${CLAUDE_PLUGIN_ROOT}/ability.py"`, called ability.py here. Run it in the folder of the person's project: their abilities lie in `abilities/`, the work in `runs/`.

1. `ability.py list` shows what there is. Take the one that fits. If none does, say so, and offer to build one (build-an-ability).
2. `ability.py start <name> report=... day=...` with the files the person gave you. If something is missing, ask for it. Do not make a file up to get going.
   **It says that the file has no such column?** It is the export of another system, with other titles. Do the line that it names: `start bring-your-file file=... need=...`. Then begin again with the ready.csv that comes out. Never change titles or numbers in a file of the person by hand.
   **Fifty files instead of one?** `ability.py help many`. Try it with three of them first, show the person the result, and ask before you start the rest: each file costs them AI usage.
3. It says what your step is and when it is right. Do exactly that, write the files into the folder of the work, then `ability.py done <work>`.
4. **NOT YET** tells you what is wrong. Repair the work, not the words: go back to the source and look. If you think the keeper is wrong, say so to the person. Do not write something only to get past it.
5. **Another agent does this one**: start the agent `second-reader` with nothing but the name of the work and the folder. Do not tell it what you found.
6. **It belongs to a person**, or **STOP**: show them what there is to decide, in your own words, with the file. They say yes, again or no in a terminal of their own. You wait.
7. **DONE**: give them the result, and say in one or two sentences what was found, what was left out and why, and what took more than one try.

A "not found" is a good answer. A number from memory is not, even when it is right.
