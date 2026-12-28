#!/usr/bin/env python3
"""The program of sees-tomorrow. It gives a backtest another future. If its past changes, it has seen tomorrow.

  python3 tomorrow.py look   data.csv --start "python3 my_backtest.py DATA ORDERS"      writes facts.csv and changed.csv
  python3 tomorrow.py fits   where.csv facts.csv                                         does that line stand in that file?
  python3 tomorrow.py mended data.csv repaired.txt facts.csv where.csv --start ...       has the repaired one still seen it?
  python3 tomorrow.py beside data.csv repaired.txt facts.csv where.csv --start ...       the same, and writes before_after.csv

A backtest is any program, in any language, that reads a table of prices (DATA) and writes a table of orders (ORDERS). Nobody has to change it for this.
On a day with an order everything stays as it was until the opening, and what comes after that is made up, twice. Whoever decided honestly decides the same.
Nothing of yours is changed: the repaired program runs in a copy of its folder.
DATA:   date, name, open, high, low, close, and anything else        ORDERS: name, side, in, out, price_in, price_out   or: date, name, side, price
"""
import argparse
import bisect
import csv
import math
import os
import random
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FAR = (1, 2, 3, 5, 10, 20, 40, 80, 160, 320, 640)
SEES, SAME, CLEAN = "sees tomorrow", "decides with the price it gets", "nothing found"


class Stop(Exception):
    """something is in the way, said in words"""


def number(text):
    try:
        x = float(text)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def short(x):
    return f"{x:.6g}"


def whole(text):
    """~/ is your own folder, HERE the one of this ability"""
    return text.replace("HERE", HERE).replace("~/", os.path.expanduser("~") + os.sep)


# ---------------------------------------------------------------- the prices
class Table:
    def __init__(self, path, day, name=None):
        with open(path, encoding="utf-8-sig", newline="") as fh:
            rows = [r for r in csv.reader(fh) if r]
        self.path, self.head, self.rows = path, [c.strip() for c in rows[0]], rows[1:]
        if day not in self.head:
            raise Stop(f"{os.path.basename(path)} has no column {day}. It has: {', '.join(self.head)}")
        self.d, self.n = self.head.index(day), self.head.index(name) if name in self.head else None
        self.days = sorted({r[self.d] for r in self.rows})
        self.kind = {k: self.kind_of(k) for k in range(len(self.head)) if k not in (self.d, self.n)}

    def kind_of(self, k):
        """prices move together with the close. Other numbers get another size. The rest (words, splits, yes and no) changes places"""
        have = [x for x in (number(r[k]) for r in self.rows[:: max(1, len(self.rows) // 2000)] if r[k] != "") if x is not None]
        if not have or len(set(have)) < 12 or min(have) <= 0:
            return "place"
        if "close" in self.head:
            c = self.head.index("close")
            both = sorted(a / b for a, b in ((number(r[k]), number(r[c])) for r in self.rows[:: max(1, len(self.rows) // 500)]) if a and b)
            if both and both[len(both) // 20] > 0.5 and both[-len(both) // 20] < 2:
                return "price"
        return "size"

    def write(self, path, rows):
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(self.head)
            w.writerows(rows)

    def other_future(self, day, seed, opening="", only=None, jump=0.1):
        """all rows, and from this day on they say something else. opening = the column that is known when this day begins, it stays"""
        luck = random.Random(f"{seed} {day}")
        kept = [r for r in self.rows if r[self.d] < day]
        late = sorted((r for r in self.rows if r[self.d] >= day), key=lambda r: r[self.d])
        change = [k for k in self.kind if only is None or self.head[k] in only]
        first = self.head.index(opening) if opening in self.head else None
        places = {}
        for k in change:
            if self.kind[k] == "place":
                cells = [r[k] for r in late if not (k == first and r[self.d] == day)]
                luck.shuffle(cells)
                places[k] = iter(cells)
        way, out = {}, []
        for r in late:
            r, me = list(r), r[self.n] if self.n is not None else ""
            if me not in way:
                way[me] = (1 if (seed + len(way)) % 2 else -1) * jump
            today = r[self.d] == day
            p = number(r[first]) if today and first is not None else None
            for k in change:
                if today and k == first:
                    continue
                x = number(r[k])
                if self.kind[k] == "place":
                    r[k] = next(places[k])
                elif x is None:
                    continue
                elif self.kind[k] == "size":
                    r[k] = short(x * math.exp(luck.gauss(0, 0.8)))
                elif p:                                                      # the day itself, turned upside down around its opening: still a day that could have been
                    r[k] = short(p * p / x)
                else:
                    r[k] = short(x * math.exp(way[me]))
            if today and p and only is None and all(c in self.head for c in ("high", "low")):
                h, l = self.head.index("high"), self.head.index("low")
                a, b = number(r[h]), number(r[l])
                if a and b and a < b:
                    r[h], r[l] = r[l], r[h]
            way[me] += luck.gauss(0, jump / 3)
            out.append(r)
        return kept + out

    def other_price(self, day, price, by):
        """only one price of this day is another one: its opening, or its close"""
        c, out = self.head.index(price), []
        for r in self.rows:
            x = number(r[c]) if r[self.d] == day else None
            if x:
                r = list(r)
                r[c] = short(x * by)
                for col, keep in (("high", max), ("low", min)):
                    if col in self.head and number(r[self.head.index(col)]):
                        k = self.head.index(col)
                        r[k] = short(keep(number(r[k]), x * by))
            out.append(r)
        return out


# ---------------------------------------------------------------- the backtest
class Backtest:
    def __init__(self, start, data, more, minutes):
        self.start, self.data, self.more, self.minutes, self.runs = whole(start), data, more, minutes, 0
        for word in ("DATA", "ORDERS"):
            if word not in start:
                raise Stop(f"{word} is missing in: {start}. It goes like this: python3 my_backtest.py DATA ORDERS")

    def orders(self, rows=None, more=None):
        """runs it once: its orders as [(day, what, name, side, price, the rest)]"""
        self.runs += 1
        with tempfile.TemporaryDirectory(prefix="tomorrow_") as top:
            put = {"DATA": os.path.join(top, "data.csv"), "ORDERS": os.path.join(top, "orders.csv")}
            self.data.write(put["DATA"], self.data.rows if rows is None else rows)
            for k, t in enumerate(self.more, 1):
                put[f"MORE{k}"] = os.path.join(top, f"more{k}.csv")
                t.write(put[f"MORE{k}"], (more or {}).get(k, t.rows))
            command, where = self.start, None
            if command.startswith("cd ") and " && " in command:
                where, command = command[3:].split(" && ", 1)
                where = where.strip().strip("\"'")
            args = shlex.split(command)
            for word in sorted(put, key=len, reverse=True):
                args = [a.replace(word, put[word]) for a in args]
            args[0] = sys.executable if args[0] in ("python3", "python") else args[0]
            try:
                r = subprocess.run(args, cwd=where, stdin=subprocess.DEVNULL, capture_output=True, timeout=self.minutes * 60, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            except subprocess.TimeoutExpired:
                raise Stop(f"the backtest ran longer than {self.minutes} minutes") from None
            except OSError as e:
                raise Stop(f"the backtest could not be started: {e}") from None
            if r.returncode or not os.path.isfile(put["ORDERS"]):
                last = [w for w in (r.stdout + r.stderr).decode("utf-8", "replace").splitlines() if w.strip()][-2:]
                raise Stop("the backtest failed: " + " / ".join(last or ["it wrote no orders"]))
            with open(put["ORDERS"], encoding="utf-8-sig", newline="") as fh:
                return events([{k.strip(): (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(fh)])


def events(rows):
    """each row of the orders is one decision, or two: in and out"""
    out = []
    for r in rows:
        name, side = r.get("name", ""), r.get("side", "")
        if "in" in r and "out" in r:
            for what in ("in", "out"):
                if r[what]:
                    out.append((r[what], what, name, side, same(r.get(f"price_{what}", "")), ""))
        elif "date" in r:
            out.append((r["date"], "order", name, side, same(r.get("price", "")), " ".join(same(v) for k, v in r.items() if k not in ("date", "name", "side", "price", "nr"))))
        else:
            raise Stop(f"the orders need the columns in and out, or date. They have: {', '.join(r)}")
    return sorted(out)


def same(text):
    x = number(text)
    return text if x is None else short(x)


def brought(rows):
    """what a trade brought on average, in percent, if the orders say it"""
    ins, all_ = defaultdict(list), []
    for day, what, name, side, price, _ in rows:
        if what == "in":
            ins[name, side].append(number(price))
    for day, what, name, side, price, _ in rows:
        if what == "out" and ins[name, side]:
            a, b = ins[name, side].pop(0), number(price)
            if a and b:
                all_.append((b / a - 1) * (-100 if side in ("short", "sell") else 100))
    return all_


# ---------------------------------------------------------------- the look
class Look:
    def __init__(self, a, start):
        self.data = Table(a.data, a.day, a.name)
        self.more = []
        for part in [p.strip() for p in a.more.split(",") if p.strip() and p.strip() != "none"]:
            path, _, day = part.rpartition(":")
            self.more.append(Table(whole(path), day, a.name))
        self.test, self.opening, self.a = Backtest(start, self.data, self.more, a.minutes), a.opening, a
        self.at = {(r[self.data.d], r[self.data.n] if self.data.n is not None else ""): r for r in self.data.rows}
        self.first = self.test.orders()
        if not self.first:
            raise Stop("the backtest made no orders. There is nothing to look at")
        if self.test.orders() != self.first:
            raise Stop("it says something else each time it runs, with the same prices. Give its dice a fixed beginning (a seed), and come again")
        self.failed = 0
        if self.run(self.data.other_future(self.data.days[0], 1, jump=0.5), {n: t.other_future(t.days[0], 1, jump=0.5) for n, t in enumerate(self.more, 1)}) == self.first:
            raise Stop("we gave it completely different prices, and it made the same orders. So it does not read DATA. Look at how it is started")

    def run(self, rows, more=None):
        """one run with other prices. It may stumble over them: that is counted, and a few times are all right"""
        try:
            return self.test.orders(rows, more)
        except Stop as e:
            self.failed += 1
            if self.failed > max(3, self.test.runs // 4):
                raise Stop(f"with other prices it does not run: {e}") from None
            return None

    def price_is(self, e, col):
        r, p = self.at.get((e[0], e[2])), number(e[4])
        x = number(r[self.data.head.index(col)]) if r and p and col in self.data.head else None
        return bool(x) and abs(p / x - 1) * 100 <= self.a.slip + 1e-4

    def try_(self, day, kind, seed, only=None, later=0, jump=0.1):
        """one other future. Gives back what changed in the past: [(gone or new, the order)]"""
        k = bisect.bisect_left(self.data.days, day)
        if kind == "opening" and not later:
            begin, keep = day, self.opening
        else:
            if k + 1 + later >= len(self.data.days):
                return []
            begin, keep = self.data.days[k + 1 + later], ""
        rows = self.data.other_future(begin, seed, keep, only, jump)
        names = {t: {c for c in t.head} for t in self.more}
        more = {n: t.other_future(begin, seed, "", only and only & names[t], jump) for n, t in enumerate(self.more, 1) if only is None or only & names[t]}
        now = self.run(rows, more)
        if now is None:
            return []
        counts = (lambda e: e[0] < day or e[0] == day and self.price_is(e, self.opening)) if kind == "opening" else (lambda e: e[0] <= day)
        a, b = Counter(e for e in self.first if counts(e)), Counter(e for e in now if counts(e))
        return [("gone", e) for e in (a - b)] + [("new", e) for e in (b - a)]

    def go(self):
        days = sorted({e[0] for e in self.first})
        most = self.a.looks
        days = days if len(days) <= most else [days[round(k * (len(days) - 1) / (most - 1))] for k in range(most)]
        opens = {e[0] for e in self.first if self.price_is(e, self.opening)}
        with ThreadPoolExecutor(self.a.at_once) as pool:
            jobs = [(d, "opening" if d in opens else "evening", seed) for d in days for seed in (1, 2)]
            found = {j: got for j, got in zip(jobs, pool.map(lambda j: self.try_(*j), jobs)) if got}
            facts = {"orders": len(self.first), "days we looked at": len(days), "other futures for each day": 2,
                     "days on which its past changed": len({j[0] for j in found}), "orders it would not have made": len({e for got in found.values() for how, e in got if how == "gone" and e[1] != "out"}),
                     "orders at an opening": sum(self.price_is(e, self.opening) for e in self.first), "orders at a close": sum(self.price_is(e, "close") for e in self.first),
                     "orders without a price": sum(not e[4] for e in self.first)}
            columns, far, same_moment = [], "", 0
            if found:
                best = sorted(found, key=lambda j: -len(found[j]))[:4]
                cols = [c for t in [self.data, *self.more] for k, c in enumerate(t.head) if k in t.kind and c != self.opening]
                one = [(j, c) for c in dict.fromkeys(cols) for j in best]
                hit = Counter(c for (j, c), got in zip(one, pool.map(lambda x: self.try_(*x[0], only={x[1]}, jump=0.3), one)) if got)
                columns = [c for c, _ in hit.most_common()]
                far = self.how_far(best, pool)
            else:
                same_moment = self.same_moment(days, pool)
        verdict = SEES if found else SAME if same_moment else CLEAN
        facts.update({"verdict": verdict, "it looks ahead in": " and ".join(columns) if columns else "" if not found else "no column alone, only together",
                      "how far ahead": far, "days on which it decides with the very price it gets": same_moment})
        last = {}
        for r in self.data.rows:
            if self.data.n is not None:
                last[r[self.data.n]] = max(last.get(r[self.data.n], ""), r[self.data.d])
        all_ = brought(self.first)
        facts.update({"names": len(last), "names that end before the last day": sum(d < self.data.days[-1] for d in last.values()),
                      "percent a trade on average": f"{sum(all_) / len(all_):.2f}" if all_ else "", "times we ran it": self.test.runs})
        changed = sorted({(e[0], e[1], e[2], e[3], e[4], how, "after the opening" if j[1] == "opening" else "after the day", j[0]) for j, got in found.items() for how, e in got})
        return facts, changed

    def how_far(self, best, pool):
        """the furthest day whose price still changes an order of the past"""
        left = len(self.data.days)
        jobs = [(j, f) for j in best for f in FAR if f < left - bisect.bisect_left(self.data.days, j[0]) - 1]
        seen = [f for (j, f), got in zip(jobs, pool.map(lambda x: self.try_(x[0][0], "evening", x[0][2], later=x[1], jump=0.6), jobs)) if got]
        if not seen:
            same_day = [j for j in best if j[1] == "opening"]
            after = any(pool.map(lambda j: self.try_(j[0], "evening", j[2], jump=0.6), best))
            return "1 day" if after else "the same day, after its opening" if same_day else "1 day"
        low = max(seen)
        room = max(left - bisect.bisect_left(self.data.days, j[0]) - 1 for j in best)
        if low >= 160 or low * 2 > room:
            return "to the end of the prices"
        high = next((f for f in FAR if f > low), low * 2)
        while high - low > 1:
            mid = (low + high) // 2
            low, high = (mid, high) if any(pool.map(lambda j: self.try_(j[0], "evening", j[2], later=mid, jump=0.6), best)) else (low, mid)
        return f"at least {low + 1} days"

    def same_moment(self, days, pool):
        """it buys at the close of a day, or at the opening. Would it still buy if exactly this price were another one? Then it knew it too early"""
        def look(job):
            d, price = job
            mine = Counter(e[:4] for e in self.first if e[0] == d and e[1] != "out" and self.price_is(e, price))
            for by in (0.94, 1.06) if mine else ():
                now = self.run(self.data.other_price(d, price, by))
                if now is not None and mine - Counter(e[:4] for e in now if e[0] == d):
                    return d
            return ""
        return len({d for d in pool.map(look, [(d, p) for d in days for p in ("close", self.opening) if p in self.data.head]) if d})


def write(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def read_facts(path):
    with open(path, encoding="utf-8") as fh:
        return {r["what"]: r["value"] for r in csv.DictReader(fh)}


def look(a):
    facts, changed = Look(a, a.start).go()
    write("facts.csv", ["what", "value"], facts.items())
    write("changed.csv", ["day", "what", "name", "side", "price", "with another future it is", "what we changed", "looked at"], changed)
    print(f"{facts['verdict']}: with another future its past changed on {facts['days on which its past changed']} of {facts['days we looked at']} days")


def fits(a):
    facts, bad = read_facts(a.b), []
    with open(a.data, encoding="utf-8-sig", newline="") as fh:
        rows = [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]
    if not rows or any(r.get("file") == "nothing" for r in rows):
        return [] if facts["verdict"] == CLEAN else [f"facts.csv says: {facts['verdict']}. So there is a line that does it. Look for it"]
    if facts["verdict"] == CLEAN:
        return ["facts.csv says that nothing was found. Then there is nothing to accuse: write one row with file = nothing"]
    for n, r in enumerate(rows, 1):
        path = whole(r["file"])
        if not os.path.isfile(path):
            bad.append(f"row {n}: there is no file {r['file']}")
            continue
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = [" ".join(w.split()) for w in fh.read().splitlines()]
        at = int(r["line"]) if r["line"].isdigit() else 0
        code = " ".join(r["code"].split())
        if not 1 <= at <= len(lines) or not code or code not in lines[at - 1]:
            where = [k for k, w in enumerate(lines, 1) if code and code in w]
            bad.append(f"row {n}: line {r['line']} says {lines[at - 1][:80]!r}, not {code[:80]!r}" if 1 <= at <= len(lines) else f"row {n}: there is no line {r['line']}")
            bad[-1] += f". It stands in line {where[0]}" if where else ""
        elif len(code) < 8:
            bad.append(f"row {n}: {code!r} is too short to find anything. Take the whole line")
    return bad


def copy_with(file, text, start):
    """a copy of the folder of a program, in which one file is the repaired one: (the folder to throw away, the new start)"""
    file, words = os.path.abspath(file), shlex.split(start)
    where = [words[1]] if words[0] == "cd" else []
    main = [os.path.join(*where, w) for w in words[1:] if os.path.isfile(os.path.join(*where, w))]
    root = os.path.commonpath([os.path.dirname(file), *map(os.path.abspath, where), *(os.path.dirname(os.path.abspath(m)) for m in main[:1])])
    if root == os.path.dirname(root) or root not in start:
        raise Stop(f"{file} does not lie in the folder of the backtest. Name both with their whole path")
    top = tempfile.mkdtemp(prefix="repaired_")
    here, there = root, top
    for part in os.path.relpath(file, root).split(os.sep):
        for name in os.listdir(here):                                        # programs are copied, everything big is only linked
            a, b = os.path.join(here, name), os.path.join(there, name)
            if name in (part, "__pycache__"):
                continue
            if os.path.isfile(a) and os.path.getsize(a) < 5_000_000:
                shutil.copyfile(a, b)
            else:
                os.symlink(a, b)
        here, there = os.path.join(here, part), os.path.join(there, part)
        if os.path.isdir(here):
            os.mkdir(there)
    with open(there, "w", encoding="utf-8") as fh:
        fh.write(text)
    return top, start.replace(root, top)


def mended(a):
    """the same look at the repaired one: (what is wrong, the facts before, the facts after)"""
    before, nothing = read_facts(a.c), "nothing to repair"
    with open(a.b, encoding="utf-8") as fh:
        text = fh.read()
    if before["verdict"] == CLEAN:
        return [] if text.strip() == nothing else [f"nothing was found, so nothing is to be repaired. Write: {nothing}"], before, before
    if text.strip() == nothing:
        return [f"facts.csv says: {before['verdict']}. That has to be repaired"], before, before
    with open(a.d, encoding="utf-8-sig", newline="") as fh:
        file = whole(next(csv.DictReader(fh))["file"].strip())
    with open(file, encoding="utf-8", errors="replace") as fh:
        if fh.read().strip() == text.strip():
            return ["this is still the same program. Nothing was repaired"], before, before
    top, start = copy_with(file, text, whole(a.start))
    try:
        after, _ = Look(a, start).go()
    finally:
        shutil.rmtree(top, ignore_errors=True)
    days = f"{after['days on which its past changed']} of {after['days we looked at']} days"
    bad = [f"it still sees tomorrow: with another future its past changes on {days}, in {after['it looks ahead in']}, {after['how far ahead']}"] if after["verdict"] == SEES else []
    bad += [f"it still decides with the very price it gets, on {after['days on which it decides with the very price it gets']} days"] if after["verdict"] == SAME else []
    if after["orders"] * 10 < int(before["orders"]):
        bad.append(f"it made {before['orders']} orders before, and now {after['orders']}. Whoever does nothing sees nothing, but that is no repair")
    return bad, before, after


def main():
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("what", choices=["look", "fits", "mended", "beside"])
    p.add_argument("data")
    p.add_argument("b", nargs="?", default="")
    p.add_argument("c", nargs="?", default="")
    p.add_argument("d", nargs="?", default="")
    p.add_argument("--start", default="")
    p.add_argument("--more", default="none")
    p.add_argument("--day", default="date")
    p.add_argument("--name", default="name")
    p.add_argument("--opening", default="open")
    p.add_argument("--slip", type=float, default=0)
    p.add_argument("--looks", type=int, default=24)
    p.add_argument("--at-once", type=int, default=4)
    p.add_argument("--minutes", type=float, default=5)
    a = p.parse_args()
    bad = []
    if a.what == "look":
        look(a)
    elif a.what == "fits":
        bad = fits(a)
    else:
        bad, before, after = mended(a)
        if a.what == "beside" and not bad:
            write("before_after.csv", ["what", "before", "after"], [(k, before[k], after.get(k, "")) for k in before])
    for w in bad:
        print(w)
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        print(e)
        sys.exit(1)
