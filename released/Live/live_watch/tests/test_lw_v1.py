#!/usr/bin/env python3
"""test_lw_v1.py (Live/live_watch V1.1; review R1 tests added: TestR1*): the unit tests, one class per layer, written before the real run. Planted command outputs
(launchctl list and print, ps, lsof -Fn) and planted stores (exports, fdaoi logs, sealed hours, a STATUS log) in a work folder; real
command outputs of J20270230 in tests/fixtures/real_20270230/ for the parsers. Nothing is deleted (each run its own work folder).
USE: python3 -B tests/test_lw_v1.py [-v]     env LW_CODE = the code folder to test (default: ../code; the mutant runner sets it)
     env LW_WORK = the work folder (default: a new folder from tempfile.mkdtemp)"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = os.environ.get('LW_CODE') or os.path.join(HOME, 'code')
sys.path.insert(0, CODE)
import lw_l1_settings as L1  # noqa: E402
import lw_l2_readers as L2  # noqa: E402
import lw_l3_rules as L3  # noqa: E402
import lw_l4_report as L4  # noqa: E402

REAL = os.path.join(HOME, 'tests', 'fixtures', 'real_20270230')
WORK = os.environ.get('LW_WORK') or tempfile.mkdtemp(prefix='lw_units_')
NOW = L3.iso_s('2026-11-06T18:44:39Z')
_n = [0]


def work(name):
    _n[0] += 1
    p = os.path.join(WORK, '%03d_%s' % (_n[0], name))
    os.makedirs(p)
    return os.path.realpath(p)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    return path


def settings_text(root, extra=None):
    """a full settings file whose every root lies inside the planted machine root"""
    k = {
        'PYTHON': sys.executable, 'OUT': root + '/out', 'STATE': root + '/out/STATE.json', 'QUEUE': root + '/Q',
        'LIVE_AREA': root + '/rel/Live', 'RELEASE_ROOT': root + '/rel', 'RELEASE_RE': 'LIVE_[A-Z0-9_]+_V[0-9]+(_[0-9]+)*',
        'OWN_SETTINGS_DIRS': 'launchd:rendered',
        'ALLOW_LIVE': root + '/store/livelayer_shadow:' + root + '/store/lab_days_live:' + root + '/dev/TP/_feed_ssd/feed_v2',
        'ALLOW_SYSTEM': '/:' + root + '/sys', 'TEMP_ROOTS': root + '/tmp', 'FIRMLINK': root + '/fl',
        'NAMED_ROOTS': 'lab_days|%s/store/lab_days;research_store|%s/store;dev_tree|%s/dev/TP;work_drive|%s/wd;judge_scratch|%s/wd/judge_scratch'
                       % (root, root, root, root, root),
        'ENV_NOTE': '*|HOME;com.t.feed_hl_*|FEED_DISKS', 'WATCH_PREFIX': 'com.t.', 'DAEMON_DIR': root + '/LaunchDaemons',
        'SERVICES': 'com.t.feed_v2_*|feed|system|keep;com.t.feed_hl_*|feed|gui|keep;com.t.gate|feed|gui|periodic;'
                    'com.t.livelayer|live_layer|gui|keep;com.t.li_main|live_inputs|gui|keep',
        'FRESH': 'll_export|tsv_dir|%s/store/livelayer_shadow/export|180|600;li_flush|tsv_dir|%s/store/livelayer_shadow/export_flush|3900|7500;'
                 'fdaoi|tick_dir|%s/store/livelayer_shadow/fdaoi|180|600;sealed|sealed_dir|%s/dev/TP/_feed_ssd/feed_v2/sealed|4800|8400;'
                 'cache|mtime|%s/store/livelayer_shadow/cache.json|180|600' % (root, root, root, root, root),
        'STALE': 'll_export|%s/store/livelayer_shadow/export' % root, 'STALE_WINDOW_S': '600', 'BAND_CODES': 'BAND.:A1.S01',
        'BAND_LOG': root + '/store/livelayer_shadow/logs/shadow.out.log', 'BAND_RE': 'band_table_day=([0-9]{8})',
        'BAND_DUE_H': '3', 'BAND_STATUS_MAX_S': '300', 'CMD_TIMEOUT_S': '5', 'RUN_BUDGET_S': '60'}
    k.update(extra or {})
    return ''.join('%s=%s\n' % (a, b) for a, b in k.items() if b is not None)


def settings(root, extra=None):
    return L1.load(write(os.path.join(root, 'settings.env'), settings_text(root, extra)))


# ------------------------------------------------------------------ L1
class TestL1Settings(unittest.TestCase):
    def test_loads_every_key(self):
        s = settings(work('l1ok'))
        self.assertEqual(len(s.services), 5)
        self.assertEqual([f.kind for f in s.fresh], ['tsv_dir', 'tsv_dir', 'tick_dir', 'sealed_dir', 'mtime'])
        self.assertEqual(s.own_settings_dirs, ['launchd', 'rendered'])
        self.assertEqual((s.band_due_h, s.band_status_max_s, s.run_budget_s), (3.0, 300.0, 60.0))
        self.assertEqual((s.firmlink, s.band_codes, s.stale_window_s), (os.path.dirname(s.path) + '/fl', ['BAND.', 'A1.S01'], 600.0))

    def test_mac_settings_file_loads(self):
        s = L1.load(os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env'))
        self.assertTrue(any(x.tool == 'live_layer' for x in s.services))

    def refused(self, extra=None, text=None):
        r = work('l1bad')
        p = write(os.path.join(r, 's.env'), text if text is not None else settings_text(r, extra))
        with self.assertRaises(L1.SettingsError):
            L1.load(p)

    def test_unknown_key(self):
        self.refused(text=settings_text('/x') + 'NO_SUCH=1\n')

    def test_key_twice(self):
        self.refused(text=settings_text('/x') + 'OUT=/y\n')

    def test_not_key_value(self):
        self.refused(text=settings_text('/x') + 'just words\n')

    def test_missing_required(self):
        self.refused({'FRESH': None})

    def test_bad_service(self):
        self.refused({'SERVICES': 'com.x|tool|gui'})
        self.refused({'SERVICES': 'com.x|tool|nowhere|keep'})

    def test_bad_fresh(self):
        self.refused({'FRESH': 'a|tsv_dir|/x|600|180'})
        self.refused({'FRESH': 'a|bogus|/x|1|2'})

    def test_relative_root(self):
        self.refused({'ALLOW_LIVE': 'relative/store'})
        self.refused({'OWN_SETTINGS_DIRS': '/abs'})

    def test_band_re_needs_one_group(self):
        self.refused({'BAND_RE': 'band_table_day'})
        self.refused({'BAND_RE': '(a)(b)'})

    def test_band_due_hour_range(self):
        self.refused({'BAND_DUE_H': '25'})
        self.refused({'BAND_AMBER_H': '3'})                     # V1.0 keys are gone: refused, not ignored
        self.refused({'FIRMLINK': '/a:/b'})
        self.refused({'ENV_NOTE': 'HOME'})
        self.refused({'STALE': 'x|relative'})

    def test_pattern_match(self):
        sv = L1.Service('com.volat.feed_hl_*', 'feed', 'gui', 'keep')
        self.assertTrue(sv.matches('com.volat.feed_hl_v17'))
        self.assertFalse(sv.matches('com.volat.feed_health_v17_1'))
        self.assertFalse(L1.Service('com.volat.fdaoi', 'fdaoi', 'gui', 'keep').matches('com.volat.fdaoi2'))


# ------------------------------------------------------------------ L2
class TestL2Readers(unittest.TestCase):
    def test_parse_list_real(self):
        rows = L2.parse_list(open(os.path.join(REAL, 'launchctl_list.txt')).read())
        d = dict((lab, (pid, st)) for pid, st, lab in rows)
        self.assertEqual(d['com.volat.livelayer_shadow'], (27417, '0'))
        self.assertEqual(d['com.volat.feed_gatekeeper'], (None, '0'))
        self.assertEqual(d['com.user.volat.dispatcher'][1], '-15')
        self.assertNotIn('Label', d)

    def test_parse_print_real(self):
        p = L2.parse_print(open(os.path.join(REAL, 'print_com.volat.livelayer_shadow.txt')).read())
        self.assertEqual((p['pid'], p['runs'], p['last exit code'], p['state']), ('27417', '1', '(never exited)', 'running'))
        self.assertIn('${HOME_DIR}/volat_release/Live/live_layer/launchd/settings_shadow_LIVE_LIVE_LAYER_V1_3_6.json', p['arguments'])
        self.assertIn(('LIVELAYER_LAB_DAYS', '${HOME_DIR}/volat_store/lab_days'), p['environment'])
        self.assertNotIn(('PATH', '/usr/bin:/bin:/usr/sbin:/sbin'), p['environment'])      # 'default environment' is not the plist's
        self.assertEqual(p['working directory'], '${HOME_DIR}/volat_release/Live/live_layer/LIVE_LIVE_LAYER_V1_3_6/code')

    def test_parse_print_nested_state_ignored_and_not_loaded(self):
        g = L2.parse_print(open(os.path.join(REAL, 'print_com.volat.feed_gatekeeper.txt')).read())
        self.assertEqual(g['state'], 'not running')
        self.assertNotIn('pid', g)
        self.assertEqual(L2.parse_print(open(os.path.join(REAL, 'print_sys_com.volat.feed_v2_v17d.txt')).read()), {})
        f = L2.parse_print(open(os.path.join(REAL, 'print_sys_com.volat.feed_v2_v17_2d18.txt')).read())
        self.assertEqual((f['pid'], f['runs'], f['last exit code']), ('77879', '2', '0'))

    def test_parse_lsof_real_and_sockets(self):
        got = L2.parse_lsof(open(os.path.join(REAL, 'lsof_91922.txt')).read())
        self.assertIn(('cwd', '${HOME_DIR}/volat_release/Live/feed/LIVE_FEED_V1_8_2/code'), got)
        self.assertIn(('0', '/dev/null'), got)
        self.assertTrue(all(n.startswith('/') for _, n in got))
        planted = 'p1\nfcwd\nn/a/b\nf3\nn192.168.2.139:1->1.2.3.4:443\nf4\nn->0x123\nf5\nn/c d/e\n'
        self.assertEqual(L2.parse_lsof(planted), [('cwd', '/a/b'), ('5', '/c d/e')])

    def test_cmdline_paths(self):
        self.assertEqual(L2.cmdline_paths('python -B /a/x.py --settings=/b/s.json PYTHONPATH=/c:/d "/e" x /s/day=1/f.npy'),
                         ['/a/x.py', '/b/s.json', '/c', '/d', '/e', '/s/day=1/f.npy'])
        self.assertEqual(L2.cmdline_paths(['/a', '/a', '-W', 'ignore']), ['/a'])
        self.assertEqual(L2.cmdline_paths('a / b'), [])

    def test_settings_paths_json_env_unreadable(self):
        r = work('l2set')
        j = write(r + '/s.json', json.dumps({'roster': '/dev/x.csv', 'n': 3, 'env': {'P': '/a:/b'}, 'l': ['/c', 'word']}))
        self.assertEqual(sorted(L2.settings_paths(j)), [('env.P', '/a'), ('env.P', '/b'), ('l[0]', '/c'), ('roster', '/dev/x.csv')])
        e = write(r + '/s.env', '# c\nA=/x:/y\nB=text\n')
        self.assertEqual(L2.settings_paths(e), [('A', '/x'), ('A', '/y')])
        bad = write(r + '/bad.json', '{not json')
        self.assertEqual(L2.settings_paths(bad)[0][0], '(unreadable)')
        self.assertEqual(L2.settings_files([j, e, r + '/missing.json', r + '/x.py']), [j, e])

    def test_tail_lines_drops_partial(self):
        p = write(work('l2tail') + '/f.tsv', 'a\nb\nc-partial')
        self.assertEqual(L2.tail_lines(p), ['a', 'b'])
        self.assertEqual(L2.tail_lines(p, 12), ['b'])
        self.assertEqual(L2.tail_lines(p, 4), [])

    def test_newest_known_at(self):
        r = work('l2exp')
        hd = 'code\tcoin\tas_of_us\tknown_at_us\tvalue\tstale\tside\tsetting\n#contract_version\t1\n'
        write(r + '/day=20261106/export_17.tsv', hd + 'A\tB\t1\t1793990000000000\t0\t0\t\t\n')
        write(r + '/day=20261106/export_18.tsv', hd + 'A\tB\t1\t1793990685000000\t0\t0\t\t\nA\tB\t1\t1793990600000000\t0\t0\t\t\nA\tB\t1\t17939')
        got = L2.newest_known_at(r, ['20261106', '20261105'])
        self.assertEqual(got['newest_us'], 1793990685000000)
        self.assertTrue(got['file'].endswith('export_18.tsv'))
        write(r + '/day=20261107/export_00.tsv', hd)
        h = L2.newest_known_at(r, ['20261107', '20261106'])
        self.assertIsNone(h['newest_us'])
        self.assertIn('header only', h['note'])
        self.assertIsNone(L2.newest_known_at(r, ['20261201'])['file'])
        write(r + '/day=20261108/export_05.tsv', 'D2.S01\tBTC\t1\t1793990000000000\t7.5\t0\t\t\nX1\tA\t1\t1793990060000000\t1\t0\t\t\n')
        nh = L2.newest_known_at(r, ['20261108'])                # live_inputs' hourly files: the contract's columns, no header
        self.assertEqual(nh['newest_us'], 1793990060000000)
        self.assertIn('no header', nh['note'])

    def test_newest_tick(self):
        r = work('l2tick')
        write(r + '/day=20261106/fdaoi_log_18.tsv', '2026-11-06T18:00:00Z\tTICK\t218 ms\n2026-11-06T18:00:00Z\tCHECKPOINT\tok\n'
              '2026-11-06T18:42:01Z\tTICK\t1 ms\n2026-11-06T18:43:00Z\tSKIPCOUNTS\t{}\n')
        self.assertEqual(L2.newest_tick(r, ['20261106'])['tick'], '2026-11-06T18:42:01Z')

    def test_newest_sealed(self):
        r = work('l2seal')
        for h in ('2026110616', '2026110617'):
            write(r + '/day=20261106/SEALED_%s.ok' % h, '')
        write(r + '/day=20261106/MANIFEST.tsv', '')
        self.assertEqual(L2.newest_sealed(r, ['20261107', '20261106'])['hour'], '2026110617')
        self.assertIsNone(L2.newest_sealed(r, ['20261201'])['hour'])

    def test_last_status(self):
        p = write(work('l2st') + '/shadow.out.log', 'x\nSTATUS 18:44:30Z rows 1\nSEAL a\nSTATUS 18:45:30Z rows 2\nother\n')
        self.assertEqual(L2.last_status(p), 'STATUS 18:45:30Z rows 2')
        self.assertIsNone(L2.last_status(p + '.missing'))

    def test_dirsource_command_from_ps_all(self):
        r = work('l2ps')
        write(r + '/ps_all.txt', '  PID  PPID USER  STARTED COMMAND\n27417     1 user            Mon  2 Nov 16:24:07 2026     '
              '/x/Python -B /rel/Live/live_layer/R1/code/a.py --settings /rel/s.json\n')
        self.assertEqual(L2.DirSource(r).command(27417), '/x/Python -B /rel/Live/live_layer/R1/code/a.py --settings /rel/s.json')
        self.assertEqual(L2.DirSource(r).command(1), '')


# ------------------------------------------------------------------ L3
class TestL3Classify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = '/m'
        cls.s = settings(work('l3cls'))
        cls.root = os.path.dirname(cls.s.path)

    def c(self, path, tool='live_inputs', release='LIVE_LIVE_INPUTS_V0_12_7'):
        return L3.classify_path(self.root + path if path != '/' else path, tool, release, self.s)[:2]

    def test_allowed(self):
        self.assertEqual(self.c('/rel/Live/live_inputs/LIVE_LIVE_INPUTS_V0_12_7/code/x.py'), ('GREEN', 'OWN_RELEASE'))
        self.assertEqual(self.c('/rel/Live/live_inputs/launchd/s.json'), ('GREEN', 'OWN_SETTINGS'))
        self.assertEqual(self.c('/store/livelayer_shadow/export/day=1/e.tsv'), ('GREEN', 'LIVE_STORE'))
        self.assertEqual(self.c('/store/lab_days_live/d'), ('GREEN', 'LIVE_STORE'))
        self.assertEqual(self.c('/dev/TP/_feed_ssd/feed_v2/live/x.arrow'), ('GREEN', 'LIVE_STORE'))
        self.assertEqual(self.c('/tmp/x'), ('NOTE', 'TEMP'))
        self.assertEqual(self.c('/sys/lib/x.so'), ('GREEN', 'SYSTEM'))
        self.assertEqual(self.c('/'), ('GREEN', 'SYSTEM'))

    def test_outside_red(self):
        self.assertEqual(self.c('/store/lab_days'), ('RED', 'LAB_DAYS'))
        self.assertEqual(self.c('/store/lab_days/day=1/x.npy'), ('RED', 'LAB_DAYS'))
        self.assertEqual(self.c('/store/pct24_y52/x'), ('RED', 'RESEARCH_STORE'))
        self.assertEqual(self.c('/dev/TP/knowledge/roster/R.csv'), ('RED', 'DEV_TREE'))
        self.assertEqual(self.c('/dev/TP/_feed_ssd_old/x'), ('RED', 'DEV_TREE'))            # whole folder names only
        self.assertEqual(self.c('/dev/TP/_feed_ssd/r4bench_2712/x'), ('RED', 'DEV_TREE'))  # only the named live subfolders
        self.assertEqual(self.c('/dev/TP/_feed_ssd/feed_v2x/y'), ('RED', 'DEV_TREE'))
        self.assertEqual(self.c('/store/lab_days_livex/x'), ('RED', 'RESEARCH_STORE'))
        self.assertEqual(self.c('/wd/judge_scratch/work_ARCH/x'), ('RED', 'JUDGE_SCRATCH'))  # the longest named root
        self.assertEqual(self.c('/wd/feed_union_y26'), ('RED', 'WORK_DRIVE'))
        self.assertEqual(self.c('/elsewhere/x'), ('RED', 'OUTSIDE'))

    def test_releases_red(self):
        self.assertEqual(self.c('/rel/Live/live_inputs/current/code'), ('RED', 'OWN_CURRENT'))
        self.assertEqual(self.c('/rel/Live/live_inputs/LIVE_LIVE_INPUTS_V0_12_6/code'), ('RED', 'OWN_OTHER_RELEASE'))
        self.assertEqual(self.c('/rel/Live/live_layer/current/code'), ('RED', 'OTHER_CURRENT'))
        self.assertEqual(self.c('/rel/Live/live_layer/LIVE_LIVE_LAYER_V1_3_6/code'), ('RED', 'OTHER_RELEASE'))
        self.assertEqual(self.c('/rel/Metric_Production/layer0/current/tree'), ('RED', 'OTHER_CURRENT'))
        self.assertEqual(self.c('/rel/Daily_Build/feed_day/current/tree'), ('RED', 'DAILY_BUILD'))
        self.assertEqual(self.c('/rel/Live/live_layer/launchd/s.json'), ('RED', 'OTHER_RELEASE'))   # another tool's settings
        self.assertEqual(self.c('/rel/Live/live_inputs/LIVE_LIVE_INPUTS_V0_12_7/x', release=None), ('RED', 'OWN_OTHER_RELEASE'))

    def test_tool_release(self):
        la, rr, yes = self.root + '/rel/Live', self.s.release_re, (lambda n: True)
        self.assertEqual(L3.tool_release(['/py', la + '/fdaoi/LIVE_FDAOI_V0_5_2/code/r.py'], 'fdaoi', la, rr, yes), 'LIVE_FDAOI_V0_5_2')
        self.assertIsNone(L3.tool_release([la + '/fdaoi/current/code/r.py'], 'fdaoi', la, rr, yes))
        self.assertIsNone(L3.tool_release([la + '/fdaoi/LIVE_FDAOI_V0_5_2'], 'fdaoi', la, rr, yes))
        self.assertIsNone(L3.tool_release([la + '/news_feed/R/code/x.py'], 'fdaoi', la, rr, yes))
        self.assertIsNone(L3.tool_release([la + '/live_layer/work_tmp/run.py'], 'live_layer', la, rr, yes))     # R1 A1
        self.assertIsNone(L3.tool_release([la + '/live_layer/launchd/s.json'], 'live_layer', la, rr, yes))
        self.assertIsNone(L3.tool_release([la + '/fdaoi/LIVE_FDAOI_V0_5_2/code/r.py'], 'fdaoi', la, rr, lambda n: False))

    def test_independence_planted_outside(self):
        rel = self.root + '/rel/Live/live_layer/R1/code/a.py'
        facts = [(src, p, [('written', p)]) for src, p in (
            ('cmdline', rel), ('lsof txt', self.root + '/sys/py'), ('lsof 3', self.root + '/store/livelayer_shadow/x'),
            ('settings s.json roster_csv', self.root + '/dev/TP/knowledge/roster/R.csv'), ('lsof 4', rel))]
        out = L3.independence('com.t.livelayer', 'live_layer', 'R1', facts, self.s)
        red = [f for f in out if f['cls'] != 'SUMMARY']
        self.assertEqual([(f['level'], f['cls'], f['path'], f['source']) for f in red],
                         [('RED', 'DEV_TREE', self.root + '/dev/TP/knowledge/roster/R.csv', 'settings s.json roster_csv')])
        self.assertEqual(out[-1]['level'], 'RED')
        self.assertIn('4 paths seen now, 1 outside', out[-1]['detail'])
        ok = L3.independence('com.t.livelayer', 'live_layer', 'R1', facts[:3], self.s)
        self.assertEqual([f['level'] for f in ok], ['GREEN'])
        nr = L3.independence('com.t.x', 'live_layer', None, [], self.s)
        self.assertEqual(nr[0]['cls'], 'NO_RELEASE')
        self.assertEqual(nr[-1]['level'], 'RED')


class TestL3Rules(unittest.TestCase):
    def test_freshness_bars(self):
        f = lambda age: L3.freshness('x', NOW - age, NOW, 180, 600, 'w')['level']
        self.assertEqual([f(0), f(180), f(181), f(600), f(601)], ['GREEN', 'GREEN', 'AMBER', 'AMBER', 'RED'])
        self.assertEqual(L3.freshness('x', None, NOW, 180, 600, 'w')['cls'], 'NO_OUTPUT')

    def test_fdaoi_tick_gap_three_minutes(self):
        """TICK only on second :00: a tick 2 min 59 s old is still GREEN with the Mac bars (180 s)"""
        t = L3.iso_s('2026-11-06T18:41:40Z')
        self.assertEqual(L3.freshness('fdaoi', t, NOW, 180, 600, 'tick')['level'], 'GREEN')
        self.assertEqual(L3.freshness('fdaoi', t - 2, NOW, 180, 600, 'tick')['level'], 'AMBER')

    def test_time_helpers(self):
        self.assertEqual(L3.day_of(NOW), '20261106')
        self.assertEqual(L3.days_back(L3.iso_s('2026-11-07T00:05:00Z')), ['20261107', '20261106'])
        self.assertEqual(L3.sealed_end_s('2026110617'), L3.iso_s('2026-11-06T18:00:00Z'))
        self.assertEqual(L3.status_s('STATUS 18:44:30Z rows', NOW), L3.iso_s('2026-11-06T18:44:30Z'))
        self.assertEqual(L3.status_s('STATUS 23:59:30Z rows', L3.iso_s('2026-11-07T00:00:10Z')), L3.iso_s('2026-11-06T23:59:30Z'))
        self.assertIsNone(L3.status_s('SEAL x', NOW))

    def band(self, table, at, status_at='00:00:00'):
        line = None if table is None else ('STATUS %sZ rows 1' % status_at if table == '' else
                                           'STATUS %sZ band_table_day=%s rows' % (status_at, table))
        out = L3.band_rule(line, r'band_table_day=([0-9]{8})', L3.iso_s(at), 3, 10 ** 6)
        return out[-1]

    def test_band_rule_0300z(self):
        """band_table_day = the data day the table was built from; T-2 allowed only before 03:00Z, RED from 03:00Z (LIVE4, R1)"""
        self.assertEqual(self.band('20261105', '2026-11-07T02:59:59Z')['level'], 'GREEN')   # before 03:00Z the older table is fine
        self.assertEqual(self.band('20261105', '2026-11-07T03:00:00Z')['level'], 'RED')     # from 03:00Z: older than yesterday
        self.assertEqual(self.band('20261105', '2026-11-07T05:59:59Z')['level'], 'RED')
        self.assertEqual(self.band('20261106', '2026-11-07T00:30:00Z')['level'], 'GREEN')   # yesterday's table
        self.assertEqual(self.band('20261106', '2026-11-07T23:00:00Z')['level'], 'GREEN')
        self.assertEqual(self.band('20261107', '2026-11-07T01:00:00Z')['cls'], 'FUTURE')    # built from a day not ended
        self.assertEqual(self.band('20261104', '2026-11-07T01:00:00Z')['level'], 'RED')     # already late yesterday
        self.assertEqual(self.band('20261104', '2026-11-07T04:00:00Z')['level'], 'RED')
        self.assertEqual(self.band('20261108', '2026-11-07T04:00:00Z')['cls'], 'FUTURE')

    def test_band_rule_not_measured_no_status_and_old_status(self):
        nm = self.band('', '2026-11-07T04:00:00Z')
        self.assertEqual((nm['level'], nm['cls']), ('NOTE', 'NOT_MEASURED'))
        self.assertIn('NOT YET MEASURED', nm['detail'])
        self.assertEqual(self.band(None, '2026-11-07T04:00:00Z')['level'], 'AMBER')
        old = L3.band_rule('STATUS 03:50:00Z band_table_day=20261106 rows', r'band_table_day=([0-9]{8})',
                           L3.iso_s('2026-11-07T04:00:00Z'), 3, 300)                          # R1 A4c: a 600 s old STATUS line
        self.assertEqual([(f['level'], f['cls']) for f in old], [('AMBER', 'STATUS_OLD'), ('GREEN', 'TABLE_DAY')])
        new = L3.band_rule('STATUS 03:58:00Z band_table_day=20261106 rows', r'band_table_day=([0-9]{8})',
                           L3.iso_s('2026-11-07T04:00:00Z'), 3, 300)
        self.assertEqual([f['cls'] for f in new], ['TABLE_DAY'])

    def test_restart(self):
        r = L3.restart
        cur = {'pid': 5, 'runs': 2, 'last_exit': '0'}
        self.assertEqual(r('l', 'keep', cur, None)['cls'], 'FIRST')
        self.assertEqual(r('l', 'keep', cur, None)['level'], 'GREEN')
        self.assertEqual(r('l', 'keep', {'pid': 5, 'runs': 29, 'last_exit': '1'}, None)['level'], 'AMBER')
        self.assertEqual(r('l', 'keep', cur, dict(cur))['level'], 'GREEN')
        self.assertEqual(r('l', 'keep', {'pid': 5, 'runs': 29, 'last_exit': '1'}, {'pid': 5, 'runs': 29, 'last_exit': '1'})['level'], 'GREEN')
        moved = r('l', 'keep', {'pid': 6, 'runs': 3, 'last_exit': '1'}, cur)
        self.assertEqual((moved['level'], moved['cls']), ('AMBER', 'RESTARTED'))
        self.assertIn('pid 5 -> 6', moved['detail'])
        self.assertIn('runs 2 -> 3', moved['detail'])
        self.assertEqual(r('l', 'keep', {'pid': 5, 'runs': 3, 'last_exit': '0'}, cur)['cls'], 'RESTARTED')
        self.assertEqual(r('l', 'keep', {'pid': None, 'runs': 3, 'last_exit': '1'}, cur)['level'], 'RED')
        self.assertEqual(r('l', 'periodic', {'pid': None, 'runs': 9, 'last_exit': '0'}, None)['level'], 'GREEN')
        self.assertEqual(r('l', 'periodic', {'pid': None, 'runs': 9, 'last_exit': '78'}, None)['level'], 'AMBER')

    def test_loaded_and_exit_code(self):
        self.assertEqual(L3.loaded('com.x*', 'x', [])['level'], 'RED')
        self.assertIsNone(L3.loaded('com.x*', 'x', ['com.x1']))
        f = lambda lv: L3.finding(lv, 'c', 's', 'd')
        self.assertEqual(L3.exit_code([]), 0)
        self.assertEqual(L3.exit_code([f('GREEN'), f('NOTE')]), 0)
        self.assertEqual(L3.exit_code([f('GREEN'), f('AMBER')]), 1)
        self.assertEqual(L3.exit_code([f('AMBER'), f('RED'), f('GREEN')]), 2)


# ------------------------------------------------------------------ L4
class TestL4Report(unittest.TestCase):
    def test_report_order_and_files(self):
        fs = [L3.finding('GREEN', 'restart', 'a', 'ok'), L3.finding('RED', 'independence', 'b', 'bad', 'LAB_DAYS', '/x', 'cmdline'),
              L3.finding('AMBER', 'freshness', 'c', 'old'), L3.finding('NOTE', 'band_table', 'd', 'NOT YET MEASURED')]
        t = L4.report_text(fs, NOW, 'h')
        lines = t.splitlines()
        self.assertTrue(lines[0].startswith('LIVE_WATCH 2026-11-06T18:44:39Z RED (exit 2): RED 1, AMBER 1, NOTE 1, GREEN 1'))
        self.assertEqual([l.split()[0] for l in lines[1:]], ['RED', 'AMBER', 'NOTE', 'GREEN'])
        self.assertIn('/x (cmdline)', lines[1])
        r = work('l4')
        rep, latest, kept = L4.write_run(r, fs, NOW, 'h', '=== launchctl_list.txt ===\nx\n', L3.nongreen_key(fs), None)
        self.assertEqual(len(open(os.path.join(latest, 'FINDINGS.tsv')).read().splitlines()), 5)
        self.assertTrue(os.path.isfile(os.path.join(latest, 'RAW.txt')))
        self.assertTrue(kept and os.path.isfile(os.path.join(kept, 'REPORT.txt')))         # first run: kept
        rep2, latest2, kept2 = L4.write_run(r, fs, NOW + 3600, 'h', 'x', L3.nongreen_key(fs), L4.sha16(L3.nongreen_key(fs)))
        self.assertIsNone(kept2)                                                            # same non-GREEN set: not kept again
        fs2 = fs + [L3.finding('AMBER', 'stale', 'e', 'new')]
        rep3, latest3, kept3 = L4.write_run(r, fs2, NOW + 7200, 'h', 'x', L3.nongreen_key(fs2), L4.sha16(L3.nongreen_key(fs)))
        self.assertTrue(kept3)
        hist = open(os.path.join(r, 'HISTORY_202611.tsv')).read().splitlines()
        self.assertEqual(len(hist), 3)
        self.assertTrue(hist[0].startswith('2026-11-06T18:44:39Z\tRED'))
        self.assertEqual(L2.read_bundle(os.path.join(latest, 'RAW.txt')), {})               # replaced by the third run's 'x'
        st = os.path.join(r, 'state', 'S.json')
        self.assertIsNone(L4.read_state(st))
        L4.write_state(st, {'l': {'pid': 1, 'runs': 2, 'last_exit': '0'}}, NOW, 'k')
        self.assertEqual(L4.read_state(st), {'services': {'l': {'pid': 1, 'runs': 2, 'last_exit': '0'}}, 'key': L4.sha16('k')})
        write(st, '{broken')
        self.assertIsNone(L4.read_state(st))

    def test_raw_bundle_round_trip(self):
        raw = {'launchctl_list.txt': 'a\tb\n', 'lsof_1.txt': 'p1\nfcwd\nn/x\n', 'empty.txt': ''}
        p = write(work('l4b') + '/RAW.txt', L2.bundle_text(raw))
        self.assertEqual(L2.read_bundle(p), raw)
        self.assertEqual(L2.DirSource(p).lsof(1), 'p1\nfcwd\nn/x\n')


# ------------------------------------------------------------------ L5: whole runs on a planted machine
PRINT = '''gui/501/%s = {
\tactive count = 1
\tstate = %s
\targuments = {
%s\t}
\tenvironment = {
%s\t}
\truns = %s
%s\tlast exit code = %s
\tjetsam coalition = {
\t\tstate = active
\t}
}
'''


def release(folder):
    """a planted installed release: the folder and its RELEASE_*.json"""
    write(folder + '/RELEASE_%s.json' % os.path.basename(folder), '{}')
    return folder


def plant_machine(root, li_pid=300, src_name='src'):
    """a whole planted Mac (review R1 cases included): 5 services and one unwatched label; outside paths hidden by '..', a link, the
    firmlink prefix, a relative value, a wrapper plist through current, a periodic service's plist, the process environment"""
    rel = root + '/rel/Live'
    src = root + '/' + src_name
    ll = release(rel + '/live_layer/LIVE_LL_V1_0')
    li = release(rel + '/live_inputs/LIVE_LI_V0_12_7')
    li13 = release(rel + '/live_inputs/LIVE_LI_V0_13')
    fd = release(rel + '/feed/LIVE_FEED_V1_8_2')
    fd5 = release(rel + '/feed/LIVE_FEED_V1_5_2')
    if not os.path.lexists(rel + '/live_inputs/current'):
        os.symlink('LIVE_LI_V0_13', rel + '/live_inputs/current')
    write(li13 + '/live_inputs.sh', '#!/bin/bash\n')
    write(li13 + '/settings/SETTINGS_service.env', 'ROSTER_ROOT=%s/dev/TP/repo\nCOIN_STORE=%s/wd/research/coinmin\nOUT=%s/store/livelayer_shadow/export_inputs\n'
          % (root, root, root))
    os.makedirs(root + '/store/lab_days/day=1', exist_ok=True)
    os.makedirs(root + '/store/livelayer_shadow', exist_ok=True)
    if not os.path.lexists(root + '/store/livelayer_shadow/link_days'):
        os.symlink(root + '/store/lab_days/day=1', root + '/store/livelayer_shadow/link_days')
    ll_set = write(rel + '/live_layer/launchd/settings.json', json.dumps({
        'feed_root': root + '/dev/TP/_feed_ssd/feed_v2', 'out_root': root + '/store/lab_days_live',
        'roster_csv': root + '/dev/TP/knowledge/roster/R.csv', 'rel_roster': '../../../../dev/TP/knowledge/roster/R2.csv',
        'days': root + '/store/livelayer_shadow/link_days', 'dotdot': root + '/store/lab_days_live/../lab_days/day=2/x.parquet',
        'url': 'https://api.example.com/v1/x', 'newfile': root + '/store/livelayer_shadow/link_days/new.tsv',
        'linkup': root + '/store/livelayer_shadow/link_days/../up.tsv', 'db': 'sqlite:///' + root + '/store/lab_days/w.db',
        'roots': root + '/store/lab_days/r3,https://api.example.com/v1'}))
    ll_py, li_py, hl_py, fa_py = ll + '/code/shadow.py', li + '/code/run.py', fd + '/code/hl.py', fd + '/code/fa.py'

    def pr(label, args, runs, pid, ex, env='', wd=''):
        a = ''.join('\t\t%s\n' % x for x in args)
        text = PRINT % (label, 'running' if pid else 'not running', a, env, runs, ('\tpid = %d\n' % pid) if pid else '', ex)
        if wd:
            text = text.replace('\truns =', '\tworking directory = %s\n\truns =' % wd, 1)
        write(src + '/print_%s.txt' % label, text)
    write(src + '/launchctl_list.txt', 'PID\tStatus\tLabel\n100\t0\tcom.t.livelayer\n%d\t0\tcom.t.li_main\n-\t0\tcom.t.gate\n'
          '200\t0\tcom.t.feed_hl_v1\n-\t0\tcom.other.thing\n-\t0\tcom.t.extra_thing\n' % li_pid)
    pr('com.t.livelayer', [root + '/sys/py', ll_py, '--settings', ll_set], 1, 100, '(never exited)',
       '\t\tLL_LAB => %s/store/lab_days_live\n\t\tHOME => %s/home_dir\n' % (root, root))
    pr('com.t.li_main', [root + '/sys/bash', rel + '/live_inputs/current/live_inputs.sh', 'run', rel + '/live_inputs/current/settings/SETTINGS_service.env'],
       5, li_pid, '0', '\t\tPYTHONPATH => %s/dev/TP/team/X/code\n' % root, wd=root + '/dev/TP')
    pr('com.t.gate', [root + '/sys/py', fd5 + '/code/gk.py', '--out', root + '/wd/research/feed_avail'], 8396, None, '0',
       '\t\tTMPDIR => %s/wd/judge_scratch/work_FEED/tmp\n' % root)
    pr('com.t.feed_hl_v1', [root + '/sys/py', hl_py], 1, 200, '(never exited)', '\t\tFEED_DISKS => %s/wd:%s/arch\n' % (root, root))
    write(src + '/daemons.txt', 'com.t.feed_v2_old\ncom.t.feed_v2_new\n')
    write(src + '/print_sys_com.t.feed_v2_old.txt', 'Bad request.\nCould not find service "com.t.feed_v2_old" in domain for system\n')
    pr('com.t.feed_v2_new', [root + '/sys/py', fa_py], 2, 400, '0')
    os.rename(src + '/print_com.t.feed_v2_new.txt', src + '/print_sys_com.t.feed_v2_new.txt')
    write(src + '/cmd_100.txt', '%s/sys/Python -B %s --settings %s code/../../../../../../store/lab_days/y -Icode/../../../../../../store/lab_days/inc'
          % (root, ll_py, ll_set))
    write(src + '/cmd_%d.txt' % li_pid, '%s/sys/Python -B %s %s/live_layer/current/code' % (root, li_py, rel))
    write(src + '/cmd_200.txt', '%s/sys/Python -B %s' % (root, hl_py))
    write(src + '/cmd_400.txt', '%s/sys/Python -B %s' % (root, fa_py))
    write(src + '/env_%d.txt' % li_pid, 'TMPDIR=%s/tmp/T\nPATH=%s/sys/bin:%s/dev/TP/bin\nHOME=%s/home_dir\n' % (root, root, root, root))
    write(src + '/lsof_100.txt', 'p100\nfcwd\nn%s/code\nftxt\nn%s/sys/lib.so\nf3\nn%s/store/livelayer_shadow/logs/shadow.out.log\nf4\nn10.0.0.1:1->2.2.2.2:443\n'
          'f5\nn%s/fl%s/store/lab_days/z.npy\n' % (ll, root, root, root, root))
    write(src + '/lsof_%d.txt' % li_pid, 'p%d\nfcwd\nn%s/dev/TP\nf5\nn%s/store/lab_days/day=20261105/x.npy\nf6\nn%s/store/livelayer_shadow/export_inputs/day=20261106/export_18.tsv\n'
          % (li_pid, root, root, root))
    write(src + '/lsof_200.txt', 'p200\nfcwd\nn/\nf3\nn%s/dev/TP/_feed_ssd/feed_v2/live/hour=18/hl_trade.r1.arrow\n' % root)
    write(src + '/lsof_400.txt', 'p400\nfcwd\nn/\nf3\nn%s/dev/TP/_feed_ssd/feed_v2/live/hour=18/trade.r1.arrow\n' % root)
    st = root + '/store/livelayer_shadow'
    hd = 'code\tcoin\tas_of_us\tknown_at_us\tvalue\tstale\tside\tsetting\n#contract_version\t1\n'
    rows = [('OLD.X', 700, 1, '0', ''), ('B1.S06', 300, 1, '0', ''), ('B1.S06', 290, 0, '0', ''), ('B2.S01', 250, 1, 'NaN', 'THIN_FEED'),
            ('BAND.P', 200, 1, '0', ''), ('A', 100, 0, '0', '')]
    write(st + '/export/day=20261106/export_18.tsv', hd + ''.join('%s\tB\t1\t%d\t%s\t%d\t\t%s\n' % (c, int((NOW - a) * 1e6), v, s, w)
                                                                   for c, a, s, v, w in rows))
    write(st + '/export_flush/day=20261106/export_18.tsv', hd)                                               # header only
    os.utime(st + '/export_flush/day=20261106/export_18.tsv', (NOW - 2700, NOW - 2700))                     # 45 min: GREEN
    write(st + '/fdaoi/day=20261106/fdaoi_log_18.tsv', '2026-11-06T18:42:00Z\tTICK\t1 ms\n')                    # 159 s: GREEN
    write(root + '/dev/TP/_feed_ssd/feed_v2/sealed/day=20261106/SEALED_2026110617.ok', '')                  # 44 min: GREEN
    c = write(st + '/cache.json', '{}')
    os.utime(c, (NOW - 300, NOW - 300))                                                                     # 300 s: AMBER
    write(st + '/logs/shadow.out.log', 'STATUS 18:44:30Z rows trade 1; seals {}\n')
    return src


def run_main(argv):
    p = subprocess.run([sys.executable, '-B', os.path.join(CODE, 'lw_l5_main.py')] + argv, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def replay(root, src, now='2026-11-06T18:44:39Z', extra=None):
    s = write(root + '/settings.env', settings_text(root, extra))
    return run_main(['--settings', s, '--from-dir', src, '--now', now, '--out', root + '/out', '--state', root + '/out/STATE.json'])


class TestL5Runs(unittest.TestCase):
    def test_whole_run_on_planted_machine_and_restart(self):
        root = work('l5')
        src = plant_machine(root)
        rc, out = replay(root, src)
        self.assertEqual(rc, 2, out)
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith('LIVE_WATCH 2026-11-06T18:44:39Z RED (exit 2)'), out)

        def has(*bits):
            return any(all(b in l for b in bits) for l in lines)
        R = root
        # R1 M1: '..', a link, the firmlink prefix, a relative value, a relative command-line piece
        self.assertTrue(has('RED', 'com.t.livelayer', 'dev_tree', R + '/dev/TP/knowledge/roster/R.csv', 'settings settings.json roster_csv'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', 'lab_days (', R + '/store/lab_days/day=2/x.parquet', 'settings settings.json dotdot'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', R + '/store/lab_days/day=1', 'real path of', 'settings settings.json days'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', 'dev_tree', R + '/dev/TP/knowledge/roster/R2.csv', 'settings settings.json rel_roster'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', 'lab_days', R + '/store/lab_days/z.npy', 'lsof 5'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', 'lab_days', R + '/store/lab_days/y', 'cmdline'), out)
        self.assertFalse(has('api.example.com'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', R + '/store/lab_days/day=1/new.tsv', 'real path of', 'settings settings.json newfile'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', R + '/store/lab_days/up.tsv', 'real path of', 'settings settings.json linkup'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', R + '/store/lab_days/w.db', 'settings settings.json db'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', R + '/store/lab_days/r3', 'settings settings.json roots'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', R + '/store/lab_days/inc', 'cmdline'), out)
        # R1 M2: the wrapper plist through current, and the settings file it names
        self.assertTrue(has('RED', 'com.t.li_main', 'current pointer', R + '/rel/Live/live_inputs/current/live_inputs.sh', 'launchd arguments'), out)
        self.assertTrue(has('RED', 'com.t.li_main', 'dev_tree', R + '/dev/TP/repo', 'settings SETTINGS_service.env ROSTER_ROOT'), out)
        self.assertTrue(has('RED', 'com.t.li_main', 'work_drive', R + '/wd/research/coinmin', 'settings SETTINGS_service.env COIN_STORE'), out)
        self.assertTrue(has('RED', 'com.t.li_main', R + '/rel/Live/live_layer/current/code', 'cmdline'), out)
        self.assertTrue(has('RED', 'com.t.li_main', 'lab_days', R + '/store/lab_days/day=20261105/x.npy', 'lsof 5'), out)
        self.assertTrue(has('RED', 'com.t.li_main', 'dev_tree', R + '/dev/TP (launchd working directory)'), out)
        self.assertTrue(has('RED', 'com.t.li_main', 'dev_tree', R + '/dev/TP/team/X/code (launchd env PYTHONPATH)'), out)
        self.assertTrue(has('NOTE', 'com.t.li_main', 'runs LIVE_LI_V0_12_7, live_inputs/current is LIVE_LI_V0_13'), out)
        # R1 M3: a periodic service not running is judged from its plist
        self.assertTrue(has('RED', 'com.t.gate', 'work_drive', R + '/wd/research/feed_avail', 'launchd arguments'), out)
        self.assertTrue(has('RED', 'com.t.gate', 'judge_scratch', R + '/wd/judge_scratch/work_FEED/tmp', 'launchd env TMPDIR'), out)
        self.assertTrue(has('NOTE', 'com.t.gate', 'not running now'), out)
        # R1 M4 / A5: env values judged; HOME and FEED_DISKS said, not dropped; PATH entries judged; temp NOTE
        self.assertTrue(has('RED', 'com.t.li_main', 'dev_tree', R + '/dev/TP/bin', 'process env PATH'), out)
        self.assertTrue(has('NOTE', 'com.t.li_main', 'said, not judged', R + '/tmp/T', 'HOME=' + R + '/home_dir'), out)
        self.assertTrue(has('NOTE', 'com.t.livelayer', 'said, not judged', 'HOME=' + R + '/home_dir (launchd env, ENV_NOTE)'), out)
        self.assertTrue(has('NOTE', 'com.t.feed_hl_v1', 'FEED_DISKS='), out)
        self.assertFalse(has('RED', 'com.t.feed_hl_v1'), out)
        self.assertTrue(has('GREEN', 'independence com.t.feed_v2_new'), out)
        self.assertFalse(has('com.t.feed_v2_old'), out)
        self.assertTrue(has('NOTE', 'unwatched', 'com.t.extra_thing'), out)
        self.assertFalse(has('com.other.thing'), out)
        # freshness, stale (R1 M5), band
        self.assertTrue(has('GREEN', 'freshness ll_export', 'age 100 s'), out)
        self.assertTrue(has('AMBER', 'stale ll_export', 'B1.S06 1/2'), out)
        self.assertFalse(has('OLD.X'), out)
        self.assertTrue(has('NOTE', 'stale ll_export', 'band codes', 'BAND.P 1/1'), out)
        self.assertTrue(has('NOTE', 'stale ll_export', 'without a value', 'B2.S01 1 (THIN_FEED 1)'), out)
        self.assertFalse(has('AMBER', 'stale ll_export', 'B2.S01'), out)
        self.assertTrue(has('AMBER', 'freshness cache', 'age 300 s'), out)
        self.assertTrue(has('GREEN', 'freshness li_flush', 'header only'), out)
        self.assertTrue(has('GREEN', 'freshness fdaoi', 'age 159 s'), out)
        self.assertTrue(has('GREEN', 'freshness sealed', '2026110617'), out)
        self.assertTrue(has('NOTE', 'band_table', 'NOT YET MEASURED'), out)
        self.assertTrue(has('GREEN', 'restart com.t.li_main', 'FIRST RUN'), out)
        self.assertFalse(has('NOT LOADED'), out)
        self.assertTrue(has('KEPT'), out)
        self.assertTrue(os.path.isfile(os.path.join(root, 'out', 'latest', 'REPORT.txt')))
        # second run: li_main has a new pid -> AMBER RESTARTED; the non-GREEN set changed: kept
        src2 = plant_machine(root, li_pid=301, src_name='src2')
        rc2, out2 = replay(root, src2, '2026-11-06T18:45:39Z')
        self.assertTrue(any('AMBER' in l and 'restart com.t.li_main' in l and 'pid 300 -> 301' in l for l in out2.splitlines()), out2)
        self.assertTrue(any('GREEN' in l and 'restart com.t.livelayer' in l and 'same process' in l for l in out2.splitlines()), out2)
        self.assertIn('KEPT', out2)
        rc3, out3 = replay(root, src2, '2026-11-06T18:45:39Z')                   # the restart AMBER is gone: changed, kept
        self.assertIn('KEPT', out3)
        rc4, out4 = replay(root, src2, '2026-11-06T18:45:39Z')                   # nothing new: not kept again
        self.assertNotIn('KEPT', out4)
        self.assertEqual(len(open(os.path.join(root, 'out', 'HISTORY_202611.tsv')).read().splitlines()), 4)

    def test_planted_stale_export_alone_is_amber(self):
        root = work('l5amber')
        st = root + '/store/livelayer_shadow'
        hd = 'code\tcoin\tas_of_us\tknown_at_us\tvalue\tstale\tside\tsetting\n'
        write(st + '/export/day=20261106/export_18.tsv', hd + 'A\tB\t1\t%d\t0\t0\t\t\n' % int((NOW - 240) * 1e6))
        write(st + '/logs/shadow.out.log', 'STATUS 18:44:30Z band_table_day=20261105 rows\n')
        src = work('l5amber_src')
        write(src + '/launchctl_list.txt', '-\t0\tcom.t.none\n')
        write(src + '/print_com.t.none.txt', PRINT % ('com.t.none', 'not running', '\t\t/py\n\t\t%s/rel/Live/live_layer/LIVE_LL_V1_0/code/x.py\n' % root,
                                                      '', 3, '', '0'))
        release(root + '/rel/Live/live_layer/LIVE_LL_V1_0')
        rc, out = replay(root, src, extra={'SERVICES': 'com.t.none|live_layer|gui|periodic', 'FRESH': 'll_export|tsv_dir|%s/export|180|600' % st,
                                           'ALLOW_SYSTEM': '/:/py'})
        self.assertEqual(rc, 1, out)
        self.assertIn('AMBER freshness ll_export', out)
        self.assertIn('GREEN band_table live_layer: band_table_day 20261105', out)
        self.assertIn('GREEN stale ll_export', out)

    def test_not_loaded_red_and_refused_settings(self):
        root = work('l5nl')
        src = work('l5nl_src')
        write(src + '/launchctl_list.txt', '1\t0\tcom.t.other\n')
        rc, out = replay(root, src, extra={'SERVICES': 'com.t.gone_*|feed|gui|keep', 'FRESH': 'c|mtime|/nowhere/x|1|2'})
        self.assertEqual(rc, 2, out)
        self.assertIn('RED   restart com.t.gone_*: NOT LOADED', out)
        bad = write(root + '/bad.env', 'BOGUS=1\n')
        rc, out = run_main(['--settings', bad])
        self.assertEqual(rc, 2)
        self.assertIn('LIVE_WATCH REFUSED', out)


class TestR1Paths(unittest.TestCase):
    """review R1 M1: the planted rows of the review, judged with the Mac settings (in memory; these paths do not exist on the VM)"""
    def test_review_rows_with_mac_settings(self):
        s = L1.load(os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env'))
        rows = [('${HOME_DIR}/volat_store/lab_days_live/../lab_days/day=20261105/x.parquet', 'live_layer', 'LAB_DAYS'),
                ('${HOME_DIR}/volat_release/Live/live_layer/LIVE_LIVE_LAYER_V1_3_6/../../live_inputs/current/code/x.py', 'live_layer', 'OTHER_CURRENT'),
                ('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/../knowledge/roster', 'feed', 'DEV_TREE'),
                ('${HOME_DIR}/volat_release/Live/live_layer/launchd/../../live_inputs/current/x', 'live_layer', 'OTHER_CURRENT'),
                ('/System/Volumes/Data${HOME_DIR}/volat_store/lab_days/day=20261105', 'live_layer', 'LAB_DAYS'),
                ('/private/var/folders/xx/T/../../../../..${HOME_DIR}/volat_store/lab_days', 'live_layer', 'LAB_DAYS'),
                ('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/r4bench_2712/x', 'feed', 'FEED_SSD_OTHER'),
                ('${HOME_DIR}/volat_store/ui2/cache_live/state.json', 'live_layer', 'RESEARCH_STORE')]
        for raw, tool, cls in rows:
            forms = L2.path_forms(raw, '/', s.firmlink)
            got = [L3.classify_path(p, tool, 'LIVE_LIVE_LAYER_V1_3_6', s)[:2] for _, p in forms]
            self.assertIn(('RED', cls), got, (raw, got))
        ok = L2.path_forms('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_gate/BACKFILL_GATE.txt', '/', s.firmlink)
        self.assertEqual(L3.classify_path(ok[0][1], 'feed', 'LIVE_FEED_V1_8_2', s)[:2], ('GREEN', 'LIVE_STORE'))
        tmp = L2.path_forms('/var/folders/76/x/T/', '/', s.firmlink)
        self.assertEqual(L3.classify_path(tmp[0][1], 'fdaoi', 'LIVE_FDAOI_V0_5_2', s)[:2], ('NOTE', 'TEMP'))

    def test_path_forms(self):
        r = work('r1forms')
        os.makedirs(r + '/a/b')
        os.symlink(r + '/a/b', r + '/link')
        self.assertEqual(L2.path_forms(r + '/link', '/', ''), [('written', r + '/link'), ('real', r + '/a/b')])
        self.assertEqual(L2.path_forms('../b', r + '/a/c', ''), [('written', r + '/a/b')])
        self.assertEqual(L2.path_forms('x/../y', '/base', ''), [('written', '/base/y')])
        self.assertEqual(L2.path_forms('/FL/Users/x', '/', '/FL'), [('written', '/Users/x')])
        self.assertEqual(L2.path_forms('/FL', '/', '/FL'), [('written', '/')])
        self.assertEqual(L2.path_forms('/FLX/a', '/', '/FL'), [('written', '/FLX/a')])
        self.assertEqual(L2.path_forms('//a//b', '/', ''), [('written', '/a/b')])
        # review R2-A2: resolved as written, links followed component by component, then normalised
        self.assertEqual(L2.path_forms(r + '/link/new.tsv', '/', ''), [('written', r + '/link/new.tsv'), ('real', r + '/a/b/new.tsv')])
        self.assertEqual(L2.path_forms(r + '/link/../x', '/', ''), [('written', r + '/x'), ('real', r + '/a/x')])

    def test_independence_worst_form_counts(self):
        s = settings(work('r1ind'))
        root = os.path.dirname(s.path)
        facts = [('settings s.json days', root + '/store/livelayer_shadow/link',
                  [('written', root + '/store/livelayer_shadow/link'), ('real', root + '/store/lab_days/day=1')])]
        out = L3.independence('com.t.livelayer', 'live_layer', 'LIVE_LL_V1_0', facts, s)
        self.assertEqual((out[0]['level'], out[0]['cls'], out[0]['path']), ('RED', 'LAB_DAYS', root + '/store/lab_days/day=1'))
        self.assertIn('real path of', out[0]['detail'])

    def test_cmdline_pieces(self):
        self.assertEqual(L2.cmdline_paths('a ../../dev/r ~/x code/y.py https://h/p trade,book //z'),
                         ['../../dev/r', '~/x', 'code/y.py', '//z'])

    def test_r2_a1_file_urls_and_flag_values(self):
        """review R2-A1: file: and scheme:/// paths are judged; only network URLs are skipped; -I/path flag values are paths"""
        self.assertEqual(L2.cmdline_paths('--a=file:///Users/b/volat_store/lab_days sqlite:////Users/b/lab/x.db duckdb:///rel/y.db '
                                          'file://localhost/srv/z https://h/p ws://h:9/x postgres://h/db -I/usr/inc -L~/lib -Wignore'),
                         ['/Users/b/volat_store/lab_days', '/Users/b/lab/x.db', 'rel/y.db', '/srv/z', '/usr/inc', '~/lib'])
        s = L1.load(os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env'))
        got = [L3.classify_path(L2.path_forms(p, '/', s.firmlink)[0][1], 'live_layer', 'LIVE_LIVE_LAYER_V1_3_6', s)[1]
               for p in L2.cmdline_paths('--db=sqlite:///${HOME_DIR}/volat_store/lab_days/x.db -I${HOME_DIR}/dev/TradingPlatform/inc')]
        self.assertEqual(got, ['LAB_DAYS', 'DEV_TREE'])

    def test_r3_a1_url_beside_paths_in_a_list(self):
        """review R3-A1: a list value holding a URL next to paths: the paths are judged, the network URL is not a path"""
        self.assertEqual(L2.cmdline_paths('A=/U/b/lab_days:https://api.x.com/v1'), ['/U/b/lab_days'])
        self.assertEqual(L2.cmdline_paths(['--roots', '/U/b/lab_days,http://h/x']), ['/U/b/lab_days'])
        self.assertEqual(L2.cmdline_paths('X=file:///a/b:/c/d;ws://h:9/x;/e'), ['/a/b', '/c/d', '/e'])
        self.assertEqual(L2.cmdline_paths('https://h/p'), [])

    def test_r3_a2_relative_path_glued_to_a_flag(self):
        """review R3-A2: the text glued to a one-letter flag is taken as written (relative under the working directory)"""
        self.assertEqual(L2.cmdline_paths('-Ifoo/usr/lib -Lsomething/usr/lib -I/usr/inc -L~/x -1/2 -Wignore --/abs'),
                         ['foo/usr/lib', 'something/usr/lib', '/usr/inc', '~/x', '/abs'])

    def test_r2_a3_watch_store_is_live(self):
        s = L1.load(os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env'))
        self.assertEqual(L3.classify_path('${HOME_DIR}/volat_store/live_watch/latest/REPORT.txt', 'live_watch', None, s)[:2],
                         ('GREEN', 'LIVE_STORE'))

    def test_parse_environ(self):
        cmd = '/py -B /a.py --x /b'
        self.assertEqual(L2.parse_environ(cmd + ' TMPDIR=/t/ HOME=/Users/b SHELL=/bin/zsh LANG=en XPC=x', cmd),
                         [('TMPDIR', '/t/'), ('HOME', '/Users/b'), ('SHELL', '/bin/zsh')])
        self.assertEqual(L2.parse_environ(cmd, cmd), [])

    def test_env_noted_release_note_unwatched(self):
        notes = [('*', 'HOME'), ('com.t.feed_hl_*', 'FEED_DISKS')]
        self.assertTrue(L3.env_noted('com.t.x', 'HOME', notes))
        self.assertTrue(L3.env_noted('com.t.feed_hl_v1', 'FEED_DISKS', notes))
        self.assertFalse(L3.env_noted('com.t.gate', 'FEED_DISKS', notes))
        self.assertFalse(L3.env_noted('com.t.x', 'TMPDIR', notes))
        self.assertEqual(L3.release_note('l', 't', 'A', 'B')['cls'], 'NOT_CURRENT')
        self.assertIsNone(L3.release_note('l', 't', 'A', 'A'))
        self.assertIsNone(L3.release_note('l', 't', None, 'A'))
        svcs = [L1.Service('com.t.a*', 't', 'gui', 'keep')]
        u = L3.unwatched(['com.t.a1', 'com.t.b', 'com.x.c'], 'com.t.', svcs)
        self.assertEqual((u['level'], u['cls']), ('NOTE', 'UNWATCHED'))
        self.assertIn('com.t.b', u['detail'])
        self.assertNotIn('com.x.c', u['detail'])
        self.assertIsNone(L3.unwatched(['com.t.a1'], 'com.t.', svcs))
        self.assertIsNone(L3.unwatched(['com.t.b'], '', svcs))


class TestR1Stale(unittest.TestCase):
    def test_stale_rule(self):
        # counts: {code: [stale rows WITH a value, rows, stale rows WITHOUT a value]}; empty: {code: {reason: rows}} (LIVE4 20:1xZ)
        f = L3.stale_rule('x', {'B1.S06': [3, 40, 0], 'A': [0, 10, 0], 'BAND.P': [2, 5, 0], 'A1.S01': [1, 1, 0], 'B2.S01': [0, 8, 8]},
                          600, ['BAND.', 'A1.S01'], '', {'B2.S01': {'THIN_FEED': 5, '': 3}})
        self.assertEqual([(g['level'], g['cls']) for g in f], [('AMBER', 'STALE_CODES'), ('NOTE', 'STALE_BAND'), ('NOTE', 'STALE_EMPTY')])
        self.assertIn('B1.S06 3/40', f[0]['detail'])
        self.assertNotIn('BAND.P', f[0]['detail'])
        self.assertNotIn('B2.S01', f[0]['detail'])
        self.assertIn('B2.S01 8 (THIN_FEED 5, no reason in the export 3)', f[2]['detail'])
        g = L3.stale_rule('x', {'A': [0, 10, 0], 'BAND.P': [2, 5, 0]}, 600, ['BAND.'])
        self.assertEqual([h['level'] for h in g], ['NOTE', 'GREEN'])
        e = L3.stale_rule('x', {'B1.S03': [0, 840, 34], 'A': [0, 10, 0]}, 600, [], '', {'B1.S03': {'': 34}})
        self.assertEqual([(h['level'], h['cls']) for h in e], [('NOTE', 'STALE_EMPTY'), ('GREEN', 'NO_STALE')])
        self.assertEqual(L3.stale_rule('x', {}, 600, [])[0]['cls'], 'NO_ROWS')
        self.assertTrue(L3.is_band('BAND.P', ['BAND.']))
        self.assertFalse(L3.is_band('BANDX', ['BAND.']))
        self.assertFalse(L3.is_band('A1.S011', ['A1.S01']))

    def test_stale_counts_backwards_across_files(self):
        r = work('r1stale')
        hd = 'code\tcoin\tas_of_us\tknown_at_us\tvalue\tstale\tside\tsetting\n'
        def row(c, age, s, v='0', why=''):
            return '%s\tX\t1\t%d\t%s\t%d\t\t%s\n' % (c, int((NOW - age) * 1e6), v, s, why)
        write(r + '/day=20261106/export_17.tsv', hd + row('OLD', 2000, 1) + row('P', 700, 1) + row('R', 630, 1) + row('Q', 590, 1))
        write(r + '/day=20261106/export_18.tsv', hd + row('Q', 500, 0) + row('Q', 10, 1) + row('E', 9, 1, 'NaN', 'THIN_FEED')
              + row('E', 8, 1, '', '') + row('E', 7, 1, '2.5') + 'Q\tX\t1\t17939')
        c = L2.stale_counts(r, ['20261106', '20261105'], int((NOW - 600) * 1e6), chunk=16)
        self.assertEqual(c['codes'], {'Q': [2, 3, 0], 'E': [1, 3, 2]})
        self.assertEqual(c['empty'], {'E': {'THIN_FEED': 1, '': 1}})
        self.assertEqual(c['rows'], 6)
        self.assertEqual(len(c['files']), 2)
        capped = L2.stale_counts(r, ['20261106'], int((NOW - 600) * 1e6), chunk=16, max_bytes=40)
        self.assertIn('stopped after', capped['note'])

    def test_lines_backwards(self):
        p = write(work('r1lb') + '/f', 'a\nbb\nccc\npartial')
        self.assertEqual(list(L2.lines_backwards(p, 3)), ['ccc', 'bb', 'a'])


class TestRelease(unittest.TestCase):
    def test_release_scope_is_the_tool_only(self):
        sys.path.insert(0, os.path.join(HOME, 'bin'))
        import lw_release_v1 as R
        R.K.set_home(HOME)
        files = R.release_scope()
        for f in ('live_watch.sh', 'code/lw_l5_main.py', 'tests/test_lw_v1.py', 'settings/SETTINGS_MAC_MINI.env', 'bin/home_v1.py',
                  'bin/lw_release_v1.py', 'TOOL.json', 'VENDOR.tsv'):
            self.assertIn(f, files)
        self.assertFalse([f for f in files if f.startswith(('jobs/', 'receipts/', '.twins/', '.work_vm/', 'REVIEW_', 'RELEASE_'))], files)


class TestR1Branches(unittest.TestCase):
    """review R1 A6, A7, A9: the replay guard, the run budget, NO_LSOF, SETTINGS_UNREADABLE, STATE_UNREADABLE, a command timeout"""
    def small(self, root, lsof='', settings_json=None, state=None):
        src = work('r1b_src')
        rel = release(root + '/rel/Live/live_layer/LIVE_LL_V1_0')
        sj = write(rel + '/s.json', settings_json) if settings_json is not None else ''
        write(src + '/launchctl_list.txt', '7\t0\tcom.t.livelayer\n')
        write(src + '/print_com.t.livelayer.txt', PRINT % ('com.t.livelayer', 'running', '\t\t/py\n\t\t%s/code/x.py\n\t\t%s\n' % (rel, sj), '', 1,
                                                          '\tpid = 7\n', '0'))
        write(src + '/lsof_7.txt', lsof)
        if state is not None:
            write(root + '/out/STATE.json', state)
        return src

    def test_from_dir_needs_state_and_out(self):
        root = work('r1fd')
        src = self.small(root)
        s = write(root + '/settings.env', settings_text(root))
        rc, out = run_main(['--settings', s, '--from-dir', src])
        self.assertEqual(rc, 2, out)
        self.assertIn('needs its own --out and --state', out)
        self.assertFalse(os.path.exists(root + '/out/STATE.json'))

    def test_no_lsof_unreadable_settings_and_state(self):
        root = work('r1nl')
        src = self.small(root, lsof='', settings_json='{broken', state='{broken')
        rc, out = replay(root, src, extra={'SERVICES': 'com.t.livelayer|live_layer|gui|keep'})
        self.assertIn('AMBER independence com.t.livelayer: lsof gave no open file for pid 7', out)
        self.assertIn('SETTINGS_UNREADABLE', open(root + '/out/latest/FINDINGS.tsv').read())
        self.assertIn('AMBER restart state: the previous state file does not read', out)

    def test_run_budget(self):
        root = work('r1budget')
        src = self.small(root, lsof='p7\nfcwd\nn/\n')
        rc, out = replay(root, src, extra={'SERVICES': 'com.t.livelayer|live_layer|gui|keep', 'RUN_BUDGET_S': '0'})
        self.assertIn('AMBER restart live_watch: WATCH_SLOW', out)
        self.assertIn('not judged: com.t.livelayer', out)

    def test_command_timeout_and_spent_budget(self):
        src = L2.LiveSource(0.3, '/nowhere')
        self.assertEqual(src._run('slow.txt', [sys.executable, '-c', 'import time; time.sleep(3)']), '')
        self.assertIn('timed out', src.raw['slow.txt.err'])
        spent = L2.LiveSource(5, '/nowhere', deadline=time.monotonic() - 1)
        self.assertEqual(spent._run('x.txt', [sys.executable, '-c', 'print(1)']), '')
        self.assertIn('budget', spent.raw['x.txt.err'])
        self.assertEqual(L2.LiveSource(5, '/nowhere').system_labels(), [])



class TestV113FalseRed(unittest.TestCase):
    """V1.1.3 (LIVE4 03:45Z 7 Nov, from the 03:05Z run, RED 111): two false RED kinds, each test FAILS on V1.1.2 (the settings keys
    are unknown there: refused; deny_key, own_outputs and classify_path(label) do not exist); real outside reads stay RED.
    (1) live_layer's outside_roots is the DENY list the layer refuses at start (ll_l1_inputs.py), not paths it reads.
    (2) the feed availability lane's --out ${DATA_DRIVE}/research/current/feed_avail is its OWN output by decision D-IN3
        (Live/feed ARCHITECTURE 5.5): allowed for that lane only, that folder only."""
    REAL_SHADOW = os.path.join(HOME, 'tests', 'fixtures', 'real_20261107', 'settings_shadow.json')
    MAC = os.path.join(HOME, 'settings', 'SETTINGS_MAC_MINI.env')

    def test_deny_key_rule(self):
        d = [('live_layer', 'outside_roots')]
        self.assertTrue(L3.deny_key('live_layer', 'outside_roots', d))
        self.assertTrue(L3.deny_key('live_layer', 'outside_roots[10]', d))
        self.assertFalse(L3.deny_key('live_layer', 'outside_roots_x[0]', d))      # whole key name only
        self.assertFalse(L3.deny_key('live_layer', 'env.outside_roots[0]', d))    # only that key, not a nested one of the same name
        self.assertFalse(L3.deny_key('live_inputs', 'outside_roots[0]', d))       # only that tool
        self.assertFalse(L3.deny_key('live_layer', 'roster_csv', d))
        self.assertFalse(L3.deny_key('live_layer', 'outside_roots[0]', []))

    def test_settings_entries_refused(self):
        for extra in ({'DENY_KEYS': 'live_layer'}, {'DENY_KEYS': 'live_layer|bad key'}, {'DENY_KEYS': '|outside_roots'},
                      {'OWN_OUTPUTS': 'com.t.gate|/|D-IN3'}, {'OWN_OUTPUTS': 'com.t.gate|rel/x|D-IN3'},
                      {'OWN_OUTPUTS': 'com.t.gate|/a/b|'}, {'OWN_OUTPUTS': 'com.t.gate|/a/b'}):
            r = work('v113bad')
            with self.assertRaises(L1.SettingsError, msg=str(extra)):
                L1.load(write(os.path.join(r, 's.env'), settings_text(r, extra)))
        r = work('v113ok')
        s = L1.load(write(os.path.join(r, 's.env'), settings_text(r, {'DENY_KEYS': 'live_layer|outside_roots',
                                                                      'OWN_OUTPUTS': 'com.t.gate|/a/b/|D-IN3 (feed 5.5)'})))
        self.assertEqual((s.deny_keys, s.own_outputs), ([('live_layer', 'outside_roots')], [('com.t.gate', '/a/b', 'D-IN3 (feed 5.5)')]))

    def test_own_output_only_that_lane_only_that_folder(self):
        r = work('v113own')
        s = L1.load(write(os.path.join(r, 's.env'), settings_text(r, {'OWN_OUTPUTS': 'com.t.gate|%s/wd/research/feed_avail|D-IN3' % r})))
        fa, rel = r + '/wd/research/feed_avail', 'LIVE_FEED_V1_9'

        def c(path, label):
            return L3.classify_path(path, 'feed', rel, s, label)[:2]
        self.assertEqual(c(fa, 'com.t.gate'), ('GREEN', 'OWN_OUTPUT'))
        self.assertEqual(c(fa + '/AVAIL.tsv', 'com.t.gate'), ('GREEN', 'OWN_OUTPUT'))
        self.assertEqual(c(fa + '_x/AVAIL.tsv', 'com.t.gate'), ('RED', 'WORK_DRIVE'))      # whole folder names
        self.assertEqual(c(r + '/wd/research', 'com.t.gate'), ('RED', 'WORK_DRIVE'))      # nothing broader
        self.assertEqual(c(fa, 'com.t.feed_hl_v1'), ('RED', 'WORK_DRIVE'))                # another lane: RED
        self.assertEqual(c(fa, ''), ('RED', 'WORK_DRIVE'))                                # no label: RED
        self.assertEqual(L3.classify_path(fa, 'feed', rel, s)[:2], ('RED', 'WORK_DRIVE'))

    def test_mac_settings_rows(self):
        s = L1.load(self.MAC)
        fa = '${DATA_DRIVE}/research/current/feed_avail'
        rows = [(fa, 'com.volat.feed_avail_v17_3_5', ('GREEN', 'OWN_OUTPUT')),
                (fa + '/_spill/x', 'com.volat.feed_avail_v17_3_5', ('GREEN', 'OWN_OUTPUT')),
                ('${DATA_DRIVE}/research/current', 'com.volat.feed_avail_v17_3_5', ('RED', 'RESEARCH_DRIVE')),
                ('${DATA_DRIVE}/research/current/feed_availX', 'com.volat.feed_avail_v17_3_5', ('RED', 'RESEARCH_DRIVE')),
                (fa, 'com.volat.feed_v2_v17_2d18', ('RED', 'RESEARCH_DRIVE')),
                ('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/knowledge/roster', 'com.volat.feed_v2_v17_2d18', ('RED', 'DEV_TREE')),
                ('${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/knowledge/roster', 'com.volat.feed_hl_v17', ('RED', 'DEV_TREE'))]
        for path, label, want in rows:
            self.assertEqual(L3.classify_path(path, 'feed', 'LIVE_FEED_V1_9', s, label)[:2], want, (path, label))
        self.assertTrue(L3.deny_key('live_layer', 'outside_roots[10]', s.deny_keys))
        self.assertFalse(L3.deny_key('live_inputs', 'outside_roots[0]', s.deny_keys))
        self.assertFalse(L3.deny_key('live_layer', 'roster_csv', s.deny_keys))

    def test_real_shadow_settings_deny_list_not_counted(self):
        """the real settings_shadow.json of the 03:05Z run (rendered 20261107T024103Z, sha16 87618ce753007c45): its 11 outside_roots
        are the deny list; every other path in it is GREEN for live_layer LIVE_LIVE_LAYER_V1_4_1 (V1.1.2 counted the 11 as RED reads)"""
        s = L1.load(self.MAC)
        pairs = L2.settings_paths(self.REAL_SHADOW)
        denied = [p for k, p in pairs if L3.deny_key('live_layer', k, s.deny_keys)]
        judged = [(k, p) for k, p in pairs if not L3.deny_key('live_layer', k, s.deny_keys)]
        self.assertEqual(len(denied), 11)
        red = [(k, p) for k, p in judged if L3.classify_path(L2.path_forms(p, '/', s.firmlink)[0][1], 'live_layer',
                                                               'LIVE_LIVE_LAYER_V1_4_1', s, 'com.volat.livelayer_shadow')[0] != 'GREEN']
        self.assertEqual(red, [])
        self.assertGreater(len(judged), 15)

    def plant(self, root):
        src = plant_machine(root)
        ll_set = root + '/rel/Live/live_layer/launchd/settings.json'
        d = json.load(open(ll_set))
        d['outside_roots'] = [root + '/store/lab_days', root + '/dev/TP/team', root + '/wd/research']
        write(ll_set, json.dumps(d))
        li_set = root + '/rel/Live/live_inputs/LIVE_LI_V0_13/settings/SETTINGS_service.env'
        write(li_set, open(li_set).read() + 'outside_roots=%s/wd/judge_scratch/li\n' % root)
        return src

    def test_whole_run_deny_list_and_own_output(self):
        root = work('v113run')
        src = self.plant(root)
        R = root
        keys = {'DENY_KEYS': 'live_layer|outside_roots', 'OWN_OUTPUTS': 'com.t.gate|%s/wd/research/feed_avail|D-IN3' % R}
        rc, out = replay(root, src, extra=keys)
        self.assertEqual(rc, 2, out)
        lines = out.splitlines()

        def has(*bits):
            return any(all(b in l for b in bits) for l in lines)
        # (1) the deny list is said, not counted; a real read under a deny root, and the other keys, stay RED
        self.assertFalse(has('settings settings.json outside_roots'), out)
        self.assertTrue(has('NOTE', 'com.t.livelayer', 'deny list settings.json outside_roots: 3 paths the tool refuses'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', 'lab_days', R + '/store/lab_days/z.npy', 'lsof 5'), out)
        self.assertTrue(has('RED', 'com.t.livelayer', 'dev_tree', R + '/dev/TP/knowledge/roster/R.csv', 'settings settings.json roster_csv'), out)
        self.assertTrue(has('RED', 'com.t.li_main', R + '/wd/judge_scratch/li', 'settings SETTINGS_service.env outside_roots'), out)
        # (2) the gate's own output is GREEN; its TMPDIR on the work drive stays RED
        self.assertFalse(has('RED', 'com.t.gate', R + '/wd/research/feed_avail'), out)
        self.assertTrue(has('RED', 'com.t.gate', 'judge_scratch', R + '/wd/judge_scratch/work_FEED/tmp', 'launchd env TMPDIR'), out)
        # the same machine without the two keys: V1.1.2's counts (3 more outside for the live layer, 1 more for the gate)
        root2 = work('v113run_before')
        rc2, out2 = replay(root2, self.plant(root2))

        def outside(text, label):
            for l in text.splitlines():
                if 'independence %s:' % label in l and 'paths seen now' in l:
                    return int(l.split('paths seen now, ')[1].split(' outside')[0])
            raise AssertionError('no independence summary line for %s' % label)
        self.assertEqual(outside(out2, 'com.t.livelayer') - outside(out, 'com.t.livelayer'), 3, (out2, out))
        self.assertEqual(outside(out2, 'com.t.gate') - outside(out, 'com.t.gate'), 1, (out2, out))
        self.assertEqual(outside(out2, 'com.t.li_main'), outside(out, 'com.t.li_main'))

if __name__ == '__main__':
    unittest.main(verbosity=2 if '-v' in sys.argv else 1, argv=[sys.argv[0]])
