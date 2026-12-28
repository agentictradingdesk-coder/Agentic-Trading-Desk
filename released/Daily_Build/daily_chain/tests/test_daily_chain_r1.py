#!/usr/bin/env python3
"""test_daily_chain_r1.py (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026): this home's own units, planted data only, seconds.
  python3 -B tests/test_daily_chain_r1.py <new units folder> [<D>]
Each check prints OK or FAIL; the last line is 'UNITS daily_chain_r1 <n> of <m> OK'; exit 0 only when all pass. The job maker's tree is not
needed: daily_day_r1 is loaded with a stand-in for daily_day_v12 (its to_install, bodies and pins are what is tested here)."""
import importlib.util, os, re, subprocess, sys, types

HOME = os.path.dirname(os.path.dirname(os.path.realpath(__file__))); CODE = os.path.join(HOME, 'code')
U = os.path.realpath(sys.argv[1]); D = sys.argv[2] if len(sys.argv) > 2 else '20261030'
os.makedirs(U, exist_ok=True)
sys.path.insert(0, CODE)
sys.modules.setdefault('daily_day_v12', types.ModuleType('daily_day_v12'))         # the stand-in (only build/main use it)
import rewrite_r1 as RW                                                             # noqa: E402
import daily_day_r1 as R1                                                           # noqa: E402
FXM, OLDM = RW.FXM, RW.OLDM
res = []


def check(name, ok, why=''):
    res.append(bool(ok)); print(('OK   ' if ok else 'FAIL ') + name + ('' if ok else ': ' + str(why)[:300]))


def stops(f):
    try:
        f()
    except SystemExit as e:
        return str(e)
    return ''


HEAD = '# JOB 11_judge_LAYERS_x_%s\n# QUEUE Q_DL2 (declared minutes: 60)\nexport TMPDIR=/tmp/x; mkdir -p "$TMPDIR" || exit 6\nset -u\n' % D
GATE7 = "WPO=$(py wait_path_v1.py 3600 'grep:%s/team/LAYERS/notes/dl_v1/JOB7.log:END rc 0' 2>&1)\n" % FXM
# R1 the head's end: 'J=<id>;' and 'J=<id>' alone, at a line start only
check('R1 HEADJ finds J=5; and J=5 alone, not XJ=5 or J=abc', R1.HEADJ.search('a\nJ=5; D=1\n') and R1.HEADJ.search('a\nJ=5\nb') and
      not R1.HEADJ.search('XJ=5;\n') and not R1.HEADJ.search('J=abc\n'))
t = HEAD + 'J=11; echo old body\n'
check('R2 a step without its own install keeps its text', R1.to_install('l0', t, 11, D, {}) == t)
fd = R1.to_install('feedday', HEAD + 'J=11; D=%s; FX=%s\nold body\n' % (D, FXM), 11, D, {})
check('R3 feedday: the head byte for byte, then the install body with J and D', fd.startswith(HEAD + '# FEEDDAY_R1') and 'J=11; D=%s;' % D in fd
      and 'old body' not in fd and '@' not in re.sub(r'[\w.-]+@[\w.-]+', '', fd.replace('@J@', '').replace('@D@', '')) and '@J@' not in fd and '@D@' not in fd)
dl = R1.to_install('dlinv', HEAD + 'J=11\nFX=%s\nold body\n' % FXM, 11, D, {})
check('R4 dlinv: a head ending at J=<id> alone is cut there', dl.startswith(HEAD + '# DLINV_R1') and 'downloads.sh" inventory' in dl and 'old body' not in dl)
pg = R1.to_install('pull_g_m', HEAD + GATE7 + 'J=12\nold\n', 12, D, {'dlinv': 7})
check('R5 pull_g_m: the body names the list id of its head\'s gate', 'JI=7;' in pg and '@JDL@' not in pg and pg.startswith(HEAD + GATE7))
check('R6 a pull whose head waits for another id STOPS', 'another id' in stops(lambda: R1.to_install('pull_g_m', HEAD + GATE7 + 'J=12\n', 12, D, {'dlinv': 8})))
check('R7 a pull on a day without the list STOPS', 'no' in stops(lambda: R1.to_install('pull_f', HEAD + GATE7 + 'J=13; D1=1\n', 13, D, {})))
check('R8 a body step text without a J= line STOPS', 'no J= line' in stops(lambda: R1.to_install('feedday', HEAD + 'echo\n', 11, D, {})))
b0 = dict(R1.BODIES); R1.BODIES['feedday'] = (b0['feedday'][0], '0000000000000000')
w = stops(lambda: R1.to_install('feedday', HEAD + 'J=11;\n', 11, D, {})); R1.BODIES.clear(); R1.BODIES.update(b0)
check('R9 a body that is not its pin STOPS', 'not 0000000000000000' in w, w)
cx = os.path.join(U, 'cx'); os.makedirs(cx, exist_ok=True)
bad = []
for tag in sorted(R1.BODIES):
    txt = R1.to_install(tag, HEAD + GATE7 + 'J=12;\n', 12, D, {'dlinv': 7})
    p = os.path.join(U, 'body_%s.sh' % tag); open(p, 'w').write(txt)
    r = subprocess.run(['/bin/bash', '-n', p], capture_output=True, text=True)
    if r.returncode:
        bad.append('%s: %s' % (tag, r.stderr.strip()[:120]))
    lf = RW.left(txt, cx)
    if lf:
        bad.append('%s runs dev code: %s' % (tag, lf[:2]))
check('R10 every install body: bash -n passes, no dev code (rewrite_r1.left)', not bad, bad)
tr = os.path.join(U, 'tree'); os.makedirs(os.path.join(tr, 'team', 'ZZ_R1', 'sub'), exist_ok=True)
open(os.path.join(tr, 'team', 'ZZ_R1', 'a.py'), 'w').write('V = 1\n'); open(os.path.join(tr, 'team', 'ZZ_R1', 'sub', 'f.txt'), 'w').write('x\n')
have = RW.tree_have(tr)
src = '%s/team/ZZ_R1/a.py %s/team/ZZ_R1/a.py $FX/team/ZZ_R1/a.py %s/hb/LAYERS.txt %s/team/ZZ_NOPE/b.py %s/team/ZZ_R1/sub.' % (FXM, OLDM, FXM, FXM, FXM)
m = RW.map_text(src, 'x', tr, have)
check('R11 map_text: both roots and $FX of a copy -> the tree; data and paths without a copy unchanged',
      m.count(tr + '/team/ZZ_R1/a.py') == 3 and FXM + '/hb/LAYERS.txt' in m and FXM + '/team/ZZ_NOPE/b.py' in m and m.endswith(tr + '/team/ZZ_R1/sub.'), m)
lf = RW.left(m + ' FX=%s; %s/team/LAYERS/notes/x/y.log %s/team/LAYERS/jobs/daily_v1/%s/z.job.sh' % (FXM, FXM, FXM, D), tr)
check('R12 left: the dev path without a copy only (not data, not the bare root, not the day\'s texts)',
      [p for p, w in lf] == [FXM + '/team/ZZ_NOPE/b.py'], lf)
check('R13 left: a tree path that is not there', RW.left('%s/team/ZZ_R1/gone.py' % tr, tr) == [(tr + '/team/ZZ_R1/gone.py', 'a tree path that is not there')])
g = 'TP=%s; cd $TP\n' % FXM
check('R14 gdelt only: TP=<forensics>; -> TP=<tree>;', RW.map_text(g, 'gdelt', tr, have) == 'TP=%s; cd $TP\n' % tr and RW.map_text(g, 'swap', tr, have) == g)
sh = os.path.join(tr, 'team', 'ZZ_R1_SHIM'); os.makedirs(sh, exist_ok=True)
open(os.path.join(sh, 'x.txt'), 'w').write('PLANTED\n'); open(os.path.join(sh, 'zz_r1_mod.py'), 'w').write('V = 42\n')
pr = os.path.join(U, 'shim_probe.py')
open(pr, 'w').write("import os, sys\np = %r\nprint(open(p).read().strip(), os.path.exists(p), os.path.isfile(p))\nsys.path.insert(0, %r)\nimport zz_r1_mod\nprint(zz_r1_mod.V)\n"
                    % (FXM + '/team/ZZ_R1_SHIM/x.txt', FXM + '/team/ZZ_R1_SHIM'))
base = dict((k, v) for k, v in os.environ.items() if not k.startswith(('CTXG_', 'DC_')) and k != 'PYTHONPATH')
e1 = dict(base, DC_TREE=tr, DC_SHIM=os.path.join(HOME, 'bin', 'dc_shim_v1.py'), PYTHONPATH=os.path.join(HOME, 'bin', 'dcsite'))
r1 = subprocess.run([sys.executable, '-B', pr], env=e1, capture_output=True, text=True, cwd=U)
r0 = subprocess.run([sys.executable, '-B', pr], env=base, capture_output=True, text=True, cwd=U)
check('R15 the shim: open, exists, isfile and import of a dev path read the tree; without it the same run fails',
      r1.returncode == 0 and r1.stdout.split() == ['PLANTED', 'True', 'True', '42'] and r0.returncode != 0, (r1.stdout + r1.stderr)[-200:])
sp = importlib.util.spec_from_file_location('g5r', os.path.join(CODE, 'g5_retired', 'file_go_v5.py')); g5 = importlib.util.module_from_spec(sp); sp.loader.exec_module(g5)
a = types.SimpleNamespace(day=D, marks=os.path.join(U, 'marks'), hb=os.path.join(U, 'hb.txt'), dry=False)
import contextlib, io                                                               # noqa: E402
o = io.StringIO()
with contextlib.redirect_stdout(o):
    rc1 = g5.seller(a, 'the feed sealed 20 of 24 hours'); rc2 = g5.seller(a, 'again')
n = len(open(a.hb).read().splitlines()) if os.path.exists(a.hb) else 0
check('R16 the retired Seller go: FEED LATE said, one board line a day, nothing filed, rc 0',
      rc1 == 0 and rc2 == 0 and n == 1 and o.getvalue().startswith('FEED LATE %s' % D) and g5.TPL == 'RETIRED', (rc1, rc2, n))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HOME, 'TOOLS_R1.tsv')) if l.strip() and not l.startswith('#')]
names = [r[0] for r in rows[1:]]
check('R17 TOOLS_R1: 7 columns, a 16-hex proven sha16 each, the 12 installs named once',
      rows[0][0] == 'tool' and all(len(r) == 7 and re.match(r'^[0-9a-f]{16}$', r[6]) for r in rows[1:]) and len(names) == 12 and len(set(names)) == 12 and
      set(names) >= {'layer0', 'price', 'pct', 'x1_chains', 'lab', 'hl_live_day_tool', 'intel_day_tool', 'register', 'roster', 'hl_download', 'feed_day', 'downloads'}, names)
print('UNITS daily_chain_r1 %d of %d OK' % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
