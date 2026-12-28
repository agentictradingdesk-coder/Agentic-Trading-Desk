# Card: paper.py

- level: C

## Purpose
Paper trading (book chapter 45): the money count's rule run on hours as they arrive, every decision written before
its outcome exists, in a ledger nobody can rewrite. A fault decides late, settles on altered inputs, or hides lost lines,
and the owner trusts a paper record that is not one.

## Requirements
- R1: The tool shall decide with the backtest's rule: the study's drop_pct, the configured min_expected_pct, U and D only from drops whose outcome was known before the month began, and the saved try only when it is this study's walk for that try; a ledger is one try's record, named with its saved command's fingerprint on its first line (no step runs without a saved command) (a ledger without that line, or a decision that does not name the same try, fails its check), written only after the saved command is checked; the command is read once, and that one snapshot is checked, fingerprinted and run; another try or a changed command cannot continue it; with the walk's record of the model (results/run_NNN_model.sha256), a model file changed, added or gone since the walk stops the step; the model is sent the columns the walk sends for the same month (a reading the walk's leak check leaves out of the month, walk_forward.held_back_readings, is in neither the training file nor the hourly rows).
- R2: The tool shall settle a trade with the entry price, usual move and costs its decision recorded, at the price of exactly the next hour, with a worst known loss rounded up; an exit hour whose row has not arrived waits, and is written unsettled only once a later hour exists.
- R3: The tool shall check the ledger: the chain of fingerprints, its kept head, a decision at its own hour, one settlement per taken trade at exactly the next hour and not before it; and refuse to add to, or report from, a ledger that does not end where its head says, the head kept both in the study and outside it (docs/paper_heads/), and written only when a step completes with its feed unchanged, so a step that stops part-way, or a commit of the two heads cut short, or a line cut short, leaves lines the check refuses (an account's order line included: the paper command run as a script and tools/limits.py share one module, so the order waits for the step's commit like every other line) and the next step removes, back to the certified prefix; heads are written whole or not at all, inside first, so a commit cut short is completed forward (a new ledger's first commit included), and an inside head behind the outside one, an unreadable head or a ledger shorter than a head is refused, never repaired; the report counts the one snapshot it verified.
- R4: The tool shall report the rival as not measured on paper, never as zero, beside the counts of trades settled, waiting, never settled and drops missed.
- R5: The tool shall decide every drop at its own hour, and write a drop it did not see in time as missed, never decided late, every drop as it was known at its own hour, whether or not its next hour came; an hour already processed is never decided again, and a step holds the feed's lock from its first read to its last write (publish() takes it exclusively), runs no step on a feed whose lock it cannot take or whose tables are not as publish() (or the owner's --admit) last left them, stops before any decision if the feed has moved past its hour, and leaves the step uncertified (which fails the check) if a table changed around the lock before its last line.
- R6: The tool shall give, on the same hours, the trades the backtest gives.
- R7: The tool shall make any change to a written line break the chain.
- R8: The tool shall make no decision while the file ops/HALT exists: the step writes a halt line once, every drop of its hour as missed with the reason halted, its tick, and settles what is due; it reads the file at every step (a restart does not lift it) and again at each decision (a HALT set while a forecast runs stops that decision; an account order is refused if HALT is set after its limits check, tools/limits.py R1), on an account after every settlement too (a fall past the peak limit sets HALT, tools/limits.py R4), writes a resume line when the file is gone, and its check fails a decision written while halted.
- R9: The tool shall, on a feed with a second exchange's table (one without rows yet included), decide a drop only when the price at its hour and at the hour before each carry a source time that can be read, is no later than its hour and is no older than fresh_minutes, not below their own low, and within venue_gap_pct of the second exchange, else write an untrusted line with the reason; and write unsettled a trade whose exit value fails the same check; it never fills a missing price.
- R10: The tool shall bind a ledger to its trading settings: every decision records the settings it was made with (drop_pct, min_expected_pct, fee_pct, half_spread_pct, stop_slip_pct, stop_sigmas, and trade_usd on a research ledger); a step given settings other than the ledger's first decision's decides nothing: each drop of its hour, found with the ledger's own drop_pct whether or not its readings row has come, is written missed with the settings that differ as the reason, what is due is settled with what each decision recorded, and the command exits 1; and the check fails a decision whose settings differ from the first decision's.

## Design
- inputs: the study (results/run_NNN.cmd, QUESTION.md settings); the feed folder (prices and readings as they arrive; prices' src_time and venueb_*.csv when the feed has a second exchange); team.toml [trading]; ops/HALT; ops/running/settings.toml [paper] (fresh_minutes, venue_gap_pct)
- outputs: paper/LEDGER.jsonl (append only), paper/HEAD.json, paper/LOCK (held during a step); the head again outside the study (docs/paper_heads/KEY.json for a study inside the project, else .paper_heads/ beside the study); --check and --report printed
- reads: the study and the feed
- writes: paper/ in the study, and the outside head named above
- clock: a decision at hour t uses the feed up to t; its settlement waits for t + 1 hour
- reuses: trade.fill, trade.usual_moves, trade.price_index, trade.worst_known, measures.forecast_cases_rows, walk_forward.write_cases, walk_forward.held_back_readings

## Hazards
- H1: decide a drop | too early or too late | a decision made after its outcome is visible | guard: R5, R3
- H2: settle a trade | done when it should not be | settled with a corrected price or changed settings | guard: R2
- H3: keep the ledger | not done when it should | lost or rewritten lines go unseen | guard: R3, R7
- H4: show the rival | done when it should not be | a rival of zero makes any result look good | guard: R4
- H5: run the rule | done when it should not be | paper runs a different rule from the backtest | guard: R1, R6
- H6: decide a drop | done when it should not be | a decision while the owner has halted the desk | guard: R8
- H7: decide a drop | done when it should not be | a decision on a stale, contradicted or unconfirmed price (an exchange down, up and wrong, or frozen) | guard: R9
- H8: decide a drop | done when it should not be | a later step decides with other settings, and one ledger passes as one try's record while it mixes two rules | guard: R10

## Review
- 2026-12-03 | Skeptic, rounds 1-23; pass called by the owner | 95c658eff6fb8ce3 | PASS | reviews/skeptic/2026-12-03_pilot-tool-cards-PASS.md
