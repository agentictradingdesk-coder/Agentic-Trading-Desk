By the night lab owner (labowner), 9 Dec 2026 03:44Z UTC. Source: . Answers the block at B2 (lessons conflict). Newest ruling read: sequence_reader_v0_18_3 (ruling 3).

Question: the design ("Rules that apply") names lessons BL1, BL4, BL13, BL16 from the seats' register; the keeper refuses BL ids
as not in the lessons register; the reviewer disagreed because the card lists register ids that nothing maps to the BL ids.

Decision (the same as news_drift ruling 2 on the same question, 8 Dec 22:36Z):
1. The register ids on the card stand: CL03,CL05,L-015,L-149,L-162,L-173. The reviewer accepts them.
2. BL ids live in the seats' register LESSONS_BUILD_V1.tsv (testlab/keeper/keeper.py line 51: not readable in the team's sandbox),
   so the keeper inside the team (keeper.py lines 55-71, check at line 714) can never accept them and no member can cite them. Read the
   design's "Rules that apply" line as: R1 R3 R6 R7 R9 R10 R12 R13 R14 R15 R15b R16, REAL DATA, ALWAYS, THE TEAM KEEPS MOVING, and
   the card's register lessons above.
3. What the four BL ids say stays in force through the design and the register, so nothing is lost:
   - BL1 (profile before speeding up) = L-015 and CL05.
   - BL4 (side by side within the cap) = the design's Speed budget ("5 workers", full lab run limit 300 s); no register id needed.
   - BL13 (one slice, then one full run) = rule R10 (smallest test first) and L-149 (time the full real run).
   - BL16 (a speed change only with a cell-by-cell proof) = Meanings decided 2 (every table of the 100 R3 windows equal cell by
     cell, TEXT2 byte-equal, after every code change) and R9; L-162 (do not tune code to make a recount EQUAL) backs it.
     Meaning 2 now rests on "Meanings decided 2; R9", not on the BL id.
Why not the other readings: adding BL ids to the register is the owner's lessons file and the keeper still could not read them;
dropping the BL content would lose meaning 2's proof, which stays through the design itself.

What to do: builder, repeat B2 with the card's lessons as they are (CL03,CL05,L-015,L-149,L-162,L-173), then testlab/k check.
Reviewer: check the lessons against the register and this mapping, not against the BL ids.
