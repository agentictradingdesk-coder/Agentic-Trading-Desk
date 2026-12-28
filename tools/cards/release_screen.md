# Card: release_screen.py

- level: C

## Purpose
The screen's release (book chapter 48): what reaches the live screen is the owner's to release, from evidence that
arrives finished, with one command back. A fault puts an unchecked or changed copy on the screen the owner trades from,
or loses the way back; the owner's look at the evidence page stands behind it.

## Requirements
- R1: The tool shall, with evidence, run the gate against the live edition, the page check with the tracer and the browser, and the pictures of both editions, and write the owner's page (EVIDENCE.md, EVIDENCE.html) under screen_evidence/FINGERPRINT/, naming the restart of the screen server (screen/README.md's command, team.toml [screen] live_port) after the release line and after the way back; the release line names the copy checked (--edition) when it is not screen/.
- R2: The tool shall refuse a release when the gate did not pass, or when its record does not hold its PASS (a route of team.toml with no result, a BLANK route, a problem listed), naming it.
- R3: The tool shall refuse a release when the gate or the page check ran on another copy than the one there now (fingerprint), naming both.
- R4: The tool shall refuse a release when the page check did not pass with every number traced and the browser run, its own record holding it (an entry for every route of team.toml, a P5 in each, no entry failed, the browser's results there), or when a changed route lacks a picture before or after (an empty file is none), naming the route.
- R5: The tool shall refuse a release when the live edition is not whole against its manifest (no way back), and when the owner's line does not name the fingerprint.
- R6: The tool shall refuse release and back when run from an agent's session (CLAUDECODE set).
- R7: The tool shall release by copying the copy to a new edition with its manifest, pointing CURRENT at it in one atomic rename and logging it; and go back by pointing CURRENT at the previous edition after checking it byte for byte against its manifest, never deleting an edition.
- R8: The tool shall, when the Live tab is among the changed tabs, or when any file the Live route uses (LIVE_FILES: server.py, live_helper.py, readers.py, pages.py, static/) differs from the live edition whatever was declared, run a short stale drill on the copy for the evidence, show its lines on the owner's page, and refuse a release unless it passed on this exact copy (its fingerprint), its record holds every rule's result (S1, S2, S3, S4, K), each passed, and its tabs left open stayed true.

## Design
- inputs: evidence --changed, --edition (default screen/), --data, --now; release --evidence, --owner; back --owner; team.toml [[screen.route]]
- outputs: screen_evidence/FINGERPRINT/ (gate/, after/, before/, EVIDENCE.json, EVIDENCE.md, EVIDENCE.html); screen_editions/EN/ with MANIFEST.json; screen_editions/CURRENT; a line in screen_editions/LOG.csv
- reads: screen/, screen_editions/, the data, team.toml ([screen] live_port for the restart line)
- writes: screen_evidence/ and screen_editions/ only (both denied to every agent by .claude/settings.json)
- clock: the evidence's frozen data time; UTC for the log
- reuses: screen_gate.run_gate, tree_fingerprint, current_edition; page_check.run; stale_drill.py (run as a program)

## Hazards
- H1: release a copy | done when it should not be | an unchecked copy, one changed after its check, or one whose evidence is empty or contradicts its own verdict, goes live | guard: R2, R3, R4, R8
- H2: release a copy | done when it should not be | the maker releases its own change | guard: R6
- H3: release a copy | done when it should not be | the way back is broken and a bad release cannot be undone | guard: R5, R7
- H4: go back | done when it should not be | a changed old edition comes back as if it were the old one | guard: R7
- H5: release a copy | not done when it should | a complete release is refused and the owner learns to bypass the tool | guard: R2, R3, R4, R5
- H6: release a copy | done when it should not be | a change to the Live tab that only shows when the feed stops passes on a picture of a frozen copy, also when the Live tab was not declared | guard: R8
- H7: release or go back | not done when it should (the restart of the running screen server) | the owner moves CURRENT but the running server still serves the old edition | guard: R1

## Review
