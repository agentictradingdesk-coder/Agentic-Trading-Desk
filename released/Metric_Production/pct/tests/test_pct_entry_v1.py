#!/usr/bin/env python3
"""test_pct_entry_v1.py (Metric_Production / pct, LAYERS 31 Oct 2026; REVIEW_CODE_pct_V1_2 items 1 and 2): the entry pct.sh on planted homes
and settings, from this home.
  python3 -B tests/test_pct_entry_v1.py <new work folder>    -> 'N of N OK' (exit 0) or the failures (exit 1)
E1-E6, one version source (register's release_of, copied as it is): a planted home (this pct.sh beside a planted RELEASE_PCT_V<x>_<y>.json)
names V<x>.<y>, the json and its sha16 in the ledger's START row and in INPUTS.txt; two or no RELEASE json, or a json whose "name" is not its
file name: refused before any output; this home's pct.sh, SCOPE.md, REQUIREMENTS.md and settings name no version of their own.
E7: run folders carry the process id and are made by a plain mkdir: two runs in the same second (a planted date fixes the stamp) each get
their own folder and START row (J20265042). A planted home holds only pct.sh and its json files: `run <D> write` writes its START row and
INPUTS.txt, then stops (no tree/ there). Planted data only, under the work folder; every run goes through bash pct.sh."""
import hashlib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.realpath(__file__)); HOME = os.path.dirname(HERE)
SH = os.path.join(HOME, 'pct.sh')
VER = re.compile(r'\bV\d+\.\d+')
D = '20261028'


def s16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16] if os.path.isfile(p) else None


def lines(p):
    return open(p).read().splitlines() if os.path.isfile(p) else []


def main(argv):
    if len(argv) != 1 or os.path.exists(argv[0]):
        print('USAGE: test_pct_entry_v1.py <new work folder>'); return 2
    W = os.path.realpath(argv[0]); os.makedirs(W)
    lab, stage = os.path.join(W, 'lab_days'), os.path.join(W, 'stage')
    os.makedirs(os.path.join(lab, 'day=' + D)); os.makedirs(stage)

    def settings(name, out):
        d = dict(PYTHON=sys.executable, LAB_DAYS=lab, PCT_STAGE=stage, OUT=out, TMP=os.path.join(W, 'tmp'), FORBID='')
        p = os.path.join(W, name); open(p, 'w').write('# planted\n' + ''.join('%s=%s\n' % kv for kv in d.items()))
        return p

    def home(name, releases, inside=None):   # a planted home: this pct.sh and the planted RELEASE json files at its top
        h = os.path.join(W, name); os.makedirs(h); shutil.copyfile(SH, os.path.join(h, 'pct.sh'))
        for r in releases:
            open(os.path.join(h, 'RELEASE_PCT_%s.json' % r), 'w').write('{\n "name": "PCT_%s",\n "planted": true\n}\n' % (inside or r))
        return h

    def run(h, env=None):   # run <D> write from the planted home h, its own OUT; -> rc, output, the START rows' run folders and texts
        o_h = os.path.join(W, 'out_' + os.path.basename(h))
        r = subprocess.run(['/bin/bash', os.path.join(h, 'pct.sh'), 'run', settings('S_%s.env' % os.path.basename(h), o_h), D, 'write'],
                           capture_output=True, text=True, env=env)
        st = [x.split('\t') for x in lines(os.path.join(o_h, 'PCT_LEDGER_V1.tsv'))]
        return r.returncode, r.stdout + r.stderr, [x for x in st if len(x) == 5 and x[2] == 'START'], o_h
    res = []
    for k, (x, y) in enumerate(((9, 7), (9, 12)), 1):
        h = home('hv%s_%s' % (x, y), ['V%s_%s' % (x, y)]); rc, o, st, _ = run(h); j = os.path.join(h, 'RELEASE_PCT_V%s_%s.json' % (x, y))
        inp = lines(os.path.join(st[0][3], 'INPUTS.txt'))[:1] if len(st) == 1 else []
        ok = (len(st) == 1 and s16(j) is not None and st[0][4] == 'pct V%s.%s RELEASE_PCT_V%s_%s.json %s' % (x, y, x, y, s16(j)) and inp != []
              and inp[0].startswith('pct V%s.%s (RELEASE_PCT_V%s_%s.json %s) | command run' % (x, y, x, y, s16(j))))
        res.append(('E%d the version is the RELEASE json\'s name: RELEASE_PCT_V%s_%s.json gives "%s" in the ledger and INPUTS'
                    % (k, x, y, st[0][4] if st else 'no START row'), ok))
    for tag, rels, inside, want in (('E3 two RELEASE json files at the top', ['V9_7', 'V9_8'], None, 'RELEASE_PCT_V<x>_<y>.json files at the top'),
                                    ('E4 no RELEASE json at the top', [], None, 'RELEASE_PCT_V<x>_<y>.json files at the top'),
                                    ('E6 a RELEASE json whose "name" is not its file name (V9_7 holding PCT_V9_6)', ['V9_7'], 'V9_6', '"name" is not PCT_V9_7')):
        rc, o, st, o_h = run(home('h' + tag.split()[0], rels, inside))
        res.append(('%s: REFUSED, exit 2, before any output (no OUT made)' % tag, rc == 2 and want in o and st == [] and not os.path.exists(o_h)))
    t = lines(SH)
    own = [('pct.sh line 2', t[1] if len(t) > 1 else '')] + [('%s line 1' % f, (lines(os.path.join(HOME, f)) or [''])[0])
                                                             for f in ('SCOPE.md', 'REQUIREMENTS.md', 'settings/SETTINGS_EXAMPLE.env', 'settings/SETTINGS_MAC_MINI.env')]
    named_v = [w for w, l in own if VER.search(l)] + (['pct.sh VERSION=V'] if any(l.startswith('VERSION=V') for l in t) else [])
    res.append(('E5 this home names no version of its own: pct.sh (no VERSION=V<x>.<y>, line 2), SCOPE.md, REQUIREMENTS.md, both settings (line 1): %s'
                % (', '.join(named_v) or 'none'), named_v == [] and len(own) == 5))
    fb = os.path.join(W, 'fakebin'); os.makedirs(fb); fd = os.path.join(fb, 'date')   # a planted date: the run folder stamp fixed, the rest the real date
    open(fd, 'w').write('#!/bin/bash\nfor a in "$@"; do [ "$a" = "+%Y%m%dT%H%M%SZ" ] && { echo 20261031T000000Z; exit 0; }; done\nexec /bin/date "$@"\n')
    os.chmod(fd, 0o755); env = dict(os.environ, PATH=fb + os.pathsep + os.environ.get('PATH', ''))
    h7 = home('hsec', ['V9_7']); run(h7, env); rc, o, st, _ = run(h7, env); folders = [x[3] for x in st]
    res.append(('E7 two runs in the same second (a planted date fixes the stamp): each its own run folder and START row (%d)' % len(folders),
                len(folders) == 2 and len(set(folders)) == 2 and all('_20261031T000000Z_' in f and os.path.isdir(f) for f in folders)))
    for n, k in res:
        print(('OK   ' if k else 'FAIL ') + n)
    bad = [n for n, k in res if not k]
    print('%d of %d OK' % (len(res) - len(bad), len(res)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
