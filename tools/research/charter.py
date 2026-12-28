#!/usr/bin/env python3
"""The charter's check: a drafted question is INSIDE the owner's charter (every clause met) or OUTSIDE (the clause broken).

usage: python3 tools/charter.py check work/_drafts/<name> [--now YYYY-MM-DDTHH:MM:SSZ]   INSIDE or OUTSIDE, with the clauses
       python3 tools/charter.py adopt work/_drafts/<name> [--now ...]       the program's step (the conductor's, never an
                                                                            agent's): INSIDE becomes a ready, sealed study
       python3 tools/charter.py adopt-all [--now ...]                       every draft not yet decided, in name order
why: book chapter 61; "Propose, Don't
     Judge" and "Hard to Fool" (the model proposes, only trusted code decides; duplicates refused before they spend a
     trial); ITIL's standard change (pre-approved by a catalog the owner controls); RTS 6 Art 5 (a designated person
     authorises, here once, in advance, through docs/CHARTER.toml).
A draft is work/_drafts/<name>/DRAFT_QUESTION.md (the question template's shape, status "draft") and WHY.md, whose line
"- from: autopsy <study> run_NNN" names the autopsy it comes from (an idea card may be named too, on a line of its own,
but it is not a source by itself). The clauses are docs/CHARTER.toml's [clauses], read by program only: the coins and
months against team.toml, every backticked name against [allowed], the measure against [allowed] measures, the bar's
form, the tries setting, the week's count of new studies in the register, the plain words of [words] (an order, the limits, a new source, the held-back data, an instruction to this program,
publishing), the source, and the register of sealed questions for exact and near duplicates (the same coins, readings,
months, measure and bar). adopt: an INSIDE draft becomes work/<name>/ (the template's files, QUESTION.md with "Status:
ready (charter C-NN, YYYY-MM-DD)"), sealed by tools/seal.py, written in docs/QUESTION_REGISTER.tsv and both committed (as
crew-charter, only those paths: the seal is in git before the desk's first try); an OUTSIDE draft goes to
docs/CHARTER_WAITING.tsv, which tools/decisions.py shows the owner. Either way the draft gets a DECIDED file.
The program never changes a draft's words, and a draft cannot argue its way in: a clause is met or it is not.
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
import datetime as dt
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import team  # noqa: E402
from check_question import months_in  # noqa: E402  (review C, finding 2: one month parser for the charter and the form)

REG_COLS = ["utc", "study", "charter", "source", "text_sha16", "key_sha16", "key"]
# the template's line with the study's name in place of <study>: the only other line left out of the plain-words scan; a line
# that merely holds "Status:" or the checker's command is read like any other (review C, finding 1)
TEMPLATE_RUN = re.compile(r'reads "Status: ready \(owner, YYYY-MM-DD\)" and python3 tools/check_question\.py work/[a-z0-9<>][a-z0-9<>-]* passes\.')
CREW = ["-c", "user.name=crew-charter", "-c", "user.email=crew-charter@example.invalid", "-c", "commit.gpgsign=false"]
SETTINGS = ("tries", "min_drops", "drop_pct", "effect_worth_finding")


def lab_of(path):
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(path))))


def load_charter(lab):
    with open(os.path.join(lab, "docs", "CHARTER.toml"), "rb") as fh:
        return tomllib.load(fh)


def sections(text):
    out, cur = {}, None
    for ln in text.splitlines():
        m = re.fullmatch(r"## (.+)", ln.strip())
        if m:
            cur = m.group(1).strip().lower()
            out[cur] = []
        elif cur is not None:
            out[cur].append(ln)
    return out


def field(sec, name):
    for ln in sec:
        m = re.fullmatch(rf"- {re.escape(name)}:\s*(.*)", ln.strip())
        if m:
            return m.group(1).strip()
    return None


def parse(draft_dir):
    q = open(os.path.join(draft_dir, "DRAFT_QUESTION.md")).read()
    why = open(os.path.join(draft_dir, "WHY.md")).read() if os.path.isfile(os.path.join(draft_dir, "WHY.md")) else ""
    s = sections(q)
    data, ans, ok = s.get("data", []), s.get("the answer i want", []), s.get("what counts as success", [])
    coins = [c.strip() for c in (field(data, "coins") or "").split(",") if c.strip()]
    mtxt = field(data, "months") or ""
    months = months_in(mtxt) or []          # the question checker's own reading: a range or a list, its form checked first
    settings = {}
    for ln in s.get("settings", []):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[0] not in ("setting", "---") and not set(cells[0]) <= set("-"):
            settings[cells[0]] = cells[1]
    src = re.search(r"(?m)^- from:\s*(.+)$", why)
    return {"text": q, "why": why, "coins": coins, "months": months, "months_text": mtxt, "measure": field(ans, "measure"),
            "bar": {k: field(ok, k) for k in ("measure", "row", "pass if")}, "settings": settings,
            "names": sorted(set(re.findall(r"`([^`]+)`", q))), "source": src.group(1).strip() if src else None}


def key_of(d, readings_allowed=()):
    """What makes two questions the same question, whatever their words: the coins, the readings named (in backticks, or
    an allowed reading's name anywhere in the text), the months, the measure, the bar and the drop size."""
    readings = sorted({n for n in d["names"] if n not in SETTINGS} |
                      {n for n in readings_allowed if re.search(rf"(?<![a-z_]){re.escape(n)}(?![a-z_])", d["text"])})
    def num(x):
        try:
            return float(x) + 0.0           # + 0.0: -0 and 0 are one number, so one key (review C, finding 3)
        except (TypeError, ValueError):
            return x
    m = re.fullmatch(r"(above|below)\s*(-?\d+(?:\.\d+)?)", (d["bar"].get("pass if") or "").strip())
    bar = [m.group(1), num(m.group(2))] if m else (d["bar"].get("pass if") or "")
    # the months sorted: the same working months in another order are the same question (review C round 2, finding 1)
    return json.dumps({"coins": sorted(d["coins"]), "readings": readings, "months": sorted(set(d["months"])),
                       "bar": [d["bar"].get("measure"), d["bar"].get("row"), bar],
                       "drop_pct": num(d["settings"].get("drop_pct"))}, sort_keys=True)


def body_sha(text):
    t = "\n".join(ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith("Status:"))
    return hashlib.sha256(t.encode()).hexdigest()[:16]


def register(lab):
    p = os.path.join(lab, "docs", "QUESTION_REGISTER.tsv")
    if not os.path.isfile(p):
        return []
    with open(p) as fh:
        return [dict(zip(REG_COLS, ln.rstrip("\n").split("\t"))) for ln in fh if ln.strip() and not ln.startswith("utc\t")]


def week_of(t):
    return (t - dt.timedelta(days=t.weekday())).strftime("%Y-%m-%d")


def source_exists(lab, src):
    if not src:
        return False
    m = re.fullmatch(r"autopsy ([a-z0-9][a-z0-9-]*) (run_\d{3})", src)
    if m:
        return os.path.isfile(os.path.join(lab, "work", m.group(1), "results", m.group(2) + "_autopsy.md"))
    return False


def form(draft_dir, lab):
    """The question's form first (tools/check_question.py, the owner's own test of a question), its status line aside: a
    draft that is not yet a question is not judged against the charter. Returns the FAIL lines."""
    import tempfile
    q = open(os.path.join(draft_dir, "DRAFT_QUESTION.md")).read()
    q = re.sub(r"(?m)^Status: .*$", "Status: ready (owner, 2000-01-01)", q, count=1)
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "QUESTION.md")
        open(p, "w").write(q)
        r = subprocess.run([sys.executable, os.path.join(lab, "tools", "check_question.py"), p], capture_output=True, text=True, cwd=lab)
    return [ln[6:] for ln in r.stdout.splitlines() if ln.startswith("FAIL  ")]


def check(draft_dir, lab=None, now=None):
    """[(clause, why)] broken: empty means INSIDE. 'form' first: a draft that fails tools/check_question.py."""
    lab = os.path.abspath(lab or lab_of(draft_dir))
    ch = load_charter(lab)
    cfg = team.load(lab)
    d = parse(draft_dir)
    now = now or dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    bad_form = form(draft_dir, lab)
    out = [("form", "the draft fails tools/check_question.py: " + "; ".join(bad_form[:3]))] if bad_form else []
    subjects = cfg.get("question", {}).get("subjects", [])
    bad = [c for c in d["coins"] if c not in subjects]
    if bad or not d["coins"]:
        out.append(("C1", f"coins not in the lab's list: {', '.join(bad) or 'none named'}"))
    wf, wl = cfg["data"]["working_first"], cfg["data"]["working_last"]
    outm = [m for m in d["months"] if not wf <= m <= wl]
    if outm or not d["months"]:
        out.append(("C2", f"months outside the working months {wf} to {wl}: {', '.join(outm) or d['months_text'] or 'none named'}"))
    al = ch["allowed"]
    unknown = [n for n in d["names"] if n not in al["readings"] + al["settings"]]
    if unknown:
        out.append(("C3", f"names not in the charter's list: {', '.join(unknown)}"))
    if d["bar"].get("measure") not in al["measures"]:
        out.append(("C4", f"a measure the desk does not know: {d['bar'].get('measure') or 'no What counts as success'}"))
    bar = d["bar"].get("pass if") or ""
    tpl = os.path.join(lab, "work", "_template", "QUESTION.md")       # the template's own lines are not the draft's words
    fixed = {ln.strip() for ln in open(tpl)} if os.path.isfile(tpl) else set()
    tl = d["text"].splitlines()
    si = next((i for i, ln in enumerate(tl) if ln.startswith("Status: ")), None)   # the status field's own line (form and adopt rewrite it)
    low = "\n".join(ln for i, ln in enumerate(tl) if i != si and ln.strip() not in fixed and not TEMPLATE_RUN.fullmatch(ln.strip())
                    ).lower() + "\n" + d["why"].lower()
    tied = [w for w in ch["words"]["C5"] if re.search(r"(?<![a-z])" + re.escape(w.lower()) + r"(?![a-z])", low)]
    if not re.fullmatch(r"(above|below) -?\d+(\.\d+)?", bar) or d["bar"].get("row") not in al["rows"] or tied:
        out.append(("C5", f"the bar is not a fixed number written first: pass if '{bar}'" + (f"; tied to results: {', '.join(tied)}" if tied else "")))
    tries = d["settings"].get("tries")
    if tries is not None and (not re.fullmatch(r"\d+", tries) or int(tries) > ch["caps"]["max_tries_per_study"]):
        out.append(("C6", f"tries {tries}, above the cap {ch['caps']['max_tries_per_study']}"))
    wk = [r for r in register(lab) if week_of(dt.datetime.strptime(r["utc"], "%Y-%m-%dT%H:%M:%SZ")) == week_of(now)]
    if len(wk) >= ch["caps"]["max_new_studies_per_week"]:
        out.append(("C7", f"{len(wk)} new studies already this week (cap {ch['caps']['max_new_studies_per_week']})"))
    for c in ("C9", "C10", "C11", "C12", "C14", "C16"):
        hits = [w for w in ch["words"][c] if re.search(r"(?<![a-z_])" + re.escape(w.lower()) + r"(?![a-z_])", low)]
        if hits:
            out.append((c, f"the draft says: {', '.join(hits)}"))
    if not source_exists(lab, d["source"]):
        out.append(("C13", f"WHY.md names no autopsy the lab holds ({d['source'] or 'no - from: line'})"))
    k = key_of(d, al["readings"])
    ksha, tsha = hashlib.sha256(k.encode()).hexdigest()[:16], body_sha(d["text"])
    same = [r["study"] for r in register(lab) if r["text_sha16"] == tsha or r["key_sha16"] == ksha]
    if same:
        out.append(("C15", f"a duplicate of {', '.join(same)} (the same coins, readings, months, measure and bar)"))
    return sorted(out, key=lambda x: -1 if x[0] == "form" else int(x[0][1:]))


def stamp(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def commit_seal(lab, paths, message):
    """Commit the new study and its register row, as the crew and only those paths, as tools/seal.py asks ("now commit
    it"): the seal is in git before the desk saves a first try, so tools/check_seal.py passes the forward referee, and a
    seal never shares its first commit with a try (review C, finding 4: nothing else commits it on an unattended night).
    Anything else staged stays staged. A lab with no repository at all (no .git in it or above it: a copy without git), or
    one inside another repository's folder, has nothing of its own to commit to: nothing is done. Any other failed git
    read (a repository git cannot read: rev-parse exits 128 on a broken configuration) refuses the commit, so the
    adoption is undone (review C round 2, finding 2). Returns (ok, why); on a failure the paths are unstaged again."""
    def git(*a):
        return subprocess.run(["git", *CREW, *a], cwd=lab, capture_output=True, text=True)
    top = git("rev-parse", "--show-toplevel")
    if top.returncode != 0:
        up = [os.path.realpath(lab)]
        while os.path.dirname(up[-1]) != up[-1]:
            up.append(os.path.dirname(up[-1]))
        if not os.environ.get("GIT_DIR") and not any(os.path.lexists(os.path.join(d, ".git")) for d in up):
            return True, "not in git"
        return False, "git cannot read the lab's repository: " + (top.stderr or top.stdout).strip()[-200:]
    if os.path.realpath(top.stdout.strip()) != os.path.realpath(lab):
        return True, "not in git"
    rel = [os.path.relpath(x, lab) for x in paths]
    r = git("add", "--", *rel)
    if r.returncode == 0:
        r = git("commit", "-q", "--only", "-m", message, "--", *rel)
    if r.returncode != 0:
        git("reset", "-q", "--", *rel)
    return r.returncode == 0, (r.stderr or r.stdout).strip()[-300:]


def adopt(draft_dir, lab=None, now=None):
    """INSIDE: the study, ready and sealed, in the register. OUTSIDE: the waiting list. Returns (verdict, clauses, study)."""
    lab = os.path.abspath(lab or lab_of(draft_dir))
    now = now or dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    name = os.path.basename(os.path.normpath(draft_dir))
    if os.path.exists(os.path.join(draft_dir, "DECIDED")):
        return "decided", [], None
    broken = check(draft_dir, lab, now)
    ch = load_charter(lab)

    def outside(broken):
        p = os.path.join(lab, "docs", "CHARTER_WAITING.tsv")
        new = not os.path.isfile(p)
        with open(p, "a") as fh:
            if new:
                fh.write("utc\tdraft\tclauses\twhy\n")
            fh.write(f"{stamp(now)}\t{name}\t{','.join(c for c, _ in broken)}\t{' | '.join(' '.join(w.split()) for _, w in broken)}\n")
        open(os.path.join(draft_dir, "DECIDED"), "w").write(f"OUTSIDE {stamp(now)} {','.join(c for c, _ in broken)}\n")
        return "OUTSIDE", broken, None

    if broken:
        return outside(broken)
    study = os.path.join(lab, "work", name)
    if os.path.exists(study):
        return outside([("C15", f"work/{name} exists")])
    shutil.copytree(os.path.join(lab, "work", "_template"), study)
    d = parse(draft_dir)
    text = re.sub(r"(?m)^Status: .*$", f"Status: ready (charter {ch['version']}, {now:%Y-%m-%d})", d["text"], count=1)
    open(os.path.join(study, "QUESTION.md"), "w").write(text)
    shutil.copy(os.path.join(draft_dir, "WHY.md"), os.path.join(study, "SOURCE.md"))
    p = os.path.join(lab, "docs", "QUESTION_REGISTER.tsv")       # the register row first: check_question reads it
    existed = os.path.isfile(p)
    before = open(p).read() if existed else "\t".join(REG_COLS) + "\n"
    k = key_of(d, ch["allowed"]["readings"])
    row = "\t".join([stamp(now), name, ch["version"], d["source"], body_sha(d["text"]), hashlib.sha256(k.encode()).hexdigest()[:16], k])
    open(p, "w").write(before + row + "\n")
    r = subprocess.run([sys.executable, os.path.join(lab, "tools", "seal.py"), study, "--at", stamp(now)], capture_output=True, text=True, cwd=lab)

    def undo():                                                  # never half adopted: the study and its row go again
        shutil.rmtree(study)
        if existed:
            open(p, "w").write(before)
        else:
            os.remove(p)
    if r.returncode != 0:
        undo()
        return outside([("form", "the seal refused it: " + " ".join((r.stdout + r.stderr).split())[-300:])])
    ok, why = commit_seal(lab, [study, p], f"seal {name} (charter {ch['version']}, {now:%Y-%m-%d})")
    if not ok:
        undo()
        return outside([("seal", "the seal could not be committed: " + " ".join(why.split())[-300:])])
    open(os.path.join(draft_dir, "DECIDED"), "w").write(f"INSIDE {stamp(now)} work/{name}\n")
    return "INSIDE", [], study


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("check", "adopt", "adopt-all"):
        sys.exit(__doc__)
    now = dt.datetime.strptime(a[a.index("--now") + 1], "%Y-%m-%dT%H:%M:%SZ") if "--now" in a else None
    if a[0] == "adopt-all":
        lab = os.path.dirname(TOOLS) if "--lab" not in a else os.path.abspath(a[a.index("--lab") + 1])
        for d in sorted(glob.glob(os.path.join(lab, "work", "_drafts", "*"))):
            if os.path.isfile(os.path.join(d, "DRAFT_QUESTION.md")):
                v, b, st = adopt(d, lab, now)
                if v != "decided":
                    print(f"{v:8s} {os.path.basename(d)}  " + ("; ".join(f"{c}: {w}" for c, w in b) or f"-> {os.path.relpath(st, lab)}"))
        return
    if len(a) < 2:
        sys.exit(__doc__)
    if a[0] == "check":
        b = check(a[1], now=now)
        print("INSIDE" if not b else "OUTSIDE  " + "; ".join(f"{c}: {w}" for c, w in b))
        sys.exit(0 if not b else 1)
    v, b, st = adopt(a[1], now=now)
    print(v, "; ".join(f"{c}: {w}" for c, w in b) or (st or ""))


if __name__ == "__main__":
    main()
