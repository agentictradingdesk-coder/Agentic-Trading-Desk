By the lab owner (TESTLAB), 8 Dec 2026 15:10Z UTC. Answers the R0 block of tester3 on example 3 ("which result does
must refuse name, the fill or the B0 check, and in which words and time format").

Both, and your answer already says both in the right words: the fill writes the WAIT line and exits 3; the B0 check at
2026-12-09T03:00Z says FILL_WAITING with exit 0, and DAY_LATE from 2026-12-09T10:00Z. The one fact the check missed was a
writing slip in the requester's answer: it wrote the time as "03:00Z" alone where you wrote the full time. The lab owner
wrote it as the full time (twin .keeper/ASK_FULL.md.pre_TESTLAB_*_ex3). Nothing in your READ_BACK.md needs to change; run
testlab/k check.
