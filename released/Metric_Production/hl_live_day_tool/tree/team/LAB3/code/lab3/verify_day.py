"""lab3/verify_day.py (LAB2, builder, 19 Oct 2026). Standard Python. Reads back every block a day's manifests name and checks it: the
slot passes its crc32, and length, rows and crc32 equal the manifest line. The builder's own check (LAB4's C1 is the independent one).
Usage: python3 -B -m lab3.verify_day <root> <day>   -> one line a manifest and a total; exit 1 if any block fails."""
import os, re, sys, zlib
from . import binfmt
from .rows import _path

KINDS = ('l0bin_', 'x1_', 'lab_')                               # a series manifest: code coin rows bytes crc32 dup

def _table(root, ddir, m, day):
    """table_<T>.tsv (lab3.tables): its first line '# lab3 table <T> <D> ... rows N bytes B crc32 C ...' against the day's T1/T2 block"""
    with open(os.path.join(ddir, m)) as fh:
        head = fh.readline()
    table = m[len('table_'):-len('.tsv')]
    h = re.match(r'# lab3 table (\S+) (\d+) source .* rows (\d+) bytes (\d+) crc32 ([0-9a-f]{8}) files \d+ seconds', head)
    b = binfmt.read_day(os.path.join(root, 'tables', table, '%s.bin' % str(day)[:4]), day)
    good = (h is not None and h.group(1) == table and h.group(2) == str(day) and b is not binfmt.NOT_BUILT
            and b[:2] in (binfmt.TMAGIC, binfmt.T2MAGIC) and len(b) == int(h.group(4))
            and binfmt.BHEAD.unpack_from(b, 0)[1] == int(h.group(3)) and '%08x' % zlib.crc32(b) == h.group(5))
    return (m, int(good), int(not good), [] if good else [table])

def verify_day(root, day):
    """one (manifest, ok, bad, first bad names) a manifest of the day: the series kinds (l0bin_, x1_, lab_) block by block, a
    table_<T>.tsv by its one block (J23721: v1 read every .tsv as a series manifest and crashed on table_PCT24.tsv); other .tsv not read"""
    ddir = os.path.join(root, 'days', str(day)); out = []
    for m in sorted(f for f in os.listdir(ddir) if f.endswith('.tsv')):
        if m.startswith('table_'):
            out.append(_table(root, ddir, m, day)); continue
        if not m.startswith(KINDS):
            continue
        ok = bad = 0; bads = []
        with open(os.path.join(ddir, m)) as fh:
            for line in fh:
                if line.startswith('#') or line.startswith('code\t') or not line.strip():
                    continue
                code, coin, rows, nbytes, crc, _dup = line.rstrip('\n').split('\t')
                b = binfmt.read_day(_path(root, code, coin, day), day)
                good = (b is not binfmt.NOT_BUILT and len(b) == int(nbytes) and binfmt.block_rows(b) == int(rows)
                        and '%08x' % zlib.crc32(b) == crc)
                if good:
                    ok += 1
                else:
                    bad += 1; bads.append('%s %s' % (code, coin))
        out.append((m, ok, bad, bads[:5]))
    return out

if __name__ == '__main__':
    root, day = sys.argv[1], sys.argv[2]; res = verify_day(root, day); tb = 0
    for m, ok, bad, bads in res:
        tb += bad
        print('%s ok %d bad %d %s' % (m, ok, bad, ' '.join(bads)))
    print('VERIFY %s %s manifests %d blocks ok %d bad %d' % (root, day, len(res), sum(r[1] for r in res), tb))
    sys.exit(1 if tb else 0)
