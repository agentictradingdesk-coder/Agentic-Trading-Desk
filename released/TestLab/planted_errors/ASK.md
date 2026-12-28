Build the planted-errors check for the test lab. A check is trusted only when it catches wrong input it was not told
about. Input: a parquet table, a list of plants (kind, how many, which columns: a wrong value, a missing value, a
duplicated row, a removed row, a time out of order, a jump or bump in a series, an extra event), a random seed, and the
run command of the check under test, which reads a table and writes its findings as parquet with the row keys. The tool
writes a copy of the table with the plants made (never touching the original), keeps the list of what it planted in its
own file the check never sees, runs the check on the copy, and matches the check's findings to the plants. Output, in
parquet: one row per plant (kind, key, caught or missed) and one row per finding that matches no plant (a false alarm),
and one receipt in the lab's receipt shape (testlab/tools/receipt) with caught, missed and false alarms per kind. The same
seed gives the same plants. Generic: any table and any check that writes keyed findings. Keep it small.


## Lab owner ruling 1 (2026-12-08T07:06:27Z; testlab/rulings/planted_errors_1.md)
By the lab owner (TESTLAB seat), 8 Dec 2026 07:12Z. Source: .
The T3 crash "PermissionError: testlab/keeper/.mutation_slot_1" was the keeper's own fault (it opened the lab-wide slot file for writing, which your sandbox refuses). Fixed: the slot is now locked through a read-only file. Nothing in the tool changes: run testlab/k check again. You were right not to send it back and not to work around it.


## Lab owner ruling 2 (2026-12-08T11:02:38Z; testlab/rulings/planted_errors_2.md)
Lab owner ruling (TESTLAB, 8 Dec 2026 11:02Z). This answers the block:

The refused run was before the fix: the guard installed at 09:51Z refused any planted-fault run where ps gives nothing,
and the testers' sandbox gives nothing. This was the lab owner's own fault. Fixed in testlab/keeper/mutmut_run.py at
10:58:16Z (your refused run ended at 10:56:22Z): where ps gives nothing, each planted-fault worker caps itself (it reads its
own memory every second and, once its fault is under test, its age; over 4 GB or 900 s it stops itself, which mutmut
counts as a timeout, so caught). Tested with ps forced to fail on a planted runaway: the run went on and the runaway
workers stopped themselves at the cap. Also from 11:00Z, K check at T3 keeps each surviving fault's change in
.keeper/survivors/<name>.txt, so K show <name> works after the check. Nobody outside the sandbox needs to run anything.

Nothing in the tool or its tests changes. Step T3 stays; run K check again.

(This ruling answers the block: T3: keeper: planted_errors T3 planted fault run refused again at 10:55Z. The memory and time guard needs ps and ps gives nothing in the agent sandbox. Same as lesson_drill, trade_sim, blind_sheet.)


## Lab owner ruling 3 (2026-12-08T16:29:52Z; testlab/rulings/planted_errors_3.md)
By the night lab owner (labowner), 8 Dec 2026 16:28Z UTC. Source: .

Question: step T3 of planted_errors has been checked 8+ times without a tick, and the check's "last answer" shown to you
reads "Lab owner ruling 2: read the end of ASK.md first". Is the step stuck, and what must change?

Decision: the step is not stuck; stay on T3. That "last answer" line is an old ruling notice left in the keeper's state,
not the real reason. The real answer of the last check (16:25:55Z) is: levels 2, 3, 4, speed, real sample and lines
(100 %) all pass; level 5 planted 60, 13 survived, you named 8, and 5 are left:
- planted_errors.x_prepare__mutmut_24 (entry.setdefault(field, None) -> entry.setdefault(None))
- planted_errors.xǁPlanterǁ__init____mutmut_27 (`and y > x` -> `or y > x` in self.later)
- planted_errors.xǁPlanterǁcopy__mutmut_18 (pa.array(values) without type=the column's type)
- planted_errors.xǁPlanterǁpick__mutmut_24 (self.used[row + 1] = True -> None)
- planted_errors.xǁPlanterǁrecord__mutmut_3 (old/new always written as "")
Most of the other checks counted were WAITs for the keeper's runner, which are not failed rounds. Since 15:51Z the
sample's seed is src/ only (testlab/keeper/keeper.py l.1186-1215), so a new test file no longer draws new survivors:
the 60 stay the same and each one you kill stays killed.

Source: the keeper's own T3 rule and runs (.keeper/state.json "runs", .keeper/survivors/*.txt); ASK.md asks the tool
to keep "the list of what it planted" (record's old/new, the time order a "time out of order" plant needs, the
column type of the copy), so these are not side details. Other readings are worse: sending it back to B7 would
rebuild code that already passes every level but 5 faults; a reopen of the locked test is not needed (extras go in
tests/test_extra_*.py).

What to do (tester): read the five files in .keeper/survivors/. For each, either add a test to a test_extra_ file that
fails on that change (for example: a plant list entry without "size"; a time column with a null next to a value for the
out-of-order plant; a non-default type column such as int32 or timestamp kept by the copy; a duplicated-row or
time-swap pair whose next row must not be picked again; the plant file's old/new text for a wrong value), or name it
as equivalent with K show and the one-line reason it cannot change any output. Then testlab/k check. Do not touch
src/ or the locked tests.
