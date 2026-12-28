# Card: page_check.py

- level: B

## Purpose
The page check (book chapter 48): every golden route of one edition checked by program, never by the one who made
the change: the page answers, its golden elements are there, no status by colour alone, contrast at WCAG AA, and with
--trace every number traced. A fault passes a broken or unreadable page; the gate and the owner's eye stand behind it.

## Requirements
- R1: The tool shall fail a route that does not answer, answers an error, or answers a page with no content (P1).
- R2: The tool shall fail a route that lacks any golden element of team.toml [[screen.route]] (P2).
- R3: The tool shall fail any element that shows a status by its colour (a st-* class or its own colour) without a status word (ON_TIME, LATE, NOT_YET, BREAK, TRACED, UNTRACED, WRONG) and its symbol (P3).
- R4: The tool shall fail any text colour, in the style sheet or the page, under 4.5 to 1 against its background (P4).
- R5: The tool shall report the browser checks NOT RUN, and never as passing, when the owner's browser is not installed.
- R6: The tool shall, with --trace, fail a route on which any number is not traced to its cell (P5).
- R7: The tool shall write page_check.json and exit 0 only when every check that ran passed, 1 otherwise and 2 on bad use.
- R8: When the browser runs, the tool shall fail a route whose page logs an error or fails to load a file (status 400 or more), naming the file and its status (B1).
- R9: The tool shall fail a page with the health line that does not reload at least every [screen] helper_max_age_s, a Live tab that does not reload at least every smallest max_age_s, and a page whose ages do not carry data-known and data-limit or lack the script that counts them on (P6): its code, without comments, must read the drawn time, each age's moment and limit, turn LATE, run a timer every second and reload on a timer; what the script does is proved in a browser by the stale drill, not by P6.

## Design
- inputs: --edition (default screen/), --data, --now, --trace; team.toml [[screen.route]] and [screen] browser_python; the edition's static/style.css
- outputs: OUT/page_check.json; one line per check; pictures in OUT/pictures/ when the browser runs
- reads: the edition, the data, team.toml, docs/DATA_DICTIONARY.tsv (with --trace)
- writes: OUT only; a temporary copy of the data, removed at the end
- clock: one frozen time, as the gate
- reuses: screen_gate.copy_data, serve, fetch, blank; trace_numbers.trace_page

## Hazards
- H1: pass a page | done when it should not be | a blank page or a missing table passes | guard: R1, R2
- H2: pass a status | done when it should not be | a reader who cannot tell the colours apart reads LATE as on time | guard: R3, R4
- H3: report the browser checks | done when it should not be | checks that never ran are read as passed | guard: R5
- H4: pass the numbers | not done when it should | a number nobody can trace reaches the owner | guard: R6
- H5: report the verdict | done when it should not be | a caller reads success from a failed check | guard: R7
- H6: pass a page the browser could not draw whole | done when it should not be | a page without its style sheet passes the contrast check read from the file | guard: R8
- H7: pass a page left open | done when it should not be | a tab opened before the feed stopped still says ON_TIME an hour later (book chapter 3) | guard: R9

## Review
