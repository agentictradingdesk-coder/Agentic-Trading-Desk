"""T3 extra test of tidy_drive_notes_only (tester5, 2026-12-10): the planted fault PurgeView.line__mutmut_7
(back * 1e9 in place of back / 1e9) survived the outside run of 19:03:22Z, because "200000000000.00 GB go back"
holds "0.00 GB go back" as a substring. This test anchors the figure on the ", " before it.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_extra_srcname as N  # noqa: E402
from test_tidy_drive_notes_only import Lab, put  # noqa: E402


@pytest.fixture
def lab():
    lab = Lab()
    yield lab
    lab.done()


@pytest.fixture
def mod(lab, monkeypatch):
    m = N.load(lab)
    monkeypatch.setattr(m, "open_paths", lambda s=None: [])
    return m


def test_extra_survivor_line_back_in_gb_anchored(mod, tmp_path):
    f = tmp_path / "small.bin"
    put(str(f), 200)
    v = mod.PurgeView({"keep_small_mb": 5})
    v.add(0, str(f))
    assert v.back > 0
    line = v.line(1)
    assert "stay under another name, 0.00 GB go back as small files)" in line
    assert "00000" not in line
