#!/usr/bin/env python3
"""mklinks_v1.py (AB1 for the JUDGE, 5 Oct 2026, PAPER F258): a new folder of links to the readers' packs a T5 read, so a reader that
finds no pack builds it on the WDBLACK, never on the Mac's internal disk. For every regular file under SRC whose name starts with a day
FIRST..LAST (YYYYMMDD), DST/<the same relative path> is made a symbolic link to it. DST must not exist (a new folder). Writes only DST.
  python3 mklinks_v1.py SRC DST FIRST LAST"""
import os, re, sys


def main():
    src, dst, first, last = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3], sys.argv[4]
    if os.path.exists(dst):
        raise SystemExit('DST exists: %s' % dst)
    os.makedirs(dst)
    n = 0; streams = {}
    for root, dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        for f in files:
            m = re.match(r'(\d{8})', f)
            if not m or not (first <= m.group(1) <= last):
                continue
            p = os.path.join(root, f)
            if not os.path.isfile(p):
                continue
            d = os.path.join(dst, rel) if rel != '.' else dst
            os.makedirs(d, exist_ok=True)
            os.symlink(p, os.path.join(d, f)); n += 1
            k = rel.split(os.sep)[0]; streams[k] = streams.get(k, 0) + 1
    print('LINKS %d from %s to %s (days %s to %s): %s' % (n, src, dst, first, last,
          ', '.join('%s %d' % kv for kv in sorted(streams.items()) if not re.match(r'^[0-9A-Z]+$', kv[0])) or 'none by stream'), flush=True)


if __name__ == '__main__':
    main()
