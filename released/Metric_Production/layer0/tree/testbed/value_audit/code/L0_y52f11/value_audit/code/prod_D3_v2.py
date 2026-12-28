#!/usr/bin/env python3
"""prod_D3_v2.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build), edition 2 of THE PRODUCER OF D3 book_depth:
edition 1 (prod_D3_v1.py 8a33e29245c596df) imported whole and unchanged (day(), at() and every rule of it are its own: T1 and the six
breaks ran on them, job 5049), with one fix the T4 check found: stamp_rows() gives the quotes beside ('<setting>.quotes_off') the
max_staleness of the quotes stream, 30 s, as registers/CARD_D3_V3.md part 2 states it (the stamp table: '15 s (the book's normal gap);
30 s for the quotes beside'); edition 1 stamped every row 15 s. PRODUCER names both files.
  day(D), at(e_us, coin) and stamp_rows(name, rows, manifest, D) as edition 1."""
import hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from prod_D3_v1 import *                                          # noqa: F401,F403 (day, at and every rule of edition 1)
import prod_D3_v1 as V1
PRODUCER = [os.path.abspath(__file__)] + V1.PRODUCER
QSTALE_S = 30                                                                              # M:r15_quotes_beside_max_staleness_30s


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; max_staleness 15 s, 30 s for the quotes beside; source = the day's manifest"""
    src = [('SOURCE_D3_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = QSTALE_S if name.endswith('.quotes_off') else V1.STALE_S                          # M:r15_quotes_beside_max_staleness_30s
    return [V1.ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, ms, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
