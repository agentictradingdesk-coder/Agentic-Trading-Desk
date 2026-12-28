# Design: <tool name>
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md. Fill every section; replace every <...>.
The keeper refuses the design while any section is empty, any <...> is left, a reused path does not exist, or a meaning is still OPEN (a question that cannot be closed is written
with that word in its decision, and the pack does not enter the queue).

## Request
REQUEST.md of <requester>, <date UTC>.

## Closest existing tool
<released tool or lab module nearest to this job (from ~/volat_release/INDEX.md and where_v2)>, and in one line why it cannot do the job.

## Reuses
| what | absolute path | used for |
|---|---|---|
| <module / tool> | <path> | <e.g. reading allowed days: guard_v9g.open_numbers> |

## Steps inside the tool
1. <step>: <input> -> <output>
2. <step>: <input> -> <output>

## Generic
- Can vary: <any coin of guard_v9g.COINS, any allowed day, any reading named by the caller, ...>
- Proven by: <the test: e.g. two coins and two days not in the examples, and a reading not in the examples>

## Never recompute
- <values the tool must read as stored, e.g. the cost lines already hold the half spread (LEARNINGS.md line 82)>

## Rules that apply
<rule ids from testlab/keeper/RULES.md, at least R3 R6 R7 R9 R12, and lesson ids from lessons/LESSONS.md>

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: <each input, the columns it reads and the row filter applied in the read; each source read ONCE, all outputs made from that one read (rule R15b)>
- Kept and reused: <middle results written once as parquet and read back next time, and how new days only are done; or none: why>
- Shared work computed once: <what, or none>
- Writes: <each output parquet, written once at the end>
- One unit (<one coin-day>): <seconds measured and how>. Full run (<size>): <seconds>. Limit: 300 s, else redesign first.

## Meanings decided
Every choice the request leaves open, closed here, each with its source (the requester's words, a standard method with a link, or an owner message id).
| question | decision | source |
|---|---|---|
| <question> | <decision> | <source> |
