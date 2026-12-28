# Card: lifecycle.py

- level: C

## Purpose
A strategy's life on paper (book chapter 60): in, up, down and out, each move by a written rule, each move one
chained line in ops/LIFECYCLE.tsv, written by this program only, run by the conductor. A fault puts a strategy with no
edge on full paper risk, keeps one that stopped working, sends one to the owner's queue that never earned it, lets two
strategies hold more paper risk than ops/LIMITS.toml allows, or lets a move happen with no record of why.

## Requirements
- R1: The tool shall move a study sealed by the owner or the charter, its proposal claiming yes, to proposed (R-propose).
- R2: The tool shall move a proposed strategy to admitted only when its line in docs/FORWARD.md is a PASS (R-admit), and to retired when it is a FAIL (R-fail).
- R3: The tool shall start an admitted strategy on paper-small only when the paper risk of every active strategy, with room kept for this one at risk_full_pct (a canary: at risk_small_pct), is within LIMITS.toml's risk_pct times max_open (R-start).
- R4: The tool shall move a strategy up to paper-full only after paper_small_months in paper-small whose trades make money, with room at risk_full_pct, and only after the stop line (tools/stop_rule.py, from those trades, for a watch as long as the paper-full months) is saved in work/STUDY/paper/LINE.json (R-up).
- R5: The tool shall move a strategy that spent paper_full_months in paper-full without crossing its line to live-candidate and write one line in ops/LIVE_QUEUE.tsv for the owner, changing nothing outside ops/ (R-queue).
- R6: The tool shall move a paper-full strategy or a live candidate down to paper-small when its paper-full trades cross the saved line (R-down; a live candidate leaves the owner's queue with a line).
- R7: The tool shall retire a paper-small strategy whose trades cross the saved line again after a move down, or whose paper-small months end without making money (R-retire).
- R8: The tool shall retire a strategy whose finding tools/findings.py retired (R-finding), a live candidate too, which leaves the owner's queue with a line.
- R9: The tool shall read a strategy's settled paper trades from work/STUDY/paper/TRADES.csv or, without it, from the certified part of tools/paper.py's LEDGER.jsonl (the lines up to its head, passing paper's own check, asked whatever the head's row count, so a zero-row head beside a ledger that holds lines is a disagreement; a ledger that cannot be certified moves nothing), each at the stage the ladder held at its entry hour and counted only by a decision at or after the hour its settlement was written; the file read is the evidence of a move judged on it.
- R10: The tool shall start a canary (PROPOSAL.md "- canary of: STRATEGY") only while no other canary of that strategy is active, and, when the canary goes up by R-up, retire its strategy first (R-replaced).
- R11: The tool shall never hold, at any step, more paper risk than LIMITS.toml allows.
- R12: The tool shall refuse a move the ladder does not allow, a move from a retired strategy, a move whose evidence file is missing or is not its rule's, and a move whose rule does not hold now; check shall fail a ledger whose first line is not the exact header, whose chain is broken, any later line (a header-like one too) with other than its nine fields, or whose moves the ladder does not allow.

## Design
- inputs: docs/CHARTER.toml [ladder], ops/LIMITS.toml, work/STUDY/SEAL.json and PROPOSAL.md, docs/FORWARD.md, docs/FINDINGS.md, work/STUDY/paper/TRADES.csv or LEDGER.jsonl with its heads (paper/HEAD.json and the copy kept outside the study)
- outputs: ops/LIFECYCLE.tsv (utc, strategy, from, to, rule, evidence, evidence_sha16, prev_sha16, sha16), ops/LIVE_QUEUE.tsv, work/STUDY/paper/LINE.json
- reads: the files above
- writes: only the outputs; check and status write nothing
- clock: --now (the conductor's slot); the clock otherwise
- reuses: stop_rule.line and watch (Part 6), paper.read_ledger and problems (the ledger's own check), the charter's [ladder], LIMITS.toml [position]

## Hazards
- H1: move a strategy up | done when it should not be | a strategy with no edge reaches full paper risk or the owner's queue | guard: R2, R4, R5
- H2: move a strategy down | not done when it should | a strategy that stopped working keeps its paper risk | guard: R6, R7, R8
- H3: start a strategy | done when it should not be | the paper account holds more risk than the owner allows | guard: R3, R11
- H4: write a move | done when it should not be | a move written or edited by anyone but the ladder: the record of why a strategy moved is lost | guard: R12

## Review
