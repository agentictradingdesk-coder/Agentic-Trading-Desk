"""pt_l3_rules.py (Live/paper_trading V1.0, L3, a LIVE4 helper, 1 Nov 2026): THE DECISIONS (one definition each), pure: no file, no clock.
  CrossDetector(threshold).feed(value) -> 'up' | 'down' | None
      up: the previous finite value < threshold <= this value; down: previous > threshold >= this. NaN values are skipped (they
      neither cross nor reset); the first finite value never crosses. Rows are fed in known_at order (the engine's one ordering).
  THE EXIT REGISTRY EXITS {name: class}: S1 time_limit (hold_s) and opposite_cross; S2 sl, tp and S3 trail, giveback are named slots
      whose rules raise NotImplementedError. An exit rule answers three calls (each None or its reason word):
        on_open(t_us)            the entry decision is made at t_us (the rule's clock starts)
        deadline()               the time at which it exits on its own (time_limit), or None
        on_cross(direction, entry_cross)   a cross of the strategy's metric after the entry decision
        on_bin(bin, entry_fill)  each PRICE bin after the entry fill (S2/S3 read hi and lo here; S1 rules answer None)
      Adding an exit = one class + one EXITS entry + its planted tests (REGISTER.tsv P02).
  strategy_type_of(code) -> '<metric family>.threshold_cross' (the family: the code before its first '.'; ENTRY_RULE)
  Slot(strategy, coin): one strategy on one coin: flat -> entering (entry decided) -> open (entry filled) -> exiting -> flat.
      A row flagged stale is not traded: it is counted (stale_skipped) and never fed to the cross (it neither crosses nor resets).
      An entry cross while not flat is ignored; exits are looked at from the entry decision on; the first exit to answer wins, ties
      in the strategy's exits order; a deadline is only honoured if it is the current position's (a stale timer does nothing)."""
import math
from typing import Optional

from pt_l0_base import Decision, Refused
from pt_l3_fills import fills_at


ENTRY_RULE = 'threshold_cross'          # S1's one entry rule (a later entry kind is a new name here)


def strategy_type_of(metric_code):
    """the strategy type a strategy row must carry: '<metric family>.<entry rule>', family = the code before its first '.'"""
    return '%s.%s' % (metric_code.split('.')[0], ENTRY_RULE)


class CrossDetector:
    def __init__(self, threshold):
        self.thr = threshold
        self.prev = None

    def feed(self, value):
        if value is None or math.isnan(value):
            return None
        p, self.prev = self.prev, value
        if p is None:
            return None
        if p < self.thr <= value:
            return 'up'
        if p > self.thr >= value:
            return 'down'
        return None


class ExitRule:
    """the exit interface (S1 defaults: never exits)"""
    name = 'exit'

    def __init__(self, params):
        self.params = dict(params)

    def on_open(self, t_us) -> None:
        return None

    def deadline(self) -> Optional[int]:
        return None

    def on_cross(self, direction, entry_cross) -> Optional[str]:
        return None

    def on_bin(self, b, entry_fill) -> Optional[str]:
        return None


class TimeLimit(ExitRule):
    """exit hold_s seconds after the entry decision (the decision time is the deadline itself)"""
    name = 'time_limit'

    def __init__(self, params):
        super().__init__(params)
        if set(self.params) != {'hold_s'} or not self.params['hold_s'] > 0:
            raise Refused('BAD_STRATEGY', 'time_limit takes hold_s > 0, got %s' % (dict(params),))
        self.hold_us = int(round(self.params['hold_s'] * 1_000_000))
        self.t_end = None

    def on_open(self, t_us) -> None:
        self.t_end = t_us + self.hold_us

    def deadline(self) -> Optional[int]:
        return self.t_end


class OppositeCross(ExitRule):
    """exit when the metric crosses the same threshold the other way"""
    name = 'opposite_cross'

    def __init__(self, params):
        super().__init__(params)
        if self.params:
            raise Refused('BAD_STRATEGY', 'opposite_cross takes no parameters, got %s' % (dict(params),))

    def on_cross(self, direction, entry_cross) -> Optional[str]:
        return self.name if direction != entry_cross else None


class NotYet(ExitRule):
    """a named slot of a later stage: refuses to run"""
    stage = '?'

    def __init__(self, params):
        raise NotImplementedError('exit %s is stage %s: not in S1' % (self.name, self.stage))


class StopLoss(NotYet):
    name, stage = 'sl', 'S2'


class TakeProfit(NotYet):
    name, stage = 'tp', 'S2'


class Trail(NotYet):
    name, stage = 'trail', 'S3'


class GiveBack(NotYet):
    name, stage = 'giveback', 'S3'


EXITS = {c.name: c for c in (TimeLimit, OppositeCross, StopLoss, TakeProfit, Trail, GiveBack)}


def make_exits(specs):
    out = []
    for s in specs:
        if s.name not in EXITS:
            raise Refused('UNKNOWN_EXIT', '%s (known: %s)' % (s.name, ', '.join(EXITS)))
        out.append(EXITS[s.name](s.params))
    return out


class Slot:
    def __init__(self, strategy, coin):
        self.st, self.coin = strategy, coin
        self.det = CrossDetector(strategy.threshold)
        self.stale_skipped = 0
        make_exits(strategy.exits)                       # refuse at start, not at the first cross
        self._flat()

    def _flat(self):
        self.entry = self.entry_fill = self.exit = self.next_entry = None
        self.rules = []

    def state(self):
        if self.entry is None:
            return 'flat'
        if self.exit is not None:
            return 'exiting'
        return 'open' if self.entry_fill is not None else 'entering'

    def _exit(self, t_us, why, value):
        self.exit = Decision(t_us, self.st.strategy_id, self.coin, 'exit', why, value)
        return self.exit

    def on_obs(self, o):
        """a metric row of this slot's metric and coin -> a Decision or None; a stale row is not traded (counted, not fed)"""
        if o.stale:
            self.stale_skipped += 1
            return None
        d = self.det.feed(o.value)
        if d is None:
            return None
        if self.entry is None:
            if d != self.st.cross:
                return None
            self.rules = make_exits(self.st.exits)
            for r in self.rules:
                r.on_open(o.known_at_us)
            self.entry = Decision(o.known_at_us, self.st.strategy_id, self.coin, 'entry', 'cross_' + d, o.value)
            return self.entry
        if self.exit is not None:                        # rule A (of the owner): the coin is free at the exit fill, which Nautilus makes at once and this
            if self.next_entry is None and d == self.st.cross:   # engine only at the next bin: a new entry cross waits here, decided now, and opens at the exit fill
                self.next_entry = Decision(o.known_at_us, self.st.strategy_id, self.coin, 'entry', 'cross_' + d, o.value)
                return self.next_entry
            return None
        for r in self.rules:
            why = r.on_cross(d, self.st.cross)
            if why:
                return self._exit(o.known_at_us, why, o.value)
        return None

    def deadline(self):
        """the earliest deadline of the current position's rules, or None"""
        if self.entry is None or self.exit is not None:
            return None
        ds = [r.deadline() for r in self.rules if r.deadline() is not None]
        return min(ds) if ds else None

    def on_timer(self, t_us):
        """a timer at t_us -> the exit Decision when it is this position's deadline, else None (a stale timer of an earlier position)"""
        if self.deadline() != t_us:
            return None
        r = next(r for r in self.rules if r.deadline() == t_us)
        return self._exit(t_us, r.name, None)

    def on_bin(self, b):
        """a PRICE bin of this coin -> ([(action, decision)] to fill in it (pt_l3_fills.fills_at), an exit Decision made by a price
        rule in this bin or None (S2, S3; S1 rules make none))"""
        if self.entry is not None and self.entry_fill is None:
            return ([('entry', self.entry)] if fills_at(b, self.entry.t_us) else []), None
        if self.exit is not None and self.entry_fill is not None:
            return ([('exit', self.exit)] if fills_at(b, self.exit.t_us, self.entry_fill.te_us) else []), None
        if self.entry_fill is not None and b.te_us > self.entry_fill.te_us:
            for r in self.rules:
                why = r.on_bin(b, self.entry_fill)
                if why:
                    return [], self._exit(b.known_us, why, b.px)   # V2_0: decided when the bin is known, not at its end (review P2)
        return [], None

    def filled(self, action, fill):
        """the engine made the fill: an entry opens the position, an exit makes the slot flat (a new cross may enter again)"""
        if action == 'entry':
            self.entry_fill = fill
        else:
            waiting = self.next_entry
            self._flat()
            if waiting is not None:
                self.entry = waiting
                self.rules = make_exits(self.st.exits)
                for r in self.rules:
                    r.on_open(waiting.t_us)
