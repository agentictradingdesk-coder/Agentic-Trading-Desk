"""Archie's weekly clean-up of the six topic pages (lab owner, TESTLAB seat, 9 Dec 2026).
Rows that say the same thing are merged into one, rows that are wrong or out of date are
retired, each with its reason; a fresh agent checks every merge and every retirement; the pages stay append only.

  python3 tools/archie/pages.py audit <work/archie/cleanup_YYYYMMDD> [--pages-dir D] [--lessons-dir L]
      AUDIT.tsv: SAME (two or more live rows whose rules share >= 60% of their words), GONE (a row whose evidence file is no
      longer there or no longer holds its line), BROKEN (a rule broken twice or more: lessons/REPEATS.tsv). Nothing to look
      at: DONE.txt at once.
  Archie writes DECIDED.tsv: item_id, decision (KEEP, MERGE, RETIRE), ids, new_rule, topic, applies_to, why
      (MERGE: the ids become one new row, new_rule one sentence of at most 40 words; RETIRE: the ids go, why says why).
  python3 tools/archie/pages.py apply <dir> [--pages-dir D] [--lessons-dir L] [--agent-cmd CMD]
      refuses unless every item has a decision; asks a fresh agent about each MERGE and RETIRE; what it agrees with is done:
      a merged row is a new row of the lessons table (lessons/LESSONS.tsv, through tools/lessons.py) under its topic page's
      "Clean-up by Archie (date)" section, with its place (applies_to); the old ids and the retired ones get status retired
      with the reason (and replaced_by), so tools/archie/where.py stops showing them; the pages are printed from the table;
      RESULT.tsv says what was done and why; DONE.txt closes the clean-up.
"""
import argparse
import datetime
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import curate_check as cc  # noqa: E402

TEAM = cc.TEAM


def tsv(p):
    return cc.read_tsv(p) if os.path.exists(p) else []


def live_rows(pages_dir, lessons_dir):
    """the topic pages' table rows in force, from the lessons table"""
    return [{"topic": r["topic_key"], "id": r["id"], "wrong": r["why"], "rule": r["rule"], "held": r["held_by"], "line": r["line"].strip()}
            for r in cc.table_rows(lessons_dir) if r.get("status") != "retired"]


def cmd_audit(a):
    d = a.dir
    os.makedirs(d, exist_ok=True)
    rows = live_rows(a.pages_dir, a.lessons_dir)
    items, n = [], 0
    used = set()
    for i, r in enumerate(rows):                       # SAME: groups of rows that say the same thing
        if r["id"] in used:
            continue
        w = cc.words(r["rule"])
        grp = [r] + [s for s in rows[i + 1:] if s["id"] not in used and cc.overlap(w, cc.words(s["rule"])) >= 0.6]
        if len(grp) > 1:
            used |= {g["id"] for g in grp}
            n += 1
            items.append((f"S{n:03d}", "SAME", ",".join(g["id"] for g in grp), " || ".join(f"{g['id']} ({g['topic']}): {g['rule']}" for g in grp)))
    for r in rows:                                     # GONE: the evidence the row names is no longer there
        m = re.search(r"evidence ([^ )|]+)", r["held"])
        if m:
            p = m.group(1)
            p = p if os.path.isabs(p) else os.path.join(TEAM, p)
            if not os.path.exists(p):
                n += 1
                items.append((f"G{n:03d}", "GONE", r["id"], f"{r['id']}: {r['rule']} (evidence {m.group(1)} is not there)"))
    cnt = {}
    for x in tsv(os.path.join(a.lessons_dir, "REPEATS.tsv")):
        cnt[x["page_id"]] = cnt.get(x["page_id"], 0) + 1
    for i, k in sorted(cnt.items()):                   # BROKEN: a rule broken twice or more: is it right, is its step changed?
        if k >= 2 and any(r["id"] == i for r in rows):
            n += 1
            items.append((f"B{n:03d}", "BROKEN", i, f"{i} broken {k} times: " + next(r["rule"] for r in rows if r["id"] == i)))
    with open(os.path.join(d, "AUDIT.tsv"), "w", encoding="utf-8") as fh:
        fh.write("item_id\tkind\tids\ttext\n" + "".join("\t".join(cc.clean(x) for x in it) + "\n" for it in items))
    if not items:
        with open(os.path.join(d, "DONE.txt"), "w", encoding="utf-8") as fh:
            fh.write(f"nothing to clean: {len(rows)} live rows\n")
    print(f"audit {d}: {len(rows)} live rows; {len(items)} items ({sum(1 for x in items if x[1] == 'SAME')} same, "
          f"{sum(1 for x in items if x[1] == 'GONE')} gone, {sum(1 for x in items if x[1] == 'BROKEN')} broken)")
    return 0


def prompt(items):
    import json
    return ("You review the clean-up of a lessons register kept by a team of AI agents. Each item shows the rows it is about and "
            "the decision taken: MERGE (the rows say the same thing; they become the one new rule shown, which must keep every "
            "point of the old rows that still matters) or RETIRE (the rows go, for the reason shown). For each item answer "
            "verdict 'agree' when the decision is right and its reason holds, else 'disagree'. Reply with ONE JSON list and "
            'nothing else: [{"id": "...", "verdict": "agree" or "disagree", "topic": "-", "why": "<one sentence>"}]\n\n'
            + json.dumps(items, ensure_ascii=False, indent=0))


def cmd_apply(a):
    d = a.dir
    audit = {r["item_id"]: r for r in tsv(os.path.join(d, "AUDIT.tsv"))}
    dec = {r["item_id"]: r for r in tsv(os.path.join(d, "DECIDED.tsv"))}
    miss = [i for i in audit if i not in dec]
    if miss:
        print(f"REFUSED: {len(miss)} of {len(audit)} items have no decision (first {miss[:3]}); nothing done")
        return 3
    rows = {r["id"]: r for r in live_rows(a.pages_dir, a.lessons_dir)}
    res, ask = [], []
    for i, r in dec.items():
        k = r["decision"].strip().upper()
        ids = [x.strip() for x in r["ids"].split(",") if x.strip()]
        bad = [x for x in ids if x not in rows]
        if k == "KEEP":
            res.append((i, k, "kept", cc.clean(r["why"])))
            continue
        if k not in ("MERGE", "RETIRE") or bad or not ids:
            res.append((i, k, "refused", f"unknown decision or ids not live: {bad or ids}"))
            continue
        if k == "MERGE":
            nr = cc.clean(r["new_rule"])
            if not nr or len(nr.split()) > 40 or re.search(r"[.!?]\s+[A-Z]", nr) or r["topic"] not in cc.PAGES or len(ids) < 2:
                res.append((i, k, "refused", "a merge needs two ids or more, one topic of six and one rule of at most 40 words"))
                continue
            ap = cc.clean(r.get("applies_to")) or "all"
            if not cc.applies_ok(ap):          # 9 Dec 2026: the first clean-up wrote free text here, which no step matches
                res.append((i, k, "refused", f"applies_to '{ap}' is not all, a member, member:duty or builder:/tester:STEP"))
                continue
        ask.append({"id": i, "decision": k, "rows": [f"{x}: {rows[x]['rule']} (what went wrong: {rows[x]['wrong']})" for x in ids],
                    "new_rule": cc.clean(r.get("new_rule")) if k == "MERGE" else "", "why": cc.clean(r["why"])})
    verdicts = {}
    if ask:
        got, tail = cc.ask_agent(ask, a.agent_cmd, prompt_text=prompt(ask))
        verdicts.update(got)
        if any(x["id"] not in verdicts for x in ask):
            print(f"STOPPED: the fresh agent gave no answer for some items ({cc.clean(tail)[-200:]}); nothing done")
            return 4
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    day = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    retire, merged = [], {}
    for x in ask:
        v = verdicts[x["id"]]
        r = dec[x["id"]]
        ids = [y.strip() for y in r["ids"].split(",") if y.strip()]
        if str(v.get("verdict", "")).lower() != "agree":
            res.append((x["id"], x["decision"], "not done", f"the fresh agent disagreed: {cc.clean(v.get('why'))}"))
            continue
        if x["decision"] == "MERGE":
            merged.setdefault(r["topic"], []).append((x["id"], ids, cc.clean(r["new_rule"]), cc.clean(r.get("applies_to")), cc.clean(r["why"])))
        else:
            retire += [(y, f"retired: {cc.clean(r['why'])} ({x['id']})") for y in ids]
            res.append((x["id"], "RETIRE", "done", f"{', '.join(ids)} retired: {cc.clean(r['why'])}; the fresh agent: {cc.clean(v.get('why'))}"))
    os.makedirs(a.lessons_dir, exist_ok=True)
    L = cc.lib()
    for t, ms in merged.items():         # 9 Dec 2026: the table is the one place; the pages are printed from it
        for item, ids, nr, ap, why in ms:
            nid = f"{cc.PREFIX[t]}{L.next_page_id(cc.PREFIX[t], a.lessons_dir):03d}"
            L.new_page_row(cc.PAGES[t].split("_")[0], f"Clean-up by Archie ({day})", nid, f"merged from {', '.join(ids)}: {why}", nr,
                           f"WORDS (clean-up {item})", member="archie", applies_to=ap or "all", filed=stamp,
                           ld=a.lessons_dir, pd=a.pages_dir)
            retire += [(y, f"merged into {nid} ({item})") for y in ids]
            res.append((item, "MERGE", "done", f"{', '.join(ids)} -> {nid}: {nr}"))
    if retire:
        L.retire_page_rows([(y, cc.clean(w), (re.search(r"merged into (\S+)", w) or [None, "-"])[1]) for y, w in retire],
                           a.lessons_dir, a.pages_dir)
    with open(os.path.join(d, "RESULT.tsv"), "w", encoding="utf-8") as fh:
        fh.write("item_id\tdecision\tdone\twhy\n" + "".join("\t".join(cc.clean(z) for z in row) + "\n" for row in res))
    with open(os.path.join(d, "DONE.txt"), "w", encoding="utf-8") as fh:
        fh.write(f"applied {stamp}: {sum(1 for r in res if r[2] == 'done')} done, {sum(1 for r in res if r[2] != 'done')} not\n")
    print(f"clean-up {d}: {sum(1 for r in res if r[1] == 'MERGE' and r[2] == 'done')} merged, {len(retire)} ids retired, "
          f"{sum(1 for r in res if r[2] in ('not done', 'refused'))} not done; RESULT.tsv")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(prog="pages.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("audit", "apply"):
        s = sub.add_parser(name)
        s.add_argument("dir")
        s.add_argument("--pages-dir", default=os.path.join(TEAM, "docs"))
        s.add_argument("--lessons-dir", default=os.path.join(TEAM, "lessons"))
        if name == "apply":
            s.add_argument("--agent-cmd")
    a = ap.parse_args(argv)
    return {"audit": cmd_audit, "apply": cmd_apply}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
