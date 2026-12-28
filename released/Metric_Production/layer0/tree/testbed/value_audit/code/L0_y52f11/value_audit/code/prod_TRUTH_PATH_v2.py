#!/usr/bin/env python3
"""prod_TRUTH_PATH_v2.py (FID, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_TRUTH_PATH_v1.py c470cd10d20d1e55,
imported whole and checked by its sha16 at import: every value, row, call and stamp of edition 1 is unchanged) plus THE BUILT DAY'S FORM
(registers/CARD_TRUTH_PATH_V2.md rule 17): l0b(out, fires) gives the rows of the built day, one row per path point (ruling 16 of 5 Oct 2026),
as TP1's proven l0b driver made them (work_TP1/drive_l0b_TRUTH_PATH_v2.py e73fb6c79042e0c6, its expand(), copied here unchanged), each with
the fire id form after its flags: 'FIRE:<fid>,STEP:<step>[,<the producer's flags>],fid=<fid>' (the JUDGE's form for every package,
code/l0b_fire_form_v1.py), so a reader keys every fire row of every producer the same way, (name, coin, as_of_us, fid), the STEP beside for a
path's points (M0, H0 and L0 stand at the same moment).
  fire_rows(kind, D), day(D, fires, ...), at(e_us, fire, fires, ...)   edition 1's (rows keyed by fid)
  l0b(out, fires)    the written rows of day()'s out for the same fires, in their order: one row per point (rule 17; TP1's form)
  stamp_rows(...)    edition 1's 8 stamps, the producer stamp naming this edition's files"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_TRUTH_PATH_v1 as E1
import l0b_fire_form_v1 as FF
import prod_stamper_v2 as ST
WRAPS = ('prod_TRUTH_PATH_v1.py', 'c470cd10d20d1e55')
if ST.sha16(E1.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E1.__file__), WRAPS[1]))
E0 = E1
SET, SETTINGS, Path, MIN, r6, STREAMS, GAP = E1.SET, E1.SETTINGS, E1.Path, E1.MIN, E1.r6, E1.STREAMS, E1.GAP
PRODUCER = [os.path.abspath(__file__), FF.THIS] + list(E1.PRODUCER)
fire_rows, day, at = E1.fire_rows, E1.day, E1.at


def _fl(fid, step, pf):
    return FF.join('FIRE:%s,STEP:%s%s' % (fid, step, (',' + pf) if pf else ''), str(fid))      # M:r17_fid_after_the_flags_every_row_of_the_fire


def l0b(out, fires):
    """{name: [row keyed by fid]} -> {name: [l0b row]}: one row per point of a valued path, one row for S01, S06 and an empty path"""
    fires = fires['rows'] if isinstance(fires, dict) else fires
    res = {}
    for n in sorted(out):
        rows = out[n]
        if len(rows) != len(fires):
            raise ValueError('ROWS %s: %d rows for %d fires' % (n, len(rows), len(fires)))
        o = res[n] = []; base = n.split('.')[0]
        for F, r in zip(fires, rows):
            if len(r) != 7 or str(r[0]) != str(F['fid']):
                raise ValueError('KEY %s: row %r is not of fire %s' % (n, r[:2], F['fid']))
            fid, as_of, v, ka, st, rs, pf = r; c = F['coin']; pf = pf or ''
            if v is None:
                o.append((c, as_of, None, ka, st, rs, _fl(fid, 'ENTRY' if base == 'S01' else ('FILLED' if base == 'S06' else 'PATH'), pf)))
            elif isinstance(v, Path):
                e = v.e
                if e != F['e'] or as_of != e + v.W * MIN or ka != as_of or st or rs:
                    raise ValueError('STAMP %s %s: %r' % (n, fid, (as_of, ka, st, rs)))
                for k in range(v.W + 1):
                    o.append((c, e + k * MIN, r6(v.v(v.closes[k])), ka, False, None, _fl(fid, 'M%d' % k, pf)))      # M:r17_minute_points
                for j in range(len(v.hi_t)):
                    o.append((c, e + int(v.hi_t[j]), r6(v.v(v.hi_q[j])), ka, False, None, _fl(fid, 'H%d' % j, pf)))  # M:r17_new_highs
                for j in range(len(v.lo_t)):
                    o.append((c, e + int(v.lo_t[j]), r6(v.v(v.lo_q[j])), ka, False, None, _fl(fid, 'L%d' % j, pf)))  # M:r17_new_lows
            else:
                if rs:
                    raise ValueError('VALUE AND REASON %s %s' % (n, fid))
                o.append((c, as_of, v, ka, st, None, _fl(fid, 'ENTRY' if base == 'S01' else 'FILLED', pf)))
    return res


def stamp_rows(*a, **k):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in E1.stamp_rows(*a, **k)]
