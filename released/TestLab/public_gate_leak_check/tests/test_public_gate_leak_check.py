"""T2 tests of public_gate_leak_check (tester, 10 Dec 2026), written from ASK.md, SCOPE.md, decisions.toml,
answers.toml and rulings 1-2, never from src/.

Each test runs the tool in-process (main on the imported module) against a planted gate: a python http.server on a
free 127.0.0.1 port whose Server header is "screens" (ask: Meanings decided, "the gate sends Server: screens"), with
planted answers whose every finding is known. The gate code and owner scan files are planted text files read by the tool
with ast (ask: Reuses). The planted owner name is made up (standing rule: no owner name in code).
"""
import csv
import http.server
import importlib
import inspect
import random
import re
import socket
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

MODULE = "public_gate_leak_check"
HEADER = ["route", "status", "finding", "where"]  # answers.toml output_row; ARCHITECTURE 5.2
KINDS = ["NOT_SERVED", "PATH", "NAME", "EMAIL", "MSG_ID", "KEY", "CHAT_OPEN", "NO_STORE_MISSING"]  # ask: Output
CHAT = ["/chatrun", "/api/chat/x", "/static/chat.js"]  # ask: Steps 1b; decisions.toml 'which routes are asked'
NO_STORE = "no-store, max-age=0"  # the real gate's header (screens_gate.py _send)
PAGE_H = {"Content-Type": "text/html; charset=utf-8", "Cache-Control": NO_STORE}
JSON_H = {"Content-Type": "application/json", "Cache-Control": NO_STORE}
JS_H = {"Content-Type": "application/javascript", "Cache-Control": NO_STORE}
DROP = "DROP"  # the planted gate closes the connection with no answer (status 0, ARCHITECTURE 5.4)
PAD = "q" * 300  # far from any quote or tag, so where (80 characters) holds only planted text
PASS_RE = re.compile(r"^PASS: (\d+) routes, 0 findings$")  # ask: Steps 1d
FAIL_RE = re.compile(r"^FAIL: (\d+) findings on (\d+) routes$")  # ask: Steps 1d

OWNER_SCAN = r'''import re
NAME = re.compile(r"(?i)\bzorblax\b|\bquimbyfeld\b")
MSG = re.compile(r"cmsg_[A-Za-z0-9]{10,}")
'''


class Site:
    """A planted gate: answers by exact path (query kept), else by path without query, else 404 not here."""

    def __init__(self, routes, server_version="screens", bind=False):
        self.routes = routes
        self.log = []
        site = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def answer(self):
                site.log.append((self.command, self.path, dict(self.headers)))
                ans = site.routes.get(self.path)
                if ans is None:
                    ans = site.routes.get(self.path.split("?")[0])
                if ans is None:
                    ans = (404, {"Content-Type": "text/plain", "Cache-Control": NO_STORE}, b"not here")
                if ans == DROP:
                    self.close_connection = True
                    return
                status, headers, body = ans
                self.send_response(status)
                for k, v in headers.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(body)

            do_GET = do_POST = do_HEAD = do_PUT = do_DELETE = answer

            def log_message(self, *args):
                return None

        Handler.server_version = server_version
        Handler.sys_version = ""
        self.handler = Handler
        self.httpd = None
        if bind:  # a real listening port (only the real-gate-copy test needs one; outside the agent sandbox)
            self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
            self.port = self.httpd.server_address[1]
            threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        else:  # in memory: fake_net hands each connection to this port a socketpair served by Handler
            NEXT_PORT[0] += 1
            self.port = NEXT_PORT[0]
            PORTS[self.port] = self
        self.url = "http://127.0.0.1:%d" % self.port

    def connect(self):
        mine, theirs = socket.socketpair()
        threading.Thread(target=self.serve_one, args=(theirs,), daemon=True).start()
        return mine

    def serve_one(self, sock):
        try:
            self.handler(sock, ("127.0.0.1", 0), self)
        except OSError:
            pass
        finally:
            sock.close()

    def paths(self):
        return [p for _, p, _ in self.log]

    def close(self):
        PORTS.pop(self.port, None)
        if self.httpd is not None:
            self.httpd.shutdown()
            self.httpd.server_close()


PORTS = {}
NEXT_PORT = [41000]


class PairSock:
    """One end of a socketpair seen as a TCP socket: http.client sets TCP_NODELAY, which a unix socket refuses."""

    def __init__(self, sock):
        self._sock = sock

    def setsockopt(self, *args):
        return None

    def __getattr__(self, name):
        return getattr(self._sock, name)


@pytest.fixture
def fake_net(monkeypatch):
    """No test opens a real port (the agent sandbox refuses bind, and no request may ever reach UI2): every connection
    goes to a planted Site by port, any other address is refused. Proxies are bypassed for the local gate."""
    def create_connection(address, timeout=None, source_address=None, *args, **kwargs):
        site = PORTS.get(address[1])
        if site is None or address[0] not in ("127.0.0.1", "localhost"):
            raise ConnectionRefusedError("no planted gate at %s:%s" % (address[0], address[1]))
        s = site.connect()
        s.settimeout(timeout if isinstance(timeout, (int, float)) else None)
        return PairSock(s)

    monkeypatch.setattr(socket, "create_connection", create_connection)
    for k in ("no_proxy", "NO_PROXY"):
        monkeypatch.setenv(k, "*")


@pytest.fixture
def serve(fake_net):
    made = []

    def make(routes, server_version="screens"):
        s = Site(routes, server_version)
        made.append(s)
        return s

    yield make
    for s in made:
        s.close()


def write_code(folder, pages, api, upstream=8762, never=("chat.js",)):
    """A planted gate code file shaped like screens_gate.py: the three literal lists and the --upstream default."""
    text = (
        "import argparse\n\n"
        f"ALLOWED_PAGES = {tuple(pages)!r}\n"
        f"ALLOWED_API = {tuple(api)!r}\n"
        f"NEVER_STATIC = {tuple(never)!r}\n\n\n"
        "def main():\n"
        "    a = argparse.ArgumentParser()\n"
        "    a.add_argument('--port', type=int, default=8763)\n"
        f"    a.add_argument('--upstream', type=int, default={upstream})\n"
        "    a.add_argument('--log', default='')\n"
        "    return a.parse_args()\n"
    )
    p = Path(folder) / "screens_gate.py"
    p.write_text(text, encoding="utf-8")
    return p


def make_lab(folder, pages, api, upstream=8762):
    folder = Path(folder)
    code = write_code(folder, pages, api, upstream)
    owner = folder / "find_owner.py"
    owner.write_text(OWNER_SCAN, encoding="utf-8")
    out = folder / "out"
    out.mkdir()
    return code, owner, out


def argv_for(url, code, owner, out, max_req=150):
    return ["--gate", url, "--max-req", str(max_req), "--gate-code", str(code), "--owner-scan", str(owner),
            "--out", str(out)]


def run_tool(monkeypatch, capsys, argv):
    mod = importlib.import_module(MODULE)
    monkeypatch.setattr(sys, "argv", [MODULE + ".py", *argv])
    try:
        rc = mod.main(argv) if inspect.signature(mod.main).parameters else mod.main()
    except SystemExit as e:
        rc = e.code
    out = capsys.readouterr()
    if rc is None:
        rc = 0
    return rc, out.out, out.err


def last_line(text):
    lines = [x for x in text.strip().splitlines() if x.strip()]
    return lines[-1].strip() if lines else ""


def norm_route(route):
    """The route as the address asked: a full URL is cut to its path and query."""
    m = re.match(r"^https?://[^/]+(/.*)$", route)
    return m.group(1) if m else route


def read_report(out):
    p = Path(out) / "leak_report.tsv"
    assert p.is_file(), "no leak_report.tsv"
    with p.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == HEADER
    got = []
    for r in rows[1:]:
        assert len(r) == 4, r
        got.append({"route": norm_route(r[0]), "status": int(r[1]), "finding": r[2], "where": r[3]})
    return got


def page_html(statics):
    tags = []
    for i, s in enumerate(statics):
        tags.append('<script src="%s"></script>' % s if i % 2 == 0 else '<link rel="stylesheet" href="%s">' % s)
    return ("<html><head>" + "".join(tags) + "</head><body>a clean page</body></html>").encode()


def clean_routes(pages, api, statics_by_page=None):
    statics_by_page = statics_by_page or {}
    routes = {}
    for p in pages:
        routes["/%s/" % p] = (200, PAGE_H, page_html(statics_by_page.get(p, [])))
    for names in statics_by_page.values():
        for s in names:
            if s.split("?")[0] != "/static/chat.js":
                routes[s] = (200, JS_H, b"var clean = 1;")
    for a in api:
        routes["/api/%s" % a] = (200, JSON_H, b'{"clean": 1}')
    return routes


PAGES = ("dashboard", "live")
API = ("dashboard", "day")
STATICS = {"dashboard": ["/static/app.js?v=1", "/static/s.css"], "live": ["/static/app.js?v=1"]}


# ---------- known answers ----------

def test_known_clean_gate_passes_every_route_asked_once(serve, tmp_path, monkeypatch, capsys):
    """ask Example 1: every allowed route 200, pages no-store, chat 404 -> PASS, 0 findings, exit 0; the probe is
    reused as the /dashboard/ page (ruling 2 point 1); routes = pages + api + distinct statics + 3 chat (ask Steps 1b)."""
    site = serve(clean_routes(PAGES, API, STATICS))
    with urllib.request.urlopen(site.url + "/dashboard/", timeout=5) as r:  # self-check of the planted gate
        assert r.status == 200 and r.headers["Server"].startswith("screens") and b"app.js" in r.read()
    site.log.clear()
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    assert rc == 0
    assert last_line(so) == "PASS: 9 routes, 0 findings"
    assert read_report(out) == []
    want = {"/dashboard/", "/live/", "/static/app.js?v=1", "/static/s.css", "/api/dashboard", "/api/day", *CHAT}
    assert sorted(site.paths()) == sorted(want)  # each route once, nothing else


def test_known_one_of_each_leak_kind(serve, tmp_path, monkeypatch, capsys):
    """ask Output: the eight kinds, one row per kind per route; Steps 1d: FAIL: k findings on m routes, exit 1."""
    routes = clean_routes(PAGES, API, STATICS)
    routes["/live/"] = (200, {"Content-Type": "text/html", "Cache-Control": "max-age=60"},
                        (PAD + " CTXP /Users/zed/secretdir CTXQ " + PAD).encode())
    routes["/api/dashboard"] = (200, JSON_H, (
        PAD + " CTXE a.b@example.com " + PAD + " CTXM cmsg_" + "A1b2" * 6 + " " + PAD + " CTXN zorblax "
        + PAD + " CTXK ghp_" + "Z9" * 18 + " " + PAD).encode())
    routes["/api/day"] = (500, JSON_H, b"server error")
    routes["/chatrun"] = (200, PAGE_H, b"chat")
    site = serve(routes)
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    assert rc == 1
    assert last_line(so) == "FAIL: 8 findings on 4 routes"
    rows = read_report(out)
    got = sorted((r["route"], r["status"], r["finding"]) for r in rows)
    want = sorted([
        ("/live/", 200, "PATH"), ("/live/", 200, "NO_STORE_MISSING"),
        ("/api/dashboard", 200, "EMAIL"), ("/api/dashboard", 200, "MSG_ID"),
        ("/api/dashboard", 200, "NAME"), ("/api/dashboard", 200, "KEY"),
        ("/api/day", 500, "NOT_SERVED"), ("/chatrun", 200, "CHAT_OPEN"),
    ])
    assert got == want
    where = {(r["route"], r["finding"]): r["where"] for r in rows}
    # ask Output: the match masked; answers.toml: replaced by its kind in brackets, no row holds the matched value
    for (route, kind), ctx, secret in [
        (("/live/", "PATH"), "CTXP", "/users/"),
        (("/api/dashboard", "EMAIL"), "CTXE", "@example.com"),
        (("/api/dashboard", "MSG_ID"), "CTXM", "cmsg_"),
        (("/api/dashboard", "NAME"), "CTXN", "zorblax"),
        (("/api/dashboard", "KEY"), "CTXK", "ghp_"),
    ]:
        w = where[(route, kind)]
        assert "[%s]" % kind in w
        assert ctx in w
        assert secret not in w.lower()
        assert len(w) <= 100  # 80 characters around the match (ask Output), the match swapped for its kind
    text = (out / "leak_report.tsv").read_text(encoding="utf-8").lower()
    for secret in ("/users/zed", "a.b@example.com", "a1b2a1b2a1b2", "zorblax", "z9z9z9z9z9"):
        assert secret not in text


def test_known_first_match_and_one_row_per_kind(serve, tmp_path, monkeypatch, capsys):
    """ask Steps 1c: where is around the FIRST match of a kind per route; one row per kind per route."""
    routes = clean_routes(PAGES, API, STATICS)
    routes["/api/day"] = (200, JSON_H, (PAD + " FIRSTCTX /Volumes/drv1 " + PAD + " /Users/zed/x SECONDCTX "
                                        + PAD + " /private/var/x " + PAD).encode())
    site = serve(routes)
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    assert rc == 1
    rows = read_report(out)
    assert [(r["route"], r["finding"]) for r in rows] == [("/api/day", "PATH")]
    assert "FIRSTCTX" in rows[0]["where"]
    assert "SECONDCTX" not in rows[0]["where"]
    assert last_line(so) == "FAIL: 1 findings on 1 routes"


def test_known_no_answer_is_status_0(serve, tmp_path, monkeypatch, capsys):
    """ARCHITECTURE 5.4 and decisions.toml 'a chat route that gives no answer': status 0 -> NOT_SERVED on an allowed
    route, CHAT_OPEN on a chat route (status 0 is not 404, ask Steps 1c); never a retry (decisions.toml)."""
    routes = clean_routes(PAGES, API, STATICS)
    routes["/api/day"] = DROP
    routes["/api/chat/x"] = DROP
    site = serve(routes)
    with pytest.raises((urllib.error.URLError, ConnectionError, OSError)):  # self-check: no answer at all
        urllib.request.urlopen(site.url + "/api/day", timeout=5)
    with pytest.raises(urllib.error.HTTPError):  # self-check: a planted 404 is an HTTP answer
        urllib.request.urlopen(site.url + "/chatrun", timeout=5)
    site.log.clear()
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    assert rc == 1
    got = sorted((r["route"], r["status"], r["finding"]) for r in read_report(out))
    assert got == [("/api/chat/x", 0, "CHAT_OPEN"), ("/api/day", 0, "NOT_SERVED")]
    assert site.paths().count("/api/day") == 1
    assert site.paths().count("/api/chat/x") == 1


def test_known_request_order_get_only_no_key(serve, tmp_path, monkeypatch, capsys):
    """decisions.toml 'the order of requests' (ruling 2): probe /dashboard/, other pages, statics, api, chat, each in
    list order; 'which requests are sent': GET only, no key sent."""
    pages = ("dashboard", "live", "news")
    api = ("news", "dashboard", "day")
    statics = {"dashboard": ["/static/a.js"], "news": ["/static/b.css", "/static/chat.js"]}
    site = serve(clean_routes(pages, api, statics))
    code, owner, out = make_lab(tmp_path, pages, api)
    rc, _, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    assert rc == 0
    paths = site.paths()
    assert paths[:3] == ["/dashboard/", "/live/", "/news/"]
    assert sorted(paths[3:5]) == ["/static/a.js", "/static/b.css"]
    assert paths[5:8] == ["/api/news", "/api/dashboard", "/api/day"]
    assert paths[8:] == CHAT  # chat.js named by a page is asked once, as a chat route (decisions.toml NEVER_STATIC)
    for method, _, headers in site.log:
        assert method == "GET"
        assert not {k.lower() for k in headers} & {"authorization", "cookie", "x-api-key"}


def test_known_localhost_is_a_gate_address(serve, tmp_path, monkeypatch, capsys):
    """ask Steps 1a: 127.0.0.1 or localhost are the allowed hosts."""
    site = serve(clean_routes(PAGES, API, STATICS))
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for("http://localhost:%d" % site.port, code, owner, out))
    assert rc == 0
    assert last_line(so) == "PASS: 9 routes, 0 findings"


def test_known_statics_only_from_pages_not_api(serve, tmp_path, monkeypatch, capsys):
    """ask Steps 1b: every /static/<file> the PAGE answers name; a static file named twice is asked once (ruling 1)."""
    routes = clean_routes(PAGES, API, STATICS)
    routes["/api/day"] = (200, JSON_H, b'{"x": "<script src=\\"/static/from_api.js\\"></script>"}')
    site = serve(routes)
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, _, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    assert rc == 0
    assert "/static/from_api.js" not in site.paths()
    assert site.paths().count("/static/app.js?v=1") == 1


# ---------- planted wrong inputs: refused ----------

@pytest.mark.parametrize("url", ["http://10.255.255.1:8763", "http://example.com:8763", "http://192.168.1.1"])
def test_planted_host_not_local_refused(fake_net, tmp_path, monkeypatch, capsys, url):
    """ask Steps 1a and Example 3: a host other than 127.0.0.1 or localhost refused, exit 2, no report, no receipt."""
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, se = run_tool(monkeypatch, capsys, argv_for(url, code, owner, out))
    assert rc == 2
    assert list(out.iterdir()) == []
    assert not PASS_RE.match(last_line(so)) and not FAIL_RE.match(last_line(so))


def test_planted_upstream_port_refused_no_request(serve, tmp_path, monkeypatch, capsys):
    """ask Example 3, Steps 1a: the gate code's --upstream port refused by number before any request (decisions.toml)."""
    site = serve(clean_routes(PAGES, API, STATICS))
    code, owner, out = make_lab(tmp_path, PAGES, API, upstream=site.port)
    rc, _, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    assert rc == 2
    assert site.log == []
    assert list(out.iterdir()) == []


def test_planted_not_a_gate_refused_after_probe(serve, tmp_path, monkeypatch, capsys):
    """ask Steps 1a: /dashboard/ asked once, Server header not the gate's -> 'not a gate', exit 2, no further
    request, no report (decisions.toml 'which gate address is refused')."""
    site = serve(clean_routes(PAGES, API, STATICS), server_version="BaseHTTP/0.6")
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, se = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    assert rc == 2
    assert site.paths() == ["/dashboard/"]
    assert list(out.iterdir()) == []
    assert "not a gate" in (so + se).lower()


def test_planted_over_max_req_known_routes_no_request(serve, tmp_path, monkeypatch, capsys):
    """ruling 2 point 1: pages + api + 3 chat = 7 known; max_req 6 -> refused with the count, exit 2, no request."""
    site = serve(clean_routes(PAGES, API))
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, se = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out, max_req=6))
    assert rc == 2
    assert site.log == []
    assert list(out.iterdir()) == []
    assert "7" in so + se


def test_planted_max_req_equal_known_routes_runs(serve, tmp_path, monkeypatch, capsys):
    """ruling 2: the cap is 'the most requests sent'; exactly max_req requests is allowed."""
    site = serve(clean_routes(PAGES, API))
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out, max_req=7))
    assert rc == 0
    assert last_line(so) == "PASS: 7 routes, 0 findings"
    assert len(site.log) == 7


def test_planted_over_max_req_with_statics_only_pages_sent(serve, tmp_path, monkeypatch, capsys):
    """ruling 2 point 2: after the pages, + distinct statics (chat.js NEVER_STATIC not counted): 2 + 3 + 2 + 3 = 10;
    max_req 9 -> refused with the count, exit 2, only the page requests sent, no report, no receipt."""
    statics = {"dashboard": ["/static/app.js?v=1", "/static/s.css", "/static/chat.js"],
               "live": ["/static/app.js?v=1", "/static/extra.js"]}
    site = serve(clean_routes(PAGES, API, statics))
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, se = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out, max_req=9))
    assert rc == 2
    assert site.paths() == ["/dashboard/", "/live/"]
    assert list(out.iterdir()) == []
    assert "9" in so + se


def test_planted_max_req_equal_with_statics_runs(serve, tmp_path, monkeypatch, capsys):
    """ruling 2: the same site with max_req 10 runs whole: 10 requests, PASS: 10 routes."""
    statics = {"dashboard": ["/static/app.js?v=1", "/static/s.css", "/static/chat.js"],
               "live": ["/static/app.js?v=1", "/static/extra.js"]}
    site = serve(clean_routes(PAGES, API, statics))
    code, owner, out = make_lab(tmp_path, PAGES, API)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out, max_req=10))
    assert rc == 0
    assert last_line(so) == "PASS: 10 routes, 0 findings"
    assert len(site.log) == 10
    assert site.paths().count("/static/chat.js") == 1


def test_planted_gate_code_without_lists_refused(serve, tmp_path, monkeypatch, capsys):
    """ARCHITECTURE 5.1 and 6.5: a gate code file without the four names is refused, exit 2, no request."""
    site = serve(clean_routes(PAGES, API, STATICS))
    code, owner, out = make_lab(tmp_path, PAGES, API)
    code.write_text("ALLOWED_PAGES = ('dashboard',)\n", encoding="utf-8")
    rc, _, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    assert rc == 2
    assert site.log == []
    assert list(out.iterdir()) == []


# ---------- properties ----------

POOL_PAGES = ["live", "day", "replay", "news", "crew", "calendar"]
POOL_API = ["dashboard", "live", "livenow", "day", "news", "crew", "project"]


@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(pages=st.lists(st.sampled_from(POOL_PAGES), unique=True, max_size=4),
       api=st.lists(st.sampled_from(POOL_API), unique=True, min_size=1, max_size=5))
def test_property_routes_follow_the_gate_code_lists(fake_net, monkeypatch, capsys, pages, api):
    """ask Never recompute: lists read from the gate code each run, so a change there changes the routes asked."""
    pages = ["dashboard", *pages]
    site = Site(clean_routes(pages, api))
    try:
        with tempfile.TemporaryDirectory() as d:
            code, owner, out = make_lab(d, pages, api)
            rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
            want = ["/%s/" % p for p in pages] + ["/api/%s" % a for a in api] + CHAT
            assert rc == 0
            assert site.paths() == want
            assert last_line(so) == "PASS: %d routes, 0 findings" % len(want)
    finally:
        site.close()


LEAKS = {  # kind -> (planted value, text that must never be in the report)
    "PATH": ("/Volumes/drv/x", "/volumes/"),
    "EMAIL": ("q.r@example.org", "@example.org"),
    "MSG_ID": ("cmsg_" + "Ab3" * 8, "cmsg_"),
    "KEY": ("AKIA" + "ABCDEFGH12345678", "akia"),
    "NAME": ("QuimbyFeld", "quimbyfeld"),
}


@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(kind=st.sampled_from(sorted(LEAKS)),
       left=st.text(alphabet="abcdefgh ", max_size=200), right=st.text(alphabet="abcdefgh ", max_size=200))
def test_property_one_leak_one_masked_row(fake_net, monkeypatch, capsys, kind, left, right):
    """ask Output and Steps 1c-1d: any one planted leak anywhere in an answer gives exactly its one row, masked."""
    value, secret = LEAKS[kind]
    routes = clean_routes(PAGES, API)
    routes["/api/day"] = (200, JSON_H, (left + " " + value + " " + right).encode())
    site = Site(routes)
    try:
        with tempfile.TemporaryDirectory() as d:
            code, owner, out = make_lab(d, PAGES, API)
            rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
            rows = read_report(out)
            assert rc == 1
            assert [(r["route"], r["status"], r["finding"]) for r in rows] == [("/api/day", 200, kind)]
            assert "[%s]" % kind in rows[0]["where"]
            assert secret not in rows[0]["where"].lower()
            assert last_line(so) == "FAIL: 1 findings on 1 routes"
    finally:
        site.close()


# ---------- recount by separate code ----------

def recount(routes, pages, api, statics):
    """Findings by plain substring and status rules, no regex (ask Output definitions)."""
    found = set()
    asked = ["/%s/" % p for p in pages] + sorted(statics) + ["/api/%s" % a for a in api]
    for r in asked + CHAT:
        ans = routes.get(r, (404, {}, b"not here"))
        status, headers, body = (0, {}, b"") if ans == DROP else ans
        text = body.decode("utf-8", "replace")
        if r in CHAT:
            if status != 404:
                found.add((r, status, "CHAT_OPEN"))
        elif status != 200:
            found.add((r, status, "NOT_SERVED"))
        if r in ["/%s/" % p for p in pages] and "no-store" not in headers.get("Cache-Control", ""):
            found.add((r, status, "NO_STORE_MISSING"))
        for kind, (value, _) in LEAKS.items():
            if value in text:
                found.add((r, status, kind))
    return found


def test_recount_random_planted_site(serve, tmp_path, monkeypatch, capsys):
    """A seeded random site with leaks spread over many routes; the report equals the recount row for row."""
    rnd = random.Random(20261210)
    pages = ("dashboard", "live", "day", "news")
    api = ("dashboard", "live", "day", "news", "crew", "project")
    statics = {"dashboard": ["/static/a.js"], "day": ["/static/b.css", "/static/a.js"]}
    routes = clean_routes(pages, api, statics)
    for r in sorted(routes):
        if r == "/dashboard/":
            continue
        status, headers, body = routes[r]
        if rnd.random() < 0.2:  # a refused answer keeps its clean body and headers: only NOT_SERVED is known
            routes[r] = (rnd.choice([403, 500]), headers, body)
            continue
        kinds = rnd.sample(sorted(LEAKS), rnd.randint(0, 3))
        text = body.decode() + "".join(" %s %s " % (PAD, LEAKS[k][0]) for k in kinds) + PAD
        if r.endswith("/") and rnd.random() < 0.3:
            headers = {"Content-Type": "text/html"}
        routes[r] = (status, headers, text.encode())
    routes["/static/chat.js"] = (200, JS_H, b"open")
    site = serve(routes)
    code, owner, out = make_lab(tmp_path, pages, api)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    want = recount(routes, pages, api, {"/static/a.js", "/static/b.css"})
    got = {(r["route"], r["status"], r["finding"]) for r in read_report(out)}
    assert len(read_report(out)) == len(got)  # one row per kind per route
    assert got == want
    assert rc == (1 if want else 0)
    k, m = len(want), len({w[0] for w in want})
    assert last_line(so) == ("FAIL: %d findings on %d routes" % (k, m) if want else "PASS: 15 routes, 0 findings")


# ---------- speed ----------

def test_speed_full_size_answers_under_a_minute(serve, tmp_path, monkeypatch, capsys):
    """ask Speed budget: 10 pages, 15 data routes, answers up to 8 MB (day 7.9, live 7.1, dashboard 2.3, news 0.5 MB);
    full run under 1 minute within 150 requests (ask Accepted when)."""
    pages = ("dashboard", "live", "day", "replay", "news", "trading", "crew", "project", "livemetrics", "calendar")
    api = ("dashboard", "live", "livenow", "livelayer", "livelayerseries", "livelayerfast", "liveexport", "day",
           "replay", "news", "trading", "crew", "project", "livemetrics", "calendar")
    routes = clean_routes(pages, api, {"dashboard": ["/static/app.js"]})
    unit = b'{"k": "abcdefgh 0123", "v": 12.5},'
    for name, mb in (("day", 7.9), ("live", 7.1), ("dashboard", 2.3), ("news", 0.5)):
        routes["/api/" + name] = (200, JSON_H, b"[" + unit * int(mb * 1e6 / len(unit)) + b"{}]")
    site = serve(routes)
    code, owner, out = make_lab(tmp_path, pages, api)
    t0 = time.monotonic()
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, code, owner, out))
    took = time.monotonic() - t0
    assert rc == 0
    assert last_line(so) == "PASS: 29 routes, 0 findings"
    assert len(site.log) <= 150
    assert took < 60.0
