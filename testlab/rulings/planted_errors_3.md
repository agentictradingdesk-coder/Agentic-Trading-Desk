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
