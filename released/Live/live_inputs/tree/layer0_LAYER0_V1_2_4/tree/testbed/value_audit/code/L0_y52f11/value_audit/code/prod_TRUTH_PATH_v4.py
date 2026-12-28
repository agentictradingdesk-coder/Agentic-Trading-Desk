#!/usr/bin/env python3
"""prod_TRUTH_PATH_v4.py (TP3, the JUDGE lane, 6 Oct 2026). PAPER F258. EDITION 4 = edition 3 (prod_TRUTH_PATH_v3.py 938818ccf644cf8e,
imported whole and checked by its sha16 at import: fire_rows(), day(), at(), and every value, row, flag and order of edition 3's l0b()) on
THE ONE CLOCK of registers/CARD_TRUTH_PATH_V5.md rule 14 (the owner, quoted in hb/JUDGE.txt FOR CLK ; the JUDGE's one-clock rule there: one 5-second base grid aligned to 00:00:00 UTC, every as_of on that grid; FOR TP3 ): l0b(out, fires) = edition 3's rows in their order, each at as_of_us = known_at_us = grid(t), t the
moment edition 3 stamps it (its as_of_us = its known_at_us: e + W for a path point and an empty PATH, e for ENTRY, day()'s as_of for FILLED),
so never before it is known and at most 4.999999 s after; every row keeps its own moment in AT:<us> right after its STEP (a path point
edition 3's AT; ENTRY, FILLED and PATH AT:<t>, new in this edition). Nothing else changes.
  fire_rows, day, at   edition 1's, through editions 2 and 3
  grid(t)              the first mark of the 5 s base grid at or after t (microseconds since 1970-01-01 00:00:00 UTC)
  l0b(out, fires)      edition 3's rows on the one clock
  stamp_rows(...)      edition 1's 8 stamps, the producer stamp naming this edition's files"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_TRUTH_PATH_v3 as E3
import prod_stamper_v2 as ST
WRAPS = ('prod_TRUTH_PATH_v3.py', '938818ccf644cf8e')
if ST.sha16(E3.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E3.__file__), WRAPS[1]))
E2, E1, FF = E3.E2, E3.E1, E3.FF
SET, SETTINGS, Path, MIN, r6, STREAMS, GAP = E3.SET, E3.SETTINGS, E3.Path, E3.MIN, E3.r6, E3.STREAMS, E3.GAP
PRODUCER = [os.path.abspath(__file__)] + list(E3.PRODUCER)
fire_rows, day, at = E3.fire_rows, E3.day, E3.at
TICK = 5_000_000                                                          # M:r14_the_base_clock_5_s_from_00_00_00_UTC
OWN = ('ENTRY', 'FILLED', 'PATH')                                         # the rows edition 3 writes without AT


def grid(t):
    """the first mark of the 5 s base grid at or after t (integer microseconds since 1970-01-01 00:00:00 UTC)"""
    t = int(t)
    return -(-t // TICK) * TICK                                           # M:r14_the_first_mark_at_or_after_t


def l0b(out, fires):
    """{name: [row keyed by fid]} -> {name: [l0b row]}: edition 3's rows, each on the one clock with its own moment in AT"""
    res = {}
    for n, rows in E3.l0b(out, fires).items():
        o = res[n] = []
        for c, as_of, v, ka, st, rs, fl in rows:
            f = fl.split(',')
            if ka != as_of or len(f) < 3 or not f[0].startswith('FIRE:') or not f[1].startswith('STEP:'):
                raise ValueError('ROW %s: %r' % (n, (c, as_of, ka, fl)))
            if f[1][5:] in OWN:
                if f[2].startswith('AT:'):
                    raise ValueError('AT %s: %r' % (n, fl))
                f.insert(2, 'AT:%d' % as_of)                              # M:r14_every_row_keeps_its_moment_in_AT
            elif not f[2].startswith('AT:'):
                raise ValueError('NO AT %s: %r' % (n, fl))
            g = grid(as_of)                                               # M:r14_every_row_on_the_one_clock
            o.append((c, g, v, g, st, rs, ','.join(f)))                   # M:r14_known_at_the_same_mark
    return res


def stamp_rows(*a, **k):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in E1.stamp_rows(*a, **k)]
