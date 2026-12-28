# ARCHITECTURE: news_watch V0.1 (builder9, 2026-12-08; status: built, B8 register 2026-12-08T21:58Z)

Sources: ASK.md (ask, design, rulings 1-5), SCOPE.md, answers.toml (B5), decisions.toml (D1-D8), B3 rows. Open choices: section 19.

## 1. Identity
news_watch V0.1, testlab/tools/news_watch, DRAFT. Asked by through STRATEGY. Code builder9, tests tester, steps the keeper.

## 2. Purpose and scope
### 2.1 The question it answers
For one coin and one moment: the news known before it (published and known times), and whether a market-moving story drove the market then (yes / no / cannot tell), which way, how strong, known how many minutes ago (ASK.md Job).
### 2.2 What it does NOT do
No trade decision (STRATEGY); no collecting or re-classing (news_feed, news_class); no recompute of Z1.S01-S05, Z2.S02 (guard_v9g); no price or later news in a judgement; no day outside ALLOWED_CD or from 2026-06-01; never trades, posts or sends (ASK.md Not its job).
### 2.3 Users and how they use it
STRATEGY case procedure: history FLUSH_ID after step 1, reads SUMMARY, BEFORE, SCHEDULED. LIVE4 (after acceptance): live --coin C per pass.
### 2.4 Done means
ASK.md Accepted when: ETH_794, BTC_810 and 8 more cases agreed by the owner; BTC_810 expiry 08:00Z in SCHEDULED at 158 min, nothing known after 10:38 in BEFORE. Speed: one moment under 2 s, 10 under 30 s.

## 3. Requirements
### 3.1 Functional
| id | the tool must | tested by (the tester's tests, run at B7 and T3) |
|---|---|---|
| F1 | refuse before any read a day (guard edges) not in ALLOWED_CD or from 2026-06-01: exit 2, day on stderr, no output (D8) | Example 3 |
| F2 | BEFORE only when known_utc at or before the moment; AFTER otherwise, never in the summary (D3) | planted items |
| F3 | list known_utc in [moment - look_back_min*60, moment + 240*60] (D3) | look_back_min other than 240 |
| F4 | SCHEDULED: expiries and calendar events within +/- 4 h (D4) | Example 1, 158 min |
| F5 | labels by the V1 fixed rules (D5), background cap (D7) | planted items, Example 2 |
| F6 | SUMMARY news_driven (D6); Z words as guard_v9g gives them, never filled in | Examples 1, 2; separate guard read |
| F7 | build each archive day once from GDELT GKG, classed by news_class history code (D1, D2) | second run fetches nothing |
| F8 | real runs on EVENTCLOCK_MAG flushes | test_real_ tests |
### 3.2 Non-functional
Speed as 2.4, limit 300 s; one process, one core; same rows on a re-run; parquet out only (R15, R15b); memory not measured (section 19).
### 3.3 Constraints
testlab/.venv, B4 imports only (argparse, sys, json, io, zipfile, datetime, pathlib, importlib, urllib.request, pyarrow, .parquet, .compute, .csv). No subprocess, so no receipt from inside (answers.toml receipt_fields). Fetch needs gdeltproject.org (ruling 1 point 4).
### 3.4 Owner laws that apply
Read once, parquet only; real data; R1 R3 R6 R7 R9 R12 R13 R15 R15b R16.

## 4. Context
In: EVENTCLOCK_MAG.parquet (flush_id, coin, t0); guard_v9g by importlib (ALLOWED_CD, Z words); news_class code by importlib (expiry_events, calendar, history classify: cluster_id, n_sources); GDELT GKG 15-min files by urllib; live news_feed and news_class stores. Out: news_watch_COIN_MOMENT.parquet (STRATEGY), news_watch_live_COIN.parquet (LIVE4), archive day files (this tool).

## 5. Data
### 5.1 Inputs
As answers.toml input (1)-(5): flush list, guard, ARCHIVE_DIR/day=YYYYMMDD.parquet (item_id, batch_utc, published_utc, source, title, url, tone, coin, stream, kind, level, rule, cluster_id, n_sources), live stores (times us UTC), news_class code. A missing archive day is fetched; anything else missing: exit 3.
### 5.2 Outputs
answers.toml output_row: one row per item per block plus one SUMMARY row; history one file per moment, live one file rewritten per pass.
### 5.3 Time
int64 unix s UTC; us values integer-divided by 1000000; moment = minute END; day by guard edges (d0, d0+86400]; history known_utc = batch_utc, the GKG batch end (D2).
### 5.4 Empty values and refusals
Refused day: exit 2, no file. Fetch failure: exit 3, host named, never "no news". No guard value: null. No news_class class: null. Window part on a day not allowed: not read (ask Not its job); what that does to the summary is open (section 19).

## 6. Design
### 6.1 Layers
All in src/news_watch.py (the only file of src/). L1 parse; L2 loading and days: load_module, load_class_code, guard_day, utc_date, date_span, check_day; L3 readers: flush_lookup, gkg_rows, gkg_fetch_day, read_archive, z_words, scheduled, read_store, live_rows, live_calendar; L4 V1 rules: story_sources, judge, summarize, build; L5 write_out; L6 run_history, run_live, main (exit 0, 2, 3; exceptions Refused -> 2, Unreadable -> 3).
### 6.2 Components
history: main -> parse -> run_history -> flush_lookup (or --coin/--moment) -> load_module(guard) -> check_day (refusal) -> load_class_code -> read_archive (gkg_fetch_day for a missing day, gkg_rows per batch zip) -> z_words -> scheduled -> build (story_sources, judge, summarize) -> write_out news_watch_COIN_MOMENT.parquet.
live: main -> run_live -> live_rows (read_store on both stores) -> scheduled (+ live_calendar) -> build -> write_out news_watch_live_COIN.parquet; Z words are null in live (no guard table read).
### 6.3 The quantity register
| quantity | defined in | unit | inputs and source |
|---|---|---|---|
| known_utc | read_archive, live_rows | unix s | batch_utc (D2); live known_at_utc // 1000000 |
| minutes_before | build | min | (moment - known_utc) / 60 (ask Output) |
| story sources in 60 min | story_sources | count | design meaning 3: "a story in 3 or more sources within 60 min"; story = news_class cluster_id as stored (design Never recompute); as built: distinct sources of the story known in the 60 min up to the item's own known_utc (section 19) |
| moves_market, direction, strength | judge | words | D5, D7; direction from GDELT tone (<= -3 down, >= 3 up), no tone -> none |
| news_driven | summarize | word | D6 |
### 6.4 Processes, threads and limits
One process, no threads; the keeper's 300 s limit.
### 6.5 Errors, refusals and exit codes
2: refused day, nothing read or written. 3: flush_id not found, archive unreadable or unfetchable, guard or news_class code not importable; nothing written. 0: written.
### 6.6 Speed and memory design
Read once with columns and filters; archive kept per day; labels cached by item_id; one write per moment (design Speed budget).
### 6.7 Same output every time
No wall clock in history output; rows sorted by block, known_utc, item_id, then SCHEDULED, then the SUMMARY row last.
### 6.8 Extension
A V2 language-model judge replaces label_item only, after the owner's yes (design meaning 3).

## 7. Interfaces
### 7.1 The one command
The card's command (answers.toml command), word for word:

testlab/.venv/bin/python -B testlab/tools/news_watch/src/news_watch.py history FLUSH_ID --flush-list ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/EVENTCLOCK_MAG.parquet --guard ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py --archive ARCHIVE_DIR --class-code ${HOME_DIR}/volat_release/Live/news_class/current/code --look-back-min 240 --out OUT_DIR. The same file takes the other two forms of the ask's Input and Example 3: history --coin C --moment T (no flush list needed), and live --coin C --feed-root NEWS_ROOT --class-root CLASS_ROOT --guard ... --class-code ... --out OUT_DIR (moment = now cut to the last full minute). Every path is an argument, no coin, date or flush_id in the code (design: Generic, R7, R13). guard_v9g and news_class code are loaded with importlib from the given paths (design: Reuses, guard_v9g "imported as a module (it has no command line)"; B4 imports importlib). A history day file missing from ARCHIVE_DIR is fetched once from the free GDELT 2.0 GKG 15-minute files with urllib.request and stored as parquet, days already there are skipped (design: Meanings decided 1, Speed budget; ruling news_watch_1 point 1). Exit 0 with the output written; exit 2 on a refusal before any read (Example 3: stderr names the day and says it is not one of the allowed days, guard_v9g ALLOWED_CD); exit 3 when a needed input cannot be read or fetched (stderr names the file or host), with no output written

check, units, read, submit: N/A, the keeper runs tests.
### 7.2 Files other tools read
The output parquet (answers.toml output_row).
### 7.3 TOOL.json
N/A: the keeper registers lab tools at B8.

## 8. Implementation
### 8.1 Language, runtime and packages
Python in testlab/.venv; pyarrow 25.0.0 (B3 libraries row).
### 8.2 Code rules
docs/CODING.md; pyright and ruff clean at B7; run with -B.
### 8.3 Shared code and copies
None copied: guard_v9g and news_class code are loaded by importlib from their paths.

## 9. Where everything is placed
### 9.1 The home
testlab/tools/news_watch/: ASK.md SCOPE.md ARCHITECTURE.md answers.toml decisions.toml src/news_watch.py (the one code file) tests/.
### 9.2 Outside the home
Results in --out; archive in --archive, beside GDELT_CRYPTO_15MIN (design meaning 1).

## 10. Settings
mode; FLUSH_ID or --coin and --moment; --look-back-min (240); --flush-list, --guard, --archive, --class-code; --feed-root, --class-root (live); --out. All paths are arguments (R7, R13).

## 11. Running it on the Mac
### 11.1 Runner job
N/A: one command run by STRATEGY.
### 11.2 Live services
N/A in V0.1: installing is LIVE4's step after acceptance (design meaning 6).

## 12. Tests
### 12.1 Unit tests per layer
The tester's, from answers.toml (T2).
### 12.2 Proof of meaning
BTC_810 and ETH_794 as ASK.md Examples 1-2; Z words equal a separate guard read (ruling 1 point 2).
### 12.3 Guards
Look-ahead: planted items known after the moment land in AFTER (B3 proof row). No path or coin in src. pyright. Mutants at T3.
### 12.4 Change and refactor gate
N/A: first edition.
### 12.5 Performance
The keeper's real run and the tester's timing on BTC_810.

## 13. Release and install
N/A: the keeper's B8 and the owner's release.

## 14. Operations
### 14.1 Watching it
Exit code and the SUMMARY row.
### 14.2 Failure modes
GDELT unreachable: exit 3, builder blocks (ruling 1 point 4). Day refused: exit 2. Missing GKG batch: fewer items (section 19).
### 14.3 Runbook
The answers.toml command with FLUSH_ID.

## 15. Safety
Reads only; writes only --out and --archive; no price; no language model in V1; never trades, posts or sends.

## 16. Documents of the tool
ASK.md, SCOPE.md, ARCHITECTURE.md, answers.toml, decisions.toml.

## 17. Decisions
D1 archive = GDELT 2.0 GKG per allowed day (design meaning 1). D2 known_utc = batch end (meaning 2). D3 window and BEFORE/AFTER (design step 2, ask Input). D4 SCHEDULED +/- 4 h (ask Output). D5 fixed-rule labels in the design's words (meaning 3). D6 news_driven (meaning 4). D7 background cap (meaning 5). D8 refusal (step 1, Example 3). These meanings were written by the design (labowner's meaning table), not by the owner's message: the cmsg in decisions.toml is the request the design answers, cited because on a real-days tool the check takes only R or cmsg sources; from_ask names the design line each comes from. Anything the design does not word is in section 19, not here.

## 18. Words used
moment: alarm minute END, unix s. known time: when we could first know an item. story: a news_class cluster_id. archive: the GKG day parquets this tool builds.

## 19. Risks, open questions, what to revisit
| item | kind | who decides |
|---|---|---|
| SUMMARY deciding item when several qualify: as built, the one known nearest the moment, then item_id; no source names the sort | question | B7 judge |
| direction for live items: news_feed and news_class carry no tone; as built, none | question | B7 judge |
| stream, kind, level when news_class gives none: the design names fixed rules it does not write; null until decided | question | B7 judge |
| a look-back that reaches a day not in ALLOWED_CD: the part is not read; whether a summary of no then stays no or becomes cannot tell has no source | question | B7 judge or lab owner |
| D5 window: as built, distinct sources counted back 60 min from each item's known_utc | question | B7 judge |
| direction for archive items with no GDELT tone: as built, none | question | B7 judge |
| Z words: as built, guard_v9g open_table(coin, day, layer MAIN), rows with minute_t = moment and row_t at or before it; several texts joined with a spaced bar; null in live mode | settled at B7 (code) | builder |
| GKG bytes that are not UTF-8 become U+FFFD; a bad zip or CSV is exit 3 | settled | ruling news_watch_4 |
| GDELT reachable from the B7 run | risk | owner (set-up) |
| missing GKG batches (B3 outside row) | risk | builder, B7 |
| memory peak not measured | revisit | tester, T3 |

## 20. Release checklist
- [ ] Every section filled or N/A with its reason
- [ ] Every requirement has a passing test (B7, T3)
- [ ] BTC_810 and ETH_794 match Examples 1 and 2
- [ ] Speed within 2.4; registered at B8
