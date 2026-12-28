#!/usr/bin/env python3
"""test_no_owner_v1.py -- guard G16 of the UI2 release (V2.107): no person's name, no quoted words attributed to the owner and no chat
message id in any text file of the home. Comments say what the code does, never who asked for it.
usage: python3 tests/test_no_owner_v1.py <home>     exit 0 PASS, 1 FAIL (each line listed)
Known lines that only look like a quote (a contract's "owner" field, a licence) are listed in docs/NO_OWNER_ALLOW.tsv by file and text."""
import os, re, sys
NAME = re.compile("(?i)" + ("|".join(re.escape(n.strip()) for n in os.environ.get("PRIVATE_NAMES", "").split(",") if n.strip()) or "(?!)"))   # the names come from outside: a program that holds them gives them away
MSG = re.compile(r"cmsg_[A-Za-z0-9]{10,}")
QUOTE = re.compile(r"""(?i)\b(?:the owner|owner|his words|he said|he asked|he wrote)\b(?!["'\]])[^"\u201c\n]{0,80}(?<!")["\u201c](?!"")"""
                   r"""|(?<![\w:])\d\d:\d\d(?::\d\d)?Z:?\s+\*?["\u201c]""")
HOME = re.compile('/' + 'Users' + r'/[a-z]+/')   # a machine path is the settings' business, not a name in the text
SKIP_DIRS = {'.twins', '__pycache__', '.git', 'runs', 'node_modules', 'tree', 'tree_old'}   # tree: exact pinned copies of other seats' code, cleaned at their source
BIN = ('.png', '.jpg', '.gif', '.parquet', '.gz', '.tgz', '.ico', '.woff', '.woff2', '.pyc', '.db', '.sqlite', '.bin')


def allowed(home):
    p = os.path.join(home, 'docs', 'NO_OWNER_ALLOW.tsv')
    out = set()
    if os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            if l.strip() and not l.startswith('#'):
                f, _, text = l.rstrip('\n').partition('\t'); out.add((f, text))
    return out


def scan(home):
    ok, hits = allowed(home), []
    for r, d, fs in os.walk(home):
        d[:] = [x for x in d if x not in SKIP_DIRS]
        for f in fs:
            p = os.path.join(r, f); rel = os.path.relpath(p, home)
            if f.endswith(BIN) or '.pre_' in f or f.startswith('LICENSE') or f in ('BASELINE.tsv', 'NO_OWNER_ALLOW.tsv', 'test_no_owner_v1.py') or os.path.islink(p): continue
            try: lines = open(p, encoding='utf-8').read().splitlines()
            except (UnicodeDecodeError, OSError): continue
            for i, l in enumerate(lines, 1):
                for kind, rx in (('name', NAME), ('message id', MSG), ('owner quote', QUOTE)):
                    if rx.search(HOME.sub('/HOME/', l)) and (rel, l.strip()) not in ok:
                        hits.append((kind, rel, i, l.strip()[:150])); break
    return hits


if __name__ == '__main__':
    h = scan(sys.argv[1])
    for x in h: print('%s\t%s:%d\t%s' % x)
    print('G16 NO_OWNER %s: %d lines' % ('PASS' if not h else 'FAIL', len(h)))
    sys.exit(1 if h else 0)
