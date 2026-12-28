#!/usr/bin/env python3
"""The program of match-the-broker. It puts your book and the statement of your broker side by side, and proves every reason to the cent.

  python3 broker.py match ours.csv theirs.csv                      what fits at once is done. The rest goes into open.csv, line by line
  python3 broker.py fits  reasons.csv open.csv events.csv ours.csv theirs.csv      is every reason true? What is left over when it is?
  python3 broker.py table reasons.csv open.csv events.csv ours.csv theirs.csv      writes to_do.csv and facts.csv

ours.csv and theirs.csv: nr, date, name, side, units, price, fee, money. side is buy or sell, money is what it did to your account: minus for a buy.
events.csv: date, name, what, value. what is "split" (value 4: four for one) or "new name" (value: the new one). It can be empty, except for its first line.
"""
import argparse
import csv
import datetime
import itertools
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation

COLS = "nr date name side units price fee money".split()
FINE = ["in parts", "another day", "new name", "split", "fee in the price", "taken back"]                     # both are right, they only write it another way
MISTAKE = ["booked twice", "typing mistake", "wrong side", "only the broker has it", "only we have it", "not explained"]
CENT = Decimal("0.01")
MOST = 14                                                                    # with more pieces than that on one day the program does not try every way to put them together


class Stop(Exception):
    pass


def number(text, what):
    try:
        x = Decimal(text.replace(",", "").strip())
        if x.is_finite():
            return x
    except InvalidOperation:
        pass
    raise Stop(f"{what} is {text!r}, not a number")


class Line:
    def __init__(self, r, book):
        self.book, self.nr, self.date, self.name, self.side = book, r["nr"].strip(), r["date"].strip(), r["name"].strip(), r["side"].strip().lower()
        self.units, self.price, self.fee, self.money = (number(r[k], f"line {self.nr}: {k}") for k in ("units", "price", "fee", "money"))
        if self.side not in ("buy", "sell"):
            raise Stop(f"line {self.nr}: side is {r['side']!r}. It can be: buy, sell")
        try:
            self.day = datetime.date.fromisoformat(self.date)
        except ValueError:
            raise Stop(f"line {self.nr}: date is {self.date!r}. A day looks like 2026-12-28") from None
        self.signed = self.units if self.side == "buy" else -self.units
        self.rounding = abs(self.units) * Decimal(1).scaleb(self.price.as_tuple().exponent) / 2 + CENT / 2          # so much can come from how the price is written

    @property
    def all(self):
        return self.date, self.name, self.side, self.units, self.price.normalize(), self.fee.normalize(), self.money.normalize()


def takes_back(x, y):
    """two lines that cancel each other. Some write -100 for it, others write 100 on the other side. The money comes back to the cent, and with a real sale it does not: that costs a fee again"""
    return x is not y and x.signed == -y.signed != 0 and x.money == -y.money and (x.price, x.name) == (y.price, y.name)


def table(path, need):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]
        have = rows[0] if rows else []
    miss = [c for c in need if rows and c not in have]
    if miss:
        raise Stop(f"{path} has no column {', '.join(miss)}. It has: {', '.join(have)}")
    return rows


def book(path, which):
    out = [Line(r, which) for r in table(path, COLS)]
    twice = [n for n, k in Counter(x.nr for x in out).items() if k > 1]
    if twice:
        raise Stop(f"{path}: the number {twice[0]} is there twice. Every line needs one of its own")
    return out


def write(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def match(ours, theirs):
    """(what is left of ours, what is left of theirs, how many fit exactly, those that fit in parts)"""
    waiting = defaultdict(list)
    for t in theirs:
        waiting[t.all].append(t)
    left, exact = [], 0
    for o in ours:
        if waiting[o.all]:
            waiting[o.all].pop(0)
            exact += 1
        else:
            left.append(o)
    rest, parts = [t for ts in waiting.values() for t in ts], []
    by = defaultdict(lambda: ([], []))
    for x in left + rest:
        by[x.date, x.name, x.side][x.book == "theirs"].append(x)
    for a, b in by.values():
        parts += together(a, b)
    done = {x.nr for a, b in parts for x in a + b}
    return [x for x in left if x.nr not in done], [x for x in rest if x.nr not in done], exact, parts


def together(a, b):
    """orders of one name, side and day, and the pieces they were done in: [(our lines, the broker's lines)]. Only what can be meant in one way"""
    out, few, many = [], *((a, b) if len(a) <= len(b) else (b, a))
    if not few or len(many) > MOST:
        return []
    for x in sorted(few, key=lambda x: -x.units):
        free = [y for y in many if not any(y in q for _, q in out)]
        fits = [q for n in range(2, len(free) + 1) for q in itertools.combinations(free, n) if sum(y.units for y in q) == x.units and abs(over([x], q)) <= slack([x], q)]
        if len(fits) == 1:
            out.append(([x], list(fits[0])))
    return out if few is a else [(q, p) for p, q in out]


def over(a, b):
    return sum((x.money for x in a), Decimal(0)) - sum((x.money for x in b), Decimal(0))


def slack(a, b):
    """so much difference can come from rounding alone"""
    return sum((x.rounding for x in (*a, *b)), Decimal(0))


def digits(x):
    """the digits of a number in order of size, without its zeros: 1500, 1050 and 150 have the same ones"""
    return "".join(sorted(f"{x:f}".replace(".", "").replace("0", "")))


# ---------------------------------------------------------------- one case: some of our lines, some of theirs, and why they differ
class Case:
    def __init__(self, r, lines, events, books):
        self.name, self.events, self.said, self.books = r["case"], events, r.get("say", ""), books
        self.reasons = [w.strip().lower() for w in r["reason"].split("+") if w.strip()]
        self.a, self.b = ([lines[n] for n in r[k].replace(",", " ").split() if n in lines] for k in ("ours", "theirs"))
        self.unknown = [n for k in ("ours", "theirs") for n in r[k].replace(",", " ").split() if n not in lines or lines[n].book != k]
        self.mistake = next((w for w in self.reasons if w in MISTAKE), "")

    def event(self, what, name, day, value=None):
        """an event of this name up to a few days after this day"""
        return next((e for e in self.events if e["what"] == what and e["name"] == name and e["date"] <= (day + datetime.timedelta(3)).isoformat() and (value is None or e["value"] == value)), None)

    def wrong(self):
        """what is wrong with this reason, in words. Nothing: it is proved"""
        w = self.reasons
        if self.unknown:
            return f"I do not know {', '.join(self.unknown)} among the open lines of that book"
        if not w or any(x not in FINE + MISTAKE for x in w):
            return f"reason is {' + '.join(w)!r}. It can be: {', '.join(FINE + MISTAKE)}. Several with a + in between"
        if len(set(w)) < len(w) or sum(x in MISTAKE for x in w) > 1:
            return "one mistake for each case, and every reason only once"
        if self.mistake == "not explained":
            return "" if len(w) == 1 and self.said else "say what you tried"
        one = (self.a + self.b)[0] if len(self.a + self.b) == 1 else None
        twin = one and next((x for x in self.books if x.book == one.book and x.nr != one.nr and x.all == one.all), None)
        if self.mistake == "booked twice":
            return ("" if len(w) == 1 else "booked twice is a reason alone") if twin else "booked twice: name the one line that is too much. In the same book there has to be another one that says exactly the same"
        if self.mistake in ("only the broker has it", "only we have it"):
            full, empty = (self.b, self.a) if "broker" in self.mistake else (self.a, self.b)
            if twin:
                return f"{one.nr} says exactly the same as {twin.nr}. Was it booked twice?"
            if any(takes_back(x, y) for x in full for y in full):
                return "one of these lines takes another one back"
            if len({(x.name, x.side) for x in full}) > 1:
                return "one case is about one name, and one side"
            return "" if len(w) == 1 and full and not empty else f"{self.mistake}: then there is a line in one book, none in the other, and no other reason"
        return self.prove()

    def prove(self):
        a, b, w, there = list(self.a), list(self.b), self.reasons, set()
        for x, y in [(x, y) for side in (a, b) for x in side for y in side if takes_back(x, y)]:
            for side in (a, b):
                if x in side and y in side:                                  # a line and the one that takes it back
                    side.remove(x)
                    side.remove(y)
                    there.add("taken back")
        if "taken back" in w and "taken back" not in there:
            return "taken back: I see no line that takes another one back, with the same units, the same price and the money back"
        if there and not a and not b:
            return "" if w == ["taken back"] else f"{' + '.join(x for x in w if x != 'taken back')}: after these two took each other away nothing is left to explain"
        if not a or not b:
            return "there has to be a line from each book, or it is: only the broker has it, only we have it"
        if len({x.name for x in a}) > 1 or len({x.name for x in b}) > 1:
            return "one case is about one name"
        old, new = a[0].name, b[0].name
        if old != new:
            day = max(x.day for x in a + b)
            if not (self.event("new name", old, day, new) or self.event("new name", new, day, old)):
                return f"{old} and {new}: events.csv knows no new name for one of them"
            there.add("new name")
        if len(a) != len(b) or len(a) > 1:
            there.add("in parts")
        if {x.date for x in a} != {x.date for x in b}:
            far = max(abs((x.day - y.day).days) for x in a for y in b)
            if far > 4:
                return f"{a[0].date} and {b[0].date} are {far} days apart. That is more than another evening"
            there.add("another day")
        ratio, ua, ub = Decimal(1), sum(x.signed for x in a), sum(x.signed for x in b)
        if "split" in w:
            e = next((e for n in {old, new} for e in [self.event("split", n, max(x.day for x in a + b))] if e), None)
            if not e:
                return f"events.csv knows no split of {old} around this day"
            ratio = number(e["value"], "the split")
            if ratio in (0, 1) or ua * ratio != ub and ub * ratio != ua:
                return f"a split of {e['value']} for one does not make {abs(ua)} into {abs(ub)}"
            ub, there = ua, there | {"split"}
        left, only = over(a, b), slack(a, b)
        if self.mistake == "wrong side":
            if ua != -ub:
                return f"wrong side: one says {ua}, the other {ub}. Turned around they are not the same either"
            worth = [abs(sum((x.money + x.fee for x in side), Decimal(0))) for side in (a, b)]
            if abs(worth[0] - worth[1]) > only:
                return f"wrong side: one is worth {worth[0]:.2f}, the other {worth[1]:.2f}. These are two different trades"
            there.add("wrong side")
        elif self.mistake == "typing mistake":
            units = ua != ub and ua * ub > 0 and digits(abs(ua)) == digits(abs(ub))
            price = ua == ub and len(a) == len(b) == 1 and a[0].price != b[0].price and digits(a[0].price) == digits(b[0].price)
            if not units and not price:
                return f"typing mistake: {abs(ua)} at {a[0].price} and {abs(ub)} at {b[0].price} do not have the same digits"
            there.add("typing mistake")
        elif ua != ub:
            return f"the units do not fit: {abs(ua)} in our book, {abs(ub)} at the broker"
        elif abs(left) > only:
            return f"after that there are still {left:+.2f} left over. A reason that leaves money over is not the reason"
        if len(a) == len(b) == 1 and ratio == 1 and not self.mistake and a[0].fee != b[0].fee:
            there.add("fee in the price")
        miss, more = [x for x in there if x not in w], [x for x in w if x not in there]
        if miss:
            return f"this also has another reason: {', '.join(sorted(miss))}"
        return f"{', '.join(more)}: I do not see that here" if more else ""

    @property
    def money(self):
        """how much our account differs from the broker's because of this: 0 when both are right"""
        return over(self.a, self.b) if self.mistake else Decimal(0)


def cases(reasons, open_, events, ours, theirs):
    lines = {}
    for r in table(open_, COLS + ["book"]):
        lines[r["nr"]] = Line(r, r["book"])
    known, books = table(events, ["date", "name", "what", "value"]), book(ours, "ours") + book(theirs, "theirs")
    return [Case(r, lines, known, books) for r in table(reasons, ["case", "ours", "theirs", "reason", "say"])], lines


def look(all_, lines):
    """everything that is wrong with the reasons"""
    bad, used = [], Counter(x.nr for c in all_ for x in c.a + c.b)
    bad += [f"{n} is in {k} cases. A line can only be explained once" for n, k in used.items() if k > 1]
    miss = [n for n in lines if n not in used]
    if miss:
        bad.append(f"{len(miss)} open lines are in no case: {', '.join(miss[:12])}{' ...' if len(miss) > 12 else ''}")
    for c in all_:
        w = c.wrong()
        if w:
            bad.append(f"case {c.name}: {w}")
    alone = [c for c in all_ if c.mistake in ("only the broker has it", "only we have it") and not c.wrong()]
    for c in alone:                                                          # whoever says "nobody else has it" has to look around first
        for d in alone:
            if c.a and d.b and c.a[0].name == d.b[0].name and sum(x.signed for x in c.a) == sum(x.signed for x in d.b) and abs((c.a[0].day - d.b[0].day).days) <= 4:
                bad.append(f"cases {c.name} and {d.name}: the same name, the same units, {c.a[0].date} and {d.b[0].date}. Look at them together")
    return bad


def main():
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("what", choices=["match", "fits", "table"])
    p.add_argument("files", nargs="+")
    a = p.parse_args()
    if a.what == "match":
        ours, theirs = book(a.files[0], "ours"), book(a.files[1], "theirs")
        both = {x.nr for x in ours} & {x.nr for x in theirs}
        if both:
            raise Stop(f"both books have a line {sorted(both)[0]}. Their numbers have to differ, like O17 and T17")
        left, rest, exact, parts = match(ours, theirs)
        write("open.csv", COLS + ["book"], [[x.nr, x.date, x.name, x.side, x.units, x.price, x.fee, x.money, x.book] for x in sorted(left + rest, key=lambda x: (x.name, x.date, x.book))])
        write("matched.csv", ["what", "how many"], [("our lines", len(ours)), ("lines of the broker", len(theirs)), ("fit exactly", exact), ("fit in parts", len(parts)), ("our lines still open", len(left)), ("lines of the broker still open", len(rest))])
        print(f"{len(ours)} of our lines and {len(theirs)} of the broker: {exact} fit exactly, {len(parts)} in parts, {len(left) + len(rest)} lines are open")
        return 0
    all_, lines = cases(*a.files)
    bad = look(all_, lines)
    if bad:
        print("\n".join(bad[:6] + ([f"and {len(bad) - 6} more like that"] if len(bad) > 6 else [])))
        return 1
    if a.what == "table":
        ours, theirs = book(a.files[3], "ours"), book(a.files[4], "theirs")
        wrong = [c for c in all_ if c.mistake]
        whole, named = over(ours, theirs), sum((c.money for c in wrong), Decimal(0))
        rounding, most = whole - named, sum((slack(x, y) for x, y in [*match(ours, theirs)[3], *((c.a, c.b) for c in all_ if not c.mistake)]), Decimal(0))
        if abs(rounding) > most:                                             # it cannot happen when every line is in one case. If it does, a file was changed in between
            print(f"the two books differ by {whole:.2f} in all, and the mistakes explain {named:.2f}. {rounding:.2f} are still missing")
            return 1
        write("to_do.csv", ["case", "what", "money", "our lines", "lines of the broker", "say"],
              [[c.name, c.mistake, f"{c.money:.2f}", " ".join(x.nr for x in c.a), " ".join(x.nr for x in c.b), c.said] for c in sorted(wrong, key=lambda c: -abs(c.money))])
        write("facts.csv", ["what", "value"], [("our lines", len(ours)), ("lines of the broker", len(theirs)), ("open lines", len(lines)), ("cases", len(all_)), ("only written another way", len(all_) - len(wrong)),
                                              ("mistakes", len(wrong)), ("the two books differ by", f"{whole:.2f}"), ("the mistakes explain", f"{named:.2f}"), ("left over from rounding", f"{rounding:.2f}"),
                                              ("money in these mistakes", f"{sum(abs(c.money) for c in wrong):.2f}")])
        print(f"{len(all_)} cases, {len(wrong)} of them mistakes. The two books differ by {whole:.2f}, the mistakes explain {named:.2f}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (Stop, OSError) as e:
        print(e)
        sys.exit(1)
