"""lk_l5_guard.py (Live/live_kit V1.0, LIVE4 lane KIT, 6 Nov 2026; ARCHITECTURE.md 6.1, layer L5): the two proofs that a live tool reads
nothing OUTSIDE (PLAN_LIVE_247_20261106 s1 rules 1-2; LESSONS_LIVE4 11: only a smoke with every outside folder unreadable proves it).
Imports lk_l1_settings only (the kinds, under, classify).
  profile(deny_read, deny_write=()) -> the macOS sandbox profile text for `sandbox-exec -p`: everything allowed but reading the
      deny_read roots (and writing the deny_write roots), in the form LIVE4's job A used (job_a_install_v0_13: SB, SB2)
  deny_rule(root) -> the profile rule that denies exactly what lk_l1_settings.under() puts under that root (ONE definition, REVIEW_R1 M4):
      a folder root ('/x/dev/') -> (subpath "/x/dev"); a name-prefix root ('/x/work_') -> (regex #"^/x/work_"), every work_ folder
  roots_profile(roots_by_kind) -> the profile denying reads of every OUTSIDE root by deny_rule, each root normalised first (norm: '..' and
      links resolved, as admit and classify do; REVIEW_R2 Q4)
  parse_lsof(text) -> the file paths of `lsof -nP -Fn -p <pid>` output (lines 'n/<path>'; sockets, pipes and the rest skipped)
  open_files(pid, wait_s=10.0) -> (paths, why): why '' when lsof answered; a named result otherwise, never a wait past wait_s (LIVE4
      19:05:50Z, live_watch: lsof had no time limit): LSOF_NO_ANSWER <wait_s> s (lsof killed and NOT waited on: reaped at a later call;
      lsof runs with -b -w, which avoids the kernel calls that block on a mount that does not answer, REVIEW_R1 A4), LSOF_MISSING, PID_GONE
  audit(paths, roots_by_kind) -> dict(level GREEN | RED, outside [paths], kinds {kind: count}): RED when any path is OUTSIDE
  read_roots(path) -> {kind: [roots]} from a roots table (columns kind, root; '#' comments): the tool's LIVE, RELEASE, OWN and OUTSIDE roots
CLI (the hourly open-file check of a running service; the profile of a smoke):
  python3 -B lk_l5_guard.py audit <pid> <roots.tsv> [wait_s]   (lsof's bounded wait, default 10 s) prints one line per OUTSIDE path and 'AUDIT GREEN|RED ...'; exit 0 GREEN, 3 RED;
                                                         'AUDIT UNKNOWN pid <pid>: <why>' exit 4 when lsof gave no answer (open_files)
  python3 -B lk_l5_guard.py profile <roots.tsv>          prints the sandbox profile denying every OUTSIDE root; exit 0"""
import os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lk_l1_settings import classify, norm, KINDS


def profile(deny_read, deny_write=()):
    t = '(version 1)(allow default)(deny file-read* %s)' % ' '.join('(subpath "%s")' % r for r in deny_read)
    if deny_write:
        t += '(deny file-write* %s)' % ' '.join('(subpath "%s")' % r for r in deny_write)
    return t


_RX = re.compile(r'([.^$*+?()\[\]{}|\\])')


def deny_rule(root):
    if root.endswith('/'):
        return '(subpath "%s")' % root.rstrip('/')
    return '(regex #"^%s")' % _RX.sub(r'\\\1', root)


def roots_profile(roots_by_kind):
    return '(version 1)(allow default)(deny file-read* %s)' % ' '.join(deny_rule(norm(r)) for r in roots_by_kind.get('OUTSIDE', ()))


def parse_lsof(text):
    out = []
    for line in text.splitlines():
        if line.startswith('n/'):
            p = line[1:]
            if ' (' in p:
                p = p.split(' (', 1)[0]                    # Linux lsof notes ('(deleted)'): the path only
            out.append(p)
    return out


_LATE = []                                                                 # killed lsof processes, reaped at a later call


def open_files(pid, wait_s=10.0):
    _LATE[:] = [q for q in _LATE if q.poll() is None]
    try:
        q = subprocess.Popen(['lsof', '-b', '-w', '-nP', '-Fn', '-p', str(int(pid))], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             stdin=subprocess.DEVNULL, text=True)
    except OSError:
        return [], 'LSOF_MISSING'
    try:
        out, _ = q.communicate(timeout=wait_s)
    except subprocess.TimeoutExpired:
        q.kill(); _LATE.append(q)
        return [], 'LSOF_NO_ANSWER %g s' % wait_s
    paths = parse_lsof(out)
    if q.returncode != 0 and not paths:
        return [], 'PID_GONE'
    return paths, ''


def audit(paths, roots_by_kind):
    kinds = {}; outside = []
    for p in paths:
        k = classify(p, roots_by_kind); kinds[k] = kinds.get(k, 0) + 1
        if k == 'OUTSIDE':
            outside.append(p)
    return dict(level='RED' if outside else 'GREEN', outside=outside, kinds=kinds)


def read_roots(path):
    out = {}
    for line in open(path):
        if not line.strip() or line.startswith('#') or line.startswith('kind\t'):
            continue
        a = line.rstrip('\n').split('\t')
        if len(a) < 2 or a[0] not in KINDS:
            raise ValueError('ROOTS ERROR row %r: kind must be one of %s' % (line.rstrip('\n'), ', '.join(KINDS)))
        out.setdefault(a[0], []).append(a[1])
    return out


def main(argv):
    if len(argv) in (4, 5) and argv[1] == 'audit':
        paths, why = open_files(argv[2], float(argv[4]) if len(argv) == 5 else 10.0)
        if why:
            print('AUDIT UNKNOWN pid %s: %s' % (argv[2], why))
            return 4
        a = audit(paths, read_roots(argv[3]))
        for p in a['outside']:
            print('OUTSIDE\t%s\t%s' % (argv[2], p))
        print('AUDIT %s pid %s: %d open files by kind %s' % (a['level'], argv[2], sum(a['kinds'].values()), dict(sorted(a['kinds'].items()))))
        return 0 if a['level'] == 'GREEN' else 3
    if len(argv) == 3 and argv[1] == 'profile':
        print(roots_profile(read_roots(argv[2])))
        return 0
    print(__doc__.split('CLI')[1]); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
