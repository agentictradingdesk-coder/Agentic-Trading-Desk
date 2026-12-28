"""tests of hl_node_sync_v1 (LIVE4, 23 Oct 2026): manifest names every missing hour; the backfill guard skips; an absent drive refuses;
the downloader is called once with the day three times; the manifest is written whole and is the same twice. Seconds; no network."""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import hl_node_sync_v1 as S


def plant(dest, day, hours_misc, hours_fills):
    for fo, hs in (('misc_events_by_block', hours_misc), ('node_fills_by_block', hours_fills)):
        d = os.path.join(dest, fo, day); os.makedirs(d, exist_ok=True)
        for h in hs:
            with open(os.path.join(d, '%d.lz4' % h), 'wb') as f: f.write(b'x' * (h + 1))


class Sync(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(); self.dest = os.path.join(self.root, 'hl_node_data'); os.makedirs(self.dest)
        self.calls = os.path.join(self.root, 'calls.txt')
        self.script = os.path.join(self.root, 'fake.sh')
        with open(self.script, 'w') as f: f.write('echo "$@" >> %s\n' % self.calls)
        with open(os.path.join(self.dest, 'DOWNLOAD_LOG.txt'), 'w') as f: f.write('x %s\n' % S.BACKFILL_END)

    def test_missing_hours_named(self):
        plant(self.dest, '20261023', range(24), [h for h in range(24) if h != 7])
        rows = S.manifest(self.dest, '20261023')
        self.assertEqual(len(rows), 48)
        self.assertEqual([r[2] for r in rows if r[4] == 'MISSING'], ['node_fills_by_block/20261023/7.lz4'])

    def test_run_calls_script_once_and_flags_gap(self):
        plant(self.dest, '20261023', range(24), range(23))
        rc = S.main(['--day', '2026-10-23', '--dest', self.dest, '--script', self.script])
        self.assertEqual(rc, 1)                                                  # hour 23 of the fills is missing
        self.assertEqual(open(self.calls).read().split(), ['2026-10-23'] * 3)
        self.assertTrue(os.path.exists(os.path.join(self.dest, 'MANIFEST_20261023.tsv')))

    def test_complete_day_ok_and_manifest_deterministic(self):
        plant(self.dest, '20261023', range(24), range(24))
        self.assertEqual(S.main(['--day', '2026-10-23', '--dest', self.dest, '--script', self.script]), 0)
        p = os.path.join(self.dest, 'MANIFEST_20261023.tsv'); a = open(p).read()
        S.main(['--day', '2026-10-23', '--dest', self.dest, '--script', self.script]); self.assertEqual(open(p).read(), a)
        self.assertFalse(os.path.exists(p + '.tmp'))

    def test_skip_until_backfill_done(self):
        with open(os.path.join(self.dest, 'DOWNLOAD_LOG.txt'), 'w') as f: f.write('START 2026-03-01..2026-10-22\n')
        self.assertEqual(S.main(['--day', '2026-10-23', '--dest', self.dest, '--script', self.script]), 0)
        self.assertFalse(os.path.exists(self.calls))                              # nothing downloaded

    def test_v8_log_counts_only_with_both_parts(self):
        with open(os.path.join(self.dest, 'DOWNLOAD_LOG.txt'), 'w') as f: f.write('x %s\n' % S.BACKFILL_END_V8[1])
        self.assertFalse(S.backfill_done(self.dest))                               # fills alone: still skip
        with open(os.path.join(self.dest, 'DOWNLOAD_LOG.txt'), 'a') as f: f.write('x %s\n' % S.BACKFILL_END_V8[0])
        self.assertTrue(S.backfill_done(self.dest))

    def test_absent_drive_refused(self):
        rc = S.main(['--day', '2026-10-23', '--dest', '/Volumes/NO_SUCH_DRIVE_X/hl_node_data', '--script', self.script])
        self.assertEqual(rc, 2); self.assertFalse(os.path.exists(self.calls))

    def test_v3_differs_from_v2_only_in_two_lines(self):
        a = open(os.path.join(os.path.dirname(S.SCRIPT), 'hl_download_v2.sh')).read().split('\n')
        b = open(os.path.join(os.path.dirname(S.SCRIPT), 'hl_download_v3.sh')).read().split('\n')
        extra = [l for l in b if l not in a]; gone = [l for l in a if l not in b]
        self.assertEqual(len(gone), 1); self.assertTrue(gone[0].startswith('export AWS_CONFIG_FILE='))
        self.assertEqual(len(extra), 3)                                          # comment line, config path, PATH

    def test_v4_differs_from_v3_only_in_the_gate(self):
        a = open(os.path.join(os.path.dirname(S.SCRIPT), 'hl_download_v3.sh')).read().split('\n')
        b = open(S.SCRIPT).read().split('\n')
        self.assertTrue(S.SCRIPT.endswith('hl_download_v4.sh'))
        gone = [l for l in a if l not in b]; extra = [l for l in b if l not in a]
        self.assertEqual(len(gone), 2); self.assertTrue(any(l.startswith('GATE=') and 'BACKFILL_GATE' in l for l in gone))
        self.assertEqual(len(extra), 3); self.assertTrue(any('RECORDER_STATE.txt' in l and 'BACKFILL_GATE.txt' in l for l in extra))


if __name__ == '__main__':
    unittest.main()
