# screens_phone_check: tool card (SCREENS_PHONE_CHECK_V1_0)

## What it does
For every tab of the screens of a local UI2 server, check whether it shows correctly on a phone and on a computer, and report each fault by tab and element (ask, Job).

## Command
`node testlab/tools/screens_phone_check/src/screens_phone_check.mjs --base BASE --out OUT_DIR, with --sizes WxH,WxH (default 375x812,1600x1000), --wait-s SECONDS (default 8) and --tabs LIST (default /project/ /dashboard/ /live/ /day/ /news/ /trading/ /calendar/ /livemetrics/ /crew/) as options. Run by Node 26 (/opt/homebrew/bin/node) with its built-ins only, driving the headless Chromium build 1255 already in the Playwright cache over the DevTools protocol, nothing installed or downloaded (ask: Design, Steps inside the tool 1 and 1e, Reuses; lab owner ruling 4). Exit 0 on PASS, 1 on FAIL, 2 on a refused base (lab owner ruling 2)`

## Inputs
not parquet and not a store: a running UI2 server named by --base, a text address such as http://127.0.0.1:8799 whose host must be 127.0.0.1 or localhost; --sizes text in CSS px, width x height, comma separated; --wait-s float64 seconds after the load event before measuring; --tabs text, the page paths. The tool reads only what the browser draws for each tab at each size, each page once per size, never UI2 data files (ask: Input table, Data it reads, Never recompute). An --out that already holds files is refused (ask: Steps 1a)

## Outputs
OUT_DIR/faults.tsv, the format the requester names and the lab owner kept (ask: Output, Meanings decided, output format): one row is one fault = one tab x one size x one fault kind x one element, columns tab, size, fault, element, value, all text. fault is one of WIDER_THAN_SCREEN, TEXT_TOO_SMALL, TABLE_NO_SLIDE, OVERLAP, JS_ERROR, EMPTY as defined in the ask Output; element is a short CSS path (tag, id or first class, nth-of-type, at most 4 levels), or the page for WIDER_THAN_SCREEN, JS_ERROR and EMPTY; value is the measured number (px or %) or the error text. A run with no fault writes faults.tsv with its header only. Beside it one screenshot per tab and size OUT_DIR/TAB_WxH.png, and the last stdout line PASS: N tabs x M sizes, 0 faults or FAIL: N faults on TABS (ask: Steps 1c, 1d). A refused base writes nothing to OUT_DIR (lab owner ruling 2)  Key columns: faults.tsv: tab, size, fault, element (value is the measure, several JS_ERROR rows of one page differ by value). Receipt: the requester s release job reads the run by its exit code and last line (ask: Who uses it, any fault blocks the switch; Steps 1d): exit 0 with PASS: N tabs x M sizes, 0 faults; exit 1 with FAIL: N faults on TABS, where N is the number of rows in faults.tsv; exit 2 with REFUSED: checks local servers only (127.0.0.1 or localhost), not HOST, before Chromium starts (lab owner ruling 2). A browser that cannot start or a tab that never loads stops the run with an error message and a nonzero exit other than 0, never a PASS. No market data is read, so no data fingerprint; the run records base, sizes, tabs and wait_s in its first stdout line.

## Limits
Real days: no: it reads no market day and no store; its input is a running local UI2 server and the pages it draws (ask: Data it reads, days allowed any; Rules that apply, no market data is read; only local pages). Its real runs are UI2 V2.118 and V2.115 started on port 8799 (ask: Examples 1 and 2). Imports: none: Node 26 built-ins only, node:child_process, node:fs, node:os, node:path, global WebSocket and fetch, no package installed or downloaded, as lab owner ruling 4 says, which changes the B3 libraries row from adapt to none. Mutation survivors: screens_phone_check_mjs__node_15 // screens_phone_check_mjs__node_16 // screens_phone_check_mjs__node_23 screens_phone_check_mjs__node_15: equivalent by ruling 20 point 3 as at w 0 the share is 0 either way // screens_phone_check_mjs__node_16: equivalent as w and h over 0 mean both boxes have an area over 0 so smaller is never 0 when this part is reached // screens_phone_check_mjs__node_21: equivalent by ruling 20 point 3 as past the end both cells are undefined and neither is below the other

## Tests
tests/ (pytest). Pass lines: {"tests": "every test passes", "coverage": "every line of src/ is run by a test (100%)", "planted_faults": "every planted fault is caught, or named with its reason", "speed": "the tester's speed test passes", "chance": "on shuffled input the judge sits at its chance line (when the tool has one)", "real_days": "the verdict on real days passes in both halves; a FAIL stays a FAIL"}. Judge: tests.

## How to change
A change is a new edition through the test lab's keeper and release_testlab.py; never edit an installed edition.

## Owner
the owner (asked 7 Dec 2026). Built by builder8, tested by tester5,
kept by the TESTLAB seat.
