# ARCHITECTURE: ui_live_hist_keep_days (Builder 8, 2026-12-13; status: BUILT, brought in line with src at B8; not installed)

"Released" means UI2_V2_119, read on 2026-12-12. Every decision's source is the lab owner's ruling 2, testlab/rulings/ui_live_hist_keep_days_2.md (decisions.toml). It repeats the eight points of ruling 1 unchanged, with the same numbers, so "ruling 1, point N" and "ruling 2, point N" are the same point.

## 1. Identity
| field | value |
|---|---|
| tool | ui_live_hist_keep_days: two replacement files for the next UI2 edition |
| version | built, T3, V1 and X1 passed (.keeper/state.json, runs); Scribe gives the edition number at release |
| area | UI |
| owner seat | scribe asked; the test lab builds; Scribe installs |
| reviewers | the keeper's independent reviewer at each step |
| asked by | ASK.md: scribe's request and the lab owner's design, 12 Dec 2026 |
| related | released code/u2_livehist.py, code/u2_settings.py, code/u2_readers/live_hist.py, code/u2_readers/live_trim.py |

## 2. Purpose and scope
- Answers: how many days of the UI's live metric history stay on the drive. An older day is deleted where it would otherwise move to _old.
- Does not: change U2_TRIM_KEEP_DAYS, delete days already in _old, touch the export folders, change a page, or install itself (SCOPE.md).
- Users: the UI2 server's history keeper process, once a UTC day. Scribe decides from it that the history stops growing.
- Done means (ASK.md, Accepted when): after the first day change only today and yesterday stand outside _old, _old has gained no day, the day picker still lists seven days, and the Live chart shows today's and yesterday's new metrics.

## 3. Requirements
| id | the tool must | test kind |
|---|---|---|
| F1 | keep the newest N UTC days counting today, delete older ones, put none in _old (Example 1) | known, recount, property |
| F2 | use 2 when the setting is missing, wrong or below 2 (Example 2) | known, planted |
| F3 | never touch a day in _old by this setting; refuse a history folder that is _old (Example 3) | planted |
| F4 | delete nothing when live_keeper_only says no; such a keeper moves days as the released one does | planted |
| F5 | delete only real folders named day= and a true calendar day, directly under the history folder | planted |
| F6 | leave a day holding unknown files (SKIP_UNKNOWN) and a day keep_once would make again (WAIT_EXPORT) | planted |
| F7 | log the daily step with day and size; a failed delete is logged and never stops the keeper | known, planted |
| F8 | let the server start with the new key, with a wrong value of it, and without it; the released loader is shown to refuse the key | known, planted |
| F9 | delete an older day that is also in _old only outside _old, and name both in the log | planted |
| N1 | one day change under 5 s (ASK.md, Speed budget) | speed |
| N2 | leave every other released behaviour of the two files as it is | recount against the released files |

Constraints: Python 3.11 (released settings file), so shutil.rmtree without its onexc argument. Rules R3, R6, R7, R9, R12, R13, R15; R3's exception is the settings file and the log, which the design names.

## 4. Context
```
 ui2_settings.json -> u2_settings.py -> U2_* environment -> u2_livehist.py -> history folder, hist_moves.log, hist.json
 export stores (inputs, coin, ctxm) -> keep_once (released) -> history folder -> Live chart (released reader)
```
| neighbour | direction | what passes |
|---|---|---|
| UI2 server | in | starts the keeper, touches hist.asked |
| live_hist.py | called | STORES, keep_once, move_old |
| live_trim.py | called | live_keeper_only, trim_hist_old, trim_cache, MIN_KEEP and its day, age, size and content checks |

## 5. Data
| input | setting key | format | read how |
|---|---|---|---|
| days to keep | U2_HIST_KEEP_DAYS | text in the settings file, whole number | from the environment at each trim; the settings file is loaded once, when the server starts |
| history folder | U2_LIVE_HIST | day=YYYYMMDD/STORE/ with COIN.bin, codes.tsv, words.tsv, state.json | the trim reads names and file sizes only |
| export stores | U2_LIVE_INPUTS, U2_LIVE_COIN, U2_LIVE_CTXM | day=YYYYMMDD folders of parquet hours | the trim reads folder names only |

| output | where | format |
|---|---|---|
| history folder | U2_LIVE_HIST | older day folders gone |
| log | DIR/hist_moves.log | one line per daily step, added at the end |
| state | DIR/hist.json | released fields, unchanged |

Time: the UTC day in the folder name decides, against the UTC clock; file times are never used. No value is read, so nothing can look ahead.

| case | word written |
|---|---|
| nothing older | deleted nothing |
| the day is also in _old | deleted day=YYYYMMDD and its size, then: left _old/day=YYYYMMDD |
| unknown content | left day=YYYYMMDD SKIP_UNKNOWN |
| keep_once would make it again (looked at before the content) | left day=YYYYMMDD WAIT_EXPORT |
| delete raised an error | left day=YYYYMMDD FAILED and the error name |

Form of the line: the deleted days with their sizes, joined by a comma, then "; left " and the days left, joined by a comma.

## 6. Design
### 6.1 Layers and components
| file | function | its job | calls |
|---|---|---|---|
| src/u2_settings.py | load (home_path and apply_once as released) | the released loader; U2_HIST_KEEP_DAYS (named HIST_KEEP) joins OPTIONAL; for this key alone a bare JSON whole number is taken as text and any other non-text or empty value is left out | json, os |
| src/u2_livehist.py | utc_now, add_log | the time stamp; lines added to hist_moves.log | time |
| src/u2_livehist.py | keep_days | environment value to a whole number, at least live_trim.MIN_KEEP | none |
| src/u2_livehist.py | days_made_again | the two newest day names of each export store, chosen as keep_once chooses them; a missing store gives none | live_hist.STORES |
| src/u2_livehist.py | older_days | the real folders with a true day name directly under the history folder, as old as the days kept or older, oldest first | live_trim _is_day, _age |
| src/u2_livehist.py | trim_hist | history folder, today, days to keep, days to wait for, and for a later pass only the days asked; gives one result per older day (day, bytes, word) | older_days, live_trim _hist_day_ok, _size, shutil.rmtree |
| src/u2_livehist.py | trim_line | results to the one log line | utc_now |
| src/u2_livehist.py | day_step | the once-a-day step: delete, or the released move; gives the days that wait | live_keeper_only, move_old, trim_hist, trim_line |
| src/u2_livehist.py | waiting_step | each later pass: the days whose wait has ended | days_made_again, live_keeper_only, trim_hist, trim_line |
| src/u2_livehist.py | trim_once | the released trims of _old and the Live cache, same result; it writes through add_log | live_trim |
| src/u2_livehist.py | main | refuses an _old folder, makes the folders, takes the lock | serve |
| src/u2_livehist.py | serve | the released loop; only the once-a-day step and the later look at waiting days are new | keep_once, day_step, waiting_step, trim_once |

### 6.2 The once-a-day step
1. When the UTC day differs from the last one handled (also at each process start, as released), ask live_keeper_only.
2. Not allowed: released move_old and its released log line. Go to 5.
3. Allowed: list names directly under the history folder. Leave a link, a name that is not a true day, today, yesterday and every day within the days kept.
4. For each older day, oldest first: WAIT_EXPORT if keep_once would make it again; SKIP_UNKNOWN if the released content check fails; else take its size and delete the folder; a folder of the same name in _old is left and named in the log. Write the log line.
5. Run the released trim_once for _old and the Live cache.
6. Days on WAIT_EXPORT are looked at again on each later pass, by names only. When the wait of a day ends, live_keeper_only is asked again and the day goes through point 4 and is logged. A day left as FAILED or SKIP_UNKNOWN is looked at again only at the next day change or start.

### 6.3 Quantity register
| quantity | defined in | unit |
|---|---|---|
| age of a day | live_trim (released) | UTC days |
| size of a day | live_trim (released) | bytes; GB in the log = bytes / 1e9 |

### 6.4 Processes and limits
One process, no threads, one per history folder by the released file lock. It ends as released, when nobody asked for 1800 s.

### 6.5 Errors and exit codes
| situation | what happens | exit |
|---|---|---|
| history folder is _old, links resolved | REFUSED on stderr before any read, write or folder made | 2 |
| wrong arguments | released usage line | 2 |
| another keeper holds the lock | ends, as released | 0 |
| a delete fails | FAILED in the log; the other days and the loop go on; tried again at the next day change or start | none |

### 6.6 Speed, same output, extension
Names are listed once per daily step and each older day's files are sized once. Days are handled in name order, so the same folder gives the same result. Another number of days or another folder is a setting, not code.

## 7. Interfaces
| command | does | writes | exit |
|---|---|---|---|
| python3 -B src/u2_livehist.py --serve DIR | the released keeper loop with the new daily step | history folder, DIR | 0 or 2 |

The card's command (answers.toml, word for word):
```
python3 -B src/u2_livehist.py --serve DIR (the released command and argument, nothing new to type). DIR is the keeper's run folder (hist_moves.log, hist.json, hist.asked). src holds the next edition's replacement of two released files, same names, same use: u2_livehist.py (the once-a-day step) and u2_settings.py (the settings loader). u2_settings.py must change because the released loader refuses any key it does not list (SETTINGS_UNKNOWN_KEY), so the new key alone would stop the UI server from starting. Every other module (u2_readers/live_hist.py, live_trim.py, live_rows.py) is the released one, unchanged: in the installed edition it lies beside the file, and in the lab the released code folder comes in through PYTHONPATH, so no machine path is in src (R13). As today: one keeper per history folder (the lock), and the process ends by itself after a pass when DIR/hist.asked is missing or older than 1800 s, so on a scratch copy one call is one pass. Inside, the once-a-day step is one function that takes the history folder, today (text YYYYMMDD) and the days to keep, as the released move_old does, so a test can walk it over midnight; the command itself has no date argument and always uses the UTC clock. Exit 0 as today. Exit 2, REFUSED on stderr, when U2_LIVE_HIST is itself a folder named _old (links resolved): nothing is read, made, moved or deleted (Example 3).
```
The "one function" of that text is trim_hist; it also takes the days to wait for.

Read by others: DIR/hist.json, unchanged. The log's word changes from moved to deleted for the live keeper. TOOL.json: N/A, the UI2 edition has its own files.

## 8. Implementation
- Standard library only in the two files (fcntl, json, os, shutil, sys, time), plus the released live_hist.py and live_trim.py.
- No machine path in src; the released modules lie beside the file once installed, and come through PYTHONPATH in the lab.
- Copies: both files start from the released ones of the same name; the differences are sections 6.1 and 6.2 only. No helper of live_trim.py is copied; four private ones are called (_is_day, _age, _hist_day_ok, _size).

## 9. Where everything is placed
| what | where |
|---|---|
| code | testlab/tools/ui_live_hist_keep_days/src/u2_livehist.py and src/u2_settings.py |
| tests | testlab/tools/ui_live_hist_keep_days/tests: test_ui_live_hist_keep_days.py (T2), test_extra_lines_and_faults.py and test_extra_temp_name.py (T3) |
| judge on real days | testlab/tools/ui_live_hist_keep_days/judge/recount_real.py (V1) |
| in the next edition | code/u2_livehist.py and code/u2_settings.py, placed by Scribe |

## 10. Settings
| key | meaning | example | required |
|---|---|---|---|
| U2_HIST_KEEP_DAYS | UTC days of history kept, counting today, at least 2 | "2" | no; 2 is used |

It goes under "paths" in settings/ui2_settings.json. Unknown keys are still refused by the loader, as released.

## 11. Running it on the Mac
No runner job: the UI2 server starts the keeper. The restart on a new edition is Scribe's, by the release procedure.

## 12. Tests
- The tester wrote them at T2, before the code, and added to them at T3. Made-up history folders with 1, 2, 3 and 10 days, walked over midnight UTC, with a copy of the settings.
- Proof of meaning: after each made-up day the folders left equal a separate recount of the newest N days, and _old is unchanged by the setting.
- Real case: names and sizes of the real history, read only, and one real day checked to be still in the export folders. No test deletes in the real folder.
- Settings proof (ruling 2, point 8): the server is started once on a copy of the settings with the key, and the released loader is shown to refuse the same copy. That test also accepts a server that loaded its settings and was then refused its port by the sandbox.
- Change gate: with the live keeper refused, the result equals the released keeper's.

Results (.keeper/state.json, runs):
- Proven at T3, receipt receipts/receipts.parquet: every test passed, every line of the two files is run by a test (206 of 206), and of 60 planted faults 1 survived, named with its reason (x_trim_once__mutmut_41, same behaviour).
- Proven at V1, receipt receipts/receipts.parquet: score 1.0000 on 20261211 and 1.0000 on 20261212. The days were scratch copies of the real names and sizes, with the clock set by the judge.
- X1: the trial by a fresh agent failed at 01:29Z on 13 Dec 2026, because three commands were refused before they started, and passed at 01:36Z after ruling 3 gave the trial its settings and the released code. Nothing in the tool changed between the two.
- Not seen yet: a day change on the installed server with the real history.

## 13. Release and install
1. Scribe copies the two files into the next edition, adds the key to its settings file and to the example settings file, and tests it.
2. u2_livehist.py, u2_settings.py and the key are released together: the released loader refuses the key and the server would not start.
3. Way back to UI2_V2_119: first take the key out of the settings file, then switch. The edition's README and CHANGELOG say so. Days already deleted are not restored by this.

## 14. Operations
| failure | how it is seen | what to do |
|---|---|---|
| a day stays | SKIP_UNKNOWN, WAIT_EXPORT or FAILED in hist_moves.log | look in the folder; for WAIT_EXPORT look at the live layer's export |
| nothing is ever deleted | "trim off" and its reason in hist_moves.log | look at U2_TRIM_KEEP_DAYS and the Live cache path |
| drive missing | the keeper's released behaviour | as today |

## 15. Safety
- It deletes for good, with no hold. The guards are: the live keeper only, direct day folders only, no links, never today or yesterday, never _old, never unknown content.
- The deleted day is a display copy made from the export folders (lab owner, ASK.md, Meanings decided). The tool does not check the export before it deletes; the proof checks one day.

## 16. Documents of the tool
SCOPE.md, ASK.md, answers.toml (contract), decisions.toml, and this file. The edition's README and CHANGELOG are Scribe's, with the way back of section 13.

## 17. Decisions
| id | decision | other option | why |
|---|---|---|---|
| D1 | at least 2 days kept, 2 when missing or wrong | refuse a wrong value | the design says 2 |
| D2 | delete only direct day folders, live keeper only | every keeper | a test server must not delete |
| D3 | a keeper that may not delete still moves, as released | it moves nothing | the design says it does what today's does |
| D4 | _old is never touched; a history folder that is _old is refused | empty _old at first start | Example 3 |
| D5 | an older day also present in _old is deleted outside _old only | leave it for good, as move_old does | only two days may stand outside _old |
| D6 | wait while keep_once would make the day again | delete at once | a deleted day would come back and be read again whole |
| D7 | leave a day with unknown content | delete it | the _old trim does the same today |
| D8 | u2_settings.py, the code and the key are released together; a rollback takes the key out first | release the key alone | the released loader refuses an unknown key |

Source of D1 to D8: ruling 2, points 1, 2, 4, 3, 5, 6, 7 and 8 in that order.

## 18. Words used
| word | means |
|---|---|
| history folder | the folder in U2_LIVE_HIST |
| live keeper | the keeper process for which live_keeper_only gives a number |
| older day | a UTC day whose age in days is equal to or above the days kept |
| export store | one of the folders in U2_LIVE_INPUTS, U2_LIVE_COIN, U2_LIVE_CTXM |

## 19. Risks, open questions, what to revisit
| item | kind | who |
|---|---|---|
| while the live layer stands still, D6 can hold more than two days, with no growth | risk | testlab |
| a crash can leave state.json.tmp in a store folder; the released content check calls it unknown, so that day would stay | risk | testlab |
| D6 comes from reading keep_once; it is tested with planted export days (T2) and in V1, and was not seen on the live server | risk | Scribe, at the first day change |
| a delete that fails halfway leaves part of a day: the log says FAILED without a size, and the rest is tried at the next day change or start | risk | Scribe, from hist_moves.log |
| the code calls four private helpers of live_trim.py; an edition that renames one breaks the keeper | risk | Scribe, when live_trim.py changes |

## 20. Release checklist
- [x] every section true to the code (B8, read against src by the builder)
- [x] every requirement of section 3 has a passed test (T3)
- [x] planted faults caught: 59 of 60, the other named with its reason (T3)
- [x] speed under 5 s (T3, test_speed_one_day_change_under_5_s)
- [x] one real day found in the export folders (V1, the coin export, both days)
- [ ] key and code installed together (Scribe)
- [ ] README and CHANGELOG of the edition hold the way back of section 13 (Scribe)
- [ ] "Accepted when" of ASK.md seen at the first day change after the release (Scribe)
