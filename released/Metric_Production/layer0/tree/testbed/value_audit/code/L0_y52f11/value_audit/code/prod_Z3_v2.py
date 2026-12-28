#!/usr/bin/env python3
"""prod_Z3_v2.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_Z3_v1.py 4e40ca9e6082c17b) with ONLY its
producer import through the one loader (code/edition_loader_v1.py: the newest row of registers/PRODUCER_EDITIONS.tsv, sha16 checked; FOR ARC
20:08:44Z (2) and (3), FOR ARC 21:01:05Z): E1 is the edition in force, never prod_E1_v1 by name (registers/EDITION_IMPORTS_AUDIT_V1.tsv
7e465c01420c04a8, Z3 rows); the roster of the week is the one E1 in force reads (E1 edition 2 reads it through edition 1, V1.roster). Every
rule, value, setting and name unchanged. EDITION 1 FOLLOWS.
prod_Z3_v1.py (the JUDGE lane, T agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Z3 funding_clock, written from its
card registers/CARD_Z3_V1.md (11 rules) and its settings registers/SETTINGS_Z3_V1.tsv (2 settings), nothing else: the minutes from a
minute end m to the coin's next Binance settle, its funding_timestamp in force (S01, L.min_to_settle_8h; a 4 h coin by its own settle,
the 8 h clock of 00:00, 08:00 and 16:00 UTC beside, switched off), and to Hyperliquid's next hourly settle, the first whole UTC hour at or
after m (S02, L.min_to_settle_1h, one value for the market). BUILT ON E1 (S03, the funding_timestamp in force at each minute end:
prod_E1_v1.day() rows of D; at a fire prod_E1_v1.at()), passed as e1= or computed, and the clock; stamps through prod_stamper_v2.py. No
clock of the machine, no randomness, no file written: the same inputs give the same rows.
  day(D)            every setting at each of the 1,440 minute ends of D, per coin (S01, with S01.clock_8h_off beside) and for the
                    market (S02)
  at(e_us, coin)    every setting at the last full minute end at or before e, with the value at e beside (.fire_second_off), for the
                    coin named and the market (rule 8)
Both return ({name: [row]} or {name: row}, the source manifest text); a row is (coin or MARKET, as_of_us, value or None, known_at_us,
stale, empty_reason, flags); a value is minutes, a Decimal rounded once, half away from zero, to 4 decimals. Every rule is one line
marked '# M:r<n>_<name>'. day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, e1=None): e1 is E1's
day() output (rows, manifest) for D; at(..., e1=None): E1's at(e_us, coin) output.
  python3 -c "import prod_Z3_v1 as Z; out, man = Z.day('20260917', workers=4); print(sum(len(v) for v in out.values()))"   (from code/)"""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
E1P = EL.load('E1')                                                                       # edition 2: E1 through the loader
import prod_stamper_v2 as ST
RB = E1P.RB
US, MIN = RB.US, RB.MIN; HOUR = 60 * MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_Z3_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
CLOCK8 = 8 * HOUR                                                                         # M:r4_the_8h_clock_00_08_16
HL_STEP = HOUR                                                                            # M:r5_hyperliquid_every_whole_hour
PRODUCER = list(dict.fromkeys([os.path.abspath(__file__), SETTINGS, os.path.abspath(ST.__file__)] + list(E1P.PRODUCER)))
CHECKSUM = tuple(E1P.CHECKSUM)
ROSTER = E1P.roster if hasattr(E1P, 'roster') else E1P.V1.roster                          # edition 2: the roster E1 in force reads


def day_of_us(t):
    return datetime.datetime.fromtimestamp(t // US, datetime.timezone.utc).strftime('%Y%m%d')


def minutes(later, now):
    """(later - now) in minutes, exact, rounded once, half away from zero, to 4 decimals"""
    q = Fraction(later - now, MIN)                                                        # M:r2_minutes_exact
    k = int(abs(q) * 10 ** 4 + Fraction(1, 2))                                            # M:r2_round_once_half_away_4dp
    return Decimal(k if q >= 0 else -k).scaleb(-4)


def next_on(t, step):
    """the first multiple of step, counted from 00:00 UTC, at or after t (0 minutes on a settle)"""
    return -((-t) // step) * step                                                         # M:r4_r5_first_settle_at_or_after


def s01_row(coin, P, r03):
    """rules 1 to 3, 6 and 7: S01 at P from E1's S03 row at P"""
    if r03[2] is None:
        return (coin, P, None, P, bool(r03[4]), r03[5], '')                              # M:r1_E1_empty_its_reason_and_stale M:r7_empty_no_flag
    return (coin, P, minutes(int(r03[2]), P), r03[3], False, None, r03[6] or '')          # M:r2_r3_T_less_m_below_0_as_it_is M:r6_known_at_E1 M:r7_flags_E1


def clock_row(who, P, step):
    return (who, P, minutes(next_on(P, step), P), P, False, None, '')                     # M:r6_clock_known_at_m


def no_roster(who, P):
    return (who, P, None, P, False, 'NO_ROSTER', '')                                      # M:r9_no_roster


def day(D, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, e1=None):
    """every setting at the 1,440 minute ends of D: ({name: [row]}, manifest text)"""
    d0 = RB.d0_us(D); points = [d0 + k * MIN for k in range(1440)]
    ro = ROSTER(D, forensics); out = {}                                               # M:r9_roster_of_the_week
    if ro is None:
        out['S02'] = [no_roster('MARKET', P) for P in points]
        return out, ''
    if e1 is None:
        e1 = E1P.day(D, store=store, hl_store=hl_store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r11_built_on_E1 M:r10_changed_file_stops
    o1, man = e1; s03 = {}
    for r in o1.get('S03', []):
        s03.setdefault(r[0], {})[r[1]] = r                                                # M:r1_E1_S03
    for c, sym in ro[2]:
        rows = s03.get(c, {})
        for P in points:
            if P not in rows:
                raise RuntimeError('E1 gives no S03 row of %s at %d' % (c, P))
            out.setdefault('S01', []).append(s01_row(c, P, rows[P]))
            out.setdefault('S01.clock_8h_off', []).append(clock_row(c, P, CLOCK8))       # M:r4_clock_8h_beside
    out['S02'] = [clock_row('MARKET', P, HL_STEP) for P in points]                       # M:r5_S02_hourly_clock
    return out, man


def at(e_us, coin=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, e1=None):
    """every setting at the last full minute end at or before e, with the value at e beside: ({name: row}, manifest text)"""
    D = day_of_us(e_us); d0 = RB.d0_us(D); m_r = e_us - (e_us - d0) % MIN                 # M:r8_last_full_minute_end
    ro = ROSTER(D, forensics)
    if ro is None:
        return {'S01': no_roster(coin, m_r), 'S01.fire_second_off': no_roster(coin, e_us), 'S01.clock_8h_off': no_roster(coin, m_r),
                'S02': no_roster('MARKET', m_r), 'S02.fire_second_off': no_roster('MARKET', e_us)}, ''
    if e1 is None:
        e1 = E1P.at(e_us, coin=coin, store=store, hl_store=hl_store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r11_built_on_E1_at
    g, man = e1; out = {}
    if g.get('S03') is not None:
        out['S01'] = s01_row(coin, m_r, g['S03'])
        out['S01.fire_second_off'] = s01_row(coin, e_us, g['S03.fire_second_off'])      # M:r8_S01_value_at_e_beside
        out['S01.clock_8h_off'] = clock_row(coin, m_r, CLOCK8)
    out['S02'] = clock_row('MARKET', m_r, HL_STEP)
    out['S02.fire_second_off'] = clock_row('MARKET', e_us, HL_STEP)                      # M:r8_S02_value_at_e_beside
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest; max_staleness 61.0 s (S01, Binance), 0.0 s (a clock)"""
    src = [('SOURCE_Z3_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = 0.0 if (name.startswith('S02') or name == 'S01.clock_8h_off') else RB.SILENCE_S
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, ms, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
