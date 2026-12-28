import os, subprocess, sys, unittest


class Suite(unittest.TestCase):
    def test_pytest_suite(self):
        d = os.path.dirname(os.path.abspath(__file__))
        py = os.environ.get('TESTLAB_PY', '${HOME_DIR}/dev/AI_Trading_Team/testlab/.venv_analysis/bin/python')
        import tempfile
        w = tempfile.mkdtemp()
        os.symlink('${HOME_DIR}/volat_release/TestLab/tools', os.path.join(w, 'tools'))
        import shutil
        x = os.path.join('${HOME_DIR}/dev/AI_Trading_Team/testlab/.release_runs', 'tl_%d' % os.getpid(), os.path.basename(d))
        shutil.copytree(d, x)   # inside the lab, so tests find the lab's real stores as they are
        r = subprocess.run([py, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '--rootdir', x, os.path.join(x, 'tests')], cwd=w)
        self.assertEqual(r.returncode, 0)
