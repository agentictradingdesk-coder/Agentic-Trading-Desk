"""Proof for the dispute on tests/test_change_points.py::test_known_empty_values_left_out_of_series.

The test plants a step at row 610 and empties 11 rows before it (row 0 and rows 100-109), then expects the change
point at row 610 with mean_before 0.0 and mean_after 6.0, using binseg with n_bkps=1 and min_size=2.
Once the 11 empty rows are left out (which the same test demands), the step sits at series index 599.
ruptures' Binseg (and Pelt) default jump is 5: breakpoints are only looked for at multiples of 5, so ruptures
gives index 600, which is row 611, and mean_before is no longer 0. The contract passes only --model and --min-size to
ruptures (no jump), and the tests' own recount (recount() in the same file, used by test_recount_*,
test_property_rows_match_ruptures_* and test_real_*) calls ruptures with the default jump. So no code can give row 610
here and still match the recount tests. The other planted steps in the file (600, 900, 400, 5*k) are all on the
jump grid, which is why they pass.
"""
import numpy as np
import ruptures as rpt

vals = [0.0] * 610 + [6.0] * 830
for i in [0, *range(100, 110)]:
    vals[i] = np.nan
v = np.array(vals, dtype=np.float64)
rows = np.arange(v.size)
keep = ~np.isnan(v)
v, rows = v[keep], rows[keep]
print("planted step after dropping the empty rows sits at series index", int(np.argmax(v > 3.0)))
bk = rpt.Binseg(model="l2", min_size=2).fit(v.reshape(-1, 1)).predict(n_bkps=1)
b = bk[0]
print("ruptures Binseg default jump=5 gives index", b, "= original row", int(rows[b]), "(test wants 610)")
print("mean_before", float(np.mean(v[:b])), "mean_after", float(np.mean(v[b:])), "(test wants 0.0 and 6.0)")
bk1 = rpt.Binseg(model="l2", min_size=2, jump=1).fit(v.reshape(-1, 1)).predict(n_bkps=1)
print("only with jump=1, which the contract does not pass and the recount tests do not use:", int(rows[bk1[0]]))
