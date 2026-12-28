# paper_trading: tool card

Edition: LIVE_PAPER_TRADING_V2_1 (V2_0 installed 22 Nov 2026 with the owner's yes; V2_1 adds the witnessed Nautilus compare).

## In one line
`referee` scores a decision file on the stored 3 s prices with nothing known after each decision; `replay` runs a threshold rule over one sealed live day.

## Use it when
- you want the money count of any research brain or rule (P12): write a decision file, run the prefix audit if the brain is a command, then `referee` with the audit receipt; only an audited run is ELIGIBLE for research money, any other is EXPLORATORY;
- you want the reference rule "enter every signal" on the cases: `cases` writes it, `referee` scores it;
- you replay a live threshold rule on a sealed live day (`replay`, P04).

## Do not use it for
- picking a best exit, a best threshold or a best rule: the referee reports what a given file does, nothing more;
- April 2026 or later: refused before any file is opened (RESEARCH_SEAL_DAY, a setting; lab3 law.py behind it);
- real orders (never).

## The decision file (Parquet, one row a decision, columns exactly; write it with pt_l1_decisions_v2.write_decisions)
`decision_id case_id coin decision_us known_at_us unit_pct unit_known_at_us selection_end_us side score source` (times int64, unit_pct float64, the rest strings). A text file refuses BAD_HEADER.
Times are whole microseconds UTC; a minute label HH:MM is the minute that ENDS at HH:MM:00. known_at_us, unit_known_at_us and selection_end_us must each be <= decision_us.

## What the referee does (SCOPE 5)
fill = the lab's one fill: fill_v2.fill of the released e_fill (pinned path and sha256, never copied) at decision + DELAY_S (6 s), called as the entry ruler calls it: the first 3 s bin whose LAST TRADE is strictly after decision + 6 s + 3 s (fill_v2's own delay), at its close; STALE, NO_FILL (60 s), GAP (40 s), NO_DATA give no fill (STRATEGY 22 Nov 2026; the earlier 'first bin ending after decision + 9 s' was STRATEGY's hand rule, withdrawn); 1 unit = unit_pct of the fill price; stop 1 unit against, targets 1, 1.5, 2 units; windows 15, 30, 45, 60 minutes from the fill; first touch over the bins after the fill bin; a bin touching both = STOP; exit at the level (TIME: that bin's price); net units = side x (exit / fill - 1) x 100 / unit_pct - cost_pct / unit_pct, cost_pct from COSTS_PER_COIN_V4 hour ALL; one position per case, a TARGET stops the case, two STOP or TIME stop it, each grid point on its own.

## Read a run
`OUT/paper_trading_referee_<stamp>/referee/`: TRADES.parquet (one row per decision and grid point), REFUSED.parquet (each refused row with its code), SUMMARY.parquet (counts), ADMITTED.parquet, MANIFEST.json (written last: edition, every sha16, audit, eligible_for_research_money). EMPTY is never 0.

## Refusals
Run: OUTSIDE_WINDOW, BAD_WINDOW, BAD_HEADER, RUN_EXISTS, AUDIT_MISMATCH, AUDIT_FAILED (exit 2). Row: STAMP_AFTER_DECISION, UNIT_AFTER_DECISION, SELECTION_AFTER_DECISION, DAY_OUTSIDE_WINDOW, UNIT_MISMATCH, NONINTEGRAL_TIME, BAD_SIDE, BAD_UNIT, DUP_ID, BAD_ROW.

## The Nautilus cross-check
`nt/ntp_referee_v2.py` runs the same decision file through NautilusTrader 1.231.0 (NT_TRADES.parquet); `nt/ntp_compare_v2_1.py <TRADES> <NT_TRADES> <out> <research days> <first> <last> <seal>` (V2_1; ntp_compare_v2.py kept) classes every row and grants each convention class only with a witness from the same bins (TIE: the first touching bin touches both levels; TIME: no touch in the window, the last eligible close; OWN_FILL_ORDER: Nautilus exits at the first later bin reaching the level; CASCADE names its root; duplicate keys refused) (COMPARE_ROWS.parquet, COMPARE_SUMMARY.json): EQUAL, TIME_STAMP, TIE_CONVENTION, OWN_FILL_ORDER, REFEREE_ONLY_STATE, CASCADE, UNEXPLAINED (a pass needs 0). Price decimals: 6 for every coin. Whole file 22 Nov: PASS, 0 UNEXPLAINED (NAUTILUS_COMPARE_LIVE_PAPER_TRADING_V2_0.md).

## The live replay (S1, unchanged except three fixes)
`replay` as in V1_4: strategies file, METRICS.tsv, now.json, the track. V2_0: rows known before their own as_of are refused (STAMP_BEFORE_ASOF line), price exits are decided at the bin's known time, now.json names the edition.
