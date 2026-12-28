# Every tool of the lab, in one line

On 23 December 2026 the lab had 178 released tools. 113 of them can be downloaded here, with their request, their design, their code
and their tests. 16 more are named with the reason why they are not here. The other 49 belong to our own strategies, to the way
we decide and to what we have learned about our markets. They stay at home.

A name with a number at its end, such as `_v1_1`, is a newer edition of the same tool. Both are here, so that you can see what changed.

**How to read a tool.** Open its folder and read `ASK.md` first: who asked for it, what it must do, and three examples worked out by
hand. Tools from before December have a `SCOPE.md` instead. Then `ARCHITECTURE.md`, then the code. The tests were written before the
code, from the request.

**Will it run on your computer?** Most of them read the lab's own data, which is not here, so their tests need it too. Twenty-four of them
bring all they need, and show it with 1,618 tests: `python3 tools/try_released.py` runs them all in about two minutes
([which ones](../released/RUNS_ANYWHERE.toml)). What is made to run anywhere is the [starter kit](../starter/README.md), the [strategy guide](../strategy_guide/README.md) and the crew's programs in
[tools/](TOOL_INDEX.tsv).

## The recorder and its files

Chapters 27 to 30.

| Tool | What it does | Where |
|---|---|---|
| feed | The recorder: every trade and every change of the book, day and night | [here](../released/Live/feed/README.md) |
| feed_refill | Fills the holes the recorder left, from the exchange's own daily files | [here](../released/Live/feed_refill/README.md) |
| feed_day_move | Copies a recorded day, proves the copy, and only then frees the space | [here](../released/TestLab/feed_day_move/README.md) |
| feed_cycle_packed_hours | The recorder's hourly upkeep: a packed hour is not copied a second time | [here](../released/TestLab/feed_cycle_packed_hours/README.md) |
| feed_hour_copy_parts_only | Copies an hour of the recorder without the parts that are already stored elsewhere | [here](../released/TestLab/feed_hour_copy_parts_only/README.md) |
| feed_avail_from_archive | When did every recorded hour arrive? Also for hours that are already packed away | [here](../released/TestLab/feed_avail_from_archive/README.md) |
| data_layouts | Which days of a store have the same shape, and which reader opens them | [here](../released/TestLab/data_layouts/README.md) |
| hl_book_merge | Puts sixteen missing days into the stored order book of the second exchange | [here](../released/TestLab/hl_book_merge/README.md) |

## The night: building each day

Chapter 33.

| Tool | What it does | Where |
|---|---|---|
| daily_chain | The machinery of the night: every hour it looks which part of the finished day is missing and starts the next job | [here](../released/Daily_Build/daily_chain/README.md) |
| roster | The week's list of coins: who joins and who leaves, by a written rule | [here](../released/Daily_Build/roster/README.md) |
| downloads | Which raw files of the day are missing on the drives, then their download | [here](../released/Daily_Build/downloads/README.md) |
| hl_download | Fetches the day's files of the second exchange from its public store | [here](../released/Daily_Build/hl_download/README.md) |
| feed_day | Turns the recorder's sealed day into the day files that every other program reads | [here](../released/Daily_Build/feed_day/README.md) |
| build_fill_step | A step of the night: fill the recorder's holes first, build the day after it | [here](../released/TestLab/build_fill_step/README.md) |
| cache_every_coin_zip | Has every coin its trade file of the day from the exchange? Fetches what is missing and checks its sum | [here](../released/TestLab/cache_every_coin_zip/README.md) |
| feed_fill_before_build | Fills the trades the recorder missed from the exchange's own files, before the day is built | older edition of the next two |
| feed_fill_per_coin | The same filling coin by coin, so that it needs far less memory | [here](../released/TestLab/feed_fill_per_coin/README.md) |
| feed_fill_before_build_v1_1 | A trade that came late because the line was slow counts like one that came in time | [here](../released/TestLab/feed_fill_before_build_v1_1/README.md) |
| hl_into_lab_days | Puts the second exchange's parts of the day into the same day folder | [here](../released/TestLab/hl_into_lab_days/README.md) |
| old_day_part_swap | Swaps one part of an old day, only after a comparison allows it | [here](../released/TestLab/old_day_part_swap/README.md) |
| old_day_part_swap_v1_1 | The same swap for a whole row of days, all or nothing | [here](../released/TestLab/old_day_part_swap_v1_1/README.md) |
| day_rebuild | Builds one old day again from better files, in a folder of its own | made for one repair |
| release_name_8digits | A repair: old folders are cleaned up again after the job numbers grew longer | [here](../released/TestLab/release_name_8digits/README.md) |
| volx_dvol_store | A repair: a source that moved is read from its new place | [here](../released/TestLab/volx_dvol_store/README.md) |
| repair_wait_met | A repair waits for a tool: is the tool out now? Said on the day it happens | [here](../released/TestLab/repair_wait_met/README.md) |

## The readings of a day

Chapters 15, 32 and 33.

| Tool | What it does | Where |
|---|---|---|
| layer0 | The first 38 programs of the nightly build | [here](../released/Metric_Production/layer0/README.md) |
| price | Prices in steps of three seconds | [here](../released/Metric_Production/price/README.md) |
| pct | Each reading compared with its own days before | [here](../released/Metric_Production/pct/README.md) |
| x1_chains | The readings built on other readings: costs, volatility, positions, flows | [here](../released/Metric_Production/x1_chains/README.md) |
| lab | Makes the 47 lab readings of a day again, exactly as the night made them | [here](../released/Metric_Production/lab/README.md) |
| bands_min | How unusual is this minute, in bands, for 24 readings that had none | stays at home |
| context_producer | 231 readings of the whole market, every minute | stays at home |
| hl_live_day_tool | The readings of the second exchange for one day | [here](../released/Metric_Production/hl_live_day_tool/README.md) |
| intel_day_tool | What happened in the market on one day, as one table | [here](../released/Metric_Production/intel_day_tool/README.md) |
| register | The list of every reading the night writes, with a card for each | here as [docs/readings](readings/README.md) |
| context_place_fix | A repair: a window must end at its own minute, never after it | [here](../released/TestLab/context_place_fix/README.md) |
| yday_high_fix | A repair: "yesterday" means the full day before | [here](../released/TestLab/yday_high_fix/README.md) |
| swings_order_fix | A repair: the points of a swing in their right order in time | [here](../released/TestLab/swings_order_fix/README.md) |
| feedbook_depth5_gaps | Fills holes in the order book from a second, smaller recording, and marks what was filled | [here](../released/TestLab/feedbook_depth5_gaps/README.md) |

## Is anything missing, is it right?

Chapter 31.

| Tool | What it does | Where |
|---|---|---|
| day_recount | Counts a built day again from the raw trades | [here](../released/TestLab/day_recount/README.md) |
| part_census | Is every part of a day there, and of its usual size? | [here](../released/TestLab/part_census/README.md) |
| line_census | Counts the lines at the source and the lines that arrived | [here](../released/TestLab/line_census/README.md) |
| midnight_gap_check | Does the day begin with a hole at midnight? | [here](../released/TestLab/midnight_gap_check/README.md) |
| btc_catch_rate | How many of the exchange's trades did we really catch? | [here](../released/TestLab/btc_catch_rate/README.md) |
| metrics_complete_check | Is every reading there for every minute, and does every empty cell say why? | [here](../released/TestLab/metrics_complete_check/README.md) |
| row_count | Counts the rows for every value of a column | [here](../released/TestLab/row_count/README.md) |
| row_count_print | The same counts, printed on the screen | [here](../released/TestLab/row_count_print/README.md) |
| compare | Puts two tables side by side and lists every difference | [here](../released/TestLab/compare/README.md) |
| flush_list_check | Checks a list of cases before any study uses it | [here](../released/TestLab/flush_list_check/README.md) |

## Finding what is there

Chapters 7 and 41.

| Tool | What it does | Where |
|---|---|---|
| reading_lookup | Finds a reading by its words or by its code, and prints its card | [here](../released/TestLab/reading_lookup/README.md) |
| reading_finder | For an idea in plain words: every stored reading that could measure it, and why the others cannot | [here](../released/TestLab/reading_finder/README.md) |
| ledger | Writes in any of the lab's lists, and refuses a line that breaks the list's own rules | [here](../released/TestLab/ledger/README.md) |
| idea_pool | One table of all ideas; a card with an empty field is refused, and so is an old idea with nothing new | [here](../released/TestLab/idea_pool/README.md) |

## Nothing from the future

Chapter 38.

| Tool | What it does | Where |
|---|---|---|
| day_guard | Every read of the big table goes through it, and the held-back days stay shut | [here](../released/TestLab/day_guard/README.md) |
| guard_hourly_log | The guard of the held-back days, with one log for each hour | older edition of the next one |
| guard_compact_log | The guard of the held-back days, with one short line for every file it opens | [here](../released/TestLab/guard_compact_log/README.md) |
| cutoff | Cuts the data at many moments: an answer from before the cut may not change | [here](../released/TestLab/cutoff/README.md) |
| open_log | Writes down every file a run opens | [here](../released/TestLab/open_log/README.md) |
| openlog_pack | Packs that log hour by hour, and proves nothing was lost | [here](../released/TestLab/openlog_pack/README.md) |
| openlog_pack_jsonl | Packs the log of opened files, in a simpler format | older edition of the next one |
| openlog_pack_v1_2 | The same packing, which also takes older files and sets unreadable ones aside | [here](../released/TestLab/openlog_pack_v1_2/README.md) |

## Studies and fair tests

Chapters 35 to 42.

| Tool | What it does | Where |
|---|---|---|
| scoring_kit | Is this forecast good? Scored by a form that was fixed before the forecast, with 67 planted mistakes of its own | [here](../released/Lab/scoring_kit/README.md) |
| approval_checks | Four hard checks before a rule is approved: nothing from later, the same at other seconds, still good when late, no cliff | [here](../released/TestLab/approval_checks/README.md) |
| predict_check | Does this reading say anything about what comes next? | [here](../released/TestLab/predict_check/README.md) |
| rule_sweep | Tries many settings of a rule and shows all of them, not only the best | [here](../released/TestLab/rule_sweep/README.md) |
| chance_stability | Is the result better than the same count on random moments? | [here](../released/TestLab/chance_stability/README.md) |
| luck_fdr | Corrects every result for the number of things that were tried | [here](../released/TestLab/luck_fdr/README.md) |
| change_points | Finds the days on which a series began to behave differently | [here](../released/TestLab/change_points/README.md) |
| lead_lag | Which of two series moves first, and by how much | [here](../released/TestLab/lead_lag/README.md) |
| together_check | Do two kinds of event come together more often than by chance? | [here](../released/TestLab/together_check/README.md) |
| echo_share | How much of the activity is only an echo of itself? | [here](../released/TestLab/echo_share/README.md) |
| same_readings | Which readings say the same thing | [here](../released/TestLab/same_readings/README.md) |
| what_matters | Which readings matter, once the copies are counted as one | [here](../released/TestLab/what_matters/README.md) |
| explain_model | Which readings made a model answer as it did | [here](../released/TestLab/explain_model/README.md) |
| sequence_reader_v0_19 | Reads the minutes before a moment as a row of steps | [here](../released/TestLab/sequence_reader_v0_19/README.md) |
| sequence_reader_v0_20 | The same row of steps, with yesterday's levels taken from the repaired table | [here](../released/TestLab/sequence_reader_v0_20/README.md) |
| cost_model | Fee, spread and price impact of every trade | [here](../released/TestLab/cost_model/README.md) |
| perf_report | How did a set of paper trades do? | [here](../released/TestLab/perf_report/README.md) |

## Building tools that can be trusted

Chapters 8 to 11.

| Tool | What it does | Where |
|---|---|---|
| doc_check | Checks that the papers of a tool are complete | [here](../released/TestLab/doc_check/README.md) |
| gate | Nothing passes until every check it needs has a stamped pass | [here](../released/TestLab/gate/README.md) |
| receipt | One short stamp for each check, always in the same shape | [here](../released/TestLab/receipt/README.md) |
| provenance | From which files and by which program every file was made | [here](../released/TestLab/provenance/README.md) |
| passline_ledger | Stamps the pass line before the first run, and counts every try | [here](../released/TestLab/passline_ledger/README.md) |
| planted_errors | Plants mistakes in a table to see whether a check finds them | [here](../released/TestLab/planted_errors/README.md) |
| blind_sheet | Draws cases to be judged by hand, with the tool's answer hidden | [here](../released/TestLab/blind_sheet/README.md) |
| speed_check | Runs small, bigger, bigger, and says how long the full job will take. Made on a Mac: on Linux the memory it reports for a small program is too high | [here](../released/TestLab/speed_check/README.md) |
| job_slow_check | Is tonight's job slower than it usually is? | [here](../released/TestLab/job_slow_check/README.md) |
| layer0_selftest_events | A repair: a test waits for the event it is about, not for a number of seconds | [here](../released/TestLab/layer0_selftest_events/README.md) |

## Live

Chapters 29, 34, 49 and 57.

| Tool | What it does | Where |
|---|---|---|
| live_inputs | Turns the stream into readings every minute | [here](../released/Live/live_inputs/README.md) |
| live_layer | Makes the readings of the history again, live | [here](../released/Live/live_layer/README.md) |
| live_watch | Asks every minute whether the live data is fresh and complete | [here](../released/Live/live_watch/README.md) |
| live_watch_v1_2_6 | The same watch, which now also sees a file that is there but half empty | [here](../released/TestLab/live_watch_v1_2_6/README.md) |
| live_job_alarm | Is each live job's newest minute in time? If not, an alarm goes to the crew and to the phone | [here](../released/TestLab/live_job_alarm/README.md) |
| mac_watchdog | A second computer asks every 30 seconds whether the first one still works | [here](../released/TestLab/mac_watchdog/README.md) |
| input_health | May the program act now? Every input has its own limit for being late, and a refusal always names its reason | [here](../released/Live/input_health/README.md) |
| live_inputs_backlog_jump | Too far behind? Jump to the newest minute, mark what was skipped, never show an old minute as new | [here](../released/TestLab/live_inputs_backlog_jump/README.md) |

## The news

Chapters 28 and 40.

| Tool | What it does | Where |
|---|---|---|
| news_feed | Reads 48 free news sources and notes the second each story first appeared | [here](../released/Live/news_feed/README.md) |
| news_class | Says which coin a story is about, and what kind of story it is | [here](../released/Live/news_class/README.md) |
| news_class_v1_6 | A repair: a line break inside a story must not break the table | [here](../released/TestLab/news_class_v1_6/README.md) |
| news_watch | The news we could already have known at one moment | [here](../released/TestLab/news_watch/README.md) |
| news_drift | How far a coin kept moving after a story | [here](../released/TestLab/news_drift/README.md) |
| news_drift_v1_1 | The same on the real store, with a fair comparison | [here](../released/TestLab/news_drift_v1_1/README.md) |

## The learning loop

Chapters 12, 18 and 41.

| Tool | What it does | Where |
|---|---|---|
| learning_loop | The lab's own learning loop: its roles, rules and prompts, how each part was tried, and what was never proven | [here](../released/Learning_Loop/learning_loop/README.md) |
| loop | Starts a piece of work, catches what it taught, closes it and finds it again | tied to our own computer; for any project: [known.py](../tools/research/known.py) |
| loop_gates | A check before every step of a run, and a pass after it | full of our own runs; for any project: [the keeper](../tools/proc/proc_keeper.py) |
| add_row | Writes a lesson, a result or a try as one checked line, finds what was tried before, and proves that a lesson's check really fires | [here](../released/Learning_Loop/add_row/README.md) |
| classify_line | Reads the verdict on an idea (new, a copy, the mirror of an old one), and never guesses one that is not there | [here](../released/Learning_Loop/classify_line/README.md) |
| close_check | Before a run is closed: is every paper of it there, and did every job end? | full of our own runs; for any project: [check_close.py](../tools/research/check_close.py) |
| pack_check | Checks a brief against ten rules before an agent gets it | full of our own runs; for any project: [check_question.py](../tools/research/check_question.py) |
| pack_template | The form of a brief, to copy and fill in | full of our own runs; for any project: [the empty forms](../work/_template) |
| run_kit | Makes, starts and closes one run of the loop | full of our own runs; for any project: [new_study.py](../tools/research/new_study.py) |
| read_once | A file is read once, and a second time only with a reason | [here](../released/Learning_Loop/read_once/README.md) |
| receipt_num | Seals a number together with the file it came from, so that anybody can check it later | [here](../released/Learning_Loop/receipt_num/README.md) |
| time_log | How long did every step of a task take? | tied to our own computer |
| ops_jobs | The jobs a run asked for: the next free number, the rows of the list, and whether list and jobs agree | [here](../released/Learning_Loop/ops_jobs/README.md) |
| mac_desk | How an agent puts work on the owner's computer | tied to our own computer |

## Trading on paper

Chapter 45.

| Tool | What it does | Where |
|---|---|---|
| paper_trading | The paper-trade referee: works out what each decision would have earned after costs, and refuses whatever needed the future | [here](../released/Live/paper_trading/README.md) |

## The screens

Chapters 48 and 50.

| Tool | What it does | Where |
|---|---|---|
| UI2 | The website and its screens | [here](../released/UI/UI2/README.md) |
| UI_CHAT | A chat over the lab's data that can only read, with a guard at the door and one on every step | [here](../released/UI/UI_CHAT/README.md) |
| screens_phone_check | Opens every screen as a phone and as a computer, and lists what does not fit | [here](../released/TestLab/screens_phone_check/README.md) |
| ui_live_hist_keep_days | The screens keep two days of live history, not more | [here](../released/TestLab/ui_live_hist_keep_days/README.md) |
| public_gate_leak_check | Asks the public site for every page and looks for anything private in the answers | [here](../released/TestLab/public_gate_leak_check/README.md) |

## The disk

Chapters 22 and 30.

| Tool | What it does | Where |
|---|---|---|
| tidy_drive_readers | Which programs still read this folder? | older edition of the next one |
| tidy_drive_readers_v1_1 | A list that only names a folder does not count as its reader | [here](../released/TestLab/tidy_drive_readers_v1_1/README.md) |
| tidy_drive_holes | Does any program still read this folder? It says "unknown" when it could not look everywhere | [here](../released/TestLab/tidy_drive_holes/README.md) |
| tidy_drive_paths | Finds the readers of a folder also when they build its name out of pieces | [here](../released/TestLab/tidy_drive_paths/README.md) |
| tidy_drive_notes_only | After a folder is cleared, only its notes stay | [here](../released/TestLab/tidy_drive_notes_only/README.md) |
| tidy_drive_release_keep | A list of approved folders can say for each one what must stay | [here](../released/TestLab/tidy_drive_release_keep/README.md) |
| tidy_drive_receipts | Every deletion leaves a small receipt, readable even when the program is stopped half-way | [here](../released/TestLab/tidy_drive_receipts/README.md) |
