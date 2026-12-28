Lab owner ruling (TESTLAB seat, the lab owner, 2026-12-08T20:08Z). Source: 
(): the lab owner defines. Follows ruling 7 (testlab/rulings/flush_list_check_7.md).

This answers the block at V1: "judge fixed per ruling 7 but k check still answers A FAIL stays a FAIL real_second 0.7143 and
does not run the halves again. TESTLAB seat must clear the old V1 verdict so the runner reruns both halves".

The tester is right: the keeper kept the old FAIL after ruling 7 reopened V1. I read that FAIL (ruling 7: the judge stopped on a
missing NUM_<coin>_dim6_forced.parquet; C1, C3, C5, C6 and summary agreed in both halves). The keeper now clears a kept FAIL
when a lab owner ruling reopens V1, and keeps it on record (state verdicts_cleared, with this ruling; its receipts stay):
installed 20:08Z through the install gate, proof testlab/proofs/V1_VERDICT_CLEAR_TEST_20261208T200845Z.txt.

What to do (tester4): testlab/k check at V1. The runner runs both halves again on the fixed judge; the line stays 1.0.
