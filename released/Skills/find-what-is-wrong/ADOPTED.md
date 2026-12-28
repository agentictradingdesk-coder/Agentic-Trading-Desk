# Adopted
- By whom and when: the owner, 1 Dec 2026, asked in one line: one page and two commands in place of 411 lines. Nothing was installed before the yes.
- What was adopted: this page (SKILL.md, sha256 e9e6076a73e1bfd6), its references, and the commands it names in ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/code:
  autopsy_decisions_v0_2.py (af82f7f51529ca0c), autopsy_check_v0_2.py (a0987eab7ba71796), autopsy_sheets_v0_1.py (b80d13898f800fa1).
- What it replaces: find-what-is-wrong version 21b draft (411 lines, 58,012 characters, sha256 94703883ff75d898), kept in the lab as the
  twin SKILL.md.pre_CLAUDE_20261201T165415Z beside this page.
- The test it was adopted on: ${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/autopsy_skill_tests.
  Round 1 (nine fresh runs, 15:27Z to 15:43Z): every configuration passed, so by its own rule only the commands were adopted; the round could not fail
  (RESULTS.md says why). Round 2 and round 3 (16:30Z to 16:45Z): three made-up models whose outcomes move together like real days, folder names that say
  nothing, fresh Opus agents: 6 of 6 passed the grader and the check (round2/RESULTS.md, round3/RESULTS.md).
- Said to him before he adopted: after round 3 three small fixes were made (the --fill option of the check, the side of the decision as a rule word, the rule
  printed with each nearest miss, and a few sentences of the page); they were checked by program only, not by a new agent round.
- Not covered by the test: step 3, reading the cases on the chart sheets. The test's outcomes are made up, so every test agent skipped it. It was done by hand
  on the side model's core (references/example_3A_core.md).
- Plan and sources: ${HOME_DIR}/volat_lab/ONE_PLACE/plans/PLAN_AUTOPSY_SKILL_REBUILD_PRO_PRACTICE_20261201.md.
