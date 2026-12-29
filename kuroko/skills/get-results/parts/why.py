"""Where am I losing money, and why? Every question is asked, every question is counted, and only what luck cannot do is said."""
import bisect
import math
from collections import Counter
from datetime import timedelta

from .beside import beside
from .chance import coins, gap, holm, level, scatter, sums
from .what import middle

DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
SURE = 0.05


# ---------------------------------------------------------------- words
def cash(x, cur="$", sign=False):
    s = "-" if x < 0 else "+" if sign and x > 0 else ""
    a = abs(x)
    if cur == "%":
        return f"{s}{a:.2f}%"
    digits = 0 if a >= 100 or a == int(a) else 2 if a >= 0.01 else 6
    n = f"{a:,.{digits}f}"
    return f"{s}{cur}{n}" if cur in ("$", "€", "£") else f"{s}{n} {cur}".strip()


def day(t, year=True):
    return f"{t.day} {MONTHS[t.month - 1]}" + (f" {t.year}" if year else "")


def oclock(h):
    return "midnight" if h == 0 else f"{h:02d}:00"


def span(minutes):
    for n, one, many in ((1440 * 365, "year", "years"), (1440 * 30, "month", "months"), (1440 * 7, "week", "weeks"), (1440, "day", "days"), (60, "hour", "hours"), (1, "minute", "minutes")):
        if minutes >= 1.5 * n or n == 1:
            k = round(minutes / n, 1 if minutes / n < 10 and n > 1 else 0)
            return f"{k:g} {one if k == 1 else many}"


def luck(p):
    """0.0004 becomes 'once in 2,500 times'"""
    if p > 0.3:
        return f"{100 * p:.0f} times in 100"
    n = 1 / max(p, 1e-6)
    n = round(n, -int(math.floor(math.log10(n))) + 1) if n >= 10 else round(n)
    return "less than once in a million times" if p < 1e-6 else f"once in {n:,.0f} times"


# ---------------------------------------------------------------- what is known about each trade before it begins
class Look:
    """the trades in the order of time, with everything that was known when each one began"""

    def __init__(self, trades):
        cur = Counter(t.cur for t in trades)
        self.cur, n = cur.most_common(1)[0]
        self.others = {c or "?": [k, sum(t.net for t in trades if t.cur == c)] for c, k in cur.items() if c != self.cur}
        self.ts = ts = sorted((t for t in trades if t.cur == self.cur), key=lambda t: (t.t_in or t.t_out, t.t_out or t.t_in))
        self.clock = sum(bool((t.t_in or t.t_out).hour or (t.t_in or t.t_out).minute) for t in ts) > 0.7 * len(ts)
        self.when = [t.t_in or t.t_out for t in ts]
        self.net, self.gross, self.fee = [t.net for t in ts], [t.gross for t in ts], [t.fee for t in ts]
        self.hold = [(t.t_out - t.t_in).total_seconds() / 60 if t.t_in and t.t_out and (self.clock or t.t_out > t.t_in) else None for t in ts]
        h = middle([x for x in self.hold if x is not None])
        self.usual_hold = h
        # trades that ran at the same time are one witness: a day for quick trades, a week or a month for slow ones
        self.block = [(t.year, t.timetuple().tm_yday) if h < 1440 else t.isocalendar()[:2] if h < 7 * 1440 else (t.year, t.month) for t in self.when]
        self.unit = "day" if h < 1440 else "week" if h < 7 * 1440 else "month"
        self.sized = sum(t.size is not None and t.size > 0 for t in ts) > 0.95 * len(ts) and self.cur != "%"
        self.fees = any(self.fee)
        self.run = [None] * len(ts)                                          # is filled in when there are prices
        self.before()

    def before(self):
        ts, n = self.ts, len(self.ts)
        self.nth, self.after, self.row, self.wait, self.open = [None] * n, [None] * n, [None] * n, [None] * n, [None] * n
        if not self.clock:
            return
        count = Counter()
        for i, t in enumerate(self.when):
            count[t.date()] += 1
            self.nth[i] = count[t.date()]
        whole = [i for i in range(n) if ts[i].t_in and ts[i].t_out]
        if len(whole) < 0.9 * n:                                             # only the ends are known: then the order in the file has to do
            whole = []
        ends = sorted((ts[i].t_out, i) for i in whole)
        times, lost, streak = [e for e, _ in ends], [], 0
        for _, i in ends:
            streak = streak + 1 if self.net[i] < 0 else 0
            lost.append(streak)
        begins = sorted(ts[i].t_in for i in whole)
        for i in whole:
            k = bisect.bisect_right(times, ts[i].t_in) - 1
            if k >= 0 and ts[i].t_in - times[k] < timedelta(hours=18):       # yesterday's loss is another story
                self.after[i], self.row[i] = lost[k] > 0, lost[k]
                self.wait[i] = (ts[i].t_in - times[k]).total_seconds() / 60
            self.open[i] = bisect.bisect_left(begins, ts[i].t_in) - bisect.bisect_right(times, ts[i].t_in)


def cuts(L):
    """every way to divide the trades that was known before they began: [(kind, label for a sentence, short label, inside?, how many questions it stands for)]"""
    n, few = len(L.ts), max(10, round(0.02 * len(L.ts)))
    out = []

    def add(kind, say, short, inside, weight=1.0):
        k = sum(map(bool, inside))
        if few <= k <= n - few:
            out.append((kind, say, short, inside, weight))
    names = Counter(t.name for t in L.ts)
    if 1 < len(names):
        for name, _ in names.most_common(30):
            add("name", f"in {name}", name, [t.name == name for t in L.ts])
        rare = {k for k, v in names.items() if v <= 2}
        if len(rare) > 5:
            add("name", "in names that you traded only once or twice", "once or twice", [t.name in rare for t in L.ts])
    if len({t.side for t in L.ts}) > 1:
        add("side", "when you bet on falling prices (short)", "short", [t.side == -1 for t in L.ts])
    for k in range(7):
        add("weekday", f"on {DAYS[k]}s", DAYS[k], [t.weekday() == k for t in L.when])
    if L.clock:
        hours = [t.hour for t in L.when]
        windows = [(a, w) for w in (2, 3, 4, 6, 8) for a in range(24)]
        for a, w in windows:
            b = (a + w) % 24
            add("hour", f"between {oclock(a)} and {oclock(b)}", f"{oclock(a)} to {oclock(b)}", [(h - a) % 24 < w for h in hours], 45 / len(windows))
        for k in (2, 3, 5, 8, 12):
            add("nth", f"from trade number {k} of a day on", f"trade {k} or later", [x >= k for x in L.nth], 0.6)
        if sum(x is not None for x in L.after) > 0.3 * n:
            add("after", "right after a loss", "after a loss", [bool(x) for x in L.after])
            for k in (2, 3, 4):
                add("row", f"after {('two', 'three', 'four')[k - 2]} losses in a row", f"{k} losses in a row", [(x or 0) >= k for x in L.row], 0.7)
            for m in (5, 15, 30, 60):
                add("fast", f"that you began within {m} minutes of a loss", f"{m} minutes after a loss", [bool(a) and w <= m for a, w in zip(L.after, L.wait)], 0.6)
        for k in (1, 2, 4):
            add("open", "while another trade was open" if k == 1 else f"while {k} other trades were open", f"{k} open", [(x or 0) >= k for x in L.open], 0.7)
    if L.sized:
        sizes = sorted(t.size for t in L.ts)
        for share in (0.5, 0.2, 0.1):
            line = sizes[int((1 - share) * n)]
            if sizes[0] < 0.8 * line:
                add("size", f"in trades of more than {cash(line, L.cur)}", f"more than {cash(line, L.cur)}", [t.size > line for t in L.ts], 0.7)
    if any(x is not None for x in L.run):
        runs = sorted(x for x in L.run if x is not None)
        line = runs[int(0.7 * len(runs))]
        add("run", "when the price had already run your way", "after a run", [x is not None and x > line for x in L.run], 1.0)
        line = runs[int(0.3 * len(runs))]
        add("run", "when the price was moving against you", "against the move", [x is not None and x < line for x in L.run], 1.0)
    half = n // 2
    add("half", f"since {day(L.when[half])}", "the second half", [i >= half for i in range(n)])
    tags = Counter(t.group for t in L.ts if t.group)
    if 1 < len(tags) <= 25:
        for tag, _ in tags.most_common(12):
            add("tag", f"marked “{tag}”", tag, [t.group == tag for t in L.ts])
    return out


# ---------------------------------------------------------------- the questions
def ask(L):
    """every question, with its answer and how often luck gives the same: [dict]"""
    n, y, out = len(L.ts), L.net, []
    every, half, wide = sums(y, L.block), n // 2, scatter(y)
    halves = sums(y[:half], L.block[:half]), sums(y[half:], L.block[half:])
    for kind, say, short, inside, weight in cuts(L):
        mine = sums((v for v, i in zip(y, inside) if i), (b for b, i in zip(L.block, inside) if i))
        diff, p = gap(mine, every, wide)
        same = True
        if kind != "half":
            for part, a, b in ((halves[0], 0, half), (halves[1], half, n)):
                got = sums((v for v, i in zip(y[a:b], inside[a:b]) if i), (x for x, i in zip(L.block[a:b], inside[a:b]) if i))
                k1, k = sum(k for k, _ in got.values()), sum(k for k, _ in part.values())
                if 0 < k1 < k:
                    s1, s = sum(s for _, s in got.values()), sum(s for _, s in part.values())
                    same = same and (s1 / k1 - (s - s1) / (k - k1)) * diff > 0
        k, s = sum(map(bool, inside)), sum(v for v, i in zip(y, inside) if i)
        out.append({"ask": kind, "say": say, "short": short, "trades": k, "net": s, "each": s / k, "rest": sum(y) - s, "rest_trades": n - k, "diff": diff, "p": p, "both_halves": same, "weight": weight, "inside": inside,
                    "won": sum(v > 0 for v, i in zip(y, inside) if i) / k})
    return out


def facts(L):
    """what is not a group: size, buying more, waiting, the few big ones"""
    n, y, out = len(L.ts), L.net, []
    if L.sized and min(t.size for t in L.ts) < 0.7 * max(t.size for t in L.ts):
        usual = sum(t.size for t in L.ts) / n
        part = [t.net / t.size * (t.size - usual) for t in L.ts]
        m, p = level(part, L.block)
        out.append({"ask": "sizes", "net": m * n, "equal": sum(y) - m * n, "usual": usual, "p": p, "weight": 1.0, "both_halves": sum(part[:n // 2]) * sum(part[n // 2:]) > 0})
    more = [(t.added, b, t) for t, b in zip(L.ts, L.block) if t.added]
    if len(more) >= 10:
        m, p = level([a[0] for a, _, _ in more], [b for _, b, _ in more])
        half = len(more) // 2
        out.append({"ask": "added", "net": m * len(more), "trades": len(more), "first": sum(t.net - t.added[0] for _, _, t in more), "all": sum(t.net for _, _, t in more), "p": p, "weight": 1.0,
                    "both_halves": sum(a[0] for a, _, _ in more[:half]) * sum(a[0] for a, _, _ in more[half:]) > 0})
    held = [(h, v < 0, b) for h, v, b in zip(L.hold, y, L.block) if h is not None and h > 0 and v]
    lose, win = [h for h, l, _ in held if l], [h for h, l, _ in held if not l]
    if len(lose) >= 10 and len(win) >= 10:
        logs = [math.log(h) for h, _, _ in held]
        mine = sums((x for x, (_, l, _) in zip(logs, held) if l), (b for _, l, b in held if l))
        diff, p = gap(mine, sums(logs, [b for _, _, b in held]), scatter(logs))
        out.append({"ask": "waiting", "losers": middle(lose), "winners": middle(win), "p": p, "diff": diff, "weight": 1.0, "both_halves": True, "net": 0.0})
    k = min(50, max(10, math.ceil(0.02 * n)))
    if n >= 60:
        big = sorted(range(n), key=lambda i: -abs(y[i]))[:k]
        by = sums([y[i] for i in big], [L.block[i] for i in big])
        down = sum(s < 0 for _, s in by.values())
        lost = [i for i in big if y[i] < 0]
        out.append({"ask": "big", "of": k, "lost": len(lost), "net": sum(y[i] for i in lost), "rest": sum(y) - sum(y[i] for i in lost), "p": min(1.0, 2 * coins(max(down, len(by) - down), len(by))), "weight": 1.0, "down": down > len(by) / 2,
                    "both_halves": True, "which": lost})
    if L.sized and sum(x is not None for x in L.after) > 0.3 * n:            # bigger after a loss?
        rel, last = [], {}
        for i, t in enumerate(L.ts):
            past = last.setdefault(t.name, [])
            if len(past) >= 5 and L.after[i] is not None:
                rel.append((math.log(t.size / middle(past[-15:])), L.after[i], L.block[i]))
            past.append(t.size)
        a, b = [x for x, l, _ in rel if l], [x for x, l, _ in rel if not l]
        if len(a) >= 20 and len(b) >= 20:
            diff, p = gap(sums((x for x, l, _ in rel if l), (c for _, l, c in rel if l)), sums((x for x, _, _ in rel), (c for _, _, c in rel)), scatter([x for x, _, _ in rel]))
            out.append({"ask": "bigger", "times": math.exp(middle(a) - middle(b)), "p": p, "diff": diff, "weight": 1.0, "both_halves": True, "net": 0.0})
    return out


def worst_stretch(L):
    """the deepest fall of the money line: (from trade, to trade, how much)"""
    total = top = 0.0
    at, best = -1, (0, 0, 0.0)
    for i, x in enumerate(L.net):
        total += x
        if total > top:
            top, at = total, i
        elif top - total > best[2]:
            best = (at + 1, i, top - total)
    return best


def look(trades, prices=None):
    """everything there is to say about the trades"""
    L = Look(trades)
    extra, L.fit = beside(L, prices) if prices else ([], "")
    asked, more = ask(L), facts(L) + extra
    adj = holm([(i, q["p"], q["weight"]) for i, q in enumerate(asked + more)])
    for i, q in enumerate(asked + more):
        q["counted"] = adj[i]
        q["sure"] = adj[i] < SURE and q["both_halves"]
    n, y = len(L.ts), L.net
    wins, losses = [x for x in y if x > 0], [x for x in y if x < 0]
    m, p = level(y, L.block)
    g, pg = level(L.gross, L.block)
    whole = {"trades": n, "net": sum(y), "gross": sum(L.gross), "fees": sum(L.fee), "won": len(wins) / n, "win": sum(wins) / len(wins) if wins else 0.0, "loss": -sum(losses) / len(losses) if losses else 0.0,
             "first": L.when[0], "last": max(t.t_out or t.t_in for t in L.ts), "p_net": p, "p_gross": pg, "blocks": len(set(L.block)), "unit": L.unit, "questions": round(sum(q["weight"] for q in asked + more)),
             "best": max(y), "worst": min(y), "names": len({t.name for t in L.ts}), "size": sum(t.size for t in L.ts) if L.sized else None, "hold": L.usual_hold}
    a, b, deep = worst_stretch(L)
    whole["stretch"] = {"from": L.when[a], "to": L.ts[b].t_out or L.when[b], "lost": deep, "trades": b - a + 1, "a": a, "b": b}
    return L, whole, asked, more
