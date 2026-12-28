"""test_mediumzone_v163.py (live_layer V1.6.3, LIVE4 4 Dec 2026): the shadow re-executes itself once with MallocMediumZone=0.
Z1 without the setting: it is set and execv is called once with the same arguments; Z2 with it: no re-exec. Fails on V1.6.2.
V1.6.4: Z1 also asserts ARROW_DEFAULT_MEMORY_POOL=system is set before the re-exec (fails on V1.6.3)."""
import ast, os, sys, unittest
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code', 'livelayer_v1_shadow_v21.py')


def load():
    tree = ast.parse(open(SRC).read()); fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'medium_zone_off']
    if not fn: raise AssertionError('no medium_zone_off (V1.6.2)')
    ns = {'os': os, 'sys': sys}; exec(compile(ast.Module(body=fn, type_ignores=[]), SRC, 'exec'), ns); return ns['medium_zone_off']


class T(unittest.TestCase):
    def test_reexec_once_without_the_setting(self):
        f = load(); env = {}; calls = []
        f(['shadow.py', '--settings', 'x'], environ=env, execv=lambda p, a: calls.append(a))
        self.assertEqual(env.get('MallocMediumZone'), '0')
        self.assertEqual(env.get('ARROW_DEFAULT_MEMORY_POOL'), 'system')     # V1.6.4: set before the re-exec
        self.assertEqual(calls, [[sys.executable, '-B', 'shadow.py', '--settings', 'x']])

    def test_no_reexec_with_the_setting(self):
        f = load(); calls = []
        f(['shadow.py'], environ={'MallocMediumZone': '0'}, execv=lambda p, a: calls.append(a))
        self.assertEqual(calls, [])


if __name__ == '__main__':
    unittest.main()
