#!/usr/bin/env python3
"""mutants for the re-anchor fix: each must make a test fail. Run: python3 -B mutants_anchor.py <work_dir> [--wiring]"""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = sys.argv[1]; WIRING = '--wiring' in sys.argv
FILES = ('feed_v17_2_anchor.py', 'feed_v17_2_main.py', 'test_feed_v17_2_anchor.py', 'test_feed_v17_2_wiring.py')
MUT = [
    ('M1 no midpoint', 'feed_v17_2_anchor.py', 'return w - (m0 + m1) // 2', 'return w - m0'),
    ('M2 sign flipped', 'feed_v17_2_anchor.py', 'return w - (m0 + m1) // 2', 'return (m0 + m1) // 2 - w'),
    ('M3 rpc skipped', 'feed_v17_2_anchor.py', "TARGETS = ('router', 'rpc')", "TARGETS = ('router',)"),
    ('M4 no attr check', 'feed_v17_2_anchor.py', "if o is not None and hasattr(o, 'anchor_ns'):", 'if o is not None:'),
    ('M5 count lost', 'feed_v17_2_anchor.py', 'o.anchor_ns = a; n += 1', 'o.anchor_ns = a'),
    ('M6 anchor once only', 'feed_v17_2_anchor.py', '    a = offset_ns(wall, mono); n = 0', '    a = getattr(rec, "_a", None) or offset_ns(wall, mono); rec._a = a; n = 0'),
]
WMUT = [
    ('W1 health override gone', 'feed_v17_2_main.py', '        try: AN.reanchor(self)\n', '        pass\n'),
    ('W2 re-anchor after health', 'feed_v17_2_main.py', "        try: AN.reanchor(self)\n        except Exception as e: self.alarm('ANCHOR', 'REANCHOR FAILED %r' % e, every_s=600)\n        return T17.RecorderV17.health(self)",
     "        out = T17.RecorderV17.health(self)\n        try: AN.reanchor(self)\n        except Exception as e: self.alarm('ANCHOR', 'REANCHOR FAILED %r' % e, every_s=600)\n        return out"),
    ('W3 failure swallowed', 'feed_v17_2_main.py', "        except Exception as e: self.alarm('ANCHOR', 'REANCHOR FAILED %r' % e, every_s=600)", '        except Exception as e: pass'),
    ('W4 failure kills health', 'feed_v17_2_main.py', "        try: AN.reanchor(self)\n        except Exception as e: self.alarm('ANCHOR', 'REANCHOR FAILED %r' % e, every_s=600)\n", '        AN.reanchor(self)\n'),
]
def run(d):
    rc = subprocess.call([sys.executable, '-B', os.path.join(d, 'test_feed_v17_2_anchor.py'), d], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if WIRING and rc == 0:
        rc = subprocess.call([sys.executable, '-B', os.path.join(d, 'test_feed_v17_2_wiring.py'), d], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return rc
def copy(d):
    os.makedirs(d)
    for f in FILES: shutil.copy2(os.path.join(HERE, f), d)
b = os.path.join(WORK, 'base'); copy(b); base = run(b)
print('BASE rc %d (%s)' % (base, 'PASS' if base == 0 else 'FAIL')); killed = 0; todo = MUT + (WMUT if WIRING else [])
for i, (name, f, old, new) in enumerate(todo):
    d = os.path.join(WORK, 'm%02d' % i); copy(d); p = os.path.join(d, f); t = open(p).read()
    assert t.count(old) == 1, name
    open(p, 'w').write(t.replace(old, new)); rc = run(d); killed += rc != 0
    print('%s: %s' % (name, 'KILLED' if rc != 0 else 'SURVIVED'))
print('KILLED %d of %d' % (killed, len(todo))); sys.exit(0 if base == 0 and killed == len(todo) else 1)
