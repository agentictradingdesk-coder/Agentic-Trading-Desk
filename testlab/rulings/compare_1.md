# Ruling compare_1 (keeper, 2026-12-07)

compare was blocked at T3 after 3 rounds: the mutation run (level 5) could not finish in 900 s.

What was measured: the whole suite (42 tests) took 64-182 s per run depending on machine load, and most of it sat in
the locked property tests (test_property_row_order_does_not_matter, test_property_table_against_itself_passes,
test_recount_random_pairs_match_dict_recount, test_property_swap_mirrors). mutmut runs the suite once per mutant,
so the run could never fit. The time was in the locked tests, not in compare's code.

Ruling (a technical fix, the keeper's own file):
1. The keeper's tests/conftest.py now caps every property test at 3 examples ONLY under the mutation run
   (KEEPER_MUTATION=1, set by the keeper around mutmut). Normal runs (T3 levels 2-4, the gate) keep each test's own count.
   Measured on compare: 42 passed in 17 s under mutation, 64 s normal. No test file changes; the locks stay.
2. The conftest lock is renewed to the keeper's new file.
3. compare stays at B7 with the builder (round set to 2); the builder fixes the real survivor below, then T3 follows.
4. The real survivor compare.x_draft_table__mutmut_13 (input_fp written into tool_fp) is a fault in the code:
   the tester covers it with a tests/test_extra_ test and, when that test fails, sends it back to the builder.
   The other survivors are judged by the tester as usual (caught, or named with a reason).

Addendum (17:2xZ): the same conftest went into every tool's tests/ (cutoff, doc_check, lesson_drill, line_census,
passline_ledger, receipt, row_count, speed_check), locks renewed. doc_check's T3 send-back (mutmut over 900 s) has
the same cause and the same fix; its builder still fixes the real survivor doc_check.x_check_commands__mutmut_6.
