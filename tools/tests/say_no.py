#!/usr/bin/env python3
"""Five things must never happen in this lab, and five programs say no. Here each of them is shown a good case and a bad one.

usage: python3 tools/tests/say_no.py                 all five; about ten seconds
       python3 tools/tests/say_no.py <which> ...     only these: source, future, order, page, change
why: book chapter 26. A sentence alone stops nobody, so each of the five gets a program that can say no. And a program that says no to everything is
worth as little as one that says yes to everything: so the good case has to pass. Everything happens in folders of their own that are removed
afterwards, with made-up prices, and no AI runs. exit 1 when one of the five lets the bad case through, or holds the good one back.
"""
import concurrent.futures
import os
import re
import shutil
import subprocess
import sys
import tempfile

LAB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
CARD = '''version = 1
table = "hours"
what = "the gap between the best price to buy and the best price to sell, as a share of the price"
over = "this one moment"
unit = "percent"
range = "0 to 5"
known = "at once"
empty_means = "the exchange did not answer, or nobody asked"
never_read_as = ["the cost of a trade: a large order pays more than the gap"]
[example]
formula = "(ask - bid) / bid * 100"
with = {ask = 101, bid = 100}
gives = 1.0
'''
FORECAST = '''import csv, sys
sys.path.insert(0, "tools")
import measures
with open("work/say_no/out.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["subject", "when", "forecast"])
    for c in measures.forecast_cases(["data/tables"], "market", {"drop_pct": 2}):
        w.writerow([c["subject"], c["when"], %s])
'''


def put(root, name, text):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return path


def look(root, *command):
    """(did it say yes?, what it said)"""
    r = subprocess.run([sys.executable, *command], cwd=root, capture_output=True, text=True, timeout=300, check=False)
    return r.returncode == 0, r.stdout + r.stderr


def market(d):
    """A small lab with a made-up market in it and one finished study."""
    ok, said = look(LAB, "tools/try_market.py", os.path.join(d, "lab"))
    if not ok:
        raise SystemExit("the made-up market could not be made: " + said[-300:])
    return os.path.join(d, "lab")


def source(d):
    """A number lies on the table, and nobody knows where it comes from"""
    lab = os.path.join(d, "lab")
    os.makedirs(os.path.join(lab, "tools"))
    for name in ("tools/number_card.py", "tools/team.py", "tools/lines.py", "team.toml"):
        shutil.copy(os.path.join(LAB, name), os.path.join(lab, name))
    put(lab, "data/tables/hours_2026-01.csv", "hour,coin,spread_pct\n" + "".join(f"2026-01-{i:02d}T00:00:00,BTC,0.0{i % 7}\n" for i in range(1, 32)))
    bad = look(lab, "tools/number_card.py", "check")
    put(lab, "docs/numbers/spread_pct.toml", CARD)
    return look(lab, "tools/number_card.py", "check"), bad, "spread_pct"


def future(d):
    """An answer has seen the day that it is about"""
    lab = market(d)
    put(lab, "work/say_no/good.py", FORECAST % '0.6 if c["facts"]["after_news"] == "yes" else 0.5')
    put(lab, "work/say_no/bad.py", FORECAST % 'c["outcome"]')
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        good, bad = pool.map(lambda x: look(lab, "tools/check_leaks.py", "--out-file", "work/say_no/out.csv", "--", "python3", f"work/say_no/{x}.py"), ("good", "bad"))
    return good, bad, "used the future"


def order(d):
    """An order goes out, and nothing says when it ends"""
    ops = os.path.join(d, "ops")
    shutil.copytree(os.path.join(LAB, "ops"), ops)
    sys.path.insert(0, os.path.join(LAB, "tools"))
    import limits
    conf, why = limits.load(ops)
    if conf is None:
        raise SystemExit(f"the page of limits cannot be read: {why}")
    now = limits.state(ops, conf, "2026-05-20T12:00:00")
    one = {"strategy": "say-no", "coin": conf["coins"][0], "when": "2026-05-20T12:00:00", "side": "buy", "price": 100.0, "last_price": 100.0,
           "stop_sigmas": conf["stop_sigmas"], "sigma": 0.5, "worst_known_pct": 2.0, "size_usd": 1.0}
    good, bad = (limits.check(x, conf, now, ops) for x in (one, {**one, "stop_sigmas": None}))
    return (not good, "; ".join(good)), (not bad, "; ".join(bad)), "stop"


def page(d):
    """A number stands on your page that is not in the books"""
    lab = market(d)
    good = look(lab, "tools/check_report.py", "work/world-question")
    path = os.path.join(lab, "work", "world-question", "REPORT.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    start = text.index("## Answer")
    first = re.search(r"\d+\.\d+(?= pct)", text[start:])
    wrong = f"{float(first.group()) + 1:.4f}"
    put(lab, "work/world-question/REPORT.md", text[:start + first.start()] + wrong + text[start + first.end():])
    return good, look(lab, "tools/check_report.py", "work/world-question"), wrong


def change(d):
    """Something is changed, and there is no way back"""
    ops = os.path.join(d, "ops")
    shutil.copytree(os.path.join(LAB, "ops"), ops)
    ok, said = look(LAB, "tools/night_world.py", "make", ops, "--day", "2026-05-20", "--until", "2026-05-20T23:00")
    if not ok:
        raise SystemExit("the made-up night could not be made: " + said[-300:])
    edit = put(d, "change.toml", 'id = "N1"\nwhat = "a later limit"\nkind = "normal"\nwhy = "to try it"\n[[edit]]\nfile = "running/settings.toml"\n'
                                 'replace = "fresh_minutes = 90"\nwith = "fresh_minutes = 60"\n')
    rest = ["--ops", ops, "--ledger", os.path.join(d, "CHANGES.md"), "--lab", LAB, "--now", "2026-05-20T23:00:00Z"]
    look(LAB, "tools/change.py", "plan", edit, *rest)
    bad = look(LAB, "tools/change.py", "apply", "N1", *rest)
    look(LAB, "tools/change.py", "rehearse", "N1", *rest)
    return look(LAB, "tools/change.py", "apply", "N1", *rest), bad, "rehears"


FIVE = {"source": (source, "tools/number_card.py"), "future": (future, "tools/check_leaks.py"), "order": (order, "tools/limits.py"),
        "page": (page, "tools/check_report.py"), "change": (change, "tools/change.py")}


def show(name):
    """One of the five: (did it do both right?, the lines about it)"""
    try_it, program = FIVE[name]
    d = tempfile.mkdtemp(prefix="say_no_")
    try:
        (good, good_said), (bad, bad_said), word = try_it(d)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    line = next((x.strip() for x in bad_said.splitlines() if word in x), "")
    if good and not bad and line:
        return True, f"all right  {try_it.__doc__}\n           {program} says no: {line[:170]}"
    why = "it let the bad case through" if bad else "it held the good case back: " + good_said.strip()[-300:] if not good else "it said no, and not why: " + bad_said.strip()[-300:]
    return False, f"WRONG      {try_it.__doc__}\n           {program}: {why}"


def main(which):
    if [x for x in which if x not in FIVE]:
        print(__doc__.split("why:")[0].strip())
        return 2
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        done = list(pool.map(show, which or FIVE))
    print("\n".join(text for _, text in done))
    print(f"\n{sum(ok for ok, _ in done)} of {len(done)} let the good case pass and say no to the bad one")
    return 0 if all(ok for ok, _ in done) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
