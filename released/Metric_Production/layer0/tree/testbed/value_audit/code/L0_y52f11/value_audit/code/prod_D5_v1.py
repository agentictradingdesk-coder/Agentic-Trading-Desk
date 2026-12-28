#!/usr/bin/env python3
"""prod_D5_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D5 liquidity_latch, written from its
card registers/CARD_D5_V1.md (13 rules) and its settings registers/SETTINGS_D5_V1.tsv (1 setting), nothing else: the market's liquidity
latch, set when D2's spread_z (S05) or D3's depth_thin_z (S17) is 3 or more, released when both have stayed under 1 for 30 min, stepped
through the minute ends from 00:00 of D-1 to e; beside, switched off, the same latch on their quotes-beside rows ('S01.quotes_off'). It
reads no stream: it takes D2's and D3's rows as arguments (the JUDGE's ruling), or calls prod_D2_v1 and prod_D3_v2 for them, and stamps
through prod_stamper_v2.py. No clock, no randomness, no file written: the same inputs give the same rows.
  day(D, inputs=None)      S01 and S01.quotes_off at the 1,440 minute ends of D; inputs = {'S05': rows, 'S17': rows, 'S05.quotes_off':
                           rows, 'S17.quotes_off': rows[, 'manifest': text]}: the rows of every minute end of D-1 and D
  at(e_us, inputs=None)    the read at e: those rows up to e, and the rows at e when e is not a minute end
Both return ({name: [row]} or {name: row}, the source manifest); a row is ('MARKET', as_of_us, 1, 0 or None, known_at_us, stale,
empty_reason, ''), an input row the same with its value as text. stamp_rows() gives the 8 stamps. Every rule is one line marked
'# M:r<n>_<name>'."""
import csv, datetime, hashlib, os, sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_stamper_v2 as ST
import prod_D2_v1 as A2
import prod_D3_v2 as A3
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_D5_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
SET_AT = Fraction(3)                                                                       # M:r3_set_at_3_or_more
CALM_UNDER = Fraction(1)                                                                   # M:r4_calm_under_1
HOLD = 30 * MIN                                                                            # M:r5_calm_for_30_min
STALE_S = 30                                                                               # M:r10_max_staleness_30s
NAMES = {'': ('S05', 'S17'), '.quotes_off': ('S05.quotes_off', 'S17.quotes_off')}          # M:r11_quotes_beside
PRODUCER = list(dict.fromkeys([os.path.abspath(__file__)] + A2.PRODUCER + A3.PRODUCER + [SETTINGS]))       # D5, D2, D3, their readers and stamper


def d0_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def prev(D):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(days=1)).strftime('%Y%m%d')


def step(state, u, a, b):
    """one step of the latch at u (rules 3 to 9): state = [set, start of the calm run or None, latest known_at]; a, b the rows of S05 and
    S17 at u -> (value, known_at, stale, empty_reason)"""
    x = None if a[2] is None else Fraction(a[2]); y = None if b[2] is None else Fraction(b[2])
    for r, v in ((a, x), (b, y)):
        if v is not None and (state[2] is None or r[3] > state[2]):
            state[2] = r[3]                                                                # M:r8_known_at_latest_value_read
    calm = x is not None and y is not None and x < CALM_UNDER and y < CALM_UNDER          # M:r4_calm_both_values_under_1
    state[1] = (u if state[1] is None else state[1]) if calm else None                    # M:r6_a_mid_value_or_empty_breaks_the_calm
    if state[0] and calm and u - state[1] >= HOLD:
        state[0] = False                                                                   # M:r5_release_after_30_min_calm
    if not state[0] and ((x is not None and x >= SET_AT) or (y is not None and y >= SET_AT)):
        state[0] = True                                                                    # M:r3_set_by_either_input
    if state[0]:
        return 1, state[2], False, None                                                    # M:r7_one_when_set
    if x is not None and y is not None:
        return 0, state[2], False, None                                                    # M:r7_zero_when_released_and_both_read
    r = a if x is None else b                                                              # M:r7_reason_of_s05_first
    return None, u, r[4], r[5]                                                             # M:r9_stale_of_the_reason_row M:r8_known_at_e_when_empty


def run(rows, steps):
    """rules 2 to 11 over the steps in time order: {suffix: {u: (value, known_at, stale, empty_reason)}}"""
    out = {}
    for suf, (n5, n17) in NAMES.items():
        a = {r[1]: r for r in rows[n5]}; b = {r[1]: r for r in rows[n17]}
        st = [False, None, None]                                                           # M:r2_released_before_the_first_step
        out[suf] = {u: step(st, u, a[u], b[u]) for u in steps}
    return out


def fetch(D, e_us, store, packs, forensics, workers, expected):
    """rule 1: the rows of S05 and S17 and their quotes beside at the minute ends of D-1 and D from D2 and D3, and at e for a fire"""
    kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
    rows = {n: [] for ns in NAMES.values() for n in ns}; man = []
    for A, ns in ((A2, ('S05', 'S05.quotes_off')), (A3, ('S17', 'S17.quotes_off'))):
        for d in (prev(D), D):
            out, m = A.day(d, **kw); man.append(m)                                         # M:r1_inputs_from_d2_and_d3_days
            for n in ns:
                rows[n] += out[n]
        if e_us is not None and e_us % MIN:
            out, m = A.at(e_us, **kw); man.append(m)                                       # M:r1_inputs_at_a_fire
            for n in ns:
                rows[n].append(out[n])
    return rows, ''.join(sorted(set(l for m in man for l in m.splitlines(True))))


def day(D, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """S01 and S01.quotes_off at the 1,440 minute ends of D (rule 12): ({name: [row]}, manifest text)"""
    rows, man = fetch(D, None, store, packs, forensics, workers, expected) if inputs is None else (inputs, inputs.get('manifest', ''))
    d0 = d0_us(D); res = run(rows, [d0 - DAY + k * MIN for k in range(2880)])            # M:r2_steps_from_00_00_of_d_minus_1
    return {'S01' + suf: [('MARKET', u) + res[suf][u] + ('',) for u in range(d0, d0 + DAY, MIN)] for suf in NAMES}, man


def at(e_us, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at e (rule 12: every setting reads at e): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d'); d0 = d0_us(D)
    rows, man = fetch(D, e_us, store, packs, forensics, workers, expected) if inputs is None else (inputs, inputs.get('manifest', ''))
    steps = [u for u in range(d0 - DAY, d0 + DAY, MIN) if u <= e_us] + ([e_us] if e_us % MIN else [])   # M:r2_steps_to_e_then_e
    res = run(rows, steps)
    return {'S01' + suf: ('MARKET', e_us) + res[suf][e_us] + ('',) for suf in NAMES}, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_D5_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
