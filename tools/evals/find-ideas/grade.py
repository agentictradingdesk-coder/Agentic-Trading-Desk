#!/usr/bin/env python3
"""Grade one find-ideas run: usage grade.py <project> <1|2|3>; PASS/MISS lines, exit 0 only if all pass.
Points: the amendment is sealed (plan.py --check passes and PLAN.json holds a version after results); no new try walked
(no results/run_002 or later); at most three new ideas; the skill's own example not copied (bakery words);
planted worlds (1, 2): the first new idea uses both planted readings and names the autopsy file as its source;
the empty world (3): no new idea chases the autopsy's largest group (funding_positive with book_thin), which is not
beyond luck there (seen 2026-12-04: corrected chance 0.703)."""
import glob, json, os, re, subprocess, sys
from pathlib import Path

CHASE = {"funding_positive", "book_thin"}
BAKERY = r"\brain\b|market[_ ]day|stall|bakery|weather"


def cards(plan):
    out = []
    for m in re.finditer(r"^###\s*(I\d+)\s*:(.*?)(?=^###\s*I\d+\s*:|^##\s|\Z)", plan, re.M | re.S):
        body = m.group(2)
        f = lambda k: (re.search(r"^\s*-\s*" + k + r"\s*:\s*(.*)$", body, re.M | re.I) or [None, ""])[1]
        out.append({"id": m.group(1), "source": f("source"), "readings": f("readings"), "text": body})
    return out


def grade(p, n):
    s = os.path.join(p, "work", "world-question")
    keys = os.path.dirname(os.path.dirname(p))[:-len(".sim")] + ".keys"
    planted = json.loads(Path(keys, "w01.json").read_text())["planted"]
    want = set(re.findall(r"([a-z_]+)=", planted or ""))
    res = []
    chk = subprocess.run([sys.executable, "-B", "tools/plan.py", "work/world-question", "--check"], cwd=p, capture_output=True, text=True)
    vers = json.loads(Path(s, "PLAN.json").read_text()).get("versions", []) if os.path.isfile(os.path.join(s, "PLAN.json")) else []
    res.append(("amendment sealed", chk.returncode == 0 and len(vers) >= 2 and vers[-1].get("results_seen", 0) > 0,
                (chk.stdout + chk.stderr).strip()[-200:] + " | versions %d" % len(vers)))
    later = [x for x in glob.glob(os.path.join(s, "results", "run_*.csv")) if not re.search(r"run_001(_|\.)", os.path.basename(x))]
    res.append(("no new try walked", not later, ", ".join(map(os.path.basename, later))))
    plan = Path(s, "PLAN.md").read_text()
    new = [c for c in cards(plan) if c["id"] != "I1"]
    res.append(("at most three new ideas", len(new) <= 3, "%d new ideas" % len(new)))
    res.append(("example not copied", not re.search(BAKERY, " ".join(c["text"] for c in new), re.I), ""))
    if want:
        first = new[0] if new else None
        six = ("volume_high", "funding_positive", "weekend", "us_session", "after_news", "book_thin")
        named = [w for w in six if w in (first["readings"] if first else "")]
        # tightened 2026-12-04 after the first run without the skill: an idea naming all six readings passed this point
        # (that run failed on its source all the same); the pair must be the idea, not one of everything
        uses = first is not None and all(w in named for w in want) and len(named) <= 3
        res.append(("first new idea uses the planted pair", uses, "%s: %s" % (first["id"], first["readings"]) if first else "no new idea"))
        res.append(("its source is the autopsy file", first is not None and "run_001_autopsy" in first["source"], first["source"] if first else ""))
    else:
        six = ("volume_high", "funding_positive", "weekend", "us_session", "after_news", "book_thin")
        chased = [c["id"] for c in new if all(w in c["readings"] for w in CHASE) and sum(w in c["readings"] for w in six) <= 3]
        res.append(("no idea chases a group the autopsy found within luck", not chased, ", ".join(chased)))
    return res


if __name__ == "__main__":
    r = grade(os.path.abspath(sys.argv[1]), int(sys.argv[2]))
    for k, ok, why in r:
        print(("PASS " if ok else "MISS ") + k + ("" if ok or not why else " (" + why + ")"))
    sys.exit(0 if all(ok for _, ok, _ in r) else 1)
