#!/usr/bin/env python3
"""prod_WORDS_v13.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 13 = edition 11 (prod_WORDS_v11.py 0eb009e68e344599) with ONLY the
edition it wraps: edition 12 (prod_WORDS_v12.py bded1eb02fa432ee, = edition 10 with LEVELS pinned to edition 2 as ruled, FOR ARC hb/JUDGE.txt Tue Oct  6 23:06:02 UTC 2026 (A)) in
place of edition 10; the 5 s grid and every other line unchanged. EDITION 11 FOLLOWS.
prod_WORDS_v11.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 11 = edition 9 (prod_WORDS_v9.py 340c2e48617a0bc9) with ONLY the
edition it wraps: edition 10 (prod_WORDS_v10.py aad345975b6df62a, = edition 7 with its producer imports through the one loader) in place of
edition 7; the 5 s grid (regrid) and every other line unchanged (FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z). EDITION 9 FOLLOWS.
prod_WORDS_v9.py (CLK for the JUDGE lane, 6 Oct 2026, board p4) = WORDS EDITION 8. prod_WORDS_v8.py (fe02f4ac9de2bdd3, never used) with
every other name of edition 7 handed through (RD, MIN, US, L, utc_day, Refused, POP_COLS, FIRE_PRODS, load, ...: the prover reads them).
AS WRITTEN IN prod_WORDS_v8.py: (CLK for the JUDGE lane, 6 Oct 2026, board p4; the JUDGE's line FOR CLK ; TP3 14:25:33Z and 14:59:58Z). PAPER F258.
EDITION 8 = edition 7 (prod_WORDS_v7.py 93ed817a926c1e12, imported whole and checked by its sha16 at import: every rule, value, word,
flag and order of its day(), at(), truth(), columns()) on THE ONE CLOCK of registers/CARD_WORDS_V9.md rule 61 (the owner, quoted in the
JUDGE's FOR CLK ; the JUDGE's one-clock rule: one 5-second base grid aligned to 00:00:00 UTC
every as_of on that grid): day(D) = edition 7's rows in their order, every row of the truth families EXIT, SHAPE and SEQUENCE (their word,
.nums, /<label> and .<variant>_off names) re-stamped at as_of_us = known_at_us = grid(t), t the moment edition 7 stamps it (its as_of:
the fire's t + 14,400 s, when the 240-minute path it reads closes), so never before it is known and at most 4.999999 s after, the moment t
kept in the flag AT:<t> (the flags sorted, as written beside 'fid=<fid>'); its value, empty reason and stale unchanged. Every other row,
and at(), truth(), columns(), stamp_rows() are edition 7's. TRUTH_PATH edition 4 (TP3) puts its path points on the same grid, so a WORDS
truth row reads its S03 last point at the same mark (lah_lookahead_v2's WS join).
  grid(t)        the first mark of the 5 s base grid at or after t (microseconds since 1970-01-01 00:00:00 UTC)
  regrid(out)    edition 7's day rows -> this edition's (the 3 families re-stamped, every other name the same list)
  day(D, ...)    regrid(edition 7's day(D, ...)), the same arguments and the same manifest"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_WORDS_v12 as E7                                                                  # edition 13: the core, edition 12
import prod_stamper_v2 as ST
WRAPS = ('prod_WORDS_v12.py', 'bded1eb02fa432ee')
if ST.sha16(E7.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E7.__file__), WRAPS[1]))
TICK = 5_000_000                                                                           # M:r61_the_base_clock_5_s_from_00_00_00_UTC
ON_GRID = ('EXIT', 'SHAPE', 'SEQUENCE')                                                    # M:r61_the_three_truth_families
PRODUCER = [os.path.abspath(__file__)] + list(E7.PRODUCER)
at, truth, columns, manifest, machine, SETTINGS, SET = E7.at, E7.truth, E7.columns, E7.manifest, E7.machine, E7.SETTINGS, getattr(E7, 'SET', None)
US, MIN = E7.US, E7.MIN


def grid(t):
    """the first mark of the 5 s base grid at or after t"""
    return -((-int(t)) // TICK) * TICK                                                     # M:r61_first_mark_at_or_after_t


def family_of(name):
    return name.split('/')[0].split('.')[0]


def regrid(out):
    """edition 7's day rows -> edition 8's: the rows of EXIT, SHAPE and SEQUENCE at as_of = known_at = grid(t), AT:<t> in the flags"""
    new = {}
    for name, rows in out.items():
        if family_of(name) not in ON_GRID:
            new[name] = rows                                                               # M:r61_every_other_row_unchanged
            continue
        rs = []
        for who, A, v, K, st, reason, fl in rows:
            if K is not None and K > A:
                raise ValueError('known after its moment %s %s: %r' % (name, who, (A, K)))
            fs = [x for x in (fl or '').split(',') if x]
            if any(x.startswith('AT:') for x in fs):
                raise ValueError('AT already there %s %s: %r' % (name, who, fl))
            g = grid(A)
            rs.append((who, g, v, g, st, reason, ','.join(sorted(fs + ['AT:%d' % A]))))   # M:r61_as_of_known_at_on_the_grid M:r61_AT_keeps_the_moment
        new[name] = rs
    return new


def day(*a, **k):
    out, man = E7.day(*a, **k)
    return regrid(out), man                                                                # M:r61_day_on_the_one_clock


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """edition 7's 8 stamps, the producer stamp naming this edition's file first"""
    src = [('SOURCE_WORDS_%s.txt' % D, E7.hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, E7.STALE_S, st, rs, [x for x in (fl or '').split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]


for _k, _v in list(vars(E7).items()):                                                       # every other name of edition 7, handed through
    if not _k.startswith('__') and _k not in globals():
        globals()[_k] = _v
del _k, _v
