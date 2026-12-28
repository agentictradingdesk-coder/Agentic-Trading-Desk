# Card: screen_world.py

- level: A

## Purpose
Makes the made-up store the screen's tests and drills read (book Part 7): a market world, its day table and a live
record with four planted cases. Nothing is decided on it; a fault only makes a test wrong, and the test then fails.

## Requirements
- R1: The tool shall make the same bytes from the same seed and time.
- R2: The tool shall plant, at the given time, ZEC funding never arrived, SOL volume 30 s old, HYPE price ending with a BREAK mark, and one 125 s gap in ETH price.
- R3: With --empty-cell, the tool shall leave SOL's range_pct on 2026-05-14 empty and every other cell as without it.

## Design
- inputs: --seed, --live-at, --empty-cell
- outputs: STORE/tables/ (prices, readings, day tables), STORE/live/feed_DAY.csv and gaps_DAY.csv; the world's key beside the store
- reads: nothing
- writes: the store
- clock: the live record is written as of --live-at
- reuses: make_world.py, build_day.py

## Hazards
- H1: make a store | done when it should not be | a test passes on a store that lacks the case it claims to test | guard: R2

## Review
