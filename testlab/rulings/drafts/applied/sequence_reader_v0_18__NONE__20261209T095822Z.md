By the night lab owner (labowner), 9 Dec 2026 09:58Z UTC. Source: 
(). Newest ruling read: ruling 12 (testlab/rulings/sequence_reader_v0_18_12.md
T3, settled). Same path as flush_list_check ruling 7 and its V1 clear (a V1 FAIL is read first; if it comes from the judge
leaving the tool's own rule, the judge is fixed and both halves run again).

## The question
The block at V1: "V1: FAIL on real days (real_second: score 0.8750 below the stamped line 1.0). A FAIL stays a FAIL; the owner
reads it." Is that a fault of the tool or of the judge?

## What the verdict says (receipts/REAL_SECOND.parquet and REAL_FIRST.parquet, read 09:57Z)
- First half: 8 of 8 checks ok.
- Second half: 7 of 8 ok. The only check off is legs_cells_differ_from_recount = 23 cells (limit 0). Everything else is 0:
  tool exits, missing tables, STORY2 big / drv / important2 cells, rows LO..HI, price minutes against guard_v9g.prices (0 off),
  and speed (250.9 s for 50 windows, limit 450 s).
- So the minute rows and their prices agree exactly. Only the LEGS recount differs, in 23 cells of the second half's 50 windows.
  The judge prints no per-window detail, and its scratch is gone, so nobody can yet name the windows.

## Where the judge and the tool part (read side by side, both read in full)
The tool is the requester's own code, brought in with no output change (Design meanings 1 and 2; decisions.toml "bring in,
change no output"). Its lab copy equals the builder's stored R3 tables on all 100 windows. Given the same minute prices, the
judge's recount differs from it in two places only:
1. A tie in the zigzag. The tool (src/sequence_reader_v0_18.py zigzag, l.99-101, l.112, l.119) moves the extreme on an EQUAL
   level (`x >= path[hi_i]`, `x <= path[lo_i]`, `x >= path[ext_i]`, `x <= path[ext_i]`): the later of two equal highs or lows
   is the extreme. The judge (judge/recount_real.py zigzag l.128-129, l.137) moves it only on a strictly new level (`>`, `<`),
   so it keeps the earlier one. A minute whose end price equals an earlier extreme gives the same leg price and range but a
   different m_end, the next leg's m_start, both legs' minutes, and the means and counts over those minutes. That is a group of
   cells per tie, which fits 23 cells in one half and 0 in the other. A tie happens when the minute-end price lands exactly on
   an earlier extreme (cum of exact 0.0 changes, a repeated tick), which is more common in quiet months.
2. push_n. The tool counts every minute with a non-empty book answer (src/sequence_reader_v0_18.py l.148 and l.167, as v0_17
   l.147). The judge counts only the words with / against / none (judge l.200-203). These are the same unless the book stores
   another answer word.

## Decision
The judge recounts the tool's own rule in both places. This is not a FAIL of the tool.
- Ties: the extreme moves on an equal level. In the flat start this applies to the high and to the low. In a leg it applies to
  the leg's extreme. So the later of two equal extremes ends the leg. Source: the requester's own code is the definition. The
  request says only "as-of zigzag, H = 2 costs" (ask Output, LEGS.m_known), and the Design says the lab copy must equal his
  tool cell by cell (meanings 1 and 2, BL16). No standard zigzag sets a tie rule: indicator zigzags differ on it, so the
  requester's code decides. The other reading (the earlier extreme) is worse because it would make the lab's tool differ
  from the requester's stored R3 tables, and the request asks for his tool tested, not changed.
- push_n: push_n is the number of minutes in the leg with any book answer. with_n, against_n and none_n count their words.
  Source: ask Output ("LEGS.push_n ... takers-push minutes and the book's answer on them"; the book answers only a
  takers-push minute, v0_17 correction 1). The other reading is worse: a book word outside the three would drop a real
  takers-push minute from the count.
- The measure, the halves, the seed, the windows, the line 1.0 and the card stay as stamped. Nothing else in the judge changes.
- If the rerun still shows LEGS cells off after these two rules, those cells ARE a fault of the tool. Then the next block
  goes back to B7 with the windows and cells named.
- The locked tests are not changed. Their recount (tests/test_sequence_reader.py zigzag l.184) passed at T2 and T3 on windows
  with no tie, and this ruling changes no test result there. No reopen row.

## What to do (tester2, step V1; the judge is yours and is not locked)
1. In judge/recount_real.py zigzag: flat start, `hi_j = j if cum[j] >= cum[hi_j]` and `lo_j = j if cum[j] <= cum[lo_j]`. In a
   leg, move ext_j when `side * (cum[j] - cum[ext_j]) >= 0`. Keep the turn test `side * (cum[ext_j] - cum[j]) >= H` as it is.
   Keep the flat-start test on `turn_j > 0` and on j > turn_j as now. The tool requires lo_i < i / hi_i < i; with `>=` the
   current minute can itself be the extreme, so check that j's own level never triggers a turn against itself.
2. In recount_legs: push_n = the number of minutes in the leg whose answer is not "" (with_n / against_n / none_n as now).
3. Print, per window with any LEGS cell off: coin, day, HH:MM, leg, column, tool value, recount value. This goes to stdout
   only; it changes no check. Then the next verdict names the windows if one is still off.
4. testlab/k check at V1. The keeper clears a kept V1 FAIL when a lab owner ruling reopens V1 (since 8 Dec 20:08Z,
   flush_list_check V1 clear), and the runner runs both halves again. If k check still answers "A FAIL stays a FAIL" and does
   not run the halves, write that in your notes. The flow guard hands it on as a keeper fault.
