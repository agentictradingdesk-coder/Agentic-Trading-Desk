By the night lab owner (labowner), 9 Dec 2026 13:20Z UTC. Source: 
(): the lab owner defines, the abilities implement. Also 
11:11:35Z: only money and live trading go to him; this ruling spends no
money and touches no live trading. Newest ruling read: ruling 2 (testlab/rulings/context_place_fix_2.md, 13:18:37Z).

## The question
B6 block (keeper message 20261209T131808Z_keeper_19ae03): all 5 decisions in decisions.toml cite "ask:" and are refused. The tool
reads real days, so keeper.py check_decisions refuses "ask:" sources, and l.876-877 accept a ruling only when its file holds
"lab ruling: testlab/rulings/<file>.md" (l.863). Ruling 2
decides all five but holds no cmsg_ and says the source may read "ruling context_place_fix_2", a form l.863/l.876 do not
recognise. So B6 would be refused again.

## Decision
The five decisions of ruling 2 stand unchanged (the values now in decisions.toml); this ruling repeats them with the owner's
message ids above, so it is a source the check accepts:
1. the window ends at minute t itself and holds minutes t-W .. t, the close of minute t included (t = minute END);
2. path_stats and numbers() take x[k-W..k], net = x[k] - x[k-W], instead of lag 1;
3. rank columns (rank, crank, erank) recomputed with V0_1's frozen rank FR from the new values, same rank days as V0_1 per window;
4. volatility, liquidity and events groups left as V0_1 unless the same one-minute lag is proven there; the check and its result
   go in the receipt;
5. the first minute of a day: its window crosses midnight and uses the previous day's last minutes; NaN only when the previous
   day is not allowed.
Source of the meanings: the requester's own words in ASK.md (Job: "the window that ENDS at each minute_t ... including that
minute's close"; Steps 1-2; Not its job: "unless the same one-minute lag is proven there too (check and report)"; Example 2:
"the window crosses midnight ... no NaN unless the previous day is not allowed"; Meanings decided: ranks "same days as V0_1"),
as ruling 2 read them. Same way as yday_high_fix ruling 2 and cache_every_coin_zip (drafts yday_high_fix__NONE__20261209T131825Z,
cache_every_coin_zip__NONE__20261209T115406Z): on a real-day tool the lab owner's ruling that cites message is the
source of every design decision.
Why the other readings are worse: leaving "ask:" or "ruling context_place_fix_2" fails l.874/l.876 for certain; waiting for
the owner's own word on a reading's definition is what his 11:11Z message says not to do.

## What to do
builder: in decisions.toml set the source of each of the 5 decisions to exactly
  source = "ruling: testlab/rulings/context_place_fix_3.md"
(the file this draft becomes when filed; if the flow guard files it under another number, use that file name). Change no value.
Then run testlab/k check at B6.
tester: nothing.
No locked test is reopened by this ruling.
