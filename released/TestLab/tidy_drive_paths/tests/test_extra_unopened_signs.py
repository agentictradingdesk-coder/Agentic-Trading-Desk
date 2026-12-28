"""T3 extra tests (tester, 2026-12-13): a bracket or a quote that ends but was never opened in the text. Before this file
these lines ran only when a real file or a random input happened to hold such a text."""
import pytest
from helpers_tdp import T, need


@pytest.mark.parametrize(("text", "want"), [
    ("a)", -1),                                                         # never opened
    ("a]", -1),
    ("(a))", -1),                                                       # one opened, two closed
    ("[a)", -1),                                                        # another kind of bracket opens nothing
    ("f(a)", 1),
    ("f(a(b))", 1),
    ("${a}", 1),
])
def test_extra_where_a_bracket_was_opened(text, want):
    need()
    assert T.opener(text, len(text)) == want


@pytest.mark.parametrize(("text", "want"), [
    ("a' ", (-1, [])),                                                  # a quote with no partner: no arguments at all
    ("f(a', b", (-1, [])),
    ("f('a', b", (1, ["'a'", " b"])),
])
def test_extra_arguments_with_an_open_quote(text, want):
    need()
    assert T.split_back(text) == want


@pytest.mark.parametrize("text", ["a)", "a]", "a) ", "a'"])
def test_extra_a_value_that_was_never_opened_is_none(text):
    need()
    assert T.operand(text) is None
    assert T.expression(text) == T.MISSING
    assert T.joined_before(text + " + ", "/look") is None               # nothing is joined to the string


def test_extra_an_argument_after_an_open_quote_joins_nothing():
    need()
    assert T.joined_before("join(a', ", "look") is None
