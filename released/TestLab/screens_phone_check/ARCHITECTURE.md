# ARCHITECTURE: screens_phone_check V0.1 (builder8, 2026-12-10; status: DRAFT)

Sources: ASK.md (the request and the lab owner's design), lab owner rulings 1-21 (testlab/rulings/screens_phone_check_1..21.md),
answers.toml and decisions.toml in this home.

## 1. Identity
| field | value |
|---|---|
| tool | screens_phone_check (test lab, testlab/tools/screens_phone_check) |
| version | V0.1, first edition |
| area | UI (checks UI2 screens) |
| owner seat | builder8 (build), tester8 (tests), lab owner TESTLAB (design) |
| reviewers | the keeper's independent reviewer at each step, the tester at T3 |
| status | DRAFT |
| asked by | Scribe, owner of the screens (UI2), 2026-12-10 (ASK.md, Requester) |
| related | reads a running UI2 server; read by Scribe's UI2 release job before the live switch |

## 2. Purpose and scope
### 2.1 The question it answers
Does every UI2 tab show correctly on a phone and on a computer; if not, which fault, on which tab, size and element (ASK.md, Job).
### 2.2 What it does NOT do
Changes no page or style; judges no colour or taste; never tests the data behind a page (UI2 smoke and unit tests do); never
checks a public address (SCOPE.md).
### 2.3 Users and how they use it
| user | how | what they read |
|---|---|---|
| Scribe | its UI2 release job, before the live switch | exit code, last stdout line, faults.tsv with grep, screenshots |
### 2.4 Done means
V2.118 test copy: PASS on all nine tabs at 1600x1000; at 375x812 only real faults, none on Dashboard, Live, Day, Trading, Live
Metrics; V2.115 /live/ at 375x812 has a TEXT_TOO_SMALL row on a chart label, value 4.5 to 6.0 px (ruling 2); under 2 minutes for nine
tabs and two sizes (ASK.md, Accepted when).

## 3. Requirements
### 3.1 Functional
| id | the tool must | test |
|---|---|---|
| F1 | refuse a base whose host is not 127.0.0.1 or localhost: exit 2, REFUSED line, nothing written | tester's refusal test |
| F2 | refuse an --out that holds files | tester's out test |
| F3 | find WIDER_THAN_SCREEN, TEXT_TOO_SMALL, TABLE_NO_SLIDE, OVERLAP, JS_ERROR, EMPTY as defined in decisions.toml | one planted page per kind |
| F4 | write faults.tsv (tab, size, fault, element, value), one screenshot per tab and size, last line PASS or FAIL, exit 0 or 1 | planted pages, real runs |
| F5 | Examples 1 and 2 on UI2 V2.118 and V2.115 | test_real_* |
### 3.2 Non-functional
| id | need | target | measured by |
|---|---|---|---|
| N1 | speed | full run under 120 s, limit 300 s | tester's timed real run |
| N2 | memory peak | one Chromium, nine targets; not measured yet | section 19 |
| N3 | disk written per run | faults.tsv (KB) plus 18 PNGs | the run folder |
| N4 | cores | one Node process plus Chromium | design |
| N5 | same output every time | faults.tsv rows sorted by tab, size, fault, element, value | re-run on planted pages |
| N6 | availability | N/A: not a service | - |
| N7 | local only | no request leaves 127.0.0.1 or localhost | F1 |
### 3.3 Constraints
Node 26 at /opt/homebrew/bin/node with built-ins only; Chromium headless shell build 1255 in the Playwright cache; nothing installed or
downloaded (ruling 4).
### 3.4 Owner laws that apply
Rules R3 R6 R7 R9 R15 R16 and lesson L-268: it reports, it changes no page (ASK.md, Rules that apply). No market data is read.

## 4. Context
```
 UI2 server (127.0.0.1:PORT)  --pages-->  [ screens_phone_check + headless Chromium ]  -->  OUT_DIR  -->  Scribe release job
```
| neighbour | direction | what passes | contract | owner seat |
|---|---|---|---|---|
| UI2 server | in | the nine pages as drawn | HTTP on a local port | Scribe |
| Chromium 1255 | in/out | DevTools protocol over WebSocket | Target, Page, Runtime, Emulation, Network, Browser | lab (cached build) |
| release job | out | exit code, last line, faults.tsv | answers.toml | Scribe |

## 5. Data
### 5.1 Inputs
| input | setting key | path | format | size | checked how before start | rebuild if missing |
|---|---|---|---|---|---|---|
| UI2 server | --base | http://127.0.0.1:PORT | HTTP | - | host check (F1) | start UI2 with ui2.sh run |
| sizes, tabs, wait | --sizes --tabs --wait-s | arguments | text, float | - | parsed, bad form refused | - |
### 5.2 Outputs
| output | where | format | fields | who reads it |
|---|---|---|---|---|
| faults.tsv | OUT_DIR | tsv, the named exception of the ask (decisions: output format) | tab, size, fault, element, value | release job |
| screenshots | OUT_DIR/TAB_WxH.png | PNG | - | Scribe |
| PASS or FAIL line | stdout, last line | text | counts | release job |
### 5.3 Time
N/A: no time series; the only clock is wait_s after each page's load event, and the 300 s run limit.
### 5.4 Empty values and refusals
| case | written | never |
|---|---|---|
| no fault | faults.tsv with header only, PASS line, exit 0 | a missing file |
| non-local base | REFUSED line, exit 2, nothing in OUT_DIR | a browser start |
| browser or page cannot load | error line, exit 3, no PASS | a PASS |

## 6. Design
### 6.1 Layers
| layer | holds | input | output | contract |
|---|---|---|---|---|
| L1 arguments | parse and refuse | argv | base, sizes, tabs, wait_s, out | refuses before Chromium |
| L2 browser | start Chromium, CDP over WebSocket | L1 | targets per tab and size | one Chromium, temp profile removed |
| L3 measure | one script per page via Runtime.evaluate | page | fault rows as JSON | one definition per fault kind |
| L4 writer | faults.tsv, PNGs | L3 rows | files once at the end | sorted rows |
| L5 entry | main, exit codes | L1-L4 | 0, 1, 2, 3 | last line PASS or FAIL |
### 6.2 Components
```
src/screens_phone_check.mjs : args -> chromium (spawn, ws) -> per size: open all tabs, emulate, navigate, wait, measure, screenshot -> write
```
### 6.3 The quantity register
| quantity | defined in | unit | inputs |
|---|---|---|---|
| WIDER_THAN_SCREEN | measure script | px | scrollWidth, innerWidth |
| TEXT_TOO_SMALL | measure script | px | font size times drawn scale |
| TABLE_NO_SLIDE | measure script | px | table scrollWidth, parent clientWidth, ancestors overflow-x |
| OVERLAP | measure script | percent of smaller box | SVG text boxes, same nearest svg; one label drawn twice in one place (same text, share 95 % or more) is one label (ruling 20) |
| JS_ERROR | CDP events | text | Runtime.exceptionThrown, console errors |
| EMPTY | measure script | count | #main element children, after wait_s and then up to 20 s, or up to 60 s while a data request is open (ruling 13) |

A box is visible only when some of it also shows inside every ancestor that clips its content (ruling 13).
### 6.4 Processes, threads and limits
One Node process; one Chromium child (spawned, killed at the end or on error); browser start limited to 30 s, one page load to 90 s
(one retry after 1 s when the server refuses or resets the connection), the whole run to 300 s. The environment value
SCREENS_PHONE_CHECK_LIMIT_S can only shorten the 300 s (the tests use it). Every way out stops the run's own Chromium and removes
its temp profile (ruling 19): checkAll's finally on a normal end or an error; Node's "exit" event on the run limit (exit 3); a
handler on SIGINT, SIGTERM and SIGHUP, which then ends the tool by that same signal. A refusal comes before Chromium starts. A
SIGKILL cannot be caught (section 19); a later run stops nothing that is not its own.
### 6.5 Errors, refusals and exit codes
| situation | what the tool does | exit |
|---|---|---|
| non-local base | REFUSED line, nothing written | 2 |
| --out holds files or bad argument | refusal line, nothing written | 2 |
| browser start, page load or time limit fails | error line, no PASS | 3 |
| SIGINT, SIGTERM or SIGHUP | stops its Chromium, removes its temp profile, no PASS | ended by that signal |
| faults found | FAIL line | 1 |
| no fault | PASS line | 0 |
### 6.6 Speed and memory design
All tabs of one size open at once (one target each), sizes one after another; one Chromium for the run; no cache.
### 6.7 Same output every time
Rows sorted; no wall clock in faults.tsv. Page data can change between runs, so only planted pages are byte-identical.
### 6.8 Extension
A new fault kind is one more check in the measure script and one planted page.

## 7. Interfaces
### 7.1 The one command
| subcommand | does | arguments | writes | exit codes |
|---|---|---|---|---|
| (none) | check every tab at every size | --base, --out, optional --sizes, --wait-s, --tabs | OUT_DIR | 0 / 1 / 2 / 3 |

The card's command, word for word:

node testlab/tools/screens_phone_check/src/screens_phone_check.mjs --base BASE --out OUT_DIR, with --sizes WxH,WxH (default 375x812,1600x1000), --wait-s SECONDS (default 8) and --tabs LIST (default /project/ /dashboard/ /live/ /day/ /news/ /trading/ /calendar/ /livemetrics/ /crew/) as options. Run by Node 26 (/opt/homebrew/bin/node) with its built-ins only, driving the headless Chromium build 1255 already in the Playwright cache over the DevTools protocol, nothing installed or downloaded (ask: Design, Steps inside the tool 1 and 1e, Reuses; lab owner ruling 4). Exit 0 on PASS, 1 on FAIL, 2 on a refused base (lab owner ruling 2)
### 7.2 Files other tools read
faults.tsv: header tab, size, fault, element, value (answers.toml output_row).
### 7.3 TOOL.json
N/A: a test-lab tool; its contract is answers.toml.

## 8. Implementation
### 8.1 Language, runtime and packages
| item | version | pinned where | licence |
|---|---|---|---|
| Node | 26, /opt/homebrew/bin/node | ASK.md Reuses | MIT |
| Chromium headless shell | build 1255, Playwright cache | ASK.md Reuses | BSD |
| packages | none (ruling 4) | - | - |
### 8.2 Code rules
No machine path in code beyond the Chromium default (under the home folder), which the environment value SCREENS_PHONE_CHECK_CHROME
can replace; small named functions. SCREENS_PHONE_CHECK_LIMIT_S shortens the run limit (6.4).
### 8.3 Shared code and copies
N/A: no shared code; the shared base holds no function (B3 row shared_base).

## 9. Where everything is placed
### 9.1 The home
```
testlab/tools/screens_phone_check/
  ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml
  src/screens_phone_check.mjs
  tests/   (the tester's)
```
### 9.2 Outside the home
| what | where |
|---|---|
| run output | OUT_DIR given by --out |
| Chromium profile | a temp folder, removed at the end |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| --base | UI2 address, local only | http://127.0.0.1:8799 | yes |
| --out | empty output folder | /tmp/spc_run | yes |
| --sizes | screen sizes in CSS px | 375x812,1600x1000 | no |
| --wait-s | seconds after load | 8 | no |
| --tabs | page paths | /live/ | no |

## 11. Running it on the Mac
### 11.1 Runner job
Scribe's UI2 release job runs the one command against the test copy on 8799.
### 11.2 Live services
N/A: not a service.

## 12. Tests
### 12.1 Unit tests per layer
Written by the tester (T2), not seen by the builder before B7.
### 12.2 Proof of meaning
One planted static page per fault kind, served by python3 -m http.server on a free port, the fault known by construction; Examples 1
and 2 on UI2 V2.118 and V2.115 (ASK.md, Generic).
### 12.3 Guards
| guard | proves | how |
|---|---|---|
| local only | no public request | refusal test |
| mutants | the tests catch planted faults | keeper's mutant run |
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
Full real run timed against 120 s (N1).

## 13. Release and install
N/A here: the test lab's keeper registers the tool at B8; release is the lab owner's.

## 14. Operations
### 14.1 Watching it
Exit code and last line in the release job.
### 14.2 Failure modes
| failure | how it is seen | what happens | what to do |
|---|---|---|---|
| UI2 not running | page load fails | exit 3 | start UI2 |
| Chromium missing | spawn fails | exit 3 | restore the Playwright cache |
| run too slow | 300 s limit | error line, exit 3; its Chromium is stopped and its temp profile removed | lower wait_s or tabs, or run when the Mac is less busy |
### 14.3 Runbook
node testlab/tools/screens_phone_check/src/screens_phone_check.mjs --base http://127.0.0.1:8799 --out OUT_DIR

## 15. Safety
Reads pages only; writes only OUT_DIR and a temp profile it removes; never touches a public address or UI2 files.

## 16. Documents of the tool
| file | holds |
|---|---|
| ASK.md | request and design |
| SCOPE.md | what it is and is not |
| ARCHITECTURE.md | this file |
| answers.toml, decisions.toml | contract and decisions with sources |

## 17. Decisions
| id | decision | why | source |
|---|---|---|---|
| D1 | Node 26 built-ins plus cached Chromium over CDP | Playwright package not installed | rulings 4, 5 |
| D2 | faults.tsv, not parquet | the request names it, read with grep | ASK.md Meanings decided, output format |
| D3 | exit 2 and REFUSED words for a non-local base | the requester's example | ruling 2 |
| D4 | thresholds of each fault kind | the request's Output | decisions.toml |
| D5 | exit 3 for browser or load failure | none sourced | section 19 |
| D6 | EMPTY waits 20 s more, or 60 s while data requests are open; clipped text is not visible | a page waiting for data is not empty; unseen text is no fault | ruling 13 |
| D7 | every way out stops the run's own Chromium and removes its temp profile | browsers were left running for hours | ruling 19 |
| D8 | same text, 95 % or more shared, counts as one label | nobody can see that fault on a screenshot | ruling 20 |

## 18. Words used
| word | means |
|---|---|
| tab | one UI2 page path, such as /live/ |
| size | width x height in CSS px |
| fault | one row of faults.tsv |
| local | host 127.0.0.1 or localhost |

## 19. Risks, open questions, what to revisit
| item | kind | when it is decided | who |
|---|---|---|---|
| exit 3 for a browser, load or time-limit failure (the ask names only 0, 1, 2) | question | B7 | judge or lab owner |
| faults.tsv is text while the lab rule says parquet out | question | settled by the design's output format row | lab owner |
| memory peak with nine targets open | revisit | B7 run | builder8 |
| row order of faults.tsv (sorted) | question | B7 | judge |
| a SIGKILL of the tool leaves its Chromium and temp profile behind; it cannot be caught (ruling 19) | risk | accepted | lab owner |
| --sizes with no size in it ("" or ",") is not refused: the run checks nothing and says PASS, exit 0 | fault | before the release job passes its own --sizes | lab owner |
| a small label inside a larger one with the same text gives no OVERLAP row (ruling 20) | risk | accepted | lab owner |
| decisions.toml still has the EMPTY and visible-text rows from before rulings 13 and 20 | note | next time B5 is open | builder8 |
| V2.118 itself shows "U2C is not defined" on /day/ now and then (ruling 14) | note | the screens' own fix | Scribe |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason
- [ ] Every requirement has a passing test
- [ ] Mutants caught
- [ ] Examples 1 and 2 on real UI2 editions pass
- [ ] Full run under 120 s
