# Request: reading_finder

## Requester
STRATEGY (Sleuth), 2026-12-10T18:32Z. (decisions D427, D428; plan 21.300, 21.301; spec piece C8)

## Job
For a concept in plain words, list every stored reading that could measure it, each with its card's meaning, unit, step, first and last
day, status and what it may and must never be used as, and split them into usable and excluded with the reason.

## Not its job
- Choosing readings for the concept: Scout chooses from the usable list and writes why each is in or out.
- Computing a new reading. A reading that is missing is written as "NEW:" followed by what it would measure, for a request at the test lab.
- Replacing the lab's reading lookup: it wraps ${HOME_DIR}/.claude/skills/reading-metrics/scripts/metric_brief_v3.py and keeps its
  answers word for word.

## Who uses it and for which decision
Scout at step 8 (concept design, "every stored reading that could measure it"); Nitpick to check that a reading means its name and is
allowed for the use.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/.claude/skills/reading-metrics/scripts/metric_brief_v3.py (its registers, read through it) | code, name, STATUS, MAY USE, NEVER READ AS, UNIT, STEP, FIRST DAY, LAST DAY, CARD | as the card | days as yyyymmdd | the answer never reaches past 2026-05-31 for a run |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| words | text | - | the concept's words to search | premium |
| scope | text | - | coin or market | coin |
| run_last_day | text | - | the sealed line of the run | 2026-05-31 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| code, name | text | - | as the lab's lookup prints them |
| status | text | - | as printed (PROVEN, CANDIDATE, WITHDRAWN, ...) |
| may_use, never_as | text | - | as printed |
| first_day, last_day, unit, step | text | - | as printed |
| usable | bool | - | false for WITHDRAWN, NO_CARD with MAY USE NONE, or no day inside the run |
| why_excluded | text | - | the reason, quoted from the lookup |

## Examples

### Example 1: normal
- Input: words premium, scope coin
- Expected: 33 readings found; E3.S01 (mark premium over index, bp) usable, status PROVEN; E3.S02 and E3.S03 (median mark premium speed
  over 60 s and 300 s) usable, PROVEN, READ BY THE RULE; X1.CTXH.S73 (x_fu_prem_now_value) listed with status CANDIDATE, not in the
  nightly build
- Worked by: running metric_brief_v3.py --grep premium on 2026-12-10 (plan 21.301)

### Example 2: edge (a reading that is not in the nightly build)
- Input: words premium; the reading X1.CTXH.S74
- Expected: usable false or flagged, why_excluded "CANDIDATE, not in the nightly build" with the reader path the lookup names
- Worked by: the same run of metric_brief_v3.py

### Example 3: must refuse
- Input: words "open interest"; the reading A6.S01 (m1_long_1pct_usd)
- Expected: usable false, why_excluded "WITHDRAWN (A DROPPED MODEL): never use it"; and if Scout puts A6.S01 on a concept sheet, the keeper
  refuses with that reason
- Worked by: metric_brief_v3.py --grep "open interest" prints "STOP: WITHDRAWN (A DROPPED MODEL): never use it" for A6.S01

## Accepted when
For premium and open interest it gives the same codes and statuses as the lab's lookup, splits usable from excluded with the quoted
reason, and answers in under 10 seconds.

# Design: reading_finder (build list piece C8 of the idea-to-strategy process)
Written by the night lab owner (labowner) for the TESTLAB seat, 10 Dec 2026 18:41Z, from Sleuth's REQUEST.md.

## Request
REQUEST.md of STRATEGY (Sleuth), 2026-12-10T18:32Z: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/requests/C8_reading_finder/REQUEST.md

## Closest existing tool
- metric_brief_v3 (${HOME_DIR}/volat_release/Skills/reading-metrics/scripts/metric_brief_v3.py): finds readings by words
  (--grep) or code and prints each one's STATUS, flag, MEANS, UNIT, SCOPE, STEP, MAY USE, FIRST DAY, LAST DAY, CARD, NEVER READ AS.
  It cannot: write a table, split usable from excluded, or hold a run's last day. Reused whole, its answers kept word for word.
- The request names the copy under ${HOME_DIR}/.claude/skills/; the crew's sandbox refuses that folder (ls: Operation not
  permitted, 10 Dec 18:3xZ, the labowner's run), so the readable released copy above is the one used (same file name, same version line).
- where_v3 (${HOME_DIR}/volat_release/Alarm/alarm/current/01_Detection/tree/team/LAB3/LAB1/tools/where_v2/where_v3.py) finds
  codes too, but has no status or MAY USE: not used.

## Reuses
| what | absolute path | used for |
|---|---|---|
| metric_brief_v3.py --grep WORDS / CODES | ${HOME_DIR}/volat_release/Skills/reading-metrics/scripts/metric_brief_v3.py | every answer, run as a child process with the crew's python |
| strategy_receipt library | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/strategy_receipt | the step 8 receipt, under `strategy_receipt seal` |

## Steps inside the tool
1. Command (src/reading_finder.py): `find --words W --scope coin|market --run-last-day YYYY-MM-DD [--code CODE ...]`.
2. Refusals (exit 2): run_last_day after 2026-05-31 (R12); scope not coin or market; the lookup exits not 0 or prints nothing
   parseable (its last stderr line is quoted).
3. Read: one call of the lookup (--grep W; and one call with the --code list when given). Parse its printed blocks: "== CODE name"
   starts a reading; "LABEL: value" lines fill status, may_use, never_as, unit, scope_text, step, first_day, last_day, card; a
   "STOP: ..." or "CAUTION: ..." or "RULE: ..." line is kept whole as flag. Every text is kept exactly as printed.
4. Split: usable false when the flag starts STOP (WITHDRAWN, DO NOT USE), or is the CANDIDATE caution ("not in the nightly build"),
   or says "never the basis of a claim", or status is NO_CARD with MAY USE NONE, or FIRST DAY is after run_last_day.
   why_excluded = the flag or the status line, quoted. Usable rows keep any RULE or CAUTION flag in the flag column.
   scope_match = the SCOPE line holds the scope word (EMPTY when the lookup prints no SCOPE). A code given by --code that the
   lookup does not know is written as a row with status "NOT FOUND" and why_excluded "NEW: " plus the words, for a request.
5. Write through the library: r.input (the lookup file and each register file it names, role "register"); r.scope (coins EMPTY,
   first_day EMPTY, last_day run_last_day); r.nothing_left_out(); r.table "readings" (code, name, status, flag, may_use,
   never_as, unit, step, first_day, last_day, card, scope_match, usable, why_excluded); r.number "found", "usable"; r.done().
   Print usable first, then excluded, one line each.

## Generic
- Can vary: any words, any code, either scope, any run last day up to 2026-05-31. No code or word list in the program.
- Proven by: premium and open interest (examples), one more word set not in the examples compared row by row with the lookup's
  own print, and a planted register (the lookup's METRICS_V1 / METRIC_TRAPS env overrides) holding a WITHDRAWN and a NO_CARD row.

## Never recompute
- Status, flags, meanings and days: as the lookup prints them; the tool never reads the registers itself.

## Rules that apply
R1 R3 R4 R7 R9 R12 R13 R14 R15. R3: output parquet; the lookup's text is its interface, read once per call. R9: the separate
recount is the lookup's own print. R12: no answer reaches past 2026-05-31.

## Speed budget
- Reads: one or two child calls of the lookup (each reads its registers once).
- Kept and reused: none (the registers change; an answer is cheap).
- Writes: one receipt with one table at the end.
- One unit (one word set): the lookup's own time, about 1 s. Limit: the request's 10 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Which lookup file | the released copy ${HOME_DIR}/volat_release/Skills/reading-metrics/scripts/metric_brief_v3.py | request names v3; the ~/.claude copy is refused to the crew's shell |
| 2. CANDIDATE readings (X1.CTXH.S73, S74) | listed, usable false, why_excluded the lookup's CANDIDATE line | request Example 2 "usable false or flagged"; the lookup: "a described reading only" |
| 3. "found" | every reading the lookup prints for the words, before any split (33 for premium) | request Example 1 |
| 4. Scope | never removes a row; fills scope_match | the request gives no rule to drop rows by scope; dropping could lose E3.S01 |
| 5. LAST DAY after the run's last day | row stays usable; the answer prints the run's last day as the end | request: "the answer never reaches past 2026-05-31" |
| 6. A missing reading | row "NEW: words", not usable | request, Not its job |
| 7. Fields step 8 needs (into steps.parquet) | table "readings"; numbers "found", "usable" | this design |

## Hazards
- The lookup's print can change between editions: the parser refuses an unknown LABEL rather than guess, and the receipt holds
  the lookup's fingerprint, so a changed lookup shows in check.
- The lookup reads registers outside this lab (${HOME_DIR}/dev/TradingPlatform_repo/...): a missing register makes it print
  fewer rows silently (its rows() returns [] for a missing file); the tool refuses when any register path the lookup names is
  missing.


## Lab owner ruling 1 (2026-12-10T21:43:43Z; testlab/rulings/reading_finder_1.md)
# Ruling on reading_finder: the receipt's scope, and NO_CARD (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T21:43Z. Newest ruling of this tool read: none yet, this is ruling 1. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
Before T2 (no block): what the receipt's scope holds, since r.scope fills both days from one list; and where NO_CARD is read.

## Decision
1. The tool reads no market moments, so its scope is empty: r.scope([], [], 0), first_day and last_day EMPTY. The run last day is kept as a row of the receipt: r.left_out("rule", "readings that start after the run last day " + DAY, n, "FIRST DAY is after the run last day"), with n the number of readings dropped for it, 0 included; so r.nothing_left_out() is not called. This replaces the design's step 5 words on scope.
2. NO_CARD counts when it stands on the STATUS line or on the CARD line, with a MAY USE that starts with NONE: either way the reading is not usable, why_excluded "NO_CARD".

## What to do
builder4: at B7, and ARCHITECTURE.md at B8. tester: T2 plants NO_CARD once on each line, and reads the left_out row. No locked test is reopened by this ruling.
