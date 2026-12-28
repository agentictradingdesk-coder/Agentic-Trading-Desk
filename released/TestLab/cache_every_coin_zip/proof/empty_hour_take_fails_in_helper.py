"""Proof (builder2, 9 Dec 2026): test_property_wait_count_is_distinct_coins_so_far draws hour lists with min_size=0, and
the locked helper hour_table([]) calls Table.take([0] * 0) = take([]). pyarrow types the empty Python list as null, and
'array_take' has no kernel for (string, null), so make_lab raises ArrowNotImplementedError before the tool is ever called.
Hypothesis finds hours=[[]] on every run. No code in src/ can change this: the failure is in the test's own setup.
Fix for the tester: take(pa.array([0] * len(symbols), pa.int64())), or min_size=1 for the inner list."""
import pyarrow as pa

t = pa.table({'symbol': pa.array(['AAAUSDT'], pa.string())})
try:
    t.take([0] * 0)
    print('no error: the helper would work (proof does not hold)')
except pa.ArrowNotImplementedError as e:
    print('hour_table([]) fails in the test helper, before the tool runs:', e)
print('with int64 indices it works:', t.take(pa.array([], pa.int64())).num_rows, 'rows')
