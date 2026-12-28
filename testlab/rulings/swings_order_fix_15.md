# Ruling on swings_order_fix, step B7 (lab owner)
Newest ruling of this tool: swings_order_fix_14.md.

Question: V1 FAIL, real_second 29 of 30 coin-days pass. HYPE 2026-01-25 fails on 27 minutes
points whose price is not their minute bar, a high that is not the extreme of its span.

Decision: a real fault of the tool. HYPE 2026-01-24 is NOT an allowed day (guard_v9g.ALLOWED_CD has 23, 25, 27, 28, 29 Jan), so
the first minutes of 25 Jan carry swing points whose minutes lie on 24 Jan, where no bar may be read. Ruling 4 point 3 applies: a
point whose minute cannot be found on an allowed bar is not known (price NaN, time -1), never the register's price. Ruling 12
applies: the leg stays, only that point is not known, and alternation is judged on known points only.
Builder: fix place() (or where points are matched to bars) so a point on a day that is not allowed becomes not known; add nothing
else. Then K check. The FAIL is kept with this ruling; V1 runs again after.
