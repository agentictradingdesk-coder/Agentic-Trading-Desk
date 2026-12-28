"""news_watch T3 extra test (tester, 8 Dec 2026): the strength edges of the V1 fixed rules, which killed no planted fault
before (x_judge__mutmut_70 moved the very-large edge from 10 to 11 sources and survived).

Source: decisions.toml "moves_market, direction, strength (V1 fixed rules)": "strength by sources in 60 min: 1-2 small,
3-9 large, 10 or more very large" (ask design meaning 3).
The item is known at the moment itself, so the background cap (known more than 60 min before) does not apply.
Calls the imported module, never runpy.
"""
import news_watch
from test_news_watch import M


def strength_for(k):
    r = dict(item_id="x", tone=0.0, level="P3", known_utc=M)
    return news_watch.judge(r, k, M)[2]


def test_extra_strength_edges():
    """1-2 small, 3-9 large, 10 or more very large, at every edge"""
    got = {k: strength_for(k) for k in (1, 2, 3, 9, 10, 11)}
    assert got == {1: "small", 2: "small", 3: "large", 9: "large", 10: "very large", 11: "very large"}
