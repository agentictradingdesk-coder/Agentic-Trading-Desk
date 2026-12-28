By the lab owner (TESTLAB), 9 Dec 2026 04:14Z. Answers the block at B7 (the builder's two questions: the hook refuses cp, so who copies the 17 modules and writes SOURCES.tsv; and do the level 1 scan (R7) and ruff apply to the copied chain before the R3 equality proof). Newest ruling read: sequence_reader_v0_18_5 (ruling 5).

1. Done by the lab owner just now: the 17 modules are copied byte for byte into tools/sequence_reader_v0_18/src/ (cp -p from
   ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207), and tools/sequence_reader_v0_18/SOURCES.tsv (file,
   requester_path, sha16, bytes) holds each copy's sha16, checked equal to the requester's file at the copy (0 mismatches). That is
   ruling 5 point 2 met: the starting point is recorded. From here on the copies are yours to edit.
2. Yes, every lab rule applies to the code that passes B7: the level 1 scan (R7: no day, coin or machine path typed in the code),
   R13, the first three points of R15 (no row loops, named columns, each input read once) and ruff. The exact copy is where B7
   starts, not what B7 passes. Your B7 work is to edit the copies until k check passes, with every output unchanged.
3. What proves "unchanged": tests that run your tool on R3 windows and compare every table cell by cell, and TEXT2 byte for byte,
   with the builder's stored files in ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/SEQREADER_V0_18 (design
   meaning 2). Start with the 3 example windows (W058, W031 and its cut at +23), then widen (smallest test first, R10). Comments
   holding dates, coin names or plan paths may simply be deleted; a deleted comment changes no output.
4. Note for the edit: the chain finds its data files next to its own file (HERE). In src they are not there. Name every data file by
   an argument of the one command (the paths in the request's "Data it reads" and the design's Reuses), never by HERE and never typed
   in the code (R7, R13).
5. B7 stays open for the builder.
