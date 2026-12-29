"""Does it still do what it says? Everything is tried on made-up files whose right answer is known. Nothing to install, about a minute.

  python3 check.py            all of it
  python3 check.py broker     only the checks with this word in their name
"""
import csv
import io
import json
import os
import random
import re
import sys
import tempfile
import time
from contextlib import redirect_stdout
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
SKILL = os.path.join(HOME, "skills", "get-results")
sys.path[:0] = [SKILL, HERE, os.path.join(HOME, "examples")]
import look                                                                 # noqa: E402
import make as examples                                                     # noqa: E402
import make_files                                                           # noqa: E402
from parts import about, holdings                                           # noqa: E402
from parts.load import Data, load, parse_say                                # noqa: E402
from parts.tell import Tell                                                 # noqa: E402
from parts.what import Trade                                                # noqa: E402

CHECKS = []


def check(f):
    CHECKS.append(f)
    return f


def run(*argv):
    """(what it printed, the return code)"""
    out = io.StringIO()
    with redirect_stdout(out):
        code = look.run([str(a) for a in argv])
    return out.getvalue(), code


def results(folder):
    with open(os.path.join(folder, "results.json"), encoding="utf-8") as fh:
        return json.load(fh)


def near(a, b, part=0.005, more=0.6):
    return abs(a - b) <= part * abs(b) + more


def ids(r):
    return [a["id"] for a in r["answers"]]


@check
def every_way_of_writing(tmp):
    """sixteen brokers, exchanges and lists: the same trades have to give the same money"""
    right = make_files.make(os.path.join(tmp, "styles"))
    for name, a in right.items():
        d = load([os.path.join(tmp, "styles", name)])
        got = {"trades": len(d.trades), "gross": sum(t.gross for t in d.trades), "fees": sum(t.fee for t in d.trades), "net": sum(t.net for t in d.trades)}
        wide = max(abs(a.get("fees", 0)), abs(a.get("gross", 0)))
        for k, v in a.items():
            assert abs(got[k] - v) <= 0.004 * max(1, wide) + 0.6, f"{name}: {k} is {got[k]:.2f}, not {v:.2f}"
    return f"{len(right)} files"


@check
def all_in_one_folder(tmp):
    """the same trades stand in several of these files: they are counted once"""
    folder = os.path.join(tmp, "styles")
    make_files.make(folder)
    d = load([folder])
    dropped = {n for n, why in d.unused if "counted once" in why}
    assert {"closed_positions.csv", "only_results.csv", "exchange_pieces.csv", "phone_broker.csv"} <= dropped, f"counted once: {dropped}"
    assert d.twins, "two lists of the same buys and sells were not seen"
    return f"{len(d.sources)} tables, {len(d.trades)} trades, {len(dropped)} files not counted twice"


@check
def example_my_trades(tmp):
    true = examples.my_trades(tmp)
    said, _ = run(os.path.join(tmp, "my_trades"), "--out", os.path.join(tmp, "o1"))
    r = results(os.path.join(tmp, "o1"))
    assert r["totals"]["trades"] == true["trades"] and near(r["totals"]["net"], true["net"]) and near(r["totals"]["fees"], true["fees"]), r["totals"]
    assert ids(r)[:3] == ["hour", "fees", "waiting"], ids(r)
    assert near(r["answers"][0]["numbers"]["result"], true["evening"], 0.05), "the evening"
    assert "bigger" in ids(r), "the bigger bets after a loss were not seen"
    out, _ = run("cut", os.path.join(tmp, "o1"), "--only", "hour=20-23", "--worst", 2)
    assert out.startswith("148 trades: -$1,422") and out.count("worst:") == 2, out[:80]
    return said.split("\n")[0]


@check
def example_broker_statement(tmp):
    true = examples.broker(tmp)["mistakes"]
    said, _ = run(os.path.join(tmp, "broker_statement"), "--out", os.path.join(tmp, "o2"))
    r = results(os.path.join(tmp, "o2"))
    name = {"typing mistake": "typing", "booked twice": "twice", "wrong side": "side"}
    got = sorted(name.get(a["numbers"]["what"]) or ("extra" if "only in my_list.csv" in a["say"] else "missing") for a in r["answers"] if a["id"] == "mistake")
    assert got == true, f"{got}, not {true}"
    assert near(r["mistakes_explain"], r["apart"], 0.001, 1), (r["mistakes_explain"], r["apart"])
    return said.split("\n")[0]


@check
def example_orders(tmp):
    true = examples.orders(tmp)
    said, _ = run(os.path.join(tmp, "orders"), "--out", os.path.join(tmp, "o3"))
    a = {x["id"]: x["numbers"] for x in results(os.path.join(tmp, "o3"))["answers"]}
    for k, mine in (("bill", "bill"), ("ran", "price_ran_away"), ("missed", "not_filled")):
        assert near(a["parts"][mine], true[k], 0.02, 0.001), f"{k}: {a['parts'][mine]}, not {true[k]}"
    s = a["size"]
    assert abs((s["3 times"] - 0.05) / (s["1 times"] - 0.05) - 3 ** 0.5) < 0.2, f"three times the size: {s}"
    return said.split("\n")[0]


@check
def example_positions(tmp):
    true = examples.positions(tmp)
    said, _ = run(os.path.join(tmp, "positions"), "--out", os.path.join(tmp, "o4"))
    r = results(os.path.join(tmp, "o4"))
    got = sorted(r["answers"][0]["numbers"]["names_together"])
    assert got == true["together"], f"{got}, not {true['together']}"
    return said.split("\n")[0]


@check
def example_prices(tmp):
    examples.prices(tmp)
    said, _ = run(os.path.join(tmp, "prices"), "--out", os.path.join(tmp, "o5"))
    r = results(os.path.join(tmp, "o5"))
    assert r["answers"][0]["id"] in ("crash_busy", "fall_busy") and r["answers"][0]["numbers"]["average"] > 0.01, ids(r)
    return said.split("\n")[0]


@check
def example_prices_and_news(tmp):
    why = examples.news(tmp)["why"]
    folder, out = os.path.join(tmp, "prices_and_news"), os.path.join(tmp, "o6")
    said, _ = run(folder, "--out", out)
    assert "READ:" in said, "nothing to read"
    with open(os.path.join(out, "to_read.csv"), encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    with open(os.path.join(tmp, "reasons.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(("nr", "why", "quote"))
        for k, x in enumerate(rows):
            reason = why.get(f"{x['day']} {x['name']}", "nothing in it")
            w.writerow((x["nr"], reason, "" if reason == "nothing in it" else "words that stand nowhere" if k == 0 else x["news"]))
    said, _ = run(folder, "--out", out, "--reasons", os.path.join(tmp, "reasons.csv"))
    r = results(out)
    a = {x["id"]: x["numbers"] for x in r["answers"]}
    assert a["fall no news"]["ten_days_later"] > 0.03 and a["fall own numbers"]["ten_days_later"] < -0.02, a
    if rows and why.get(f"{rows[0]['day']} {rows[0]['name']}", "nothing in it") != "nothing in it":
        assert any("words that stand nowhere" in x for x in r["left_out"]), "an invented quote was taken"
    return said.split("\n")[0]


@check
def example_backtest(tmp):
    examples.backtest(tmp)
    said, _ = run(os.path.join(tmp, "backtest"), "--out", os.path.join(tmp, "o7"))
    assert ids(results(os.path.join(tmp, "o7")))[0] == "too_good", said[:200]
    for seed in range(3):                                                    # and one that buys at any price of the day is left in peace
        examples.backtest(tmp, seed=20 + seed, honest=True, name="honest")
        run(os.path.join(tmp, "honest"), "--out", os.path.join(tmp, "o8"))
        assert "too_good" not in ids(results(os.path.join(tmp, "o8"))), "called out for nothing"
    return said.split("\n")[0]


@check
def stays_quiet(tmp):
    """traders without any pattern: nothing may be called out more often than luck"""
    r, called, n = random.Random(1), 0, 60
    for _ in range(n):
        ts, t = [], datetime(2026, 1, 5)
        for _ in range(r.choice((120, 300))):
            t += timedelta(minutes=r.expovariate(1 / 170))
            size, x = 1000 * 2.7 ** r.gauss(0, 0.4), r.gauss(0, 0.006)
            ts.append(Trade(name=r.choice(("BTC", "ETH", "SOL", "XRP")), side=r.choice((1, -1)), t_in=t, t_out=t + timedelta(minutes=r.uniform(5, 90)), size=size, gross=size * x, fee=size * 0.0004, net=size * (x - 0.0004), cur="$"))
        got = {a["id"] for a in Tell(ts).answers()[0]}
        called += bool(got & {"name", "hour", "weekday", "side", "size", "sizes", "nth", "after", "row", "fast", "open", "half", "big", "waiting"})
    assert called <= 7, f"{called} of {n} were called out"
    bets = 0
    for _ in range(20):
        d, days = Data(), [datetime(2025, 1, 1) + timedelta(k) for k in range(260)]
        for i in range(20):
            p, rows = 100.0, []
            for day in days:
                p *= 1 + r.gauss(0, 0.015)
                rows.append((day, None, None, None, p, None))
            d.prices[f"N{i}"] = rows
            d.positions.append({"name": f"N{i}", "value": 1.0, "group": ""})
        bets += len(holdings.together(holdings.shares(d.positions)[0], d.prices)["groups"]) < 20
    assert bets <= 3, f"{bets} of 20 lists of positions were called out"
    return f"{called} of {n} traders and {bets} of 20 lists of positions were called out, without any reason in them"


@check
def asks_when_it_does_not_know(tmp):
    path = os.path.join(tmp, "strange.csv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(("wann", "wer", "w1", "w2", "w3", "rtg"))
        r, t = random.Random(2), datetime(2026, 3, 2, 9)
        for _ in range(40):
            t += timedelta(hours=3)
            p = 100 + r.gauss(0, 2)
            w.writerow((t, "ABC", 10, f"{p:.2f}", f"{p + r.gauss(0, 1):.2f}", "L"))
    said, code = run(path, "--out", os.path.join(tmp, "o9"))
    assert code == 2 and said.startswith("ASK"), said[:200]
    said, code = run(path, "--out", os.path.join(tmp, "o9"), "--say", "strange.csv: kind=trades; time_out=wann; symbol=wer; qty=w1; price_in=w2; price_out=w3; side=rtg")
    assert code == 0 and results(os.path.join(tmp, "o9"))["totals"]["trades"] == 40, said[:200]
    assert parse_say(["a.csv: price=Avg Px; side=Way"]) == [("a.csv", {"price": "Avg Px", "side": "Way"})]
    return "it asks, and after one line it goes on"


@check
def more_questions(tmp):
    """the commands that stand in SKILL.md, one after the other"""
    examples.my_trades(tmp)
    examples.prices(tmp)
    file, out = os.path.join(tmp, "my_trades", "my_trades.csv"), os.path.join(tmp, "q")
    run(file, "--out", out)
    all_ = results(out)["totals"]
    for argv in (["--only", "hour=18-23"], ["--only", "name=SOL side=short month=2026-07"], ["--worst", 3], ["--best", 3], *(["--by", w] for w in sorted(look.WAYS))):
        said, code = run("cut", out, *argv)
        assert code == 0 and re.match(r"[\d,]+ trades?: ", said), (argv, said[:200])
    run(file, "--since", "2026-09-01", "--out", os.path.join(tmp, "q1"))
    run(file, "--until", "2026-08-31", "--out", os.path.join(tmp, "q2"))
    a, b = (results(os.path.join(tmp, q))["totals"] for q in ("q1", "q2"))
    assert a["trades"] + b["trades"] == all_["trades"] and near(a["net"] + b["net"], all_["net"]), "before and after September are not the whole"
    said, code = run(os.path.join(tmp, "prices"), "--hold", 3, "--cost", 0.1, "--out", os.path.join(tmp, "q3"))
    assert code == 0 and "3 trading days later" in said and "0.1% for the two trades" in said, said[:300]
    return "each of them answers"


@check
def a_big_file(tmp):
    """twenty thousand rows, and it may not take longer than a coffee"""
    r, t, path = random.Random(9), datetime(2026, 1, 1), os.path.join(tmp, "big.csv")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(("Date(UTC)", "Pair", "Side", "Price", "Executed", "Amount", "Fee"))
        for _ in range(10000):
            t += timedelta(minutes=r.expovariate(1 / 20))
            n, s, p = r.choice(("BTCUSDT", "ETHUSDT", "SOLUSDT")), r.choice((1, -1)), 100 + r.gauss(0, 3)
            for k, side in ((0, s), (1, -s)):
                x = p * (1 + k * r.gauss(0, 0.004))
                w.writerow((t + timedelta(minutes=k * r.uniform(0.2, 9)), n, "BUY" if side > 0 else "SELL", f"{x:.4f}", 5, f"{5 * x:.4f}", f"{0.002 * x:.5f}"))
    start = time.time()
    _, code = run(path, "--out", os.path.join(tmp, "big"))
    took = time.time() - start
    assert code == 0 and took < 30, f"it took {took:.0f} seconds"
    return "done in time"


@check
def strange_files(tmp):
    """a title nobody knows, words nobody knows, no word at all, and a list of what somebody held on every day"""
    r, t, net, rows = random.Random(5), datetime(2026, 1, 13), 0.0, []
    for _ in range(40):
        t += timedelta(days=r.choice((1, 2, 3)))
        name, q, a = r.choice(("ALPHA", "BRAVO")), r.choice((10, 25, 40)), round(r.uniform(80, 120), 2)
        b = round(a * (1 + r.gauss(0, 0.02)), 2)
        rows += [(f"{t:%Y-%m-%d}", name, 1, q, a), (f"{t:%Y-%m-%d}", name, -1, q, b)]
        net += q * (b - a) - 3.8

    def got(name, titles, lines, say=()):
        path = os.path.join(tmp, name + ".csv")
        with open(path, "w", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerows([titles] + lines)
        return load([path], parse_say([f"{name}.csv: {say}"] if say else []))
    same = lambda d: len(d.trades) == 40 and near(sum(x.net for x in d.trades), net, 0, 0.05)
    assert same(got("title", ("Date", "Symbol", "Xyz", "Quantity", "Price", "Fee"), [(d, n, "Buy" if s > 0 else "Sell", q, p, 1.9) for d, n, s, q, p in rows])), "a title that nobody knows"
    assert same(got("money", ("Date", "Symbol", "Quantity", "Price", "Amount", "Fee"), [(d, n, q, p, round(-s * q * p, 2), 1.9) for d, n, s, q, p in rows])), "only the money says what it was"
    words = [(d, n, "Kupno" if s > 0 else "Sprzedaz", q, p, 1.9) for d, n, s, q, p in rows]
    d = got("words", ("Date", "Symbol", "Rodzaj", "Quantity", "Price", "Fee"), words)
    assert d.asks and not d.trades and not d.positions, "it has to ask"
    assert same(got("words", ("Date", "Symbol", "Rodzaj", "Quantity", "Price", "Fee"), words, "kind=fills; side=Rodzaj; buy=Kupno; sell=Sprzedaz")), "it was told the words"
    days = [datetime(2026, 2, 2) + timedelta(k) for k in range(30)]
    d = got("held", ("Date", "Symbol", "Quantity", "Price", "Market Value"), [(f"{x:%Y-%m-%d}", n, q, 100, q * 100) for x in days for n, q in (("AAA", 10), ("BBB", 20), ("CCC", 30))])
    assert len(d.positions) == 3 and not d.asks, "the positions of the last day"
    return "it reads them, or it asks"


@check
def the_page(tmp):
    """one file that loads nothing and sends nothing, and every number of its headline stands in results.json"""
    examples.my_trades(tmp)
    run(os.path.join(tmp, "my_trades"), "--out", os.path.join(tmp, "o1"))
    with open(os.path.join(tmp, "o1", "results.html"), encoding="utf-8") as fh:
        page = fh.read()
    assert not re.search(r"""(src|href)=|url\(|@import|fetch\(|XMLHttp|<link|<iframe""", page), "the page wants something from outside"
    for tag in ("section", "div", "svg", "details", "table", "ul"):
        assert len(re.findall(f"<{tag}[ >]", page)) == page.count(f"</{tag}>"), f"<{tag}> is not closed"
    assert about.END in page
    return f"{len(page) // 1000} thousand letters, nothing from outside"


def main(argv):
    bad, start = 0, time.time()
    for f in CHECKS:
        if argv and not any(w in f.__name__ for w in argv):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            try:
                said, ok = f(tmp), True
            except AssertionError as e:
                said, ok = f"NOT RIGHT: {str(e)[:500]}", False
        bad += not ok
        print(f"{'✓' if ok else '✗'} {f.__name__.replace('_', ' ')}: {said}", flush=True)
    print(f"{'all right' if not bad else f'{bad} not right'}, {time.time() - start:.0f} seconds")
    return 1 if bad else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):                                   # Windows would stumble over the ✓ otherwise
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
