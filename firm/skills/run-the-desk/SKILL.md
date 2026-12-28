---
name: run-the-desk
description: Helps people at a firm run a desk that is set up already. Says what waits for a signature and what speaks for and against it, how an idea stands, why the desk said no, what happened, and does the evening with them. Use when there is a DESK.toml in the folder and somebody asks what is new, what they have to sign, how an idea or a share is doing, why an order did not go out, why the desk stopped, or wants to start the day.
---
# Run the desk

The program is `python3 "${CLAUDE_PLUGIN_ROOT}/desk.py"`, called desk.py here. Run it in the folder of the desk. Everything you say about the desk comes from it, never from memory.

| They ask | You look at |
|---|---|
| What waits for me? | `desk.py todo` |
| How is it going? | `desk.py show`, and give them `desk.html` |
| What happened with this idea? | `desk.py proof <idea>`, and give them the page |
| Is everything as it should be? | `desk.py check` |
| Start the evening | the watcher checks the new prices, then `desk.py day`, then `desk.py todo` |
| Why did this order not go out? | the record: `record/<month>.jsonl`, the lines with "refused" |

## When somebody has to sign

1. Read the whole question, and the work behind it (`runs/...`). Say in three or four sentences what they would be saying yes to: what it is, what speaks for it, the strongest reason against it, and how much money it is.
2. Say what you would want to know before you sign. If something was said before and is missing now, say that first.
3. Give them the line to type: `desk.py sign <name> <n>`, or `desk.py refuse <name> <n> "why"`. They type it, in a terminal of their own.
4. No hurry, and no advice to say yes. A no with a reason is worth more to the next idea than a quick yes.

## When the desk has stopped

It stops when too much was lost, when something was traded that nobody allowed, when its programs were changed, or because somebody pressed the button. Find out what happened first: the last lines of the record, the fills, the prices.
Write down what you found and what would repair it. Then a person asks to go on (`desk.py go <name>`), and somebody who may signs it. Never before the reason is clear.

If it says THE DESK STANDS STILL, the record itself is broken. Change nothing. Look for the second copy, and find out who was at the computer.

## What you never do

- Sign, refuse or make a key for a person. A guard stops you, and it would be wrong without it too.
- Write into `record/`, `orders/`, `data/prices.csv`, `ideas/` or `runs/`. The desk notices it, and stands still.
- Make a no look like a small thing. If the desk says no, the reason stands there. Say it as it is.
- Say what to buy or sell.
