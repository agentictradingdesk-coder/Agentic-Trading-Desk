#!/usr/bin/env python3
"""Doc has brought eight sources along. A program opens them and looks for every sentence. No AI, and nothing leaves this computer.

usage: python3 starter/examples/the_pile/play.py        a few seconds, in a new folder that is thrown away afterwards
The internet of this example is three pages in the folder internet/, handed out by this computer to itself. The program that opens them is
tools/quotes.py of the kit.
"""
import functools
import http.server
import os
import shutil
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
QUOTES = os.path.realpath(os.path.join(HERE, "..", "..", "kit", "tools", "quotes.py"))
MADE_UP = "journal.example"


class Pages(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        return super().translate_path(path + ".html")

    def log_message(self, *_):
        """Say nothing about every page."""


def main():
    lab = os.path.join(os.path.realpath(tempfile.mkdtemp(prefix="the_pile_")), "bakery")
    shutil.copytree(os.path.join(HERE, "work"), os.path.join(lab, "work"))
    for d in ("tools", "docs"):
        os.makedirs(os.path.join(lab, d))
    shutil.copy(QUOTES, os.path.join(lab, "tools", "quotes.py"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Pages, directory=os.path.join(HERE, "internet")))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    here = f"127.0.0.1:{server.server_port}"
    with open(os.path.join(lab, "docs", "SOURCES.toml"), "w", encoding="utf-8") as fh:
        fh.write('look_in = ["work/*/PLAN.md"]\nhosts = ["127.0.0.1"]\n')
    plan = os.path.join(lab, "work", "music", "PLAN.md")
    with open(plan, encoding="utf-8") as fh:
        text = fh.read()
    with open(plan, "w", encoding="utf-8") as fh:
        fh.write(text.replace(MADE_UP, here))

    def quotes(*words):
        print(f"\n$ python3 tools/quotes.py {' '.join(words)}", flush=True)
        r = subprocess.run([sys.executable, os.path.join(lab, "tools", "quotes.py"), *words], cwd=lab, capture_output=True, text=True, check=False)
        print((r.stdout + r.stderr).replace(here, MADE_UP).rstrip())
        return r.returncode
    try:
        print("Eight sources stand in Doc's plan. All of them sound right.")
        quotes("open")
        with open(plan, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        with open(plan, "w", encoding="utf-8") as fh:
            fh.write("\n".join(line for i, line in enumerate(lines, 1) if i < 5 or i in (5, 6)) + "\n")
        print("\nDoc takes six of them out again. What is left:")
        return quotes("check")
    finally:
        server.shutdown()
        server.server_close()
        shutil.rmtree(os.path.dirname(lab))


if __name__ == "__main__":
    sys.exit(main())
