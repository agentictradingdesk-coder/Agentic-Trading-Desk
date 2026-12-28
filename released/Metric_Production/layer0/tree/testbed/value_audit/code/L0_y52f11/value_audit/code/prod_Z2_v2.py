#!/usr/bin/env python3
"""prod_Z2_v2.py (edition 2: Z2S for the JUDGE, 5 Oct 2026, board item 1m; edition 1 prod_Z2_v1.py 94384b5ea9c86d93 by the JUDGE lane F, 4 Oct
2026). PAPER F258. EDITION 2 CHANGES ONE LINE, THE STAMP OF S05 (card rule 13, CARD_Z2_V3.md): S05, never empty, has known_at = the moment
its batch s_u became readable (s_u + 900 s; on its V-LAG30 row that row's batch + 1,800 s), as every other value of Z2; edition 1 gave it
the minute end u (the outside check of 20 and 21 Jul, FAULT Z2: 1,344 minute ends a day). No value, flag, stale or empty changes.
STEP 2 (build): THE PRODUCER OF Z2 news_flow, written from its card
registers/CARD_Z2_V3.md (14 rules) and its settings registers/SETTINGS_Z2_V1.tsv (5 settings), nothing else. It reads the GDELT rows of the
pull and its manifest only through prod_reader_news_v1.py (NewsReader().gdelt(day)) and stamps through prod_stamper_v2.py. No clock, no
randomness; the only files written are the reader's own packs (in the packs folder the caller names).
  day(D)                  every setting for the market at the 1,440 minute ends of D (00:00 to 23:59): the batch s_u is the latest 15-minute
                          stamp readable by u (s + 15 min); beside, switched off, V-LAG30 ('<S>.lag30_off': readable from s + 30 min)
  at(e_us, coin, side)    the read at a moment e: every setting at the last full minute end (the stamps become readable at whole minutes, so
                          the fire second reads the same batch: no fire-second variant, card rule 12), V-LAG30 beside; coin and side unused
Both return ({name: [row]} or {name: row}, the source manifest). A row is (MARKET, as_of_us, value or None, known_at_us, stale,
empty_reason, flags): a value is an int (S01, S02), a Decimal (S03 to 6 places, S04 to 4) or a word (S05). stamp_rows() gives the 8 stamps.
Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number).
  python3 -c "import prod_Z2_v2 as Z; out, man = Z.day('20260819'); print(sum(len(v) for v in out.values()))"   (from code/)"""
import csv, hashlib, os, sys
from decimal import Decimal, ROUND_HALF_UP, localcontext
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_news_v1 as RD
import prod_stamper_v2 as ST
US = RD.US; MIN = 60 * US; DAYUS = 86400 * US
STAMP = RD.STAMP_S * US                                                                    # M:r2_stamps_of_15_minutes
LAG = {'value': 15 * MIN, 'lag30': 30 * MIN}                                               # M:r3_readable_s_plus_15 M:r3_v_lag30
BASE_N = 96                                                                                # M:r7_baseline_96_stamps
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_Z2_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), RD.THIS, os.path.abspath(ST.__file__), SETTINGS]
P6, P4 = Decimal('0.000001'), Decimal('0.0001')


def shift(D, k):
    import datetime
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


class Stamps:
    """the stamps of D-2, D-1 and D read once through the reader: known (rule 2), count, crypto rows, tones (rule 1, 5, 6), flags (rule 11)"""

    def __init__(self, rd, D):
        self.st, self.files = {}, set()
        for k in (-2, -1, 0):
            d = shift(D, k); pk = rd.gdelt(d)                                               # M:r14_checksum_stops_the_run
            if not pk['meta']['has']:
                continue                                                                    # M:r9_no_day_file
            self.files.add(RD.d0_us(d) // DAYUS)
            crypto = rd.has_theme(d, 'ECON_BITCOIN')                                        # M:r5_theme_econ_bitcoin
            t, bad, dup, tone = pk['t'], pk['bad'], pk['dup'], pk['tone_txt']
            for j in range(len(pk['s_t'])):
                s = int(pk['s_t'][j]); at = np.nonzero(t == s)[0]
                good = [i for i in at if not bad[i] and not dup[i]]                         # M:r1_not_bad_repeat_once
                fl = (['BAD_INPUT'] if any(bad[i] for i in at) else []) + (['DUPLICATE_ROW'] if any(dup[i] and not bad[i] for i in at) else [])   # M:r11_flags_of_the_stamp
                self.st[s] = dict(known=int(pk['s_status'][j]) == 0, n=len(good),          # M:r2_known_when_ok
                                  crypto=int(sum(1 for i in good if crypto[i])), tones=[str(tone[i]) for i in good], flags=fl)

    def has(self, s):
        return s // DAYUS in self.files


def z_of(T, su):
    """rule 7 and the order of S04's reasons: (reason, z) of the stamp su against the 96 stamps before it"""
    if not T.has(su):
        return 'NO_FILE', None                                                              # M:r9_no_file_of_s_u
    if not T.st[su]['known']:
        return 'STAMP_MISSING', None                                                        # M:r10_stamp_missing
    base = [su - k * STAMP for k in range(1, BASE_N + 1)]                                   # M:r7_the_96_before_s_u
    if not all(T.has(b) for b in base):
        return 'NO_FILE', None                                                              # M:r9_no_file_of_a_baseline_day
    if not all(T.st[b]['known'] for b in base):
        return 'BASELINE_HOLE', None                                                        # M:r7_baseline_hole
    s1 = sum(T.st[b]['n'] for b in base); s2 = sum(T.st[b]['n'] ** 2 for b in base)
    den = BASE_N * s2 - s1 * s1                                                             # 96^2 x the population variance, exact
    if den == 0:
        return 'FLAT', None                                                                 # M:r7_flat
    with localcontext() as c:
        c.prec = 50
        z = Decimal(BASE_N * T.st[su]['n'] - s1) / Decimal(den).sqrt()                      # M:r7_z_population_deviation
    return None, z.quantize(P4, rounding=ROUND_HALF_UP)                                     # M:r7_four_decimals_half_up


def value(T, s, u, lag):
    """the setting s at the moment u (microseconds) with the readable lag: (value, known_at, stale, empty_reason, flags)"""
    su = (u - lag) // STAMP * STAMP                                                         # M:r4_latest_stamp_readable_by_u
    g = s['given']
    if g == 'burst_status':
        r, z = z_of(T, su)
        return (r or 'OK'), su + lag, False, None, ''                                       # M:r8_ok_or_the_reason_never_empty M:r13_s05_known_at_readable_moment
    if g == 'burst_z':
        r, z = z_of(T, su)
        if r:
            return None, u, r == 'STAMP_MISSING', r, ''                                     # M:r10_stale_only_stamp_missing
        fl = sorted({f for k in range(BASE_N + 1) for f in T.st[su - k * STAMP]['flags']})  # M:r11_s04_flags_of_s_u_and_baseline
        return z, su + lag, False, None, ','.join(fl)
    if not T.has(su):
        return None, u, False, 'NO_FILE', ''                                                # M:r9_no_file_not_stale
    x = T.st[su]
    if not x['known']:
        return None, u, True, 'STAMP_MISSING', ''                                           # M:r10_stamp_missing_stale
    fl = ','.join(sorted(x['flags']))
    if g == 'rows':
        v = x['n']                                                                          # M:r5_s01_count
    elif g == 'crypto_rows':
        v = x['crypto']                                                                     # M:r5_s02_crypto
    elif g == 'tone_mean':
        if not x['tones']:
            return None, u, False, 'NO_ROWS', ''                                            # M:r6_no_rows
        v = (sum(Decimal(t) for t in x['tones']) / len(x['tones'])).quantize(P6, rounding=ROUND_HALF_UP)   # M:r6_mean_tone_6_places_half_up
    else:
        raise ValueError('setting %s: given %s' % (s['setting'], g))
    return v, su + lag, False, None, fl                                                     # M:r13_known_at_readable_moment


def row(as_of, r):
    v, ka, stale, reason, fl = r
    if reason is not None:
        return ('MARKET', as_of, None, as_of, stale, reason, '')                             # M:r11_empty_value_no_flag
    return ('MARKET', as_of, v, ka, False, None, fl)


def reader(forensics, packs, expected):
    return RD.NewsReader(for_root=forensics, packs=packs, expected=expected)                # M:r14_expected_sha16


def manifest(rd):
    return ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in sorted(rd.sources.items()))


def day(D, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """every setting at the 1,440 minute ends of D, V-LAG30 beside: ({name: [row]}, manifest)"""
    rd = reader(forensics, packs, expected); T = Stamps(rd, D); d0 = RD.d0_us(D); out = {}
    points = [d0 + k * MIN for k in range(1440)]                                            # M:c_day_1440_minute_ends
    for s in SET:
        sid = s['setting']
        out[sid] = [row(P, value(T, s, P, LAG['value'])) for P in points]
        out[sid + '.lag30_off'] = [row(P, value(T, s, P, LAG['lag30'])) for P in points]    # M:r3_v_lag30_beside
    return out, manifest(rd)


def at(e_us, coin=None, side=None, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """the read at the moment e: every setting at the last full minute end, V-LAG30 beside: ({name: row}, manifest)"""
    import datetime
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    rd = reader(forensics, packs, expected); T = Stamps(rd, D); mr = e_us - e_us % MIN; out = {}   # M:r12_last_full_minute_end
    for s in SET:
        sid = s['setting']
        out[sid] = row(mr, value(T, s, mr, LAG['value']))
        out[sid + '.lag30_off'] = row(mr, value(T, s, mr, LAG['lag30']))
    return out, manifest(rd)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest by name and sha16; max_staleness 900 s (one batch)"""
    src = [('SOURCE_Z2_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, 900, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
