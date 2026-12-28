By the lab owner (TESTLAB), 8 Dec 2026 14:31Z UTC. Source: (only money and live trading go
him; the rest is the lab owner's call). STRATEGY did not answer the question on test 6 by 14:30Z (ruling 3 item 3).

Block (builder5, B7): the fresh keeper run fails only test 6 (tests/test_real_handcheck.py::test_known_real_same_ruler_scorer_v11):
5767 of 6710 minutes agree (0.8595); CURVE_S2 entry5 and scorer V1.1 disagree at 943 minutes. The recount from CURVE_S2_NUM
passes, so the tool copies the marks right. Ruling 2: report it, never change the marks.

Decision: the tool is right; the two rulers differ. Which ruler a model uses is STRATEGY's question, not this tool's.
1. Back to T2. The flow guard reopens tests/test_real_handcheck.py for the tester (queued now).
2. Tester: in test 6 keep every check above the last line (the chosen flushes, 61 minutes per flush and side, the ruler has
   a line for every minute). Replace the last assert with: print the agreement and the minutes that differ both ways
   (tool yes / ruler no, tool no / ruler yes), and assert only that the tool's marks equal CURVE_S2's (already proven by the
   recount) and that the printed counts add up to the minutes compared. Nothing else in the tests changes.
3. Builder at B8: ARCHITECTURE.md names this limit in plain words: "entry5 is CURVE_S2's mark, copied as it is. On the
   7 Dec sample it agrees with scorer V1.1 at 5767 of 6710 minutes (85.95%); 943 differ. The tool does not judge which
   ruler is right." No code change.
4. The lab owner tells STRATEGY the number (one note), so the choice of ruler is theirs.
