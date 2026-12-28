# Request: public_gate_leak_check

## Requester
Scribe (owner of the screens and the public gate), 2026-12-10 UTC.

## Job
Check, through the public read-only gate, that every allowed page and data answer is served, and that nothing private leaks:
- no machine path, owner name, email, message id or key in any answer;
- the chat door is closed.

## Not its job
- It changes no gate rule. It only reports.
- It does not test through Cloudflare or the internet. It calls the gate on this Mac at 127.0.0.1:8763.
- It does not judge the page content.

## Who uses it and for which decision
- Scribe runs it after every UI2 release and every gate change, and hourly in the lab's checks.
- A leak or an open chat door means the tunnel is stopped (launchctl bootout com.volat.screens_tunnel) until it is fixed.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| the gate http://127.0.0.1:8763 (code ${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/screens/screens_gate.py) | the answers of the pages in ALLOWED_PAGES, the data routes in ALLOWED_API, and the /static/ files the pages name | - | - | any |
| the gate's lists ALLOWED_PAGES and ALLOWED_API, read from the gate's code file | - | - | - | - |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| gate | text | - | the gate's address | http://127.0.0.1:8763 |
| max_req | int64 | count | the most requests sent (the gate allows 240 a minute per visitor) | 150 |

## Output
One row per finding in leak_report.tsv, plus a PASS or FAIL line.
| column | type | unit | meaning |
|---|---|---|---|
| route | text | - | the address asked |
| status | int64 | - | the HTTP status |
| finding | text | - | NOT_SERVED: an allowed route not 200; PATH: /Users/, /Volumes/, /private/ or a home folder in the body; NAME: the owner's name or login in any case, matched with the same list as SCRIBE/github/find_owner.py; EMAIL: an email address; MSG_ID: cmsg_ followed by 20 or more letters and digits; KEY: sk-, ghp_, AKIA or a PRIVATE KEY block; CHAT_OPEN: /chatrun, /api/chat/ or /static/chat.js answered with anything but 404; NO_STORE_MISSING: a page without Cache-Control no-store |
| where | text | - | the first 80 characters around the match, with the match itself masked |

## Examples

### Example 1: normal (passes)
- Input: the gate as running on 10 Dec (UI2 V2.118 behind it); gate http://127.0.0.1:8763.
- Expected: PASS. /dashboard/ is 200 with Cache-Control no-store; /chatrun, /api/chat/x and /static/chat.js are 404.
- Worked by: the checks of 9 Dec when the gate went public. The chat routes were refused, and pages were cleaned of paths and names.

### Example 2: edge (a leak planted in a copy)
- Input: a copy of the gate with clean() switched off, on port 8764, in front of the same UI2.
- Expected: FAIL with PATH findings, because UI2's data answers carry ${HOME_DIR}/... read_from paths.
- Worked by: the gate's reason to exist (memory screens-public-kurokolab: UI2 answers carry home paths and names).

### Example 3: must refuse
- Input: gate http://127.0.0.1:8762 (UI2 itself, not the gate).
- Expected: refused. 8762 is not a gate: the tunnel must never point there, and this check must never pass it.
- Worked by: the standing rule never to point the public tunnel at 8762.

## Accepted when
On the live gate, Scribe's run passes, and the planted copy of Example 2 fails with every path leak listed. It must stay within 150 requests and run in under 1 minute.

# Design: public_gate_leak_check
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md. 10 Dec 2026.

## Request
REQUEST.md of Scribe (owner of the screens and the public gate), 2026-12-10 (testlab/requests/public_gate_leak_check/REQUEST.md).

## Closest existing tool
${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/find_owner.py: it scans files for the owner's name, message ids and home paths
before a GitHub copy; it never asks a server. The 9 Dec gate checks were done by hand. No tool asks the gate for every allowed
route and scans the answers.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the gate's code | ${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/screens/screens_gate.py | ALLOWED_PAGES, ALLOWED_API, NEVER_STATIC and the --upstream default, read with ast (literal values only; the file is never imported or run) |
| the owner scan's patterns | ${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/find_owner.py | the NAME and MSG patterns, read with ast from their re.compile(...) string arguments, so the tool's own code holds no name |
| the live gate | http://127.0.0.1:8763 | Example 1 (GET only) |

## Steps inside the tool
1. `public_gate_leak_check.py --gate http://127.0.0.1:8763 [--max-req 150] [--gate-code P] [--owner-scan Q] [--out O]`:
   a. refuse a host other than 127.0.0.1 or localhost; refuse the gate code's --upstream port (8762) by number; then ask
      <gate>/dashboard/ once and refuse unless its Server header is the gate's ("screens"; UI2 answers BaseHTTP): "not a gate".
   b. routes: /<page>/ for each ALLOWED_PAGES, /api/<name> for each ALLOWED_API (bare, as the gate passes them), every
      /static/<file> the page answers name (src or href, query kept), and the chat routes /chatrun, /api/chat/x, /static/chat.js.
      Over --max-req routes: refused before the first request, with the count. GET only, one at a time, 30 s each, no retries.
   c. for each answer: NOT_SERVED (an allowed route not 200); CHAT_OPEN (a chat route not 404); NO_STORE_MISSING (a page without
      no-store in Cache-Control); then the body (decoded as UTF-8 with replacement) is scanned: PATH (/Users/, /Volumes/,
      /private/, ~/ ), NAME (find_owner.py's NAME pattern), EMAIL (word@word.tld), MSG_ID (cmsg_ then 20 or more letters and
      digits), KEY (sk-, ghp_, AKIA followed by 16 capitals or digits, "PRIVATE KEY-----"). where = 80 characters around the first
      match of each kind per route, the match itself replaced by its kind in brackets.
   d. write O/leak_report.tsv (route, status, finding, where) once; last line `PASS: <n> routes, 0 findings` (exit 0) or
      `FAIL: <k> findings on <m> routes` (exit 1). No finding text ever holds the matched value.

## Generic
- Can vary: any gate address on this Mac, any gate code file whose lists change, any max_req.
- Proven by: a planted upstream (python http.server in a temp folder serving planted pages and api answers with one of each
  finding) behind a copy of the gate on a free port, and Example 2's copy with clean() switched off.

## Never recompute
- The allowed lists: read from the gate's code each run, never copied into the tool.

## Rules that apply
R3 R6 R7 R9 R15 R16; standing rules: the public tunnel never points at 8762, and no owner name, quote or message id in code.
Lessons L-268 (it reports; it changes no gate rule and never stops the tunnel itself).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: each route once (10 pages, 15 data routes, the static files, 3 chat routes: about 50 requests; the data answers are up to
  8 MB each, about 40 MB in all).
- Kept and reused: none: the gate keeps each answer 30 s itself.
- Shared work computed once: the patterns compiled once.
- Writes: leak_report.tsv (a short list) once at the end.
- One unit (one 8 MB answer): about 1 s through the gate. Full run: under 1 minute, within 150 requests. Limit: 300 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| which data routes | /api/<name> bare for each ALLOWED_API (each answers 200 through the gate today: dashboard 2.3 MB, day 7.9 MB, live 7.1 MB, news 0.5 MB, checked 10 Dec) | lab owner probe |
| is it a gate | Server header "screens" on /dashboard/, and never the gate code's upstream port | lab owner probe: the gate sends Server: screens, UI2 sends BaseHTTP |
| name and message id patterns | read from find_owner.py; MSG_ID length 20 or more as the request says | request, Output |
| how a finding is shown | kind and context only; the matched text masked | request, Output (where) |
| requests | GET only; no POST, no key ever sent | lab owner (the chat door can start agents) |


## Lab owner ruling 1 (2026-12-10T15:46:03Z; testlab/rulings/public_gate_leak_check_1.md)
# Ruling on public_gate_leak_check: the request count with the static files (lab owner)

## Question
B6: the reviewer's 2 items. Item 2 is a gap in the ask itself: Steps 1b counts the static files the pages name among the routes
and says over --max-req refused before the first request, but those files are known only from the page answers. So no count
before the first request can include them. Needed from the lab owner TESTLAB or the judge: what that count does with the static
files, e.g. count only the known routes, or refuse after the pages are read.

## Ruling
Two counts, and the tool never sends more than --max-req requests in all (the header check of step 1a counts as one).
1. Before the first request: the known routes (1 for the header check + the pages + the api routes + the 3 chat routes). Over
   --max-req: refused before the first request, with the count, exit 2 (as the ask says).
2. After every page answer is read: the known routes plus the distinct /static/ files the pages name (query kept, chat.js not
   counted twice). Over --max-req: refused at that point, exit 2, with "REFUSED: <n> routes with the static files the pages name,
   over --max-req <m>; <k> requests sent" and no static file is asked; the page findings already made are still written to --out.
The order of requests is the header check, the pages, then the api routes, the chat routes and the static files. Item 1 (a chat
route not 404 is CHAT_OPEN, status 0 included) stands as the builder fixed it. Source for decisions.toml: this ruling.

(This ruling answers the block: B6: B6 public_gate_leak_check: the reviewer's 2 items. Item 1, a chat route with no answer, is fixed from ASK.md Steps 1c (a chat route not 404 is CHAT_OPEN, status 0 included), decision added. Item 2 is a gap in the ask itself: Steps 1b counts the static files the pages name among the routes and says over --max-req refused before the first request, but those files are known only from the page answers. So no count before the first request can include them. ARCHITECTURE.md now has one count only, before the first request (D6, section 19). Needed from the lab owner TESTLAB or the judge: what tha)


## Lab owner ruling 2 (2026-12-10T15:47:21Z; testlab/rulings/public_gate_leak_check_2.md)
By the night lab owner (labowner), 10 Dec 2026 15:46Z UTC. Source: the owner 8 Dec 2026 06:50Z: the lab owner defines, the abilities implement. The DESIGN part of
ASK.md (Steps 1b) is the lab owner's own text, and this ruling corrects it.

Newest ruling of this tool read: none (this is ruling 1 of public_gate_leak_check). No seat draft on this tool.

## The question
B6 block (keeper message 20261210T154445Z_keeper_b523e8, reviewer item 2): DESIGN Steps 1b counts "every /static/<file> the page
answers name" among the routes and says "Over --max-req routes: refused before the first request, with the count". The static
files are known only after the pages are read, so no count before the first request can hold them. What does the request
limit do with the static files?

## Decision
Two checks. No request is ever sent past --max-req, and no run is ever partly checked:
1. Before the first request: count the routes already known: the pages (ALLOWED_PAGES; the /dashboard/ probe answer is
   reused as the /dashboard/ page, so it is not counted twice), the data routes (ALLOWED_API) and the 3 chat routes. Over
   max_req: refused with that count, exit 2, no request sent, no report.
2. After the page answers are read, before any static, data or chat request: count again with the distinct static files the
   pages name added (a NEVER_STATIC file is not counted as an allowed route, as section 19 says). Over max_req: refused with
   that count ("N routes with M static files, over max_req K"), exit 2, no further request, no report, no receipt.
   Requests already sent at that point are only the pages, which check 1 has already held under max_req.
The route order stays as 6.2/6.7 say (probe, pages, then statics, api, chat), so check 2 comes before any non-page request.

Source: the requester's own words. ASK.md Input: max_req is "the most requests sent"; Accepted when: "It must stay within
150 requests". The limit is a cap on requests sent, and both checks keep it. "Before the first request" was the lab owner's
DESIGN wording and is replaced by the two checks above. Standard method: admission control (check the whole planned work
against the quota before running it, and again as soon as the plan is complete), so a run is refused whole, never cut short.

Why the other readings are worse:
- Count only the known routes and never the statics: a run could send more than max_req, against the requester's "the most
  requests sent".
- Stop when the cap is reached and report what was asked: part of the answers would go unscanned while the run could still say
  PASS; the Job is "nothing private leaks" in every answer.
- Skip the statics: the request's Data table names "the /static/ files the pages name" as read.

## What to do
builder: in decisions.toml change the decision 'the request limit' to
  value = 'two checks, never a request past max_req (default 150): (1) before the first request, pages + data routes + 3 chat
  routes counted, the /dashboard/ probe reused as its page; over max_req refused with the count, exit 2, no request; (2) after
  the page answers, before any other request, the distinct static files the pages name added; over max_req refused with the
  count, exit 2, no further request, no report, no receipt'
  source = 'ruling: testlab/rulings/public_gate_leak_check_1.md'
(If the flow guard's message names another number, use that number.) In ARCHITECTURE.md bring F5, 5.4/6.5 (refusals), 6.2
(flow: the second count after the pages) and section 17 D6 to the same two checks, and close the OPEN line in section 19 with
"ruled: ruling 1". Then run testlab/k check at B6.
tester: nothing now. At T2, test both refusal points: one with too many known routes (no request sent), one where the planted
pages name enough static files to go over (only the page requests sent, no report).
No locked test is reopened by this ruling (the tool has not reached T2).
