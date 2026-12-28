#!/usr/bin/env python3
"""prod_Y2_v5.py (HCK2 for the JUDGE, 6 Oct 2026; PAPER F258). EDITION 5, IMPORT ONLY (FOR HCK2 22:22:56Z; FOR ALL 21:41:50Z) =
prod_Y2_v4.py (c48d1f17b07c31ed) line for line with ONE change: Y1 is the edition in force, loaded through code/edition_loader_v1.py
(EL.load('Y1'): the newest row of registers/PRODUCER_EDITIONS.tsv, its sha16 checked; tonight prod_Y1_v4.py), never prod_Y1_v4.py by
name; the producer stamp names that file (EL.path('Y1')). Every rule, setting and value of edition 4 unchanged. Edition 4's docstring
follows.

prod_Y2_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y2_v3.py (3f2f155427b901c0) on THE FIRE ID FORM, from
registers/CARD_Y2_V7.md rule 17: every row of day() carries fid=<fid> in its flags (the who less E:), an empty row too; on prod_Y1_v4.py
(CARD_Y1_V7) when inputs is None; no value changes. Edition 3's docstring follows.
prod_Y2_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y2_v2.py (938ccdd985ae62cc) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 rows 1, 26 to 34), from
registers/CARD_Y2_V5.md and SETTINGS_Y2_V2.tsv (15 settings), on prod_Y1_v3 (CARD_Y1_V5): S10 is ff_done_stopped15_share and S11 to S15 are new,
all over the done book (rule 13: today's earlier fades whose Y1 S05 counts at tf), reading Y1 S25 to S28 (rules 14 to 16); the four other
numbers of edition 2's S10 dropped. The day() and history() words now read the engine's E rows (edition 2's said replayed, R rows: words only).
Edition 2's docstring follows.
prod_Y2_v2.py (the JUDGE lane FL, 5 Oct 2026). EDITION 2 = prod_Y2_v1.py on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC): the fires are the engine's CUSUM EXHAUSTION triggers, Y1 edition 3's E:<fid> rows (prod_Y1_v2); the replay is never read; Y1's positions beside ('<S>.positions_off') are never read by Y2; from registers/CARD_Y2_V3.md. Edition 1 follows.
prod_Y2_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y2 track_record, written from its card
registers/CARD_Y2_V2.md (12 rules) and its settings registers/SETTINGS_Y2_V1.tsv (10 settings), nothing else. Built on Y1 fire_outcome:
it reads only Y1's day rows (prod_Y1_v1.day), handed in as inputs={'Y1': {day: rows}} for D-1 and D (the day builder computes Y1 once a day
and hands its rows on); it calls Y1 itself only when inputs is None. No clock, no randomness, no file written.
  day(D, inputs=None)              every setting at every replayed EXHAUSTION trigger of D (Y1's R rows of D), keyed R:<fid> as Y1, as_of tf
  at(e_us, coin, inputs=None)      every setting for the coin at the moment e (today = the UTC day of e)
A row is (who, as_of_us, value or None, known_at_us, stale, empty_reason, flags): known_at = the latest Y1 as_of of the fades counted (each at
or before tf), else tf. A share, a mean or days: rounded once to 4 decimals, half up, by integer arithmetic. stamp_rows() gives the 8 stamps.
Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_stamper_v2 as ST
import edition_loader_v1 as EL
US = 1_000_000; DAYUS = 86400 * US
ASOF_S = {'S01': 1800, 'S04': 14400, 'S05': 14400}                                           # Y1 rule 18: t0 + the horizon
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_Y2_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), EL.path('Y1'), os.path.abspath(ST.__file__), SETTINGS]


def q(num, den):
    """num / den rounded once to 4 places, half up (a tie away from 0), by integer arithmetic (den > 0)"""
    n, r = divmod(abs(num) * 10 ** 4, den)
    return Decimal((-1 if num < 0 else 1) * (n + (1 if 2 * r >= den else 0))).scaleb(-4)


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def history(Y, D):
    """rules 1 and 2: the fades of Y1's E rows of D-1 and D: [dict(who, coin, t, S01, S04, S05, S25 to S28, asof)], the fires of D, a day missing"""
    days = (shift(D, -1), D); H, fires = [], []
    for d in days:
        if d not in Y:
            continue
        out = Y[d]; ix = {k: {r[0]: r for r in out[k]} for k in ('S01', 'S04', 'S05', 'S25', 'S26', 'S27', 'S28')}
        for r in out['S15']:
            if not r[0].startswith('E:'):
                continue                                                                       # M:r1_engine_exhaustion_triggers_only
            f = dict(who=r[0], coin=r[0][2:].split('_')[0], t=int(r[1]), asof={})              # M:r1_tf_is_y1_s15_as_of
            for k in ('S01', 'S04', 'S05', 'S25', 'S26', 'S27', 'S28'):
                x = ix[k][r[0]]; f[k] = x[2]; f['asof'][k] = int(x[1])
            H.append(f)
            if d == D:
                fires.append(f)
    return H, fires, any(d not in Y for d in days)                                             # M:r10_a_day_not_handed_in


def value(s, tf, coin, H, missing):
    """(value, known_at, reason) of the setting s at tf (microseconds) for the coin"""
    g, y1 = s['given'], s['y1']
    if missing:
        return None, tf, 'NO_INPUT'                                                            # M:r10_no_input
    early = [f for f in H if f['t'] < tf]                                                      # M:r2_earlier_strictly_before_tf
    if s['population'] == 'today':
        pop = [f for f in early if f['t'] // DAYUS == tf // DAYUS]                             # M:r3_today_every_coin
    else:
        pop = [f for f in early if f['coin'] == coin]                                          # M:r6_the_fire_coin
    if g == 'days_since':
        if not pop:
            return None, tf, 'NO_HISTORY'
        t = max(f['t'] for f in pop)
        return q(tf - t, DAYUS), t, None                                                       # M:r8_days_since_the_latest
    if g == 'no_path':
        fs = [f for f in pop if f['t'] + 240 * 60 * US <= tf and f['S05'] is None]             # M:r5_closed_with_no_value
        return len(fs), max([f['asof']['S05'] for f in fs], default=tf), None
    fs = [f for f in pop if f[y1] is not None and f['asof'][y1] <= tf]                         # M:r2_a_value_known_by_tf
    if s['book'] == 'done':
        fs = [f for f in fs if f['S05'] is not None and f['asof']['S05'] <= tf]                 # M:r13_the_done_book_y1_s05_known_by_tf
    ka = max([f['asof'][y1] for f in fs], default=tf)
    if g == 'count':
        return len(fs), ka, None                                                               # M:r3_r4_r6_count
    if g == 'share':
        return (q(sum(int(f[y1]) for f in fs), len(fs)), ka, None) if fs else (None, tf, 'NO_HISTORY')   # M:r3_share_in_profit
    if g == 'mean':
        if not fs:
            return None, tf, 'NO_HISTORY'
        return q(sum(int(Decimal(str(f[y1])).scaleb(4)) for f in fs), len(fs) * 10 ** 4), ka, None   # M:r4_mean_peak
    if g in ('sum', 'mean_neg'):
        if not fs:
            return None, tf, 'NO_HISTORY'                                                      # M:r15_open5_a_an_empty_book_is_no_sum
        tot = sum(int(Decimal(str(f[y1])).scaleb(4)) for f in fs)
        return (q(tot, 10 ** 4) if g == 'sum' else q(-tot, len(fs) * 10 ** 4)), ka, None       # M:r15_the_sum_exact_the_mean_of_minus_s25
    if g == 'share_last':
        n = int(s['lookback']); fs = sorted(fs, key=lambda f: f['t'])[-n:]                    # M:r7_the_n_latest_by_t
        if len(fs) < n:
            return None, tf, 'SHORT_HISTORY'                                                   # M:r7_short_history
        return q(sum(int(f[y1]) for f in fs), n), max(f['asof'][y1] for f in fs), None
    raise ValueError('setting %s: given %s' % (s['setting'], g))


def row(who, tf, r):
    v, ka, reason = r
    if reason is not None:
        return (who, tf, None, tf, False, reason, '')                                          # M:r11_empty_known_at_tf
    return (who, tf, v, ka, False, None, '')                                                   # M:r11_as_of_tf_never_stale


def idrow(r):
    """rule 17, THE FIRE ID FORM: fid=<fid> (the who less E:) in the flags, joined by a comma, sorted; an empty row too"""
    w = 'fid=' + str(r[0])[2:]                                                                 # M:r17_fid_of_the_fire
    fl = sorted(set([x for x in (r[6] or '').split(',') if x] + [w]))                          # M:r17_comma_joined_sorted_empty_too
    return tuple(r[:6]) + (','.join(fl),)


def inputs_of(D, inputs, kw):
    if inputs is not None:
        return inputs.get('Y1', {})
    Y1 = EL.load('Y1')                                                                     # the in-force edition of Y1
    return {d: Y1.day(d, **kw)[0] for d in (shift(D, -1), D)}                                  # M:c_calls_y1_only_without_inputs


def day(D, forensics=PT.FOR, store=PT.STORE, packs=None, expected=None, workers=1, inputs=None):
    """every setting at every engine CUSUM EXHAUSTION trigger of D (Y1's E rows): ({name: [row]}, manifest)"""
    Y = inputs_of(D, inputs, dict(forensics=forensics, store=store, packs=packs, expected=expected))
    H, fires, missing = history(Y, D); out = {s['setting']: [] for s in SET}
    for f in fires:
        for s in SET:
            out[s['setting']].append(idrow(row(f['who'], f['t'], value(s, f['t'], f['coin'], H, missing))))   # M:c_day_one_row_per_fire_r17_fid
    return out, manifest(Y)


def at(e_us, coin, side=None, forensics=PT.FOR, store=PT.STORE, packs=None, expected=None, workers=1, inputs=None):
    """every setting for the coin at the moment e (rule 12): ({name: row}, manifest)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    Y = inputs_of(D, inputs, dict(forensics=forensics, store=store, packs=packs, expected=expected))
    H, fires, missing = history(Y, D)
    return {s['setting']: row(coin, e_us, value(s, e_us, coin, H, missing)) for s in SET}, manifest(Y)   # M:r12_at_a_moment


def manifest(Y):
    """Y1's days by their rows' sha16 (the source of Y2)"""
    return ''.join('Y1_%s@%s\n' % (d, hashlib.sha256(repr(sorted(Y[d].items())).encode()).hexdigest()[:16]) for d in sorted(Y))


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = Y1's days by sha16; age_at_entry 0 (a reading at the fire)"""
    src = [('SOURCE_Y2v4_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, P if entry_us is None else entry_us, None, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
