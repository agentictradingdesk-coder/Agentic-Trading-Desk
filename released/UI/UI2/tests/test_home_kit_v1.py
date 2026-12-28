"""test_home_kit_v1.py (home_kit V1.0, STRATEGY 30 Oct 2026; TEST, NOT REVIEWED): hand answers for the home kit on planted files, no lab
data: home_v1 vendor (exact copy, a patch applied once, a patch found twice refused, a changed home file refused without --update and
twinned with it), check (OK, HOME_CHANGED, DEV_DRIFT), release (every file with its sha16, never overwritten), publish (copies, checks,
never overwrites a different file); path_scan_v1 (a planted machine path is found, settings and allowed lines are not); the isolation
hook (a forbidden open in a child Python is logged, an allowed one is not).
Runs from the kit's folder (next to home_v1.py) or from a tool home (tests/ next to bin/, which holds the kit's copies).
  python3 -B test_home_kit_v1.py <scratch dir (new or empty)>     exit 0 = every check passed"""
import json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.realpath(__file__))
BIN = HERE if os.path.exists(os.path.join(HERE, 'home_v1.py')) else os.path.join(os.path.dirname(HERE), 'bin')
W = os.path.realpath(sys.argv[1]); os.makedirs(W, exist_ok=True)
ok = fail = 0


def check(name, cond, info=''):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1; print('FAIL', name, info)


def run(*a, env=None, cwd=None):
    p = subprocess.run([sys.executable, '-B'] + list(a), capture_output=True, text=True, env=env, cwd=cwd)
    return p.returncode, (p.stdout + p.stderr).strip()


def put(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w') as f:
        f.write(text)
    return p


# ---- a planted dev tree and a planted home holding the kit's copies
DEV = os.path.join(W, 'dev'); H = os.path.join(W, 'home')
put(os.path.join(DEV, 'team', 'X', 'a.py'), "A = 1\n")
put(os.path.join(DEV, 'team', 'X', 'b.py'), "ROOT = '/Users/someone/slots'\n")
put(os.path.join(DEV, 'team', 'X', 't.tsv'), "k\tv\n1\t2\n")
os.makedirs(os.path.join(H, 'bin'), exist_ok=True)
shutil.copy2(os.path.join(BIN, 'home_v1.py'), os.path.join(H, 'bin', 'home_v1.py'))
HV = os.path.join(H, 'bin', 'home_v1.py')
put(os.path.join(H, 'VENDOR_PLAN.tsv'), '# plan\nhome_path\tdev_path\trole\ntree/team/X/a.py\tteam/X/a.py\tcode\n'
    'tree/team/X/b.py\tteam/X/b.py\tcode with a machine path\ntree/team/X/t.tsv\tteam/X/t.tsv\ttable\n')
put(os.path.join(H, 'PATCHES_V1.json'), json.dumps({'patches': {'tree/team/X/b.py': [
    {'old': "ROOT = '/Users/someone/slots'", 'new': "ROOT = os.environ.get('X_SLOTS', '')", 'why': 'slots folder from the settings'}]}}))

rc, out = run(HV, 'vendor', DEV)
check('vendor rc', rc == 0 and 'VENDOR.tsv written: 3 files (1 patched), 3 written' in out, out)
check('vendor exact copy', open(os.path.join(H, 'tree/team/X/a.py')).read() == 'A = 1\n')
check('vendor patch applied', open(os.path.join(H, 'tree/team/X/b.py')).read() == "ROOT = os.environ.get('X_SLOTS', '')\n")
V = [l.rstrip('\n').split('\t') for l in open(os.path.join(H, 'VENDOR.tsv')) if not l.startswith('#')]
check('VENDOR.tsv rows', V[0] == ['home_path', 'dev_path', 'dev_sha16', 'home_sha16', 'bytes', 'change', 'role'] and len(V) == 4, V[:2])
check('VENDOR.tsv patched row', V[2][5] == 'patched: slots folder from the settings' and V[2][2] != V[2][3], V[2])
rc, out = run(HV, 'vendor', DEV)
check('vendor again: unchanged', rc == 0 and 'VENDOR.tsv unchanged; 3 files, 0 written' in out, out)

rc, out = run(HV, 'check', DEV)
check('check OK', rc == 0 and out.startswith('CHECK OK: 3 copies checked') and '0 home changes, 0 dev drifts' in out, out)
put(os.path.join(DEV, 'team', 'X', 'a.py'), "A = 2\n")
rc, out = run(HV, 'check', DEV)
check('check DEV_DRIFT printed, still OK', rc == 0 and 'DEV_DRIFT team/X/a.py' in out and '1 dev drifts' in out, out)
rc, out = run(HV, 'vendor', DEV)
check('vendor refuses a changed source over a home file', rc == 2 and 'HOME_FILE_DIFFERS tree/team/X/a.py' in out, out)
rc, out = run(HV, 'vendor', DEV, '--update')
TW = os.path.join(H, '.twins', 'tree', 'team', 'X')
twins = [f for f in os.listdir(TW) if f.startswith('a.py.pre_STRATEGY_')] if os.path.isdir(TW) else []
check('vendor --update twins (into .twins/) then writes', rc == 0 and len(twins) == 1 and open(os.path.join(TW, twins[0])).read() == 'A = 1\n'
      and open(os.path.join(H, 'tree/team/X/a.py')).read() == 'A = 2\n' and not any(f.startswith('a.py.pre_') for f in os.listdir(os.path.join(H, 'tree/team/X'))), (out, twins))
put(os.path.join(H, 'tree/team/X/t.tsv'), "k\tv\n1\t3\n")
rc, out = run(HV, 'check')
check('check HOME_CHANGED fails', rc == 3 and 'HOME_CHANGED tree/team/X/t.tsv' in out and 'no dev tree here' in out, out)
put(os.path.join(H, 'tree/team/X/t.tsv'), "k\tv\n1\t2\n")

P2 = json.load(open(os.path.join(H, 'PATCHES_V1.json')))
put(os.path.join(DEV, 'team', 'X', 'b.py'), "ROOT = '/Users/someone/slots'\nROOT = '/Users/someone/slots'\n")
rc, out = run(HV, 'vendor', DEV, '--update')
check('vendor refuses a patch found twice', rc == 2 and 'PATCH_NOT_ONCE tree/team/X/b.py: found 2 times' in out, out)
put(os.path.join(DEV, 'team', 'X', 'b.py'), "ROOT = '/Users/someone/slots'\n")

# ---- release and publish
rc, out = run(HV, 'release', 'T_V1_0')
R = json.load(open(os.path.join(H, 'RELEASE_T_V1_0.json')))
check('release rc and home name', rc == 0 and R['home'] == 'home' and R['n_files'] == len(R['files']), out)
check('release leaves .twins/ out', not any('.pre_STRATEGY_' in f or f.startswith('.twins') for f in R['files']) and 'VENDOR.tsv' in R['files'], sorted(R['files']))
rc, out = run(HV, 'release', 'T_V1_0')
check('release never overwritten', rc == 2 and 'RELEASE_EXISTS' in out, out)
rc, out = run(HV, 'check')
check('check reads the release', rc == 0 and 'release RELEASE_T_V1_0.json' in out, out)
D = os.path.join(W, 'github', 'Strategy', 'home')
rc, out = run(HV, 'publish', D)
check('publish copies every file', rc == 0 and out.startswith('PUBLISHED: RELEASE_T_V1_0.json, %d files, %d copied now' % (len(R['files']) + 1, len(R['files']) + 1)), out)
check('publish leaves .twins/ out', not os.path.exists(os.path.join(D, '.twins')))
rc, out = run(HV, 'publish', D)
check('publish again: nothing copied', rc == 0 and ', 0 copied now' in out, out)
put(os.path.join(D, 'tree/team/X/a.py'), 'A = 99\n')
rc, out = run(HV, 'publish', D)
check('publish never overwrites a different file', rc == 2 and 'DEST_FILE_DIFFERS' in out and open(os.path.join(D, 'tree/team/X/a.py')).read() == 'A = 99\n', out)
rc, out = run(HV, 'publish', os.path.join(H, 'inside'))
check('publish refuses a folder inside the home', rc == 2 and 'DEST_INSIDE_HOME' in out, out)
put(os.path.join(H, 'tree/team/X/t.tsv'), "k\tv\n1\t4\n")
rc, out = run(HV, 'publish', os.path.join(W, 'github2'))
check('publish refuses a home changed since the release', rc == 2 and 'HOME_CHANGED tree/team/X/t.tsv' in out, out)
put(os.path.join(H, 'tree/team/X/t.tsv'), "k\tv\n1\t2\n")

# ---- the release procedure: install, current, github (research-tool-design H20-H21)
AREA = os.path.join(W, 'volat_release', 'Strategy'); REPO = os.path.join(W, 'repo', 'Strategy'); ARC = os.path.join(W, 'archive')
rc, out = run(HV, 'install', AREA)
I1 = os.path.join(AREA, 'home', 'T_V1_0'); f1 = os.path.join(I1, 'tree', 'team', 'X', 'a.py')
check('install: a new read-only release folder', rc == 0 and os.path.isfile(f1) and not (os.stat(f1).st_mode & 0o222) and not (os.stat(I1).st_mode & 0o222), out)
check('install: current not moved before the tests', not os.path.lexists(os.path.join(AREA, 'home', 'current')) and 'current -> none' in out, out)
rc, out = run(HV, 'install', AREA)
check('install: an installed edition is never overwritten', rc == 2 and 'INSTALLED_ALREADY' in out, out)
rc, out = run(HV, 'current', AREA)
check('current: points to the tested edition', rc == 0 and os.readlink(os.path.join(AREA, 'home', 'current')) == 'T_V1_0', out)
rc, out = run(HV, 'github', REPO, ARC)
check('github: the first edition published', rc == 0 and os.path.isfile(os.path.join(REPO, 'home', 'RELEASE_T_V1_0.json')), out)
put(os.path.join(H, 'NEW.md'), 'second edition\n'); put(os.path.join(H, 'RUN_PROOF.md'), '# proof of the second edition\n')
rc, out = run(HV, 'release', 'T_V1_1')
check('release: the older release file moves to .twins/, records stay out of the release', rc == 0 and not os.path.exists(os.path.join(H, 'RELEASE_T_V1_0.json'))
      and os.path.isfile(os.path.join(H, '.twins', 'RELEASE_T_V1_0.json')) and 'RUN_PROOF.md' not in json.load(open(os.path.join(H, 'RELEASE_T_V1_1.json')))['files'], out)
rc, out = run(HV, 'install', AREA)
I2 = os.path.join(AREA, 'home', 'T_V1_1')
check('install: the new edition beside the old, current unchanged', rc == 0 and os.path.isdir(I1) and os.path.isfile(os.path.join(I2, 'NEW.md'))
      and os.readlink(os.path.join(AREA, 'home', 'current')) == 'T_V1_0', out)
rc, out = run(HV, 'current', AREA)
prev = [f for f in os.listdir(os.path.join(AREA, 'home')) if f.startswith('current.prev_')]
check('current: flipped, the previous link kept', rc == 0 and os.readlink(os.path.join(AREA, 'home', 'current')) == 'T_V1_1'
      and len(prev) == 1 and os.readlink(os.path.join(AREA, 'home', prev[0])) == 'T_V1_0', out)
rc, out = run(HV, 'github', REPO, ARC)
moved = [f for f in os.listdir(ARC) if f.startswith('home_T_V1_0_')] if os.path.isdir(ARC) else []
check('github: the old edition moved whole to the archive, the new one published with its record', rc == 0 and len(moved) == 1
      and os.path.isfile(os.path.join(ARC, moved[0], 'RELEASE_T_V1_0.json')) and os.path.isfile(os.path.join(REPO, 'home', 'RELEASE_T_V1_1.json'))
      and not os.path.exists(os.path.join(REPO, 'home', 'RELEASE_T_V1_0.json')) and os.path.isfile(os.path.join(REPO, 'home', 'RUN_PROOF.md')), out)
rc, out = run(os.path.join(BIN, 'home_v1.py'), '--home', H, 'check')
check('--home: the kit works on another home', rc == 0 and 'release RELEASE_T_V1_1.json' in out, out)
for d, dirs, files in os.walk(AREA):   # give the scratch its write permission back, so it can be cleaned
    os.chmod(d, 0o755)
    for f in files:
        os.chmod(os.path.join(d, f), 0o644)

# ---- path_scan_v1 on a planted root
S = os.path.join(W, 'scanroot')
put(os.path.join(S, 'a.py'), "X = '/Users/someone/data'\nY = 'fine/relative'\n")
put(os.path.join(S, 'settings', 'S.env'), 'DATA=/Volumes/X\n')
put(os.path.join(S, 'b.py'), "Z = '/Volumes/ALLOWED/x'\n")
put(os.path.join(S, 'c.md'), "a document may name /Users/x\n")
put(os.path.join(S, 'PATH_ALLOW.tsv'), "file\ttext\twhy\nb.py\t/Volumes/ALLOWED/x\ttest\n")
rc, out = run(os.path.join(BIN, 'path_scan_v1.py'), S)
check('path scan finds a planted path', rc == 3 and 'MACHINE_PATH a.py:1: /Users/someone/data' in out, out)
check('path scan skips settings, documents and allowed lines', 'S.env' not in out and 'c.md' not in out and 'b.py' not in out and '1 allowed lines' in out, out)
os.remove(os.path.join(S, 'a.py'))
rc, out = run(os.path.join(BIN, 'path_scan_v1.py'), S)
check('path scan clean', rc == 0 and out.startswith('PATH SCAN OK'), out)

# ---- isolation hook in a child Python
F = os.path.join(W, 'forbid'); A = os.path.join(F, 'allowed')
put(os.path.join(F, 'secret.txt'), 'x'); put(os.path.join(A, 'ok.txt'), 'y')
LOG = os.path.join(W, 'iso.log'); open(LOG, 'w').close()
env = dict(os.environ, PYTHONPATH=os.path.join(BIN, 'isolation'), CTXG_ISOLATE='1', CTXG_FORBID=F, CTXG_ALLOW=A, CTXG_ISOLATION_LOG=LOG,
           PYTHONDONTWRITEBYTECODE='1')   # no byte code of the hook into the home, from any child
rc, out = run('-c', "open(%r).read(); open(%r).read()" % (os.path.join(A, 'ok.txt'), os.path.join(F, 'secret.txt')), env=env)
lines = open(LOG).read().splitlines()
check('isolation logs the forbidden open', rc == 0 and len(lines) == 1 and lines[0].endswith(os.path.realpath(os.path.join(F, 'secret.txt'))), lines)
open(LOG, 'w').close()
rc, out = run('-c', "open(%r).read()" % os.path.join(A, 'ok.txt'), env=env)
check('isolation quiet on an allowed open', rc == 0 and open(LOG).read() == '', open(LOG).read())
inner = 'open(%r).read()' % os.path.join(F, 'secret.txt')
rc, out = run('-c', 'import subprocess, sys; sys.exit(subprocess.run([sys.executable, "-c", %r]).returncode)' % inner, env=env)
check('isolation follows a spawned child', rc == 0 and len(open(LOG).read().splitlines()) == 1, open(LOG).read())

print('%s: %d checks passed, %d failed' % ('PASS' if fail == 0 else 'FAIL', ok, fail))
sys.exit(0 if fail == 0 else 1)
