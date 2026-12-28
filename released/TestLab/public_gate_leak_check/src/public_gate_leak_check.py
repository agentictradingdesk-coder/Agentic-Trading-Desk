"""public_gate_leak_check: ask the public read-only gate on this Mac for every allowed route and scan the answers for leaks.

Reads the allowed lists from the gate's code and the owner patterns from the owner scan, both as text with ast (never
imported or run). GET only, one request at a time, 30 s each, no retries, never more than --max-req requests.
Writes OUT/leak_report.tsv (route, status, finding, where); last line PASS or FAIL; exit 0 PASS, 1 FAIL, 2 refused,
3 the report cannot be written.
"""
import argparse
import ast
import csv
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

KINDS = ("NOT_SERVED", "PATH", "NAME", "EMAIL", "MSG_ID", "KEY", "CHAT_OPEN", "NO_STORE_MISSING")  # ask: Output order
SCANNED = ("PATH", "NAME", "EMAIL", "MSG_ID", "KEY")
CHAT = ("/chatrun", "/api/chat/x", "/static/chat.js")  # ask: Steps 1b
GATE_SERVER = "screens"  # ask: Meanings decided, the gate sends Server: screens
PROBE = "dashboard"  # ask: Steps 1a, the page asked for the header check
HOSTS = ("127.0.0.1", "localhost")
TIMEOUT_S = 30
SIDE = 40  # 80 characters around the match: 40 before, 40 after
MSG_MIN = 20  # ask: MSG_ID, cmsg_ followed by 20 or more letters and digits
LIST_NAMES = ("ALLOWED_PAGES", "ALLOWED_API", "NEVER_STATIC")
HEADER = ["route", "status", "finding", "where"]

PATH_RE = re.compile(r"(?:/(?:Users|Volumes|private)/|~/)[^\s\"'<>,;()\\]*")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
KEY_RE = re.compile(r"\bsk-[A-Za-z0-9_-]*|\bghp_[A-Za-z0-9]*|\bAKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
                    r"|PRIVATE KEY-----")
STATIC_RE = re.compile(r"(?:src|href)\s*=\s*[\"'](/static/[^\"'\s>]+)[\"']")


class Refused(Exception):
    """A run that must not go on: exit 2, no report."""


# ---------- L2 readers ----------

def read_gate_lists(path):
    """ALLOWED_PAGES, ALLOWED_API, NEVER_STATIC (literal values) and the --upstream default from the gate code."""
    try:
        tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError) as e:
        raise Refused("gate code %s cannot be read: %s" % (path, type(e).__name__)) from e
    lists = {}
    upstream = None
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in LIST_NAMES:
                try:
                    lists[name] = tuple(str(x) for x in ast.literal_eval(node.value))
                except (ValueError, TypeError) as e:
                    raise Refused("gate code %s: %s is not a literal list" % (path, name)) from e
        if isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            if node.args[0].value == "--upstream":
                for k in node.keywords:
                    if k.arg == "default" and isinstance(k.value, ast.Constant) and isinstance(k.value.value, int):
                        upstream = k.value.value
    missing = [n for n in LIST_NAMES if n not in lists] + ([] if upstream is not None else ["--upstream default"])
    if missing:
        raise Refused("gate code %s lacks %s" % (path, ", ".join(missing)))
    return lists["ALLOWED_PAGES"], lists["ALLOWED_API"], lists["NEVER_STATIC"], upstream


def read_owner_patterns(path):
    """The NAME and MSG patterns from the owner scan's re.compile(...) string arguments."""
    try:
        tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError) as e:
        raise Refused("owner scan %s cannot be read: %s" % (path, type(e).__name__)) from e
    found = {}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id in ("NAME", "MSG") and isinstance(node.value, ast.Call)
                and node.value.args and isinstance(node.value.args[0], ast.Constant)
                and isinstance(node.value.args[0].value, str)):
            found[node.targets[0].id] = node.value.args[0].value
    if "NAME" not in found or "MSG" not in found:
        raise Refused("owner scan %s lacks the NAME or MSG pattern" % path)
    try:
        return re.compile(found["NAME"]), re.compile(found["MSG"])
    except re.error as e:
        raise Refused("owner scan %s: a pattern does not compile" % path) from e


OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def fetch(base, route):
    """One GET, 30 s, no retry: (status, headers dict with lower-case keys, body bytes); no answer is status 0."""
    req = urllib.request.Request(base + route, method="GET")
    try:
        with OPENER.open(req, timeout=TIMEOUT_S) as r:
            return int(r.status), {k.lower(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:
        heads = {k.lower(): v for k, v in e.headers.items()} if e.headers is not None else {}
        try:
            body = e.read()
        except OSError:
            body = b""
        return int(e.code), heads, body
    except (urllib.error.URLError, OSError, ValueError):
        return 0, {}, b""


# ---------- L3 compute ----------

def gate_refusal(gate, upstream):
    """The base address of the gate, or Refused: a host not on this Mac, or the gate code's upstream port."""
    u = urllib.parse.urlsplit(gate)
    if u.scheme != "http" or u.hostname not in HOSTS:
        raise Refused("%s is not a gate on this Mac (host must be 127.0.0.1 or localhost, http)" % gate)
    try:
        port = u.port or 80
    except ValueError as e:
        raise Refused("%s has no valid port" % gate) from e
    if port == upstream:
        raise Refused("port %d is the gate code's upstream (UI2), not a gate" % port)
    return "http://%s:%d" % (u.hostname, port)


def is_gate(headers):
    server = headers.get("server", "").strip()
    return re.split(r"[/\s]", server, maxsplit=1)[0] == GATE_SERVER if server else False


def static_files(bodies, never):
    """Distinct /static/ files the page answers name (src or href, query kept), first seen first; NEVER_STATIC left out."""
    seen = []
    for body in bodies:
        for m in STATIC_RE.finditer(body):
            ref = m.group(1)
            name = ref.split("?")[0].split("#")[0].rsplit("/", 1)[-1]
            if name in never or ref in seen:
                continue
            seen.append(ref)
    return seen


def mask_where(text, start, end, kind, patterns):
    """80 characters around the match, the match replaced by its kind in brackets; any other match in them masked too."""
    before = text[max(0, start - SIDE):start]
    after = text[end:end + SIDE]
    parts = []
    for piece in (before, after):
        for k, rx in patterns:
            piece = rx.sub("[%s]" % k, piece)
        parts.append(re.sub(r"[\t\r\n]", " ", piece))
    return parts[0] + "[%s]" % kind + parts[1]


def first_msg(msg_re, text):
    for m in msg_re.finditer(text):
        run = re.match(r"cmsg_([A-Za-z0-9]*)", m.group())
        if run is not None and len(run.group(1)) >= MSG_MIN:
            return m
    return None


def scan_answer(text, patterns, msg_re):
    """For each scanned kind, the first match (start, end) in the body."""
    hits = {}
    for kind, rx in patterns:
        m = first_msg(msg_re, text) if kind == "MSG_ID" else rx.search(text)
        if m is not None:
            hits[kind] = (m.start(), m.end())
    return hits


def findings(route, status, headers, body, role, patterns, msg_re):
    """Rows (route, status, finding, where) for one answer; role is page, static, api or chat."""
    rows = []
    if role == "chat":
        if status != 404:
            rows.append((route, status, "CHAT_OPEN", ""))
    elif status != 200:
        rows.append((route, status, "NOT_SERVED", ""))
    if role == "page" and "no-store" not in headers.get("cache-control", "").lower():
        rows.append((route, status, "NO_STORE_MISSING", ""))
    text = body.decode("utf-8", "replace")
    hits = scan_answer(text, patterns, msg_re)
    for kind in SCANNED:
        if kind in hits:
            s, e = hits[kind]
            rows.append((route, status, kind, mask_where(text, s, e, kind, patterns)))
    order = {k: i for i, k in enumerate(KINDS)}
    return sorted(rows, key=lambda r: order[r[2]])


# ---------- L4 writer ----------

def write_report(out, rows):
    p = Path(out) / "leak_report.tsv"
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(HEADER)
        for r in rows:
            w.writerow(r)


# ---------- L5 entry ----------

def parse_args(argv):
    a = argparse.ArgumentParser(description="public gate leak check")
    a.add_argument("--gate", required=True)
    a.add_argument("--max-req", type=int, default=150)
    a.add_argument("--gate-code", required=True)
    a.add_argument("--owner-scan", required=True)
    a.add_argument("--out", required=True)
    return a.parse_args(argv)


def run(o):
    if o.max_req < 1:
        raise Refused("--max-req must be above 0")
    out = Path(o.out)
    if not out.is_dir():
        raise Refused("--out %s is not a folder" % out)
    if (out / "leak_report.tsv").exists():
        raise Refused("%s already holds leak_report.tsv" % out)
    pages, api, never, upstream = read_gate_lists(o.gate_code)
    name_re, msg_re = read_owner_patterns(o.owner_scan)
    base = gate_refusal(o.gate, upstream)
    patterns = [("PATH", PATH_RE), ("NAME", name_re), ("EMAIL", EMAIL_RE), ("MSG_ID", msg_re), ("KEY", KEY_RE)]
    page_routes = ["/%s/" % p for p in pages]
    probe = "/%s/" % PROBE
    extra_probe = 0 if probe in page_routes else 1
    known = extra_probe + len(page_routes) + len(api) + len(CHAT)
    if known > o.max_req:
        raise Refused("%d routes, over max_req %d; 0 requests sent" % (known, o.max_req))
    status, headers, body = fetch(base, probe)
    if not is_gate(headers):
        raise Refused("not a gate: %s%s answers with Server %r" % (base, probe, headers.get("server", "")))
    answers = []
    if not extra_probe:
        answers.append((probe, status, headers, body, "page"))
    for r in page_routes:
        if r != probe:
            s, h, b = fetch(base, r)
            answers.append((r, s, h, b, "page"))
    statics = static_files([a[3].decode("utf-8", "replace") for a in answers], never)
    total = known + len(statics)
    if total > o.max_req:
        raise Refused("%d routes with %d static files, over max_req %d; %d requests sent"
                      % (total, len(statics), o.max_req, extra_probe + len(page_routes)))
    for r in statics:
        s, h, b = fetch(base, r)
        answers.append((r, s, h, b, "static"))
    for name in api:
        r = "/api/%s" % name
        s, h, b = fetch(base, r)
        answers.append((r, s, h, b, "api"))
    for r in CHAT:
        s, h, b = fetch(base, r)
        answers.append((r, s, h, b, "chat"))
    rows = []
    for route, s, h, b, role in answers:
        rows.extend(findings(route, s, h, b, role, patterns, msg_re))
    return rows, len(answers)


def main(argv=None):
    o = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        rows, n_routes = run(o)
    except Refused as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        print("REFUSED")
        return 2
    try:
        write_report(o.out, rows)
    except OSError as e:
        print("leak_report.tsv cannot be written: %s" % e, file=sys.stderr)
        return 3
    if rows:
        print("FAIL: %d findings on %d routes" % (len(rows), len({r[0] for r in rows})))
        return 1
    print("PASS: %d routes, 0 findings" % n_routes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
