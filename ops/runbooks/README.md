# What to do when something breaks

why: book chapters 54 and 57

One page for each kind of trouble, written before it happens, read during it. Each says how you know, what the desk already
does by itself, what you do, in order, what not to do, and when it is over. tools/morning.py lists a runbook that no
game day has proven this quarter as unproven (docs/GAMEDAYS.csv, book chapter 58).

| runbook | when |
|---|---|
| venue_down.md | the first exchange publishes nothing (A10 page: a source silent; hours missing) |
| venue_wrong.md | the first exchange is up and wrong: a price below its own low, or far from the second exchange |
| stale_values.md | the first exchange answers with an old value (value older than fresh_minutes) |
| both_down.md | neither exchange publishes: no price and no second opinion |
| halt_and_resume.md | you press the big button (ops/HALT), or must decide whether to pull it out again |

Every runbook ends the same way: an incident open (python3 tools/incident.py open), notes as you go, and a close that
asks for a postmortem when a trigger is met (T1 money, T2 data, T3 intervened, T4 longer than 4 hours, T5 found by a
person).
