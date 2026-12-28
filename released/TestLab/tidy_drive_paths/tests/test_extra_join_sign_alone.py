"""T3 extra test (tester, 2026-12-13): a join sign with no value before it (the last line no test ran)."""
import pytest
from helpers_tdp import T, need


@pytest.mark.parametrize(("left", "want"), [
    ("+ ", None),                                                       # nothing before the sign: nothing is joined
    ("'/p' / + ", None),                                                # a sign before the sign is no value
    ("+ 'lab' + ", "lab/look"),                                         # what was joined before the stop is kept
    ("B + ", "\0B\0/look"),
])
def test_extra_a_join_sign_with_no_value_before_it(left, want):
    need()
    assert T.joined_before(left, "/look") == want
