#!/usr/bin/env python3
"""Give it any trading files. It finds out what they are, looks where money is lost and why, and makes one page with the results.

  python3 look.py <files or folders> [--out folder]          makes results.html (the page), results.json (the same in numbers) and a table for more questions
        --say "trades.csv: price=Avg Px; side=Way"           says which column is what, where the program asks
        --since 2026-03-01  --until 2026-06-30               only this time
        --cost 0.2                                           what buying and selling again costs in percent (only for a file with nothing but prices)
        --hold 3                                             how long to hold after each situation (only for a file with nothing but prices)
        --reasons reasons.csv                                what the news said about each fall, written by the reader of to_read.csv
  python3 look.py cut <folder with the results> --by hour --only "name=SOL side=short" --worst 3        one more question about the same trades

Python 3.9 or newer, nothing to install. Nothing leaves this computer.
"""
import argparse
import csv
import json
import os
import shlex
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import about, repeat                                              # noqa: E402
from parts.cells import moment                                               # noqa: E402
from parts.chance import gap, scatter, sums                                  # noqa: E402
from parts.files import CannotRead                                           # noqa: E402
from parts.load import load, parse_say                                       # noqa: E402
from parts.page import listed, nexts, page                                   # noqa: E402
from parts.tell import Tell                                                  # noqa: E402
from parts.what import Trade                                                 # noqa: E402
from parts.why import DAYS, Look, cash, luck                                 # noqa: E402

COLUMNS = ("name", "side", "in", "out", "size", "price in", "price out", "before fees", "fees", "result", "money", "mark", "trade of the day", "losses before", "minutes after a loss", "others open", "minutes held")
WAYS = {"hour": "hour", "weekday": "weekday", "name": "name", "coin": "name", "side": "side", "size": "size", "month": "month", "mark": "tag", "trade-of-the-day": "nth", "after-loss": "row", "others-open": "open"}


def clean(x):
    """what goes into results.json"""
    if isinstance(x, float):
        return float(f"{x:.6g}")
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items() if k not in ("picture", "inside")}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    return str(x) if isinstance(x, (datetime, date)) else x


def table(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(rows)


def text(x):
    return "" if x is None else f"{x:.10g}"


def save_trades(L, path):
    rows = []
    for i, t in enumerate(L.ts):
        rows.append([t.name, {1: "long", -1: "short"}.get(t.side, ""), t.t_in or "", t.t_out or "", text(t.size), text(t.p_in), text(t.p_out), text(t.gross), text(t.fee), text(t.net), t.cur, t.group,
                     L.nth[i] or "", "" if L.row[i] is None else L.row[i], text(L.wait[i]) if L.after[i] else "", "" if L.open[i] is None else L.open[i], text(L.hold[i])])
    table(path, COLUMNS, rows)


def trades_of(folder):
    """the trades that were saved with the results"""
    path, out = os.path.join(folder, "trades.csv"), []
    if not os.path.exists(path):
        raise CannotRead(f"there is no trades.csv in {folder}. Run me on the files first")
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            num = lambda k: float(r[k]) if r[k] else None
            at = lambda k: datetime.fromisoformat(r[k]) if r[k] else None
            out.append(Trade(name=r["name"], side={"long": 1, "short": -1}.get(r["side"]), t_in=at("in"), t_out=at("out"), size=num("size"), p_in=num("price in"), p_out=num("price out"), gross=num("before fees"), fee=num("fees") or 0.0, net=num("result"), cur=r["money"], group=r["mark"]))
    return out


def cut(argv):
    """one more question about the same trades"""
    p = argparse.ArgumentParser(prog="look.py cut")
    p.add_argument("folder")
    p.add_argument("--by", choices=sorted(WAYS))
    p.add_argument("--only", default="", help='such as "name=SOL side=short hour=20-23 weekday=Friday month=2026-03", and name=\'Two Words\'')
    p.add_argument("--worst", type=int, default=0, help="show so many of the worst trades")
    p.add_argument("--best", type=int, default=0)
    a = p.parse_args(argv)
    L = Look(trades_of(a.folder))
    keep = list(range(len(L.ts)))
    for k, v in (x.split("=", 1) for x in shlex.split(a.only) if "=" in x):
        lo, _, hi = v.partition("-") if k == "hour" else (v, "", "")
        test = {"name": lambda i: L.ts[i].name.lower() == v.lower(), "side": lambda i: L.ts[i].side == {"long": 1, "short": -1}.get(v.lower()), "hour": lambda i: (L.when[i].hour - int(lo)) % 24 <= (int(hi or lo) - int(lo)) % 24,
                "weekday": lambda i: DAYS[L.when[i].weekday()].lower().startswith(v.lower()[:3]), "month": lambda i: f"{L.when[i]:%Y-%m}" == v, "mark": lambda i: L.ts[i].group == v}.get(k)
        if not test:
            raise CannotRead(f"--only knows name, side, hour, weekday, month and mark, not {k}")
        keep = [i for i in keep if test(i)]
    if not keep:
        raise CannotRead("there are no such trades")
    say, y, got = (lambda x: cash(x, L.cur, True)), L.net, set(keep)
    s, rest = sum(y[i] for i in keep), sum(y) - sum(y[i] for i in keep)
    print(f"{len(keep):,} trade{'' if len(keep) == 1 else 's'}: {say(s)}, {say(s / len(keep))} each, {100 * sum(y[i] > 0 for i in keep) / len(keep):.0f} of 100 won. The other {len(y) - len(keep):,}: {say(rest)}")
    if 10 <= len(keep) <= len(y) - 5:
        _, p1 = gap(sums((y[i] for i in keep), (L.block[i] for i in keep)), sums(y, L.block), scatter(y))
        print(f"Different from the others by luck alone: {luck(p1)}. This counts only if you asked before you saw that it looks bad.")
    elif len(keep) < 10:
        print("Too few trades to say anything about the reason.")
    if a.by:
        t = Tell.__new__(Tell)
        t.L = L
        print(f"\n{a.by:<18}{'trades':>8}{'together':>14}{'each':>12}{'won of 100':>12}")
        for name, v in t.by(WAYS[a.by]):
            v = [i for i in v if i in got]
            if v:
                print(f"{name:<18}{len(v):>8,}{say(sum(y[i] for i in v)):>14}{say(sum(y[i] for i in v) / len(v)):>12}{100 * sum(y[i] > 0 for i in v) / len(v):>12.0f}")
    for word, k, order in (("worst", a.worst, 1), ("best", a.best, -1)):
        for i in sorted(keep, key=lambda i: order * y[i])[:k]:
            t = L.ts[i]
            print(f"{word}: {t.name} {({1: 'long', -1: 'short'}).get(t.side, '')} {t.t_in or ''} to {t.t_out or ''}, size {cash(t.size, L.cur) if t.size else '?'}: {say(y[i])}")
    return 0


def only_from(d, since, until):
    """--since and --until"""
    def at(s, more):
        t = moment(s)
        if s and not t:
            raise CannotRead(f"{s!r} is not a day such as 2026-03-01")
        return t + timedelta(days=more) if t else None
    a, b = at(since, 0) or datetime.min, at(until, 1) or datetime.max
    if since or until:
        d.trades = [t for t in d.trades if a <= (t.t_in or t.t_out) < b]
        d.orders = [o for o in d.orders if o["t"] and a <= o["t"] < b]
        d.news = [n for n in d.news if a <= n[0] < b]
        if not d.trades and not d.orders:
            d.prices = {k: [r for r in v if a <= r[0] < b] for k, v in d.prices.items()}


def write_falls(found, folder):
    """what somebody has to read, to say why each of them fell"""
    rows = [(f["nr"], f["t"].date(), f["name"], f"{100 * f['fall']:.1f}%", " | ".join(f["texts"])) for f in found if f["texts"]]
    table(os.path.join(folder, "to_read.csv"), ("nr", "day", "name", "fall", "news"), rows)
    return len(rows)


def ask(asks):
    print("ASK. I do not understand this yet. Look at the first rows, find out what each column is, and run me again with --say:")
    for _, q in asks:
        print("\n" + q)
    print('\nExample: --say "file.csv: kind=fills; time=Title; symbol=Title; side=Title; qty=Title; price=Title; fee=Title"')
    print("kinds: trades (a row is a whole trade), fills (a row is one buy or one sell), orders, positions, prices, news, skip")
    print("names of the columns: time, time_in, time_out, symbol, side, qty, price, price_in, price_out, pnl, pct, fee, money, group (your own marks), share, value, decided, wanted, got, after, volume, open, high, low, close, text")
    print("When its words for buying and selling are not English: side=Title; buy=Word; sell=Word")


def run(argv):
    if argv[:1] == ["cut"]:
        return cut(argv[1:])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+")
    p.add_argument("--out", default="results")
    p.add_argument("--say", action="append", default=[])
    p.add_argument("--since", default="")
    p.add_argument("--until", default="")
    p.add_argument("--cost", type=float, default=0.2)
    p.add_argument("--hold", type=int, default=0)
    p.add_argument("--reasons", default="")
    a = p.parse_args(argv)
    d = load(a.files, parse_say(a.say))
    if d.asks and not d.sources:
        ask(d.asks)
        return 2
    only_from(d, a.since, a.until)
    os.makedirs(a.out, exist_ok=True)
    done, at = [], lambda name: os.path.join(a.out, name)
    if d.twins:
        block, res, cases = about.two_lists(*d.twins[0])
        done.append((block, res))
        table(at("differences.csv"), ("what", "day", "name", "in the first list", "in the second list", "money"), [about.case_row(c) for c in cases])
    if d.trades:
        block, res, L = about.trades(d)
        done.insert(0 if done and not done[0][1]["mistakes"] else len(done), (block, res))
        save_trades(L, at("trades.csv"))
    if d.orders:
        done.append(about.orders(d))
    if d.positions:
        done.append(about.positions(d))
    falls = None
    if d.prices and not done:
        if a.hold:
            repeat.HOLD = (a.hold,)
        reasons = []
        if a.reasons:
            with open(a.reasons, encoding="utf-8", newline="") as fh:
                reasons = [{k: (r.get(k) or "").strip() for k in ("nr", "why", "quote")} for r in csv.DictReader(fh)]
        got = about.prices(d, a.cost / 100, reasons)
        if got:
            done.append(got[:2])
            falls = got[2]
    if not done:
        print("I found nothing in these files that I can use.")
        for s in d.sources:
            print(f"{s['file']}: {s['kind']}, {s['rows']:,} rows" + (". News alone say nothing: I need prices too" if s["kind"] == "news" else ". Too few days: I need at least 60" if s["kind"] == "prices" else ""))
        for n, why in d.unused:
            print(f"{n}: {why}")
        return 2
    left = [x for b, _ in done for x in b["left"]] + about.left_out(d)
    more = [x for b, _ in done for x in b["next"]][:4]
    foot = [("What I used", listed(about.used(d))), ("What I left out, and what I am not sure of", listed(left)), ("Ask me more", nexts(more))]
    with open(at("results.html"), "w", encoding="utf-8") as fh:
        fh.write(page([b for b, _ in done], foot, about.END))
    res = dict(done[0][1], used=[f"{x} ({y})" if y else x for x, y in about.used(d)], left_out=[f"{x}. {y}" if y else x for x, y in left])
    if done[1:]:
        res["also"] = [r for _, r in done[1:]]
    with open(at("results.json"), "w", encoding="utf-8") as fh:
        json.dump(clean(res), fh, ensure_ascii=False, indent=1)
    for k, (b, r) in enumerate(done):
        print(("" if k == 0 else "\nALSO: ") + (r["headline"] if b["lead"] == r["answers"][0]["more"] else f"{r['headline']} {b['lead']}".strip()) + "\n")
        for n, x in enumerate(r["answers"][:3], 1):
            print(f"{n}. {x['say']} {x['more']}" + (f"\n   How sure: {x['sure']}" if x["sure"] else ""))
    if falls:
        n = write_falls(falls[0], a.out)
        if n and not a.reasons:
            print(f"\nREAD: {n} of these {len(falls[0])} falls have news, in {at('to_read.csv')}. To say which kind of news matters, write reasons.csv with the columns nr,why,quote.")
            print("why is one of: own numbers, other own news, whole industry, nothing in it. quote: the words of the news that say it, copied exactly. Then run me again with --reasons reasons.csv")
    if d.asks:
        print()
        ask(d.asks)
    print(f"\nThe page: {at('results.html')}\nThe same in numbers: {at('results.json')}")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):                                  # Windows would stumble over a € otherwise
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        sys.exit(run(sys.argv[1:]))
    except CannotRead as e:
        sys.exit(str(e)[:1].upper() + str(e)[1:] + ".")
