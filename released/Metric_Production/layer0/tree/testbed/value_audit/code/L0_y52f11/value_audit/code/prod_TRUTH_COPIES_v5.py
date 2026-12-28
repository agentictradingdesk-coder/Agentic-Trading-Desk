#!/usr/bin/env python3
"""prod_TRUTH_COPIES_v5.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 5 = edition 3 (prod_TRUTH_COPIES_v3.py 0b6fbc4506b26d5c)
with ONLY the edition it wraps: edition 4 (prod_TRUTH_COPIES_v4.py 78b01d17ba15fca3, = edition 2 with its producer imports through the one loader)
in place of edition 2; the fire id form, l0b() and stamp_rows() unchanged (FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z). EDITION 3 FOLLOWS.
prod_TRUTH_COPIES_v3.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_TRUTH_COPIES_v2.py ef622f6a0e24fdf5, imported
whole and checked by its sha16 at import: every value, row, call and stamp of edition 2 is unchanged) plus THE FIRE ID FORM
(registers/CARD_TRUTH_COPIES_V7.md rule 14; the JUDGE's form for every package; code/l0b_fire_form_v1.py): l0b(...) gives the rows of the built
day in the writer's form (coin, as_of_us, value, known_at_us, stale, empty_reason, flags), each row of an engine fire with 'fid=<fid>' after
its flags, so two fires of one coin at one moment (20 Jul: LINK, UNI, WLD; 17 Sep: FIL) are two rows told apart by their fid.
  day(D, inputs=None, ...), at(e_us, coin=None, ...)   edition 2's (one row per fire minute, the minute's first fire, coin rows)
  l0b(D, out, inputs)   the written rows: each row carries the fid of the fire it copies at (first_fires of the same FIRES and ROSTER: the
                        minute's first roster fire for a setting, the first fire of any coin for '<S>.any_coin_off'); coin and as_of checked
  stamp_rows(...)   edition 2's 8 stamps, the producer stamp naming this edition's files"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_TRUTH_COPIES_v4 as E2                                                            # edition 5: the core, edition 4
import l0b_fire_form_v1 as FF
import prod_stamper_v2 as ST
WRAPS = ('prod_TRUTH_COPIES_v4.py', '78b01d17ba15fca3')
if ST.sha16(E2.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E2.__file__), WRAPS[1]))
E0 = E2
SET, SETTINGS = E0.SET, E0.SETTINGS
PRODUCER = [os.path.abspath(__file__), FF.THIS] + list(E0.PRODUCER)
day, at = E0.day, E0.at


def l0b(D, out, inputs):
    """{name: [(coin, as_of_us, ...)]} of day(D, inputs) -> the same rows, 'fid=<fid>' of the row's fire after the flags (rule 14)"""
    F = E0.first_fires(D, inputs['FIRES'], inputs['ROSTER']); FA = E0.first_fires(D, inputs['FIRES'], inputs['ROSTER'], any_coin=True)
    res = {}
    for n, rows in out.items():
        fl = FA if n.endswith('.any_coin_off') else F; ms = sorted(fl)                  # M:r14_the_fire_of_the_row_r5_r6
        if len(ms) != len(rows):
            raise ValueError('%s: %d rows for %d fire minutes' % (n, len(rows), len(ms)))
        o = res[n] = []
        for M, r in zip(ms, rows):
            f = fl[M]
            if len(r) != 7 or r[0] != f[3] or r[1] != f[0]:
                raise ValueError('%s: the row %r is not at the fire %s' % (n, tuple(r[:2]), f[2]))
            o.append((r[0], r[1], r[2], r[3], r[4], r[5], FF.join(r[6], f[2])))           # M:r14_fid_after_the_flags_every_row_of_the_fire
    return res


def stamp_rows(*a, **k):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in E0.stamp_rows(*a, **k)]
