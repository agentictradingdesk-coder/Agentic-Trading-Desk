# Scope: reading_lookup

## Job
One command with three verbs: find searches every reading the lab holds by words or by code and prints what it is and where it is; read gives the value of one reading for one coin at one minute, as known at that minute, or its whole day; census runs find and read over the whole register and counts found, read, refused and missing, with the seconds (ASK.md Job).

## Not its job
- Choosing readings or splitting them into usable and excluded: reading_finder does that and writes the step 8 receipt (ASK.md Not its job).
- Computing a reading or changing the register (ASK.md Not its job).
- Opening a day or coin that the reader refuses: it quotes the reader's refusal (ASK.md Not its job; Design step 4).
- Joining readings to triggers: reading_joiner does that (ASK.md Not its job).
- Deciding a value, a meaning, a unit, or which days and coins are open: these come from the reader and the register only (Design "Never recompute").
- Writing a receipt: it answers questions; the step tools write receipts (Design step 6).

## Who calls it
- Scout and Nitpick, at any step: "do we hold this, what does it mean, what was its value then" (ASK.md Who uses it).
- STRATEGY (ASK.md Who uses it).
- The lab owner, who reads the census (ASK.md Who uses it).
