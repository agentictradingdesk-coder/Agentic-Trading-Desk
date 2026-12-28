"""T3 extra test of screens_phone_check (tester2, 2026-12-10): the one-more-try path of a page that does not load.

- lines 359-360: a page whose first navigation fails is tried once more after a pause; when it still fails the run
  stops with exit 3, an ERROR line naming the page and no PASS, and nothing is written.
"""
from test_screens_phone_check import DESK, run_tool, last_line, free_port


def test_extra_page_not_loading_retried_then_error(tmp_path):
    """No server on the port: both tries fail, exit 3, ERROR names the page and 'did not load', no output folder."""
    port = free_port()
    out = tmp_path / "out"
    rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", DESK,
                              "--wait-s", "0.5", "--tabs", "/gone/"], timeout=120)
    assert rc == 3, so + se
    line = last_line(so)
    assert line.startswith(f"ERROR: http://127.0.0.1:{port}/gone/ did not load: "), line
    assert line.endswith(", no PASS"), line
    assert "PASS:" not in so
    assert not (out / "faults.tsv").exists()
