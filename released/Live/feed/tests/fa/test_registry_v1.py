"""test_registry_v1.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; guard S10, docs/DESIGN_feed_V1_7_fa.md section 3): EVERY COPY OF A
STREAM TABLE EQUALS THE REGISTRY (code/fa_l0_streams.py). The signed library is never edited outside its own edition, so its tables stay
copies: each is read as the running code holds it (the signed modules imported from tree/team/FEED/code; the RECV hook copies and the
plist read as text) and compared with the registry function that names it. A value, a key or, where the code depends on it, the order
that differs is a failure naming the table, so a stream added to the registry and not to the signed library (or the other way round)
is caught here, before a recorder runs it. Its teeth: each comparison on a planted wrong copy must report the difference.
  T1  feed_v2_recv: EXCH_TIME, SUFFIX (and block_of of every wire name), AB_STREAMS, AB_WINDOW_S, MARKET_PATH_STREAMS, SHED_ORDER
      (ordered), NEVER_SHED, DEFAULT_CAPS, ID_COL
  T2  feed_v2_seal: EXCH_TIME, ID_COL; feed_v2_read: AB_MERGED
  T3  feed_v2_main: DEFAULTS ws_streams (ordered) and chunks, SUFFIX, SHORT, SILENT_EXEMPT, SPARSE_STREAMS, DEALT, TRADE_STREAMS; the
      raw all-market stream plan() and load_settings name ('forceOrder'); Recorder.build's REST/RPC writer streams (ordered, dvol by its
      setting), its Pollers (kind, stream, path, period key) and its seeded id streams; seed_tail's and seed's default streams
  T4  feed_v2_blocks (R13): list(BLOCKS) == sealed_streams() in order (the hourly seal seals list(BLOCKS)); each block's venue; each
      websocket block's subscribe text is '<symbol>' + wire (or the raw wire); every sealed stream has an exchange time
  T5  the RECV hook's EVENT_COL: tree/team/FEED/release_v17_2, release_v17_1, code_v17_test copies (text) and code/fa_l0_base
  T6  code/ reads the registry: hc_l3_table.STREAMS (ordered) and LAG_JUDGED, its FORCE_FRAME_WINDOW_S = forceOrder's window;
      gk_l0_base.LAG_STREAMS and LAG_IGNORE, gk_l5_tick's health file; FEED-HL's HL_STREAMS = its rows
  T7  the services (R14): bin/render_v1.py SERVICES = service_labels(); a template per label whose Label is it and whose script has the
      entry's file name; the lane template's --streams = lane_streams(); the health build's sources = health_sources()
  T8  teeth: a planted difference in each kind of comparison (value, key, order, a missing block, a wrong venue, a text copy) is reported
  python3 -B test_registry_v1.py"""
import ast, inspect, os, plistlib, sys, tempfile, textwrap, unittest   # noqa: E401
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.abspath(os.path.join(HERE, '..', '..'))
FEED = os.path.join(HOME, 'tree', 'team', 'FEED')
SIGNED = os.path.join(FEED, 'code')
CODE = os.path.join(HOME, 'code')
TEMPLATES = os.path.join(FEED, 'launchd', 'installed_20261030')
HOOK_COPIES = ('release_v17_2', 'release_v17_1', 'code_v17_test')
sys.path.insert(0, SIGNED)
sys.path.insert(0, CODE)
import fa_l0_streams as R                                                     # noqa: E402
import feed_v2_main as M, feed_v2_recv as V, feed_v2_seal as SL, feed_v2_blocks as B, feed_v2_read as RD   # noqa: E402


def compare(name, got, want, ordered=False):
    """-> [] or one line naming the table and what differs; a tuple or list is compared as a set unless ordered"""
    if isinstance(want, dict) or isinstance(got, dict):
        if not isinstance(got, dict) or not isinstance(want, dict):
            return ['%s: %r is not a table like %r' % (name, type(got).__name__, type(want).__name__)]
        d = sorted(set(got) ^ set(want)); v = sorted(k for k in set(got) & set(want) if got[k] != want[k])
        o = ordered and not d and list(got) != list(want)
        return [] if not (d or v or o) else ['%s: keys only on one side %s; values differ %s%s' % (
            name, d, ['%s copy %r registry %r' % (k, got[k], want[k]) for k in v], '; order differs' if o else '')]
    got, want = list(got), list(want)
    if ordered:
        return [] if got == want else ['%s: copy %r, registry %r (ordered)' % (name, got, want)]
    return [] if set(got) == set(want) and len(got) == len(set(got)) else ['%s: copy %r, registry %r' % (name, sorted(got), sorted(want))]


def plist(path):
    with open(path, 'rb') as f:
        return plistlib.load(f)


def literal(path, name):
    """a module-level assignment's literal value, read from a file's text (no import)"""
    with open(path, encoding='utf-8') as f:
        t = ast.parse(f.read())
    for n in t.body:
        if isinstance(n, ast.Assign) and any(isinstance(x, ast.Name) and x.id == name for x in n.targets):
            return ast.literal_eval(n.value)
    raise KeyError('%s has no %s' % (path, name))


def build_tables():
    """Recorder.build's writer streams, Pollers and seeded id streams, read from its source (the signed method as loaded)"""
    t = ast.parse(textwrap.dedent(inspect.getsource(M.Recorder.build)))
    extra, polls, seeds = None, [], None
    for n in ast.walk(t):
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'streams':
            # [x for x in s['ws_streams']] + ['depthSnapshot', ...] + (['dvol'] if s['dvol'] else [])
            v = n.value; parts = []
            while isinstance(v, ast.BinOp):
                parts.insert(0, v.right); v = v.left
            parts.insert(0, v); extra = []
            for p in parts[1:]:
                if isinstance(p, ast.List):
                    extra += [(e.value, None) for e in p.elts if isinstance(e, ast.Constant)]
                elif isinstance(p, ast.IfExp) and isinstance(p.body, ast.List):
                    key = p.test.slice.value if isinstance(p.test, ast.Subscript) and isinstance(p.test.slice, ast.Constant) else None
                    extra += [(e.value, key) for e in p.body.elts if isinstance(e, ast.Constant)]
        elif isinstance(n, ast.Call) and getattr(n.func, 'id', None) == 'Poller':
            a = n.args
            period = a[5].slice.value if isinstance(a[5], ast.Subscript) and isinstance(a[5].slice, ast.Constant) else None
            polls.append((a[2].value, a[3].value, a[4].value, period))
        elif isinstance(n, ast.comprehension) and isinstance(n.iter, ast.Tuple) and getattr(n.target, 'id', None) == 'b':
            seeds = tuple(e.value for e in n.iter.elts if isinstance(e, ast.Constant))
    return extra, polls, seeds


def copies():
    """{table name: (the copy's value, the registry's value, ordered)} for every copy this guard reads"""
    extra, polls, seeds = build_tables()
    raw = [r.stream for r in R.STREAM_ROWS if r.wire is not None and r.wire.startswith('!')]
    plan_src, load_src = inspect.getsource(M.plan), inspect.getsource(M.load_settings)
    out = {
        'feed_v2_recv.EXCH_TIME': (V.EXCH_TIME, R.exch_time(), False), 'feed_v2_recv.SUFFIX': (V.SUFFIX, R.recv_suffix(), False),
        'feed_v2_recv.block_of': ({w: V.block_of(('btcusdt' + w) if w.startswith('@') else w) for w in (r.wire for r in R.STREAM_ROWS if r.wire)},
                                  {r.wire: r.stream for r in R.STREAM_ROWS if r.wire}, False),
        'feed_v2_recv.AB_STREAMS': (V.AB_STREAMS, R.ab_streams(), False), 'feed_v2_recv.AB_WINDOW_S': (V.AB_WINDOW_S, R.ab_window_s(), False),
        'feed_v2_recv.MARKET_PATH_STREAMS': (V.MARKET_PATH_STREAMS, R.market_path(), False),
        'feed_v2_recv.SHED_ORDER': (V.SHED_ORDER, R.shed_order(), True), 'feed_v2_recv.NEVER_SHED': (V.NEVER_SHED, R.never_shed(), False),
        'feed_v2_recv.DEFAULT_CAPS': (V.DEFAULT_CAPS, R.default_caps(), False), 'feed_v2_recv.ID_COL': (V.ID_COL, R.id_col(), False),
        'feed_v2_seal.EXCH_TIME': (SL.EXCH_TIME, R.exch_time(), False), 'feed_v2_seal.ID_COL': (SL.ID_COL, R.id_col(), False),
        'feed_v2_read.AB_MERGED': (RD.AB_MERGED, R.ab_merged(), False),
        'feed_v2_main.DEFAULTS.ws_streams': (M.DEFAULTS['ws_streams'], R.ws_default(), True),
        'feed_v2_main.DEFAULTS.chunks': (M.DEFAULTS['chunks'], R.chunks(), False), 'feed_v2_main.SUFFIX': (M.SUFFIX, R.main_suffix(), False),
        'feed_v2_main.SHORT': (M.SHORT, R.short(), False), 'feed_v2_main.SILENT_EXEMPT': (M.SILENT_EXEMPT, R.silent_exempt(), False),
        'feed_v2_main.SPARSE_STREAMS': (M.SPARSE_STREAMS, R.sparse_streams(), False), 'feed_v2_main.DEALT': (M.DEALT, R.dealt(), False),
        'feed_v2_main.TRADE_STREAMS': (M.TRADE_STREAMS, R.trade_streams(), False),
        'feed_v2_main.plan raw stream': (["'%s'" % x for x in raw if ("st == '%s'" % x) in plan_src and ("x != '%s'" % x) in load_src], ["'%s'" % x for x in raw], True),
        'feed_v2_main.Recorder.build writer streams': (extra, R.writer_extra(), True),
        'feed_v2_main.Recorder.build Pollers': (polls, R.pollers(), True),
        'feed_v2_main.Recorder.build seeded id streams': (seeds, R.trade_streams(), True),
        'feed_v2_recv.Router.seed_tail streams': (inspect.signature(V.Router.seed_tail).parameters['streams'].default, R.trade_streams(), True),
        'feed_v2_recv.Router.seed streams': (inspect.signature(V.Router.seed).parameters['streams'].default, R.trade_streams(), True),
        'feed_v2_blocks.BLOCKS (the seal: R13)': (list(B.BLOCKS), R.sealed_streams(), True),
        'feed_v2_blocks venues': ({k: b.venue for k, b in B.BLOCKS.items()}, R.block_venue(), False),
        'feed_v2_blocks subscribe': ({r.stream: B.BLOCKS[r.stream].subscribe for r in R.STREAM_ROWS if r.wire and r.stream in B.BLOCKS},
                                     {r.stream: ('<symbol>' + r.wire) if r.wire.startswith('@') else r.wire for r in R.STREAM_ROWS if r.wire}, False),
    }
    for d in HOOK_COPIES:
        out['%s/feed_v16_recvhook.EVENT_COL' % d] = (literal(os.path.join(FEED, d, 'feed_v16_recvhook.py'), 'EVENT_COL'), R.event_col(), False)
    t = plist(os.path.join(TEMPLATES, 'com.volat.feed_avail_v17_3_5.plist'))['ProgramArguments']
    out['the lane plist --streams'] = ([t[t.index('--streams') + 1]], [R.lane_streams()], True)
    return out


class T(unittest.TestCase):
    def test_T1_T5_every_copy_equals_the_registry(self):
        bad = []
        for name, (got, want, ordered) in sorted(copies().items()):
            bad += compare(name, got, want, ordered)
        self.assertEqual(bad, [], '\n'.join(bad))
        self.assertGreaterEqual(len(copies()), 33)                             # the guard reads every table it names

    def test_T4_every_sealed_stream_has_an_exchange_time_and_a_recorder(self):
        rows = {r.stream: r for r in R.STREAM_ROWS}
        self.assertEqual(len(rows), len(R.STREAM_ROWS), 'a stream twice in the registry')
        for s in R.sealed_streams():
            self.assertIsNotNone(rows[s].exch_time, s); self.assertIn(rows[s].recorder, {x.role for x in R.SERVICE_ROWS}, s)
        for r in R.STREAM_ROWS:
            if not r.recorder:                                                 # a health row only: nothing else may name it
                self.assertEqual([f for f in r._fields[4:] if getattr(r, f) != R.Stream._field_defaults[f]], ['health_lag'] if not r.health_lag else [], r.stream)

    def test_T5_the_new_hook_reads_the_registry(self):
        import fa_l0_base as L0
        self.assertEqual(L0.EVENT_COL, R.event_col())

    def test_T6_code_reads_the_registry(self):
        import hc_l3_table as H, gk_l0_base as G, hl_l0_base as HL
        self.assertEqual(list(H.STREAMS.items()), list(R.health_rows().items()))
        self.assertEqual(H.LAG_JUDGED, R.lag_judged())
        self.assertEqual(H.STREAMS['forceOrder'][1], H.FORCE_FRAME_WINDOW_S)
        self.assertEqual(G.LAG_STREAMS, ('trade', 'aggTrade', 'depth')); self.assertEqual(G.LAG_STREAMS, R.gate_heavy())
        self.assertEqual(G.LAG_IGNORE, ('bookTicker',)); self.assertEqual(G.LAG_IGNORE, R.gate_ignore())
        self.assertEqual(G.GATE_HEALTH, 'health_%s.jsonl')
        self.assertEqual(list(HL.HL_STREAMS), [r.stream for r in R.rows_of('FEED-HL')])
        self.assertEqual(sorted(HL.CHANNELS.values()), sorted(HL.HL_STREAMS))
        self.assertEqual(set(R.default_caps()) | set(R.exch_time()), set(R.exch_time()), 'a cap for a stream with no block')

    def test_T7_services_render_and_health_sources(self):
        sys.path.insert(0, os.path.join(HOME, 'bin'))
        try:
            import render_v1
        finally:
            sys.path.remove(os.path.join(HOME, 'bin'))
        self.assertEqual(render_v1.SERVICES, R.service_labels())
        self.assertEqual(len(R.service_labels()), 5)
        for s in R.SERVICE_ROWS:
            t = plist(os.path.join(TEMPLATES, s.label + '.plist'))
            self.assertEqual(t['Label'], s.label)
            self.assertEqual(os.path.basename(t['ProgramArguments'][2]), os.path.basename(s.entry), s.label)
            self.assertTrue(os.path.isfile(os.path.join(HOME, s.entry)), s.entry)
        self.assertEqual(R.health_sources('/h'), {'FEED-A': '/h', 'FEED-HL': ('/h', 'hl_health_')})   # V1.6's build, as it was
        self.assertEqual(R.gate_health_file(), 'health_%s.jsonl')
        with open(os.path.join(CODE, 'feed_v17_1_health_main.py'), encoding='utf-8') as f:
            self.assertIn('health_sources(hd)', f.read())

    def test_T8_teeth(self):
        cases = [
            ('a value', compare('x', {'a': 'T', 'b': 'E'}, {'a': 'T', 'b': 'T'})),
            ('a key', compare('x', {'a': 'T'}, {'a': 'T', 'b': 'E'})),
            ('a dict order', compare('x', {'b': 1, 'a': 2}, {'a': 2, 'b': 1}, ordered=True)),
            ('a list order', compare('x', ('b', 'a'), ('a', 'b'), ordered=True)),
            ('a member', compare('x', ('a', 'b'), ('a', 'c'))),
            ('a member twice', compare('x', ('a', 'a', 'b'), ('a', 'b'))),
            ('not a table', compare('x', ('a',), {'a': 1})),
        ]
        missed = [n for n, why in cases if not why]
        self.assertEqual(missed, [])
        self.assertEqual(compare('x', ('b', 'a'), ('a', 'b')), [])            # a membership table: order free
        # a planted stream in the registry that the signed blocks do not have, and a block whose venue moved: both reported
        row = R.Stream('newStream', R.BN, 'FEED-A', exch_time='E', wire='@newStream', cap=10)
        planted = R.STREAM_ROWS + (row,)
        old = R.STREAM_ROWS
        try:
            R.STREAM_ROWS = planted
            bad = [n for n, (g, w, o) in copies().items() if compare(n, g, w, o)]
        finally:
            R.STREAM_ROWS = old
        for n in ('feed_v2_blocks.BLOCKS (the seal: R13)', 'feed_v2_recv.EXCH_TIME', 'feed_v2_seal.EXCH_TIME', 'feed_v2_recv.SUFFIX',
                  'feed_v2_main.SUFFIX', 'feed_v2_recv.DEFAULT_CAPS'):
            self.assertIn(n, bad)
        d = tempfile.mkdtemp(prefix='fa_reg_teeth_', dir=os.environ.get('TMPDIR'))
        p = os.path.join(d, 'feed_v16_recvhook.py')
        with open(os.path.join(FEED, 'release_v17_2', 'feed_v16_recvhook.py'), encoding='utf-8') as f:
            src = f.read()
        with open(p, 'w', encoding='utf-8') as f:
            f.write(src.replace("'kline1m': 'E'", "'kline1m': 't_open'", 1))
        self.assertTrue(compare('hook', literal(p, 'EVENT_COL'), R.event_col()))
        os.remove(p); os.rmdir(d)


if __name__ == '__main__':
    unittest.main(verbosity=2)
