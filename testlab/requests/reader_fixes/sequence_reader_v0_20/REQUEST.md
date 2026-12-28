# Request: sequence_reader_v0_20

## Requester
Lab owner for Sleuth (STRATEGY), 09 Dec 2026 14:25Z. Priority 1. The three reader fixes of
${DATA_DRIVE}/LAB_DATA/SEATS/STRATEGY/READER_ISSUES_20261209.md (issues 1-3) are new number editions; the reader must read them.

## Job
sequence_reader_v0_18 (and v0_19, which runs it) with three sources swapped, nothing else:
1. LEVELS: TODAY_HIGH/LOW and YDAY_HIGH/LOW from numbers/REGFIX_C11_V0_1/<COIN>.parquet (columns C11.S01, C11.S02, C11.S06,
   C11.S07) instead of numbers/REG_<UNIT>. REGFIX's sign: every column is (level - close)/close*100, so a low below the close is
   NEGATIVE; v0_14 line 100 negates S02 and S07 for the old REG: with REGFIX all four use sign +1.
   NaN in REGFIX (previous day not allowed, its "why" column says so) means the level is not known: it is left out, never filled.
   The other REG columns (NAUTILUS.S09, D3.S09, D3.S10) still come from REG_<UNIT>.
2. SWINGS: numbers/SWINGS_V0_2/<COIN>/SWINGS_NUM.parquet instead of SWINGS_V0_1 (same columns).
3. CONTEXT: numbers/CONTEXT_V0_2/<COIN>/price_picture.parquet instead of CONTEXT_V0_1 (same columns; place at minute t).
The run is a new tool sequence_reader_v0_20 (v0_18's code copied with the swaps) plus the v0_19 wrapper's LEGS3/TEXT3 on top;
v0_18 and v0_19 stay as they are.

## Not its job
No change to words, sizes, chains or any rule of the reader. No change to the number editions.

## Who uses it and for which decision
Sleuth rebuilds the search-day pictures and words from it (45 + 2 minutes) for the strategy cases.

## Data it reads
| path (absolute, as stored) | columns used | unit | time stamp meaning | days allowed |
|---|---|---|---|---|
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/REGFIX_C11_V0_1/<COIN>.parquet | t, C11.S01, C11.S02, C11.S06, C11.S07, why | % from close | minute END, unix s | guard_v9g ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/SWINGS_V0_2/<COIN>/SWINGS_NUM.parquet | as v0_18 reads SWINGS_V0_1 | as v0_18 | minute END | guard_v9g ALLOWED_CD |
| ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/CONTEXT_V0_2/<COIN>/price_picture.parquet | as v0_18 reads CONTEXT_V0_1 | as v0_18 | minute END | guard_v9g ALLOWED_CD |
| everything else v0_18 reads | unchanged | | | |

## Input
| name | type | unit | meaning | example value |
|---|---|---|---|---|
| coin day HH:MM lo hi | as v0_19 read | - | as v0_19 | HYPE 2026-02-17 01:05 |

## Output
Same tables and columns as v0_19 (LEGS3, TEXT3 and v0_18's tables), with tool name and def hash of v0_20.

## Examples

### Example 1: normal (levels)
- Input: HYPE 2026-02-17 01:05Z
- Expected: YDAY_HIGH level at +0.024% above the close (31.253 against close 31.2455), so ABOVE the price; old reader said below
- Worked by: lab owner from REGFIX_C11_V0_1/HYPE.parquet, 14:15Z; Sleuth's 3-second recount (issue 1)

### Example 2: edge (day edge)
- Input: BTC 2025-10-22 00:00Z row (minute 21 Oct 23:59-24:00)
- Expected: TODAY_HIGH +5.24% (the 21 Oct high), not +0.10%; the row belongs to the previous day (t is a minute END)
- Worked by: Sleuth's REGFIX impact check, REGFIX_IMPACT_20261209.md, Q2 ruled by the lab owner 14:19Z

### Example 3: must refuse / not known
- Input: a search day whose previous day is not allowed
- Expected: no YDAY_HIGH / YDAY_LOW lines at all (not known), never a value from the old REG
- Worked by: REGFIX "why" column; Q1 ruled by the lab owner 14:19Z

### Example 4: swings and context
- Input: Sleuth's issue 2 and 3 calls in READER_ISSUES_20261209.md
- Expected: the swing list in time order and the 1h place at minute t, as swings_order_fix and context_place_fix pass them
- Worked by: Sleuth, 3-second prices (READER_ISSUES_20261209.md issues 2 and 3)

## Accepted when
On Sleuth's examples of issues 1-3 the reader's lines match; on 30 random allowed coin-days every line not touched by the three
sources is byte for byte the same as v0_19's.
