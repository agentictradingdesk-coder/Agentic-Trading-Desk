#!/usr/bin/env python3
"""ll_keep_v1.py (LIVE4 V72, 2 Nov 2026; plan decision 7: 2 days on the Mac, then moved): day folders of this tool's own exports older than 2 UTC days move to the archive drive, copied and read back by sha256 before the Mac copy goes. Only folders named day=YYYYMMDD under the roots given. Never raw data. A missing drive moves nothing.
  python3 -B ll_keep_v1.py <archive root> <export root> ..."""
import hashlib, os, re, shutil, sys, time


def tree_sha(p):
    """sha256 of every file's name and bytes, read back from disk"""
    h = hashlib.sha256()
    for name in sorted(os.listdir(p)):
        h.update(name.encode())
        with open(os.path.join(p, name), 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''):
                h.update(b)
    return h.hexdigest()


arch, *roots = sys.argv[1:]
if not os.path.isdir(os.path.dirname(arch)):
    print('archive drive missing: nothing moved'); sys.exit(0)
cut = time.strftime('%Y%m%d', time.gmtime(time.time() - 2 * 86400)); n = 0
for r in roots:
    for name in sorted(os.listdir(r)):
        if not re.fullmatch(r'day=\d{8}', name) or name[4:] >= cut:
            continue
        a, b = os.path.join(r, name), os.path.join(arch, os.path.basename(r), name); os.makedirs(os.path.dirname(b), exist_ok=True)
        if os.path.exists(b):
            print('already there, left both', b); continue
        shutil.copytree(a, b + '.part')
        if tree_sha(a) != tree_sha(b + '.part'):
            print('read back differs, kept on the Mac', a); continue
        os.rename(b + '.part', b)
        if tree_sha(a) != tree_sha(b):                      # read again from its final name, and the Mac copy unchanged meanwhile
            print('read back differs after the rename, kept on the Mac', a); continue
        shutil.rmtree(a); n += 1; print('moved', a, b, flush=True)
print('KEEP done, moved', n)
