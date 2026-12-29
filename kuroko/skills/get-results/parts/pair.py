"""Whole trades out of single buys and sells. A trade begins when you have nothing of a name, and it ends when you have nothing of it again."""
from collections import Counter
from datetime import timedelta

from .what import Trade, middle


def merge(fills):
    """one order that was filled in pieces is one buy, not ten"""
    out, last = [], {}
    for f in fills:
        a = last.get(f.key)
        if a and not f.what and not a.what and a.sign == f.sign and (f.order == a.order if f.order and a.order else abs(f.t - a.t) <= timedelta(seconds=2) and (f.t.second or f.t.minute or f.t.hour or f.price == a.price)):
            q = a.qty + f.qty
            a.price, a.qty, a.fee = (a.price * a.qty + f.price * f.qty) / q, q, a.fee + f.fee
            a.pnl = None if a.pnl is None and f.pnl is None else (a.pnl or 0) + (f.pnl or 0)
            continue
        c = type(f)(**{k: getattr(f, k) for k in f.__slots__})
        out.append(c)
        last[f.key] = c
    return out


class Open:
    def __init__(self, f, sign):
        self.name, self.sign, self.t, self.cur, self.group, self.mult = f.name, sign, f.t, f.cur, f.group, f.mult
        self.qty = self.bought = self.cost = self.sold = self.got = self.peak = self.fee = 0.0
        self.pnl, self.entries, self.exits, self.last = None, [], 0, f.t

    def add(self, f, q, fee):
        self.entries.append((f.t, q, f.price, self.cost / self.qty if self.qty else None))
        self.qty, self.cost, self.bought, self.fee = self.qty + q, self.cost + q * f.price, self.bought + q, self.fee + fee
        self.peak = max(self.peak, self.qty)

    def cut(self, f, q, fee):
        avg = self.cost / self.qty
        self.got, self.sold, self.exits, self.last = self.got + q * f.price, self.sold + q, self.exits + 1, f.t
        self.pnl = f.pnl if self.pnl is None else self.pnl + (f.pnl or 0)
        self.gross = getattr(self, "gross", 0.0) + self.sign * (f.price - avg) * q * self.mult
        self.qty, self.cost, self.fee = self.qty - q, self.cost - avg * q, self.fee + fee

    def trade(self, whole=True):
        """the trade, or the part of it that is over"""
        part = 1.0 if whole else self.sold / self.bought
        t = Trade(name=self.name, side=self.sign, t_in=self.t, t_out=self.last, qty=self.sold, p_in=sum(q * p for _, q, p, _ in self.entries) / self.bought, p_out=self.got / self.sold,
                  gross=self.gross, fee=self.fee * part, group=self.group, cur=self.cur, n_in=len(self.entries), n_out=self.exits)
        t.net, t.size, t.file = t.gross - t.fee, t.p_in * t.qty * self.mult, self.pnl
        worse = [(q, p) for _, q, p, avg in self.entries if avg and self.sign * (p - avg) < -0.001 * avg]
        if worse:                                                            # bought more while it was losing: what did that part bring?
            t.added = sum(self.sign * (t.p_out - p) * q * self.mult for q, p in worse), sum(q * p * self.mult for q, p in worse), len(worse)
        return t


def walk(fills, shorts):
    trades, left, now, begun, covered = [], Counter(), {}, 0, 0
    for f in fills:
        o = now.get(f.key)
        if f.what == "split":
            if o and f.qty > 0:
                o.qty, o.bought, o.peak = o.qty + f.qty, o.bought + f.qty, o.peak + f.qty
                left["splits taken in"] += 1
            continue
        if f.what == "end":
            if o:
                f.qty, f.sign = o.qty, -o.sign
                o.cut(f, o.qty, f.fee)
                trades.append(o.trade())
                del now[f.key]
            continue
        want = f.sign if f.long is None else (1 if f.long else -1)
        rest, fee = f.qty, f.fee
        if o and o.sign != f.sign:
            q = min(rest, o.qty)
            o.cut(f, q, fee * q / f.qty)
            rest, fee = rest - q, fee * (rest - q) / f.qty
            if o.qty <= 0.01 * o.peak:
                covered += o.sign < 0
                trades.append(o.trade())
                del now[f.key]
                if rest <= 0.01 * f.qty:
                    continue
                o = None
            else:
                continue
        elif o is None and want != f.sign or (o is None and f.sign < 0 and not shorts and f.long is None):      # it sells what it does not have: that was bought before the file begins
            left["sold, but bought before your file begins"] += 1
            if f.pnl:
                t = Trade(name=f.name, side=-f.sign, t_out=f.t, qty=rest, p_out=f.price, gross=f.pnl, fee=fee, net=f.pnl - fee, file=f.pnl, cur=f.cur, group=f.group)
                t.size = rest * f.price * f.mult
                trades.append(t)
            continue
        if o is None:
            o = now[f.key] = Open(f, f.sign)
            begun += f.sign < 0
        o.add(f, rest, fee)
    still = []
    for o in now.values():
        if o.exits:
            trades.append(o.trade(whole=False))
        still.append(o)
    return trades, left, still, begun, covered


def pair(found):
    """(trades, what was left out, what is still open, sentences about it)"""
    fills, notes = list(found.data), []
    if not any(f.t.hour or f.t.minute or f.t.second for f in fills):
        fills.sort(key=lambda f: (f.t, -f.sign))                             # only days in the file: what was bought that day comes before what was sold that day
    else:
        fills.sort(key=lambda f: f.t)
    fills = merge(fills)
    trades, left, still, begun, covered = walk(fills, True)
    if begun and covered < 0.5 * begun and not any(f.long is False for f in fills):
        trades, left, still, _, _ = walk(fills, False)
    both = [t for t in trades if t.file is not None and t.p_in]              # the broker says a result too: is it ours, and is it before or after the fees?
    if both:
        usual = middle([abs(t.gross) for t in both]) or 1
        before, after = middle([abs(t.file - t.gross) for t in both]), middle([abs(t.file - t.net) for t in both])
        hit = sum(min(abs(t.file - t.gross), abs(t.file - t.net)) <= 0.02 * abs(t.gross) + 0.02 * usual for t in both) / len(both)
        if hit >= 0.9:
            notes.append(f"checked: {hit * 100:.0f} of 100 results are the same as in your file")
        elif min(before, after) < 0.5 * usual or hit > 0.3:
            for t in both:                                                   # the broker knows more, like a split or what stood there before
                t.net = t.file if after < before else t.file - t.fee
                t.gross = t.net + t.fee
            notes.append(f"the results are taken as they stand in your file: {hit * 100:.0f} of 100 were the same as counted from the prices")
        for t in trades:
            if not t.p_in and after < before:
                t.net, t.gross = t.file, t.file + t.fee
    return trades, left, still, notes
