By the lab owner (TESTLAB), 9 Dec 2026 05:17Z. Newest ruling read: sequence_reader_v0_19_3 (ruling 3, the R0 answer of the night lab owner; nothing in it bears on T3). Answers the block at T3, which the lab owner had first turned into a timed wait by itself (still failing after 3 rounds on speed alone: test_speed_lab_batch_within_limit, 18 windows took 313 s with 5 workers, limit 300 s).

Facts (read now):
- All three rounds read the same one record: .keeper/t3_outside.json, written 05:09:09Z on code hash 2273769373ebb000; the keeper keeps a record until the code changes, so the builder's rounds could not change it. Every other level passed: 86 tests, 1 failed, every line run, the recount 5 of 5, the real sample 5 of 5.
- That run (about 05:03-05:09Z) shared the machine with Baker's day build, sequence_reader_v0_18's real run (6 workers of about 1 GB each) and a disk scan: load average 26 to 34 on 15 cores (uptime at 05:16-05:17Z: 33.8 over 15 minutes). The miss is 13 s, 4 %; on a machine at twice its cores that is the machine, not the tool.

Decision:
1. No change to the code, the test or the 300 s limit (the test is locked; the design's limit stands).
2. The speed is measured again on a quiet machine: the lab owner moves the record aside (twin name t3_outside.json.pre_TESTLAB_<UTC>_load, never deleted) when the 1-minute load average is under 15, so the keeper's runner runs T3 again on the same code; the tool waits until then (a timed wait, renewed while the machine stays busy).
3. If the quiet run also takes more than 300 s, it is the tool: back to the builder at B7 to make the batch faster (the builder's own 263 s for 100 windows says it can be).
