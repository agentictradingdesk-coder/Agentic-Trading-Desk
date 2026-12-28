#!/usr/bin/env python3
"""bin/make_dc_allow_v1.py (Daily_Build / daily_chain V1.0, LAYERS 31 Oct 2026): writes this home's PATH_ALLOW.tsv from the kit's path scan,
never typed (layer 0's method, make_layer0_allow_v1). Every machine path the scan finds gets one line per (file, root) with its reason:
  SHIM     a dev path in a copied file (tree/): read through bin/dc_shim_v1.py as this home's copy when the copy is here; else data the
           settings allow by name (ALLOW_DATA) or never opened (the isolation logs of the release's units and dry run are empty)
  DATA     another machine path in a copied file (copied exactly; the data stay outside the release, the owner 31 Oct 00:40 Berlin)
  OWN      this home's own code names the dev data roots (board, notes, receipts, runner, recorder), the two roots the shim maps, the
           installs' current folders (the owner's release law) or a data store the steps write
  RECORD   a table or document of this home names the path as text (VENDOR_PLAN, TOOLS_R1, the docs)
  PLANTED  a unit test plants this text
  BUILD    this maker names the roots it sorts
  python3 -B bin/make_dc_allow_v1.py [<home>]      writes <home>/PATH_ALLOW.tsv (refused if it exists: move the old one aside first)"""
import os, re, sys
HOME = os.path.realpath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.join(HOME, 'bin'))
import path_scan_v1 as PS                                                           # noqa: E402  (its PAT, EXT, SKIP_*: the same scan)
DEV = ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics', '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics')
KEYS = DEV + ('${HOME_DIR}/dev/TradingPlatform_repo', '${HOME_DIR}/dev/TradingPlatform', '${HOME_DIR}/dev', '${HOME_DIR}/volat_release',
              '${HOME_DIR}/volat_store', '${HOME_DIR}/Documents/GitHub', '${HOME_DIR}/Library')
OWN = ('daily_chain.sh', 'code/', 'templates/', 'bin/dc_shim_v1.py', 'bin/dcsite/')
REC = ('VENDOR_PLAN.tsv', 'TOOLS_R1.tsv', 'README.md', 'ARCHITECTURE.md', 'SCOPE.md', 'REQUIREMENTS.md', 'CHANGELOG.md', 'TOOL_CHECKLIST.md', 'RUN_PROOF.md', 'BASELINE.tsv')
WHY = {'SHIM': 'SHIM: a dev path in a copied file: read through bin/dc_shim_v1.py as this home\'s copy when the copy is here; else data the settings allow by name or never opened (the isolation logs of the units and the dry run)',
       'DATA': 'DATA: a machine path in a copied file, copied exactly; the data stay outside the release (the owner 31 Oct 00:40 Berlin)',
       'OWN': 'OWN: this home names the dev data roots (board, notes, receipts, runner, recorder), the shim\'s two roots, the installs\' current folders or a store the steps write',
       'RECORD': 'RECORD: a table or document of this home names this path as text; never opened by a run',
       'PLANTED': 'PLANTED: a unit test plants this text',
       'BUILD': 'BUILD: this maker names the roots it sorts; no run opens them'}


def key(t):
    for k in KEYS:
        if t == k or t.startswith(k + '/'):
            return k
    m = re.match(r'^(/Volumes/[^/]+)', t)
    return m.group(1) if m else t


def kind(rel, k):
    if rel == 'bin/make_dc_allow_v1.py':
        return 'BUILD'
    if rel.startswith('tests/'):
        return 'PLANTED'
    if rel.startswith('tree/'):
        return 'SHIM' if k in DEV else 'DATA'
    if rel.startswith(OWN):
        return 'OWN'
    if rel in REC or rel.endswith('.md'):
        return 'RECORD'
    return 'OWN'


def main():
    out = os.path.join(HOME, 'PATH_ALLOW.tsv')
    if os.path.exists(out):
        print('REFUSED: %s exists (move it aside first)' % out); return 2
    seen = {}
    for root, dirs, files in os.walk(HOME):
        rr = os.path.relpath(root, HOME)
        dirs[:] = sorted(d for d in dirs if d not in PS.SKIP_DIRS and not (rr == '.' and d == 'settings'))
        for f in sorted(files):
            if not f.endswith(PS.EXT) or f in PS.SKIP_FILES or f.startswith('RELEASE_') or '.pre_STRATEGY_' in f:   # the scan's own skips
                continue
            p = os.path.join(root, f); rel = os.path.relpath(p, HOME)
            for line in open(p, encoding='utf-8', errors='replace'):
                for m in PS.PAT.finditer(line):
                    k = key(m.group(0))
                    seen.setdefault((rel, k), kind(rel, k))
    n = {}
    with open(out, 'x') as f:
        f.write('# PATH_ALLOW.tsv (Daily_Build / daily_chain V1.0): written by bin/make_dc_allow_v1.py from the path scan, never typed; the only machine paths\n'
                '# bin/path_scan_v1.py accepts here, one line per file and root, each with its reason (the maker\'s docstring).\nfile\ttext\twhy\n')
        for (rel, k), w in sorted(seen.items()):
            f.write('%s\t%s\t%s\n' % (rel, k, WHY[w])); n[w] = n.get(w, 0) + 1
    print('PATH_ALLOW written: %d lines (%s)' % (len(seen), ', '.join('%s %d' % kv for kv in sorted(n.items()))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
