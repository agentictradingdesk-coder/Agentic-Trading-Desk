# Card: key_check.py

- level: B

## Purpose
The key check (book chapter 23): no exchange key, private key or exchange order address anywhere in the lab, so
nothing in it could place an order or move money. A fault lets a key sit in the lab unseen, where any agent can read it.

## Requirements
- R1: The tool shall report every exchange key or secret written as a value, PEM private key and wallet private key in a text file the lab's git tracks or would track, outside the data store, without printing the value.
- R2: The tool shall report every address that places orders or reads accounts at the big exchanges' interfaces, and no public market-data address.

## Design
- inputs: the lab's files (git ls-files -co --exclude-standard), as text
- outputs: one FOUND line per finding (file, line, kind); a count; exit 1 on any finding
- reads: the lab's tree
- writes: nothing
- clock: the tree as it stands
- reuses: none

## Hazards
- H1: find a key | not done when it should | a key in the lab is read by an agent or copied out | guard: R1, R2

## Review
