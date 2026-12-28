#!/usr/bin/env python3
"""test_u2_settings_v2.py -- UI, 30 Oct 2026 (UI2 TOOL V2): v1 (28 Oct, 11 tests) + the optional keys and the CODE keys that may be
relative (= inside the home), so ui2_settings.json stays the one settings file per machine. The shipped-file test no longer asks for this Mac's paths (a
portable home): every required key absolute, nothing but the optional keys beside. Planted files, seconds.
Run: python3 -B test_u2_settings_v2.py [<path to u2_settings.py>]"""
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
        self.assertEqual(sorted(set(used) - set(S.OPTIONAL)), sorted(S.KEYS))
        for k in S.KEYS:
            self.assertTrue(os.path.isabs(env[k]), k)

    # ---- v2: the optional keys and the environment mode (ui2.sh)
    def test_optional_key_in_file_applied_not_checked_as_path(self):
        p = self.full(); p['U2_DISKS'] = 'the Mac=/,X=/x'; env = {}; used = S.load(self.plant(p), env)
        self.assertEqual(env['U2_DISKS'], 'the Mac=/,X=/x'); self.assertEqual(used['U2_DISKS'][1], 'file')

    def test_optional_key_absent_is_fine(self):
        env = {}; used = S.load(self.plant(self.full()), env)
        for k in S.OPTIONAL:
            self.assertNotIn(k, env)

    def test_optional_key_env_wins(self):
        p = self.full(); p['U2_FACES'] = 'news'; env = {'U2_FACES': 'dayone,news'}; S.load(self.plant(p), env)
        self.assertEqual(env['U2_FACES'], 'dayone,news')

    def test_unknown_key_still_refused_beside_optional(self):
        p = self.full(); p['U2_DISKS'] = 'a=/'; p['U2_NOPE'] = '/x'
        with self.assertRaises(S.SettingsRefused): S.load(self.plant(p), {})

    def test_home_key_relative_is_inside_the_home(self):
        p = self.full(); p['U2_LAB3_CODE'] = 'tree/team/LAB3/code'; env = {}; S.load(self.plant(p), env)
        self.assertEqual(env['U2_LAB3_CODE'], os.path.join(S.HOME, 'tree', 'team', 'LAB3', 'code'))

    def test_home_key_absolute_kept(self):
        env = {}; S.load(self.plant(self.full()), env)
        self.assertEqual(env['U2_LIVE_CODE'], '/abs/u2_live_code')

    def test_classpath_each_part_inside_the_home(self):
        p = self.full(); p['U2_LIVE_CLASSPATH'] = 'tree/a:/abs/b'; env = {}; S.load(self.plant(p), env)
        self.assertEqual(env['U2_LIVE_CLASSPATH'], '%s:/abs/b' % os.path.join(S.HOME, 'tree', 'a'))

    def test_data_key_relative_refused_even_beside_home_keys(self):
        p = self.full(); p['U2_LAB3_CODE'] = 'tree/x'; p['U2_LIVE_STATE'] = 'state'
        with self.assertRaises(S.SettingsRefused) as c: S.load(self.plant(p), {})
        self.assertIn('U2_LIVE_STATE', str(c.exception))

    def test_empty_value_refused(self):
        p = self.full(); p['U2_FEED_CODE'] = ''
        with self.assertRaises(S.SettingsRefused): S.load(self.plant(p), {})


if __name__ == '__main__':
    unittest.main(verbosity=1)
