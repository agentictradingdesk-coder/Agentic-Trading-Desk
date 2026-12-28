#!/usr/bin/env python3
"""oracle_TRUTH_TRAIL_v2.py (TRT, the JUDGE lane, 6 Oct 2026, board t2). PAPER F258. STEP 3 (test), T2: THE INDEPENDENT READING OF
TRUTH_TRAIL edition 2, written from its card registers/CARD_TRUTH_TRAIL_V3.md and nothing else, never from the producer. Every value, flag,
stale and variant is the reading of oracle_TRUTH_TRAIL_v1.py (64d1251322d837a4: card rules 1 to 12 and 14 to 18, unchanged in edition 3),
imported whole and checked by its sha16; this edition reads rule 13's time anew, as the card's part 4 states it:
  a read at m (the built day, l0b): known_at = grid(e + W) - e, grid(t) the first mark of the 5-second base grid at or after t, that is
    ceil(t / 5,000,000) x 5,000,000 microseconds since 1970-01-01 00:00:00 UTC (t itself on a mark), for a value and an empty alike;
  a read at read+<s> (at(), unchanged, OPEN-T6 A): NOT_YET with known_at <s> before e + W, else the day's row with known_at W x 60.
known_at is written exactly, in seconds after e without trailing zeros (never rounded to 6 digits). parse() and plans_rows() (T3) are v1's."""
import hashlib
import oracle_TRUTH_PATH_v2 as OP
import oracle_TRUTH_TRAIL_v1 as V1
BASE = ('oracle_TRUTH_TRAIL_v1.py', '64d1251322d837a4')
if hashlib.sha256(open(V1.__file__, 'rb').read()).hexdigest()[:16] != BASE[1]:
    raise ImportError('%s is not the proven %s' % (BASE[0], BASE[1]))
US = OP.US; MIN = OP.MIN; MARK = 5 * US
parse = V1.parse
plans_rows = V1.plans_rows
word_secs = V1.word_secs


def grid(t):
    """card rule 13: the first mark of the 5 s base grid at or after t (microseconds since 1970-01-01 00:00:00 UTC)"""
    q, r = divmod(t, MARK)
    return t if r == 0 else (q + 1) * MARK


def answer(P, s, at='m', coin=None):
    r = V1.answer(P, s, at, coin)
    if r is None or r['value'] == 'REFUSED':
        return r
    at = at or 'm'
    F = OP.fire_of(P, coin); e = OP.mmoment(P) + F['t']; known = e + int(s['window_min']) * MIN
    if at.startswith('read+'):
        u = OP.us(at[5:])
        r['known_at'] = word_secs(u) if e + u < known else word_secs(known - e)     # card rule 13: at() keeps e + W
    else:
        r['known_at'] = word_secs(grid(known) - e)                                  # card rule 13: the built day at grid(e + W)
    return r
