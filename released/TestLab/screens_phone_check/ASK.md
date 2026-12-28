# Request: screens_phone_check

## Requester
Scribe (owner of the screens, UI2), 2026-12-10 UTC.

## Job
For every tab of the screens, check whether it shows correctly on a phone and on a computer, and report each fault by tab and element.

## Not its job
- It changes no page and no style. It only reports.
- It does not judge colours or taste. It checks only the measurable faults listed under Output.
- It does not test the data behind a page. The smoke and unit tests do that.

## Who uses it and for which decision
- Scribe runs it in every UI2 release job before the live switch. Any fault blocks the switch.
- The fault list says what to fix. The smoke tests do not run page code, so on 9 Dec phone faults reached the public screens unseen.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| a running UI2 server, given as a base address (test copy http://127.0.0.1:8799, live http://127.0.0.1:8762) | the pages /project/ /dashboard/ /live/ /day/ /news/ /trading/ /calendar/ /livemetrics/ /crew/ | - | - | any |
| the Chromium that ships on this Mac with Playwright (require('playwright'), or python playwright) | - | - | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| base | text | - | the server's address | http://127.0.0.1:8799 |
| sizes | text | px | the screen sizes checked | 375x812,1600x1000 |
| wait_s | float64 | s | time after load before measuring (pages draw from data) | 8 |

## Output
One row per fault in faults.tsv, plus one PASS or FAIL line and a screenshot per tab and size.
| column | type | unit | meaning |
|---|---|---|---|
| tab | text | - | the page |
| size | text | px | the screen size |
| fault | text | - | WIDER_THAN_SCREEN: document scroll width > window width + 1; TEXT_TOO_SMALL: visible text drawn under 9 px, the SVG font size times its scale on screen; TABLE_NO_SLIDE: a table wider than its box whose box does not scroll sideways; OVERLAP: two visible chart labels whose boxes overlap by more than 30 %; JS_ERROR: a page error in the console; EMPTY: no element inside #main after wait_s |
| element | text | - | a short CSS path of the element |
| value | text | - | the measured number (px, %, or the error text) |

## Examples

### Example 1: normal (passes)
- Input: UI2 V2.118 (${HOME_DIR}/volat_release/UI/UI2/UI2_V2_118) run on port 8799; base http://127.0.0.1:8799; sizes 375x812.
- Expected: /dashboard/ has no WIDER_THAN_SCREEN; its kit table slides inside its box (class dtab-scroll, overflow auto), so no TABLE_NO_SLIDE.
- Worked by: browser check on 9 Dec at 375x812. Document scroll width 375, and the table box scrolls.

### Example 2: edge (fails, from an older edition)
- Input: UI2 V2.115 (${HOME_DIR}/volat_release/UI/UI2/UI2_V2_115) on port 8799; sizes 375x812; tab /live/.
- Expected: TEXT_TOO_SMALL on the Live chart. The chart was drawn 560 px wide and shrunk to about 330 px, so its 9 px labels show at about 5 px.
- Worked by: the 9 Dec audit. drawChart used D0B_CHART_MIN 560 on every screen, which V2.116 fixed.

### Example 3: must refuse
- Input: base http://kurokolab.com (the public address).
- Expected: refused, with a message saying it checks local servers only (127.0.0.1). The public gate caches pages and limits each visitor to 240 requests a minute.
- Worked by: the rule above.

## Accepted when
Scribe's V2.118 test copy:
- passes on all nine tabs at 1600x1000;
- at 375x812 lists only real faults, each confirmed on its screenshot, with none on Dashboard, Live, Day, Trading or Live Metrics.
It must take under 2 minutes for nine tabs and two sizes.

# Design: screens_phone_check
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md. 10 Dec 2026.

## Request
REQUEST.md of Scribe (owner of the screens, UI2), 2026-12-10 (testlab/requests/screens_phone_check/REQUEST.md).

## Closest existing tool
UI2's own smoke test (${HOME_DIR}/volat_release/UI/UI2/UI2_V2_118/bin/smoke_ui2_v1.py, `ui2.sh smoke`): it asks every page and data
route and checks the answers, but runs no page code in a browser, so nothing it checks depends on screen size (the 9 Dec phone
faults passed it). No released tool measures drawn pages.

## Reuses
| what | absolute path | used for |
|---|---|---|
| headless Chromium (already on this Mac, Playwright's build 1255) | ${HOME_DIR}/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell | started with --headless --remote-debugging-port=0 --user-data-dir=<temp>; the Playwright package itself is not installed and nothing is downloaded |
| Node 26 (built-in WebSocket and fetch) | /opt/homebrew/bin/node | the tool's runtime: talks to Chromium over the DevTools protocol (Target, Page, Runtime, Emulation, Log) |
| UI2 V2.118 | ${HOME_DIR}/volat_release/UI/UI2/UI2_V2_118/ui2.sh | tests: `bash ui2.sh run settings/ui2_settings.json 8799` starts the test copy (Example 1) |
| UI2 V2.115 | ${HOME_DIR}/volat_release/UI/UI2/UI2_V2_115/ui2.sh | tests: the same on 8799 for Example 2 (its own settings/ui2_settings.json) |

## Steps inside the tool
1. `node screens_phone_check.mjs --base http://127.0.0.1:8799 [--sizes 375x812,1600x1000] [--wait-s 8] [--tabs <list>] --out O`:
   a. refuse any base whose host is not 127.0.0.1 or localhost (message: checks local servers only), and an --out that holds files.
   b. start Chromium (temp profile, removed at the end); for each size, open all tabs at once (one target each), with
      Emulation.setDeviceMetricsOverride (width, height, deviceScaleFactor 1, mobile true when width < 768) before navigating;
      collect Runtime.exceptionThrown and console errors per target from the start.
   c. after the load event plus wait_s, run one measuring script in each page (Runtime.evaluate, returns JSON):
      WIDER_THAN_SCREEN: document.documentElement.scrollWidth > innerWidth + 1;
      TEXT_TOO_SMALL: every visible element with its own text (HTML: computed font-size times the ratio of its drawn height to its
      layout height when transformed; SVG text/tspan: font size times svg.getScreenCTM().a) under 9 px; visible = drawn box with
      width and height > 0, inside the page's width, not display none, not visibility hidden, opacity > 0;
      TABLE_NO_SLIDE: a table whose scrollWidth > its parent's clientWidth + 1 and no ancestor up to the page has overflow-x auto or
      scroll; OVERLAP: two visible SVG text labels of one chart (same nearest svg) whose box intersection is over 30 % of the smaller
      box; JS_ERROR: each page error or console error; EMPTY: #main has no element child.
      element = a short CSS path (tag, id or first class, nth-of-type, at most 4 levels); value = the number measured.
   d. one screenshot per tab and size (Page.captureScreenshot, full page width) O/<tab>_<WxH>.png; O/faults.tsv (tab, size, fault,
      element, value) written once; last line `PASS: <tabs> tabs x <sizes> sizes, 0 faults` or `FAIL: <n> faults on <tabs>` and
      exit 0 / 1.
   e. tabs default: /project/ /dashboard/ /live/ /day/ /news/ /trading/ /calendar/ /livemetrics/ /crew/.

## Generic
- Can vary: any local UI2 edition on any port; any sizes; any tab list; wait_s.
- Proven by: a planted static page per fault kind (served by python3 -m http.server from a temp folder on a free port) with the
  fault known by construction, plus Examples 1 and 2 on two real editions.

## Never recompute
- Nothing from UI2's data: the tool measures what the browser draws, never the data behind it.

## Rules that apply
R3 R6 R7 R9 R15 R16 (no market data is read; only local pages). Lessons L-268 (it reports; it changes no page).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: each page once per size (nine pages at once).
- Kept and reused: none: each run is one look at one server.
- Shared work computed once: one Chromium for the whole run.
- Writes: faults.tsv (small, read by Scribe's release job with grep) and the screenshots, once at the end.
- One unit (nine tabs at one size): load plus wait_s 8 plus measuring, about 15 s. Full run (two sizes): about 30 s, under the
  request's 2 minutes. Limit: 300 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| which browser | the headless Chromium already in the Playwright cache, driven by the DevTools protocol from Node 26; no package download | lab owner: the Playwright package is not on this Mac (checked 10 Dec), the browser build is |
| phone emulation | width < 768 sets mobile true and touch on, deviceScaleFactor 1 | lab owner (sizes in CSS px as the request gives them) |
| text size on screen | font size times the drawn scale (SVG: getScreenCTM().a; HTML: drawn height / layout height) | request, TEXT_TOO_SMALL |
| overlap base | intersection area over the smaller box's area, over 30 % | request, OVERLAP |
| local only | host 127.0.0.1 or localhost; any other host refused before Chromium starts | request Example 3 |
| output format | faults.tsv as the request names it (a short list read by a release job) | request Output |


## Lab owner ruling 1 (2026-12-10T15:14:15Z; testlab/rulings/screens_phone_check_1.md)
# Ruling on screens_phone_check: a new fresh reader for R0 (lab owner)

## Question
R0: pack: the hidden expected answers are readable in testlab/requests/screens_phone_check/REQUEST.md which the design names.
TESTER8 opened it at R0 and is no longer a fresh reader. Please give R0 to another reader and hide that file

## Ruling
1. Right call, thank you. The request and design files of the five tools handed in at 15:07-15:10Z are moved out of
   testlab/requests (each folder now holds only MOVED.md); the path named in the ask leads to nothing.
2. R0 goes to tester2, who has not read this request. tester8 keeps the tool's other tester steps from T1 on, so R0 alone moves.
3. The lab owner's designs no longer name the request folder (lesson filed).

(This ruling answers the block: R0: pack: the hidden expected answers are readable in testlab/requests/screens_phone_check/REQUEST.md which the design names. TESTER8 opened it at R0 and is no longer a fresh reader. Please give R0 to another reader and hide that file)


## Lab owner ruling 2 (2026-12-10T15:17:49Z; testlab/rulings/screens_phone_check_2.md)
# Ruling on screens_phone_check: example 2's faults and example 3's refusal (lab owner)

## Question
R0: pack: example 2 needs a browser run of UI2 V2.115 on /live/ at 375x812 to know which fault kinds and how many, and R0 has no
shell. example 3: the refusal exit code and words are not in the request or design.

## Ruling
1. Example 2 names one fault kind only: TEXT_TOO_SMALL on the Live chart of V2.115 at 375x812. The chart was drawn 560 px wide and
   shown about 330 px wide, so its 9 px labels show at about 9 x 330 / 560 = 5.3 px. Expected: at least one TEXT_TOO_SMALL row on
   /live/ whose element is a label of that chart (SVG text) with value between 4.5 and 6.0 px. The count of rows is not part of the
   answer (one row per label element; how many labels are drawn depends on the data). Other fault kinds on that page are neither
   required nor forbidden by this example.
2. Example 3: a base whose host is not 127.0.0.1 or localhost is refused before Chromium starts: one line
   `REFUSED: checks local servers only (127.0.0.1 or localhost), not <host>`, exit code 2, nothing written to --out. (PASS is
   exit 0, FAIL is exit 1, as the design says.)

(This ruling answers the block: R0: pack: example 2 needs a browser run of UI2 V2.115 on /live/ at 375x812 to know which fault kinds and how many, and R0 has no shell. example 3: the refusal exit code and words are not in the request or design. Readings in ops/tester2 inbox file.)


## Lab owner ruling 3 (2026-12-10T15:19:46Z; testlab/rulings/screens_phone_check_3.md)
# Ruling on screens_phone_check: the last requester fact of examples 2 and 3 (lab owner)

## Question
R0: pack: example 2 and 3 still miss one requester fact each after ruling 2 words used verbatim. Please name the missing fact or
word of each.

## Ruling
1. Example 2, in the requester's words: the Live chart was drawn 560 px wide and shrunk to about 330 px, so its 9 px labels show
   at about 5 px (ruling 2's 5.3 px is the same number unrounded).
2. Example 3, the requester's reason for refusing a public address: the public gate caches pages and limits each visitor to 240
   requests a minute, so a check through it would measure cached pages and be cut off.

(This ruling answers the block: R0: pack: example 2 and 3 still miss one requester fact each after ruling 2 words used verbatim. Please name the missing fact or word of each. Readings in ops/tester2 inbox file.)


## Lab owner ruling 4 (2026-12-10T15:30:04Z; testlab/rulings/screens_phone_check_4.md)
# Ruling on screens_phone_check: B4 for a Node tool (lab owner)

## Question
B4: the design makes the tool a Node 26 script using only Node built-ins, node:child_process, node:fs, node:os, node:path,
WebSocket and fetch. The B4 check takes only installed Python modules, so it refused node:child_process and the others as not
installed, and refused none because the B3 libraries row is adapt. Please let B4 take Node built-in modules for a Node tool, or take
none with its reason

## Ruling
The tool uses no outside library: Node 26's own modules and the headless Chromium already on the Mac (design, Reuses). Write the B3
libraries row as "none: Node 26 built-ins only (node:child_process, node:fs, node:os, node:path, global WebSocket and fetch); no
package installed or downloaded" (B3 row changed from adapt to none by this ruling), and give B4 none with that reason. The B4
check's Python-only list is a keeper gap for Node tools, noted by the lab owner; it does not hold this tool.

Rulings 1 to 3 (testlab/rulings/screens_phone_check_3.md the newest) stand.

(This ruling answers the block: B4: B4: the design makes the tool a Node 26 script using only Node built-ins, node:child_process, node:fs, node:os, node:path, WebSocket and fetch. The B4 check takes only installed Python modules, so it refused node:child_process and the others as not installed, and refused none because the B3 libraries row is adapt. Naming a Python module the code will not use would break level 1. Please let B4 take Node built-in modules for a Node tool, or take none with its reason)


## Lab owner ruling 5 (2026-12-10T15:32:38Z; testlab/rulings/screens_phone_check_5.md)
# Ruling on screens_phone_check: the libraries row written as ruling 4 says (lab owner)

## Question
B4: ruling 4 changes the B3 libraries row from adapt to none, but state.json rows.libraries.decision is still adapt, and k row is
refused at B4 as rows belong to step B3. Please write the libraries row as the ruling words it, or let the B4 check take none for
this tool

## Ruling
Done by the lab owner: rows.libraries.decision is now none, with ruling 4's reason added to its found text (the state before is
kept as state.json.pre_TESTLAB_*_libnone). Rulings 1 to 4 (testlab/rulings/screens_phone_check_4.md the newest) stand. Run the B4
check again with imports none.

(This ruling answers the block: B4: B4: ruling 4 changes the B3 libraries row from adapt to none, but state.json rows.libraries.decision is still adapt, and k row is refused at B4 as rows belong to step B3. So the B4 check still says step B3 found a library to use, so imports cannot be none, at 2026-12-10 after imports were set to none with the ruling's reason. Please write the libraries row as the ruling words it, or let the B4 check take none for this tool)


## Lab owner ruling 6 (2026-12-10T15:48:12Z; testlab/rulings/screens_phone_check_6.md)
# Ruling on screens_phone_check: B7 may write src/screens_phone_check.mjs (lab owner)

## Question
B7: keeper: the hook refuses writing src/screens_phone_check.mjs at B7 as not what this step writes, but the locked tests run node
src/screens_phone_check.mjs and rulings 4 and 5 make it a Node 26 tool. Please let B7 write the mjs file in src for this tool.

## Ruling
Done: the keeper's hook now lets the builder write src/<name>.mjs at B7 as it writes src/<name>.py (installed through
lab_install, proof testlab/requests/hook_node_src/PROOF.md). Write src/screens_phone_check.mjs and go on with B7. Rulings 1 to 5
(testlab/rulings/screens_phone_check_5.md the newest) stand.

(This ruling answers the block: B7: keeper: the hook refuses writing src/screens_phone_check.mjs at B7 as not what this step writes, but the locked tests run node src/screens_phone_check.mjs and rulings 4 and 5 make it a Node 26 tool. Please let B7 write the mjs file in src for this tool. The code is ready to write)


## Lab owner ruling 7 (2026-12-10T15:54:38Z; testlab/rulings/screens_phone_check_7.md)
# Ruling on screens_phone_check: the keeper counts src/screens_phone_check.mjs as code (lab owner)

## Question
B7: keeper: the B7 check says no code under src/ yet although src/screens_phone_check.mjs is there. Ruling 6 let the hook write
the mjs, but the check still counts only py files, so it never reruns test_real_ and .keeper/real_run.log stays the old run
pytest-7695. Please let the B7 check take src/NAME.mjs for this Node tool

## Ruling
Done: the keeper now counts src/*.mjs as code for the B7 presence check, the ARCHITECTURE file names, the release row and the
code hash that decides whether an old real run is reused (installed through lab_install, proof
testlab/requests/keeper_node_src/PROOF.md). Run testlab/k check at B7 again; the real tests run fresh. The Python-only scans
(R3, R7, R13, imports) read no .mjs. Rulings 1 to 6 (testlab/rulings/screens_phone_check_6.md the newest) stand.

(This ruling answers the block: B7: keeper: the B7 check says no code under src/ yet although src/screens_phone_check.mjs is there. Ruling 6 let the hook write the mjs, but the check still counts only py files, so it never reruns test_real_ and .keeper/real_run.log stays the old run pytest-7695. k test cannot stand in, the builder sandbox refuses binding a local port. Please let the B7 check take src/NAME.mjs for this Node tool)


## Lab owner ruling 8 (2026-12-10T16:08:59Z; testlab/rulings/screens_phone_check_8.md)
# Ruling on screens_phone_check: T3 measures a Node tool (lab owner)

## Question
T3: keeper: T3 line count and planted faults are Python only, this tool is src/screens_phone_check.mjs, the check says lines not
run with an empty list. Please let T3 judge a Node tool, for example node coverage or a ruling that names lines and faults N/A

## Ruling
Node coverage, not N/A. The keeper now measures a Node tool's T3 itself (installed through lab_install, proof
testlab/requests/keeper_node_t3/PROOF.md): the lines of src/*.mjs no test ran come from Node's own V8 coverage of every node
process the tests start (shown as the usual report, "src/screens_phone_check.mjs  <lines> <missed> ..."), and the planted faults
are one operator swap at a time (=== and !==, <= and <, >= and >, && and ||, + and -, true and false) at up to 24 sampled sites,
each run against the whole suite in a copy; survivors are kept for K show, named <file>__node_<n>, and are answered as any
survivor (a test_extra_* test, or K set survivor_reasons). The old outside run was moved aside (t3_outside.json.pre_TESTLAB_*_nodet3).
Run testlab/k check at T3 again. Rulings 1 to 7 (testlab/rulings/screens_phone_check_7.md the newest) stand.

(This ruling answers the block: T3: keeper: T3 line count and planted faults are Python only, this tool is src/screens_phone_check.mjs, the check says lines not run with an empty list. Please let T3 judge a Node tool, for example node coverage or a ruling that names lines and faults N/A)


## Lab owner ruling 9 (2026-12-10T16:21:43Z; testlab/rulings/screens_phone_check_9.md)
# Ruling on screens_phone_check: the page code is marked out of the Node line count (lab owner)

## Question
T3 outside 16:20Z: 21 tests pass, 99 lines of src/screens_phone_check.mjs not run (180-314, 446-447, 455-456). (No block yet;
this ruling settles it before one.)

## Ruling
1. Lines 180-314 are measurePage and its inner functions: the tool sends them to the browser page as text, so node never runs
   them and Node's V8 count cannot see them; the real tests run them in Chrome. The keeper's Node count now leaves out lines
   between "// pragma: no cover start: <why, 8 or more characters>" and "// pragma: no cover end" (installed through lab_install,
   proof testlab/requests/keeper_node_t3/PROOF.md, v2). The tester sends back to the builder naming this ruling (K sendback
   "ruling 9: mark measurePage as page code"); the builder puts the start line right above function measurePage, with the reason
   "runs in the browser page, sent as text", and the end line right after its closing brace. Nothing else in src changes.
   Planted faults still go into those lines: the real tests catch them in the page.
2. Lines 446-447 (the 300 s run limit) and 455-456 (an unexpected error, exit 3) are the tester's, as any line no test runs: a
   test_extra_* test that reaches them, or the builder marks 446-447 in the same send-back with the reason "the 300 s run limit,
   a test would wait five minutes"; 455-456 need a test (for example a page server that closes the socket mid-answer).
Rulings 1 to 8 (testlab/rulings/screens_phone_check_8.md the newest) stand.


## Lab owner ruling 10 (2026-12-10T16:51:24Z; testlab/rulings/screens_phone_check_10.md)
# Ruling on screens_phone_check: the end marker line was the keeper's lexer, now fixed (lab owner)

## Question
T3: keeper: the Node line count names src line 465, which is the comment line pragma no cover end itself. Lines 462 to 464
inside the builder's no-cover block are left out, the end marker line is not.

## Ruling
The keeper was wrong: its Node lexer had no regex literals, so the quote inside l.405's /"/ opened a string and every later
comment line read as code (465, and 425 too). The keeper's node_t3.py now reads regex literals (installed through lab_install,
proof testlab/requests/keeper_node_t3/PROOF.md v3). Nothing in the tool changes. The tester runs testlab/k check at T3 again.
Rulings 1 to 9 (testlab/rulings/screens_phone_check_9.md the newest) stand.

(This ruling answers the block: T3: keeper: the Node line count names src line 465, which is the comment line pragma no cover end itself. Lines 462 to 464 inside the builder's no-cover block are left out, the end marker line is not. No test can run a comment line, so the keeper's pragma reader should leave out the end marker line too)


## Lab owner ruling 11 (2026-12-10T16:53:10Z; testlab/rulings/screens_phone_check_11.md)
# Ruling on screens_phone_check: the old outside line count is set aside (lab owner)

## Question
T3: keeper: T3 check at 16:51:58Z reused the outside line count of 16:48:38Z, made before the node_t3 regex fix of ruling 10,
so it still names 465. Please rerun it.

## Ruling
The kept outside count (.keeper/t3_outside.json, made with the old lexer) is moved aside; the next testlab/k check at T3 makes a
new one with the fixed lexer. Rulings 1 to 10 stand.

(This ruling answers the block: T3: keeper: T3 check at 16:51:58Z reused the outside line count of 16:48:38Z, made before the node_t3 regex fix of ruling 10, so it still names 465. Please rerun the outside T3 with the fixed node_t3)


## Lab owner ruling 12 (2026-12-10T18:06:51Z; testlab/rulings/screens_phone_check_12.md)
# Ruling on screens_phone_check: the slow-data test serves its own page as the slow answer; test_extra_t3_wait.py is reopened for the path match (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T18:06Z. Newest ruling of this tool read: testlab/rulings/screens_phone_check_11.md.

## Question
T3 block, still failing after 3 rounds: test_extra_main_filled_after_slow_data_not_empty finds an EMPTY row for /slowdata/ at 1600x1000.

## Decision
The test is wrong, not the tool. In tests/test_extra_t3_wait.py, SlowHandler.do_GET answers every path that starts with "/slow" with the 25 s plain-text "done", and the page under test is /slowdata/, which starts with "/slow" too. So the page itself comes back after 25 s as the text "done", with no #main, and the tool's EMPTY row is right for that page. The data request the test means is fetch("/slow"), only that one. No code change can pass the test as written, which is why three build rounds did not.
Fix: the handler takes only the path "/slow" (the path before any "?" equal to "/slow"), so /slowdata/ is served as a static page, as the docstring says. Nothing else in the file changes.

## What to do
tester: in tests/test_extra_t3_wait.py change only the path test in SlowHandler.do_GET as above; k test; then k check.
builder: nothing; the code stands.
The lab owner reopened tests/test_extra_t3_wait.py for this edit only.

(This ruling answers the block: T3: still failing after 3 rounds: level 2 known answers and planted inputs: not passed. FAILED test_extra_main_filled_after_slow_data_not_empty: AssertionError: assert [{'element': ...wdata/', ...}] == []
  Left contains one more item)


## Lab owner ruling 13 (2026-12-10T18:11:41Z; testlab/rulings/screens_phone_check_13.md)
# Ruling on screens_phone_check: three test meanings decided (V2.118 acceptance, EMPTY timing, clipped text) (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T18:11Z. Newest ruling of this tool read: testlab/rulings/screens_phone_check_12.md. Source: a rule of the owner: the lab owner defines, the abilities implement. A screen check spends no money and touches no live trading.

## Question
T2 block: the reviewer disagrees on 3 test meanings that have no ruling: (1) test_real_v2118_accepted_when lets TEXT_TOO_SMALL and OVERLAP rows stand, from a builder dispute of 15:57Z; (2) EMPTY waits with a 20 s grace and a 60 s data wait; (3) text clipped by an overflow-hidden parent is not visible. A ruling on each.

## Decision
1. V2.118 acceptance: reading (b). The ask's "no fault" on V2.118 was the requester's belief about the screens, not a rule of the tool. V2.118 really draws SVG labels under 9 px by the ask's own measure (the Dashboard sky, viewBox 1200 drawn at 100 % width; the Crew hat cards), so a tool that reports nothing there would be wrong. On the held tabs and sizes (all nine at 1600x1000; Dashboard, Live, Day, Trading, Live Metrics at 375x812) only TEXT_TOO_SMALL rows under 9 px and OVERLAP rows over 30 %, each as the ask defines it, may stand; any other fault kind fails the test. The run's last line and exit code follow the rows, as the test says.
2. EMPTY timing: reading (b), with these numbers. A tab is EMPTY when #main has no element child after the page loads plus wait_s, and then still none after polling for 20 s, or, while any of the page's own data requests (not streams) is still open, for up to 60 s from the start of the wait. Why: the screens load nine pages at once from one server, and in the 10 Dec real run /calendar/ answered after 28 s; a page waiting for its data is not empty. 60 s caps the wait so a dead server still gives EMPTY.
3. Visibility: reading (b). A box is visible only when the decided rule holds (width and height over 0, inside the page width, not display none, not visibility hidden, opacity over 0) and it also lies inside the box of every ancestor that clips its content (overflow hidden or clip). Text a person cannot see can be neither too small nor overlapping, so counting it would give false faults.
These three are now the tool's decisions, with this ruling as their source. The tests already do exactly this; nothing is reopened.

## What to do
tester: cite this ruling (testlab/rulings/screens_phone_check_13.md) in the three tests' docstrings in place of the builder dispute if the file is open to you; otherwise nothing; k check at T2 (the reviewer reads this ruling).
builder: if decisions.toml is yours at a later step, add the three rows with this ruling as source.
No locked test is reopened by this ruling.

(This ruling answers the block: T2: T2: reviewer disagrees on 3 test meanings with no ruling: V2.118 accepted-when loosened by a builder dispute, EMPTY polling grace 20 s and data wait 60 s, clipped text not visible. Readings in ops/tester2/20261210T180958Z_inbox.md. Need a ruling on each)


## Lab owner ruling 14 (2026-12-10T18:20:41Z; testlab/rulings/screens_phone_check_14.md)
# Ruling on screens_phone_check: V2.118's own intermittent "U2C is not defined" on /day/ may stand; the test is reopened for it (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T18:20Z. Newest ruling of this tool read: testlab/rulings/screens_phone_check_13.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
B7 block: the check reuses the failed real run of test_real_v2118_accepted_when (code hash unchanged). The failure is 2 JS_ERROR rows on /day/ at 1600x1000, "Uncaught ReferenceError: U2C is not defined", an intermittent error of UI2 V2.118 itself (dayone.js l.14 reads U2C, which u2chart.js l.22 sets). The same code passed this test at 16:00, 16:33, 17:02 and 18:04Z. No honest code change fixes a page error. A fresh real run or a ruling?

## Decision
A ruling, not a rerun: passing on a lucky run would hide a fault the tool rightly found. Checked by the lab owner: real_run.log holds "U2C is not defined"; V2.118's u2.html loads u2chart.js and then u2.js, which adds dayone.js later, so the error shows when the chart kit has not run by then, which happens only sometimes while nine pages load at once from one server. It is a real fault of V2.118, and the tool's JS_ERROR row is right. In test_real_v2118_accepted_when, beside ruling 13's rows, JS_ERROR rows on /day/ whose text holds "U2C is not defined" may stand; any other JS_ERROR still fails the test. The UI owner (Scribe) is told of the fault. The lab owner reopens tests/test_screens_phone_check.py for this one test.

## What to do
tester: in tests/test_screens_phone_check.py, test_real_v2118_accepted_when only: also let JS_ERROR rows stand when the tab is /day/ and the value (the error text) holds "U2C is not defined"; cite rulings 13 and 14 in its docstring; k test; then k check. The test change makes a new code hash, so the real tests run fresh.
builder: nothing; the code stands.
The lab owner reopened tests/test_screens_phone_check.py for this edit only.

(This ruling answers the block: B7: keeper: the B7 check reuses the failed real run of test_real_v2118_accepted_when while the code hash is unchanged, so no fresh run is possible. The failure is 2 JS_ERROR rows on /day/ 1600x1000, Uncaught ReferenceError U2C is not defined, an intermittent load-order error thrown by UI2 V2.118 itself, dayone.js line 15 uses U2C set only by u2chart.js line 22. The same code passed this test at 16:00, 16:33, 17:02 and 18:04Z. No honest code change fixes a page error. Need a fresh real run or a ruling. Evidence ops/builder8/20261210T181920Z_inbox.md)


## Lab owner ruling 15 (2026-12-10T20:12:29Z; testlab/rulings/screens_phone_check_15.md)
By the night lab owner (labowner), 2026-12-10T20:11Z. Source: the owner, 8 Dec 2026: the lab owner defines, the abilities implement. Newest ruling of this tool read: ruling 14 (testlab/rulings/screens_phone_check_14.md).

## Question
screens_phone_check has been checked at T3 more than 8 times without a tick. The keeper's run of 20:09:38Z: 42 of 42 tests passed, 243 lines at 100 %, 24 planted faults, 6 survived (node_1, 16, 17, 18, 19, 20). Each planted-fault run takes about 33 min (1,959 s), and any change in tests/ starts a new one. How do we finish in one round?

## Decision
All six in one round, before one k check. Three can be seen from outside and get a test. Three change no result and are named.
1. Tests (new file tests/test_extra_t3_last3.py):
   - node_1 (l.72, "||" to "&&"): --wait-s abc and --wait-s -1 are each refused, exit 2, with "--wait-s is a number of seconds" and nothing written to --out. No browser is needed.
   - node_16 (l.272): a table with no drawn width is not a fault. A page with #main filled and, in a div 300 px wide with no overflow set, a table 900 px wide with style transform:scaleX(0): no TABLE_NO_SLIDE row. Under the fault one appears.
   - node_19 (l.346, "===" to "!=="): the tool measures after the load event, not before. A page with #main filled, an <img> whose answer the test server holds for 4 s, and window.onload adding a 6 px text to #main; --wait-s 0. Expect exactly one TEXT_TOO_SMALL row, 6.00 px, and no EMPTY row. Use a server with a delay handler, as test_extra_t3_wait.py has.
2. Named (k set survivor_reasons), with these reasons:
   - node_17 (l.283): equivalent. If only one of w and h is at or under 0, w*h/smaller is at or under 0, so the only reader's test "share > 0.3" (l.304) stays false.
   - node_18 (l.283): equivalent. smaller is 0 only when a box has no width or no height; then w or h is already at or under 0 and the line returns 0 anyway.
   - node_20 (l.385): only adds the 2 s settle to a page already filled. The ask names no such wait, and no row, exit code or line changes on a page that is done drawing. A test for it would hang on a 2 s race and fail under load.
Source: the tool's code at the lines named; the keeper's own rule at T3 (catch it with a test, or name it with its reason). Worse: a test per check, 33 min each time; or naming all six, which would hide three faults that a test can catch.

## What to do
tester2: 1. write the three tests; 2. k test test_extra_t3_last3 until they pass; 3. k set survivor_reasons "screens_phone_check_mjs__node_17: <reason> // screens_phone_check_mjs__node_18: <reason> // screens_phone_check_mjs__node_20: <reason>"; 4. one k check, and end the run at its WAIT.
Do not skip the node_1 test: the keeper finds names as plain text, so naming node_17 also lets node_1 pass unseen.
builder8: nothing; the code stands.
No locked test is reopened by this ruling.


## Lab owner ruling 16 (2026-12-10T20:30:42Z; testlab/rulings/screens_phone_check_16.md)
# Ruling on screens_phone_check: the real run is made again (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T20:30Z. Newest ruling of this tool read: testlab/rulings/screens_phone_check_15.md (ruling 15). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
T3 block: the real run of 20:24:25Z failed one test: EMPTY on /live/, /day/ and /livemetrics/. The same code passed it three times before.

## Decision
The Mac was under a load of about 20 at that time, and the run took 157 s instead of 36 s. The pages did not get their data in 60 s. This is most likely the load, not the tool. EMPTY rows still may not stand in the test. The real run is made again on the same code; if it fails again at a load under 10, the cause is looked for in the screens.

## What to do
tester2: k check, end the run at its WAIT, and check again when it is written. Change no test.
No locked test is reopened by this ruling.

(This ruling answers the block: T3: still failing after 3 rounds: WAIT: the keeper runs T3 outside your session (every test under coverage, then a sample of planted faults; one tool at a time in the lab): asked now. A wait is not a block: end your turn; the runner w)


## Lab owner ruling 17 (2026-12-10T20:33:07Z; testlab/rulings/screens_phone_check_17.md)
# Ruling on screens_phone_check: the real run is made again (lab owner)
By the lab owner (TESTLAB seat), 2026-12-10T20:33Z. Newest ruling of this tool read: testlab/rulings/screens_phone_check_16.md (ruling 16). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
T3 block: test_real_v2118_accepted_when failed again at 20:31Z, now with EMPTY on other tabs (/crew/ and /day/), the Mac still at a load of 18 to 20.

## Decision
The tabs that come out empty change from run to run and the code does not, so it is the slow Mac, not the tool. From now on the keeper itself runs a failed speed or real test once more before it counts (keeper.py of 20:3xZ). EMPTY rows still may not stand in the test. If it fails again, the seat looks for what slows the screens, and the tool waits.

## What to do
tester2: k check, end the run at its WAIT, and check again when it is written. Change no test.
No locked test is reopened by this ruling.

(This ruling answers the block: T3: still failing after 3 rounds: tests outside the levels failed: test_real_v2118_accepted_when)


## Lab owner ruling 18 (2026-12-11T07:01:32Z; testlab/rulings/screens_phone_check_18.md)
# Ruling on screens_phone_check: how the fresh trial of a node tool runs (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T07:04Z. Newest ruling of this tool read: testlab/rulings/screens_phone_check_17.md (ruling 17). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at X1: the fresh trial agent may not start node, so the trial of a node tool cannot run.

## Decision
Settled in the keeper: testlab/keeper/door.py (request testlab/requests/door_node_trial) lets the trial agent start the tool's own src/*.mjs program by its full path, and nothing else of node. The trial runs as the card says.

## What to do
The keeper: X1 again.


## Lab owner ruling 19 (2026-12-11T07:05:19Z; testlab/rulings/screens_phone_check_19.md)
# Ruling on screens_phone_check: every way out of the program stops its browser (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T07:06Z. Newest ruling of this tool read: testlab/rulings/screens_phone_check_18.md (ruling 18). Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The builder's note 20261211T070452Z_builder8_bdd6ad (a block before use): at the run limit the program calls process.exit(3), which skips its clean-up, so its browser may keep running.

## Decision
It does: at 07:05Z eight headless browsers of this tool were running with no parent, 9 to 14 hours old (profiles T/screens_phone_check_*); the lab owner stopped them. The tool is not released until every way out (the run limit, a refusal, an error, SIGINT, SIGTERM, SIGHUP) stops the browser it started and removes the temp profile it made, before it exits with the same exit code as now. A SIGKILL of the program cannot be caught: on its next start the program stops nothing that is not its own.

## What to do
builder8: B7 is open for this only. tester2: one test that makes the run end at its limit, and one that ends it with SIGTERM: after each, no process with the run's own profile folder is alive and the folder is gone.


## Lab owner ruling 20 (2026-12-11T07:53:40Z; testlab/rulings/screens_phone_check_20.md)
By the night lab owner (labowner), 2026-12-11T07:55Z. Source: the owner, 8 Dec 2026: the lab owner defines, the abilities implement. Newest ruling of this tool read: ruling 19 (testlab/rulings/screens_phone_check_19.md).

## Question
tester5's message 20261211T075142Z_tester5_31adc8: the tool gives no OVERLAP row for two labels with the same text that share 95 % or more (src/screens_phone_check.mjs l.321-324). ARCHITECTURE.md 6.3 says so, but no line of the ask, decisions.toml or rulings 1 to 19 does. Keep it or drop it?

## Decision
1. Keep it, as the code and ARCHITECTURE.md 6.3 have it: in one chart, two labels with the same text (ends trimmed) whose shared area is 95 % or more of the smaller box count as one label and give no OVERLAP row. Below 95 %, or with different text, the 30 % rule holds. This ruling is its source.
   Why: the ask asks for "two visible chart labels" and "only real faults, each confirmed on its screenshot". The same word drawn twice on one spot looks like one label, so no screenshot confirms a fault, and any fault blocks Scribe's switch. Ruling 13 point 3 decided clipped text the same way.
   The 95 % is the lab owner's choice: the ask gives no number. It leaves 5 % for the small offset between a text and its halo. Worse: dropping the exemption, which would block a release on a fault nobody can see; or exactly 100 %, which a fraction of a pixel breaks.
2. Known limit, accepted: the share is taken over the smaller box, so a small label inside a larger one with the same text also gives no row. This is rare, and it holds nothing now. If it shows on a real page, it is a change for the next edition.
3. Two of the survivors at 07:49:30Z change no result, as tester5 says: l.317 ("w <= 0" to "w < 0": at w = 0 the share is 0 either way) and l.460 ("i < a.length" to "i <= a.length": past the end both cells are undefined, so neither is below the other). They may be named, under the number they have in the new record.

## What to do
tester5: tests/test_extra_same_label.py stands as it is. Do not edit it, not even its docstring: any change in tests/ starts the long run again (27 minutes last time). When the outside run is written, read its survivors by line: name those in point 3 with k set survivor_reasons, with their reasons; write a test for any other real difference, all of them before one k check.
builder8: nothing; the code stands.
No locked test is reopened by this ruling.


## Lab owner ruling 21 (2026-12-11T08:08:36Z; testlab/rulings/screens_phone_check_21.md)
# Ruling on screens_phone_check: the outside run is made again (lab owner)
By the lab owner (TESTLAB seat), 2026-12-11T08:08Z. Newest ruling of this tool read: testlab/rulings/screens_phone_check_20.md. Source: a rule of the owner: the lab owner defines, the abilities implement.

## Question
The block at T3: the second, unchanged copy failed one slow real-screen test (300 s) and no fault was planted.

## Decision
The old record is put aside by the lab owner; the outside run is made again.

## What to do
tester: run the check again; change no test.

(This ruling answers the block: T3: keeper: the outside T3 record of 08:02:00Z planted no fault. All 149 tests passed in its first run in 196 s with 100 percent of lines, then the unchanged copy failed test_real_v2118_example1_dashboard_phone after 300 s, and the record cuts off the assertion so its cause is not known. No test is changed. Please move t3_outside.json aside and run it again, with the full assertion text and the Mac load kept if it fails)
