#!/usr/bin/env python3
"""A file or folder fit to publish holds no person's name, no chat message id, no dated quote of the owner, no bad word and no trading rule.

usage: python3 tools/check_publish_clean.py <file or folder> [--paths]      --paths: machine paths as well
exit 0 clean, 1 with every line that is not
why: book chapter 22
What must stay private stands in team.local.toml, which is never published: [private] names = ["...", "..."] and strategies = ["...", "..."];
or in PRIVATE_NAMES and PRIVATE_STRATEGIES, with commas between them. It is not in here: a program that says which name it looks for gives the
name away. A name counts wherever it stands, also in the middle of a word, because in a program the word before it may be the "t" of a tab.
A trading rule is found by its shape: the head of a table that says which strategy reads a number and by what rule, or a text (no program)
in which something is bought, sold, entered or skipped when a number is reached. A rule in other words is not found: read what you publish.
Lines that only look like one of these are listed in PUBLISH_ALLOW.tsv, with the reason (a * in the name of the file stands for anything).
"""
import fnmatch
import os
import re
import sys
import tomllib

LAB = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
P = {'message id': re.compile(r'cmsg_01(?!(\w)\1{9})[A-Za-z0-9]{10,}'),
     'dated quote': re.compile(r'''(?i)\b(?:the owner|owner|his words)\b[^"\n\u201c]{0,40}\b(?:\d{1,2}:\d\d|\d{1,2} (?:Oct|Nov|Dec)|20\d{6})[^"\n\u201c]{0,40}["\u201c]|(?<![\w:])\d\d:\d\d(?::\d\d)?Z:?\s+\*?["\u201c]'''),
     'owner quote': re.compile(r'''(?i)\b(?:the owner|his words|his word|owner's words)\s*[:,]?\s*["\u201c][A-Za-z]|\(\s*via \w+, "'''),
     'left fragment': re.compile(r'Earlier, \.|\d\d:\d\d-\.|\(\s+via\b|^\s*why:\s*\.?\s*$|\(and \)|^\s*[-*] [.:](?:\s|$)'),
     'bad word': re.compile(r'(?i)\b(f' + r'uck\w*|s' + r'hit\w*|c' + r'rap|bulls' + r'hit|wtf)\b')}
ACT = r'(?:enters?|skips?|buys?|sells?|go(?:es)? (?:long|short)|stays? out)'
THAN = r'(?:above|below|over|under|at least|at most|more than|less than|between|in (?:the )?(?:top|bottom|fifths?|quintiles?|class(?:es)?)|[<>\u2264\u2265]=?|reaches|crosses)'
CLASS = r'(?:fifths?|quintiles?|class(?:es)?) \d(?: (?:or|and|to) \d)?'
RULE = re.compile('|'.join((r'(?i:^\s*(?:\*\*|#+ ).*\bby what rule\b)', r'(?i:^\s*\|\s*reader\s*\|\s*reads\s*\|\s*rule\s*\|)', r'\b(?:ENTER|SKIP)S? (?:when|if|on|at)\b',
                            r'(?i:\b' + ACT + r'\b[^.|;]{0,25}\b(?:when|if|once|unless)\b[^.|;]{0,80}?' + THAN + r'[^.|;]{0,12}\d)',
                            r'(?i:\b' + ACT + r'\b[^.|;]{0,20}\b(?:at|on|in) ' + CLASS + r'|\b' + CLASS + r'\b[^.|;]{0,40}\b(?:enters?|skips?)\b)')))
TEXTS = ('.md', '.txt', '.tsv', '.csv', '.toml', '.yaml', '.yml', '.json')
EMPTY = re.compile(r'\s*[-*]\s*$')
HOME = re.compile('/' + 'Users' + r'/[a-z]+')
SELF = os.path.basename(__file__)
with open(os.path.join(os.path.dirname(os.path.realpath(__file__)), 'PUBLISH_ALLOW.tsv'), encoding='utf-8') as _fh:
    ALLOW = [row.rstrip('\n').split('\t')[:2] for row in _fh][1:]


def private(key):
    """What this computer keeps to itself: the persons ("names") or the own strategies ("strategies")."""
    said = os.environ.get('PRIVATE_' + key.upper(), '').split(',')
    page = os.path.join(LAB, 'team.local.toml')
    if os.path.isfile(page):
        with open(page, 'rb') as fh:
            said += tomllib.load(fh).get('private', {}).get(key, [])
    return sorted({n.strip() for n in said if n.strip()})


KNOWN = {'name': private('names'), 'own strategy': private('strategies')}
P = {**{kind: re.compile('(?i)' + '|'.join(map(re.escape, said))) for kind, said in KNOWN.items() if said}, **P}


def empty_point(rows, i):
    """A point of a list with nothing behind it, on a page. A list inside a list begins like this too: then the next line stands deeper."""
    if not EMPTY.match(rows[i]):
        return False
    after = rows[i + 1] if i + 1 < len(rows) else ''
    return not after.strip() or len(after) - len(after.lstrip()) <= len(rows[i]) - len(rows[i].lstrip())


def lines(path, paths):
    out = []
    try:
        with open(path, encoding='utf-8') as fh:
            rows = fh.read().splitlines()
    except (UnicodeDecodeError, OSError):
        return out
    kinds = list(P.items()) + ([('trading rule', RULE)] if path.lower().endswith(TEXTS) else []) + ([('home path', HOME)] if paths else [])
    for i, line in enumerate(rows):
        seen = line if paths else HOME.sub('/HOME', line)
        kind = next((k for k, rx in kinds if rx.search(seen)), None) or ('left fragment' if path.endswith('.md') and empty_point(rows, i) else None)
        if kind:
            out.append((kind, path, i + 1, line.strip()))
    return out


def twice(path, root):
    """A link to a file inside the same folder: that file is read at its own place."""
    return os.path.islink(path) and os.path.realpath(path).startswith(os.path.realpath(root) + os.sep)


def main(a):
    root, paths = a[0], '--paths' in a
    files = [root] if os.path.isfile(root) else [os.path.join(r, f) for r, d, fs in os.walk(root) for f in fs
                                                  if '__pycache__' not in r and '.pre_' not in f and f != SELF and not twice(os.path.join(r, f), root)]
    hits = [h for f in files for h in lines(f, paths)
            if not any(fnmatch.fnmatchcase('/' + h[1].replace('__', '/'), '*/' + name) and part in h[3] for name, part in ALLOW)]
    for h in hits:
        print('%s\t%s:%d\t%s' % (h[0], h[1], h[2], h[3][:200]))
    for kind, key in (('name', 'names'), ('own strategy', 'strategies')):
        if not KNOWN[kind]:
            print(f'note: no {key} are known on this computer (team.local.toml, [private] {key}), so {key} were not looked for')
    print('PUBLISH_CLEAN %s: %d files, %d lines' % ('PASS' if not hits else 'FAIL', len(files), len(hits)))
    return 1 if hits else 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
