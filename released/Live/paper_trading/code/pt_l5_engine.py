"""pt_l5_engine.py (Live/paper_trading V1.0, L5, a LIVE4 helper, 1 Nov 2026): THE ONE ENGINE. It steps events in one time order
(pt_l0_base.event_key: time (a bin's known_us = te + KNOWN_LAG_US, a row's known_at, a timer's deadline), then bin / row / timer, then coin, then the source's order); replay and live share it (live feeds
step() as rows arrive; S1 has no live source yet: pt_l2_inputs.LiveSource is a stub).
  Engine(strategies, registry, source, ledger=None)   refuses before any output: UNKNOWN_METRIC (not a METRICS.tsv row),
                       NOT_IN_READINGS / STEP_MISMATCH / FIELD_NOT_TRADABLE (the row against its part's index.json), UNKNOWN_COIN,
                       UNKNOWN_EXIT, BAD_STRATEGY, STRATEGY_TYPE_MISMATCH; a later-stage exit raises NotImplementedError
  .run(end_us=None)    every event of the source, then the clock to end_us (default the source's end): timers up to it fire
  .step(event)         one Bin or Obs: first the timers before its time, then the event
  .tick()              the outputs rewritten whole: now.json (ledger), the track's trades_open.tsv and strategy_summary.tsv
  .decisions .fills .trades   what happened, in order (also in the ledger, and closed trades in the track, when given)
Timers fire before the events after their time and after the events at their time (ARCHITECTURE.md 5.3).
CLI: python3 -B code/pt_l5_engine.py replay --metrics <METRICS.tsv> --day <day=D folder> --strategies <file> --out <new run folder>
     --known-lag-us <KNOWN_LAG_US>     [--track <strategy track folder> (default <out>/track; pt_l4_track)]
     exit 0 done (last line REPLAY DONE ...); 2 refused (REFUSED <word>: ...)."""
import argparse
import heapq
import os
import sys

from pt_l0_base import EDITION, RANK_BIN, RANK_OBS, Bin, Refused, ReplayClock, event_key
from pt_l0_metrics import check_row, load_registry
from pt_l1_settings import load_strategies
from pt_l2_inputs import SealedDaySource
from pt_l3_fills import close_trade, entry_fill, exit_fill
from pt_l3_rules import Slot, make_exits, strategy_type_of
from pt_l4_ledger import Ledger, now_summary, open_rows
from pt_l4_track import Track

VERSION = EDITION


class Engine:
    def __init__(self, strategies, registry, source, ledger=None, track=None):
        self.src, self.ledger, self.track, self.strategies = source, ledger, track, list(strategies)
        self.st = {s.strategy_id: s for s in self.strategies}
        tradable = source.coins()
        self.slots, self.by_obs, self.by_coin, self.rows = [], {}, {}, {}
        for st in self.strategies:
            row = registry.get(st.metric)
            if row is None:
                raise Refused('UNKNOWN_METRIC', '%s: %s is not a METRICS.tsv row' % (st.strategy_id, st.metric))
            check_row(row, source.index(row.part))
            make_exits(st.exits)                                       # refused even when no coin is listed
            if st.strategy_type != strategy_type_of(row.code):
                raise Refused('STRATEGY_TYPE_MISMATCH', '%s: strategy_type %s, its metric %s gives %s' % (
                    st.strategy_id, st.strategy_type, row.code, strategy_type_of(row.code)))
            coins = tradable if st.coins == ('ALL',) else list(st.coins)
            bad = [c for c in coins if c not in tradable]
            if bad:
                raise Refused('UNKNOWN_COIN', '%s: %s not in the day\'s PRICE coins' % (st.strategy_id, bad))
            self.rows[row.code] = row
            for c in coins:
                s = Slot(st, c)
                self.slots.append(s)
                self.by_obs.setdefault((row.code, c), []).append(s)
                self.by_coin.setdefault(c, []).append(s)
        self.decisions, self.fills, self.trades = [], [], []
        self.stamp_refused = 0                                         # V2_0: rows known before their own as_of (review P1), never traded
        self.clock = ReplayClock()
        self._timers, self._seq = [], 0

    def events(self):
        coins = list(self.by_coin)
        evs = [(event_key(b.known_us, RANK_BIN, b.coin, i), b) for i, b in enumerate(self.src.bins(coins))]
        for code, row in self.rows.items():
            need = [c for (k, c) in self.by_obs if k == code]
            evs += [(event_key(o.known_at_us, RANK_OBS, o.coin, len(evs) + i), o) for i, o in enumerate(self.src.obs(row, need))]
        evs.sort(key=lambda e: e[0])
        return [e for _, e in evs]

    def _record(self, slot, d):
        if d is None:
            return
        self.decisions.append(d)
        if self.ledger:
            self.ledger.decision(d)
        t = slot.deadline()
        if d.action == 'entry' and t is not None:
            heapq.heappush(self._timers, (t, self._seq, self.slots.index(slot))); self._seq += 1

    def _fire(self, t_us, inclusive):
        while self._timers and (self._timers[0][0] < t_us or (inclusive and self._timers[0][0] == t_us)):
            t, _, i = heapq.heappop(self._timers)
            self.clock.advance(t)
            self._record(self.slots[i], self.slots[i].on_timer(t))

    def _fill(self, slot, action, d, b):
        st = slot.st
        f = entry_fill(st, d, b) if action == 'entry' else exit_fill(st, d, b, slot.entry_fill)
        self.fills.append(f)
        if self.ledger:
            self.ledger.fill(f)
        if action == 'exit':
            tr = close_trade(st, st.metric, slot.entry, slot.entry_fill, d, f)
            self.trades.append(tr)
            if self.ledger:
                self.ledger.trade(tr)
            if self.track:
                self.track.closed(tr)
        slot.filled(action, f)

    def step(self, ev):
        t = ev.known_us if isinstance(ev, Bin) else ev.known_at_us
        self._fire(t, False)
        self.clock.advance(t)
        if isinstance(ev, Bin):
            for s in self.by_coin.get(ev.coin, []):
                todo, d = s.on_bin(ev)
                for action, dec in todo:
                    self._fill(s, action, dec, ev)
                self._record(s, d)
                if any(a == 'exit' for a, _ in todo) and s.entry is not None:   # rule A: the entry that waited for this exit opens: its timer, and its fill if this bin is the one
                    t = s.deadline()
                    if t is not None:
                        heapq.heappush(self._timers, (t, self._seq, self.slots.index(s))); self._seq += 1
                    for action, dec in s.on_bin(ev)[0]:
                        self._fill(s, action, dec, ev)
        elif ev.known_at_us < ev.as_of_us:                             # STAMP_BEFORE_ASOF: a row cannot be known before the moment it is about
            self.stamp_refused += 1
        else:
            for s in self.by_obs.get((ev.code, ev.coin), []):
                self._record(s, s.on_obs(ev))

    def summary(self):
        return now_summary(VERSION, self.src.day(), self.clock.now_us, self.strategies, self.slots, self.trades)

    def run(self, end_us=None):
        for ev in self.events():
            self.step(ev)
        end = self.src.end_us() if end_us is None else end_us
        if self.clock.now_us is not None:
            end = max(end, self.clock.now_us)                      # a row known after the source's end (a late row) ends it
        self._fire(end, True)
        self.clock.advance(end)
        self.tick()
        if self.ledger:
            self.ledger.close()
        return self

    def tick(self):
        """the outputs that are rewritten whole: now.json, the track's open set and summary (replay: at the end; live: each step)"""
        if self.ledger:
            self.ledger.write_now(self.summary())
        if self.track:
            self.track.tick(open_rows(self.slots), self.clock.now_us)


def main(argv):
    ap = argparse.ArgumentParser(prog='pt_l5_engine.py')
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('replay')
    for k in ('metrics', 'day', 'strategies', 'out'):
        r.add_argument('--' + k, required=True)
    r.add_argument('--known-lag-us', required=True, type=int, help='KNOWN_LAG_US from the settings: a bin is known at te + it')
    r.add_argument('--track', help='the strategy track folder (default <out>/track)')
    a = ap.parse_args(argv)
    try:
        src = SealedDaySource(a.day, a.known_lag_us)
        eng = Engine(load_strategies(a.strategies), load_registry(a.metrics), src)
        eng.ledger = Ledger(a.out)
        eng.track = Track(a.track or os.path.join(a.out, 'track'), 'replay', src.day())
        eng.run()
    except Refused as e:
        print('REFUSED %s' % e)
        return 2
    s = eng.summary()['strategies']
    for sid in sorted(s):
        print('%s: %d closed trades, net %.6f USD after fees, %d open, stale_skipped %d' % (
            sid, s[sid]['closed_trades'], s[sid]['net_pnl_usd'], len(s[sid]['open']), s[sid]['stale_skipped']))
    if eng.stamp_refused:
        print('STAMP_BEFORE_ASOF: %d rows refused (known before their own as_of)' % eng.stamp_refused)
    print('REPLAY DONE: %d decisions, %d fills, %d trades | %s' % (len(eng.decisions), len(eng.fills), len(eng.trades), a.out))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
