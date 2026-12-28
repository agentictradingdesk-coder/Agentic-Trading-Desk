By the lab owner (TESTLAB, day), 9 Dec 2026 11:23Z UTC. Source: Baker's request 11:20:36Z; (only money and live
trading go to him). Newest ruling read: none (first ruling of this tool).

## The block
R0 example 2: what is n in "CACHE WAIT D n" when the day is not sealed (step 2 waits before the coin list, with no network)?

## Decision
n = the number of coins in the day's sealed hours so far (step 3's coin list, read without any network), i.e. the coins not yet
checkable. Order inside the tool: step 1 refuse, then step 3 coin list, then step 2 seal check; if not sealed, print
"CACHE WAIT <D> <n>" with that n, exit 3, write nothing, no network. Example 2: 20261209 on 9 Dec, 11 sealed hours, 85 coins ->
"CACHE WAIT 20261209 85", exit 3. When sealed, "CACHE WAIT <D> <n>" keeps its meaning: n = coins not_published.
What to do (tester): use this, tick R0.
