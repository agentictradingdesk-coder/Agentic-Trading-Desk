"""Unit tests for input_health V0.1, written before the code. Expected states are typed by hand from ARCHITECTURE.md F2-F11."""
import os, sys, json, tempfile, unittest
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, 'code'))
import contract as C
import health_core as H

ROWS = ('code\tscope_kind\tkind\tcadence_s\tmax_stale_s\tcarry_max_s\trecover\tlimit_source\tnotes\n'
        'P\tcoin\tperiodic\t3\t6\t0\tfresh_samples:2\tTEST\t\n'
        'V\tmarket\tperiodic\t60\t120\t3600\tfresh_samples:1\tTEST\t\n'
        'A\tmarket\tevent\t60\t11\t0\tfresh_samples:1\tTEST\t\n')
CARD = {"strategy": "T", "phases": {"open": {"required": ["A", "P", "V"], "carry_ok": ["V"]},
        "exit": {"required": ["P"], "carry_ok": []}}, "overrides": {}, "max_fill_delay_s": None}


def mk(rows=ROWS, card=CARD, silence=1e9):
    d = tempfile.mkdtemp()
    open(os.path.join(d, 'c.tsv'), 'w').write(rows)
    open(os.path.join(d, 'T.json'), 'w').write(json.dumps(card))
    con = C.load_contract(os.path.join(d, 'c.tsv'))
    crd = C.load_card(os.path.join(d, 'T.json'), con)
    return H.StrategyHealth(con, crd, health_max_silence_s=silence)


class Contract(unittest.TestCase):
    def bad(self, rows, word):
        with self.assertRaises(C.ContractError) as e: mk(rows)
        self.assertIn(word, str(e.exception))
    def test_refusals(self):
        h = ROWS.split('\n')[0] + '\n'
        self.bad(h + 'P\tcoin\tperiodic\t3\tnan\t0\tfresh_samples:2\tT\t\n', 'max_stale_s')
        self.bad(h + 'P\tcoin\tperiodic\t3\t-1\t0\tfresh_samples:2\tT\t\n', 'max_stale_s')
        self.bad(h + 'P\tcoin\tperiodic\t3\t6\t0\tfresh_samples:2\tT\t\nP\tcoin\tperiodic\t3\t6\t0\tfresh_samples:2\tT\t\n', 'duplicate')
        self.bad(h + 'P\tplanet\tperiodic\t3\t6\t0\tfresh_samples:2\tT\t\n', 'scope_kind')
        self.bad(h + 'P\tcoin\tperiodic\t3\t6\t0\tmagic:2\tT\t\n', 'recover')
        self.bad(h.replace('notes', 'extra'), 'header')
        self.bad(h + 'P\tcoin\tperiodic\t3\t6\t2\tfresh_samples:2\tT\t\n', 'carry_max_s')  # carry below max_stale
    def test_card_unknown_input(self):
        card = dict(CARD); card['phases'] = {"open": {"required": ["ZZ"], "carry_ok": []}}
        with self.assertRaises(C.ContractError) as e: mk(card=card)
        self.assertIn('ZZ', str(e.exception))
    def test_carry_ok_not_allowed_by_contract(self):
        card = dict(CARD); card['phases'] = {"open": {"required": ["P"], "carry_ok": ["P"]}}
        with self.assertRaises(C.ContractError): mk(card=card)


class States(unittest.TestCase):
    def st(self, s, code, scope, now): return s.state(code, scope, now)[0]

    def test_unknown_then_recovering_then_fresh(self):     # F2, F4, F11 (start = UNKNOWN, must prove n=2)
        s = mk()
        self.assertEqual(self.st(s, 'P', 'BTC', 100.0), 'UNKNOWN')
        s.observe('P', 'BTC', 100.0, 101.0)
        self.assertEqual(self.st(s, 'P', 'BTC', 101.0), 'RECOVERING')   # 1 of 2
        s.observe('P', 'BTC', 103.0, 104.0)
        self.assertEqual(self.st(s, 'P', 'BTC', 104.0), 'FRESH')

    def test_edges_max_stale(self):                         # F2 at limit-1, limit, limit+1 (inclusive limit)
        s = mk(); s.observe('P', 'BTC', 0.0, 1.0); s.observe('P', 'BTC', 3.0, 4.0)
        self.assertEqual(self.st(s, 'P', 'BTC', 9.0), 'FRESH')    # age 5
        self.assertEqual(self.st(s, 'P', 'BTC', 10.0), 'FRESH')   # age 6 = limit
        self.assertEqual(self.st(s, 'P', 'BTC', 10.5), 'STALE')   # age 6.5

    def test_hole_needs_recovery(self):                     # F4: after a gap > max_stale, n fresh samples again
        s = mk(); s.observe('P', 'BTC', 0.0, 1.0); s.observe('P', 'BTC', 3.0, 4.0)
        s.observe('P', 'BTC', 30.0, 31.0)                         # gap 27 s > 6
        self.assertEqual(self.st(s, 'P', 'BTC', 31.0), 'RECOVERING')
        s.observe('P', 'BTC', 33.0, 34.0)
        self.assertEqual(self.st(s, 'P', 'BTC', 34.0), 'FRESH')

    def test_carry_keeps_original_age(self):                 # F3
        s = mk(); s.observe('V', 'MARKET', 0.0, 10.0)
        self.assertEqual(self.st(s, 'V', 'MARKET', 130.0), 'FRESH')     # age 120
        self.assertEqual(self.st(s, 'V', 'MARKET', 131.0), 'CARRIED')   # age 121
        self.assertEqual(s.state('V', 'MARKET', 3610.0)[1], 3600.0)     # age reported from the original value
        self.assertEqual(self.st(s, 'V', 'MARKET', 3610.0), 'CARRIED')  # age 3600 = carry limit
        self.assertEqual(self.st(s, 'V', 'MARKET', 3611.0), 'STALE')

    def test_heartbeat_silence_is_stale(self):              # F5
        s = mk(); s.observe('A', 'MARKET', 0.0, 0.0)
        self.assertEqual(self.st(s, 'A', 'MARKET', 11.0), 'FRESH')
        self.assertEqual(self.st(s, 'A', 'MARKET', 12.0), 'STALE')

    def test_no_lookahead(self):                            # 5.3: avail_ts after now is not usable
        s = mk(); s.observe('P', 'BTC', 0.0, 1.0); s.observe('P', 'BTC', 3.0, 4.0)
        s.observe('P', 'BTC', 6.0, 50.0)
        self.assertEqual(self.st(s, 'P', 'BTC', 11.0), 'STALE')        # newest usable avail 4, age 7
        self.assertEqual(self.st(s, 'P', 'BTC', 50.0), 'RECOVERING')   # usable now; came after a 46 s gap

    def test_dupes_and_late_older(self):                    # F9
        s = mk(); s.observe('P', 'BTC', 0.0, 1.0); s.observe('P', 'BTC', 3.0, 4.0)
        s.observe('P', 'BTC', 3.0, 9.0)                            # duplicate event_ts, same revision
        s.observe('P', 'BTC', 1.5, 9.5)                            # older event arriving late
        self.assertEqual(self.st(s, 'P', 'BTC', 10.5), 'STALE')    # age from avail 4: 6.5

    def test_holes(self):                                   # holes from arrivals only, known when the next value arrives
        s = mk(); s.observe('P', 'BTC', 0.0, 1.0); s.observe('P', 'BTC', 3.0, 4.0); s.observe('P', 'BTC', 30.0, 31.0)
        self.assertEqual(s.holes('P', 'BTC', 20.0), ())           # the value at 31 is not known yet at 20
        self.assertEqual(s.holes('P', 'BTC', 31.0), ((10.0, 31.0),))
        self.assertEqual(s.holes('V', 'MARKET', 31.0), ())

    def test_first_seen(self):
        s = mk(); self.assertIsNone(s.first_seen('P', 'BTC', 5.0)); s.observe('P', 'BTC', 0.0, 1.0); s.observe('P', 'BTC', 3.0, 4.0)
        self.assertEqual(s.first_seen('P', 'BTC', 0.5), None); self.assertEqual(s.first_seen('P', 'BTC', 9.0), 1.0)

    def test_earlier_second_after_later(self):            # STRATEGY ASK3 P1/M1: no negative age, no answer from a later arrival
        s = mk()
        for x in range(1000, 1101, 3): s.observe('P', 'BTC', float(x), float(x))
        s.observe('P', 'BTC', 1130.0, 1130.0)
        self.assertEqual(self.st(s, 'P', 'BTC', 1120.0), 'STALE')
        self.assertEqual(self.st(s, 'P', 'BTC', 1135.0), 'RECOVERING')
        st, age = s.state('P', 'BTC', 1120.0)
        self.assertEqual((st, age), ('STALE', 21.0))            # newest known at 1120 is 1099
        self.assertEqual(s.holes('P', 'BTC', 1120.0), ())       # the hole is known only at 1130
        self.assertEqual(s.holes('P', 'BTC', 1135.0), ((1105.0, 1130.0),))

    def test_history_bounded(self):
        s = mk()
        for x in range(0, 40000, 3): s.observe('P', 'BTC', float(x), float(x))
        s.state('P', 'BTC', 40000.0)
        tr = s.tracks[('P', 'BTC')]
        self.assertLess(len(tr.hist_t), 2 * 7200 // 3 + 10)
        with self.assertRaises(ValueError): s.state('P', 'BTC', 10.0)

    def test_bad_call(self):
        s = mk()
        with self.assertRaises(ValueError): s.observe('P', 'BTC', float('nan'), 1.0)
        with self.assertRaises(ValueError): s.observe('ZZ', 'BTC', 1.0, 1.0)
        with self.assertRaises(ValueError): s.observe('V', 'BTC', 1.0, 1.0)          # market input given a coin scope


class Verdicts(unittest.TestCase):
    def fill(self, s, t):                                   # everything fresh at t
        for k in (6, 3): s.observe('P', 'BTC', t - k, t - k)
        s.observe('V', 'MARKET', t - 60, t - 30); s.observe('A', 'MARKET', t - 1, t - 1)

    def test_valid(self):
        s = mk(); self.fill(s, 1000.0)
        v = s.verdict('open', 1000.0, coin='BTC')
        self.assertEqual((v.word, v.reasons), ('VALID', ()))

    def test_degraded_on_carry(self):                       # F6
        s = mk(); self.fill(s, 1000.0)
        for t in (1003.0, 1006.0, 1009.0, 1012.0): s.observe('P', 'BTC', t, t)
        s.observe('A', 'MARKET', 1214.0, 1214.0)
        for t in range(1203, 1216, 3): s.observe('P', 'BTC', float(t), float(t))
        v = s.verdict('open', 1215.0, coin='BTC')            # V age 245 > 120: carried
        self.assertEqual(v.word, 'DEGRADED'); self.assertEqual(v.reasons, ('V:CARRIED',))

    def test_invalid_names_every_input(self):
        s = mk(); self.fill(s, 1000.0)
        v = s.verdict('open', 1020.0, coin='BTC')            # A age 21 > 11, P age 17 > 6, V fresh
        self.assertEqual(v.word, 'INVALID'); self.assertEqual(v.reasons, ('A:STALE', 'P:STALE'))

    def test_phase_exit_ignores_alarms(self):
        s = mk(); self.fill(s, 1000.0)
        s.observe('P', 'BTC', 1003.0, 1003.0); s.observe('P', 'BTC', 1006.0, 1006.0)
        self.assertEqual(s.verdict('exit', 1006.0, coin='BTC').word, 'VALID')

    def test_health_silent(self):                           # F10
        s = mk(silence=10); self.fill(s, 1000.0)
        v = s.verdict('exit', 1011.0, coin='BTC')
        self.assertEqual(v.word, 'INVALID'); self.assertIn('HEALTH_SILENT', v.reasons)

    def test_counts_and_log(self):                          # F7, F8
        s = mk(); self.fill(s, 1000.0)
        s.verdict('open', 1000.0, coin='BTC'); s.verdict('open', 1020.0, coin='BTC'); s.verdict('open', 1021.0, coin='BTC')
        self.assertEqual(s.counts[('19700101', 'open', 'A:STALE')], 2)
        kinds = [l.split('\t')[1] for l in s.log_lines]
        self.assertIn('HEALTH', kinds); self.assertIn('VERDICT', kinds)
        self.assertEqual(sum(1 for l in s.log_lines if l.split('\t')[1] == 'VERDICT'), 2)   # VALID is not logged

    def test_determinism(self):                             # N5
        a, b = mk(), mk()
        for s in (a, b):
            self.fill(s, 1000.0); s.verdict('open', 1000.0, coin='BTC'); s.verdict('open', 1020.0, coin='BTC')
        self.assertEqual(a.log_lines, b.log_lines)

    def test_unknown_phase(self):
        s = mk()
        with self.assertRaises(ValueError): s.verdict('dance', 1.0, coin='BTC')


class Speed(unittest.TestCase):
    def test_bench(self):                                   # N1 (generous bound here; real numbers printed)
        import time
        s = mk()
        Verdicts.fill(None, s, 1000.0)
        n = 20000; t0 = time.perf_counter()
        for i in range(n): s.verdict('open', 1000.0, coin='BTC')
        us = (time.perf_counter() - t0) / n * 1e6
        print('BENCH verdict_us %.2f' % us)
        self.assertLess(us, 50.0)


if __name__ == '__main__':
    unittest.main(verbosity=1)
