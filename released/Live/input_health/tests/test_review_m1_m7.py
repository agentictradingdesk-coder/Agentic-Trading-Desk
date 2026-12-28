"""Tests for GPT REVIEW 05875c8073ae5efc must-fixes M1-M7 (input_health V0.3, LIVE4 lane STRAT, 6 Nov 2026). Written BEFORE the code.
Expected states and verdicts are typed by hand from the timelines below (not computed by health_core); tests/oracle_check.py is a
second, independent computation used only as a checker (M5)."""
import os, sys, json, tempfile, unittest, re
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, 'code')); sys.path.insert(0, os.path.join(HOME, 'tests'))
import contract as C
import health_core as H

HEAD2 = 'code\tscope_kind\tkind\tcadence_s\tmax_stale_s\tcarry_max_s\trecover\tlimit_source\tnotes\tupstream\twindow_s\tpublisher\n'
ROWS2 = (HEAD2 +
         'P\tcoin\tperiodic\t3\t6\t0\tfresh_samples:2\tTEST\t\t-\t0\trecorder\n'
         'V\tmarket\tperiodic\t60\t120\t3600\tfresh_samples:1\tTEST\t\t-\t3600\tctxm\n'
         'A\tmarket\tevent\t60\t11\t0\tfresh_samples:1\tTEST\t\t-\t0\tdetector\n'
         'Q\tmarket\tperiodic\t1\t6\t0\tfresh_samples:2\tTEST\t\t-\t0\trecorder\n'
         'D\tmarket\tperiodic\t60\t90\t0\tfresh_samples:1\tTEST\tderived from Q\tQ\t3600\tlayer\n'
         'R\tcoin\tperiodic\t5\t15\t0\tfresh_samples:1\tTEST\tobserved only\t-\t0\tlayer\n')
CARD2 = {"strategy": "T", "phases": {"open": {"required": ["A", "P", "V"], "carry_ok": ["V"]},
         "fill": {"required": ["P"], "carry_ok": []}, "exit": {"required": ["P"], "carry_ok": []},
         "derived": {"required": ["D"], "carry_ok": []}},
         "observed": ["R"], "overrides": {}, "max_fill_delay_s": None, "source": "test"}


def files(rows=ROWS2, card=CARD2):
    d = tempfile.mkdtemp()
    open(os.path.join(d, 'c.tsv'), 'w').write(rows)
    open(os.path.join(d, 'T.json'), 'w').write(json.dumps(card))
    return os.path.join(d, 'c.tsv'), os.path.join(d, 'T.json')


def mk(rows=ROWS2, card=CARD2, declared=None, silence=1e9):
    c, k = files(rows, card)
    con = C.load_contract(c)
    return H.StrategyHealth(con, C.load_card(k, con, declared=declared), health_max_silence_s=silence)


def feed_p(s, coin, a, b, step=3.0):
    t = a
    while t <= b:
        s.observe('P', coin, t, t); t += step


class M1_Equality(unittest.TestCase):
    """M1: the equality claimed is (a) same arrivals -> same lines, (b) an answer at a second never changes after a later arrival
    (a refill does not rewrite what live knew). No claim that a run with a hole equals a clean run."""
    def test_refill_does_not_rewrite_the_past(self):
        s = mk(); s.observe('V', 'MARKET', 0.0, 10.0); s.observe('A', 'MARKET', 990.0, 990.0); feed_p(s, 'BTC', 900.0, 999.0)
        v1 = s.verdict('open', 1020.0, coin='BTC')                  # P last 999 -> age 21: STALE (typed: INVALID P:STALE, A:STALE)
        self.assertEqual((v1.word, v1.reasons), ('INVALID', ('A:STALE', 'P:STALE')))
        lines1 = list(s.log_lines)
        for t in (1002.0, 1005.0, 1008.0, 1011.0, 1014.0, 1017.0, 1020.0):
            s.observe('P', 'BTC', t, 1100.0)                        # the refill of the hole, known at 1100
        s.observe('A', 'MARKET', 1015.0, 1100.0)
        v2 = s.verdict('open', 1020.0, coin='BTC')
        self.assertEqual((v2.word, v2.reasons), (v1.word, v1.reasons))
        self.assertEqual(s.log_lines[:len(lines1)], lines1)        # append-only

    def test_removed_then_restored_slow_level(self):                    # GPT M1 counterexample: the sole SLOW_LEVEL observation
        s = mk(); s.observe('A', 'MARKET', 1000.0, 1000.0); feed_p(s, 'BTC', 994.0, 1000.0)
        self.assertEqual(s.verdict('open', 1000.0, coin='BTC').reasons, ('V:UNKNOWN',))
        s.observe('V', 'MARKET', 950.0, 1001.0)                     # restored later
        self.assertEqual(s.verdict('open', 1000.0, coin='BTC').reasons, ('V:UNKNOWN',))
        s.observe('A', 'MARKET', 1001.0, 1001.0); s.observe('P', 'BTC', 1001.0, 1001.0)
        self.assertEqual(s.verdict('open', 1001.0, coin='BTC').word, 'VALID')

    def test_same_arrivals_same_lines(self):
        a, b = mk(), mk()
        for s in (a, b):
            feed_p(s, 'BTC', 0.0, 600.0); feed_p(s, 'BTC', 2400.0, 2460.0)
            for t in (300.0, 607.0, 2400.0, 2403.0): s.verdict('exit', t, coin='BTC')
        self.assertEqual(a.log_lines, b.log_lines)


# Hand-typed timeline T30 (M2): P every 3 s 0..600, a 30 min hole, then every 3 s from 2400; a position is open from 300,
# an entry decided at 700 (inside the hole) is pending. max_stale 6, recover 2 samples.
T30 = [(300.0, 'VALID', ()), (606.0, 'VALID', ()), (607.0, 'INVALID', ('P:STALE',)), (1500.0, 'INVALID', ('P:STALE',)),
       (2399.0, 'INVALID', ('P:STALE',)), (2400.0, 'INVALID', ('P:RECOVERING',)), (2402.0, 'INVALID', ('P:RECOVERING',)),
       (2403.0, 'VALID', ())]


class M2_OpenTrades(unittest.TestCase):
    def setUp(self):
        self.s = mk(); feed_p(self.s, 'BTC', 0.0, 600.0); feed_p(self.s, 'BTC', 2400.0, 2460.0)

    def test_exit_phase_through_a_30_min_hole(self):
        for t, word, reasons in T30:
            v = self.s.verdict('exit', t, coin='BTC')
            self.assertEqual((t, v.word, v.reasons), (t, word, reasons))

    def test_pending_fill_waits_for_recovery(self):
        for t, word, reasons in T30:
            if t < 700: continue
            self.assertEqual(self.s.verdict('fill', t, coin='BTC').word, word)

    def test_hole_known_only_at_recovery(self):              # GAP/LATE books known_at = recovery, never the event time
        self.assertEqual(self.s.holes('P', 'BTC', 2399.0), ())
        self.assertEqual(self.s.holes('P', 'BTC', 2400.0), ((606.0, 2400.0),))

    def test_other_coin_unaffected(self):                     # scope: the hole is BTC's only
        feed_p(self.s, 'ETH', 0.0, 2460.0)
        self.assertEqual(self.s.verdict('exit', 1500.0, coin='ETH').word, 'VALID')


class M3_Clocks(unittest.TestCase):
    def test_revision_identity_known_at(self):               # the same minute delivered twice; the revision only after its arrival
        s = mk(); s.observe('V', 'MARKET', 600.0, 610.0, rev=0); s.observe('V', 'MARKET', 600.0, 700.0, rev=1)
        self.assertIsNone(s.known_rev('V', 'MARKET', 600.0, 605.0))
        self.assertEqual(s.known_rev('V', 'MARKET', 600.0, 650.0), 0)
        self.assertEqual(s.known_rev('V', 'MARKET', 600.0, 700.0), 1)
        self.assertEqual(s.state('V', 'MARKET', 731.0)[0], 'CARRIED')   # age from 610 (121 s): the revision did not refresh it
        self.assertEqual(s.known_rev('V', 'MARKET', 600.0, 650.0), 0)  # asked again at an earlier second: still 0

    def test_old_duplicate_does_not_refresh(self):
        s = mk(); s.observe('V', 'MARKET', 600.0, 610.0); s.observe('V', 'MARKET', 600.0, 725.0, rev=0)
        self.assertEqual(s.state('V', 'MARKET', 731.0), ('CARRIED', 121.0))

    def test_future_dated_sample_refused_not_crash(self):
        s = mk(); s.observe('P', 'BTC', 500.0, 100.0)               # describes 500, read at 100: a clock fault
        self.assertEqual(s.state('P', 'BTC', 101.0)[0], 'UNKNOWN')
        self.assertEqual(s.counts.get(('FUTURE_SAMPLE', 'P')), 1)
        self.assertTrue(any('\tREFUSED_SAMPLE\tP\tBTC\tFUTURE' in l for l in s.log_lines))

    def test_same_second_arrival_order_kept(self):
        s = mk(); s.observe('P', 'BTC', 10.0, 20.0); s.observe('P', 'BTC', 9.0, 20.0)     # the older event second: ignored
        self.assertEqual(s.state('P', 'BTC', 20.0), ('RECOVERING', 0.0))
        self.assertEqual(s.tracks[('P', 'BTC')].last_event, 10.0)

    def test_revision_survives_restart_as_unknown(self):     # a restart knows nothing: no inherited revision or freshness
        s = mk(); s.observe('V', 'MARKET', 600.0, 610.0, rev=3)
        s2 = mk()
        self.assertIsNone(s2.known_rev('V', 'MARKET', 600.0, 650.0)); self.assertEqual(s2.state('V', 'MARKET', 650.0)[0], 'UNKNOWN')


class M4_Lifecycle(unittest.TestCase):
    def test_derived_alive_while_input_frozen(self):         # D keeps publishing; its upstream Q is frozen: D is not FRESH
        s = mk()
        for t in range(0, 61): s.observe('Q', 'MARKET', float(t), float(t))
        for t in (60.0, 120.0, 180.0): s.observe('D', 'MARKET', t, t)
        self.assertEqual(s.state('D', 'MARKET', 60.0)[0], 'FRESH')
        self.assertEqual(s.state('D', 'MARKET', 180.0)[0], 'STALE')              # Q age 120 > 6
        v = s.verdict('derived', 180.0)
        self.assertEqual((v.word, v.reasons), ('INVALID', ('D:STALE(Q)',)))

    def test_snapshot_expires(self):                          # a frozen GREEN snapshot must not be read as health
        s = mk(); feed_p(s, 'BTC', 0.0, 30.0)
        snap = s.snapshot(30.0, coins=('BTC',))
        self.assertEqual(snap['as_of'], 30.0); self.assertEqual(snap['inputs']['P|BTC'][0], 'FRESH')
        self.assertEqual(H.snapshot_usable(snap, 35.0, 10.0), (True, ''))
        self.assertEqual(H.snapshot_usable(snap, 41.0, 10.0)[0], False)
        self.assertIn('SNAPSHOT_EXPIRED', H.snapshot_usable(snap, 41.0, 10.0)[1])
        self.assertIn('SNAPSHOT_FROM_FUTURE', H.snapshot_usable(snap, 29.0, 10.0)[1])

    def test_detector_silence_is_invalid(self):              # feed fine, detector heartbeat stopped
        s = mk(); s.observe('V', 'MARKET', 0.0, 10.0); feed_p(s, 'BTC', 0.0, 120.0); s.observe('A', 'MARKET', 60.0, 60.0)
        self.assertEqual(s.verdict('open', 120.0, coin='BTC').reasons, ('A:STALE',))

    def test_restart_mid_recovering(self):
        s = mk(); s.observe('P', 'BTC', 0.0, 1.0)
        self.assertEqual(s.state('P', 'BTC', 1.0)[0], 'RECOVERING')
        s2 = mk(); s2.observe('P', 'BTC', 3.0, 4.0)                 # the new process saw one sample only
        self.assertEqual(s2.state('P', 'BTC', 4.0)[0], 'RECOVERING')

    def test_contract_refuses_bad_upstream(self):
        for row, word in (('D\tmarket\tperiodic\t60\t90\t0\tfresh_samples:1\tT\t\tZZ\t0\tx\n', 'upstream'),
                          ('D\tmarket\tperiodic\t60\t90\t0\tfresh_samples:1\tT\t\tD\t0\tx\n', 'upstream'),
                          ('D\tmarket\tperiodic\t60\t90\t0\tfresh_samples:1\tT\t\tP\t0\tx\n', 'upstream'),     # market from a coin input
                          ('D\tmarket\tperiodic\t60\t90\t0\tfresh_samples:1\tT\t\t-\t-5\tx\n', 'window_s')):
            rows = HEAD2 + 'P\tcoin\tperiodic\t3\t6\t0\tfresh_samples:2\tTEST\t\t-\t0\tr\n' + row
            with self.assertRaises(C.ContractError) as e: C.load_contract(files(rows, CARD2)[0])
            self.assertIn(word, str(e.exception))
        rows = HEAD2 + 'X\tmarket\tperiodic\t60\t90\t0\tfresh_samples:1\tT\t\tY\t0\tx\nY\tmarket\tperiodic\t60\t90\t0\tfresh_samples:1\tT\t\tX\t0\tx\n'
        with self.assertRaises(C.ContractError) as e: C.load_contract(files(rows, CARD2)[0])
        self.assertIn('cycle', str(e.exception))


class M5_Proof(unittest.TestCase):
    """an independent checker of an action record (tests/oracle_check.py) and its mutants: each corruption must be rejected"""
    def setUp(self):
        import oracle_check as O
        self.O = O
        c, k = files(); self.con = C.load_contract(c); self.card = C.load_card(k, self.con)
        self.arr = [('P', 'BTC', t, t) for t in [x * 3.0 for x in range(0, 201)] + [x * 3.0 for x in range(800, 821)]]
        self.arr += [('V', 'MARKET', 0.0, 10.0), ('A', 'MARKET', 590.0, 590.0), ('A', 'MARKET', 2440.0, 2440.0)]
        self.opps = [(t, 'exit', 'BTC') for t, _, _ in T30]

    def record(self):
        s = H.StrategyHealth(self.con, self.card, health_max_silence_s=1e9)
        for a in self.arr: s.observe(*a)
        return [dict(t=t, phase=ph, coin=c, word=s.verdict(ph, t, coin=c).word, acted=s.verdict(ph, t, coin=c).word != 'INVALID') for t, ph, c in self.opps]

    def test_oracle_matches_hand_timeline(self):
        got = [(t, self.O.oracle_verdict(self.con, self.card, self.arr, 'exit', t, 'BTC')) for t, _, _ in T30]
        self.assertEqual(got, [(t, (w, r)) for t, w, r in T30])

    def test_true_record_passes(self):
        self.assertEqual(self.O.check(self.con, self.card, self.arr, self.record(), self.opps), [])

    def test_checker_rejects_each_corruption(self):
        good = self.record()
        def bad(fn, word):
            rec = [dict(x) for x in good]; fn(rec)
            probs = self.O.check(self.con, self.card, self.arr, rec, self.opps)
            self.assertTrue(any(p.startswith(word) for p in probs), (word, probs))
        bad(lambda r: r.pop(2), 'NO_ROW')                                                     # a dropped log row
        bad(lambda r: r[2].update(word='VALID', acted=True), 'WORD_DIFFERS')                  # stale labelled fresh
        bad(lambda r: [x.update(acted=False) for x in r], 'NOT_TAKEN')                        # every entry disabled (inert)
        bad(lambda r: r[-1].update(word='INVALID', acted=False), 'WORD_DIFFERS')              # INVALID kept after recovery
        bad(lambda r: r[3].update(acted=True), 'ACTED_ON_INVALID')
        bad(lambda r: r[0].update(word=None), 'MISSING_VERDICT')
        arr_no_hb = [a for a in self.arr if a[0] != 'A']                                      # detector heartbeat omitted
        opp = [(606.0, 'open', 'BTC')]
        s = H.StrategyHealth(self.con, self.card, health_max_silence_s=1e9)
        rec = [dict(t=606.0, phase='open', coin='BTC', word='VALID', acted=True)]
        self.assertTrue(any(p.startswith('WORD_DIFFERS') for p in self.O.check(self.con, self.card, arr_no_hb, rec, opp)))

    def test_vacuous_record_refused(self):                    # no opportunity at all is not a pass
        self.assertEqual(self.O.check(self.con, self.card, self.arr, [], []), ['NO_OPPORTUNITY'])


class M6_DataLaw(unittest.TestCase):
    """input_health reads no data: no file, no clock, no network; the date window is the reader's (the layer's S0) duty"""
    def test_core_has_no_io(self):
        src = open(os.path.join(HOME, 'code', 'health_core.py')).read()
        imports = set(re.findall(r'^\s*(?:import|from)\s+([a-zA-Z_][\w]*)', src, re.M))
        self.assertTrue(imports <= {'bisect', 'math', 'time', 'collections'}, imports)
        self.assertNotIn('open(', src); self.assertNotIn('time.time', src); self.assertNotIn('datetime.now', src)

    def test_contract_reads_only_given_paths(self):
        src = open(os.path.join(HOME, 'code', 'contract.py')).read()
        for w in ('glob', 'listdir', 'walk', 'environ', 'urlopen', 'socket'):
            self.assertNotIn(w, src)


class M7_Inventory(unittest.TestCase):
    def test_observed_inputs_never_gate(self):
        s = mk(); s.observe('V', 'MARKET', 0.0, 10.0); s.observe('A', 'MARKET', 99.0, 99.0); feed_p(s, 'BTC', 90.0, 99.0)
        self.assertEqual(s.verdict('open', 99.0, coin='BTC').word, 'VALID')            # R never observed: still VALID
        self.assertEqual(s.observed_states(99.0, coin='BTC'), (('R', 'UNKNOWN'),))

    def test_undeclared_dependency_refused(self):
        with self.assertRaises(C.ContractError) as e: mk(declared=('A', 'P', 'V', 'D', 'R', 'Q'))
        self.assertIn('Q', str(e.exception)); self.assertIn('undeclared', str(e.exception))
        mk(declared=('A', 'P', 'V', 'D', 'R'))

    def test_observed_unknown_refused(self):
        card = dict(CARD2); card['observed'] = ['ZZ']
        with self.assertRaises(C.ContractError): mk(card=card)

    def test_looser_override_refused(self):
        card = dict(CARD2); card['overrides'] = {'P': {'max_stale_s': 60}}
        with self.assertRaises(C.ContractError): mk(card=card)

    def test_real_contract_has_every_input_of_the_card(self):
        con = C.load_contract(os.path.join(HOME, 'contracts', 'INPUT_CONTRACT_V2.tsv'))
        need = {'ALARMS', 'PX3S', 'SLOW_LEVEL', 'COIN_READING_2', 'COIN_READING_4', 'COIN_READING_3', 'COIN_READING_1', 'MARKET_READING'}
        self.assertTrue(need <= set(con), need - set(con))
        card = C.load_card(os.path.join(HOME, 'strategies', 'EXAMPLE.json'), con, declared=tuple(sorted(need)))
        self.assertEqual(card.phases['open'][0], ('ALARMS', 'PX3S', 'SLOW_LEVEL'))       # gating unchanged from V0.2
        self.assertEqual(set(card.observed), need - {'ALARMS', 'PX3S', 'SLOW_LEVEL'})


if __name__ == '__main__':
    unittest.main(verbosity=1)
