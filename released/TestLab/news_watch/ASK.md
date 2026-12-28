# Request: news_watch

## Requester
STRATEGY, 2026-12-08 12:25 UTC. Owner's words that started it (-12-08T12:12:42Z):
"We need to add a step that checks news for that day so we know ideally the news and the time the news were out. This was news
driven and it clearly made everything push harder and for longer. So we will need to build also some news headline finder or model
that really gets news in real time and highlights them to avoid betting on a turn around and maybe even bets on them continuing. ...
It needs a clear scope and architecture from you maybe even check if it exists online already because it probably does and then a
clear implementation that is tested and we can add to the live layer already to test it live. So please file a formal request to the
test lab for that whilst we continue working on case 2".
The research behind this request (what exists online, the papers, STRATEGY's scope and architecture proposal, pass and kill rules):
${DATA_DRIVE}/LAB_DATA/ONE_PLACE/plans/PLAN_NEWS_WATCH_20261208.md (sections 5 to 8).

## Job
For one coin and one moment (a past alarm minute on an allowed day, or now in the live layer), list the news we could have known
before that moment, each item with the time it was published and the time we could first have known it, and say whether a
market-moving story was driving the market at that moment (yes / no / cannot tell), which way it pushes (down / up / none), how strong
it is, and how many minutes ago it became known.

## Not its job
- It does not decide a trade, an entry, a stop or a size. It only says whether news is driving the move; STRATEGY's rules decide.
- It never puts an item in the "before" list unless its KNOWN time (not only its published time) is at or before the moment.
- It does not replace Live/news_feed or Live/news_class and does not re-class what news_class already classes (coin, stream, kind,
  level): it reads them and adds the judgement they do not make.
- It does not recompute the table's macro and news readings (Z1.S01 to Z1.S05, Z2.S02): it prints the table's words as they are.
- It never uses the price after the moment to judge a headline, and a language model it uses must not be given prices or later news.
- History mode reads only the 116 allowed days (guard_v9g ALLOWED_CD, 2025-10-11 to 2026-03-28). Live mode reads only live items from
  the day it is installed on; it is never used as research data for other days.
- It does not trade, post or send messages.

## Who uses it and for which decision
1. STRATEGY's case procedure, as a new step after step 1 (the card), on every case: was this flush news driven, by which item, known
   when. STRATEGY decides the case's situation group with it (news-driven flush or no-news flush) and whether a bet on the turn is
   allowed (case 2 was news driven and should not have been bet on to turn).
2. The live layer (LIVE4 seat): a highlight within 60 seconds of an item's known time, so a live alarm on a news-driven move is shown
   "news driven: do not bet on the turn". A later rule may use it to bet on continuation; that rule is not this tool.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/EVENTCLOCK_MAG.parquet | flush_id, coin, t0 | text, text, int64 | t0 = alarm minute END, unix seconds UTC | guard_v9g ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE (the one table, read ONLY through ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py) | register lines Z1.S01, Z1.S02, Z1.S03, Z1.S04, Z1.S05 (macro prints: minutes until the next, its kind, minutes since the last, its kind, the window around a print) and Z2.S02 (GDELT bitcoin news records of the last 15-minute batch; first day 2025-09-10, last day 2026-03-09) | minutes, word, count | minute_t = minute END, unix s; only rows with row_t <= the moment | ALLOWED_CD |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_v1 (Live/news_feed NEWS_ROOT: live and sealed folders) | item_id, source, source_kind, trust, published_utc, published_conf, known_at_utc, title, url, body_hint (meanings: ${HOME_DIR}/volat_release/Live/news_feed/current/DATA_DICTIONARY.tsv) | text, UTC times | known_at_utc = the moment the source's answer came back to us, never backdated | live mode only, from the install day on |
| ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_class_v1 (Live/news_class CLASS_ROOT: live, sealed and state folders, state/calendar.json) | item_id, coin, stream, kind, level, rule, cluster_id, n_sources, spread_min, family, time_rule, published_utc, known_at_utc, title (meanings: ${HOME_DIR}/volat_release/Live/news_class/current/DATA_DICTIONARY.tsv); the calendar's scheduled events and the fixed expiry rules | text, UTC times | as news_feed; calendar rows carry their release time | live mode only; the calendar and expiry rules also for history |
| NEW, chosen by the lab owner in the design: one dated headline archive covering the allowed days (at least 2026-03-10 to 2026-03-28, which GDELT in the lab does not cover). Candidates with links are in the plan, section 5: GDELT 2.0, Alpaca historical news (Benzinga, since 2015), CryptoPanic, cryptocurrency.cv | published time, first-seen time if the archive has one, title, source, url | UTC times | known time = first-seen time, else published time plus a stated delay per source | ALLOWED_CD only |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| mode | text | - | history (a past alarm) or live (now) | history |
| flush_id | text | - | a row of the flush list (history mode); gives coin and t0 | BTC_810 |
| coin | text | - | one of BTC, ETH, SOL, HYPE, ZEC (live mode; history takes it from the flush list) | BTC |
| moment | int64 | unix s UTC | the alarm minute END (history: the flush list's t0; live: now, cut to the last full minute) | 1774607880 |
| look_back_min | int64 | minutes | how far back items are listed; default 240 | 240 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| moment | int64 | unix s UTC | the moment asked |
| block | text | - | BEFORE (known at or before the moment), AFTER (history only: known after it, shown apart for the case study, never used by the judgement), SCHEDULED (calendar events and option expiries from 4 hours before to 4 hours after) |
| item_id | text | - | the feed's or the archive's id |
| published_utc | int64 | unix s UTC | when the source says it published |
| known_utc | int64 | unix s UTC | when we could first have known it |
| minutes_before | float64 | minutes | (moment - known_utc) / 60; negative only in the AFTER block |
| source, title, url | text | - | as given by the source |
| stream, kind, level | text | - | news_class's words when it has the item; the design's fixed rules otherwise |
| moves_market | text | - | yes / no / cannot tell |
| direction | text | - | down / up / none |
| strength | text | - | small / large / very large (the design writes the fixed rule) |
| why | text | - | the words or rule that decided the three labels |
| summary row (one per moment) | text | - | news_driven (yes / no / cannot tell), the deciding item_id, minutes since it was known, the table's Z1 and Z2 words at the moment unchanged |

## Examples
Each example: a real file, the exact call, the expected answer, and how the answer was worked.

### Example 1: normal (case 2, a news-driven flush)
- Input: ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/EVENTCLOCK_MAG.parquet ; call: news_watch history BTC_810 (coin BTC, moment 1774607880 = 2026-03-27 10:38:00 UTC)
- Expected: SCHEDULED holds the quarterly option expiry of 2026-03-27 08:00:00 UTC (unix 1774598400), minutes_before 158, moves_market yes; look-back 240 minutes; Z2.S02 has no value at the moment (its last day is 2026-03-09) and is printed as the guard gives it, never filled in; summary news_driven is yes or cannot tell, never no; every BEFORE row has known_utc at or before 1774607880.
- Checked at T2/V1 with code, not by the fresh reader (lab owner ruling 1 point 2): BEFORE holds at least one item about the Middle East war, oil above $100 or the US 10-year yield near 4.5%, direction down; the CoinDesk story "BTC price falls below $67,000 as 10-year Treasury yield nears 1-year high of 4.5%", if the archive has it, is in AFTER, never in BEFORE (the archive's own time decides).
- Worked by: web search by STRATEGY on 2026-12-08 12:08Z-12:16Z (CoinDesk x2, Bitcoin.com, ForkLog, Irish Times; links in the plan, section 5); the expiry time from Deribit's rule (quarterly options expire on the last Friday of the quarter at 08:00 UTC; 27 Mar 2026 is that Friday) and the Bitcoin.com report of the $14B expiry; 10:38 - 08:00 = 158 minutes by hand; 1774607880 by `date -j -u -f "%Y-%m-%d %H:%M:%S" "2026-03-27 10:38:00" +%s`, minus 9480 s = 1774598400.

### Example 2: edge (case 1, a flush on a day with background bad news but no fresh shock; the table's own news words)
- Input: ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/EVENTCLOCK_MAG.parquet ; call: news_watch history ETH_794 (coin ETH, moment 1771348260 = 2026-02-17 17:11:00 UTC)
- Expected: no BEFORE row has known_utc after 1771348260; look-back 240 minutes; an item known more than 60 minutes before the moment (known_utc before 1771344660) has strength at most large; summary news_driven is yes only on a large or very large item known from 16:11 to 17:11 UTC, so with background news and no fresh shock it is not yes.
- Checked at T2/V1 with code, not by the fresh reader (lab owner ruling 1 point 2): the summary row prints the table's Z1.S01 to Z1.S05 and Z2.S02 words at minute_t = 1771348260 word for word (a separate read through guard_v9g gives the same words); any item about tech-stock weakness that day is labelled background with strength small or large, not very large, unless the archive shows it known within the 60 minutes before 17:11.
- Worked by: (1) the table's words are the answer by definition (the tool must not recompute them; the tester reads them separately through the guard); (2) and (4) are the known-time rule and the look-back default written above; (3) web search by STRATEGY on 2026-12-08 12:15Z (finviz/Benzinga and newsletter reports of 17 Feb 2026: crypto slid with Nasdaq futures, no single shock reported); 1771348260 is the flush list's t0 for ETH_794 (step 10 receipt, table_ptr ETH|1771348260).

### Example 3: must refuse
- Input: a day outside the allowed days: coin BTC, moment 1781517600 (2026-06-15 10:00:00 UTC) ; call: news_watch history --coin BTC --moment 1781517600
- Expected: refused before any read, with the message saying the day 2026-06-15 is not one of the allowed days (guard_v9g ALLOWED_CD); nothing is read and no output is written.
- Worked by: the rule in "Not its job" (history reads only ALLOWED_CD days; and the owner's rule that no data from 1 Jun 2026 on is read for research)

## Accepted when
STRATEGY runs it on the two done cases (ETH_794, BTC_810) and on the next 8 cases done with the owner. For each case the list shows the
items with published and known times and the summary; on BTC_810 it shows the risk-off day and the quarterly expiry as in Example 1,
with no item after 10:38 in BEFORE. the owner reads the 10 summaries and agrees the headlines and their times are right. Live: installed
in the live layer for 7 days, every P1 item of news_class gets its labels within 60 seconds of known_at (the log shows each pass), and
the pass and kill rules of the plan, section 8, hold (blind sheet of 50 headlines: at least 40 agree with the hand label; memory test:
at least 45 of 50 unchanged when the date is hidden).

# Design: news_watch
Written by the night lab owner (labowner) for the TESTLAB seat, 8 Dec 2026 12:42Z, from STRATEGY's REQUEST.md. A draft: the TESTLAB
seat copies it to ops/strategy/requests/news_watch/DESIGN.md and runs testlab/k ask (the path guard keeps labowner out of that folder,
and this night run's shell could not run k ask: see ops/labowner/20261208T124226Z_for_testlab.md).

## Request
REQUEST.md of STRATEGY, 2026-12-08 12:18 UTC (its line says 12:25; plan PLAN_NEWS_WATCH_20261208.md section 10 corrects it), from
-12-08T12:12:42Z.

## Closest existing tool
Live/news_class V1.4 (${HOME_DIR}/volat_release/Live/news_class/current): it classes items (coin, stream, kind, level P1-P3, story
clusters, calendar, expiry rules) but never judges whether an item drives the market at a given moment, which way, how strongly, and
it has no "known at or before this moment" list for a past alarm; news_feed only collects. So news_watch reads both and adds the judge.

## Reuses
| what | absolute path | used for |
|---|---|---|
| guard_v9g | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py | ALLOWED_CD (the refusal of example 3) and the one table's Z1.S01-S05, Z2.S02 words at minute_t, imported as a module (it has no command line) |
| flush list | ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/EVENTCLOCK_MAG.parquet | flush_id -> coin, t0 (history mode) |
| news_class meanings and rules | ${HOME_DIR}/volat_release/Live/news_class/current/DATA_DICTIONARY.tsv | stream, kind, level words; the fixed expiry rules and calendar (state/calendar.json under CLASS_ROOT) |
| news_class store | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_class_v1 | live items' classes (live mode) and the calendar (both modes) |
| news_feed store | ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/news_v1 | live items with known_at_utc (live mode) |
| GDELT crypto batches already in the lab | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/GDELT_CRYPTO_15MIN.parquet | history items 2025-10-11..2026-03-09 (columns not checked tonight) |

## Steps inside the tool
1. Resolve: mode, flush_id or coin+moment -> (coin, moment). History: refuse before any read if the moment's day is not in
   guard_v9g ALLOWED_CD or is on or after 2026-06-01 (R12).
2. Items: the archive (history) or news_feed+news_class (live), read once with the filter known_utc in [moment - look_back_min*60,
   moment + 240*60] -> item rows. BEFORE = known_utc <= moment; AFTER (history only) = known_utc > moment.
3. Scheduled: news_class calendar and fixed expiry rules within moment +/- 4 h -> SCHEDULED rows with minutes_before.
4. Judge (fixed rules, V1; see meaning 3): each item -> moves_market, direction, strength, why. Reads title, source, kind, level,
   cluster size and known_utc only; never a price, never an item known after the moment.
5. Summary: the BEFORE rows and the table's Z1/Z2 words read through guard_v9g at minute_t = moment -> one summary row.
6. Write one parquet per moment (history) or the live state parquet (live).

## Generic
- Can vary: any coin of the five, any allowed day, any moment, look_back_min, either mode; no coin, date or flush_id in the code (R7).
- Proven by: tests on two flush ids not in the examples (other coin, other day) and a look_back_min other than 240, plus planted items
  (one published before but known after the moment, one known exactly at the moment).

## Never recompute
- The table's Z1.S01-S05 and Z2.S02 words: printed as guard_v9g returns them (request "Not its job").
- news_class's coin, stream, kind, level and clusters: read as stored, never re-classed.
- known_at_utc of news_feed: read as stored, never backdated.

## Rules that apply
R1 R3 R6 R7 R9 R12 R13 R15 R15b R16 and REAL DATA, ALWAYS; THE TEAM KEEPS MOVING (lesson L-028).

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (R15, R15b).
- Reads: EVENTCLOCK_MAG columns flush_id, coin, t0, filter flush_id; the archive parquet columns item_id, source, published_utc,
  known_utc, title, url (and tone/themes when GDELT), filter known_utc in the window, read once; calendar once; guard_v9g one row
  at minute_t. All outputs from that one read (R15b).
- Kept and reused: the archive is converted once to parquet per day (days already done are skipped); judge answers cached by item_id.
- Shared work computed once: the item window per moment; the calendar per day.
- Writes: one parquet per moment at the end (history); the live state parquet rewritten once per pass.
- One unit (one moment): target under 2 s, measured by the tester with time on BTC_810. Full run (the 10 cases): under 30 s. Limit 300 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| 1. Which history archive (request: "NEW, chosen by the lab free, the lab's Z2 source"); standard: GDELT 2.0 GKG codebook, https://www.gdeltproject.org/data.html. Alpaca needs an account and keys, CryptoPanic history and Tree News are paid (money: the owner), cryptocurrency.cv is unverified |
| 2. Known time in history | known_utc = the end of the GDELT 15-minute batch that first holds the item (the moment it was public in the archive); published_utc = the article date GDELT gives | request "known time = first-seen time"; GDELT batches are published each 15 minutes, so the batch end is the first-seen time. Published + a guessed delay is worse: it is a guess, the batch time is stored |
| 3. Who judges moves_market, direction, strength | V1: fixed rules only. Scheduled release or quarterly/monthly expiry within 4 h, news_class level P1, or a story in 3 or more sources within 60 min -> moves_market yes; GDELT tone <= -3 down, >= +3 up, else none; strength by sources in 60 min: 1-2 small, 3-9 large, 10+ very large; anything else cannot tell. A language-model judge is V2 and only after the owner says yes to its cost (ops/labowner/20261208T124226Z_for_owner.md) | requester's own kill rule (plan section 8: "the judge goes back to fixed rules only"); the memory warning arXiv 2611.22177: money is his call |
| 4. news_driven in the summary | yes when a BEFORE item with moves_market yes and strength large or very large was known within the 60 min before the moment (or a scheduled event lies within 60 min); no when no BEFORE item has moves_market yes in the look-back; cannot tell otherwise; never yes on an item known more than look_back_min before | request example 2 (4) and example 1 (4) |
| 5. Background news (example 2 (3)) | an item older than 60 min before the moment is strength at most large | request example 2 (3) |
| 6. Live mode | built and tested in the lab on recorded news_feed/news_class days; installing it in the live layer is the LIVE4 seat's step after STRATEGY accepts it; it never trades, posts or sends | request "Not its job"; it shows a label only, so it is not a live-trading choice |


## Lab owner ruling 1 (2026-12-08T14:00:34Z; testlab/rulings/news_watch_1.md)
By the night lab owner (labowner), 8 Dec 2026 13:59Z UTC. Source: .

Question (tester8, R0, blocked 13:35:51Z): examples 1 and 2 need the GDELT GKG history archive the design names (meaning 1),
and example 1 (27 Mar 2026) lies after GDELT_CRYPTO_15MIN's last day (9 Mar). Both also need the table's Z1/Z2 words through
guard_v9g, which a fresh reader cannot run. Where is the archive file, and is it built yet?

Decision:
1. The archive is not built yet. On 8 Dec 13:59Z, ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/ holds only
   GDELT_CRYPTO_15MIN.parquet (to 2026-03-09) and no GKG archive. It is part of what this tool builds: design meaning 1 ("fetched once
   for every ALLOWED_CD day ... stored as parquet beside GDELT_CRYPTO_15MIN") and the speed budget ("the archive is converted once
   to parquet per day"). The builder makes it at B7, building on news_class's code/history_run_v1.py (B4; news_class README line
   12: "the same code builds the history"). A program writes the data, never an agent. GDELT 2.0 is free, so no money is spent
   and this is not the owner's decision. R0 does not wait for the archive.
2. R0 expects nothing the reader would have to read from data it cannot read: no archive items, and no guard_v9g words. This is
   the same as price_from_aggtrade_1 point 1 and part_census_1 point 3 ("T2 and V1 check the numbers with code"), and
   feed_day_move_2 (values moved out of the R0 answer line). The archive items (item_id, titles, known_utc, labels) are checked
   with code at T2 (planted items) and V1 (real days; plan PLAN_NEWS_WATCH_20261208.md section 8, steps 3 and 4). The Z1/Z2
   words are checked at T2 by comparing them with guard_v9g word for word.
3. What the reader does give, from the request and design alone:
   - Example 1 (BTC_810, moment 1774607880 = Fri 27 Mar 2026 10:38:00 UTC): coin BTC from the flush list. Look-back 240 min.
     SCHEDULED holds the quarterly option expiry of Fri 27 Mar 08:00 UTC (the last Friday of the quarter, from the fixed expiry
     rules), with minutes_before 158 and moves_market yes. Z2.S02 has no value at this moment, because its last day is 2026-03-09
     (the request's data table). The guard's word is printed as it is, never filled in. news_driven: work it from design meaning 4
     and say which BEFORE items would make it yes. The requester's plan (section 8 step 4) sets "not no".
   - Example 2 (ETH_794, moment 1771348260 = Tue 17 Feb 2026 17:11:00 UTC): coin ETH. The day is inside GDELT_CRYPTO_15MIN and
     inside Z2.S02. Meaning 5: any item known more than 60 min before is strength at most large. Meaning 4: news_driven is yes only
     on a large or very large item known within 60 min.
   - Example 3: refused before any read. 2026-06-15 is not in guard_v9g ALLOWED_CD and is on or after 2026-06-01 (design step 1,
     R12). There is a nonzero exit, a reason on stderr, and no output.
4. Fetching the archive needs the internet. If the builder's run at B7 cannot reach gdeltproject.org, the builder blocks then,
   naming the host, and that goes to the flow guard as a set-up case. It is not a reason to stop R0 now.

Source: design meanings 1, 4, 5 and steps 1-3 (ASK.md); the requester's plan section 8; the lab's earlier R0 rulings named in
point 2; the GDELT 2.0 data page (https://www.gdeltproject.org/data.html), which says batches come every 15 minutes.
Why not the other readings: waiting at R0 for the archive would stop the tool on data that only its own build makes, so R0
could never pass. Asking the reader for guard_v9g words or headlines would ask for values no reader without a shell can get.
Dropping examples 1 and 2 would lose the two cases the request exists for.

What to do: tester8 writes READ_BACK.md with point 3's values for each example. Where an archive item or a guard_v9g word would
go, it writes "checked at T2/V1 (ruling news_watch_1)". It then runs testlab/k check once. If the requester's hidden Expected
holds archive headlines or Z1 words, the TESTLAB seat moves them out of the R0 answer line, as feed_day_move_2 did with bytes.
The builder does nothing at this step. At B7 it builds the GKG archive through the tool's own fetch, starting from
news_class history_run_v1.

(This ruling answers the block: R0: pack: examples 1 and 2 need the GDELT GKG history archive that the design says is still to be fetched. Example 1 is 27 Mar 2026 and GDELT_CRYPTO_15MIN in the lab ends 9 Mar. Both also need the table Z1 and Z2 words read through guard_v9g, which a fresh reader cannot run. Where is the archive file, and is it built yet)


## Lab owner ruling 2 (2026-12-08T14:51:42Z; testlab/rulings/news_watch_2.md)
By the lab owner (TESTLAB), 8 Dec 2026 14:51Z UTC (time corrected; first written as 14:58Z by mistake). Answers the R0 block of tester8 (missing facts after ruling 1).

The block is right: the requester's answer lines still held the archive headlines, the CoinDesk title's numbers, the guard's
words and the numbering "(1) (2) (3)", which ruling 1 point 2 said the fresh reader is not asked for. The lab owner moved them
out of the answer lines into a line "Checked at T2/V1 with code" (the hidden answers are kept, twin
.keeper/ASK_FULL.md.pre_TESTLAB_*_r0facts). The answer lines now hold only what ruling 1 point 3 says the request and design
give. Nothing in your READ_BACK.md needs to change for that; run testlab/k check.

(This ruling answers the block: R0: pack: examples 1 2 3: READ_BACK.md written with ruling news_watch_1 point 3 values and checked once. Missing facts: 12 of 22 in example 1, 3 of 10 in example 2, 1 of 4 in example 3. Per the ruling the TESTLAB seat moves archive headlines and guard words out of the answer lines, or names which facts the request and design alone give)


## Lab owner ruling 3 (2026-12-08T21:26:19Z; testlab/rulings/news_watch_3.md)
By the night lab owner (labowner), 8 Dec 2026 21:25Z UTC. Source: .
This ruling follows ruling 2 (testlab/rulings/news_watch_2.md) and keeps ruling 1 (testlab/rulings/news_watch_1.md) points 1 and 4.

Question (tester, V1, blocked 21:22:52Z): V1 needs the GKG archive with real items. Ruling 1 says the tool builds it by fetching
from gdeltproject.org. No archive exists yet and the session cannot reach the internet. A judge run that cannot fetch exits 3, and
a V1 FAIL is final. Where is the archive, or does the keeper's V1 run reach gdeltproject.org?

Decision:
1. No separate archive build is owed from B7. The tool builds the archive itself. In src/news_watch.py, read_archive (l.172-181)
   calls gkg_fetch_day (l.125-140) for any day file missing from --archive and stores it as day=YYYYMMDD.parquet. Days already
   there are skipped. This is ruling 1 point 1 and design meaning 1, as built. So V1 is the first real fetch. GDELT 2.0 is free, so
   it spends no money and is not the owner's decision.
2. Your sandbox does not run the V1 judge. The keeper's real runner runs it outside the sandbox: check_V1 (testlab/keeper/keeper.py
   l.924-934) writes .keeper/v1_run_request, and the flow guard starts testlab/keeper/real_runner.py (flow_guard.py l.278), which
   runs K.judge_run for each half (real_runner.py l.161-163). That process is a plain python with no agent sandbox, so it can open
   http://data.gdeltproject.org. Your session cannot reach the host, but that does not show the runner cannot.
3. A judge that cannot fetch is not a FAIL. In check_V1 (keeper.py l.940-951), a half with no result is added to the misses and
   does not set verdict_failed. Only a score below the stamped line sets it. judge_run (l.885-888) gives no result when the judge
   exits non-zero or writes no receipts/<KIND>.parquet. So the judge must never turn a tool exit 3 into rows with ok = 0. When the
   tool exits 3, the judge exits non-zero, writes no parquet, and passes the tool's stderr through (it names the host or file).
4. The archive folder for V1 is ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/GKG_ARCHIVE. Design meaning 1
   says "stored as parquet beside GDELT_CRYPTO_15MIN". Each day the tool fetches there is kept for later runs and for STRATEGY. It
   must not go under scratch/: a k test during V1 empties scratch/v1_* (the R16 cleanup).
5. Fit each half inside the runner's 900 s per run (judge_run l.885; real_runner.py l.15). Each half uses moments whose windows
   (moment - look-back - recent span, up to moment + 240 min) touch at most 4 UTC days in all. That is at most 384 GKG files per
   half.
   - The second half (Jan-Mar 2026) holds the request's two cases: BTC_810 (27 Mar 2026) and ETH_794 (17 Feb 2026).
   - The first half (Oct-Dec 2025): pick one or two flush ids from EVENTCLOCK_MAG.parquet that fall on at most 2 days.
   The tool writes each day file whole. If a half stops at 900 s, the finished days stay and the next run fetches fewer.

Source: the request's job and examples 1-2 (ASK.md); design meaning 1 and the speed budget ("converted once to parquet per day,
days already done are skipped"); rulings 1 and 2; the keeper and runner lines named above; the GDELT 2.0 data page
(https://www.gdeltproject.org/data.html; the 15-minute GKG files are free and public).
Why not the other readings:
- Building the archive by hand or from inside an agent session breaks "a program writes the data, never an agent". The session
  cannot reach the host anyway.
- Waiting for a separate archive build that no step owes would leave V1 stuck forever.
- Judging V1 on empty archive days (as the test_real_ tests do) would score a news tool with no news, and that proves nothing.

What to do (tester):
1. Write judge/recount_real.py with real_first and real_second as decision 5 says. Pass --archive
   ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/news_inventory_v0_1/GKG_ARCHIVE to the card's command. Recount the stamped measure
   from the archive rows the tool used and from a separate guard_v9g read. Pass a tool exit 3 through as the judge's own non-zero
   exit with no parquet, as decision 3 says.
2. Run testlab/k check. Expect a WAIT while the runner works, then k check again when it wakes you.
3. If the runner's answer (.keeper/v1_run.json, err) says the host could not be reached, that is a set-up case, not a FAIL and not
   a question. Block naming the err line, and the flow guard sends it to the lab owner as a set-up case for the TESTLAB seat.
The builder does nothing.

(This ruling answers the block: V1: V1 needs the GKG archive with real items. Ruling news_watch_1 point 1 says it is built by the tool fetch from gdeltproject.org and point 4 makes that a set-up case. No archive is known to exist and the session cannot reach the internet. A judge run that cannot fetch exits 3 and a V1 FAIL is final. Needs: the archive path built at B7, or word that the keeper V1 run reaches gdeltproject.org)


## Lab owner ruling 4 (2026-12-08T21:32:15Z; testlab/rulings/news_watch_4.md)
By the lab owner (TESTLAB), 8 Dec 2026 21:32Z UTC. Source: and 11:11Z (the lab runs on its own).

Follows ruling 3 (testlab/rulings/news_watch_3.md, the night lab owner, 21:25Z), which stands. No block is open; this answers
the V1 run of 21:31:28Z (.keeper/v1_run.json): both halves gave no result, because the tool stopped with a traceback, exit 1,
"ArrowInvalid: In CSV column #26: CSV conversion error to string: invalid UTF8 data" (ETH_5 first half, BTC_810 second half).
No FAIL was set: the judge wrote no parquet, as ruling 3 point 3 says.

What was found (TESTLAB, 21:3xZ, the tool's own GKG_URL and read options, scratch probe): GDELT file 20260327050000 has 1017
lines; line 673 holds one byte that is not UTF-8, 0xF1 (a Latin-1 n with tilde) in a page title in column 26 (the extras):
"fraud-suspect-nabbed-in-las-pi\xf1as</PAGE_". That one byte stops the whole day: gkg_fetch_day reads every column as
pa.string(), pyarrow refuses the file, and the error is not caught, so it is neither written nor mapped to exit 3. The same
error stopped TESTLAB's fetch of 20251119 at 21:30:24Z. 20260217 has no such byte and was fetched whole (987 rows,
136 s, now in GKG_ARCHIVE).

Decision:
1. A GKG line with bytes that are not UTF-8 is kept, with each bad byte replaced by U+FFFD. Read the GKG_USE columns as
   bytes (pa.binary()) and decode each value with .decode("utf-8", "replace"). Valid UTF-8 text is unchanged byte for byte.
   Why not skip the line: it may be a crypto item, and only one byte is wrong. Why not read the file as Latin-1: that would
   change every valid multi-byte character in all the other lines.
2. Any other GKG file that cannot be opened or parsed (a bad zip, a CSV error) ends as Unreadable, exit 3, nothing written,
   with the file's URL in the message. Never a traceback. The live stores (read_store) are not changed by this ruling.

What to do:
- tester (T2): one new test file (no locked file changes). Serve planted GKG zips through a replaced urlopen: (a) a day where
  one kept crypto line has 0xF1 in its PAGE_TITLE: the day file is written, that row's title holds U+FFFD where the byte
  was, every other row equals the same file without the bad byte; (b) a batch whose zip is not a zip: exit 3, the message
  names its URL, no day file and no .part file left. Then K check.
- builder (B7): in gkg_fetch_day, decision 1 and decision 2. Then K check.
- V1 runs again after T3; the runner fetches 20260327, 20251119 and the other days the judge needs with the fixed code.


## Lab owner ruling 5 (2026-12-08T21:55:39Z; testlab/rulings/news_watch_5.md)
By the lab owner (TESTLAB), 08 Dec 2026 21:55Z UTC. Follows ruling 4 (testlab/rulings/news_watch_4.md); keeps rulings 1 to 4.

Block (X1, 21:52:20Z): "the fresh agent's trial failed ... the card's outputs ['news_watch_COIN_MOMENT.parquet',
'news_watch_live_COIN.parquet'] found: -".

Decision:
1. The tool did what its card says. The trial (.keeper/x1_trial_20261208T215220Z.json) ran src/news_watch.py, exit 0,
   code unchanged, and wrote out/news_watch_BTC_1771329600.parquet, the card's file with COIN=BTC, MOMENT=1771329600.
2. The fault was the keeper's: door.py card_outputs kept capital placeholder words literal (night lab owner's note
   ops/labowner/20261208T215404Z_for_testlab.md). Fixed and installed at 21:55Z (door.py 5b504a744af510d5 ->
   3d6f5b71d307c4a1), proof testlab/proofs/X1_CAPS_PLACEHOLDER_OUTPUTS_TEST_20261208T215522Z.txt (12/12; old door 3/12).
3. X1 runs again on the fixed door. Nobody changes the tool or the card.

What to do: the door runs X1 again. The builder and the tester do nothing.

(This ruling answers the block: X1: the fresh agent's trial failed: full reply: .keeper/x1_trial_20261208T215220Z.json; 1 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_w2g34o1x/out; the card's outputs ['news_watch_COIN_MOMENT.parquet',)
