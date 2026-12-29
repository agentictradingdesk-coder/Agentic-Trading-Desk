"""What goes on the page, for each kind of file. Every function gives (what the page shows, what stands in results.json)."""
from collections import Counter

from . import books, costs, draw, holdings, repeat
from .chance import holm
from .page import card, listed, rows, two_sided
from .tell import Tell, counts
from .what import Trade, pair_of
from .why import Look, ask, cash, day, luck

END = "This is about the past, and it is no advice. Made with Kuroko, a free add-on for Claude: kurokolab.com"
NAMES = {"time": "day", "time_in": "way in", "time_out": "way out", "clock": "time", "symbol": "name", "qty": "how many", "price": "price", "price_in": "price in", "price_out": "price out", "pnl": "result", "fee": "fees", "side": "buy or sell",
         "money": "amount", "close": "price", "group": "your marks", "decided": "price when you decided", "wanted": "how many you wanted", "got": "how many you got", "share": "share", "value": "value", "text": "text", "volume": "volume", "after": "price afterwards"}


def used(d):
    out = []
    for s in d.sources:
        cols = ", ".join(f"{NAMES[k]} = {v}" for k, v in s["columns"].items() if k in NAMES)
        out.append((f"{s['file']}: {s['kind']}, {s['rows']:,} rows", cols))
    return out


def left_out(d):
    """what stands once at the end of the page, for all kinds of files"""
    more = [(f"{a['file']} and {b['file']} are the same trades too", f"{r['exact']:,} lines fit at once.") for a, b, r in d.twins[1:]]
    return more + [(x, "") for x in counts(d.left)] + [(f"{n}: {why}", "") for n, why in d.unused if why != "not needed"] + [(x, "") for x in d.doubts]


def round_sum(x):
    """126,101,728 is 126 million"""
    for n, word in ((1e9, "billion"), (1e6, "million")):
        if x >= n:
            return f"{x / n:.3g} {word}"
    return f"{x:,.0f}"


def num(x):
    """1,031,200 and 0.125, and never 1.03e+06"""
    return f"{x:,.0f}" if x == int(x) or abs(x) >= 1e5 else f"{x:,.6g}"


def numbered(cards, first=1):
    """the same words about how sure it is stand on the page only once"""
    out, seen = "", set()
    for k, a in enumerate(cards, first):
        out += card(dict(a, sure="" if a.get("sure") in seen else a.get("sure")), str(k))
        seen.add(a.get("sure"))
    return out


# ---------------------------------------------------------------- trades
def short_names(trades):
    """BTCUSDT and SOLUSDT are called BTC and SOL, when nothing gets mixed up by it"""
    names = {t.name for t in trades}
    parts = {n: pair_of(n) for n in names}
    if len({b for b, _ in parts.values()}) == len(names) and sum(bool(q) for _, q in parts.values()) > 0.7 * len(names):
        for t in trades:
            t.name = parts[t.name][0]


def trades(d):
    short_names(d.trades)
    t = Tell(d.trades, d.prices)
    w, L = t.w, t.L
    answers, good = t.answers()
    head, lead = t.head()
    if w["trades"] < 30:
        lead += f" These are only {w['trades']} trades, too few to say why."
        answers, good = [a for a in answers if a["id"] == "fees"], None
    left = []
    if d.still:
        names = sorted({pair_of(o.name)[0] for o in d.still})
        left.append((f"{len(d.still)} {'trade is' if len(d.still) == 1 else 'trades are'} still open: {', '.join(names[:6])}{' and more' if len(names) > 6 else ''}", "They are not in the result yet."))
    left += [(f"{k:,} trades in {c}: {cash(s, c, True)}", "They are not added up with the others, because the file has no exchange rate.") for c, (k, s) in L.others.items()]
    left += [(n, "") for n in d.notes if n.startswith("'") or "fees were paid" in n or "taken as they stand" in n]
    if "fees from prices" in d.notes:
        left.append(("No column says what you paid in fees", "I counted them from the difference between the prices and your results."))
    elif "no fees" in d.notes and not w["fees"]:
        left.append(("Your file does not say what you paid in fees", "So the results are before fees, or the fees are already in them."))
    if L.fit:
        left.append((L.fit, ""))
    if not L.clock:
        left.append(("Your file has days, and no time of day", "So the hour, and what you do right after a loss, cannot be looked at."))
    more = [] if d.prices else ["Here is a file with prices. Do I close too early?"]
    more += ["Show me only the evenings" if L.clock else "Show me only the Fridays", "Which three trades should I look at again?", "Is it better since March?"]
    unreal = bool(answers) and answers[0]["id"] == "too_good"
    parts = [("What is wrong with it" if unreal else "Where the money goes" if w["net"] < 0 else "Where you lose money", numbered(answers[:3])), ("Where the money comes in", card(good) if good else ""), ("Also worth knowing", "".join(card(a) for a in answers[3:6])),
             ("Everything I looked at", ('<p class="when">' + f"{w['questions']} questions. Who asks many questions finds something by luck, so all of them are counted above.</p>" if w["trades"] >= 30 else "") + rows(t.table(), t.say))]
    when = f"{w['trades']:,} trades, {day(w['first'])} to {day(w['last'])}" + (f", {w['names']} names" if w["names"] > 1 else "") + f". {100 * w['won']:.0f} of 100 made money."
    res = {"about": "trades", "headline": head, "second_line": lead, "money_is_in": L.cur, "totals": {k: v for k, v in w.items() if k not in ("p_net", "p_gross", "stretch", "blocks", "unit")}, "answers": answers, "where_money_comes_in": good,
           "worst_stretch": {k: v for k, v in w["stretch"].items() if k in ("from", "to", "lost", "trades")},
           "asked": [{"question": q["say"], "trades": q["trades"], "result": q["net"], "result_of_the_others": q["rest"], "stands_out": q["sure"], "luck": q["counted"]} for q in sorted(t.asked, key=lambda q: q["p"])[:25]]}
    return {"head": head, "lead": lead, "when": when, "picture": t.money(), "parts": parts, "left": left, "next": more}, res, L


# ---------------------------------------------------------------- two lists of the same trades
def two_lists(one, two, r):
    na, a, nb, b = one["file"], one["fills"], two["file"], two["fills"]
    cur = next((f.cur for f in a + b if f.cur), "")
    say = lambda x, sign=False: cash(x, cur, sign)
    fine = [c for c in r["cases"] if all(w in books.FINE for w in c["what"].split(" + "))]
    bad = sorted((c for c in r["cases"] if c not in fine), key=lambda c: -abs(c["money"]))
    named = sum(c["money"] for c in bad)

    def words(c):
        x = (c["ours"] or c["theirs"])[0]
        what = f"{'bought' if x.sign > 0 else 'sold'} {num(x.units)} {x.was} at {num(x.price)} on {day(x.day)}"
        if c["what"] == "booked twice":
            return f"{what}: stands twice in {na if c['ours'] else nb}"
        if c["what"] == "only in one list":
            return f"{what}: only in {na if c['ours'] else nb}"
        y = c["theirs"][0]
        if c["what"] == "wrong side":
            return f"{what} in {na}, and {'bought' if y.sign > 0 else 'sold'} in {nb}"
        return f"{what} in {na}, but {num(y.units)} at {num(y.price)} in {nb}"
    big = lambda x: x[:1].upper() + x[1:]
    kinds = Counter(w for c in fine for w in c["what"].split(" + "))
    n = len(bad)
    head = f"{n} real mistake{'' if n == 1 else 's'}." if n else "The two lists agree."
    lead = f"The two lists are {say(abs(r['whole']))} apart, and {'this mistake explains' if n == 1 else f'these {n} explain'} it." if n else "Everything that looks different is only written another way."
    if n and abs(r["whole"] - named) > max(1, 0.001 * abs(r["whole"])):
        lead = f"The two lists are {say(abs(r['whole']))} apart. The mistakes explain {say(abs(named))} of it."
    answers = [{"id": "mistake", "say": big(words(c)) + ".", "more": f"It moves your account by {say(abs(c['money']))}.", "sure": "", "money": -abs(c["money"]), "picture": "", "numbers": {"what": c["what"], "money": c["money"]}} for c in bad]
    fits = r["exact"]
    pic = draw.bars([("Fits line by line", fits, f"{fits:,}", draw.BLUE), ("Only written another way", len(fine), f"{len(fine):,}", draw.SOFT), ("Real mistakes", n, f"{n:,}", draw.RED)], lambda x: f"{x:g} line{'' if x == 1 else 's'}", "How the lines of the two lists fit")
    items = [(big(words(c)), c["what"], say(abs(c["money"]))) for c in bad]
    kinds_, left = ", ".join(f"{v:,} {k}" for k, v in kinds.most_common()), []
    if r["fees"] and not all(r["fees"]):
        without, other = (na, nb) if not r["fees"][0] else (nb, na)
        left.append((f"{without} does not say any fees", f"In {other} they are {say(max(r['fees']))}. I compared the two without them." if any(r["fees"]) else ""))
    elif r["fees"]:
        more = r["fees"][1] - r["fees"][0]
        answers.append({"id": "fees", "say": f"{nb if more > 0 else na} has {say(abs(more))} more in fees.", "more": f"{na} says {say(r['fees'][0])}, {nb} says {say(r['fees'][1])}. All the rest I compared without fees.", "sure": "", "money": -abs(more), "picture": "", "numbers": {"fees": r["fees"]}})
        items.append((answers[-1]["say"], answers[-1]["more"], say(abs(more))))
    if any(r["outside"]):
        left.append((f"I compared only the days that stand in both, {day(r['days'][0])} to {day(r['days'][1])}", f"{sum(r['outside']):,} lines are before or after that."))
    first = {"say": f"{fits:,} lines fit at once." + (f" {len(fine):,} are only written another way." if fine else ""), "more": kinds_[:1].upper() + kinds_[1:] + "." if kinds_ else "", "picture": pic}
    parts = [("The mistakes, the biggest first" if n else "What is not the same" if items else "", two_sided(items, True)), ("Everything else fits", card(first))]
    res = {"about": "two lists of the same trades", "headline": head, "second_line": lead, "mistakes": n, "fits": fits, "only_written_another_way": dict(kinds), "apart": r["whole"], "mistakes_explain": named, "answers": answers}
    return {"head": head, "lead": lead, "when": f"{na}: {r['ours']:,} lines. {nb}: {r['theirs']:,} lines.", "picture": "", "parts": parts, "left": left, "next": ["Write a short mail to my broker about these mistakes" if n else "Which lines were written another way?"]}, res, r["cases"]


def case_row(c):
    """one difference for differences.csv"""
    line = lambda v: "; ".join(f"{x.day} {'buy' if x.sign > 0 else 'sell'} {x.units:g} {x.was} at {x.price:g}" for x in v)
    x = (c["ours"] or c["theirs"])[0]
    return c["what"], x.day, x.name, line(c["ours"]), line(c["theirs"]), f"{c['money']:.2f}"


# ---------------------------------------------------------------- orders
def orders(d):
    m = costs.measure(d.orders, d.prices)
    pc = lambda x: f"{x:.2f}%" if abs(x) >= 0.005 or not x else f"{x:.4f}%"
    os_, cards = m["orders"], []
    head = f"Your orders cost {pc(m['all'])}." + (f" The bill says {pc(m['bill'])}." if m["bill"] else "")
    lead = "The rest is the price that ran away while you traded" + (", and what you did not get." if m["missed"] > 0 else ".")
    lost = m["worth"] * m["all"] / 100
    cards.append({"id": "parts", "say": "Most of the cost stands on no bill." if m["all"] > 2 * m["bill"] else "The bill is the biggest part.", "more": f"On {len(os_):,} orders you paid {pc(m['ran'])} because the price moved while you traded" + (f", and {pc(m['missed'])} because {m['partly']:,} orders were not filled completely and the price went on without you." if m["partly"] else "."),
                  "sure": f"Together that is {round_sum(lost)} of the {round_sum(m['worth'])} that you traded.", "picture": draw.bars([("The bill", -m["bill"], pc(m["bill"]), draw.INK), ("The price ran away", -m["ran"], pc(m["ran"]), None)] + ([("What you did not get", -m["missed"], pc(m["missed"]), None)] if m["partly"] else []), pc, "What an order costs"),
                  "numbers": {"bill": m["bill"], "price_ran_away": m["ran"], "not_filled": m["missed"], "all": m["all"]}})
    f = m.get("fit")
    if f and f["p"] < 0.001 and f["b"] > 0:
        now = dict(f["sizes"])
        cards.append({"id": "size", "say": f"Three times as big would cost {pc(now[3])}.", "more": f"The more you trade at once, the more the price gives way. An order of today's size costs {pc(now[1])}, half of it {pc(now[0.5])}, five times {pc(now[5])}. This is without the orders that were not filled.", "sure": f"Luck alone does this {luck(f['p'])}.",
                      "picture": draw.bars([({0.5: "Half today's size", 1: "Today's size", 2: "Twice the size", 3: "Three times", 5: "Five times"}[s], -v, pc(v), draw.INK if s == 1 else None) for s, v in f["sizes"]], pc, "What an order costs when it is bigger", high=2), "numbers": {f"{s:g} times": v for s, v in f["sizes"]}})
    ts = [Trade(name=o.name, side=o.side, t_in=o.t, t_out=o.t, net=-((o.slip or 0) * o.done + o.missed + o.fee * o.done), gross=0.0, fee=0.0, cur="%", size=100 * o.size if o.size else None) for o in os_ if o.t]
    if len(ts) >= 60:
        L = Look(ts)
        L.sized = False
        asked = [q for q in ask(L) if q["ask"] in ("name", "side", "hour", "weekday", "half")]
        adj = holm([(k, q["p"], q["weight"]) for k, q in enumerate(asked)])
        hit = [q for k, q in enumerate(asked) if adj[k] < 0.05 and q["diff"] < 0 and q["both_halves"]]
        if hit:
            q = min(hit, key=lambda q: q["p"])
            where = {"side": "Selling costs more than buying"}.get(q["ask"], f"Orders {q['say']} cost more")
            cards.append({"id": "where", "say": where + ".", "more": f"{q['trades']:,} orders cost {pc(-q['each'])} each, the others {pc(-q['rest'] / q['rest_trades'])}.", "sure": f"Luck alone does this {luck(adj[asked.index(q)])}.",
                          "picture": draw.bars([(q["short"].capitalize() if q["ask"] != "side" else "Sell", q["each"], pc(-q["each"]), None), ("The others", q["rest"] / q["rest_trades"], pc(-q["rest"] / q["rest_trades"]), draw.INK)], pc, "These orders against the others"), "numbers": {"where": q["say"], "each": -q["each"], "others": -q["rest"] / q["rest_trades"]}})
        else:
            cards.append({"id": "nowhere", "say": "No name, hour or side costs more than the others.", "more": f"I asked {round(sum(q['weight'] for q in asked))} questions, and nothing stands out more than luck would make it.", "sure": "", "picture": "", "numbers": {}})
    dear = sorted(os_, key=lambda o: -((o.slip or 0) * o.done + o.missed) * o.worth)[:5]
    names = [(f"{o.name}, {day(o.t) if o.t else ''}: {'bought' if o.side > 0 else 'sold'} {num(o.got)} of {num(o.wanted)}, cost {pc((o.slip or 0) * o.done + o.missed + o.fee * o.done)}", o.row.get("note") or "") for o in dear]
    left = [] if f else [("I cannot say what bigger orders would cost", "For that I need the volume of each day, or a file with prices and volume.")]
    parts = [("Where the money goes", numbered(cards[:3])), ("The five orders that cost the most", listed(names))]
    res = {"about": "orders", "headline": head, "second_line": lead, "orders": len(os_), "answers": cards}
    span = f"{len(os_):,} orders" + (f", {day(min(o.t for o in os_ if o.t))} to {day(max(o.t for o in os_ if o.t))}" if any(o.t for o in os_) else "") + "."
    return {"head": head, "lead": lead, "when": span, "picture": "", "parts": parts, "left": left, "next": ["What if I trade twice as much?" if f else "Here is a file with prices and volume. What would bigger orders cost?"]}, res


# ---------------------------------------------------------------- positions
def positions(d):
    share, group, whole = holdings.shares(d.positions)
    n, cards = len(share), []
    even = holdings.bets_in(list(share.values()))
    r = holdings.together(share, d.prices) if d.prices else None
    top = list(share.items())
    pc = lambda x: f"{x:.0f}%" if abs(x) >= 2 or x == int(x) else f"{x:.1f}%"
    if r:
        sums_ = [sum(share[a] for a in g) for g in r["groups"]]
        k = r["bets"]
        big, first = r["groups"][0], sums_[0]
        head = f"{n} positions, but only {k:.0f} bet{'' if round(k) == 1 else 's'}." if k < 0.6 * even else f"{n} positions, and about {k:.0f} separate bets."
        lead = f"{len(big)} of them fall on the same bad days. They are {pc(first)} of your money." if len(big) > 1 else "No two of them fall on the same bad days more often than luck."
        alone = [g for g in r["groups"] if len(g) == 1]
        if len(big) > 1:
            cards.append({"id": "together", "say": f"{len(big)} names are one bet.", "more": f"{', '.join(big[:9])}{' and more' if len(big) > 9 else ''}. On your ten worst days they made {pc(100 * r['part'][0])} of the loss.",
                          "sure": f"Two of them share {r['shared']:.0f} of their {r['bad']} worst days. By luck it would be {r['luck']:.1f}.",
                          "picture": draw.bars([(f"Bet {i}: {len(g)} names" if len(g) > 1 else g[0], s, pc(s), draw.BLUE if len(g) > 1 else draw.INK) for i, (g, s) in enumerate(zip(r["groups"], sums_), 1) if len(g) > 1][:4] + [(f"{len(alone)} on their own", sum(share[g[0]] for g in alone), pc(sum(share[g[0]] for g in alone)), draw.SOFT)], pc, "How much of the money each bet has"),
                          "numbers": {"bets": k, "names_together": big, "share": first, "part_of_the_worst_days": 100 * r["part"][0]}})
        worst_day, worst = r["worst"][0]
        cards.append({"id": "days", "say": f"The worst day would have cost {abs(worst):.1f}%.", "more": f"That was {day(worst_day)}, counted with what you hold today. The ten worst of {r['days']} days are here.", "sure": "This is counted, not guessed.",
                      "picture": draw.columns([(f"{t.day} {t:%b}", x, f"{day(t)}: {x:.2f}%") for t, x in sorted(r["worst"])], lambda x: f"{x:g}%", "The ten worst days", every=2), "numbers": {"worst_days": {str(t): x for t, x in r["worst"]}}})
    else:
        head = f"{n} positions. The biggest is {pc(abs(top[0][1]))} of your money."
        lead = f"It is as if you had {even:.0f} of the same size."
    five = sum(abs(v) for _, v in top[:5])
    cards.append({"id": "biggest", "say": f"The five biggest are {pc(five)}.", "more": ", ".join(f"{a} {pc(abs(v))}" for a, v in top[:5]) + ".", "sure": "This is counted, not guessed.",
                  "picture": draw.bars([(a, v, pc(abs(v)), draw.BLUE if v > 0 else draw.RED) for a, v in top[:5]] + ([("All the others", 100 - five, pc(100 - five), draw.SOFT)] if n > 5 else []), pc, "The biggest positions", high=2), "numbers": dict(top[:5])})
    by = {}
    for a, v in share.items():
        if group.get(a):
            by[group[a]] = by.get(group[a], 0.0) + abs(v)
    if 1 < len(by) < n:
        g, v = max(by.items(), key=lambda x: x[1])
        cards.append({"id": "mark", "say": f"{g.capitalize()} is {pc(v)} of your money.", "more": f"Your list has {len(by)} kinds.", "sure": "", "picture": draw.bars([(a, x, pc(x), draw.BLUE) for a, x in sorted(by.items(), key=lambda x: -x[1])[:5]], pc, "The money by kind", high=2), "numbers": by})
    left = []
    if not r:
        left.append(("I cannot say yet how many bets it really is", "For that I need the daily prices of your positions, half a year or more."))
    elif r["missing"]:
        left.append((f"No prices for {', '.join(r['missing'][:8])}", ""))
    parts = [("What moves together" if r else "Where the money is", numbered(cards[:3]))]
    res = {"about": "positions", "headline": head, "second_line": lead, "positions": n, "answers": cards}
    return {"head": head, "lead": lead, "when": "", "picture": "", "parts": parts, "left": left, "next": ["What do these names have in common?" if r else "Here are the daily prices. How many bets is it really?", "What if the biggest one loses 20%?"]}, res


# ---------------------------------------------------------------- prices, with or without news
def prices(d, cost=0.002, reasons=None):
    notes = Counter()
    S = repeat.prepare(d.prices, notes)
    if not S:
        return None
    times = sorted({t for s in S for t in s.t})
    words = repeat.step_word(S)
    wrong = repeat.wrong_in(S, notes)
    fallen, cards, bad = None, [], []
    if d.news and words[2] >= 1400:
        found, fall = repeat.falls(S, d.news, times)
        bad = repeat.with_reasons(found, reasons) if reasons else []
        fallen = (found, fall, repeat.after_falls(found, fall, words))
        for g in fallen[2]:
            if g["sure"]:
                why = {"no news": "without a reason in the news" if reasons else "without any news", "news": "with news", "own numbers": "after bad numbers", "whole industry": "together with other names", "other own news": "after other bad news"}.get(g["why"], f"because of “{g['why']}”")
                cards.append({"id": "fall " + g["why"], "say": f"A fall {why} {'comes back' if g['mean'] > 0 else 'goes on'}.", "more": f"{g['n']} times a share fell {100 * fall:g}% or more in a day {why}. Ten days later it stood {abs(100 * g['mean']):.2f}% {'higher' if g['mean'] > 0 else 'lower'} than the others, and {100 * g['back']:.0f} of 100 had gone up.",
                              "sure": f"Luck alone does this {luck(g['counted'])}.", "picture": draw.pile([100 * f["after"] for f in g["v"]], set(), lambda x: f"{x:+.0f}%", "Ten days after each fall", one="fall, ten days later", more="falls, ten days later"), "numbers": {"falls": g["n"], "ten_days_later": g["mean"], "went_up_of_100": 100 * g["back"], "chance": g["counted"]}})
    asked = repeat.measure(S, times, cost, words)
    best, seen = [], set()
    for q in sorted((q for q in asked if q["sure"] and q["held"]), key=lambda q: -abs(q["mean"])):
        if q["family"] not in seen:
            seen.add(q["family"])
            best.append(q)
    cards += [repeat.tell(q, cost, words) for q in best[:3]]
    lost = [q for q in asked if q["sure"] and not q["held"]]
    if not cards:
        shown = {}
        for q in asked:
            if q["hold"] == 5:
                shown.setdefault(q["id"], q)
        cols = [(str(k), 100 * q["extra"], f"{k}: after {q['say']}, {100 * q['extra']:+.2f}% more than on other days") for k, q in enumerate(shown.values(), 1)][:14]
        cards.append({"id": "nothing", "say": "Nothing in these prices repeats.", "more": f"I asked {len(asked)} questions: big falls and rises, several in a row, new highs and lows, heavy trading, weekdays. Nothing was stronger than luck.", "sure": "That is the usual answer. It saves you from trading on it.", "picture": draw.columns(cols, lambda x: f"{x:g}%", "What came after each situation") if cols else "", "numbers": {"questions": len(asked)}})
    head, lead = cards[0]["say"], cards[0]["more"]
    table = []
    for (_, say), qs in repeat.questions(asked, words).items():
        q = min(qs, key=lambda q: q["p"])
        table.append((say[0].upper() + say[1:], "", "it holds" if q["sure"] and q["held"] else "looked good, and did not hold later" if q["sure"] else "nothing stands out"))
    left = [(x, "") for x in wrong] + [(f"After {q['say']}: it looked good at first and was gone in the last months", "") for q in lost[:3]] + [(b, "") for b in bad[:5]]
    table.sort(key=lambda x: ("it holds", "looked good, and did not hold later", "nothing stands out").index(x[2]))
    if cards[0]["id"] == "nothing":
        parts = [("", card(dict(cards[0], say="I looked for everything that people trade on.")))]
    else:                                                                    # the head of the page says the first one already
        parts = [("How sure is that?", card(dict(cards[0], say=cards[0]["sure"].split(". ")[0].rstrip(".") + ".", more=". ".join(cards[0]["sure"].split(". ")[1:]), sure=""))), ("What else repeats", numbered(cards[1:3], 2))]
    parts.append(("Everything I looked at", two_sided(table)))
    when = f"{len(S)} name{'' if len(S) == 1 else 's'}, {day(times[0])} to {day(times[-1])}, one price for each {words[0]}."
    res = {"about": "prices" + (" and news" if fallen else ""), "headline": head, "second_line": lead, "answers": cards, "asked": len(asked), "wrong_in_the_file": wrong}
    more = ["Does it also work in the last year alone?", "What if I hold it for three days?"] if cards[0]["id"] != "nothing" else ["Here is my list of trades. Where am I losing money?"]
    return {"head": head, "lead": "" if cards[0]["id"] == "nothing" else lead, "when": when, "picture": "", "parts": parts, "left": left, "next": more}, res, fallen
