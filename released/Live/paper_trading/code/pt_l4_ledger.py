"""pt_l4_ledger.py (Live/paper_trading V1.0, L4, a LIVE4 helper, 1 Nov 2026): THE LEDGER, append-only.
In the run folder (new; an existing one is refused, RUN_EXISTS):
  decisions.jsonl  one JSON line per decision (entry or exit), in the engine's order
  fills.jsonl      one JSON line per fill
  trades.jsonl     one JSON line per closed trade (pt_l3_fills.close_trade's fields)
  now.json         the summary per strategy: open positions, closed trades, gross, fees and net PnL (USD, after fees), written
                   whole (tmp then rename) at the end of a run, and in live after each step
Lines are appended and flushed, never rewritten. JSON keys sorted; floats as Python writes them (repr): the same run, the same bytes."""
import dataclasses
import json
import os

from pt_l0_base import Refused

FILES = ('decisions.jsonl', 'fills.jsonl', 'trades.jsonl')


def _line(obj):
    return json.dumps(dataclasses.asdict(obj) if dataclasses.is_dataclass(obj) and not isinstance(obj, type) else obj, sort_keys=True, allow_nan=True) + '\n'


class Ledger:
    def __init__(self, out_dir):
        if os.path.exists(os.path.join(out_dir, FILES[0])):
            raise Refused('RUN_EXISTS', '%s holds a ledger already: append-only, never written over' % out_dir)
        os.makedirs(out_dir, exist_ok=True)
        self.dir = out_dir
        self._f = {n: open(os.path.join(out_dir, n), 'x', encoding='utf-8') for n in FILES}

    def _add(self, name, obj):
        f = self._f[name]
        f.write(_line(obj)); f.flush()

    def decision(self, d):
        self._add('decisions.jsonl', d)

    def fill(self, x):
        self._add('fills.jsonl', x)

    def trade(self, t):
        self._add('trades.jsonl', t)

    def write_now(self, summary):
        p = os.path.join(self.dir, 'now.json'); tmp = p + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(summary, f, sort_keys=True, indent=1, allow_nan=True)
        os.replace(tmp, p)

    def close(self):
        for f in self._f.values():
            f.close()


def open_rows(slots):
    """one dict per slot that is not flat (state entering: decided, not filled; open; exiting: exit decided, not filled), with the
    strategy's identity and costs: the open set of now.json and of the track's trades_open.tsv"""
    out = []
    for s in slots:
        if s.state() == 'flat':
            continue
        f, st = s.entry_fill, s.st
        out.append({'strategy_id': st.strategy_id, 'strategy_type': st.strategy_type, 'metric': st.metric, 'coin': s.coin,
                    'side': st.side, 'state': s.state(), 'entry_decision_us': s.entry.t_us,
                    'entry_te_us': f.te_us if f else None, 'entry_px': f.px if f else None, 'entry_px_eff': f.px_eff if f else None,
                    'qty': f.qty if f else None, 'exit_decision_us': s.exit.t_us if s.exit else None,
                    'size_usd': st.size_usd, 'fee_bps': st.fee_bps, 'slippage_bps': st.slippage_bps})
    return out


def now_summary(version, day, as_of_us, strategies, slots, trades):
    """{version, day, as_of_us, strategies: {strategy_id: {strategy_type, metric, side, open, closed_trades, gross_pnl_usd, fees_usd,
    net_pnl_usd, stale_skipped}}}; open = open_rows of the strategy; stale_skipped = its rows not traded because flagged stale"""
    out = {}
    rows = open_rows(slots)
    for st in strategies:
        mine = [t for t in trades if t['strategy_id'] == st.strategy_id]
        out[st.strategy_id] = {'strategy_type': st.strategy_type, 'metric': st.metric, 'side': st.side,
                               'open': [r for r in rows if r['strategy_id'] == st.strategy_id], 'closed_trades': len(mine),
                               'gross_pnl_usd': sum((t['gross_usd'] for t in mine), 0.0), 'fees_usd': sum((t['fees_usd'] for t in mine), 0.0),
                               'net_pnl_usd': sum((t['net_usd'] for t in mine), 0.0),
                               'stale_skipped': sum(s.stale_skipped for s in slots if s.st.strategy_id == st.strategy_id)}
    return {'version': version, 'day': day, 'as_of_us': as_of_us, 'strategies': out}
