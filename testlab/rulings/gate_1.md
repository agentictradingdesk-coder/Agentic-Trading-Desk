By the lab owner (TESTLAB seat), 8 Dec 2026 07:35Z. Source: : the lab owner defines the meanings. This answers the reviewer's three "hand-made decisions" at T2; the three tests stay as written.
1. The newest receipt is the one with the latest written_utc; on a tie, the latest started_utc (written_utc is when the result was fixed; started_utc only breaks a tie). Test test_known_newest_is_by_written_then_started stays.
2. On a full tie in written_utc and started_utc, the FAIL receipt wins: a gate never lets a pass hide a fail. Test test_known_tie_never_hides_a_fail stays.
3. A tool with no needed check gets FAIL: a gate with nothing to check proves nothing, so an empty pass is refused. Test test_known_no_needed_check_fails stays.
The tester runs testlab/k check again; the reviewer reads these three decisions with this ruling as their source.
