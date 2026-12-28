# Card: limits.py

- level: C

## Purpose
The owner's limits on the paper account (book chapter 23), checked before every order's line is written, every
order of every strategy counted at once. A fault lets an order past a limit the owner set once (more risk at the stop,
a second position, trading through a fall the owner said must halt everything), or lets a refused order be written as
a decision: the owner would trust a paper record, and later a switch to live, on limits that were not applied. The
owner's calls of 3 Dec 2026 20:24Z (docs/OWNER_CALLS_P8_20261203.md) added the risk ladder, the risk of what the
account holds now, no order larger than the account (L11) and the 50-coin market list.

## Requirements
- R1: The tool shall check an account order against every clause of ops/LIMITS.toml before any line for it is written, and write exactly one line: a decision to take, with its size and the limits' fingerprint, when every clause holds, or a refused line naming every clause broken; it holds the account's lock (ops/ACCOUNT.LOCK, exclusive) from its read of the account to that line, so orders of strategies stepped at once are checked one after the other, and reads ops/HALT again just before the line (a HALT set after the check refuses the order: HALT); tools/paper.py sends every take of an account study through it, and its check fails an account take without that record.
- R2: The tool shall refuse an order that breaks any one clause with that clause's id: L1 coin off the list, L2 price outside the collar, L3 stop not at stop_sigmas of a measured usual move, L4 loss at the stop above risk_pct of the account, L5 a position already open in that hour across the account, or a take of an earlier hour whose exit no settle or unsettled line has closed yet (its result is not in the account, so no order is sized without it or placed ahead of its loss), L6 and L7 orders per hour and per day of the strategy (refused ones counted), L8 a fall from the peak at or past max_fall_pct, L9 a duplicate of an accepted order, L11 an order's value above max_order_pct of what the account holds at the order's hour; and let an order just inside every clause through.
- R3: The tool shall throttle a strategy after throttle_after refusals for L6 or L7 within 24 hours by writing ops/THROTTLED/STRATEGY, refuse every order of a throttled strategy (L10), and never remove the file.
- R4: The tool shall write the account's ops/HALT when its fall from the peak reaches max_fall_pct, before any decision of the step and after every settlement (a late one written on a retry of an hour already processed included), and take the peak from the owner's last reset (ops/PEAK_RESETS.tsv) onward.
- R5: The tool shall refuse every order (L0) when ops/LIMITS.toml is missing, unreadable, lacks a limit, holds risk_pct or risk_new_pct outside risk_pct_allowed or risk_new_pct above risk_pct, max_order_pct outside above 0 to 100, any number that is not finite or outside its range (collar_pct above 0 and at most 100, risk_pct_allowed above 0 and at most 100, positive sizes, counts not below 0), or a market list that is not distinct coin names holding every allowed coin.
- R6: The tool shall size a position so that its worst known loss at the stop is the strategy's risk (R7) of what the account holds at the order's hour (paper_usd plus every trade settled by then, never the starting paper_usd), rounded down to the cent, and at most max_order_pct of it; L4 and L11 check the order against the same base, and recheck against the base and the ladder of each order's own hour.
- R7: The tool shall take a strategy's risk from the ladder: risk_pct when its newest move in OPS/LIFECYCLE.tsv stamped at or before the order's hour went to paper-full or live-candidate (tools/lifecycle.py), risk_new_pct otherwise, and risk_new_pct for every strategy when that record fails tools/lifecycle.py's check; each take records its stage, its risk and the balance it was sized on.
- R8: The tool shall give the market list (LIMITS.toml [coins] market) to the programs that read the market (load, market) and trade only the coins of [coins] allowed.

## Design
- inputs: OPS/LIMITS.toml; the account's ledgers (OPS/night/paper/*/paper/LEDGER.jsonl, LIMITS.toml [account] ledgers); OPS/THROTTLED/; OPS/PEAK_RESETS.tsv; OPS/LIFECYCLE.tsv (the ladder, read and checked through tools/lifecycle.py)
- outputs: one ledger line per order (through tools/paper.py's append); OPS/THROTTLED/STRATEGY; OPS/HALT (L8 only); OPS/ACCOUNT.LOCK (held during an order's check and line); status and recheck printed
- reads: the account's ops folder
- writes: the strategy's ledger, THROTTLED/, HALT, ACCOUNT.LOCK
- clock: an order at hour t is checked against the ledgers' lines written at or before t
- reuses: paper.append, paper.read_ledger, trade.bound_pct, trade.settings, lifecycle.check, lifecycle.lines

## Hazards
- H1: write an order's line | done when it should not be | an order past a limit is written as a decision | guard: R1, R2
- H2: check the limits | too early or too late | the check runs after the line is written, so a refused order already counts | guard: R1
- H3: stop a strategy that floods orders | not done when it should | a runaway strategy keeps sending | guard: R3
- H4: halt the account | not done when it should | the desk trades on through a fall the owner said halts everything | guard: R4
- H5: read the limits | done when it should not be | a broken limits file is read as no limits | guard: R5
- H6: size a position | too long or too short | a position risks more than the owner's share at its stop | guard: R6, R2
- H7: size a position | done when it should not be | after a fall, a trade sized on the starting account risks more than the owner's share of what is left | guard: R6
- H8: read the ladder | done when it should not be | a strategy not proven, or a ladder line edited by hand or written after the order's hour, gets the full risk | guard: R7
- H9: size an order | too long or too short | one order larger than the account itself | guard: R2, R6
- H10: size an order | too early or too late | strategies stepped one after another: an order sized before another strategy's due exit is settled, on a balance without its loss, or placed ahead of a loss that crosses the fall | guard: R2, R4, R6
- H11: write an order's line | done when it should not be | two strategies stepped at once both checked against the account before either line, so both take the one slot; or a HALT set between the check and the line | guard: R1

## Review
