#!/usr/bin/env python3
"""prod_BOOKLEAN_v4.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 4 = edition 2 (prod_BOOKLEAN_v2.py 503b834aa1488df3) with ONLY
the edition it wraps: edition 3 (prod_BOOKLEAN_v3.py 5c8d09661f7f7d9c, = edition 1 with its producer imports through the one loader) in place of
edition 1; the fire id form, l0b() and stamp_rows() unchanged (FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z). EDITION 2 FOLLOWS.
prod_BOOKLEAN_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_BOOKLEAN_v1.py 6a93bf47336a2b71, imported
whole and checked by its sha16 at import: every value, row, call and stamp of edition 1 is unchanged) plus THE FIRE ID FORM
(registers/CARD_BOOKLEAN_V3.md rule 9; the JUDGE's form for every package; code/l0b_fire_form_v1.py): l0b(...) gives the rows of the built
day in the writer's form (coin, as_of_us, value, known_at_us, stale, empty_reason, flags), each row of an engine fire with 'fid=<fid>' after
its flags, so two fires of one coin at one moment (20 Jul: LINK, UNI, WLD; 17 Sep: FIL) are two rows told apart by their fid.
  day(D, ...), at(e_us, coin, side, ...)   edition 1's (rows keyed by who 'E:<fid>', as_of the fire's t)
  l0b(out, coins)   the written rows: coins maps each who to its coin (Y1's own fire list, as the l0b driver reads it); fid = the who less 'E:'
  stamp_rows(...)   edition 1's 8 stamps, the producer stamp naming this edition's files"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_BOOKLEAN_v3 as E1                                                                # edition 4: the core, edition 3
import l0b_fire_form_v1 as FF
import prod_stamper_v2 as ST
WRAPS = ('prod_BOOKLEAN_v3.py', '5c8d09661f7f7d9c')
if ST.sha16(E1.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E1.__file__), WRAPS[1]))
E0 = E1
SET, SETTINGS = E0.SET, E0.SETTINGS
PRODUCER = [os.path.abspath(__file__), FF.THIS] + list(E0.PRODUCER)
day, at = E0.day, E0.at


def l0b(out, coins):
    """{name: [(who 'E:<fid>', ...)]} -> the writer's form, 'fid=<fid>' after the flags of every row (rule 9)"""
    m = {}
    for w, c in coins.items():
        if not w.startswith('E:'):
            raise ValueError('BOOKLEAN gives engine fires only: %r' % (w,))
        m[w] = (c, w[2:])                                                                  # M:r9_the_fid_is_the_who_less_E
    return FF.by_who(out, m)                                                               # M:r9_fid_after_the_flags_every_row_of_the_fire


def stamp_rows(*a, **k):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in E0.stamp_rows(*a, **k)]
