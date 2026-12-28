By the lab owner (TESTLAB), 8 Dec 2026 14:50Z UTC (time corrected; first written as 14:55Z by mistake). Answers the J1 block of tester8 (halves for a tool whose real days are
recent only).

The J1 check needs two halves that are not N/A; it does not need the research halves. The research halves are for tools
that read the research stores. This tool is an operations check on the daily build, and the only real days it can read are
the kept built days its stamped real_days names. So: halves = the kept built days of real_days split in two at the middle
day, first half // second half, written with their first and last day each. The V1 verdict runs once on each half
(real_first and real_second name one or more days of that half). No research store and no other day is read.

Do now: write halves that way in answers.toml, then testlab/k check.
