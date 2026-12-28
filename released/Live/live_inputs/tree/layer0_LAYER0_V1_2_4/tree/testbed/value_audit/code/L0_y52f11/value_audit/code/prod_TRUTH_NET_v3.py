#!/usr/bin/env python3
"""prod_TRUTH_NET_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). EDITION 3, IMPORT ONLY (FOR ALL 21:41:50Z,
THE IMPORT FIX SPLIT) = edition 2 (prod_TRUTH_NET_v2.py eacf3b9da1c64763: edition 1 prod_TRUTH_NET_v1.py c8ea830df625f4a1 imported whole, plus the fire id
form) in one file: edition 1's lines byte for byte (its rules, values, rows and stamps) and edition 2's l0b() and stamp_rows(), with ONE
change: TRUTH_PATH is the edition in force, loaded through code/edition_loader_v1.py (EL.load('TRUTH_PATH'): the newest row of
registers/PRODUCER_EDITIONS.tsv, its sha16 checked), never prod_TRUTH_PATH_v1.py by name. The two names the in-force edition does not
carry itself (US, day_of) are read from its edition-1 core TP.E1, inside TRUTH_PATH's own chain (prod_TRUTH_PATH_v4.py: fire_rows, day
and at are edition 1's). The stamps and the manifest name the in-force file. Edition 1's docstring follows.

prod_TRUTH_NET_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_NET, written from its card
registers/CARD_TRUTH_NET_V1.md (10 rules) and its settings registers/SETTINGS_TRUTH_NET_V1.tsv (80 settings), nothing else. Built on
TRUTH_PATH (prod_TRUTH_PATH_v1.py): it takes TRUTH_PATH's day rows as an argument (inputs = {'TRUTH_PATH': {D: (rows, manifest)}}) and runs
TRUTH_PATH itself only when none are given. Per fire, entry and plan of the owner's ladder (THOUGHT_PROCESS_V2 s4: take +X, stop -Y, out at
W): the first touch decides; +X, -Y, or the close at W; points net of fee (TRUTH_PATH's paths hold the fee). Beside, switched off, the same
from TRUTH_PATH's quotes paths: '<S>.quotes_off'. Exact: the take and the stop are found on TRUTH_PATH's integers (Path.v()). No clock, no
randomness, no file written.
  day(D, fires, inputs=None, **kw)          every setting of every fire given: ({name: [row]}, manifest)
  at(e_us, fire, fires, inputs=None, **kw)   the read at a moment e of one fire: empty NOT_YET before e + W
A row is (fid, as_of_us, value or None, known_at_us, stale, empty_reason, flags); a value is a Decimal (+X, -Y, or the close to 6 decimals).
as_of = known_at = e + W. stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number)."""
import csv, hashlib, os, sys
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
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_TRUTH_NET_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), FF.THIS, os.path.abspath(TP.__file__), os.path.abspath(ST.__file__), SETTINGS]
INPUT = {('fade', '60'): 'S02', ('fade', '240'): 'S03', ('ride', '60'): 'S04', ('ride', '240'): 'S05'}   # M:r1_input_the_path_of_the_entry_and_window


def plan(P, X, Y):
    """the result of take +X, stop -Y on the path P (its window is the plan's W), an exact fraction"""
    take = next((int(t) for t, q in zip(P.hi_t, P.hi_q) if P.v(q) >= X), None)   # M:r2_take_first_new_high_at_or_above_X
    stop = next((int(t) for t, q in zip(P.lo_t, P.lo_q) if P.v(q) <= -Y), None)  # M:r3_stop_first_new_low_at_or_below_minus_Y
    if take is not None and (stop is None or take < stop):
        return X                                                             # M:r4_take_first_r5_pays_X_exactly
    if stop is not None:
        return -Y                                                            # M:r4_stop_first_r5_costs_Y_exactly
    return P.v(P.closes[-1])                                                 # M:r4_the_rest_close_at_W


def _path_rows(D, fires, inputs, kw):
    if inputs and 'TRUTH_PATH' in inputs and D in inputs['TRUTH_PATH']:
        return inputs['TRUTH_PATH'][D]                                      # M:r1_path_rows_as_an_argument
    return TP.day(D, fires, **kw)


def _rows(fires, out):
    idx = {F['fid']: i for i, F in enumerate(fires['rows'])}; res = {}
    for F in fires['rows']:
        fid = F['fid']; r = res[fid] = {}
        for suffix in ('', '.quotes_off'):                                   # M:r9_quotes_beside_from_the_quotes_paths
            for s in SET:
                p = out[INPUT[s['entry'], s['window_min']] + suffix][idx[fid]]; end = F['e'] + int(s['window_min']) * MIN
                if p[2] is None:
                    r[s['setting'] + suffix] = (fid, end, None, end, p[4], p[5], '')   # M:r1_empty_path_passes_its_reason
                    continue
                v = plan(p[2], Fraction(s['take']), Fraction(s['stop']))
                r[s['setting'] + suffix] = (fid, end, Decimal(TP.r6(v)), end, False, None, p[6])   # M:r6_6_decimals M:r7_known_at_e_plus_W M:r8_flags_pass
    return res


def manifest(man):
    return man + '%s@%s\n' % (os.path.basename(TP.__file__), ST.sha16(TP.__file__))


def day(D, fires, inputs=None, **kw):
    out, man = _path_rows(D, fires, inputs, kw)
    res = _rows(fires, out)
    names = [s['setting'] for s in SET] + [s['setting'] + '.quotes_off' for s in SET]
    return {n: [res[F['fid']][n] for F in fires['rows']] for n in names}, manifest(man)


def at(e_us, fire, fires, inputs=None, **kw):
    D = TPC.day_of(fire['e']); one = dict(fires, rows=[fire])
    if inputs and 'TRUTH_PATH' in inputs and D in inputs['TRUTH_PATH']:
        full, man = inputs['TRUTH_PATH'][D]; i = [F['fid'] for F in fires['rows']].index(fire['fid'])
        out = {n: [rows[i]] for n, rows in full.items()}
    else:
        out, man = TP.day(D, one, **kw)
    r = _rows(one, out)[fire['fid']]
    return {n: ((x[0], e_us, None, e_us, False, 'NOT_YET', '') if e_us < x[3] else x) for n, x in r.items()}, manifest(man)   # M:r7_not_yet_before_e_plus_W


def _stamp_rows_e1(name, rows, manifest_text, D, entries=None):
    src = [('SOURCE_TRUTH_NET_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, fid), v, PRODUCER, src, P, ka, (entries or {}).get(fid), TP.GAP // US, st, rs, [x for x in fl.split(',') if x])
            for fid, P, v, ka, st, rs, fl in rows]


def l0b(out, fires):
    """{name: [row keyed by fid]} of day(D, fires) -> {name: [(coin, as_of_us, value, known_at_us, stale, empty_reason, flags)]}"""
    return FF.by_fire(out, fires['rows'] if isinstance(fires, dict) else fires)   # M:r11_fid_after_the_flags_every_row_of_the_fire


def stamp_rows(name, rows, manifest_text, D, entries=None):
    pr = ';'.join('%s@%s' % (os.path.basename(p), ST.code_sha16(p)) for p in PRODUCER)
    return [dict(s, producer=pr) for s in _stamp_rows_e1(name, rows, manifest_text, D, entries)]
