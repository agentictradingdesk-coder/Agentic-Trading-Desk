# flush_list_check: scope

## Job
Prove that the flush list fed to flush_entry (EVENTCLOCK_MAG.parquet, 2,735 kept flushes) is right before any study uses it, by running five checks (C1 rebuild, C2 look, C3 missing, C4 size, C5 room) against the table words read only through guard_v9g on the allowed coin-days, each with its pass line fixed before the run, and writing every result as parquet.

## Not its job
- Reading any coin-day outside the 116 allowed ones, look-back included, or reading the table other than through guard_v9g; a disallowed day stops with an error (ask: "only the 116 allowed coin-days via guard_v9g, look-back included", "read only through guard_v9g (tool_v4)", "a disallowed day stops with an error").
- Reading anything from 1 Jun 2026 on, or sealed or test days (ask: "nothing from 1 Jun 2026; never sealed/test days").
- Changing raw data or its input list (ask: "raw data untouched").
- Rebuilding the list by reading or reusing the old scripts: C1 is separate code from the written rule only, and C5 is a separate recount (ask: "rebuild the flush list from the table words by separate code, from the written rule only (not by reading the old scripts)", "room_before recounted by separate code").
- Fixing, re-picking or replacing the flush list: it only checks it and lists every difference with its reason (ask: "every difference listed with its reason").
- Deciding whether the list is used when a check fails, or softening a failure: if C1-C5 fail, the list is not used and the failure goes to STRATEGY).
- Moving a pass line after the run (ask: "pass lines fixed before the run").
- Writing a text document as output (ask: "parquet out").
- Finding entry times for the flushes: that is flush_entry's job, which reads the list after it is proven (ask: "the flush list fed to flush_entry").

## Who calls it
- STRATEGY, which asked for it, to prove the flush list right before any study uses it, and which reads the C2 page (ask: "prove that the flush list fed to flush_entry is right, before any study uses it", "the page is given to STRATEGY to read").
- ).
- flush_entry and the studies after it, which use the list only once C1-C5 pass (ask: "If C1-C5 fail, the list is NOT used").
