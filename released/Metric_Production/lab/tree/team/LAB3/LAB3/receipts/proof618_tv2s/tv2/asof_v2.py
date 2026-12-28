"""OWNER: TREE (card TABLES-V2; EDGE1 05:33:32Z MUST, the owner 07:33 and 07:36 Berlin). asof_v2: the core of the table maker v2.
C1's rule, read from its code (nowread_v3 c5f10e73, Series.done and Series.at, lines 493 to 521): a series' rows are kept in the
order (as_of, known_at, value text, reason text); at a minute end u the answer is the LAST row of that order among the rows with
as_of <= u AND known_at <= u. A row whose known_at is not an integer is never kept (C1 drops it: ValueError).
Done for every series and every u at once: rank the rows in C1's order; sort by t = max(as_of, known_at); running max of the rank per
series; one backward as-of join of the grid onto t; the rank back to its row. Tests: tests/test_asof_v2.py (A1 to A8, written first)."""
import polars as pl

KEYS = ['name', 'coin']


def asof_grid(rows, grid_us, v='v', why='why'):
    """rows: a frame with name, coin, as_of_us, known_at_us, and the value and reason texts (columns v, why; C1's tie order).
    grid_us: the minute ends (int us). -> name, coin, u_us, row (the answering row's index in rows, or null), sorted by series, u."""
    r = (rows.select(KEYS + ['as_of_us', 'known_at_us', v, why]).with_row_index('row')
         .filter(pl.col('known_at_us').is_not_null() & pl.col('as_of_us').is_not_null())
         .sort(KEYS + ['as_of_us', 'known_at_us', v, why, 'row'])
         .with_columns(pl.int_range(pl.len()).over(KEYS).alias('rank')))
    back = r.select(KEYS + ['rank', 'row'])
    run = (r.with_columns(pl.max_horizontal('as_of_us', 'known_at_us').alias('t'))
           .sort(KEYS + ['t', 'rank'])
           .with_columns(pl.col('rank').cum_max().over(KEYS).alias('best'))
           .select(KEYS + ['t', 'best'])
           .sort('t'))
    keys = rows.select(KEYS).unique()
    g = pl.DataFrame({'u_us': sorted(int(u) for u in grid_us)}, schema={'u_us': pl.Int64})
    left = keys.join(g, how='cross').sort('u_us')
    out = left.join_asof(run, left_on='u_us', right_on='t', by=KEYS, strategy='backward', check_sortedness=False)
    out = out.join(back, left_on=KEYS + ['best'], right_on=KEYS + ['rank'], how='left')
    return out.select(KEYS + ['u_us', pl.col('row').cast(pl.Int64)]).sort(KEYS + ['u_us'])
