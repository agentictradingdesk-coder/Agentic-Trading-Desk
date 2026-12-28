By the lab owner (TESTLAB), 9 Dec 2026 03:44Z. Answers the block at B2 (the builder's question: the design names lessons BL1 BL4 BL13 BL16, but k check refuses them as not in the lessons register). Newest ruling read: sequence_reader_v0_18_3 (ruling 3).

Facts: the keeper reads BL ids from the team's build register (keeper.py lessons(), the LESSONS file) only when that file is readable
from the run; from the builder's run it is not, so those four ids are unknown there. This is a fault of my design (it named ids the
builder's keeper cannot see), not of the builder.

Decision:
1. At B2 name only lesson ids that your own k check lists. Do not name BL1, BL4, BL13 or BL16.
2. Their rules still apply, carried in words in ARCHITECTURE.md (no id needed): profile before speeding up (cProfile on one window,
   fix the top line, report measured seconds); independent windows run side by side within 5 workers; iterate on a slice, prove
   equality there, then one full run; every code change that touches an output is released only with a cell-by-cell proof against
   the builder's stored R3 tables (design meaning 2).
3. B2 stays open for the builder: set the lessons field again without the BL ids, then k check.
