"""T2 tests of screens_phone_check (tester2, 2026-12-10), written from answers.toml claims, ASK.md and rulings 1-5.

The tool is a Node 26 script (src/screens_phone_check.mjs); it is run as a child process, as its users run it.
Planted pages are static HTML served from a temp folder by a local http server; each fault is known by construction.
Real runs start UI2 V2.118 and V2.115 (the real_sample editions) on a free local port with `bash ui2.sh run`.
"""
import csv
import os
import re
import signal
import socket
import subprocess
import threading
import time
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st, HealthCheck

HOME = Path(__file__).resolve().parents[1]
TOOL = HOME / "src" / "screens_phone_check.mjs"
NODE = "/opt/homebrew/bin/node"
HEADER = ["tab", "size", "fault", "element", "value"]
KINDS = {"WIDER_THAN_SCREEN", "TEXT_TOO_SMALL", "TABLE_NO_SLIDE", "OVERLAP", "JS_ERROR", "EMPTY"}
V2118 = Path("${HOME_DIR}/volat_release/UI/UI2/UI2_V2_118")
V2115 = Path("${HOME_DIR}/volat_release/UI/UI2/UI2_V2_115")
NINE = ["/project/", "/dashboard/", "/live/", "/day/", "/news/", "/trading/", "/calendar/", "/livemetrics/", "/crew/"]
PHONE = "375x812"
DESK = "1600x1000"
REFUSED_LINE = "REFUSED: checks local servers only (127.0.0.1 or localhost), not {host}"

HEAD = ('<!doctype html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<link rel="icon" href="data:,"><title>planted</title>'
        '<style>body{margin:0;font-family:sans-serif;font-size:16px}</style></head><body>')
TAIL = "</body></html>"

# Each planted page: its body, and the fault kinds known by construction at 375x812 and at 1600x1000.
PAGES = {
    "clean": ('<div id="main"><h1>Clean</h1><p>Plain text at 16 px.</p></div>', set(), set()),
    "wide": ('<div id="main"><div style="width:1000px;height:40px">a box 1000 px wide</div></div>',
             {"WIDER_THAN_SCREEN"}, set()),
    "small": ('<div id="main"><p id="tiny" style="font-size:6px">six px text</p>'
              '<p style="font-size:5px;display:none">hidden</p>'
              '<p style="font-size:5px;visibility:hidden">hidden too</p>'
              '<p style="font-size:5px;opacity:0">clear</p></div>',
              {"TEXT_TOO_SMALL"}, {"TEXT_TOO_SMALL"}),
    "svgsmall": ('<div id="main"><svg id="chart" width="280" height="50" viewBox="0 0 560 100">'
                 '<text x="10" y="50" font-size="9">nine</text></svg></div>',
                 {"TEXT_TOO_SMALL"}, {"TEXT_TOO_SMALL"}),
    "table": ('<div id="main"><div style="width:300px"><table style="width:600px;table-layout:fixed">'
              '<tr><td>one</td><td>two</td><td>three</td></tr></table></div></div>',
              {"TABLE_NO_SLIDE", "WIDER_THAN_SCREEN"}, {"TABLE_NO_SLIDE"}),
    "slide": ('<div id="main"><div style="width:300px;overflow-x:auto"><table style="width:600px;table-layout:fixed">'
              '<tr><td>one</td><td>two</td><td>three</td></tr></table></div></div>',
              set(), set()),
    "overlap": ('<div id="main"><svg width="300" height="100" viewBox="0 0 300 100">'
                '<text x="10" y="50" font-size="20">AAAA</text><text x="12" y="52" font-size="20">AAAA</text>'
                '<text x="220" y="50" font-size="20">B</text></svg></div>',
                {"OVERLAP"}, {"OVERLAP"}),
    "jserror": ('<div id="main"><p>page with errors</p></div>'
                '<script>console.error("planted console");throw new Error("planted boom");</script>',
                {"JS_ERROR"}, {"JS_ERROR"}),
    "empty": ('<p>loading</p><div id="main"></div>', {"EMPTY"}, {"EMPTY"}),
}


def tab(name):
    """The page path of a planted page."""
    return "/" + name + "/"


def write_site(root, pages):
    """Write each page as <root>/<name>/index.html."""
    for name, body in pages.items():
        (root / name).mkdir(parents=True, exist_ok=True)
        (root / name / "index.html").write_text(HEAD + body + TAIL)


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        return None


def serve(root):
    """A local http server on a free port for root; returns (server, port)."""
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def run_tool(args, timeout=300):
    """Run the tool; returns (returncode, stdout, stderr, seconds)."""
    t0 = time.monotonic()
    p = subprocess.run([NODE, str(TOOL)] + args, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr, time.monotonic() - t0


def last_line(text):
    lines = [x for x in text.strip().splitlines() if x.strip()]
    return lines[-1] if lines else ""


def read_faults(out):
    """faults.tsv as (header, rows as dicts)."""
    with open(out / "faults.tsv", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    header = rows[0] if rows else []
    return header, [dict(zip(header, r)) for r in rows[1:]]


def number(value):
    """The first number in a value text."""
    m = re.search(r"-?\d+(\.\d+)?", value)
    assert m, value
    return float(m.group(0))


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    root = tmp_path_factory.mktemp("site")
    write_site(root, {k: v[0] for k, v in PAGES.items()})
    srv, port = serve(root)
    yield port
    srv.shutdown()


@pytest.fixture(scope="module")
def planted_run(site, tmp_path_factory):
    """One run over every planted page at both sizes."""
    out = tmp_path_factory.mktemp("planted") / "out"
    tabs = ",".join(tab(n) for n in PAGES)
    rc, so, se, secs = run_tool(["--base", f"http://127.0.0.1:{site}", "--out", str(out), "--sizes", f"{PHONE},{DESK}",
                                 "--wait-s", "1", "--tabs", tabs])
    return {"rc": rc, "stdout": so, "stderr": se, "secs": secs, "out": out}


def kinds_by(rows):
    got = {}
    for r in rows:
        got.setdefault((r["tab"], r["size"]), set()).add(r["fault"])
    return got


# ---------- known answers ----------

def test_known_planted_fault_kinds_exact(planted_run):
    """Each planted page gives exactly the fault kinds known by construction, per tab and size."""
    assert planted_run["rc"] == 1, planted_run["stderr"]
    header, rows = read_faults(planted_run["out"])
    assert header == HEADER
    got = kinds_by(rows)
    for name, (_, phone, desk) in PAGES.items():
        assert got.get((tab(name), PHONE), set()) == phone, name
        assert got.get((tab(name), DESK), set()) == desk, name
    assert {r["fault"] for r in rows} <= KINDS


def test_known_text_too_small_values(planted_run):
    """6 px HTML text gives 6; a 9 px SVG label drawn at half scale gives 4.5; hidden text gives nothing."""
    _, rows = read_faults(planted_run["out"])
    small = [r for r in rows if r["tab"] == tab("small") and r["fault"] == "TEXT_TOO_SMALL"]
    assert len(small) == 2  # one element per size; display none, visibility hidden and opacity 0 are not visible
    for r in small:
        assert abs(number(r["value"]) - 6.0) < 0.3
        assert "p" in r["element"]
    svg = [r for r in rows if r["tab"] == tab("svgsmall") and r["fault"] == "TEXT_TOO_SMALL"]
    assert len(svg) == 2
    for r in svg:
        assert abs(number(r["value"]) - 4.5) < 0.3
        assert "text" in r["element"]


def test_known_js_errors_values(planted_run):
    """Both the page error and the console error are rows of JS_ERROR with their text."""
    _, rows = read_faults(planted_run["out"])
    for size in (PHONE, DESK):
        vals = " | ".join(r["value"] for r in rows if r["tab"] == tab("jserror") and r["size"] == size
                          and r["fault"] == "JS_ERROR")
        assert "planted boom" in vals
        assert "planted console" in vals


def test_known_overlap_value(planted_run):
    """Two 4-letter labels shifted by 2 px overlap far over 30 percent; one row per size names svg text."""
    _, rows = read_faults(planted_run["out"])
    ov = [r for r in rows if r["fault"] == "OVERLAP"]
    assert {r["tab"] for r in ov} == {tab("overlap")}
    assert {r["size"] for r in ov} == {PHONE, DESK}
    for r in ov:
        assert number(r["value"]) > 30
        assert "text" in r["element"]


def test_known_screenshots_and_fail_line(planted_run):
    """One screenshot per tab and size; last line FAIL: N faults on TABS with N the row count."""
    pngs = list(planted_run["out"].glob("*.png"))
    assert len(pngs) == len(PAGES) * 2
    assert {p.stem.rsplit("_", 1)[-1] for p in pngs} == {PHONE, DESK}
    _, rows = read_faults(planted_run["out"])
    line = last_line(planted_run["stdout"])
    assert line.startswith(f"FAIL: {len(rows)} faults on"), line
    assert "/wide/" in line or "wide" in line


def test_known_clean_page_passes(site, tmp_path):
    """A clean page at both sizes: header only, PASS line, exit 0."""
    out = tmp_path / "out"
    rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{site}", "--out", str(out), "--sizes", f"{PHONE},{DESK}",
                              "--wait-s", "0.5", "--tabs", "/clean/,/slide/"])
    assert rc == 0, se
    header, rows = read_faults(out)
    assert header == HEADER and rows == []
    assert last_line(so) == "PASS: 2 tabs x 2 sizes, 0 faults"
    assert len(list(out.glob("*.png"))) == 4


def test_known_localhost_is_local(site, tmp_path):
    """localhost is a local host: the run goes on."""
    out = tmp_path / "out"
    rc, so, se, _ = run_tool(["--base", f"http://localhost:{site}", "--out", str(out), "--sizes", DESK,
                              "--wait-s", "0.5", "--tabs", "/clean/"])
    assert rc == 0, se
    assert last_line(so) == "PASS: 1 tabs x 1 sizes, 0 faults"


# ---------- planted wrong inputs ----------

@pytest.mark.parametrize("base,host", [("http://kurokolab.com", "kurokolab.com"),
                                       ("https://kurokolab.com/live/", "kurokolab.com"),
                                       ("http://10.0.0.1:8799", "10.0.0.1")])
def test_planted_public_base_refused(base, host, tmp_path):
    """Example 3 and ruling 2: one REFUSED line, exit 2, nothing written to --out."""
    out = tmp_path / "out"
    rc, so, se, secs = run_tool(["--base", base, "--out", str(out)], timeout=60)
    assert rc == 2
    lines = [x for x in (so + "\n" + se).splitlines() if x.strip()]
    assert REFUSED_LINE.format(host=host) in lines
    assert (not out.exists()) or list(out.iterdir()) == []
    assert secs < 10  # refused before any browser start


def test_planted_out_with_files_refused(site, tmp_path):
    """An --out folder that already holds files is refused and left as it was."""
    out = tmp_path / "out"
    out.mkdir()
    (out / "keep.txt").write_text("mine")
    rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{site}", "--out", str(out), "--tabs", "/clean/",
                              "--sizes", DESK, "--wait-s", "0.5"], timeout=60)
    assert rc not in (0, 1)
    assert sorted(p.name for p in out.iterdir()) == ["keep.txt"]
    assert (out / "keep.txt").read_text() == "mine"
    assert not last_line(so).startswith("PASS")


# ---------- property ----------

@settings(max_examples=4, deadline=None, suppress_health_check=list(HealthCheck))
@given(st.lists(st.integers(min_value=5, max_value=14), min_size=1, max_size=6))
def test_property_text_under_nine_px_flagged(tmp_path_factory, sizes):
    """For any set of HTML font sizes, TEXT_TOO_SMALL rows are exactly the elements under 9 px, with their size."""
    root = tmp_path_factory.mktemp("prop")
    body = '<div id="main">' + "".join(f'<p id="p{i}" style="font-size:{s}px">text {i}</p>' for i, s in enumerate(sizes))
    write_site(root, {"prop": body + "</div>"})
    srv, port = serve(root)
    try:
        out = root / "out"
        rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", DESK,
                                  "--wait-s", "0.3", "--tabs", "/prop/"])
    finally:
        srv.shutdown()
    want = sorted(float(s) for s in sizes if s < 9)
    _, rows = read_faults(out)
    got = sorted(number(r["value"]) for r in rows if r["fault"] == "TEXT_TOO_SMALL")
    assert got == pytest.approx(want, abs=0.3)
    assert {r["fault"] for r in rows} <= {"TEXT_TOO_SMALL"}
    assert rc == (1 if want else 0)


@settings(max_examples=4, deadline=None, suppress_health_check=list(HealthCheck))
@given(st.integers(min_value=200, max_value=700))
def test_property_wider_than_screen_line(tmp_path_factory, width):
    """A box W px wide on a 375 px screen is WIDER_THAN_SCREEN exactly when W > 376."""
    root = tmp_path_factory.mktemp("propw")
    write_site(root, {"w": f'<div id="main"><div style="width:{width}px;height:20px">box</div></div>'})
    srv, port = serve(root)
    try:
        out = root / "out"
        rc, so, se, _ = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", PHONE,
                                  "--wait-s", "0.3", "--tabs", "/w/"])
    finally:
        srv.shutdown()
    _, rows = read_faults(out)
    assert ("WIDER_THAN_SCREEN" in {r["fault"] for r in rows}) == (width > 376)


# ---------- recount by separate code ----------

def recount_expected():
    """Expected faults per (tab, size) recounted from the page geometry, not from the table above."""
    want = {}
    for size, w in ((PHONE, 375), (DESK, 1600)):
        widest = {"wide": 1000, "table": 600, "slide": 300, "overlap": 300, "svgsmall": 280}
        for name in PAGES:
            kinds = set()
            if widest.get(name, 0) > w + 1:
                kinds.add("WIDER_THAN_SCREEN")
            if name == "small" and 6 < 9:
                kinds.add("TEXT_TOO_SMALL")
            if name == "svgsmall" and 9 * 280 / 560 < 9:
                kinds.add("TEXT_TOO_SMALL")
            if name == "table" and 600 > 300 + 1:
                kinds.add("TABLE_NO_SLIDE")
            if name == "overlap":
                inter = (4 * 12 - 2) / (4 * 12)  # same labels, shifted 2 px of about 48 px: far over 30 percent
                if inter > 0.30:
                    kinds.add("OVERLAP")
            if name == "jserror":
                kinds.add("JS_ERROR")
            if name == "empty":
                kinds.add("EMPTY")
            want[(tab(name), size)] = kinds
    return want


def test_recount_faults_from_geometry(planted_run):
    """faults.tsv, read with csv, matches the recount from page geometry; FAIL N matches the row count."""
    _, rows = read_faults(planted_run["out"])
    got = kinds_by(rows)
    for key, kinds in recount_expected().items():
        assert got.get(key, set()) == kinds, key
    n = int(re.match(r"FAIL: (\d+) faults", last_line(planted_run["stdout"])).group(1))
    with open(planted_run["out"] / "faults.tsv") as f:
        assert n == sum(1 for _ in f) - 1


# ---------- speed ----------

def test_speed_planted_run(planted_run):
    """Nine planted tabs at two sizes, wait 1 s: well under the 2 minute target."""
    assert planted_run["rc"] in (0, 1)
    assert planted_run["secs"] < 60


# ---------- real runs: UI2 V2.118 and V2.115 ----------

def start_ui2(edition):
    """Start an edition's server on a free local port; returns (process, port)."""
    port = free_port()
    p = subprocess.Popen(["bash", str(edition / "ui2.sh"), "run", str(edition / "settings" / "ui2_settings.json"), str(port)],
                         cwd=str(edition), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    t_end = time.monotonic() + 90
    while time.monotonic() < t_end:
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/dashboard/", timeout=2)
            return p, port
        except OSError:
            if p.poll() is not None:
                break
            time.sleep(1)
    stop_ui2(p)
    pytest.fail(f"UI2 {edition.name} did not start on {port}")


def stop_ui2(p):
    try:
        os.killpg(p.pid, signal.SIGTERM)
        p.wait(timeout=20)
    except (ProcessLookupError, subprocess.TimeoutExpired):
        os.killpg(p.pid, signal.SIGKILL)


@pytest.fixture(scope="module")
def real_v2118(tmp_path_factory):
    """V2.118: the nine default tabs at the two default sizes, default wait, timed."""
    p, port = start_ui2(V2118)
    try:
        out = tmp_path_factory.mktemp("v2118") / "out"
        rc, so, se, secs = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out)])
    finally:
        stop_ui2(p)
    return {"rc": rc, "stdout": so, "stderr": se, "secs": secs, "out": out}


@pytest.fixture(scope="module")
def real_v2115(tmp_path_factory):
    p, port = start_ui2(V2115)
    try:
        out = tmp_path_factory.mktemp("v2115") / "out"
        rc, so, se, secs = run_tool(["--base", f"http://127.0.0.1:{port}", "--out", str(out), "--sizes", PHONE,
                                     "--tabs", "/live/"])
    finally:
        stop_ui2(p)
    return {"rc": rc, "stdout": so, "stderr": se, "secs": secs, "out": out}


def test_real_v2118_example1_dashboard_phone(real_v2118):
    """Example 1: V2.118 /dashboard/ at 375x812 has no WIDER_THAN_SCREEN and no TABLE_NO_SLIDE."""
    assert real_v2118["rc"] in (0, 1), real_v2118["stderr"]
    header, rows = read_faults(real_v2118["out"])
    assert header == HEADER
    kinds = {r["fault"] for r in rows if r["tab"] == "/dashboard/" and r["size"] == PHONE}
    assert "WIDER_THAN_SCREEN" not in kinds
    assert "TABLE_NO_SLIDE" not in kinds


def test_real_v2118_accepted_when(real_v2118):
    """Accepted when: no fault at 1600x1000 on all nine tabs; none at 375x812 on Dashboard, Live, Day, Trading, Live Metrics.
    Ruling testlab/rulings/screens_phone_check_13.md: V2.118 draws SVG labels under 9 px by the ask's own definition (the
    Dashboard sky, viewBox 1200 at width 100 percent; the Crew hat cards), so on those tabs and sizes only TEXT_TOO_SMALL rows
    under 9 px and OVERLAP rows over 30 percent may stand, each as the ask defines it.
    Ruling testlab/rulings/screens_phone_check_14.md: JS_ERROR rows on /day/ whose text holds 'U2C is not defined' (an
    intermittent fault of V2.118 itself) may also stand; no other fault kind."""
    _, rows = read_faults(real_v2118["out"])
    clean_phone = {"/dashboard/", "/live/", "/day/", "/trading/", "/livemetrics/"}
    held = [r for r in rows if r["size"] == DESK or (r["size"] == PHONE and r["tab"] in clean_phone)]
    u2c = [r for r in held if r["fault"] == "JS_ERROR" and r["tab"] == "/day/" and "U2C is not defined" in r["value"]]
    assert [r for r in held if r["fault"] not in ("TEXT_TOO_SMALL", "OVERLAP") and r not in u2c] == []
    assert all(number(r["value"]) < 9.0 for r in held if r["fault"] == "TEXT_TOO_SMALL")
    assert all(number(r["value"]) > 30.0 for r in held if r["fault"] == "OVERLAP")
    assert len(list(real_v2118["out"].glob("*.png"))) == len(NINE) * 2
    line = last_line(real_v2118["stdout"])
    if rows:
        assert real_v2118["rc"] == 1 and line.startswith(f"FAIL: {len(rows)} faults on")
    else:
        assert real_v2118["rc"] == 0 and line == "PASS: 9 tabs x 2 sizes, 0 faults"


def test_real_v2115_example2_live_small_labels(real_v2115):
    """Example 2, rulings 2 and 3: V2.115 /live/ at 375x812 has a TEXT_TOO_SMALL row on an SVG chart label, 4.5 to 6.0 px."""
    assert real_v2115["rc"] == 1, real_v2115["stderr"]
    _, rows = read_faults(real_v2115["out"])
    small = [r for r in rows if r["tab"] == "/live/" and r["size"] == PHONE and r["fault"] == "TEXT_TOO_SMALL"
             and "text" in r["element"] and 4.5 <= number(r["value"]) <= 6.0]
    assert small, rows[:20]


def test_speed_real_full_run(real_v2118):
    """Nine tabs and two sizes with the default 8 s wait: under 2 minutes."""
    assert real_v2118["rc"] in (0, 1)
    assert real_v2118["secs"] < 120
