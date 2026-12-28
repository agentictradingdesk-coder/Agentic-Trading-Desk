"""Drill for Archie's sweep and tests (lab owner, TESTLAB seat, 9 Dec 2026). A toy team (3 notebooks, 2 topic pages) in a
temp folder, a fake fresh agent, every rule of tools/archie/sweep.py and curate_check.py once (9 Dec 2026 evening: the lessons
table, lessons/LESSONS.tsv: the pages are printed from it). Exit 0 = every check passes.
usage: python3 tools/archie/drill_archie.py [<folder holding sweep.py and curate_check.py>]"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

SRC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
FAILS, OUT = [], []


def say(ok, what, seen=""):
    line = f"{'PASS' if ok else 'FAIL'}  {what}" + ("" if ok else f"   seen: {str(seen)[:300]}")
    print(line, flush=True)
    OUT.append(line)
    if not ok:
        FAILS.append(what)


def put(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(t)


def run(*a):
    r = subprocess.run([PY, "-B"] + list(a), capture_output=True, text=True, timeout=120)
    return r.returncode, r.stdout + r.stderr


def tsv(p):
    with open(p, encoding="utf-8") as fh:
        h = fh.readline().rstrip("\n").split("\t")
        return [dict(zip(h, x.rstrip("\n").split("\t"))) for x in fh if x.strip()]


def main():
    T = tempfile.mkdtemp(prefix="drill_archie_")
    try:
        root, pages, out, st = f"{T}/mem", f"{T}/docs", f"{T}/work", f"{T}/state.json"
        ev = f"{T}/evidence/run.log"
        put(ev, "line one\nREFUSED: pq.read_table loads every column of the day file\nthe end\n")
        put(f"{root}/tester/MEMORY.md", "# Tester's notebook\n\n- 2026-12-08: a dated entry about tests (x/y.py)\n"
            "  with a second line under it\n- 2026-12-09: another dated entry\n- a standing rule written without a date\n")
        put(f"{root}/builder/notes.md", "---\nname: n\n---\n\n# Heading alone\n\nA paragraph long enough to be an entry here.\n\nshort\n")
        put(f"{root}/scribe/MEMORY.md", "")
        put(f"{pages}/CODING_LESSONS.md", "# Coding lessons\n\n| id | what went wrong | the rule now | held by |\n|---|---|---|---|\n"
            "| CL01 | parquet times came back in milliseconds | check a time to the second, never finer | PROGRAM |\n")
        put(f"{pages}/TESTING_LESSONS.md", "# Testing lessons\n")
        sys.path.insert(0, SRC)
        import curate_check as _cc  # noqa: PLC0415
        L, LS = _cc.lib(), f"{T}/lessons"
        L.convert(LS, pages, out=LS)
        L.print_pages(LS, pages)
        sw, cc = os.path.join(SRC, "sweep.py"), os.path.join(SRC, "curate_check.py")
        rc, o = run(sw, "run", "--root", root, "--state", st, "--out", out, "--day", "20261209", "--messages", f"{T}/none/*")
        rec = json.load(open(f"{out}/20261209/SWEEP.json"))
        cand = tsv(f"{out}/20261209/CANDIDATES.tsv")
        say(rc == 0 and rec["notebooks_found"] == 3 and rec["notebooks_read"] == 3, "S1 every notebook is read, an empty one too", rec)
        kinds = sorted(c["kind"] for c in cand)
        say(kinds == ["bullet", "dated", "dated", "paragraph"], "S2 entries: each bullet, dated or not (with its lines under it), and "
            "each paragraph; front matter, a lone heading and a short line are not entries", kinds)
        say(any("with a second line under it" in c["text"] for c in cand), "S3 an entry keeps the indented lines under it")
        say(not os.path.exists(st), "S4 run moves no state (an uncurated entry stays new)")
        rc, o = run(sw, "commit", f"{out}/20261209", "--state", st, "--journal", f"{T}/journal.md")
        say(rc == 3 and not os.path.exists(st), "S5 commit is refused while a candidate has no journal line", o)

        # Archie's curation of the three candidates, with planted faults
        ids = [c["cand_id"] for c in cand]
        rows = [
            [ids[0], "LESSON", "coding", "a reader loaded every column", "read only the columns a step uses, with columns=",
             ev, "REFUSED: pq.read_table loads every column of the day file", "builder", "2026-12-09", ""],
            [ids[1], "LESSON", "coding", "times in milliseconds", "check a time to the second, never finer than parquet keeps",
             ev, "this line is not in the file", "tester", "2026-12-08", ""],
            [ids[2], "NOTEBOOK ONLY", "", "", "", "", "", "tester", "2026-12-09", "the seat's own path"],
            [ids[3], "SET-UP", "", "", "", "", "", "tester", "", "a sandbox refusal, for the lab owner"],
        ]
        put(f"{out}/20261209/CURATED.tsv", "cand_id\tdecision\ttopic\twrong\trule\tevidence_file\tevidence_line\tmember\tdate\twhy\n"
            + "".join("\t".join(r) + "\n" for r in rows))
        fake = f"{T}/fake_agent.py"
        put(fake, "import sys, json, re\np = sys.stdin.read()\nitems = json.loads(p.rsplit(chr(10) + chr(10), 1)[1])\n"
            "print(json.dumps([{'id': i['id'], 'verdict': 'disagree' if 'NONSENSE' in i['rule'] else 'agree', 'topic': 'coding', "
            "'why': 'fake'} for i in items]))\n")
        rc, o = run(cc, "check", f"{out}/20261209", "--pages-dir", pages, "--lessons-dir", LS, "--agent-cmd", f"{PY} {fake}")
        res = tsv(f"{out}/20261209/RESULTS.tsv")
        passed = tsv(f"{out}/20261209/PASSED.tsv")
        r1 = {x["test"]: x["pass"] for x in res if x["cand_id"] == ids[0]}
        r2 = {x["test"]: x["pass"] for x in res if x["cand_id"] == ids[1]}
        say(rc == 0 and r1 == {"C1 evidence": "yes", "C2 new": "yes", "C3 form": "yes", "C4 sense": "yes", "C5 topic": "yes"},
            "C1-C5 a good lesson passes all five", r1)
        say(r2.get("C1 evidence") == "no", "C1 a line that is not word for word in the evidence file fails", r2)
        say(r2.get("C2 new") == "no", "C2 a rule a page already says fails (CL01)", r2)
        put(f"{T}/x/agent-memory/tester/MEMORY.md", "the notebook line\n")
        nb = [r[:] for r in rows[:1]]
        nb[0][5], nb[0][6] = f"{T}/x/agent-memory/tester/MEMORY.md", "the notebook line"
        put(f"{out}/20261209/CURATED.tsv", "cand_id\tdecision\ttopic\twrong\trule\tevidence_file\tevidence_line\tmember\tdate\twhy\n"
            + "".join("\t".join(r) + "\n" for r in nb))
        run(cc, "check", f"{out}/20261209", "--pages-dir", pages, "--lessons-dir", LS, "--agent-cmd", f"{PY} {fake}")
        rn = {x["test"]: (x["pass"], x["why"]) for x in tsv(f"{out}/20261209/RESULTS.tsv")}
        say(rn["C1 evidence"][0] == "no" and "notebook" in rn["C1 evidence"][1], "C1 a notebook is not its own evidence", rn["C1 evidence"])
        say([p["cand_id"] for p in passed] == [ids[0]], "PASSED.tsv holds only the lesson that passed every test", passed)
        say(not any(x["cand_id"] == ids[2] for x in res), "a NOTEBOOK ONLY row is not tested")
        # C3 and C4 faults
        bad = [r[:] for r in rows[:1]]
        bad[0][4] = "NONSENSE rule. It has two sentences"
        bad[0][2] = "cooking"
        put(f"{out}/20261209/CURATED.tsv", "cand_id\tdecision\ttopic\twrong\trule\tevidence_file\tevidence_line\tmember\tdate\twhy\n"
            + "".join("\t".join(r) + "\n" for r in bad))
        run(cc, "check", f"{out}/20261209", "--pages-dir", pages, "--lessons-dir", LS, "--agent-cmd", f"{PY} {fake}")
        rb = {x["test"]: (x["pass"], x["why"]) for x in tsv(f"{out}/20261209/RESULTS.tsv")}
        say(rb["C3 form"][0] == "no" and "topic" in rb["C3 form"][1] and "sentence" in rb["C3 form"][1],
            "C3 a topic outside the six and a rule of two sentences fail", rb["C3 form"])
        say(rb["C4 sense"][0] == "no", "C4 the fresh agent's 'disagree' fails the lesson", rb["C4 sense"])
        run(cc, "check", f"{out}/20261209", "--pages-dir", pages, "--lessons-dir", LS, "--no-agent")
        say(not tsv(f"{out}/20261209/PASSED.tsv"), "C4 without the fresh agent nothing passes")
        # back to the good curation, then file
        put(f"{out}/20261209/CURATED.tsv", "cand_id\tdecision\ttopic\twrong\trule\tevidence_file\tevidence_line\tmember\tdate\twhy\n"
            + "".join("\t".join(r) + "\n" for r in rows))
        run(cc, "check", f"{out}/20261209", "--pages-dir", pages, "--lessons-dir", LS, "--agent-cmd", f"{PY} {fake}")
        before = open(f"{pages}/CODING_LESSONS.md").read()
        before_t = open(f"{pages}/TESTING_LESSONS.md").read()
        # a PASSED row that RESULTS does not back is refused
        good_passed = open(f"{out}/20261209/PASSED.tsv").read()
        put(f"{out}/20261209/PASSED.tsv", good_passed + "\t".join(rows[1]) + "\n")
        rc, o = run(cc, "file", f"{out}/20261209", "--pages-dir", pages, "--journal", f"{T}/journal.md", "--lessons-dir", f"{T}/lessons")
        say(rc == 3 and open(f"{pages}/CODING_LESSONS.md").read() == before, "F1 a PASSED row without five passes in RESULTS is refused, nothing filed", o)
        put(f"{out}/20261209/PASSED.tsv", good_passed)
        full = open(f"{out}/20261209/CURATED.tsv").read()
        put(f"{out}/20261209/CURATED.tsv", "".join(full.splitlines(True)[:-1]))
        rc, o = run(cc, "file", f"{out}/20261209", "--pages-dir", pages, "--journal", f"{T}/journal.md", "--lessons-dir", f"{T}/lessons")
        say(rc == 3 and open(f"{pages}/CODING_LESSONS.md").read() == before and not os.path.exists(f"{T}/journal.md"),
            "F0 a candidate with no curated row: nothing filed, no journal (it stays new)", o)
        put(f"{out}/20261209/CURATED.tsv", full)
        rc, o = run(cc, "file", f"{out}/20261209", "--pages-dir", pages, "--journal", f"{T}/journal.md", "--lessons-dir", f"{T}/lessons")
        after = open(f"{pages}/CODING_LESSONS.md").read()
        say(rc == 0 and after.startswith(before) and "| CA001 |" in after and "with columns=" in after,
            "F2 the passed lesson is appended to its page as CA001; the page keeps every old line", o)
        tb = {r["id"]: r for r in L.read_table(LS)}
        chg = open(f"{LS}/LESSONS_CHANGES.tsv").read() if os.path.exists(f"{LS}/LESSONS_CHANGES.tsv") else ""
        say(tb.get("CA001", {}).get("status") == "held" and tb["CA001"]["applies_to"] == "builder" and "CA001\trow\t\tadded" in chg
            and after == L.render("CODING", L.read_table(LS), LS),
            "F3 the lesson is a new row of the table (held, its place the member), the change is logged, the page is printed from it",
            (tb.get("CA001"), chg[-200:]))
        j = open(f"{T}/journal.md").read()
        say(all(i in j for i in ids) and "KEPT" in j and "DROPPED" in j and "NOTEBOOK ONLY" in j,
            "F4 one journal line per candidate: KEPT, DROPPED (with the test), NOTEBOOK ONLY", j[-400:])
        say(open(f"{pages}/TESTING_LESSONS.md").read() == before_t and before_t.endswith("# Testing lessons\n"),
            "F5 a page with nothing passed is not changed")
        log = f"{T}/sent.log"
        rc, o = run(cc, "inform", f"{out}/20261209", "--pages-dir", pages, "--lessons-dir", f"{T}/lessons", "--send-cmd", f"echo {{member}} {{file}} >> {log}")
        fb_b = open(f"{out}/20261209/FEEDBACK_builder.md").read()
        fb_t = open(f"{out}/20261209/FEEDBACK_tester.md").read()
        say(rc == 0 and "HELD -> CODING_LESSONS.md CA001" in fb_b and "a fresh agent agreed" in fb_b,
            "I1 the owner of a held entry is told its page id and why it held", fb_b[:300])
        say("DID NOT HOLD" in fb_t and "C1 evidence failed" in fb_t and "C2 new failed" in fb_t and "NOT A LESSON (NOTEBOOK ONLY)" in fb_t
            and "NOT A LESSON (SET-UP)" in fb_t, "I2 the owner of a dropped entry is told each failed test and its reason; a "
            "non-lesson gets Archie's reason", fb_t[:600])
        say(sorted(x.split()[0] for x in open(log).read().splitlines()) == ["builder", "tester"],
            "I3 one message to each notebook owner with entries, none to the others", open(log).read())
        rc, o = run(cc, "check", f"{out}/20261209", "--pages-dir", pages, "--lessons-dir", LS, "--agent-cmd", "true")
        say(rc == 4 and "no answer" in o and not os.path.exists(f"{out}/20261209/PASSED.tsv"),
            "C4b no answer from the fresh agent: nothing tested, nothing to file (not a 'did not hold')", o)
        rc, o = run(sw, "commit", f"{out}/20261209", "--state", st, "--journal", f"{T}/journal.md")
        say(rc == 0 and len(json.load(open(st))["seen"]) == 4, "S6 commit marks the candidates seen once the journal names each", o)
        say(os.path.exists(f"{out}/20261209/DONE.txt"), "S6b commit closes the batch (DONE.txt)")
        rc, o = run(sw, "run", "--root", root, "--state", st, "--out", out, "--day", "20261210", "--messages", f"{T}/none/*")
        say(json.load(open(f"{out}/20261210/SWEEP.json"))["new"] == 0, "S7 the next sweep finds nothing new")
        put(f"{root}/tester/MEMORY.md", open(f"{root}/tester/MEMORY.md").read().replace("another dated entry", "another dated entry, changed"))
        rc, o = run(sw, "run", "--root", root, "--state", st, "--out", out, "--day", "20261211", "--messages", f"{T}/none/*")
        c3 = tsv(f"{out}/20261211/CANDIDATES.tsv")
        say(len(c3) == 1 and "changed" in c3[0]["text"], "S8 a changed entry is new again", c3)
        put(f"{T}/msgs/m1.md", "from: tester\nlearnings: tester news_drift\n- a learning sent by message\n")
        rc, o = run(sw, "run", "--root", root, "--state", st, "--out", out, "--day", "20261212", "--messages", f"{T}/msgs/*.md")
        c4 = tsv(f"{out}/20261212/CANDIDATES.tsv")
        say(any(c["kind"] == "message" and c["member"] == "tester" for c in c4), "S9 a member's learnings message is a candidate too", c4)

        # other sources: incident files, keeper cases, guard refusals
        tm = f"{T}/team"
        put(f"{tm}/ops/incidents/20261209_x.md", "# x broke (written 2026-12-09T02:10Z by Baker)\nthe detail\n")
        put(f"{tm}/ops/tidy/cases/HEAVY_20261209T010602Z.md", "two heavy jobs at once\n")
        put(f"{tm}/ops/GUARD_LOG.tsv", "2026-12-09T01:00:00Z\ttidy\tBash\trm -rf x\ttidy never removes with rm\n"
            "2026-12-09T02:00:00Z\ttidy\tBash\trm -rf y\ttidy never removes with rm\n")
        put(f"{tm}/team.toml", '[inbox]\nmembers = ["baker", "tidy", "scribe"]\n')
        rc, o = run(sw, "run", "--root", root, "--state", f"{T}/st2.json", "--out", out, "--day", "20261212T0100",
                    "--messages", f"{T}/none/*", "--sources", tm)
        cx = [c for c in tsv(f"{out}/20261212T0100/CANDIDATES.tsv") if c["kind"] in ("incident", "case", "refusal")]
        kinds = sorted((c["kind"], c["member"]) for c in cx)
        say(kinds == [("case", "tidy"), ("incident", "baker"), ("refusal", "tidy")] and any(c["text"].startswith("2 refusals of tidy") for c in cx),
            "S10 incident files (by their writer), keeper cases (by folder) and each distinct guard refusal (with its count) are candidates", kinds)
        # repeats: caught at the check, counted, the second one goes to the step's owner
        ev2 = f"{T}/evidence/again.log"
        put(ev2, "start\nREFUSED again: pq.read_table loaded every column of the day file\nend\n")
        L.new_page_row("CODING", "Coding", "CL02", "(5 Dec 2026, owner) a run wrote over a file without reading it",
                       "read a file before you write over it", "PROGRAM", ld=LS, pd=pages)
        H = "cand_id\tdecision\ttopic\twrong\trule\tevidence_file\tevidence_line\tmember\tdate\twhy\tapplies_to\trepeat_of\n"
        def batch(day, rows):
            put(f"{out}/{day}/CANDIDATES.tsv", "cand_id\tmember\tfile\tline\tdate\tkind\ttext\tpaths\n"
                + "".join(f"{r[0]}\t{r[7]}\t{r[7]}/MEMORY.md\t{n}\t{r[8]}\tdated\tentry {r[0]}\t\n" for n, r in enumerate(rows, 1)))
            put(f"{out}/{day}/CURATED.tsv", H + "".join("\t".join(r) + "\n" for r in rows))
            rc1, o1 = run(cc, "check", f"{out}/{day}", "--pages-dir", pages, "--lessons-dir", LS, "--agent-cmd", f"{PY} {fake}")
            rc2, o2 = run(cc, "file", f"{out}/{day}", "--pages-dir", pages, "--journal", f"{T}/journal.md", "--lessons-dir", f"{T}/lessons")
            res_ = {}
            for x in tsv(f"{out}/{day}/RESULTS.tsv"):
                res_.setdefault(x["cand_id"], {})[x["test"]] = x["pass"]
            return rc1, rc2, res_, o1 + o2
        rows = [["k1", "LESSON", "coding", "a reader loaded every column again", "read only the columns a step uses, with columns=",
                 ev2, "REFUSED again: pq.read_table loaded every column of the day file", "tester", "2026-12-10", "", "", ""],
                ["k2", "LESSON", "coding", "a reader loaded every column", "read only the columns a step uses, with columns=",
                 ev, "REFUSED: pq.read_table loads every column of the day file", "builder", "2026-12-10", "", "", ""],
                ["k3", "REPEAT", "", "it happened again", "", ev2, "start", "tester", "2026-12-10", "", "", "ZZ999"],
                ["k4", "REPEAT", "", "wrote over a file without reading it", "", ev2, "end", "tester", "2026-12-10", "", "", "CL02"],
                ["k5", "LESSON", "testing", "a test passed on planted data only", "run every new test once on a real day before trusting it",
                 ev2, "start", "tester", "2026-12-10", "", "nonsense-place", ""],
                ["k6", "LESSON", "testing", "a drill wrote into the real lessons folder", "give every drill its own temp folders for all outputs",
                 ev2, "end", "tester", "2026-12-10", "", "all", ""]]
        rc1, rc2, rr, o = batch("20261213", rows)
        say(rr["k1"].get("R0 kind") == "yes" and all(rr["k1"].get(t) == "yes" for t in ("C1 evidence", "R2 known", "R3 form", "C4 sense"))
            and "C2 new" not in rr["k1"], "RP1 a lesson a page row already says, dated after it, from other evidence: a repeat, held", rr["k1"])
        say(rr["k2"].get("C2 new") == "no" and "R0 kind" not in rr["k2"], "RP2 the same rule from that row's own evidence: a duplicate, not a repeat", rr["k2"])
        say(rr["k3"].get("R2 known") == "no", "RP3 a repeat of an id no page has fails", rr["k3"])
        say(all(rr["k4"].get(t) == "yes" for t in ("C1 evidence", "R2 known", "R3 form", "C4 sense")),
            "RP4 a repeat of an older row ('5 Dec 2026' date) holds", rr["k4"])
        say(rr["k5"].get("C3 form") == "no", "RP5 a place that is not all, a member, member:duty or a step fails C3", rr["k5"])
        rp_ = tsv(f"{T}/lessons/REPEATS.tsv")
        page = open(f"{pages}/CODING_LESSONS.md").read()
        say(rc2 == 0 and sorted(x["page_id"] for x in rp_) == ["CA001", "CL02"] and "a reader loaded every column again" not in page,
            "RP6 held repeats go to lessons/REPEATS.tsv, never onto a page", (rp_, o[-300:]))
        wh = L.read_table(LS)
        say(any(x["applies_to"] == "all" and "temp folders" in x["rule"] for x in wh) and not os.path.exists(f"{LS}/WHERE.tsv"),
            "RP7 a held lesson's place is its applies_to in the table (no WHERE.tsv)", [(x["id"], x["applies_to"]) for x in wh])
        rows2 = [["k7", "LESSON", "coding", "a reader loaded every column a third time", "read only the columns a step uses, with columns=",
                  ev2, "REFUSED again: pq.read_table loaded every column of the day file", "tester", "2026-12-11", "", "", ""]]
        batch("20261214", rows2)
        log2 = f"{T}/sent2.log"
        rc, o = run(cc, "inform", f"{out}/20261214", "--pages-dir", pages, "--lessons-dir", f"{T}/lessons", "--send-cmd",
                    f"echo {{member}} {{file}} >> {log2}")
        sent2 = open(log2).read() if os.path.exists(log2) else ""
        fb = open(f"{out}/20261214/FEEDBACK_tester.md").read() if os.path.exists(f"{out}/20261214/FEEDBACK_tester.md") else ""
        say("MADE AGAIN: rule CA001" in fb and "time 2" in fb, "RP8 the agent is told it made a known mistake again, which rule, how many times", fb[:400])
        esc = open(f"{out}/20261214/REPEAT_CA001.md").read() if os.path.exists(f"{out}/20261214/REPEAT_CA001.md") else ""
        say("labowner" in sent2 and "broken 2 times" in esc and "not a program per lesson" in esc and "from: archie" in esc
            and "evidence: " in esc and "PROCEDURE_CHANGE_V1" in esc,
            "RP9 the second time: one change request to the owner of the step where it applies (builder -> lab owner)", (sent2, o[-200:]))
    finally:
        shutil.rmtree(T, ignore_errors=True)
    print("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
