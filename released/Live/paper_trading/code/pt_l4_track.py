"""pt_l4_track.py (Live/paper_trading V1.0, L4, a LIVE4 helper, 1 Nov 2026): THE STRATEGY TRACK, each strategy over time (asked for by the owner). One track folder holds three TSVs:
  trades_closed.tsv     THE FULL HISTORY, one row per closed trade, APPEND-ONLY (a row is never rewritten or removed). trade_id =
                        sha16 of (mode, strategy_id, coin, entry_decision_us, entry_te_us): a trade already in the file is not written
                        again, so a restart or a re-run adds no duplicate and loses no row. A torn last line (a crash mid-write: no end
                        of line) is moved aside whole to trades_closed.tsv.torn_<UTC> before the next append (never deleted).
  trades_open.tsv       the open set now (positions not flat), rewritten whole at each tick (tmp, then rename: never half written)
  strategy_summary.tsv  per strategy_id, from the WHOLE closed history: n_trades, wins (net_usd > 0), losses, sum_net_bps,
                        mean_net_bps, sum_net_usd, last_exit_te_us; rewritten whole at each tick (tmp, then rename)
Columns: CLOSED_COLS, OPEN_COLS, SUMMARY_COLS below (DATA_DICTIONARY.tsv). Numbers are written as Python's repr (floats) or int: the
file reads back to the same values."""
import datetime
import hashlib
import os

from pt_l0_base import Refused

CLOSED_COLS = ('trade_id', 'strategy_id', 'strategy_type', 'metric', 'coin', 'side', 'mode', 'day',
               'entry_decision_us', 'entry_reason', 'entry_value', 'entry_te_us', 'entry_px', 'entry_px_eff',
               'exit_decision_us', 'exit_reason', 'exit_value', 'exit_te_us', 'exit_px', 'exit_px_eff',
               'qty', 'size_usd', 'fee_bps', 'slippage_bps', 'fees_usd', 'gross_usd', 'net_usd', 'net_bps',
               'entry_known_us', 'exit_known_us')
OPEN_COLS = ('strategy_id', 'strategy_type', 'metric', 'coin', 'side', 'mode', 'day', 'state', 'entry_decision_us', 'entry_te_us',
             'entry_px', 'entry_px_eff', 'qty', 'exit_decision_us', 'size_usd', 'fee_bps', 'slippage_bps', 'as_of_us')
SUMMARY_COLS = ('strategy_id', 'strategy_type', 'metric', 'side', 'n_trades', 'wins', 'losses', 'sum_net_bps', 'mean_net_bps',
                'sum_net_usd', 'last_exit_te_us')
CLOSED, OPEN, SUMMARY = 'trades_closed.tsv', 'trades_open.tsv', 'strategy_summary.tsv'


def trade_id(mode, t):
    key = '%s|%s|%s|%d|%d' % (mode, t['strategy_id'], t['coin'], t['entry_decision_us'], t['entry_te_us'])
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def _cell(v):
    if v is None:
        return ''
    if isinstance(v, float):
        return repr(v)
    return str(v)


def _write_whole(path, cols, rows):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rows:
            f.write('\t'.join(_cell(r.get(c)) for c in cols) + '\n')
    os.replace(tmp, path)


def read_tsv(path):
    """[{column: text}] of a track TSV (header first)"""
    with open(path, encoding='utf-8') as f:
        lines = [l.rstrip('\n') for l in f if l.strip()]
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:]]


class Track:
    def __init__(self, track_dir, mode, day):
        os.makedirs(track_dir, exist_ok=True)
        self.dir, self.mode, self.day = track_dir, mode, day
        self.closed_path = os.path.join(track_dir, CLOSED)
        self._mend()
        self.ids = {r['trade_id'] for r in read_tsv(self.closed_path)}

    def _mend(self):
        p = self.closed_path
        if not os.path.exists(p):
            with open(p, 'x', encoding='utf-8') as f:
                f.write('\t'.join(CLOSED_COLS) + '\n')
            return
        with open(p, 'rb') as f:
            data = f.read()
        head = data.split(b'\n', 1)[0].decode()
        if head != '\t'.join(CLOSED_COLS):
            raise Refused('TRACK_HEADER', '%s: its header is not CLOSED_COLS (another edition\'s history: start a new TRACK_DIR; never rewritten)' % p)
        if not data.endswith(b'\n'):
            cut = data.rindex(b'\n') + 1
            stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
            with open('%s.torn_%s' % (p, stamp), 'xb') as f:
                f.write(data[cut:])
            with open(p, 'r+b') as f:
                f.truncate(cut)

    def closed(self, t):
        """append one closed trade (pt_l3_fills.close_trade's dict) unless its trade_id is in the history already"""
        row = dict(t, trade_id=trade_id(self.mode, t), mode=self.mode, day=self.day)
        if row['trade_id'] in self.ids:
            return False
        with open(self.closed_path, 'a', encoding='utf-8') as f:
            f.write('\t'.join(_cell(row.get(c)) for c in CLOSED_COLS) + '\n')
            f.flush(); os.fsync(f.fileno())
        self.ids.add(row['trade_id'])
        return True

    def tick(self, open_rows, as_of_us):
        """the open set and the summary, each rewritten whole"""
        _write_whole(os.path.join(self.dir, OPEN), OPEN_COLS,
                     [dict(r, mode=self.mode, day=self.day, as_of_us=as_of_us) for r in open_rows])
        _write_whole(os.path.join(self.dir, SUMMARY), SUMMARY_COLS, summarize(read_tsv(self.closed_path)))


def summarize(closed):
    """per strategy_id (first seen order), from closed rows as read back (text cells)"""
    out = {}
    for r in closed:
        s = out.setdefault(r['strategy_id'], {'strategy_id': r['strategy_id'], 'strategy_type': r['strategy_type'], 'metric': r['metric'],
                                              'side': r['side'], 'n_trades': 0, 'wins': 0, 'losses': 0, 'sum_net_bps': 0.0,
                                              'sum_net_usd': 0.0, 'last_exit_te_us': None})
        net = float(r['net_usd'])
        s['n_trades'] += 1; s['wins'] += net > 0; s['losses'] += net <= 0
        s['sum_net_bps'] += float(r['net_bps']); s['sum_net_usd'] += net
        te = int(r['exit_te_us'])
        s['last_exit_te_us'] = te if s['last_exit_te_us'] is None else max(s['last_exit_te_us'], te)
    for s in out.values():
        s['mean_net_bps'] = s['sum_net_bps'] / s['n_trades']
    return list(out.values())
