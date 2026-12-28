# Design: sequence_reader_v0_20

## Request
REQUEST.md of the lab owner for Sleuth (STRATEGY), 09 Dec 2026 14:25Z.

## Closest existing tool
sequence_reader_v0_19 (${HOME_DIR}/volat_release/TestLab/sequence_reader_v0_19/current), which runs sequence_reader_v0_18
(${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/sequence_reader_v0_18). It cannot do the job: its sources are fixed in v0_14/v0_15.

## Reuses
| what | absolute path | used for |
|---|---|---|
| reader v0_18 code | ${HOME_DIR}/dev/AI_Trading_Team/testlab/tools/sequence_reader_v0_18/src | copied; only three paths and four signs change |
| reader v0_19 wrapper | ${HOME_DIR}/volat_release/TestLab/sequence_reader_v0_19/current/src/sequence_reader_v0_19.py | LEGS3 and TEXT3, run on v0_20's tables |
| day guard | ${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py | every read (open_numbers per allowed coin-day) |
| fixed levels | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/REGFIX_C11_V0_1 | TODAY/YDAY high and low |
| fixed swings | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/SWINGS_V0_2 | swing points |
| fixed context | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/CONTEXT_V0_2 | place in the range at minute t |

## Steps inside the tool
1. copy v0_18's modules; in v0_14 read LEVELS from REGFIX (all four signs +1), SWINGS from SWINGS_V0_2, CONTEXT from CONTEXT_V0_2 -> same tables as v0_18
2. a NaN level is skipped as v0_18 skips a NaN register value -> no line for a level not known
3. v0_19's LEGS3/TEXT3 on v0_20's tables -> same files as v0_19, tool name and def hash of v0_20

## Generic
- Can vary: any coin of guard_v9g.COINS, any allowed day and minute.
- Proven by: 30 random allowed coin-days, lines not from the three sources byte for byte the same as v0_19.

## Never recompute
- REGFIX, SWINGS_V0_2, CONTEXT_V0_2 and every other number edition: read as stored.

## Rules that apply
R3 R6 R7 R9 R12 R13 R15 R15b.

## Speed budget
Read and write as fast as possible; read the data once; parquet only (rules R15, R15b).
- Reads: as v0_18, each source once per call, only the named columns.
- Kept and reused: nothing new.
- Shared work computed once: as v0_18.
- Writes: as v0_19.
- One unit (one coin, one minute read): as v0_19 (seconds); full: Sleuth's rebuild of search-day pictures, 45 minutes. Limit: no slower than v0_19 by more than 10 percent.

## Meanings decided
| question | decision | source |
|---|---|---|
| sign of REGFIX levels | (level - close)/close*100 for all four; no negation | testlab/tools/yday_high_fix/answers.toml claims; lab owner check 14:18Z |
| previous day not allowed | level not known, left out; old REG never used | lab owner ruling for Sleuth Q1, 09 Dec 14:19Z |
| row t = 00:00:00 | belongs to the previous day (t is a minute END) | ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/HOW_TO_READ_THE_MAIN_TABLE.md line 54 |
