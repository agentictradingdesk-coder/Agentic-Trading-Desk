#!/usr/bin/env python3
"""prod_COIN_C10_v6.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 6 = edition 3 (prod_COIN_C10_v3.py 3dd1b9f0b84cdee3) with ONLY
the edition it wraps: edition 5 (prod_COIN_C10_v5.py e40069dabf99efd1, = edition 2 with its producer imports through the one loader) in place of
edition 2; the fire id form, l0b() and stamp_rows() unchanged (FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z). EDITION 3 FOLLOWS.
prod_COIN_C10_v3.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_COIN_C10_v2.py 0cd515c49a3d1b0a, imported
whole and checked by its sha16 at import: every value, row, call and stamp of edition 2 is unchanged) plus THE FIRE ID FORM
(registers/CARD_COIN_C10_V5.md rule 16; the JUDGE's form for every package; code/l0b_fire_form_v1.py): l0b(...) gives the rows of the built
day in the writer's form (coin, as_of_us, value, known_at_us, stale, empty_reason, flags), each row of an engine fire with 'fid=<fid>' after
its flags, so two fires of one coin at one moment (20 Jul: LINK, UNI, WLD; 17 Sep: FIL) are two rows told apart by their fid.
  day(D, kind='engine', ...), at(e_us, coin, side, ...)   edition 2's (rows keyed by the follower fire's fid, as_of its t)
  l0b(out, pk, kind='engine')   the written rows: each fid to its coin by followers(pk, kind), as_of checked equal to the fire's t
  stamp_rows(...)   edition 2's 8 stamps, the producer stamp naming this edition's files"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_COIN_C10_v5 as E2                                                                # edition 6: the core, edition 5
import l0b_fire_form_v1 as FF
import prod_stamper_v2 as ST
WRAPS = ('prod_COIN_C10_v5.py', 'e40069dabf99efd1')
if ST.sha16(E2.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E2.__file__), WRAPS[1]))
E0 = E2
SET, SETTINGS = E0.SET, E0.SETTINGS
PRODUCER = [os.path.abspath(__file__), FF.THIS] + list(E0.PRODUCER)
day, at = E0.day, E0.at


def l0b(out, pk, kind='engine'):
    """{name: [(fid, as_of_us, ...)]} -> the writer's form, 'fid=<fid>' after the flags of every row (rule 16)"""
    F = E0.followers(pk, kind); fm = {f[0]: (f[1], f[2]) for f in F}
    if len(fm) != len(F):
        raise ValueError('%d followers, %d fids' % (len(F), len(fm)))
    for n, rows in out.items():
        for r in rows:
            if r[0] not in fm or r[1] != fm[r[0]][1]:
                raise ValueError('%s: the row %r is not at its follower fire' % (n, tuple(r[:2])))
    return FF.by_who(out, {w: (c, w if kind == 'engine' else None) for w, (c, t) in fm.items()})   # M:r16_fid_after_the_flags_every_row_of_the_fire


def stamp_rows(*a, **k):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in E0.stamp_rows(*a, **k)]
