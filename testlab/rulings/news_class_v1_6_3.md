By the lab owner (TESTLAB), 9 Dec 2026 03:17Z. Answers the block at T2 (the tester's question: does R12 hold for this tool so the two cutoff tests stay, or does a ruling lift R12 and reopen them). Newest ruling read: news_class_v1_6_2 (ruling 2, the 8 decisions; unchanged by this one).

Facts: R12 (testlab/keeper/RULES.md l.13) "Never read data from 1 June 2026 on". The tool's command re-makes history days in an
OUT_DIR from the sealed history store (decisions 7 and 8 of ruling 2). The history store holds only the 116 allowed days. The live
sealed store (the running service's output) is not an input of the tool: no decision in ruling 2 names it.

Decision:
1. R12 holds for this tool. Its command refuses any day on or after 20260601 with exit 2, before any read; the two cutoff tests stay
   as written (test_news_class_v1_6.py l.194 and l.261). The refusal is not hand made: its source is R12.
2. The design's "Generic" line "any day ... of the live sealed store" is narrowed: in the test lab the tool is proven on the history
   store's allowed days and on planted rows only. No lab run, test or receipt reads the live sealed store.
3. The cutoff lives only in the tool's own command (the history re-make). It must not be in nc_l4_store.write_table, the clean step,
   or anything the live service runs: the released edition's writer writes whatever day the live service gives it. A test that the
   clean step has no day check stays welcome; the builder decides.
4. T2 stays open: the reviewer reviews again with this ruling. Nothing reopens.
