"""pt_l2_research_v2.py (Live/paper_trading V2_0, L2, REPLAY for STRATEGY, 22 Nov 2026): THE PRICE PATHS of the referee, read only.
One interface (PriceSource.path(coin, t0_us, t1_us) -> Path), two sources:
  ResearchPriceSource(root, window, seal_day)   the research lab_days store through THE ONE READER: lab3.days.Days(root, 'research') and
      lab3.bins.read_bins (the pinned copies in tree/team/LAB3/code/lab3; law.py inside lab3.days is the seal behind the window).
  PlantedPriceSource(paths, window, seal_day)    planted bins for the tests, the same answers.
A day D holds the bins with te in (D 00:00, D+1 00:00] (lab3.bins check_bins). The caller window is checked BEFORE every open: a day
outside it is never opened; the path stops at the first day outside the window or not built (support_end_us = that day's start), and the
referee marks what needed it SUPPORT_UNAVAILABLE. A coin with no row in a day's PRICE index (or a coins_missing coin) gives NOT_LISTED
when no day of the range lists it. opened_days: every day opened, for the NoRead test."""
import os
from bisect import bisect_right
from dataclasses import dataclass

from pt_l0_base import DAY_US, Refused, day_start_us
from pt_l1_decisions_v2 import check_window, day_of_us


@dataclass(frozen=True)
class Path:
    coin: str
    te: list
    px: list
    hi: list
    lo: list
    support_end_us: int
    listed: bool
    tl: tuple = ()     # the last trade time of each bin (us; lab3 field tl): the fill (fill_v2) reads it


def bin_day(te_us):
    """the day whose PRICE part holds the bin that ends at te_us: (D 00:00, D+1 00:00]"""
    return day_of_us(te_us - 1)


def _days(t0_us, t1_us):
    d, out = bin_day(t0_us + 1), []
    while day_start_us(d) < t1_us:
        out.append(d)
        d = day_of_us(day_start_us(d) + DAY_US)
    return out


class PriceSource:
    def __init__(self, window, seal_day):
        self.window = check_window(window, seal_day)
        self.opened_days = set()
        self._cache = {}                     # (coin, day) -> (listed, te list, bins) or None: each coin-day read once a run

    def _coin_day(self, coin, day):
        """-> (listed, [(te, px, hi, lo, tl)]) or None when the day is not built"""
        raise NotImplementedError

    def path(self, coin, t0_us, t1_us):
        te, px, hi, lo, tl, listed = [], [], [], [], [], False
        end = t1_us
        days = _days(t0_us, t1_us)
        for key in [k for k in self._cache if k[0] == coin and k[1] < days[0]]:
            del self._cache[key]                 # paths are asked in time order: an earlier day is not asked again (memory bound)
        for d in days:
            if not self.window[0] <= d <= self.window[1]:
                end = day_start_us(d); break
            if (coin, d) not in self._cache:
                got = self._coin_day(coin, d)
                self.opened_days.add(d)
                self._cache[(coin, d)] = None if got is None else (got[0], [b[0] for b in got[1]], got[1])
            got = self._cache[(coin, d)]
            if got is None:
                end = day_start_us(d); break
            listed = listed or got[0]
            for b in got[2][bisect_right(got[1], t0_us):bisect_right(got[1], t1_us)]:
                te.append(b[0]); px.append(b[1]); hi.append(b[2]); lo.append(b[3]); tl.append(b[4])
        return Path(coin, te, px, hi, lo, min(end, t1_us), listed, tuple(tl))


class CutView:
    """THE PROVIDER: the one way a brain whose run counts for research money reads prices. It
    answers path() with only the bins known at or before cut_us (bin end + lag <= cut); nothing later is reachable through it."""

    def __init__(self, source, cut_us, lag_us):
        self._src, self.cut_us, self._lag = source, cut_us, lag_us

    def path(self, coin, t0_us, t1_us):
        last = min(t1_us, self.cut_us - self._lag)
        if last <= t0_us:
            return Path(coin, [], [], [], [], t0_us, False)
        p = self._src.path(coin, t0_us, last)
        return Path(coin, p.te, p.px, p.hi, p.lo, min(p.support_end_us, last), p.listed, p.tl)


class PlantedPriceSource(PriceSource):
    """paths = {coin: [(te, px, hi, lo) or (te, px, hi, lo, tl)]} (no tl: the last trade at the bin end); every day of the window is built;
    a coin not in paths is not listed"""

    def __init__(self, paths, window, seal_day):
        super().__init__(window, seal_day)
        self.paths = {}
        for c, v in paths.items():
            byd = self.paths.setdefault(c, {})
            for b in sorted(v):
                byd.setdefault(bin_day(b[0]), []).append(tuple(b[:4]) + ((b[4] if len(b) > 4 else b[0]),))

    def _coin_day(self, coin, day):
        if coin not in self.paths:
            return False, []
        return True, self.paths[coin].get(day, [])


class ResearchPriceSource(PriceSource):
    """the research lab_days root through lab3 (the pinned copy tree/team/LAB3/code, on the import path set by paper_trading.sh)"""

    def __init__(self, root, window, seal_day):
        super().__init__(window, seal_day)
        from lab3 import bins as LB, days as LDY   # the one reader (pinned copy)
        self.LB, self.LDY = LB, LDY
        self.days = LDY.Days(root, 'research')
        self.root = root

    def _coin_day(self, coin, day):
        if not os.path.isdir(os.path.join(self.root, 'day=%d' % day)):
            return None
        try:
            off, a = self.LB.read_bins(self.days, day, [coin], fields=('te', 'px', 'hi', 'lo', 'tl'))
        except self.LDY.NotBuilt:
            return None
        n = int(off[1] - off[0])
        if n == 0:
            return False, []
        return True, list(zip(a['te'].tolist(), a['px'].tolist(), a['hi'].tolist(), a['lo'].tolist(), a['tl'].tolist()))
