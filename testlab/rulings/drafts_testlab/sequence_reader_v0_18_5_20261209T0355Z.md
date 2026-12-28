By the lab owner (TESTLAB), 9 Dec 2026 03:55Z. Answers the block at B4 (the deadlock: the reviewer wants the 17 chain modules named by their lab-home src copies; the keeper refuses those paths because src may only be written at B7). Newest ruling read: sequence_reader_v0_18_4 (ruling 4).

Decision:
1. B4 keeps the requester's paths as the record of where the copies come from: the 17 modules as they stand in
   ${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207 (sequence_reader_v0_1, v0_2 and v0_4 to v0_18), each with
   its sha16 as read at B4. They exist, so the keeper's path check passes. The design's "copied into the lab home's src/" happens at
   B7, when src may be written, and not before.
2. At B7 the builder copies exactly those 17 files into src/, writes SOURCES.tsv (file, the requester's path, sha16), and the first
   B7 check proves each copy's sha16 equals the one recorded at B4 before any code change.
3. Reviewer: this is what design Reuses row 1 and meaning 1 mean at B4. Do not ask for src paths before B7.
4. B4 stays open for the builder: record the 17 requester paths with their sha16, then k check; the reviewer reviews again with
   this ruling.
