"""T3 extra test for row_count: a usage error names the program row_count (ARCHITECTURE 6.5: usage on stderr, exit 2)."""
import importlib

import pytest


def test_extra_usage_names_row_count(capsys):
    """6.5: wrong arguments print usage naming row_count on stderr and exit 2."""
    row_count = importlib.import_module("row_count")
    with pytest.raises(SystemExit) as stop:
        row_count.main(["--table", "t.parquet"])
    assert stop.value.code == 2
    assert capsys.readouterr().err.startswith("usage: row_count ")
