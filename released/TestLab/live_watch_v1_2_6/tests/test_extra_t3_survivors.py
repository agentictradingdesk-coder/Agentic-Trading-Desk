"""live_watch_v1_2_6 T3 extra (tester2): the planted fault lw_fast_v4.x_live__mutmut_67 (an empty FAST item stops the
loop). V1_2_5's settings: FAST is a ';' list and an empty item is skipped, so every item after it is still judged.
"""
import calendar
import io
from contextlib import redirect_stderr, redirect_stdout

from test_extra_t3_direct import M

D0 = calendar.timegm((2026, 12, 10, 0, 0, 0))
NOW = D0 + 3600 + 30


def test_t3_live_empty_fast_item_before_items_is_skipped(tmp_path, monkeypatch):
    """FAST=';  ;x|...;;y|...': the leading and middle empty items are skipped, x and y are both judged and written."""
    monkeypatch.setattr(M.time, "time", lambda: float(NOW))
    out = tmp_path / "out"
    rx, ry = tmp_path / "rx", tmp_path / "ry"
    env = tmp_path / "live.env"
    env.write_text("OUT=%s\nFAST=;  ;x|%s|c1|30|120;;y|%s||30|120\n" % (out, rx, ry))
    so, se = io.StringIO(), io.StringIO()
    with redirect_stdout(so), redirect_stderr(se):
        rc = M.main([str(env)])
    want = ["RED   fast x: no export file this hour or the last %s" % rx,
            "RED   fast y: no export file this hour or the last %s" % ry]
    assert (rc, se.getvalue()) == (0, "")
    assert so.getvalue().splitlines() == want
    stamp = "2026-12-10T01:00:30Z"
    assert (out / "FAST_20261210.tsv").read_text().splitlines() == ["%s\t%s" % (stamp, w) for w in want]
