import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import uc_events, uc_guard, uc_policy, uc_settings, uc_store

HERE = os.path.dirname(os.path.abspath(__file__))
S = uc_settings.load(os.path.join(HERE, '..', 'settings', 'uc_settings.json'))


class Settings(unittest.TestCase):
    def test_desk_roots_and_plugin_dirs_are_absolute_lists(self):
        for k in ('desk_roots', 'plugin_dirs'):
            with self.assertRaisesRegex(ValueError, k):
                uc_settings.load(self._w(dict(S, **{k: ['relative/path']})))
            with self.assertRaisesRegex(ValueError, 'must be list'):
                uc_settings.load(self._w(dict(S, **{k: '/abs'})))
        self.assertEqual(S['desk_roots'], ['${HOME_DIR}/Documents/Clean_repo_V2'])
        self.assertEqual(S['plugin_dirs'], ['${HOME_DIR}/Documents/Clean_repo_V2/plugin'])

    def _w(self, d):
        p = tempfile.mktemp(suffix='.json')
        with open(p, 'w') as f:
            json.dump(d, f)
        return p

    def test_unknown_key_refused(self):
        with self.assertRaisesRegex(ValueError, 'unknown key'):
            uc_settings.load(self._w(dict(S, extra=1)))

    def test_missing_key_refused(self):
        d = dict(S); del d['port']
        with self.assertRaisesRegex(ValueError, "missing key 'port'"):
            uc_settings.load(self._w(d))

    def test_wrong_type_refused(self):
        with self.assertRaisesRegex(ValueError, 'must be int'):
            uc_settings.load(self._w(dict(S, port='8764')))

    def test_window_order(self):
        with self.assertRaisesRegex(ValueError, 'after'):
            uc_settings.load(self._w(dict(S, day_from='20261001')))


class Policy(unittest.TestCase):
    def test_argv_first_turn(self):
        a = uc_policy.argv(S, '/c', '-evil prompt', 'sid', False, '/s.json')
        self.assertEqual(a[a.index('--session-id') + 1], 'sid'); self.assertNotIn('--resume', a)
        self.assertEqual(a[-2:], ['--', '-evil prompt'])               # a prompt can never become a flag
        self.assertEqual(a[a.index('--tools') + 1], 'Read,Glob,Grep,Write,Edit,Bash')
        self.assertEqual(a[a.index('--permission-mode') + 1], 'dontAsk')
        self.assertIn('--strict-mcp-config', a); self.assertNotIn('--bare', a)                # --bare would skip the hook
        self.assertEqual(a[a.index('--setting-sources') + 1], '')

    def test_argv_names_every_plugin_dir_and_the_desk(self):
        s = dict(S, plugin_dirs=['/p/one', '/p/two'], desk_roots=['/d/desk'])
        a = uc_policy.argv(s, '/c', 'p', 'sid', False, '/s.json')
        self.assertEqual([a[i + 1] for i, x in enumerate(a) if x == '--plugin-dir'], ['/p/one', '/p/two'])
        self.assertIn('/d/desk', a[a.index('--append-system-prompt') + 1])
        self.assertEqual(uc_policy.policy(s, '/w')['desk_roots'], ['/d/desk'])
        self.assertNotIn('--plugin-dir', uc_policy.argv(dict(s, plugin_dirs=[]), '/c', 'p', 'sid', False, '/s.json'))

    def test_argv_later_turn_resumes(self):
        a = uc_policy.argv(S, '/c', 'p', 'sid', True, '/s.json')
        self.assertEqual(a[a.index('--resume') + 1], 'sid'); self.assertNotIn('--session-id', a)

    def test_env_drops_keys(self):
        e = uc_policy.env({'PATH': '/bin', 'ANTHROPIC_API_KEY': 'k', 'ANTHROPIC_BASE_URL': 'u', 'CLAUDE_CODE_USE_BEDROCK': '1', 'FOO_API_KEY': 'x', 'HOME': '/h'})
        self.assertEqual(sorted(e), ['HOME', 'PATH'])

    def test_hook_matcher_covers_every_tool_that_could_act(self):
        m = uc_policy.claude_settings('x')['hooks']['PreToolUse'][0]['matcher'].split('|')
        for t in ('Bash', 'Read', 'Glob', 'Grep', 'Write', 'Edit', 'NotebookEdit', 'WebFetch', 'WebSearch', 'Task'):
            self.assertIn(t, m)


class Events(unittest.TestCase):
    def test_lines(self):
        P = uc_events.parse
        self.assertEqual(P('{"type":"system","subtype":"init"}'), [{'k': 'start'}])
        self.assertEqual(P('{"type":"stream_event","event":{"delta":{"type":"text_delta","text":"Hi"}}}'), [{'k': 'text', 't': 'Hi'}])
        self.assertEqual(P('{"type":"stream_event","event":{"delta":{"type":"input_json_delta"}}}'), [])
        self.assertEqual(P('{"type":"assistant","message":{"content":[{"type":"tool_use","id":"a","name":"Bash","input":{"command":"ls /x"}}]}}'),
                         [{'k': 'tool', 'id': 'a', 'name': 'Bash', 'line': 'Ran ls /x'}])
        self.assertEqual(P('{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"a","is_error":true}]}}'), [{'k': 'tool_done', 'id': 'a', 'ok': False}])
        self.assertEqual(P('{"type":"result","is_error":true,"result":"Not logged in"}'), [{'k': 'error', 't': 'Not logged in'}])
        self.assertEqual(P('not json'), []); self.assertEqual(P('[1]'), []); self.assertEqual(P('{"type":"rate_limit_event"}'), [])

    def test_login_hint_names_the_command(self):
        for t in ('Not logged in · Please run /login', 'Invalid API key · Please run /login', 'please login first'):
            h = uc_events.friendly(t, '/Apps/My Claude/claude')
            self.assertIn("'/Apps/My Claude/claude'", h); self.assertIn('/login', h); self.assertNotIn('exit', h)
        self.assertEqual(uc_events.friendly('Rate limited', '/c'), 'Rate limited')

    def test_long_tool_line_is_cut(self):
        self.assertLessEqual(len(uc_events.tool_line('Bash', {'command': 'x' * 999})), 160)


class Port(unittest.TestCase):
    def test_port_zero_means_any_free_port_never_the_live_one(self):   # job 20269537: the tests bound 8764, the live runner's port
        import uc_runner
        with tempfile.TemporaryDirectory() as w:
            s = dict(S, work_root=w)
            self.assertEqual(uc_runner.Runner(s, 't', port=0).port, 0)
            self.assertEqual(uc_runner.Runner(s, 't').port, S['port'])
            self.assertEqual(uc_runner.Runner(s, 't', port=9).port, 9)


class Store(unittest.TestCase):
    def test_session_id_is_a_uuid(self):  # claude refuses any other form: 'Invalid session ID. Must be a valid UUID.'
        import uuid
        with tempfile.TemporaryDirectory() as w:
            cid = uc_store.new_chat(w)
            sid = uc_store.load_meta(w, cid)['session']
            self.assertEqual(str(uuid.UUID(sid)), sid)
    def test_chat_life(self):
        with tempfile.TemporaryDirectory() as w:
            a = uc_store.new_chat(w); b = uc_store.new_chat(w)
            self.assertTrue(uc_store.valid(a)); self.assertTrue(os.path.isdir(os.path.join(w, 'chats', a, 'work')))
            self.assertEqual([uc_store.append(w, a, {'k': 'text', 't': str(i)}) for i in range(3)], [1, 2, 3])
            self.assertEqual([e['n'] for e in uc_store.events(w, a, since=1)], [2, 3])
            m = uc_store.load_meta(w, a); m['updated'] += 100; m['title'] = 'first'; uc_store.save_meta(w, a, m)
            self.assertEqual([r['id'] for r in uc_store.list_chats(w, 8)], [a, b])
            self.assertEqual(len(uc_store.list_chats(w, 1)), 1)
            self.assertEqual(uc_store.list_chats(w, 8)[1]['title'], 'New chat')

    def test_half_written_last_line_is_skipped(self):
        with tempfile.TemporaryDirectory() as w:
            a = uc_store.new_chat(w); uc_store.append(w, a, {'k': 'text'})
            with open(os.path.join(w, 'chats', a, 'events.jsonl'), 'a') as f:
                f.write('{"k": "te')
            self.assertEqual(len(uc_store.events(w, a)), 1)

    def test_ids_cannot_escape(self):
        for bad in ('', '..', '../x', 'c1', 'c20261104000000zzzz', None):
            self.assertFalse(uc_store.valid(bad))


class Guard(unittest.TestCase):
    def test_allowed(self):
        U = 'http://127.0.0.1:8762'
        A = lambda m, h: uc_guard.allowed(m, h, 8764, U, 't')[0]
        self.assertTrue(A('GET', {'Host': '127.0.0.1:8764'}))
        self.assertTrue(A('POST', {'Host': '127.0.0.1:8764', 'Origin': U}))
        self.assertFalse(A('POST', {'Host': '127.0.0.1:8764'}))                           # a POST without Origin
        self.assertFalse(A('POST', {'Host': '127.0.0.1:8764', 'Origin': 'http://evil.example'}))
        self.assertFalse(A('GET', {'Host': '127.0.0.1:8764', 'Origin': 'http://127.0.0.1:8762.evil.example'}))
        self.assertFalse(A('GET', {'Host': 'evil.example:8764'}))                         # DNS rebinding
        self.assertFalse(A('GET', {'Host': '127.0.0.1:9999'}))

    def test_token(self):
        self.assertTrue(uc_guard.has_token({'X-UC-Token': 'abc'}, 'abc'))
        self.assertFalse(uc_guard.has_token({'X-UC-Token': 'abd'}, 'abc')); self.assertFalse(uc_guard.has_token({}, 'abc')); self.assertFalse(uc_guard.has_token({'X-UC-Token': ''}, ''))

    def test_api_key_refused(self):
        self.assertEqual(uc_guard.refuse_if_api_key({'PATH': '/bin'}), '')
        for k in ('ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN'):
            self.assertIn(k, uc_guard.refuse_if_api_key({k: 'x'}))


if __name__ == '__main__':
    unittest.main()
