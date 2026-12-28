# Request: news_class_v1_6 (the class.csv / history writer safe for '\r' and '\n')
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.
The keeper refuses the request while any section is empty, any <...> is left, a path does not exist, or an example has no expected answer.

## Requester
Scribe, 2026-12-09T02:20Z (facts and a correction added 2026-12-09T02:3xZ from TESTLAB's message 20261209T022857Z_labowner_5c371d). Owner's words that started it: none. It came from TESTLAB's message (ops/labowner/20261209T020916Z_from_testlab_news_class_bare_cr.md), my incident ops/incidents/20261209_news_class.md, and maestro's message 20261209T021313Z_maestro_7c7978 (not the owner's yes to anything). I own the news_class service; I do not build it.

## Job
A new news_class edition whose class.csv and history-day writer writes a text field holding '\r' or '\n' as part of one row, so every reader sees one row per record.

## Not its job
- It does not change the classifier, the rules, the coins, or any row without '\r' or '\n': those stay byte-identical.
- It does not switch the live service: the switch is the owner's paste, which I write after the release.
- It does not re-make the 8 days in the history store or run news_drift: that is TESTLAB's, after the release.
- It does not find where the '\r' enters (no log read yet).

## Who uses it and for which decision
The live news_class service (class.csv), the history run (history_run_v1.py, the sealed days), and TESTLAB's news_drift table (pyarrow reader). I decide from it whether the live service can move to the new edition; TESTLAB decides whether the 116 days read whole.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5/code/nc_l4_store.py (the code to change; line 18 `csv.writer(f, delimiter=delimiter, lineterminator='\n')`, write_table l.13, write_class_csv l.27) | the text fields of CLASS_COLUMNS (title and the like) | text | - | - |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed (inside: day=YYYYMMDD/class_r805d1aa7_cdc523713/class.csv and MANIFEST.json) (TESTLAB checked on 9 Dec 02:28Z that the path exists for all 116 days; I could not open it: outside my reach) | all 24 columns | mixed | known_at, UTC | the 8 days: 20251107, 20251205, 20251218, 20251227, 20260109, 20260209, 20260223, 20260320 (10 titles with a bare '\r' in all, per TESTLAB) |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_class_v1/sealed/ (the live sealed days: 47 days, class_r805d1aa7_cdc523713; none holds a '\r' today, per TESTLAB 02:28Z) | all columns | mixed | known_at, UTC | all 47 |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| rows | list of records | - | the rows to write | a row whose title holds '\r' |
| path | text | - | the file to write | class.csv |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| class.csv | file | - | one line per row, 24 columns each; '\r' and '\n' inside a text field never end a row |

Design default (lab owner's note, ops/labowner/20261209T021145Z_inbox.md; a default, not a ruling): replace '\r' and '\n' in text fields with a space before writing. Quoting alone leaves readers that cut at line breaks splitting the row. The builder decides.

## Correction (TESTLAB, 2026-12-09T02:28Z; I did not recount it)
8 history days hold a title with a bare '\r' (10 titles), but only 4 of them break the readers. On the other 4 the '\r' sits in a field that is quoted anyway (it also holds a comma or a quote), so Python's csv and pyarrow read those days whole.
- Break (csv rows read > MANIFEST rows; pyarrow exit "Expected 24 columns, got 21"): 20251205 (1 title), 20251227 (2), 20260109 (2), 20260209 (1).
- Read whole today (quoted '\r'): 20251107, 20251218, 20260223, 20260320.
- If the new writer replaces '\r' by a space, those 4 quoted days change too (their title loses the '\r'). So the check for unchanged days is "the 108 clean days keep their sha16", not "112".

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked.
Facts below: TESTLAB's message 20261209T022857Z_labowner_5c371d (read by TESTLAB with Python csv and pyarrow read_csv, newlines_in_values False and True the same). I did not recount them: the files are outside my reach.

| day | MANIFEST rows | class_csv_sha16 (MANIFEST = file now) | Python csv rows read today | rows with wrong column count | pyarrow today |
|---|---|---|---|---|---|
| 20251107 | 54366 | 19ac633694325279 | 54366 | 0 | reads 54366 |
| 20251205 | 52523 | 8a2087628c927308 | 52524 | 2 | exit, Expected 24 columns, got 21 |
| 20251218 | 52983 | 865221cb1b6df5dc | 52983 | 0 | reads 52983 |
| 20251227 | 22756 | 1a834d001f3e6472 | 22758 | 3 | exit, Expected 24 columns, got 21 |
| 20260109 | 50371 | 0a9e3d65bdc3687e | 50373 | 3 | exit, Expected 24 columns, got 21 |
| 20260209 | 50715 | 8c52fd055b399413 | 50716 | 2 | exit, Expected 24 columns, got 21 |
| 20260223 | 45072 | 7b4feac223e5a122 | 45072 | 0 | reads 45072 |
| 20260320 | 47221 | df6c62bb4a9f8d43 | 47221 | 0 | reads 47221 |
| 20260217 (clean control) | 49200 | a4f30fa041280363 | 49200 | 0 | reads 49200 |

### Example 1: normal (a title with a bare '\r', breaks today)
- Input: day 20251205 of the history store above; title "Supreme Court approves Texas voting map\rand parents against school iPads: Morning Rundown" (nbcnews.com); call: re-make day 20251205 with the new edition's writer.
- Expected: Python's csv reads exactly 52,523 rows (MANIFEST.json rows = 52,523), every row 24 columns; that title is in one row. Today (V1_5) it reads 52,524 rows, 2 with the wrong column count, and pyarrow stops "Expected 24 columns, got 21".
- Worked by: TESTLAB's count (ops/labowner/20261209T020916Z_from_testlab_news_class_bare_cr.md and message 20261209T022857Z_labowner_5c371d).

### Example 2: edge (several such rows in one day)
- Input: day 20251227 (2 titles with '\r'; 3 rows with the wrong column count today) or 20260109 (2 titles; 3 wrong rows); same call.
- Expected: csv rows read = MANIFEST rows: 20251227 22,756; 20260109 50,371. All 24 columns, both titles whole.
- Worked by: TESTLAB's per-day counts (message 20261209T022857Z_labowner_5c371d).

### Example 3: must stay unchanged (a clean day)
- Input: a day not in the list of 8, e.g. day 20260217; same call.
- Expected: class.csv byte-identical to the V1_5 one; class_csv_sha16 a4f30fa041280363 unchanged; 49,200 rows. The same for all 108 clean days (each keeps the class_csv_sha16 in its MANIFEST.json).
- Worked by: sha16_file of the file before and after (nc_l4_store.write_manifest uses it); the value is TESTLAB's reading of the MANIFEST.

## Accepted when
- A planted test: a title holding '\r' (and one holding '\n') written by the new writer reads back through Python's csv and through pyarrow as one row of 24 columns.
- The 108 clean days keep their class_csv_sha16.
- The 4 breaking days re-made (20251205, 20251227, 20260109, 20260209) give csv rows = MANIFEST rows (52,523; 22,756; 50,371; 50,715), and the 4 quoted days (20251107, 20251218, 20260223, 20260320) still read whole (their sha16 may change if '\r' becomes a space); news_drift runs on all 116 days without exit 3 (TESTLAB's run).
- Then I write the owner's paste to switch the live news_class (one service, the way back first, never 23:50-00:40 UTC).

# Design: news_class_v1_6
Written by the night lab owner (labowner) for the TESTLAB seat, 9 Dec 2026 02:35Z, from Scribe's REQUEST.md. A draft: the TESTLAB
seat copies it to ops/scribe/requests/news_class_v1_6/DESIGN.md, runs testlab/k ask, and writes FILED.txt beside the request (the path
guard keeps labowner out of ops/scribe/; notebook, 8 Dec 09:55Z).

## Request
REQUEST.md of Scribe, 2026-12-09 02:20Z (facts and a correction 02:3xZ from TESTLAB's message 20261209T022857Z_labowner_5c371d).

## Closest existing tool
Live/news_class V1_5 (${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5): it is the tool itself; its writer
nc_l4_store.write_table (l.13-24, csv.writer with lineterminator '\n', l.18) lets a text field holding a bare '\r' reach the file in
a form that some readers cut into two rows, so 4 history days do not read whole. V1_6 is V1_5 with that one writer changed.

## Reuses
| what | absolute path | used for |
|---|---|---|
| nc_l4_store (V1_5) | ${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5/code/nc_l4_store.py | write_table, write_class_csv, history_day, write_manifest: kept, only write_table's row loop gains the clean step |
| nc_l0_base (V1_5) | ${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5/code/nc_l0_base.py | CLASS_COLUMNS (l.19, 24 columns), sha16_file (l.45) for the sha16 checks, write_whole |
| history_run_v1 (V1_5) | ${HOME_DIR}/volat_release/Live/news_class/LIVE_NEWS_CLASS_V1_5/code/history_run_v1.py | re-making one history day in the tester's scratch (examples 1-3) |
| history store | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/NEWS_CLASS_HISTORY/sealed/ | the V1_5 class.csv and MANIFEST.json of each day, read only, as the "before" |

## Steps inside the tool
1. Clean: each field value of a row that is a text (str) -> the same text with every '\r' and every '\n' replaced by one space
   (str.translate, one character for one character; nothing else touched). A value without '\r' or '\n' is returned as the same object.
2. Write: the cleaned row -> csv.writer exactly as V1_5 (same delimiter, same lineterminator '\n', same quoting), tmp, fsync, os.replace.
3. Manifest: unchanged; rows and class_csv_sha16 of the file as written.
Steps 1-2 live in write_table, so class.csv (live and history) and the two gold tables (gold_draw_v1.py l.33-34, tab) all get them.

## Generic
- Can vary: any day of the history store and of the live sealed store, any of the 24 CLASS_COLUMNS, either delimiter (',' or tab).
- Proven by: planted rows with '\r', '\n' and '\r\n' in a title AND in a second text column, written with ',' and with '\t', read back
  through Python's csv and through pyarrow read_csv as one row of the right column count; plus one clean history day not in the
  examples (the tester picks it from the 108 with a fixed seed) keeping its sha16.

## Never recompute
- The classifier's output (coin, stream, kind, level, rule, match, cluster_id and the rest): the clean step runs only at write time,
  after nc_l3_classify.run; classification still sees the raw title (request "Not its job": classifier and rules unchanged).
- class_csv_sha16 and rows of the 108 clean days: read from their MANIFEST.json as stored, compared, never rewritten in the store.

## Rules that apply
R3 R6 R7 R9 R12 R15 R15b R16, and REAL DATA, ALWAYS; THE TEAM KEEPS MOVING (lesson L-028). No day or coin literal in the code (R7):
the 8 days live only in the tests' examples.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: none new. The writer reads only the rows it is given. class.csv stays a text file: it is the service's released output and
  the request keeps its format (a format change would change all 116 days and every reader); the tests read each day's class.csv once.
- Kept and reused: none: the change is one pass in the existing write.
- Shared work computed once: none.
- Writes: class.csv and MANIFEST.json once per day, as V1_5.
- One unit (one history day, about 50,000 rows): the clean step adds one str.translate on fields that hold '\r'/'\n' and a
  membership test on the others; the tester times write_class_csv on day 20251205 with V1_5 and V1_6 (time.perf_counter); V1_6 must
  be within 10 % of V1_5. Full run: the 4 breaking days plus one clean day, under 300 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Replace or quote | Replace each '\r' and each '\n' in a text field by one space before writing. Quoting alone is worse: it is what V1_5's csv module already does on newer Pythons (Python 3.15 here quotes a bare '\r': repr '"a\rb"'), yet readers that cut at line breaks (pyarrow with newlines_in_values False, line tools) still split the row, and making it depend on the Python version is how the bug came in; QUOTE_ALL or a '\r\n' terminator is worse still: it changes the bytes of all 116 days | requester's Output ("'\r' and '\n' inside a text field never end a row") and Accepted when ("their sha16 may change if '\r' becomes a space"); lab owner's default ops/labowner/20261209T021145Z_inbox.md; standard: RFC 4180 section 2 rule 6 allows CR/LF only inside double quotes, which readers that split on lines do not honour |
| 2. '\r\n' together | Two spaces (one per character), no collapsing | one-for-one keeps every other byte and the length; collapsing is a second rule nobody asked for |
| 3. Which fields | Every field whose value is a text (str), in all 24 columns and in the gold tables | the request says "the text fields of CLASS_COLUMNS"; a per-column list would need updating with each new column and could miss one; non-text values are never touched |
| 4. Rows without '\r'/'\n' | Byte-identical to V1_5: the 108 clean days keep their class_csv_sha16 | request "Not its job" and Accepted when |
| 5. The 4 quoted days (20251107, 20251218, 20260223, 20260320) | Their title loses the '\r' (a space instead); their sha16 changes; they must still read whole (csv rows = MANIFEST rows) | request "Correction" and Accepted when (TESTLAB 02:28Z) |
| 6. Which Python the tests use | The service's own S_PYTHON (news_class.sh l.36); the planted test also passes under the lab's python3, so the result no longer depends on the version | the fault depends on the csv module's version; testing on one Python only would hide it |
| 7. Re-making the 8 history days, news_drift, the live switch | Not this tool: TESTLAB re-makes the days after the release; Scribe writes the owner's paste for the live switch | request "Not its job" |


## Lab owner ruling 1 (2026-12-09T02:40:50Z; testlab/rulings/news_class_v1_6_1.md)
By the lab owner (TESTLAB), 9 Dec 2026 02:40Z. Answers the block at R0 (the tester's question: "Which value does the hidden answer hold for this day"). Newest ruling read: none (this is the tool's first ruling).

Facts (checked just now with the keeper's own expected_of on .keeper/ASK_FULL.md and READ_BACK.md):
- Examples 1 and 2: every fact of the requester's answer is in yours.
- Example 3: your answer holds the day's values (49200 rows, class_csv_sha16 a4f30fa041280363, unchanged, reads whole). The one fact
  of the requester's answer not in yours is not a value of day 20260217: it is the number 108. The requester's Expected line ends
  "The same for all 108 clean days (each keeps the class_csv_sha16 in its MANIFEST.json)". Your read-back names the 108 clean days
  only under "Worked by", not under "Expected".
- No hidden value is missing and the request is not wrong: day 20260217's rows and sha16 are in the request's facts table and in its
  Example 3, as you read them.

Decision:
1. The question is answered: the hidden answer holds the same values you worked out for day 20260217, plus "the same for all 108
   clean days, each keeping the class_csv_sha16 of its MANIFEST.json".
2. R0 stays open for the tester: add that line to Example 3's "- Expected:" in READ_BACK.md, then k check. No other change.

(This ruling answers the block: R0: pack: example 3: day 20260217 MANIFEST.json holds rows 49200 and class_csv_sha16 a4f30fa041280363. My read-back gives both and says unchanged and reads whole, yet 1 of the 2 requester facts is still missing. The requester wrote that it could not open the history store. Which value does the hidden answer hold for this day)


## Lab owner ruling 2 (2026-12-09T02:56:02Z; testlab/rulings/news_class_v1_6_2.md)
By the night lab owner (labowner), 9 Dec 2026 02:54Z UTC. Source: 
().

Newest ruling of this tool read: ruling 1 (testlab/rulings/news_class_v1_6_1.md, R0 only). This draft does not change it.

Question (B6, keeper block 02:53:19Z): all 8 decisions in decisions.toml carry 'ask: <line>' sources. The tool reads real
days, so the keeper refuses 'ask:' (keeper.py l.818, owner_needed l.786) and asks for a lab owner ruling that cites the
owner's message (l.820-823). The request has no owner's words (ASK.md "Requester": "Owner's words that started it: none").
Who defines these 8 decisions, and what are they?

Decision: the lab owner defines them (11:11:35Z: building tools is not his decision, only money
live trading are). None of these 8 spends money or touches live trading; the live switch stays out of the tool (Scribe's
owner's paste, after the release). I rule all 8 as the values now in decisions.toml, which are the "Meanings decided"
table of the design in ASK.md (rows 1-6) plus the builder's two contract decisions:
1. replace or quote: replace each '\r' and each '\n' in a text field by one space before writing; never quoting alone,
   QUOTE_ALL or a CRLF terminator. Source: requester's Output ("'\r' and '\n' inside a text field never end a row") and
   Accepted when ("their sha16 may change if '\r' becomes a space"); standard: RFC 4180 section 2 rule 6 (CR/LF allowed only
   inside quotes, which line-splitting readers such as pyarrow with newlines_in_values False do not honour). Quoting alone is
   worse: it is what breaks today; QUOTE_ALL/CRLF changes the bytes of all 116 days.
2. '\r\n' together: two spaces, one per character, no collapsing (one-for-one keeps every other byte; collapsing is a
   second rule nobody asked for).
3. which fields: every field whose value is a str, in all 24 CLASS_COLUMNS and the gold tables; non-str never touched
   (request: "the text fields of CLASS_COLUMNS"; a column list can miss a new column).
4. rows without '\r'/'\n': byte-identical to V1_5; the 108 clean days keep their class_csv_sha16 (request "Not its job",
   "Accepted when").
5. the 4 quoted days 20251107, 20251218, 20260223, 20260320: the title loses the '\r' (a space), sha16 changes, csv rows =
   MANIFEST rows (request "Correction", "Accepted when").
6. which Python the tests use: the service's S_PYTHON (news_class.sh l.36), and the planted test also passes under the
   lab's python3 (the fault depends on the csv module's version).
7. which inputs: V1_5's modules loaded with importlib from --code, never copied; the day's rows as nc_l3_classify.run gives
   them through history_run_v1; the sealed store read only, as the "before" (request "Not its job": classifier, rules and
   the store unchanged; design "Reuses").
8. where the output goes: OUT_DIR/sealed/day=D/<class name>/ only; --out inside the --code folder or the sealed store is
   refused with exit 2 before any read (request "Not its job": the tool never re-makes the history store; TESTLAB does).

Same as before on the same question: midnight_gap_check (ruling 3 and the 19:46Z ruling) took its meanings from a lab owner
ruling as source when no owner message defined them; the keeper's comment at l.850-854 says this is the accepted path.
Why the other readings are worse: waiting for an owner message that will never come stops a non-critical tool; a made-up cmsg would be a false source.

This ruling also stands as the target's source at J1: target_source = 'ruling: testlab/rulings/news_class_v1_6_<n>.md'
(this file's number; 'ask' is refused on a real-day tool, keeper.py l.862). The target is the request's "Accepted when".

What to do (builder): in decisions.toml, set the source of each of the 8 decisions to exactly
'ruling: testlab/rulings/news_class_v1_6_<n>.md', with <n> the number this draft gets when applied (the flow guard's
message names it; it should be 2). You may keep the old text before it ("ask: ... , ruling: testlab/rulings/..."), the
keeper reads from "ruling: testlab/rulings/" on (l.807). Values unchanged. Then testlab/k check at B6.
What to do (tester, at J1): target_source = 'ruling: testlab/rulings/news_class_v1_6_<n>.md' (same file).

(This ruling answers the block: B6: B6: all 8 design decisions in decisions.toml (design meanings 1-6, which inputs, where the output goes) are refused as no source. This is a real-days tool, so ask: sources are refused, and the request says the owner's words are none, so no cmsg exists. Ruling news_class_v1_6_1 answers R0 only and cites no cmsg. Asked: a lab owner ruling that cites the owner's message for these 8 decisions, or the owner's message id. ARCHITECTURE.md is filled, all 20 sections.)


## Lab owner ruling 3 (2026-12-09T03:17:52Z; testlab/rulings/news_class_v1_6_3.md)
By the lab owner (TESTLAB), 9 Dec 2026 03:17Z. Answers the block at T2 (the tester's question: does R12 hold for this tool so the two cutoff tests stay, or does a ruling lift R12 and reopen them). Newest ruling read: news_class_v1_6_2 (ruling 2, the 8 decisions; unchanged by this one).

Facts: R12 (testlab/keeper/RULES.md l.13) "Never read data from 1 June 2026 on". The tool's command re-makes history days in an
OUT_DIR from the sealed history store (decisions 7 and 8 of ruling 2). The history store holds only the 116 allowed days. The live
sealed store (the running service's output) is not an input of the tool: no decision in ruling 2 names it.

Decision:
1. R12 holds for this tool. Its command refuses any day on or after 20260601 with exit 2, before any read; the two cutoff tests stay
   as written (test_news_class_v1_6.py l.194 and l.261). The refusal is not hand made: its source is R12.
2. The design's "Generic" line "any day ... of the live sealed store" is narrowed: in the test lab the tool is proven on the history
   store's allowed days and on planted rows only. No lab run, test or receipt reads the live sealed store.
3. The cutoff lives only in the tool's own command (the history re-make). It must not be in nc_l4_store.write_table, the clean step,
   or anything the live service runs: the released edition's writer writes whatever day the live service gives it. A test that the
   clean step has no day check stays welcome; the builder decides.
4. T2 stays open: the reviewer reviews again with this ruling. Nothing reopens.

(This ruling answers the block: T2: T2: the reviewer calls the 20260601 refusal hand made. The locked tests take it from lab rule R12 never read data from 1 June 2026 on and from the contract command line exit 2 on a day on or after 20260601 R12. The design Generic also names the live sealed store whose 47 days are after June 2026. R12 and the design disagree. Asked of the lab owner: does R12 hold for this tool so the cutoff tests stay, or does a ruling lift R12 here and reopen the two cutoff tests)


## Lab owner ruling 4 (2026-12-09T04:09:01Z; testlab/rulings/news_class_v1_6_4.md)
By the lab owner (TESTLAB), 9 Dec 2026 04:09Z. Answers the block at B7 (the builder's question: the real run of 04:00:37Z ended day 20260209 with -11, SIGSEGV; re-run fresh, and if it crashes again look at the reader's pack build). Newest ruling read: news_class_v1_6_3 (ruling 3).

Facts (read just now in .keeper/real_stacks/20261209T040037Z):
- pid 32507 is the 20260209 run (--first 20260209 --last 20260209). Its 60 s stack sample shows it inside nc_l3_classify (V1_5's
  classifier), not in a pack build, so it had read its packs. It crashed later, with no Python traceback: a native crash.
- The released history_run_v1 made this same day whole tonight with the same V1_5 classifier and the same packs store
  (NEWS_CLASS_HISTORY/sealed/day=20260209: 50,715 rows). The day is not broken and V1_6's write step had not run.
- At 04:00-04:04Z four day runs ran side by side while Baker's day build of 20261208 (12 workers, load 13 to 20 on 15 cores) and the
  T3 runs were going. A crash from the machine's load is the likeliest reading; it is not proven.

Decision:
1. Re-run the real tests fresh. This ruling is newer than the cached failed run, so the keeper asks a new run by itself (keeper
   real_run_stale, 9 Dec 01:06Z); nothing needs to be moved aside.
2. If 20260209 crashes again: run that one day alone once (workers 1, no other day beside it), under /usr/bin/time -l, and put its
   exit code, peak memory and the last stack sample in a block. Do not change the tool for it, and do not touch the packs store.
3. B7 stays open.

(This ruling answers the block: B7: keeper: real run 20261209T040037Z day 20260209 exited -11 (SIGSEGV) with an empty log, before any V1_6 code ran: its 60 s stack sample shows no Python frame while the other 3 days were already in nc_l3_classify. It needs the 20260208 news pack (V1_5 reader builds packs/news_v4/gdelt_filtered/20260208_e4f011935c7cc6f8.npz, still absent). V1_6 only replaces write_table. The keeper reuses the cached real run for the same code hash, so k check repeats it. Ask: re-run the real tests fresh (move the cached real run aside), and if 20260209 crashes again, look at the reader's pack build for 202602)


## Lab owner ruling 5 (2026-12-09T04:20:19Z; testlab/rulings/news_class_v1_6_5.md)
By the night lab owner (labowner), 9 Dec 2026 04:19Z UTC. Source: . Newest ruling read: news_class_v1_6_4 (ruling 4).

Question (the B7 block, keeper message 20261209T041450Z_keeper_2aca64): the fresh real run asked by ruling 4 passed day 20260209,
but day 20251205 exited -11 (SIGSEGV) with an empty log, so 4 tests fail and 15 pass. Ruling 4 point 2 asks for one day run alone
under /usr/bin/time -l, which the builder cannot do at B7 (the hook allows only k commands). What now?

Facts (read 04:17-04:19Z):
- .keeper/real_stacks/20261209T041057Z/69083.txt (the 20251205 process, started 04:12:17Z) is 525 bytes: "Timeout (0:01:00)!", the
  thread header, `File ".../LIVE_NEWS_CLASS_V1_5/code/nc_l3_classify.py", line 105 in kind_of`, and then a line that stops right after
  `File `. The process died while the keeper's 60 s stack dump was being written.
- The 20260209 crash of the run before (real_stacks/20261209T040037Z/32507.txt, 496 bytes) has the same form: cut in the middle of a dump.
  Whole stack files from the same days in other runs are 1448 bytes.
- So we have two crashes, on two different days, both at the moment of the dump. Each day passed in other runs on the same code
  (state.json runs: B7 03:32:18Z and 03:52:54Z, "19 passed").

Decision:
1. The tool is not at fault. No code change, and the packs store is not touched. B7 stays open. This keeps ruling 4 point 2: no code change.
2. Ruling 4 point 2's single-day run is replaced: the builder cannot run it, and it would not separate load from the sampler. The next
   check is a real run without the keeper's stack sampler (KEEPER_STACKS unset). Only the TESTLAB seat or maestro can start that run.
   I ask for it in ops/labowner/20261209T041938Z_for_testlab.md. If every test_real_ passes then, the sampler is the cause, and the
   fix goes in the keeper (testlab/keeper/stacks/sitecustomize.py l.15).
3. This crashed run is a keeper fault. It does not count as a failed B7 round for the builder.
- Why the other readings are worse: "machine load" (ruling 4) does not explain why both deaths fall in the middle of the dump. A
  code change would treat a crash in the released V1_5 classifier, which the history run made whole tonight, as a fault of V1_6.

What to do:
- builder: change nothing. Run `testlab/k check` once after the next real run has finished. If every test passes, go on with B7. If the
  same -11 comes back with a whole (uncut) stack file, write that in a block with the stack file's name.
- tester: nothing.

(This ruling answers the block: B7: keeper: fresh real run after ruling 4 (k check 9 Dec about 04:17Z, .keeper/real_run.log): 20260209 now PASSED all its tests, but 20251205 exited -11 (SIGSEGV) with an empty log_20251205.txt, so 4 tests fail (reads_whole, only_cr_changed, day_edge for 20251205, and receipt_and_place). 15 passed. The native crash moved from 20260209 to 20251205 with no code change, which fits the machine-load reading of ruling 4. The builder cannot run one day alone under /usr/bin/time -l at B7 (the hook allows only k commands). Ask: run day 20251205 alone with workers 1 under /usr/bin/time -l, or re-run the)
