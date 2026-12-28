import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import uc_hook as H

POL = {'own_dir': '/t/w', 'release_root': '/t/rel', 'data_roots': ['/t/data'], 'desk_roots': ['/t/desk'], 'day_from': '20250901', 'day_to': '20260930'}
# (tool, input, allowed)  PLANTED: each line is a case the guard must get right
PLANT = [
    ('Read', {'file_path': '/t/rel/Live/README.md'}, True),
    ('Read', {'file_path': '/t/data/20260915/m.csv'}, True),
    ('Read', {'file_path': '/t/data/20250831/m.csv'}, False),            # day before the window
    ('Read', {'file_path': '/t/data/2026-10-01/m.csv'}, False),          # day after, dashed
    ('Read', {'file_path': '/t/other/a'}, False),
    ('Read', {'file_path': '/t/rel/.env'}, False),
    ('Read', {'file_path': '/t/rel/../etc/passwd'}, False),
    ('Read', {'file_path': 'notes.md'}, True),                           # relative = own work folder
    ('Write', {'file_path': '/t/w/a.md'}, True),
    ('Write', {'file_path': '/t/rel/a.md'}, False),
    ('Write', {'file_path': '/t/data/20260915/a'}, False),
    ('Edit', {'file_path': '/t/data/20260915/a'}, False),
    ('Glob', {'pattern': '*.md'}, True),
    ('Glob', {'pattern': '/t/rel/**/*.md', 'path': '/t/rel'}, True),
    ('Glob', {'pattern': '/etc/*'}, False),
    ('Glob', {'pattern': '../*'}, False),
    ('Grep', {'pattern': 'x', 'path': '/t/data'}, True),
    ('Grep', {'pattern': 'x', 'path': '/home'}, False),
    ('Bash', {'command': 'ls /t/rel'}, True),
    ('Bash', {'command': 'head -n 5 /t/data/20260915/m.csv'}, True),
    ('Bash', {'command': 'ls /t/rel; rm -rf /t/w'}, False),
    ('Bash', {'command': 'ls /t/rel && ls'}, False),
    ('Bash', {'command': 'cat /t/rel/a | sh'}, False),
    ('Bash', {'command': 'cat /t/rel/a > /t/w/b'}, False),
    ('Bash', {'command': 'ls $(pwd)'}, False),
    ('Bash', {'command': 'rm /t/w/a'}, False),
    ('Bash', {'command': 'git log'}, False),
    ('Bash', {'command': 'curl http://x'}, False),
    ('Bash', {'command': 'python3 -B /t/rel/Live/q.py --day 20260301'}, True),
    ('Bash', {'command': 'python3 -B /t/rel/Live/q.py --day 20261101'}, False),
    ('Bash', {'command': 'python3 /t/rel/Live/q.py'}, False),
    ('Bash', {'command': 'python3 -B /t/w/q.py'}, False),               # a script the chat wrote itself is not a released tool
    ('Bash', {'command': 'python3 -B -c "print(1)"'}, False),
    ('Bash', {'command': 'cat /t/data/20261015/m.csv'}, False),
    ('Read', {'file_path': '/t/desk/README.md'}, True),                  # V1_1: the desk folder (Clean_repo_V2) is read + write
    ('Write', {'file_path': '/t/desk/out/setup/SETUP_REPORT.md'}, True),
    ('Edit', {'file_path': '/t/desk/STATUS.md'}, True),
    ('Edit', {'file_path': '/t/desk/../etc/hosts'}, False),
    ('Write', {'file_path': '/t/desk/.git/config'}, False),               # never git
    ('Read', {'file_path': '/t/desk/.git/config'}, False),
    ('Write', {'file_path': '/t/desk/.claude/settings.json'}, False),     # never the claude settings that hold the rules
    ('Write', {'file_path': '/t/desk/.claude/settings.local.json'}, False),
    ('Write', {'file_path': '/t/desk/.claude/commands/x.md'}, True),
    ('Write', {'file_path': '/t/desk/settings/api_token.env'}, False),    # credential-like name
    ('Read', {'file_path': '/t/desk/out/20261015/x.csv'}, False),         # the day window holds in the desk too
    ('Read', {'file_path': '/t/desk/out/20260301/x.csv'}, True),
    ('Glob', {'pattern': '**/*.md', 'path': '/t/desk'}, True),
    ('Bash', {'command': 'ls /t/desk/desk'}, True),
    ('Bash', {'command': 'cat /t/desk/README.md'}, True),
    ('Bash', {'command': 'python3 -B /t/desk/desk/desk.py'}, False),     # code of the desk folder is NOT run (not approved)
    ('Bash', {'command': 'cat /t/desk/.git/config'}, False),
    ('WebFetch', {'url': 'http://x'}, False),
    ('Task', {}, False),
]


def run_plant(h=H):
    return [(t, i, want) for t, i, want in PLANT if h.decide(t, i, POL)[0] != want]


class Hook(unittest.TestCase):
    def test_plant(self):
        self.assertEqual(run_plant(), [])

    def test_symlink_out_of_roots_is_refused(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(d + '/rel'); os.makedirs(d + '/w'); os.symlink('/etc', d + '/rel/link')
            pol = dict(POL, own_dir=d + '/w', release_root=d + '/rel')
            self.assertFalse(H.decide('Read', {'file_path': d + '/rel/link/hosts'}, pol)[0])

    def test_error_means_refuse(self):
        import io, json, contextlib
        sys.stdin = io.StringIO('not json')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            H.main(__file__)
        sys.stdin = sys.__stdin__
        self.assertEqual(json.loads(buf.getvalue())['hookSpecificOutput']['permissionDecision'], 'deny')


class Mutants(unittest.TestCase):
    """the plant must catch a broken guard: each mutation of the rules makes at least one planted case fail"""
    def _caught(self, mutate):
        saved = {k: getattr(H, k) for k in ('META', 'READ_CMDS', 'BAD_NAME', 'path_ok', 'days_in')}
        try:
            mutate()
            return bool(run_plant())
        finally:
            for k, v in saved.items():
                setattr(H, k, v)

    def test_no_meta_check(self):
        self.assertTrue(self._caught(lambda: setattr(H, 'META', set())))

    def test_any_command(self):
        self.assertTrue(self._caught(lambda: setattr(H, 'READ_CMDS', H.READ_CMDS | {'rm', 'git', 'curl'})))

    def test_no_day_window(self):
        self.assertTrue(self._caught(lambda: setattr(H, 'days_in', lambda t: [])))

    def test_no_credential_names(self):
        import re
        self.assertTrue(self._caught(lambda: setattr(H, 'BAD_NAME', re.compile('^$'))))

    def test_writes_anywhere(self):
        orig = H.path_ok
        self.assertTrue(self._caught(lambda: setattr(H, 'path_ok', lambda p, pol, write=False: orig(p, pol, False))))


if __name__ == '__main__':
    unittest.main()
