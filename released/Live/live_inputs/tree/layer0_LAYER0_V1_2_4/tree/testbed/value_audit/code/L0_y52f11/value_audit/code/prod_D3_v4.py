#!/usr/bin/env python3
"""prod_D3_v4.py (LAYERS, 15 Oct 2026, PAPER F258). EDITION 4 OF THE PRODUCER OF D3 book_depth, for the year home L0_y52f11 only (the 2026
line untouched): edition 3 (prod_D3_v3.py adfde679019d2cf7, on prod_D3_v2.py 87212b0fca4b0a1c and prod_D3_v1.py 8a33e29245c596df)
imported whole and unchanged, with ONE RULE added (EDGE1's ruling 15 Oct 00:52:51Z (1), CARD_D3 V4 'NO_LEVELS widened'; FAILURES_V7 152):
  A ROW IN FORCE WITH NO LEVEL ON ONE SIDE IS NOT A BOOK. A book_snapshot_25 row whose pack row counts no filled bid level (nb 0) or no
  filled ask level (na 0), and a quotes row whose bid price or ask price is 0, gives the reason NO_LEVELS where edition 3 read its
  levels: every coin setting S01 to S15 of that coin at e is EMPTY with NO_LEVELS (S13 and S14 also when the row in force at e - 60 s
  is one-sided; S01.quotes_off and S15.quotes_off from the quotes row), and the coin is left out of S16, S16.coverage, S17 and their
  .quotes_off (market_at() already leaves out every coin with a reason). Never 0, never a number from one side. A BAD row keeps
  BAD_INPUT (that reason first, as edition 1 checks it first).
The cause it ends: 10 Oct 2025, FILUSDT had no bid level 21:18:08.500Z to 21:45:10.350Z (12,636 rows, bad 0): edition 1's coin_vals()
took median() of an empty list at S11 (IndexError) and the whole day of D3 failed for every coin.
HOW: edition 1's book_fetch and quote_fetch are wrapped (their rows unchanged; a good one-sided row turned into ('NO_LEVELS', None)) and
put into edition 1's module, with coin_job, so a worker process (spawn) that unpickles coin_job imports THIS module and gets the same
wrap. Nothing else changes: on a day with no one-sided row every value is edition 3's, byte for byte.
  day(D), at(e_us, coin) and stamp_rows(name, rows, manifest, D) as edition 3; PRODUCER names this file first."""
import hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from prod_D3_v3 import *                                          # noqa: F401,F403 (day, at and every rule of editions 1 to 3)
import prod_D3_v3 as V3
V2 = V3.V2
V1 = V3.V1
PRODUCER = [os.path.abspath(__file__)] + V3.PRODUCER

_book_fetch1 = getattr(V1, '_book_fetch_ed1', V1.book_fetch)
_quote_fetch1 = getattr(V1, '_quote_fetch_ed1', V1.quote_fetch)
_coin_job1 = getattr(V1, '_coin_job_ed1', V1.coin_job)
V1._book_fetch_ed1, V1._quote_fetch_ed1, V1._coin_job_ed1 = _book_fetch1, _quote_fetch1, _coin_job1


def one_sided_book(pk, i):
    """a book_snapshot_25 pack row with no filled level on one side (the pack's nb or na is 0)"""
    return int(pk['nb'][i]) == 0 or int(pk['na'][i]) == 0                                   # M:r19_no_level_on_a_side


def one_sided_quote(pk, i):
    """a quotes pack row whose bid price or ask price is 0"""
    return int(pk['bid_px'][i]) == 0 or int(pk['ask_px'][i]) == 0                           # M:r19_no_level_on_a_side_quotes


def book_fetch(rd):
    f1 = _book_fetch1(rd)

    def f(d, pk, rows):
        out = f1(d, pk, rows)
        return [('NO_LEVELS', None) if o[0] is None and one_sided_book(pk, i) else o for o, i in zip(out, rows)]   # M:r19_not_a_book
    return f


def quote_fetch(d, pk, rows):
    out = _quote_fetch1(d, pk, rows)
    return [('NO_LEVELS', None) if o[0] is None and one_sided_quote(pk, i) else o for o, i in zip(out, rows)]   # M:r19_not_a_book_quotes


def coin_job(job):
    return _coin_job1(job)


V1.book_fetch, V1.quote_fetch, V1.coin_job = book_fetch, quote_fetch, coin_job               # M:r19_in_edition_1s_module


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (edition 2's rule: max_staleness 15 s, 30 s for the quotes beside) with this edition's PRODUCER"""
    src = [('SOURCE_D3_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = V2.QSTALE_S if name.endswith('.quotes_off') else V1.STALE_S                       # M:r15_quotes_beside_max_staleness_30s
    return [V1.ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, ms, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
