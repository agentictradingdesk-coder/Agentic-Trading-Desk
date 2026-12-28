"""T43 / E31 / E39 (FEED_SCOPE_ARCH_V1_6, B08): COINLIST admission and clocks. Planted lists in a temp dir; stdlib unittest."""
import calendar, datetime, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
import feed_v16_coinlist as C

S = 10**9
def ns(s):
    return calendar.timegm(datetime.datetime.strptime(s, '%Y-%m-%d %H:%M:%S').timetuple()) * S

MON = '20261130'   # a Monday
KEEP = ['BONK', 'BTC']
HDR = '\t'.join(C.COLUMNS) + '\n'


def write(d, monday, rows, committed, eff=None, sha=None):
    p = os.path.join(d, 'COINLIST_%s.tsv' % monday)
    raw = (HDR + ''.join('\t'.join(r) + '\n' for r in rows)).encode()
    open(p, 'wb').write(raw)
    if eff is None:
        eff = C.effective_from_ns(C.utc_midnight_ns(monday), committed)
    open(p[:-4] + '.ok', 'w').write('sha16\t%s\ncommitted_at_ns\t%d\neffective_from_utc_ns\t%d\n' % (sha or C.sha16_bytes(raw), committed, eff))
    return p


GOOD = [('BTC', 'BTCUSDT', 'BTC', 'KEEP', '20250901'), ('BONK', '1000BONKUSDT', 'kBONK', 'KEEP', '20261026'),
        ('ETH', 'ETHUSDT', 'ETH', 'ROSTER', '20250901'), ('YYY', 'YYYUSDT', '', 'RECORD_ONLY', '20261130')]


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def test_on_time_and_stages(self):
        a = C.admit_coinlist(write(self.d, MON, GOOD, ns('2026-11-29 22:20:00')), KEEP)
        self.assertEqual(a.effective_from_ns, ns('2026-11-30 00:00:00'))
        self.assertEqual([r['coin'] for r in C.used_by_build_and_live(a)], ['BTC', 'BONK', 'ETH'])
        self.assertEqual(len(C.recorded_by_feed(a)), 4)        # RECORD_ONLY recorded by the feed only

    def test_late_commits_midnight_edges(self):                    # E39
        a = C.admit_coinlist(write(self.d, MON, GOOD, ns('2026-11-30 23:59:59')), KEEP)
        self.assertEqual(a.effective_from_ns, ns('2026-12-01 00:00:00'))
        b = C.admit_coinlist(write(self.d, MON, GOOD, ns('2026-12-01 00:00:01')), KEEP)
        self.assertEqual(b.effective_from_ns, ns('2026-12-02 00:00:00'))
        c = C.admit_coinlist(write(self.d, MON, GOOD, ns('2026-11-30 05:00:00')), KEEP)   # E31: Monday 05:00 -> Tuesday 00:00
        self.assertEqual(c.effective_from_ns, ns('2026-12-01 00:00:00'))

    def test_restart_same_answer(self):
        old = C.admit_coinlist(write(self.d, '20261123', GOOD, ns('2026-11-22 22:20:00')), KEEP)
        new = C.admit_coinlist(write(self.d, MON, GOOD, ns('2026-11-30 05:00:00')), KEEP)
        self.assertIs(C.governing([old, new], ns('2026-11-30 12:00:00')), old)   # late list not yet in effect
        self.assertIs(C.governing([new, old], ns('2026-12-01 00:05:00')), new)   # a reader restarted Tuesday 00:05
        self.assertIsNone(C.governing([new], ns('2026-11-30 12:00:00')))         # first start: COINLIST_MISSING

    def refuse(self, code, rows=GOOD, **kw):
        with self.assertRaises(C.CoinlistRefused) as e:
            C.admit_coinlist(write(self.d, MON, rows, ns('2026-11-29 22:20:00'), **kw), KEEP, **({} if 'limits' not in kw else {}))
        self.assertEqual(e.exception.code, code)

    def test_bad_lists_refused(self):
        self.refuse('BAD_STAGE', GOOD[:3] + [('YYY', 'YYYUSDT', '', 'KEEPX', '20261130')])
        self.refuse('DUPLICATE_BINANCE_SYMBOL', GOOD + [('ZZZ', 'ETHUSDT', '', 'ROSTER', '20261130')])
        self.refuse('DUPLICATE_HL_NAME', GOOD + [('ZZZ', 'ZZZUSDT', 'ETH', 'ROSTER', '20261130')])
        self.refuse('KEEP_DROPPED', [r for r in GOOD if r[0] != 'BONK'])
        self.refuse('KEEP_DROPPED', [('BONK', '1000BONKUSDT', 'kBONK', 'ROSTER', '20261026')] + GOOD[:1] + GOOD[2:])
        self.refuse('SHA_MISMATCH', sha='0' * 16)
        self.refuse('EFFECTIVE_MISMATCH', eff=ns('2026-12-01 00:00:00'))

    def test_owner_removal_and_missing_ok_and_limits(self):
        p = write(self.d, MON, [r for r in GOOD if r[0] != 'BONK'], ns('2026-11-29 22:20:00'))
        self.assertEqual(len(C.admit_coinlist(p, KEEP, removals=['BONK']).rows), 3)
        os.rename(p[:-4] + '.ok', p[:-4] + '.okx')
        with self.assertRaises(C.CoinlistRefused) as e:
            C.admit_coinlist(p, KEEP, removals=['BONK'])
        self.assertEqual(e.exception.code, 'NOT_COMMITTED')
        q = write(self.d, MON, GOOD, ns('2026-11-29 22:20:00'))
        with self.assertRaises(C.CoinlistRefused) as e:
            C.admit_coinlist(q, KEEP, limits={'binance_max': 3})      # RECORD_ONLY counts toward the load
        self.assertEqual(e.exception.code, 'OVER_LIMIT_BINANCE')

    def test_first_start_keep_only(self):
        self.assertEqual([r['coin'] for r in C.recorded_by_feed(None, KEEP)], KEEP)


if __name__ == '__main__':
    unittest.main()
