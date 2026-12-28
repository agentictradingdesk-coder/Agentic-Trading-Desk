# Request: idea_pool

## Requester
STRATEGY (Sleuth), 2026-12-10T18:32Z. (decisions D427, D428; plan 21.300, 21.301; spec piece C1)

## Job
Keep one table of every trading idea the lab has, with its mechanism, sources, status and the step it reached, written by one writer,
and give the analyst one idea card form that the writer refuses when a field is empty.

## Not its job
- Judging ideas or picking the next one: Scout picks (biggest rough size against the fee, data held, no earlier result).
- Research: the research skill finds ideas; the pool only stores them.

## Who uses it and for which decision
Scout at steps 1 and 2: is the idea new, which idea next; Nitpick: was it tried before; the keeper refuses a card that repeats an idea
with a result unless it says what is new.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/volat_lab/SEATS/STRATEGY/DECISIONS_STRATEGY.tsv | id, time, decision | text | UTC | - |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/PLAN.md | the entries named in the examples | text | UTC | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| card | text (path) | - | an idea card: who is forced to trade, why price should move after, if false, strongest other explanation, rough size against the fee, sources | idea_drift_after_results.toml |
| status | text | - | NEW, IN WALK, SHOWN, NOT SHOWN, CANNOT TELL | NEW |
| step_reached | int64 | - | 1 to 14 | 1 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| idea_id | text | - | given by the writer |
| mechanism, if_false, other_explanation | text | - | from the card |
| rough_size_vs_fee | float64 | costs | from the card, with its source |
| sources | text | - | links, each marked verified or not |
| status, step_reached, result_link | text, int64, text | - | the latest state and where its result is |
| written_at | text | UTC | the clock time of the write |

## Examples

### Example 1: normal (seed the pool with the lab's own past)
- Input: three past ideas as cards: (a) a share drifts on for days after a surprise in its results; (b) buying on Monday morning is cheaper
  than on Friday; (c) chart patterns that pay on their own after the fee
- Expected: three rows; (a) status IN WALK, step_reached 12, result_link the cards file
  ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/IDEA_CARDS.md; (b) NOT SHOWN, result_link the plan entry 21.100 (Monday was
  no cheaper after the fee); (c) NOT SHOWN, result_link the decision D152 (no pattern pays after fees)
- Worked by: the decisions file and plan entries named

### Example 2: edge (a repeat with something new)
- Input: a card for idea (b) that says what is new: "the same question by size of company"
- Expected: accepted as a new row linked to (b), status NEW
- Worked by: the rule "an idea already in the pool with a result, unless the card says what is new" (spec step 1)

### Example 3: must refuse
- Input: a card for idea (b) with no "what is new"; and a card with the rough size against the fee left empty
- Expected: refused, "idea (b) already has a result NOT SHOWN: say what is new"; refused, "rough size against the fee is empty"
- Worked by: the keeper's step-1 refusals (spec)

## Accepted when
The pool holds the lab's past ideas with their status and links, refuses the two cards of example 3, and has one writer (no other file
writes the table).

# Design: idea_pool (build list piece C1 of the idea-to-strategy process)
Written by the night lab owner (labowner) for the TESTLAB seat, 10 Dec 2026 18:41Z, from Sleuth's REQUEST.md.

## Request
REQUEST.md of STRATEGY (Sleuth), 2026-12-10T18:32Z: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1/requests/C1_idea_pool/REQUEST.md

## Closest existing tool
- scoreboard_v2 (${HOME_DIR}/volat_release/Alarm/alarm/current/08_Registry/tree/ALARM_DESIGN/REGISTRY/tools/scoreboard_v2.py)
  reads which kinds of alarm idea passed from the alarm registry: alarm ideas only, no card form, no writer. Not used.
- The ideas today live in prose: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/PLAN.md and the decisions
  file ${HOME_DIR}/volat_lab/SEATS/STRATEGY/DECISIONS_STRATEGY.tsv. Nothing holds them as a table with one writer: built new.

## Reuses
| what | absolute path | used for |
|---|---|---|
| provenance.stamp / read_ledger | ${HOME_DIR}/volat_release/TestLab/provenance/PROVENANCE_V1_0/src/provenance.py | every pool part stamped with program idea_pool; check proves one writer |
| strategy_receipt library | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/strategy_receipt | the step 1 and 2 receipts, under `strategy_receipt seal` |
| the plans and decisions files | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/PLAN.md, ${HOME_DIR}/volat_lab/SEATS/STRATEGY/DECISIONS_STRATEGY.tsv | checking that a result_link names an entry that exists |

## Steps inside the tool
1. Commands (src/idea_pool.py), pool folder from settings/settings.parquet (pool_dir; first edition a folder IDEA_POOL made by
   init under ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/PROCESS_V1):
   - `init`; `add --card CARD.toml`; `status --id ID --status S --step N --result-link L`; `show [--id ID]`; `check`.
2. The card (TOML, one idea): mechanism (who is forced to trade and why price should move after), if_false, other_explanation,
   rough_size_vs_fee (number, in costs) and rough_size_source, sources (list of link + verified true/false), and when the idea is
   already in the pool: same_as (its id) and what_is_new.
3. Refusals (exit 2, nothing written), each one line: a card field empty ("rough size against the fee is empty"); rough size as
   text; a source with no verified mark; same_as naming an id with a result (status SHOWN, NOT SHOWN, CANNOT TELL) and no
   what_is_new ("idea I0002 already has a result NOT SHOWN: say what is new"); a card whose mechanism words look like a pool idea
   (Jaccard of the word sets 0.6 or more) with no same_as ("looks like idea I0002: name same_as"); status not one of the five;
   step outside 1 to 14; a result_link that is neither an existing path nor a plan entry number found in the plans file nor a
   decision id found in the decisions file.
4. Write: idea_id = "I" and four digits, next free. Every add and every status change is one new row (append only):
   IDEA_POOL/part_N.parquet by exclusive create, then one provenance stamp (program idea_pool, its edition). The pool as read =
   the newest row per idea_id. written_at from the tool's own clock, UTC to the second.
5. check: every part has a stamp from idea_pool and its fingerprint now; no other file in the folder ("one writer"); ids 1..N
   with no gap; PASS or FAIL.
6. Receipt through the library on add and status: r.input(card), r.scope (all EMPTY: an idea has no coins or days yet),
   r.nothing_left_out(), r.table "idea row", r.number "ideas in pool", r.done().

## Generic
- Can vary: any idea, any sources, any plan entry or decision id. No idea text, coin or date in the code.
- Proven by: the three seed cards of Example 1, the repeat of Example 2, the refusals of Example 3, and a fourth planted card on a
  made-up mechanism that is accepted as I0005 with no link.

## Never recompute
- A result: status and result_link are written as the step that produced them says; the pool never judges (request, Not its job).

## Rules that apply
R1 R3 R4 R5 R7 R9 R12 R13 R14 R15. R3: pool parts parquet, the card TOML is the human's input. R9: the separate recount is the
plan entries and decisions named in Example 1. R12: reads no market data.

## Speed budget
- Reads: the pool parts once per call (hundreds of rows), the plans and decisions files once, only for a result_link check.
- Kept and reused: none needed at this size.
- Writes: one part file and one stamp per change.
- One unit (one add): under 1 s. Limit: 300 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. How the pool knows a card repeats an idea | same_as named on the card, plus a word-overlap guard (Jaccard 0.6) that refuses a look-alike with no same_as | request Example 3; Jaccard similarity, the standard set-overlap measure; a pure same_as rule lets a repeat in through by silence |
| 2. "latest state" | newest row per idea_id; old rows never rewritten | request Output "the latest state"; R4 receipts written once |
| 3. One writer | only idea_pool writes IDEA_POOL/, proven by stamps | request Accepted when |
| 4. A repeat with what is new | new id, same_as kept as the link, status NEW | request Example 2 |
| 5. result_link "the night of 10 Dec" | written as plan entry numbers (21.100 on) or the cards file path, each checked to exist | request Example 1 |
| 6. The seed cards' words | written by Sleuth (the requester), not by the builder | request Not its job: the pool only stores |
| 7. Fields steps 1 and 2 need (into steps.parquet) | table "idea row"; number "ideas in pool" | this design |

## Hazards
- An agent could write the folder by hand: check finds any file with no idea_pool stamp; the write reach (pieces A3, B1) keeps it out.
- The decisions file grows daily: the link check reads only its id column.


## Lab owner ruling 1 (2026-12-10T21:02:27Z; testlab/rulings/idea_pool_1.md)
# Ruling on idea_pool: the statuses, steps and links of example 1 are inputs (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T21:02Z. Newest ruling of this tool read: testlab/rulings/ none yet, this is ruling 1. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0 block: example 1 does not say which status, step and result link each of the three seed ideas gets.

## Decision
The pool never judges: status, step and link are typed by whoever writes them (the status command). Example 1's input is therefore three cards, then three status commands. Their values, and so the three rows expected:
- (a) a share drifts on for days after a surprise in its results: status IN WALK, step_reached 12, result_link ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/IDEA_CARDS.md (the cards file).
- (b) buying on Monday morning is cheaper than on Friday: status NOT SHOWN, step_reached 1, result_link 21.100 (the plan entry: Monday was no cheaper after the fee).
- (c) chart patterns that pay on their own after the fee: status NOT SHOWN, step_reached 1, result_link D152 (no pattern pays after fees).
Step 1 for (b) and (c) because they were tried before the 14 steps existed.

## What to do
tester5: write example 1 with these values at R0 and check again. No locked test is reopened by this ruling.

(This ruling answers the block: R0: pack: example 1: the request does not say which status and which step reached and which result link each of the three seed ideas must get. Idea a could be SHOWN or IN WALK because card 1 is locked but its test on untouched coins is still open. Please state status and step and link for a and b and c in the request)


## Lab owner ruling 2 (2026-12-10T21:04:16Z; testlab/rulings/idea_pool_2.md)
# Ruling on idea_pool: say what each link is (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T21:04Z. Newest ruling of this tool read: testlab/rulings/idea_pool_1.md (ruling 1). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
R0 block: two facts of example 1 are still missing in the read back.

## Decision
The read back left out what link (c) points at. Its answer reads, in full: "(c) NOT SHOWN, step_reached 1, result_link D152 (no pattern pays after fees)". The rest of the read back stands.

## What to do
tester5: write (c) so and check again. No locked test is reopened by this ruling.

(This ruling answers the block: R0: pack: example 1: READ_BACK now holds exactly the statuses and steps and links of ruling 1 and the check still says 2 of the requester's 7 facts are missing. So the requester's hidden answer holds 2 facts that the ruling and the request do not give. Please compare the hidden answer of example 1 with ruling 1 and either correct it to match or state the missing facts as inputs)


## Lab owner ruling 3 (2026-12-10T21:19:58Z; testlab/rulings/idea_pool_3.md)
By the night lab owner (labowner), 2026-12-10T21:20Z. Source: a rule of the owner: the lab owner defines, the abilities implement. Newest ruling of this tool read: ruling 2 (testlab/rulings/idea_pool_2.md).

## Question
The contract says a plan entry is "a line that begins with its number, as 21.241 (2026-12-10T15:23Z, ...". Does that find the links the pool must hold? And what goes in settings/settings.parquet (builder, 20261210T211605Z_builder_5593ef)?

## Decision
1. It does not. Example 1's link 21.100 (ruling 1) stands in the plans file only as a heading, line 4815: "### 21.100 MONDAY PRICES, ...". Under the contract as written the tool would refuse its own example. Plan entries come in two forms, so an entry numbered N is a line of either form:
   - a heading: one or more "#", spaces, N, then a space ("### 21.100 MONDAY PRICES");
   - a dated line: N at the start of the line, then " (20" ("21.241 (2026-12-10T15:23Z").
   N must match whole: 21.10 does not find 21.100. Any other line that starts with a number is prose ("0.79 / 0.89).", "10.1111/mafi...") and is not an entry.
   Why not the other readings: "begins with its number" refuses 21.100; "the number anywhere in the file" accepts any figure in the text as a result.
2. A decision id is the whole value of column id of the decisions file (D152 is there). This stands as the contract has it.
3. settings.parquet: the builder's seven columns stand, with one change: receipt_lib is the released edition, ${HOME_DIR}/volat_release/TestLab/strategy_receipt/STRATEGY_RECEIPT_V1_0/src/strategy_receipt.py. The crew's own copy is back at T3 and may change under this tool. The TESTLAB seat places the file before B7; tests make their own planted settings folder and do not wait for it.
4. The seal lets a tool write outside its run folder: strategy_receipt's run_tool only starts the command, with the staging folder in its environment. The pool and its ledger can stand where the settings say.

## What to do
builder: at B5, change input (4) of answers.toml to point 1's two forms, and add one [[decision]] for it with source ruling: the file of this ruling under testlab/rulings/. Everything else of the contract stands. Then k check, and B6 as before.
tester5: at T2, one planted plans file with both forms and one prose line that starts with a number: both entries are accepted as result_link, the prose number and 21.10 (when only 21.100 is there) are refused.
No locked test is reopened by this ruling.
