"""T3 extra tests (tester2, 2026-12-10), the three of lab owner ruling 15 (testlab/rulings/screens_phone_check_15.md).

node_1: a --wait-s that is no number, or is below 0, is refused.
node_16: a table with no drawn width is not a TABLE_NO_SLIDE fault.
node_19: a page is measured after its load event, not before.
"""
import threading
import time
from functools import partial
from http.server import ThreadingHTTPServer

import pytest

from test_screens_phone_check import DESK, QuietHandler, read_faults, run_tool, tab, write_site

HELD_S = 4

TABLE = ('<div id="main"><p>filled</p><div style="width:300px"><table style="width:900px;table-layout:fixed;{style}">'
         '<tr><td>one</td><td>two</td></tr></table></div></div>')
LAST_PAGES = {
    "flat": TABLE.format(style="transform:scaleX(0)"),
    "drawn": TABLE.format(style=""),
    "onload": ('<div id="main"><p>filled</p></div>'
               '<script>window.onload=function(){var p=document.createElement("p");p.style.fontSize="6px";'
               'p.textContent="after load";document.getElementById("main").appendChild(p);};</script>'
               '<img src="/held.svg" width="20" height="20">'),
}


class HeldHandler(QuietHandler):
    """Static files, plus /held.svg, an image that answers after HELD_S seconds."""

    def do_GET(self):
        if self.path == "/held.svg":
            time.sleep(HELD_S)
            body = b'<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20"></svg>'
            self.send_response(200)
            self.send_header("Content-Type", "image/svg+xml")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


@pytest.fixture(scope="module")
def last_site(tmp_path_factory):
    root = tmp_path_factory.mktemp("last_site")
    write_site(root, LAST_PAGES)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(HeldHandler, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1]
    srv.shutdown()


def run_pages(port, names, out, wait_s):
    rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", DESK,
                              "--wait-s", wait_s, "--tabs", ",".join(tab(n) for n in names)])
    assert rc in (0, 1), so + se
    return read_faults(out)[1]


@pytest.mark.parametrize("wait_s", ["abc", "-1"])
def test_extra_wait_s_not_a_number_of_seconds_refused(wait_s, tmp_path):
    """--wait-s abc and --wait-s -1: refused, exit 2, nothing written to --out."""
    out = tmp_path / "out"
    rc, so, se, _ = run_tool(["--base", "http://127.0.0.1:9", "--out", str(out), "--sizes", DESK, "--tabs", "/x/",
                              "--wait-s", wait_s], timeout=60)
    assert rc == 2
    assert "--wait-s is a number of seconds" in so + se
    assert not out.exists()


def test_extra_table_with_no_drawn_width_not_flagged(last_site, tmp_path):
    """A 900 px table in a 300 px box is TABLE_NO_SLIDE when drawn, and no fault when scaled to no width."""
    rows = run_pages(last_site, ["flat", "drawn"], tmp_path / "out", "0.3")
    assert [r["tab"] for r in rows if r["fault"] == "TABLE_NO_SLIDE"] == [tab("drawn")]


def test_extra_measured_after_load_event(last_site, tmp_path):
    """An image holds the load event 4 s and onload adds a 6 px text: with --wait-s 0 that text is still measured."""
    rows = run_pages(last_site, ["onload"], tmp_path / "out", "0")
    assert [r["value"] for r in rows if r["fault"] == "TEXT_TOO_SMALL"] == ["6.00 px"]
    assert [r for r in rows if r["fault"] == "EMPTY"] == []
