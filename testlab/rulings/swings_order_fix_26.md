# Ruling on swings_order_fix, step B7 (lab owner)
Newest ruling of this tool: swings_order_fix_25.md.

Question: T3 still fails after 3 rounds on three locked tests: test_extra_place_keeps_leg_without_bar_as_not_known and test_extra_repair_keeps_high_below_low_flagged expect repair() to RETURN the list's out-of-order count (0 and 1; now it returns None), and test_extra_unread_allowed_day_not_read_is_never_unread expects Bars.unread to be False for an allowed day that was not read.

Decision: the locked tests are the contract (ruling 25 removed only the row COLUMN, not the count). Builder:
1. repair() returns an int: the number of known neighbouring pairs whose high is not strictly above its low, after the moves. It still changes nothing else and removes nothing.
2. Bars.unread(tm) is True only when the minute is on a day that is NOT ALLOWED for the coin (guard_v9g.ALLOWED_CD), never because the day was simply not read; pass the allowed days into Bars.
Then K check. Nothing else changes.
