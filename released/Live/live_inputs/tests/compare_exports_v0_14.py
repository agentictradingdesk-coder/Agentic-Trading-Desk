"""compare_exports_v0_14.py (live_inputs V0_14, LIVE4 lane KIT2): two export roots of the same process, minute by minute, for the minutes BOTH
wrote (an equal gate: V0_14 against V0_13 run side by side on the same recorder, and V0_14 after a WARM restart against a run that never
stopped). A row is (code, coin, as_of); compared: value, stale, setting (known_at is a publish time: never compared). Values equal as text,
or both numbers within 1e-12 relative (a float printed by another path). Prints per code the rows compared and differing, the first
differences, and 'EQUAL <n> rows' or 'DIFFER <n> of <m> rows'.
  python3 -B compare_exports_v0_14.py <root A> <root B> <day> [from_us] [to_us] [skip codes regex]"""
import glob, math, os, re, sys
a_root, b_root, day = sys.argv[1:4]; lo = int(sys.argv[4]) if len(sys.argv) > 4 else 0; hi = int(sys.argv[5]) if len(sys.argv) > 5 else 1 << 62
skip = re.compile(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6] else None


def load(root):
    out = {}
    for f in sorted(glob.glob(os.path.join(root, 'day=%s' % day, 'export_*.tsv'))):
        for l in open(f):
            a = l.rstrip('\n').split('\t')
            if len(a) < 8 or not a[2].isdigit():
                continue
            t = int(a[2])
            if lo <= t <= hi and (skip is None or not skip.search(a[0])):
                out[(a[0], a[1], t)] = (a[4], a[5], a[7])
    return out


def same(x, y):
    if x == y:
        return True
    if x[1:] != y[1:]:
        return False
    try:
        p, q = float(x[0]), float(y[0])
    except ValueError:
        return False
    return (math.isnan(p) and math.isnan(q)) or abs(p - q) <= 1e-12 * max(abs(p), abs(q), 1e-300)


A, B = load(a_root), load(b_root)
mins = sorted({k[2] for k in A} & {k[2] for k in B}); keep = set(mins)
keys = [k for k in A if k[2] in keep]; onlya = sum(1 for k in A if k[2] in keep and k not in B); onlyb = sum(1 for k in B if k[2] in keep and k not in A)
per = {}; first = []
for k in keys:
    if k not in B:
        continue
    c = per.setdefault(k[0], [0, 0]); c[0] += 1
    if not same(A[k], B[k]):
        c[1] += 1
        if len(first) < 12:
            first.append('%s %s %d: A %s | B %s' % (k[0], k[1], k[2], A[k], B[k]))
n = sum(c[0] for c in per.values()); bad = sum(c[1] for c in per.values())
print('minutes both wrote: %d (%s .. %s); rows compared %d; only in A %d, only in B %d' % (len(mins), mins[:1], mins[-1:], n, onlya, onlyb))
for code, (m, d) in sorted(per.items(), key=lambda kv: -kv[1][1])[:25]:
    if d:
        print('  %s: %d of %d differ' % (code, d, m))
for l in first:
    print('  DIFF ' + l)
print(('EQUAL %d rows' % n) if not bad and not onlya and not onlyb and n else ('DIFFER %d of %d rows (only A %d, only B %d)' % (bad, n, onlya, onlyb)))
sys.exit(0 if not bad and not onlya and not onlyb and n else 1)
