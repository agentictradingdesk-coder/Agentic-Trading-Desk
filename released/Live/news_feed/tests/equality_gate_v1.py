"""equality_gate_v1.py (news_feed V1.2, LIVE4 31 Oct 2026): the change and refactor gate (ARCHITECTURE.md section 12.4). Compares two
roots written by equality_scenario_v1.py (the old edition's code and the new one's on the same planted inputs): the same files, each one
byte-identical. Nothing is masked: the scenario passes fixed words for the two code identities the sealer writes (code_sha16,
sources_sha16), so every byte is the engine's.
usage: python3 -B equality_gate_v1.py <old root> <new root>      rc 0 EQUAL, rc 1 DIFFERENT (the first differences named)"""
import hashlib
import os
import sys


def files(root):
    out = {}
    for d, _, ns in os.walk(root):
        for n in ns:
            p = os.path.join(d, n)
            with open(p, 'rb') as f:
                out[os.path.relpath(p, root)] = hashlib.sha256(f.read()).hexdigest()
    return out


def main(a, b):
    fa, fb = files(a), files(b)
    only_a = sorted(set(fa) - set(fb)); only_b = sorted(set(fb) - set(fa))
    diff = sorted(p for p in set(fa) & set(fb) if fa[p] != fb[p])
    total = len(set(fa) | set(fb))
    if only_a or only_b or diff:
        print('DIFFERENT: %d files; only old %d %s; only new %d %s; differ %d %s' % (total, len(only_a), only_a[:5], len(only_b), only_b[:5],
                                                                                    len(diff), diff[:5]))
        return 1
    allsha = hashlib.sha256(''.join('%s %s\n' % (p, fa[p]) for p in sorted(fa)).encode()).hexdigest()[:16]
    print('EQUAL: %d files byte-identical (all files sha16 %s)' % (total, allsha))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
