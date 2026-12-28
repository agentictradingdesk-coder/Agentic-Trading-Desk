Build the gate for the test lab. No tool may run on real days until its lab checks have passed with a saved receipt. The
gate reads receipts only (the receipt tool's files, testlab/tools/receipt), never a tool's code, outputs or logs. Input: a
tool name and its version fingerprint, and the list of checks that tool needs (a parquet table: tool, check, required).
For each needed check the gate finds the newest receipt for that tool version and check, and says pass only when every
needed check has a receipt that passed, whose pass line was written before its run (from the receipt's own fields), for
the same version fingerprint as the tool today. Output, in parquet: one row per needed check (receipt found or not,
passed or not, why), and one row with the verdict; exit 0 on pass, 1 on fail. It writes its own receipt in the same shape.
Generic: any tool, any list of checks. Keep it small.


## Lab owner ruling 1 (2026-12-08T06:57:47Z; testlab/rulings/gate_1.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:35Z. Source: : the lab owner defines the meanings. This answers the reviewer's three "hand-made decisions" at T2; the three tests stay as written.
1. The newest receipt is the one with the latest written_utc; on a tie, the latest started_utc (written_utc is when the result was fixed; started_utc only breaks a tie). Test test_known_newest_is_by_written_then_started stays.
2. On a full tie in written_utc and started_utc, the FAIL receipt wins: a gate never lets a pass hide a fail. Test test_known_tie_never_hides_a_fail stays.
3. A tool with no needed check gets FAIL: a gate with nothing to check proves nothing, so an empty pass is refused. Test test_known_no_needed_check_fails stays.
The tester runs testlab/k check again; the reviewer reads these three decisions with this ruling as their source.
