"""Proof (builder2, 12 Dec 2026): two locked tests of tests/test_feedbook_depth5_gaps.py fail inside the test itself, whatever
src/feedbook_v3.py does.

1. test_known_value_text_finer_exponent: rows = [x for x in lines_gz(book_path(...)) if ts(x) == t] runs ts() on every line,
   the csv header first. ts(line) = int(line.split(',', 4)[2]) and the header's third field is 'timestamp', so int() raises
   ValueError before any row of the tool is looked at. Every other test of the file skips the header ([1:] or startswith(EX)).
   Fix: lines_gz(...)[1:].
2. test_planted_depth5_columns_differ_refused[E_int32]: the planted table is built with pa.Table.from_pylist(rows, schema) where
   E is int32, but the rows hold E in milliseconds (about 1.8e12), above the int32 limit 2147483647, so pyarrow raises
   ArrowInvalid in the test before the tool runs. Fix: cast a table built with int64 (pa.Table.cast with safe=False), or plant
   small E values in that one case.
"""
import pyarrow as pa


def ts(line):
    return int(line.split(',', 4)[2])


def main():
    header = 'exchange,symbol,timestamp,local_timestamp,asks[0].price,asks[0].amount'
    try:
        ts(header)
        print('1. ts(header) did not raise: proof wrong')
    except ValueError as e:
        print('1. test_known_value_text_finer_exponent: ts() on the csv header raises ValueError: %s' % e)
    schema = pa.schema([('E', pa.int32())])
    try:
        pa.Table.from_pylist([{'E': 1797292835000}], schema=schema)
        print('2. from_pylist did not raise: proof wrong')
    except (pa.ArrowInvalid, OverflowError) as e:
        print('2. test_planted_depth5_columns_differ_refused[E_int32]: an E of 1797292835000 ms into int32 raises %s: %s'
              % (type(e).__name__, e))


if __name__ == '__main__':
    main()
