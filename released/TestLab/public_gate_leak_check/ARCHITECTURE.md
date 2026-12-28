# ARCHITECTURE: public_gate_leak_check V0.1 (BUILDER9, 10 Dec 2026; status: built, B8 register)

## 1. Identity
| field | value |
|---|---|
| tool | public_gate_leak_check (testlab/tools/public_gate_leak_check), V0.1 first edition, test lab, owner seat BUILDER9 |
| asked by | Scribe, ASK.md Requester, 2026-12-10; reviewers: tester T1-T3 and the judge |
| related | reads screens_gate.py and find_owner.py as text (ast); asks the gate by GET; runs the receipt tool as its own command |

## 2. Purpose and scope
2.1 Question: through the gate at 127.0.0.1:8763, is every allowed page and data route served, is the chat door closed, and does no answer hold a machine path, owner name, email, message id or key (ASK.md Job).
2.2 Not: change a gate rule or stop the tunnel; test through Cloudflare or the internet; judge page content; pass 8762 (SCOPE.md).
2.3 Users: Scribe after each UI2 release, each gate change and hourly (reads last line, exit code, leak_report.tsv, receipt); the tester with a planted upstream behind a gate copy.
2.4 Done: live gate PASS; Example 2 copy FAIL with every PATH leak; 8762 refused; within 150 requests and under 60 s (ASK.md Accepted when).

## 3. Requirements
| id | the tool must (tests: the tester's, T2) |
|---|---|
| F1 | refuse a host other than 127.0.0.1 or localhost, the gate code upstream port, and a /dashboard/ answer whose Server header is not screens; exit 2, no report |
| F2 | read ALLOWED_PAGES, ALLOWED_API, NEVER_STATIC and the --upstream default from the gate code with ast, never import it |
| F3 | read the NAME and MSG patterns from find_owner.py re.compile string arguments with ast |
| F4 | ask /PAGE/ per page, /api/NAME bare per data route, each /static/ file the pages name (src or href, query kept), and /chatrun, /api/chat/x, /static/chat.js |
| F5 | never a request past max_req; check 1 before the first request (pages, the /dashboard/ probe reused as its page, + api + 3 chat): over max_req refused with the count, exit 2, nothing sent; check 2 after the page answers, before any other request (check 1 + distinct statics the pages name, NEVER_STATIC files left out): over max_req refused with the count, exit 2, no further request, no report, no receipt (ruling 2, decisions.toml) |
| F6 | find the eight kinds as ASK.md Output defines them; a chat route not 404, no answer (status 0) included, is CHAT_OPEN (decisions.toml) |
| F7 | where = 80 characters around the first match of a kind per route, the match replaced by its kind in brackets |
| F8 | write OUT_DIR/leak_report.tsv once; last line PASS or FAIL; exit 0 or 1 |
| F9 | no receipt in this edition: the code holds no receipt call (the B4 imports have no subprocess); the run's proof is leak_report.tsv, the last line and the exit code (section 19) |
| F10 | GET only, one at a time, 30 s timeout, no retries |
Non-functional: N1 under 60 s, limit 300 s (ASK.md Speed budget); N2 one answer held at a time (up to about 8 MB); N3 disk: the report and receipt; N4 one core; N5 same answers give a byte-identical report; N6 N/A: not a service; N7 no row holds a matched value.
Constraints: testlab/.venv Python, standard library only. Laws: rules R3 R6 R7 R9 R15 R16, lesson L-268, standing rules (never 8762, no owner name or message id in code).

## 4. Context
screens_gate.py and find_owner.py (ast, in) -> tool -> GET gate 127.0.0.1:8763 -> UI2 8762. Out: OUT_DIR/leak_report.tsv and the last stdout line. Owner seats: gate and code SCRIBE.

## 5. Data
5.1 Inputs: --gate (http URL, host 127.0.0.1 or localhost, not the upstream port); --max-req (int, default 150, above 0); --gate-code (the four names found, else refused); --owner-scan (NAME and MSG found, else refused); --out (folder, leak_report.tsv not already there).
5.2 Outputs: leak_report.tsv (route, status, finding, where; tab separated, header row); last stdout line PASS: n routes, 0 findings or FAIL: k findings on m routes; no receipt (F9, section 19).
5.3 Time: no data clock (answers.toml real_days no); the code reads no clock.
5.4 Empty and refused: no answer -> status 0, NOT_SERVED for an allowed route, CHAT_OPEN for a chat route (status 0 is not 404, ask Steps 1c), never a retry; no findings -> header-only report and PASS line; refused before the first request -> reason on stderr, exit 2, no report, no receipt; refused at check 2 (after the pages) -> "N routes with M static files, over max_req K" on stderr, exit 2, no further request, no report, no receipt (ruling 2).

## 6. Design
6.1 Layers (calls go down only): L1 settings N/A (all arguments, R7); constants KINDS, SCANNED, CHAT, GATE_SERVER, PROBE, HOSTS, TIMEOUT_S, SIDE, MSG_MIN, LIST_NAMES, HEADER, the compiled PATH_RE, EMAIL_RE, KEY_RE, STATIC_RE and OPENER; L2 readers read_gate_lists, read_owner_patterns, fetch; L3 compute gate_refusal, is_gate, static_files, mask_where, first_msg, scan_answer, findings (no I/O); L4 writer write_report; L5 entry parse_args, run, main; class Refused (exit 2, no report).
6.2 Flow, src/public_gate_leak_check.py (the only file of src/): main -> parse_args -> run -> read_gate_lists and read_owner_patterns -> gate_refusal -> check 1 against max_req -> fetch /dashboard/ and is_gate (Server header; the answer kept as the /dashboard/ page) -> the other pages -> static_files (NEVER_STATIC left out) and check 2 against max_req -> statics, api, chat -> findings (scan_answer, first_msg, mask_where) -> write_report -> last line, exit. Every request counted; the total never passes max_req.
6.3 Quantities: finding kinds (scan_answer, findings), where (mask_where, 80 characters), route counts (run); each sourced in decisions.toml.
6.4 One process, one request at a time, 30 s timeout; no child process; no threads.
6.5 Exit codes: 2 refused (address, upstream port, not a gate, over max_req at check 1 or check 2, a code file unreadable); 3 the report cannot be written; 1 findings; 0 no findings.
6.6 Patterns compiled once; each route asked once; one body held at a time; no cache.
6.7 Fixed request order (the /dashboard/ probe, the other pages, then statics, api, chat, each in list order; ruling 2); kinds in ASK.md Output order; one row per kind per route.
6.8 A new page or route is added in the gate code only; the lists are read each run.

## 7. Interfaces
7.1 The card's one command, word for word: testlab/.venv/bin/python -B testlab/tools/public_gate_leak_check/src/public_gate_leak_check.py --gate GATE_URL --max-req N --gate-code GATE_CODE.py --owner-scan FIND_OWNER.py --out OUT_DIR (ask: Steps inside the tool, step 1. Defaults: --max-req 150, --gate-code ${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/screens/screens_gate.py, --owner-scan ${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/find_owner.py, both read with ast as text, never imported or run (ask: Reuses). The receipt tool testlab/tools/receipt is run as its own command through subprocess, never imported, research row lab_tools)
7.2 Others read leak_report.tsv and the receipt. 7.3 TOOL.json N/A: the lab card holds the command.

## 8. Implementation
Python in testlab/.venv, standard library only; B4 imports argparse, ast, csv, pathlib, re, sys, urllib.error, urllib.parse, urllib.request, each used by the code and no other. No machine path, owner name, email or message id in code; ruff and pyright clean. Shared base N/A: empty, nothing copied.

## 9. Where everything is placed
Home: ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml, src/public_gate_leak_check.py, tests/. Outside: OUT_DIR from --out only. No caches.

## 10. Settings
N/A: no settings file, all arguments (R7).

## 11. Running it on the Mac
N/A: run directly by Scribe or the lab's hourly checks, not a runner job.

## 12. Tests
Tester's at T2: planted code files, a planted upstream on port 0 with one of each finding behind a gate copy on a free port. Proof of meaning: ASK.md Examples 1-3. Guards: B7 level 1, mutants at T3. Change gate N/A: first edition. Speed: under 60 s within 150 requests.

## 13. Release and install
N/A: test lab tool; B8 registers it.

## 14. Operations
Watch the last line, exit code and leak_report.tsv. Gate down: refused at the /dashboard/ probe (exit 2). Slow route: 30 s then status 0. Report cannot be written: exit 3. Runbook: 7.1 with --gate http://127.0.0.1:8763 and a new --out folder.

## 15. Safety
GET only, no key sent, never POST (the chat door can start agents). Never 8762. Writes only in OUT_DIR. Never writes a matched value.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions (each in decisions.toml with its ask line)
D1 routes asked (ask: Data it reads); D2 refused addresses (ask: Example 3); D3 the eight kinds (ask: Output); D4 where (ask: Output); D5 pass line and receipt counts (ask: Output); D6 the request limit: check 1 before the first request, check 2 after the page answers, no report on either refusal (ruling: testlab/rulings/public_gate_leak_check_2.md); D6a the /dashboard/ probe reused as its page, D6b a NEVER_STATIC file not counted or asked as an allowed route, D6c the order probe, pages, statics, api, chat (ask: Lab owner ruling 2 lines); D7 GET only, one at a time, 30 s, no retries (ask: Meanings decided, Steps 1b); D8 chat route with no answer is CHAT_OPEN (ask: Steps 1c); D9 gate told from UI2 by Server header (ask: Meanings decided).

## 18. Words used
gate: the proxy at --gate, Server header screens. upstream: UI2, the gate code --upstream default (8762). route: one address asked. finding: one kind on one route. chat routes: /chatrun, /api/chat/x, /static/chat.js.

## 19. Risks, open questions, what to revisit
- The request limit: ruled: ruling 1, then ruling 2 (testlab/rulings/public_gate_leak_check_2.md, in ASK.md), which replaces it where they differ: the probe is reused as the /dashboard/ page, a refusal at check 2 writes no report and no receipt, statics come before api and chat (D6, D6a, D6c).
- A NEVER_STATIC file the pages name is not counted or asked as an allowed route: ruled by ruling 2 (D6b). A static file named by several pages is asked once (ruling 1: distinct static files).
- No receipt is written: subprocess, hashlib, time and datetime are not in the B4 list, and the code has no receipt call, though answers.toml receipt_fields names one. To revisit in the next edition (B4 list with subprocess, then a run_receipt writer).

## 20. Release checklist
N/A: not released; the keeper's steps stand in for it.
