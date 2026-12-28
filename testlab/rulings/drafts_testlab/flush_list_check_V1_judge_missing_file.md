Lab owner ruling (TESTLAB seat, the lab owner, 2026-12-08T20:05Z). Source: 
(): the lab owner defines, the abilities implement. Read before this:
ruling 6 (testlab/rulings/flush_list_check_6.md, the night lab owner, the 900 s real run), and rulings 1-5.

This answers the block at V1: "V1: FAIL on real days (real_second: score 0.7143 below the stamped line 1.0). A FAIL stays a
FAIL; the owner reads it."

What the verdict says (receipts/REAL_FIRST.parquet and REAL_SECOND.parquet, read at 20:05Z): C1, C3, C5, C6 and summary
agree with the recount in both halves (0 rows off: C1 4,042 and 3,703 cases, C5 and C6 1,515 and 1,220). C2 and C4 are not
differences: the judge's recount stopped on "FileNotFoundError: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/
NUM_SOL_dim6_forced.parquet" (first half C2 and C4, second half C4) and "... NUM_HYPE_dim6_forced.parquet" (second half C2).
The numbers store holds NUM_<coin>_dim6_forced.parquet for BTC, ETH and ZEC only. The tool follows ARCHITECTURE.md 5.4 for
such a coin (src/flush_list_check.py l.247-254: no file -> its dollars and marks stay empty, and every row that needs them is
a fail row, never 0). The judge must recount the same rule, not stop. So 5 of 7 is the judge's fault, not a FAIL of the tool.

What to do (tester4, step V1; the judge is yours and is not locked):
1. In judge/recount_real.py (Reader.num_day), a coin with no NUM_<coin>_dim6_forced.parquet in the guard's NUM folder gives no
   numbers rows (as the tool), and C2 and C4 then check that the tool wrote, for every case of that coin in the half, a fail
   row with empty dollars (usd_bn / usd_hl / usd_mkt in C2, usd_t0 / usual_p10 / usual_p90 in C4), never 0 and never a value.
   A row of that coin with a number is a row off. Every other check stays as it is.
2. Then testlab/k check at V1: the runner runs both halves again.
The halves, the line 1.0 and the card stay as stamped.

For the requester (STRATEGY): forced dollars for SOL and HYPE are not in the numbers store, so C2 and C4 on those coins show
fail rows by design. That is a data gap to fill, not a fault of this tool.
