#!/usr/bin/env python3
"""prod_TRUTH_TRAIL_v3.py (HCK2 for the JUDGE, 6 Oct 2026, board gH; PAPER F258). EDITION 3, IMPORT ONLY (FOR ALL 21:41:50Z,
THE IMPORT FIX SPLIT) = edition 2 (prod_TRUTH_TRAIL_v2.py 8fad2683c5193bb6: edition 1 prod_TRUTH_TRAIL_v1.py ee992a7e1dee0cc8 imported whole,
plus the one clock of l0b() and the stamps) in one file: edition 1's lines byte for byte (every value rule, fire_rows(), day(), at()) and
edition 2's MARK, grid(), on_grid(), l0b() and stamp_rows() in place of edition 1's l0b() and stamp_rows(), with ONE change: TRUTH_PATH
is the edition in force, loaded through code/edition_loader_v1.py (EL.load('TRUTH_PATH'): the newest row of
registers/PRODUCER_EDITIONS.tsv, its sha16 checked), never prod_TRUTH_PATH_v1.py by name; the names the in-force edition does not carry
itself (US, Book, _RD, day_of, fee, flags_of, manifest, needed, read, roster, secs) are read from its edition-1 core TP.E1, inside
TRUTH_PATH's own chain (prod_TRUTH_PATH_v4.py: fire_rows, day, at and their value code are edition 1's). BASE names the in-force file.
Edition 2's and edition 1's docstrings follow.

EDITION 2: prod_TRUTH_TRAIL_v2.py (TRT, the JUDGE lane, 6 Oct 2026, board t2). PAPER F258. STEP 2 (build): TRUTH_TRAIL edition 2, from its card
registers/CARD_TRUTH_TRAIL_V3.md (edition 3: rule 13 on the one clock; OPEN-T6 A, OPEN-T7 A until the owner rules) and the settings
registers/SETTINGS_TRUTH_TRAIL_V1.tsv (51486a5c24678927, unchanged). It is prod_TRUTH_TRAIL_v1.py (ee992a7e1dee0cc8) imported whole and
checked by its sha16 at import: fire_rows(), day(), at() and every value rule (card rules 1 to 12 and 14 to 17) are v1's, called through the
module, so no value, secs, exit, reason or flag can move. This edition moves the built day's time only (card rule 13, the one clock):
l0b(out, fires) puts every row at as_of_us = known_at_us = grid(e + W), grid(t) the first mark of the 5-second base grid at or after t,
ceil(t / 5,000,000) x 5,000,000 microseconds since 1970-01-01 00:00:00 UTC (t itself on a mark; every UTC day starts on a mark): never
before the plan is whole, at most 4.999999 s after; stamp_rows() stamps that built time. day() and at() keep e + W (OPEN-T6 A: the reading
of a moment stays exact; a reader at a mark T sees the same rows either way, e + W <= T exactly when grid(e + W) <= T).
  fire_rows(kind, D, ...), day(D, fires, ...), at(e_us, fire, fires, ...)   v1's, unchanged
  grid(t)                                                   the first mark of the 5 s grid at or after t (microseconds)
  on_grid(out)                                              day()'s {name: [row]} with as_of and known_at at grid(e + W)
  l0b(out, fires)                                           the built day's rows on the grid, in the fire id form (rule 18)
  stamp_rows(name, rows, manifest_text, D, entries=None)    the 8 stamps of the built time
A row is v1's (fid, as_of_us, value or None, known_at_us, stale, empty_reason, flags). Every rule of this edition is one line marked
'# M:r<n>_<name>' (n = the card's rule number). No clock, no randomness, no file written.
  python3 -c "import prod_TRUTH_TRAIL_v2 as T; f = T.fire_rows('engine', '20260917'); out, man = T.day('20260917', f); b = T.l0b(out, f)"   (from code/)
EDITION 1: prod_TRUTH_TRAIL_v1.py (TRT, the JUDGE lane, 6 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF TRUTH_TRAIL, written from its card
registers/CARD_TRUTH_TRAIL_V1.md (1352e75775aac595: 18 rules; OPEN-T1 to T5 ruled A, the JUDGE 10:25:01Z) and its settings
registers/SETTINGS_TRUTH_TRAIL_V1.tsv (51486a5c24678927: 3,248 settings), nothing else. For every fire of the rows the caller gives, each
entry (fade: the fire's side; ride: the mirror) and each window W (60, 240 minutes): TRUTH_PATH's path at full resolution, its states read
with TRUTH_PATH's own code (prod_TRUTH_PATH_v1.py c470cd10d20d1e55, imported whole and checked by its sha16 at import: Book, read(),
flags_of(), fee(), roster(), fire_rows(), the lines of its fire_values() that make the states Kw, Qw); on it every trail plan of the owner's
grid (arm A, trail T, stop S: net, secs, exit) and the fixed pairs +0.6/-0.6 and +0.8/-0.8 (TRUTH_NET's rules). Beside, switched off, the
same on quotes: '<S>.quotes_off'. Exact: every level is compared on TRUTH_PATH's integers. No clock, no randomness, no file written but
the readers' own packs (in the packs folders the caller names).
  fire_rows(kind, D, ...)                                   TRUTH_PATH's (card rule 1)
  day(D, fires, store=None, forensics=PT.FOR, packs=None, expected=None, workers=1)   ({name: [row]}, manifest), rows in the fires' order
  at(e_us, fire, fires, store=None, ...)                    ({name: row}, manifest): empty NOT_YET before e + W
  l0b(out, fires)                                           the built day's rows: the fire's coin, ..., flags with 'fid=<fid>' last
  stamp_rows(name, rows, manifest_text, D, entries=None)    the 8 stamps
A row is (fid, as_of_us, value or None, known_at_us, stale, empty_reason, flags): net a Decimal (6 decimals; a pair's +X, -Y exactly),
secs a Decimal (seconds after e, exact), exit a word (TRAIL, STOP, OUT_ARMED, OUT). as_of = known_at = e + W. Every rule is one line marked
'# M:r<n>_<name>' (n = the card's rule number).
  python3 -c "import prod_TRUTH_TRAIL_v1 as T; f = T.fire_rows('engine', '20260917'); out, man = T.day('20260917', f)"   (from code/)"""
import csv, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
import l0b_fire_form_v1 as FF
import prod_stamper_v2 as ST
TP = EL.load('TRUTH_PATH')                                                   # the in-force edition (registers/PRODUCER_EDITIONS.tsv)
TPC = getattr(TP, 'E1', TP)                                                  # its edition-1 core, inside its own chain
BASE = (os.path.basename(TP.__file__), ST.sha16(TP.__file__))               # the in-force file (its sha16 checked by the loader)
US, MIN = TPC.US, TP.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_TRUTH_TRAIL_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__)] + list(TP.PRODUCER) + [FF.THIS, SETTINGS]
WS = (60, 240)
WHAT = {'net': 0, 'secs': 1, 'exit': 2}
BY = {}
for _s in SET:
    BY.setdefault((int(_s['window_min']), _s['entry']), []).append(_s)
fire_rows = TP.fire_rows                                                     # M:r1_the_fires_are_the_callers_rows


def _ceil(x):
    return -((-x.numerator) // x.denominator)


def _floor(x):
    return x.numerator // x.denominator


def plans(K, Q, e, W, sign, fee_):
    """every trail plan and fixed pair of one path (card rules 3 to 12): ({(A, T, S): (net, secs_us, exit)}, {(X, Y): net}), net an exact
    fraction; K the states' moments (e first), Q their mid sums (TRUTH_PATH's integers), sign +1 when the entry's value rises with the mid"""
    q0 = int(Q[0]); d = sign * (Q.astype(np.int64) - q0); n = len(d)
    M = np.maximum.accumulate(d); m = np.minimum.accumulate(d); dd = M - d   # M:r3_exact_on_the_integers_of_TRUTH_PATH
    val = lambda i: Fraction(int(d[i]) * 100, q0) - fee_                     # M:r8_the_fill_is_the_value_of_the_closing_state
    up = lambda L: int(np.searchsorted(M, _ceil((Fraction(L) + fee_) * q0 / 100), side='left'))   # M:r4_arm_first_state_at_or_above_A
    dn = lambda L: int(np.searchsorted(-m, -_floor((fee_ - Fraction(L)) * q0 / 100), side='left'))   # M:r5_stop_first_state_at_or_below_minus_S
    out_v = val(n - 1); out_t = W * MIN                                      # M:r7_out_at_W_the_value_of_the_state_in_force_at_e_plus_W
    falls = {}
    tr = {}
    for (A, T, S) in GRID:
        a = up(A); s = dn(S)
        if s < n and s <= a:
            tr[A, T, S] = (val(s), int(K[s]) - e, 'STOP')                    # M:r5_stopped_before_the_arm_heat_first
            continue
        if a < n:
            if T not in falls:
                falls[T] = np.flatnonzero(dd >= _ceil(Fraction(T) * q0 / 100))   # M:r6_a_fall_of_T_from_the_high_since_the_arm
            f = falls[T]; j = int(np.searchsorted(f, a + 1, side='left'))
            if j < len(f):
                tr[A, T, S] = (val(int(f[j])), int(K[int(f[j])]) - e, 'TRAIL')   # M:r6_trail_close_first_state_after_the_arm
            else:
                tr[A, T, S] = (out_v, out_t, 'OUT_ARMED')                    # M:r10_out_armed
            continue
        tr[A, T, S] = (out_v, out_t, 'OUT')                                  # M:r10_out_never_armed
    pr = {}
    for (X, Y) in PAIRS:
        t_ = up(X); s = dn(Y)
        pr[X, Y] = Fraction(X) if t_ < n and t_ < s else (-Fraction(Y) if s < n else out_v)   # M:r11_pairs_take_X_stop_Y_exactly_else_the_close
    return tr, pr


GRID = sorted({(s['arm'], s['trail'], s['stop']) for s in SET if s['arm']}, key=lambda k: tuple(Fraction(x) for x in k))
PAIRS = sorted({(s['take'], s['stop']) for s in SET if s['take']}, key=lambda k: tuple(Fraction(x) for x in k))


def written(s, tr, pr):
    """the value of setting s from the plans of its path (card rules 9 and 12)"""
    if s['take']:
        return Decimal(TP.r6(pr[s['take'], s['stop']]))                     # M:r12_pairs_X_and_Y_as_the_owner_writes_them
    v = tr[s['arm'], s['trail'], s['stop']]; k = WHAT[s['what']]
    if k == 0:
        return Decimal(TP.r6(v[0]))                                          # M:r12_net_rounded_once_to_6_decimals
    if k == 1:
        return Decimal(TPC.secs(v[1]))                                        # M:r9_secs_from_e_to_the_close_exact
    return v[2]                                                              # M:r10_exit_a_word


def fire_values(B, F, fee_, off, suffix):
    """{name: row} of one fire on one stream (card rules 2 to 14)"""
    e, coin, fid = F['e'], F['coin'], F['fid']; out = {}
    for W in WS:
        end = e + W * MIN; rs, i0, b = TPC.read(B, e, W)                      # M:r2_the_path_of_TRUTH_PATH_rules_4_to_12 M:r17_a_late_hole_empties_the_window
        if rs:
            for ent in ('fade', 'ride'):
                for s in BY[W, ent]:
                    out[s['setting'] + suffix] = (fid, end, None, end, rs == 'FEED_HOLE', rs, '')   # M:r2_empty_path_passes_its_reason_no_flag
            continue
        K = np.r_[e, B.K[i0 + 1:b]].astype(np.int64); Q = np.r_[B.QS[i0], B.QS[i0 + 1:b]].astype(np.int64)   # M:r2_the_states_Kw_Qw_of_TRUTH_PATH
        fl = TPC.flags_of(B, e, W, coin, off)                                 # M:r14_the_paths_flags_pass_through
        for ent in ('fade', 'ride'):
            sign = F['side'] if ent == 'fade' else -F['side']                # M:r2_fade_the_side_ride_the_mirror
            tr, pr = plans(K, Q, e, W, sign, fee_)
            for s in BY[W, ent]:
                out[s['setting'] + suffix] = (fid, end, written(s, tr, pr), end, False, None, fl)   # M:r13_as_of_known_at_e_plus_W
    return out


def coin_job(job):
    """every fire of one coin, both streams: ({fid: {name: row}}, {source: sha16}) (TRUTH_PATH's coin_job, the same reading)"""
    coin, sym, off, fires, store, packs, expected, fee_ = job
    days = sorted({D for F in fires for D in TPC.needed(F['e'], 240)})       # M:r2_days_read_TRUTH_PATH_rule_4
    res = {F['fid']: {} for F in fires}; src = {}
    for kind, mod, suffix in TP.STREAMS:                                     # M:r15_quotes_beside_switched_off
        pk = packs.get(kind) if isinstance(packs, dict) else (os.path.join(packs, mod.PACK_DIR) if isinstance(packs, str) else None)
        B = TPC.Book(mod, coin, sym, days, store, pk, expected)               # M:r16_a_changed_file_is_refused
        for F in fires:
            res[F['fid']].update(fire_values(B, F, fee_, off, suffix))
        for k, r in list(TPC._RD.items()):
            if k[1] == sym and k[0] == mod.STREAM:
                src.update({os.path.basename(p): h for p, h in r.sources.items()})
                for D in days:
                    r.forget(D)
        del B
    return res, src


def _run(D, fires, store, forensics, packs, expected, workers):
    ro = TPC.roster(D, forensics); fee_, dials = TPC.fee(); sy = ro[2] if ro else {}
    by = {}
    for F in fires['rows']:
        by.setdefault(F['coin'], []).append(F)
    jobs = [(c, sy.get(c, c + 'USDT'), c not in sy, fs, store, packs, expected, fee_) for c, fs in sorted(by.items())]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    rows, src = {}, {}
    for r, s in got:
        rows.update(r); src.update(s)
    return rows, TPC.manifest(src, ro, dials, fires) + '%s@%s\n' % (BASE[0], BASE[1])


def day(D, fires, store=None, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """every setting of every fire given, the quotes beside: ({name: [row]}, manifest), rows in the order of the fires given"""
    rows, man = _run(D, fires, store, forensics, packs, expected, workers)
    names = [s['setting'] for s in SET] + [s['setting'] + '.quotes_off' for s in SET]
    return {n: [rows[F['fid']][n] for F in fires['rows']] for n in names}, man


def at(e_us, fire, fires, store=None, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """the read at the moment e of one fire (a row of fires['rows']): ({name: row}, manifest)"""
    one = dict(fires, rows=[fire]); D = TPC.day_of(fire['e'])
    rows, man = _run(D, one, store, forensics, packs, expected, 1)
    return {n: ((r[0], e_us, None, e_us, False, 'NOT_YET', '') if e_us < r[3] else r) for n, r in rows[fire['fid']].items()}, man   # M:r13_not_yet_before_e_plus_W

MARK = 5 * US                                                                 # M:r13_the_5_second_base_grid_from_00_00_00_UTC


def grid(t):
    """the first mark of the 5 s base grid at or after t (microseconds since 1970-01-01 00:00:00 UTC); t itself on a mark"""
    return -((-int(t)) // MARK) * MARK                                        # M:r13_grid_the_first_mark_at_or_after


def on_grid(out):
    """day()'s rows with as_of and known_at moved to grid(e + W); value, stale, reason and flags unchanged"""
    return {n: [(r[0], grid(r[1]), r[2], grid(r[3]), r[4], r[5], r[6]) for r in rows] for n, rows in out.items()}   # M:r13_as_of_known_at_at_grid_e_plus_W


def l0b(out, fires):
    """{name: [row keyed by fid]} of day(D, fires) -> {name: [(coin, as_of_us, value, known_at_us, stale, empty_reason, flags)]} on the grid"""
    return FF.by_fire(on_grid(out), fires['rows'] if isinstance(fires, dict) else fires)   # M:r18_fid_after_the_flags_every_row_of_the_fire


def stamp_rows(name, rows, manifest_text, D, entries=None):
    """the 8 stamps of each row at its built time grid(e + W); entries {fid: e_us} gives age_at_entry (e less as_of: negative, hindsight)"""
    src = [('SOURCE_TRUTH_TRAIL_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, fid), v, PRODUCER, src, grid(P), grid(ka), (entries or {}).get(fid), TP.GAP // US, st, rs, [x for x in fl.split(',') if x])
            for fid, P, v, ka, st, rs, fl in rows]                            # M:r13_the_stamps_of_the_built_time
