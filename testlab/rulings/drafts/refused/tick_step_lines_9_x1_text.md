X1 block (08 Dec 2026 18:19Z, TESTLAB, lab .

This block was the door's fault, not the tool's. The fresh agent used the tool as the card says: "mark" added the step lines to the tick log copy and "stamp" wrote the stamped stderr lines (out/tick_20261208.log, out/err_stamped.txt in the trial folder). The door counted only parquet files, and this tool writes text by its ask (R3/R15b: the tick log stays text). The night lab owner found it (ops/labowner/20261208T181642Z_for_testlab.md).

Fixed in testlab/keeper/door.py: when a card names no parquet output, a non-empty file in out/ that is not a copy of an input counts as made. Proof testlab/proofs/X1_TEXT_OUT_*.txt (the real trial folder passes now).

Nothing changes in the tool. No member has work from this ruling: the door runs X1 again by itself.
