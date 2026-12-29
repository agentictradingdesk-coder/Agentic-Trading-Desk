"""Two lists of the same trades: yours and the one of your broker. What is only written another way, and what is a real mistake? Every reason is proved with the money, to the cent."""
import itertools
import re
from collections import Counter, defaultdict
from datetime import date, timedelta

from .what import pair_of

FINE = ("in several parts", "a day later", "fee hidden in the price", "the share was split", "the share has a new name", "written, and taken back")
SPLITS = (2, 3, 4, 5, 6, 8, 10, 20, 50)


class Row:
    __slots__ = ("book", "nr", "day", "name", "sign", "units", "price", "fee", "money", "gross", "slack", "was")

    def __init__(self, book, nr, f):
        self.book, self.nr, self.day, self.name, self.was = book, nr, f.t.date(), pair_of(f.name)[0], f.name
        self.sign, self.units, self.price, self.fee = f.sign, f.qty, f.price, f.fee
        self.gross = f.qty * f.price * f.mult
        self.money = -f.sign * (f.money if f.money else self.gross + f.sign * f.fee)
        text = f"{f.price:.10f}".rstrip("0")
        self.slack = f.qty * f.mult * 0.5 * 10 ** -len(text.split(".")[1]) + 0.011      # so much can come from how a price is rounded

    @property
    def key(self):
        return self.day, self.name, self.sign, round(self.units, 8)


def same_trades(a, b):
    """are these two lists about the same trades? The share of the shorter one that stands in the other, line by line or day by day"""
    key = lambda f: (f.t.date(), pair_of(f.name)[0], f.sign)
    a, b = [f for f in a if not f.what], [f for f in b if not f.what]
    x, y = Counter((*key(f), round(f.qty, 6)) for f in a), Counter((*key(f), round(f.qty, 6)) for f in b)
    lines = sum((x & y).values()) / max(1, min(len(a), len(b)))
    s, t = Counter(), Counter()
    for v, c in ((a, s), (b, t)):
        for f in v:
            c[key(f)] += f.qty
    days = sum(k in t and near(q, t[k]) for k, q in s.items()) / max(1, min(len(s), len(t)))
    return max(lines, days) if min(len(a), len(b)) >= 5 else 0.0


def total(v):
    return sum(x.money for x in v)


def fit(a, b):
    """is it the same money, but for the rounding?"""
    return abs(total(a) - total(b)) <= sum(x.slack for x in (*a, *b))


def signed(v):
    return sum(x.sign * x.units for x in v)


def near(x, y, eps=1e-6):
    return abs(x - y) <= eps * max(abs(x), abs(y), 1e-9)


def compare(ours, theirs):
    """(how many fit exactly, [case]). A case: what, ours, theirs, money: how much the two accounts differ by it"""
    a, b = [Row(0, k, f) for k, f in enumerate(ours, 1) if not f.what], [Row(1, k, f) for k, f in enumerate(theirs, 1) if not f.what]
    lo, hi = max(min(x.day for x in v) for v in (a, b)), min(max(x.day for x in v) for v in (a, b))
    lo, hi = (lo if any((lo - min(x.day for x in v)).days > 4 for v in (a, b)) else date.min), (hi if any((max(x.day for x in v) - hi).days > 4 for v in (a, b)) else date.max)
    near_by = timedelta(days=4)                                              # one list begins or ends earlier: only the days that both know are compared
    outside = [sum(not (x.day > lo - near_by if lo > date.min else True) or not (x.day < hi + near_by if hi < date.max else True) for x in v) for v in (a, b)]
    a, b = ([x for x in v if (lo == date.min or x.day >= lo - near_by) and (hi == date.max or x.day <= hi + near_by)] for v in (a, b))
    fees, at = [sum(x.fee for x in v) for v in (a, b)], {}
    for y in b:
        at.setdefault((y.key, round(y.price, 6)), []).append(y.fee)
    twice = [(x.fee, at[x.key, round(x.price, 6)][0]) for x in a if (x.key, round(x.price, 6)) in at]
    part = [f / max(1e-9, sum(x.gross for x in v)) for f, v in zip(fees, (a, b))]
    alone = not all(fees) or sum(abs(p - q) > 0.011 for p, q in twice) > 0.3 * len(twice) or min(part) < 0.8 * max(part)
    if alone:                                                                # one of them says nothing about fees, or counts them another way: then both are compared without
        for x in a + b:
            x.money = -x.sign * x.gross
    exact, out, done = 0, [], set()
    twins = Counter((x.book, x.key, round(x.price, 8), round(x.money, 2)) for x in a + b)

    def close(what, x, y, money=0.0):
        out.append({"what": what, "ours": x, "theirs": y, "money": money})
        done.update(id(z) for z in (*x, *y))
    wait = defaultdict(list)
    for y in b:
        wait[y.key].append(y)
    for x in a:                                                              # the same in both
        hit = next((y for y in wait[x.key] if abs(x.money - y.money) < 0.011 and near(x.price, y.price)), None)
        if hit:
            wait[x.key].remove(hit)
            done.update((id(x), id(hit)))
            exact += 1

    def free(v):
        return [x for x in v if id(x) not in done]
    for book in (a, b):                                                      # a line and the one that takes it back. The money comes back to the cent: a real sale costs a fee again
        by = defaultdict(list)
        for x in free(book):
            by[x.name, round(x.units, 8), round(x.price, 8)].append(x)
        for v in by.values():
            for x, y in itertools.combinations(v, 2):
                if id(x) not in done and id(y) not in done and x.sign == -y.sign and abs(x.money + y.money) < 0.011:
                    close("written, and taken back", [x, y] if x.book == 0 else [], [x, y] if x.book else [])
    names = new_names(free(a), free(b), {x.name for x in a}, {x.name for x in b})
    for x in free(b):
        x.name = names.get(x.name, x.name)

    def label(x, y, what):
        """a new name can come on top of something else"""
        return ["the share has a new name"] * (len({z.was for z in x} | {z.was for z in y}) > 1 and x[0].was not in {z.was for z in y}) + what
    for days in (0, 4):                                                      # the same units and the same money, on the same day or a few days apart
        groups = defaultdict(lambda: ([], []))
        for x in free(a) + free(b):
            groups[(x.name, x.sign) + ((x.day,) if not days else ())][x.book].append(x)
        for x, y in groups.values():
            for p, q in pieces(x, y, days):
                what = label(p, q, ["in several parts"] * (len(p) != len(q) or len(p) > 1) + ["a day later"] * ({z.day for z in p} != {z.day for z in q}))
                if len(p) == len(q) == 1 and not what:
                    what = ["fee hidden in the price"]
                close(" + ".join(what), p, q)
    for x in free(a):                                                        # one share became several
        for y in free(b):
            if x.name == y.name and x.sign == y.sign and abs((x.day - y.day).days) <= 4 and abs(x.money - y.money) <= x.slack + y.slack and any(near(x.units * k, y.units) or near(y.units * k, x.units) for k in SPLITS):
                close(" + ".join(label([x], [y], ["the share was split"])), [x], [y])
                break
    for x in free(a):                                                        # what is left does not have the same money: mistakes
        digits = lambda z: "".join(sorted(re.sub(r"[.0]", "", f"{z:.8f}")))
        tests = (("typing mistake", 1, lambda y: near(x.units, y.units) and digits(x.price) == digits(y.price) or near(x.price, y.price, 0.002) and digits(x.units) == digits(y.units)),
                 ("another price", 1, lambda y: near(x.units, y.units) and near(x.price, y.price, 0.03)),
                 ("another number of units", 1, lambda y: near(x.price, y.price, 0.002) and x.day == y.day),
                 ("wrong side", -1, lambda y: near(x.units, y.units) and near(x.price, y.price, 0.002)))
        around = sorted((y for y in free(b) if x.name == y.name and abs((x.day - y.day).days) <= 1), key=lambda y: abs((x.day - y.day).days))
        for what, turn, test in tests:
            hit = next((y for y in around if y.sign == turn * x.sign and test(y)), None)
            if hit:
                close(what, [x], [hit], x.money - hit.money)
                break
    for x in free(a) + free(b):
        twin = twins[x.book, x.key, round(x.price, 8), round(x.money, 2)] > 1
        p, q = ([x], []) if x.book == 0 else ([], [x])
        if not lo < x.day < hi:                                              # on the day where one list ends, the other may know more
            outside[x.book] += 1
            (a if x.book == 0 else b).remove(x)
            continue
        close("booked twice" if twin else "only in one list", p, q, total(p) - total(q))
    return {"exact": exact, "cases": out, "whole": total(a) - total(b), "ours": len(a), "theirs": len(b), "fees": fees if alone else None, "outside": outside, "days": (lo, hi)}


def pieces(x, y, days):
    """[(some of x, some of y)] with the same units and the same money"""
    out, used = [], set()
    for p in x:                                                              # one against one first
        hit = [q for q in y if id(q) not in used and near(p.units, q.units) and fit([p], [q]) and (not days or 0 < abs((p.day - q.day).days) <= days)]
        if hit:
            q = min(hit, key=lambda q: abs((p.day - q.day).days))
            used.update((id(p), id(q)))
            out.append(([p], [q]))
    x, y = [p for p in x if id(p) not in used], [q for q in y if id(q) not in used]
    if x and y and near(signed(x), signed(y)) and fit(x, y) and (max(z.day for z in x + y) - min(z.day for z in x + y)).days <= days:
        return out + [(x, y)]
    for one, many, turn in ((x, y, False), (y, x, True)):
        for p in sorted(one, key=lambda p: -p.units):
            if id(p) in used:
                continue
            left = [q for q in many if id(q) not in used and q.units < p.units and abs((p.day - q.day).days) <= days][:13]
            hit = [list(c) for n in range(2, len(left) + 1) for c in itertools.combinations(left, n) if near(sum(q.units for q in c), p.units) and fit([p], list(c))]
            if hit and (len(hit) == 1 or len({tuple(sorted((q.units, q.price) for q in c)) for c in hit}) == 1):
                used.update((id(p), *(id(q) for q in hit[0])))
                out.append((hit[0], [p]) if turn else ([p], hit[0]))
    return out


def new_names(a, b, all_a, all_b):
    """a name that stands in one list only, and its lines fit those of another name in the other list: {name of theirs: name of ours}"""
    out = {}
    votes = Counter()
    for y in b:
        for x in a:
            if x.name != y.name and x.sign == y.sign and near(x.units, y.units) and abs((x.day - y.day).days) <= 4 and abs(x.money - y.money) <= x.slack + y.slack:
                votes[y.name, x.name] += 1
    for (new, old), k in votes.most_common():
        if new not in out and old not in out.values() and (new not in all_a or old not in all_b or k >= 2 or new.startswith(old[:4]) or old.startswith(new[:4])):
            out[new] = old
    return out
