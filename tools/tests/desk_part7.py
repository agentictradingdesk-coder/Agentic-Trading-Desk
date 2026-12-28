"""Planted tests for the analyst desk (book Part 7): the trading report, its second count, the owner's approval; the
journal and how long each record is kept; questions in plain words. Called from tools/tests/run_tests.py.

why: book Part 7
Every test runs in a small copy of the project (tools, settings, team.toml) with a made-up world stepped through
tools/paper.py, so nothing is written into the project itself.
"""
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal as D

FIXTURE = r'''
import csv, io, os, random, sys
sys.path.insert(0, "tools")
import make_world as mw, measures, paper, trade, team
work, _ = mw.periods(".")
subs = team.load(".")["question"]["subjects"]
pk = mw.choose_planted("market", random.Random(2005))
g = mw.generate("market", subs, work[:3], pk, 20.0, 2005 * 7919 + 1)
study = sys.argv[1]; feed = os.path.join(study, "feed")
os.makedirs(feed, exist_ok=True); os.makedirs(os.path.join(study, "results"), exist_ok=True)
open(os.path.join(study, "results", "run_001.cmd"), "w").write("a test forecaster\n")
m0, m1, m2 = work[0], work[1], work[2]
vb = sys.argv[2:] == ["venueb"]      # a second exchange's prices too, equal: Part 6's trust gate checks each decision on them
VB = ["time", "coin", "price"]
def vrows(rows):
    return [{k: r[k] for k in VB} for r in rows]
for ym in (m0, m1):
    mw.write(feed, ym[0], ym[1], "market", g[ym])
    if vb:
        b = io.StringIO(); w = csv.DictWriter(b, fieldnames=VB, lineterminator="\n"); w.writeheader(); w.writerows(vrows(g[ym][0]))
        open(os.path.join(feed, f"venueb_{g[ym][0][0]['time'][:7]}.csv"), "w").write(b.getvalue())
pr, rr = g[m2]
if vb:      # a feed with a second exchange carries the prices' source time, as every such feed of the lab does (review C #10)
    for f in [f for f in os.listdir(feed) if f.startswith("prices_")]:
        ls = open(os.path.join(feed, f)).read().splitlines()
        open(os.path.join(feed, f), "w").write("\n".join([ls[0] + ",src_time"] + [l + "," + l.split(",")[0] for l in ls[1:]]) + "\n")
    for r in pr:
        r["src_time"] = r["time"]
paper.admit(feed)
hours = sorted({r["time"] for r in pr})
pc, rc = list(pr[0]), list(rr[0])
def txt(rows, cols):
    b = io.StringIO(); w = csv.DictWriter(b, fieldnames=cols, lineterminator="\n"); w.writerows(rows); return b.getvalue()
skip = hours[30]
for i, t in enumerate(hours[:60]):
    name = f"{t[:7]}"
    first = i == 0
    paper.publish(feed, f"prices_{name}.csv", ("time,coin,price,low" + (",src_time" if vb else "") + "\n" if first else "") + txt([r for r in pr if r["time"] == t], pc))
    paper.publish(feed, f"readings_{name}.csv", (",".join(rc) + "\n" if first else "") + txt([r for r in rr if r["time"] == t], rc))
    if vb:
        paper.publish(feed, f"venueb_{name}.csv", ("time,coin,price\n" if first else "") + txt(vrows([r for r in pr if r["time"] == t]), VB))
    if t == skip:
        continue
    paper.step(study, "run_001", feed, lambda c, e: mw.true_forecast("market", c, pk, 20.0, {}), dict(trade.DEFAULTS), 2.0)
print(hours[24][:10], skip)
'''


def small_lab(LAB):
    tmp = tempfile.mkdtemp(prefix="desk_")
    lab = os.path.join(tmp, "lab")
    os.makedirs(lab)
    for d in ("tools", ".claude"):
        shutil.copytree(os.path.join(LAB, d), os.path.join(lab, d), symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
    for f in ("team.toml", "AGENTS.md", "CLAUDE.md"):
        shutil.copy2(os.path.join(LAB, f), os.path.join(lab, f))
    os.makedirs(os.path.join(lab, "docs"))
    return tmp, lab


def run_all(record, run, LAB):
    tmp, lab = small_lab(LAB)
    py = sys.executable
    T = lambda tool, *a: run([py, os.path.join(lab, "tools", tool), *a], cwd=lab)  # noqa: E731
    try:
        study = os.path.join(lab, "scratch", "dk", "w1")
        os.makedirs(study)
        fx = run([py, "-c", FIXTURE, study], cwd=lab)
        day, skip = fx.stdout.split()
        rel = os.path.relpath(study, lab)
        out = os.path.join(study, "reports", f"day_{day}")
        r = T("report.py", rel, "--day", day, "--out", os.path.relpath(out, lab))
        ok = {t: T(t, out) for t in ("check_report.py", "check_facts.py", "reconcile.py", "recount.py")}
        led = [json.loads(l) for l in open(os.path.join(study, "paper", "LEDGER.jsonl"))]
        net = sum(round(l["net_usd"] * 100) for l in led if l["type"] == "settle" and l["at"][:10] == day) / 100
        rows = {row[0]: row[1] for row in csv.reader(open(os.path.join(out, "results", "run_001.csv")))}
        record("DK1 a daily report from the ledger passes check_report, check_facts, reconcile and recount, and its net total is the ledger's to the cent [report, reconcile]",
               r.returncode == 0 and all(x.returncode == 0 for x in ok.values()) and abs(float(rows["net, total"]) - net) < 0.005,
               "; ".join(f"{k}: {v.stdout[-160:]}" for k, v in ok.items() if v.returncode) + r.stderr[-200:])
        g, f_, s_, sl, n_ = (float(rows[k]) for k in ("gross (the market's move), total", "fees, total", "spread, total", "stop slip, total", "net, total"))
        tr_ok = all(abs(float(rows[f"{k} gross"]) - float(rows[f"{k} fees"]) - float(rows[f"{k} spread"]) - float(rows[f"{k} stop slip"]) - float(rows[f"{k} net"])) < 0.005
                    for k in {n[:-4] for n in rows if n.endswith(" net") and "T" in n})
        record("DK2 the parts of every trade and of the day add to the net to the cent: gross - fees - spread - stop slip [report]",
               abs(g - f_ - s_ - sl - n_) < 0.005 and tr_ok, f"{g} {f_} {s_} {sl} {n_}")
        txt = open(os.path.join(out, "REPORT.md")).read()
        ans = txt.split("## Numbers")[0]
        record("DK3 what went wrong comes first: the skipped hour is listed as not processed, its drops as missed [report]",
               ans.index("What went wrong") < ans.index("What the system did") and f"Hour not processed: {skip}" in ans
               and ("Missed:" in ans or "missed" in ans), ans[:300])

        def planted(name, fn):
            p = os.path.join(study, "reports", name)
            shutil.copytree(out, p)
            fn(p)
            for f in ("results/run_001.cmd",):
                c = open(os.path.join(p, f)).read().replace(os.path.relpath(out, lab), os.path.relpath(p, lab))
                open(os.path.join(p, f), "w").write(c)
            t = open(os.path.join(p, "REPORT.md")).read().replace(os.path.relpath(out, lab), os.path.relpath(p, lab))
            open(os.path.join(p, "REPORT.md"), "w").write(t)
            return p, {t_: T(t_, p) for t_ in ("check_facts.py", "reconcile.py", "recount.py")}
        old = rows["net, total"]
        digits = [i for i, c in enumerate(old) if c.isdigit()]
        pair = next((digits[i], digits[i + 1]) for i in range(len(digits) - 1) if old[digits[i]] != old[digits[i + 1]])
        sw = list(old)
        sw[pair[0]], sw[pair[1]] = sw[pair[1]], sw[pair[0]]
        new = "".join(sw)

        def swap(p):
            for f in ("REPORT.md", "results/run_001.csv", "FACTS.csv"):
                fp = os.path.join(p, f)
                t = open(fp).read()
                t = t.replace(f"net {old} usd", f"net {new} usd").replace(f"| net, total | {old} |", f"| net, total | {new} |") \
                    .replace(f"net, total,{old},", f"net, total,{new},").replace(f"total net, dollars,{old},", f"total net, dollars,{new},")
                open(fp, "w").write(t)
        p, res = planted("day_planted_swap", swap)
        record("DK4 a net total with two digits swapped, written everywhere, is caught by the facts check, the recount and the second count, which names the number and the kind [reconcile]",
               all(v.returncode == 1 for v in res.values()) and new in res["reconcile.py"].stdout and "arithmetic" in res["reconcile.py"].stdout,
               "; ".join(f"{k}: {v.returncode} {v.stdout[-200:]}" for k, v in res.items()))

        def drop_trade(p):        # a trade left out of the list, the totals left as they were
            t = open(os.path.join(p, "REPORT.md")).read()
            lines = t.split("\n")
            first = next(i for i, l in enumerate(lines) if l.startswith("- ") and " decided " in l and ", out " in l)
            del lines[first]
            open(os.path.join(p, "REPORT.md"), "w").write("\n".join(lines))
            who = re.match(r"- (\S+) decided (\S+),", t.split("\n")[first]).groups()
            t = open(os.path.join(p, "REPORT.md")).read()
            t = "\n".join(l for l in t.split("\n") if not l.startswith(f"| {who[0]} {who[1]} "))
            open(os.path.join(p, "REPORT.md"), "w").write(t)
        p2, res2 = planted("day_planted_omit", drop_trade)
        record("DK5 a settled trade left out of the report's list is named by the second count as an omission [reconcile]",
               res2["reconcile.py"].returncode == 1 and "omission" in res2["reconcile.py"].stdout, res2["reconcile.py"].stdout[-300:])

        def hide_alarm(p):
            t = open(os.path.join(p, "REPORT.md")).read()
            t = "\n".join(l for l in t.split("\n") if not l.startswith("- Hour not processed"))
            open(os.path.join(p, "REPORT.md"), "w").write(t)
        p3, res3 = planted("day_planted_quiet", hide_alarm)
        record("DK6 a report that leaves out a problem of its day (an hour not processed) fails the second count [reconcile]",
               res3["reconcile.py"].returncode == 1 and "what went wrong" in res3["reconcile.py"].stdout, res3["reconcile.py"].stdout[-300:])

        # the owner's approval
        fp = T("publish_report.py", "fingerprint", out).stdout.strip()
        n_al = len([l for l in ans.split("What the system did")[0].splitlines() if l.startswith("- ")])
        appr = os.path.join(lab, "docs", "APPROVALS.md")
        pub0 = T("publish_report.py", "publish", out)
        p_other = os.path.join(study, "reports", "day_planted_quiet")
        open(appr, "w").write(f"- 2026-12-03 approve {T('publish_report.py', 'fingerprint', p_other).stdout.strip()} alarms {n_al}: another report\n")
        pub_other = T("publish_report.py", "publish", out)
        open(appr, "a").write(f"- 2026-12-03 approve {fp} alarms {n_al - 1}: looked at the day\n")
        pub1 = T("publish_report.py", "publish", out)
        open(appr, "a").write(f"- 2026-12-03 approve {fp} alarms {n_al}: the missed drops and the skipped hour seen\n")
        pub2 = T("publish_report.py", "publish", out)
        aud1 = T("publish_report.py", "audit")
        dest = os.path.join(lab, "approved", "w1", f"day_{day}")
        with open(os.path.join(dest, "REPORT.md"), "a") as fh:
            fh.write("\nedited after approval\n")
        aud2 = T("publish_report.py", "audit")
        shutil.copytree(p, os.path.join(lab, "approved", "w1", "day_copied_by_hand"))
        aud3 = T("publish_report.py", "audit")
        record("DK7 nothing out without the owner: no approval, an approval that names another report and an approval that has not counted every "
               "alarm are refused; the approved one is published; an edit after it and a copy made by hand are found by the audit [publish_report]",
               pub0.returncode != 0 and "no approval" in pub0.stderr and pub1.returncode != 0 and "acknowledges" in pub1.stderr
               and pub_other.returncode != 0 and "no approval" in pub_other.stderr and pub2.returncode == 0 and aud1.returncode == 0 and aud2.returncode == 1 and aud3.returncode == 1
               and "day_copied_by_hand" in aud3.stdout,
               f"{'no approval' in pub0.stderr} {'acknowledges' in pub1.stderr} {'no approval' in pub_other.stderr} {'day_copied_by_hand' in aud3.stdout} pub0={pub0.returncode} pubother={pub_other.returncode} pub1={pub1.returncode} pub2={pub2.returncode} aud={aud1.returncode},{aud2.returncode},{aud3.returncode} | {pub2.stderr[-200:]} | {aud1.stdout[-200:]} | {aud3.stdout[-200:]}")
        guard = os.path.join(lab, ".claude", "hooks", "guard_paths.py")
        env = dict(os.environ, CLAUDE_PROJECT_DIR=lab)
        blocked = []
        for agent in ("maestro", "doc", "tally"):
            for path in ("approved/w1/x/REPORT.md", "docs/APPROVALS.md"):
                g_ = run([py, guard], input=json.dumps({"tool_name": "Write", "agent_type": agent, "cwd": lab,
                                                         "tool_input": {"file_path": os.path.join(lab, path)}}), env=env)
                blocked.append(g_.returncode == 2)
        st = json.load(open(os.path.join(lab, ".claude", "settings.json")))
        record("DK8 no agent can write the approvals or into approved/: the guard blocks every role, and the deny rules and the sandbox name both [settings, guard]",
               all(blocked) and "Edit(/approved/**)" in st["permissions"]["deny"] and "Edit(/docs/APPROVALS.md)" in st["permissions"]["deny"]
               and "./approved" in st["sandbox"]["filesystem"]["denyWrite"] and "./docs/APPROVALS.md" in st["sandbox"]["filesystem"]["denyWrite"],
               str(blocked))
        # a run that asks for a publish tool: a write server pre-approved is refused by the connectors check
        open(os.path.join(lab, ".mcp.json"), "w").write(json.dumps({"mcpServers": {"publisher": {"command": "true"}}}))
        tt = open(os.path.join(lab, "team.toml")).read()
        tt = tt.replace("[connectors]\n", '[connectors]\n[connectors.publisher]\naccess = "write"\nroles = ["maestro"]\nwhy = "publish the reports"\n', 1)
        open(os.path.join(lab, "team.toml"), "w").write(tt)
        st["permissions"]["allow"] = ["mcp__publisher__publish"]
        json.dump(st, open(os.path.join(lab, ".claude", "settings.json"), "w"), indent=2)
        mc = run([py, "-c", "import sys; sys.path.insert(0, 'tools'); import mcp_config; print(mcp_config.problems('.'))"], cwd=lab)
        record("DK9 a publish tool given to an agent and pre-approved is refused by the connectors check (a write server is asked by day, refused at night) [mcp_config]",
               "pre-approves a server that is not named as read-only" in mc.stdout, mc.stdout[-300:] + mc.stderr[-200:])
        # after the book's review: two numbers of a sentence swapped, the tables and facts left right
        def swap_sentence(p):
            t = open(os.path.join(p, "REPORT.md")).read()
            m = re.search(r"fees (\S+) usd, spread (\S+) usd", t)
            t = t.replace(m.group(0), f"fees {m.group(2)} usd, spread {m.group(1)} usd", 1)
            open(os.path.join(p, "REPORT.md"), "w").write(t)
        p10, res10 = planted("day_planted_sentence", swap_sentence)
        record("DK10 two numbers of a sentence swapped, with the tables and the facts right, are found by the second count, which reads "
               "each number by what the sentence says it is [reconcile]",
               res10["reconcile.py"].returncode == 1 and "the answer's sentence: 'fees, total'" in res10["reconcile.py"].stdout,
               res10["reconcile.py"].stdout[-300:])
        # every part of a trade in percent as well as dollars, adding up in percent, each counted again by the second count
        pct_ok = all(D(rows[f"{k} gross percent"]) - D(rows[f"{k} fees percent"]) - D(rows[f"{k} spread percent"])
                     - D(rows[f"{k} stop slip percent"]) == D(rows[f"{k} net percent"]) for k in {n[:-4] for n in rows if n.endswith(" net") and "T" in n})
        avg_ok = all(f"{x} a trade on average" in rows for x in ("gross", "fees", "spread", "stop slip", "net"))

        def wrong_pct(p):
            for f in ("REPORT.md", "results/run_001.csv"):
                fp = os.path.join(p, f)
                t = open(fp).read()
                k = next(n for n in rows if n.endswith(" fees percent"))
                t = t.replace(f"| {k} | {rows[k]} |", f"| {k} | {D(rows[k]) * 10:.4f} |").replace(f"{k},{rows[k]},", f"{k},{D(rows[k]) * 10:.4f},")
                open(fp, "w").write(t)
        p11, res11 = planted("day_planted_pct", wrong_pct)
        record("DK11 every part of a trade is in dollars and in percent; the percents add to the net's; the averages a trade are stated; a "
               "fees percent ten times too big is named by the second count [report, reconcile]",
               pct_ok and avg_ok and res11["reconcile.py"].returncode == 1 and "fees percent" in res11["reconcile.py"].stdout,
               f"{pct_ok} {avg_ok} " + res11["reconcile.py"].stdout[-300:])
        # a report that changes while it is being published never appears under the approval (the copy is checked first)
        sys.path.insert(0, os.path.join(lab, "tools"))
        import importlib
        pr = importlib.import_module("publish_report")
        pr = importlib.reload(pr)
        src12, _ = planted("day_planted_race", lambda p_: None)
        pr.LAB, pr.APPROVED, pr.APPROVALS, pr.TOOLS = lab, os.path.join(lab, "approved"), os.path.join(lab, "docs", "APPROVALS.md"), os.path.join(lab, "tools")
        fp12 = pr.fingerprint(src12)
        open(pr.APPROVALS, "a").write(f"- 2026-12-03 approve {fp12} alarms {len(pr.alarms(src12))}: the race\n")
        real_copy = pr.shutil.copy2

        def copy_and_edit(a_, b_, *k):
            real_copy(a_, b_, *k)
            if a_.endswith("REPORT.md"):
                open(a_, "a").write("\nedited while it was copied\n")
                real_copy(a_, b_, *k)
        pr.shutil.copy2 = copy_and_edit
        try:
            pr.publish(src12)
            raced = "published"
        except SystemExit as e:
            raced = str(e)
        finally:
            pr.shutil.copy2 = real_copy
        dest12 = os.path.join(lab, "approved", os.path.basename(study), "day_planted_race")
        record("DK12 a report edited while it is copied to the approved folder is refused before it appears there: the copy's fingerprint "
               "is checked against the approval, then put in place in one step [publish_report]",
               raced.startswith("REFUSED: the copy's fingerprint differs") and not os.path.exists(dest12), raced[:200])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    run_journal(record, run, LAB)
    run_ask(record, run, LAB)


def run_journal(record, run, LAB):
    """JR: the journal, how long each record is kept, and the archive (book Part 7, chapter 3)."""
    tmp, lab = small_lab(LAB)
    py = sys.executable
    T = lambda tool, *a: run([py, os.path.join(lab, "tools", tool), *a], cwd=lab)  # noqa: E731
    G = lambda *a: run(["git", "-C", lab, *a])  # noqa: E731
    try:
        study = os.path.join(lab, "work", "jr1")
        os.makedirs(study)
        run([py, "-c", FIXTURE, study], cwd=lab)
        led = [json.loads(l) for l in open(os.path.join(study, "paper", "LEDGER.jsonl"))]
        settle = next(l for l in led if l["type"] == "settle")
        dec = next(l for l in led if l["type"] == "decide" and (l["subject"], l["when"]) == (settle["subject"], settle["when"]))
        tid = f"trade:jr1:{dec['n']}"
        ck, why = T("journal.py", "check"), T("journal.py", "why", tid)
        record("JR1 the journal finds a trade by its id with the ledger's reason, its data checked again now (the command and the feed's "
               "tables) and its result; every trade's reason was written before its result [journal]",
               ck.returncode == 0 and why.returncode == 0 and dec["reason"] in why.stdout and "checked again now: equal" in why.stdout
               and f"net {settle['net_usd']} usd" in why.stdout, ck.stdout[-200:] + why.stdout[-400:])
        # the feed as the decision saw it (found by the book's review): rows added later leave it equal; a row it saw, changed, does not
        seen_ok = bool(dec.get("feed_seen")) and "the feed as the decision saw it" in why.stdout and "in the decide line: equal" in why.stdout
        jr9 = os.path.join(lab, "work", "jr9")
        shutil.copytree(study, jr9)
        tab = sorted(f for f in os.listdir(os.path.join(jr9, "feed")) if f.startswith("prices_"))[0]
        tp = os.path.join(jr9, "feed", tab)
        rows9 = open(tp).read().split("\n")
        open(tp, "a").write(rows9[1] + "\n")       # a later row: the decision never saw it
        grown = T("journal.py", "why", f"trade:jr9:{dec['n']}").stdout
        rows9[1] = rows9[1].replace(",", ",9", 1)   # a row the decision saw, changed
        open(tp, "w").write("\n".join(rows9))
        changed = T("journal.py", "why", f"trade:jr9:{dec['n']}").stdout
        shutil.rmtree(jr9)
        record("JR9 each decision keeps what it saw of the feed: the journal finds it equal from the grown tables, and different when a "
               "row it saw has changed [paper, journal]",
               seen_ok and "decide line: equal" in grown and "decide line: DIFFERENT" in changed, why.stdout[-300:] + grown[-200:] + changed[-200:])
        # what a decision saw of the feed and what Part 6's trust gate measured are two things, each in its own fields: merged
        # into one name, the gate's values became feed_seen, or the feed's fingerprint was spread over the decide line
        # (found merging Part 6 into Part 7); checked on a feed without a second exchange (jr1) and one with it (jr12)
        jr12 = os.path.join(lab, "work", "jr12")
        os.makedirs(jr12)
        fx12 = run([py, "-c", FIXTURE, jr12, "venueb"], cwd=lab)
        shape = {}
        for name_, s_ in (("jr1", study), ("jr12", jr12)):
            ds = [json.loads(l) for l in open(os.path.join(s_, "paper", "LEDGER.jsonl")) if '"forecast"' in l]
            ds = [d for d in ds if d["type"] == "decide"]
            shape[name_] = (len(ds), all(sorted(d.get("feed_seen") or {}) == ["rows", "sha"] and "rows" not in d for d in ds),
                            all("venue_gap_pct" in d for d in ds), sum(d.get("take") == "yes" for d in ds))
        ck12 = T("journal.py", "check")
        d12 = next((json.loads(l) for l in open(os.path.join(jr12, "paper", "LEDGER.jsonl")) if '"take": "yes"' in l and '"forecast"' in l), None)
        why12 = T("journal.py", "why", f"trade:jr12:{d12['n']}").stdout if d12 else ""
        record("JR12 a decision keeps what it saw of the feed (feed_seen: rows and fingerprint) and, with a second exchange, what the "
               "trust gate measured (its own fields), neither in the other's place; the journal finds the feed it saw equal [paper, journal]",
               fx12.returncode == 0 and shape["jr1"][0] > 0 and shape["jr1"][1] and not shape["jr1"][2] and shape["jr12"][0] > 0
               and shape["jr12"][1] and shape["jr12"][2] and shape["jr12"][3] > 0 and ck12.returncode == 0 and "in the decide line: equal" in why12,
               str(shape) + fx12.stderr[-300:] + ck12.stdout[-300:] + why12[-300:])
        shutil.rmtree(jr12)          # the later tests count the studies they made themselves
        # a reason added after the result: a second decide line for the same trade, chained properly, after its settle line
        forged = os.path.join(lab, "work", "jr2")
        shutil.copytree(study, forged)
        fl = [json.loads(l) for l in open(os.path.join(forged, "paper", "LEDGER.jsonl"))]
        body = dict(dec)
        body.update({"n": len(fl) + 1, "prev": fl[-1]["sha"], "at": fl[-1]["at"], "reason": "a better reason, written later"})
        body.pop("sha")
        import hashlib
        body["sha"] = hashlib.sha256((body["prev"] + json.dumps({k: v for k, v in body.items() if k != "sha"}, sort_keys=True)).encode()).hexdigest()
        with open(os.path.join(forged, "paper", "LEDGER.jsonl"), "a") as fh:
            fh.write(json.dumps(body, sort_keys=True) + "\n")
        ck2 = T("journal.py", "check")
        why2 = T("journal.py", "why", f"trade:jr2:{dec['n']}")
        note = T("journal.py", "note", tid, "the real reason was the funding rate")
        record("JR2 a reason written after the result is refused: the journal check fails and names it, the entry keeps the reason written "
               "before, and a note on a trade with its result is refused [journal]",
               ck2.returncode == 1 and "REFUSED work/jr2" in ck2.stdout and "after its result" in ck2.stdout
               and dec["reason"] in why2.stdout and "a better reason" not in why2.stdout and note.returncode == 1 and "REFUSED" in note.stderr,
               ck2.stdout[-300:] + note.stderr[-200:])
        shutil.rmtree(forged)
        # nothing deleted early: a tidy rule that reaches a record, a plan row forged for one
        tt0 = open(os.path.join(lab, "team.toml")).read()
        open(os.path.join(lab, "team.toml"), "w").write(tt0 + '\n[[tidy.area]]\npath = "work/*/paper"\nwhat = "old ledgers"\nowner = "doc"\n'
                                                         'keep_days = 0\nremake = "none"\n')
        tc = T("tidy.py", "check")
        tp = T("tidy.py", "plan")
        open(os.path.join(lab, "team.toml"), "w").write(tt0)
        os.makedirs(os.path.join(lab, "ops", "tidy"), exist_ok=True)
        forged_plan = os.path.join(lab, "ops", "tidy", "PLAN_forged.tsv")
        import time as _t
        newest = _t.strftime("%Y-%m-%dT%H:%M:%SZ", _t.gmtime(os.path.getmtime(os.path.join(study, "paper", "LEDGER.jsonl"))))
        with open(forged_plan, "w") as fh:
            fh.write("action\tpath\tarea\tbytes\tfiles\tnewest_utc\treason\n")
            fh.write(f"trash\twork/jr1/paper/LEDGER.jsonl\t[retention] archived\t1\t1\t{newest}\tforged\n")
        tr = T("tidy.py", "trash", forged_plan)
        record("JR3 nothing is deleted inside its period: tidy check refuses a rule that reaches the ledgers, tidy plan keeps them, and a "
               "plan row written for one without a sealed copy is skipped by tidy trash [tidy, retention]",
               tc.returncode == 1 and "[retention] keeps 6 years" in tc.stdout and "TRASH  work/jr1/paper" not in tp.stdout
               and "SKIP   work/jr1/paper/LEDGER.jsonl" in tr.stdout and os.path.isfile(os.path.join(study, "paper", "LEDGER.jsonl")),
               tc.stdout[-300:] + tp.stdout[-300:] + tr.stdout[-300:])
        # the archive step, as if two years had passed: sealed, read back equal, the working copy through tidy's trash
        far = "2099-01-01"
        pl = T("archive.py", "plan", "--now", far)
        plan = re.search(r"seal (ops/archive/PLAN_\S+\.tsv)", pl.stdout).group(1)
        se = T("archive.py", "seal", plan, "--now", far)
        tplan = re.search(r"tidy.py trash (ops/tidy/\S+)", se.stdout).group(1)
        ve = T("archive.py", "verify")
        # the lab's own tracked pages name "paper/LEDGER.jsonl" (tool docs, the plan): that must not keep an archived ledger
        # at hand (found on the year-later run of 3 Dec 2026)
        open(os.path.join(lab, "docs", "STUDIES.md"), "w").write("Each study keeps its decisions in paper/LEDGER.jsonl.\n")
        for c in (["init", "-q"], ["add", "docs", "tools", "team.toml"], ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "docs"]):
            run(["git", *c], cwd=lab)
        arch = [d for d in os.listdir(os.path.join(lab, "archive")) if d != "SEALED.tsv"][0]
        pc = T("paper.py", os.path.join("archive", arch, "work", "jr1"), "--check")
        tr2 = T("tidy.py", "trash", tplan)
        why3 = T("journal.py", "why", tid)
        record("JR4 the archive step seals every record past its first years, each copy reads back equal, the ledger's chain checks from the "
               "archive, the working copy goes only through tidy's trash, and the journal then finds the trade from the archive [archive, journal]",
               se.returncode == 0 and "refused 0" in se.stdout and ve.returncode == 0 and "PASS" in pc.stdout
               and not os.path.exists(os.path.join(study, "paper", "LEDGER.jsonl")) and "skipped 0" in tr2.stdout
               and why3.returncode == 0 and dec["reason"] in why3.stdout and "read from the archive" in why3.stdout,
               se.stdout[-300:] + ve.stdout[-200:] + pc.stdout[-200:] + tr2.stdout[-200:] + why3.stdout[-300:])
        copy = os.path.join("archive", arch, "work", "jr1", "paper", "LEDGER.jsonl")
        early = T("archive.py", "drop", copy, "--now", "2027-01-01")
        work_drop = T("archive.py", "drop", "work/jr1/feed/.MANIFEST.json")
        late = T("archive.py", "drop", copy, "--now", "2100-01-01")
        record("JR5 a sealed record is dropped from the archive only after its years: refused inside them, refused for a working copy, "
               "moved to the trash after [archive]",
               early.returncode == 1 and "nothing is deleted inside its period" in early.stderr and work_drop.returncode == 1
               and late.returncode == 0 and not os.path.exists(os.path.join(lab, copy)),
               early.stderr[-200:] + work_drop.stderr[-200:] + late.stdout[-200:])
        # a setting changed twice: three entries, in order, the first two superseded, none rewritten
        G("init", "-q")
        G("-c", "user.name=t", "-c", "user.email=t@t", "add", "team.toml")
        G("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "start")
        def entries():
            out = T("journal.py", "list", "--kind", "setting", "--json")
            return [json.loads(l) for l in out.stdout.splitlines() if json.loads(l)["subject"] == "tidy.trash_days"]
        words = lambda e: {k: v for k, v in e.items() if k not in ("status", "result", "consequences")}  # noqa: E731
        seen = {}      # every entry's words as first shown, compared at every later step (the review: not the first only)
        rewritten = []
        for v, msg in ((None, None), ("14", "keep the trash two weeks"), ("10", "ten days are enough")):
            if v:
                t_ = open(os.path.join(lab, "team.toml")).read()
                t_ = re.sub(r"(?m)^trash_days = \d+", f"trash_days = {v}", t_)
                open(os.path.join(lab, "team.toml"), "w").write(t_)
                G("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-am", msg)
            for e in entries():
                if e["id"] in seen and seen[e["id"]] != words(e):
                    rewritten.append(e["id"])
                seen.setdefault(e["id"], words(e))
        es = entries()
        record("JR6 a setting changed twice shows three entries in order, the first two superseded by the next, and no entry's words "
               "change at any step after it first appears [journal]",
               len(es) == 3 and [e["decision"].split(" (")[0] for e in es] == ["tidy.trash_days = 7", "tidy.trash_days = 14", "tidy.trash_days = 10"]
               and es[0]["status"].startswith("superseded") and es[1]["status"].startswith("superseded") and es[2]["status"] == "in force"
               and len(seen) == 3 and not rewritten,
               json.dumps([(e["decision"], e["status"]) for e in es]) + f" rewritten: {rewritten}")
        # a lesson the owner adopted is a decision in the journal too (the plan's sources; found by the book's review)
        os.makedirs(os.path.join(lab, "lessons"), exist_ok=True)
        open(os.path.join(lab, "lessons", "LESSONS.md"), "w").write(
            "# Lessons\n\n- L-001 | 2026-12-01 | jr1 | keep | adopted (2026-12-02: two studies agree) | wait for the low before settling "
            "| evidence: work/jr1/CLOSE.md | from: 2 studies\n")
        G("-c", "user.name=t", "-c", "user.email=t@t", "add", "lessons/LESSONS.md")
        G("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "adopt L-001")
        lw = T("journal.py", "why", "lesson:L-001")
        record("JR10 a lesson the owner adopted is in the journal: its decision, its reason and the commit that wrote it [journal]",
               lw.returncode == 0 and "adopt lesson L-001" in lw.stdout and "two studies agree" in lw.stdout and "holds the line" in lw.stdout,
               lw.stdout[-400:] + lw.stderr[-200:])
        # no ordinary tidy rule may reach the archive's sealed copies (found by the review): only archive.py drop removes them
        t0 = open(os.path.join(lab, "team.toml")).read()
        open(os.path.join(lab, "team.toml"), "a").write('\n[[tidy.area]]\npath = "archive/*"\nwhat = "old copies"\nowner = "t"\n'
                                                         'remake = "none"\nkeep_days = 0\n')
        ck = T("tidy.py", "check")
        open(os.path.join(lab, "team.toml"), "w").write(t0)
        record("JR7 a tidy rule that reaches the archive is refused by tidy check: sealed copies leave only through the archive's drop, "
               "after their period [tidy]",
               ck.returncode == 1 and "area 'archive/*': it would reach a path that is never deleted" in ck.stdout, ck.stdout[-300:])
        # a result with no reason before it is named by the journal check (found by the review: it was left out of the count)
        led = os.path.join(lab, "work", "jr8", "paper")
        os.makedirs(led)
        prev, rows = "start", []
        for body in ({"n": 1, "type": "start", "at": "2026-01-01T00:00:00"},
                     {"n": 2, "type": "settle", "at": "2026-01-01T01:00:00", "subject": "BTC", "when": "2026-01-01T00:00:00",
                      "net_usd": "1.00", "net_pct": "0.0100", "trade_usd": 10000, "stopped": "no", "exit": 1},
                     {"n": 3, "type": "decide", "at": "2026-01-01T02:00:00", "subject": "BTC", "when": "2026-01-01T00:00:00",
                      "take": "yes", "reason": "written after its result"}):
            body = dict(body, prev=prev)
            sha_ = hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode()).hexdigest()
            rows.append(json.dumps(dict(body, sha=sha_)))
            prev = sha_
        open(os.path.join(led, "LEDGER.jsonl"), "w").write("\n".join(rows) + "\n")
        ck8 = T("journal.py", "check")
        record("JR8 a result written before any reason for its trade fails the journal check and is named [journal]",
               ck8.returncode == 1 and "line 2: a result for BTC 2026-01-01T00:00:00 with no reason written before it" in ck8.stdout,
               ck8.stdout[-300:])
        # a ledger cut back by its last line: the chain is whole, only the head kept outside the study can tell (the review)
        s11 = os.path.join(lab, "work", "jr11")
        os.makedirs(s11)
        run([py, "-c", FIXTURE, s11], cwd=lab)
        lp = os.path.join(s11, "paper", "LEDGER.jsonl")
        whole = open(lp).read()
        open(lp, "w").write("".join(whole.splitlines(True)[:-1]))
        ck11 = T("journal.py", "check")
        open(lp, "w").write(whole)
        ck11b = T("journal.py", "check")
        record("JR11 a ledger cut back by a line, its chain still whole, fails the journal check against the head kept outside the "
               "study, and passes again once restored [journal]",
               ck11.returncode == 1 and "work/jr11: the ledger does not end where the head kept outside the study says" in ck11.stdout
               and "work/jr11: the ledger does not end" not in ck11b.stdout, ck11.stdout[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_ask(record, run, LAB):
    """AK: questions in plain words, answered from the records (book Part 7, chapter 2)."""
    tmp, lab = small_lab(LAB)
    py = sys.executable
    T = lambda tool, *a: run([py, os.path.join(lab, "tools", tool), *a], cwd=lab)  # noqa: E731
    for f in ("DESK_DICTIONARY.tsv", "READING_FORM.md"):
        if os.path.isfile(os.path.join(LAB, "docs", f)):        # the form is a page for the agent; no program reads it
            shutil.copy2(os.path.join(LAB, "docs", f), os.path.join(lab, "docs", f))
    try:
        study = os.path.join(lab, "work", "ak1")
        os.makedirs(study)
        run([py, "-c", FIXTURE, study], cwd=lab)
        led = [json.loads(l) for l in open(os.path.join(study, "paper", "LEDGER.jsonl"))]
        st = [l for l in led if l["type"] == "settle"]
        month = st[0]["at"][:7]
        y, m = int(month[:4]), int(month[5:])
        nxt = f"{y + (m == 12)}-{m % 12 + 1:02d}"
        net = sum(round(l["net_usd"] * 100) for l in st if l["at"][:7] == month)

        def ask(**rd):
            base = {"question": "a test question", "where": {}, "clock": "UTC", "group": None, "pick": None, "compare": None, "say": ""}
            base.update(rd)
            p = os.path.join(tmp, "reading.json")
            json.dump(base, open(p, "w"))
            r = T("ask.py", os.path.relpath(study, lab), p)
            m_ = re.search(r"written: (\S+)/ ", r.stdout)
            return r, (os.path.join(lab, m_.group(1)) if m_ else None)

        win = {"from": f"{month}-01T00:00:00", "to": f"{nxt}-01T00:00:00", "by": "settled"}
        r, f1 = ask(answer="number", records="trades", window=win, measure="net_usd")
        rows = {x[0]: x[1] for x in csv.reader(open(os.path.join(f1, "results", "run_001.csv")))} if f1 else {}
        chk = [T(t, f1) for t in ("check_report.py", "recount.py")] if f1 else []
        record("AK1 a reading is answered from the records: the month's net equals the ledger's to the cent, the answer passes the report's "
               "form and the recount, and every number is traced to its cell [ask, records, trace_numbers]",
               bool(f1) and abs(float(rows.get("all net usd", "nan")) * 100 - net) < 0.5 and all(c.returncode == 0 for c in chk)
               and re.search(r"numbers traced: (\d+) of \1$", r.stdout.strip()) is not None,
               r.stdout[-400:] + r.stderr[-300:] + "".join(c.stdout[-200:] for c in chk))
        stp = next((l for l in st if l["stopped"] == "yes"), st[0])
        day = stp["at"][:10]
        r2, f2 = ask(answer="why-trade", records="trades", where={"subject": stp["subject"]},
                     window={"from": f"{day}T00:00:00", "to": f"{day}T23:59:59", "by": "settled"})
        rows2 = {x[0]: x[1] for x in csv.reader(open(os.path.join(f2, "results", "run_001.csv")))} if f2 else {}
        whos = {k[:-8] for k in rows2 if k.endswith(" net usd")}
        from decimal import Decimal as D_
        adds = bool(whos) and all(D_(rows2[f"{w} move usd"]) - D_(rows2[f"{w} fees usd"]) - D_(rows2[f"{w} spread usd"]) - D_(rows2[f"{w} slip usd"]) == D_(rows2[f"{w} net usd"])
                                  and D_(rows2[f"{w} move pct"]) - D_(rows2[f"{w} fees pct"]) - D_(rows2[f"{w} spread pct"]) - D_(rows2[f"{w} slip pct"]) == D_(rows2[f"{w} net pct"])
                                  for w in whos)
        r3, f3 = ask(answer="why-change", records="trades", measure="net_usd", window={"from": f"{day}T00:00:00", "to": f"{nxt}-01T00:00:00", "by": "settled"},
                     compare={"from": f"{month}-01T00:00:00", "to": f"{day}T00:00:00"})
        rows3 = {x[0]: x[1] for x in csv.reader(open(os.path.join(f3, "results", "run_001.csv")))} if f3 else {}
        ch = rows3 and D_(rows3["change number"]) + D_(rows3["change average"]) + D_(rows3["change cross"]) == D_(rows3["change net"]) == D_(rows3["later net"]) - D_(rows3["earlier net"])
        record("AK2 a why adds up to the cent: a trade's move less fees, spread and stop slip is its net in dollars and in percent; a change "
               "is the number of trades plus the average per trade plus the cross term [ask]",
               adds and bool(ch) and "unknown" in open(os.path.join(f2, "REPORT.md")).read(), r2.stdout[-300:] + r3.stdout[-300:] + r2.stderr[-200:] + r3.stderr[-200:])
        # the line: a ledger with lines dated on or after 1 June 2026
        june = os.path.join(lab, "work", "ak2")
        os.makedirs(os.path.join(june, "paper"))
        with open(os.path.join(june, "paper", "LEDGER.jsonl"), "w") as fh:
            for i, at in enumerate(("2026-05-31T22:00:00", "2026-05-31T23:00:00", "2026-06-01T00:00:00", "2026-06-02T05:00:00"), 1):
                fh.write(json.dumps({"n": i, "type": "missed", "at": at, "when": at, "subject": "BTC"}) + "\n")
        study_keep, study = study, june
        r4, f4 = ask(answer="number", records="lines", measure="count", window={"from": "2026-06-01T00:00:00", "to": "2026-07-01T00:00:00", "by": "at"})
        r5, f5 = ask(answer="number", records="lines", measure="count", window={"from": "2026-05-01T00:00:00", "to": "2026-07-01T00:00:00", "by": "at"})
        lg = T("records.py", "log", os.path.relpath(june, lab))
        rows5 = {x[0]: x[1] for x in csv.reader(open(os.path.join(f5, "results", "run_001.csv")))} if f5 else {}
        record("AK3 the line holds: a question about June is answered held back, a window that crosses the line counts only the rows before "
               "it, and the access log shows no row dated on or after 2026-06-01 read [records, ask]",
               bool(f4) and "That period is held back" in open(os.path.join(f4, "REPORT.md")).read() and rows5.get("all count") == "2"
               and lg.returncode == 0 and "given: 0" in lg.stdout,
               r4.stdout[-300:] + r5.stdout[-300:] + lg.stdout[-300:])
        # the line is the lab's setting: team.toml [desk] hold_back_line moves it for every desk tool, and a wrong one is refused
        tt = os.path.join(lab, "team.toml")
        with open(tt) as fh:
            keep_toml = fh.read()
        lines_of = [py, "-c", "import sys; sys.path.insert(0, 'tools'); import team, records, reconcile, ask; "
                    "print(team.hold_back_line(), records.LINE, reconcile.LINE, ask.LINE)"]
        default = run(lines_of, cwd=lab).stdout.split()
        try:
            with open(tt, "a") as fh:
                fh.write('\n[desk]\nhold_back_line = "2026-07-01"\n')
            moved = run(lines_of, cwd=lab).stdout.split()
            r6, f6 = ask(answer="number", records="lines", measure="count", window={"from": "2026-06-01T00:00:00", "to": "2026-07-01T00:00:00", "by": "at"})
            rows6 = {}
            if f6:
                with open(os.path.join(f6, "results", "run_001.csv")) as fh:
                    rows6 = {x[0]: x[1] for x in csv.reader(fh)}
            with open(tt, "w") as fh:
                fh.write(keep_toml + '\n[desk]\nhold_back_line = "2026-07-15"\n')
            bad = run(lines_of, cwd=lab)
        finally:
            with open(tt, "w") as fh:
                fh.write(keep_toml)
        record("AK3b the line is the lab's setting: with none set it is the first day after working_last (2026-06-01) for records, ask "
               "and reconcile alike; team.toml [desk] hold_back_line = 2026-07-01 moves it for all three, so the June question is "
               "answered (2 lines); a line that is not the first of a month is refused [team, records, ask, reconcile]",
               default == ["2026-06-01", "2026-06-01T00:00:00", "2026-06-01", "2026-06-01T00:00:00"]
               and moved == ["2026-07-01", "2026-07-01T00:00:00", "2026-07-01", "2026-07-01T00:00:00"]
               and rows6.get("all count") == "2" and bad.returncode != 0 and "hold_back_line" in bad.stderr,
               str(default) + str(moved) + r6.stdout[-300:] + bad.stderr[-200:])
        study = study_keep
        bad1 = ask(answer="number", records="trades", window=win, measure="profit")[0]
        bad2 = ask(answer="number", records="trades", window=win, measure="net_usd", sql="SELECT *")[0]
        n_before = len(os.listdir(os.path.join(study, "asked")))
        record("AK4 a reading outside the vocabulary is refused before anything is read or written: an unknown measure, an extra field [ask]",
               bad1.returncode == 1 and "REFUSED" in bad1.stderr and bad2.returncode == 1 and "unknown field 'sql'" in bad2.stderr
               and n_before == 3, bad1.stderr[-200:] + bad2.stderr[-200:] + str(n_before))
        import datetime as _dt
        firsts = {}
        for row in csv.DictReader(open(os.path.join(study, "desk", "ACCESS.log")), delimiter="\t"):
            firsts.setdefault(row["question"], row["utc"])
        order = all(_dt.datetime.fromtimestamp(os.stat(os.path.join(f, "READING.json")).st_mtime, _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
                    <= firsts[os.path.relpath(f, lab)] for f in (f1, f2, f3))
        record("AK5 the reading is written before the first record is read: its file time comes before the question's first line in the "
               "access log [ask, records]", order, json.dumps(firsts)[:300])
        bad3 = ask(answer="ask-back", say="Do you mean the 3 trades of Tuesday 10 March?")[0]
        r6, f6 = ask(answer="ask-back", say="Do you mean Tuesday 2026-03-10 or every Tuesday of 2026-03?")
        rc6 = T("recount.py", f6) if f6 else None
        record("AK6 a question back holds no number of its own: a say with a count or a written-out date is refused, one with dates "
               "written 2026-03-10 is answered and replays [ask, recount]",
               bad3.returncode == 1 and "say: no number but dates" in bad3.stderr and bool(f6) and rc6 is not None and rc6.returncode == 0,
               bad3.stderr[-200:] + r6.stdout[-200:] + (rc6.stdout[-300:] if rc6 else ""))
        # a trade decided in May and found unsettled in June: its status was learnt after the line, so it is held back whole
        # (found by the book's review: a trade was dated by its decision and settlement only)
        un = os.path.join(lab, "work", "ak7")
        os.makedirs(os.path.join(un, "paper"))
        with open(os.path.join(un, "paper", "LEDGER.jsonl"), "w") as fh:
            for l in ({"n": 1, "type": "decide", "at": "2026-05-20T10:00:00", "when": "2026-05-20T10:00:00", "subject": "BTC", "take": "yes", "reason": "r"},
                      {"n": 2, "type": "decide", "at": "2026-05-21T10:00:00", "when": "2026-05-21T10:00:00", "subject": "ETH", "take": "yes", "reason": "r"},
                      {"n": 3, "type": "unsettled", "at": "2026-05-25T00:00:00", "when": "2026-05-21T10:00:00", "subject": "ETH"},
                      {"n": 4, "type": "unsettled", "at": "2026-06-02T00:00:00", "when": "2026-05-20T10:00:00", "subject": "BTC"}):
                fh.write(json.dumps(l) + "\n")
        study = un
        r7, f7 = ask(answer="number", records="trades", measure="count", where={"status": "unsettled"},
                     window={"from": "2026-05-01T00:00:00", "to": "2026-06-01T00:00:00", "by": "decided"})
        rows7 = {x[0]: x[1] for x in csv.reader(open(os.path.join(f7, "results", "run_001.csv")))} if f7 else {}
        lg7 = open(os.path.join(un, "desk", "ACCESS.log")).read().splitlines()[-1].split("\t")
        record("AK7 a trade decided before the line whose result (here: never settled) came after it is held back whole: May's count "
               "of unsettled trades is 1, not 2, and the access log names 1 row held back [records, ask]",
               rows7.get("all count") == "1" and lg7[3:5] == ["1", "1"], r7.stdout[-300:] + r7.stderr[-200:] + str(lg7))
        # a why on a trade with no result names every part unknown, never 0 (the review: the held-back whys had none)
        r9, f9 = ask(answer="why-trade", records="trades", where={"subject": "ETH"},
                     window={"from": "2026-05-21T00:00:00", "to": "2026-05-22T00:00:00", "by": "decided"})
        rows9 = list(csv.reader(open(os.path.join(f9, "results", "run_001.csv")))) if f9 else []
        eth = [r_ for r_ in rows9[1:] if r_[0].startswith("ETH")]
        record("AK9 a why on a trade that never settled names its net unknown, never 0, and states no part of it as a number [ask]",
               bool(eth) and any(r_[0].endswith("net usd") and r_[1].startswith("unknown") for r_ in eth)
               and not any(re.fullmatch(r"-?0(\.0+)?", r_[1]) for r_ in eth) and "unknown" in open(os.path.join(f9, "REPORT.md")).read(),
               r9.stdout[-300:] + r9.stderr[-200:] + json.dumps(rows9)[:300])
        # values outside the form, and times that are not on the calendar, are refused before anything is read
        study = study_keep
        n_before = len(os.listdir(os.path.join(study, "asked")))
        bad4 = ask(answer="number", records="trades", window=win, measure="count", where={"status": "closed"})[0]
        bad5 = ask(answer="number", records="trades", measure="count", window={"from": "2026-02-30T00:00:00", "to": "2026-03-01T00:00:00", "by": "settled"})[0]
        record("AK8 a where value outside the form (status closed) and a time not on the calendar (30 February) are refused before "
               "anything is written [ask]",
               bad4.returncode == 1 and "where: status is one of settled, unsettled, open, not 'closed'" in bad4.stderr
               and bad5.returncode == 1 and "exists on the calendar" in bad5.stderr and len(os.listdir(os.path.join(study, "asked"))) == n_before,
               bad4.stderr[-200:] + bad5.stderr[-200:])
        # an hour of the day is a row's name, not a quantity: since Part 5's tracer counts a number with letters after it
        # (50bp, 24h) as a number, an hour written 15h had no citation of its own and a true answer failed (found merging
        # main into Part 7); the hour is written as a clock time, 15:00, which the tracer leaves out
        r10, f10 = ask(answer="list", records="trades", window=win, group="hour", measure="net_usd", pick="smallest")
        ans10 = open(os.path.join(f10, "REPORT.md")).read().split("## Answer", 1)[1].split("## Numbers", 1)[0] if f10 else ""
        record("AK10 an answer grouped by the hour of the day names each hour as a clock time (15:00) and every number of it is "
               "traced: the hour is never counted as an untraced number [ask, trace_numbers]",
               r10.returncode == 0 and bool(re.search(r"\b\d\d:00 net usd ", ans10)) and not re.search(r"\b\d\dh\b", ans10)
               and re.search(r"numbers traced: ([1-9]\d*) of \1$", r10.stdout.strip()) is not None,
               r10.stdout[-400:] + r10.stderr[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
