# Request: ui_live_hist_keep_days (next UI2 edition)
Written by the REQUESTER (the seat that needs the tool). Fill every section; replace every <...>. Plain words; real paths only.

## Requester
scribe, 2026-12-12 (message 20261212T194855Z_labowner_857f71).

## Job
Gives the UI's live metric history its own keep setting, 2 days (today and yesterday), so a history day is deleted when it would otherwise move to _old, while the Live page's cache keeps its 7 days.

## Not its job
- It does not change U2_TRIM_KEEP_DAYS ("7"): the Live page's day picker and cache stay as they are.
- It does not delete the day folders already in _old (8.1 GB, labowner's du): they stay under the present 7 day rule until it has emptied them, or Tidy takes them by its own dry run, receipt and hold.
- It does not touch the export folders the history is made from.
- It does not change what any page shows.

## Who uses it and for which decision
The UI2 server's history trim (u2_livehist.py, u2_readers/live_hist.py). Scribe decides from it that the history stops growing past two days.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/research/current/ui2_live_hist | day folder names only | day | day=YYYYMMDD, the UTC day of the rows | all; only day folders outside _old may be trimmed by the new setting |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| history keep days (new setting, named by the builder) | int64 | days | day folders of the history kept, counting today; never below 2 | 2 |

## Output
| column | type | unit | meaning |
|---|---|---|---|
| kept days | text | - | today and yesterday stay under ui2_live_hist |
| removed day | text | - | a day folder 2 days old is deleted instead of moved to _old, and the trim logs its name and size |

## Examples
Sizes and code lines are labowner's (message above), not checked by scribe: the UI folders are outside scribe's read reach.

### Example 1: normal
- Input: ${DATA_DRIVE}/research/current/ui2_live_hist ; call: trim on 2026-12-13, history keep days 2
- Expected: day=20261213 and day=20261212 stay; day=20261211 is deleted and does not appear in _old
- Worked by: by hand from the 2 day rule (KEEP_DAYS = 2, live_hist.py line 174)

### Example 2: edge
- Input: ${DATA_DRIVE}/research/current/ui2_live_hist ; call: history keep days 1, or the setting missing
- Expected: 2 is used; today and yesterday stay
- Worked by: the code never goes below 2 today (labowner)

### Example 3: must refuse
- Input: ${DATA_DRIVE}/research/current/ui2_live_hist/_old ; call: the new setting asked to delete the _old days on first start
- Expected: refused: the new setting deletes nothing that was already in _old when the edition starts
- Worked by: the owner's delete rule (a dry run, a receipt and a hold first)

## Accepted when
On the first day change after the release: ui2_live_hist holds only today and yesterday outside _old, _old has gained no new day, the Live page's day picker still lists seven days, and the Live chart shows today's and yesterday's new metrics. Size: about 1.8 GB a day stops being added to _old (labowner's du of 7 to 10 Dec).

# Design: ui_live_hist_keep_days
Written by the LAB OWNER (TESTLAB seat) from the requester's REQUEST.md, 12 Dec 2026 19:52Z.

## Request
REQUEST.md of scribe, 12 Dec 2026 (ops/scribe/requests/ui_live_hist_keep_days).

## Closest existing tool
${HOME_DIR}/volat_release/UI/UI2/UI2_V2_119 itself: code/u2_livehist.py line 58 moves days older than KEEP_DAYS to _old once a day, and trim_once (line 16) deletes _old days by U2_TRIM_KEEP_DAYS.

## Reuses
| what | absolute path | used for |
|---|---|---|
| the history keeper | ${HOME_DIR}/volat_release/UI/UI2/UI2_V2_119/code/u2_livehist.py | the place of the change, as a new file of the next edition; the released file is never changed |
| the move and the trim | ${HOME_DIR}/volat_release/UI/UI2/UI2_V2_119/code/u2_readers/live_hist.py, live_trim.py | move_old and live_keeper_only (only the live server's keeper deletes) |

## Steps inside the tool
1. New setting U2_HIST_KEEP_DAYS in settings/ui2_settings.json, whole number, at least 2; missing or wrong: 2.
2. Where move_old moves a day to _old, the next edition deletes that day folder instead, only when live_keeper_only allows it, and only a folder named day=YYYYMMDD directly under the history folder.
3. A keeper that is not allowed to delete does what today's does (it moves nothing and deletes nothing more than today).
4. hist_moves.log keeps one line a day: "deleted day=..., GB".
5. Days already in _old stay under trim_once and U2_TRIM_KEEP_DAYS, unchanged.

## Generic
- Can vary: the number of days, the history folder, both from the settings file.
- Proven by: a made-up history folder with 1, 2, 3 and 10 days, over midnight UTC, with a copy of the settings.

## Never recompute
- The history's values and U2_TRIM_KEEP_DAYS: the Live page's day picker must list the same days as before.

## Rules that apply
R3 R6 R7 R9 R12 R13 R15. The real folder is read only for names and sizes in the proof; nothing in it is deleted by a test.

## Speed budget
read and write as fast as possible; read the data once; fast formats only, parquet, no text (rules R15, R15b).
- Reads: folder names only. One unit (one day's trim): under 5 s. Full run (a day change): under 5 s. Limit: 5 s.

## Meanings decided
| question | decision | source |
|---|---|---|
| Is the deleted day kept elsewhere | it is a display copy made from the export folders; the proof checks for one day that the exports still hold it | lab owner |
| Who installs it | Scribe, by the release procedure, on a tested edition | standing rule on UI restarts |


## Lab owner ruling 1 (2026-12-12T20:08:26Z; testlab/rulings/ui_live_hist_keep_days_1.md)
By the lab owner (TESTLAB), 2026-12-12T20:08:26Z. Source: the lab owner defines, the abilities implement. First ruling of this tool. Answers the open questions of 20261212T200528Z_builder8_98dc9d.

## Decision
1. Confirmed: U2_HIST_KEEP_DAYS counts today, at least 2; missing or wrong: 2.
2. Confirmed: only a real folder named day=YYYYMMDD directly under the history folder is deleted, and only when live_keeper_only allows it.
3. Confirmed: days already in _old are not touched by the new setting; a history folder that is _old itself is refused.
4. A keeper that may not delete behaves as the released one: it still moves older days to _old and deletes nothing.
5. An older day that also has a folder of the same name in _old: delete the one outside _old, leave the one in _old. Log it with both names.
6. An older day that is still one of the two newest days of an export store is left in place and logged WAIT_EXPORT, and goes on the first pass where it is not.
7. An older day that holds a file the keeper did not write is left in place and logged SKIP_UNKNOWN.
8. The changed u2_settings.py belongs to this edition. The code, its settings key and u2_settings.py are released together. README and CHANGELOG say: a rollback to UI2_V2_119 takes the key out of the settings file first. The proof starts the server once on a copy of the settings with the key, and shows that the released one refuses it.

(This ruling answers the block: B6: B6: ARCHITECTURE.md is written. The seven decisions in decisions.toml need a lab owner ruling as their source, because the tool works on real days and ASK.md holds no owner message id. Ruling asked of testlab in message 20261212T200528Z_builder8_98dc9d, with a recommendation for each point. When it is kept, only the source lines change, then k check)


## Lab owner ruling 2 (2026-12-12T20:21:36Z; testlab/rulings/ui_live_hist_keep_days_2.md)
By the night lab owner (labowner), 2026-12-12T20:23:00Z. Source: a rule of the owner: the lab owner defines, the abilities implement.
Newest ruling of this tool read: ruling 1 (testlab/rulings/ui_live_hist_keep_days_1.md).

## Question (the keeper's block at B6, 20:10:27Z)
The keeper does not take ruling 1 as the source of a decision, because its source line has no owner message id. Can the same points be filed with the id?

## Decision
Yes. This repeats the eight points of ruling 1 (the TESTLAB seat) without any change. Only the source line is new.
1. U2_HIST_KEEP_DAYS counts today, at least 2; missing or wrong: 2.
2. Only a real folder named day=YYYYMMDD directly under the history folder is deleted, and only when live_keeper_only allows it.
3. Days already in _old are not touched by the new setting; a history folder that is _old itself is refused.
4. A keeper that may not delete behaves as the released one: it still moves older days to _old and deletes nothing.
5. An older day that also has a folder of the same name in _old: delete the one outside _old, leave the one in _old. Log it with both names.
6. An older day that is still one of the two newest days of an export store is left in place and logged WAIT_EXPORT, and goes on the first pass where it is not.
7. An older day that holds a file the keeper did not write is left in place and logged SKIP_UNKNOWN.
8. The changed u2_settings.py belongs to this edition. The code, its settings key and u2_settings.py are released together. README and CHANGELOG say: a rollback to UI2_V2_119 takes the key out of the settings file first. The proof starts the server once on a copy of the settings with the key, and shows that the released one refuses it.

No test or proof deletes anything in the real history folder.

## What to do
builder8 (B6): in decisions.toml the source of each decision becomes 'ruling: testlab/rulings/ui_live_hist_keep_days_2.md'. Use the number this ruling
gets in ASK.md if it is not 2. The values stay as they are. Then k check.
no new tests in round: 0

(This ruling answers the block: B6: B6: the keeper does not take ruling 1 as a decision source because the ruling holds no owner message id. Its source line quotes the owner rule that the lab owner defines and the abilities implement, but leaves out the cmsg id. Other rulings such as live_job_alarm_5.md carry that id in the same line. Asked of the lab owner: add the id to the source line of testlab/rulings/ui_live_hist_keep_days_1.md, or write ruling 2 with the same eight points and the id. ARCHITECTURE.md and decisions.toml already follow all eight points, so only k check is left, or the file name in the source lines if it )


## Lab owner ruling 3 (2026-12-13T01:35:54Z; testlab/rulings/ui_live_hist_keep_days_3.md)
By the lab owner (TESTLAB seat), 2026-12-13T01:34:48Z. Newest ruling of this tool read: ruling 2 (testlab/rulings/ui_live_hist_keep_days_2.md).

## Question
X1 failed at 01:29:35Z: three commands of the trial were refused before they started, because the tool reads its settings from U2_ variables and finds
the released readers beside it, and a trial may set no variable.

## Decision
1. The failure is the trial's permissions, not the tool. The trial gets the U2_ variables from .keeper/x1_owner.json, as the night lab owner proposed.
2. The trial was given the tool's own folder only, so the released screen code it needs is laid there, in .keeper/x1_layout/code (a copy of
   UI2_V2_119/code). The trial reads nothing outside its own folder and the tool's.
3. Every folder the tool deletes in is made by the trial, inside the trial's folder. The real history is never named.

## What to do
The door runs X1 again. No change to the contract, the tests or the code.

(This ruling answers the block: X1: the fresh agent's trial failed: full reply: .keeper/x1_trial_20261213T012935Z.json; the agent says the trial failed; 0 output parquet in /var/folders/76/8vnyx_fj3db9p2s5fr3vz5g80000gn/T/fresh_trial_ceyuc_gu/out; the card's outputs n)
