Ruling on the T2 block of 2026-12-08T17:01:36Z (lab owner, TESTLAB seat).

The block: "T2 rerun after ruling 4 says no test changes, but src from B7 is still there so the 31 locked tests pass and the no code
check cannot pass." It is a fault of the keeper, not of the tester or the builder (labowner note ops/labowner/20261208T165953Z_for_testlab.md).

Fixed in the keeper (testlab/keeper/keeper.py check_T2, proof testlab/proofs/T2STAND_TEST_*): in the same round, with the code there
and no locked test changed, the locks stand and T2 passes; a changed locked test is still refused. Tester: change nothing, run k check
at T2 again. The R15b scan of src line 62 (a part's index.json) is also fixed in the keeper (proof testlab/proofs/R15B_DOOR_TEST_*):
at B7 that item no longer stands in the way. Ruling 4 holds as written.
