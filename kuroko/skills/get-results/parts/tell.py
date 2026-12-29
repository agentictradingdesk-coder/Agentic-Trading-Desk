"""The answers in plain sentences, each with one picture. The three biggest come first."""
import random
from collections import Counter

from . import draw
from .chance import gap, scatter, sums
from .why import DAYS, MONTHS, cash, day, look, luck, span


def per(x):
    """of 100"""
    return f"{100 * x:.0f} of 100"


def many(k, one="trade", more="trades"):
    return f"{k:,} {one if k == 1 else more}"


class Tell:
    def __init__(self, trades, prices=None):
        self.L, self.w, self.asked, self.more = look(trades, prices)
        self.cur = self.L.cur
        self.each = self.cur == "%"                                          # nothing but percent in the file: then it is always one trade, on average

    def say(self, x, sign=False):
        return cash(x, self.cur, sign)

    def sum(self, x, k=None):
        """so much altogether, or so much for each trade when the file only knows percent"""
        return self.say(x / (k or self.w["trades"])) + " a trade" if self.each else self.say(x)

    def made(self, x, k=None):
        """'made $3,400' or 'lost $80'"""
        return f"{'made' if x >= 0 else 'lost'} {self.sum(abs(x), k)}"

    def sure(self, q):
        return f"Luck alone does this {luck(q['counted'])}."

    # ------------------------------------------------------------ the first sentence
    def head(self):
        w = self.w
        first = f"Your trades {self.made(w['net'])}."
        if any(q["ask"] == "too_good" and q["sure"] and q["places"] for q in self.more):
            return first, "But nobody gets prices like these."
        if w["fees"] > 0 and w["net"] < 0 < w["gross"]:
            return first, f"Without the fees they would have made {self.sum(w['gross'])}."
        if w["fees"] > 0 and w["net"] < 0:
            return first, f"{self.sum(w['fees'])} of that went to fees."
        if w["fees"] > 0:
            return first, f"Another {self.sum(w['fees'])} went to fees."
        return first, f"{per(w['won'])} made money."

    # ------------------------------------------------------------ groups
    def group(self, q):
        """a group that loses, or the other side of a group that wins"""
        L, w = self.L, self.w
        mine = q["net"] if q["diff"] < 0 else q["rest"]
        k = q["trades"] if q["diff"] < 0 else q["rest_trades"]
        rest, kr = w["net"] - mine, w["trades"] - k
        where = q["say"]
        if q["diff"] > 0:
            where = {"side": "when you bet on rising prices (long)", "after": "when the trade before was a winner", "half": f"until {day(L.when[len(L.ts) // 2])}"}.get(q["ask"])
            if not where:
                return None
        if mine >= 0:
            return None
        say = f"You lose {where}."
        if q["ask"] in ("size", "fast", "open", "nth", "row", "after", "side", "half"):
            say = {"size": "Your big trades lose the money.", "fast": "You lose when you jump straight back in after a loss.", "nth": "The more you trade in a day, the more you lose.",
                   "row": "You lose most when you are already losing.", "half": f"You lose {where}."}.get(q["ask"], say)
        named = {"size": f"{many(k)} of more than {q['short'].split('than ')[-1]}", "fast": f"{many(k)} begun within {q['short'].split(' after')[0]} of a loss", "row": f"{many(k)} came {q['say']}"}.get(q["ask"], f"{many(k)}")
        more = f"{named}{'' if q['ask'] in ('size', 'fast', 'row') else ' ' + where if q['ask'] in ('nth',) else ''} {self.made(mine, k)}. The other {kr:,} {self.made(rest, kr)}."
        return {"id": q["ask"], "say": say, "more": more, "sure": self.sure(q), "money": mine - k * rest / kr, "picture": self.picture(q), "inside": q["inside"] if q["diff"] < 0 else [not i for i in q["inside"]],
                "numbers": {"where": where, "trades": k, "result": mine, "others": kr, "result_of_the_others": rest, "chance": q["counted"]}}

    def by(self, kind):
        """all the trades, divided in one way: [(short name, [numbers of the trades])], and which of them are meant by the hour or the size"""
        L, n = self.L, len(self.L.ts)
        if kind == "hour":
            return [(str(h), [i for i in range(n) if L.when[i].hour == h]) for h in range(24)]
        if kind == "weekday":
            used = {t.weekday() for t in L.when}
            return [(DAYS[k][:3], [i for i in range(n) if L.when[i].weekday() == k]) for k in range(7) if k in used]
        if kind == "side":
            return [("rising (long)", [i for i in range(n) if L.ts[i].side != -1]), ("falling (short)", [i for i in range(n) if L.ts[i].side == -1])]
        if kind in ("name", "tag"):
            c = {}
            for i, t in enumerate(L.ts):
                c.setdefault(t.name if kind == "name" else t.group or "none", []).append(i)
            return sorted(c.items(), key=lambda x: sum(L.net[i] for i in x[1]))
        if kind == "size":
            order = sorted(range(n), key=lambda i: L.ts[i].size)
            return [(("smallest", "small", "middle", "big", "biggest")[k], order[k * n // 5:(k + 1) * n // 5]) for k in range(5)]
        if kind == "nth":
            return [(name, [i for i in range(n) if a <= L.nth[i] < b]) for name, a, b in (("1st", 1, 2), ("2nd", 2, 3), ("3rd, 4th", 3, 5), ("5 to 7", 5, 8), ("8 to 11", 8, 12), ("12 on", 12, 10 ** 9))]
        if kind in ("after", "row", "fast"):
            if kind == "fast":
                return [(name, [i for i in range(n) if L.after[i] and a <= L.wait[i] < b]) for name, a, b in (("5 min", 0, 5), ("15 min", 5, 15), ("30 min", 15, 30), ("1 hour", 30, 60), ("later", 60, 10 ** 9))]
            return [("after a win", [i for i in range(n) if L.row[i] == 0])] + [(f"{k} loss{'es' if k > 1 else ''}", [i for i in range(n) if L.row[i] == k]) for k in (1, 2, 3)] + [("4 or more", [i for i in range(n) if (L.row[i] or 0) > 3])]
        if kind == "run":
            order = sorted((i for i in range(n) if L.run[i] is not None), key=lambda i: L.run[i])
            return [(("much against", "against", "calm", "your way", "much your way")[k], order[k * len(order) // 5:(k + 1) * len(order) // 5]) for k in range(5)]
        if kind == "open":
            return [(name, [i for i in range(n) if L.open[i] is not None and a <= L.open[i] < b]) for name, a, b in (("none", 0, 1), ("1", 1, 2), ("2 or 3", 2, 4), ("4 or more", 4, 10 ** 9))]
        if kind in ("half", "month"):
            c = {}
            for i, t in enumerate(L.when):
                c.setdefault((t.year, t.month), []).append(i)
            return [(MONTHS[m - 1][:3], v) for (_, m), v in sorted(c.items())]
        return []

    def picture(self, q):
        L, cols, band = self.L, [], []
        kind = q["ask"]
        parts = self.by(kind)
        if kind in ("name", "tag") and len(parts) > 8:                       # the worst and the best, and the others together
            keep = parts[:5] + parts[-2:]
            parts = keep[:5] + [("others", [i for _, v in parts[5:-2] for i in v])] + keep[5:]
        for j, (name, v) in enumerate(parts):
            total = sum(L.net[i] for i in v)
            cols.append((name, total, f"{name if kind != 'hour' else f'{int(name):02d}:00'}: {many(len(v))}, {self.sum(total, max(1, len(v)))}"))
            hit = sum(q["inside"][i] for i in v)
            if v and (hit > 0.5 * len(v)) == (q["diff"] < 0):
                band.append(j)
        return draw.columns(cols, self.say, f"{q['say']}: " + "; ".join(c[2] for c in cols), band, {"hour": q["short"], "name": q["short"], "weekday": q["short"]}.get(kind, ""), 3 if kind == "hour" else 1)

    # ------------------------------------------------------------ the answers
    def answers(self):
        L, w, out = self.L, self.w, []
        facts = {q["ask"]: q for q in self.more}
        # groups that lose, the clearest first. A second one only counts when it is still there without the trades of the first
        taken, kinds = [False] * w["trades"], set()
        for q in sorted((q for q in self.asked if q["sure"]), key=lambda q: q["p"]):
            family = {"row": "after", "fast": "after", "after": "after"}.get(q["ask"], q["ask"])
            if family in kinds and family != "name":
                continue
            if not self.still(q, taken):
                q["same"] = True
                continue
            a = self.group(q)
            if a:
                out.append(a)
                kinds.add(family)
                taken = [x or y for x, y in zip(taken, a["inside"])]
        s = facts.get("sizes")
        if s and s["sure"] and s["net"] < 0:
            out = [a for a in out if a["id"] != "size"]
            out.append({"id": "sizes", "say": "You bet big at the wrong moments.", "more": f"With the same size in every trade you would have {self.made(s['equal'])}. With your sizes you {self.made(w['net'])}.", "sure": self.sure(s), "money": s["net"],
                        "picture": draw.bars([("The same size every time", s["equal"], self.say(s["equal"], True), None), ("Your sizes", w["net"], self.say(w["net"], True), None)], self.say, "The same size every time against your sizes"),
                        "numbers": {"with_the_same_size": s["equal"], "with_your_sizes": w["net"], "chance": s["counted"]}})
        a = facts.get("added")
        if a and a["sure"] and a["net"] < 0:
            out.append({"id": "added", "say": f"Buying more while it goes against you costs {self.say(-a['net'])}.", "more": f"You did it in {many(a['trades'])}. What you bought first {self.made(a['first'])}, what you added {self.made(a['net'])}.", "sure": self.sure(a), "money": a["net"],
                        "picture": draw.bars([("What you bought first", a["first"], self.say(a["first"], True), None), ("What you added", a["net"], self.say(a["net"], True), None)], self.say, "What you bought first against what you added"),
                        "numbers": {"trades": a["trades"], "first": a["first"], "added": a["net"], "chance": a["counted"]}})
        b = facts.get("big")
        if b and b["sure"] and b["down"] and b["net"] < 0:
            other = w["trades"] - b["lost"]
            out.append({"id": "big", "say": f"{b['lost']} big losses {'eat everything' if b['rest'] > 0 and w['net'] < 0 else 'cost the most'}.",
                        "more": f"They cost {self.sum(-b['net'], b['lost'])}. All the other {other:,} trades {self.made(b['rest'], other)}." + (f" You win {self.say(w['win'])} when you win and lose {self.say(w['loss'])} when you lose." if w["loss"] > 1.2 * w["win"] > 0 else ""),
                        "sure": f"Of your {b['of']} biggest results {b['lost']} are losses. " + self.sure(b), "money": b["net"] * 0.5,
                        "picture": draw.pile(L.net, set(b["which"]), self.say, "All trades from the worst to the best", mark_words=f"{b['lost']} big losses"), "numbers": {"big_losses": b["lost"], "cost": b["net"], "all_the_others": b["rest"], "chance": b["counted"]}})
        if w["fees"] > 0.02 * abs(w["gross"]):
            if w["net"] < 0 < w["gross"]:
                say, more = "The fees take more than you earn.", f"Before fees your trades made {self.sum(w['gross'])}. The fees were {self.sum(w['fees'])}."
            elif w["net"] >= 0:
                say, more = f"Fees take {100 * w['fees'] / w['gross']:.0f} of every 100 you make.", f"Before fees your trades made {self.sum(w['gross'])}. The fees were {self.sum(w['fees'])}."
            else:
                say, more = f"{100 * w['fees'] / -w['net']:.0f} of every 100 you lose are fees.", f"Your trades lost {self.sum(-w['gross'])} before fees, and {self.sum(w['fees'])} more in fees."
            if w["size"]:
                more += f" One trade costs {100 * w['fees'] / w['size']:.2g}% of its size."
            out.append({"id": "fees", "say": say, "more": more, "sure": "This is counted, not guessed.", "money": -w["fees"],
                        "picture": draw.bars([("Before fees", w["gross"], self.say(w["gross"], True), None), ("Fees", -w["fees"], self.say(-w["fees"]), None), ("What is left", w["net"], self.say(w["net"], True), draw.INK)], self.say, "Before fees, fees, and what is left"),
                        "numbers": {"before_fees": w["gross"], "fees": w["fees"], "after_fees": w["net"]}})
        g = facts.get("too_good")
        if g and g["sure"] and g["places"]:
            low = {"in": "buys at the lowest" if sum(t.side != -1 for t in L.ts) > 0.5 * w["trades"] else "sells at the highest", "out": "sells at the highest" if sum(t.side != -1 for t in L.ts) > 0.5 * w["trades"] else "buys back at the lowest"}
            words = " and ".join(low[k] for k in g["places"])
            left = g["at_middle"]
            out.append({"id": "too_good", "say": f"It {words} price of the day.", "more": "Nobody knows that price before the day is over." + (f" With the middle price of each day your trades would have {self.made(left)}, not {self.made(w['net']).split(' ', 1)[1 if (left >= 0) == (w['net'] >= 0) else 0]}." if left is not None else ""), "sure": self.sure(g), "money": -abs(w["net"] - (left or 0)) - abs(w["net"]),
                        "picture": draw.bars([("As it stands in your file", w["net"], self.say(w["net"], True), None), ("With the middle price of the day", left, self.say(left, True), None)], self.say, "The result in the file, and with the middle price of each day") if left is not None else "", "numbers": {"places": g["places"], "in_the_file": w["net"], "with_the_middle_price": left, "chance": g["counted"]}})
        out.sort(key=lambda a: a["money"])
        q = facts.get("time_stop")
        if q and q["sure"] and abs(q["net"]) > 0.05 * abs(w["net"]):
            would = w["net"] + q["net"]
            m = span(q["minutes"])
            if q["net"] > 0:
                out.append({"id": "time_stop", "say": "You wait too long.", "more": f"A winner is over after {m}. {many(q['trades'])} ran longer. Closed at that moment, all your trades together would have {self.made(would)}, not {self.sum(w['net'])}.", "sure": self.sure(q), "money": -q["net"],
                            "picture": draw.bars([("As it was", w["net"], self.say(w["net"], True), None), (f"Closed after {m} at the latest", would, self.say(would, True), None)], self.say, "Your result, and the result with an earlier end"), "numbers": {"minutes": q["minutes"], "as_it_was": w["net"], "closed_earlier": would, "chance": q["counted"]}})
        for ask_, word in (("later_win", "winners"), ("later_loss", "losers")):
            q = facts.get(ask_)
            if q and q["sure"] and q["net"] > 0.05 * abs(w["net"]):
                m = span(q["minutes"])
                out.append({"id": ask_, "say": f"You close {word} too early.", "more": f"In the {m} after you closed, the price went on your way. {many(q['trades'])} would have brought {self.say(q['net'])} more.", "sure": self.sure(q), "money": -q["net"],
                            "picture": draw.bars([("What you took", sum(x for x in L.net if (x > 0) == (word == "winners")), self.say(sum(x for x in L.net if (x > 0) == (word == "winners")), True), None), (f"What came in the next {m}", q["net"], self.say(q["net"], True), None)], self.say, "What you took and what came after"),
                            "numbers": {"minutes": q["minutes"], "more": q["net"], "chance": q["counted"]}})
        out.sort(key=lambda a: a["money"])
        rest = []
        if not w["fees"] and w["gross"] > 0 and w["size"] and w["trades"] >= 30:
            unreal = next((a for a in out if a["id"] == "too_good" and a["numbers"]["with_the_middle_price"] is not None), None)
            made = unreal["numbers"]["with_the_middle_price"] if unreal else w["gross"]
            room = 100 * made / w["size"]
            if room > 0.005:
                rest.append({"id": "room", "say": f"Nothing is left when a trade costs more than {room:.2g}%.", "more": "Your file does not say any fees. " + ("This is counted with the middle price of each day: at" if unreal else "At") + f" {room:.2g}% of the size, for buying and selling together, they take everything.", "sure": "This is counted, not guessed.", "money": 0,
                             "picture": draw.bars([("Without fees", made, self.say(made, True), None)] + [(f"At {c:g}% a trade", made - c / 100 * w["size"], self.say(made - c / 100 * w["size"], True), None) for c in (0.05, 0.1, 0.2)], self.say, "What is left with fees", high=2), "numbers": {"nothing_left_at_percent": room}})
        top = sorted(L.net, reverse=True)
        k = next((k for k in range(1, len(top)) if sum(top[:k]) >= w["net"]), 0) if w["net"] > 0 else 0
        if w["trades"] >= 50 and 0 < k <= max(3, 0.02 * w["trades"]):
            line = top[k - 1]
            rest.append({"id": "few", "say": f"{'One trade makes' if k == 1 else f'{k} trades make'} all the profit.", "more": f"Without {'it' if k == 1 else 'them'} the other {w['trades'] - k:,} {self.made(w['net'] - sum(top[:k]), w['trades'] - k)}.", "sure": "This is counted, not guessed.", "money": 0,
                         "picture": draw.bars([(f"The best {k}" if k > 1 else "The best one", sum(top[:k]), self.say(sum(top[:k]), True), None), (f"The other {w['trades'] - k:,}", w["net"] - sum(top[:k]), self.say(w["net"] - sum(top[:k]), True), None)], self.say, "The best trades against all the others"), "numbers": {"trades": k, "made": sum(top[:k]), "from": line}})
        if w["p_gross"] > 0.1 and w["blocks"] >= 5 and not any(a["id"] in ("name", "hour", "weekday", "side", "tag") for a in out[:2]):
            rest.append(self.toss())
        ratio = w["loss"] / w["win"] if w["win"] else 0
        if w["won"] >= 0.55 and ratio >= 1.3 and w["net"] < 0 and not any(a["id"] == "big" for a in out):
            rest.append({"id": "win_loss", "say": f"You win {per(w['won'])} trades, and still lose.", "more": f"A winner makes {self.say(w['win'])}, a loser costs {self.say(w['loss'])}. One loss eats {ratio:.1f} wins.", "sure": "This is counted, not guessed.", "money": 0,
                         "picture": draw.bars([("A usual winner", w["win"], self.say(w["win"], True), None), ("A usual loser", -w["loss"], self.say(-w["loss"]), None)], self.say, "A usual winner against a usual loser"), "numbers": {"won_of_100": 100 * w["won"], "winner": w["win"], "loser": -w["loss"]}})
        h = facts.get("waiting")
        if h and h["sure"] and h["losers"] > 1.4 * h["winners"]:
            rest.append({"id": "waiting", "say": f"You keep losers {h['losers'] / h['winners']:.1f} times as long as winners.", "more": f"A winner is over after {span(h['winners'])}, a loser after {span(h['losers'])}.", "sure": self.sure(h), "money": 0,
                         "picture": draw.bars([("Winners", h["winners"], span(h["winners"]), draw.BLUE), ("Losers", h["losers"], span(h["losers"]), draw.RED)], lambda x: span(x), "How long winners and losers are kept"), "numbers": {"winners_minutes": h["winners"], "losers_minutes": h["losers"], "chance": h["counted"]}})
        g = facts.get("bigger")
        if g and g["sure"] and g["times"] > 1.1:
            rest.append({"id": "bigger", "say": f"After a loss you bet {g['times']:.1f} times as much.", "more": "That is how one bad trade becomes a bad day.", "sure": self.sure(g), "money": 0, "picture": draw.bars([("After a win", 1.0, "1 time", draw.INK), ("After a loss", g["times"], f"{g['times']:.1f} times", draw.RED)], self.say, "Size after a win and after a loss", note=False),
                         "numbers": {"times": g["times"], "chance": g["counted"]}})
        if not any(a["id"] in ("name", "hour", "weekday", "side", "size", "sizes", "nth", "after", "row", "fast", "open", "tag", "half", "added") for a in out):
            rest.append(self.nothing())
        s = w["stretch"]
        if w["net"] < 0 and s["lost"] > 0.6 * -w["net"] and (s["to"] - s["from"]) < 0.25 * (w["last"] - w["first"]) and w["trades"] > 40:
            rest.append({"id": "stretch", "say": f"Most of it went between {day(s['from'], False)} and {day(s['to'], False)}.", "more": f"{many(s['trades'])} in a row lost {self.sum(s['lost'], s['trades'])}.", "sure": "This is counted, not guessed.", "money": 0, "picture": "", "numbers": {"from": str(s["from"]), "to": str(s["to"]), "lost": s["lost"]}})
        return out + rest, self.good(taken)

    def still(self, q, taken):
        """is it still there without the trades that were already named? Otherwise it is the same thing with another name"""
        if not any(taken):
            return True
        L = self.L
        left = [i for i in range(self.w["trades"]) if not taken[i]]
        ins = [i for i in left if q["inside"][i]]
        y = [L.net[i] for i in left]
        if len(ins) < 8 or len(ins) == len(left):
            return False
        diff, p = gap(sums((L.net[i] for i in ins), (L.block[i] for i in ins)), sums(y, [L.block[i] for i in left]), scatter(y))
        return p * max(4, sum(o["weight"] for o in self.asked if o["ask"] == q["ask"])) < 0.05 and diff * q["diff"] > 0

    def toss(self):
        """the same trades, but heads or tails says whether a day was good"""
        L, w = self.L, self.w
        r, by = random.Random(7), [s for _, s in sums(L.gross, L.block).values()]
        runs = [sum(s if r.random() < 0.5 else -s for s in by) for _ in range(2000)]
        share = sum(x >= w["gross"] for x in runs) / len(runs) if w["gross"] >= 0 else sum(x <= w["gross"] for x in runs) / len(runs)
        words = "Before fees" if w["fees"] else "So far"
        k = w["trades"] if self.each else 1
        return {"id": "toss", "say": f"{words} it is like tossing a coin.", "more": f"{words} your trades {self.made(w['gross'])}. Of 100 people who toss a coin, {100 * share:.0f} get {'that or more' if w['gross'] >= 0 else 'that or less'}.", "sure": "Counted with 2,000 made-up traders who had your trades and no idea.", "money": 0,
                "picture": draw.tosses([x / k for x in runs[:200]], w["gross"] / k, self.say, "Two hundred traders who toss a coin, and you"), "numbers": {"before_fees": w["gross"], "coin_tossers_as_good_of_100": 100 * share}}

    def nothing(self):
        what = {"name": "coin or share", "hour": "hour", "weekday": "weekday", "side": "long or short", "size": "size", "after": "after a loss", "tag": "kind of trade"}
        got = [v for k, v in what.items() if any(q["ask"] == k for q in self.asked)]
        return {"id": "nothing", "say": "It is not one hour, one name or one kind of trade." if "hour" in got else "It is not one name or one kind of trade.", "more": f"I asked {self.w['questions']} questions: {', '.join(got)} and more. Nothing stands out more than luck would make it.", "sure": "A small effect can still hide. More trades would show it.", "money": 0,
                "picture": self.small(), "numbers": {"questions": self.w["questions"]}}

    def small(self):
        kind = "name" if len({t.name for t in self.L.ts}) > 1 else "weekday"
        parts = self.by(kind)
        if len(parts) > 8:
            parts = parts[:4] + [("others", [i for _, v in parts[4:-3] for i in v])] + parts[-3:]
        cols = [(n, sum(self.L.net[i] for i in v), f"{n}: {many(len(v))}, {self.sum(sum(self.L.net[i] for i in v), max(1, len(v)))}") for n, v in parts if v]
        return draw.columns(cols, self.say, "By " + ("name" if kind == "name" else "weekday") + ": " + "; ".join(c[2] for c in cols))

    def good(self, taken):
        """where the money comes in"""
        best = [q for q in self.asked if q["sure"] and q["diff"] > 0 and q["net"] > 0 and q["ask"] not in ("half",) and self.still(q, taken)]
        if not best:
            return None
        q = min(best, key=lambda q: q["p"])
        return {"id": "good_" + q["ask"], "say": f"You make money {q['say']}.", "more": f"{many(q['trades'])} made {self.sum(q['net'], q['trades'])}. The other {q['rest_trades']:,} {self.made(q['rest'], q['rest_trades'])}.", "sure": self.sure(q), "picture": self.picture(dict(q, diff=-1)), "money": q["net"],
                "numbers": {"where": q["say"], "trades": q["trades"], "result": q["net"], "result_of_the_others": q["rest"], "chance": q["counted"]}}

    # ------------------------------------------------------------ the line at the top
    def money(self):
        L, by, order = self.L, {}, []
        few = len(L.ts) <= 90
        for i, t in enumerate(L.ts):
            when = t.t_out or t.t_in
            by.setdefault((when, i) if few else when.replace(hour=0, minute=0, second=0, microsecond=0), []).append(i)
        for k in sorted(by):
            order.append((k[0] if few else k, by[k]))
        while len(order) > 260:                                              # too many days for one line: put neighbours together
            order = [(b[0], a[1] + b[1]) for a, b in zip(order[::2], order[1::2])] + (order[-1:] if len(order) % 2 else [])
        net, gross, a, b = [], [], 0.0, 0.0
        for t, v in order:
            x, g = sum(L.net[i] for i in v), sum(L.gross[i] for i in v)
            a, b = a + x, b + g
            net.append((t, a, x))
            gross.append((t, b, g))
        s, w = self.w["stretch"], self.w
        band = None
        if s["lost"] > 0.3 * max(abs(w["net"]), 1e-9) and (s["to"] - s["from"]) < 0.6 * (w["last"] - w["first"]):
            band = (s["from"], s["to"], f"worst stretch: {self.say(-s['lost'])}")
        with_fees = gross if L.fees else None
        words = ("after fees", "before fees") if L.fees else ("all together", "")
        when = lambda t: day(t, w["first"].year != w["last"].year)
        label = f"Your money over time, from {day(w['first'])} to {day(w['last'])}: {self.say(w['net'])}"
        return "".join(draw.line(net, with_fees, self.say, when, label, wide, high, band, words) for wide, high in ((1000, 300), (360, 240))) if len(net) > 1 else ""

    def table(self):
        """what was asked, and what came out: for somebody who wants to see it all"""
        names = {"name": "Which coin or share", "side": "Rising or falling (long or short)", "hour": "Hour of the day", "weekday": "Weekday", "size": "Size of the trade", "nth": "First or tenth trade of the day", "after": "After a loss", "row": "After several losses", "fast": "How soon after a loss",
                 "open": "Other trades open", "run": "What the price did just before", "tag": "Your own marks", "month": "Month"}
        out, L = [], self.L
        for kind, title in names.items():
            if kind != "month" and not any(q["ask"] == kind for q in self.asked):
                continue
            rows = [(n, len(v), sum(L.net[i] for i in v), sum(L.net[i] > 0 for i in v)) for n, v in self.by(kind) if v]
            if len(rows) < 2:
                continue
            hit = [q for q in self.asked if q["ask"] == kind and q["sure"]]
            new = [q for q in hit if not q.get("same")]
            out.append((title, "how it went" if kind == "month" else "stands out: " + min(new, key=lambda q: q["p"])["short"] if new else "the same trades as above" if hit else "nothing stands out", rows[:40]))
        return out


def counts(c: Counter):
    return [f"{v:,} {'row' if v == 1 else 'rows'} left out: {k}" for k, v in c.most_common() if v]
