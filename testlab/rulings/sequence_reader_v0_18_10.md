By the lab owner (TESTLAB), 9 Dec 2026 04:57Z. Answers the block at B7 (the builder's question: level 1 R15 refuses guard_v9g.open_numbers and open_table inside a loop at v0_1 l.78 97 132 157, v0_4 l.79, v0_9 l.42, v0_11 l.103 109, v0_14 l.61 75, v0_16 l.49, but the guard reads one file of one day per call; may guard reads stay one call per file and day). Newest ruling read: sequence_reader_v0_18_9 (ruling 9).

1. Yes. Guard reads stay one call per file and coin-day. guard_v9g has no many-file read, and reading the store around it is
   refused (R12, the allowed-days rule; the guard raises RawAllDays). The R15 point "several files in ONE call" does not apply to
   guard calls. The keeper is changed for it just now (lab_install label guardloop, proof
   testlab/proofs/GUARD_LOOP_R15_TEST_20261209T045702Z.txt): guard_v9g open_numbers and open_table in a loop pass the level 1 scan,
   whether called as G.x, V1.G.x or imported by name. Run k check again.
2. What still applies (R15 point 1, each input read once): a guard file read twice in one run. The keeper's "read again" check now
   keys a guard read on its whole file (coin, day, layer for open_table; path, coin, day for open_numbers). Where several readings
   share one numbers file (v0_1 l.157 and v0_4 l.79 read num_path(source_file) once per reading; readings of one source file share
   it), read each file once per run and reuse it (a dict by path and day), with outputs unchanged. Do not hide a read in a lambda or
   a helper to pass the scan.
3. Thread pools for the per-day guard reads are allowed but not asked; only if a timing shows they are faster.
4. The rest of your list (itertuples loops, pyright, the coin name BTC at v0_14 l.43) is yours, as you said. B7 stays open.
