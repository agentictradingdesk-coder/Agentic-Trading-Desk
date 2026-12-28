"""Drill for tools/archie/pages.py, the weekly clean-up (lab owner, TESTLAB seat, 9 Dec 2026; the lessons table, 9 Dec 2026
evening: the pages are printed from lessons/LESSONS.tsv). Exit 0 = every check passes."""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import curate_check as cc  # noqa: E402
L = cc.lib()
PY = sys.executable
FAILS = []


def say(ok, what, seen=""):
    print(f"{'PASS' if ok else 'FAIL'}  {what}" + ("" if ok else f"   seen: {str(seen)[:300]}"))
    if not ok:
        FAILS.append(what)


def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(t)


def run(*a):
    r = subprocess.run([PY, "-B", os.path.join(HERE, "pages.py")] + list(a), capture_output=True, text=True, timeout=120)
    return r.returncode, r.stdout + r.stderr


def tsv(p):
    if not os.path.exists(p):
        return []
    L = open(p).read().splitlines()
    h = L[0].split("\t")
    return [dict(zip(h, x.split("\t"))) for x in L[1:] if x.strip()]


T = tempfile.mkdtemp(prefix="drill_pages_")
try:
    pg, ls, d = f"{T}/docs", f"{T}/lessons", f"{T}/work/cleanup_20261213"
    put(f"{T}/ops/x.md", "kept\n")
    head = "| id | what went wrong | the rule now | held by |\n|---|---|---|---|\n"
    put(f"{pg}/CODING_LESSONS.md", "# Coding lessons\n\n" + head +
        "| CL01 | a file was overwritten | read a file before you write over it with the Write tool | PROGRAM |\n"
        "| CA001 | (2026-12-08, baker) lost two sections | read a file before you write over it with Write | WORDS (evidence " + T + "/ops/x.md) |\n"
        "| CA002 | (2026-12-08, tester) a gone log | keep the receipts of every run in its folder | WORDS (evidence /nonexistent/run.log) |\n"
        "| CA003 | (2026-12-08, tidy) broken twice | type an excluded command exactly as the exclusion names it | WORDS |\n")
    L.convert(ls, pg, out=ls)         # the toy pages into the table, then printed from it
    L.print_pages(ls, pg)
    say(open(f"{pg}/CODING_LESSONS.md").read().startswith(L.PRINTED) and len(L.read_table(ls)) == 4,
        "P0 the toy page goes into the table (4 rows) and is printed from it, marked do not edit")
    put(f"{ls}/REPEATS.tsv", "filed_utc\tpage_id\tmember\tdate\tcand_id\tevidence_file\tevidence_line\twhat\n"
        "x\tCA003\ttidy\t2026-12-09\ta\tf\tl\tw\nx\tCA003\ttidy\t2026-12-10\tb\tf\tl\tw\n")
    rc, o = run("audit", d, "--pages-dir", pg, "--lessons-dir", ls)
    au = tsv(f"{d}/AUDIT.tsv")
    kinds = sorted((x["kind"], x["ids"]) for x in au)
    say(kinds == [("BROKEN", "CA003"), ("GONE", "CA002"), ("SAME", "CL01,CA001")], "P1 audit: rows that say the same, a row whose "
        "evidence is gone, a rule broken twice", kinds)
    rc, o = run("apply", d, "--pages-dir", pg, "--lessons-dir", ls, "--agent-cmd", "true")
    say(rc == 3 and "no decision" in o, "P2 apply refuses while an item has no decision", o)
    ids = {x["kind"]: x["item_id"] for x in au}
    H = "item_id\tdecision\tids\tnew_rule\ttopic\tapplies_to\twhy\n"
    put(f"{d}/DECIDED.tsv", H + f"{ids['SAME']}\tMERGE\tCL01,CA001\tread a file before you write over it with the Write tool, and add "
        f"a section instead\tcoding\tall\tthe two rows say the same thing\n{ids['GONE']}\tRETIRE\tCA002\t\t\t\tits evidence is gone and "
        f"no run keeps receipts there any more\n{ids['BROKEN']}\tKEEP\tCA003\t\t\t\tright; its step gets the change\n")
    fake = f"{T}/fake.py"
    put(fake, "import sys, json\np = sys.stdin.read()\nitems = json.loads(p.rsplit(chr(10) + chr(10), 1)[1])\n"
        "print(json.dumps([{'id': i['id'], 'verdict': 'disagree' if 'NONSENSE' in i['why'] else 'agree', 'topic': '-', 'why': 'fake'} for i in items]))\n")
    before = open(f"{pg}/CODING_LESSONS.md").read()
    rc, o = run("apply", d, "--pages-dir", pg, "--lessons-dir", ls, "--agent-cmd", f"{PY} {fake}")
    after = open(f"{pg}/CODING_LESSONS.md").read()
    say(rc == 0 and after.startswith(before) and "## Clean-up by Archie" in after and "| CA004 | merged from CL01, CA001" in after,
        "P3 a merge adds one new row under a clean-up section; every old line stays (append only)", o)
    tb = {r["id"]: r for r in L.read_table(ls)}
    ret = {i: r["note"] for i, r in tb.items() if r["status"] == "retired"}
    say(set(ret) == {"CL01", "CA001", "CA002"} and "merged into CA004" in ret["CL01"] and "evidence is gone" in ret["CA002"]
        and tb["CL01"]["replaced_by"] == "CA004" and tb["CA004"]["applies_to"] == "all",
        "P4 the merged-away ids and the retired one keep their rows, status retired, each with its reason (and what replaced it)", ret)
    say(not os.path.exists(f"{ls}/RETIRED.tsv") and not os.path.exists(f"{ls}/WHERE.tsv") and "| CL01 |" in after,
        "P4b no RETIRED.tsv or WHERE.tsv: the table holds it all; a retired row stays printed on its page")
    sys.path.insert(0, HERE)
    import where  # noqa: E402
    shown = [i for i, _ in where.lessons_for(["all"], ls)]
    say(shown == ["CA004"], "P5 where.py shows the merged row, never the retired ones", shown)
    res = {x["item_id"]: x["done"] for x in tsv(f"{d}/RESULT.tsv")}
    say(os.path.exists(f"{d}/DONE.txt") and res.get(ids["BROKEN"]) == "kept", "P6 RESULT.tsv says what was done; DONE.txt closes it", res)
    d2 = f"{T}/work/cleanup_20261220"
    rc, o = run("audit", d2, "--pages-dir", pg, "--lessons-dir", ls)
    au2 = tsv(f"{d2}/AUDIT.tsv")
    say([x["kind"] for x in au2] == ["BROKEN"], "P7 the next audit no longer sees the retired rows", au2)
    put(f"{d2}/DECIDED.tsv", H + f"{au2[0]['item_id']}\tRETIRE\tCA003\t\t\t\tNONSENSE reason\n")
    rc, o = run("apply", d2, "--pages-dir", pg, "--lessons-dir", ls, "--agent-cmd", f"{PY} {fake}")
    say({r["id"]: r["status"] for r in L.read_table(ls)}["CA003"] != "retired" and tsv(f"{d2}/RESULT.tsv")[0]["done"] == "not done",
        "P8 a retirement the fresh agent disagrees with is not done", tsv(f"{d2}/RESULT.tsv"))
    L.new_page_row("TESTING", "Testing", "TA001", "x", "run the full tests once before a release", "W", ld=ls, pd=pg)
    L.new_page_row("TESTING", "Testing", "TA002", "y", "run the full tests once before every release", "W", ld=ls, pd=pg)
    d4 = f"{T}/work/cleanup_20261226"
    run("audit", d4, "--pages-dir", pg, "--lessons-dir", ls)
    s4 = [x for x in tsv(f"{d4}/AUDIT.tsv") if x["kind"] == "SAME"]
    put(f"{d4}/DECIDED.tsv", H + "".join(f"{x['item_id']}\tKEEP\t{x['ids']}\t\t\t\tk\n" for x in tsv(f"{d4}/AUDIT.tsv") if x not in s4)
        + f"{s4[0]['item_id']}\tMERGE\t{s4[0]['ids']}\trun the full tests once before every release\ttesting\tbefore releasing a tool\tsame\n")
    rc, o = run("apply", d4, "--pages-dir", pg, "--lessons-dir", ls, "--agent-cmd", f"{PY} {fake}")
    r4 = {x["item_id"]: x for x in tsv(f"{d4}/RESULT.tsv")}
    say(r4.get(s4[0]["item_id"], {}).get("done") == "refused" and {r["id"]: r["status"] for r in L.read_table(ls)}["TA001"] != "retired",
        "P10 a merge whose applies_to is free text (no step matches it) is refused, nothing retired", r4)
    d3 = f"{T}/work/cleanup_20261227"
    run("audit", d3, "--pages-dir", pg, "--lessons-dir", ls)
    put(f"{d3}/DECIDED.tsv", H + "".join(f"{x['item_id']}\tRETIRE\tCA003\t\t\t\tright reason\n" if x["kind"] == "BROKEN" else
                                         f"{x['item_id']}\tRETIRE\t{x['ids']}\t\t\t\tright reason\n" for x in tsv(d3 + '/AUDIT.tsv')))
    rc, o = run("apply", d3, "--pages-dir", pg, "--lessons-dir", ls, "--agent-cmd", "true")
    say(rc == 4 and not os.path.exists(f"{d3}/DONE.txt"), "P9 no answer from the fresh agent: nothing done, not closed", o)
    rows = L.read_table(ls)
    say(all(open(f"{pg}/{f}").read() == L.render(k, rows, ls) for k, f in (("CODING", "CODING_LESSONS.md"), ("TESTING", "TESTING_LESSONS.md"))),
        "P11 after every step each page is exactly what the table prints")
finally:
    shutil.rmtree(T, ignore_errors=True)
print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
sys.exit(1 if FAILS else 0)
