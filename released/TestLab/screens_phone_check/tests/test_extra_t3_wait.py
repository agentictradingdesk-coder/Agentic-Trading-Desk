"""T3 extra tests (tester2, 2026-12-10, second survivor round).

node_2: a last key with no value is refused as "unknown or empty argument <key>", not as a missing --base or --out.
node_13: a paragraph scaled to half is drawn at half its font size (6.00 px from 12 px).
node_22: #main filled 1.5 s after load is found by the polling wait, not judged EMPTY at once.
node_21: #main filled only after a data request that answers in 25 s (past the 20 s grace, inside the 60 s data wait)
is not EMPTY.
"""
import time
from functools import partial
from http.server import ThreadingHTTPServer
import threading

import pytest

from test_screens_phone_check import DESK, QuietHandler, read_faults, run_tool, tab, write_site

SLOW_S = 25

FILL = ("var m=document.getElementById('main');var p=document.createElement('p');"
        "p.textContent='filled';m.appendChild(p);")
WAIT_PAGES = {
    "scaled": ('<div id="main"><p style="margin:0;font-size:12px;transform:scale(0.5);transform-origin:0 0">half</p>'
               '<p>ok</p></div>'),
    "later": '<div id="main"></div><script>setTimeout(function(){' + FILL + '},1500);</script>',
    "slowdata": ('<div id="main"></div><script>fetch("/slow").then(function(r){return r.text();})'
                 '.then(function(){' + FILL + '});</script>'),
}


class SlowHandler(QuietHandler):
    """Static files, plus /slow that answers after SLOW_S seconds."""

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/slow":
            time.sleep(SLOW_S)
            body = b"done"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


@pytest.fixture(scope="module")
def wait_site(tmp_path_factory):
    root = tmp_path_factory.mktemp("wait_site")
    write_site(root, WAIT_PAGES)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(SlowHandler, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1]
    srv.shutdown()


def rows_for(port, name, out):
    rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", DESK,
                              "--wait-s", "0.3", "--tabs", tab(name)])
    assert rc in (0, 1), se
    return [r for r in read_faults(out)[1] if r["tab"] == tab(name)]


def test_extra_last_key_without_value_refused_by_name(tmp_path):
    """--out X --base (no value after --base): REFUSED names --base as unknown or empty, exit 2."""
    out = tmp_path / "out"
    rc, so, se, _ = run_tool(["--out", str(out), "--base"], timeout=60)
    assert rc == 2
    text = so + "\n" + se
    assert "REFUSED: unknown or empty argument --base" in text
    assert "--base and --out are required" not in text


def test_extra_scaled_text_drawn_at_half_size(wait_site, tmp_path):
    """A 12 px paragraph under transform scale(0.5) is drawn at 6.00 px: one TEXT_TOO_SMALL row."""
    rows = rows_for(wait_site, "scaled", tmp_path / "out")
    small = [r["value"] for r in rows if r["fault"] == "TEXT_TOO_SMALL"]
    assert small == ["6.00 px"]


def test_extra_main_filled_after_load_not_empty(wait_site, tmp_path):
    """#main gets its first element 1.5 s after load (wait_s 0.3): the polling wait finds it, no EMPTY row."""
    rows = rows_for(wait_site, "later", tmp_path / "out")
    assert [r for r in rows if r["fault"] == "EMPTY"] == []


def test_extra_main_filled_after_slow_data_not_empty(wait_site, tmp_path):
    """#main is filled after a data request answering in 25 s: past the 20 s grace, inside the 60 s data wait."""
    rows = rows_for(wait_site, "slowdata", tmp_path / "out")
    assert [r for r in rows if r["fault"] == "EMPTY"] == []
