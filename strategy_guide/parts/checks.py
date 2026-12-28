"""The checks behind the map. Each one answers a question from the prices, writes what it found as evidence, and says it in sentences.

A mark is one of: holds, weak, fails, cannot (this data cannot tell). No agent sets a mark, only these programs do.
"""
import math
import re
from collections import Counter

from . import chance as luck_of
from .folder import CLOSED, Folder, Refused, now
from .look import can, describe
from .trades import (NAN, Rule, choose, day_by_day, every_outcome, make, mean, middle, moments, play, share_of, summary, usual_error, worst_fall)
from .words import FEWEST, Reader, numbers, turned

LEAST = 20          # separate times: under this no result says anything
LEAST_CLOSED = 10   # the same for the final test, which asks only one question


def pc(x, signed=True):
    return "unknown" if x != x else f"{x:+.2f}" if signed else f"{x:.2f}"


def table(head, rows):
    """Numbers stand under each other on the right, words on the left."""
    cells = [[str(c) for c in r] for r in [head] + rows]
    wide = [max(len(r[i]) for r in cells) for i in range(len(head))]
    right = [i > 0 and all(re.fullmatch(r"[-+]?[\d.,]*", r[i]) for r in cells[1:]) for i in range(len(head))]
    return ["  ".join(c.rjust(w) if on_right else c.ljust(w) for c, w, on_right in zip(r, wide, right)).rstrip() for r in cells]


class Study:
    """The rule of a folder, worked out on the open part."""

    def __init__(self, f: Folder, p=None, not_before=0):
        self.f, self.p, self.rule = f, p or f.prices(), f.rule()
        self.reader, self.hold = Reader(self.p), self.rule.steps
        self.hits = self.reader.true_rows(self.rule.when_text)
        self.trades = make(self.p, self.rule, self.hits, not_before)
        self.times = moments([t.event for t in self.trades], self.hold)
        self._outcomes = None

    @property
    def outcomes(self):
        if self._outcomes is None:
            self._outcomes = every_outcome(self.p, self.rule)
        return self._outcomes

    def enough(self):
        """Writes the try down, and stops when there is nothing to work with."""
        self.f.note_try(len(self.trades), self.times, mean(t.net for t in self.trades))
        if len(self.trades) < 3:
            raise Refused(f"The rule makes {len(self.trades)} trades in the open part. That is not enough to say anything. "
                          "Make the event less rare, or bring more names or more years.")
        return self

    def on(self, text):
        """The trades whose event was in a row where this is true."""
        rows = {n: set(v) for n, v in self.reader.true_rows(text).items()}
        return [t for t in self.trades if t.row in rows[t.name]]


def group_line(name, trades, hold):
    if not trades:
        return [name, 0, 0, "", ""]
    return [name, len(trades), moments([t.event for t in trades], hold), pc(mean(t.net for t in trades)), pc(2 * usual_error(trades, hold), False)]


GROUP_HEAD = ["", "trades", "separate times", "average percent", "could be off by"]


# ------------------------------------------------------------------ 1 What happens exactly?
def event(f):
    p, text = f.prices(), f.value("event.if")
    if not text:
        raise Refused("RULE.toml has no event yet: write the condition under [event] if.")
    hits, hold = Reader(p).true_rows(text), max(1, int(f.value("leave.after_steps")))
    all_hits = sorted((p.rows[n].at[i], n, i) for n, v in hits.items() for i in v)
    times = moments([k for k, _, _ in all_hits], hold)
    busiest = max(Counter(k for k, _, _ in all_hits).values(), default=0)
    says = [f"Event: {text}",
            f"It happens {len(all_hits)} times, in {len({n for _, n, _ in all_hits})} of {len(p.names)} names. Kept {hold} {p.step()}s apart, that is {times} separate times, "
            f"about {times / max(p.years(), 0.01):.0f} a year."]
    if all_hits and busiest > 1:
        says.append(f"On the busiest {p.step()} it happens in {busiest} names at once. Those move together, so they count as one time.")
    examples = []
    for part in (0, 0.25, 0.5, 0.75, 1):
        if len(all_hits) >= 5:
            k, n, i = all_hits[int(part * (len(all_hits) - 1))]
            c = p.rows[n].col["close"]
            path = [100 * (c[j] / c[i] - 1) if 0 <= j < len(c) else NAN for j in range(i - 5, i + 6)]
            examples.append({"name": n, "when": p.when(k), "path": path})
    if examples:
        says.append("Five of them, evenly spread over time. The closing price against the close of the event, in percent, from five steps before to five after. "
                    "Look at them: is this what you mean?")
        says += table(["", *(f"{j:+d}" if j else "event" for j in range(-5, 6))], [[f"{e['name']} {e['when']}", *(pc(x) if x == x else "" for x in e["path"])] for e in examples])
    mark = ["holds", f"{times} separate times"] if times >= LEAST else ["weak" if times >= 10 else "fails", f"only {times} separate times, {LEAST} are the least"]
    f.save("event", {"events": len(all_hits), "separate_times": times, "busiest": busiest, "examples": examples}, says, {1: mark})
    return says


# ------------------------------------------------------------------ 5 How much, how far against you   6 When do you get in?
def after(f):
    s = Study(f).enough()
    p, rule, hold, side = s.p, s.rule, s.hold, -1 if s.rule.sell_first else 1
    far = max(10, 2 * hold)
    shown = sorted({n for n in (1, 2, 3, 5, 8, 10, 15, 20, 30, 40, 60, 90, 120, 180, 250) if n <= far} | {hold})
    path, usual, first = {n: [] for n in shown}, {n: [] for n in shown}, {"close": [], "next open": [], "next close": []}
    best, worst, best_usual, worst_usual = [], [], [], []
    skip = max(1, p.count() // 60_000)

    def walk(r, i, lists, tops, lows):
        c, o, e = r.col["close"], r.col.get("open"), i + 1
        if e >= len(c):
            return None
        at_open = rule.at_open and o is not None and o[e] == o[e]
        price, zero = (o[e], e - 1) if at_open else (c[e], e)
        for n in shown:
            if zero + n < len(c):
                lists[n].append((r.at[i], side * 100 * (c[zero + n] / price - 1)))
        if zero + hold < len(c):
            h, low = r.col.get("high") or c, r.col.get("low") or c
            up = 100 * (max(h[zero + 1:zero + hold + 1]) / price - 1)
            down = 100 * (min(low[zero + 1:zero + hold + 1]) / price - 1)
            tops.append(max(0.0, up if side > 0 else -down))
            lows.append(min(0.0, down if side > 0 else -up))
        return e
    for n, rows in p.rows.items():
        for i in range(0, len(rows), skip):
            walk(rows, i, usual, best_usual, worst_usual)
        for i in s.hits[n]:
            e = walk(rows, i, path, best, worst)
            c, o = rows.col["close"], rows.col.get("open")
            if e and e + hold < len(c):
                end = c[e + hold - 1]
                first["close"].append(side * 100 * (end / c[i] - 1))
                if o is not None and o[e] == o[e]:
                    first["next open"].append(side * 100 * (end / o[e] - 1))
                first["next close"].append(side * 100 * (end / c[e] - 1))
    rows = []
    for n in shown:
        v = [Moved(k, x) for k, x in path[n]]
        rows.append([n, len(v), pc(mean(t.net for t in v)), pc(middle(t.net for t in v)), pc(mean(x for _, x in usual[n])), pc(2 * usual_error(v, n), False)])
    word = "falls" if rule.sell_first else "rises"
    says = [f"What follows, from the first price you can have ({f.value('enter.at')}), before costs. Plus means it {word}, as the rule wants.",
            *table([p.step() + "s", "cases", "average", "middle", "ordinary days", "could be off by"], rows), ""]
    says.append(f"Within {hold} {p.step()}s the best point is {pc(middle(best))} percent and the worst point {pc(middle(worst))} percent in the middle case "
                f"(ordinary: {pc(middle(best_usual))} and {pc(middle(worst_usual))}). In 1 of 10 cases it first goes {pc(-share_of(worst, 0.1), False)} percent or more against you.")
    firsts = {k: mean(v) for k, v in first.items() if v}
    says.append("Average until the same end, by the price you get: " + ", ".join(f"at the {'close of the event (nobody gets that one)' if k == 'close' else k} {pc(v)}" for k, v in firsts.items()) + ".")
    average, off = mean(x for _, x in path[hold]), 2 * usual_error([Moved(k, x) for k, x in path[hold]], hold)
    lost = firsts["close"] - firsts.get(f.value("enter.at"), firsts["next close"])
    m5 = ["holds", f"{pc(average)} percent on average after {hold} {p.step()}s, in 1 of 10 cases {pc(-share_of(worst, 0.1), False)} against you first"]
    m6 = ["holds" if lost <= max(0.0, firsts["close"]) / 2 else "weak", f"{pc(lost)} percent of the move is gone before the first price you can have"]
    if average <= 0:
        m5[0], m6 = "fails", ["fails", "nothing is left after the first price you can have"]
    f.save("after", {"shown": shown, "average": {n: mean(x for _, x in path[n]) for n in shown}, "ordinary": {n: mean(x for _, x in usual[n]) for n in shown},
                     "off": {n: 2 * usual_error([Moved(k, x) for k, x in path[n]], n) for n in shown}, "best": middle(best), "worst": middle(worst),
                     "worst_tenth": share_of(worst, 0.1), "hold": hold, "first_price": firsts, "off_at_the_end": off}, says, {5: m5, 6: m6})
    return says


class Moved:
    __slots__ = ("event", "net")

    def __init__(self, event, net):
        self.event, self.net = event, net


# ------------------------------------------------------------------ 2 Why?
def why(f):
    text = f.value("why.then_also_if")
    if not text:
        raise Refused("A reason that predicts nothing is no reason. Write under [why] what else must be true if the reason is right: then_also in words, "
                      "then_also_if for the program (for example: if forced sellers are the reason, falls with more trading must come back more).")
    s = Study(f).enough()
    fits = s.on(text)
    ids = {id(t) for t in fits}
    rest = [t for t in s.trades if id(t) not in ids]
    says = [f"If the reason is right, trades with ({text}) must do better than the rest.", *table(GROUP_HEAD, [group_line("where it is true", fits, s.hold), group_line("the rest", rest, s.hold)])]
    if len(fits) < 10 or len(rest) < 10:
        mark = ["cannot", "too few trades on one side to compare"]
    else:
        gap, error = mean(t.net for t in fits) - mean(t.net for t in rest), math.hypot(usual_error(fits, s.hold), usual_error(rest, s.hold))
        says.append(f"The difference is {pc(gap)} percent and could be off by {pc(2 * error, False)}.")
        mark = (["fails", "the opposite is true in these prices: the reason is probably wrong"] if gap < -error else
                ["holds", f"what the reason predicts is there: {pc(gap)} percent better"] if gap > 1.645 * error else ["weak", f"what the reason predicts cannot be seen clearly ({pc(gap)} percent)"])
    says.append(f"So: {mark[1]}.")
    f.save("why", {"fits": len(fits), "rest": len(rest)}, says, {2: mark})
    return says


# ------------------------------------------------------------------ 3 When does it work?   4 Which ones?
def steady(v):
    return f"{v:.4g}"


def when(f):
    s = Study(f).enough()
    p, wide = s.p, len(s.p.names) >= FEWEST
    trend, wild = ("market(change(50))", "market(wild(20))") if wide else ("change(50)", "wild(20)")
    seen = s.reader.value_of(wild)
    line = steady(middle({k: x for n, r in p.rows.items() for k, x in zip(r.at, seen[n]) if x == x}.values()) if wide else middle(x for v in seen.values() for x in v if x == x))
    whole = "the market" if wide else "it"
    conditions = [(f"{whole} rose over 50 steps", f"{trend} > 0"), (f"{whole} fell over 50 steps", f"{trend} <= 0"),
                  (f"{whole} is wild", f"{wild} > {line}"), (f"{whole} is calm", f"{wild} <= {line}")]
    groups = [(name, text, s.on(text)) for name, text in conditions]
    years = sorted({p.when(t.event)[:4] for t in s.trades})
    by_year = [(y, "", [t for t in s.trades if p.when(t.event)[:4] == y]) for y in years]
    says = ["The same trades, sorted by the time they were made in, after costs.",
            *table(GROUP_HEAD + ["as a condition"], [group_line(n, g, s.hold) + [text] for n, text, g in groups + by_year])]
    whole_win = mean(t.net for t in s.trades) > 0
    bad = [(n, g) for n, _, g in groups if moments([t.event for t in g], s.hold) >= 10 and mean(t.net for t in g) <= 0]
    thin = [n for n, _, g in groups if moments([t.event for t in g], s.hold) < 10]
    if not whole_win:
        mark = ["fails", "it loses as a whole, so there is no good time to look for"]
    elif bad:
        mark = ["weak", f"it loses when {' and when '.join(n for n, _ in bad)}"]
        says.append(f"It loses when {' and when '.join(n for n, _ in bad)}. You can leave that time out under [when], but a condition picked from this table counts as {len(groups)} tries, "
                    "because one of four groups always looks best.")
    elif thin:
        mark = ["weak", f"almost never tried when {' and when '.join(thin)}"]
    else:
        mark = ["holds", "it wins in rising and falling, wild and calm times"]
    losing = [y for y, _, g in by_year if len(g) >= 5 and mean(t.net for t in g) <= 0]
    if losing:
        says.append(f"Years in which it lost: {', '.join(losing)}.")
    f.save("when", {"groups": len(groups), "rows": [[n, len(g), mean(t.net for t in g)] for n, _, g in groups], "years": [[y, len(g), mean(t.net for t in g)] for y, _, g in by_year]}, says, {3: mark})
    return says


def which(f):
    s = Study(f).enough()
    p, sorts = s.p, [("calm", "wild", "wild(20)"), ("cheap", "expensive", "close")]
    if "volume" in p.columns:
        sorts.insert(0, ("little traded", "much traded", "turnover(20)"))
    says, groups, bad = ["The same trades, sorted by what kind of name it was, in three parts of the same size, after costs."], [], []
    for low, high, text in sorts:
        v = s.reader.value_of(text)
        at = [v[t.name][t.row] for t in s.trades if v[t.name][t.row] == v[t.name][t.row]]
        if len(at) < 30:
            continue
        a, b = steady(share_of(at, 1 / 3)), steady(share_of(at, 2 / 3))
        for name, condition in ((low, f"{text} <= {a}"), (f"between {low} and {high}", f"{a} < {text} <= {b}"), (high, f"{text} > {b}")):
            groups.append((name, condition, s.on(condition)))
    if groups:
        says += table(GROUP_HEAD + ["as a condition"], [group_line(n, g, s.hold) + [c] for n, c, g in groups])
        bad = [n for n, _, g in groups if len(g) >= 10 and mean(t.net for t in g) <= 0]
    by = {}
    for t in s.trades:
        by.setdefault(t.name, []).append(t.net)
    total, best = sum(t.net for t in s.trades), max(by, key=lambda n: sum(by[n]))
    rest = [t for t in s.trades if t.name != best]
    says.append(f"{len(by)} names made trades, {sum(sum(v) > 0 for v in by.values())} of them ended with a win. Without the best one ({best}) the average is {pc(mean(t.net for t in rest))} percent.")
    mark = ["holds", f"{len(by)} names, and it does not hang on one of them"]
    if total <= 0:
        mark = ["fails", "it loses as a whole, so there are no good names to look for"]
    elif rest and mean(t.net for t in rest) <= 0:
        mark = ["fails", f"all of the win comes from one name, {best}"]
    elif bad:
        mark = ["weak", f"it loses in: {', '.join(bad)}"]
        says.append(f"A condition picked from this table counts as {len(groups)} tries.")
    elif len(by) < 5:
        mark = ["weak", f"only {len(by)} names made trades"]
    money, part = f.value("person.money"), f.value("size.percent_of_money_per_trade")
    if "volume" in p.columns and money and part:
        turnover = s.reader.value_of("turnover(20)")
        shares = [100 * money * part / 100 / x for t in s.trades if (x := turnover[t.name][t.row]) == x and x > 0]
        if shares:
            says.append(f"Your trade would be {pc(share_of(shares, 0.9), False)} percent of a {p.step()}'s trading in the smallest names (9 of 10 are below that). Over 1 percent you start to move the price yourself.")
            if share_of(shares, 0.9) > 1 and mark[0] == "holds":
                mark = ["weak", "your trades are large against what is traded in some names"]
    f.save("which", {"groups": max(1, len(groups)), "rows": [[n, len(g), mean(t.net for t in g)] for n, _, g in groups], "names": len(by)}, says, {4: mark})
    return says


# ------------------------------------------------------------------ 7 When do you get out?   8 What does it cost?
def attempt(f):
    s = Study(f).enough()
    p, r, rule, k = s.p, summary(s.trades), s.rule, s.p.step()
    says = [f"{'Sell first' if rule.sell_first else 'Buy'} at the {f.value('enter.at')} after the event, out after {rule.steps} {k}s"
            + (f", stop {rule.stop:g} percent" if rule.stop else ", no stop") + (f", target {rule.target:g} percent" if rule.target else "") + f", costs {rule.cost:g} percent there and back.",
            f"{r['trades']} trades at {s.times} separate times in {r['names']} names.",
            f"Average {pc(r['average'])} percent for each trade after costs, the middle one {pc(r['middle'])}. {r['won_in_100']:.0f} of 100 win: {pc(r['average_won'])} when it wins, {pc(r['average_lost'])} when it loses. "
            f"The worst was {pc(r['worst'])}, the best {pc(r['best'])}."]
    even = (r["average"] + rule.cost) / 2
    cost = f.value("cost.percent_per_side")
    if not cost:
        m8 = ["fails", "the costs are still 0: write what a trade costs under [cost]"]
    elif even >= 2 * cost:
        m8 = ["holds", f"it could pay {pc(even, False)} percent on each side, you pay {cost:g}"]
    else:
        m8 = ["weak" if even > cost else "fails", f"it can pay only {pc(even, False)} percent on each side, you pay {cost:g}"]
    says.append(f"It wins nothing any more when getting in or out costs {pc(even, False)} percent each. You wrote {cost:g}.")
    m7 = ["holds" if r["average"] > 0 else "fails", f"{pc(r['average'])} percent for each trade after costs"]
    if rule.stop or rule.target:
        plain = Rule(f.page)
        plain.stop = plain.target = 0.0
        only_time = [t for t in (play_net(p, plain, t) for t in s.trades) if t is not None]
        says.append(f"{r['stopped']} trades ended at the stop. The same trades without stop and target: average {pc(mean(only_time))} percent, worst {pc(min(only_time))}.")
        if r["unsure"]:
            says.append(f"In {r['unsure']} trades stop and target were touched in the same {k}. Nobody can say which came first, so they count as stopped.")
            if r["unsure"] > 0.1 * r["trades"]:
                m7 = ["weak", f"in {r['unsure']} of {r['trades']} trades nobody can say whether stop or target came first"]
        if r["average"] > 0 and mean(only_time) > 0 and r["average"] < 0.5 * mean(only_time):
            m7 = ["weak", "the stop or the target takes more than half of the win"]
    if r["ended"]:
        says.append(f"{r['ended']} trades ended because the name disappeared from the file, at its last price. In life that last price is often worse.")
    f.save("try", {**r, "separate_times": s.times, "break_even": even, "cost": cost, "nets": [round(t.net, 3) for t in s.trades][:5000]}, says, {7: m7, 8: m8})
    return says


def play_net(p, rule, t):
    made = play(p.rows[t.name], t.row, rule, len(p.times) - 1)
    return made[7] if made else None


# ------------------------------------------------------------------ 10 Could it be luck?
def luck(f):
    s = Study(f).enough()
    tries, ordinary = f.count_of_tries(), mean(x for v in s.outcomes.values() for x in v if x == x)
    says, level = [f"{len(s.trades)} trades, {s.times} separate times, average {pc(mean(t.net for t in s.trades))} percent after costs."], ordinary
    says.append(f"The same trade on any ordinary {s.p.step()}, any name: {pc(ordinary)} percent.")
    kind = " and ".join(f"({x})" for x in (f.value("when.if"), f.value("which.if")) if x)
    if kind:
        rows = s.reader.true_rows(kind)
        that = mean(s.outcomes[n][i] for n, v in rows.items() for i in v if s.outcomes[n][i] == s.outcomes[n][i])
        says.append(f"The same trade whenever your 'when' and 'which' are true, without the event: {pc(that)} percent.")
        level = max(level, that) if that == that else level
    error = usual_error(s.trades, s.hold)
    moved = luck_of.other_days(s.p, s.trades, s.outcomes, s.hold, level)
    c = luck_of.chance_of(s.trades, error, level, moved, s.hold)
    average, counted = mean(t.net for t in s.trades), min(1.0, c["chance"] * tries) if c["chance"] == c["chance"] else NAN
    if c["chance"] == c["chance"]:
        says += [f"That is {c['better']:.1f} times its own error better than ordinary. (Counted in its own error, because wild days have more luck in them.)",
                 f"Luck, first way: the same trades moved to {len(moved)} other times. {in_100(c['other_days'])} of them did as well.",
                 f"Luck, second way: from the error alone, without any effect, {in_100(c['own_error'])} do as well.",
                 f"The worse of the two counts: {in_100(c['chance'])}. You have tried {tries} rule{'s' if tries != 1 else ''}, and with more tries luck comes sooner: {in_100(counted)}."]
    says.append(f"With this many times, an average that is {pc(2.5 * error, False)} percent better than ordinary days can be told from luck. Yours is {pc(average - level)}.")
    counted_as = f"with all {tries} tries counted" if tries > 1 else "with one try"
    if s.times < LEAST:
        mark = ["cannot", f"only {s.times} separate times, {LEAST} are the least"]
    elif counted <= 0.05:
        mark = ["holds", f"luck alone does this in {in_100(counted)}, {counted_as}"]
    else:
        mark = ["fails", f"luck alone does this in {in_100(counted)}, {counted_as}. More than 5 in 100 is too many"]
    says.append(f"So: {mark[1]}.")
    f.save("luck", {**c, "tries": tries, "counted": counted, "average": average, "ordinary": level, "error": error, "moved": [round(x, 3) for x in moved], "smallest": 2.5 * error}, says, {10: mark})
    return says


def in_100(x):
    return "unknown" if x != x else "fewer than 1 in 1,000" if x < 0.001 else f"{100 * x:.1f} in 100" if x < 0.1 else f"{100 * x:.0f} in 100"


def doubts(f):
    """Everything that could make a good average worthless, one after the other."""
    s = Study(f).enough()
    trades, average, rows = s.trades, mean(t.net for t in s.trades), []

    def add(what, value, holds, note=""):
        rows.append([what, pc(value) if isinstance(value, float) else value, "holds" if holds else "breaks", note])
    if average <= 0:
        raise Refused(f"The average is {pc(average)} percent after costs. There is no win to doubt.")
    ranked = sorted(trades, key=lambda t: -t.net)
    cut = max(1, len(trades) // 50)
    add(f"without the best {cut} trade{'s' if cut > 1 else ''} (2 of 100)", v := mean(t.net for t in ranked[cut:]), v > 0)
    for what, key in ((f"without the best {s.p.step()}", lambda t: t.event), ("without the best name", lambda t: t.name), ("without the best year", lambda t: s.p.when(t.event)[:4])):
        sums = {}
        for t in trades:
            sums[key(t)] = sums.get(key(t), 0.0) + t.net
        if len(sums) > 1:
            best = max(sums, key=sums.get)
            add(what, v := mean(t.net for t in trades if key(t) != best), v > 0)
    late = make_late(s)
    if late:
        add("one step later than planned", v := mean(late), v > 0)
    if s.rule.cost:
        add("costs twice as high", v := average - s.rule.cost, v > 0)
    ended = [t for t in trades if t.why == "end"]
    if ended:
        add("names that disappeared lose 30 percent more", v := average - 30 * len(ended) / len(trades) * (-1 if s.rule.sell_first else 1), v > 0, "what studies assume since Shumway (1997) for shares that were taken off the list")
    changed = list(neighbours(s))
    good = sum(v > average / 2 for _, v in changed)
    if changed:
        worst = min(changed, key=lambda x: x[1])
        add("every number of the rule a fifth up and down", f"{good} of {len(changed)}", good >= 0.75 * len(changed), f"keep more than half of the win. The worst: {worst[0]} gives {pc(worst[1])}")
    how_many = sum(len(numbers(f.value(x + ".if"))) for x in ("event", "when", "which")) + 1 + bool(s.rule.stop) + bool(s.rule.target)
    add(f"{how_many} numbers in the rule for {s.times} separate times", f"{s.times / how_many:.0f} each", s.times >= 10 * how_many, "10 separate times for each number are the least")
    broken = [r[0] for r in rows if r[2] == "breaks"]
    says = [f"The average is {pc(average)} percent. What is left of it when you doubt it:", *table(["", "average", "", ""], rows)]
    mark = ["holds", f"{len(rows)} doubts, all of them hold"] if not broken else ["weak" if len(broken) == 1 else "fails", f"it breaks: {'; '.join(broken)}"]
    says.append(f"So: {mark[1]}.")
    f.save("doubts", {"rows": rows, "changed": [[a, b] for a, b in changed]}, says, {10: mark})
    return says


def make_late(s):
    """The same events, but you come one step too late."""
    out, end = [], len(s.p.times) - 1
    for t in s.trades:
        made = play(s.p.rows[t.name], t.row + 1, s.rule, end) if t.row + 1 < len(s.p.rows[t.name]) else None
        if made:
            out.append(made[7])
    return out


def neighbours(s):
    """The average of every rule that differs in one number only, a fifth up or down."""
    f, p = s.f, s.p
    for part in ("event", "when", "which"):
        text = f.value(part + ".if")
        for i, n in enumerate(numbers(text)):
            for share in (-0.2, 0.2):
                try:
                    other = turned(text, i, share)
                except IndexError:
                    continue
                if other.replace(" ", "") == text.replace(" ", ""):
                    continue
                whole = " and ".join(f"({x})" for x in (other if q == part else f.value(q + ".if") for q in ("event", "when", "which")) if x)
                trades = make(p, s.rule, s.reader.true_rows(whole))
                yield f"{part}: {other}", mean(t.net for t in trades) if trades else 0.0
    for name in ("steps", "stop", "target"):
        old = getattr(s.rule, name)
        for share in (-0.2, 0.2) if old else ():
            rule = Rule(f.page)
            new = max(1, round(old * (1 + share))) if name == "steps" else old * (1 + share)
            if name == "steps" and new == old:
                new = old + (1 if share > 0 else -1)
            if new < 1 and name == "steps":
                continue
            setattr(rule, name, new)
            trades = make(p, rule, s.hits)
            yield f"{'out after' if name == 'steps' else name} {new:g}", mean(t.net for t in trades) if trades else 0.0


# ------------------------------------------------------------------ 9 How much in each trade?   12 When do you stop using it?
def money_line(s):
    """The result line of the open part for one unit in each trade, with no more trades at once than allowed."""
    at_once = int(s.f.value("size.at_once"))
    if at_once < 1 or s.f.value("size.percent_of_money_per_trade") <= 0:
        raise Refused("Write under [size] how much of your money goes into one trade (percent_of_money_per_trade) and how many trades may be open at once (at_once).")
    taken = choose(s.trades, at_once, lambda t: hash_of(t.name, t.event))
    return taken, day_by_day(s.p, taken, s.rule)


def hash_of(name, k):
    """An order that knows nothing about the result, and is the same every time."""
    x = k + 1
    for ch in name:
        x = (x * 131 + ord(ch)) % 1_000_003
    return x


def size(f):
    s = Study(f).enough()
    taken, line = money_line(s)
    part, at_once = f.value("size.percent_of_money_per_trade") / 100, int(f.value("size.at_once"))
    allowed, wish = f.value("person.loss_percent"), f.value("person.worth_it_percent")
    years, average = s.p.years(), mean(t.net for t in taken)
    first = next((k for k, x in enumerate(line) if x), 0)
    line = line[first:]
    in_a_year = max(20, round(len(s.p.times) / max(years, 0.01)))
    a_year = sum(line) * part / max(years, 0.01)
    block = max(10, 2 * s.hold)
    less = sum(line) / len(line) / 2
    whole, half = luck_of.shuffled_years(line, block, in_a_year), luck_of.shuffled_years(line, block, in_a_year, less)
    if not whole:
        raise Refused("Too few steps to make up other years.")
    fall, fall_half = (part * share_of([d for _, d in x], 0.95) for x in (whole, half))
    says = [f"{100 * part:g} percent of your money in each trade, at most {at_once} at once: {len(taken)} of {len(s.trades)} trades could be taken.",
            f"In the open part that made {pc(a_year)} percent of your money a year. The deepest fall on the way was {pc(part * worst_fall(line), False)} percent.",
            "The past in a new order, a thousand made-up years:",
            *table(["", "in the middle", "a bad year (1 of 20)", "deepest fall (1 of 20 is deeper)"],
                   [[name, pc(part * middle([t for t, _ in x])), pc(part * share_of([t for t, _ in x], 0.05)), pc(part * share_of([d for _, d in x], 0.95), False)]
                    for name, x in (("all of it comes back", whole), ("half of it comes back", half))]),
            "Count on half. Of 97 rules from published studies, the win was 26 percent smaller in the years after the study's own prices, and 58 percent smaller once everybody could read about it (McLean and Pontiff, 2016)."]
    if part * at_once > 1:
        says.append(f"{at_once} trades of {100 * part:g} percent are more than all your money: you would trade with borrowed money.")
    mark = ["holds", f"half of it would give {pc(part * middle([t for t, _ in half]))} percent a year, with falls up to {pc(fall_half, False)}"]
    if allowed and fall_half > 0:
        most = 100 * part * allowed / fall_half
        says.append(f"You allow a loss of {allowed:g} percent. Up to {most:.1f} percent of your money in each trade, 95 of 100 years stay inside it."
                    + (f" But over {100 / at_once:g} percent with {at_once} at once you would trade with borrowed money." if most * at_once > 100 else ""))
        if fall_half > allowed:
            mark = ["fails", f"too large: falls of {pc(fall_half, False)} percent, you allow {allowed:g}. At most {most:.1f} percent in each trade"]
    elif not allowed:
        mark = ["weak", "you have not said how much may be lost (PERSON.toml)"]
    if wish and mark[0] == "holds" and part * middle([t for t, _ in half]) < wish:
        says.append(f"You wrote that {wish:g} percent a year would make it worth your time. This does not reach it.")
        mark = ["weak", f"it stays inside your loss, but half of it gives {pc(part * middle([t for t, _ in half]))} percent a year and you want {wish:g}"]
    f.save("size", {"taken": len(taken), "average": average, "a_year": a_year, "fall": fall, "fall_half": fall_half, "line": thin(line, part)}, says, {9: mark})
    return says


def thin(line, part, points=240):
    """The running sum in at most so many points, for the picture."""
    out, total, every = [], 0.0, max(1, len(line) // points)
    for i, x in enumerate(line):
        total += x * part
        if i % every == 0 or i == len(line) - 1:
            out.append(round(total, 3))
    return out


def stop(f):
    s = Study(f).enough()
    taken, _ = money_line(s)
    part, average = f.value("size.percent_of_money_per_trade") / 100, mean(t.net for t in taken)
    if average <= 0 or len({t.event for t in taken}) < LEAST:
        raise Refused("The past has too few times, or no win, so it cannot give a line.")
    lines = {n: part * luck_of.low_line(taken, n, average / 2) for n in (10, 20, 50, 100)}
    allowed = f.value("person.loss_percent")
    says = ["Even if only half of the past comes back, the result after so many trades is above this line in 95 of 100 cases. Under it, stop and look for the reason:",
            *table(["after", "stop below, percent of your money"], [[f"{n} trades", pc(max(v, -allowed) if allowed else v)] for n, v in lines.items()])]
    if allowed:
        says.append(f"And at any time when {allowed:g} percent of your money is gone. That is the line you set yourself.")
    f.save("stop", {"lines": lines}, says, {12: ["holds", f"stop when it is under {pc(max(lines[20], -allowed) if allowed else lines[20])} percent of your money after 20 trades"]})
    return says


# ------------------------------------------------------------------ 11 Does it hold on data nobody has seen?
def without_best(trades):
    """The average without the best 2 of 100 trades: one lucky trade must not set the line for the final test."""
    v = sorted(t.net for t in trades)
    return mean(v[:len(v) - max(1, len(v) // 50)])


def before_final(f):
    """What to expect of the closed part, said before anybody looks."""
    s, made, now_luck = Study(f), f.evidence("data")["result"], f.fresh("luck")["result"]
    average, level, share = now_luck["average"], now_luck["ordinary"], made["closed_steps"] / max(1, made["open_steps"])
    times, off, line = s.times * share, now_luck["error"] / math.sqrt(share), without_best(s.trades) / 2
    passes = 0.5 * math.erfc((level + 1.35 * off - level - 0.75 * (average - level)) / off / math.sqrt(2))
    says = [f"The closed part goes from {made['closed_first']} to {made['closed_last']}. In it I expect about {len(s.trades) * share:.0f} trades at {times:.0f} separate times.",
            "Written before the look:",
            f"- YES when the trades are better than ordinary {s.p.step()}s, luck alone does that in at most 10 in 100, and the average is {pc(line)} percent or more. That is half of the open part without its best 2 of 100 trades.",
            "- WEAKER when it is better than ordinary, but under that line.",
            f"- NOT DECIDED under {LEAST_CLOSED} separate times. NO for everything else.",
            f"If the effect is real and a quarter weaker than it looked, it shows in about {100 * passes:.0f} of 100 cases."]
    if times < LEAST_CLOSED:
        says.append("That is too few times to decide anything. Wait, and lock away newer prices too, before you open it.")
    elif passes < 0.5:
        says.append("A real effect would often stay hidden here. It is better to collect more prices first: the closed part can be opened only once.")
    return says, line


def final(f, yes):
    from .map import QUESTIONS, state
    if f.evidence("final"):
        raise Refused(f"The closed part was opened on {f.evidence('final')['made']}. It cannot be opened a second time.")
    s = state(f)
    missing = [str(q) for q in QUESTIONS if q != 11 and s[q][0] in ("open", "open again")]
    if missing:
        raise Refused(f"Before the closed part is opened, every other question needs an answer that fits the rule of now. Still open: {', '.join(missing)}.")
    if f.fresh("luck")["marks"]["10"][0] != "holds":
        raise Refused("What was found in the open part can be luck already. Opening the closed part would only use it up.")
    says, line = before_final(f)
    says += [f"A weak spot: {QUESTIONS[q]} {s[q][2]}." for q in QUESTIONS if q != 11 and s[q][0] in ("weak", "fails", "cannot")]
    if not yes:
        return says + ['To open it: python3 guide.py final <folder> --yes "the words with which the person said yes"']
    plan = list(says)
    f.save("final", {"yes": yes, "plan": plan, "opened": now(), "verdict": "NOT DECIDED", "reason": "opened, but the program did not finish"}, plan, {11: ["cannot", "opened, but the program did not finish"]})
    start, open_average = f.evidence("data")["result"]["open_steps"], f.fresh("luck")["result"]["average"]
    s = Study(f, f.all_prices(), not_before=start)
    r, c = summary(s.trades), {}
    if len(s.trades) < 3:
        verdict, reason = "NOT DECIDED", f"only {len(s.trades)} trades in the closed part"
    else:
        level = mean(x for n, rows in s.p.rows.items() for k, x in zip(rows.at, s.outcomes[n]) if k >= start and x == x)
        error = usual_error(s.trades, s.hold)
        c = luck_of.chance_of(s.trades, error, level, luck_of.other_days(s.p, s.trades, s.outcomes, s.hold, level, first=start), s.hold)
        c.update(ordinary=level, error=error)
        says += ["", f"Closed part: {r['trades']} trades at {s.times} separate times. Average {pc(r['average'])} percent after costs, the open part had {pc(open_average)}. An ordinary {s.p.step()}: {pc(level)}.",
                 f"Luck alone does this in {in_100(c['chance'])}."]
        after_all = f"{pc(r['average'])} percent for each trade on prices nobody had seen"
        if s.times < LEAST_CLOSED:
            verdict, reason = "NOT DECIDED", f"only {s.times} separate times, {LEAST_CLOSED} are the least"
        elif r["average"] <= 0 or not c["chance"] <= 0.10:
            verdict, reason = "NO", after_all + (f", and luck alone does this in {in_100(c['chance'])}" if r["average"] > 0 else "")
        elif r["average"] < line:
            verdict, reason = "WEAKER", after_all + f", less than half of what it was ({pc(open_average)})"
        else:
            verdict, reason = "YES", after_all
    says.append(f"{verdict}: {reason}.")
    says += {"YES": ["YES means: it was not only luck and not only the past. It does not mean that it goes on. Start on paper, then small, and keep the line at which you stop."],
             "WEAKER": ["There is something, but not what you planned with. Ask question 9 again with this smaller number before you think of money, and start on paper."]}.get(verdict, [])
    f.save("final", {"yes": yes, "plan": plan, "opened": now(), "line": line, "verdict": verdict, "reason": reason, **{k: r[k] for k in ("trades", "average", "middle", "won_in_100", "worst")},
                     "separate_times": s.times, **c}, says, {11: [{"YES": "holds", "WEAKER": "weak", "NO": "fails"}.get(verdict, "cannot"), f"{verdict}: {reason}"]})
    return says


# ------------------------------------------------------------------ what the data can do at all
def what_it_can(f):
    p, made = f.prices(), f.evidence("data")["result"]
    hold = int(f.value("person.hold_steps"))
    if hold < 1:
        raise Refused("Write in PERSON.toml how many steps you want to hold a trade (hold_steps).")
    answers, sizes = can(p, describe(p), hold, made["closed_steps"])
    from .map import QUESTIONS
    says = [f"What these prices can tell you, if you hold a trade for {hold} {p.step()}s:",
            *table(["", "", "", ""], [[k, QUESTIONS[k], answers[k][0], answers[k][1]] for k in answers])[1:], "",
            "The smallest average win of a trade that can be told from luck:",
            *table(["separate times it happens", "after ordinary steps", "after wild steps"], [[k, pc(a, False), pc(b, False)] for k, a, b in sizes]),
            "If you hope for less than that, more names do not help much. More time does, or a shorter holding time."]
    f.save("can", {"answers": answers, "sizes": sizes}, says, {})
    return says


# ------------------------------------------------------------------ afterwards, on paper
def since(f, p):
    """The finished rule on prices that are newer than the final test, against the line at which the person wanted to stop."""
    made, line = f.evidence("data")["result"], f.fresh("stop")
    if not f.evidence("final") or not line:
        raise Refused("This is for a rule that went through the final test and has a line at which you stop.")
    from .look import step_of
    s = Study(f, p, not_before=step_of(p, made["closed_last"]) + 1)
    part, last = f.value("size.percent_of_money_per_trade") / 100, len(p.times) - 1
    today = sorted(n for n, v in s.hits.items() if len(v) and p.rows[n].at[v[-1]] == last)
    says = [f"Newer than the final test: {len(s.trades)} finished trades, up to {p.when(last)}."]
    if s.trades:
        total = part * sum(t.net for t in s.trades)
        says.append(f"Together {pc(total)} percent of your money, {pc(mean(t.net for t in s.trades))} percent for each trade (before the final test it was {pc(f.fresh('luck')['result']['average'])}).")
        lines = {int(k): v for k, v in line["result"]["lines"].items()}
        near = min(lines, key=lambda n: abs(n - len(s.trades)))
        below = total < lines[near]
        says.append(f"Your line after about {near} trades is {pc(lines[near])} percent. " + ("You are UNDER it: stop, and look for the reason before the next trade." if below else "You are above it."))
    says.append(f"At the last {p.step()} ({p.when(last)}) the event happened in: {', '.join(today) if today else 'none of the names'}. On paper first.")
    return says
