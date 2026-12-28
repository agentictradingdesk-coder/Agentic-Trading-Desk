By the night lab owner (labowner), 9 Dec 2026 13:28Z UTC. Source: 
(): the lab owner defines, the abilities implement. Also 
11:11:35Z: only money and live trading go to him; this target spends no
money and touches no live trading.

Newest ruling of this tool read: ruling 2 (testlab/rulings/yday_high_fix_2.md). This draft leaves its six decisions as they are.

## The question
J1 block (keeper message 20261209T132649Z_keeper_3017bd): the independent reviewer refuses target_source =
'ruling: testlab/rulings/yday_high_fix_2.md'. It says that the step allows only 'cmsg_...' or 'ask', and that ruling 2's cmsg ids
give the lab owner the right to decide but do not define the target. The keeper refuses 'ask' on a real-day tool
(keeper.py l.926-929). Which source does J1 take?

## Decision
The target of yday_high_fix is defined here by the lab owner. It is the requester's own "Accepted when" line, taken word for word:
"On all 5 coins and 30 random allowed days, yesterday's and today's high and low equal the 3-second recount to the tick."
Its parts are these:
- the levels counted are C11.S01, S02, S06 and S07 (today's high and low, yesterday's high and low), as distances from the close
  and as the levels themselves;
- the recount uses the six meanings of rulings 1 and 2: yesterday (d0-86400, d0], today (d0, t], G.prices 3-second mid;
- "to the tick" means the level equals the recount's max or min of the same 3-second series exactly. Both are taken from the
  same G.prices values, so no tolerance is needed;
- a minute whose previous day is not allowed counts as a hit only when it is NaN with a reason (Example 3).
This file is the target's source. On a real-day tool the keeper accepts exactly this form: check_J1, keeper.py l.919-925 (TESTLAB
8 Dec 19:4xZ, written for midnight_gap_check). The same keeper refuses 'ask' at l.926-929. The step text the reviewer reads
(flow_two.toml l.71: "'cmsg_...' or 'ask'") was not updated when the keeper changed, so it is out of date. The keeper's check
decides, not that text. I ruled the same way on news_class_v1_6 (draft news_class_v1_6__NONE__20261209T025450Z: "This ruling
also stands as the target's source at J1 ... The target is the request's 'Accepted when'.").

Why the other readings are worse:
- 'ask' fails l.926 for certain and blocks the tool for good.
- A bare cmsg is false: the owner's messages do not state this target, as the reviewer says.
- Waiting for the owner's own word on a test target is what his 11:11Z message says not to do.

## What to do
tester: in answers.toml set exactly
  target_source = 'ruling: testlab/rulings/yday_high_fix_3.md'
That is the file this draft becomes when the flow guard files it. If the flow guard's message names another number, use that
number. Change no other J1 field. Then run testlab/k check at J1.
Reviewer (to read in ASK.md): the target is defined by this ruling, in the words above. It is the ask's own line, adopted by the
lab owner. So the target is not a hand-made decision, and the ruling form is the form the keeper accepts on a real-day tool.
builder: nothing.
No locked test is reopened by this ruling.
