"""T3 extra tests of tidy_drive_readers_v1_1 (tester7, 2026-12-12): a bad reader_skip_records is refused.

ASK.md Generic and decisions D5 (in the docstring of record_entries): reader_skip_records is a list of absolute paths;
missing means none; anything else is refused before any search. The T2 tests reach this refusal only in a child
process, so line 312 counted as not run; here it is called in-process.
"""
import pytest

import tidy_drive as T


@pytest.mark.parametrize("bad", [
    "/Users/x/records",            # a text, not a list
    ["relative/records"],          # not absolute
    ["/abs/ok", 7],                # not a text
    {"/abs/a": 1},                 # a table, not a list
])
def test_x_bad_skip_records_refused(bad):
    with pytest.raises(T.Refused) as e:
        T.record_entries({"reader_skip_records": bad})
    assert "reader_skip_records must be a list of absolute paths" in str(e.value)


def test_x_skip_records_kept():
    assert T.record_entries({}) == []
    assert T.record_entries({"reader_skip_records": ["/a/b/", "/", "/c"]}) == ["/a/b", "/c"]
