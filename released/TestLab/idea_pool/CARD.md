# idea_pool: tool card (IDEA_POOL_V1_1)

## What it does
Keep one append-only parquet table of every trading idea the lab has, with its mechanism, if_false, other explanation, rough size against the fee, sources, status, step reached and result link, written by this one writer from one idea card form (TOML) that is refused, with one plain line and nothing written, when a field is empty, when the idea is already in the pool with a result and the card does not say what is new, or when a status, step or link is not allowed (ASK.md Job, Output, Example 3; Design "Steps inside the tool" 1 to 6).

## Command
`python3 -B src/idea_pool.py {init | add --card CARD.toml | status --id ID --status S --step N --result-link L | show [--id ID] | check} [--settings DIR]   (DIR holds settings.parquet and is settings/ in the tool home when not given. add and status run under strategy_receipt seal, design 6, outside it they are refused. Exit 0 done or check PASS, 1 check FAIL, 2 refused and nothing written, 3 failed. Under seal, seal itself ends with 3 when the tool ends with 2)`

## Inputs
(1) CARD.toml, the form a person fills in, one idea: mechanism, if_false, other_explanation, rough_size_source (text), rough_size_vs_fee (number, unit costs, 1 cost = one fee), sources (list of link text + verified true/false), and for an idea already in the pool same_as (its idea_id) and what_is_new (text). (2) the pool itself, parquet: POOL_DIR/part_N.parquet, columns as output_row, and its provenance stamps, parquet, in a ledger folder beside the pool. (3) settings/settings.parquet, one row: pool_dir, ledger_dir, plans_file, decisions_file, provenance_path, receipt_lib (string), look_alike (float64, 0.6). (4) read only for a result_link check, design 3: the plans file (markdown, where entry number N is a line of one of two forms, ruling 3: a heading, one or more "#", spaces, N, a space, as "### 21.100 MONDAY PRICES, ...", or a dated line, N at the start of the line then " (20", as "21.241 (2026-12-10T15:23Z, ...". N matches whole, 21.10 does not find 21.100, and any other line that starts with a number is prose, no entry) and the decisions file (TSV, column id only, as D152). Clock: the tool's own, UTC to the second. No market data

## Outputs
parquet POOL_DIR/part_N.parquet, N from 1, exclusive create, never rewritten: one part holds one row, and one row is the state of one idea at one write (an add or a status change). Columns: idea_id (string, "I" and four digits), mechanism, if_false, other_explanation (string), rough_size_vs_fee (float64, costs), rough_size_source (string), sources (string, one line per link, "LINK | verified" or "LINK | not verified"), status (string, NEW, IN WALK, SHOWN, NOT SHOWN or CANNOT TELL), step_reached (int64, 1 to 14), result_link (string, null when none), same_as, what_is_new (string, null when none), written_at (string, UTC, YYYY-MM-DDTHH:MM:SSZ). An add gives status NEW, step_reached 1, result_link null. The pool as read = the newest row (highest N) of each idea_id. show prints it for a person, check prints its findings and PASS or FAIL; neither writes a file. A refusal is one line and writes nothing  Key columns: one part: part number N (file name) and idea_id. The pool as read: idea_id. Receipt: add and status, through the strategy_receipt library (design 6): input (add: role card, the card file; status: role idea part, the part that held the idea before, since seal wants at least one input), scope (no coins, no days, 1 row), nothing left out, table "idea row" (the row written), number "ideas in pool" (count of idea_id after the write). Seal adds run, step, command, tool and times. Each part also gets one PROVENANCE_V1_0 stamp: the part and its fingerprint, program idea_pool, its edition, run_id, time, inputs.

## Limits
Real days: no: it stores ideas as text and reads no market data (design R12); its only real inputs are the plans file and the decisions file, read to check that a result_link exists. Imports: argparse,datetime,hashlib,importlib,io,os,re,sys,time,tomllib,pathlib,pyarrow,pyarrow.parquet,${HOME_DIR}/volat_release/TestLab/provenance/PROVENANCE_V1_0/src/provenance.py,${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/strategy_receipt/src/strategy_receipt.py. Mutation survivors:  

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder, tested by tester5,
kept by the TESTLAB seat.
