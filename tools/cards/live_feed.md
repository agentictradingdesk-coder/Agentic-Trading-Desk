# Card: live_feed.py

- level: B

## Purpose
A made-up live feed for the screen's drills (book chapter 49): each coin's readings written at their own cadence,
paused or stopped on demand, and every gap recorded, never filled. A fault fills a gap or hides one, and the drill passes
a screen that would show old numbers as new; the drill's clock check and the gap listing stand behind it.

## Requirements
- R1: The tool shall append one row per reading each time its cadence (team.toml [screen.freshness] cadence_s) comes round, with known_at the second it is written.
- R2: The tool shall write no row for a reading named in the control file's "paused" list, or for any reading when it lists "*".
- R3: The tool shall write one gap row (coin, reading, gap_from, gap_to, seconds, known_at) when a reading comes back after more than its max_age_s without a row, also after a stop and a restart, and never write a row for a second that has passed.
- R4: The tool shall move each value by at least one unit the screen shows, so a value shown points to its row.

## Design
- inputs: --lab (team.toml [question] subjects, [screen.freshness]), --data, --control (JSON), --seed, --seconds, --sim-start (tests)
- outputs: DATA/live/feed_DAY.csv, DATA/live/gaps_DAY.csv
- reads: team.toml, the control file, the day's feed file (its newest row per reading, at start)
- writes: DATA/live/ only
- clock: the machine's clock, in UTC (or, with --sim-start, a simulated clock a quarter second a step, for tests); known_at is the second a row is written
- reuses: nothing

## Hazards
- H1: write a reading | done when it should not be | a paused or stopped reading gets rows and the drill cannot see the screen's reaction | guard: R2
- H2: record a gap | not done when it should | a gap after a restart is lost and the record looks whole | guard: R3
- H3: fill a gap | done when it should not be | made-up rows cover a stop | guard: R3
- H4: repeat a shown value | done when it should not be | the clock check cannot tell which row a shown value came from | guard: R4

## Review
