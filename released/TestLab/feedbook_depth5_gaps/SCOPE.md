# SCOPE: feedbook_depth5_gaps

## Job
A next edition of the feed day's book step (feedbook_v3.py beside feedbook_v2.py) that, "for each coin with depth5 rows on day D, fills every gap stretch of its gaps file (kinds start and break) from depth5" and keeps "Outside gaps every byte equals feedbook_v2", appending filled_by (depth5 or NONE) and rows_filled to the gaps file (ASK.md, Job and Output; ruling 2 point 1).

## Not its job
- "No change to the recorder or to coins without depth5 (they keep their gaps, filled_by NONE)." (ASK.md, Not its job)
- "No old day is rebuilt by it (tool day_rebuild_seller does that)." (ASK.md, Not its job)
- "No change outside gap stretches." (ASK.md, Not its job)
- No edit of feedbook_v2.py in place: "Extended, never edited in place: a new file feedbook_v3.py." (ASK.md, Closest existing tool)
- No new rows in the gaps file: "The gaps file gains columns, never rows" (ruling 2, point 2; testlab/rulings/feedbook_depth5_gaps_2.md).
- No use of a source not proven in shape: a --depth5 folder without the day=D layout, or a depth5 file whose columns differ, is "REFUSED, exit 2, nothing written" (ASK.md, Example 3; ruling 2 point 3).
- No levels 6-25 inside a gap: "levels 6-25 empty" (ASK.md, Job; Meanings decided 1).

## Who calls it
"The nightly feed day for every day from its release" (ASK.md, Who uses it), as the book step "run by FEEDDAY_V3 line 62" with feedbook_v2's own arguments plus --depth5 (absent = feedbook_v2 behaviour). "the BASE book parts and BOOKX read the book file", and "Baker decides "day built whole" on the hole list" (ASK.md, Who uses it).
