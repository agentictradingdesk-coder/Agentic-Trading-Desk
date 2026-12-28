#!/usr/bin/env python3
"""prod_D3_v3.py (P1B for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build), EDITION 3 OF THE PRODUCER OF D3 book_depth, from
registers/CARD_D3_V4.md and registers/SETTINGS_D3_V2.tsv: edition 2 (prod_D3_v2.py 87212b0fca4b0a1c, on prod_D3_v1.py 8a33e29245c596df)
imported whole and unchanged: day(), at() and every rule are edition 2's (T1 49 cases and 6 breaks, job 5049; T3 82,080 values 0 differ,
T4, T5 0756ff7776b094e5, job 5058). New: the kept row of D3 in the definitions file (DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 row 4,
K; the owner's ruling 5, OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100): cube_market.mkt_depth = the median across roster coins of
the top-of-book USD, the twin of S16 depth, the same setting (rule 12, O1 RULED A): no new number. SETTINGS_D3_V2.tsv names the ruling;
its columns that rule a value are checked equal to SETTINGS_D3_V1.tsv's (which edition 1 reads) when this module loads, so the rules
read the settings this edition names. PRODUCER names this file, both settings files and edition 2's files.
  day(D), at(e_us, coin) as edition 2; stamp_rows(name, rows, manifest, D) as edition 2 with this edition's PRODUCER."""
import csv, hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from prod_D3_v2 import *                                          # noqa: F401,F403 (day, at and every rule of editions 1 and 2)
import prod_D3_v2 as V2
V1 = V2.V1
SETTINGS2 = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_D3_V2.tsv'))
SET2 = [r for r in csv.DictReader((l for l in open(SETTINGS2) if not l.startswith('#')), delimiter='\t')]
RULE_COLS = ('setting', 'measure', 'scope', 'window_ends_at', 'stream', 'decimals')
if [tuple(r[c] for c in RULE_COLS) for r in SET2] != [tuple(r[c] for c in RULE_COLS) for r in V1.SET]:
    raise SystemExit('SETTINGS_D3_V2.tsv differs from SETTINGS_D3_V1.tsv in a column that rules a value')   # M:r12_same_settings
TWIN = {'cube_market.mkt_depth': 'S16'}                                                     # M:r12_mkt_depth_is_S16_O1_ruled
PRODUCER = [os.path.abspath(__file__), SETTINGS2] + V2.PRODUCER


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (edition 2's rule: max_staleness 15 s, 30 s for the quotes beside) with this edition's PRODUCER"""
    src = [('SOURCE_D3_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = V2.QSTALE_S if name.endswith('.quotes_off') else V1.STALE_S                       # M:r15_quotes_beside_max_staleness_30s
    return [V1.ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, ms, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
