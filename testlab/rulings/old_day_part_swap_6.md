By the night lab owner (labowner), 8 Dec 2026 17:26Z UTC. Source: .

Question (keeper, V1, 17:25:03Z): V1 needs a card command that writes a verdict parquet with a column ok. This tool only
swaps parts in the live lab_days, as a build job and never by hand. Running it on both halves would change the live store.
Should V1 be a refusal-only run or a scratch-copy run?

Decision: V1 applies, and it is a scratch-copy run on one real day per half. It has one SWAPPED call and one refusal call
per half. The live lab_days and the live built folder are never written. The tool stays as it is. The method is the same
as in rulings change_points_4, rule_sweep_2 and what_matters_3: the tester writes a judge, judge = 'tests', and every ok
must be true.
1. V1 applies. answers.toml says real_days = 'yes', and Y1 passed at 17:03:05Z (receipts row 43).
2. A scratch copy, never the live store. The contract already says how real days are touched: answers.toml real_days,
   last sentence: "Real tests must never write into the live lab_days: they copy a real day folder into a scratch lab_days
   root, or run the refusal calls of examples 1(b), 2 and 3, which change nothing". The ask also says the tool is "never
   run by hand" (Not its job; design meaning 7). The keeper's V1 run is such a hand run, so it must not touch the live store.
3. The days, one per stamped half (halves = '20251201 to 20251231 // 20260101 to 20260307'). Each is the first day of its
   half. Each has a COMPARE_ALL.txt line and a test-root folder (read 17:25Z):
   - first:  20251201. Compare line 1: "changed 0 filled 68390 emptied 0 X1.POSX.S13 ZEC 0->1440 X1.POSX.S14 ZEC 0->1440".
   - second: 20260101. Compare line 25: "changed 0 filled 67200 emptied 0 X1.POSX.S13 ZEC 0->1370 X1.POSX.S14 ZEC 0->1430".
   Both live days hold X1.POSX, PCT and BAND.X1.POSX. Each test root's A/lab/day=<D> holds X1.POSX only.
4. The set-up is fixed here, before the run. It is the one T3 already passed in
   tests/test_real_old_day_part_swap.py, test_real_swap_20251201_and_recount_zec (l.173-202) and
   test_real_example1c_posx_alone_names_its_readers (l.114-121):
   - The scratch lab_days root: day=<D> holds one symlink for each entry of the live day folder, with the .lock_ files
     left out (scratch_lab, l.56-69). The scratch built folder is empty.
   - The scratch new_root <scratch>/test_root/day_<D>/A/lab/day=<D>/ holds X1.POSX, copied from the real test root's
     day_<D>, and PCT and BAND.X1.POSX, copied from the live day (l.179-183).
   - The SWAPPED call is --day D --part X1.POSX --part PCT --part BAND.X1.POSX, with that new_root, the real COMPARE_ALL.txt
     and the scratch --lab-days and --built.
   - The refusal call is --day D --part X1.POSX alone, on a fresh scratch lab_days built the same way.

What to do (tester):
- Write one judge file in the tool home: judge/recount_real.py <first|second> <out.parquet>. It must not import src/.
  - Work in testlab/tools/old_day_part_swap/scratch/v1_<half>/ and delete that folder before you exit (pass or fail).
  - Before anything else, record the name, the symlink target or 'dir', and the sha256 of index.json for every entry of
    the live ${HOME_DIR}/volat_store/lab_days/day=<D>. Do the same for BUILT_<D>.ok in the live built folder, if it is
    there.
  - Run the card's command twice, as above: the SWAPPED call, then the refusal call. Use subprocess with
    testlab/.venv/bin/python -B src/old_day_part_swap.py and every path given as an argument.
  - Recount with separate code, the way l.161-170 and l.186-201 do:
    - the SWAPPED call: exit 0, three rows SWAPPED, other_parts_same = other_parts_total > 0, and index_json yes;
    - each swapped scratch part equals the new_root part file for file (sha256), and is not a symlink;
    - the aside path resolves to the live part;
    - the non-NaN ZEC cells of X1.POSX.S13 and S14 equal the compare's new numbers in the swapped part and its old
      numbers in the aside.
    - the refusal call: exit 2, one REFUSED row, its reason naming 'dependents not in the call', PCT and BAND.X1.POSX,
      and the scratch day listing unchanged.
  - Then record the live day folder and the marker again. They must equal the records taken before the runs.
  - Write the output parquet (the path the keeper adds last) with one row per check. Its columns are half, day, check,
    want, got and ok. ok is true only when got equals want. One check is 'live lab_days unchanged'.
- Watch out: the keeper runs the judge with its own python (keeper.py l.771: sys.executable -B, cwd = the tool home). The
  judge must therefore do every pyarrow read, lz4 decompress and parquet write in a subprocess of testlab/.venv/bin/python,
  and must not import pyarrow itself.
- Set these in answers.toml (they must start with python3 judge/, keeper.py l.766):
  real_first = 'python3 judge/recount_real.py first'
  real_second = 'python3 judge/recount_real.py second'
  Then run testlab/k check once. A FAIL stays a FAIL: no day or setting above is changed after a result.
- The builder changes nothing: no ok column, no B5 change. No locked test changes, so nothing goes in the reopen queue.

Source: answers.toml (real_days with its last sentence, halves, judge = 'tests', measure, real_sample, command), ASK.md
"Not its job" and design meaning 7, decisions.toml (dependents and the compare gate), the T3 real tests named above, and the
earlier rulings change_points_4, rule_sweep_2 and what_matters_3 (a V1 judge written by the tester, judge = 'tests').
Why not the other readings:
- A refusal-only V1 would never show, on a real day, that the tool can swap. A swap is the job, and repair item 2 accepts
  on SWAPPED receipts and a ZEC recount (ASK.md Accepted when).
- A run on the live store would be the hand run the ask forbids. It would also change 2 of Baker's 55 repair days before
  Baker's own build jobs and compare step.
- Ticking V1 with no verdict would ship a tool that writes the lab's store with no real-day check on record.
