"""Tests of the three meanings decided by lab owner ruling 13 (testlab/rulings/screens_phone_check_13.md), tester2 2026-12-10.

1. V2.118 acceptance, reading (b): only TEXT_TOO_SMALL under 9 px and OVERLAP over 30 % may stand on the held tabs and sizes.
   That is the locked test test_real_v2118_accepted_when in test_screens_phone_check.py; its source is now ruling 13 (its
   docstring still names the builder dispute of 15:57Z; the file is locked and ruling 13 reopens nothing).
2. EMPTY timing, reading (b): #main still without an element child after load plus wait_s, then 20 s of polling, or while a
   page's own data request is open, up to 60 s from the start of the wait.
3. Visibility, reading (b): text outside the box of an ancestor that clips (overflow hidden or clip) is not visible, so it is
   neither TEXT_TOO_SMALL nor OVERLAP.
Planted pages are static HTML from a temp folder on a local server; the slow data answer is the exact path /slowapi only
(ruling 12: a prefix match would also catch the page itself).
"""
import threading
import time
from functools import partial
from http.server import ThreadingHTTPServer

from test_screens_phone_check import DESK, PHONE, QuietHandler, number, read_faults, run_tool, serve, write_site

SLOW_S = 25  # over the 20 s grace, under the 60 s data cap (ruling 13, point 2)

PAGES = {
    # clipped: a 6 px line pushed below a 20 px box with overflow hidden, and a 6 px line clipped by overflow clip.
    "clipped": ('<div id="main"><p>seen at 16 px</p>'
                '<div style="width:200px;height:20px;overflow:hidden"><p style="margin:0;height:20px">top</p>'
                '<p style="margin:0;font-size:6px">below the clip</p></div>'
                '<div style="width:200px;height:20px;overflow:clip"><p style="margin:0;height:20px">top</p>'
                '<p style="margin:0;font-size:6px">below the clip too</p></div></div>'),
    # unclipped: the same 6 px line with no clipping ancestor is seen, so it is TEXT_TOO_SMALL.
    "unclipped": ('<div id="main"><p>seen at 16 px</p>'
                  '<div style="width:200px;height:20px"><p style="margin:0;height:20px">top</p>'
                  '<p id="seen6" style="margin:0;font-size:6px">below, not clipped</p></div></div>'),
    # clipped overlap: two overlapping labels drawn below a clipping box are not visible, so no OVERLAP.
    "clipov": ('<div id="main"><div style="width:300px;height:30px;overflow:hidden">'
               '<div style="height:60px"></div><svg width="300" height="100" viewBox="0 0 300 100">'
               '<text x="10" y="50" font-size="20">AAAA</text><text x="12" y="52" font-size="20">AAAA</text></svg>'
               '</div></div>'),
    # late: the page fills #main 4 s after load (inside the 20 s grace).
    "late": ('<div id="main"></div><script>setTimeout(function(){'
             'document.getElementById("main").innerHTML="<p>filled late</p>";},4000);</script>'),
    # slowdata: #main is filled only when /slowapi answers, after SLOW_S s (over the grace, under the 60 s cap).
    "slowdata": ('<div id="main"></div><script>fetch("/slowapi").then(function(r){return r.text();})'
                 '.then(function(t){document.getElementById("main").innerHTML="<p>"+t+"</p>";});</script>'),
    # never: nothing ever fills #main and no request is open: EMPTY.
    "never": '<p>loading</p><div id="main"></div>',
}


class SlowHandler(QuietHandler):
    """Static pages, except the exact path /slowapi, which answers 'done' after SLOW_S seconds."""

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/slowapi":
            time.sleep(SLOW_S)
            body = b"done"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


def tab(name):
    return "/" + name + "/"


def run_pages(tmp_path, names, sizes, wait_s="0.5", slow=False):
    """Serve the named planted pages and run the tool on them; returns (rc, rows, stdout, stderr, seconds)."""
    root = tmp_path / "site"
    write_site(root, {n: PAGES[n] for n in names})
    if slow:
        srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(SlowHandler, directory=str(root)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        port = srv.server_address[1]
    else:
        srv, port = serve(root)
    try:
        out = tmp_path / "out"
        rc, so, se, secs = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", sizes,
                                     "--wait-s", wait_s, "--tabs", ",".join(tab(n) for n in names)])
    finally:
        srv.shutdown()
    _, rows = read_faults(out)
    return rc, rows, so, se, secs


def test_known_clipped_text_not_visible(tmp_path):
    """Ruling 13 point 3: 6 px text outside an overflow hidden or overflow clip box is not seen, so no TEXT_TOO_SMALL;
    the same text with no clipping ancestor is TEXT_TOO_SMALL at 6 px."""
    rc, rows, so, se, _ = run_pages(tmp_path, ["clipped", "unclipped"], f"{PHONE},{DESK}")
    assert [r for r in rows if r["tab"] == tab("clipped")] == [], rows
    seen = [r for r in rows if r["tab"] == tab("unclipped") and r["fault"] == "TEXT_TOO_SMALL"]
    assert {r["size"] for r in seen} == {PHONE, DESK}, rows
    assert all(abs(number(r["value"]) - 6.0) < 0.3 for r in seen), seen
    assert rc == 1, se


def test_planted_clipped_overlap_not_flagged(tmp_path):
    """Ruling 13 point 3: two overlapping labels outside a clipping box are not visible, so no OVERLAP row."""
    rc, rows, so, se, _ = run_pages(tmp_path, ["clipov"], DESK)
    assert [r for r in rows if r["fault"] == "OVERLAP"] == [], rows
    assert rc == 0, se


def test_known_empty_timing(tmp_path):
    """Ruling 13 point 2: a page filled 4 s after load (in the 20 s grace) and a page filled by a data answer after 25 s
    (over the grace, under the 60 s cap) are not EMPTY; a page never filled is EMPTY. Wait 0.5 s."""
    rc, rows, so, se, secs = run_pages(tmp_path, ["late", "slowdata", "never"], DESK, slow=True)
    empty = {r["tab"] for r in rows if r["fault"] == "EMPTY"}
    assert empty == {tab("never")}, rows
    assert rc == 1, se
    assert secs < 120
