import os, subprocess, sys, unittest


class Suite(unittest.TestCase):
    def test_pytest_suite(self):
        d = os.path.dirname(os.path.abspath(__file__))
        py = os.environ.get('TESTLAB_PY', '${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv/bin/python')
        import tempfile
        w = tempfile.mkdtemp()
        os.symlink('${HOME_DIR}/volat_release/TestLab/tools', os.path.join(w, 'tools'))
        r = subprocess.run([py, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '--rootdir', d, os.path.join(d, 'tests')], cwd=w)
        self.assertEqual(r.returncode, 0)
