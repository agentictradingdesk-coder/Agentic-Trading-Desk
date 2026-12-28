# V1.5 evidence and limitations

Frozen core code4e1daa345b970af4 has supplied121 PASS and independent22 regression plus9 diagnostic and14 runner-status cases. The independent mutation evidence is10 core,5 diagnostic and4 runner mutations killed by named behavior assertions. No rerun of unchanged earlier suites is implied.

Source receipts under team/RESEARCH/GPT/receipts/HANDOVER_RELEASE_V15_20261105:
- received snapshots and SUPPLIED_TESTS/SUPPLIED_MUTANTS retain the original119PASS/36kills, scoped only to received code2f147bbef02a55df.
- independent/REVIEW_RECEIVED.md: HOLD6 and original failures.
- independent/REVIEW_REPAIR2.md:22 repaired witnesses and10 mutations.
- independent/REVIEW_REPAIR3.md: copied real boards,9 diagnostic cases,5 new mutations,10 prior mutations.
- independent/REVIEW_REPAIR5.md:14 runner cases and4 mutations.
- repair5/SUPPLIED.txt:120PASS1FAIL diagnostic-text fixture mismatch, preserved.
- repair5/SUPPLIED_ADAPTED.txt:121PASS after accepting either correct refusal with unchanged rival owner.
- repair5/REAL_PREFLIGHT.json: actual seat metadata only.
- repair5/SEAT_CONFIRMATIONS.json: SCOUT/STRATEGY actual reported smoke and gate rc0.

Tests are local synthetic except explicit read-only metadata inspection and the incoming seats' own reported takeover executions. No GPT real seat signon, market data, market job, service restart, VM power-loss test or full migration occurred. Final bundle verifier and prompt review evidence is added by the final acceptance record, not assumed here.
