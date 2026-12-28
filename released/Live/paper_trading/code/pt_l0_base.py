"""pt_l0_base.py (Live/paper_trading V1.0, L0, a LIVE4 helper, 1 Nov 2026): the types every layer shares, the refusal, and the clock.
Times are integer microseconds since 1970 UTC (us). Nothing here reads a file or a setting."""
import datetime
from dataclasses import dataclass

US = 1_000_000
EDITION = 'LIVE_PAPER_TRADING_V2_1'   # the one place the edition is named (outputs, now.json; a test checks the release name)
DAY_US = 86_400 * US
# the order of kinds at one time: a bin, then a metric row, then a timer (ARCHITECTURE.md 5.3)
RANK_BIN, RANK_OBS, RANK_TIMER = 0, 1, 2


class Refused(Exception):
    """a refusal before any output: word = the reason word (ARCHITECTURE.md 6.5), detail = what was found"""

    def __init__(self, word, detail=''):
        self.word = word
        super().__init__('%s: %s' % (word, detail))


def day_start_us(day):
    """YYYYMMDD -> its 00:00 UTC in us"""
    d = datetime.datetime.strptime(str(int(day)), '%Y%m%d').replace(tzinfo=datetime.timezone.utc)
    return int(d.timestamp()) * US


@dataclass(frozen=True)
class Obs:
    """one metric reading as the tool sees it: value known at known_at_us (the decision clock), about as_of_us"""
    code: str
    coin: str
    as_of_us: int
    known_at_us: int
    value: float
    stale: bool = False


@dataclass(frozen=True)
class Bin:
    """one PRICE bin: the 3 s bin that ends at te_us (exchange time), known at known_us = te_us + KNOWN_LAG_US (the settings' lag:
    in replay and in live), its close px, high hi and low lo"""
    coin: str
    te_us: int
    known_us: int
    px: float
    hi: float
    lo: float


@dataclass(frozen=True)
class Decision:
    """a decision: action entry or exit, at t_us (the known_at of the row or the timer that made it), why (reason), the value seen (None for a timer)"""
    t_us: int
    strategy_id: str
    coin: str
    action: str
    reason: str
    value: float


@dataclass(frozen=True)
class Fill:
    """a paper fill of a decision: the bin it filled in (te_us; the fill is known at the bin's known_us), its px, the px with slippage (px_eff), the order side, the notional
    (USD at px_eff), the fee (USD)"""
    strategy_id: str
    coin: str
    action: str
    decision_t_us: int
    te_us: int
    known_us: int
    px: float
    px_eff: float
    order_side: str
    qty: float
    notional_usd: float
    fee_usd: float


def known_lag(x):
    """KNOWN_LAG_US from the settings: a whole number of us >= 0 (no default anywhere in code: BAD_LAG when missing)"""
    if isinstance(x, bool) or not isinstance(x, int) or x < 0:
        raise Refused('BAD_LAG', 'KNOWN_LAG_US must be a whole number of microseconds >= 0, got %r' % (x,))
    return x


def event_key(t_us, rank, coin, seq):
    """the one ordering of events: time, kind (bin, row, timer), coin, then the order the source gave"""
    return (t_us, rank, coin, seq)


class ReplayClock:
    """the engine's clock: the time of the last event stepped; it never goes back (CLOCK_BACKWARDS)"""

    def __init__(self):
        self.now_us = None

    def advance(self, t_us):
        if self.now_us is not None and t_us < self.now_us:
            raise Refused('CLOCK_BACKWARDS', '%d after %d' % (t_us, self.now_us))
        self.now_us = t_us
