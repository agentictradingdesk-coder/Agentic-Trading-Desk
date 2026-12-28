#!/usr/bin/env python3
"""prod_C6_v3.py (P1B for the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build), EDITION 3 OF THE PRODUCER OF C6 market_motion,
written from registers/CARD_C6_V4.md and registers/SETTINGS_C6_V2.tsv: S01 to S08 are edition 2 (prod_C6_v2.py ebca56b53e19db5b, imported
as it is, proven by CARD_C6_V3 part 5); new: the four label floors of the owner's ruling 7 (OWNER_RULINGS_20261005_RULED_V1.md
8efd890e7bcba100), card rules 19 to 21:
  S09 pos_top 0.9 and S10 pos_bottom 0.1 (E1_LABEL_DIALS_V2.json e869d81d911e965b: "RULED 0.9", "RULED 0.1") at every minute end;
  S11 hot_heat and S12 hot_dial_2h (E1_LABEL_DIALS_V2: "TOP 10%" of minutes; the old values never carried): the k-th highest of the
  values of C6's S07 heat (C7's S07 dial_2h) at the minute ends of the 62 days before D, k = ceil(n / 10), read from the built days'
  files <l0b>/<day>/C6.tsv.gz (C7.tsv.gz), each checked against its parts manifest; empty NO_HISTORY while any of those 62 days is
  not built, NO_VALUES when none of their values is there; the linear interpolation at 0.9 beside, switched off ('.interp_off').
No clock, no randomness, no file written: the same inputs and the same built days give the same rows.
  day(D, ..., inputs=None)          edition 2's day() and S09 to S12 at the 1,440 minute ends; inputs as edition 2 ({'C7': {D: rows},
                                    'manifest': text}) and 'l0b': the root of the built days (default VOLAT_L0B, else
                                    ${DATA_DRIVE}/volat_l0b, else ~/mnt/WDBLACK/volat_l0b)
  at(e_us, coin, ..., inputs=None)  edition 2's at() and S09 to S12 of the last full minute (inputs as edition 2, and 'l0b')
  floors(D, root)                   S09 to S12 of D: ({name: (value or None, known_at or None, reason)}, manifest lines)
Rows as edition 1: (BTC or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags). Every rule of the floors is one
line marked '# M:r<19|20|21x>_<name>'."""
import csv, datetime, gzip, hashlib, os, sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_C6_v2 as V2
V1, C7 = V2.V1, V2.C7
C4, BT, ST, PT = V2.C4, V2.BT, V2.ST, V2.PT
US, MIN, STALE_S = V2.US, V2.MIN, V2.STALE_S
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C6_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
SP = {s['setting']: s for s in SET}
BTC_SET = V1.BTC_SET
PRODUCER = [os.path.abspath(__file__), SETTINGS] + V2.PRODUCER
POS_TOP, POS_BOTTOM = '0.9', '0.1'                                                         # M:r19_pos_top_0_9 M:r20_pos_bottom_0_1
WINDOW_DAYS = 62                                                                           # M:r21a_window_62_days
INPUT = {'S11': 'C6', 'S12': 'C7'}                                                         # M:r21b_heat_C6_dial_2h_C7
NAME = 'S07'                                                                               # M:r21b_their_S07_rows


class RecordChanged(BT.ChecksumError):
    """a built day's file whose sha16 differs from its parts manifest: the run stops, nothing is written (rule 21b, rule 16)"""


def l0b_root(inputs=None):
    r = (inputs or {}).get('l0b') or os.environ.get('VOLAT_L0B')
    if r:
        return r
    for c in ('${DATA_DRIVE}/volat_l0b', os.path.expanduser('~/mnt/WDBLACK/volat_l0b')):
        if os.path.isdir(c):
            return c
    return os.path.expanduser('~/mnt/WDBLACK/volat_l0b')


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def window(D):
    """the days read: D-62 to D-1 (D itself and every day before D-62 are not read)"""
    return [shift(D, -j) for j in range(WINDOW_DAYS, 0, -1)]                              # M:r21a_days_before_D


def read_day(root, day, P):
    """([(as_of, value or None, known_at)] of producer P's S07 rows on a built day, or None when the day is not built), manifest line"""
    f = os.path.join(root, day, P + '.tsv.gz'); m = os.path.join(root, day, 'parts', P + '.manifest.tsv')
    if not (os.path.isfile(f) and os.path.isfile(m)):
        return None, 'RECORD %s %s not built' % (day, P)                                  # M:r21b_built_file_and_manifest
    want = [r for r in csv.DictReader(open(m), delimiter='\t')][-1]['file_sha16']
    b = open(f, 'rb').read(); got = hashlib.sha256(b).hexdigest()[:16]
    if got != want:
        raise RecordChanged('%s: sha16 %s, its manifest says %s' % (f, got, want))       # M:r21b_changed_file_stops
    rows = []
    for line in gzip.decompress(b).decode('utf-8').split('\n'):
        x = line.split('\t')
        if len(x) < 8 or x[0] != NAME or x[1] != 'MARKET':
            continue
        rows.append((int(x[2]), x[3] if x[3] != '' else None, int(x[4]) if x[4] != '' else None))
    return rows, 'RECORD %s %s %s %s' % (day, P, os.path.basename(f), got)


def rank_k(n):
    return -(-n // 10)                                                                     # M:r21e_k_ceil_n_over_10


def counted(rows):
    """the values of a day's rows that are not empty, with their known_at: an empty row is left out, a 0 counts"""
    return [(Fraction(v), ka) for _, v, ka in rows if v is not None]                      # M:r21d_empty_left_out


def known(kas):
    return max(kas)                                                                        # M:r21f_known_at_latest


def interp(xs):
    """the linear interpolation at 0.9 of the ascending values xs, exact"""
    p = Fraction(9, 10) * (len(xs) - 1); i = p.numerator // p.denominator                  # M:r21g_position_0_9
    return xs[i] if i >= len(xs) - 1 else xs[i] + (p - i) * (xs[i + 1] - xs[i])


def show(q):
    return C4.r6q(q.numerator, q.denominator)                                              # M:r21e_six_decimals_no_trailing_zero


def floors(D, root):
    """S09 to S12 of D, the same at every minute end and moment of D: ({name: (value or None, known_at or None, reason)}, lines)"""
    res = {'S09': (POS_TOP, None, None), 'S10': (POS_BOTTOM, None, None)}                   # M:r19_r20_ruled_every_minute_end
    lines = []
    for sid in ('S11', 'S12'):
        P = INPUT[sid]; vals, built = [], 0
        for day in window(D):
            rows, line = read_day(root, day, P); lines.append(line)
            if rows is not None:
                built += 1; vals += counted(rows)
        lines.append('RECORD_DAYS %s %s %d of %d' % (sid, P, built, WINDOW_DAYS))
        if built < WINDOW_DAYS:
            res[sid] = res[sid + '.interp_off'] = (None, None, 'NO_HISTORY')               # M:r21c_no_history
        elif not vals:
            res[sid] = res[sid + '.interp_off'] = (None, None, 'NO_VALUES')                # M:r21d_no_values
        else:
            xs = sorted(v for v, _ in vals); ka = known([k for _, k in vals])
            res[sid] = (show(xs[len(xs) - rank_k(len(xs))]), ka, None)                      # M:r21e_kth_highest
            res[sid + '.interp_off'] = (show(interp(xs)), ka, None)                         # M:r21g_interp_beside
    return res, lines


def rows_at(res, P):
    """the rows of S09 to S12 at P: known_at P for a ruled floor and an empty value; not stale; no flag"""
    return {n: ('MARKET', P, v, P if ka is None else ka, False, rs, '') for n, (v, ka, rs) in res.items()}   # M:r21f_r21h_rows


def day(D, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    v2in = inputs if inputs is not None and 'C7' in inputs else None
    out, man = V2.day(D, store, packs, packs_new, forensics, workers, expected, v2in)
    res, lines = floors(D, l0b_root(inputs))
    per = [rows_at(res, BT.d0_us(D) + MIN * k) for k in range(1440)]                      # M:r21h_one_floor_a_day
    for n in res:
        out[n] = [r[n] for r in per]
    return out, man + ''.join(l + '\n' for l in lines)


def at(e_us, coin=None, store=None, packs=None, packs_new=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """the read at the moment e: ({name: row}, manifest text); S09 to S12 of the last full minute"""
    v2in = inputs if inputs is not None and 'C7at' in inputs else None
    out, man = V2.at(e_us, coin, store, packs, packs_new, forensics, workers, expected, v2in)
    m_r = out['S07'][1]                                                                    # M:r21h_last_full_minute
    D = datetime.datetime.fromtimestamp(m_r // US, datetime.timezone.utc).strftime('%Y%m%d')
    res, lines = floors(D, l0b_root(inputs))
    out.update(rows_at(res, m_r))
    return out, man + ''.join(l + '\n' for l in lines)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_C6_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
