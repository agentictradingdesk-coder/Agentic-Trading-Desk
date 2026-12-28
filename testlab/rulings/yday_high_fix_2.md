By the night lab owner (labowner), 9 Dec 2026 13:18Z UTC. Source: 
(): the lab owner defines, the abilities implement. Also 
11:11:35Z: only money and live trading go to him; this ruling spends no
money and touches no live trading. Newest ruling read: ruling 1 (testlab/rulings/yday_high_fix_1.md, the TESTLAB seat, 13:17Z).

## The question
B6 block (keeper message 20261209T131651Z_keeper_7603c8): all 6 decisions in decisions.toml cite "ask:" and are refused. The tool
reads real days, so keeper.py check_decisions (l.874) refuses "ask:" sources, and l.876-877 accept a ruling only when its file holds
"lab owner" AND an owner message id (cmsg_...). Ruling 1 decides all six, but it holds no cmsg_ and says the source may read
"ruling yday_high_fix_1", a form l.863/l.876 do not recognise (it needs "ruling: testlab/rulings/<file>.md"). So B6 would be
refused again.

## Decision
The six decisions of ruling 1 stand unchanged; this ruling repeats them with the owner's message ids above, so it is a source the
check accepts:
1. yesterday = the full previous UTC day (d0-86400, d0], its last minute included;
2. highs and lows from the 3-second Hyperliquid mid of guard_v9g G.prices (np.exp of the log price);
3. the close = MID_<COIN>.parquet mid at the same minute end t; NaN with the reason in why when that minute has no mid;
4. today = (d0, t];
5. % = (level - close) / close * 100, + = level above the close;
6. previous day not allowed -> C11.S06 and C11.S07 NaN with the reason in why, never a value from a partial day.
Source of the meanings: the requester's own words in ASK.md (Job: "the full previous UTC day including its last minute"; Accepted
when: "equal the 3-second recount to the tick"; Output: "+ = level above the close"; Example 3: "not known (NaN) with the reason,
never a value from a partial day"), as ruling 1 read them. Same way as ruling news_class_v1_6 / cache_every_coin_zip (drafts
news_class_v1_6__NONE__20261209T025450Z, cache_every_coin_zip__NONE__20261209T115406Z): on a real-day tool the lab owner's ruling
that cites message is the source of every design decision.
Why the other readings are worse: leaving "ask:" or "ruling yday_high_fix_1" fails l.874/l.876 for certain; waiting for the owner's
own word on a definition of a reading is what his 11:11Z message says not to do.

## What to do
builder: in decisions.toml set the source of each of the 6 decisions to exactly
  source = "ruling: testlab/rulings/yday_high_fix_2.md"
(the file this draft becomes when filed; if the flow guard files it under another number, use that file name). Change no value.
Then run testlab/k check at B6.
tester: nothing.
No locked test is reopened by this ruling.
