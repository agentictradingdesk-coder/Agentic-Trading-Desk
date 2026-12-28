#!/usr/bin/env python3
"""test_u2_settings_v1.py -- UI, 28 Oct 2026: unit tests of code/u2_settings.py (the one settings loader). Planted files, seconds.
Run: python3 -B test_u2_settings_v1.py [<path to u2_settings.py>]"""
import importlib.util, json, os, shutil, sys, tempfile, unittest
PATH = sys.argv.pop(1) if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'code', 'u2_settings.py')
spec = importlib.util.spec_from_file_location('s_under_test', PATH); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)


class Settings(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def plant(self, paths, extra=None):
        p = os.path.join(self.d, 's.json'); body = {'version': 1, 'paths': paths}; body.update(extra or {})
        json.dump(body, open(p, 'w')); return p

    def full(self):
        return {k: '/abs/%s' % k.lower() for k in S.KEYS}

    def test_every_key_applied_from_file(self):
        env = {}; used = S.load(self.plant(self.full()), env)
        for k in S.KEYS:
            self.assertEqual(env[k], '/abs/%s' % k.lower()); self.assertEqual(used[k][1], 'file')
        self.assertTrue(env['U2_SETTINGS_FILE'].endswith('s.json'))

    def test_environment_wins(self):
        env = {'U2_LAB_DAYS': '/planted/lab_days'}; used = S.load(self.plant(self.full()), env)
        self.assertEqual(env['U2_LAB_DAYS'], '/planted/lab_days'); self.assertEqual(used['U2_LAB_DAYS'][1], 'env')

    def test_empty_environment_value_does_not_win(self):
        env = {'U2_LAB_DAYS': ''}; S.load(self.plant(self.full()), env)
        self.assertEqual(env['U2_LAB_DAYS'], '/abs/u2_lab_days')

    def test_unknown_key_refused(self):
        p = self.full(); p['U2_TYPO'] = '/x'
        with self.assertRaises(S.SettingsRefused) as c: S.load(self.plant(p), {})
        self.assertIn('SETTINGS_UNKNOWN_KEY U2_TYPO', str(c.exception))

    def test_missing_key_refused(self):
        p = self.full(); del p['U2_INTEL_DAYS']
        with self.assertRaises(S.SettingsRefused) as c: S.load(self.plant(p), {})
        self.assertIn('SETTINGS_MISSING_KEY U2_INTEL_DAYS', str(c.exception))

    def test_relative_path_refused(self):
        p = self.full(); p['U2_LAB_DAYS'] = 'volat_store/lab_days'
        with self.assertRaises(S.SettingsRefused) as c: S.load(self.plant(p), {})
        self.assertIn('SETTINGS_NOT_ABSOLUTE U2_LAB_DAYS', str(c.exception))

    def test_non_string_refused(self):
        p = self.full(); p['U2_LAB_DAYS'] = 5
        with self.assertRaises(S.SettingsRefused): S.load(self.plant(p), {})

    def test_unreadable_and_no_paths_refused(self):
        with self.assertRaises(S.SettingsRefused) as c: S.load(os.path.join(self.d, 'none.json'), {})
        self.assertIn('SETTINGS_UNREADABLE', str(c.exception))
        open(os.path.join(self.d, 'bad.json'), 'w').write('{"version": 1}')
        with self.assertRaises(S.SettingsRefused) as c: S.load(os.path.join(self.d, 'bad.json'), {})
        self.assertIn('SETTINGS_NO_PATHS', str(c.exception))

    def test_nothing_applied_on_refusal(self):
        p = self.full(); p['U2_TYPO'] = '/x'; env = {}
        with self.assertRaises(S.SettingsRefused): S.load(self.plant(p), env)
        self.assertEqual(env, {})

    def test_shipped_file_is_valid_and_complete(self):
        f = os.path.join(os.path.dirname(os.path.abspath(PATH)), '..', 'settings', 'ui2_settings.json')
        env = {}; used = S.load(f, env)
        self.assertEqual(sorted(used), sorted(S.KEYS))
        for k in S.KEYS:
            self.assertTrue(env[k].startswith('${HOME_DIR}/'), k)

    def test_settings_file_named_by_environment(self):
        p = self.plant(self.full()); env = {'U2_SETTINGS': p}; S.load(None, env)
        self.assertEqual(env['U2_SETTINGS_FILE'], os.path.abspath(p))


if __name__ == '__main__':
    unittest.main(verbosity=1)
