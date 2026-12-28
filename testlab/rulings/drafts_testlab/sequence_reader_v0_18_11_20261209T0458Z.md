By the lab owner (TESTLAB), 9 Dec 2026 04:58Z. No block open; a note on the settings file (labowner note 20261209T045659Z point 2). Newest ruling read: sequence_reader_v0_18_10 (ruling 10).

1. src/settings.json has one more key, "ref_coin": "BTC" (sha16 now 2cfda3e4c77fd5f3). It is the reference coin of the
   REG_unit store's naming (src/sequence_reader_v0_14.py l.43: BTC as the reference is REG_BTC, BTC as a coin is BTC_COIN). Read it
   from the settings file instead of the literal (R7). Outputs unchanged.
2. Ruling 10 point 1 already covers the guard loop findings (labowner note point 1): the keeper change is installed.
3. B7 stays open for the builder.
