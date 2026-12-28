# SCOPE: idea_pool

## Job
Keep one append-only parquet table of every trading idea the lab has, with its mechanism, if_false, other explanation, rough size against the fee, sources, status, step reached and result link, written by this one writer from one idea card form (TOML) that is refused, with one plain line and nothing written, when a field is empty, when the idea is already in the pool with a result and the card does not say what is new, or when a status, step or link is not allowed (ASK.md Job, Output, Example 3; Design "Steps inside the tool" 1 to 6).

## Not its job
- Judging ideas or picking the next one: Scout picks (ASK.md "Not its job").
- Finding ideas: the research skill does that, the pool only stores them (ASK.md "Not its job").
- Deciding a status, step or result link: they are typed by whoever writes them, through the status command (ruling 1; Design "Never recompute").
- Writing the words of the seed cards: Sleuth, the requester, does (Design "Meanings decided" 6).
- Keeping agents from writing the pool folder by hand: the check command finds such a file, and the write reach (pieces A3, B1) keeps it out (Design "Hazards").
- Reading market data: it reads none (Design "Rules that apply", R12).

## Who calls it
Scout at steps 1 and 2 (is the idea new, which idea next), Nitpick (was it tried before) and the step keeper of the strategy process (it refuses a card that repeats an idea with a result unless it says what is new), for STRATEGY (Sleuth), the requester, decisions D427 and D428, plan 21.300 and 21.301, spec piece C1 (ASK.md "Requester", "Who uses it and for which decision").
