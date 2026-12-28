"""path_scan_v1.py (home_kit V1.0, STRATEGY 30 Oct 2026; TEST, NOT REVIEWED): proves no machine path is left in a tool home's code.
Source: team/RESEARCH/tools/home_kit/path_scan_v1.py; every tool home holds an exact copy at bin/path_scan_v1.py.
Every code or table file of the home (.py .sh .json .tsv .txt) is searched for machine paths (/Users/ /Volumes/ /home/ /private/ /mnt/ C:\\).
A hit is allowed only when PATH_ALLOW.tsv names that file and that text with the reason (for example the lab law's own store names,
copied exactly and never opened by this home). Left out by design: settings/ (the one place for this machine's paths), *.md documents,
and the copy records (VENDOR.tsv, PATCHES_V1.json, RELEASE_*.json), which name dev paths as data.
  python3 -B bin/path_scan_v1.py [root]    exit 0 = no hit outside PATH_ALLOW.tsv; 3 = hits (listed). root: this home (default) or a
                                           test folder laid out like it (its own PATH_ALLOW.tsv)"""
import os, re, sys

HOME = os.path.realpath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
PAT = re.compile(r'(/Users/|/Volumes/|/home/|/private/|/mnt/|[A-Za-z]:\\\\)[^\s\'",)]*')
EXT = ('.py', '.sh', '.json', '.tsv', '.txt')
SKIP_FILES = {'VENDOR.tsv', 'PATCHES_V1.json', 'PATH_ALLOW.tsv', 'path_scan_v1.py'}   # this scanner names the patterns it looks for
SKIP_DIRS = {'settings', '__pycache__', '.git', '.twins'}


def allow():
    out = []
    p = os.path.join(HOME, 'PATH_ALLOW.tsv')
    if not os.path.exists(p):
        return out
    for l in open(p):
        if l.startswith('#') or not l.strip() or l.startswith('file\t'):
            continue
        f, text, why = l.rstrip('\n').split('\t')[:3]
        out.append((f, text, why))
    return out


def main():
    A = allow(); hits = []; used = set(); n = 0
    for root, dirs, files in os.walk(HOME):
        rel_root = os.path.relpath(root, HOME)
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not (rel_root == '.' and d == 'settings'))
        for f in sorted(files):
            if not f.endswith(EXT) or f in SKIP_FILES or f.startswith('RELEASE_') or '.pre_STRATEGY_' in f:
                continue
            p = os.path.join(root, f); rel = os.path.relpath(p, HOME); n += 1
            for i, line in enumerate(open(p, encoding='utf-8', errors='replace'), 1):
                for m in PAT.finditer(line):
                    ok = [k for k, (af, at, _) in enumerate(A) if af == rel and at in line]
                    if ok:
                        used.update(ok)
                    else:
                        hits.append('%s:%d: %s' % (rel, i, m.group(0)[:120]))
    for h in hits:
        print('MACHINE_PATH', h)
    for k, (af, at, why) in enumerate(A):
        if k not in used:
            print('ALLOW_UNUSED', af, at)
    print('%s: %d files scanned, %d machine paths outside PATH_ALLOW.tsv, %d allowed lines' % (
        'PATH SCAN FAILED' if hits else 'PATH SCAN OK', n, len(hits), len(used)))
    return 3 if hits else 0


if __name__ == '__main__':
    sys.exit(main())
