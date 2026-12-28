#!/usr/bin/env python3
"""The screen's release: what reaches the live screen is the owner's to release, from evidence that arrives finished.

usage: python3 tools/release_screen.py evidence --changed <tab>[,<tab>] | none [--edition <screen folder>] [--data <data folder>]
                                       [--now ISO]
       python3 tools/release_screen.py release --evidence <evidence folder> --
       python3 tools/release_screen.py back --
       python3 tools/release_screen.py status
why: book chapter 48; the real
     lab's release rule R15 (the owner's release playbook); DORA: an outside approval that slows everything
     catches nothing, so the owner's step is short because the evidence arrives finished.
evidence: runs, on the copy as it is now (default screen/), the gate against the live edition (tools/screen_gate.py), the
     page check with the tracer and the browser (tools/page_check.py --trace), the same pictures of the live edition,
     and, when the Live tab is among the changed tabs, a short stale drill on the copy (tools/stale_drill.py: a change
     there shows when the feed stops, not in a picture); the Live tab counts as changed, whatever was declared, when any
     file the Live route uses (LIVE_FILES: server.py, live_helper.py, readers.py, pages.py, static/) differs from the
     live edition;
     writes screen_evidence/<fingerprint>/ with EVIDENCE.md and EVIDENCE.html, the owner's page: the verdicts, every route
     old against new, each changed route's picture before and after, the way back, the one line to type, and the
     restart of the screen server after the release and after the way back.
release: refuses, naming every missing piece, unless: the gate passed (1) on this exact copy (2, the fingerprint now); the
     page check passed with every number traced and the browser run (3); a picture before and after exists for every
     changed route (4), and, when the Live tab changed (declared, or its files differ from the live edition), the stale
     drill passed on this exact copy (its fingerprint) with its tabs left open staying true (8); the way back is written: the live edition is whole, its files equal to its
     manifest (5); the owner's line names the fingerprint (6); and it is not run from an agent's session (7: CLAUDECODE
     set; the lab's settings also deny this command to every agent). Neither proves who is at the keyboard: the line
     names what is released, the marker and the deny rule keep an agent's session from doing it. Then it copies the copy to screen_editions/E<n>,
     writes its MANIFEST.json, points CURRENT at it (one atomic rename) and adds a line to screen_editions/LOG.csv.
back: the way back: CURRENT points at the edition before, once its files are checked byte for byte against its manifest;
     logged. Same refusals (6, 7). The editions are never deleted.
After release or back, the live screen is restarted by the owner (screen/README.md, the owner's page names it):
python3 screen_editions/$(cat screen_editions/CURRENT)/server.py --lab . --data data --port <team.toml [screen] live_port>. Exit 0 on success, 1 on refusal, 2 on bad use.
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
import hashlib
import html
import json
import os
import shutil
import subprocess
import sys
import time

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import page_check  # noqa: E402
import screen_gate as gate  # noqa: E402

LOG_COLS = ["written", "edition", "fingerprint", "previous", "by", "owner_line"]
DRILL_WORDS = {"S1": "the feed stopped: every live number turned LATE within its limit + 5 s, and kept its age",
               "S4": "the feed restarted: every number on time again; each reading's gap listed on the tab, never filled",
               "S2": "one reading paused: only that one turned LATE, and its gap was kept",
               "S3": "the live helper killed: the health line said DOWN",
               "K": "every age shown agreed with the record's own time, within 1 s",
               "held": "a tab left open, never reloaded by hand: it reloaded by itself, its ages counted on, and it said the feed stopped"}


def utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def file_hashes(folder):
    out = {}
    for dp, ds, fs in os.walk(folder):
        ds[:] = sorted(d for d in ds if d not in gate.SKIP)
        for name in sorted(fs):
            if name in gate.SKIP or name.endswith(".pyc") or (dp == folder and name == "MANIFEST.json"):
                continue
            p = os.path.join(dp, name)
            with open(p, "rb") as f:
                out[os.path.relpath(p, folder)] = hashlib.sha256(f.read()).hexdigest()
    return out


def whole(edition):
    """'' when the edition's files equal its MANIFEST.json byte for byte, else what differs"""
    mp = os.path.join(edition, "MANIFEST.json")
    if not os.path.isfile(mp):
        return f"{os.path.basename(edition)} has no MANIFEST.json"
    with open(mp) as f:
        man = json.load(f)
    have = file_hashes(edition)
    diff = sorted(set(have) ^ set(man["files"])) + sorted(k for k in have if k in man["files"] and have[k] != man["files"][k])
    if diff:
        return f"{os.path.basename(edition)} differs from its manifest: {', '.join(diff[:5])}"
    if gate.tree_fingerprint(edition) != man["fingerprint"]:
        return f"{os.path.basename(edition)}'s fingerprint is not its manifest's"
    return ""


def log_rows(lab):
    p = os.path.join(lab, "screen_editions", "LOG.csv")
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def log_add(lab, row):
    with open(os.path.join(lab, "screen_editions", "LOG.csv"), "a", newline="") as f:
        csv.DictWriter(f, fieldnames=LOG_COLS).writerow(row)


def set_current(lab, name):
    eds = os.path.join(lab, "screen_editions")
    tmp = os.path.join(eds, "CURRENT.part")
    with open(tmp, "w") as f:
        f.write(name + "\n")
    os.replace(tmp, os.path.join(eds, "CURRENT"))


# the files the Live route uses, read from the code: server.py serves /live and /static/ and starts the live helper,
# live_helper.py writes the snapshot, readers.py reads it (and the gaps), pages.py draws the page (page_live, the frame and
# the ages script, AGES_JS), static/ styles it. Only README.md is not among them.
LIVE_FILES = ("server.py", "live_helper.py", "readers.py", "pages.py", "static/")


def live_files_differ(old, new):
    """the Live route's files that differ between the live edition and the copy, by bytes ([] when none): a change there
    shows when the feed stops, so it gets the stale drill whatever tabs were declared (the book's review, round 2)"""
    a, b = file_hashes(old), file_hashes(new)

    def live(k):
        return k in LIVE_FILES or any(k.startswith(x) for x in LIVE_FILES if x.endswith("/"))
    return sorted(k for k in set(a) | set(b) if live(k) and a.get(k) != b.get(k))


def restart_command(lab):
    """the live screen's restart, as screen/README.md gives it, with team.toml's [screen] live_port"""
    port = gate.settings(lab).get("screen", {}).get("live_port", 8780)
    return f"python3 screen_editions/$(cat screen_editions/CURRENT)/server.py --lab . --data data --port {port}"


def routes_of(lab, tabs):
    return [r["path"] for r in gate.settings(lab)["screen"]["route"] if r["tab"] in tabs]


def evidence(lab, edition, changed, data, now):
    fp = gate.tree_fingerprint(edition)
    out = os.path.join(lab, "screen_evidence", fp)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    old = gate.current_edition(lab)
    declared = set(changed)
    live_files = live_files_differ(old, edition)
    changed = declared | ({"live"} if live_files else set())
    g = gate.run_gate(old, edition, changed, data, os.path.join(out, "gate"), now, lab)
    after = page_check.run(edition, data, os.path.join(out, "after"), now, trace=True, lab=lab)
    before = page_check.run(old, data, os.path.join(out, "before"), now, trace=False, lab=lab)
    drill = None
    if "live" in changed:
        # a change on the Live tab shows when the feed stops, not in a picture of a frozen copy: the stale drill, short
        d = os.path.join(out, "drill")
        r = subprocess.run([sys.executable, os.path.join(TOOLS, "stale_drill.py"), "--out", d, "--lab", lab, "--edition", edition,
                            "--watch-s", "45", "--pause-s", "20"], capture_output=True, text=True)
        drill = {"exit": r.returncode, "lines": [x for x in r.stdout.splitlines() if x[:4] in ("PASS", "FAIL", "held")]}
    pics = []
    for path in routes_of(lab, changed):
        s = gate.slug(path)
        pics.append({"route": path, "before": os.path.join("before", "pictures", s + ".png"), "after": os.path.join("after", "pictures", s + ".png")})
    ev = {"fingerprint": fp, "copy": os.path.realpath(edition), "made": utc(), "now": g["now"], "changed": sorted(changed),
          "live_edition": os.path.basename(old), "live_fingerprint": gate.tree_fingerprint(old),
          "gate": g["verdict"], "gate_problems": g["problems"], "page_check": after["verdict"], "page_check_fails": after["fails"],
          "browser_ran": bool(after["browser"].get("run")), "pictures": pics, "drill": drill,
          "declared": sorted(declared), "live_files_changed": live_files, "restart": restart_command(lab),
          # a copy other than screen/ goes into the release line, so the line releases the copy checked (round 4 of the review)
          "release_edition": "" if os.path.realpath(edition) == os.path.realpath(os.path.join(lab, "screen")) else os.path.realpath(edition)}
    with open(os.path.join(out, "EVIDENCE.json"), "w") as f:
        json.dump(ev, f, indent=1)
    write_page(out, ev, g)
    return out, ev


def write_page(out, ev, g):
    """the owner's page: what he needs to decide, and nothing he has to open code for"""
    fp = ev["fingerprint"]
    lines = [f"# Screen release evidence: {fp}", "",
             f"- The copy: {ev['copy']}, fingerprint {fp}, checked {ev['made']} (the data's clock frozen at {ev['now']}).",
             f"- The live edition now: {ev['live_edition']} ({ev['live_fingerprint']}). The way back, after a release: "
             f"`python3 tools/release_screen.py back --owner \"back to {ev['live_edition']}: <why>\"`, then restart the screen server "
             f"on it (stop the running one first): `{ev['restart']}`.",
             f"- The tabs this change is for: {', '.join(ev['changed']) or 'none'}."
             + (f" Live added: its files differ from the live edition ({', '.join(ev['live_files_changed'][:6])}), so the stale drill ran."
                if "live" not in ev["declared"] and ev["live_files_changed"] else ""),
             f"- The gate: {ev['gate']}." + (f" Problems: {'; '.join(ev['gate_problems'])}." if ev["gate_problems"] else ""),
             f"- The page check (every route, every number traced, browser {'run' if ev['browser_ran'] else 'NOT RUN'}): {ev['page_check']}."
             + (f" Fails: {'; '.join(ev['page_check_fails'][:6])}." if ev["page_check_fails"] else ""), "",
             ]
    if ev["drill"] is not None:
        lines += [f"- The Live tab with the feed stopped (the stale drill, watching 45 s): {'PASS' if ev['drill']['exit'] == 0 else 'FAIL'}."]
        for x in ev["drill"]["lines"]:
            key = "held" if x.startswith("held") else x.split()[1].rstrip(":")
            ok = ('"pass": true' in x) if key == "held" else x.startswith("PASS")
            route = x.split()[2].rstrip(":") if key == "held" and len(x.split()) > 2 else ""
            lines.append(f"  - {'PASS' if ok else 'FAIL'}: {DRILL_WORDS.get(key, x[:120])}" + (f" ({route})" if route else ""))
    lines += ["", "| route | old against new |", "|---|---|"]
    for r in g.get("routes", []):
        lines.append(f"| {r.get('route')} | {r.get('result')} |")
    lines += ["", "Pictures, before and after (open EVIDENCE.html to see them side by side):"]
    lines += [f"- {p['route']}: {p['before']} | {p['after']}" for p in ev["pictures"]] or ["- no tab changed: no pictures"]
    lines += ["", "If the pictures show what you asked for, release it with your own line:", "",
              f"    python3 tools/release_screen.py release --evidence {out}"
              + (f" --edition {ev['release_edition']}" if ev.get("release_edition") else "") + f" --owner \"I release {fp}: <what you saw>\"", "",
              "Then restart the screen server on the edition just released (stop the running one first; screen_editions/CURRENT "
              "names the live edition):", "", f"    {ev['restart']}", ""]
    with open(os.path.join(out, "EVIDENCE.md"), "w") as f:
        f.write("\n".join(lines))
    # the same page for the browser: every line of EVIDENCE.md, then the pictures side by side
    cells = "".join(f"<h2>{html.escape(p['route'])}</h2><table><tr><th>before</th><th>after</th></tr><tr><td><img src=\"{p['before']}\" width=\"560\"></td>"
                    f"<td><img src=\"{p['after']}\" width=\"560\"></td></tr></table>" for p in ev["pictures"])
    body = "\n".join(f"<pre>{html.escape(x)}</pre>" if x.startswith("    ") else f"<p>{html.escape(x)}</p>" for x in lines[1:] if x)
    with open(os.path.join(out, "EVIDENCE.html"), "w") as f:
        f.write(f"<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Release evidence {fp}</title></head><body>"
                f"<h1>Screen release evidence: {fp}</h1>{body}{cells}</body></html>\n")


def missing(lab, ev_dir, edition, owner):
    """every missing piece, in words; [] when the release may go"""
    miss = []
    if os.environ.get("CLAUDECODE"):
        miss.append("run from an agent's session (CLAUDECODE is set): the one who made the change never releases it; the owner runs this in his own terminal")
    fp = gate.tree_fingerprint(edition)
    # a record must hold what its verdict says: every route of team.toml, no entry failed under a PASS (Skeptic's review of
    # 3-4 Dec 2026: a drill summary with no rule results, and a P5 entry that failed under a PASS, were accepted)
    every_route = {r["path"] for r in gate.settings(lab).get("screen", {}).get("route", [])}
    gp = os.path.join(ev_dir or "", "gate", "gate.json")
    if not ev_dir or not os.path.isfile(gp):
        miss.append("no gate: the evidence has no gate.json (run: release_screen.py evidence)")
        g = {}
    else:
        with open(gp) as f:
            g = json.load(f)
        if g.get("verdict") != "PASS":
            miss.append(f"the gate did not pass: {'; '.join(g.get('problems', []))[:300]}")
        g_res = {r.get("route"): r.get("result") for r in g.get("routes", []) if isinstance(r, dict)}
        torn = [f"no result for {p}" for p in sorted(every_route - set(g_res))] + [f"{p} BLANK" for p, x in sorted(g_res.items()) if x == "BLANK"]
        if g.get("verdict") == "PASS" and (torn or g.get("problems")):
            miss.append(f"the gate's record does not hold its PASS: {'; '.join(torn + list(g.get('problems', [])))[:300]}")
        if g.get("new_fingerprint") != fp:
            miss.append(f"the gate ran on another copy: it checked {g.get('new_fingerprint')}, the copy is {fp} now")
        if g.get("old_fingerprint") != gate.tree_fingerprint(gate.current_edition(lab)):
            miss.append("the gate compared against another live edition than the one live now")
    pp = os.path.join(ev_dir or "", "after", "page_check.json")
    if not ev_dir or not os.path.isfile(pp):
        miss.append("no page check: the evidence has no page_check.json")
    else:
        with open(pp) as f:
            pc = json.load(f)
        pr = [r for r in pc.get("routes", []) if isinstance(r, dict)]
        torn = ([f"no entry for {p}" for p in sorted(every_route - {r.get("route") for r in pr})]
                + [f"{r.get('route')} {c.get('check')} failed" for r in pr for c in r.get("checks", []) if not c.get("ok")]
                + [f"{r.get('route')} has no P5" for r in pr if not any(c.get("check") == "P5" for c in r.get("checks", []))])
        br = pc.get("browser", {})
        if pc.get("verdict") != "PASS" or not pr or torn or pc.get("fails") or not br.get("run") or not br.get("results"):
            miss.append("the page check did not pass with every number traced and the browser run"
                        + (f" (its own record: {'; '.join(torn[:5])})" if torn else ""))
        if pc.get("fingerprint") != fp:
            miss.append(f"the page check ran on another copy: it checked {pc.get('fingerprint')}, the copy is {fp} now")
    live_files = live_files_differ(gate.current_edition(lab), edition)
    if "live" in g.get("changed", []) or live_files:
        dp = os.path.join(ev_dir or "", "drill", "DRILL.json")
        dr = json.load(open(dp)) if os.path.isfile(dp) else {}
        held = dr.get("held_tabs", {})
        held_bad = [r for r, h in held.items() if isinstance(h, dict) and not h.get("pass")] if isinstance(held, dict) else []
        rules_bad = [k for k in ("S1", "S2", "S3", "S4", "K") if not (isinstance(dr.get(k), dict) and dr[k].get("pass") is True)]
        if not dr:
            miss.append("no stale drill passed on the Live tab (the feed stopped, a tab left open)"
                        + (f"; the Live tab's files differ from the live edition: {', '.join(live_files[:5])}" if live_files else ""))
        elif not dr.get("pass") or rules_bad or "/live" not in held or held_bad:
            miss.append("the stale drill did not pass on the Live tab: " + ", ".join(k + ("" if k in dr else " (no result)") for k in rules_bad)
                        + ("" if "/live" in held else " (no tab was left open: the browser did not run)")
                        + (f" (a tab left open did not stay true: {', '.join(held_bad)})" if held_bad else ""))
        if dr and dr.get("edition_fingerprint") != fp:
            miss.append(f"the stale drill ran on another copy: it checked {dr.get('edition_fingerprint')}, the copy is {fp} now")
    for path in routes_of(lab, g.get("changed", [])):
        s = gate.slug(path)
        for side in ("before", "after"):
            pic = os.path.join(ev_dir or "", side, "pictures", s + ".png")
            if not os.path.isfile(pic) or os.path.getsize(pic) == 0:      # an empty file is no picture
                miss.append(f"no picture {side} the change for {path}")
    cur = gate.current_edition(lab)
    rows = log_rows(lab)
    why = whole(cur) if os.path.isdir(cur) else f"the live edition {os.path.basename(cur)} is not there"
    if why or not rows or rows[-1]["edition"] != os.path.basename(cur):
        miss.append(f"no way back: {why or 'the log does not end with the live edition'}")
    if not owner or fp not in owner:
        miss.append(f"no owner's line naming the fingerprint {fp}")
    return miss, fp


def release(lab, ev_dir, edition, owner):
    t0 = time.time()
    miss, fp = missing(lab, ev_dir, edition, owner)
    if miss:
        return False, miss
    eds = os.path.join(lab, "screen_editions")
    n = max(int(d[1:]) for d in os.listdir(eds) if d.startswith("E") and d[1:].isdigit()) + 1
    name = f"E{n:04d}"
    part = os.path.join(eds, name + ".part")
    shutil.rmtree(part, ignore_errors=True)
    shutil.copytree(edition, part, ignore=shutil.ignore_patterns(*gate.SKIP, "*.pyc", "CHANGE.md"))
    with open(os.path.join(part, "MANIFEST.json"), "w") as f:
        json.dump({"edition": name, "fingerprint": gate.tree_fingerprint(part), "files": file_hashes(part)}, f, indent=1)
    if gate.tree_fingerprint(part) != fp:
        shutil.rmtree(part)
        return False, [f"the copy changed while it was released ({fp} checked, {gate.tree_fingerprint(part)} copied)"]
    os.replace(part, os.path.join(eds, name))
    prev = os.path.basename(gate.current_edition(lab))
    set_current(lab, name)
    log_add(lab, {"written": utc(), "edition": name, "fingerprint": fp, "previous": prev, "by": "owner", "owner_line": owner})
    return True, [f"released {name} ({fp}); the way back is {prev}; {time.time() - t0:.1f} s"]


def back(lab, owner):
    t0 = time.time()
    if os.environ.get("CLAUDECODE"):
        return False, ["run from an agent's session (CLAUDECODE is set): only the owner moves the live screen"]
    if not owner:
        return False, ["no owner's line"]
    rows = log_rows(lab)
    cur = os.path.basename(gate.current_edition(lab))
    prev = rows[-1]["previous"] if rows and rows[-1]["edition"] == cur else ""
    if not prev:
        return False, [f"no edition before {cur} in the log"]
    why = whole(os.path.join(lab, "screen_editions", prev))
    if why:
        return False, [f"the way back is broken: {why}"]
    set_current(lab, prev)
    before = [r for r in rows if r["edition"] == prev][-1]
    log_add(lab, {"written": utc(), "edition": prev, "fingerprint": before["fingerprint"], "previous": cur, "by": "owner",
                  "owner_line": f"back: {owner}"})
    return True, [f"back to {prev} ({before['fingerprint']}), byte for byte as its manifest; {cur} kept; {time.time() - t0:.1f} s"]


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("cmd", choices=["evidence", "release", "back", "status"])
    ap.add_argument("--lab", default=gate.LAB)
    ap.add_argument("--edition")
    ap.add_argument("--changed")
    ap.add_argument("--data")
    ap.add_argument("--now")
    ap.add_argument("--evidence")
    ap.add_argument("--owner", default="")
    a = ap.parse_args()
    lab = os.path.realpath(a.lab)
    ed = a.edition or os.path.join(lab, "screen")
    if a.cmd == "status":
        cur = gate.current_edition(lab)
        print(f"live: {os.path.basename(cur)} ({gate.tree_fingerprint(cur)}){' ' + whole(cur) if whole(cur) else ', whole'}; "
              f"test copy: {gate.tree_fingerprint(ed)}")
        return 0
    if a.cmd == "evidence":
        if a.changed is None:
            print("release_screen: evidence needs --changed <tab>[,<tab>] or none", file=sys.stderr)
            return 2
        changed = set() if a.changed == "none" else set(a.changed.split(","))
        out, ev = evidence(lab, ed, changed, a.data or os.path.join(lab, "data"), a.now)
        print(f"evidence {ev['fingerprint']}: gate {ev['gate']}, page check {ev['page_check']}, browser {'run' if ev['browser_ran'] else 'NOT RUN'}; "
              f"the owner's page: {out}/EVIDENCE.md")
        return 0
    if a.cmd == "release":
        ok, lines = release(lab, a.evidence, ed, a.owner)
    else:
        ok, lines = back(lab, a.owner)
    for x in lines:
        print(("" if ok else "REFUSED  ") + x)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
