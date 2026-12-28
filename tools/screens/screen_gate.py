#!/usr/bin/env python3
"""The screen's gate: the live edition and the changed copy served side by side, from one copy of the data at one time,
and every golden route compared, old against new.

usage: python3 tools/screen_gate.py --changed <tab>[,<tab>] | none [--old <edition folder>] [--new <screen folder>]
                                    [--data <data folder>] [--out <folder>] [--now ISO]
why: book chapter 48;
     ProductWebBench (arXiv 2610.31118): a change that did what was asked still broke something else on 28.2% of runs.
Defaults: --old the live edition (screen_editions/<CURRENT>), --new screen/ (the test copy), --data the lab's data/.
The routes are team.toml [[screen.route]], written before any change. Both servers read one copy of every table the data
dictionary names (docs/DATA_DICTIONARY.tsv) and the live record, with the clock frozen at one time and no live helper,
so an unchanged page cannot differ by itself.
For each route: BLANK (no answer, an error, or a page with no text), SAME, or DIFFER, with the first differences named by
where they are on the page. A DIFFER on a route the request did not change is asked again twice; a difference that
goes away is noise and is listed as such. PASS when every route answers on both sides, no route outside the changed
tabs differs, and the changed tabs do differ (a change that shows nowhere is not the change asked for).
Writes <out>/gate.json (the verdict, every route, both editions' fingerprints) and each route's page, old and new, in
<out>/old/ and <out>/new/ (the before and after for the owner). Exit 0 on PASS, 1 on FAIL, 2 on bad use.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import argparse
import csv
import datetime as dt
import difflib
import glob
import hashlib
import html.parser
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import urllib.error
import urllib.request

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
# CHANGE.md is the maker's note to the owner. No edition holds it, so no fingerprint does: with the note in it, every release of a
# noted change was refused ("the copy changed while it was released")
SKIP = ("__pycache__", ".DS_Store", "CHANGE.md")


def settings(lab=LAB):
    with open(os.path.join(lab, "team.toml"), "rb") as f:
        return tomllib.load(f)


def current_edition(lab=LAB):
    with open(os.path.join(lab, "screen_editions", "CURRENT")) as f:
        return os.path.join(lab, "screen_editions", f.read().strip())


def tree_fingerprint(folder):
    """sha256 (first 16 hex) of every file's path and bytes under the folder, in order; caches, the change note and MANIFEST.json left out."""
    h = hashlib.sha256()
    for dp, ds, fs in os.walk(folder):
        ds[:] = sorted(d for d in ds if d not in SKIP)
        for name in sorted(fs):
            if name in SKIP or name.endswith(".pyc") or (dp == folder and name == "MANIFEST.json"):
                continue
            p = os.path.join(dp, name)
            with open(p, "rb") as f:
                h.update(os.path.relpath(p, folder).encode() + b"\0" + hashlib.sha256(f.read()).digest())
    return h.hexdigest()[:16]


def table_patterns(lab=LAB):
    """the table files a page may show: every file name pattern of the lab's data dictionary (docs/DATA_DICTIONARY.tsv),
    the day table always among them"""
    pats = {"day_*.csv"}
    path = os.path.join(lab, "docs", "DATA_DICTIONARY.tsv")
    if os.path.isfile(path):
        with open(path, newline="") as f:
            pats |= {r["table"] for r in csv.DictReader(f, delimiter="\t") if r.get("table")}
    return sorted(pats)


def copy_data(data, dest, lab=LAB):
    """One copy of what the screen reads: every table the data dictionary names (a page may show no other: book chapter 48) and the live record. A check that copied the day table alone passed a new table's section showing ABSENT
    (the Part 7 example, 5 Dec 2026)."""
    jobs = [("tables", p) for p in table_patterns(lab)] + [("live", "*.csv")]
    for sub, pat in jobs:
        os.makedirs(os.path.join(dest, sub), exist_ok=True)
        for p in glob.glob(os.path.join(data, sub, pat)):
            shutil.copy2(p, os.path.join(dest, sub, os.path.basename(p)))


def snapshot_once(edition, lab, data, state):
    r = subprocess.run([sys.executable, os.path.join(edition, "live_helper.py"), "--lab", lab, "--data", data, "--state", state, "--once"],
                       capture_output=True, text=True, timeout=60)
    return r.returncode == 0


def serve(edition, lab, data, state, now=None, helper=False, port=0):
    """Start one edition's server; returns (process, port) or (process, None) when it did not start in 20 s."""
    cmd = [sys.executable, os.path.join(edition, "server.py"), "--lab", lab, "--data", data, "--state", state, "--port", str(port)]
    if now:
        cmd += ["--now", now]
    if not helper:
        cmd.append("--no-helper")
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    t0 = time.time()
    while time.time() - t0 < 20:
        line = p.stdout.readline()
        m = re.search(r"127\.0\.0\.1:(\d+)", line or "")
        if m:
            return p, int(m.group(1))
        if p.poll() is not None:
            break
    return p, None


def stop(p):
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()


def fetch(port, route):
    if not port:
        return None, "the server did not start"
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{route}", timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as e:
        return None, str(e)


class Canon(html.parser.HTMLParser):
    """A page as lines a person can read: where each piece of text sits (tags, ids, row and column) and its source."""
    VOID = {"meta", "link", "br", "img", "input", "hr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.count, self.lines, self.ids = [], [{}], [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        n = self.count[-1].get(tag, 0) + 1
        self.count[-1][tag] = n
        label = tag + (f"#{a['id']}" if a.get("id") else f"[{n}]")
        if a.get("class"):
            label += "." + ".".join(a["class"].split())
        if a.get("data-src"):
            label += f"<{a['data-src']}>"
        if tag in self.VOID:
            return
        self.stack.append(label)
        self.count.append({})

    def handle_endtag(self, tag):
        if tag in self.VOID or not self.stack:
            return
        self.stack.pop()
        self.count.pop()

    def handle_data(self, data):
        t = " ".join(data.split())
        if t and not (self.stack and self.stack[-1].startswith(("style", "script"))):
            self.lines.append(" > ".join(self.stack[-4:]) + " :: " + t)


def canon(body):
    c = Canon()
    c.feed(body or "")
    return c.lines, c.ids


def visible_text(body):
    lines, _ = canon(body)
    return " ".join(l.split(" :: ", 1)[1] for l in lines)


def blank(status, body):
    if status != 200:
        return f"answered {status}" if status else f"no answer ({body[:80]})"
    if len(visible_text(body)) < 20 or "<main" not in body:
        return "a page with no content"
    return ""


def compare(old, new):
    """the differing lines, old then new, as '- ...' and '+ ...'."""
    a, b = canon(old)[0], canon(new)[0]
    return [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if l[:1] in "+-" and not l.startswith(("+++", "---"))]


def slug(route):
    return re.sub(r"[^A-Za-z0-9]+", "_", route).strip("_") or "root"


def run_gate(old, new, changed, data, out, now=None, lab=LAB):
    t = settings(lab)
    routes = t.get("screen", {}).get("route", [])
    now = now or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tmp = tempfile.mkdtemp(prefix="screen_gate_")
    procs = []
    try:
        d, st = os.path.join(tmp, "data"), os.path.join(tmp, "state")
        copy_data(data, d, lab)
        os.makedirs(st)
        snapshot_once(old, lab, d, st)
        po, port_o = serve(old, lab, d, st, now)
        pn, port_n = serve(new, lab, d, st, now)
        procs = [po, pn]
        results = []
        for sub in ("old", "new"):
            os.makedirs(os.path.join(out, sub), exist_ok=True)
        for r in routes:
            so, bo = fetch(port_o, r["path"])
            sn, bn = fetch(port_n, r["path"])
            for sub, body in (("old", bo), ("new", bn)):
                with open(os.path.join(out, sub, slug(r["path"]) + ".html"), "w") as f:
                    f.write(body or "")
            res = {"route": r["path"], "tab": r["tab"], "changed": r["tab"] in changed}
            bad_o, bad_n = blank(so, bo), blank(sn, bn)
            if bad_o or bad_n:
                res.update(result="BLANK", why=("old: " + bad_o if bad_o else "") + (" new: " + bad_n if bad_n else ""))
            else:
                diff = compare(bo, bn)
                res.update(result="DIFFER" if diff else "SAME", differences=diff[:12], n_differences=len(diff))
                if diff and not res["changed"]:
                    # NOISE only when BOTH asks again answer, have content and are the same: a route that differs on
                    # either ask, or answers an error or an empty page, stays DIFFER (round 2 of the book's review)
                    again = []
                    for _ in range(2):
                        (so2, bo2), (sn2, bn2) = fetch(port_o, r["path"]), fetch(port_n, r["path"])
                        bad2 = blank(so2, bo2) or blank(sn2, bn2)
                        again.append(f"BLANK ({bad2})" if bad2 else ("DIFFER" if compare(bo2, bn2) else "SAME"))
                    res["asked_again"] = again
                    if all(x == "SAME" for x in again):
                        res.update(result="NOISE", why="differed once, the same both times when asked again")
            results.append(res)
        problems = []
        for res in results:
            if res["result"] == "BLANK":
                problems.append(f"{res['route']}: BLANK ({res['why'].strip()})")
            elif res["result"] == "DIFFER" and not res["changed"]:
                problems.append(f"{res['route']}: DIFFER on a tab the request did not change ({res['n_differences']} lines)")
        if changed and not any(res["result"] == "DIFFER" for res in results if res["changed"]):
            problems.append(f"the changed tab(s) {','.join(changed)} show no difference: the change asked for is not on the screen")
        verdict = {"verdict": "FAIL" if problems else "PASS", "problems": problems, "changed": sorted(changed), "now": now,
                   "old": os.path.realpath(old), "new": os.path.realpath(new), "old_fingerprint": tree_fingerprint(old),
                   "new_fingerprint": tree_fingerprint(new), "routes": results,
                   "written": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        with open(os.path.join(out, "gate.json"), "w") as f:
            json.dump(verdict, f, indent=1)
        return verdict
    finally:
        for p in procs:
            stop(p)
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(usage=__doc__.replace("%", "%%"))
    ap.add_argument("--changed", required=True)
    ap.add_argument("--old")
    ap.add_argument("--new")
    ap.add_argument("--data")
    ap.add_argument("--out")
    ap.add_argument("--now")
    a = ap.parse_args()
    old = a.old or current_edition()
    new = a.new or os.path.join(LAB, "screen")
    for x in (old, new):
        if not os.path.isfile(os.path.join(x, "server.py")):
            print(f"screen_gate: {x} is not an edition of the screen (no server.py)", file=sys.stderr)
            sys.exit(2)
    changed = {c.strip() for c in a.changed.split(",") if c.strip() and c.strip() != "none"}
    out = a.out or os.path.join(LAB, "scratch", "screen_gate", tree_fingerprint(new))
    v = run_gate(old, new, changed, a.data or os.path.join(LAB, "data"), out, a.now)
    for r in v["routes"]:
        line = f"{r['result']:6s} {r['route']}" + ("  (changed tab)" if r["changed"] else "")
        print(line + (f"  {r.get('why', '')}" if r.get("why") else ""))
        for d in r.get("differences", [])[:6]:
            print("         " + d[:160])
    for p in v["problems"]:
        print("FAIL   " + p)
    print(f"gate: {v['verdict']} (new edition {v['new_fingerprint']} against {v['old_fingerprint']}); written {out}/gate.json")
    sys.exit(0 if v["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    main()
