# THE VALUE AUDIT: its home

Every number the volat-agent record uses is checked here, one metric group at a time, from the raw data to its meaning, by script. The rules are the skill **volat-value-audit** (the live edition in the owner's account; the proposed editions are kept in `skill/`). PAPER F258: nothing trades.

## How to call it
From this folder (`TradingPlatform_repo/volat-agent/forensics/testbed/value_audit`):
- `python3 audit.py <command> [args]`: runs the CURRENT edition of the tool (`CURRENT.txt`, its sha16 checked first).
- `python3 audit.py status BTC`: the newest result of every step for a group, with its verdict line.
- `python3 audit.py where`: what is in each folder.

## The steps (the order the owner set on 3 Oct: meaning comes right after the rewrite)
| Step | What it proves | Command | Results in `registers/` |
|---|---|---|---|
| 1 the list | one definition: the same code, over its whole call closure, made the value on every record day | `audit.py step1 --group BTC` | `AUDIT_STEP1_<group>_V<n>` |
| 2 the source is real | the raw files equal the build receipts; every gap named (FILE HOLE, DEPTH OUTAGE, SOURCE OUTAGE) | `audit.py step2 --symbol BTCUSDT --streams quotes,book_ticker,trades --first 2026-07-19 --last 2026-09-20`; `audit.py recorder --symbol BTCUSDT --day <D>` | `AUDIT_STEP2_*` |
| 3 worked by hand | at chosen fires every value worked again from the raw rows | `audit.py step3 --day <D> --pid '<COIN\|second\|SIDE>'` | `AUDIT_STEP3_*` |
| 4 the rewrite | every value at every minute and fire reproduced, with its age and stale share; the time stamps checked | `audit.py step4 --day <D>` per day, then `python3 code/step4_summary_v2.py` | `AUDIT_STEP4_*` |
| 5 meaning | each value produces what it is supposed to: the 7 lines of its card, each tested (A response to known changes, B the yardstick, C the fifths and floors, D chance, the quirks measured) | `audit.py meaning --part response --every 60 --first <D> --last <D>` (A); `--part minutes` (the day files), `--part yardtest` (every yardstick tested before it judges), `--part yardproof` (the one yardstick function proved), `--part truth` (B, C, the quirks), `--part chance` (D), `--part cards` (every card line's verdict) | `AUDIT_MEANING_*`; the cards in `cards/` |
| 6 time and as-of | the planted future: nothing reads ahead | to be written | |
| 7 live parity | live computes the same value on its own clock | to be written | |
| 8 stale and late data | blank is never zero; stale marked; the drift curves for the owner's maxima | to be written | |
| 9 bands and floors | from the right population, as-of | to be written | |
| 10 alignment | each minute and fire gets the value of its own moment | to be written | |
| 11 every use | every label and chain that reads the group, rebuilt | to be written | |
| 12 enough data | enough independent cases against chance | to be written | |
(Before 3 Oct 08:2xZ the steps were numbered with meaning as 7 and time and as-of as 5: board rows of that morning use the old numbers.)

## Where things are
- `code/`: every edition of the tool (`value_audit_v<n>.py`, a new edition is a new file, never edited; the current one in `CURRENT.txt`) and `step4_summary_v2.py` (v1 read the old folder).
- `registers/`: every result, each with its sha16 inside or beside it; never written over.
- `cards/`: the meaning cards (`MEANING_CARDS_<group>_V<n>.md`): per metric its intent, recipe, expected response, yardstick, quirks, chance and thresholds.
- `FIXES_FOR_FINAL_EDITION.tsv`: every fix the audit finds, for the ONE final edition that rebuilds every day once, after the market and the coin layers are audited (the owner, BOARD 5656). Edited only with a twin first.
- `skill/`: the skill editions as proposed.
- Outside this folder: the record `forensics/tardis1_20260910/out/l1/<D>/`; the module editions `forensics/judge1_20260906/work/words_frozen_*/`; the raw Tardis store `$HOME/mnt/Expansion/volat_archive/pulled_20260910_eramap/tardis/`; the canonical hole tool `forensics/tools/holes_v<n>.py` (TARDIS); the metrics table `testbed/e1_market_weather/E1_MEASURES_V2.tsv`.
- Moved here on 3 Oct from `testbed/e2/code` and `testbed/e2/registers` (each old folder keeps `MOVED_TO_VALUE_AUDIT.md`, the list).

## Status
- BTC (18 metrics): 1 ✅ 18 of 18 one definition (V8); 2 ✅ (V3: holes on 4 days); 3 ✅ 252 of 252 at 14 fires (V6); 4 ✅ 1,542,150 values, 0 differences (V9); 5 ✅ (CARDS V17): THE YARDSTICK TEST (YARDTEST V17): 16 of 16 main yardsticks qualify, the efficiency ratios now against the same ratio on 1-min closes (R2 kept as a rough check; it measures straightness, a neighbour idea), 3 on a named cross cadence; btc_day owed; dvol has no same-idea yardstick; the one yardstick function proved on 1,323 of 1,323 arrays. THE CARDS: 1 intent 18 of 18; 2 recipe 18 of 18; 3 response 14 PASS, 2 SHORT (er_2h, vel under chop at size 10), 2 not tested (btc_day owed, dvol); 4 yardstick 18 of 18 at the proposed bars; 5 quirks measured; 6 chance 13 AT, 3 BELOW; 7 the fifths rise 18 of 18. The cards V4 (cadence, scale and the tested yardstick for every metric). Owed: btc_day in parts A and D and its yardstick test. THE BARS ACCEPTED by the owner (3 Oct 09:3xZ): identity 0.999, same idea 0.80, a rough check 0.30.

## Laws
Never rm (a quarantine by `mv -n`); twin before any edit (`cp -n f f.v_<sha16>`); a new tool edition is a new file name; a register is never written over; time in UTC from `date -u`; device calls under 180 s, one thread, nice 15; never read the feed SSD of a day not yet moved; never print a key or token; nothing pushed to GitHub without the owner's word.
