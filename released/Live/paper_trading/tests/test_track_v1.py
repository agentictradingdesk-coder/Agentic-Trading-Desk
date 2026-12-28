"""test_track_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026): the strategy track (code/pt_l4_track.py; asked for by the owner:
"every trade must carry its strategy so we can track each strategy over time").
  T1 a planted two-strategy run (S_L long, S_S short, tests/pt_fixtures_v1.py): trades_closed.tsv holds the 5 hand trades, each with its
     strategy_id, strategy_type, metric, side, entry and exit te and px, exit_reason, fee and slippage bps, net bps by hand;
     strategy_summary.tsv totals equal the sums of the closed rows per strategy (n, wins, losses, sum and mean net bps, sum net USD,
     last exit te); the columns are exactly the lists of pt_l4_track
  T2 a restart: the run cut at 100 s (2 trades closed, S_L open), then a new engine from the start on the same track folder: the closed
     history is the full run's 5 trades, each once (no duplicate, no loss); a third run changes no byte of it; trades_open.tsv shows
     S_L open after the cut and nothing after the full run
  T3 a torn last line (a crash mid-append) is moved aside whole, the history before it kept, the next run appends after it
  T4 strategy_type must be '<metric family>.threshold_cross' (STRATEGY_TYPE_MISMATCH); a strategy_id with a space is refused
  python3 -B tests/test_track_v1.py"""
import glob
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pt_fixtures_v1 as F  # noqa: E402
import pt_l0_base as B  # noqa: E402
import pt_l1_settings as S  # noqa: E402
import pt_l2_inputs as I  # noqa: E402
import pt_l4_track as K  # noqa: E402
import pt_l5_engine as E  # noqa: E402
from test_planted_path_v1 import HAND_TRADES, PARAMS, close, hand_trade  # noqa: E402

US = F.US
TWO = '\n'.join(F.STRATEGIES_TSV.split('\n')[:3]) + '\n'           # the header, S_L and S_S


def run(work, track, cut=None):
    strats, reg, src = F.planted_world(work, strategies_tsv=TWO)
    if cut is not None:
        src = I.CutSource(src, F.D0 + cut * US)
    return E.Engine(strats, reg, src, track=K.Track(track, 'replay', F.DAY)).run()


def hand_rows():
    out = []
    for sid, ed, ete, xd, xte, why in HAND_TRADES:
        if sid in ('S_L', 'S_S'):
            side, size, fee, slip = PARAMS[sid]
            h = hand_trade(side, size, fee, slip, F.px_of(ete), F.px_of(xte))
            out.append((sid, F.D0 + ete * US, F.px_of(ete), F.D0 + xte * US, F.px_of(xte), why, float(fee), float(slip), h['net'] / size * 1e4))
    return sorted(out)


class Track(unittest.TestCase):
    def test_T1_two_strategies_closed_rows_and_summary(self):
        with tempfile.TemporaryDirectory() as w:
            tr = os.path.join(w, 'track'); run(w, tr)
            with open(os.path.join(tr, K.CLOSED)) as f:
                self.assertEqual(f.readline().rstrip('\n').split('\t'), list(K.CLOSED_COLS))
            rows = K.read_tsv(os.path.join(tr, K.CLOSED))
            got = sorted((r['strategy_id'], int(r['entry_te_us']), float(r['entry_px']), int(r['exit_te_us']), float(r['exit_px']),
                          r['exit_reason'], float(r['fee_bps']), float(r['slippage_bps']), float(r['net_bps'])) for r in rows)
            want = hand_rows()
            self.assertEqual(len(got), 5)
            for g, h in zip(got, want):
                self.assertEqual(g[:8], h[:8])
                self.assertTrue(close(g[8], h[8]), (g, h))
            for r in rows:
                self.assertEqual((r['strategy_type'], r['metric'], r['mode'], r['day'], r['coin']),
                                 ('PLANT.threshold_cross', 'PLANT.M', 'replay', str(F.DAY), 'AAA'))
                self.assertEqual(r['side'], PARAMS[r['strategy_id']][0])
            with open(os.path.join(tr, K.SUMMARY)) as f:
                self.assertEqual(f.readline().rstrip('\n').split('\t'), list(K.SUMMARY_COLS))
            summ = {s['strategy_id']: s for s in K.read_tsv(os.path.join(tr, K.SUMMARY))}
            self.assertEqual(sorted(summ), ['S_L', 'S_S'])
            for sid, s in summ.items():
                mine = [r for r in rows if r['strategy_id'] == sid]
                bps = [float(r['net_bps']) for r in mine]
                self.assertEqual(int(s['n_trades']), len(mine))
                self.assertEqual(int(s['wins']), sum(float(r['net_usd']) > 0 for r in mine))
                self.assertEqual(int(s['losses']), sum(float(r['net_usd']) <= 0 for r in mine))
                self.assertTrue(close(float(s['sum_net_bps']), sum(bps)))
                self.assertTrue(close(float(s['mean_net_bps']), sum(bps) / len(bps)))
                self.assertTrue(close(float(s['sum_net_usd']), sum(float(r['net_usd']) for r in mine)))
                self.assertEqual(int(s['last_exit_te_us']), max(int(r['exit_te_us']) for r in mine))
                self.assertEqual((s['strategy_type'], s['metric'], s['side']), ('PLANT.threshold_cross', 'PLANT.M', PARAMS[sid][0]))
            # by hand: S_L 3 trades (exits 42, 108, 273 s), S_S 2 (48, 213 s)
            self.assertEqual((summ['S_L']['n_trades'], summ['S_L']['last_exit_te_us']), ('3', str(F.D0 + 273 * US)))
            self.assertEqual((summ['S_S']['n_trades'], summ['S_S']['last_exit_te_us']), ('2', str(F.D0 + 213 * US)))
            with open(os.path.join(tr, K.OPEN)) as f:
                self.assertEqual(f.read(), '\t'.join(K.OPEN_COLS) + '\n')

    def test_T2_restart_no_duplicate_no_loss(self):
        with tempfile.TemporaryDirectory() as w:
            tr = os.path.join(w, 'track')
            run(w, tr, cut=100)
            first = K.read_tsv(os.path.join(tr, K.CLOSED))
            self.assertEqual(sorted((r['strategy_id'], int(r['exit_te_us'])) for r in first), [('S_L', F.D0 + 42 * US), ('S_S', F.D0 + 48 * US)])
            op = K.read_tsv(os.path.join(tr, K.OPEN))
            self.assertEqual([(r['strategy_id'], r['state'], int(r['entry_te_us'])) for r in op], [('S_L', 'open', F.D0 + 48 * US)])
            full = run(w, tr)                                                  # the restart: a new engine from the start, same folder
            rows = K.read_tsv(os.path.join(tr, K.CLOSED))
            self.assertEqual(len(rows), 5)
            self.assertEqual(len({r['trade_id'] for r in rows}), 5)
            self.assertEqual(sorted((r['strategy_id'], int(r['entry_te_us'])) for r in rows),
                             sorted((t['strategy_id'], t['entry_te_us']) for t in full.trades))
            self.assertEqual(rows[:2], first)                                  # the rows before the restart: unchanged, first
            before = open(os.path.join(tr, K.CLOSED), 'rb').read()
            run(w, tr)
            self.assertEqual(open(os.path.join(tr, K.CLOSED), 'rb').read(), before)
            self.assertEqual(K.read_tsv(os.path.join(tr, K.OPEN)), [])

    def test_T3_torn_last_line_moved_aside(self):
        with tempfile.TemporaryDirectory() as w:
            tr = os.path.join(w, 'track')
            run(w, tr, cut=100)
            with open(os.path.join(tr, K.CLOSED), 'a') as f:
                f.write('deadbeef\tS_L\tPLANT.thr')                             # a crash in the middle of a row
            run(w, tr)
            rows = K.read_tsv(os.path.join(tr, K.CLOSED))
            self.assertEqual(len(rows), 5)
            torn = glob.glob(os.path.join(tr, K.CLOSED + '.torn_*'))
            self.assertEqual(len(torn), 1)
            self.assertEqual(open(torn[0]).read(), 'deadbeef\tS_L\tPLANT.thr')

    def test_T3b_other_header_refused(self):
        with tempfile.TemporaryDirectory() as w:
            tr = os.path.join(w, 'track'); os.makedirs(tr)
            F.write(os.path.join(tr, K.CLOSED), '\t'.join(K.CLOSED_COLS[:-1]) + '\n')
            with self.assertRaises(B.Refused) as c:
                K.Track(tr, 'replay', F.DAY)
            self.assertEqual(c.exception.word, 'TRACK_HEADER')

    def test_T4_strategy_identity_refusals(self):
        with tempfile.TemporaryDirectory() as w:
            strats, reg, src = F.planted_world(w, strategies_tsv=TWO.replace('PLANT.threshold_cross', 'A1.threshold_cross', 1))
            with self.assertRaises(B.Refused) as c:
                E.Engine(strats, reg, src)
            self.assertEqual(c.exception.word, 'STRATEGY_TYPE_MISMATCH')
            with self.assertRaises(B.Refused) as c:
                S.load_strategies(F.write(os.path.join(w, 'x.tsv'), TWO.replace('S_L\t', 'S L\t')))
            self.assertEqual(c.exception.word, 'BAD_STRATEGY')


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    ok = r.wasSuccessful() and r.testsRun > 0
    print('%s test_track_v1: %d tests, %d failures, %d errors' % ('PASS' if ok else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(0 if ok else 1)
