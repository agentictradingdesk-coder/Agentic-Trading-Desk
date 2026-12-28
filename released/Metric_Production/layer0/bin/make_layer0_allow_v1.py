#!/usr/bin/env python3
"""make_layer0_allow_v1.py (Metric_Production / layer0 V1.0, LAYERS 30 Oct 2026): writes this home's PATH_ALLOW.tsv from a path scan's output
(bin/path_scan_v1.py), never typed (H9). A machine path is allowed only for one of these reasons, each written on its row:
  RECORD      a table, record or document of the copies (.tsv, .json, .txt, .yaml, .md) names the path as text; never opened by this home
  DATA        copied code names a data path (/Volumes/..., ${HOME_DIR}/volat_store/...): machine-bound, read through the settings' roots on
              this Mac (V1.1 moves them to the settings)
  MAPPING     copied code names the bare dev root '${HOME_DIR}/dev' (the day build's VM path mapping); it opens nothing
  PLANTED     a unit test plants the text
  BUILD       this home's own build makers (bin/make_layer0_*.py) name the roots they rewrite or read when the home is built; layer0.sh never runs them
  UNUSED      (only with --proof <run folder>) copied code another file pins by sha16 names a dev path that no run of this home opens: the
              proof run (every producer, from this home) ended ISOLATION OK, nothing opened under FORBID by a step or a member; the copy
              stays exact (V1.1: its owner moves the path to the settings)
Any other dev-tree path in code is NOT allowed: it would read the dev tree (exit 3, listed).
  python3 -B bin/make_layer0_allow_v1.py <path scan output> [--proof <run folder of layer0.sh with ISOLATION OK>]
  exit 0 written; 3 a dev path in code left (written anyway, without it)"""
import os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
KIT_ROWS = ('tests/test_home_kit_v1.py\t/Users/someone/slots\tplanted text for the home kit\'s own tests (path scan and vendor patch)',
            'tests/test_home_kit_v1.py\t/Users/someone/data\tplanted text for the home kit\'s own tests (path scan and vendor patch)',
            'tests/test_home_kit_v1.py\t/Volumes/X\tplanted text for the home kit\'s own tests (path scan and vendor patch)',
            'tests/test_home_kit_v1.py\t/Volumes/ALLOWED/x\tplanted text for the home kit\'s own tests (path scan and vendor patch)',
            'tests/test_home_kit_v1.py\t/Users/x\tplanted text for the home kit\'s own tests (path scan and vendor patch)')


PROOF = None


def reason(f, t):
    code = f.endswith(('.py', '.sh'))
    if not code:
        return 'RECORD: a table, record or document of the copies names this path as text; never opened by this home'
    if f.startswith('bin/make_layer0_'):
        return 'BUILD: this home\'s build maker names the roots it rewrites or reads when the home is built; layer0.sh never runs it'
    if re.search(r'(^|/)test_[^/]*\.py$', f) or (f.endswith('year_isolation_v3.py') and t.startswith('${HOME_DIR}/dev/x/')):
        return 'PLANTED: a unit test plants this text'
    if t.rstrip('/') == '${HOME_DIR}/dev':
        return 'MAPPING: the bare dev root in a VM path mapping; it opens nothing'
    if not t.startswith('${HOME_DIR}/dev'):
        return 'DATA: a data path in copied code, machine-bound, read through the settings\' roots on this Mac (V1.1: from the settings)'
    if PROOF:
        return 'UNUSED: a dev path in copied code that no run of this home opens (%s: ISOLATION OK, every producer); the copy stays exact (V1.1: its owner moves it to the settings)' % PROOF
    return None


def main(a):
    global PROOF
    if len(a) == 3 and a[1] == '--proof':
        run = a[2]; log = os.path.join(run, 'JOB%s.log' % os.path.basename(run.rstrip('/'))[2:])
        txt = open(log, errors='replace').read() if os.path.isfile(log) else ''
        if 'ISOLATION OK' not in txt or 'ISOLATION FAILED' in txt:
            print('REFUSED PROOF_NOT_OK %s (no ISOLATION OK in %s)' % (run, log)); return 2
        PROOF = 'proof %s' % os.path.basename(run.rstrip('/')); a = a[:1]
    if len(a) != 1:
        print(__doc__.split('\n\n')[0]); return 2
    rows, bad = [], []
    for l in open(a[0], encoding='utf-8', errors='replace'):
        m = re.match(r'^MACHINE_PATH (.+?):(\d+): (\S+)', l.rstrip('\n'))
        if not m:
            continue
        f, t = m.group(1), m.group(3).replace('\\n', '')
        why = reason(f, t)
        if why is None:
            bad.append('%s:%s %s' % (f, m.group(2), t)); continue
        key = t if why.startswith(('MAPPING', 'PLANTED')) else '/'.join(t.split('/')[:4])
        if (f, key) not in [(x, y) for x, y, z in rows]:
            rows.append((f, key, why))
    with open(os.path.join(HERE, 'PATH_ALLOW.tsv'), 'w') as fh:
        fh.write('# PATH_ALLOW.tsv (Metric_Production / layer0 V1.0): written by bin/make_layer0_allow_v1.py from the path scan, never typed; the only machine paths bin/path_scan_v1.py accepts here, each with its reason.\nfile\ttext\twhy\n')
        for x, y, z in rows:
            fh.write('%s\t%s\t%s\n' % (x, y, z))
        for r in KIT_ROWS:
            fh.write(r + '\n')
    by = {}
    for x, y, z in rows:
        by[z.split(':')[0]] = by.get(z.split(':')[0], 0) + 1
    print('PATH_ALLOW: %d rows (%s); dev paths in code NOT allowed: %d%s' % (len(rows), ', '.join('%s %d' % kv for kv in sorted(by.items())), len(bad), (': ' + ' | '.join(bad[:10])) if bad else ''))
    return 3 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
