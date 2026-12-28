"""test_planted_path_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026): PASS RULE 1, the planted path. Hand-built PRICE bins
(px = 100 + te_s / 10, every 3 s) and a metric path with known crosses (tests/pt_fixtures_v1.py PATH); three strategies. Every
decision, fill price, fee and PnL is written out here by hand and must be what the engine gives.
  python3 -B tests/test_planted_path_v1.py        (unittest; the last line says PASS or FAIL)"""
import json
import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pt_fixtures_v1 as F  # noqa: E402
import pt_l2_inputs as I  # noqa: E402
import pt_l4_ledger as L  # noqa: E402
import pt_l5_engine as E  # noqa: E402

US = F.US


def close(a, b):
    return math.isclose(a, b, rel_tol=0, abs_tol=1e-9)


# ---- the hand answers. A fill is (decision s, bin end s, px, px with slippage). Long buys at px x (1 + s), sells at px x (1 - s);
# short sells at px x (1 - s), buys back at px x (1 + s). qty = size / entry px with slippage. Fees: fee bps of each fill's notional.
def hand_trade(side, size, fee_bps, slip_bps, px_in, px_out):
    s, f = slip_bps / 1e4, fee_bps / 1e4
    if side == 'long':
        e_in, e_out = px_in * (1 + s), px_out * (1 - s)
        qty = size / e_in; gross = qty * (e_out - e_in)
    else:
        e_in, e_out = px_in * (1 - s), px_out * (1 + s)
        qty = size / e_in; gross = qty * (e_in - e_out)
    fees = size * f + qty * e_out * f
    return dict(qty=qty, e_in=e_in, e_out=e_out, gross=gross, fees=fees, net=gross - fees)


# (strategy, entry decision s, entry bin te s, exit decision s, exit bin te s, exit reason)
HAND_TRADES = [
    ('S_L', 20, 21, 40, 42, 'opposite_cross'),      # up cross at 20 (12), down cross at 40 (8)
    ('S_L', 45, 48, 105, 108, 'time_limit'),        # the late row known at 45 (20): up; 45 + 60 s = 105
    ('S_L', 210, 213, 270, 273, 'time_limit'),      # up at 210 (11); the stale deadline 80 of trade 1 must not fire
    ('S_S', 40, 42, 45, 48, 'opposite_cross'),      # down at 40, up at 45
    ('S_S', 200, 201, 210, 213, 'opposite_cross'),  # down at 200 (9), up at 210
    ('S_F', 20, 21, 21, 24, 'time_limit'),          # hold 1 s: the exit bin must come after the entry bin (21): 24
    ('S_F', 45, 48, 46, 51, 'time_limit'),          # exit decided at 46 while the entry waits for bin 48: exit at 51, not 48
    ('S_F', 210, 213, 211, 216, 'time_limit'),
]
PARAMS = {'S_L': ('long', 1000, 5, 10), 'S_S': ('short', 2000, 4, 0), 'S_F': ('long', 500, 2, 5)}
HAND_DECISIONS = [  # (t s, strategy, action, reason) in the engine's order: time, then strategies in file order
    (20, 'S_L', 'entry', 'cross_up'), (20, 'S_F', 'entry', 'cross_up'), (21, 'S_F', 'exit', 'time_limit'),
    (40, 'S_L', 'exit', 'opposite_cross'), (40, 'S_S', 'entry', 'cross_down'),
    (45, 'S_L', 'entry', 'cross_up'), (45, 'S_S', 'exit', 'opposite_cross'), (45, 'S_F', 'entry', 'cross_up'),
    (46, 'S_F', 'exit', 'time_limit'), (105, 'S_L', 'exit', 'time_limit'), (200, 'S_S', 'entry', 'cross_down'),
    (210, 'S_L', 'entry', 'cross_up'), (210, 'S_S', 'exit', 'opposite_cross'), (210, 'S_F', 'entry', 'cross_up'),
    (211, 'S_F', 'exit', 'time_limit'), (270, 'S_L', 'exit', 'time_limit')]


class PlantedPath(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        strats, reg, src = F.planted_world(self.tmp.name)
        self.out = os.path.join(self.tmp.name, 'run')
        self.eng = E.Engine(strats, reg, src, L.Ledger(self.out))
        self.eng.run()

    def tearDown(self):
        self.tmp.cleanup()

    def test_decisions_exact(self):
        got = [((d.t_us - F.D0) / US, d.strategy_id, d.action, d.reason) for d in self.eng.decisions]
        self.assertEqual(got, [(float(t), s, a, r) for t, s, a, r in HAND_DECISIONS])
        self.assertTrue(all(d.coin == 'AAA' for d in self.eng.decisions))

    def test_trades_fills_fees_pnl_exact(self):
        got = self.eng.trades
        self.assertEqual(len(got), len(HAND_TRADES))
        by = sorted(got, key=lambda t: (t['strategy_id'], t['entry_decision_us']))
        want = sorted(HAND_TRADES, key=lambda t: (t[0], t[1]))
        for t, (sid, ed, ete, xd, xte, why) in zip(by, want):
            side, size, fee, slip = PARAMS[sid]
            h = hand_trade(side, size, fee, slip, F.px_of(ete), F.px_of(xte))
            self.assertEqual((t['strategy_id'], t['coin'], t['side']), (sid, 'AAA', side))
            self.assertEqual((t['entry_decision_us'], t['entry_te_us'], t['exit_decision_us'], t['exit_te_us']),
                             (F.D0 + ed * US, F.D0 + ete * US, F.D0 + xd * US, F.D0 + xte * US), sid)
            self.assertEqual(t['exit_reason'], why)
            self.assertEqual((t['entry_px'], t['exit_px']), (F.px_of(ete), F.px_of(xte)))
            for k, hk in (('entry_px_eff', 'e_in'), ('exit_px_eff', 'e_out'), ('qty', 'qty'), ('gross_usd', 'gross'),
                          ('fees_usd', 'fees'), ('net_usd', 'net')):
                self.assertTrue(close(t[k], h[hk]), '%s %s %s: %r, by hand %r' % (sid, ed, k, t[k], h[hk]))

    def test_fills_one_per_side(self):
        f = self.eng.fills
        self.assertEqual(len(f), 2 * len(HAND_TRADES))
        for x in f:
            self.assertGreater(x.te_us, x.decision_t_us)                       # never a price from before the signal
            self.assertEqual(x.known_us, x.te_us + F.LAG_US)                   # booked when the bin is known
            side = PARAMS[x.strategy_id][0]
            buy = (x.action == 'entry') == (side == 'long')
            self.assertEqual(x.order_side, 'buy' if buy else 'sell')
            self.assertTrue(close(x.fee_usd, x.notional_usd * PARAMS[x.strategy_id][2] / 1e4))

    def test_ledger_files_and_now(self):
        for name, n in (('decisions.jsonl', len(HAND_DECISIONS)), ('fills.jsonl', 16), ('trades.jsonl', 8)):
            with open(os.path.join(self.out, name)) as f:
                self.assertEqual(len([json.loads(x) for x in f]), n, name)
        now = json.load(open(os.path.join(self.out, 'now.json')))
        for sid in PARAMS:
            side, size, fee, slip = PARAMS[sid]
            mine = [t for t in HAND_TRADES if t[0] == sid]
            net = sum(hand_trade(side, size, fee, slip, F.px_of(t[2]), F.px_of(t[4]))['net'] for t in mine)
            s = now['strategies'][sid]
            self.assertEqual(s['closed_trades'], len(mine))
            self.assertTrue(close(s['net_pnl_usd'], net), (sid, s['net_pnl_usd'], net))
            self.assertEqual(s['open'], [])
        self.assertEqual(now['as_of_us'], F.D0 + 302 * US)                       # the last event: bin 300, known at 300 + 2 s

    def test_ledger_refuses_an_existing_run(self):
        with self.assertRaises(Exception):
            L.Ledger(self.out)


class Unfilled(unittest.TestCase):
    def test_entry_without_a_later_bin_stays_open_unfilled(self):
        with tempfile.TemporaryDirectory() as w:
            path = [(10, 10, 5.0), (301, 301, 12.0)]                            # the last bin ends at 300: no fill
            strats, reg, src = F.planted_world(w, obs=F.planted_obs(path=path))
            eng = E.Engine(strats[:1], reg, src, L.Ledger(os.path.join(w, 'run')))
            eng.run()
            self.assertEqual([(d.action, d.t_us) for d in eng.decisions], [('entry', F.D0 + 301 * US)])
            self.assertEqual(eng.fills, [])
            now = json.load(open(os.path.join(w, 'run', 'now.json')))
            o = now['strategies']['S_L']['open']
            self.assertEqual(len(o), 1)
            self.assertEqual((o[0]['coin'], o[0]['entry_te_us'], o[0]['state']), ('AAA', None, 'entering'))
            self.assertEqual(now['strategies']['S_L']['net_pnl_usd'], 0.0)


class Busy(unittest.TestCase):
    def test_entry_cross_ignored_while_open(self):
        with tempfile.TemporaryDirectory() as w:
            path = [(10, 10, 5.0), (20, 20, 12.0), (30, 30, 8.0), (40, 40, 12.0), (200, 200, 5.0), (210, 210, 12.0)]
            st = F.STRATEGIES_TSV.split('\n')[0] + '\nB\tPLANT.threshold_cross\tPLANT.M\tAAA\tup\t10\tlong\ttime_limit:hold_s=100\t1000\t0\t0\n'
            eng = E.Engine(*F.planted_world(w, strategies_tsv=st, obs=F.planted_obs(path=path)))
            eng.run()
            # up at 20 (entry, deadline 120); up at 40 while open: ignored; exit at 120 (bin 123); up at 210: entry, deadline 310 > end 300
            self.assertEqual([((d.t_us - F.D0) // US, d.action) for d in eng.decisions], [(20, 'entry'), (120, 'exit'), (210, 'entry')])
            self.assertEqual([(t['entry_te_us'] - F.D0, t['exit_te_us'] - F.D0) for t in eng.trades], [(21 * US, 123 * US)])


class LagByHand(unittest.TestCase):
    def test_price_metric_and_fills_with_the_lag(self):
        # PRICE.px as the metric, threshold 102.05, lag 2 s: px(18) = 101.8, px(21) = 102.1: the up cross is the bin ending at 21,
        # KNOWN at 23: the decision is at 23 (not 21). Fill: the first bin ending after 23: 24 (px 102.4, known 26). Exit: 23 + 10 s
        # = 33, the first bin ending after 33: 36 (px 103.6, known 38). Fee 0, slippage 0, size 1000: net = 1000 / 102.4 x 1.2.
        # (With no lag: decision 21, deadline 31, exit bin 33: another trade.) No later cross: px keeps rising.
        with tempfile.TemporaryDirectory() as w:
            tsv = F.METRICS_TSV + 'PRICE.px\tPRICE\tpx\tprice\t3\tthe bin close\n'
            st = F.STRATEGIES_TSV.split('\n')[0] + '\nP\tPRICE.threshold_cross\tPRICE.px\tAAA\tup\t102.05\tlong\ttime_limit:hold_s=10\t1000\t0\t0\n'
            eng = E.Engine(*F.planted_world(w, metrics_tsv=tsv, strategies_tsv=st))
            eng.run()
            self.assertEqual([((d.t_us - F.D0) // US, d.action, d.value) for d in eng.decisions], [(23, 'entry', 102.1), (33, 'exit', None)])
            self.assertEqual([((f.te_us - F.D0) // US, (f.known_us - F.D0) // US, f.px) for f in eng.fills], [(24, 26, 102.4), (36, 38, 103.6)])
            self.assertEqual(len(eng.trades), 1)
            self.assertTrue(close(eng.trades[0]['net_usd'], 1000 / 102.4 * 1.2))

    def test_lag_is_required_and_whole(self):
        import pt_l0_base as B
        import pt_l2_inputs as I2
        for bad in (None, -1, 1.5, '2000000'):
            with self.assertRaises(B.Refused) as c:
                I2.PlantedSource(F.DAY, ['AAA'], {}, {}, {}, bad)
            self.assertEqual(c.exception.word, 'BAD_LAG')


class Stale(unittest.TestCase):
    def test_stale_rows_not_traded_and_counted(self):
        # 5 at 10; 12 at 20 STALE (skipped, counted); 13 at 30: 5 -> 13 up: entry at 30; 9 at 40 STALE (skipped); 8 at 50: down: exit
        with tempfile.TemporaryDirectory() as w:
            path = [(10, 10, 5.0, 0), (20, 20, 12.0, 1), (30, 30, 13.0, 0), (40, 40, 9.0, 1), (50, 50, 8.0, 0)]
            obs = {F.CODE_M: {'AAA': [(F.D0 + a * US, F.D0 + k * US, v, s) for a, k, v, s in path]}}
            st = F.STRATEGIES_TSV.split('\n')[0] + '\nQ\tPLANT.threshold_cross\tPLANT.M\tAAA\tup\t10\tlong\topposite_cross\t1000\t0\t0\n'
            eng = E.Engine(*F.planted_world(w, strategies_tsv=st, obs=obs), ledger=L.Ledger(os.path.join(w, 'run')))
            eng.run()
            self.assertEqual([((d.t_us - F.D0) // US, d.action) for d in eng.decisions], [(30, 'entry'), (50, 'exit')])
            now = json.load(open(os.path.join(w, 'run', 'now.json')))
            self.assertEqual(now['strategies']['Q']['stale_skipped'], 2)


class CrossRule(unittest.TestCase):
    def test_cross_boundaries_by_hand(self):
        import pt_l3_rules as R
        d = R.CrossDetector(10.0)
        seq = [5, 10, 12, 10, 8, float('nan'), 12, 12, 9]
        # 5 first (no cross); 5 -> 10 up (5 < 10 <= 10); 10 -> 12 none (10 is not < 10); 12 -> 10 down (12 > 10 >= 10);
        # 10 -> 8 none; NaN skipped; 8 -> 12 up; 12 -> 12 none; 12 -> 9 down
        self.assertEqual([d.feed(x) for x in seq], [None, 'up', None, 'down', None, None, 'up', None, 'down'])
        d = R.CrossDetector(10.0)
        self.assertEqual([d.feed(x) for x in (12, 15, 9)], [None, None, 'down'])        # the first value never crosses
        d = R.CrossDetector(-1.0)
        self.assertEqual([d.feed(x) for x in (-3, -1, -0.5, -2)], [None, 'up', None, 'down'])


class FillRule(unittest.TestCase):
    """the fill model's own rules by hand (the engine also orders bins before rows at one time: these guard the rule itself)"""

    def test_fills_at_strictly_after(self):
        import pt_l0_base as B
        import pt_l3_fills as P
        b = B.Bin('AAA', 45 * US, 47 * US, 100.0, 100.0, 100.0)
        self.assertFalse(P.fills_at(b, 45 * US))                     # a bin that ends at the decision: never
        self.assertTrue(P.fills_at(b, 45 * US - 1))
        self.assertFalse(P.fills_at(b, 40 * US, 45 * US))            # an exit never fills in its entry's bin
        self.assertTrue(P.fills_at(b, 40 * US, 45 * US - 1))
        late = B.Bin('AAA', 18 * US, 23 * US, 100.0, 100.0, 100.0)      # known after a decision at 20, but its trades ended at 18
        self.assertFalse(P.fills_at(late, 20 * US))

    def test_px_fee_side_by_hand(self):
        import pt_l3_fills as P
        self.assertTrue(close(P.px_eff(200.0, 'buy', 25), 200.5))   # 200 x 1.0025
        self.assertTrue(close(P.px_eff(200.0, 'sell', 25), 199.5))
        self.assertTrue(close(P.fee_usd(1000.0, 7.5), 0.75))
        self.assertEqual([P.order_side(s, a) for s in ('long', 'short') for a in ('entry', 'exit')], ['buy', 'sell', 'sell', 'buy'])


class Sources(unittest.TestCase):
    def test_live_source_is_a_stub_of_the_same_interface(self):
        live = I.LiveSource()
        for name in ('day', 'coins', 'index', 'obs', 'bins', 'end_us'):
            self.assertTrue(callable(getattr(live, name)))
        with self.assertRaises(NotImplementedError):
            live.coins()


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    ok = r.wasSuccessful() and r.testsRun > 0
    print('%s test_planted_path_v1: %d tests, %d failures, %d errors' % ('PASS' if ok else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(0 if ok else 1)
