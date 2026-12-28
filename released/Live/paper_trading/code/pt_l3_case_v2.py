"""pt_l3_case_v2.py (Live/paper_trading V2_0, L3, REPLAY for STRATEGY, 22 Nov 2026): THE CASE RULES, one book per grid point (SCOPE 5).
a rule of the owner: in one case stop trying after one successful trade, after a failed one may enter again, 2 failed tries at most;
and while a trade is open, entering the same move again a minute later is not counted as a further trade.
STRATEGY 22 Nov: applied separately inside each target and window combination; a win = that combination's
target reached before its stop inside its window (TARGET); a failed try = STOP or TIME. A trade counts only from its exit's known time.
  skip(case, t_us) -> None | 'BUSY' (a trade not known closed at t) | 'WON' | 'TWO_LOSSES'
  trade(case, entry_us, exit_known_us, reason)   exit_known_us None = never known (support unavailable): the case stays busy"""
WIN = ('TARGET',)
FAIL = ('STOP', 'TIME')


class CaseBook:
    def __init__(self):
        self.trades = {}

    def skip(self, case, t_us):
        tr = self.trades.get(case, [])
        if any(k is None or k > t_us for _, k, _ in tr):
            return 'BUSY'
        if any(r in WIN for _, _, r in tr):
            return 'WON'
        if sum(r in FAIL for _, _, r in tr) >= 2:
            return 'TWO_LOSSES'
        return None

    def trade(self, case, entry_us, exit_known_us, reason):
        self.trades.setdefault(case, []).append((entry_us, exit_known_us, reason))
