# Card: stale_drill.py

- level: B

## Purpose
The stale-data drill (book chapter 49): stops the live feed under a running screen and reads what the Live tab says
every few seconds, the way a person would. A fault passes a screen that shows old numbers as new, the real lab's 50-hour
frozen tab; the owner's own look at the Live tab stands behind it.

## Requirements
- R1: The tool shall stop the feed at a recorded second and pass only when, at every poll, every reading is on the tab with its age, every reading whose limit has passed since the stop shows LATE, the first such poll comes no later than its max_age_s + 5 s, no number past its limit is shown as anything but LATE, the page checks P1-P3 ran and passed at every poll, and the polls came every --every-s through the whole --watch-s (the first within every_s + 2 s, the last within every_s + 2 s of the end, never more than twice every_s apart) (S1).
- R2: The tool shall restart the feed and pass only when every reading is ON_TIME again within 30 s, each of the readings has exactly one gap row covering the stop, listed on the Live tab with its from and to, and no feed row lies inside a gap (S4).
- R3: The tool shall pause one reading and pass only when, at every poll, every other reading is on the tab, ON_TIME and within its limit, the paused one is LATE after its limit and exactly when its age is over it, it is ON_TIME again after it resumes, a gap row for it covers the pause, and the polls came every --every-s through the whole --pause-s (S2).
- R4: The tool shall kill the live helper and pass only when the health line says DOWN within 60 s (S3).
- R5: The tool shall check at every poll that every reading is on the tab with its value and its age and names the feed row it counts from (data-known); that this row is in the feed (that coin and reading, at or before the page's time, holding the value shown); that the age shown equals the page's time minus its known_at, within 1 s; that it is never newer than the live helper's last read of the feed (its heartbeat, read by the tool at each poll, and never later than the kill), within the same 1 s; and that only NOT_YET and BREAK show no value. An older row holding the same value passes and is listed (K; the owner's words of 3 Dec 2026 20:24Z, docs/OWNER_CALLS_P5_20261203.md; first written: count from the newest feed row holding the value shown).
- R6: With the owner's browser, the tool shall open /live, /day and /chat before the stop, never reload them from outside, and pass each only when it reloaded by itself, its ages counted on between reloads, and at the end of S1 it says the feed stopped.
- R7: The tool shall write DRILL.json (with the edition's fingerprint and the times of the stop, restart, pause, resume and kill), polls.jsonl, the pages it kept and the feed and gap rows it judged, and exit 0 only when every rule passed and, when the browser ran, every tab left open passed (R6).
- R8: Given a drill's out folder (--regrade), the tool shall grade K again by R5 from the saved polls.jsonl and store_live/ feed rows alone, taking the helper's last read from each poll's recorded heartbeat and, from the kill on, never later than the kill (DRILL.json S3_kill_at); write REGRADE_K.json; and exit 0 only when K passes.

## Design
- inputs: --out, --lab, --edition (default screen/), --watch-s, --every-s, --pause-s, --no-browser, --regrade; team.toml [screen]
- outputs: OUT/DRILL.json, OUT/polls.jsonl, OUT/pages/, OUT/held_tab_*.json, OUT/store_live/; with --regrade, OUT/REGRADE_K.json
- reads: the edition, team.toml, a made-up store (tools/screen_world.py) in a temporary folder
- writes: OUT and a temporary folder only; never the lab's data
- clock: the machine's clock; each poll records the page's own data-now
- reuses: live_feed.py, screen_world.py, page_check.check_page, the edition's server.py and live_helper.py

## Hazards
- H1: pass a stopped feed | done when it should not be | old numbers shown as current pass the drill | guard: R1, R5
- H2: pass a whole-tab failure | done when it should not be | one late reading greys the tab, or hides | guard: R3
- H3: miss a dead helper | not done when it should | the health line says running while nothing refreshes | guard: R4
- H4: miss a gap | not done when it should | a restart erases the record of the stop | guard: R2
- H5: miss a tab left open | not done when it should | the screen passes when reloaded but lies to the tab a person left open | guard: R6
- H6: pass a value shown fresher than it is | done when it should not be | a page counts from a row it never read, or from a row not in the feed | guard: R5, R8

## Review
