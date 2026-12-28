#!/usr/bin/env python3
"""The crew's lessons, in one table: lessons/LESSONS.tsv (lab owner, TESTLAB seat, 9 Dec 2026). This program is the table's
only writer; the pages (lessons/LESSONS.md and the six docs/*_LESSONS.md) are printed from it and never edited by hand.

usage: python3 tools/lessons.py find <word> [<word> ...] [--member m] [--step s] [--topic t] [--page P] [--all]
                                                         anyone: every lesson in force, register and topic pages, that holds
                                                         every word and passes the filters; --all shows retired ones too
       python3 tools/lessons.py brief <two or three words of the study>   before a study's first try: the register's
                                                         lessons that hold any of the words, and every adopted rule
       python3 tools/lessons.py add work/<study>        Archie: files the lessons of a closed study (check_close must pass)
       python3 tools/lessons.py learn <member> keep|change|stop "<lesson>" <evidence file>   Archie: a member's evening
                                                         learning, filed provisional (the owner, 7 Dec 2026, 14:10Z)
       python3 tools/lessons.py confirm L-NNN work/<study>  Archie: a later study's close bears the lesson out (it cites L-NNN)
       python3 tools/lessons.py adopt L-NNN docs/trials/<name>.md   the owner only, with a paired trial that passes
       python3 tools/lessons.py retire L-NNN "<reason>"  the owner only: a lesson no longer holds
       python3 tools/lessons.py check                    every lesson well formed, its evidence still there, pages as printed
       python3 tools/lessons.py print                    writes the pages from the table (every writing command does it too)
       python3 tools/lessons.py convert [--out lessons]  once: builds the table and the page frames from today's pages
why: book chapters 11 and 12; 9 Dec 2026, the owner: the lessons in one agent-friendly table, and every reader and writer with it.

The table: one row per lesson, tab separated, a backslash, a tab and a new line inside a field written as \\\\, \\t and \\n.
Columns: id, filed_utc, page, topic, member, applies_to, kind, rule, why, evidence, held_by, status, note, from_n, from_unit,
replaced_by, line, source. page is LESSONS (the register) or a topic page (CODING, DISK, LIVE, NIGHTLY, RESEARCH, TESTING);
topic is the page's section; member who or which study it came from; applies_to where the step instructions show it (all, a
member, member:duty, builder:STEP, tester:STEP; empty: shown nowhere); status provisional, adopted, held or retired; line the
lesson exactly as its page prints it. A row is never removed: a retired lesson keeps its row. Each change of a row is written in
lessons/LESSONS_CHANGES.tsv (utc, id, column, old, new).

The page frames (lessons/pages/<PAGE>.frame.md) hold each page's own words, with one {{lesson:<id>}} line where a lesson goes.
Every lesson enters as "provisional" from one study or run; another study's close that cites it confirms it. Only the owner
adopts one (a paired trial, tools/trial.py) or retires a register lesson; Archie's weekly clean-up retires page lessons
(tools/archie/pages.py). An adopted rule not confirmed or re-tried for 90 days is flagged "review due".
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
import datetime
import os
import re
import sys

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.environ.get("LESSONS_LAB") or os.path.dirname(TOOLS)   # LESSONS_LAB: a drill's own copy of the lab
sys.path.insert(0, TOOLS)

COLS = ("id", "filed_utc", "page", "topic", "member", "applies_to", "kind", "rule", "why", "evidence", "held_by", "status",
        "note", "from_n", "from_unit", "replaced_by", "line", "source")
PAGES = {"LESSONS": "LESSONS.md", "CODING": "CODING_LESSONS.md", "TESTING": "TESTING_LESSONS.md", "DISK": "DISK_LESSONS.md",
         "LIVE": "LIVE_LESSONS.md", "NIGHTLY": "NIGHTLY_LESSONS.md", "RESEARCH": "RESEARCH_LESSONS.md"}
# LESSONS.md sits in the lessons folder (ld, default lessons/), the six topic pages in the pages folder (pd, default docs/).
PRINTED = ("Printed from lessons/LESSONS.tsv by tools/lessons.py print. Do not edit this page: change the table with "
           "tools/lessons.py.")
HEAD = ("# Lessons\n\nThe crew's lessons, filed by Archie from each study's CLOSE.md (tools/lessons.py). Never delete a line.\n"
        "Status: provisional (a hint: check its evidence before following it), adopted (a rule, by the owner), retired (no longer holds).\n\n")
TABLE_HEAD = "| id | what went wrong | the rule now | held by |\n|---|---|---|---|\n"
LINE = re.compile(r"- (L-\d{3}) \| (\d{4}-\d{2}-\d{2}) \| ([\w.-]+) \| (keep|change|stop) \| (provisional|adopted|retired)"
                  r"(?: \(([^)]*)\))? \| (.+?) \| evidence: (\S+) \| from: (\d+) (\w+)")
SLOT = re.compile(r"^\{\{lesson:([^}]+)\}\}$")


def dirs(ld=None, pd=None):
    return ld or os.path.join(LAB, "lessons"), pd or os.path.join(LAB, "docs")


def paths(ld=None):
    ld = dirs(ld)[0]
    return os.path.join(ld, "LESSONS.tsv"), os.path.join(ld, "pages"), os.path.join(ld, "LESSONS_CHANGES.tsv")


def page_path(page, ld=None, pd=None):
    ld, pd = dirs(ld, pd)
    return os.path.join(ld if page == "LESSONS" else pd, PAGES[page])


def _text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def utc():
    return datetime.datetime.now(datetime.timezone.utc)


# ---------- the table ----------
def esc(s):
    return str(s if s is not None else "").replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n")


def unesc(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            out.append({"n": "\n", "t": "\t", "\\": "\\"}.get(s[i + 1], s[i + 1]))
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def read_table(ld=None):
    """[row dict] in table order; [] when there is no table yet"""
    p = paths(ld)[0]
    if not os.path.isfile(p):
        return []
    with open(p, encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        return [dict(zip(head, (unesc(x) for x in ln.rstrip("\n").split("\t")))) for ln in fh if ln.strip()]


def write_table(rows, ld=None):
    """the whole table, at once (a temporary file, then a rename); a row is never dropped"""
    p = paths(ld)[0]
    old = {r["id"] for r in read_table(ld)}
    gone = old - {r["id"] for r in rows}
    if gone:
        raise SystemExit(f"REFUSED: the table would lose {sorted(gone)[:5]}: a row is never removed")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + ".tmp", "w", encoding="utf-8") as fh:
        fh.write("\t".join(COLS) + "\n")
        for r in rows:
            fh.write("\t".join(esc(r.get(c, "")) for c in COLS) + "\n")
    os.replace(p + ".tmp", p)


def log_change(ld, rid, col, old, new):
    p = paths(ld)[2]
    new_file = not os.path.isfile(p)
    with open(p, "a", encoding="utf-8") as fh:
        if new_file:
            fh.write("utc\tid\tcolumn\told\tnew\n")
        fh.write("\t".join(esc(x) for x in (utc().strftime("%Y%m%dT%H%M%SZ"), rid, col, old, new)) + "\n")


def change(rows, rid, ld=None, **new):
    """set columns of one row (logged); returns the row"""
    r = next((x for x in rows if x["id"] == rid), None)
    if r is None:
        raise SystemExit(f"REFUSED: no lesson {rid}")
    for k, v in new.items():
        if r.get(k, "") != v:
            log_change(ld, rid, k, r.get(k, ""), v)
            r[k] = v
    return r


def reg_line(r):
    st = r["status"] + (f" ({r['note']})" if r.get("note") else "")
    return (f"- {r['id']} | {r['filed_utc'][:10]} | {r['member']} | {r['kind']} | {st} | {r['rule']} | evidence: {r['evidence']} | "
            f"from: {r['from_n']} {r['from_unit']}")


def table_line(r):
    return f"| {r['id']} | {r['why']} | {r['rule']} | {r['held_by']} |"


# ---------- the pages ----------
def frame_path(page, ld=None):
    return os.path.join(paths(ld)[1], f"{page}.frame.md")


def render(page, rows, ld=None):
    """a page's text: its frame with each slot filled by its lesson's line; the PRINTED line first"""
    by = {r["id"]: r for r in rows}
    out = [PRINTED, ""]
    with open(frame_path(page, ld), encoding="utf-8") as fh:
        for ln in fh.read().split("\n"):
            m = SLOT.match(ln)
            if m:
                if m.group(1) not in by:
                    raise SystemExit(f"REFUSED: the frame of {page} names {m.group(1)}, which the table does not hold")
                out.append(by[m.group(1)]["line"])
            else:
                out.append(ln)
    return "\n".join(out)


def print_pages(ld=None, pd=None, rows=None):
    """writes every page from the table and its frame; returns the paths written"""
    rows = read_table(ld) if rows is None else rows
    done = []
    for page in PAGES:
        if not os.path.isfile(frame_path(page, ld)):
            continue
        p = page_path(page, ld, pd)
        text = render(page, rows, ld)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + ".tmp", "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(p + ".tmp", p)
        done.append(p)
    return done


def add_slot(page, topic, rid, ld=None, title=None):
    """a slot for a new lesson: after the last slot of the page's section `topic`, or under a new section at the end"""
    fp = frame_path(page, ld)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    text = _text(fp) if os.path.isfile(fp) else (title or f"# {page.title()} lessons") + "\n"
    lines = text.split("\n")
    slot = "{{lesson:" + rid + "}}"
    if page == "LESSONS":
        while lines and lines[-1] == "":
            lines.pop()
        lines += [slot, ""]
    else:
        head = f"## {topic}"
        at = [i for i, ln in enumerate(lines) if ln == head]
        if at:
            j, last = at[-1] + 1, None
            while j < len(lines) and not lines[j].startswith("## "):
                if SLOT.match(lines[j]):
                    last = j
                j += 1
            k = (last + 1) if last is not None else j
            lines.insert(k, slot)
        else:
            while lines and lines[-1] == "":
                lines.pop()
            lines += ["", head] + TABLE_HEAD.rstrip("\n").split("\n") + [slot, ""]
    with open(fp + ".tmp", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    os.replace(fp + ".tmp", fp)


def new_page_row(page, topic, rid, why, rule, held_by, member="", applies_to="", evidence="", filed=None, ld=None, pd=None):
    """a held lesson on a topic page (Archie's nightly filing and weekly merges): a table row, its slot, the pages printed"""
    rows = read_table(ld)
    if any(r["id"] == rid for r in rows):
        raise SystemExit(f"REFUSED: {rid} is in the table already")
    r = {c: "" for c in COLS}
    r.update(id=rid, filed_utc=filed or utc().strftime("%Y%m%dT%H%M%SZ"), page=page, topic=topic, member=member,
             applies_to=applies_to, rule=rule.replace("|", "/"), why=why.replace("|", "/"), evidence=evidence,
             held_by=held_by, status="held", replaced_by="-", source="tools/lessons.py")
    r["line"] = table_line(r)
    rows.append(r)
    write_table(rows, ld)
    log_change(ld, rid, "row", "", "added")
    add_slot(page, topic, rid, ld, title=f"# {page.title()} lessons")
    print_pages(ld, pd, rows)
    return r


def retire_page_rows(retire, ld=None, pd=None):
    """[(id, why, replaced_by or "-")]: page lessons retired by the weekly clean-up; their rows and lines stay"""
    rows = read_table(ld)
    stamp = utc().strftime("%Y%m%dT%H%M%SZ")
    for rid, why, by in retire:
        change(rows, rid, ld, status="retired", note=f"{stamp}: {why}", replaced_by=by or "-")
    write_table(rows, ld)
    print_pages(ld, pd, rows)


def next_page_id(prefix, ld=None):
    n = [int(m.group(1)) for r in read_table(ld) for m in [re.fullmatch(re.escape(prefix) + r"(\d+)", r["id"])] if m]
    return max(n, default=0) + 1


def in_force(ld=None):
    return [r for r in read_table(ld) if r.get("status") != "retired"]


# ---------- convert: today's pages into the table, once ----------
def _row_date(text):
    m = re.search(r"\((\d{4}-\d{2}-\d{2})", text)
    if m:
        return m.group(1)
    months = {m_: i for i, m_ in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), 1)}
    m = re.search(r"\((\d{1,2}) ([A-Z][a-z]{2}) (\d{4})", text)
    return f"{m.group(3)}-{months[m.group(2)]:02d}-{int(m.group(1)):02d}" if m and m.group(2) in months else ""


def _tsv(p):
    if not os.path.isfile(p):
        return []
    with open(p, encoding="utf-8", errors="replace") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        return [dict(zip(head, x.rstrip("\n").split("\t"))) for x in fh if x.strip()]


def _reg_row(ln, seen):
    r = {c: "" for c in COLS}
    m = LINE.fullmatch(ln.strip())
    if m:
        r.update(id=m.group(1), filed_utc=m.group(2), member=m.group(3), kind=m.group(4), status=m.group(5), note=m.group(6) or "",
                 rule=m.group(7), evidence=m.group(8), from_n=m.group(9), from_unit=m.group(10))
    else:                                             # a line not in the register's form: its fields as far as they go
        f = ln[2:].split(" | ")
        st = f[4] if len(f) > 4 else ""
        mm = re.fullmatch(r"(\w+)(?: \((.*)\))?", st)
        ev = re.search(r" \| evidence: (\S+)", ln)
        fr = re.search(r" \| from: (\d+) (\w+)\s*$", ln)
        r.update(id=f[0], filed_utc=f[1] if len(f) > 1 else "", member=f[2] if len(f) > 2 else "",
                 kind=f[3] if len(f) > 3 else "", status=mm.group(1) if mm else st, note=(mm.group(2) or "") if mm else "",
                 rule=" | ".join(f[5:]).split(" | evidence: ")[0] if len(f) > 5 else "",
                 evidence=ev.group(1) if ev else "", from_n=fr.group(1) if fr else "", from_unit=fr.group(2) if fr else "")
    base = r["id"]
    n = 1
    while r["id"] in seen:                            # the register held some ids twice: the later one gets .2, .3, ...
        n += 1
        r["id"] = f"{base}.{n}"
    if n > 1:
        r["note"] = (r["note"] + "; " if r["note"] else "") + f"its line says {base}, which an earlier line has too"
    r.update(page="LESSONS", topic="register", line=ln, source="lessons/LESSONS.md", replaced_by="-")
    return r


def convert(ld=None, pd=None, out=None):
    """-> (rows, frames, counts): the table and the frames built from <ld>/LESSONS.md, the six pages in <pd>, <ld>/WHERE.tsv and
    <ld>/RETIRED.tsv. Written into the lessons folder `out` (table, frames); nothing is written when out is None."""
    ld, pd = dirs(ld, pd)
    rows, frames, counts, seen = [], {}, {}, set()
    for page in PAGES:
        p = page_path(page, ld, pd)
        rel = os.path.relpath(p, os.path.dirname(ld))
        if not os.path.isfile(p):
            continue
        text = _text(p)
        if text.startswith(PRINTED):
            raise SystemExit(f"REFUSED: {rel} is printed already: the table exists")
        lines, fr, topic, n, i = text.split("\n"), [], "", 0, 0
        while i < len(lines):
            ln = lines[i]
            if ln.startswith("## "):
                topic = ln[3:].strip()
            if page == "LESSONS" and ln.startswith("- L-"):
                r = _reg_row(ln, seen)
            elif page != "LESSONS" and ln.startswith("| ") and not re.match(r"^\| (id|-+) \|", ln):
                c = [x.strip() for x in ln.strip().strip("|").split("|")]
                r = {k: "" for k in COLS}
                ev = re.search(r"\(evidence ([^)]+)\)", c[3] if len(c) > 3 else "")
                r.update(id=c[0], why=c[1] if len(c) > 1 else "", rule=c[2] if len(c) > 2 else "",
                         held_by=" | ".join(c[3:]), evidence=ev.group(1) if ev else "", filed_utc=_row_date(ln), line=ln)
            elif page != "LESSONS" and re.match(r"^- [A-Z]+\d+ ", ln):
                block = [ln]
                while i + 1 < len(lines) and lines[i + 1].startswith("  ") and lines[i + 1].strip():
                    i += 1
                    block.append(lines[i])
                whole = " ".join(x.strip() for x in block)
                hb = re.search(r"Holds: ([^.]+)\.?\s*$", whole)
                r = {k: "" for k in COLS}
                r.update(id=whole.split(" ")[1], rule=re.sub(r"^- \S+ (\([^)]*\) )?", "", whole), held_by=hb.group(1) if hb else "",
                         filed_utc=_row_date(whole), line="\n".join(block))
            else:
                fr.append(ln)
                i += 1
                continue
            if page != "LESSONS":
                if r["id"] in seen:
                    raise SystemExit(f"REFUSED: {r['id']} is on two pages ({rel}); give one of them a new id first")
                r.update(page=page, topic=topic, status="held", replaced_by="-", source=rel)
            seen.add(r["id"])
            rows.append(r)
            fr.append("{{lesson:" + r["id"] + "}}")
            n += 1
            i += 1
        frames[page] = "\n".join(fr)
        counts[rel] = n
    by = {r["id"]: r for r in rows}
    last = {}
    for w in _tsv(os.path.join(ld, "WHERE.tsv")):
        last[w.get("page_id")] = w
    for i, w in last.items():
        if i not in by:
            raise SystemExit(f"REFUSED: lessons/WHERE.tsv names {i}, which no page holds")
        by[i]["applies_to"] = w.get("applies_to", "")
        by[i]["filed_utc"] = by[i]["filed_utc"] or w.get("filed_utc", "")
    counts["lessons/WHERE.tsv"] = len(last)
    ret = _tsv(os.path.join(ld, "RETIRED.tsv"))
    for x in ret:
        i = x.get("page_id")
        if i not in by:
            raise SystemExit(f"REFUSED: lessons/RETIRED.tsv names {i}, which no page holds")
        m = re.search(r"merged into (\S+)", x.get("why", ""))
        by[i].update(status="retired", note=f"{x.get('retired_utc', '')}: {x.get('why', '')}", replaced_by=m.group(1) if m else "-")
    counts["lessons/RETIRED.tsv"] = len(ret)
    if out:
        write_table(rows, out)
        os.makedirs(paths(out)[1], exist_ok=True)
        for page, text in frames.items():
            with open(frame_path(page, out), "w", encoding="utf-8") as fh:
                fh.write(text)
    return rows, frames, counts


# ---------- the commands ----------
def _next_l(rows):
    return max([int(m.group(1)) for r in rows for m in [re.fullmatch(r"L-(\d{3})", r["id"])] if m] or [0]) + 1


def _new_reg(rows, member, kind, status, note, text, ev, n, unit):
    r = {c: "" for c in COLS}
    r.update(id=f"L-{_next_l(rows):03d}", filed_utc=utc().strftime("%Y-%m-%d"), page="LESSONS", topic="register", member=member,
             kind=kind, status=status, note=note, rule=text.replace("|", "/"), evidence=ev, from_n=str(n),
             from_unit=unit, replaced_by="-", source="tools/lessons.py")
    r["line"] = reg_line(r)
    rows.append(r)
    log_change(None, r["id"], "row", "", "added")
    add_slot("LESSONS", "register", r["id"], None, title=HEAD.rstrip("\n"))
    return r


def _count(n):
    return "1 lesson" if n == 1 else f"{n} lessons"


def _new_project():
    """neither a table nor a page: nothing has been learned here yet"""
    return not os.path.isfile(paths()[0]) and not any(os.path.isfile(page_path(p)) for p in PAGES)


def _need_table(start=False):
    """the table is there; in a new project the first lesson begins it (start), and until then there are none"""
    if start and _new_project():
        write_table([])
    if not os.path.isfile(paths()[0]) and not _new_project():
        sys.exit("REFUSED: no lessons/LESSONS.tsv yet: python3 tools/lessons.py convert --out lessons first")


def _elsewhere(ev):
    """this evidence is not part of this copy: its folder stands in lessons/ELSEWHERE.txt (the public copy leaves the notebooks out)"""
    p = os.path.join(dirs()[0], "ELSEWHERE.txt")
    if not os.path.isfile(p):
        return False
    with open(p, encoding="utf-8") as fh:
        return any(ev.startswith(x.strip()) for x in fh if x.strip() and not x.startswith("#"))


def cmd_add(study_dir):
    import subprocess
    from check_close import lessons_of  # noqa: PLC0415
    study_dir = os.path.realpath(study_dir)
    r = subprocess.run([sys.executable, os.path.join(TOOLS, "check_close.py"), study_dir], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("REFUSED: the close does not pass check_close:\n" + "\n".join(x for x in r.stdout.splitlines() if x.startswith("FAIL")))
    study = os.path.basename(study_dir)
    _need_table(start=True)
    rows = read_table()
    if any(x["member"] == study and x["page"] == "LESSONS" for x in rows):
        sys.exit(f"REFUSED: the lessons of {study} are filed already")
    rel = os.path.relpath(study_dir, LAB)
    for kind, text, ev, n, unit in lessons_of(study_dir):
        evp = ev if os.path.isfile(os.path.join(LAB, ev)) else os.path.join(rel, ev)
        x = _new_reg(rows, study, kind, "provisional", "1 study; one outcome: may be luck" if n <= 1 else "1 study", text, evp, n, unit)
        print(f"filed {x['id']} ({kind}, provisional, from {n} {unit}): {text[:70]}")
    write_table(rows)
    print_pages(None, None, rows)


def cmd_learn(member, kind, text, ev):
    """A member's learning from its evening review: provisional, from one run, its evidence a file in the project."""
    if not re.fullmatch(r"[a-z][a-z0-9_-]*", member) or kind not in ("keep", "change", "stop") or not text.strip():
        sys.exit('REFUSED: python3 tools/lessons.py learn <member> keep|change|stop "<lesson>" <evidence file>')
    evp = os.path.relpath(os.path.realpath(ev), LAB)
    if evp.startswith("..") or not os.path.isfile(os.path.join(LAB, evp)):
        sys.exit(f"REFUSED: the evidence {ev} must be a file in the project")
    _need_table(start=True)
    rows = read_table()
    if any(x["rule"] == text.replace("|", "/").strip() for x in rows):
        sys.exit("REFUSED: this lesson is filed already")
    x = _new_reg(rows, member, kind, "provisional", "1 run; kept only after a paired trial", text.strip(), evp, 1, "run")
    write_table(rows)
    print_pages(None, None, rows)
    print(f"filed {x['id']} ({kind}, provisional, from {member}): {text[:70]}")


def find(words, member=None, step=None, topic=None, page=None, everything=False, ld=None):
    """the rows that match every word (in id, rule, why, topic, member) and every filter; retired left out unless everything"""
    words = [w.lower() for w in words]
    out = []
    for r in read_table(ld):
        if r.get("status") == "retired" and not everything:
            continue
        hay = " ".join(r.get(c, "") for c in ("id", "rule", "why", "topic", "member", "held_by")).lower()
        places = {p.strip() for p in r.get("applies_to", "").split(",") if p.strip()}
        if words and not all(w in hay for w in words):
            continue
        if member and member != r.get("member") and member not in places and not any(p.split(":")[0] == member for p in places):
            continue
        if step and not any(p.endswith(":" + step) for p in places):
            continue
        if topic and topic.lower() not in r.get("topic", "").lower():
            continue
        if page and page.upper() != r.get("page"):
            continue
        out.append(r)
    return out


def cmd_brief(words):
    """the register's lessons in force that hold any of the words (in the lesson or its study), and every adopted rule"""
    _need_table()
    words = [w.lower() for w in words]
    shown = 0
    for r in read_table():
        if r["page"] != "LESSONS" or r["status"] == "retired":
            continue
        if r["status"] == "adopted" or any(w in r["rule"].lower() or w in r["member"].lower() for w in words):
            tag = "RULE" if r["status"] == "adopted" else f"hint ({r['status']}" + (", " + r["note"] if r["note"] else "") + ")"
            print(f"{r['id']} {tag}: {r['kind']}: {r['rule']}  [evidence: {r['evidence']}; from {r['from_n']} {r['from_unit']}]")
            shown += 1
    print(f"\n{_count(shown)}" + ("" if shown else ": nothing filed yet that matches"))


def cmd_find(a):
    opts, words, i = {}, [], 0
    while i < len(a):
        if a[i] in ("--member", "--step", "--topic", "--page") and i + 1 < len(a):
            opts[a[i][2:]] = a[i + 1]
            i += 2
        elif a[i] == "--all":
            opts["everything"] = True
            i += 1
        else:
            words.append(a[i])
            i += 1
    _need_table()
    got = find(words, **opts)
    for r in got:
        tag = {"adopted": "RULE", "held": "HELD", "retired": "RETIRED"}.get(r["status"], f"hint ({r['status']}" + (f", {r['note']})" if r["note"] else ")"))
        where = f"; shown at {r['applies_to']}" if r.get("applies_to") else ""
        print(f"{r['id']} {tag} [{r['page']}: {r['topic']}]: {r['rule']}  [evidence: {r['evidence'] or r['held_by'] or '-'}{where}]")
    print(f"\n{_count(len(got))}" + ("" if got else ": none matches"))


def cmd_confirm(lid, study_dir):
    _need_table()
    study_dir = os.path.realpath(study_dir)
    close = os.path.join(study_dir, "CLOSE.md")
    if not os.path.isfile(close) or not re.search(rf"\b{re.escape(lid)}\b", _text(close)):
        sys.exit(f"REFUSED: {os.path.relpath(study_dir, LAB)}/CLOSE.md does not cite {lid}")
    study = os.path.basename(study_dir)
    rows = read_table()
    r = next((x for x in rows if x["id"] == lid), None)
    if r is None:
        sys.exit(f"REFUSED: no lesson {lid}")
    if r["member"] == study:
        sys.exit(f"REFUSED: {lid} comes from {study}; a confirmation comes from another study")
    mm = re.match(r"(\d+) stud(?:y|ies)(.*)", r["note"] or "1 study")
    n = int(mm.group(1)) + 1 if mm else 2
    change(rows, lid, None, note=f"{n} studies, last {study} {utc():%Y-%m-%d}")
    if r["page"] == "LESSONS":
        change(rows, lid, None, line=reg_line(r))
    write_table(rows)
    print_pages(None, None, rows)
    print(f"{lid} confirmed by {study}: {r['note']}")


def cmd_status(lid, new, reason):
    _need_table()
    if new == "adopted":
        import subprocess
        tp = os.path.realpath(reason)
        if not os.path.isfile(tp):
            sys.exit("REFUSED: adopting needs a paired trial: python3 tools/lessons.py adopt L-NNN docs/trials/<name>.md")
        r = subprocess.run([sys.executable, os.path.join(TOOLS, "trial.py"), "check", tp], capture_output=True, text=True)
        txt = _text(tp)
        if r.returncode != 0 or not re.search(r"^adopt:", txt.split("## Decision", 1)[-1].strip(), re.M):
            sys.exit("REFUSED: the trial does not pass, or its decision is not adopt:\n" + "\n".join(x for x in r.stdout.splitlines() if x.startswith("FAIL") or "->" in x))
        if not re.search(rf"\b{re.escape(lid)}\b", txt):
            sys.exit(f"REFUSED: the trial does not name {lid}")
        reason = "trial " + os.path.relpath(tp, LAB)
    if not reason.strip():
        sys.exit("REFUSED: give a reason")
    rows = read_table()
    r = next((x for x in rows if x["id"] == lid), None)
    if r is None:
        sys.exit(f"REFUSED: no lesson {lid}")
    if r["status"] == "retired":
        sys.exit(f"REFUSED: {lid} is retired")
    note = f"{utc():%Y-%m-%d}: {reason.replace('|', '/').replace(')', ']').replace('(', '[')}"
    change(rows, lid, None, status=new, note=note)
    if r["page"] == "LESSONS":
        change(rows, lid, None, line=reg_line(r))
    write_table(rows)
    print_pages(None, None, rows)
    print(f"{lid} is now {new}")


def cmd_check():
    fails, away = 0, 0
    if _new_project():
        print("all PASS (no lesson is filed yet)")
        return 0
    if not os.path.isfile(paths()[0]):
        print("FAIL  no lessons/LESSONS.tsv")
        return 1
    rows = read_table()
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        print("FAIL  an id is in the table twice"); fails += 1
    today = datetime.date.today()
    for r in rows:
        if r["status"] not in ("provisional", "adopted", "held", "retired"):
            print(f"NOTE  {r['id']}: status {r['status']!r} (filed before the table) is not provisional, adopted, held or retired")
        form = r["page"] == "LESSONS" and bool(LINE.fullmatch(r["line"]))   # filed in the register's form (all but 16 old lines)
        if form and "." not in r["id"] and r["line"] != reg_line(r):
            print(f"FAIL  {r['id']}: its printed line does not match its columns (the table edited by hand?)"); fails += 1
        if r["status"] == "adopted":
            dates = [datetime.date.fromisoformat(d) for d in re.findall(r"\d{4}-\d{2}-\d{2}", r["note"] or "")]
            if dates and (today - max(dates)).days > 90:
                print(f"NOTE  {r['id']}: adopted, and not confirmed or re-tried for {(today - max(dates)).days} days: review due")
        if form and not os.path.isfile(os.path.join(LAB, r["evidence"])):
            if _elsewhere(r["evidence"]):
                away += 1
            else:
                print(f"FAIL  {r['id']}: its evidence {r['evidence']} is gone"); fails += 1
        elif r["page"] == "LESSONS" and not form:
            print(f"NOTE  {r['id']}: its line was filed before the table, not in the register's form: its evidence is in its words")
        if r["status"] in ("adopted", "retired") and not r["note"]:
            print(f"FAIL  {r['id']}: {r['status']} without a dated reason"); fails += 1
    for page in PAGES:
        p = page_path(page)
        if os.path.isfile(frame_path(page)) and (not os.path.isfile(p) or _text(p) != render(page, rows)):
            print(f"FAIL  {os.path.relpath(p, LAB)} is not as the table prints it (edited by hand?): python3 tools/lessons.py print"); fails += 1
    if away:
        print(f"NOTE  {away} lessons rest on files that are not part of this copy (lessons/ELSEWHERE.txt): nobody can look at them here")
    print(f"\n{fails} FAIL" if fails else f"all PASS ({_count(len(rows))})")
    return 1 if fails else 0


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "add":
        cmd_add(a[1])
    elif len(a) == 5 and a[0] == "learn":
        cmd_learn(a[1], a[2], a[3], a[4])
    elif len(a) >= 1 and a[0] == "find":
        cmd_find(a[1:])
    elif len(a) >= 1 and a[0] == "brief":
        cmd_brief(a[1:])
    elif len(a) == 3 and a[0] == "confirm":
        cmd_confirm(a[1], a[2])
    elif len(a) == 3 and a[0] in ("adopt", "retire"):
        cmd_status(a[1], "adopted" if a[0] == "adopt" else "retired", a[2])
    elif a == ["check"]:
        sys.exit(cmd_check())
    elif a == ["print"]:
        _need_table()
        for p in print_pages():
            print(f"printed {os.path.relpath(p, LAB)}")
    elif a and a[0] == "convert":
        out = a[a.index("--out") + 1] if "--out" in a and a.index("--out") + 1 < len(a) else None
        rows, frames, counts = convert(None, None, out)
        for k, v in counts.items():
            print(f"{k}: {v}")
        print(f"{len(rows)} rows" + (f" written to {os.path.join(out, 'LESSONS.tsv')} with {len(frames)} frames" if out else
                                     " (nothing written: --out <lessons folder> writes them)"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
