#!/usr/bin/env python3
"""prod_BOOKLEAN_v3.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3, THE CORE = edition 1 (prod_BOOKLEAN_v1.py 6a93bf47336a2b71)
with ONLY its producer imports through the one loader (code/edition_loader_v1.py: the newest row of registers/PRODUCER_EDITIONS.tsv,
sha16 checked; FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z; registers/EDITION_IMPORTS_AUDIT_V1.tsv 7e465c01420c04a8, BOOKLEAN
rows): D2 and Y1 are the editions in force, never prod_D2_v1 or prod_Y1_v3 by name. Every rule, value, setting and name unchanged. It is
not built by itself: edition 4 (prod_BOOKLEAN_v4.py) wraps it whole, as edition 2 wraps edition 1. EDITION 1 FOLLOWS.
prod_BOOKLEAN_v1.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF BOOKLEAN book_lean, written from its card
registers/CARD_BOOKLEAN_V1.md (8 rules) and registers/SETTINGS_BOOKLEAN_V1.tsv (2 settings), nothing else: at every engine CUSUM EXHAUSTION
trigger of D (Y1 rule 1 by Y1's own function, prod_Y1_v3.fires), whether the top of the book of its coin leans our trade's way (S01: WITH,
AGAINST, BALANCED) and the bid share it is read from (S02), from D2's S03 ob_imb at the fire's moment (prod_D2_v1, its own functions
coin_tops and coin_row at the fire moments of each roster coin: the same lines as D2's at(), which computes every coin and the market).
  day(D, inputs=None)                  every setting at every engine fire of D, keyed E:<fid> as Y1, as_of the fire's t
  at(e_us, coin, side, inputs=None)    every setting for a fire of the coin on our side ('LONG' or 'SHORT') at the moment e
inputs={'D2': {(coin, e_us): row}}: D2's S03 row at each fire's moment (coin, as_of_us, value or None, known_at_us, stale, reason, flags);
a fire with no row there is a coin D2 does not read (OFF_ROSTER). A row is (who, as_of_us, value or None, known_at_us, stale, empty_reason,
flags). No clock, no randomness; no file written but the readers' packs. Every rule is one line marked '# M:r<n>_<name>'."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_fire_list_v1 as RF
import edition_loader_v1 as EL
D2 = EL.load('D2')                                                                        # edition 3: D2 through the loader
Y1 = EL.load('Y1')                                                                        # edition 3: Y1 through the loader
import prod_stamper_v2 as ST
US = 10 ** 6
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_BOOKLEAN_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), os.path.abspath(D2.__file__), os.path.abspath(Y1.__file__), RF.THIS, os.path.abspath(ST.__file__), SETTINGS]


def fmt(d):
    s = format(d.normalize(), 'f')
    return Decimal('0' if s in ('-0', '') else s)


def lean(x, side):
    """rule 6: x D2's S03 as written, side +1 LONG / -1 SHORT"""
    if x == 0:
        return 'BALANCED'                                                                      # M:r6_balanced_at_the_middle
    return 'WITH' if (x > 0) == (side > 0) else 'AGAINST'                                      # M:r6_with_when_the_share_leans_our_way


def row(who, e, s, r, side):
    if r is None:
        return (who, e, None, e, False, 'OFF_ROSTER', '')                                     # M:r4_a_coin_d2_does_not_read
    if r[2] is None:
        return (who, e, None, r[3], bool(r[4]), r[5], '')                                     # M:r3_d2_reason_known_at_stale_pass
    x = Decimal(r[2])
    v = lean(x, side) if s['given'] == 'lean' else fmt((1 + x) / 2)                           # M:r5_the_bid_share_1_plus_x_over_2
    return (who, e, v, r[3], False, None, '')                                                 # M:r7_known_at_d2s


def d2_rows(D, F, forensics, store, packs, expected):
    """rule 3: D2's S03 row at each fire's moment, by D2's own functions, for the roster coins: ({(coin, e): row}, sources)"""
    ro = D2.roster(D, forensics)
    if ro is None:
        return {(c, e): (c, e, None, e, False, 'NO_ROSTER', '') for who, c, e, side, card in F}, {}   # M:r3_no_roster_d2_rule_15
    sy = dict(ro[2]); by, out, src = {}, {}, {ro[0]: ro[1]}
    for who, c, e, side, card in F:
        by.setdefault(c, set()).add(e)
    for c in sorted(by):
        if c not in sy:
            continue                                                                          # M:r4_off_the_roster_no_row
        mom = sorted(by[c])
        st, s = D2.coin_tops(c, sy[c], D, 'bt', mom, store, packs, expected); src.update(s)   # M:r3_d2_row_in_force_at_e
        for u, x in zip(mom, st):
            out[(c, u)] = D2.coin_row(c, u, x, 'S03')                                         # M:r3_d2_s03
    return out, src


def manifest(src):
    return ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in sorted(src.items()))


def day(D, forensics=PT.FOR, store=PT.STORE, packs=None, expected=None, workers=1, inputs=None):
    """every setting at every engine fire of D: ({name: [row]}, manifest)"""
    rd = RF.FireListReader(for_root=forensics, packs=os.path.join(packs, 'fire_list_v1') if packs else None, expected=expected)   # M:r8_expected_sha16
    F = Y1.fires(rd, D); src = dict(rd.sources)                                               # M:r1_y1_rule_1_r2_the_fade
    if inputs is not None:
        X = inputs.get('D2', {})
    else:
        X, s2 = d2_rows(D, F, forensics, store, packs, expected); src.update(s2)
    out = {s['setting']: [] for s in SET}
    for who, c, e, side, card in F:
        for s in SET:
            out[s['setting']].append(row(who, e, s, X.get((c, e)), side))                      # M:c_day_one_row_per_fire
    return out, manifest(src)


def at(e_us, coin, side, forensics=PT.FOR, store=PT.STORE, packs=None, expected=None, workers=1, inputs=None):
    """every setting for a fire of the coin on our side at e (rule 7): ({name: row}, manifest)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d'); sd = 1 if side == 'LONG' else -1
    F = [(coin, coin, e_us, sd, None)]; src = {}
    if inputs is not None:
        X = inputs.get('D2', {})
    else:
        X, src = d2_rows(D, F, forensics, store, packs, expected)
    return {s['setting']: row(coin, e_us, s, X.get((coin, e_us)), sd) for s in SET}, manifest(src)   # M:r7_at_e


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest by name and sha16; age_at_entry 0; max_staleness 30 s"""
    src = [('SOURCE_BOOKLEAN_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, P if entry_us is None else entry_us, 30, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
