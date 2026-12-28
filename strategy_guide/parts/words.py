"""The words a rule is written in, so that a program can check it and a person can read it.

A rule is a sentence such as:  change(1) <= -8 and volume_ratio(20) >= 2 and market(change(1)) > -2
Every word knows only what had happened by the close of that step, so a rule cannot look into the future.
Where a word has not enough history yet, the answer is "unknown", and unknown never counts as true.
"""
import ast
import datetime as dt
import operator
from array import array
from collections import deque

NAN = float("nan")
WORDS = {
    "change(n)": "how far the price moved in the last n steps, in percent",
    "gap()": "from the last close to this open, in percent",
    "body()": "from this open to this close, in percent",
    "width()": "from the low to the high of this step, in percent",
    "close_place()": "where the close is between the low (0) and the high (100)",
    "above_average(n)": "how far the price is above its average of n steps, in percent",
    "below_high(n)": "how far the price is under the highest high of n steps, in percent (0 or less)",
    "above_low(n)": "how far the price is above the lowest low of n steps, in percent",
    "volume_ratio(n)": "this step's volume against the average of the n steps before (2 = twice as much)",
    "turnover(n)": "price times volume, on average over n steps, in money",
    "wild(n)": "how much the price usually moves in a step, over the n steps before this one, in percent",
    "unusual(n)": "this step's change, counted in usual moves (change(1) / wild(n))",
    "down_steps()": "how many steps in a row the price has closed lower",
    "up_steps()": "how many steps in a row the price has closed higher",
    "age()": "how many steps this name has been in the data",
    "weekday()": "1 is Monday, 7 is Sunday",
    "month()": "1 to 12",
    "before(x, n)": "what x was n steps ago",
    "average(x, n)": "the average of x over n steps",
    "highest(x, n)": "the largest x of n steps",
    "lowest(x, n)": "the smallest x of n steps",
    "market(x)": "the average of x over all names at this step (needs at least 5 names)",
    "place(x)": "the place of this name when all names are put in order of x at this step, 1 is the smallest",
    "part(...)": "for how many of 100 names something is true at this step (needs at least 5 names)",
    "abs(x)": "x without its sign",
}
FEWEST = 5   # names needed before market() and part() say anything


class NotAWord(Exception):
    """The rule has something in it that this small language does not know."""


def parse(text):
    try:
        return ast.parse(text.strip(), mode="eval").body
    except SyntaxError:
        raise NotAWord(f"I cannot read the rule: {text!r}")


def numbers(text):
    """The numbers somebody chose in this rule (every one of them is a knob that can be turned until it fits)."""
    return [n.value for n in ast.walk(parse(text)) if isinstance(n, ast.Constant) and n.value != 0] if text.strip() else []


def turned(text, which, share):
    """The same rule with its number `which` made larger or smaller by a share (0.2 = a fifth larger)."""
    tree, seen = parse(text), 0
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and n.value != 0:
            if seen == which:
                new = float(f"{n.value * (1 + share):.4g}")
                if isinstance(n.value, int) and float(n.value).is_integer() and inside_brackets(tree, n):
                    new = max(1, int(round(new)) if int(round(new)) != n.value else n.value + (1 if share > 0 else -1))
                n.value = new
                return ast.unparse(tree)
            seen += 1
    raise IndexError(which)


def inside_brackets(tree, node):
    """Is this number a count of steps (the last thing between the brackets of a word)?"""
    return any(isinstance(c, ast.Call) and c.args and c.args[-1] is node for c in ast.walk(tree))


class Reader:
    """Works out a rule for every row of every name. Asked twice for the same thing, it answers from memory."""

    def __init__(self, prices):
        self.p, self.memory = prices, {}

    def true_rows(self, text):
        """{name: [row numbers]} where the rule is true."""
        if not text.strip():
            return {n: range(len(r)) for n, r in self.p.rows.items()}
        value = self.value(parse(text))
        return {n: [i for i, x in enumerate(value[n]) if x == 1.0] for n in self.p.rows}

    def value_of(self, text):
        """{name: [value]} of any words, for example change(1)."""
        return self.value(parse(text))

    def value(self, node):
        key = ast.dump(node)
        if key not in self.memory:
            self.memory[key] = self.work_out(node)
        return self.memory[key]

    # ---------------------------------------------------------------- the sentence
    def work_out(self, node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return self.each(lambda r: array("d", [float(node.value)]) * len(r))
        if isinstance(node, ast.Name):
            return self.column(node.id)
        if isinstance(node, ast.BoolOp):
            parts, both = [self.value(v) for v in node.values], isinstance(node.op, ast.And)
            return self.rows_of(parts, all_true if both else any_true)
        if isinstance(node, ast.UnaryOp):
            inner = self.value(node.operand)
            if isinstance(node.op, ast.Not):
                return self.rows_of([inner], lambda v: v[0] if v[0] != v[0] else 1.0 - bool(v[0]))
            if isinstance(node.op, ast.USub):
                return self.rows_of([inner], lambda v: -v[0])
        if isinstance(node, ast.BinOp) and type(node.op) in SUMS:
            do = SUMS[type(node.op)]
            return self.rows_of([self.value(node.left), self.value(node.right)], lambda v: do(v[0], v[1]))
        if isinstance(node, ast.Compare) and all(type(o) in COMPARE for o in node.ops):
            parts, does = [self.value(x) for x in [node.left] + node.comparators], [COMPARE[type(o)] for o in node.ops]
            if len(does) == 1:
                a, b, is_so = *parts, does[0]
                return {n: array("d", [1.0 if is_so(x, y) else 0.0 if x == x and y == y else NAN for x, y in zip(a[n], b[n])]) for n in self.p.rows}

            def compare(v):
                if any(x != x for x in v):
                    return NAN
                return 1.0 if all(d(v[i], v[i + 1]) for i, d in enumerate(does)) else 0.0
            return self.rows_of(parts, compare)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            return self.word(node.func.id, node.args)
        raise NotAWord(f"I do not know this in a rule: {ast.unparse(node)}")

    def each(self, make):
        return {n: make(r) for n, r in self.p.rows.items()}

    def rows_of(self, parts, do):
        return {n: array("d", (do(v) for v in zip(*(p[n] for p in parts)))) for n in self.p.rows}

    def column(self, name):
        if name not in self.p.columns:
            raise NotAWord(f"There is no column {name!r} in this data. It has: {', '.join(self.p.columns)}. "
                           "A word needs brackets, for example change(1).")
        return {n: r.col[name] for n, r in self.p.rows.items()}

    # ---------------------------------------------------------------- the words
    def steps(self, node, word):
        if not (isinstance(node, ast.Constant) and isinstance(node.value, int) and 1 <= node.value <= 5000):
            raise NotAWord(f"{word} needs a whole number of steps between its brackets, for example {word}(20).")
        return node.value

    def word(self, word, args):
        need = {"change": 1, "above_average": 1, "below_high": 1, "above_low": 1, "volume_ratio": 1, "turnover": 1, "wild": 1,
                "unusual": 1, "gap": 0, "body": 0, "width": 0, "close_place": 0, "down_steps": 0, "up_steps": 0, "age": 0,
                "weekday": 0, "month": 0, "before": 2, "average": 2, "highest": 2, "lowest": 2, "market": 1, "place": 1, "part": 1, "abs": 1}
        if word not in need:
            raise NotAWord(f"I do not know the word {word!r}. I know: {', '.join(sorted(need))}.")
        if len(args) != need[word]:
            raise NotAWord(f"{word} needs {need[word]} thing{'s' if need[word] != 1 else ''} between its brackets.")
        if word in ("market", "place", "part"):
            return self.across(word, self.value(args[0]))
        if word == "abs":
            return self.rows_of([self.value(args[0])], lambda v: abs(v[0]))
        if word in ("before", "average", "highest", "lowest"):
            x, n = self.value(args[0]), self.steps(args[1], word)
            do = {"before": earlier, "average": mean_of, "highest": lambda v, n: extreme(v, n, 1), "lowest": lambda v, n: extreme(v, n, -1)}[word]
            return {k: do(v, n) for k, v in x.items()}
        n = self.steps(args[0], word) if args else 0
        c = self.column("close")
        if word == "change":
            return {k: ratio(v, earlier(v, n)) for k, v in c.items()}
        if word == "above_average":
            return {k: ratio(v, mean_of(v, n)) for k, v in c.items()}
        if word == "below_high":
            h = self.column("high" if "high" in self.p.columns else "close")
            return {k: ratio(v, extreme(h[k], n, 1)) for k, v in c.items()}
        if word == "above_low":
            low = self.column("low" if "low" in self.p.columns else "close")
            return {k: ratio(v, extreme(low[k], n, -1)) for k, v in c.items()}
        if word == "volume_ratio":
            v = self.column("volume")
            return {k: array("d", (a / b if b > 0 else NAN for a, b in zip(x, earlier(mean_of(x, n), 1)))) for k, x in v.items()}
        if word == "turnover":
            v = self.column("volume")
            return {k: mean_of(array("d", (a * b for a, b in zip(c[k], x))), n) for k, x in v.items()}
        if word == "wild":
            return {k: earlier(spread(ratio(v, earlier(v, 1)), n), 1) for k, v in c.items()}
        if word == "unusual":
            wild = self.word("wild", args)
            return {k: array("d", (a / b if b > 0 else NAN for a, b in zip(ratio(v, earlier(v, 1)), wild[k]))) for k, v in c.items()}
        if word == "gap":
            o = self.column("open")
            return {k: ratio(o[k], earlier(v, 1)) for k, v in c.items()}
        if word == "body":
            o = self.column("open")
            return {k: ratio(v, o[k]) for k, v in c.items()}
        if word == "width":
            h, low = self.column("high"), self.column("low")
            return {k: ratio(h[k], low[k]) for k in c}
        if word == "close_place":
            h, low = self.column("high"), self.column("low")
            return {k: array("d", (100 * (x - b) / (a - b) if a > b else NAN for x, a, b in zip(v, h[k], low[k]))) for k, v in c.items()}
        if word in ("down_steps", "up_steps"):
            sign = 1 if word == "up_steps" else -1
            return {k: in_a_row(v, sign) for k, v in c.items()}
        if word == "age":
            return {k: array("d", range(1, len(v) + 1)) for k, v in c.items()}
        day = [dt.datetime(1970, 1, 1) + dt.timedelta(seconds=t) for t in self.p.times]
        return {k: array("d", (day[i].isoweekday() if word == "weekday" else day[i].month for i in r.at)) for k, r in self.p.rows.items()}

    def across(self, word, x):
        """The names against each other at the same step."""
        by_step = {}
        for k, r in self.p.rows.items():
            for i, v in zip(r.at, x[k]):
                if v == v:
                    by_step.setdefault(i, []).append(v)
        if word == "place":
            order = {i: {v: j + 1 for j, v in reversed(list(enumerate(sorted(vs))))} for i, vs in by_step.items()}
            return {k: array("d", (order[i][v] if v == v else NAN for i, v in zip(r.at, x[k]))) for k, r in self.p.rows.items()}
        scale = 100.0 if word == "part" else 1.0
        mean = {i: scale * sum(vs) / len(vs) for i, vs in by_step.items() if len(vs) >= FEWEST}
        return {k: array("d", (mean.get(i, NAN) for i in r.at)) for k, r in self.p.rows.items()}


def all_true(v):
    return 0.0 if any(x == 0.0 for x in v) else NAN if any(x != x for x in v) else 1.0


def any_true(v):
    return 1.0 if any(x == x and x != 0.0 for x in v) else NAN if any(x != x for x in v) else 0.0


SUMS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b if b else NAN}
COMPARE = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Eq: operator.eq}


def earlier(v, n):
    return array("d", [NAN]) * min(n, len(v)) + v[:max(0, len(v) - n)]


def ratio(a, b):
    return array("d", (100.0 * (x / y - 1.0) if y > 0 else NAN for x, y in zip(a, b)))


def mean_of(v, n):
    """The average of the last n, this one included; unknown until there are n of them."""
    out, total, bad = array("d"), 0.0, 0
    for i, x in enumerate(v):
        if x == x:
            total += x
        else:
            bad += 1
        if i >= n:
            old = v[i - n]
            if old == old:
                total -= old
            else:
                bad -= 1
        out.append(total / n if i >= n - 1 and not bad else NAN)
    return out


def spread(v, n):
    """The usual size of v around its own average, over the last n."""
    square = mean_of(array("d", (x * x for x in v)), n)
    mean = mean_of(v, n)
    return array("d", (max(0.0, s - m * m) ** 0.5 if s == s else NAN for s, m in zip(square, mean)))


def extreme(v, n, sign):
    """The largest (sign 1) or smallest (sign -1) of the last n."""
    out, line, bad = array("d"), deque(), deque()
    for i, x in enumerate(v):
        if x != x:
            bad.append(i)
        else:
            while line and sign * v[line[-1]] <= sign * x:
                line.pop()
            line.append(i)
        while line and line[0] <= i - n:
            line.popleft()
        while bad and bad[0] <= i - n:
            bad.popleft()
        out.append(v[line[0]] if i >= n - 1 and not bad and line else NAN)
    return out


def in_a_row(v, sign):
    out, run = array("d"), 0
    for i, x in enumerate(v):
        run = run + 1 if i and sign * (x - v[i - 1]) > 0 else 0
        out.append(float(run))
    return out
