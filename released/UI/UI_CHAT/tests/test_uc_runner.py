import json, os, sys, tempfile, threading, time, unittest, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import uc_runner, uc_settings

HERE = os.path.dirname(os.path.abspath(__file__))
FAKE = os.path.join(HERE, 'fake_claude.py')
ORIGIN = 'http://127.0.0.1:8762'
TOKEN = 'tok123'


class RunnerE2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = cls.tmp.name
        for d in ('rel', 'data/20260915', 'work', 'desk'):
            os.makedirs(os.path.join(t, d))
        s = uc_settings.load(os.path.join(HERE, '..', 'settings', 'uc_settings.json'))
        s.update(claude_glob=FAKE, release_root=os.path.join(t, 'rel'), data_roots=[os.path.join(t, 'data')], work_root=os.path.join(t, 'work'), turn_max_s=20,
                 desk_roots=[os.path.join(t, 'desk')], plugin_dirs=[os.path.join(t, 'desk', 'plugin')])
        cls.s = s
        cls.R, cls.srv = uc_runner.make_server(s, TOKEN, port=0)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = 'http://127.0.0.1:%d' % cls.R.port

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close(); cls.tmp.cleanup()

    def call(self, method, path, body=None, token=TOKEN, origin=ORIGIN):
        h = {'Origin': origin} if origin else {}
        if token:
            h['X-UC-Token'] = token
        req = urllib.request.Request(self.base + path, data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def ask(self, text, chat=''):
        code, r = self.call('POST', '/send', {'chat': chat, 'text': text}); self.assertEqual(code, 200, r)
        cid = r['chat']
        for _ in range(100):
            time.sleep(0.1)
            _, c = self.call('GET', '/chat/' + cid)
            if not c['busy'] and c['events'] and c['events'][-1]['k'] in ('done', 'error'):
                return cid, c
        self.fail('no end: %s' % c)

    def test_state_without_token(self):
        code, r = self.call('GET', '/state', token='')
        self.assertEqual((code, r['ok'], r['claude']), (200, True, True))
        self.assertEqual((r['model'], r['day_from'], r['day_to']), (self.s['model'], '20250901', '20260930'))

    def test_answer_streams_into_saved_events(self):
        cid, c = self.ask('hello')
        self.assertEqual([e['k'] for e in c['events']], ['user', 'start', 'text', 'tool', 'tool_done', 'text', 'done'])
        self.assertEqual(c['events'][-1]['text'], 'Hello')
        self.assertEqual([e['n'] for e in c['events']], list(range(1, 8)))
        self.assertEqual(c['meta']['title'], 'hello'); self.assertEqual(c['meta']['turns'], 1)

    def test_second_turn_resumes_the_session(self):
        cid, _ = self.ask('hello')
        _, c = self.ask('FLAGS', cid)
        self.assertEqual(c['events'][-1]['text'], 'resume tools=Read,Glob,Grep,Write,Edit,Bash')
        cid2, c2 = self.ask('FLAGS')
        self.assertTrue(c2['events'][-1]['text'].startswith('new '))

    def test_not_logged_in_is_an_error_event_not_a_crash(self):
        _, c = self.ask('NOLOGIN')
        self.assertEqual(c['events'][-1]['k'], 'error'); self.assertIn('not logged in', c['events'][-1]['t'].lower())
        self.assertIn(FAKE, c['events'][-1]['t']); self.assertIn('/login', c['events'][-1]['t'])          # the exact command, never only 'exit 1'
        self.assertEqual(c['meta']['turns'], 0)

    def test_not_logged_in_on_stderr_gets_the_same_hint(self):
        _, c = self.ask('NOLOGIN_ERR')
        self.assertIn('/login', c['events'][-1]['t']); self.assertNotIn('exit', c['events'][-1]['t'])

    def test_a_retry_after_a_failed_first_turn_does_not_reuse_the_session_id(self):   # live 4 Nov: 'Session ID ... is already in use.'
        cid, c = self.ask('NOLOGIN')
        self.assertEqual(c['events'][-1]['k'], 'error')
        _, c = self.ask('hello', cid)
        self.assertEqual(c['events'][-1]['k'], 'done', c['events'][-1]); self.assertEqual(c['events'][-1]['text'], 'Hello')
        _, c = self.ask('FLAGS', cid)
        self.assertTrue(c['events'][-1]['text'].startswith('resume '))                # after a good turn the session is resumed

    def test_a_crash_shows_its_last_stderr_line(self):
        _, c = self.ask('CRASH')
        self.assertIn('exit 2', c['events'][-1]['t']); self.assertIn('boom happened', c['events'][-1]['t'])

    def test_desk_folder_is_writable_through_the_real_hook(self):
        t = self.tmp.name
        for tool, path, want in (('Write', '/desk/out/a.md', 'allow'), ('Edit', '/desk/STATUS.md', 'allow'), ('Write', '/desk/.git/x', 'deny'), ('Write', '/rel/a.md', 'deny')):
            _, c = self.ask('HOOK %s %s' % (tool, json.dumps({'file_path': t + path})))
            self.assertEqual(c['events'][-1]['text'], want, path)

    def test_stop(self):
        code, r = self.call('POST', '/send', {'text': 'SLOW'}); cid = r['chat']
        time.sleep(0.6)
        self.assertEqual(self.call('POST', '/send', {'chat': cid, 'text': 'x'})[0], 409)          # still answering
        self.assertTrue(self.call('POST', '/stop/' + cid)[1]['stopped'])
        for _ in range(50):
            time.sleep(0.1)
            if not self.call('GET', '/chat/' + cid)[1]['busy']:
                break
        self.assertEqual(self.call('GET', '/chat/' + cid)[1]['events'][-1]['k'], 'error')

    def test_hook_runs_the_way_claude_runs_it(self):
        t = self.tmp.name
        _, c = self.ask('HOOK Read ' + json.dumps({'file_path': t + '/data/20260915/a'}))
        self.assertEqual(c['events'][-1]['text'], 'allow')
        _, c = self.ask('HOOK Read ' + json.dumps({'file_path': t + '/data/20261015/a'}))
        self.assertEqual(c['events'][-1]['text'], 'deny')
        _, c = self.ask('HOOK Bash ' + json.dumps({'command': 'rm -rf /'}))
        self.assertEqual(c['events'][-1]['text'], 'deny')

    def test_door_is_shut_without_token_origin_or_host(self):
        self.assertEqual(self.call('GET', '/chats', token='')[0], 403)
        self.assertEqual(self.call('GET', '/chats', token='wrong')[0], 403)
        self.assertEqual(self.call('POST', '/send', {'text': 'x'}, origin='http://evil.example')[0], 403)
        self.assertEqual(self.call('POST', '/send', {'text': 'x'}, origin=None)[0], 403)
        req = urllib.request.Request(self.base + '/chats', headers={'Host': 'evil.example', 'X-UC-Token': TOKEN})
        with self.assertRaises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(req)
        self.assertEqual(e.exception.code, 403)

    def test_bad_inputs(self):
        self.assertEqual(self.call('POST', '/send', {'chat': '../x', 'text': 'x'})[0], 400)
        self.assertEqual(self.call('POST', '/send', {'text': '  '})[0], 400)
        self.assertEqual(self.call('GET', '/chat/..%2Fx')[0], 404)

    def test_chat_list_and_sse(self):
        cid, _ = self.ask('hello')
        self.assertIn(cid, [c['id'] for c in self.call('GET', '/chats')[1]['chats']])
        req = urllib.request.Request(self.base + '/events/%s?since=5' % cid, headers={'Origin': ORIGIN, 'X-UC-Token': TOKEN})
        with urllib.request.urlopen(req, timeout=10) as r:
            lines = [l for l in r.read().decode().splitlines() if l.startswith('data: ')]
        self.assertEqual([json.loads(l[6:])['n'] for l in lines], [6, 7])

    def test_cors_preflight_only_for_our_origin(self):
        req = urllib.request.Request(self.base + '/send', headers={'Origin': ORIGIN}, method='OPTIONS')
        with urllib.request.urlopen(req) as r:
            self.assertEqual(r.headers['Access-Control-Allow-Origin'], ORIGIN)
        req = urllib.request.Request(self.base + '/send', headers={'Origin': 'http://evil.example'}, method='OPTIONS')
        with self.assertRaises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(req)
        self.assertEqual(e.exception.code, 403); self.assertIsNone(e.exception.headers['Access-Control-Allow-Origin'])


if __name__ == '__main__':
    unittest.main()
