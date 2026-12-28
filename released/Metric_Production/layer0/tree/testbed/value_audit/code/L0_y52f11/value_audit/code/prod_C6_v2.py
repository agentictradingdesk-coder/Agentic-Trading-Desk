#!/usr/bin/env python3
"""prod_C6_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build), EDITION 2 OF THE PRODUCER OF C6 market_motion, written from
registers/CARD_C6_V3.md: S01 to S06 and S08 are edition 1 (prod_C6_v1.py, sha16 5d2e3bd78c0a7d9e, imported as it is, proven by CARD_C6_V2
part 5); S07 heat is built on C7 market_dial (prod_C7_v1.py, CARD_C7_V2: passed its step 3), rule 10: C7's rows taken as an argument
(STEP2_BUILD_SKILL_V3: inputs as arguments), prod_C7_v1 called only when none are given. No clock, no randomness, no file written.
  day(D, inputs=None)          every setting at the 1,440 minute ends of D, S07.quotes_off beside; inputs = {'C7': {D: C7's day rows
                               ({name: [row]})}, 'manifest': C7's manifest text}; when None C6 calls prod_C7_v1.day(D) itself
  at(e_us, coin, inputs=None)  the read at e; S07 from C7's dials of the last full minute, S07.fire_second_off from C7's windows ending
                               at e; inputs = {'C7at': C7's at(e) rows ({name: row}), 'manifest': text}; when None C6 calls prod_C7_v1.at
Rows as edition 1: (BTC or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags). Every rule of heat is one line
marked '# M:r10<x>_<name>'."""
import hashlib, os, sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_C6_v1 as V1
import prod_C7_v1 as C7
C4, BT, ST, PT = V1.C4, V1.BT, V1.ST, V1.PT
US, MIN, STALE_S = V1.US, V1.MIN, V1.STALE_S
SET, SP, BTC_SET = V1.SET, V1.SP, V1.BTC_SET
PRODUCER = [os.path.abspath(__file__)] + V1.PRODUCER + [os.path.abspath(C7.__file__), C7.SETTINGS]
D15, D2H = 'S04', 'S07'                                                                    # M:r10_dial_15m_over_dial_2h


def heat(d15, d2h, P):
    """S07 at P from C7's dial_15m and dial_2h rows (None when missing): (MARKET, P, value or None, known_at, stale, reason, flags)"""
    if d15 is None or d2h is None or d15[1] != P or d2h[1] != P:
        return ('MARKET', P, None, P, False, 'NO_INPUT', '')                                # M:r10a_missing_no_input
    for d in (d2h, d15):
        if d[2] is None:
            return ('MARKET', P, None, P, d[5] == 'TOP_HOLE', d[5], '')                    # M:r10b_dial_2h_reason_first
    a, b = Fraction(d15[2]), Fraction(d2h[2])
    if b == 0:
        return ('MARKET', P, None, P, False, 'NO_MOVE', '')                                # M:r10c_no_move
    q = a / b                                                                              # M:r10d_exact_quotient
    fl = ','.join(sorted(set(x for d in (d15, d2h) for x in d[6].split(',') if x)))       # M:r10e_flags_of_both
    ka = max(d15[3], d2h[3])                                                               # M:r10f_known_at_later
    return ('MARKET', P, C4.r6q(q.numerator, q.denominator), ka, False, None, fl)          # M:r10d_round_once


def day(D, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    out, man = V1.day(D, store, packs, packs_new, forensics, workers, expected)
    if inputs is None:
        c7, m7 = C7.day(D, store=store, packs=packs, packs_new=packs_new, forensics=forensics, workers=workers, expected=expected)
        inputs = {'C7': {D: c7}, 'manifest': m7}
    rows = (inputs.get('C7') or {}).get(D) or {}
    ix = {n: {r[1]: r for r in rows.get(n, [])} for n in (D15, D2H, D15 + '.quotes_off', D2H + '.quotes_off')}
    Ps = [BT.d0_us(D) + MIN * k for k in range(1440)]
    out['S07'] = [heat(ix[D15].get(P), ix[D2H].get(P), P) for P in Ps]                     # M:r10_each_minute_end
    out['S07.quotes_off'] = [heat(ix[D15 + '.quotes_off'].get(P), ix[D2H + '.quotes_off'].get(P), P) for P in Ps]   # M:r10g_quotes
    return out, man + (inputs.get('manifest') or '')


def at(e_us, coin=None, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """the read at the moment e: ({name: row}, manifest text)"""
    out, man = V1.at(e_us, coin, store, packs, packs_new, forensics, workers, expected)
    if inputs is None:
        c7, m7 = C7.at(e_us, coin, store=store, packs=packs, packs_new=packs_new, forensics=forensics, workers=workers, expected=expected)
        inputs = {'C7at': c7, 'manifest': m7}
    g = inputs.get('C7at') or {}; m_r = out['S07'][1]                                     # M:r13_last_full_minute
    out['S07'] = heat(g.get(D15), g.get(D2H), m_r)
    out['S07.quotes_off'] = heat(g.get(D15 + '.quotes_off'), g.get(D2H + '.quotes_off'), m_r)
    out['S07.fire_second_off'] = heat(g.get(D15 + '.fire_second_off'), g.get(D2H + '.fire_second_off'), e_us)   # M:r10g_fire_second
    return out, man + (inputs.get('manifest') or '')


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_C6_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
