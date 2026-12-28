"""The money part of the desk: prices, orders, what was bought and sold, what it brought, and the limits.

An order that breaks a limit does not go out, whoever wants it. After a loss that is too big everything stops by itself. The desk never talks to a broker: it writes
the orders that may go out into orders/to_send.csv, your own system takes them from there and writes what really happened into orders/fills.csv.
"""
import csv
import datetime
import math
import os

from . import events
from .record import sha, sha_file

FILLS, SEND, STORE, LAST = os.path.join("orders", "fills.csv"), os.path.join("orders", "to_send.csv"), os.path.join("data", "prices.csv"), os.path.join("data", "last.csv")
COLUMNS = ("date", "name", "open", "high", "low", "close", "volume", "split", "dividend")
FRESH = 5                                                                    # prices older than so many days of the calendar are no prices
OFF = 0.5                                                                    # percent. So far a real price may lie outside of its day: another exchange, another second


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        fh.seek(0)
        return [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh, delimiter=max(",;\t|", key=head.count))]


def write(path, head, lines, how="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    to = path if how == "a" else path + ".new"
    with open(to, how, encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        if how == "w":
            w.writerow(head)
        w.writerows(lines)
    if how == "w":
        os.replace(to, path)


def tidy(x):
    """units without the dust of adding up: 0.1 + 0.2 is 0.3 here"""
    x = round(x, 8)
    return int(x) if x == int(x) else x


class Money:
    def pieces(self, x):
        """so many units, in the smallest piece that can be traded: whole shares, or thousandths of a coin"""
        s = self.page.orders.smallest
        return tidy(math.floor(abs(x) / s + 1e-9) * s * (1 if x >= 0 else -1))

    # ------------------------------------------------ prices
    def at(self, *where):
        return os.path.join(self.folder, *where)

    def price_store(self):
        """all prices the desk has seen. Only the desk writes them"""
        path = self.at(STORE)
        if self.days and (not os.path.isfile(path) or sha_file(path) != self.days[-1]["store"]):
            if os.path.isfile(path):
                with open(path, "rb") as fh:
                    first = fh.read(self.days[-1]["store_size"])
                if sha(first) == self.days[-1]["store"]:                          # the power went off while a new day was added: that day is added again
                    with open(path, "wb") as fh:
                        fh.write(first)
                    return path
            raise self.no(f"{STORE} is not as the desk left it on {self.days[-1]['day']}. Somebody changed it. Put the old one back.")
        return path

    def last_in_store(self):
        """the last price of each name, as the store has it"""
        return {r["name"]: float(r["close"]) for r in rows(self.at(STORE))}

    def price_file(self):
        path = self.at(STORE)
        if not os.path.isfile(path):
            raise self.no(f"There are no prices yet: {STORE}. A table with date, name, close, and if you have them open, high, low, volume, split, dividend.")
        return path

    def happened(self):
        """every split and dividend in the store"""
        with open(self.price_file(), encoding="utf-8-sig") as fh:
            head = fh.readline().lower()
        return events.events(rows(self.at(STORE))) if "split" in head or "dividend" in head else {}

    def prices_for_tests(self):
        """the file with all prices, splits and dividends taken out"""
        path, happened = self.price_file(), self.happened()
        if happened:
            path = self.at("data", "made", "prices.csv")
            events.write(path, rows(self.at(STORE)), happened)
        return path

    def prices(self):
        """the last price of each name"""
        if self.last_prices is None:
            path = self.at(LAST)
            if not self.days:
                raise self.no("There are no prices yet. First: python3 desk.py day")
            if not os.path.isfile(path) or sha_file(path) != self.days[-1]["last"]:
                self.price_store()                                               # somebody changed it, or it got lost: it is written anew from the store
                self.write_last(self.last_in_store())
                if sha_file(path) != self.days[-1]["last"]:
                    raise self.no(f"{LAST} does not fit the record of {self.days[-1]['day']}.")
            self.last_prices = {r["name"]: float(r["close"]) for r in rows(path)}
        return self.last_prices

    def write_last(self, last):
        write(self.at(LAST), ("name", "close"), sorted((n, f"{p:.10g}") for n, p in last.items()))

    # ------------------------------------------------ what there is. All of it follows from the record
    def money(self):
        return self.days[-1]["money"] if self.days else float(self.page.money)

    def made(self, idea, kind):
        return self.days[-1]["made"].get(idea, {}).get(kind, 0.0) if self.days else 0.0

    def held(self, idea, name, kind):
        return self.units.get((idea, name, kind), 0)

    def coming(self, idea=None, name=None, paper=False, but=0):
        """[(order, units with sign)] of the orders that are out or wait for a signature"""
        return [(o, (o["units"] - o["filled"]) * (1 if o["side"] == "buy" else -1)) for o in self.orders.values() if o["state"] in ("open", "asks") and o["paper"] == paper and o["n"] != but
                and (idea is None or o["idea"] == idea) and (name is None or o["name"] == name)]

    def exposure(self, kind, idea=None):
        """{name: what is held of it, at the last prices}"""
        out, last = {}, self.prices() if self.units else {}
        for (i, name, k), units in self.units.items():
            if k == kind and units and (idea is None or i == idea):
                out[name] = out.get(name, 0.0) + units * last.get(name, 0.0)
        return out

    def trades_of(self, i):
        """the finished trades of an idea since it came to where it is: from nothing to nothing. cost is in percent, for getting in and out"""
        kind = self.stage(i).trades == "on paper"
        fills = sorted((f for o in self.orders.values() if o["idea"] == i.name and o["paper"] == kind and o["n"] > i.n for f in o.get("fills", [])), key=lambda f: f["n"])
        open_, out, happened = {}, [], self.happened() if fills else {}
        for f in fills:
            o = self.orders[f["order"]]
            t = open_.setdefault(o["name"], {"units": 0, "known": o["day"], "in": f["day"], "bought": [], "sold": [], "cost": 0.0})
            price, more = events.since(happened, o["name"], f["day"])               # as if every split and dividend since then had been there already
            t["units"] = tidy(t["units"] + f["units"] * more * (1 if o["side"] == "buy" else -1))
            t["cost"] += f["cost"]
            t["bought" if o["side"] == "buy" else "sold"].append((f["units"] * more, f["price"] * price))
            if abs(t["units"]) < self.page.orders.smallest * (1 if happened.get(o["name"]) else 1e-6):       # a split can leave less than one piece
                side = "long" if self.orders[f["order"]]["side"] == "sell" else "short"
                first, then = (t["bought"], t["sold"]) if side == "long" else (t["sold"], t["bought"])
                mean = lambda x: sum(u * p for u, p in x) / sum(u for u, _ in x)              # noqa: E731
                out.append((o["name"], side, t["known"], t["in"], f["day"], f"{mean(first):.6g}", f"{mean(then):.6g}", f"{100 * t['cost'] / sum(u * p for u, p in first):.3f}"))
                del open_[o["name"]]
        return out

    # ------------------------------------------------ orders
    def closes(self, idea, name, side, units, paper, but=0):
        """does this order only make something smaller that is there already?"""
        have = self.held(idea, name, "paper" if paper else "money") + sum(u for o, u in self.coming(idea, name, paper, but) if (u > 0) == (side == "buy"))
        return have != 0 and (have > 0) == (side == "sell") and units <= abs(have)

    def percent(self, o):
        return 100 * o["units"] * o["price"] / self.money()

    def must_be_signed(self, o):
        """a big order, and also the small one with which something small becomes big: nobody gets around a signature in slices"""
        if o["paper"]:
            return False
        if self.stopped or self.closes(o["idea"], o["name"], o["side"], o["units"], o["paper"], o["n"]):
            return bool(self.stopped)
        would = self.held(o["idea"], o["name"], "money") + sum(u for _, u in self.coming(o["idea"], o["name"], False, o["n"])) + o["units"] * (1 if o["side"] == "buy" else -1)
        return max(self.percent(o), 100 * abs(would) * o["price"] / self.money()) > self.page.orders.sign_over

    def against(self, idea, name, side, units, price, n=0):
        """every reason why this order may not go out. None: it may"""
        i, out, page = self.ideas.get(idea), [], self.page
        if not i:
            return [f"there is no idea {idea!r}. Every order belongs to an idea"]
        stage = self.stage(i)
        paper = stage.trades == "on paper"
        if name not in self.prices():
            return [f"there is no price of {name} on {self.days[-1]['day']}"]
        last = self.prices()[name]
        if abs(price / last - 1) * 100 > page.orders.price_off + 1e-9:
            out.append(f"{price:g} is {abs(price / last - 1) * 100:.0f}% away from the last price ({last:g}), and {page.orders.price_off:g}% is the limit")
        today = datetime.date.fromisoformat(self.record.clock()[:10])
        old = (today - datetime.date.fromisoformat(self.days[-1]["day"])).days
        if old > FRESH:
            out.append(f"the last prices are {old} days old")
        if self.closes(idea, name, side, units, paper, n):                       # smaller is always allowed
            return out
        if self.stopped:
            out.append(f"the desk is stopped ({self.stopped['why']})")
        if self.changed(i):
            out.append(self.changed(i))
        if not stage.trades:
            return out + [f"{idea} is on {stage.name}, and nothing trades there"]
        money, value, sign = self.money(), units * price, 1 if side == "buy" else -1
        part = lambda x: 100 * x / money                                           # noqa: E731
        if i.tried and not n and not self.changed(i):                              # a program can follow its rule, so nobody adds a trade that looks good to them
            wants, percent, _ = self.the_rule_wants(i)[1].get(name, ("", 0, ""))
            coming = part(abs(sum(u * o["price"] for o, u in self.coming(idea, name, paper))))
            if wants != side:
                out.append(f"the rule of {idea} does not want to {side} {name} tonight")
            elif part(value) + coming > 1.01 * percent + 0.005:
                out.append(f"the rule of {idea} wants {percent:.2f}% of {name}, and this would be {part(value) + coming:.2f}%")
        if part(value) > page.orders.biggest + 1e-9:
            out.append(f"it is {part(value):.2f}% of the money, and the biggest order is {page.orders.biggest:g}%")
        given = [o for o in self.orders.values() if o["day"] == self.days[-1]["day"] and o["n"] != n and o["who"] != "desk" and o["state"] != "refused"]
        if len(given) >= page.orders.a_day:
            out.append(f"there were {len(given)} orders today, and {page.orders.a_day:g} is the limit")
        same = [o for o in given if (o["idea"], o["name"], o["side"], o["units"]) == (idea, name, side, units) and o["state"] in ("open", "asks")]
        if same:
            out.append(f"it is the same as order {same[0]['n']} (was it sent twice?)")
        kind = "paper" if paper else "money"

        def after(idea=None):
            """what would be held after this order and all that are still coming, by name"""
            have = self.exposure(kind, idea)
            for o, u in self.coming(idea, None, paper, n):
                have[o["name"]] = have.get(o["name"], 0.0) + u * o["price"]
            have[name] = have.get(name, 0.0) + sign * value
            return have
        most = stage.money or next((s.money for s in page.stages if s.money), 100)
        mine = part(sum(abs(v) for v in after(idea).values()))
        if mine > most + 1e-9:
            out.append(f"{idea} would hold {mine:.2f}% of the money, and on {stage.name} it gets {most:g}%")
        if not paper:
            whole = after()
            if part(abs(whole[name])) > page.limits.one_name + 1e-9:
                out.append(f"the desk would hold {part(abs(whole[name])):.1f}% in {name}, and {page.limits.one_name:g}% is the limit for one name")
            if part(sum(abs(v) for v in whole.values())) > page.limits.all_together + 1e-9:
                out.append(f"all together would be {part(sum(abs(v) for v in whole.values())):.0f}% of the money, and {page.limits.all_together:g}% is the limit")
        return out

    def order(self, who, idea, name, side, percent=0, limit=None, why=""):
        """an agent wants to buy or sell. side: buy, sell, or close for everything that is held of it"""
        self.open_()
        with self.record.alone():
            agent = self.page.agent(who)
            if not agent or "orders" not in agent.may:
                raise self.refused(who, f"{who} does not give orders. The page says who may.", idea=idea, name=name, side=side)
            i = self.idea(idea)
            if self.changed(i) and i.stage:
                self.move_down(i, 0, "desk", self.changed(i))
                raise self.refused(who, f"{self.changed(i)}. It is back at the beginning, and what it held is closed.", idea=idea, name=name, side=side)
            last, paper = self.prices().get(name), self.stage(i).trades == "on paper"
            if side == "close":
                units = self.held(idea, name, "paper" if paper else "money")
                if not units:
                    raise self.refused(who, f"{idea} holds nothing of {name}.", idea=idea, name=name, side=side)
                side, units = ("sell" if units > 0 else "buy"), abs(units)
            elif side not in ("buy", "sell"):
                raise self.no(f"side is {side!r}. It can be: buy, sell, close")
            elif not isinstance(percent, (int, float)) or isinstance(percent, bool) or not 0 < percent < 1e6:
                raise self.no("percent has to be a number above 0: how much of all the money")
            elif limit is not None and not 0 < limit < 1e15:
                raise self.no("limit has to be a price above 0, or left out")
            else:
                units = self.pieces(percent / 100 * self.money() / (limit or last or 1))
            if last and not units:
                raise self.refused(who, f"{percent:g}% is less than {self.page.orders.smallest:g} of {name}, the smallest piece that can be traded.", idea=idea, name=name, side=side)
            bad = self.against(idea, name, side, units, limit or last or 0.0)
            if bad:
                raise self.refused(who, f"{side} {name}: " + "; ".join(bad) + ".", idea=idea, name=name, side=side, percent=percent)
            return self.give(who, idea, name, side, units, limit or last, paper, why)

    def give(self, who, idea, name, side, units, price, paper, why):
        """writes an order down and lets it go out, or asks for a signature"""
        far = price * (1 + (1 if side == "buy" else -1) * self.page.orders.price_off / 100)
        line = self.record.write(who, "order", idea=idea, name=name, side=side, units=units, price=price, limit=round(far, 6), day=self.days[-1]["day"], paper=paper, why=why)
        o = self.orders[line["n"]]
        words = f"{side} {units} {name}, {self.percent(o):.2f}% of the money"
        if self.must_be_signed(o):
            q = self.ask(who, "order", f"{idea} wants to {words}, not {'above' if side == 'buy' else 'below'} {far:g}. {why}".strip(), order=o["n"])
            return f"Order {o['n']}: {words}. It waits for a signature, question {q['n']}."
        self.record.write("desk", "approved", order=o["n"])
        self.write_out()
        return f"Order {o['n']}: {words}. " + ("It is on paper." if paper else "It goes out.")

    def refused(self, who, words, **what):
        """a no is worth remembering too"""
        self.record.write(who, "refused", tried=what, why=words)
        return self.no(words)

    def write_out(self):
        """orders/to_send.csv: what may go out right now, and nothing else"""
        lines = [(o["n"], o["day"], o["idea"], o["name"], o["side"], o["units"] - o["filled"], f"{o['limit']:g}", " ".join(self.signers(o))) for o in self.orders.values() if o["state"] == "open" and not o["paper"]]
        write(self.at(SEND), ("order", "day", "idea", "name", "side", "units", "limit", "signed_by"), lines)

    def signers(self, o):
        return next((q["yes"] for q in self.asks.values() if q["kind"] == "order" and q["order"] == o["n"]), [])

    # ------------------------------------------------ a day goes by
    def new_prices(self):
        """(the rows, where they come from): the newest prices that went through the ability the page names, or a file"""
        source = self.page.orders.prices
        if "/" in source or "." in source:
            path = self.at(source)
            if not os.path.isfile(path):
                raise self.no(f"There is no {source}.")
            return rows(path), source
        for e in reversed(self.works.values()):
            if e["ability"] == source:
                w = self.work(e["work"])
                if w.state == "finished":
                    if self.days and any(d.get("work") == e["work"] for d in self.days):
                        break
                    return rows(w.finished()), e["work"]
        raise self.no(f"There are no new prices that went through {source}.")

    def day(self):
        """takes the new prices, fills what is on paper, counts what everything brought, and stops what has to stop"""
        self.open_()
        said = []
        with self.record.alone():
            if self.behind.get(self.PROGRAMS) != self.programs():                    # who knows how they would count
                why = "the programs of the desk are not the ones that were signed"
                self.stop_now("desk", why)
                raise self.no(f"STOPPED: {why}. If that was on purpose, people sign it: python3 desk.py page")
            new, source = self.new_prices()
            store = self.at(STORE)
            if self.days:
                self.price_store()
                last = self.days[-1]["day"]
            else:
                last = max((r["date"][:10] for r in rows(store)), default="") if os.path.isfile(store) else ""
            days = sorted({r["date"][:10] for r in new if r["date"][:10] > last})
            if not days:
                raise self.no(f"The prices from {source} have no day after {last}.")
            today = self.record.clock()[:10]
            if days[-1] > today:                                                 # sixty days on paper cannot be had in one evening
                raise self.no(f"The prices from {source} have a day that has not been yet: {days[-1]}. Today is {today}.")
            if not self.days:                                                    # the first day: everything before it is history
                self.add_prices([r for r in new if last < r["date"][:10] < days[-1]])
                days = days[-1:]
            for d in days:
                said += self.one_day(d, {r["name"]: r for r in new if r["date"][:10] == d}, source)
            self.write_out()
        return "\n".join(said)

    def add_prices(self, new):
        path = self.at(STORE)
        if not os.path.isfile(path):
            write(path, [k for k in COLUMNS if not new or k in new[0]], [])
        with open(path, encoding="utf-8-sig") as fh:
            head = fh.readline().strip().split(",")
        write(path, head, [[r.get(k.strip().lower(), "") for k in head] for r in sorted(new, key=lambda r: (r["date"], r["name"]))], "a")

    def one_day(self, d, today, source):
        said, page = self.splits_and_dividends(d, today), self.page
        for o in [o for o in self.orders.values() if o["state"] == "open" and o["paper"]]:
            r = today.get(o["name"])
            if r:
                price = float(r.get("open") or r["close"])
                self.record.write("desk", "fill", order=o["n"], day=d, units=o["units"], price=price, cost=round(o["units"] * price * page.orders.cost / 100, 4))
            else:
                self.record.write("desk", "expired", order=o["n"], why=f"no price of {o['name']} on {d}")
        said += self.take_fills(d, today)
        self.prices() if self.days else None                                     # before the new ones come in
        self.add_prices(list(today.values()))
        for o in [o for o in self.orders.values() if o["state"] in ("open", "asks") and not o["paper"] and o["day"] < d]:
            q = next((q for q in self.open_questions() if q["kind"] == "order" and q["order"] == o["n"]), None)
            self.record.write("desk", "no", to=q["n"], why="the day is over") if q else self.record.write("desk", "expired", order=o["n"], why="the day is over")
        last = {**self.prices(), **{n: float(r["close"]) for n, r in today.items()}} if self.days else self.last_in_store()
        self.write_last(last)
        made, gone = {}, sorted({n for (_, n, _), u in self.units.items() if u and n not in today})
        for (idea, kind), cash in self.cash.items():
            made.setdefault(idea, {})[kind] = round(cash + sum(u * last[n] for (i, n, k), u in self.units.items() if (i, k) == (idea, kind) and u), 2)
        before = self.money()
        money = round(page.money + sum(m.get("money", 0) for m in made.values()), 2)
        month = next((x["money"] for x in reversed(self.days) if x["day"][:7] < d[:7]), self.days[0]["money"] if self.days else money)
        self.record.write("desk", "day", day=d, work=source, made=made, money=money, without_price=gone, store=sha_file(self.at(STORE)), store_size=os.path.getsize(self.at(STORE)),
                          last=sha_file(self.at(LAST)))
        said.append(f"{d}: {money:,.0f}, {100 * (money / before - 1):+.2f}% today" + (f". No price of {', '.join(gone)}, and the desk holds it" if gone else ""))
        for what, was, most in (("day", before, page.limits.lose_in_a_day), ("month", month, page.limits.lose_in_a_month)):
            lost = 100 * (1 - money / was)
            if lost > most and not self.stopped:
                said.append(self.stop_now("desk", f"{lost:.1f}% were lost in one {what}, and {most:g}% is the limit"))
        for i in self.ideas.values():
            said += self.still_good(i)
        return said

    def splits_and_dividends(self, d, today):
        """what is held and what is ordered of a share that was split, and what a share paid to whoever held it the evening before"""
        said = []
        for name, r in sorted(today.items()):
            (split, pays), price = events.of_day(r), float(r.get("open") or r["close"])
            has = any(u and n == name for (_, n, _), u in self.units.items())
            if split != 1 and (has or any(o["name"] == name and o["state"] in ("open", "asks") for o in self.orders.values())):
                self.record.write("desk", "split", name=name, times=split, price=price, day=d)
                said.append(f"{name}: {split:g} new ones for each old one.")
            if pays and has:
                self.record.write("desk", "dividend", name=name, each=pays, day=d)
                said.append(f"{name} pays {pays:g} for each one.")
        return said

    def still_good(self, i):
        """an idea that lost too much, that somebody changed, or that nobody proved again goes down by itself"""
        s = self.stage(i)
        if not s.trades:
            return []
        lost, may = i.made_before - self.made(i.name, "money"), i.give_up_at / 100 * s.money / 100 * self.money()
        why, to = "", 0
        if self.changed(i):
            why = self.changed(i)
        elif s.money and lost > may:
            why = f"it lost {lost:,.0f}, and it gives up at {may:,.0f}"
        elif s.again and self.days_left(i) < 0:
            why, to = f"nobody has proven it again for {s.again:g} trading days", i.stage - 1
        if not why:
            return []
        self.move_down(i, to, "desk", why)
        return [f"{i.name} goes down to {self.stage(i).name}: {why}."]

    def day_of(self, name, day):
        """the prices of one name on an older day"""
        return next((r for r in rows(self.at(STORE)) if r["date"][:10] == day and r["name"] == name), None) if os.path.isfile(self.at(STORE)) else None

    def take_fills(self, d, today):
        """what your own system says was bought and sold. Something that nobody allowed stops the desk"""
        path, said = self.at(FILLS), []
        all_ = rows(path) if os.path.isfile(path) else []
        for k, (n, units, price) in enumerate(self.taken):                       # what was counted already has to stand there as it was: a line that goes makes room for one that nobody sees
            r = all_[k] if k < len(all_) else {}
            if (r.get("order", "").strip(), tidy(float(r.get("units") or 0)), float(r.get("price") or 0)) != (str(n), units, price):
                return [self.wrong(f"{FILLS} was changed: line {k + 2} was order {n}, {units} at {price:g}, and now it {'says something else' if r else 'is gone'}")]
        for r in all_[len(self.taken):]:
            try:
                o, units, price, day = self.orders.get(int(r["order"])), tidy(float(r["units"])), float(r["price"]), str(datetime.date.fromisoformat((r.get("day") or d)[:10]))
                cost = float(r["cost"]) if r.get("cost") else round(units * price * self.page.orders.cost / 100, 4)        # nobody trades for nothing
                if not (0 < units < 1e15 and 0 < price < 1e15 and abs(cost) < units * price and day <= d):
                    raise ValueError
            except (KeyError, ValueError, OverflowError):
                return [self.wrong(f"a line in {FILLS} cannot be right: {', '.join(r.values())}")]
            if not o or o["paper"] or not o.get("was_out"):                       # taken back in the evening and traded at noon is fine: it had been out
                return [self.wrong(f"{units} were traded for order {r['order']}, and no such order was allowed to go out. Sort it out with your broker and take the line out of {FILLS}")]
            odd = ""                                                             # it happened, so it is counted. But people have to look
            row = today.get(o["name"]) if day == d else self.day_of(o["name"], day)
            low, high = (float((row or {}).get(k) or 0) for k in ("low", "high"))
            if units > o["units"] - o["filled"] + 1e-9:
                odd = f"order {o['n']} was for {o['units']} {o['name']}, and {tidy(units + o['filled'])} were traded"
            elif low and high and not low * (1 - OFF / 100) <= price <= high * (1 + OFF / 100):
                odd = f"order {o['n']} was filled at {price:g}, and on {day} {o['name']} was between {low:g} and {high:g}"
            elif price > o["limit"] * 1.0001 if o["side"] == "buy" else price < o["limit"] * 0.9999:
                odd = f"order {o['n']} was filled at {price:g}, and {o['limit']:g} was the limit"
            self.record.write("desk", "fill", order=o["n"], day=day, units=units, price=price, cost=cost)
            if odd:
                said.append(self.wrong(odd))
        return said

    def wrong(self, words):
        self.record.write("desk", "alarm", why=words)
        return self.stop_now("desk", words)
