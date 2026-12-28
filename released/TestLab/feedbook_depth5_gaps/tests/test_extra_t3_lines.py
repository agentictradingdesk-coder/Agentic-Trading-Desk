"""T3 extra test of feedbook_depth5_gaps: a depth5 folder holding a file that is not an hour file (src/feedbook_v3.py line 103).
The file is passed over, never read or refused; the hour files beside it are still checked and kept by their hour."""
import os

import pyarrow as pa
import pyarrow.parquet as pq

import feedbook_v3
from test_feedbook_depth5_gaps import D, MSG_SCHEMA


def test_extra_depth5_check_skips_names_that_are_not_hour_files(tmp_path):
    """a stray file (not even parquet) and a near-miss name beside one hour file: only the hour file is listed"""
    fd = tmp_path / ('day=%s' % D) / 'depth5'
    fd.mkdir(parents=True)
    hour = os.path.join(str(fd), 'hour=05.parquet')
    pq.write_table(pa.Table.from_pylist([], schema=MSG_SCHEMA), hour)
    (fd / 'notes.txt').write_text('not parquet')
    (fd / 'hour=05.parquet.tmp').write_text('not parquet')
    (fd / 'hour=5.parquet').write_text('not parquet')
    assert feedbook_v3.depth5_check(str(tmp_path), D) == {5: hour}


def test_extra_depth5_check_only_stray_files_gives_empty(tmp_path):
    """a depth5 folder with no hour file at all: {} and no refusal"""
    fd = tmp_path / ('day=%s' % D) / 'depth5'
    fd.mkdir(parents=True)
    (fd / 'README').write_text('x')
    assert feedbook_v3.depth5_check(str(tmp_path), D) == {}
