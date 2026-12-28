#!/usr/bin/env python3
"""test_pct_day_v3.py (LAYERS, 30 Oct 2026; team/LAYERS/notes/stage2_v1/PLAN_DROP_FIRES_V1.md): the units of pct_day_v3's ONE change,
--prods=G1,G2,.. (the B groups of PCT24, named). A planted prod_FIFTHS_v11 (B rules producers A1, Y3, Z1) first on PYTHONPATH, empty
stages: every refusal comes before anything is read or written; the write reads the named groups only (its first missing stage is the
first NAMED group, not v2's first producer); without --prods v3 is v2. Then v3's text = v2's lines in order plus only the new ones.
  python3 -B test_pct_day_v3.py     -> 'N of N OK'"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
V3 = os.path.join(HERE, 'pct_day_v3.py'); V2 = os.path.join(HERE, 'pct_day_v2.py')


def run(t, *args):
    env = dict(os.environ); env['PYTHONPATH'] = os.path.join(t, 'fake') + (':' + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    r = subprocess.run([sys.executable, '-B', V3] + list(args), capture_output=True, text=True, env=env, cwd=t)
    return r.returncode, (r.stdout + r.stderr)


def main():
    res = []; t = tempfile.mkdtemp(prefix='pctv3_')
    try:
        os.makedirs(os.path.join(t, 'fake')); os.makedirs(os.path.join(t, 'stage')); os.makedirs(os.path.join(t, 'root', 'day=20261030'))
        open(os.path.join(t, 'fake', 'prod_FIFTHS_v11.py'), 'w').write('class Rules:\n    def __init__(self):\n        self.prods = ["A1", "Y3", "Z1"]\n')
        st, root, D = os.path.join(t, 'stage'), os.path.join(t, 'root'), '20261030'
        rc, o = run(t, '--prods=Z1', '--stage=' + st, root, 'lab', D)
        res.append(('P1 --prods without --pct24: refused', rc != 0 and 'needs --pct24' in o))
        rc, o = run(t, '--pct24', '--prods=Q9', '--stage=' + st, root, 'lab', D)
        res.append(('P2 a name that is not a B rules producer: refused, named', rc != 0 and '--prods: Q9 not B rules producers' in o))
        rc, o = run(t, '--pct24', '--prods=Z1,Z1', '--stage=' + st, root, 'lab', D)
        res.append(('P3 a name twice: refused', rc != 0 and 'named twice' in o))
        rc, o = run(t, '--pct24', '--prods=A1,Z1', '--stage=' + st, '--group=Y3', root, 'lab', D)
        res.append(('P4 the stage of a group not named (Y3): refused before anything', rc != 0 and 'one of the B rules producers' in o and not os.listdir(st)))
        rc, o = run(t, '--pct24', '--prods=Z1', '--stage=' + st, root, 'lab', D)
        res.append(('P5 the write reads the named groups only: its first missing stage is Z1 (v2 would name A1), rc 3, nothing written',
                    rc == 3 and 'PCT24 rows of Z1 on %s are not staged' % D in o and 'rows of A1' not in o and os.listdir(os.path.join(root, 'day=%s' % D)) == []))
        rc, o = run(t, '--pct24', '--stage=' + st, root, 'lab', D)
        res.append(('P6 without --prods: v2\'s way, every B rules producer (the first missing stage is A1)', rc == 3 and 'PCT24 rows of A1 on %s are not staged' % D in o))
        a = open(V2).read().split('\n'); b = open(V3).read().split('\n'); i = 0
        a = [a[0][3:]] + a[1:]                                                      # v2's first line without its quotes: v3's header goes first
        for l in b:
            if i < len(a) and l == a[i]:
                i += 1
        add = len(b) - len(a)
        res.append(('P7 pct_day_v3 = every line of pct_day_v2 in order, plus %d new lines (the header, --prods)' % add,
                    i == len(a) and a[0].startswith('pct_day_v2.py') and b[0].startswith('"""pct_day_v3.py') and 0 < add < 20))
    finally:
        shutil.rmtree(t, ignore_errors=True)
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
