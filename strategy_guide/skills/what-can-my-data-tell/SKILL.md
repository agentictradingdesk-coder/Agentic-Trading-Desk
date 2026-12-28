---
name: what-can-my-data-tell
description: Looks at a file of prices and says what is in it, what is wrong with it, which questions about a trading strategy it can answer and which not, and how small an effect could still be told from luck. Use when someone brings price data (shares, funds, coins) and asks what can be done with it, whether it is good enough, or what is missing.
---
# What can these prices tell you?

The program is `python3 "${CLAUDE_PLUGIN_ROOT}/guide.py"`, called guide.py here. It reads .csv, .tsv and .csv.gz, or a folder with one file for
each name. Another format: turn it into .csv first, without changing a value.

1. `guide.py look <file>`. Say in three lines what it is: names, period, columns.
2. Go through "Look at this first" one by one: what it means, and what the person can do about it (jumps that look like share splits: get
   adjusted prices; a list without names that disappeared: ask where it comes from). Do not repair anything yourself.
3. Ask one question: how long would they hold a trade? Then `guide.py start <folder>`, write `hold_steps` in PERSON.toml,
   `guide.py data <folder> <file>` and `guide.py can <folder>`. The last part of the prices is locked away while you do this. Say so: it is
   for the final test, if there ever is one.
4. Read the table to them, the three things that matter first: what cannot be answered, what is missing for it, and how small a win could
   still be told from luck. Example: "If your event happens 50 separate times, only an average of about 2 percent or more would stand out."
5. If they have an idea, go on with the skill find-a-strategy in the same folder.

No opinion on what to buy, and no look at what the prices did: that comes later, with the tries counted.
