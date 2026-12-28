#!/usr/bin/env python3
"""The screen: one local web page with three tabs (Day, Live, Chat), served on 127.0.0.1 only.

usage: python3 screen/server.py --lab <lab> --data <data folder> --state <state folder> --port N [--now ISO] [--no-helper]
       python3 screen/server.py --lab <lab> --data <data folder> --state <state folder> --render <route> [--now ISO]
why: ~/volat_lab/ONE_PLACE/plans/PLAN_BOOK_PART5_WHAT_PEOPLE_SEE_PRO_PRACTICE_20261203.md (Part 5)
It prints stored values (screen/readers.py) and works out one thing, each live number's age. The live numbers come from
the snapshot the live helper writes (screen/live_helper.py, a child process started here unless --no-helper); when the
helper stops, the health line on every tab says so and every live number keeps counting its age. --now freezes the clock
(the gate serves two editions from one copy of the data at one time). --render prints one page and exits.
Settings: <lab>/team.toml [screen] (coins, helper_max_age_s, [screen.freshness]).
"""
import argparse
import datetime as dt
import http.server
import os
import signal
import subprocess
import sys
import tomllib
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pages  # noqa: E402


def settings(lab):
    with open(os.path.join(lab, "team.toml"), "rb") as f:
        t = tomllib.load(f)
    s = t.get("screen", {})
    return {"coins": t["question"]["subjects"], "helper_max_age_s": float(s.get("helper_max_age_s", 10)),
            "freshness": s.get("freshness", {})}


def render(ctx, route):
    u = urllib.parse.urlsplit(route)
    tab = u.path.strip("/") or "day"
    if tab not in pages.PAGES:
        return 404, "text/plain; charset=utf-8", f"no such page: {u.path}\n"
    c = dict(ctx, query=urllib.parse.parse_qs(u.query))
    if not ctx.get("frozen"):
        c["now"] = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    return 200, "text/html; charset=utf-8", pages.PAGES[tab](c)


def make_handler(ctx):
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/static/"):
                p = os.path.realpath(os.path.join(HERE, self.path.lstrip("/").split("?")[0]))
                if p.startswith(os.path.join(HERE, "static") + os.sep) and os.path.isfile(p):
                    with open(p, "rb") as f:
                        body = f.read()
                    return self.send(200, "text/css; charset=utf-8", body)
                return self.send(404, "text/plain", b"not found\n")
            if self.path == "/":
                self.send_response(302)
                self.send_header("Location", "/day")
                self.end_headers()
                return None
            try:
                code, ctype, text = render(ctx, self.path)
            except Exception as e:  # a page that cannot be drawn says so, never a blank page
                code, ctype, text = 500, "text/plain; charset=utf-8", f"the page could not be drawn: {type(e).__name__}: {e}\n"
            return self.send(code, ctype, text.encode())

        def send(self, code, ctype, body):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            return None
    return Handler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lab", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--state", default="")
    ap.add_argument("--port", type=int, default=0)
    ap.add_argument("--now")
    ap.add_argument("--no-helper", action="store_true")
    ap.add_argument("--render")
    a = ap.parse_args()
    if not a.render:
        a.state = a.state or os.path.join(a.data, "..", "screen_state")
        os.makedirs(a.state, exist_ok=True)
    now = dt.datetime.fromisoformat(a.now.replace("Z", "+00:00")) if a.now else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    ctx = {"lab": a.lab, "data": a.data, "state": a.state, "settings": settings(a.lab), "now": now, "frozen": bool(a.now),
           "no_helper": a.no_helper or bool(a.render)}
    if a.render:
        code, _, text = render(ctx, a.render)
        sys.stdout.write(text)
        sys.exit(0 if code == 200 else 1)
    helper = None
    if not a.no_helper:
        helper = subprocess.Popen([sys.executable, os.path.join(HERE, "live_helper.py"), "--lab", a.lab, "--data", a.data,
                                   "--state", a.state])
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(ctx))
    print(f"screen: serving on http://127.0.0.1:{srv.server_address[1]}", flush=True)

    def stop(*_):
        if helper and helper.poll() is None:
            helper.terminate()
        sys.exit(0)
    signal.signal(signal.SIGTERM, stop)
    try:
        srv.serve_forever()
    finally:
        stop()


if __name__ == "__main__":
    main()
