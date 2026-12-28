"""The one fill rule: at which price would an order given at second t have been filled?

usage: fill(PriceView(coin, te, tl, px, hi, lo), t, side, 'taker') -> Fill(status, i, px)
why: book chapters 43 and 45

A price bin covers three seconds. te = its end, tl = the time of its last trade, px = that trade's price (all times whole
microseconds). The order is filled at the first bin whose last trade is strictly later than t + 3 seconds: our own order needs time to
reach the exchange, and a price from before that time is one we could not have had.
The answers: FILLED (i = the bin), or no trade at all with the reason:
  NO_DATA   there is no trade at all in the stretch we looked at
  STALE     no trade in the 60 seconds before the order: the price we decided on was old
  NO_FILL   no trade in the 60 seconds in which the order waited
  GAP       more than 40 seconds without a trade just before the fill: the price jumped over a hole
This is the public form of the lab's rule, written again from its description and tested with the referee's own tests.
"""
from bisect import bisect_right
from dataclasses import dataclass

US = 1_000_000


@dataclass(frozen=True)
class PriceView:
    coin: str
    te: object
    tl: object
    px: object
    hi: object
    lo: object


@dataclass(frozen=True)
class Fill:
    status: str
    i: int | None = None
    px: float | None = None


def fill(pv, t, side, kind, delay_us=3 * US, max_wait_us=60 * US, stale_us=60 * US, gap_us=40 * US):
    """side (+1 buy, -1 sell) and kind ('taker': we take the price that is there) are written down with every order; the bin is the same"""
    if side not in (1, -1) or kind != "taker":
        raise ValueError(f"side {side!r} or kind {kind!r}: only +1 or -1, and 'taker'")
    last_trades = [int(x) for x in pv.tl]
    if not last_trades:
        return Fill("NO_DATA")
    before = bisect_right(last_trades, t) - 1              # the last bin whose last trade is not later than the order
    if before < 0 or t - last_trades[before] > stale_us:
        return Fill("STALE")
    i = bisect_right(last_trades, t + delay_us)            # strictly later than the order plus its way to the exchange
    if i == len(last_trades) or last_trades[i] > t + delay_us + max_wait_us:
        return Fill("NO_FILL")
    if last_trades[i] - last_trades[i - 1] > gap_us:
        return Fill("GAP")
    return Fill("FILLED", i, float(pv.px[i]))
