#!/usr/bin/env python3
"""prod_TRUTH_GRADE_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). EDITION 3, IMPORT ONLY (FOR ALL 21:41:50Z,
THE IMPORT FIX SPLIT) = edition 2 (prod_TRUTH_GRADE_v2.py 6d16a69c9ba0fba3: edition 1 prod_TRUTH_GRADE_v1.py 8051b7eb374a6493 imported whole, plus the fire id
form) in one file: edition 1's lines byte for byte (its rules, values, rows and stamps) and edition 2's l0b() and stamp_rows(), with ONE
change: TRUTH_PATH is the edition in force, loaded through code/edition_loader_v1.py (EL.load('TRUTH_PATH'): the newest row of
registers/PRODUCER_EDITIONS.tsv, its sha16 checked), never prod_TRUTH_PATH_v1.py by name. The two names the in-force edition does not
carry itself (US, day_of) are read from its edition-1 core TP.E1, inside TRUTH_PATH's own chain (prod_TRUTH_PATH_v4.py: fire_rows, day
and at are edition 1's). The stamps and the manifest name the in-force file. Edition 1's docstring follows.

prod_TRUTH_GRADE_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_GRADE, written from its card
registers/CARD_TRUTH_GRADE_V1.md (13 rules) and its settings registers/SETTINGS_TRUTH_GRADE_V1.tsv (38 settings), nothing else. Built on
TRUTH_PATH (prod_TRUTH_PATH_v1.py): it takes TRUTH_PATH's day rows as an argument (inputs = {'TRUTH_PATH': {D: (rows, manifest)}}) and runs
TRUTH_PATH itself only when none are given. From each fire's 240-minute path (TRUTH_PATH S03 for the fade, S05 for the ride), the owner's
gradings (THOUGHT_PROCESS_V2 s2, s3): at each offer level +0.5, +0.8, +1.0, +1.5 the first touch, its speed, the heat before it and its
band; the offer size, the line, the verdict. Beside, switched off, the same from TRUTH_PATH's quotes paths: '<S>.quotes_off'. Exact: every
level and band edge is compared on TRUTH_PATH's integers (Path.v() is an exact fraction). No clock, no randomness, no file written.
  day(D, fires, inputs=None, **kw)        every setting of every fire given: ({name: [row]}, manifest)
  at(e_us, fire, fires, inputs=None, **kw) the read at a moment e of one fire: empty NOT_YET before e + 240 minutes
A row is (fid, as_of_us, value or None, known_at_us, stale, empty_reason, flags); a value is a Decimal (touch: seconds; heat: points, 6
decimals as written by TRUTH_PATH's rounding) or a word; the line is the owner's words. as_of = known_at = e + 240 minutes. stamp_rows()
gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number)."""
import bisect, csv, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
import l0b_fire_form_v1 as FF
import prod_stamper_v2 as ST
TP = EL.load('TRUTH_PATH')                                                   # the in-force edition (registers/PRODUCER_EDITIONS.tsv)
TPC = getattr(TP, 'E1', TP)                                                  # its edition-1 core, inside its own chain
US = TPC.US; MIN = TP.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_TRUTH_GRADE_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), FF.THIS, os.path.abspath(TP.__file__), os.path.abspath(ST.__file__), SETTINGS]
INPUT = {'fade': 'S03', 'ride': 'S05'}                                       # M:r1_input_the_240_minute_paths
WIN = 240 * MIN
LEVEL = {'0.5': Fraction(1, 2), '0.8': Fraction(4, 5), '1': Fraction(1), '1.5': Fraction(3, 2)}   # M:r2_the_offer_levels_of_s2
SIZE = ((Fraction(3, 2), 'BIG'), (Fraction(1), 'FULL'), (Fraction(4, 5), 'FAIR'), (Fraction(1, 2), 'SMALL'))   # M:r6_sizes_big_full_fair_small
SIZE_AT = {'SMALL': '0.5', 'FAIR': '0.8', 'FULL': '1', 'BIG': '1.5'}
BAND = ((Fraction(-1, 4), 'NO_HEAT'), (Fraction(-1, 2), 'SMALL'), (Fraction(-1), 'MEDIUM'), (Fraction(-3, 2), 'BIG'), (Fraction(-2), 'DEEP'))   # M:r5_band_edges
SAID = {'NO_HEAT': 'NO HEAT'}                                                # the owner's words in the line


def first_touch(P, L):
    """(offset us of the first moment at or above L, or None): the first of the path's new highs that reaches L"""
    for t, q in zip(P.hi_t, P.hi_q):
        if P.v(q) >= L:
            return int(t)                                                    # M:r2_first_new_high_at_or_above_the_level
    return None


def heat_before(P, t):
    """the lowest value before the moment t (the whole window when t is None): the last new low before it"""
    if t is None:
        return P.v(P.lo_q[-1])                                               # M:r4_whole_window_when_no_touch
    j = bisect.bisect_left([int(x) for x in P.lo_t], t) - 1
    return P.v(P.lo_q[j])                                                    # M:r4_lowest_before_the_touch


def band(h):
    for edge, word in BAND:
        if h >= edge:
            return word
    return 'BURN'                                                            # M:r5_burn_below_minus_2


def speed(t):
    if t is None:
        return 'NONE'                                                        # M:r3_none_not_within_240
    return 'FAST' if t <= 60 * MIN else 'SLOW'                               # M:r3_fast_within_60_slow_within_240


def gradings(P):
    """{(what, level): (value, empty reason)} of one entry's path"""
    g = {}; tt = {}
    for l, L in LEVEL.items():
        t = first_touch(P, L); tt[l] = t; h = heat_before(P, t)
        g['touch', l] = (None, 'NO_TOUCH') if t is None else (Decimal(t) / Decimal(US), None)   # M:r2_touch_seconds_exact_or_no_touch
        g['speed', l] = (speed(t), None)
        g['heat', l] = (Decimal(TP.r6(h)), None)                              # M:r10_heat_6_decimals_half_away_from_zero
        g['heatband', l] = (band(h), None)
    top = P.v(P.hi_q[-1])
    size = next((w for edge, w in SIZE if top >= edge), 'NONE')              # M:r6_highest_band_reached
    g['offer_size', 'all'] = (size, None)
    hb = g['heatband', '0.5'][0]; sp = speed(tt[SIZE_AT[size]]) if size != 'NONE' else 'NONE'
    g['line', '0.5'] = ('offer %s, %s, after a %s heat' % (size, sp, SAID.get(hb, hb)), None)   # M:r7_line_headline_heat_at_small
    if tt['0.5'] is None or hb in ('DEEP', 'BURN'):
        v = 'GOOD_SKIP'                                                      # M:r8_good_skip_no_offer_or_deep_burn
    else:
        v = 'GOOD_ENTER' if hb in ('NO_HEAT', 'SMALL') else 'GOOD_WAIT'      # M:r8_good_enter_or_wait
    g['verdict', '0.5'] = (v, None)
    return g


def _path_rows(D, fires, inputs, kw):
    """TRUTH_PATH's day rows of D: the argument when given, else TRUTH_PATH run here"""
    if inputs and 'TRUTH_PATH' in inputs and D in inputs['TRUTH_PATH']:
        return inputs['TRUTH_PATH'][D]                                      # M:r1_path_rows_as_an_argument
    return TP.day(D, fires, **kw)


def _rows(fires, out):
    """{fid: {name: row}} of every setting and its quotes beside, from TRUTH_PATH's rows"""
    idx = {F['fid']: i for i, F in enumerate(fires['rows'])}; res = {}
    for F in fires['rows']:
        fid = F['fid']; e = F['e']; end = e + WIN; r = res[fid] = {}
        for suffix in ('', '.quotes_off'):                                   # M:r12_quotes_beside_from_the_quotes_paths
            g = {}
            for ent, sid in INPUT.items():
                p = out[sid + suffix][idx[fid]]
                g[ent] = (p, gradings(p[2]) if p[2] is not None else None)
            for s in SET:
                p, gg = g[s['entry']]
                if gg is None:
                    r[s['setting'] + suffix] = (fid, end, None, end, p[4], p[5], '')   # M:r1_empty_path_passes_its_reason
                    continue
                v, rs = gg[s['what'], s['level']]
                if rs:
                    r[s['setting'] + suffix] = (fid, end, None, end, False, rs, '')   # M:r11_an_empty_value_carries_no_flag
                else:
                    r[s['setting'] + suffix] = (fid, end, v, end, False, None, p[6])  # M:r9_as_of_known_at_e_plus_240 M:r11_flags_pass_through
    return res


def manifest(man):
    return man + '%s@%s\n' % (os.path.basename(TP.__file__), ST.sha16(TP.__file__))


def day(D, fires, inputs=None, **kw):
    """every setting of every fire given, the quotes beside: ({name: [row]}, manifest)"""
    out, man = _path_rows(D, fires, inputs, kw)
    res = _rows(fires, out)
    names = [s['setting'] for s in SET] + [s['setting'] + '.quotes_off' for s in SET]
    return {n: [res[F['fid']][n] for F in fires['rows']] for n in names}, manifest(man)


def at(e_us, fire, fires, inputs=None, **kw):
    """the read at the moment e of one fire: ({name: row}, manifest); empty NOT_YET before e + 240 minutes"""
    D = TPC.day_of(fire['e']); one = dict(fires, rows=[fire])
    if inputs and 'TRUTH_PATH' in inputs and D in inputs['TRUTH_PATH']:
        full, man = inputs['TRUTH_PATH'][D]; i = [F['fid'] for F in fires['rows']].index(fire['fid'])
        out = {n: [rows[i]] for n, rows in full.items()}
    else:
        out, man = TP.day(D, one, **kw)
    r = _rows(one, out)[fire['fid']]
    return {n: ((x[0], e_us, None, e_us, False, 'NOT_YET', '') if e_us < x[3] else x) for n, x in r.items()}, manifest(man)   # M:r9_not_yet_before_the_end


def _stamp_rows_e1(name, rows, manifest_text, D, entries=None):
    """the 8 stamps of each row; entries {fid: e_us} gives age_at_entry (-14,400 s: hindsight)"""
    src = [('SOURCE_TRUTH_GRADE_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, fid), v, PRODUCER, src, P, ka, (entries or {}).get(fid), TP.GAP // US, st, rs, [x for x in fl.split(',') if x])
            for fid, P, v, ka, st, rs, fl in rows]


def l0b(out, fires):
    """{name: [row keyed by fid]} of day(D, fires) -> {name: [(coin, as_of_us, value, known_at_us, stale, empty_reason, flags)]}"""
    return FF.by_fire(out, fires['rows'] if isinstance(fires, dict) else fires)   # M:r14_fid_after_the_flags_every_row_of_the_fire


def stamp_rows(name, rows, manifest_text, D, entries=None):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in _stamp_rows_e1(name, rows, manifest_text, D, entries)]
