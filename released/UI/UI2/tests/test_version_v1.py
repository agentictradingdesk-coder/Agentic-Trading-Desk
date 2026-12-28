#!/usr/bin/env python3
"""test_version_v1.py (UI2 V2.31, UI seat, 1 Nov 2026; guard G16 ONE EDITION NAME): the edition is written in five places and they
must agree: ui2.sh VERSION=, TOOL.json "edition", the README title "(Vx.y", the ARCHITECTURE title "UI2 Vx.y" and the CHANGELOG's
newest entry "- Vx.y". WHY: V2.29 and V2.30 shipped with ui2.sh still saying VERSION=V2.28 (the server's own answer named the wrong
edition; UI journal 1 Nov). TEETH: a copy of ui2.sh with another VERSION fails.
USE: python3 -B test_version_v1.py <home>      exit 0 = PASS"""
import json
import os
import re
import sys


def names(home, sh_text=None):
    rd = lambda f: open(os.path.join(home, f), encoding='utf-8').read()
    sh = sh_text if sh_text is not None else rd('ui2.sh')
    out = {}
    m = re.search(r'^VERSION=(V\d+\.\d+)\b', sh, re.M); out['ui2.sh VERSION'] = m.group(1) if m else None
    out['TOOL.json edition'] = json.loads(rd('TOOL.json')).get('edition')
    m = re.search(r'\((V\d+\.\d+)\b', rd('README.md').splitlines()[0]); out['README title'] = m.group(1) if m else None
    m = re.search(r'UI2 (V\d+\.\d+)\b', rd('ARCHITECTURE.md').splitlines()[0]); out['ARCHITECTURE title'] = m.group(1) if m else None
    m = re.search(r'^- (V\d+\.\d+) ', rd('CHANGELOG.md'), re.M); out['CHANGELOG newest'] = m.group(1) if m else None
    return out


def main():
    home = os.path.abspath(sys.argv[1])
    n = names(home)
    same = len(set(n.values())) == 1 and None not in n.values()
    print('%s V1 the edition is one name: %s' % ('PASS' if same else 'FAIL', ', '.join('%s %s' % kv for kv in n.items())))
    bent = re.sub(r'^VERSION=V\d+\.\d+', 'VERSION=V0.1', open(os.path.join(home, 'ui2.sh')).read(), count=1, flags=re.M)
    b = names(home, bent)
    teeth = len(set(b.values())) > 1
    print('%s V2 teeth: ui2.sh with VERSION=V0.1 is told apart' % ('PASS' if teeth else 'FAIL'))
    ok = same and teeth
    print('VERSION %s: %s' % ('PASS' if ok else 'FAIL', n['TOOL.json edition']))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
