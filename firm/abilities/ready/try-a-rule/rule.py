#!/usr/bin/env python3
"""The program of try-a-rule.

  python3 rule.py try  rule.txt prices.csv [--cost 0.2]        every setting of a rule on the past: writes tries.csv and all_trades.csv
  python3 rule.py take rule.txt choice.csv all_trades.csv      the one that was chosen: writes trades.csv and the_rule.txt

A rule is a few sentences, and a number can be several with a / between them. Then each one is tried.

    Buy when it fell at least 2.2 / 2.6 / 3 times its usual day and its volume was at least 2 times the usual.
    Hold it for 2 / 3 / 5 days. Out when it lost 6%. At most 12 at the same time.

It is decided in the evening, with what is known then, and traded at the next opening. The same program says every evening what the rule wants tonight, so what is
traded later is what was tried here.
"""
import argparse
import bisect
import calendar
import csv
import datetime
import itertools
import re
import sys
from statistics import mean

N = r"(\d+(?:\.\d+)?(?: ?/ ?\d+(?:\.\d+)?)*)"
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
USUAL, VOLUME = 60, 20                                                       # "usual" is the middle of so many days before

# what a rule can look for: (the sentence, the kind). Each number in it can be several
CAN = [
    (rf"it (fell|rose) at least {N} times its usual day", "times", "it fell at least 2 times its usual day"),
    (rf"it (fell|rose) at least {N}%", "percent", "it rose at least 3%"),
    (rf"it (fell|rose) {N} days in a row", "row", "it fell 4 days in a row"),
    (rf"its volume was at (least|most) {N} times the usual", "volume", "its volume was at least 2 times the usual"),
    (rf"it closed at its (highest|lowest) of {N} days", "extreme", "it closed at its highest of 40 days"),
    (rf"it closed at least {N}% (above|below) its average of {N} days", "average", "it closed at least 10% below its average of 50 days"),
    (rf"it closed just above a multiple of {N}", "round", "it closed just above a multiple of 10"),
    (rf"all names together (fell|rose) at least {N}%", "all", "all names together fell at least 1%"),
    (r"today is a (monday|tuesday|wednesday|thursday|friday|saturday|sunday)", "weekday", "today is a Monday"),
    (rf"the month has {N} trading days? left", "month", "the month has 1 trading day left"),
    (r"its name begins with ([a-z])", "letter", "its name begins with S"),
    (r"its name is one of ([\w., -]+)", "names", "its name is one of OAK, ELM"),
]


class NotARule(Exception):
    pass


class Rule:
    """the sentences, taken apart. numbers = for each number the ones that are to be tried"""

    def __init__(self, text):
        self.numbers, self.places, self.looks, self.hold, self.lost, self.gained, self.most, self.side = [], [], [], None, None, None, 10, ""
        self.text = " ".join(" ".join(line.split()) for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")).strip()
        for m in re.finditer(r"\s*(\S.*?)\s*(?:[.;](?=\s|$)|$)", self.text):
            self.sentence(m[1].lower(), m.start(1))
        if not self.looks:
            raise NotARule("It begins like this: Buy when it fell at least 2 times its usual day. Or: Sell short when ...")
        if self.hold is None:
            raise NotARule("How long? One sentence is missing: Hold it for 3 days.")

    def number(self, words, at):
        self.numbers.append([float(x) for x in re.split(r" ?/ ?", words)])
        self.places.append((at, at + len(words)))
        return len(self.numbers) - 1

    def sentence(self, s, at):
        m = re.fullmatch(r"(buy|sell short) (?:it )?when (.+)", s)
        if m and not self.looks:
            self.side = "long" if m[1] == "buy" else "short"
            at += m.start(2)
            for part in re.split(r" and (?=it |its |all names |today |the month )", m[2]):
                self.looks.append(self.look(part, at))
                at += len(part) + len(" and ")
            return
        for pattern, name in ((rf"hold (?:it|them) for {N} days?", "hold"), (rf"out when it (?:has )?lost {N}%", "lost"), (rf"out when it (?:has )?gained {N}%", "gained")):
            m = re.fullmatch(pattern, s)
            if m:
                setattr(self, name, self.number(m[1], at + m.start(1)))
                return
        m = re.fullmatch(r"at most (\d+) at the same time", s)
        if not m:
            raise NotARule(f"I do not understand: {s}. A rule has these sentences: Buy when ... or Sell short when ... / Hold it for 3 days. / Out when it lost 5%. / Out when it gained 10%. / At most 12 at the same time.")
        self.most = int(m[1])

    def look(self, part, at):
        for pattern, kind, _ in CAN:
            m = re.fullmatch(pattern, part)
            if m:
                return kind, [self.number(g, at + m.start(k)) if kind != "names" and re.fullmatch(N, g) else g for k, g in enumerate(m.groups(), 1)]
        raise NotARule(f"I do not know how to look for: {part}. It can be:\n" + "\n".join(f"   {like}" for *_, like in CAN))

    def settings(self):
        """every combination of the numbers"""
        return list(itertools.product(*self.numbers))

    def words(self, setting):
        """the rule again, with one number in each place"""
        out = self.text
        for (a, b), x in sorted(zip(self.places, setting), reverse=True):
            out = out[:a] + f"{x:g}" + out[b:]
        return re.sub(r"(?<![\d.])1 days\b", "1 day", out)


class Table:
    """the prices of all names, day by day. More days can be added at the end"""

    def __init__(self, rows=()):
        self.days, self.at, self.names, self.made = [], {}, {}, {}
        self.add(rows)

    def add(self, rows):
        self.made = {}
        for r in sorted(rows, key=lambda r: r["date"]):
            d = r["date"][:10]
            if d not in self.at:
                self.at[d] = len(self.days)
                self.days.append(d)
            n = self.names.setdefault(r["name"], {"k": [], "open": [], "close": [], "volume": [], "place": {}})
            close = float(r["close"])
            n["place"][self.at[d]] = len(n["k"])
            for key, v in (("k", self.at[d]), ("open", float(r.get("open") or close)), ("close", close), ("volume", float(r.get("volume") or 0))):
                n[key].append(v)

    def last(self, days):
        """the same table with only its last days. For tonight that is enough, and it is quicker"""
        t = Table.__new__(Table)
        first = max(len(self.days) - days, 0)
        t.days, t.made, t.names = self.days[first:], {}, {}
        t.at = {d: k for k, d in enumerate(t.days)}
        for name, n in self.names.items():
            j = bisect.bisect_left(n["k"], first)
            if j < len(n["k"]):
                t.names[name] = {**{key: n[key][j:] for key in ("open", "close", "volume")}, "k": [k - first for k in n["k"][j:]], "place": {k - first: x for x, k in enumerate(n["k"][j:])}}
        return t

    # ------------------------------------------------ what can be known in the evening
    def series(self, name, kind, *more):
        """one number for each day of a name, counted once"""
        key = (name, kind, *more)
        if key not in self.made:
            self.made[key] = getattr(self, "of_" + kind)(self.names[name], *more)
        return self.made[key]

    def of_move(self, n):
        c = n["close"]
        return [0.0] + [y / x - 1 for x, y in zip(c, c[1:])]

    def of_usual(self, n):
        """the middle of the moves of the days before, without today"""
        moves = [abs(m) for m in self.of_move(n)]
        return [None if k <= USUAL // 2 else m for k, m in enumerate(middles(moves, USUAL, 1))]

    def of_usual_volume(self, n):
        return [None if k < VOLUME else m for k, m in enumerate(middles(n["volume"], VOLUME, 0))]

    def of_row(self, n, sign):
        out, now = [], 0
        for m in self.of_move(n):
            now = now + 1 if m * sign > 0 else 0
            out.append(now)
        return out

    def of_average(self, n, long):
        sums, c = [0.0], n["close"]
        for x in c:
            sums.append(sums[-1] + x)
        return [None if k + 1 < long else (sums[k + 1] - sums[k + 1 - long]) / long for k in range(len(c))]

    def together(self):
        """what all names moved on each day, in the middle"""
        if "together" not in self.made:
            sums = [[] for _ in self.days]
            for name, n in self.names.items():
                for k, m in list(zip(n["k"], self.series(name, "move")))[1:]:
                    sums[k].append(m)
            self.made["together"] = [mean(s) if s else 0.0 for s in sums]
        return self.made["together"]

    def left_in_month(self, day):
        """so many trading days come after this one in its month. Weekends count when there are prices on weekends"""
        d = datetime.date.fromisoformat(day)
        if "weekends" not in self.made:
            self.made["weekends"] = any(datetime.date.fromisoformat(x).weekday() > 4 for x in self.days[-30:])
        return sum(self.made["weekends"] or datetime.date(d.year, d.month, x).weekday() < 5 for x in range(d.day + 1, calendar.monthrange(d.year, d.month)[1] + 1))

    # ------------------------------------------------ what a rule finds
    def finds(self, rule, setting, k):
        """[(how much of it, name)] of the names that the rule wants on the evening of day k, the clearest first"""
        out, get, d = [], (lambda x: setting[x]), self.days[k]
        for kind, a in rule.looks:                                             # what is the same for all names comes first
            if kind == "weekday" and DAYS[datetime.date.fromisoformat(d).weekday()] != a[0] or kind == "month" and self.left_in_month(d) != get(a[0]) \
                    or kind == "all" and self.together()[k] * (1 if a[0] == "rose" else -1) * 100 < get(a[1]):
                return []
        for name, n in self.names.items():
            j = n["place"].get(k)
            if not j:
                continue
            strong = 0.0
            for kind, a in rule.looks:
                if kind in ("weekday", "month", "all"):
                    continue
                s = self.how_much(name, n, j, kind, a, get)
                if s is None:
                    break
                strong = strong or s
            else:
                out.append((-round(strong, 6), name))
        turn = k % len(self.names)                                             # where nothing says who comes first, each evening somebody else does
        place = {name: (x - turn) % len(self.names) for x, name in enumerate(sorted(self.names))}
        return sorted(out, key=lambda x: (x[0], place[x[1]]))

    def how_much(self, name, n, j, kind, a, get):
        """how much of it is there on this day? None: not enough"""
        c = n["close"][j]
        if kind == "letter":
            return 0.0 if name.lower().startswith(a[0]) else None
        if kind == "names":
            return 0.0 if name.lower() in [x.strip() for x in a[0].split(",")] else None
        if kind == "round":
            return 0.0 if 0 <= c % get(a[0]) < get(a[0]) / 50 else None
        if kind in ("times", "percent"):
            move = self.series(name, "move")[j] * (1 if a[0] == "rose" else -1)
            if kind == "percent":
                return move if move * 100 >= get(a[1]) else None
            usual = self.series(name, "usual")[j]
            return move / usual if usual and move >= get(a[1]) * usual else None
        if kind == "row":
            many = self.series(name, "row", 1 if a[0] == "rose" else -1)[j]
            return 0.0 if many >= get(a[1]) else None
        if kind == "volume":
            usual = self.series(name, "usual_volume")[j]
            times = n["volume"][j] / usual if usual else None
            return None if times is None or (times < get(a[1]) if a[0] == "least" else times > get(a[1])) else 0.0
        if kind == "extreme":
            days = int(get(a[1]))
            if j < days:
                return None
            before = n["close"][j - days:j]
            return 0.0 if (c >= max(before) if a[0] == "highest" else c <= min(before)) else None
        average = self.series(name, "average", int(get(a[2])))[j]                  # kind == "average"
        off = (c / average - 1) * (1 if a[1] == "above" else -1) * 100 if average else None
        return off if off is not None and off >= get(a[0]) else None

    # ------------------------------------------------ the past, and tonight
    def goes_out(self, rule, setting, name, side, in_at, price_in, k):
        """does it have to go tonight? The reason, or nothing. in_at: the day it was bought"""
        n, held = self.names[name], k - in_at + 1
        if held >= setting[rule.hold]:
            return f"held for {setting[rule.hold]:g} days"
        c = n["close"][n["place"][k]] if k in n["place"] else None
        got = (c / price_in - 1) * (100 if side == "long" else -100) if c else 0.0
        if rule.lost is not None and got <= -setting[rule.lost]:
            return f"it lost {-got:.1f}%"
        if rule.gained is not None and got >= setting[rule.gained]:
            return f"it gained {got:.1f}%"
        return ""

    def tonight(self, rule, setting, held, k=None):
        """({name: why it goes}, [(name, why it comes)]) on the evening of day k. held = {name: (day it was bought, price)}"""
        k = len(self.days) - 1 if k is None else k
        go = {}
        for name, (day, price) in held.items():
            why = self.goes_out(rule, setting, name, rule.side, self.at[day], price, k)
            if why:
                go[name] = why
        free = rule.most - len(held)
        come = [(name, f"{-much:.1f}" if much else "") for much, name in self.finds(rule, setting, k) if name not in held][:max(free, 0)] if free > 0 else []
        return go, come

    def test(self, rule, setting, first=0, last=None):
        """every trade between two days: [(name, side, known, in, out, price_in, price_out)] with numbers of days"""
        out, held, last = [], {}, len(self.days) - 1 if last is None else last
        for k in range(first, last):
            for name in [n for n, h in held.items() if h.get("until") is not None and h["until"] <= k]:
                del held[name]
            go, come = self.tonight(rule, setting, {n: (self.days[h["in"]], h["price"]) for n, h in held.items() if h.get("until") is None and h["in"] <= k}, k)
            come = [(n, w) for n, w in come if n not in held][:max(rule.most - len(held), 0)]
            for name in go:
                n, h = self.names[name], held[name]
                j = n["place"].get(k + 1)
                if j is not None:                                              # no price tomorrow: it goes on the first day that has one
                    h["until"] = k + 1
                    out.append((name, rule.side, h["known"], h["in"], k + 1, h["price"], n["open"][j]))
            for name, _ in come:
                j = self.names[name]["place"].get(k + 1)
                if j is not None:
                    held[name] = {"known": k, "in": k + 1, "price": self.names[name]["open"][j]}
        return sorted(out, key=lambda t: (t[2], t[0]))


def middles(values, long, first):
    """for each place the middle of the values before it, at most so many of them. first: the first value that counts"""
    out, window, now = [], [], []
    for k, v in enumerate(values):
        n = len(now)
        out.append(None if not n else now[n // 2] if n % 2 else (now[n // 2 - 1] + now[n // 2]) / 2)
        if k >= first:
            window.append(v)
            bisect.insort(now, v)
            if len(window) > long:
                old = window.pop(0)
                del now[bisect.bisect_left(now, old)]
    return out


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        fh.seek(0)
        return [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh, delimiter=max(",;\t|", key=head.count))]


def write(path, head, lines):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(lines)


def read_rule(path):
    try:
        with open(path, encoding="utf-8-sig") as fh:
            return Rule(fh.read())
    except NotARule as e:
        sys.exit(str(e))


def try_all(a):
    rule, table = read_rule(a.rule), Table(rows(a.prices))
    ways = rule.settings()
    if len(ways) > a.most_tries:
        sys.exit(f"These are {len(ways)} settings, and {a.most_tries} is the limit. With so many tries one always looks good. Take fewer numbers.")
    out, tries, usual = [], [], {}

    def on_any_day(name, i, o):
        """what the same name brought when it was held just as long, on any day"""
        n = table.names[name]
        held = max(n["place"][o] - n["place"][i], 1)
        if (name, held) not in usual:
            c = n["close"]
            usual[name, held] = 100 * mean(y / x - 1 for x, y in zip(c, c[held:])) if len(c) > held else 0.0
        return usual[name, held]
    for nr, setting in enumerate(ways, 1):
        trades = table.test(rule, setting)
        got = [(1 if t[1] == "long" else -1) * (t[6] / t[5] - 1) * 100 - a.cost for t in trades]
        better = [g - (1 if t[1] == "long" else -1) * on_any_day(t[0], t[3], t[4]) for g, t in zip(got, trades)]
        half = len(got) // 2
        say = lambda x: f"{mean(x):+.2f}%" if x else ""                         # noqa: E731
        tries.append((nr, rule.words(setting), len(got), say(got), say(better), f"{100 * mean(g > 0 for g in got):.0f}%" if got else "", say(better[:half]), say(better[half:])))
        out += [(nr, n, s, *(table.days[d] for d in (known, i, o)), f"{p:.10g}", f"{q:.10g}") for n, s, known, i, o, p, q in trades]
    write("tries.csv", ("nr", "rule", "trades", "one_trade_after_costs", "better_than_any_day", "won", "first_half", "second_half"), tries)
    write("all_trades.csv", ("nr", "name", "side", "known", "in", "out", "price_in", "price_out"), out)
    print(f"{len(ways)} settings, {len(out)} trades")


def take(a):
    rule = read_rule(a.rule)
    nr = rows(a.choice)[0]["nr"]
    mine = [list(t.values())[1:] for t in rows(a.trades) if t["nr"] == nr]
    if not mine:
        sys.exit(f"Setting {nr} made no trade.")
    write("trades.csv", ("name", "side", "known", "in", "out", "price_in", "price_out"), mine)
    with open("the_rule.txt", "w", encoding="utf-8") as fh:
        fh.write(rule.words(rule.settings()[int(nr) - 1]) + "\n")
    print(f"setting {nr}: {len(mine)} trades")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    q = sub.add_parser("try")
    q.add_argument("rule")
    q.add_argument("prices")
    q.add_argument("--cost", type=float, default=0.2)
    q.add_argument("--most-tries", type=int, default=30)
    q.set_defaults(do=try_all)
    q = sub.add_parser("take")
    q.add_argument("rule")
    q.add_argument("choice")
    q.add_argument("trades")
    q.set_defaults(do=take)
    a = p.parse_args()
    a.do(a)
