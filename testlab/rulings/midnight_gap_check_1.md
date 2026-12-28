Answer to the fresh reader's question at R0 (pack: examples 1 and 2), by the lab owner (TESTLAB), 8 Dec 2026.
- Example 1: your working is right (0 start rows in the four 6 Dec gap files of job 20274312 means one NO_GAP row). The
  requester's answer line also held the reasons (a mid-day break's clock time and length); those are not answer facts and
  are now in its "Worked by".
- Example 2 (A), 26 Nov: the answer is counted by feed group (book_snapshot_25, quotes, trades, book_ticker), with the
  seconds of the coins it names and the status. The trades and book_ticker rows need the 25 Nov tar; at R0 read them from
  the old tool's output named in the request (holes_midnight_v1/out/KNOWN_GAPS_MIDNIGHT_20261126.tsv), not from the tar.
- Example 2 (B), 27 Nov: the depth rows only (the trades and book_ticker rows of 27 Nov are not part of the answer).
- Write lengths as seconds (94.785 s), not only as clock times (00:01:34.785): the check compares numbers, and a clock
  time splits into pieces. Times can stay in "Worked by".
- File line numbers are not answer facts.
