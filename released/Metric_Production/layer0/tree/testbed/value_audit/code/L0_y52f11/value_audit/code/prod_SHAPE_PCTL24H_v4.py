#!/usr/bin/env python3
"""prod_SHAPE_PCTL24H_v4.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 4 (the wrapper) = edition 2 (prod_SHAPE_PCTL24H_v2.py 580ec454ce717b21) with ONLY its core
prod_SHAPE_PCTL24H_v3.py e5e53dd7136e0854 (edition 1 with the input layer edition 3) in place of prod_SHAPE_PCTL24H_v1.py, checked by its sha16 at import.
Every value, row, call and stamp unchanged. EDITION 2 FOLLOWS.
prod_SHAPE_PCTL24H_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_SHAPE_PCTL24H_v1.py 1d4262f104524224, imported
whole and checked by its sha16 at import: every value, row, call and stamp of edition 1 is unchanged; every name of edition 1 is a name here)
plus THE FIRE ROW of the built day (registers/CARD_SHAPE_PCTL24H_V3.md rule 16; the owner's ruling 4 of 5 Oct 2026, the shapes at the fires
only, one row per fire; the JUDGE's fire id form for every package, code/l0b_fire_form_v1.py):
  fire_row(F, r)   the written row of one fire F ({'fid', 'coin', 'e', ...}) from at()'s row r of that fire: (the fire's coin, the fire's t,
                   value, known_at_us, stale, empty_reason, flags with 'fid=<fid>' after them), as SH1's proven drivers wrote it
                   (work_SH1/sh1_common_v1.py fire_rows) with the fid kept: two fires of one coin at one moment are two rows told apart
  day, at, ...     edition 1's;  stamp_rows(...)  edition 1's 8 stamps through the input layer, the producer stamp naming this edition's files"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_SHAPE_PCTL24H_v3 as E1
import l0b_fire_form_v1 as FF
import prod_stamper_v2 as ST
WRAPS = ('prod_SHAPE_PCTL24H_v3.py', 'e5e53dd7136e0854')
if ST.sha16(E1.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E1.__file__), WRAPS[1]))
globals().update({k: v for k, v in vars(E1).items() if not k.startswith('__')})
E0 = E1
PRODUCER = [os.path.abspath(__file__), FF.THIS] + list(E1.PRODUCER)


def fire_row(F, r):
    """at()'s row of the fire F -> the written row (rule 16)"""
    if len(r) != 7:
        raise ValueError('a row of %d fields' % len(r))
    return (F['coin'], F['e'], r[2], r[3], r[4], r[5], FF.join(r[6], str(F['fid'])))   # M:r16_fid_after_the_flags_every_row_of_the_fire


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    return E1.I.stamp_rows(PRODUCER, name, rows, manifest_text, D, entry_us)
