# Card: trace_numbers.py

- level: B

## Purpose
Checks that every number on the screen and in a chat answer is a cell of a table, with the right row, column and unit
beside it (book chapters 48 and 50; reused by Part 7). A fault passes a number that is not in any table, or one
bound to the wrong coin or day, and the owner reads it as true; the gate, the page check and the owner's eye on the
evidence page stand behind it.

## Requirements
- R1: The tool shall mark a number TRACED only when its support, its value and its binding all hold.
- R2: The tool shall fail a number whose cited table, row or column does not exist, or whose cell is empty, and say which.
- R3: The tool shall compare the number shown with the cell at the rounding shown, and name a percent shown as a fraction as a unit slip.
- R4: The tool shall fail a number whose row label, sentence or clause names another row (a coin) or another day than its cell; a day written with a year (14 May 2025, May 14, 2025) names that year only.
- R5: The tool shall fail a number whose column's name or words, or whose unit, is not beside it or in its header, and a number shown with a unit that is not its cell's own (a price under 'Close (%)' or 'Close (EUR)', or written €489.66; a price may show usd or $; the units known: %, bp, s, usd, $, EUR, GBP, JPY, CHF, CNY and their signs); an age's unit is the s after it, not its column's header.
- R6: The tool shall mark every number without a citation UNTRACED, its unit straight after it or not (50bp), and leave dates, clock times, file names and runs of letters and digits mixed (a hash) out of the count.
- R7: The tool shall check an age against the page's time and the cited time, within one second.
- R8: The tool shall exit 0 only when every number is traced, 1 when one is not, and 2 on bad use, and print the count.
- R9: When a number's value is wrong and another row of the cited table holds it in the same column, the tool shall name that row (up to three) in the reason.

## Design
- inputs: a page (file or 127.0.0.1 address) or an answer (file or standard input); table folders; the dictionary TSV (table, column, kind, name, unit, words)
- outputs: one line per number and the count; --json writes every verdict
- reads: the page or answer, the named tables, the dictionary
- writes: the --json file only
- clock: an age uses the page's own data-now; nothing else uses a clock
- reuses: nothing (standard library only, so other parts can copy it)

## Hazards
- H1: mark a number traced | done when it should not be | a number that is not in the table, or belongs to another coin or day, reaches the owner as true | guard: R1, R2, R4
- H2: compare a value | done when it should not be | a percent shown as a fraction passes | guard: R3
- H3: find the numbers | not done when it should | a typed number on a page is never checked | guard: R6
- H4: check the label | not done when it should | the right value under the wrong header passes | guard: R5
- H5: check an age | too early or too late | an old number shown as fresh passes | guard: R7
- H6: report the verdict | done when it should not be | a caller reads success from a run that found a fault | guard: R8

## Review
