#!/usr/bin/env python3
"""test_intel_reader_v2.py (UI, 30 Oct 2026, UI2 V2.0): v1 with its machine-default test replaced by the portable rule (the
settings give U2_INTEL_DAYS; the code names no machine path). v1 follows.
test_intel_reader_v1.py -- UI, 27 Oct 2026: unit tests for u2_faces/dashboard.intel(), the one reader of the intelligence file
(contract team/RESEARCH/tools/intel_dashboard/INTEL_FOR_UI_V1.md). Planted folders only, seconds. Run:
    python3 -B test_intel_reader_v1.py <path to code/u2_faces/dashboard.py>
The reader must: take the NEWEST day=<YYYYMMDD> folder whose RECEIPT says COMPLETE or PARTIAL, check the file against the receipt's
intel_sha16, pass the file's content through UNCHANGED, say why each newer day was passed over, and never raise."""
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest

PATH = sys.argv.pop(1) if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'code', 'u2_faces', 'dashboard.py')
spec = importlib.util.spec_from_file_location('dash_under_test', PATH)
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)


def plant(root, day, status='COMPLETE', receipt=True, good_sha=True, data=None, file=True, day_in_file=None, version='intel_day_v3'):
    f = os.path.join(root, 'day=%s' % day)
    os.makedirs(f, exist_ok=True)
    data = data if data is not None else {'day': int(day_in_file or day), 'sentence': 'planted %s' % day,
                                          'market': {'RET': {'value': -0.011, 'how': 'median of coins'}},
                                          'coins': {'BTC': {'RET': {'value': None, 'reason': 'NO_VALUE', 'unit': 'ratio', 'minute': None}}},
                                          'grades': 'NOT_GRADED', 'limits': [], 'not_tracked': [], 'reasons': {}, 'status': status}
    raw = json.dumps(data, sort_keys=True, indent=1).encode()
    if file:
        with open(os.path.join(f, 'INTEL_%s.json' % day), 'wb') as h:
            h.write(raw)
    if receipt:
        sha = hashlib.sha256(raw).hexdigest()[:16] if good_sha else '0' * 16
        with open(os.path.join(f, 'RECEIPT_INTEL_%s.json' % day), 'w') as h:
            json.dump({'day': int(day), 'status': status, 'intel_sha16': sha, 'code_sha16s': {'intel_day_v3.py': 'x'}, 'version': version}, h)
    return raw


class IntelReader(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='intel_t_')
        D._INTEL_CACHE.clear()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_newest_complete_wins(self):
        plant(self.root, '20261024'); plant(self.root, '20261025')
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261025')
        self.assertEqual(r['status'], 'COMPLETE')
        self.assertEqual(r['skipped'], [])

    def test_no_receipt_is_passed_over_with_why(self):
        plant(self.root, '20261024'); plant(self.root, '20261025', receipt=False)
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261024')
        self.assertEqual([s['day'] for s in r['skipped']], ['20261025'])
        self.assertIn('receipt', r['skipped'][0]['why'])

    def test_failed_status_passed_over_partial_taken(self):
        plant(self.root, '20261023'); plant(self.root, '20261024', status='PARTIAL'); plant(self.root, '20261025', status='FAILED')
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261024')
        self.assertEqual(r['status'], 'PARTIAL')
        self.assertIn('FAILED', r['skipped'][0]['why'])

    def test_sha_mismatch_passed_over(self):
        plant(self.root, '20261024'); plant(self.root, '20261025', good_sha=False)
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261024')
        self.assertIn('sha16', r['skipped'][0]['why'])

    def test_content_unchanged(self):
        raw = plant(self.root, '20261025')
        r = D.intel(self.root)
        self.assertEqual(r['data'], json.loads(raw))
        self.assertEqual(r['sha16'], hashlib.sha256(raw).hexdigest()[:16])
        self.assertTrue(r['read_from'].endswith(os.path.join('day=20261025', 'INTEL_20261025.json')))

    def test_missing_folder_and_empty_folder_say_a_word(self):
        r = D.intel(os.path.join(self.root, 'nope'))
        self.assertEqual(r['word'], 'NO-FOLDER')
        r = D.intel(self.root)
        self.assertEqual(r['word'], 'NO-DAY')

    def test_other_names_ignored(self):
        plant(self.root, '20261024')
        os.makedirs(os.path.join(self.root, 'day=2026102'))
        os.makedirs(os.path.join(self.root, 'day=202610300'))           # nine digits sort above every real day
        os.makedirs(os.path.join(self.root, 'day=abcdefgh'))
        os.makedirs(os.path.join(self.root, 'day=20261099x'))
        open(os.path.join(self.root, 'day=20261030'), 'w').close()       # a file, not a folder
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261024')
        self.assertEqual(r['skipped'], [])                            # not day folders: never even looked at

    def test_day_inside_file_must_match_folder(self):
        plant(self.root, '20261024'); plant(self.root, '20261025', day_in_file='20261020')
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261024')
        self.assertIn('day', r['skipped'][0]['why'])

    def test_unreadable_json_passed_over(self):
        plant(self.root, '20261024')
        f = os.path.join(self.root, 'day=20261025'); os.makedirs(f)
        raw = b'{not json'
        open(os.path.join(f, 'INTEL_20261025.json'), 'wb').write(raw)
        json.dump({'status': 'COMPLETE', 'intel_sha16': hashlib.sha256(raw).hexdigest()[:16], 'version': 'intel_day_v3'}, open(os.path.join(f, 'RECEIPT_INTEL_20261025.json'), 'w'))
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261024')

    def test_receipt_without_file_passed_over(self):
        plant(self.root, '20261024'); plant(self.root, '20261025', file=False)
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261024')

    def test_new_day_seen_without_restart(self):
        plant(self.root, '20261024')
        self.assertEqual(D.intel(self.root)['day'], '20261024')
        plant(self.root, '20261025')
        self.assertEqual(D.intel(self.root)['day'], '20261025')

    def test_rewritten_file_seen(self):
        plant(self.root, '20261025')
        a = D.intel(self.root)['data']['sentence']
        d = json.loads(plant(self.root, '20261025', data={'day': 20261025, 'sentence': 'second edition, longer text'}))
        b = D.intel(self.root)['data']['sentence']
        self.assertNotEqual(a, b)
        self.assertEqual(b, d['sentence'])

    def test_history_is_the_last_14_good_days_oldest_first_values_as_stored(self):
        for i in range(1, 17):
            plant(self.root, '202610%02d' % i, data={'day': int('202610%02d' % i), 'sentence': 's',
                  'market': {'RET': {'value': i / 100.0, 'how': 'median'}, 'LIQ_LONG_H': {'value': [1.0] * 24, 'how': 'h'}},
                  'coins': {'BTC': {'VOL': {'value': float(i), 'unit': 'pct'}, 'LIQ_LONG_H': {'value': [2.0] * 24}}}})
        plant(self.root, '20261017', status='FAILED')                  # a bad day is left out of the lines
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261017' if False else '20261016')
        h = r['history']
        self.assertEqual(len(h), 14)
        self.assertEqual([x['day'] for x in h], ['202610%02d' % i for i in range(3, 17)])
        self.assertEqual(h[-1]['market']['RET'], 0.16)
        self.assertEqual(h[0]['coins']['BTC']['VOL'], 3.0)
        self.assertNotIn('LIQ_LONG_H', h[-1]['market'])
        self.assertNotIn('LIQ_LONG_H', h[-1]['coins']['BTC'])
        self.assertEqual(r['data']['market']['LIQ_LONG_H']['value'], [1.0] * 24)    # the newest file itself stays whole

    def test_history_skips_a_bad_middle_day_and_keeps_null(self):
        plant(self.root, '20261023'); plant(self.root, '20261024', status='FAILED'); plant(self.root, '20261025')
        r = D.intel(self.root)
        self.assertEqual([x['day'] for x in r['history']], ['20261023', '20261025'])
        self.assertIsNone(r['history'][0]['coins']['BTC']['RET'])      # a null stays null, never 0
        self.assertEqual(r['skipped'], [])                              # only days newer than the shown day are 'passed over'

    def test_wrong_version_passed_over(self):
        plant(self.root, '20261026'); plant(self.root, '20261027', version='intel_day_v2')
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261026')
        self.assertIn('version intel_day_v2', r['skipped'][0]['why'])

    def test_aside_folders_ignored(self):
        plant(self.root, '20261026')
        os.makedirs(os.path.join(self.root, 'day=20261027.aside_20261028T071957342724Z'))
        plant(self.root, '20261027')
        os.rename(os.path.join(self.root, 'day=20261027'), os.path.join(self.root, 'day=20261028.aside_x'))
        r = D.intel(self.root)
        self.assertEqual(r['day'], '20261026'); self.assertEqual(r['skipped'], [])
        self.assertEqual([x['day'] for x in r['history']], ['20261026'])

    def test_history_copies_plain_and_derived_scalars_unchanged(self):
        data = {'day': 20261027, 'market': {'RET': {'value': 0.0065, 'how': 'median'}, 'PRICE_BTC': 80868.5, 'VOL_LOW_COINS': 31,
                                            'QUADRANT_COUNTS': {'NEW_LONGS': 11}, 'TOP_UP': ['PEPE'], 'PATH_MEDIAN': [0.0, 0.1],
                                            'LIQ_LONG_H': {'value': [1.0] * 24, 'how': 'h'}},
                'coins': {'ZEC': {'RET': {'value': 0.062, 'unit': 'ratio'}, 'PRICE_H': {'value': [1.0] * 24}, 'verdict': 'text',
                                  'news': {'count': 3, 'items': []},
                                  'derived': {'VS_BTC': 0.053, 'QUADRANT': 'NEW_LONGS', 'FUND_STATE': 'BELOW_BASE', 'OI_USD': 617224814.3,
                                              'PATH': [0.0, 0.01], 'UNUSUAL': [{'reading': 'VOL'}], 'ACTIVITY': None}},
                          'BTC': {'RET': {'value': 0.0094}, 'derived': {'VS_BTC': None}}}}
        plant(self.root, '20261027', data=data)
        h = D.intel(self.root)['history'][-1]
        self.assertEqual(h['market'], {'RET': 0.0065, 'PRICE_BTC': 80868.5, 'VOL_LOW_COINS': 31})
        self.assertEqual(h['coins']['ZEC'], {'RET': 0.062, 'derived': {'VS_BTC': 0.053, 'QUADRANT': 'NEW_LONGS', 'FUND_STATE': 'BELOW_BASE',
                                                                       'OI_USD': 617224814.3, 'ACTIVITY': None}})
        self.assertEqual(h['coins']['BTC'], {'RET': 0.0094, 'derived': {'VS_BTC': None}})

    def test_setting_has_no_machine_default(self):   # v2 (UI2 V2.0, 30 Oct 2026): a portable home names no machine path in code
        self.assertEqual(D.INTEL_DAYS, os.environ.get('U2_INTEL_DAYS', ''))

    def test_dashboard_payload_carries_intel(self):
        old = D.INTEL_DAYS
        try:
            D.INTEL_DAYS = self.root; plant(self.root, '20261025')
            for k in ('recorder', 'live_layer', 'day_builds', 'machine'):
                setattr(D, k, (lambda: {'word': 'SKIP'}))
            out = D.dashboard({})
            self.assertEqual(out['intel']['day'], '20261025')
            self.assertEqual(out['_face_js'], '/static/dashboard.js')
        finally:
            D.INTEL_DAYS = old


if __name__ == '__main__':
    unittest.main(verbosity=1)
