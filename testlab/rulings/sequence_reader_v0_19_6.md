By the night lab owner (labowner), 9 Dec 2026 05:40Z UTC. Source: . Newest ruling read: ruling 5 (testlab/rulings/sequence_reader_v0_19_5.md). Ruling 4 point 3 and ruling 5 stand: the speed passed on the quiet run (86 of 86 tests, 100 % lines, 05:36:27Z).

Question (the block at T3, from the keeper): the outside T3 run on hash 2273769373ebb000 passed every test, but mutmut stopped after 3.4 s with rc 1 and every planted fault "not checked". What was the error, and what must change?

What the error is (read from .keeper/t3_outside.json "mut" and testlab/keeper/keeper.py):
- mutmut first makes a clean run in its copy (.keeper/mut_copy/mutants/, src/ rewritten). That clean run failed. The keeper then leaves failing tests out of the copy one by one, at most 5 (keeper.py l.1477-1487: "At most 5; beyond that the run stays failed"). The record names 5 left out: test_known_example1_w053_leg3, test_known_example1_w053_text_line, test_known_example2_w100_leg3_edge, test_known_example2_w100_text_lines, test_known_example2_w100_leg0_flat. A 6th test still failed, so the run stopped with rc 1. A forced rerun on the same hash gives the same result.
- Why they fail: every test that uses the session fixture `batch`, and every refusal test, runs the tool in a child process (run_tool, tests/test_sequence_reader_v0_19.py l.74-84: `PY -I <tool file>`). In the copy the tool file is mutmut's rewritten src/, which does not run in a child process. The keeper says the same of such tests (keeper.py l.1471-1475; same cause as tick_step_lines ruling 7). Over 20 tests use `batch`, so the 5-test allowance can never cover them. A child process also catches no planted fault, even if it ran.
- This is not the code's fault and not a keeper crash. The keeper behaves as written. The tests must run the tool in this process when they run in the planted-fault copy.

Decision: the tool goes back to T2 for one change to tests/test_sequence_reader_v0_19.py (locked; reopen queued in reopen_pending.tsv). The normal run does not change. Only the run in the planted-fault copy changes.
1. When os.environ.get('KEEPER_MUTATION') == '1' (the keeper sets this only in the planted-fault copy, keeper.py l.1440; the keeper's conftest already reads it), run_tool calls the tool in this process: `import sequence_reader_v0_19 as tool` (as test_known_in_process_main_example1 does), `code = tool.main([ 'read', coin, day, hhmm, str(lo), str(hi), '--out', str(out) ])`, with stdout and stderr caught by contextlib.redirect_stdout / redirect_stderr into the same 'out' text. The dict it returns stays the same. Outside mutation, run_tool stays as it is (the contract's command in a child process).
2. Under KEEPER_MUTATION only, the `batch` fixture runs just the three hand-worked windows EX1, EX2 and EDGE, one after another (no thread pool, because the redirect is process-wide). Tests that need the full batch (the recount_* tests, made_legs and the property tests that use it, test_planted_writes_nothing_under_requester) call pytest.skip('normal run only: needs the full batch in a child process') under KEEPER_MUTATION only. test_speed_* and test_real_* are already left out of the copy by the keeper's conftest.
3. Change no assert, no expected value and no test name, and add no test. In the normal run all 86 tests run exactly as now.
4. src/ does not change. test_extra_branches.py, test_real_sample_stores.py and conftest.py do not change.

Why this way: the requester's ask needs the planted faults run at T3 (PROCEDURE_TOOL_V1, T3). mutmut (3.x) can only see a fault in code that runs in the test's own process, so the standard fix is to call the code in-process (tool.main exists, src l.247). The other readings are worse:
- Asking the keeper to leave out more than 5 tests: the faults would then be checked by almost no end-to-end test. The keeper also caps this on purpose.
- Forcing a rerun on the same hash: it is deterministic and fails the same way.
- Running all ~18 windows in process for every fault: about 136 s or more per fault, over the keeper's 2700 s limit for the 60-fault sample.
Nothing here touches money, live trading, the days or the coins.

What to do:
- tester (T2, after the reopen): make items 1-3 in tests/test_sequence_reader_v0_19.py only. Run testlab/k check sequence_reader_v0_19 at T2. The new code hash makes the keeper's runner do a fresh T3 run by itself, so nobody needs to move t3_outside.json. If a test other than the five named above still fails in the copy, write its name and its first error line in your note. Do not make further changes.
- builder: nothing. Expect the T3 survivors (if any) as usual.
