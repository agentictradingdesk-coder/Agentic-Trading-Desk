#!/usr/bin/env python3
"""digest_rows_v1.py (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR E1R 21:52:59Z on (M)): the T5 rows digest of the parts members C8, C9,
C10, C11, COIN_C1 and COIN_C3, as day_build member_parts calls it (digest(out, '')). The function is the 7 lines the 6 provers
prove_C8_v1, prove_C9_v1, prove_C10_v1, prove_C11_v1, prove_COIN_C1_v1, prove_COIN_C3_v1 share (fec7bc9de35a9a8f), copied unchanged, so
the digest of a row's output is the same number; this module imports no producer, so loading it loads nothing old."""
import hashlib


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for n in sorted(out):
        h.update(n.encode())
        for r in out[n]:
            h.update(repr(r).encode())
    return h.hexdigest()[:16]
