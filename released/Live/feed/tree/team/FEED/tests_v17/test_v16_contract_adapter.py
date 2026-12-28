"""T46 consumer contract, adapter half (FEED_SCOPE_ARCH_V1_7 s3.3, N01; diff-only close 26 Oct 12:30Z): every read_hour call in the
BUILD TEST adapter must bind to the ONE reader signature of feed_v16_read. Both files are read as text (AST), nothing is imported, so the
test is stdlib only and runs anywhere. BUILD_ADAPTER overrides the adapter path (default team/BUILD/build_v1/build_feed_adapter.py)."""
import ast, inspect, os, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
READER = os.path.join(HERE, '..', 'code_v17_test', 'feed_v16_read.py')
ADAPTER = os.environ.get('BUILD_ADAPTER', os.path.join(HERE, '..', '..', 'BUILD', 'build_v1', 'build_feed_adapter.py'))
WANT = ['root', 'hour', 'stream', 'coins', 'columns', 'mode', 'cutoff_ns', 'grade', 'window']


def reader_signature(path):
    for n in ast.walk(ast.parse(open(path).read())):
        if isinstance(n, ast.FunctionDef) and n.name == 'read_hour':
            a = n.args
            if a.vararg or a.kwarg or a.kwonlyargs or a.posonlyargs:
                raise AssertionError('read_hour must have plain parameters only')
            names = [x.arg for x in a.args]
            first_default = len(names) - len(a.defaults)
            P = inspect.Parameter
            return inspect.Signature([P(x, P.POSITIONAL_OR_KEYWORD, default=(None if i >= first_default else P.empty))
                                      for i, x in enumerate(names)])
    raise AssertionError('no read_hour in ' + path)


def read_hour_calls(path):
    """(line, number of positional args, keyword names) of every call whose function is named read_hour."""
    out = []
    for n in ast.walk(ast.parse(open(path).read())):
        if isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else None
            if name == 'read_hour':
                if any(isinstance(x, ast.Starred) for x in n.args) or any(k.arg is None for k in n.keywords):
                    raise AssertionError('line %d: *args / **kwargs call cannot be checked' % n.lineno)
                out.append((n.lineno, len(n.args), [k.arg for k in n.keywords]))
    return out


def binds(sig, npos, kws):
    try:
        sig.bind(*range(npos), **{k: 0 for k in kws}); return True
    except TypeError:
        return False


class AdapterContract(unittest.TestCase):
    def setUp(self):
        self.sig = reader_signature(READER)

    def test_reader_signature_is_the_published_one(self):
        self.assertEqual(list(self.sig.parameters), WANT)

    def test_every_adapter_call_binds(self):
        self.assertTrue(os.path.isfile(ADAPTER), 'adapter not found: ' + ADAPTER)
        calls = read_hour_calls(ADAPTER)
        self.assertTrue(calls, 'the adapter has no read_hour call')
        for line, npos, kws in calls:
            self.assertTrue(binds(self.sig, npos, kws), 'adapter line %d does not bind: %d positional, %s' % (line, npos, kws))
            self.assertIn('mode', kws, 'adapter line %d: mode must be passed by keyword' % line)

    def test_old_v16_call_is_caught(self):            # control: the V1_6 adapter call (mode 4th positional) must fail
        src = "R.read_hour(root, hour, stream, mode, cutoff_ns=c, coins=x, columns=y)\n"
        import tempfile
        fd, p = tempfile.mkstemp(suffix='.py.txt')
        with os.fdopen(fd, 'w') as f:
            f.write(src)
        try:
            (line, npos, kws), = read_hour_calls(p)
        finally:
            os.remove(p)
        self.assertFalse(binds(self.sig, npos, kws))

    def test_old_build_semantics_call_is_caught(self):  # control: the BUILD V1_6 F5 form (grade, semantics)
        self.assertFalse(binds(self.sig, 5, ['grade', 'semantics', 'cutoff_ns']))


if __name__ == '__main__':
    unittest.main()
