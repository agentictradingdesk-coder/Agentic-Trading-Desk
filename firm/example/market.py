"""A market that does not exist: sixty shares, four years. We made it, so we know what is in it and what is not.

Four things are really there. A fifth was there for years and is gone when the year at the desk begins. Everything else that somebody finds in these
prices is luck. The agents do not know any of this, and neither does the desk.
"""
import datetime
import random

NAMES = ("ACORN ALDER AMBER ASH ASPEN BASIL BEECH BIRCH BRIAR CEDAR CHERRY CLOVER COPPER CORAL CYPRESS DAISY ELDER ELM FERN FIG FIR FLINT GINGER GORSE GRANITE HAZEL HEATH HICKORY HOLLY "
         "IRIS IVY JASPER JUNIPER LARCH LAUREL LINDEN LOTUS MAPLE MOSS MYRTLE NUTMEG OAK OLIVE ONYX OPAL PALM PEARL PINE POPLAR QUARTZ REED ROWAN RUBY SAGE SLATE SPRUCE TEAK THYME WALNUT WILLOW").split()
HISTORY, YEAR = 760, 250
REAL = ("falls-come-back", "busy-rises-go-on", "fourth-day-down", "turn-of-the-month")          # what is really in the market. The last one is too rare to be proven
GONE = "new-highs-go-on"                                                     # and what was there for years, and then everybody knew it
SIZE = {"fall": 0.0022, "busy rise": 0.0022, "streak": 0.0028, "month": 0.0018, "high": 0.0017}       # so much a day it adds to a share, on the days after


def days(first, n):
    out = []
    while len(out) < n:
        if first.weekday() < 5:
            out.append(first)
        first += datetime.timedelta(1)
    return out


def middle(values):
    return sorted(values)[len(values) // 2]


class Market:
    def __init__(self, seed=2026, size=SIZE):
        r = random.Random(seed)
        self.days = days(datetime.date(2022, 11, 7), HISTORY + YEAR)
        self.date = [d.isoformat() for d in self.days]
        self.first = HISTORY                                                   # the first day of the year at the desk
        n = len(self.days)
        ends = {k for k in range(1, n) if self.days[k].month != self.days[k - 1].month}
        turn = {k + x for k in ends for x in (-1, 0, 1, 2)}                     # the last day of a month and the first three of the next
        self.crash = HISTORY + 205                                              # one bad day for everybody, late in the year
        self.open, self.high, self.low, self.close, self.volume = {}, {}, {}, {}, {}
        mood, all_ = 0.0, []
        for k in range(n):
            mood = 0.97 * mood + r.gauss(0, 0.0002)
            all_.append(-0.0008 + mood + r.gauss(0, 0.004) + (size["month"] if k in turn else 0) - (0.06 if k == self.crash else 0))
        for name in NAMES:
            wild, beta, last = 0.006 + 0.009 * r.random(), 0.6 + 0.8 * r.random(), 15 + 200 * r.random() ** 2
            o, h, lo, c, v, moves, usual, back, on, bounce, top, slow = [], [], [], [], [], [], [], 0, 0, 0, 0, 0.0
            volume = 10 ** (4.6 + 1.2 * r.random())
            for k in range(n):
                slow = 0.985 * slow + r.gauss(0, 0.00012)                       # a slow drift of its own
                own = r.gauss(0, wild) if r.random() > 0.02 else r.gauss(0, wild * 3.4)
                move = beta * all_[k] + own + slow + sum(size[what] for what, left in (("fall", back), ("busy rise", on), ("streak", bounce), ("high", top)) if left > 0)
                back, on, bounce, top = back - 1, on - 1, bounce - 1, top - 1
                if k % 5 == 0:                                                  # what is usual for this name: the middle of its last 60 days
                    now = max(middle([abs(x) for x in moves[-60:]] or [0.01]), 0.001)
                busy = r.lognormvariate(0, 0.35) * (1 + 14 * abs(move)) * (2.4 if r.random() < 0.05 else 1)
                usual.append(now), moves.append(move), v.append(int(volume * busy))
                if move < -2.6 * now:
                    back = 3
                if move > 1.6 * now and k > 21 and v[k] > 2 * middle(v[k - 20:k]):
                    on = 4
                if k > 4 and max(moves[-4:]) < 0:
                    bounce = 2
                op, cl = last * (1 + move * 0.2 + r.gauss(0, 0.001)), last * (1 + move)
                if 40 < k < HISTORY and cl >= max(c[-40:]):                       # it was there for years, and then everybody knew it
                    top = 5
                o.append(op), c.append(cl)
                h.append(max(op, cl) * (1 + abs(r.gauss(0, wild * 0.3)))), lo.append(min(op, cl) * (1 - abs(r.gauss(0, wild * 0.3))))
                last = cl
            self.open[name], self.high[name], self.low[name], self.close[name] = ([round(x, 2) for x in y] for y in (o, h, lo, c))
            self.volume[name] = v

    def rows(self, first, last):
        """the price file: date, name, open, high, low, close, volume, from day number first to last"""
        return [(self.date[k], n, f"{self.open[n][k]:.2f}", f"{self.high[n][k]:.2f}", f"{self.low[n][k]:.2f}", f"{self.close[n][k]:.2f}", self.volume[n][k]) for k in range(max(first, 0), last + 1) for n in NAMES]
