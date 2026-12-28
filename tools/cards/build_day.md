# Card: build_day.py

- level: B

## Purpose
Builds the day table (one row per coin and day) that the screen prints and the chat answers from (book Part 7). A fault
puts a wrong open, close, range or coverage on the owner's screen; the tracer only checks that the screen equals this
table, so this table's own tests stand behind it.

## Requirements
- R1: The tool shall write one row per coin and day that has at least one hour in the prices, and none for a day with none.
- R2: The tool shall take open and close from the first and the last hour present, high from the highest price and low from the lowest low.
- R3: The tool shall write change_pct as (close / open - 1) x 100 and range_pct as (high - low) / open x 100, to 4 decimals.
- R4: The tool shall count in hours the hours of the day present in the prices, and fill none.
- R5: The tool shall stamp known_at as the end of the day plus five minutes, UTC.

## Design
- inputs: TABLES/prices_YYYY-MM.csv (time, coin, price, low)
- outputs: TABLES/day_YYYY-MM.csv (day, coin, open, high, low, close, change_pct, range_pct, hours, note, known_at)
- reads: the prices files
- writes: the day files beside them, through a .part file and a rename
- clock: a row is known at the end of its day plus five minutes
- reuses: nothing

## Hazards
- H1: write a row | done when it should not be | a day with no data shows numbers | guard: R1
- H2: compute a cell | done when it should not be | a wrong price or range on the screen, traced and so believed | guard: R2, R3
- H3: count the hours | not done when it should | a day with missing hours looks complete | guard: R4
- H4: stamp a row | too early or too late | a number shown before it could be known | guard: R5

## Review
