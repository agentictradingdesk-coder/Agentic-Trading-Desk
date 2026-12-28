"""Where each held lesson applies, shown at the moment it is needed (lab owner, TESTLAB seat, 9 Dec 2026). The lessons table
(lessons/LESSONS.tsv, tools/lessons.py; its applies_to column, filled by curate_check.py file and pages.py apply) names for each
held lesson where it applies: all, a member, member:duty, builder:STEP or tester:STEP. The keeper's step text (testlab/k status)
and the inbox's TASK.md of a member's run call lessons_for() with the keys of that moment, and show the matching rules there.
Retired lessons (status retired) are left out. Until 9 Dec 2026 evening the places were in lessons/WHERE.tsv and the retired
ids in lessons/RETIRED.tsv; both are folded into the table.

  python3 tools/archie/where.py <key> [<key> ...]     print the block for those keys (e.g. tidy tidy:hourly_disk)
"""
import os
import sys

TEAM = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAX = 12          # a block longer than this is not read: the specific rules first, then the ones for every agent


def lib():
    """tools/crew/lessons.py, the table's reader and writer"""
    import importlib.util
    sp = importlib.util.spec_from_file_location("crew_lessons", os.path.join(TEAM, "tools", "crew", "lessons.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def lessons_for(keys, lessons_dir=None):
    """[(id, rule)] for the keys, specific keys first, then "all", in table order; retired lessons left out"""
    d = lessons_dir or os.path.join(TEAM, "lessons")
    keys = [k for k in keys if k]
    spec, every = [], []
    for r in lib().read_table(d):
        i = r.get("id")
        if r.get("status") == "retired" or not r.get("applies_to"):
            continue
        places = {p.strip() for p in (r.get("applies_to") or "").split(",")}
        if places & set(keys):
            spec.append((i, r.get("rule", "")))
        elif "all" in places:
            every.append((i, r.get("rule", "")))
    return (spec + every)[:MAX]


def block(keys, lessons_dir=None):
    """the text shown to the agent; "" when no lesson applies"""
    got = lessons_for(keys, lessons_dir)
    if not got:
        return ""
    return ("Lessons for this step (Archie, lessons/LESSONS.tsv; each held five tests; follow them):\n"
            + "\n".join(f"  {i}: {r}" for i, r in got) + "\n")


def member_keys(member, subjects=()):
    """the keys of a crew run: the member (builder2 -> builder), and member:duty for each duty named in the subjects"""
    base = member.rstrip("0123456789") if member.startswith(("builder", "tester")) else member
    out = [member, base]
    for s in subjects:
        for pre in ("duty: ", "duty again: "):
            if s.startswith(pre):
                out.append(f"{base}:{s[len(pre):].split(' ')[0]}")
    return list(dict.fromkeys(out))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.stdout.write(block(sys.argv[1:]) or "no lesson applies\n")
