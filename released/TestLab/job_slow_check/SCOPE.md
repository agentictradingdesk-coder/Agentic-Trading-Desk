# Scope: job_slow_check

## Job
For one build day, say for each step's job how long it took (or has been running) against the same step of the previous built day, and which other runner jobs ran beside it (ask: "## Job").

## Not its job
- It does not stop, refile or reprioritise any job, and it reads no process table ("ps is refused to the seats") (ask: "## Not its job").
- It does not call a day built or not built; "BUILT_<D>.ok does that" (ask: "## Not its job").
- It does not judge which neighbour caused the slowness; "it lists them" (ask: "## Not its job").
- It does not measure a day with no state folder LOG.txt: that day is refused, "the day has no state folder LOG.txt" (ask: Example 3).

## Who calls it
- baker in P5, to decide "whether a late day is stuck (a fix) or only slow (name the neighbours to the keeper and the owner, no fix)" (ask: "## Who uses it and for which decision").
- the keeper's W4 "when a day is late", for the same decision (ask: "## Who uses it and for which decision").
