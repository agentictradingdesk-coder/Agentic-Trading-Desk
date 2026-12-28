"""T3 extra tests of part_census: they catch planted faults the T2 tests let through.

The rebuild store name CENSUS_<day>.<tag>.parquet must stay the same across runs and versions (a stored census is read
back by that name), so the tag is pinned to the sha256 of the compact JSON of the marker's (part, sha16) pairs.
"""
import hashlib
import json
import sys

import pytest

import part_census

MARKER_A = [('BAND.BASE.A2', '0123456789abcdef'), ('READ.X', 'fedcba9876543210')]
MARKER_B = [('BAND.BASE.A2', '0123456789abcdef'), ('READ.X', 'fedcba9876543211')]


def test_x_days_tag_differs_per_marker():
    assert part_census.days_tag(MARKER_A) != part_census.days_tag(MARKER_B)


def test_x_days_tag_stable_known_answer():
    want = hashlib.sha256(json.dumps([list(p) for p in MARKER_A], separators=(',', ':')).encode()).hexdigest()[:16]
    assert part_census.days_tag(MARKER_A) == want


def test_x_usage_names_the_tool(monkeypatch, capsys):
    monkeypatch.setattr(sys, 'argv', ['not_the_tool_name'])
    with pytest.raises(SystemExit) as e:
        part_census.main(['--day', '20261120'])
    assert e.value.code == 2
    assert capsys.readouterr().err.startswith('usage: part_census ')


def test_x_summary_first_line(capsys):
    rows = [{'status': 'IN_SPREAD', 'part': 'P'}, {'status': 'NEW_PART', 'part': 'Q'}]
    part_census.print_summary('20261120', rows)
    first = capsys.readouterr().out.splitlines()[0]
    assert first == ('part_census 20261120: SHA_DIFFERS 0, NO_FILE 0, NEW_PART 1, OFF_SPREAD 0, IN_SPREAD 1, '
                     'GONE_PART 0')
