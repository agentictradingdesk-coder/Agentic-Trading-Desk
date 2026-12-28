#!/usr/bin/env python3
"""prod_TRUTH_PATH_v3.py (TP3, the JUDGE lane, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_TRUTH_PATH_v2.py f079b2198f9a1d24,
imported whole and checked by its sha16 at import: fire_rows(), day(), at() and every value, row and stamp of a value unchanged, edition 1's
code under it) with THE BUILT DAY'S TIME of registers/CARD_TRUTH_PATH_V4.md rule 14 (option A, board item p1, the owner 6 Oct 2026 10:1xZ):
l0b(out, fires) writes every row of the built day at the end of what it reads, known then: a path point (S02 to S05 and their quotes beside)
at as_of_us = known_at_us = e + W, its own moment in its flags as AT:<us> right after its STEP (M<k> e + 60k s; H<j> and L<j> the moment
the record first stood; H0 and L0 e); ENTRY, FILLED and an empty PATH exactly as edition 2 wrote them, with no AT. The flags of a point:
'FIRE:<fid>,STEP:<step>,AT:<us>[,<the producer's flags>],fid=<fid>'; the key of a row (name, coin, as_of_us, fid, STEP) (rule 17).
  fire_rows(kind, D), day(D, fires, ...), at(e_us, fire, fires, ...)   edition 1's, through edition 2
  l0b(out, fires)    the written rows of day()'s out for the same fires, in their order: one row per point, every row at its known_at
  stamp_rows(...)    edition 1's 8 stamps, the producer stamp naming this edition's files"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_TRUTH_PATH_v2 as E2
import prod_stamper_v2 as ST
WRAPS = ('prod_TRUTH_PATH_v2.py', 'f079b2198f9a1d24')
if ST.sha16(E2.__file__) != WRAPS[1]:
    raise ImportError('%s is %s, not the proven %s' % (WRAPS[0], ST.sha16(E2.__file__), WRAPS[1]))
E1, FF = E2.E1, E2.FF
SET, SETTINGS, Path, MIN, r6, STREAMS, GAP = E2.SET, E2.SETTINGS, E2.Path, E2.MIN, E2.r6, E2.STREAMS, E2.GAP
PRODUCER = [os.path.abspath(__file__)] + list(E2.PRODUCER)
fire_rows, day, at = E2.fire_rows, E2.day, E2.at


def _fl(fid, step, pf, at_us=None):
    head = 'FIRE:%s,STEP:%s' % (fid, step) + ((',AT:%d' % at_us) if at_us is not None else '')      # M:r14_AT_right_after_the_STEP
    return FF.join(head + ((',' + pf) if pf else ''), str(fid))                  # M:r17_fid_after_the_flags_every_row_of_the_fire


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
                o.append((c, as_of, None, ka, st, rs, _fl(fid, 'ENTRY' if base == 'S01' else ('FILLED' if base == 'S06' else 'PATH'), pf)))  # M:r14_the_other_rows_keep_their_time
            elif isinstance(v, Path):
                e = v.e
                if e != F['e'] or as_of != e + v.W * MIN or ka != as_of or st or rs:
                    raise ValueError('STAMP %s %s: %r' % (n, fid, (as_of, ka, st, rs)))
                end = ka                                                          # M:r14_every_point_at_e_plus_W_known_then
                for k in range(v.W + 1):
                    o.append((c, end, r6(v.v(v.closes[k])), ka, False, None, _fl(fid, 'M%d' % k, pf, e + k * MIN)))           # M:r14_minute_point_AT
                for j in range(len(v.hi_t)):
                    o.append((c, end, r6(v.v(v.hi_q[j])), ka, False, None, _fl(fid, 'H%d' % j, pf, e + int(v.hi_t[j]))))      # M:r14_new_high_AT
                for j in range(len(v.lo_t)):
                    o.append((c, end, r6(v.v(v.lo_q[j])), ka, False, None, _fl(fid, 'L%d' % j, pf, e + int(v.lo_t[j]))))      # M:r14_new_low_AT
            else:
                if rs:
                    raise ValueError('VALUE AND REASON %s %s' % (n, fid))
                o.append((c, as_of, v, ka, st, None, _fl(fid, 'ENTRY' if base == 'S01' else 'FILLED', pf)))     # M:r14_the_other_rows_keep_their_time
    return res


def stamp_rows(*a, **k):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in E1.stamp_rows(*a, **k)]
