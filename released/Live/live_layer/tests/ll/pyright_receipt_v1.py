#!/usr/bin/env python3
"""pyright_receipt_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 8.1, 12.3; guard S07): makes
docs/receipts/PYRIGHT_code.txt where pyright runs (the cloud workspace; the Mac has none), so units can check it against code/ as it is.
  run 1, THE GATE: pyright on code/ with the home's pyrightconfig.json (Python 3.11): the V1.2 modules (ll_*.py) are checked; the V1.2
         copies (tests/ll/copies_v1.py: V1.1's text with path lines changed) are analysed for the types they give but their own
         diagnostics are in the config's "ignore" list (typing them is a change of their text: V1.3 and V1.4 refactor them). Must be 0.
  run 2, COUNTED: the same with nothing ignored: the copies' errors as V1.1's text has them, written down, never hidden.
The receipt names every module of code/ with its sha16 (S07 fails when code/ changes after it), both pyright lines and its exit code.
USE: python3 -B pyright_receipt_v1.py [pyright]     (default /root/.local/bin/pyright; exit 0 = run 1 has 0 errors)"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
CODE = os.path.join(HOME, 'code')
RECEIPT = os.path.join(HOME, 'docs', 'receipts', 'PYRIGHT_code.txt')
sys.path.insert(0, HERE)
import copies_v1 as CP          # noqa: E402


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def run(pyright, cfg):
    r = subprocess.run([pyright, '-p', cfg], capture_output=True, text=True, cwd=os.path.dirname(cfg))
    last = [l for l in r.stdout.splitlines() if re.match(r'^\d+ errors?, ', l)]
    per = {}
    for l in r.stdout.splitlines():
        m = re.match(r'^\s+/.*/code/([^:]+):\d+:\d+ - error', l)
        if m:
            per[m.group(1)] = per.get(m.group(1), 0) + 1
    return r.returncode, (last[-1].rstrip() if last else r.stdout[-200:]), per


def main(a):
    pyright = a[0] if a else '/root/.local/bin/pyright'
    ver = subprocess.run([pyright, '--version'], capture_output=True, text=True).stdout.strip()
    cfg_path = os.path.join(HOME, 'pyrightconfig.json'); cfg = json.load(open(cfg_path))
    want_ignored = sorted([d for d, _, _, _ in CP.COPIES if d.startswith('code/')] +
                          ['code/livelayer_v1_alarms_v5.py', 'code/livelayer_v1_engine_v17.py', 'code/livelayer_v1_shadow_v21.py'])   # V1.5: editions of copies, same text + the A02N lines
    if sorted(cfg.get('ignore', [])) != want_ignored:
        print('REFUSED: pyrightconfig.json ignore %s is not the V1.2 copies %s' % (cfg.get('ignore'), want_ignored)); return 2
    rc1, last1, per1 = run(pyright, cfg_path)
    t = tempfile.mkdtemp(prefix='ll_pyright_'); c2 = os.path.join(t, 'pyrightconfig.json')   # pyright wants relative paths: links
    for d in ('code', 'tree'):
        os.symlink(os.path.join(HOME, d), os.path.join(t, d))
    json.dump({k: v for k, v in cfg.items() if k != 'ignore'}, open(c2, 'w'))
    rc2, last2, per2 = run(pyright, c2)
    mods = sorted(n for n in os.listdir(CODE) if n.endswith('.py'))
    lines = ['# pyright receipt: Live/live_layer code/ (LIVE4 helper %s; ARCHITECTURE.md 12.3, guard S07 checks it against code/ now)' % time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
             '# where: the Mac (the pyright serena-live4 runs) or LIVE4\'s cloud workspace; remade by tests/ll/pyright_receipt_v1.py after every change of code/',
             '# %s; python 3.11; config: %s' % (ver, json.dumps(cfg, sort_keys=True)),
             '# files (sha16 = first 16 hex of sha256):']
    lines += ['#   code/%s %s' % (n, sha16(os.path.join(CODE, n))) for n in mods]
    lines += ['# run 2 (counted, nothing ignored): %s; per file: %s' % (last2, ', '.join('%s %d' % kv for kv in sorted(per2.items())) or 'none'),
              '# run 2 errors outside the copies: %d' % sum(v for k, v in per2.items() if 'code/' + k not in want_ignored),
              '# run 1 (the gate): the V1.2 modules checked, the copies\' own diagnostics ignored (their text is V1.1\'s)',
              last1, '# pyright exit code: %d' % rc1]
    os.makedirs(os.path.dirname(RECEIPT), exist_ok=True)
    if os.path.exists(RECEIPT):                                     # the older receipt kept beside, never removed
        os.rename(RECEIPT, RECEIPT + '.pre_HELPER_' + time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()))
    open(RECEIPT, 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[-6:]))
    return 0 if rc1 == 0 and last1.startswith('0 errors') else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
