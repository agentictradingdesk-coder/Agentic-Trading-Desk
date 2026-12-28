"""REAL GATE tests of public_gate_leak_check (tester, T2, 10 Dec 2026), from ASK.md and answers.toml, never src/.

The tool's real inputs are the live gate http://127.0.0.1:8763 and two code files read as text:
  ${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/screens/screens_gate.py (ALLOWED_PAGES, ALLOWED_API, NEVER_STATIC,
  the --upstream default) and ${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/find_owner.py (NAME, MSG)
(ask: Data it reads, Reuses; answers.toml real_days = no, so there is no day edge to cover).
The owner's name is never written here: the NAME word planted below is taken from the real pattern at run time.
"""
import ast
import csv
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

from test_public_gate_leak_check import (  # noqa: F401 - serve is the fixture
    CHAT, FAIL_RE, JSON_H, KINDS, PASS_RE, Site, argv_for, clean_routes, fake_net, last_line, read_report, run_tool,
    serve,
)

GATE_CODE = Path("${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/screens/screens_gate.py")
OWNER_SCAN = Path("${DATA_DRIVE}/LAB_DATA/SEATS/SCRIBE/github/find_owner.py")
LIVE_GATE = "http://127.0.0.1:8763"  # ask Example 1
TOOL_HOME = Path(__file__).resolve().parents[1]


def real_lists():
    """The real gate code's literal lists and --upstream default, read here by separate code (ast walk)."""
    tree = ast.parse(GATE_CODE.read_text(encoding="utf-8"))
    names = {}
    upstream = None
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in ("ALLOWED_PAGES", "ALLOWED_API", "NEVER_STATIC"):
                names[node.targets[0].id] = ast.literal_eval(node.value)
        if isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            if node.args[0].value == "--upstream":
                upstream = next(k.value.value for k in node.keywords if k.arg == "default")
    return names["ALLOWED_PAGES"], names["ALLOWED_API"], names["NEVER_STATIC"], upstream


def real_pattern(var):
    tree = ast.parse(OWNER_SCAN.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == var:
            return node.value.args[0].value
    raise AssertionError("no %s in find_owner.py" % var)


def real_out(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    return out


def test_real_gate_code_routes_pass(serve, tmp_path, monkeypatch, capsys):
    """ask Never recompute and Steps 1b: with the real gate code, every ALLOWED_PAGES page, every ALLOWED_API route,
    the static file the pages name and the 3 chat routes are asked once: 10 + 15 + 1 + 3 = 29, within 150."""
    pages, api, never, _ = real_lists()
    assert "chat.js" in never
    site = serve(clean_routes(pages, api, {p: ["/static/app.js"] for p in pages}))
    out = real_out(tmp_path)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, GATE_CODE, OWNER_SCAN, out))
    want = ["/%s/" % p for p in pages] + ["/static/app.js"] + ["/api/%s" % a for a in api] + CHAT
    assert rc == 0
    assert last_line(so) == "PASS: %d routes, 0 findings" % len(want)
    assert site.paths() == want
    assert len(want) <= 150


def test_real_owner_scan_name_and_msg(serve, tmp_path, monkeypatch, capsys):
    """ask Output NAME: 'matched with the same list as SCRIBE/github/find_owner.py', in any case; MSG_ID cmsg_ and 20
    or more letters and digits. The planted word is the first word of the real NAME pattern, upper-cased."""
    pages, api, _, _ = real_lists()
    name_pat = real_pattern("NAME")
    word = re.search(r"\\b([A-Za-z]+)\\b", name_pat).group(1)
    assert re.search(name_pat, word.upper())
    routes = clean_routes(pages, api)
    routes["/api/news"] = (200, JSON_H, ("q" * 300 + " " + word.upper() + " " + "q" * 300 + " cmsg_"
                                         + "Zx9" * 9 + " " + "q" * 300).encode())
    site = serve(routes)
    out = real_out(tmp_path)
    rc, so, _ = run_tool(monkeypatch, capsys, argv_for(site.url, GATE_CODE, OWNER_SCAN, out))
    rows = read_report(out)
    assert rc == 1
    assert sorted((r["route"], r["finding"]) for r in rows) == [("/api/news", "MSG_ID"), ("/api/news", "NAME")]
    for r in rows:
        assert not re.search(name_pat, r["where"])
        assert "Zx9Zx9" not in r["where"]
    assert last_line(so) == "FAIL: 2 findings on 1 routes"


def test_real_refuses_the_upstream_port(fake_net, tmp_path, monkeypatch, capsys):
    """ask Example 3: the gate code's --upstream port (UI2, 8762 in the real file) is refused by number, exit 2, no
    report, no receipt. The port is read from the real file, so no request can reach UI2 from this test's own code."""
    _, _, _, upstream = real_lists()
    out = real_out(tmp_path)
    rc, so, _ = run_tool(monkeypatch, capsys,
                         argv_for("http://127.0.0.1:%d" % upstream, GATE_CODE, OWNER_SCAN, out))
    assert rc == 2
    assert list(out.iterdir()) == []
    assert not PASS_RE.match(last_line(so)) and not FAIL_RE.match(last_line(so))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_real_example2_gate_copy_clean_off(tmp_path, monkeypatch, capsys):
    """ask Example 2 and Accepted when: a copy of the real gate with clean() switched off, in front of an upstream whose
    data answers carry /Users/... read_from paths -> FAIL with a PATH row on every data route (every path leak listed)."""
    pages, api, _, _ = real_lists()
    text = GATE_CODE.read_text(encoding="utf-8")
    line = "body = self.clean(raw, ctype, kind)"
    assert text.count(line) == 1
    copy = tmp_path / "screens_gate.py"
    copy.write_text(text.replace(line, "body = raw"), encoding="utf-8")
    routes = clean_routes(pages, api, {p: ["/static/app.js"] for p in pages})
    for a in api:
        routes["/api/" + a] = (200, JSON_H, ('{"note": "' + "q" * 200 + " read_from /Users/someone/dev/x_%s.parquet "
                                             % a + "q" * 200 + '"}').encode())
    upstream = Site(routes, server_version="BaseHTTP/0.6", bind=True)  # real ports: run by the keeper outside
    port = free_port()
    gate = subprocess.Popen([sys.executable, "-B", str(copy), "--port", str(port), "--upstream", str(upstream.port)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 20
        while True:
            try:
                socket.create_connection(("127.0.0.1", port), timeout=1).close()
                break
            except OSError:
                assert time.monotonic() < deadline, "the gate copy did not start"
                time.sleep(0.2)
        out = real_out(tmp_path)
        rc, so, _ = run_tool(monkeypatch, capsys, argv_for("http://127.0.0.1:%d" % port, copy, OWNER_SCAN, out))
        rows = read_report(out)
        assert rc == 1
        assert sorted((r["route"], r["status"], r["finding"]) for r in rows) == sorted(
            ("/api/%s" % a, 200, "PATH") for a in api)
        assert last_line(so) == "FAIL: %d findings on %d routes" % (len(api), len(api))
        for r in rows:
            assert "/users/someone" not in r["where"].lower()
        assert len(upstream.log) <= 150
    finally:
        gate.terminate()
        gate.wait(timeout=10)
        upstream.close()


def test_real_live_gate_cli(tmp_path):
    """ask Example 1 and Accepted when: the command of answers.toml on the live gate ends PASS or FAIL (exit 0 or 1),
    under 1 minute, within 150 routes; no report cell holds a NAME or MSG match of the real find_owner.py patterns."""
    src = TOOL_HOME / "src" / "public_gate_leak_check.py"
    assert src.is_file(), "no src/public_gate_leak_check.py"
    out = real_out(tmp_path)
    t0 = time.monotonic()
    p = subprocess.run([sys.executable, "-B", str(src), "--gate", LIVE_GATE, "--max-req", "150",
                        "--gate-code", str(GATE_CODE), "--owner-scan", str(OWNER_SCAN), "--out", str(out)],
                       capture_output=True, text=True, timeout=300)
    took = time.monotonic() - t0
    assert p.returncode in (0, 1), p.stderr[-2000:]
    line = last_line(p.stdout)
    assert PASS_RE.match(line) or FAIL_RE.match(line), line
    if PASS_RE.match(line):
        assert int(PASS_RE.match(line).group(1)) <= 150
        assert p.returncode == 0
    else:
        assert p.returncode == 1
    assert took < 60.0
    name_pat, msg_pat = real_pattern("NAME"), real_pattern("MSG")
    with (out / "leak_report.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    assert rows[0] == ["route", "status", "finding", "where"]
    for r in rows[1:]:
        assert r[2] in KINDS
        assert not re.search(name_pat, r[3]) and not re.search(msg_pat, r[3])
