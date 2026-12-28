"""test_relief_v162.py (live_layer V1.6.2, LIVE4 4 Dec 2026; the owner: Memory Used must not sit at 50 GB): the live layer hands memory it
has freed back to macOS once a minute. R1 relieve() (taken from the shadow's code) drops this process's reclaimable memory from >256 MB to
<64 MB after freeing ~1.5 GB of arrays; R2 the loop calls it once a minute (the line is in the step). Fails on V1.6.1 (no relieve)."""
import ast, os, subprocess, unittest
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code', 'livelayer_v1_shadow_v21.py')


def reclaimable_mb():
    o = subprocess.run(['footprint', '-p', str(os.getpid())], capture_output=True, text=True).stdout
    t = [l for l in o.splitlines() if l.strip().endswith('TOTAL')][-1].split(); v, u = float(t[4]), t[5]
    return v * {'B': 1 / 2**20, 'KB': 1 / 1024, 'MB': 1, 'GB': 1024}[u]


class T(unittest.TestCase):
    def test_relieve_hands_freed_memory_back(self):
        src = open(SRC).read(); tree = ast.parse(src)
        fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'relieve']
        self.assertTrue(fn, 'no relieve() in the shadow (V1.6.1)')
        ns = {'_LIBC': []}; exec(compile(ast.Module(body=fn, type_ignores=[]), SRC, 'exec'), ns)
        import numpy as np
        xs = [np.ones(2_000_000) * i for i in range(100)]; del xs
        b = reclaimable_mb(); ns['relieve'](); a = reclaimable_mb()
        self.assertTrue(b > 256 and a < 64, 'reclaimable %.0f -> %.0f MB' % (b, a))

    def test_called_once_a_minute_in_the_step(self):
        src = open(SRC).read()
        self.assertIn("if now_ns - getattr(self, 'last_relief', 0) >= 60 * NS:", src)
        self.assertIn('self.last_relief = now_ns; relieve()', src)


if __name__ == '__main__':
    unittest.main()
