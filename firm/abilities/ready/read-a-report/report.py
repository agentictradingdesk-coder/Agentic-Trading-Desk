#!/usr/bin/env python3
"""The program of read-a-report.

  python3 report.py fits  wanted.csv numbers.csv report.txt      do the numbers hang together as must_be says? Does the report count in these units?
  python3 report.py same  wanted.csv numbers.csv second.csv      do two readers say the same? 47.6 million and 47,583 thousand are the same
                                                                 (what stands before the colon is told to them, the two numbers only to a person)
  python3 report.py table report.txt wanted.csv numbers.csv      writes report_numbers.csv, with the line of the report for each number
"""
import csv
import re
import sys


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        fh.seek(0)
        return [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh, delimiter=max(",;\t|", key=head.count))]


def number(text):
    t = text.replace("−", "-").strip()
    t = "-" + t[1:-1] if re.fullmatch(r"\(.*\)", t) else t
    t = re.sub(r"[^\d.eE+-]", "", t.replace(",", ""))
    try:
        return float(t)
    except ValueError:
        return None


SIZE = {"thousand": 1e3, "million": 1e6, "billion": 1e9}
SAYS = {1e3: r"thousands?\b|['’]000|\bteur\b|\bkeur\b|\bin 000", 1e6: r"millions?\b|\bmio\b|\bmn\b|\bmeur\b|(?:eur|€|\$|£|usd|gbp|chf) ?m\b", 1e9: r"billions?\b|\bbn\b"}


def unit(text):
    """(how big, of what): EUR million is (1000000, eur)"""
    words = text.lower().split()
    return next((SIZE[w] for w in words if w in SIZE), 1.0), " ".join(w for w in words if w not in SIZE)


def flat(text):
    return re.sub(r"\s+", " ", text.replace("“", '"').replace("”", '"').replace("’", "'").replace("–", "-").replace("\u00ad", "")).strip().lower()


def parts(rule):
    """costs + taxes - help: [(1, costs), (1, taxes), (-1, help)]"""
    found = [p.strip() for p in re.split(r"(?:^|\s)([+-])\s", rule if rule.startswith(("+ ", "- ")) else f"+ {rule}") if p.strip()]
    return [(1 if s == "+" else -1, i.lower()) for s, i in zip(found[0::2], found[1::2])]


def fits(wanted, numbers, report):
    got = {r["item"].lower(): r for r in rows(numbers)}
    with open(report, encoding="utf-8-sig") as fh:
        text = fh.read().lower()
    bad, value, step = 0, {}, {}                                             # each number in the unit that is wanted, and how fine it is written
    for w in rows(wanted):
        item, mine = w["item"].lower(), got.get(w["item"].lower(), {})
        x = number(mine.get("value", "")) if mine.get("value", "").lower() != "not found" else None
        if x is None:
            continue
        (big, what), (want, of) = unit(mine.get("unit", "")), unit(w.get("unit", ""))
        if what != of:
            print(f"{w['item']}: the unit is {mine.get('unit') or 'missing'}, and it should be {w['unit']}, or thousands, millions or billions of it")
            bad += 1
        elif big > 1 and not re.search(SAYS[big], text):
            print(f"{w['item']}: you say {mine['unit']}, and the report never counts in that. How does it count?")
            bad += 1
        value[item], step[item] = x * big / want, 10 ** -len(mine["value"].partition(".")[2]) * big / want
    for w in rows(wanted) if not bad else []:
        rule, me = w.get("must_be", ""), w["item"].lower()
        if not rule:
            continue
        signs, items = zip(*parts(rule))
        for i in items:
            if i not in got:
                sys.exit(f"must_be of {w['item']} speaks of {i!r}, and there is no such item")
        if me not in value or any(i not in value for i in items):
            continue                                                         # not found: nothing to add up
        total = sum(s * value[i] for s, i in zip(signs, items))
        if abs(total - value[me]) > 0.5000001 * sum(step[i] for i in [*items, me]):          # each number may be rounded
            added = " ".join(("+ " if s > 0 else "- ") + f"{value[i]:g}" for s, i in zip(signs, items)).lstrip("+ ")
            print(f"{w['item']}: {rule} is {added} = {total:g}, and you say {value[me]:g}. One of them is from another year, another line, or has the wrong sign")
            bad += 1
    sys.exit(1 if bad else 0)


def same(wanted, first, second):
    one, two, bad = {r["item"].lower(): r for r in rows(first)}, {r["item"].lower(): r for r in rows(second)}, 0
    for w in rows(wanted):
        a, b = one[w["item"].lower()], two[w["item"].lower()]
        x, y, (want, of) = number(a["value"]), number(b.get("value", "")), unit(w.get("unit", ""))
        if x is not None and y is not None:
            (p, _), (q, what) = unit(a.get("unit", "")), unit(b.get("unit", ""))
            near = max(10 ** -len(v["value"].partition(".")[2]) * big for v, big in ((a, p), (b, q))) / 2 * 1.000001 if p != q or a["value"].count(".") != b["value"].count(".") else 1e-9 * abs(x * p)
            fits_ = what == of and abs(x * p - y * q) <= near
        else:
            fits_ = x is y is None and flat(a["value"]) == flat(b["value"])
        if not fits_:
            print(f"{w['item']}: " + " or ".join(f"{r['value']} {r.get('unit', '')}".strip() for r in (a, b)) + "?")
            bad += 1
    sys.exit(1 if bad else 0)


def table(report, wanted, numbers):
    with open(report, encoding="utf-8-sig") as fh:
        lines = fh.read().splitlines()
    whole, starts, at = "", [], 0
    for line in lines:
        starts.append(at)
        whole += flat(line) + " "
        at = len(whole)
    got, value = {r["item"].lower(): r for r in rows(numbers)}, {}
    for r in rows(wanted):
        m = got[r["item"].lower()]
        x, (big, _), (want, _) = number(m["value"]) if m["value"].lower() != "not found" else None, unit(m.get("unit", "")), unit(r.get("unit", ""))
        if x is not None:
            value[r["item"].lower()] = (x * big, m["value"] if big == want else f"{x * big / want:.10g}", f"{m['value']} {m.get('unit', '')}".strip())
    for r in rows(wanted):                                                   # the report does not say it, but all the others of its sum are there
        rule = [(-1, r["item"].lower()), *parts(r["must_be"])] if r.get("must_be") else []
        miss = [(s, i) for s, i in rule if i not in value]
        if len(miss) == 1:
            s, i = miss[0]
            x, (want, _) = -s * sum(t * value[k][0] for t, k in rule if k != i), next(unit(q.get("unit", "")) for q in rows(wanted) if q["item"].lower() == i)
            value[i] = (x, f"{x / want:.10g}", f"worked out, because {r['item']} is {r['must_be']}")
    with open("report_numbers.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(("item", "value", "unit", "quote", "line", "as written"))
        for r in rows(wanted):
            m = got[r["item"].lower()]
            _, mine, wrote = value.get(r["item"].lower(), (0, m["value"], m["value"]))
            place = re.sub(" +", " ", whole).find(flat(m.get("quote", ""))) if m.get("quote") else -1
            w.writerow((r["item"], mine, r.get("unit", "") or m.get("unit", ""), m.get("quote", ""), max(k for k, s in enumerate(starts, 1) if s <= place) if place >= 0 else "", wrote))


if len(sys.argv) == 5 and sys.argv[1] == "fits":
    fits(*sys.argv[2:])
elif len(sys.argv) == 5 and sys.argv[1] == "same":
    same(*sys.argv[2:])
elif len(sys.argv) == 5 and sys.argv[1] == "table":
    table(*sys.argv[2:])
else:
    sys.exit(__doc__)
