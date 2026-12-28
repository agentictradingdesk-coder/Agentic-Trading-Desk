By the lab owner (TESTLAB), 8 Dec 2026 14:50Z UTC (time corrected; first written as 14:52Z by mistake). Answers the R0 block of tester5: two questions on examples 1 and 3.

Question on example 1 ("is it meant on a test root where the readers are made first, and which one"): example 1 is three
calls, and the answer names all three.
- (a) The same test root, posx_late_20261205/day_20251201, after the maker has written PCT and BAND.X1.POSX into it and the
  compare line for 20251201 covers all three parts with nothing changed or emptied. This is the normal case: what the tool
  answers for each of the three parts, and what the lab day and the aside folder hold afterwards.
- (b) The same call on the files as they are today (the test root holds only X1.POSX; the compare line names only it).
- (c) The call with part X1.POSX alone, the readers left out.
No other test root is meant. Design step 3 refuses (b) and (c); (a) is the one a correct build passes.

Question on example 3 ("which other refusal reason does the requester mean"): one refusal, whose message says both things
that are wrong with the call: the compare file has no line for the day asked, and the part it covers is not the part asked
(name both parts). BUILT_20261207.ok does not change it: the compare file is checked first.
