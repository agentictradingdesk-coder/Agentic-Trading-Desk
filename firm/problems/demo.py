#!/usr/bin/env python3
"""Six problems that keep people in trading and investing firms busy, each solved from the beginning to the end on made-up data, so we know what is true.

  python3 demo.py backtest /tmp/backtest      this backtest is too good. What does it see?
  python3 demo.py broker   /tmp/broker        the broker says something else. 65 differences, and what is behind each one
  python3 demo.py reports  /tmp/reports       300 company reports by tomorrow
  python3 demo.py bets     /tmp/bets          40 shares, but how many bets?
  python3 demo.py orders   /tmp/orders        what does an order really cost, and how big can an idea get?
  python3 demo.py falls    /tmp/falls         it fell 15 percent today. Does it come back?
  python3 demo.py files    /tmp/files         your own files: the broker's month once more, as two real systems give it to you

Each takes less than a minute, reports takes a few. A program plays the AI agents here, and it makes a mistake on purpose, so that you see what the keeper does with it. The keeper and the programs are the
real ones. Everything stays in the folder that you name: what was given, what every step left, and the log. README.md says how you do the same with your own files.
"""
import csv
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ABILITIES = os.path.abspath(os.path.join(HERE, "..", "abilities"))
sys.dont_write_bytecode = True
sys.path.insert(0, ABILITIES)
from keeper.settings import Ability  # noqa: E402
from keeper.work import Refused, Work  # noqa: E402


def tests(ability, module):
    """what makes the data of an ability stands beside its exam"""
    sys.path.insert(0, os.path.join(ABILITIES, "ready", ability, "tests"))
    return __import__(module)


def rows(*path):
    with open(os.path.join(*path), encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def facts(folder):
    return {r["what"]: r["value"] for r in rows(folder, "facts.csv")}


def write(path, lines):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, list(lines[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(lines)


def run(ability, folder, given, answers, say):
    """leads a played agent through the steps. answers: {step: [what it leaves at the first try, at the second, ...]}, each a function that writes into the folder of the work"""
    w = Work.begin(Ability(os.path.join(ABILITIES, "ready", ability)), given, "the demo", os.path.join(folder, "runs"))
    w.next()
    tried = {}
    while w.state == "open":
        step = w.step
        if step.by == "person":
            say(f"   a person        {step.name}: yes")
            w.person("yes", "a person")
            continue
        tries = tried[step.name] = tried.get(step.name, 0) + 1
        all_ = answers[step.name]
        all_[min(tries, len(all_)) - 1](w.folder)
        before = len(w.lines)
        w.done("one agent" if step.by == "agent" else "another agent")
        for e in w.lines[before:]:
            if e["what"] in ("wrong", "differ"):
                say(f"   {step.by:15} {step.name}, try {tries}. The keeper: NOT YET." + "".join(f"\n                      {line}" for line in "\n".join(e["why"]).splitlines()[:3]))
            elif e["what"] == "right" and e["by"] in ("agent", "another agent"):
                say(f"   {e['by']:15} {w.ability.steps[e['step'] - 1].name}: right")
    if w.state != "finished":
        sys.exit(f"The demo stopped: {w.next()}")
    return w.folder


def put(name, source):
    return lambda to: shutil.copyfile(source, os.path.join(to, name))


# ---------------------------------------------------------------- the six
def backtest(top, say):
    home, own = os.path.join(ABILITIES, "ready", "sees-tomorrow", "tests"), os.path.join(top, "backtest", "smooth_line.py")
    os.makedirs(os.path.dirname(own))
    for file in ("smooth_line.py", "market.py"):
        shutil.copyfile(os.path.join(home, "bots", file), os.path.join(top, "backtest", file))
    sys.path.insert(0, os.path.join(home, "bots"))
    __import__("make_dice").make(top)
    say("30 shares and two years of prices, made with dice: nobody can earn anything there. And here is a backtest that does. What does it see?\n")
    where = [{**r, "file": own} for r in rows(home, "where.csv")]
    at = run("sees-tomorrow", top, {"data": os.path.join(top, "dice.csv"), "start": f"python3 {own} DATA ORDERS", "more": "none"},
             {"find the line": [put("where.csv", f"{home}/where_nothing.csv"), lambda to: write(os.path.join(to, "where.csv"), where)], "repair it": [put("repaired.txt", f"{home}/half_repaired.txt"), put("repaired.txt", f"{home}/bots/repaired_smooth_line.py")]}, say)
    was = {r["what"]: list(r.values())[1:] for r in rows(at, "before_after.csv")}
    out = {"trades": was["orders"], "earns": was["percent a trade on average"], "line": rows(at, "where.csv")[0], "verdict": was["verdict"]}
    say(f"\nIt earned {out['earns'][0]}% per trade. Without tomorrow in it: {out['earns'][1]}%.\nThe line that did it:  {out['line']['code']}")
    return out


def broker(top, say, given=None):
    tests("match-the-broker", "make_books").make(top, 1900, 81)
    say("A month of a trading firm. Our book has one line for each trade, the broker writes it in his own way, and on both sides somebody made mistakes.\n")
    if given:                                                                # the export of two systems, see files()
        given = given()

    def reasons(wrong):
        def leave(to):
            open_ = {r["nr"]: r for r in rows(to, "open.csv")}
            out = [{"case": n, **{k: " ".join(x for x in r[k].split() if x in open_) for k in ("ours", "theirs")}, "reason": r["reason"], "say": f"{r['reason']}. Please correct it" if r["reason"] in MISTAKE else "so"} for n, r in enumerate(rows(top, "truth.csv"), 1)]
            out, more = [r for r in out if r["ours"] or r["theirs"]], {}
            known = {x for r in out for k in ("ours", "theirs") for x in r[k].split()}
            mine = [r for nr, r in open_.items() if nr[0] == "O" and nr not in known]
            for nr, r in open_.items():                                      # several orders in one share on one day, each filled in parts. A part belongs to the order with the closest price
                if nr[0] == "T" and nr not in known:
                    o = min((o for o in mine if o["name"] == r["name"]), key=lambda o: abs(float(o["price"]) - float(r["price"])))
                    more.setdefault(o["nr"], []).append(nr)
            out += [{"case": f"more {o}", "ours": o, "theirs": " ".join(parts), "reason": "in parts", "say": "so"} for o, parts in more.items()]
            for r in out:
                if wrong and r["reason"] in ("typing mistake", "booked twice"):
                    r["reason"], r["say"] = {"typing mistake": "in parts", "booked twice": "only the broker has it"}[r["reason"]], "One more trade"
            write(os.path.join(to, "reasons.csv"), out)
        return leave
    at = run("match-the-broker", top, given or {k: os.path.join(top, f"{k}.csv") for k in ("ours", "theirs", "events")}, {"find the reason": [reasons(True), reasons(False)]}, say)
    f = facts(at)
    say(f"\n{f['cases']} differences: {f['only written another way']} are only written another way, {f['mistakes']} are mistakes.\nThe two books are {float(f['the two books differ by']):,.2f} apart, and the mistakes explain {float(f['the mistakes explain']):,.2f} of it.")
    return {**f, "to_do": rows(at, "to_do.csv")}


def files(top, say):
    """the same month, as two real systems give it to you: other titles, other days, other numbers"""
    def euro(x, n=2):
        return f"{abs(x):,.{n}f}".translate(str.maketrans(",.", ".,"))

    def export():
        ours, theirs = rows(top, "ours.csv"), rows(top, "theirs.csv")
        with open(os.path.join(top, "our_book.csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(("Trade ID", "Trade Date", "Symbol", "B/S", "Shares", "Avg Price", "Commission", "Net Cash"))
            for r in ours:
                money = float(r["money"])
                w.writerow((r["nr"], f"{r['date'][5:7]}/{r['date'][8:]}/{r['date'][:4]}", f"{r['name']} US Equity", {"buy": "BOT", "sell": "SLD"}[r["side"]], f"{int(r['units']):,}", r["price"], r["fee"], f"({-money:,.2f})" if money < 0 else f"{money:,.2f}"))
        with open(os.path.join(top, "statement.csv"), "w", encoding="cp1252", newline="") as fh:
            fh.write("Transactions November 2026;;;;;;\r\nAccount 0042, all amounts in \u20ac;;;;;;\r\n\r\nRef;Dealt on;Security;Quantity;Price;Charges;Amount\r\n")
            for r in theirs:
                units, fee, money = int(r["units"]) * (1 if r["side"] == "buy" else -1), float(r["fee"]), float(r["money"])
                fh.write(";".join((r["nr"], f"{r['date'][8:]}.{r['date'][5:7]}.{r['date'][:4]}", r["name"], euro(units, 0) + "-" * (units < 0), euro(float(r["price"]), len(r["price"].partition(".")[2])), euro(fee) + "-" * (fee > 0), euro(money) + "-" * (money < 0))) + "\r\n")
            fh.write(f"Total;;;;;{euro(sum(float(r['fee']) for r in theirs))}-;\r\n")

    def map_(name, *lines):
        return lambda to: write(os.path.join(to, name), [dict(zip(("column", "theirs", "how"), line)) for line in lines])

    def given():
        export()
        ours = [("nr", "Trade ID", "as it is"), ("date", "Trade Date", "month day year"), ("name", "Symbol", "first word"), ("side", "B/S", "BOT = buy, SLD = sell"), ("units", "Shares", "1,234.56"), ("price", "Avg Price", "1,234.56"), ("fee", "Commission", "1,234.56"), ("money", "Net Cash", "1,234.56")]
        theirs = [("nr", "Ref", "as it is"), ("date", "Dealt on", "day month year"), ("name", "Security", "as it is"), ("side", "Quantity", "1.234,56, minus is sell"), ("units", "Quantity", "1.234,56, without minus"), ("price", "Price", "1.234,56"), ("fee", "Charges", "1.234,56, the other sign"),
                  ("money", "Amount", "1.234,56"), ("(leave out)", "Ref", "is Total")]
        out = {"events": os.path.join(top, "events.csv")}
        for file, k, right, wrong in (("our_book.csv", "ours", ours, ("date", "Trade Date", "day month year")), ("statement.csv", "theirs", theirs, ("units", "Quantity", "1.234,56"))):
            say(f"{file}, as the system gives it:")
            with open(os.path.join(top, file), encoding="cp1252") as fh:
                say("".join(f"      {line.rstrip()}\n" for line in fh.readlines()[:7]))
            at = run("bring-your-file", top, {"file": os.path.join(top, file), "need": f"match-the-broker.{k}"},
                     {"say which column is which": [map_("map.csv", *(wrong if r[0] == wrong[0] else r for r in right)), map_("map.csv", *right)], "say it again with fresh eyes": [map_("second.csv", *reversed(right))]}, say)
            out[k] = os.path.join(at, "ready.csv")
            with open(out[k], encoding="utf-8") as fh:
                say("\nready.csv:\n" + "".join(f"      {line.rstrip()}\n" for line in fh.readlines()[:4]))
        return out
    return broker(top, say, given)


MISTAKE = ("booked twice", "typing mistake", "wrong side", "only the broker has it", "only we have it")


def reports(top, say, many=300):
    sys.path.insert(0, os.path.join(HERE, "reports"))
    return __import__("night").run(top, say, many)


def bets(top, say):
    maker = tests("count-the-bets", "make_book")
    share = maker.make(top, 4)
    say(f"A fund with {len(share)} shares from 12 industries. None is bigger than {max(share.values()):.1f}% of its money. How many bets are that?\n")
    right = rows(top, "reasons.csv")

    def first(to):                                                           # one name of the biggest group is left out, because its text is hard to read
        lost = next(r for r in right if r["group"] == "A")
        write(os.path.join(to, "reasons.csv"), [r for r in right if r is not lost])
    at = run("count-the-bets", top, {k: os.path.join(top, f"{k}.csv") for k in ("book", "prices", "about")},
             {"find what they have in common": [first, put("reasons.csv", os.path.join(top, "reasons.csv"))], "who else hangs on it": [put("who.csv", os.path.join(top, "who.csv"))]}, say)
    f = facts(at)
    say(f"\nIt looks like {f['bets, if every name were one of its own']} bets. It is {f['bets, with what hangs together']}.\n{f['Norvik: names']} names hang on one customer: {f['Norvik: percent of the money']}% of the money, and {f['Norvik: percent of the loss on the ten worst days']}% of what was lost on the ten worst days.")
    return f


def orders(top, say):
    maker = tests("what-orders-cost", "make_orders")
    maker.make(top, 3000, 8)
    say("3,000 orders of a trading firm. The bill of the broker says 0.01%. What did they really cost?\n")

    def answer(file, too_much=False):
        def leave(to):
            maker.answer(os.path.join(to, "strange.csv"), top)
            shutil.copyfile(os.path.join(top, file), os.path.join(to, file))
            if too_much:                                                     # a dear one is thrown out because the day was bad
                text, r = open(os.path.join(to, file), encoding="utf-8").read(), next(r for r in rows(to, "strange.csv") if r["note"].startswith("Bad day"))
                with open(os.path.join(to, file), "w", encoding="utf-8", newline="") as fh:
                    fh.write(text.replace(f"\n{r['nr']},yes,", f"\n{r['nr']},no,Bad day."))
        return leave
    at = run("what-orders-cost", top, {"orders": os.path.join(top, "orders.csv"), "earns": "0.9"},
             {"which ones cannot be compared": [answer("answers.csv", True), answer("answers.csv")], "read the notes again": [answer("second.csv")]}, say)
    f = facts(at)
    say(f"\nOne order costs {f['one order, all in all, percent']}%, not {float(f['the bill, percent'])}%. The price runs away while we buy: {f['the price ran away while we bought, percent']}%. What we did not get went on without us: {f['what we did not get went on without us, percent']}%."
        f"\nOf 0.9% that a trade earns in the test, {f['left of it, in and out, percent']}% are left. The idea earns most at {f['the best size, times today']} times today's size, and from {f['nothing is left from here on, times today']} times on nothing is left.")
    return {**f, "how_big": rows(at, "how_big.csv")}


def falls(top, say):
    maker = tests("after-a-fall", "make_falls")
    maker.make(top, 140, 750, 3)
    say("140 shares, three years. Again and again one of them loses 10 percent and more in a day. Buy it?\n")

    def answer(file, wrong=False):
        def leave(to):
            maker.answer(os.path.join(to, "falls.csv"), top)
            shutil.copyfile(os.path.join(top, file), os.path.join(to, file))
            if wrong:                                                        # a reason that sounds right, and nobody wrote it
                all_ = rows(to, file)
                r = next(r for r in all_ if r["why"] == "nothing known")
                r["why"], r["quote"] = "own numbers", "Sales were below what was expected."
                write(os.path.join(to, file), all_)
        return leave
    at = run("after-a-fall", top, {k: os.path.join(top, f"{k}.csv") for k in ("prices", "news", "names")},
             {"why did it fall": [answer("reasons.csv", True), answer("reasons.csv")], "somebody else says why": [answer("second.csv")]}, say)
    table = rows(at, "what_next.csv")
    say("\nTen days later:")
    for r in table:
        say(f"   {r['why']:16} {r['falls']:>4} falls   {float(r['next days, percent']):+.2f}%, {r['up or down']} up or down:  {r['so it']}")
    return {"table": table, "path": rows(at, "path.csv"), "falls": len(rows(at, "falls.csv"))}


ALL = {"files": files, "backtest": backtest, "broker": broker, "reports": reports, "bets": bets, "orders": orders, "falls": falls}

if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ALL:
        sys.exit(__doc__)
    top_ = os.path.abspath(sys.argv[2])
    if os.path.isdir(top_) and os.listdir(top_):
        sys.exit(f"{top_} is not empty. Name a new folder")
    os.makedirs(top_, exist_ok=True)
    try:
        result = ALL[sys.argv[1]](top_, print)
    except Refused as e:
        sys.exit(str(e))
    with open(os.path.join(top_, "result.json"), "w", encoding="utf-8") as fh_:
        json.dump(result, fh_, indent=1)
    print(f"\nEverything is in {top_}")
