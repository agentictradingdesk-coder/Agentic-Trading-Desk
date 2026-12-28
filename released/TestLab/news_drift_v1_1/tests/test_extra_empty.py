"""T3 extra tests of news_drift_v1_1: the empty-event paths the other tests never reach (lines run check: 670, 790, 854).

A run with no event at all must still write an EVENTS table with every asked column and no row, and an empty TABLE
(an empty table means unknown, AGENTS.md "Always").
"""
import numpy as np

import news_drift_v1_1 as nd


def test_table_cells_no_events_gives_no_rows():
    assert nd.table_cells({}, ['BTC', 'ETH']) == []


def test_events_table_no_events_has_every_column_and_no_row():
    t = nd.events_table({})
    assert t.num_rows == 0
    assert t.schema.names == [k for k, _ in nd.EVENT_COLS]
    assert [str(f.type) for f in t.schema] == [str(ty) for _, ty in nd.EVENT_COLS]


def test_concat_events_all_empty_parts_gives_empty():
    assert nd.concat_events([]) == {}
    assert nd.concat_events([{}, {}]) == {}


def test_concat_events_skips_empty_parts():
    a = {'t_c': np.array([1, 2], dtype=np.int64), 'coin': np.array(['BTC', 'ETH'], dtype=object)}
    b = {'t_c': np.array([3], dtype=np.int64), 'coin': np.array(['SOL'], dtype=object)}
    out = nd.concat_events([{}, a, {}, b])
    assert out['t_c'].tolist() == [1, 2, 3]
    assert out['coin'].tolist() == ['BTC', 'ETH', 'SOL']
    assert len(out) == 2
