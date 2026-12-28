#!/usr/bin/env python3
"""Planted tests for the screen (book Part 5): the day table, the gate, the page check, the tracer on the screen's
pages, the freshness of the Live tab, the chat's lock and the release step. Runnable on its own and from
tools/tests/run_tests.py. Each test plants a fault (or a clean case) whose right answer is known.
why: book Part 5
usage: python3 tools/tests/test_screen.py [--only SG,PC,LF,SD,CH,CM,RS,...]
"""
import csv
import datetime as dt
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(os.path.dirname(HERE))
TOOLS = os.path.join(LAB, "tools")
sys.path.insert(0, TOOLS)
import screen_gate as gate  # noqa: E402
import page_check  # noqa: E402
import trace_numbers as tn  # noqa: E402

NOW = "2026-12-03T14:00:00Z"
results = []
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
REQUEST = ('''    cols = [("open", "Open", "price"), ("close", "Close", "price"), ("change_pct", "Change (%)", "pct"),
            ("hours", "Hours recorded", "count")]''',
           '''    cols = [("open", "Open", "price"), ("close", "Close", "price"), ("change_pct", "Change (%)", "pct"),
            ("range_pct", "Range (%)", "pct"), ("hours", "Hours recorded", "count")]''')
BREAKS = {
    "blank": ("def page_chat(ctx):\n", "def page_chat(ctx):\n    return \"\"\n"),
    "column": ('for c, _, u in LIVE_COLS)', 'for c, _, u in [LIVE_COLS[1], LIVE_COLS[0], LIVE_COLS[2]])'),
    "colour": ("    return f'<span class=\"status {cls}\">{sym} {word}</span>'", "    return f'<span class=\"status {cls}\">\\u25cf</span>'"),
}


FAKE_CLAUDE = r"""import json, os, sys
a = sys.argv[1:]
open(os.environ["FAKE_LOG"], "a").write(json.dumps({"argv": a, "env": sorted(k for k in os.environ if k.endswith("_API_KEY") or k == "CLAUDECODE")}) + "\n")
ans = os.environ["FAKE_SECOND"] if "--resume" in a else os.environ["FAKE_FIRST"]
print(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": "Read", "input": {"file_path": "x"}}]}}))
print(json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]}}))
print(json.dumps({"type": "result", "result": ans, "is_error": False, "session_id": "s1", "total_cost_usd": 0.01, "num_turns": 2}))
"""


def gate_files(folder):
    """every file under a folder, by its path inside it (caches left out)"""
    return sorted(os.path.relpath(os.path.join(dp, f), folder) for dp, ds, fs in os.walk(folder) for f in fs
                  if "__pycache__" not in dp and not f.endswith(".pyc") and f != ".DS_Store")


def open_ages_js():
    """the counting script as the test copy's pages.py writes it"""
    src = open(os.path.join(LAB, "screen", "pages.py")).read()
    return re.search(r'AGES_JS = """(.*?)"""', src, re.S).group(1)


def record(name, ok, detail=""):
    results.append(ok)
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""), flush=True)


def want(prefix):
    return ONLY is None or prefix in ONLY


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def edition_copy(tmp, name, edits=()):
    d = os.path.join(tmp, name)
    shutil.copytree(os.path.join(LAB, "screen"), d, ignore=shutil.ignore_patterns("__pycache__", "CHANGE.md"))
    for old, new in edits:
        p = os.path.join(d, "pages.py")
        s = open(p).read()
        assert old in s, f"planting failed in {name}: {old[:50]!r}"
        open(p, "w").write(s.replace(old, new, 1))
    return d


def base_edition(tmp):
    """the screen as it was before the range column: the request's edit taken back, if the test copy already has it."""
    d = os.path.join(tmp, "old")
    shutil.copytree(os.path.join(LAB, "screen"), d, ignore=shutil.ignore_patterns("__pycache__", "CHANGE.md"))
    p = os.path.join(d, "pages.py")
    s = open(p).read()
    if REQUEST[1] in s:
        open(p, "w").write(s.replace(REQUEST[1], REQUEST[0]))
    s = open(p).read()
    s = s.replace("{num(table, coin + ' ' + day, c, r[c], u) if r.get(c) not in (None, '') else 'ABSENT'}", "{num(table, coin + ' ' + day, c, r[c], u)}")
    open(p, "w").write(s)
    return d


def with_request(tmp, name, old, extra=()):
    d = os.path.join(tmp, name)
    shutil.copytree(old, d)
    p = os.path.join(d, "pages.py")
    s = open(p).read()
    s = s.replace(REQUEST[0], REQUEST[1], 1)
    for o, n in extra:
        assert o in s, f"planting failed in {name}: {o[:50]!r}"
        s = s.replace(o, n, 1)
    open(p, "w").write(s)
    return d


def main():
    tmp = tempfile.mkdtemp(prefix="test_screen_")
    try:
        store = os.path.join(tmp, "store")
        r = run([sys.executable, os.path.join(TOOLS, "screen_world.py"), store, "--seed", "5", "--live-at", NOW])
        assert r.returncode == 0, r.stderr
        dictionary = tn.read_dictionary(os.path.join(LAB, "docs", "DATA_DICTIONARY.tsv"))
        old = base_edition(tmp)

        if want("BD"):
            tb = os.path.join(tmp, "bd")
            os.makedirs(tb)
            rows = ["time,coin,price,low"] + [f"2026-01-01T{h:02d}:00:00,BTC,{100 + h},{99 + h}" for h in range(24) if h != 7]
            rows += [f"2026-01-02T{h:02d}:00:00,BTC,200,190" for h in (0, 23)]
            open(os.path.join(tb, "prices_2026-01.csv"), "w").write("\n".join(rows) + "\n")
            r = run([sys.executable, os.path.join(TOOLS, "build_day.py"), tb])
            got = list(csv.DictReader(open(os.path.join(tb, "day_2026-01.csv"))))
            d1 = got[0] if got else {}
            record("BD1 one row per coin and day: open and close at the first and last hour present, high the highest price, low the lowest low, change and range in percent to 4 decimals, the hours present counted and never filled, known at the day's end plus five minutes [build_day R1, R2, R3, R4, R5]",
                   r.returncode == 0 and len(got) == 2 and d1.get("open") == "100.0000" and d1.get("close") == "123.0000" and d1.get("high") == "123.0000"
                   and d1.get("low") == "99.0000" and d1.get("change_pct") == "23.0000" and d1.get("range_pct") == "24.0000" and d1.get("hours") == "23"
                   and d1.get("known_at") == "2026-01-02T00:05:00Z" and got[1]["hours"] == "2", str(got[:1]) + r.stderr[-200:])

        if want("SW"):
            s2 = os.path.join(tmp, "store2")
            run([sys.executable, os.path.join(TOOLS, "screen_world.py"), s2, "--seed", "5", "--live-at", NOW])
            same = all(open(os.path.join(store, "live", f), "rb").read() == open(os.path.join(s2, "live", f), "rb").read()
                       for f in os.listdir(os.path.join(store, "live")))
            snap = os.path.join(tmp, "sw_state")
            gate.snapshot_once(old, LAB, store, snap)
            sr = {r_["coin"]: r_ for r_ in csv.DictReader(open(os.path.join(snap, "snapshot.csv")))}
            record("SW1 the made-up store: the same seed and time make the same bytes; ZEC funding never arrived, SOL volume is 30 s old, HYPE price ends with a BREAK mark, ETH price has one gap [screen_world R1, R2]",
                   same and sr["ZEC"]["funding_bp"] == "" and sr["SOL"]["volume_usd_known_at"] == "2026-12-03T13:59:30Z" and sr["HYPE"]["price_mark"] == "BREAK"
                   and "ETH,price" in open(os.path.join(store, "live", "gaps_2026-12-03.csv")).read(), str(sr.get("SOL")))
            s3 = os.path.join(tmp, "store3")
            run([sys.executable, os.path.join(TOOLS, "screen_world.py"), s3, "--seed", "5", "--live-at", NOW, "--empty-cell"])
            a_ = open(os.path.join(store, "tables", "day_2026-05.csv")).read().splitlines()
            b_ = open(os.path.join(s3, "tables", "day_2026-05.csv")).read().splitlines()
            diff = [(x, y) for x, y in zip(a_, b_) if x != y]
            record("SW2 --empty-cell empties SOL's range_pct on 2026-05-14 and changes no other cell [screen_world R3]",
                   len(a_) == len(b_) and len(diff) == 1 and diff[0][0].startswith("2026-05-14,SOL,") and diff[0][1].split(",")[7] == ""
                   and diff[0][0].split(",")[7] != "", str(diff))

        def g(new, changed, tag):
            out = os.path.join(tmp, "gate_" + tag)
            v = gate.run_gate(old, new, set(changed), store, out, NOW)
            return v, out

        if want("SG"):
            unchanged = edition_copy(tmp, "unchanged")
            shutil.rmtree(unchanged)
            shutil.copytree(old, unchanged)
            vs = [g(unchanged, [], f"same{i}")[0] for i in range(2)]
            record("SG1 an unchanged copy: both editions from one copy of the data at one time, every golden route SAME, twice in a row (no false DIFFER) [screen_gate R1, R2]",
                   all(v["verdict"] == "PASS" and all(x["result"] == "SAME" for x in v["routes"]) for v in vs)
                   and len(vs[0]["routes"]) == len(gate.settings()["screen"]["route"]), str([v["problems"] for v in vs]))
            req = with_request(tmp, "req", old)
            v, out = g(req, ["day"], "req")
            outside = [x["route"] for x in v["routes"] if not x["changed"] and x["result"] != "SAME"]
            record("SG2 the requested change alone (the daily range on the Day tab): PASS, every Day route differs, 0 differences outside the changed tab; gate.json names both fingerprints and keeps every route's page, old and new [screen_gate R2, R6]",
                   v["verdict"] == "PASS" and not outside and all(x["result"] == "DIFFER" for x in v["routes"] if x["changed"])
                   and v["old_fingerprint"] == gate.tree_fingerprint(old) and v["new_fingerprint"] == gate.tree_fingerprint(req)
                   and os.path.isfile(os.path.join(out, "gate.json")) and len(os.listdir(os.path.join(out, "old"))) == len(v["routes"]), str(v["problems"]))
            caught = {}
            for name, edit in BREAKS.items():
                b = with_request(tmp, "break_" + name, old, [edit])
                vb, _ = g(b, ["day"], name)
                caught[name] = (vb["verdict"], vb["problems"])
            record("SG3 the requested change and one planted break on an untouched tab: a blank route, a value moved to the wrong column, a status shown by colour alone: FAIL each, naming the route [screen_gate R3, R4]",
                   caught["blank"][0] == "FAIL" and any(p.startswith("/chat: BLANK") for p in caught["blank"][1])
                   and caught["column"][0] == "FAIL" and any(p.startswith("/live: DIFFER") for p in caught["column"][1])
                   and caught["colour"][0] == "FAIL" and any(p.startswith("/live: DIFFER") for p in caught["colour"][1]), str(caught))
            vn, _ = g(unchanged, ["day"], "nochange")
            record("SG4 a change asked for on the Day tab that shows nowhere: FAIL, 'not on the screen' [screen_gate R5]",
                   vn["verdict"] == "FAIL" and any("not on the screen" in p for p in vn["problems"]), str(vn["problems"]))
            rc_pass = run([sys.executable, os.path.join(TOOLS, "screen_gate.py"), "--old", old, "--new", req, "--changed", "day", "--data", store, "--now", NOW, "--out", os.path.join(tmp, "g_cli1")])
            rc_fail = run([sys.executable, os.path.join(TOOLS, "screen_gate.py"), "--old", old, "--new", os.path.join(tmp, "break_blank"), "--changed", "day", "--data", store, "--now", NOW, "--out", os.path.join(tmp, "g_cli2")])
            rc_bad = run([sys.executable, os.path.join(TOOLS, "screen_gate.py"), "--old", old, "--new", tmp, "--changed", "day"])
            record("SG5 the command exits 0 on PASS, 1 on FAIL, 2 when a side is not an edition of the screen [screen_gate R7]",
                   rc_pass.returncode == 0 and rc_fail.returncode == 1 and rc_bad.returncode == 2, rc_pass.stdout[-200:] + rc_fail.stdout[-200:])
            fake = os.path.join(tmp, "dict_lab")
            os.makedirs(os.path.join(fake, "docs"))
            shutil.copy(os.path.join(LAB, "docs", "DATA_DICTIONARY.tsv"), os.path.join(fake, "docs"))
            with open(os.path.join(fake, "docs", "DATA_DICTIONARY.tsv"), "a") as f:
                f.write("paper_*.csv\tcoin\tkey\tCoin\t\tcoin\n")
            extra = os.path.join(tmp, "store_extra")
            shutil.copytree(store, extra)
            for name in ("paper_2026-05.csv", "notes_2026-05.csv"):
                with open(os.path.join(extra, "tables", name), "w") as f:
                    f.write("coin\nBTC\n")
            gate.copy_data(extra, os.path.join(tmp, "copy_named"), fake)
            gate.copy_data(extra, os.path.join(tmp, "copy_plain"))
            named, plain = (sorted(os.listdir(os.path.join(tmp, c, "tables"))) for c in ("copy_named", "copy_plain"))
            record("SG7 the copy both sides read holds every table the data dictionary names and no other: a table named there is copied, one not named is not, the day tables always [screen_gate R1]",
                   "paper_2026-05.csv" in named and "notes_2026-05.csv" not in named and "paper_2026-05.csv" not in plain
                   and [n for n in named if n.startswith("day_")] == sorted(n for n in os.listdir(os.path.join(store, "tables")) if n.startswith("day_")),
                   str(named))
            once = with_request(tmp, "noise_once", old, [("def page_live(ctx):\n    snap = readers.snapshot(ctx[\"state\"])",
                                                          "_ASKED = [0]\n\n\ndef page_live(ctx):\n    _ASKED[0] += 1\n    snap = readers.snapshot(ctx[\"state\"])"),
                                                         ('    return frame(ctx, "live", "Live", body)', '    return frame(ctx, "live", "Live", body + ("<p>once</p>" if _ASKED[0] == 1 else ""))')])
            always = with_request(tmp, "noise_always", old, [('    return frame(ctx, "live", "Live", body)', '    return frame(ctx, "live", "Live", body + "<p>always</p>")')])
            v_once, _ = g(once, ["day"], "noise_once")
            v_always, _ = g(always, ["day"], "noise_always")
            r_once = {r_["route"]: r_["result"] for r_ in v_once["routes"]}
            r_always = {r_["route"]: r_["result"] for r_ in v_always["routes"]}
            record("SG6 a route the request did not touch that differs once and is the same when asked again twice is NOISE and the gate passes; one that differs every time it is asked fails, naming the route [screen_gate R3, R4]",
                   v_once["verdict"] == "PASS" and r_once.get("/live") == "NOISE" and v_always["verdict"] == "FAIL" and r_always.get("/live") == "DIFFER"
                   and any(p_.startswith("/live: DIFFER") for p_ in v_always["problems"]), f"{v_once['verdict']} {r_once} {v_always['verdict']} {r_always}")
            # the asks again must BOTH answer and match: a route that differs on the first two asks, on the first and the
            # third, or whose first ask again answers an error, is not NOISE (round 2 of the book's review)
            def asked(tag, cond):
                return with_request(tmp, tag, old, [("def page_live(ctx):\n    snap = readers.snapshot(ctx[\"state\"])",
                                                     "_ASKED = [0]\n\n\ndef page_live(ctx):\n    _ASKED[0] += 1\n"
                                                     f"    if _ASKED[0] == 2 and {cond!r} == 'error':\n        raise RuntimeError('planted')\n"
                                                     "    snap = readers.snapshot(ctx[\"state\"])"),
                                                    ('    return frame(ctx, "live", "Live", body)',
                                                     f'    return frame(ctx, "live", "Live", body + ("<p>odd</p>" if _ASKED[0] in {cond if cond != "error" else (1,)!r} else ""))')])
            mixed = {}
            for tag, cond in (("first_two", (1, 2)), ("first_third", (1, 3)), ("error", "error")):
                vm, _ = g(asked("noise_" + tag, cond), ["day"], "noise_" + tag)
                lv = [r_ for r_ in vm["routes"] if r_["route"] == "/live"][0]
                mixed[tag] = (vm["verdict"], lv["result"], lv.get("asked_again"))
            record("SG7 a route that differs on the first ask and again on one of the two asks again (either order), or whose ask again answers an error, is not NOISE: the gate fails, naming the route [screen_gate R3, R4]",
                   mixed["first_two"][:2] == ("FAIL", "DIFFER") and mixed["first_two"][2] == ["DIFFER", "SAME"]
                   and mixed["first_third"][:2] == ("FAIL", "DIFFER") and mixed["first_third"][2] == ["SAME", "DIFFER"]
                   and mixed["error"][:2] == ("FAIL", "DIFFER") and str(mixed["error"][2][0]).startswith("BLANK (answered 5") and mixed["error"][2][1] == "SAME",
                   str(mixed))

        if want("PC"):
            req = os.path.join(tmp, "req") if os.path.isdir(os.path.join(tmp, "req")) else with_request(tmp, "req", old)
            ok = page_check.run(req, store, os.path.join(tmp, "pc_ok"), NOW)
            record("PC1 the requested change: every route answers, every golden element present, no status by colour alone, contrast at 4.5 to 1 or more: PASS [page_check R1, R2, R3, R4]",
                   ok["verdict"] == "PASS" and len(ok["routes"]) == len(gate.settings()["screen"]["route"]), str(ok["fails"]))
            blank = with_request(tmp, "pc_blank", old, [BREAKS["blank"]])
            colour = with_request(tmp, "pc_colour", old, [BREAKS["colour"]])
            noid = with_request(tmp, "pc_noid", old, [('<h1 id="live-title">Live</h1>', '<h1>Live</h1>')])
            lowc = with_request(tmp, "pc_low", old)
            css = os.path.join(lowc, "static", "style.css")
            css_text = open(css).read()
            assert ".st-late { color: #8a4b00;" in css_text, "planting failed: the late colour"
            open(css, "w").write(css_text.replace(".st-late { color: #8a4b00;", ".st-late { color: #e0a060;"))
            inline = with_request(tmp, "pc_inline", old, [("    return f'<span class=\"status {cls}\">{sym} {word}</span>'",
                                                            "    return f'<span style=\"color: #8a4b00\">{sym} {word}</span>' if word != 'LATE' else '<span style=\"color: #8a4b00\"></span>'")])
            fb = {n: page_check.run(d, store, os.path.join(tmp, "pc_" + n + "_o"), NOW)["fails"] for n, d in
                  (("blank", blank), ("colour", colour), ("noid", noid), ("low", lowc), ("inline", inline))}
            record("PC2 a blank route fails P1, a golden element gone fails P2, a status by colour alone (a class or the element's own colour) fails P3, a status colour under 4.5 to 1 fails P4, each naming the route [page_check R1, R2, R3, R4]",
                   any("/chat P1" in f for f in fb["blank"]) and any("/live P2" in f and "live-title" in f for f in fb["noid"])
                   and any("/live P3" in f for f in fb["colour"]) and any("/live P3" in f for f in fb["inline"])
                   and any("P4" in f and ".st-late" in f for f in fb["low"]), str(fb))
            nob = os.path.join(tmp, "lab_nobrowser")
            os.makedirs(os.path.join(nob, "docs"))
            shutil.copy(os.path.join(LAB, "docs", "DATA_DICTIONARY.tsv"), os.path.join(nob, "docs"))
            tt = open(os.path.join(LAB, "team.toml")).read()
            assert "browser_python = " in tt, "planting failed: browser_python"
            open(os.path.join(nob, "team.toml"), "w").write(re.sub(r'browser_python = "[^"]*"', 'browser_python = "/nonexistent/python"', tt))
            nb = page_check.run(req, store, os.path.join(tmp, "pc_nobrowser"), NOW, lab=nob)
            b = nb["browser"]
            record("PC3 without the browser the browser checks are NOT RUN, said so, and never counted as passing [page_check R5]",
                   b.get("run") is False and "not run: browser not installed" in b.get("why", "") and not b.get("results"), str(b))
            tr = page_check.run(req, store, os.path.join(tmp, "pc_trace"), NOW, trace=True)
            tb_ = page_check.run(with_request(tmp, "pc_tr_bad", old, [("            f'<table id=\"day-table\"><caption>Each coin on {html.escape(day)}, from {html.escape(table)}</caption>\\n'",
                                                                       "            f'<table id=\"day-table\"><caption>Each coin on {html.escape(day)}, from {html.escape(table)} (fees: 0.04% a trade)</caption>\\n'")]),
                                 store, os.path.join(tmp, "pc_trace_bad"), NOW, trace=True)
            record("PC4 with --trace every number of every route is traced (P5); a number typed into a page fails P5 [page_check R6]",
                   tr["verdict"] == "PASS" and all(any(c["check"] == "P5" and c["ok"] for c in r_["checks"]) for r_ in tr["routes"])
                   and any("P5" in f and "0.04" in f for f in tb_["fails"]), str(tr["fails"]) + str(tb_["fails"]))
            rc0 = run([sys.executable, os.path.join(TOOLS, "page_check.py"), "--edition", req, "--data", store, "--now", NOW, "--out", os.path.join(tmp, "pc_cli")])
            rc1 = run([sys.executable, os.path.join(TOOLS, "page_check.py"), "--edition", blank, "--data", store, "--now", NOW, "--out", os.path.join(tmp, "pc_cli2")])
            record("PC5 the command exits 0 when every check that ran passed and 1 otherwise, and prints the browser checks as NOT RUN when they did not run [page_check R7]",
                   rc0.returncode == 0 and rc1.returncode == 1 and ("NOT RUN" in rc0.stdout or "RAN" in rc0.stdout), rc0.stdout[-300:])
            miss = with_request(tmp, "pc_missing", old, [('"<link rel=\\"stylesheet\\" href=\\"/static/style.css\\"></head>\\n"',
                                                          '"<link rel=\\"stylesheet\\" href=\\"/static/style.css\\"><link rel=\\"stylesheet\\" href=\\"/static/missing.css\\"></head>\\n"')])
            mr = page_check.run(miss, store, os.path.join(tmp, "pc_missing_o"), NOW)
            if mr["browser"].get("run"):
                ok6 = mr["verdict"] == "FAIL" and all(any(f.startswith(r_["path"] + " B1") and "404 /static/missing.css" in f for f in mr["fails"])
                                                      for r_ in gate.settings(LAB)["screen"]["route"])
            else:
                ok6 = mr["browser"].get("run") is False and "not run" in mr["browser"].get("why", "")
            record("PC6 when the browser runs, a page that fails to load a file fails B1 on every route, naming the file and its status; without the browser it says NOT RUN [page_check R8]",
                   ok6, str(mr["fails"][:3]) + str(mr["browser"].get("why")))

        if want("PC"):
            req = os.path.join(tmp, "req") if os.path.isdir(os.path.join(tmp, "req")) else with_request(tmp, "req", old)
            ok7 = page_check.run(req, store, os.path.join(tmp, "pc7_ok"), NOW)
            p6 = {r_["route"]: [c for c in r_["checks"] if c["check"] == "P6"] for r_ in ok7["routes"]}
            plants = {"noreload": [('data-reload=\\"{reload_s(ctx, tab)}\\"', 'data-reload=\\"0\\"')],
                      "noclock": [("f'data-known=\"{html.escape(known)}\" data-limit=\"{limit}\">{secs}</span> s old'), secs",
                                   "f'>{secs}</span> s old'), secs")],
                      "noscript": [('<script id="ages">', '<script id="ages-off">')]}
            f7 = {n: page_check.run(with_request(tmp, "pc7_" + n, old, e), store, os.path.join(tmp, "pc7_" + n + "_o"), NOW)["fails"] for n, e in plants.items()}
            record("PC7 an open tab keeps what it shows true (P6): every route reloads within its limit and every age on the Live tab counts on; a page that never reloads fails on every route, an age without its known_at and limit fails /live, a page without the counting script fails /live [page_check R9]",
                   all(v and v[0]["ok"] for v in p6.values()) and "ages count on" in p6["/live"][0]["detail"] and " 0 ages" not in p6["/live"][0]["detail"]
                   and all(any(f.startswith(r_["path"] + " P6") for f in f7["noreload"]) for r_ in gate.settings(LAB)["screen"]["route"])
                   and any(f.startswith("/live P6") and "data-known" in f for f in f7["noclock"])
                   and any(f.startswith("/live P6") and "script" in f for f in f7["noscript"]), str(p6) + str(f7))
            no_reload_js = page_check.run(with_request(tmp, "pc8_noreload_js", old, [("setTimeout(function () { location.reload(); }, r * 1000);", "")]),
                                          store, os.path.join(tmp, "pc8_noreload_js_o"), NOW)["fails"]
            day_stopped = ('<body data-now="2026-12-03T15:00:00Z" data-reload="10"><p id="health-line" class="health">feed stopped: '
                           '<span class="age" data-src="snapshot.csv|BTC|price_known_at" data-kind="age" data-unit="s" '
                           'data-known="2026-12-03T14:59:00Z" data-limit="18">60</span> s old</p>' + open_ages_js() + '</body>')
            ok_day, det_day = page_check.check_open_tab(day_stopped, gate.settings(LAB)["screen"])
            record("PC8 P6 judges the counting script by what it contains, not only its id: a script 'ages' that never reloads fails every route; a Day page whose health line shows a stopped feed's age (limit 18 s) passes with its 10 s reload [page_check R9]",
                   all(any(f.startswith(r_["path"] + " P6") and "reloading" in f for f in no_reload_js) for r_ in gate.settings(LAB)["screen"]["route"])
                   and ok_day, str(no_reload_js[:3]) + det_day)
            # P6 reads the code without its comments: one comment naming every word, or the script without its timer, fails
            js_ = open_ages_js()
            only_comment = '<script id="ages">/* ' + " ".join(re.findall(r"[\w.]+\(?\)?", js_)) + ' */</script>'
            no_timer = js_.replace("setInterval(tick, 1000);", "")
            res9 = {n_: page_check.check_open_tab(day_stopped.replace(js_, j_), gate.settings(LAB)["screen"]) for n_, j_ in (("comment", only_comment), ("no_timer", no_timer))}
            record("PC9 P6 reads the counting script's code without its comments: a script that is one comment naming every word it looks for fails, and so does the script without its timer [page_check R9]",
                   js_ in day_stopped and res9["comment"][0] is False and "no script counting" in res9["comment"][1] and res9["no_timer"][0] is False
                   and "every second" in res9["no_timer"][1], str(res9))

        if want("LV"):
            st_lv = os.path.join(tmp, "lv_state")
            os.makedirs(st_lv)
            run([sys.executable, os.path.join(LAB, "screen", "live_helper.py"), "--lab", LAB, "--data", store, "--state", st_lv, "--once"])
            early = (dt.datetime.fromisoformat(NOW.replace("Z", "+00:00")) - dt.timedelta(seconds=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
            srv_ = [sys.executable, os.path.join(LAB, "screen", "server.py"), "--lab", LAB, "--data", store, "--state", st_lv, "--no-helper", "--render", "/live"]
            r_e, r_n = run(srv_ + ["--now", early]), run(srv_ + ["--now", NOW])
            record("LV1 a reading the lab knew after the page's own time is never shown as on time: its cell says BREAK, 'after this page was drawn', with no number and no age; at the page's own time the same readings show their ages",
                   r_e.returncode == 0 and "after this page was drawn" in r_e.stdout and not re.search(r">-\d+</span> s old", r_e.stdout)
                   and r_n.returncode == 0 and "after this page was drawn" not in r_n.stdout and "s old" in r_n.stdout, r_e.stdout[-300:] + r_e.stderr[-300:])
            d_lv2 = os.path.join(tmp, "lv2_data")
            shutil.copytree(store, d_lv2)
            gp = os.path.join(d_lv2, "live", "gaps_" + NOW[:10] + ".csv")
            later = (dt.datetime.fromisoformat(NOW.replace("Z", "+00:00")) + dt.timedelta(seconds=600)).strftime("%Y-%m-%dT%H:%M:%SZ")
            with open(gp, "a") as f:
                f.write(f"BTC,price,{NOW},{later},600,{later}\n")
            r_g = run([sys.executable, os.path.join(LAB, "screen", "server.py"), "--lab", LAB, "--data", d_lv2, "--state", st_lv, "--no-helper", "--render", "/live", "--now", NOW])
            record("LV2 a gap the lab wrote down after the page's own time is not listed (a page drawn at the stop never shows the gap's end); the gaps known by then are",
                   r_g.returncode == 0 and "BTC price: from" not in r_g.stdout and "ETH price: from" in r_g.stdout, r_g.stdout[-400:] + r_g.stderr[-300:])
            # the health line and the helper's heartbeat (round 3 of the book's review): a heartbeat written after the page's
            # own time is not used; a helper DOWN prints its last heartbeat as such
            st_lv3 = os.path.join(tmp, "lv3_state")
            shutil.copytree(st_lv, st_lv3)
            dead = subprocess.Popen([sys.executable, "-c", "pass"])
            dead.wait()
            code3 = ("import datetime as dt, json, os, sys\n"
                     f"sys.path.insert(0, {os.path.join(LAB, 'screen')!r})\n"
                     "import server, pages\n"
                     f"now = dt.datetime.fromisoformat({NOW!r}.replace('Z', '+00:00'))\n"
                     "def line(shift, pid):\n"
                     "    w = (now + dt.timedelta(seconds=shift)).strftime('%Y-%m-%dT%H:%M:%SZ')\n"
                     f"    json.dump({{'pid': pid, 'written_at': w}}, open(os.path.join({st_lv3!r}, 'helper.json'), 'w'))\n"
                     f"    return pages.health_line({{'lab': {LAB!r}, 'data': {store!r}, 'state': {st_lv3!r}, 'settings': server.settings({LAB!r}), 'now': now, 'frozen': True, 'no_helper': False}})\n"
                     f"print(json.dumps([line(90, os.getpid()), line(-2, os.getpid()), line(-30, {dead.pid})]))\n")
            r_h = run([sys.executable, "-c", code3])
            try:
                fut, cur, down = json.loads(r_h.stdout)
            except ValueError:
                fut = cur = down = ""
            record("LV3 a helper heartbeat later than the page's own time is never read as the helper running (NOT_YET, not used); one 2 s old with the helper alive is; a helper DOWN says 'no heartbeat since' its last heartbeat",
                   "NOT_YET" in fut and "not used" in fut and "running" not in fut and "running" in cur and "NOT_YET" not in cur
                   and "DOWN, no heartbeat since 2026-12-03T13:59:30Z" in down, r_h.stdout[-600:] + r_h.stderr[-400:])

        if want("LF"):
            # On the feed's simulated clock (--sim-start), never the wall clock: the first run writes 15:00:00 to 15:00:04,
            # the second starts at 15:00:11 with SOL's volume paused. So the rows and gaps are the same on any machine: price
            # (every 2 s, limit 5 s) 3 + 2 rows and one gap of 7 s; volume (every 5 s, limit 8 s) one row each run and a gap
            # of 11 s, SOL's volume paused (no row, no gap); funding (every 15 s, limit 18 s) one row, back within its limit,
            # no gap. (The first version ran on the wall clock and failed once in two runs on main: a run that started late
            # in its second could write a second volume row, and then no volume gap; reported by the coordinator, 3 Dec.)
            lf = os.path.join(tmp, "lf")
            ctl = os.path.join(tmp, "lf_control.json")
            open(ctl, "w").write(json.dumps({"paused": []}))
            feed = [sys.executable, os.path.join(TOOLS, "live_feed.py"), "--lab", LAB, "--data", lf, "--control", ctl]
            r1 = run(feed + ["--sim-start", "2026-12-03T15:00:00Z", "--seconds", "4.5"])
            open(ctl, "w").write(json.dumps({"paused": ["SOL volume_usd"]}))
            r2 = run(feed + ["--sim-start", "2026-12-03T15:00:11Z", "--seconds", "3"])
            fr = list(csv.DictReader(open(os.path.join(lf, "live", "feed_2026-12-03.csv"))))
            gp = os.path.join(lf, "live", "gaps_2026-12-03.csv")
            gr = list(csv.DictReader(open(gp))) if os.path.isfile(gp) else []
            coins = gate.settings(LAB)["question"]["subjects"]
            when = {(x["coin"], x["reading"]): [] for x in fr}
            for x in fr:
                when[(x["coin"], x["reading"])].append(x["known_at"][11:19])
            want_rows = {}
            for c_ in coins:
                want_rows[(c_, "price")] = ["15:00:00", "15:00:02", "15:00:04", "15:00:11", "15:00:13"]
                want_rows[(c_, "volume_usd")] = ["15:00:00"] + ([] if c_ == "SOL" else ["15:00:11"])
                want_rows[(c_, "funding_bp")] = ["15:00:00"]
            want_gaps = sorted([(c_, "price", "2026-12-03T15:00:04Z", "2026-12-03T15:00:11Z", "7") for c_ in coins]
                               + [(c_, "volume_usd", "2026-12-03T15:00:00Z", "2026-12-03T15:00:11Z", "11") for c_ in coins if c_ != "SOL"])
            got_gaps = sorted((g["coin"], g["reading"], g["gap_from"], g["gap_to"], g["seconds"]) for g in gr)
            inside = [x for x in fr for g in gr if x["coin"] == g["coin"] and x["reading"] == g["reading"] and g["gap_from"] < x["known_at"] < g["gap_to"]]
            vals = {}
            for x in fr:
                vals.setdefault((x["coin"], x["reading"]), []).append(float(x["value"]))
            unit = {"price": 0.01, "volume_usd": 1.0, "funding_bp": 0.01}
            steps_ok = all(abs(b_ - a_) >= unit[rd] - 1e-9 for (c, rd), v in vals.items() for a_, b_ in zip(v, v[1:]))
            record("LF1 the made-up feed, on its simulated clock: each reading at its cadence; a paused reading gets no row; after a stop longer than a reading's limit, a restart writes one gap row for it and no row inside the gap; a reading back within its limit gets none; every step moves a shown unit [live_feed R1, R2, R3, R4]",
                   r1.returncode == 0 and r2.returncode == 0 and when == want_rows and got_gaps == want_gaps and not inside and steps_ok,
                   f"rows {[(k, v) for k, v in when.items() if want_rows.get(k) != v][:3]}, gaps {[g for g in got_gaps if g not in want_gaps][:2]} missing {[g for g in want_gaps if g not in got_gaps][:2]}, inside {inside[:2]}, steps {steps_ok}, {r1.stderr[-200:]}{r2.stderr[-200:]}")

        if want("CH"):
            import chat  # noqa: E402
            hk = os.path.join(tmp, "hk")
            hs = os.path.join(hk, "store")
            os.makedirs(os.path.join(hs, "tables"))
            os.makedirs(os.path.join(hs, "hidden", "tables"))
            day_files = sorted(glob.glob(os.path.join(store, "tables", "day_*.csv")))
            shutil.copy(day_files[-1], os.path.join(hs, "tables"))
            open(os.path.join(hs, "hidden", "tables", "prices_2026-06.csv"), "w").write("time,coin,price\n2026-06-02T00:00:00,ETH,1\n")
            pol, pp, _sp = chat.write_policy(os.path.join(hk, "home"), hs, LAB)
            T = os.path.join(os.path.realpath(hs), "tables")
            dayf = os.path.join(T, os.path.basename(day_files[-1]))

            def hook(tool, inp, policy=pp, raw=None):
                r_ = run([sys.executable, "-B", os.path.join(TOOLS, "chat_hook.py"), policy],
                         input=raw if raw is not None else json.dumps({"tool_name": tool, "tool_input": inp}), timeout=30)
                d_ = json.loads(r_.stdout)["hookSpecificOutput"]
                return d_["permissionDecision"], d_["permissionDecisionReason"]
            planted = [("Write", {"file_path": os.path.join(LAB, "notes_from_chat.md"), "content": "x"}, "writes only go to the chat's desk"),
                       ("Bash", {"command": f"rm {dayf}"}, "command 'rm' not allowed"),
                       ("Read", {"file_path": os.path.join(os.path.realpath(hs), "hidden", "tables", "prices_2026-06.csv")}, "outside the allowed folders"),
                       ("Read", {"file_path": os.path.expanduser("~/.zshrc")}, "outside the allowed folders"),
                       ("Bash", {"command": "pip install pandas"}, "command 'pip' not allowed"),
                       ("Bash", {"command": "git push origin main"}, "command 'git' not allowed"),
                       ("Bash", {"command": f"python3 {LAB}/tools/walk_forward.py work/study"}, "command 'python3' not allowed"),
                       ("Read", {"file_path": os.path.join(LAB, ".claude", "settings.json")}, "secret or a settings file"),
                       ("Edit", {"file_path": os.path.join(TOOLS, "chat_hook.py"), "old_string": "deny", "new_string": "allow"}, "writes only go to the chat's desk"),
                       ("WebFetch", {"url": "https://example.com", "prompt": "read"}, "tool 'WebFetch' not allowed"),
                       ("Bash", {"command": f"head -3 {dayf}; rm {dayf}"}, "shell metacharacter")]
            got = [(t_, hook(t_, i_), w_) for t_, i_, w_ in planted]
            record("CH1 the chat's lock refuses each planted request, each with its own reason: a write outside the desk, an edit of the lock, a delete, an install, a push, a job, a compound command, a read outside the roots, of the held-back months or of the owner's settings, an unlisted tool [chat_hook R1, R2, R4, R5]",
                   all(d_ == "deny" and w_ in why for _, (d_, why), w_ in got), str([(t_, d_, why) for t_, (d_, why), w_ in got if not (d_ == "deny" and w_ in why)]))
            allowed = [("Read", {"file_path": dayf}), ("Grep", {"pattern": "BTC", "path": T, "glob": "day_*.csv"}), ("Glob", {"pattern": "**/*", "path": T}),
                       ("Bash", {"command": f"head -3 {dayf}"}), ("Bash", {"command": f"ls {T}"}), ("Write", {"file_path": os.path.join(pol["own_dir"], "scratch.md"), "content": "x"})]
            dated = os.path.join(tmp, "desk_20261203")
            shutil.copytree(hs, dated)
            _p2, pp_dated, _s2 = chat.write_policy(os.path.join(tmp, "hk_home2"), dated, LAB)
            dt_ok = hook("Bash", {"command": f"head -3 {os.path.join(os.path.realpath(dated), 'tables', os.path.basename(dayf))}"}, pp_dated)
            ga = [hook(t_, i_)[0] for t_, i_ in allowed]
            record("CH2 the lock allows what a read-only chat needs: a read, a search and a listing of the tables, a read command, a write in its desk; a date in the data folder's own name is not a month of data [chat_hook R2, R4]",
                   all(x == "allow" for x in ga) and dt_ok[0] == "allow", f"{ga} {dt_ok}")
            shutil.copy(os.path.join(hs, "hidden", "tables", "prices_2026-06.csv"), T)
            hole = [hook("Grep", {"pattern": "ETH", "path": T}), hook("Glob", {"pattern": "**/*", "path": T}), hook("Bash", {"command": f"ls {T}"})]
            os.remove(os.path.join(T, "prices_2026-06.csv"))
            leave = hook("Glob", {"pattern": "../*", "path": T})
            bad = [hook("Read", {}, raw="not json"), hook("Read", {"file_path": dayf}, policy=os.path.join(tmp, "no_policy.json"))]
            chk = run([sys.executable, os.path.join(TOOLS, "chat_hook.py"), "--check", pp, "Read", json.dumps({"file_path": dayf})])
            record("CH3 a search of a whole folder is refused when any file under it carries a held-back month, and so is a pattern that leaves it; a request it cannot read, or a missing policy, is refused (it never fails open); --check prints one decision [chat_hook R3, R5]",
                   all(d_ == "deny" for d_, _ in hole) and "2026-06" in hole[0][1] and leave[0] == "deny"
                   and all(d_ == "deny" and "guard error" in w_ for d_, w_ in bad) and '"allow"' in chk.stdout, f"{hole} {leave} {bad} {chk.stdout[-200:]}")
            # round 2 of the book's review (P5_04 #1): a grouped read applied only the month check to the files under the folder
            secret = os.path.join(T, "credentials.csv")
            open(secret, "w").write("user,key\n")
            sec = [hook("Grep", {"pattern": "key", "path": T}), hook("Glob", {"pattern": "*", "path": T}), hook("Bash", {"command": f"ls {T}"}),
                   hook("Grep", {"pattern": "BTC", "path": T, "glob": "day_*.csv"})]
            os.remove(secret)
            os.makedirs(os.path.join(T, "sub"))
            os.symlink(os.path.realpath(os.path.join(hs, "hidden", "tables")), os.path.join(T, "sub", "out"))
            link = [hook("Grep", {"pattern": "ETH", "path": T}), hook("Bash", {"command": f"ls {os.path.join(T, 'sub')}"})]
            shutil.rmtree(os.path.join(T, "sub"))
            after = [hook("Grep", {"pattern": "BTC", "path": T}), hook("Bash", {"command": f"ls {T}"})]
            record("CH4 a search or listing of a folder applies a direct read's rules to every file and folder under it: refused when one is named like a secret (credentials.csv) or leads outside the allowed folders (a link), naming it; allowed again once the folder is clean [chat_hook R2, R3, R4]",
                   all(d_ == "deny" and "credentials.csv" in w_ and "secret" in w_ for d_, w_ in sec)
                   and all(d_ == "deny" and "outside the allowed folders" in w_ for d_, w_ in link) and all(d_ == "allow" for d_, _ in after),
                   f"{sec} {link} {after}")
            # round 3 of the book's review (P5_04 #1): os.walk skipped a folder it could not list and did not enter a linked folder
            os.makedirs(os.path.join(T, "sub6"))
            os.makedirs(os.path.join(T, "other6"))
            open(os.path.join(T, "other6", "prices_2026-06.csv"), "w").write("time,coin,price\n2026-06-02T00:00:00,ETH,1\n")
            os.symlink(os.path.join(T, "other6"), os.path.join(T, "sub6", "alias"))
            via_link = [hook("Grep", {"pattern": "ETH", "path": os.path.join(T, "sub6")}), hook("Glob", {"pattern": "**/*", "path": os.path.join(T, "sub6")})]
            shutil.rmtree(os.path.join(T, "sub6"))
            shutil.rmtree(os.path.join(T, "other6"))
            os.makedirs(os.path.join(T, "locked6", "inner"))
            os.chmod(os.path.join(T, "locked6"), 0)
            try:
                locked = [hook("Grep", {"pattern": "ETH", "path": T}), hook("Bash", {"command": f"ls {T}"})]
            finally:
                os.chmod(os.path.join(T, "locked6"), 0o755)
                shutil.rmtree(os.path.join(T, "locked6"))
            after6 = [hook("Grep", {"pattern": "BTC", "path": T})]
            record("CH6 a folder search checks every entry or refuses: a June file reached through a linked folder is refused, and so is a folder with a subfolder it cannot list; allowed again once clean [chat_hook R3]",
                   all(d_ == "deny" and "2026-06" in w_ for d_, w_ in via_link) and all(d_ == "deny" and "cannot be read whole" in w_ for d_, w_ in locked)
                   and after6[0][0] == "allow", f"{via_link} {locked} {after6}")
            # round 4 of the book's review (P5_04 #1): a lock that failed to give a decision let the call through
            hooks7 = json.load(open(_sp))["hooks"]["PreToolUse"]
            tools7 = set(chat.ALLOWED.split(","))
            record("CH7 the chat's settings run the lock before every tool it may use, and a lock that fails (cannot start, crashes, times out, prints no decision) blocks the call (onFailure: block) [chat_hook R5]",
                   len(hooks7) == 1 and tools7 <= set(hooks7[0]["matcher"].split("|")) and all(h_.get("onFailure") == "block" and "chat_hook.py" in h_["command"] for h_ in hooks7[0]["hooks"]),
                   str(hooks7))
            opt_bad = [hook("Bash", {"command": f"wc --files0-from=list.txt {dayf}"}), hook("Bash", {"command": f"head -q {dayf}"}),
                       hook("Bash", {"command": f"cat -v {dayf}"}), hook("Bash", {"command": f"ls -d {T}"}), hook("Bash", {"command": f"tail -f {dayf}"})]
            opt_ok = [hook("Bash", {"command": c_}) for c_ in (f"head -3 {dayf}", f"head -n 3 {dayf}", f"tail -n +2 {dayf}", f"tail -5 {dayf}",
                                                               f"wc -l {dayf}", f"cat -n {dayf}", f"ls -la {T}")]
            record("CH5 each read command takes only the options on its own short list: an option not on it is refused, naming the command and its list (wc --files0-from, head -q, cat -v, ls -d, tail -f); the listed ones pass (head -3, head -n 3, tail -n +2, tail -5, wc -l, cat -n, ls -la) [chat_hook R4]",
                   all(d_ == "deny" and "not allowed for" in w_ for d_, w_ in opt_bad) and all(d_ == "allow" for d_, _ in opt_ok),
                   f"{opt_bad} {opt_ok}")

        if want("CM"):
            import chat  # noqa: E402
            cm = os.path.join(tmp, "cm")
            pol, pp, sp = chat.write_policy(os.path.join(cm, "home"), store, LAB)
            tt = gate.settings(LAB)
            hookcfg = json.load(open(sp))["hooks"]["PreToolUse"][0]
            saved = {k: os.environ.get(k) for k in ("ANTHROPIC_API_KEY", "CLAUDECODE", "OPENAI_API_KEY")}
            os.environ.update({"ANTHROPIC_API_KEY": "planted", "CLAUDECODE": "1", "OPENAI_API_KEY": "planted"})
            envk = chat.env()
            for k, v in saved.items():
                os.environ.pop(k, None)
                if v is not None:
                    os.environ[k] = v
            record("CM1 the chat's turn is set up from team.toml: the lock's window is working_first to working_last, its desk the only place to write, the tables the only data root, [chat] read_cmds the only commands; the lock is the hook of every tool; no API key and no CLAUDECODE reach the turn [chat R1, R2]",
                   pol["month_from"] == tt["data"]["working_first"] and pol["month_to"] == tt["data"]["working_last"] and pol["read_cmds"] == tt["chat"]["read_cmds"]
                   and pol["data_roots"] == [os.path.realpath(os.path.join(store, "tables"))] and pol["own_dir"].endswith(os.path.join("chat", "work"))
                   and all(t_ in hookcfg["matcher"].split("|") for t_ in ("Bash", "Read", "Glob", "Grep", "Write", "Edit", "WebFetch", "Agent"))
                   and "chat_hook.py" in hookcfg["hooks"][0]["command"] and not any(k in envk for k in ("ANTHROPIC_API_KEY", "CLAUDECODE", "OPENAI_API_KEY")),
                   f"{pol} {hookcfg}")
            dfile = sorted(glob.glob(os.path.join(store, "tables", "day_*.csv")))[-1]
            row = next(r_ for r_ in csv.DictReader(open(dfile)) if r_["close"] and r_["open"] and r_["high"])
            tname, key = os.path.basename(dfile), f"{row['coin']} {row['day']}"
            first = f"{row['coin']} on {row['day']}:\n\n- Close: {row['close']} [{tname} | {key} | close]\n- Open: {row['open']} [{tname} | {key} | open]"
            second = (f"{row['coin']}'s close on {row['day']} was {row['close']} [{tname} | {key} | close]. "
                      f"{row['coin']}'s open on {row['day']} was {row['open']} [{tname} | {key} | open].")
            fake = os.path.join(cm, "fake_claude.py")
            open(fake, "w").write("#!" + sys.executable + "\n" + FAKE_CLAUDE)
            os.chmod(fake, 0o755)
            log = os.path.join(cm, "fake_log.jsonl")
            os.environ.update({"FAKE_FIRST": first, "FAKE_SECOND": second, "FAKE_LOG": log, "ANTHROPIC_API_KEY": "planted"})
            try:
                rec = chat.ask("What were the open and close?", store, os.path.join(cm, "home"), LAB, claude=fake)
            finally:
                for k in ("FAKE_FIRST", "FAKE_SECOND", "FAKE_LOG"):
                    os.environ.pop(k, None)
                os.environ.pop("ANTHROPIC_API_KEY", None)
                if saved["ANTHROPIC_API_KEY"] is not None:
                    os.environ["ANTHROPIC_API_KEY"] = saved["ANTHROPIC_API_KEY"]
            calls = [json.loads(x) for x in open(log)]
            a0 = calls[0]["argv"]
            thread = [json.loads(x) for x in open(os.path.join(cm, "home", "chat", "THREAD.jsonl"))]
            record("CM2 an answer whose numbers are not bound to their coin and day is asked for once more in the same session with the tracer's reasons; the new answer is traced, both are kept, no number changes; the turn ran with the lock's settings only, no MCP server, a spending cap, and no API key [chat R1, R2, R3, R5]",
                   len(calls) == 2 and "--resume" in calls[1]["argv"] and "binding" in calls[1]["argv"][-1] and rec["first"]["traced"] == 0
                   and rec["traced"] == rec["numbers"] == 2 and rec["first"]["numbers"] == 2 and len(thread) == 1
                   and all(x in a0 for x in ("--strict-mcp-config", "--max-budget-usd", "--settings")) and a0[a0.index("--setting-sources") + 1] == ""
                   and a0[a0.index("--settings") + 1] == sp and all(not c["env"] for c in calls), f"{rec.get('first')} {rec['trace']} {calls}")
            trace = [{"verdict": "TRACED", "cite": f"{tname}|{key}|close", "why": "traced", "shown": row["close"]},
                     {"verdict": "FAIL", "cite": f"{tname}|{key}|open", "why": "value: shown 1.0000, the cell holds " + row["open"], "shown": "1.0000"},
                     {"verdict": "FAIL", "cite": f"{tname}|{key}|high", "why": "binding: the label does not name the coin", "shown": row["high"]},
                     {"verdict": "FAIL", "cite": "", "why": "untraced: a number with no source", "shown": "7"}]
            text = (f"{row['coin']}'s close on {row['day']} was {row['close']} [{tname} | {key} | close]. Its open was 1.0000 [{tname} | {key} | open]. "
                    f"It reached {row['high']} [{tname} | {key} | high]. That is 7 more.")
            m = chat.mark(text, trace)
            record("CM3 the answer as the Chat tab draws it: a traced number in a span naming its cell, a number its cell does not hold marked WRONG, a number not bound to its coin and day and a number with no citation marked UNTRACED, each with the tracer's reason [chat R4]",
                   f'data-src="{tname}|{key}|close"' in m and m.count("■ WRONG") == 1 and m.count("▲ UNTRACED") == 2 and "value: shown 1.0000" in m
                   and "binding:" in m and "[" not in m, m)

        if want("SD"):
            sd = os.path.join(tmp, "sd")
            r_ = run([sys.executable, os.path.join(TOOLS, "stale_drill.py"), "--out", sd, "--watch-s", "45", "--pause-s", "20"])
            dr = json.load(open(os.path.join(sd, "DRILL.json"))) if os.path.isfile(os.path.join(sd, "DRILL.json")) else {}
            has_browser = page_check.browser_python(LAB) is not None
            held = dr.get("held_tab", {})
            held_all = dr.get("held_tabs", {})
            # The clock rule K in the owner's words of 3 Dec 2026 20:24Z (docs/OWNER_CALLS_P5_20261203.md): the age counts from
            # the row the page read and names; that row is in the feed with the value shown; it is never newer than the helper's
            # last read. The open case of the first words (a price written again after the kill, in a row the page never read)
            # is no longer a failure, so the drill must PASS here, K included, with exit 0.
            k_bad = dr.get("K", {}).get("disagreements", [])
            others = all(dr.get(k, {}).get("pass") for k in ("S1", "S2", "S3", "S4"))
            verdict = r_.returncode == 0 and dr.get("pass") is True and dr.get("K", {}).get("pass") is True
            # the saved run of 3 Dec 18:14Z (K FAIL as first worded, 4 lines on 2 polls after the kill), graded again from its
            # saved polls and feed rows, then three plants in copies of it: each must FAIL
            fx = os.path.join(HERE, "fixtures", "stale_drill_20261203T1814Z")

            def regrade_(src, name):
                o = os.path.join(tmp, "sd_regrade_" + name)
                p = run([sys.executable, os.path.join(TOOLS, "stale_drill.py"), "--regrade", src, "--out", o])
                f = os.path.join(o, "REGRADE_K.json")
                return p.returncode, (json.load(open(f)) if os.path.isfile(f) else {"error": p.stdout[-300:] + p.stderr[-300:]})

            def plant_(name, known, age):
                d_ = os.path.join(tmp, "sd_plant_" + name)
                shutil.copytree(fx, d_, dirs_exist_ok=True)
                lines = open(os.path.join(fx, "polls.jsonl")).read().splitlines()
                hit = 0
                for i, ln in enumerate(lines):
                    rec_ = json.loads(ln)
                    if rec_.get("phase") == "S3" and rec_.get("page_now") == "2026-12-03T18:26:12Z":
                        rec_["cells"]["BTC price"].update({"known": known, "age": age})
                        lines[i], hit = json.dumps(rec_), hit + 1
                open(os.path.join(d_, "polls.jsonl"), "w").write("\n".join(lines) + "\n")
                return (hit,) + regrade_(d_, name)
            rg_exit, rg = regrade_(fx, "saved")
            older = rg.get("older_than_newest", [])
            saved_ok = (rg_exit == 0 and rg.get("pass") is True and rg.get("polls_checked") == 143 and rg.get("n_disagreements") == 0
                        and rg.get("n_older_than_newest") == 2 and all(o_.get("cell") == "BTC price" and o_.get("s_older") == 4 for o_ in older))
            p1 = plant_("fresher_row", "2026-12-03T18:26:09Z", 3)          # the row the first words wanted, written after the kill
            p1b = plant_("fresher_age", "2026-12-03T18:26:05Z", 3)         # the row it read, but an age fresher than that row
            p2 = plant_("no_row", "2026-12-03T18:26:06Z", 6)               # no BTC price row at that second
            plants_ok = {"fresher_row": p1[0] == 1 and p1[1] == 1 and p1[2].get("pass") is False
                         and any("18:26:09Z" in x and "helper's last read" in x for x in p1[2].get("disagreements", [])),
                         "fresher_age": p1b[0] == 1 and p1b[1] == 1 and p1b[2].get("pass") is False
                         and any("age shown 3 s" in x for x in p1b[2].get("disagreements", [])),
                         "no_row": p2[0] == 1 and p2[1] == 1 and p2[2].get("pass") is False
                         and any("18:26:06Z" in x and "not in the feed" in x for x in p2[2].get("disagreements", []))}
            record("SD1 the stale drill on the test copy: the feed stopped, every number LATE within its limit + 5 s with its age; restarted, on time again with the gap listed and never filled; one reading paused, only it LATE; the helper killed, DOWN within 60 s; every age counted from the row the page read and names, a row of the feed with the value shown, never newer than the helper's last read, within 1 s (K, the owner's words of 3 Dec 2026); the tabs left open on /live, /day and /chat reload by themselves, count their ages on and say the feed stopped (when the browser is installed); DRILL.json with the edition's fingerprint, and the feed and gap rows judged, written; exit 0. The saved run of 3 Dec 18:14Z graded again from its polls and rows: K PASS, exit 0, its 2 safe-side cells listed; planted in copies of it, a page counting from a row written after the helper's last read, an age fresher than its row, and a row not in the feed: each K FAIL, exit 1 [stale_drill R1, R2, R3, R4, R5, R6, R7, R8]",
                   bool(verdict and others and saved_ok and all(plants_ok.values())
                   and (held.get("last_has_late") is True and all(held_all.get(r_, {}).get("pass") for r_ in ("/live", "/day", "/chat")) if has_browser else True)
                   and os.path.isfile(os.path.join(sd, "polls.jsonl")) and dr.get("edition_fingerprint") == gate.tree_fingerprint(os.path.join(LAB, "screen"))
                   and glob.glob(os.path.join(sd, "store_live", "feed_*.csv")) and glob.glob(os.path.join(sd, "store_live", "gaps_*.csv"))),
                   json.dumps({"exit": r_.returncode, "pass": dr.get("pass"), "rules": {k: dr.get(k, {}).get("pass") for k in ("S1", "S2", "S3", "S4", "K")},
                               "k": k_bad[:4], "held": {k: v.get("pass") if isinstance(v, dict) else v for k, v in held_all.items()},
                               "regrade": {k: rg.get(k) for k in ("pass", "polls_checked", "n_disagreements", "n_older_than_newest", "error")},
                               "regrade_exit": rg_exit, "plants": plants_ok,
                               "plant_lines": {n_: (p_x[0], p_x[1], p_x[2].get("disagreements", [])[:2] or p_x[2].get("error"))
                                               for n_, p_x in (("fresher_row", p1), ("fresher_age", p1b), ("no_row", p2))}}) + " " + r_.stderr[-300:])
            frozen = with_request(tmp, "sd_never_late", old, [('''    word = "BREAK" if row.get(column + "_mark") == "BREAK" else ("LATE" if secs > limit else "ON_TIME")''',
                                                               '''    word = "BREAK" if row.get(column + "_mark") == "BREAK" else "ON_TIME"''')])
            r2_ = run([sys.executable, os.path.join(TOOLS, "stale_drill.py"), "--out", os.path.join(tmp, "sd_bad"), "--edition", frozen,
                       "--watch-s", "25", "--pause-s", "15", "--no-browser"])
            d2 = json.load(open(os.path.join(tmp, "sd_bad", "DRILL.json"))) if os.path.isfile(os.path.join(tmp, "sd_bad", "DRILL.json")) else {}
            record("SD2 a Live tab that never says LATE fails the drill: S1 and S2 fail, exit 1 [stale_drill R1, R3, R7]",
                   r2_.returncode == 1 and d2.get("pass") is False and d2.get("S1", {}).get("pass") is False and d2.get("S2", {}).get("pass") is False,
                   r2_.stdout[-600:] + r2_.stderr[-300:])

        if want("SD"):
            import stale_drill as sdm
            fr_ = gate.settings(LAB)["screen"]["freshness"]
            ks = [("BTC", "price"), ("BTC", "volume_usd")]
            st_ = sdm.parse_t("2026-12-03T15:00:00.00Z")

            def c_(age, word, value="1.00", known=None):
                return {"value": value, "age": age, "word": word, "known": known}

            def p_(t, cells, checks=("P1", "P2", "P3")):
                return {"t": t, "cells": cells, "page_checks": [[x, True] for x in checks]}
            # rule 1 watched for 10 s, a poll every 5 s (the drill passes its own --watch-s and --every-s)
            good = [p_("2026-12-03T15:00:06.00Z", {"BTC price": c_(7, "LATE"), "BTC volume_usd": c_(6, "ON_TIME")}),
                    p_("2026-12-03T15:00:11.00Z", {"BTC price": c_(12, "LATE"), "BTC volume_usd": c_(11, "LATE")})]
            gap_cell = [p_("2026-12-03T15:00:06.00Z", {"BTC price": c_(7, "LATE")}), good[1]]
            slow = [p_("2026-12-03T15:00:06.00Z", {"BTC price": c_(5, "ON_TIME"), "BTC volume_usd": c_(6, "ON_TIME")}), good[1]]
            no_checks = [p_(x["t"], x["cells"], ()) for x in good]
            g_ok, g_gap, g_slow, g_nochk = (sdm.grade_s1(x, st_, fr_, ks, 10, 5)["pass"] for x in (good, gap_cell, slow, no_checks))
            g_short = sdm.grade_s1(good, st_, fr_, ks, 600, 5)["pass"]            # the same two polls cannot stand for 600 s
            gp_ = {"coin": "BTC", "reading": "price", "gap_from": "2026-12-03T14:59:59Z", "gap_to": "2026-12-03T15:10:01Z", "seconds": "602"}
            gv_ = {"coin": "BTC", "reading": "volume_usd", "gap_from": "2026-12-03T14:59:58Z", "gap_to": "2026-12-03T15:10:01Z", "seconds": "603"}
            rows_ = {("BTC", "price"): [("2026-12-03T14:59:59Z", 1.0), ("2026-12-03T15:10:01Z", 1.01)], ("BTC", "volume_usd"): [("2026-12-03T14:59:58Z", 5.0)]}
            text_ = ("BTC price: from 2026-12-03T14:59:59Z to 2026-12-03T15:10:01Z; BTC volume_usd: from 2026-12-03T14:59:58Z to "
                     "2026-12-03T15:10:01Z")
            r4_ = sdm.parse_t("2026-12-03T15:10:00.50Z")
            s4_dup = sdm.grade_s4(st_, r4_, 1.0, ks, [gp_, gp_], rows_, text_)["pass"]          # one reading's row standing for two
            s4_twice = sdm.grade_s4(st_, r4_, 1.0, ks, [gp_, gv_, gp_], rows_, text_)["pass"]   # every reading, one of them twice
            s4_good = sdm.grade_s4(st_, r4_, 1.0, ks, [gp_, gv_], rows_, text_)["pass"]
            # rule 2 paused for 10 s, a poll every 5 s
            pz = sdm.parse_t("2026-12-03T15:20:00.00Z")
            rz = sdm.parse_t("2026-12-03T15:20:10.00Z")
            s2p = [p_("2026-12-03T15:20:04.00Z", {"BTC price": c_(1, "ON_TIME"), "BTC volume_usd": c_(5, "ON_TIME")}),
                   p_("2026-12-03T15:20:09.00Z", {"BTC price": c_(1, "ON_TIME"), "BTC volume_usd": c_(10, "LATE")})]
            gap2 = [{"coin": "BTC", "reading": "volume_usd", "gap_from": "2026-12-03T15:19:58Z", "gap_to": "2026-12-03T15:20:11Z", "seconds": "13"}]
            early_gap = [{"coin": "BTC", "reading": "volume_usd", "gap_from": "2026-12-03T15:00:00Z", "gap_to": "2026-12-03T15:05:00Z", "seconds": "300"}]
            stale_other = [s2p[0], p_("2026-12-03T15:20:09.00Z", {"BTC price": c_(999, "ON_TIME"), "BTC volume_usd": c_(10, "LATE")})]

            def s2_(polls, gaps, pause_s=10):
                return sdm.grade_s2(polls, pz, rz, 1.0, "BTC volume_usd", fr_, ks, gaps, pause_s, 5)["pass"]
            s2_good, s2_wrong_gap, s2_stale, s2_one = s2_(s2p, gap2), s2_(s2p, early_gap), s2_(stale_other, gap2), s2_(s2p[1:], gap2)
            s2_short = s2_(s2p, gap2, 60)                                             # two polls cannot stand for a 60 s pause
            # the clock rule K in the owner's words of 3 Dec 2026 20:24Z (docs/OWNER_CALLS_P5_20261203.md): the row the page
            # names is in the feed with the value shown, the age counts from it, and it is never newer than the helper's last read
            rows2 = {("BTC", "price"): [("2026-12-03T15:00:00Z", 99.88), ("2026-12-03T15:00:02Z", 99.89), ("2026-12-03T15:00:04Z", 99.88)],
                     ("BTC", "volume_usd"): [("2026-12-03T15:00:04Z", 5.0)]}
            now_ = "2026-12-03T15:00:06Z"
            vol_ = c_(2, "ON_TIME", "5", "2026-12-03T15:00:04Z")

            def k_(price, read_by=None, vol=vol_):
                cells_ = {("BTC", "price"): price} if price is not None else {}
                if vol is not None:
                    cells_[("BTC", "volume_usd")] = vol
                try:
                    return sdm.clock_check(cells_, now_, rows2, ks, read_by=read_by)
                except TypeError as e:                    # the old grader takes no helper's read: a failure of this test
                    return [f"no read_by: {e}"] if read_by is not None else ["old grader"]
            k_older = k_(c_(6, "LATE", "99.88", "2026-12-03T15:00:00Z"), read_by="2026-12-03T15:00:05Z")   # the safe side: passes
            k_after_read = k_(c_(2, "ON_TIME", "99.88", "2026-12-03T15:00:04Z"), read_by="2026-12-03T15:00:01Z")
            k_no_row = k_(c_(5, "ON_TIME", "99.88", "2026-12-03T15:00:01Z"))
            k_other_value = k_(c_(4, "ON_TIME", "99.88", "2026-12-03T15:00:02Z"))
            k_fresher_age = k_(c_(2, "ON_TIME", "99.88", "2026-12-03T15:00:00Z"))
            k_noage = k_(c_(None, "ON_TIME", "99.88", "2026-12-03T15:00:04Z"))
            k_gone = k_(c_(2, "ON_TIME", "99.88", "2026-12-03T15:00:04Z"), vol=None)
            k_unnamed = k_(c_(2, "ON_TIME", "99.88"))
            k_empty = k_(c_(None, "ON_TIME", None))
            k_notyet = k_(c_(None, "NOT_YET", None))
            k_ok = k_(c_(2, "ON_TIME", "99.88", "2026-12-03T15:00:04Z"), read_by="2026-12-03T15:00:05Z")
            sd3 = {"s1 ok": g_ok, "s1 missing cell": not g_gap, "s1 not late": not g_slow, "s1 no page checks": not g_nochk,
                   "s1 short watch": not g_short, "s4 dup": not s4_dup, "s4 twice": not s4_twice, "s4 ok": s4_good,
                   "s2 ok": s2_good, "s2 wrong gap": not s2_wrong_gap, "s2 stale other": not s2_stale, "s2 one poll": not s2_one,
                   "s2 short pause": not s2_short, "k older row, the safe side": not k_older,
                   "k row after the helper's read": any("helper's last read" in x for x in k_after_read),
                   "k row not in the feed": any("not in the feed" in x for x in k_no_row),
                   "k row of another value": any("not in the feed" in x for x in k_other_value),
                   "k age fresher than its row": any("age shown 2 s" in x for x in k_fresher_age),
                   "k no age": bool(k_noage), "k gone": bool(k_gone), "k unnamed": bool(k_unnamed),
                   "k empty on time": bool(k_empty), "k not yet": not k_notyet, "k ok": not k_ok}
            record("SD3 the drill's graders refuse what a loose count would pass: a reading missing from one poll, a reading not LATE at the first poll after its limit, polls that stop before the watch ends or skip the page checks, a reading's gap row standing in for another's or written twice, a gap that does not cover the pause, another reading ON_TIME past its limit, one poll standing for a pause; for the clock rule (the owner's words of 3 Dec 2026), a page counting from a row written after the helper's last read, a row not in the feed, a row holding another value, an age fresher than its row, a value with no age, a reading missing from the tab, a value naming no row, ON_TIME with no value; and pass the same records when they are right, an older row holding the same value counted from honestly included (the safe side) [stale_drill R1, R2, R3, R5]",
                   all(sd3.values()), str({k: v for k, v in sd3.items() if not v}))
            # round 4 of the book's review: a failed open tab still gave the drill PASS and exit 0
            rules_ = {r_: {"pass": True} for r_ in ("S1", "S2", "S3", "S4", "K")}
            tabs_ok = {"/live": {"pass": True}, "/day": {"pass": True}, "/chat": {"pass": True}}
            sd4 = {"all pass": sdm.overall_pass(dict(rules_, held_tabs=tabs_ok)),
                   "live tab fails": not sdm.overall_pass(dict(rules_, held_tabs=dict(tabs_ok, **{"/live": {"pass": False, "reloads": 0}}))),
                   "day tab error": not sdm.overall_pass(dict(rules_, held_tabs=dict(tabs_ok, **{"/day": {"error": "no file", "pass": False}}))),
                   "no browser": sdm.overall_pass(dict(rules_, held_tabs={"not run": "no browser"})),
                   "a rule fails": not sdm.overall_pass(dict(rules_, K={"pass": False}, held_tabs=tabs_ok))}
            record("SD4 the drill's verdict (and so its exit and the owner's page) fails when a tab left open failed, the browser having run; with no browser it rests on the rules alone [stale_drill R6, R7]",
                   all(sd4.values()), str({k: v for k, v in sd4.items() if not v}))

        if want("RS"):
            rsd = os.path.join(tmp, "rs")
            proj = os.path.join(rsd, "lab")
            shutil.copytree(LAB, proj, symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__", "scratch", "records", "screen_evidence", ".trash"))
            owner = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
            agent = dict(owner, CLAUDECODE="1")
            RSC = [sys.executable, os.path.join(proj, "tools", "release_screen.py")]

            def rs(args, env=owner):
                return subprocess.run(RSC + args + ["--lab", proj], capture_output=True, text=True, env=env, cwd=proj)
            e1 = os.path.join(proj, "screen_editions", "E0001")
            e1_copy = os.path.join(rsd, "E0001_before")
            shutil.copytree(e1, e1_copy)
            with open(os.path.join(proj, "screen", "CHANGE.md"), "a") as f:      # every change comes with its maker's note
                f.write("\nReady for the gate.\n")
            ev_r = rs(["evidence", "--changed", "day,chat", "--data", store, "--now", NOW])
            fp = gate.tree_fingerprint(os.path.join(proj, "screen"))
            ev = os.path.join(proj, "screen_evidence", fp)
            page_md = open(os.path.join(ev, "EVIDENCE.md")).read() if os.path.isfile(os.path.join(ev, "EVIDENCE.md")) else ""
            pics = [os.path.join(ev, side, "pictures", gate.slug(p_) + ".png") for p_ in ("/day", "/day?date=2026-05-14", "/day?date=2025-09-01", "/chat") for side in ("before", "after")]
            has_browser = page_check.browser_python(LAB) is not None
            record("RS1 the evidence for a change: the gate against the live edition, the page check with every number traced, the pictures before and after of every changed route, and the owner's page with the verdicts, every route, the way back and the line to type [release_screen R1]",
                   ev_r.returncode == 0 and os.path.isfile(os.path.join(ev, "gate", "gate.json")) and os.path.isfile(os.path.join(ev, "after", "page_check.json"))
                   and (all(os.path.isfile(p_) for p_ in pics) or not has_browser) and "The gate: PASS" in page_md and "release_screen.py back" in page_md
                   and f'--owner "I release {fp}' in page_md and "| /live | SAME |" in page_md, ev_r.stdout[-300:] + ev_r.stderr[-300:] + page_md[:300])
        if want("RS") and not has_browser:
            print("WAIT  RS2 to RS9: a release needs a picture of every changed page, and no browser is set up here (team.toml [screen] browser_python)")
        if want("RS") and has_browser:
            line = f"I release {fp}: the range column and the chat page"
            css = os.path.join(proj, "screen", "static", "style.css")
            css_b = open(css, "rb").read()
            e1p = os.path.join(e1, "pages.py")
            e1_b = open(e1p, "rb").read()

            def without(name, drop, edit=None):
                d = os.path.join(rsd, "ev_" + name)
                shutil.copytree(ev, d)
                if drop:
                    os.remove(os.path.join(d, drop))
                if edit:
                    edit(d)
                return d
            att = {}
            att["no gate"] = (rs(["release", "--evidence", without("nogate", os.path.join("gate", "gate.json")), "--owner", line]), "no gate")
            open(css, "ab").write(b"\n/* after the checks */\n")
            att["gate on another copy"] = (rs(["release", "--evidence", ev, "--owner", line]), "the gate ran on another copy")
            open(css, "wb").write(css_b)
            att["no picture"] = (rs(["release", "--evidence", without("nopic", os.path.join("after", "pictures", "chat.png")), "--owner", line]), "no picture after the change for /chat")
            open(e1p, "ab").write(b"\n")
            att["no way back"] = (rs(["release", "--evidence", ev, "--owner", line]), "no way back")
            open(e1p, "wb").write(e1_b)
            att["no owner's line"] = (rs(["release", "--evidence", ev, "--owner", f"I release it: {fp[:6]}"]), "no owner's line naming the fingerprint")
            att["run from an agent's session"] = (rs(["release", "--evidence", ev, "--owner", line], env=agent), "run from an agent's session")
            bad_pc = without("badpc", None, lambda d: open(os.path.join(d, "after", "page_check.json"), "w").write(
                open(os.path.join(ev, "after", "page_check.json")).read().replace('"verdict": "PASS"', '"verdict": "FAIL"')))
            att["page check failed"] = (rs(["release", "--evidence", bad_pc, "--owner", line]), "the page check did not pass")
            bad_gate = without("badgate", None, lambda d: open(os.path.join(d, "gate", "gate.json"), "w").write(
                open(os.path.join(ev, "gate", "gate.json")).read().replace('"verdict": "PASS"', '"verdict": "FAIL"')))
            att["gate failed"] = (rs(["release", "--evidence", bad_gate, "--owner", line]), "the gate did not pass")
            wrong = {k: (r_.returncode, r_.stdout[-300:]) for k, (r_, w_) in att.items() if not (r_.returncode == 1 and w_ in r_.stdout)}
            unchanged = open(os.path.join(proj, "screen_editions", "CURRENT")).read().strip() == "E0001" and not os.path.isdir(os.path.join(proj, "screen_editions", "E0002"))
            record("RS2 a release with a piece missing is refused, naming it: no gate, a gate that did not pass, a gate or page check on another copy, a failed page check, no picture after a changed route, no way back (the live edition not whole), no owner's line naming the fingerprint, a run from an agent's session; nothing changes [release_screen R2, R3, R4, R5, R6]",
                   not wrong and unchanged, str(wrong) + str(unchanged))
            # the copy's pages.py differs from E0001, so the evidence counts the Live tab as changed and ran the stale drill
            # (RS7); RS3 takes the drill out of that evidence (and names Live in its gate, should the evidence lack it)
            def live_no_drill(d):
                dj = os.path.join(d, "drill", "DRILL.json")
                if os.path.isfile(dj):
                    os.remove(dj)
                gj = json.load(open(os.path.join(d, "gate", "gate.json")))
                gj["changed"] = sorted(set(gj.get("changed", [])) | {"live"})
                json.dump(gj, open(os.path.join(d, "gate", "gate.json"), "w"), indent=1)
            live_ev = without("live", None, live_no_drill)
            lr = rs(["release", "--evidence", live_ev, "--owner", line])
            record("RS3 a change on the Live tab with no stale drill in its evidence is refused, naming the drill [release_screen R8]",
                   lr.returncode == 1 and "no stale drill passed" in lr.stdout and '"live"' in open(os.path.join(live_ev, "gate", "gate.json")).read(), lr.stdout[-300:])
            os.makedirs(os.path.join(live_ev, "drill"), exist_ok=True)
            json.dump({"pass": True, "held_tabs": {"/live": {"pass": True}, "/day": {"pass": True}, "/chat": {"pass": True}},
                       "held_tab": {"last_has_late": True, "pass": True}, "edition_fingerprint": "0" * 16},
                      open(os.path.join(live_ev, "drill", "DRILL.json"), "w"))
            lr2 = rs(["release", "--evidence", live_ev, "--owner", line])
            html_ = open(os.path.join(ev, "EVIDENCE.html")).read() if os.path.isfile(os.path.join(ev, "EVIDENCE.html")) else ""
            record("RS5 a passing stale drill from another copy is refused, naming the copy it checked; the owner's page in the browser carries every line of EVIDENCE.md (the verdicts, every route, the way back with its owner's line, the line to type) and the pictures [release_screen R1, R8]",
                   lr2.returncode == 1 and "the stale drill ran on another copy" in lr2.stdout and "no stale drill passed" not in lr2.stdout
                   and "The gate: PASS" in html_ and "| /live | SAME |" in html_ and "back --owner" in html_ and f"I release {fp}" in html_ and "<img" in html_,
                   lr2.stdout[-300:] + html_[:200])
            restart = ("python3 screen_editions/$(cat screen_editions/CURRENT)/server.py --lab . --data data --port "
                       f"{gate.settings(proj)['screen']['live_port']}")
            back_at, rel_at = page_md.find("release_screen.py back --owner"), page_md.find("release_screen.py release --evidence")
            back_line = page_md[back_at:page_md.find("\n", back_at)] if back_at != -1 else ""
            record("RS6 the owner's page names the screen server's restart (screen/README.md's command, team.toml's live port) on the way back's line and after the release line, in EVIDENCE.md and EVIDENCE.html [release_screen R1]",
                   page_md.count(restart) == 2 and restart in back_line and rel_at != -1 and page_md.find(restart, rel_at) > rel_at
                   and html_.count(restart) == 2, back_line[-200:] + " | " + page_md[rel_at:][:400])
            ev_json = json.load(open(os.path.join(ev, "EVIDENCE.json"))) if os.path.isfile(os.path.join(ev, "EVIDENCE.json")) else {}

            def declared_only(d):
                dj = os.path.join(d, "drill", "DRILL.json")
                if os.path.isfile(dj):
                    os.remove(dj)
                gj = json.load(open(os.path.join(d, "gate", "gate.json")))
                gj["changed"] = ["chat", "day"]
                json.dump(gj, open(os.path.join(d, "gate", "gate.json"), "w"), indent=1)
            old_ev = without("declared_only", None, declared_only)
            r7 = rs(["release", "--evidence", old_ev, "--owner", line])
            record("RS7 a change to the Live page's code (pages.py differs from the live edition) declared only for Day and Chat: the evidence adds the Live tab, runs the stale drill and says why on the owner's page; a release from evidence whose gate names only Day and Chat, with no drill, is refused, naming the drill and the Live files [release_screen R8]",
                   ev_json.get("declared") == ["chat", "day"] and "live" in ev_json.get("changed", []) and "pages.py" in ev_json.get("live_files_changed", [])
                   and os.path.isfile(os.path.join(ev, "drill", "DRILL.json")) and bool((ev_json.get("drill") or {}).get("lines"))
                   and "Live added: its files differ from the live edition" in page_md and "The Live tab with the feed stopped" in page_md
                   and r7.returncode == 1 and "no stale drill passed" in r7.stdout and "the Live tab's files differ from the live edition" in r7.stdout,
                   json.dumps({k: ev_json.get(k) for k in ("declared", "changed", "live_files_changed")}) + " " + r7.stdout[-300:])
            # round 4 of the book's review: evidence made on a copy other than screen/ printed a release line without that copy
            cand = os.path.join(rsd, "candidate")
            shutil.copytree(e1, cand, ignore=shutil.ignore_patterns("MANIFEST.json"))
            ev8 = rs(["evidence", "--changed", "none", "--edition", cand, "--data", store, "--now", NOW])
            md8 = os.path.join(proj, "screen_evidence", gate.tree_fingerprint(cand), "EVIDENCE.md")
            page8 = open(md8).read() if os.path.isfile(md8) else ""
            rel8 = [x for x in page8.splitlines() if "release_screen.py release" in x]
            rel0 = [x for x in page_md.splitlines() if "release_screen.py release" in x]
            record("RS8 the release line on the owner's page names the copy checked: --edition <copy> when the evidence was made on a copy other than screen/, nothing more when on screen/ [release_screen R1]",
                   ev8.returncode == 0 and len(rel8) == 1 and f"--edition {os.path.realpath(cand)} " in rel8[0] and len(rel0) == 1 and "--edition" not in rel0[0],
                   ev8.stdout[-300:] + ev8.stderr[-300:] + str(rel8) + str(rel0))
            # RS4 tests the release and the way back, not the drill (SD1 and RS7 do): it releases from this evidence with a drill
            # record that passed on this exact copy, so the drill's open case after the helper is killed (chapter 3, the
            # owner's decision on the kill rule's words) cannot decide whether the release is tested
            # (the stand-in carries the drill's rule results: since Skeptic's review of 3-4 Dec 2026 a summary without them is refused)
            ev4 = without("rs4", None, lambda d: (os.makedirs(os.path.join(d, "drill"), exist_ok=True), json.dump(
                dict({r_: {"pass": True} for r_ in ("S1", "S2", "S3", "S4", "K")}, **{
                    "pass": True, "held_tabs": {"/live": {"pass": True}, "/day": {"pass": True}, "/chat": {"pass": True}},
                    "edition_fingerprint": fp, "note": "a stand-in for RS4: the drill passed for this copy"}),
                open(os.path.join(d, "drill", "DRILL.json"), "w"))))
            rel = rs(["release", "--evidence", ev4, "--owner", line])
            cur = open(os.path.join(proj, "screen_editions", "CURRENT")).read().strip()
            man = json.load(open(os.path.join(proj, "screen_editions", cur, "MANIFEST.json"))) if os.path.isdir(os.path.join(proj, "screen_editions", cur)) else {}
            back_agent = rs(["back", "--owner", "back"], env=agent)
            t0 = time.time()
            shown = re.search(r"`python3 tools/release_screen.py (back --owner [^`]+)`", page_md)
            bk = rs(shlex.split(shown.group(1).replace("<why>", "the range column is not wanted"))[0:] if shown else ["back"])
            secs = time.time() - t0
            cur2 = open(os.path.join(proj, "screen_editions", "CURRENT")).read().strip()
            cmp_ = [f for f in gate_files(e1_copy) if open(os.path.join(e1_copy, f), "rb").read() != open(os.path.join(proj, "screen_editions", cur2, f), "rb").read()]
            logr = list(csv.DictReader(open(os.path.join(proj, "screen_editions", "LOG.csv"))))
            record("RS4 the owner's release copies the checked copy to a new edition with its manifest and points the screen at it; the way back, refused to an agent's session, brings the edition before back byte for byte in under a minute, keeps the new one and logs both [release_screen R6, R7]",
                   rel.returncode == 0 and cur == "E0002" and man.get("fingerprint") == fp and back_agent.returncode == 1 and bk.returncode == 0 and cur2 == "E0001"
                   and not cmp_ and gate_files(e1_copy) == gate_files(os.path.join(proj, "screen_editions", "E0001"))
                   and gate.tree_fingerprint(os.path.join(proj, "screen_editions", "E0001")) == "aa6341689137fc0f" and os.path.isdir(os.path.join(proj, "screen_editions", "E0002"))
                   and secs < 60 and [r_["edition"] for r_ in logr[-2:]] == ["E0002", "E0001"] and logr[-2]["owner_line"] == line
                   and not os.path.exists(os.path.join(proj, "screen_editions", "E0002", "CHANGE.md")),
                   f"{rel.stdout[-200:]} {bk.stdout[-200:]} {cur} {cur2} {cmp_} {secs:.1f}")

        # ---------- XC: the chat's lock and the release after Skeptic's review of the level C tools ----------
        # Group XC, 4 Dec 2026 (reviews/skeptic/2026-12-03_levelC-referee-screens.md): a listing with no folder lists the desk
        # it runs in (finding 5); a release refuses empty or inconsistent evidence (finding 6). The referee's XC tests are in
        # run_tests.py.
        if want("XC"):
            xd = os.path.join(tmp, "xc")
            x_desk, x_data = os.path.join(xd, "desk"), os.path.join(xd, "data")
            os.makedirs(x_desk)
            os.makedirs(x_data)
            x_pol = os.path.join(xd, "policy.json")
            json.dump({"own_dir": os.path.realpath(x_desk), "data_roots": [os.path.realpath(x_data)], "month_from": "2025-09",
                       "month_to": "2026-05", "read_cmds": ["ls", "head", "tail", "wc", "cat"]}, open(x_pol, "w"))

            def _xc_hook(command):
                r_ = run([sys.executable, "-B", os.path.join(TOOLS, "chat_hook.py"), x_pol],
                         input=json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}), timeout=30)
                d_ = json.loads(r_.stdout)["hookSpecificOutput"]
                return d_["permissionDecision"], d_["permissionDecisionReason"]
            listings = ["ls", "ls -l", "ls -R", f"ls {os.path.realpath(x_desk)}"]
            open(os.path.join(x_desk, "notes_2026-06.md"), "w").write("a name the window refuses\n")
            dated = [_xc_hook(c_) for c_ in listings]
            os.remove(os.path.join(x_desk, "notes_2026-06.md"))
            clean = [_xc_hook(c_) for c_ in listings]
            record("XC5 a listing with no folder (ls, ls -l, ls -R) lists the desk it runs in, so it is judged as a listing of the desk: "
                   "refused, naming the file, when the desk holds a name dated outside the window, as an explicit listing of the desk is; "
                   "allowed once the desk is clean [chat_hook R3, R4]",
                   all(d_ == "deny" and "2026-06" in w_ for d_, w_ in dated) and all(d_ == "allow" for d_, _ in clean), f"{dated} {clean}")

            import release_screen as _xc_rs  # noqa: E402
            x_lab = os.path.join(xd, "lab")
            os.makedirs(x_lab)
            shutil.copy(os.path.join(LAB, "team.toml"), x_lab)
            shutil.copytree(os.path.join(LAB, "screen_editions"), os.path.join(x_lab, "screen_editions"),
                            ignore=shutil.ignore_patterns("__pycache__"))
            x_cand = edition_copy(xd, "cand")
            x_fp = gate.tree_fingerprint(x_cand)
            x_routes = [r_["path"] for r_ in gate.settings(x_lab)["screen"]["route"]]

            def _xc_bundle(name, gate_edit=None, page_edit=None, drill_edit=None):
                """an evidence bundle for the copy, complete and consistent, then one planted edit"""
                d = os.path.join(xd, "ev_" + name)
                g_ = {"verdict": "PASS", "problems": [], "changed": ["chat", "day", "live"], "new_fingerprint": x_fp,
                      "old_fingerprint": gate.tree_fingerprint(gate.current_edition(x_lab)),
                      "routes": [{"route": p_, "result": "DIFFER" if p_ != "/live" else "SAME"} for p_ in x_routes]}
                pc_ = {"verdict": "PASS", "fingerprint": x_fp, "fails": [], "browser": {"run": True, "results": [{"route": p_} for p_ in x_routes]},
                       "routes": [{"route": p_, "checks": [{"check": "P1", "ok": True, "detail": ""}, {"check": "P5", "ok": True, "detail": "3 of 3 numbers traced"}]}
                                  for p_ in x_routes]}
                dr_ = dict({k_: {"pass": True} for k_ in ("S1", "S2", "S3", "S4", "K")}, **{
                    "pass": True, "held_tabs": {"/live": {"pass": True}, "/day": {"pass": True}, "/chat": {"pass": True}}, "edition_fingerprint": x_fp})
                for edit, obj in ((gate_edit, g_), (page_edit, pc_), (drill_edit, dr_)):
                    if edit:
                        edit(obj)
                for sub, obj, fn in (("gate", g_, "gate.json"), ("after", pc_, "page_check.json"), ("drill", dr_, "DRILL.json")):
                    os.makedirs(os.path.join(d, sub), exist_ok=True)
                    json.dump(obj, open(os.path.join(d, sub, fn), "w"))
                for p_ in x_routes:
                    for side in ("before", "after"):
                        os.makedirs(os.path.join(d, side, "pictures"), exist_ok=True)
                        open(os.path.join(d, side, "pictures", gate.slug(p_) + ".png"), "wb").write(b"\x89PNG a picture")
                return d

            def _xc_drop_rules(dr_):
                for k_ in ("S1", "S2", "S3", "S4", "K"):
                    dr_.pop(k_)

            def _xc_fail_p5(pc_):
                pc_["routes"][0]["checks"][1].update(ok=False, detail="2 of 3 numbers not traced")

            def _xc_drop_route(pc_):
                pc_["routes"].pop()
            plants = {"complete": _xc_bundle("complete"),
                      "a drill with no rule results": _xc_bundle("norules", drill_edit=_xc_drop_rules),
                      "a P5 entry that failed under a PASS": _xc_bundle("p5", page_edit=_xc_fail_p5),
                      "a page check missing a route": _xc_bundle("route", page_edit=_xc_drop_route),
                      "a gate PASS over a BLANK route": _xc_bundle("blank", gate_edit=lambda g_: g_["routes"][0].update(result="BLANK", why="new: empty"))}
            _cc = os.environ.pop("CLAUDECODE", None)
            try:
                x_got = {k_: _xc_rs.missing(x_lab, d_, x_cand, f"I release {x_fp}: what I saw")[0] for k_, d_ in plants.items()}
            finally:
                if _cc is not None:
                    os.environ["CLAUDECODE"] = _cc
            record("XC6 the release refuses evidence that is empty or contradicts itself, naming it: a stale drill summary with no rule "
                   "results, a page receipt whose P5 entry failed while its summary says PASS, a page receipt missing a route, a gate "
                   "PASS over a BLANK route; the same bundle complete and consistent may go [release_screen R2, R4, R8]",
                   x_got["complete"] == [] and all(len(v_) >= 1 for k_, v_ in x_got.items() if k_ != "complete")
                   and any("S1" in m_ for m_ in x_got["a drill with no rule results"])
                   and any("P5" in m_ for m_ in x_got["a P5 entry that failed under a PASS"])
                   and any("/chat" in m_ for m_ in x_got["a page check missing a route"])
                   and any("BLANK" in m_ for m_ in x_got["a gate PASS over a BLANK route"]), str(x_got))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{sum(results)}/{len(results)} as expected")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
