#!/usr/bin/env python3
"""digest_COIN_C1B_v1.py (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR E1R 21:52:59Z on (M)): the T5 rows digest of COIN_C1B, as
day_build member_parts calls it (digest(out, '')). canon() and digest() are prove_COIN_C1B_v1.py's (7949bf48b3a9e58c) lines 42 to 46 and its
digest(), copied unchanged, so the digest of a row's output is the same number; this module imports no producer."""
import hashlib
from decimal import Decimal


def canon(x):
    if isinstance(x, Decimal):
        s = format(x.normalize(), 'f')
        return '0' if s in ('-0', '0') else s
    return str(x)


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        for r in out[name]:
            h.update(repr((name, r[0], r[1], canon(r[2]) if r[2] is not None else None, r[3], r[4], r[5], r[6])).encode())
    return h.hexdigest()[:16]
