#!/usr/bin/env python3
"""prod_HEALTH_v9.py (the JUDGE, 8 Oct 2026). PAPER F258.
EDITION 9 = edition 8 (prod_HEALTH_v8.py 38facfaa862d88a3, never installed) with TWO rules, rule 10c with a slack: a setting reads STALE
only when its stale_or_empty is above its level by more than SLACK = 15 minute ends (a quarter hour, about 1 percent of the day), for the
coin's own level beside (rule 21) the same; and rule 11b, the warning: a state OK or STALE whose stale_or_empty is above the level carries
the flag MISSING_<n>:<who> (n = its stale_or_empty, the minute ends without a fresh value); rules 10a, 10b and 10e are unchanged. Why: the 25-level book of 19 Aug paused 19 s at 15:28 and on 36
coins at 20:51, so D3 and D4 missed 1 to 3 minute ends against their level 0 and their 26 metrics read STALE on a day fresh 99.8 percent of
the time. Every other rule, value, setting and name unchanged. EDITION 8 FOLLOWS.
prod_HEALTH_v8.py (the JUDGE, 8 Oct 2026). PAPER F258. EDITION 8 = edition 7
(prod_HEALTH_v7.py a86cf42672b69f91) with ONE rule, card rule 5b: a minute end empty with a reason its setting names quiet (the settings
file's new column quiet: the input card's own reasons for nothing happening: no wave running, no taker trade of the side, no liquidation,
no leg, pullback or swing yet, no direction, one price, no trade, no move, no flow) is counted in '.empty.<REASON>' and the longest run as
before, never in '.stale_or_empty', so it never makes the setting STALE; and rule 10a then reads a whole day with no value as STOPPED only
when one of its minute ends is stale or empty with a reason that is not quiet (a day on which nothing happened is not stopped). A quiet
reason must be one of the setting's reasons (rule 17b; else refused). A setting with no quiet reason gives edition 7's rows byte for byte.
The default settings file is registers/SETTINGS_HEALTH_V6.tsv (the quiet column; the levels of the settings with a quiet reason measured
again on the level days by this count). Every other rule, value, setting and name unchanged. EDITION 7 FOLLOWS.
prod_HEALTH_v7.py (ARC for the JUDGE, 7 Oct 2026, DRAFT; FOR JUDGE (AC) 08:3xZ). PAPER F258. EDITION 7 = edition 6 (prod_HEALTH_v6.py
6732dbb58058887d) with ONE rule, card rule 1b: an input row off the minute end is not read. The producers on a finer clock (A1 v3, A2 v5,
B1 v3, C1 v4, C3 v3, C12 v3, D1 v2, D4 v2 on 20 Jul r6: rows every 5 s or 30 s) are read at their minute-end rows only; rule 1 then holds
as before (each minute end exactly its one row, or Refused: an input per fire or per day still stops the run). An input on the minute
clock has no row off the minute end, so its outputs are edition 6's byte for byte. Every other rule, value, setting and name unchanged.
EDITION 6 FOLLOWS.
prod_HEALTH_v6.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 6 = edition 5 (prod_HEALTH_v5.py 38603063fcac86d6) with ONLY its
producer imports through the one loader (code/edition_loader_v1.py: the newest row of registers/PRODUCER_EDITIONS.tsv, sha16 checked; FOR ARC
20:08:44Z (2) and (3), FOR ARC 21:01:05Z; registers/EDITION_IMPORTS_AUDIT_V1.tsv 7e465c01420c04a8, HEALTH rows): A1 (for its reader RD),
LEVELS (the fallback day() when the driver gives no LEVELS, and the two LEVELS files the stamp names) and each input producer (module(P),
for its day() when not given and its PRODUCER files in the stamp) are the editions in force, never prod_A1_v1, prod_LEVELS_v1 or the
settings file's module column by name; the settings file is still checked as before (rule 19, its module column a code file of its
producer), its module no longer loaded. Every rule, value, setting and name unchanged. EDITION 5 FOLLOWS.
prod_HEALTH_v5.py (the JUDGE lane H2, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 5, written from its card
registers/CARD_HEALTH_V5.md. Edition 5 = edition 4 (prod_HEALTH_v4.py, 64725442c204738f, every rule kept) with the JUDGE's fix of 5 Oct 2026
09:22 UTC (board/P0_VERDICTS.tsv: rulings 10 and 14 of OWNER_RULINGS_20261005_RULED_V1.md), read from one more file, the E5 file
(registers/HEALTH_E5_V1.tsv, an argument as the settings file: use(path, e5), e5_file= on day(), at(), stamp_rows(); missing: refused):
  rule 21 (ruling 10): beside, switched off, '<setting>.coin_level_off' = the state with the coin's own level (E5 kind coin_level, the
          coin's own most stale_or_empty on the level days) in place of the level L; where the E5 file holds no level of (setting, who),
          the state itself;
  rule 22 (ruling 14, the dead-stream check, rule 10e): on a whole day, an input producer's stream is dead when every witness market
          pair of it (E5 kind dead_witness, A1.S12 and A1.S13: the market long and short liquidation dollars) that has rows is 0 at
          every value (coverage 1 or more, zero = coverage) and the 14 days of one of them are known with n 1 or more; then every pair
          of every setting of that producer at 0 all day reads STOPPED, flagged DEAD_STREAM:<who> (a dead liquidation stream with live
          trades never reads OK). The order: a, b, e, c, d.
EDITION 4 FOLLOWS. prod_HEALTH_v4.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE HEALTH PRODUCER, EDITION 4, written from its card
registers/CARD_HEALTH_V4.md. Edition 4 = edition 3 (prod_HEALTH_v3.py, 413638ab3d98afa5, every rule kept, the rows it gives unchanged)
with (rule 20) the settings file an ARGUMENT: use(path), or settings_file= on day(), at(), stamp_rows() and producer_files(); None is the
file in use (the last use()), else registers/SETTINGS_HEALTH_V4.tsv, never another file; a missing file, an empty one, or a setting named
twice is refused (SystemExit); nothing is read at import. The checks of rules 17 and 19 run on the file given, at its load (use()), word
for word as edition 3 ran them at import. The producer stamp names the settings file in use.
EDITION 3 FOLLOWS. THE HEALTH PRODUCER, EDITION 3, written from its card
registers/CARD_HEALTH_V3.md and its settings registers/SETTINGS_HEALTH_V3.tsv. Edition 3 = edition 2 (prod_HEALTH_v2.py, fc17c48dcdc13732,
every rule kept) with (rule 19) the input producer's code read from the settings file's module column (the edition each input passed
with; edition 2 always imported prod_<P>_v1) and (rule 1) the refusal of an input whose rows are per fire or per day named: a row off
a minute end, or a minute end without its row, stops the run (Refused). A new input is a settings row and its cases, never new code.
EDITION 2, written from its card
registers/CARD_HEALTH_V2.md (18 rules, 7 ruled choices and edition 2's choice P) and its settings registers/SETTINGS_HEALTH_V2.tsv, nothing
else. Edition 2 = edition 1 (prod_HEALTH_v1.py, every rule kept) with the input producer as a setting, as the shape producers do: each
setting names its input producer (A1, C13, B2, E1), that producer's setting, and that producer's card, whose "Empty reasons" line gives the
reasons counted (rule 3, read here from the card at every load and checked against the settings file, rule 17); the stale minute ends are
the rows the input stamps stale by its own card's stale rule (rule 4); the level L is measured per producer and seen rule (rule 10c).
  day(D, inputs=None)          per setting, per coin of the input's rows (coin scope) or the market: the outputs of the whole day D,
                               one row each, as_of D 23:59
  at(e_us, coin, inputs=None)  the same over the minute ends of the day of e up to the last full minute end at or before e, for the
                               coin named and the market, as_of that minute end
inputs maps each input producer named by the settings asked ('A1', 'C13', 'B2', 'E1') and 'LEVELS' to {D: rows or (rows, manifest)}: a
producer's rows are its day(D)'s ({'S01': [row], ...}), LEVELS's are prod_LEVELS_v1.day(D)'s (HEALTH reads '<setting>.n', '.n_zero',
'.n_empty'). A producer not in inputs: HEALTH calls its prod_<P>_v1.day(D) itself; without 'LEVELS' it calls prod_LEVELS_v1.day(D)
(heavy); 'LEVELS' without D: the 14 days not known. Both calls return ({name: [row]} or {name: row}, the manifest); a row is (coin or
MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags); the names are '<setting>' (the state OK, STALE or STOPPED),
'<setting>.coverage', '.empty.<REASON>' (each reason of the input card), '.stale', '.stale_or_empty', '.zero', '.zero_share',
'.longest_gap', '.last_value' and, beside, switched off, '.never_off'. stamp_rows() gives the 8 stamps. Every rule is one line marked
'# M:r<n>_<name>' (the card's rule numbers). A broken input (a minute end without its row or with two, a reason the input card does not
name) raises Refused: nothing is given. No clock, no randomness, no file written: the same inputs give the same rows."""
import csv, datetime, hashlib, importlib, os, re, sys
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
A = EL.load('A1')                                                                         # edition 6: A1 through the loader
import prod_stamper_v2 as ST
RD = A.RD; US, MIN = RD.US, RD.MIN
DEFAULT = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_HEALTH_V6.tsv'))   # M:r20_default_V6_never_another (edition 8: the quiet column)
SETTINGS = None; SET = []; CARDS = {}; PRODUCERS = []; MODS = {}; QUIET = {}                  # M:r20_nothing_read_at_import (edition 8: QUIET)
E5DEFAULT = os.path.abspath(os.path.join(HERE, '..', 'registers', 'HEALTH_E5_V1.tsv'))      # M:r21_e5_default
E5 = None; COINLV = {}; WITNESS = {}
def levels_code():
    """edition 6: the code and settings files of LEVELS in force (the loader), as edition 5's LEVELS_CODE named LEVELS edition 1's"""
    L = EL.load('LEVELS')
    return [os.path.abspath(L.__file__), os.path.abspath(L.SETTINGS)]
LAST = 1439                                                                                  # M:r1_minute_ends_00_00_to_23_59
STALE_S = 60                                                                                 # M:r13_max_staleness_60s
SLACK = 15                                                                                   # M:r10c_slack_15 (edition 9: a quarter hour beyond the level)
FOURPLACES = Decimal('0.0001')


def card_reasons(path):
    """rule 17: the reasons of the input card's 'Empty reasons' line, in the card's order"""
    got = [l for l in open(path) if re.match(r'^\W*Empty reasons\b', l.strip())]
    if len(got) != 1:
        raise SystemExit('the card %s has %d Empty reasons lines' % (path, len(got)))
    return re.findall(r'\b[A-Z][A-Z_]{3,}\b', got[0].split(':', 1)[1])


import importlib.util


def use(path=None, e5=None):
    """rule 20 (edition 4): the settings file is an argument. None is registers/SETTINGS_HEALTH_V4.tsv, never another file; a missing
    file, an empty one, or a setting named twice is refused; the checks of rules 17 and 19 run on the file given, here, at its load
    (edition 3 ran them at import); returns the absolute path of the file in use"""
    global SETTINGS, SET, CARDS, PRODUCERS, MODS, E5, COINLV, WITNESS
    p = os.path.abspath(path) if path else DEFAULT                                            # M:r20_the_file_named_or_V4
    if not os.path.isfile(p):
        raise SystemExit('HEALTH: the settings file %s is missing: refused' % p)              # M:r20_missing_file_refused
    rows = [r for r in csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t')]
    ids = [r['setting'] for r in rows]
    if not ids or len(ids) != len(set(ids)):
        raise SystemExit('HEALTH: the settings file %s has no setting, or names one twice: refused' % p)   # M:r20_one_row_per_setting
    cards = {}
    for _s in rows:
        _p = os.path.join(PT.VA, _s['card'])                                                    # M:r17_the_input_card
        cards.setdefault(_s['card'], card_reasons(_p))
        if [x for x in _s['reasons'].split(';') if x] != cards[_s['card']]:
            raise SystemExit('SETTINGS %s: reasons %s, the card %s says %s' % (_s['setting'], _s['reasons'], _s['card'], cards[_s['card']]))   # M:r17_reasons_as_the_card
    quiet = {}
    for _s in rows:
        if 'quiet' not in _s or _s['quiet'] is None:
            raise SystemExit('SETTINGS %s: no quiet column (edition 8 reads SETTINGS_HEALTH_V6 or later): refused' % _s['setting'])   # M:r17b_the_quiet_column
        q5 = [x for x in _s['quiet'].split(';') if x and x != '-']
        if [x for x in q5 if x not in cards[_s['card']]]:
            raise SystemExit('SETTINGS %s: quiet %s, not reasons of the card %s: refused' % (_s['setting'], _s['quiet'], _s['card']))   # M:r17b_quiet_reasons_of_the_card
        quiet[_s['setting']] = frozenset(q5)
    mods = {}
    for _s in rows:
        if not re.match(r'^prod_%s_v\d+$' % re.escape(_s['producer']), _s['module']) or importlib.util.find_spec(_s['module']) is None:
            raise SystemExit('SETTINGS %s: module %s is not a code file of %s' % (_s['setting'], _s['module'], _s['producer']))   # M:r19_module_of_its_producer
        if mods.setdefault(_s['producer'], _s['module']) != _s['module']:
            raise SystemExit('SETTINGS %s: module %s, another row of %s says %s' % (_s['setting'], _s['module'], _s['producer'], mods[_s['producer']]))   # M:r19_one_module_per_producer
    q = os.path.abspath(e5) if e5 else E5DEFAULT                                                # M:r21_e5_the_file_named_or_default
    if not os.path.isfile(q):
        raise SystemExit('HEALTH: the E5 file %s is missing: refused' % q)                    # M:r21_e5_missing_refused
    byid = {r['setting']: r for r in rows}; clv = {}; wit = {}
    for r in csv.DictReader((l for l in open(q) if not l.startswith('#')), delimiter='\t'):
        if r['kind'] == 'coin_level':
            if (r['setting'], r['who']) in clv:
                raise SystemExit('HEALTH E5: the coin level of %s %s twice: refused' % (r['setting'], r['who']))
            clv[(r['setting'], r['who'])] = int(r['value'])                                   # M:r21_coin_level_of_the_file
        elif r['kind'] == 'dead_witness':
            s = byid.get(r['setting'])
            if s is None or s['scope'] != 'market' or s['producer'] != r['value'] or r['who'] != 'MARKET':
                raise SystemExit('HEALTH E5: the witness %s is not a market setting of %s in %s: refused' % (r['setting'], r['value'], p))   # M:r22_witness_a_market_setting
            wit.setdefault(r['value'], []).append(s)
        else:
            raise SystemExit('HEALTH E5: the kind %s: refused' % r['kind'])
    SETTINGS, SET, CARDS, PRODUCERS, MODS = p, rows, cards, sorted({s['producer'] for s in rows}), mods   # M:r20_the_file_in_use
    QUIET.clear(); QUIET.update(quiet)                                                          # M:r17b_quiet_in_use
    E5, COINLV, WITNESS = q, clv, wit
    return p


def _need(settings_file, e5_file=None):
    """rule 20: the file a call names (loaded when it is not the file in use); None: the file in use, else the default V4; edition 5:
    the same for the E5 file (rule 21)"""
    if (settings_file is not None and os.path.abspath(settings_file) != SETTINGS) or (e5_file is not None and os.path.abspath(e5_file) != E5):
        use(settings_file if settings_file is not None else SETTINGS, e5_file if e5_file is not None else E5)
    elif SETTINGS is None:
        use(None)
    return SETTINGS


class Refused(Exception):
    """a broken input: the run stops and nothing is given (rules 1, 3, 14)"""


def _split(x):
    return x if isinstance(x, tuple) else (x, '')


def module(P):
    MODS[P]                                                                                  # edition 6: P must be a producer of the settings file (as edition 5)
    return EL.load(P)                                                                        # M:r19_the_edition_it_passed_with (edition 6: the edition in force, through the loader)


def producer_files(P, settings_file=None):
    """the producer stamp of a setting of P: HEALTH, its settings, the input's code and card, LEVELS"""
    _need(settings_file); M = module(P); cards = sorted({os.path.join(PT.VA, s['card']) for s in SET if s['producer'] == P})
    return [os.path.abspath(__file__), SETTINGS, E5] + list(M.PRODUCER) + cards + levels_code()
def lv_index(rows):
    """{(LEVELS name, who): (value, known_at_us)} of the three counts of every setting"""
    out = {}
    if rows is None:
        return out
    for name, rs in rows.items():
        if name.endswith(('.n', '.n_zero', '.n_empty')):
            for r in rs:
                out[(name, r[0])] = (r[2], r[3])
    return out


def fourteen(ix, s, who):
    """card rule 9: (n, n_zero, n_empty, latest known_at) when all three are numbers, else None; and the known_at of the rows read"""
    got = [ix.get((s['levels_input'] + x, who)) for x in ('.n', '.n_zero', '.n_empty')]
    ka = max([g[1] for g in got if g is not None], default=None)
    if any(g is None or g[0] is None for g in got):
        return None, ka                                                                      # M:r9_known_only_when_all_three
    return (got[0][0], got[1][0], got[2][0]), ka


def mostly(lv):
    return lv[0] > lv[1]                                                                     # M:r9_mostly_n_above_n_zero


def share(zero, cov):
    return (Decimal(zero) / Decimal(cov)).quantize(FOURPLACES, rounding=ROUND_HALF_UP)        # M:r6_share_4_places_half_up


def count(rows, d0, m_r, reasons, quiet=frozenset()):
    """card rules 1 to 8 over one coin's (or the market's) rows of one setting, the minute ends d0 .. m_r; edition 8 (rule 5b): an empty
    minute end with a quiet reason of the setting is not counted in stale_or_empty (unless the input stamps it stale)"""
    use = sorted((r for r in rows if d0 <= r[1] <= m_r), key=lambda r: r[1])                 # M:r1_up_to_m_r
    if [r[1] for r in use] != list(range(d0, m_r + 1, MIN)):
        raise Refused('a minute end without its row, or with two, or a row off the minute end (rows per fire or per day): %s' % (use[0][0] if use else '?'))   # M:r1_one_row_per_minute_end
    c = dict(cov=0, emp={R: 0 for R in reasons}, stale=0, soe=0, zero=0, gap=0, last=None, ka=None)
    run = 0
    for who, P, v, ka, st, rs, fl in use:
        if v is None:
            if rs not in c['emp']:
                raise Refused('the reason %s is not in the input card' % rs)                # M:r3_unknown_reason_stops
            c['emp'][rs] += 1                                                                # M:r3_empty_by_reason
            run += 1                                                                         # M:r7_run_from_00_00
            c['gap'] = max(c['gap'], run)                                                    # M:r7_longest_run
        else:
            c['cov'] += 1                                                                    # M:r2_coverage_0_is_a_value
            run = 0
            c['last'] = P                                                                    # M:r8_last_value
            if v == 0:
                c['zero'] += 1                                                               # M:r6_zero
        if st:
            c['stale'] += 1                                                                  # M:r4_stale
        if (v is None and rs not in quiet) or st:
            c['soe'] += 1                                                                    # M:r5_stale_or_empty_once; edition 8: M:r5b_quiet_not_counted
        c['ka'] = ka if c['ka'] is None or ka > c['ka'] else c['ka']
    return c


def state_of(c, lv, level, whole):
    """card rule 10, the first that holds"""
    if whole and c['cov'] == 0 and c['soe'] > 0:
        return 'STOPPED'                                                                     # M:r10a_no_value_all_day; edition 8: M:r10a_not_when_all_quiet
    if whole and c['cov'] >= 1 and c['zero'] == c['cov'] and lv is not None and mostly(lv):
        return 'STOPPED'                                                                     # M:r10b_zero_all_day_mostly_non_zero
    if c['soe'] > level + SLACK:
        return 'STALE'                                                                       # M:r10c_above_the_level; edition 9: M:r10c_slack_15
    return 'OK'                                                                              # M:r10d_ok


def outputs(s, who, rows, d0, m_r, ix, dead=False):
    """every output of setting s for who: {name: row} (rules 1 to 13, 21, 22)"""
    reasons = CARDS[s['card']]                                                                # M:r3_reasons_of_the_input_card
    c = count(rows, d0, m_r, reasons, QUIET.get(s['setting'], frozenset()))                  # edition 8: M:r5b_quiet_of_the_setting
    whole = m_r == d0 + LAST * MIN                                                           # M:r10_whole_day_only_at_23_59
    lv, lka = fourteen(ix, s, who)
    st = state_of(c, lv, int(s['level']), whole)
    zday = whole and dead and c['cov'] >= 1 and c['zero'] == c['cov']                       # M:r22_zero_all_day_of_a_dead_stream
    if zday:
        st = 'STOPPED'                                                                       # M:r22_dead_stream_stopped
    stc = state_of(c, lv, COINLV.get((s['setting'], who), int(s['level'])), whole)           # M:r21_the_coin_own_level
    if zday:
        stc = 'STOPPED'
    flags = ','.join(x for x in ('NO_LEVELS:%s' % who if whole and c['cov'] >= 1 and c['zero'] == c['cov'] and lv is None else '',   # M:r11_no_levels_flag
                                 'DEAD_STREAM:%s' % who if zday else '',                     # M:r22_dead_stream_flag
                                 'MISSING_%d:%s' % (c['soe'], who) if st in ('OK', 'STALE') and c['soe'] > int(s['level']) else '') if x)   # edition 9: M:r11b_missing_warning
    never = 'NEVER' if whole and c['cov'] == 0 and lv is not None and lv[0] + lv[1] == 0 else st   # M:r12_never_beside
    ka = max([x for x in (c['ka'], lka) if x is not None], default=m_r)                     # M:r13_known_at_latest
    assert ka <= m_r
    sid = s['setting']; row = lambda v, why=None, fl='': (who, m_r, v, ka, False, why, fl)  # M:r13_stale_false
    out = {sid: row(st, None, flags), sid + '.coverage': row(c['cov']), sid + '.stale': row(c['stale']), sid + '.stale_or_empty': row(c['soe']),
           sid + '.zero': row(c['zero']), sid + '.longest_gap': row(c['gap']), sid + '.never_off': row(never),
           sid + '.coin_level_off': row(stc)}                                                # M:r21_coin_level_beside_switched_off
    for R in reasons:
        out[sid + '.empty.' + R] = row(c['emp'][R])
    out[sid + '.zero_share'] = row(share(c['zero'], c['cov'])) if c['cov'] else row(None, 'NO_VALUE')   # M:r6_no_value
    out[sid + '.last_value'] = row((c['last'] - d0) // MIN) if c['last'] is not None else row(None, 'NO_VALUE')   # M:r8_no_value
    return out


def _settings(settings):
    return [s for s in SET if settings is None or s['setting'] in settings]


def _manifest(texts):
    lines = sorted({l for t in texts for l in t.splitlines() if l.strip()})
    return ''.join(l + '\n' for l in lines)


def _whos(rows):
    seen = []
    for r in rows:
        if r[0] not in seen:
            seen.append(r[0])
    return seen


def _input(P, D, inputs, kw):
    """the input producer's day rows of D: as the argument, else its own day(D) (which checks every file it reads)"""
    if inputs is not None and P in inputs:
        return _split(inputs[P][D])                                                          # M:r15_input_rows_as_argument
    return module(P).day(D, **kw)                                                            # M:r14_the_input_checks_every_file


def _levels(D, inputs, kw, srows):
    if inputs is not None and 'LEVELS' in inputs:
        if D not in inputs['LEVELS']:
            return None, ''                                                                  # M:r15_levels_absent_not_known
        return _split(inputs['LEVELS'][D])
    L = EL.load('LEVELS')                                                                    # edition 6: LEVELS through the loader
    return L.day(D, settings=sorted({s['levels_input'] for s in srows} | {w['levels_input'] for P in WITNESS for w in WITNESS[P]}), **kw)   # M:r22_witness_14_days_read


def _dead(P, rowsP, d0, m_r, ix):
    """rule 22 (ruling 14, rule 10e): P's stream is dead on a whole day when every witness market pair of P (the E5 file) with rows is 0
    at every value (coverage 1 or more, zero = coverage) and the 14 days of one of them are known with n 1 or more"""
    if m_r != d0 + LAST * MIN or not WITNESS.get(P):
        return False                                                                         # M:r22_whole_day_only
    zero_all, known_nonzero = [], []
    for w in WITNESS[P]:
        rows = [r for r in rowsP.get(w['input'], []) if r[0] == 'MARKET']
        if not rows:
            continue
        c = count(rows, d0, m_r, CARDS[w['card']], QUIET.get(w['setting'], frozenset()))     # edition 8: M:r5b_quiet_of_the_setting
        zero_all.append(c['cov'] >= 1 and c['zero'] == c['cov'])                              # M:r22_witness_zero_all_day
        lv = fourteen(ix, w, 'MARKET')[0]
        known_nonzero.append(lv is not None and lv[0] >= 1)                                  # M:r22_witness_14_days_had_a_value
    return bool(zero_all) and all(zero_all) and any(known_nonzero)


def _minute_ends(x, d0):
    """edition 7, card rule 1b: the input's rows at the minute ends only (a row off the minute end, on a finer clock, is not read)"""
    rows, man = x
    return {n: [r for r in v if (r[1] - d0) % MIN == 0] for n, v in rows.items()}, man           # M:r1b_minute_ends_only


def _run(D, m_r, inputs, settings, kw, only=None):
    srows = _settings(settings); d0 = RD.day_start_us(D)
    got = {}; mans = []
    for P in [p for p in PRODUCERS if any(s['producer'] == p for s in srows)]:
        got[P] = _minute_ends(_input(P, D, inputs, kw), d0); mans.append(got[P][1])       # M:r14_input_read_first; edition 7: M:r1b_minute_ends_only
    rowsL, manL = _levels(D, inputs, kw, srows)
    ix = lv_index(rowsL); out = {}
    dead = {P: _dead(P, got[P][0], d0, m_r, ix) for P in got}                                   # M:r22_dead_stream_check
    for s in srows:
        rows = got[s['producer']][0].get(s['input'], [])                                     # M:r17_the_setting_of_its_producer
        by = {}
        for r in rows:
            by.setdefault(r[0], []).append(r)
        for who in _whos(rows):
            if only is not None and who not in only:
                continue
            for name, row in outputs(s, who, by[who], d0, m_r, ix, dead[s['producer']]).items():   # M:r16_one_function
                out.setdefault(name, []).append(row)
    return out, _manifest(mans + [manL])


def day(D, inputs=None, settings=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, settings_file=None, e5_file=None):
    """every setting of D, the whole day: ({name: [row]}, manifest)"""
    _need(settings_file, e5_file)                                                            # M:r20_settings_file_argument
    kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
    return _run(D, RD.day_start_us(D) + LAST * MIN, inputs, settings, kw)


def at(e_us, coin=None, inputs=None, settings=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, settings_file=None, e5_file=None):
    """the day so far at e for the coin named and the market: ({name: row}, manifest)"""
    _need(settings_file, e5_file)                                                            # M:r20_settings_file_argument
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = RD.day_start_us(D); m_r = e_us - (e_us - d0) % MIN                                 # M:r1_last_full_minute_end
    kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
    got, man = _run(D, m_r, inputs, settings, kw, only={coin, 'MARKET'})
    return {k: v[0] for k, v in got.items() if v}, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None, settings_file=None):
    """the 8 stamps of each row through A1's stamper; producer = HEALTH, its settings, the input's code and card, LEVELS (rule 13);
    source = the manifest of the inputs, by name and sha16"""
    P = name.split('.')[0]
    src = [('SOURCE_HEALTH_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    pf = producer_files(P, settings_file)
    return [ST.stamp('%s:%s' % (name, who), v, pf, src, Pt, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, Pt, v, ka, st, rs, fl in rows]
