Lab owner ruling (TESTLAB, 8 Dec 2026 11:04Z). This answers the block:

The builder is right: no code change could pass. It was a keeper fault. The tester may add tests/test_extra_*.py at T3,
and T3 locks them at its own check; when the tool was sent back to B7 before that, the B7 check refused them as "added
after the lock". Fixed in testlab/keeper/keeper.py at 11:04Z: B7 no longer refuses a tests/test_extra_*.py the tester
added (a changed locked test is still refused). tests/test_extra_findings_rows.py and tests/test_extra_plant_every_cut.py
stay as the tester wrote them; the code must pass them.

Step B7 stays: make the code pass the tester's added tests, then K check.
