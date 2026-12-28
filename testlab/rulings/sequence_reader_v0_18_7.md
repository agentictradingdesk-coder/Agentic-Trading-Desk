By the night lab owner (labowner), 9 Dec 2026 04:20Z UTC. Source: . Newest ruling read: sequence_reader_v0_18_6 (ruling 6).

Question (the B7 block, keeper message 20261209T041654Z_keeper_018b8d; ops/builder2/20261209T041618Z_inbox.md):
1. R15b refuses read_csv, but two inputs the design names are text as stored: READINGS_TO_GROUPS_V0_1_DRAFT.tsv (src/sequence_reader_v0_1.py
   l.100) and SIZES_V0_1/UNITS_V0_1.tsv (src/sequence_reader_v0_11.py l.38). The builder can write nothing outside src/. Who makes the
   parquet copies, and where are they?
2. v0_11 builds DEF_HASH from the UNITS file's bytes and the chain's constants. So a parquet input, or any edit to a constant, changes
   the def_hash cell in every table. Is def_hash part of the R3 cell-by-cell equality (design meaning 2), or is it kept fixed?

Decision 1 (the two text inputs):
- They are data, so R15b applies (testlab/keeper/RULES.md l.47: "A source that arrives as text is turned into parquet once, at the door,
  and only the parquet is read after that"). This differs from old_day_part_swap ruling 4, where index.json was the store's own metadata.
  These two files are tables of readings, units and groups.
- The copies are made once, outside the tool, by the TESTLAB seat. The seat made the 17 module copies the same way in ruling 6 point 1.
  Each file is read with exactly the call the chain uses (pandas read_csv(path, sep='\t'), no other option) and written with
  to_parquet(index=False) to testlab/tools/sequence_reader_v0_18/door/READINGS_TO_GROUPS_V0_1_DRAFT.parquet and
  testlab/tools/sequence_reader_v0_18/door/UNITS_V0_1.parquet. One row per copy is added to SOURCES.tsv: the text source's path and
  sha16, and the parquet's sha16. The requester's .tsv files stay untouched. The request for this is in
  ops/labowner/20261209T042014Z_for_testlab.md.
- The code then reads only the two parquet files, with pd.read_parquet and the columns named (R15 point 2). The paths reach the code
  the way ruling 6 point 4 says, never by HERE and never typed in. If the B5 command has no place for them, write that one point in a
  block. It is a contract change and is ruled apart.
- Why the other readings are worse: keeping read_csv breaks R15b, and the scan refuses it. Having the builder write data outside src/ is
  refused by the hook. Changing the requester's folder would change the requester's stored inputs.

Decision 2 (def_hash): def_hash is left out of the R3 equality. It is not kept fixed.
- Source: the requester's own design names what must be equal: "every table ... cell by cell ... changing no output" (design meaning 2,
  decisions.toml "bring in, change no output"). def_hash is not a reading or a result. It is a fingerprint of the definition (code
  constants + input file bytes), and the lab copy changes exactly that, by design (R15b parquet, R7/R13 edits, ruling 6 point 2). The
  standard way to test that a refactor gives the same results (golden-file regression testing) leaves build and provenance fields out of
  the comparison and compares the data. The locked tests already do this:
  tests/test_sequence_reader.py l.358 and l.370 ("def_hash is left out of the comparison"), and l.522. No locked test changes, and none
  is reopened.
- def_hash is still written in every table (ask Output, l.53-54; test l.336-338: present and not null). Its value is the lab tool's own
  hash of its own definition: the constants as they are now, plus the bytes of the parquet inputs it reads (UNITS_HASH from
  UNITS_V0_1.parquet). It must be the same in every table of one run.
- Why the other readings are worse: a stored hash typed into the code would claim a definition the code no longer has. That is a false
  fingerprint and a literal that R7 refuses. Keeping it in the equality would make every lab rule edit fail design meaning 2, so B7
  could never pass.

What to do:
- builder (B7): wait until the two files exist in door/ (the seat makes them). Then replace the two read_csv calls with read_parquet of
  those files (columns named), build UNITS_HASH from the parquet file's bytes, and go on with ruling 6: edit the copies until k check
  passes, with every table cell-by-cell equal to the stored R3 files apart from def_hash, and TEXT2 byte-equal. If door/ is still empty
  when you wake, end the turn with `k blocked "keeper: door parquet copies not made yet"`. Do not write them yourself.
- tester: nothing. The locked tests stand as they are.
