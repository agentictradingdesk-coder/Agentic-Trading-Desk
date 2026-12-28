# Card: <tool file name, e.g. trade.py>

- level: <A, B or C (docs/BUILDING_TOOLS.md); set by the owner>

## Purpose
<what decision the tool serves, and the worst a fault could do>

## Requirements
- R1: The tool shall <one testable sentence>.

## Design
- inputs: <exact files and columns>
- outputs: <files written, what is printed>
- reads: <what it may read>
- writes: <what it may write>
- clock: <which time each value is known at>
- reuses: <existing tools and functions>

## Hazards
- H1: <the action> | <done when it should not be / not done when it should / too early or too late / too long or too short> | <the harm> | guard: R1

## Review
- <YYYY-MM-DD> | <reviewer, never the builder> | <fingerprint printed by check_trace> | <PASS or BLOCK> | <review file>
