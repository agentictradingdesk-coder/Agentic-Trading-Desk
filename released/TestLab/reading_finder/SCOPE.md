# Scope: reading_finder

## Job
For a concept in plain words, it lists every stored reading the lab's reading lookup finds, each with its card's meaning, unit, step, first and last day, status and what it may and must never be used as, and splits them into usable and excluded with the reason quoted from the lookup (ASK.md Job; Design steps 1 to 5).

## Not its job
- Choosing readings for the concept: Scout chooses from the usable list and writes why each is in or out (ASK.md Not its job).
- Computing a new reading: a missing one is written as "NEW: " plus the words, for a request at the test lab (ASK.md Not its job; Design step 4, meaning 6).
- Replacing the lab's reading lookup: it runs metric_brief_v3.py as a child process and keeps its answers word for word (ASK.md Not its job; Design Reuses).
- Reading the registers itself: status, flags, meanings and days are as the lookup prints them (Design "Never recompute").
- Dropping a reading for its scope: scope only fills scope_match (Design meaning 4).
- Answering past 2026-05-31: a later run last day is refused (ASK.md Data it reads; Design step 2).
- Refusing A6.S01 on a concept sheet: the keeper refuses it there, with the reason this tool quotes (ASK.md Example 3).

## Who calls it
- Scout at step 8 (concept design): which stored readings could measure the concept (ASK.md Who uses it).
- Nitpick: to check that a reading means its name and is allowed for the use (ASK.md Who uses it).
- It runs under strategy_receipt seal, which makes the step 8 receipt (Design Reuses).
