#!/usr/bin/env python3
"""prod_WORDS_v12.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 12, THE CORE = edition 10 (prod_WORDS_v10.py aad345975b6df62a) with
ONLY LEVELS loaded by its fixed edition again, prod_LEVELS_v2.py (the RULED pin, FOR ARC hb/JUDGE.txt Tue Oct  6 23:06:02 UTC 2026 (A), registers/GUARD_PINS_RULED_V1.tsv):
WORDS's classes are LEVELS edition 2's quartile cuts, which LEVELS edition 9 replaced with the fifths, so the edition in force cannot serve them
(job 8680). A1, A4, C1, C4 and C7 stay through the loader. Every rule, value, setting and name unchanged. It is not built by itself: edition 13
(prod_WORDS_v13.py) wraps it whole, as edition 11 wraps edition 10. EDITION 10 FOLLOWS.
prod_WORDS_v10.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 10, THE CORE = edition 7 (prod_WORDS_v7.py 93ed817a926c1e12) with
ONLY its producer imports through the one loader (code/edition_loader_v1.py: the newest row of registers/PRODUCER_EDITIONS.tsv, sha16
checked; FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z; registers/EDITION_IMPORTS_AUDIT_V1.tsv 7e465c01420c04a8, WORDS rows): A1, A4
and LEVELS, and C1, C4 and C7 (day() and at() called only when an input is not given; their files named in PRODUCER) are the editions in
force, never prod_A1_v1, prod_A4_v1, prod_LEVELS_v2, prod_C1_v1, prod_C4_v1 or prod_C7_v1 by name. Every rule, value, setting and name
unchanged. It is not built by itself: edition 11 (prod_WORDS_v11.py) wraps it whole, as edition 9 wraps edition 7. EDITION 7 FOLLOWS.
prod_WORDS_v7.py (WRD7 for the JUDGE lane, 6 Oct 2026, board 15r). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 7, written from its
card registers/CARD_WORDS_V8.md (edition 8: rules 33, 33b, 33c and 20b's BOOK clauses replaced, rule 60's inputs; every other rule of
CARD_WORDS_V7.md word for word) and its settings registers/SETTINGS_WORDS_V6.tsv. EDITION 7 = prod_WORDS_v6.py (8f13667fee772831) with ONE
change, BOOK WITHOUT LOOK-AHEAD (LAH's fix F1 and option O2 A, LOOKAHEAD_CENSUS_20260720_21_V1.md lines 116 and 123, ruled by the JUDGE on
the owner's word, 6 Oct 2026 06:4xZ): an OPEN fade is valued from the top of book in force at m0, the reading moment's last full minute end
(C13 S05 of its coin at m0, the input CL, now handed in for D and each of the 14 days before D) against its entry (TRUTH_PATH S01), side x
(mid - entry) / entry x 100 - 0.09, known at the later of that C13 row's known_at and e; a fade entered at or after m0 at its entry, -0.09,
known at e; its path (TRUTH_PATH S03) is never read while it is open (edition 6 read the whole path, which exists only when its 240-minute
window is read: it knew a later feed hole). A CLOSED fade is valued as before, its close at 240. A fade left out (an empty path of a closed
fade, an empty entry, side or top of an open one) is counted (PATH_LEFT_OUT) and known at the known_at of the row that left it out: an empty
path at e + 14,400 s, never at e (STREAK too). value_at() and the stamp of STREAK's skipped fade are the changed lines; nothing else changed.
EDITION 6 (kept as written): prod_WORDS_v6.py (WRD for the JUDGE lane, 6 Oct 2026). PAPER F258. STEP 2 (build): THE WORD MACHINE, EDITION 6, written from its card
registers/CARD_WORDS_V7.md (rules 1 to 60 and 52b) and its settings registers/SETTINGS_WORDS_V6.tsv, nothing else. EDITION 6 = prod_WORDS_v5.py
(477bee53293feee9) with ONE change, rule 52b, ONE FID PER ROW (the JUDGE's ruling of 5 Oct 2026 23:5xZ under the owner's overnight leave,
OWNER_RULINGS_20261005_OVERNIGHT_V1.md 5d8b7ef46c127ff0; board 1f2): join() drops a 'fid=' that a row's flags carry from a row it read
(rule 20; LEVELS edition 8 writes fid=<fid> on its fire rows) when it names the row's own fire, so the row holds the one fid WORDS writes,
and refuses one that names another fire, or any on a MARKET row (a STOP, never dropped silently); nothing else changed.
Edition 5 = prod_WORDS_v4.py
(ad759d8b1df353ec: rules 1 to 30 kept) with the owner's WORDS ruling of 5 Oct 2026 (OWNER_RULINGS_20261005_WORDS_V1.md 8f355683a386ff06):
the 37 families (three of them in both tables: REFIRE, WHY-SCOPE and HOW-FRESH, the E1_WHY_LABELS_V1 ones named <FAMILY>-W; WHY-DRIVER
of E1_WHY_LABELS_V1 as WHY-DRIVER-W) and the new family NEWS (registers/WORDS_NEWS_LABELS_V1.tsv), the 5 shared pieces (FIRES, BOOK, QC,
Q, SWINGS: rules 31 to 45), the fire layer (a family of scope fire gives one row per fire of D, keyed by its coin and its t, its flags
carrying 'fid=<fid>': rules 46 to 52) and the floors (rules 53 to 58: the owner's numbers in the settings, the 9 restored with their
percent rule beside, switched off ('.pct_off'), the 17 percent rules' levels re-measured on the 14 days before D, never the file value).
  day(D, inputs)                every market family at the 1,440 minute ends of D (edition 4's rows) and every fire family at every fire
                                of D: a word as of the fire's t; a truth label of a fire (EXIT, SHAPE, SEQUENCE, BESTPLAN, PATH-BTC)
                                evaluated at e + 240 min and as of it
  at(e_us, coin, inputs, fid)   the market words at the last full minute of e ('.fire_second_off' beside) and the fire family rows of
                                the fire named by fid, else the coin's fire at e exactly (the same function as day()); a truth label
                                empty HINDSIGHT
  truth(e0_us, P_us, inputs)    every market truth label of a fire at e0 evaluated at P (edition 4)
  columns(D, inputs)            the per-fire values of the population columns of D (rule 41): what the QC, Q, drift and percent cuts
                                of the days after D read; the same functions as day()
A market row is (MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags); a fire row (coin, as_of_us, ...) with
'fid=<fid>' in its flags. Per family F: F, 'F.nums', 'F.nostate_off', 'F/<label>' per rule, and 'F.<variant>_off' per variant the settings
name. inputs = edition 4's ({'<P>': {d: (rows, manifest)}, 'LEVELS': {d: (scales, manifest)}, 'COLS', 'at'}) and the fire inputs:
'FIRES' {d: (fires, manifest)} (each fire dict(fid, coin, t, tt, raw)), 'SIDE' {d: ({'S01': [row], 'S02': [row]}, man)} (prod_SIDE_v1),
'TP' {d: ({'S01': {fid: row}, 'S03': {fid: row}}, man)} (prod_TRUTH_PATH_v1, a Path in S03), 'Y3', 'Y2', 'C1F', 'TN', 'LV7' {d: ({sid:
{fid: row}}, man)} (rows keyed by fid), 'CL' {d: ({coin: {minute_us: row}}, man)} (C13 S05: the coin's top of book at a minute end; edition 7: D and each of the 14 days before D), 'POP' {d: columns(d)}
(the populations of the 14 days before D). Every rule is one line marked '# M:r<n>_<name>' (the card's rule numbers). No clock, no
randomness, no file written: the same inputs give the same rows.
  python3 -c "import prod_WORDS_v6 as W; out, man = W.day('20260917', inputs=I); print(sum(len(v) for v in out.values()))"   (from code/)
Draft d5 (WRD, 5 Oct 2026 19:5xZ, the JUDGE's yes 19:48:32Z): rule 39's cuts kept exact: pop_cuts takes exact_cuts() in place of LEVELS v2's
cuts(), whose num() writes a cut such as 4/3 as a 28-digit decimal, a hair under 4/3, so that a value exactly at that cut fell a fifth
too high (T3 of 17 Sep, job 6833: PATH-BTC's drift fifth 5 where LEVELS rule 10 gives 4); nothing else changed."""
import ast, bisect, csv, datetime, hashlib, importlib, json, os, sys
from decimal import Decimal, Context, ROUND_HALF_UP
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
A1 = EL.load('A1')                                                                         # edition 10: A1 through the loader
A4 = EL.load('A4')                                                                         # edition 10: A4 through the loader
import prod_LEVELS_v2 as L                                                                 # edition 12: the RULED pin (GUARD_PINS_RULED_V1)
RD, ST, US, MIN = A1.RD, A1.ST, A1.US, A1.MIN
REG = os.path.abspath(os.path.join(HERE, '..', 'registers')); E1 = os.path.abspath(os.path.join(HERE, '..', '..', 'e1_market_weather'))
SETTINGS = os.path.join(REG, 'SETTINGS_WORDS_V6.tsv')
TABLES = {'E1_LABELS_V2.tsv': os.path.join(E1, 'E1_LABELS_V2.tsv'), 'E1_WHY_LABELS_V1.tsv': os.path.join(E1, 'E1_WHY_LABELS_V1.tsv'),
          'WORDS_NEWS_V1.tsv': os.path.join(REG, 'WORDS_NEWS_LABELS_V1.tsv')}                                   # M:r31_the_NEWS_table
DIALS_OF = {'E1_LABELS_V2.tsv': os.path.join(E1, 'E1_LABEL_DIALS_V2.json'), 'E1_WHY_LABELS_V1.tsv': os.path.join(E1, 'E1_WHY_DIALS_V1.json'),
            'WORDS_NEWS_V1.tsv': os.path.join(REG, 'WORDS_NEWS_DIALS_V1.json')}
MEASURES = os.path.join(E1, 'E1_MEASURES_V2.tsv')
MEASURES_SHA16 = '187b040cbbb3e0e9'                                                       # M:r1b_measures_table_sha16
CLOCKS = tuple(range(15, 241, 15))                                                         # M:r14_clocks_15_to_240
LAST_CLOCK_US = CLOCKS[-1] * MIN                                                           # M:r17_truth_label_at_m_plus_240
STALE_S = A1.STALE_S                                                                       # M:max_staleness_as_A1
FUNCS = ('f', 'raw', 'd', 'lab', 'g', 'v', 's', 'qc', 'q', 'fc', 'drift', 'first_clock', 'abs', 'min', 'max', 'sum', 'codes', 'best_plan',
         'own_newlow')                                                                     # M:r3_functions M:r29_r30_two_names M:r50_own_newlow
NEVER_UNDER_NOSTATE = ('NOT_YET', 'HINDSIGHT', 'UNDEFINED')
MODULES = ('C1', 'C4', 'C7')                                                               # M:p2_inputs_none_producers_called (edition 10: each through the loader)
FIRE_PRODS = ('WB', 'WS', 'WF', 'WD', 'WN', 'Y3', 'Y2', 'SIDE', 'LV7', 'TN', 'C1F')        # M:r46_the_per_fire_inputs
PIECES = ('WB', 'WS', 'WF', 'WD', 'WN', 'WM')                                              # M:r32_the_pieces_computed_here
BOOK_US = 14400 * US                                                                       # M:r33_open_while_e_plus_14400_after_t
FEE = Fraction(9, 100)                                                                     # M:r33_the_0_09_fee
SIGN = {'LONG': 1, 'SHORT': -1}                                                            # M:r33b_side_LONG_plus_1_SHORT_minus_1
RES_W = {'4h': 14400 * US, '1d': 86400 * US, '7d': 604800 * US}                            # M:r36_the_result_windows
MKT_N = {'S01': 96, 'S02': 672, 'S03': 1344}                                               # M:r42_96_672_1344_values
MOVE_N, MOVE_MIN = 10080, 5040                                                             # M:r43_10080_minute_ends_5040_valued
EDITION1_LEARN = ('20260720', '20260919')                                                  # M:r48_period_edition_1
POP_DAYS = 14; POP_MIN_FIRES = 100; POP_MIN_MINUTES = 2016                                  # M:r39_14_days_min_count_100 M:r55_min_count_2016_minutes
CTX = Context(prec=60)
PRODUCER = [os.path.abspath(__file__), SETTINGS, os.path.abspath(A4.__file__), A4.SETTINGS, MEASURES] + list(L.PRODUCER) + \
    [EL.path('C1'), os.path.join(HERE, 'prod_reader_book_ticker_v2.py'), os.path.join(HERE, 'prod_reader_quotes_v2.py'),
     EL.path('C4'), EL.path('C7')]                                                          # edition 10: the files in force (the loader's path, nothing imported)


class Refused(Exception):
    """rules 1 and 21: a rule, a floor or an input file changed: nothing is given"""


class Empty(Exception):
    """rule 5: the reading met an empty input (or NOT_YET, HINDSIGHT, UNDEFINED)"""

    def __init__(self, reason, stale=False):
        super().__init__(reason); self.reason, self.stale = reason, bool(stale)


class _Missing:
    """the no-state law beside: a missing value fails every comparison"""

    def __repr__(self):
        return 'MISSING'

    def __bool__(self):
        return False


MISSING = _Missing()


def sha16_text(t):
    return hashlib.sha256(t.encode()).hexdigest()[:16]


def read_tsv(p):
    return [r for r in csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t')]


def plain(x):
    """a number, a list or a word as the numbers write it (rule 11): 50000.0 -> 50000, [4, 4] -> [4 4]"""
    if isinstance(x, Fraction):
        return r6(x)                                                                       # M:r37_a_piece_written_to_6_decimals
    if isinstance(x, list):
        return '[' + ' '.join(plain(y) for y in x) + ']'
    if isinstance(x, bool) or x is None:
        return str(x)
    if isinstance(x, (int, Decimal)):
        d = Decimal(x)
        return str(int(d)) if d == d.to_integral_value() else format(d.normalize(), 'f')
    return str(x)


SET = read_tsv(SETTINGS)
CMP = {ast.Lt: lambda a, b: a < b, ast.LtE: lambda a, b: a <= b, ast.Gt: lambda a, b: a > b, ast.GtE: lambda a, b: a >= b,   # M:r9_ge_holds_at_the_floor
       ast.Eq: lambda a, b: a == b, ast.NotEq: lambda a, b: a != b}                                    # M:r8_exact_comparisons



LVSET = {s['setting']: s for s in read_tsv(L.SETTINGS)}                                   # M:r24_levels_rows_of_LEVELS_v2


def measures(path=None):
    """rules 1b, 3 and 24: the rows of E1_MEASURES_V2.tsv by name, checked against the sha16 the card names (else Refused)"""
    p = path or MEASURES
    if ST.sha16(p) != MEASURES_SHA16:
        raise Refused('%s: sha16 %s, the card names %s' % (os.path.basename(p), ST.sha16(p), MEASURES_SHA16))   # M:r1b_changed_measures_refused
    return {r['short']: r for r in read_tsv(p)}


def table_groups(meas):
    """rule 3: {group: [members]}: the ACTIVE rows of each group of E1_MEASURES_V2.tsv, in the order of its column order"""
    g = {}
    for r in meas.values():
        if r['status'] == 'ACTIVE':                                                        # M:r3_g_active_rows_only
            g.setdefault(r['group'], []).append((int(r['order']), r['short']))
    return {k: [m for o, m in sorted(v)] for k, v in g.items()}                            # M:r3_g_in_the_order_column


def levels_row(meas, name, prod, sid):
    """rule 24: the LEVELS row of a mapped name: SETTINGS_LEVELS_V2's row '<P>.<S>' when it has one, else one made from the name's
    E1_MEASURES_V2 row (an ACTIVE row: base minute end for baseline minutes, fires for fires; 14 days; its none_value, min_count and
    signed); None for a name with neither (a register column: it has no fifth, f() of it is UNDEFINED)"""
    if prod == 'LV7':
        return dict(ready=True, setting='%s.%s' % (prod, sid), none_value='')               # M:r24_a_fires_base_fifth_of_LEVELS_v7_read_ready
    if prod in FIRE_PRODS or prod in PIECES:
        return None                                                                        # M:r24_a_register_column_has_no_fifth
    key = '%s.%s' % (prod, sid)
    if key in LVSET:
        return LVSET[key]                                                                  # M:r24_the_LEVELS_v2_row_when_there_is_one
    r = meas.get(name)
    if r is None or r['status'] != 'ACTIVE' or r['baseline'] not in ('minutes', 'fires'):
        return None                                                                        # M:r24_no_row_no_fifth
    fires = r['baseline'] == 'fires'
    return dict(setting=key, producer=prod, input=sid, scope='market', base='fires' if fires else 'minute end', days='14', days_off='',
                none_value=r['none_value'], min_count=r['min_count'], min_count_off='', signed=r['signed'],
                fire_list='replay_exh' if fires else '', fire_list_off='', ruling='E1_MEASURES_V2 ' + name, old_names='', note='')   # M:r24_the_row_made_from_E1_MEASURES


def measure_map(cell):
    """'short_liq_60s=A1.S13 long_liq_60s=A1.S12 wave_min_15m=A4.S01 *=COLS' -> ({measure: (producer, setting)}, columns planted)"""
    mm, cols = {}, False
    for x in (cell or '').split():
        k, _, v = x.partition('=')
        if k == '*':
            cols = v == 'COLS'
        else:
            mm[k] = tuple(v.split('|')[0].split('.', 1))
    return mm, cols


def floors_of(cell):
    return {k: (v if v == 'PCT' else Decimal(v)) for k, _, v in (x.partition('=') for x in (cell or '').split()) if k}   # M:r53_a_percent_floor_PCT


def dial_values(path):
    d = json.load(open(path)); dd = d.get('dials', d)
    return {k: Decimal(str(v['value'])) for k, v in dd.items() if isinstance(v, dict) and 'value' in v}


def reason_map(cell):
    """rule 31b: a name whose empty value takes its reason from another setting's value ('news_burst_z=Z2.S04|Z2.S05')"""
    return {k: tuple(v.split('|')[1].split('.', 1)) for k, _, v in (x.partition('=') for x in (cell or '').split()) if '|' in v}


def dialect(text, fam, above, truths):
    """rule 2: None when the text is in the dialect, else 'UNDEFINED'; rule 13: does it read hindsight; and its syntax tree"""
    if text.strip() == 'else':
        return None, False, None                                                           # M:r2_else_always_holds
    try:
        tree = ast.parse(text.strip(), mode='eval').body
    except SyntaxError:
        return 'UNDEFINED', False, None
    st = {'hind': False, 'gen': 0}
    one_str = lambda a: len(a) == 1 and isinstance(a[0], ast.Constant) and type(a[0].value) is str

    def ok(n, bound):
        if isinstance(n, ast.BoolOp):
            return all(ok(x, bound) for x in n.values)                                     # M:r2_and_or
        if isinstance(n, ast.UnaryOp):
            return isinstance(n.op, (ast.Not, ast.USub, ast.UAdd)) and ok(n.operand, bound)  # M:r2_not_minus
        if isinstance(n, ast.BinOp):
            return isinstance(n.op, (ast.Add, ast.Sub)) and ok(n.left, bound) and ok(n.right, bound)   # M:r2_plus_minus
        if isinstance(n, ast.Compare):
            return all(type(o) in CMP or isinstance(o, (ast.In, ast.NotIn)) for o in n.ops) and ok(n.left, bound) and \
                all(ok(x, bound) for x in n.comparators)                                   # M:r2_comparisons_in
        if isinstance(n, ast.Constant):
            return n.value is None or type(n.value) in (int, float, str, bool)            # M:r2_numbers_strings
        if isinstance(n, (ast.List, ast.Tuple)):
            return all(ok(x, bound) for x in n.elts)                                       # M:r2_lists_tuples
        if isinstance(n, ast.IfExp):
            return ok(n.test, bound) and ok(n.body, bound) and ok(n.orelse, bound)         # M:r2_x_if_c_else_y
        if isinstance(n, ast.Name):
            return n.id in bound                                                           # M:r2_unknown_name_undefined
        if not isinstance(n, ast.Call) or n.keywords:
            return False
        fn, a = n.func, n.args
        if isinstance(fn, ast.Attribute):
            return fn.attr == 'count' and len(a) == 1 and ok(fn.value, bound) and ok(a[0], bound)   # M:r2_str_count
        if not isinstance(fn, ast.Name) or fn.id not in FUNCS:
            return False                                                                   # M:r3_best_plan_codes_undefined
        k = fn.id
        if k == 'codes':
            return len(a) == 0 and fam.get('codes') is not None                            # M:r29_codes_no_argument_needs_the_CODES_row
        if k == 'best_plan':
            st['hind'] = True
            return len(a) == 0 and 'best_plan' in fam['meas'] and fam['scope'] == 'fire'  # M:r30_best_plan_reads_the_plans_hindsight
        if k == 'own_newlow':
            return len(a) == 2 and 'own_newlow' in fam['meas'] and fam['scope'] == 'fire' and ok(a[0], bound) and ok(a[1], bound)   # M:r50_own_newlow_of_a_fire_family
        if k in ('f', 'raw'):
            return one_str(a) and a[0].value in fam['meas'] and (k == 'raw' or a[0].value in fam['lrows'])   # M:r2_f_needs_a_LEVELS_row
        if k == 'd':
            return one_str(a) and a[0].value in fam['dials']                              # M:r2_floor_missing_undefined
        if k == 'lab':
            st['hind'] = st['hind'] or (one_str(a) and a[0].value in truths)              # M:r13_lab_of_a_truth_label
            return one_str(a) and a[0].value in above                                      # M:r2_lab_not_above_undefined
        if k == 'g':
            return one_str(a) and a[0].value in fam['groups']
        if k in ('v', 's', 'qc', 'q'):
            st['hind'] = st['hind'] or k == 'q'                                            # M:r13_q_hindsight
            return one_str(a) and ((k != 'q' and a[0].value in fam['meas']) or (k == 'q' and fam['scope'] == 'fire' and a[0].value in fam['meas']) or fam['cols'])   # M:r40_q_of_a_mapped_column   # M:r2_v_s_qc_mapped_or_planted
        if k in ('fc', 'drift'):
            st['hind'] = True                                                              # M:r13_fc_drift_hindsight
            if len(a) != 2 or not ok(a[0], bound) or not (isinstance(a[1], ast.Constant) and type(a[1].value) is str):
                return False
            return (a[1].value in fam['meas'] and a[1].value in fam['lrows']) if k == 'fc' else (fam['cols'] or (fam['scope'] == 'fire' and 'drift' in fam['meas'] and a[1].value in fam['groups']))   # M:r41_drift_of_a_fire_family
        if k == 'first_clock':
            if len(a) != 1 or not isinstance(a[0], ast.Lambda):
                return False                                                               # M:r2_lambda_only_in_first_clock
            ar = a[0].args
            if len(ar.args) != 1 or ar.vararg or ar.kwarg or ar.kwonlyargs or ar.defaults or ar.posonlyargs:
                return False
            return ok(a[0].body, bound | {ar.args[0].arg})
        if len(a) == 1 and isinstance(a[0], ast.GeneratorExp):
            if k == 'abs':
                return False
            st['gen'] += 1; gx = a[0]; gs = gx.generators                                  # M:r2_one_generator_in_sum_min_max
            if len(gs) != 1 or gs[0].is_async or not isinstance(gs[0].target, ast.Name):
                return False
            inner = bound | {gs[0].target.id}
            return ok(gs[0].iter, bound) and ok(gx.elt, inner) and all(ok(x, inner) for x in gs[0].ifs)
        return len(a) >= 1 and (k != 'abs' or len(a) == 1) and all(ok(x, bound) for x in a)
    good = ok(tree, frozenset(fam.get('names', ()))) and st['gen'] <= 1
    return (None if good else 'UNDEFINED'), st['hind'], tree



def codes_def(meas):
    """rule 29: the row CODES of the settings: the E1 groups in the order of their first row in E1_MEASURES_V2.tsv, each with its ACTIVE
    members in the order of the column order (rule 3), the names the row maps and their LEVELS rows (rule 24); None without the row"""
    rows = [s for s in SET if s['kind'] == 'codes']
    if not rows:
        return None
    mm, cols = measure_map(rows[0]['inputs'])
    lrows = {n: levels_row(meas, n, p, x) for n, (p, x) in mm.items()}
    lrows = {n: r for n, r in lrows.items() if r is not None}
    order, seen = [], set()
    for r in meas.values():
        if r['group'] not in seen:
            seen.add(r['group']); order.append(r['group'])                                 # M:r29_groups_in_the_order_of_their_first_row
    tg = table_groups(meas)
    return dict(name='CODES', setting=rows[0]['setting'], meas=mm, lrows=lrows, groups=[(g, tg.get(g, [])) for g in order])   # M:r29_ACTIVE_members_in_the_order_column


def floor_rows(dls):
    """rules 53 to 55: the floor rows of the settings (kind floor), each checked against its dials file: a RULED floor equals the file's
    target number (and its value), a RESTORED floor its target_was number, a PERCENT floor its target rule; else Refused. Returns
    {table: {dial: dict(kind, value, pct, base, pop)}}"""
    out, cache = {}, {}
    for s in SET:
        if s['kind'] != 'floor':
            continue
        t = s['table']; p = dls[t]
        if p not in cache:
            dd = json.load(open(p)); cache[p] = dd.get('dials', dd)
        dv = cache[p].get(s['family'])
        if not isinstance(dv, dict) or 'value' not in dv:
            raise Refused('%s: the floor %s is not in %s' % (s['setting'], s['family'], os.path.basename(p)))      # M:r53_floor_missing
        cell = dict(x.partition('=')[::2] for x in s['floors'].split())
        val = Decimal(cell['value']) if 'value' in cell else None
        tg, tw = str(dv.get('target', '')), str(dv.get('target_was', ''))
        pct = cell.get('pct', '').replace(':', ' ') + ('%' if cell.get('pct') else '')
        if s['label'] == 'RULED':
            ok = val == Decimal(str(dv['value'])) and (not tg or (tg.startswith('RULED') and Decimal(tg.split()[1]) == val))   # M:r53_ruled_is_the_owner_number
        elif s['label'] == 'RESTORED':
            ok = tw.startswith('RULED') and Decimal(tw.split()[1]) == val and pct == tg                            # M:r54_restored_owner_number_its_pct_beside
        else:
            ok = val is None and pct == tg and (not s['inputs'] or str(dv.get('measure', '')) == s['inputs'].partition('=')[0])   # M:r55_percent_rule_never_the_file_value
        if not ok:
            raise Refused('%s: the settings and %s differ' % (s['setting'], os.path.basename(p)))                  # M:r53_floor_differs_refused
        m = measure_map(s['inputs'])[0]
        out.setdefault(t, {})[s['family']] = dict(kind=s['label'], value=val, pct=tuple(pct.rstrip('%').split()) if pct else None,
                                                   base=cell.get('base'), pop=next(iter(m.values()), None), name=s['family'])
    return out


def load(tables=None, dials=None, planted=None, measures_path=None):
    """rules 1, 1b, 2, 3, 13, 24 and 53: the families in the settings' order, each rule checked against its sha16 (a ruled text in place
    of the table's read instead, the table's still checked) and each floor against its floor row and the dials file, the measures table
    against its sha16 (else Refused), each rule against the dialect (else the family is UNDEFINED); planted gives the test family PLANTED"""
    tabs = dict(TABLES, **(tables or {})); dls = dict(DIALS_OF, **(dials or {}))
    meas = measures(measures_path); tgroups = table_groups(meas); cdef = codes_def(meas); FL = floor_rows(dls)
    rule_rows, read, fams, truths = {}, {}, [], set()
    for s in SET:
        if s['kind'] == 'rule':
            rule_rows.setdefault(s['name'], []).append(s)                                   # M:r1_rules_by_the_family_name
    for s in SET:
        if s['kind'] == 'family':                                                          # M:r1_families_are_settings_rows
            t = s['table']
            if t not in read:
                read[t] = read_tsv(tabs[t])
            got = [r for r in read[t] if r['family'] == s['family']]
            want = sorted(rule_rows.get(s['name'], []), key=lambda r: int(r['order']))
            if len(got) != len(want):
                raise Refused('%s: %d rules in the table, %d in the settings' % (s['name'], len(got), len(want)))   # M:r1_rule_missing
            for r, w in zip(got, want):
                if r['label'] != w['label'] or sha16_text(r['rule']) != w['rule_sha16']:
                    raise Refused('%s: the rule %s differs from its sha16' % (s['name'], w['label']))           # M:r1_rule_sha16
            fl = FL.get(t, {}); dv = {k: (f['value'] if f['kind'] != 'PERCENT' else 'PCT') for k, f in fl.items()}
            for w in [s] + want:
                for k, v in floors_of(w['floors']).items():
                    if k not in dv or dv[k] != v:
                        raise Refused('%s: the floor %s is %s, the floor row %s' % (s['name'], k, v, dv.get(k)))   # M:r1_floor_value
            rules = [(r['label'], w['ruled'] or r['rule']) for r, w in zip(got, want)]                          # M:r56_a_ruled_text_read_instead
            pgroups, pmap, cols_on = {}, {}, None
        elif s['kind'] == 'planted' and planted:
            rules = list(planted['rules']); dv = {k: (v if v == 'PCT' else Decimal(str(v))) for k, v in planted.get('dials', {}).items()}
            fl = {k: dict(kind='PERCENT', value=None, pct=tuple(str(p).split()), base=b, pop=pp, name=k)
                  for k, (p, b, pp) in planted.get('pct', {}).items()}
            pgroups, pmap, cols_on = dict(planted.get('groups', {})), dict(planted.get('map', {})), planted.get('cols')
        else:
            continue
        mm, cols = measure_map(s['inputs'])
        mm.update({k: tuple(v.split('.', 1)) for k, v in pmap.items()})                    # M:r1_a_planted_map
        if cols_on is False:
            cols = False
        lrows = {n: levels_row(meas, n, p, x) for n, (p, x) in mm.items()}
        lrows = {n: r for n, r in lrows.items() if r is not None}
        groups = {k: v for k, v in tgroups.items() if all(m in mm and m in lrows for m in v)}   # M:r2_g_defined_when_every_member_is_mapped
        groups.update(pgroups)
        scope = (planted or {}).get('scope', 'market') if s['kind'] == 'planted' else s['scope']
        names = {'up', 'c'} if (scope == 'fire' and 'up' in mm) else set()                 # M:r50_up_and_c_names_of_a_why_fire_family
        fam = dict(name=s['name'], setting=s['setting'], table=s['table'], dials=dv, floors=fl, groups=groups, meas=mm, cols=cols,
                   lrows=lrows, codes=cdef, scope=scope, names=names, why=reason_map(s['inputs']),
                   variants=[v for v in (planted or {}).get('variants', s.get('variants', '')).split(';') if v] if s['kind'] == 'planted'
                   else [v for v in s['variants'].split(';') if v])
        for spec in (s.get('levels') or '').split():
            n, _, b = spec.partition('='); base, mc, sg = b.split(':')
            lrows[n] = dict(setting='%s.%s' % mm[n], producer=mm[n][0], input=mm[n][1], scope='market', base='minute end' if base == 'minutes' else 'fires',
                            days='14', days_off='', none_value='', min_count=mc, min_count_off='', signed=sg, fire_list='', fire_list_off='',
                            ruling='SETTINGS_WORDS levels ' + n, old_names='', note='')    # M:r24b_a_LEVELS_row_the_family_gives
        fam['lrows'] = lrows
        res = [dialect(text, fam, {f['name'] for f in fams}, truths) for label, text in rules]   # M:r2_checked_when_loaded
        fam['rules'] = [(label, text, tr) for (label, text), (u, h, tr) in zip(rules, res)]
        fam['undefined'] = any(u for u, h, tr in res); fam['truth'] = any(h for u, h, tr in res)
        fam['vrules'], fam['vundef'] = {}, {}
        for i, w in enumerate(want if s['kind'] == 'family' else []):
            for vt in [x for x in (w.get('vtexts') or '').split(' ;; ') if x]:
                v, _, text = vt.partition('|')
                vr = fam['vrules'].setdefault(v, list(fam['rules'])); u, h, tr = dialect(text, fam, {f['name'] for f in fams}, truths)
                vr[i] = (vr[i][0], text, tr); fam['vundef'][v] = fam['vundef'].get(v, False) or bool(u)   # M:r59b_a_variant_text_checked
        if fam['truth']:
            truths.add(fam['name'])                                                        # M:r13_truth_label_family
        fams.append(fam)
    return fams


def as_number(r):
    """rule 28 (OPEN K, A): a value its producer writes as a decimal string ('0.995033': C4, C7) is read as that decimal; a string that is
    no finite decimal is no number: empty BAD_INPUT, its stale kept; s() reads the row as written"""
    v = r[2]
    if not isinstance(v, str):
        return r
    try:
        d = Decimal(v)
    except ArithmeticError:
        d = None
    if d is None or not d.is_finite():
        return (r[0], r[1], None, r[3], r[4], 'BAD_INPUT', '')                                 # M:r28_not_a_decimal_is_BAD_INPUT
    return (r[0], r[1], d, r[3], r[4], r[5], r[6])                                           # M:r28_the_decimal_of_the_string


def truthy(v):
    return False if v is MISSING else bool(v)


def holds(v):
    return v is not False and v is not None and v is not MISSING                           # M:r6_holds_not_false_not_none


def utc_day(us):
    return datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')


class Reading:
    """one reading of a family at a moment (rules 3 to 16): mode 'minute' reads the rows of the minute end P, 'fire' the windows ending
    at e (P the last full minute), 'truth' the fire's last full minute P and its clocks; never a row known after the moment Pm"""

    def __init__(self, M, fam, law, mode, P, Pm, e=None, fire=None):
        self.M, self.fam, self.law, self.mode, self.P, self.Pm, self.e = M, fam, law, mode, P, Pm, e
        self.ka, self.flags, self.nums, self.seen = None, set(), [], set()
        self.fire, self.last_s = fire, None                                                # M:r46_a_fire_reading_holds_its_fire

    def stop(self, reason, stale=False):
        if self.law != 'nostate' or reason in NEVER_UNDER_NOSTATE:                         # M:r59_a_variant_keeps_the_empty_law
            raise Empty(reason, stale)                                                     # M:r5_empty_input_stops_the_reading
        return MISSING                                                                     # M:r5_nostate_missing_value

    def saw(self, ka, flags=''):
        self.ka = ka if self.ka is None or ka > self.ka else self.ka                       # M:r20_known_at_latest_row_read
        self.flags.update(x for x in (flags or '').split(',') if x)                        # M:r20_flags_of_rows_read

    def num(self, key, val):
        if key not in self.seen:
            self.seen.add(key); self.nums.append('%s=%s' % (key, plain(val)))              # M:r11_numbers_once_in_order

    def gate(self, ka):
        if ka > self.Pm:
            raise Empty('NOT_YET')                                                         # M:r4_row_known_after_the_moment

    def value_row(self, meas, P, fire, text=False):
        prod, sid = self.fam['meas'][meas]                                                 # M:r1_the_name_mapped_to_a_producer_setting
        F = self.M['feed']
        if prod in FIRE_PRODS and self.fire is not None:
            r = F.fire_col(prod, sid, self.fire, self.law)                                 # M:r46_a_fire_name_reads_its_fire_row
        elif prod == 'WM':
            r = F.wm(sid, P, self.law)                                                     # M:r42_a_market_piece_at_the_minute_end
        else:
            r = F.fire_row(prod, sid) if fire else F.row(prod, sid, P)
        if r[2] is None and meas in self.fam['why']:
            w = F.fire_row(*self.fam['why'][meas]) if fire else F.row(*self.fam['why'][meas], P)
            if isinstance(w[2], str) and w[2] and w[2] != 'OK':
                r = r[:5] + (w[2],) + r[6:]                                                # M:r31b_the_reason_from_its_status_setting
        return r if text else as_number(r)                                                 # M:r28_read_as_a_number_but_by_s

    def fifth_row(self, meas, P, fire=False, qc=False):
        lr0 = self.fam['lrows'].get(meas)
        if lr0 is not None and lr0.get('ready'):
            return self.value_row(meas, P, fire)                                           # M:r24_a_ready_fifth_read_as_LEVELS_v7_wrote_it
        prod, sid = self.fam['meas'][meas]; d = utc_day(self.e if fire else P)            # M:r14_cuts_of_the_day_of_the_minute
        lr = self.fam['lrows'].get(meas); none = L.none_of(lr) if lr else None             # M:r24_the_none_value_of_the_LEVELS_row
        rec = self.M['feed'].scale(('qc:' if qc else '') + prod + '.' + sid, d); d0 = RD.day_start_us(d)   # M:r3_qc_the_as_of_scale
        return L.class_row(self.value_row(meas, P, fire), rec[0], rec[4] if rec[4] is not None else d0, none)   # M:r3_f_LEVELS_fifth M:r10_at_a_cut_lower

    def take(self, r, key):
        self.gate(r[3])
        if r[2] is None:
            self.saw(r[3])
            return self.stop(r[5], r[4])
        self.saw(r[3], r[6]); self.num(key, r[2])
        return r[2]

    def f(self, meas):
        return self.take(self.fifth_row(meas, self.P, self.mode == 'fire'), 'f:' + meas)  # M:r3_f_fifth_of_the_row_read

    def raw(self, meas):
        return self.take(self.value_row(meas, self.P, self.mode == 'fire'), 'raw:' + meas)   # M:r3_raw_value

    def d(self, name):
        v = self.fam['dials'][name]; fl = self.fam['floors'].get(name)
        if v == 'PCT' or (self.law == 'pct' and fl is not None and fl['kind'] == 'RESTORED'):
            D = self.fire['day'] if self.fire is not None else utc_day(self.P)
            return self.take(self.M['feed'].level(fl, D, self.law), 'd:' + name)          # M:r55_a_percent_floor_its_level_of_D M:r54_pct_variant
        self.num('d:' + name, v)                                                           # M:r3_d_floor_of_the_settings
        return v

    def lab(self, F):
        G = self.M['fams'][F]; lw = self.law if self.law in ('main', 'nostate') else 'main'   # M:r51_lab_reads_the_main_word_under_a_variant
        if self.fire is not None and G['scope'] != 'fire':
            w = word(self.M, G, lw, 'minute', self.P, self.P)                             # M:r51_a_market_word_at_the_fire_minute
        elif self.fire is not None:
            w = word(self.M, G, lw, 'fire1', self.P, self.fire['t'], self.fire['t'], self.fire)   # M:r51_a_fire_word_of_the_same_fire
        elif self.mode == 'truth' and not G['truth']:
            w = word(self.M, G, lw, 'minute', self.P, self.P)                             # M:r16_lab_is_the_word_at_the_fire
        else:
            w = word(self.M, G, lw, self.mode, self.P, self.Pm, self.e)                   # M:r3_lab_same_moment
        self.gate(w['ka'])
        if w['value'] is None:
            self.saw(w['ka'])
            raise Empty(w['reason'], w['stale'])                                           # M:r5_lab_of_an_empty_word
        self.saw(w['ka'], w['flags']); self.num('lab:' + F, w['value'])
        return w['value']

    def g(self, grp):
        vals, first = [], None
        for mb in self.fam['groups'][grp]:
            r = self.fifth_row(mb, self.P, self.mode == 'fire'); self.gate(r[3])
            if r[2] is None:
                first = first or (r[5], r[4]); continue                                    # M:r3_g_empty_member_dropped
            vals.append(r[2]); self.saw(r[3], r[6])
        if not vals:
            return self.stop(*first)                                                       # M:r3_g_all_empty_first_reason
        self.num('g:' + grp, vals)
        return vals

    def code_fifth(self, meas):
        """rule 29: the fifth of a member the row CODES maps, read as f() reads it (rule 3), through that row's own map"""
        C = self.M['codes']; prod, sid = C['meas'][meas]; fire = self.mode == 'fire'
        d = utc_day(self.e if fire else self.P); none = L.none_of(C['lrows'][meas])
        rec = self.M['feed'].scale(prod + '.' + sid, d); d0 = RD.day_start_us(d)
        r = self.M['feed'].fire_row(prod, sid) if fire else self.M['feed'].row(prod, sid, self.P)
        return L.class_row(as_number(r), rec[0], rec[4] if rec[4] is not None else d0, none)   # M:r29_the_fifth_as_f_reads_it

    def codes(self):
        """rule 29: the code strings, one per E1 group, one character per ACTIVE member: the size of its fifth (1 to 5), '-' when the
        fifth is empty or the member is not mapped by the row CODES; an empty fifth never stops the reading, a row known after the moment
        does (rule 4)"""
        C = self.M['codes']; out = []
        for grp, members in C['groups']:
            s = ''
            for mb in members:
                if mb not in C['meas'] or mb not in C['lrows']:
                    s += '-'; continue                                                     # M:r29_a_member_not_mapped_is_absent
                r = self.code_fifth(mb); self.gate(r[3])                                   # M:r29_a_row_known_after_the_moment_stops
                if r[2] is None:
                    self.saw(r[3]); s += '-'; continue                                     # M:r29_an_empty_fifth_is_a_dash
                self.saw(r[3], r[6]); s += str(abs(int(r[2])))                             # M:r29_the_size_of_the_fifth
            out.append(s)
        self.num('codes', out)                                                             # M:r29_the_numbers_codes
        return out


    def column(self, name, key, qc=False, text=False):
        fire = self.mode == 'fire'
        if name in self.fam['meas']:                                                       # M:r3_v_s_qc_a_mapped_producer_row
            if qc and self.fam['scope'] == 'fire':
                return self.take(self.pop_fifth(name, 'qc'), key)                          # M:r39_qc_the_population_fifth
            return self.take(self.fifth_row(name, self.P, fire, qc=True) if qc else self.value_row(name, self.P, fire, text), key)
        return self.take(self.M['feed'].col(('qc.' if qc else '') + name, self.P), key)   # M:r3_cols_the_planted_columns

    def v(self, c):
        return self.column(c, 'v:' + c)

    def s(self, c):
        x = self.column(c, 's:' + c, text=True)                                            # M:r28_s_reads_as_written
        if isinstance(x, str):
            self.last_s = x                                                                # M:r7b_the_string_a_label_takes
        return x

    def qc(self, c):
        return self.column(c, 'qc:' + c, qc=True)

    def q(self, c):
        if self.fam['scope'] == 'fire' and c in self.fam['meas']:
            return self.take(self.pop_fifth(c, 'q'), 'q:' + c)                            # M:r40_q_the_outcome_fifth
        return self.take(self.M['feed'].col('q.' + c, self.P), 'q:' + c)                  # M:r3_q_the_fire_row

    def clock_at(self, c):
        t = self.P + int(c) * MIN                                                          # M:r14_clock_is_m0_plus_c
        if t > self.Pm:
            raise Empty('NOT_YET')                                                         # M:r15_clock_not_passed_not_read
        return t

    def fc(self, c, meas):
        return self.take(self.fifth_row(meas, self.clock_at(c)), 'fc:%s:%s' % (c, meas))   # M:r14_fc_fifth_at_the_clock

    def drift(self, c, grp):
        if self.fam['scope'] == 'fire' and 'drift' in self.fam['meas']:
            r = self.drift_row(c, grp); D = self.fire['day']
            cuts, cka = self.M['feed'].pop_cuts('WD.S01' + ('.sum' if self.law == 'sum' else ''), None, D, 'main')   # M:r41_the_drift_fifth_among_every_fire
            return self.take(L.class_row(r, cuts, cka, None), 'drift:%s:%s' % (c, grp))
        return self.take(self.M['feed'].col('drift.' + grp, self.clock_at(c)), 'drift:%s:%s' % (c, grp))

    def pop_fifth(self, name, kind):
        """rules 39 and 40: the fire's value of a column classed (LEVELS rule 10, no none class) with the cuts of the fire's side among the
        fires of the 14 days before D (qc: CARD_QC_V1; q: the outcome columns, the same rules)"""
        f = self.fire; D = f['day']
        r = self.value_row(name, self.P, False)
        sr = f['side_row']
        if sr[2] is None:
            return emp(f['coin'], f['t'], sr[3], sr[5], sr[4])                            # M:r39_the_fire_side_empty_its_reason
        prod, sid = self.fam['meas'][name]
        cuts, cka = self.M['feed'].pop_cuts(prod + '.' + sid, sr[2], D, self.law)
        return L.class_row(r, cuts, cka, None)                                             # M:r39_classed_LEVELS_rule_10

    def drift_row(self, c, grp, law=None):
        """rule 41 (O6 A): the mean, over the group's members with a fifth at both clocks, of the size of the change of the member's fifth
        from the fire minute m0 to m0 + c min (each with the cuts of its own day, rule 14); '.sum_off' beside (O6 B): their sum; empty
        with the first empty fifth's reason when no member has both"""
        law = law or self.law; f = self.fire; t1 = self.clock_at(c)
        ch, first, ka, fl = [], None, None, set()
        for mb in self.fam['groups'][grp]:
            a = self.fifth_row(mb, self.P); b = self.fifth_row(mb, t1)
            self.gate(a[3]); self.gate(b[3])
            ka = max(x for x in (ka, a[3], b[3]) if x is not None)
            if a[2] is None or b[2] is None:
                first = first or (a if a[2] is None else b); continue                      # M:r41_a_member_without_both_dropped
            ch.append(abs(int(b[2]) - int(a[2]))); fl.update(x for x in (a[6] + ',' + b[6]).split(',') if x)   # M:r41_size_of_the_fifth_change
        if not ch:
            return (f['coin'], f['t'], None, ka, first[4], first[5], '')
        v = Fraction(sum(ch)) if law == 'sum' else Fraction(sum(ch), len(ch))             # M:r41_mean_O6_A M:r41_sum_variant
        return (f['coin'], f['t'], v, ka, False, None, ','.join(sorted(fl)))

    def best_plan(self):
        """rule 30 (built in edition 5): the name of the TRUTH_NET plan (its old_names, SETTINGS_TRUTH_NET_V1) with the highest net on the
        fire; a tie goes to the first in the settings' order; empty NO_PLAN when no plan nets above 0; an empty net stops the reading"""
        best = None
        for sid, name in TN_PLANS:
            r = as_number(self.M['feed'].fire_col('TN', sid, self.fire)); self.gate(r[3])
            if r[2] is None:
                self.saw(r[3]); return self.stop(r[5], r[4])                               # M:r30_an_empty_net_stops
            self.saw(r[3], r[6])
            if r[2] > 0 and (best is None or r[2] > best[0]):
                best = (r[2], name)                                                        # M:r30_highest_net_first_on_a_tie
        if best is None:
            return self.stop('NO_PLAN')                                                    # M:r30_none_above_0_NO_PLAN
        self.num('best_plan', best[1]); self.last_s = best[1]
        return best[1]

    def own_newlow(self, c, n):
        """rule 50 (CARD_NEWLOW_V1 rules 1 to 9) at c = 0, the word at the fire: 1 when the fire's ALARM-KIND word is BURST; else the rule
        of 3 at m0 (OPEN-1 A): the coin's close at m0 at or beyond, the alarm's way, every close of the n minute ends before it (up 0, a
        down alarm: at or below; up 1: at or above); a close empty stops the reading"""
        if c != 0:
            raise Empty('UNDEFINED')                                                       # M:r50_c_above_0_not_built
        if self.lab('ALARM-KIND') == 'BURST':
            return True                                                                    # M:r50_c_0_burst_is_1_true
        up = self.v('up')
        if up is MISSING:
            return MISSING
        f = self.fire; cl = self.M['feed'].get('CL', f['day']).get(f['coin'], {}); xs = []
        for j in range(0, int(n) + 1):
            u = self.P - j * MIN; r = cl.get(u) or emp(f['coin'], u, u, 'NO_FILE')
            x = self.take(r, 'close:%d' % j)                                               # M:r50_a_close_empty_stops
            if x is MISSING:
                return MISSING
            xs.append(x)
        return (xs[0] >= max(xs[1:])) if up == 1 else (xs[0] <= min(xs[1:]))             # M:r50_at_or_beyond_the_alarm_way_true_or_false

    def ev(self, n, env):
        """the reading of one node of a rule's tree (rule 5: left to right, the Python way)"""
        if isinstance(n, ast.Constant):
            return Decimal(str(n.value)) if type(n.value) is float else n.value           # M:r8_exact_decimals
        if isinstance(n, ast.Name):
            if n.id in env:
                return env[n.id]
            if n.id == 'up':
                x = self.v('up')
                return x if x is MISSING else x == 1                                       # M:r50_up_reads_SIDE_S02_true_when_1
            return 0                                                                       # M:r50_c_is_0_the_word_at_the_fire
        if isinstance(n, ast.BoolOp):
            stop_at = isinstance(n.op, ast.Or)
            for x in n.values:
                v = self.ev(x, env)
                if truthy(v) == stop_at:
                    return v                                                               # M:r5_and_or_stop_where_decided
            return v
        if isinstance(n, ast.UnaryOp):
            v = self.ev(n.operand, env)
            if isinstance(n.op, ast.Not):
                return not truthy(v)
            return MISSING if v is MISSING else (-v if isinstance(n.op, ast.USub) else +v)
        if isinstance(n, ast.BinOp):
            a, b = self.ev(n.left, env), self.ev(n.right, env)
            return MISSING if MISSING in (a, b) else (a + b if isinstance(n.op, ast.Add) else a - b)
        if isinstance(n, ast.Compare):
            a = self.ev(n.left, env)
            for op, cn in zip(n.ops, n.comparators):
                b = self.ev(cn, env)
                if isinstance(op, (ast.In, ast.NotIn)):
                    hit = b is not MISSING and any(y is a or (a is not MISSING and y is not MISSING and a == y) for y in b)
                    res = hit if isinstance(op, ast.In) else (b is not MISSING and not hit)
                else:
                    res = a is not MISSING and b is not MISSING and CMP[type(op)](a, b)  # M:r5_nostate_fails_every_comparison
                if not res:
                    return False
                a = b
            return True
        if isinstance(n, ast.IfExp):
            return self.ev(n.body, env) if truthy(self.ev(n.test, env)) else self.ev(n.orelse, env)   # M:r5_condition_read_first
        if isinstance(n, ast.List):
            return [self.ev(x, env) for x in n.elts]                                       # M:r3_list_left_to_right
        if isinstance(n, ast.Tuple):
            return tuple(self.ev(x, env) for x in n.elts)
        return self.call(n, env)

    def call(self, n, env):
        fn, a = n.func, n.args
        if isinstance(fn, ast.Attribute):
            obj = self.ev(fn.value, env)
            return MISSING if obj is MISSING else obj.count(self.ev(a[0], env))           # M:r2_str_count
        k = fn.id
        if k == 'first_clock':
            lam = a[0]; name = lam.args.args[0].arg
            for c in CLOCKS:                                                               # M:r15_first_clock_15_first
                self.clock_at(c)
                if holds(self.ev(lam.body, dict(env, **{name: c}))):
                    return c                                                               # M:r15_first_clock_that_holds
            return None                                                                    # M:r15_all_passed_none_holds
        if k in ('sum', 'min', 'max', 'abs'):
            if len(a) == 1 and isinstance(a[0], ast.GeneratorExp):
                gx = a[0]; g = gx.generators[0]; vals = []
                for x in self.ev(g.iter, env):
                    e2 = dict(env, **{g.target.id: x})
                    if all(truthy(self.ev(c, e2)) for c in g.ifs):
                        vals.append(self.ev(gx.elt, e2))
            else:
                vals = [self.ev(x, env) for x in a]
                if k == 'abs':
                    return MISSING if vals[0] is MISSING else abs(vals[0])
                if len(vals) == 1:
                    vals = vals[0]
            if vals is MISSING or any(x is MISSING for x in vals):
                return MISSING                                                             # M:r5_nostate_list_with_a_missing
            return sum(vals) if k == 'sum' else (min(vals) if k == 'min' else max(vals))
        return getattr(self, k)(*[self.ev(x, env) for x in a])


def word(M, fam, law, mode, P, Pm, e=None, fire=None):
    """rules 5 to 7, 7b, 11, 13 and 51: the word of a family at a moment: dict(value, reason, stale, ka, flags, nums); mode 'minute',
    'fire' (the windows ending at e), 'truth' (a market truth label), 'fire1' (a fire family at the fire), 'firetruth' (its truth label)"""
    key = (fam['name'], law, mode, P, Pm, e, fire['fid'] if fire else None)
    w = M['memo'].get(key)
    if w is not None:
        return w
    if fam['undefined'] or fam['vundef'].get(law):
        w = dict(value=None, reason='UNDEFINED', stale=False, ka=Pm, flags='', nums=None)    # M:r2_undefined_at_every_moment
    elif mode in ('fire', 'fire1') and fam['truth']:
        w = dict(value=None, reason='HINDSIGHT', stale=False, ka=Pm, flags='', nums=None)    # M:r13_truth_label_never_at_the_fire
    else:
        R = Reading(M, fam, law, mode, P, Pm, e, fire)
        try:
            for label, text, tree in fam['vrules'].get(law, fam['rules']):                 # M:r6_rules_in_the_table_order M:r59b_a_variant_text
                x = True if tree is None else R.ev(tree, {})
                if holds(x):
                    lab = label.replace('{c}', plain(x)) if '{c}' in label else label      # M:r7_clock_in_the_label
                    if '{s}' in lab:
                        lab = lab.replace('{s}', str(R.last_s))                            # M:r7b_the_string_in_the_label
                    w = dict(value=lab, reason=None, stale=False, ka=Pm if R.ka is None else R.ka, flags=','.join(sorted(R.flags)),
                             nums=' '.join(R.nums))
                    break
        except Empty as z:
            w = dict(value=None, reason=z.reason, stale=z.stale, ka=Pm if R.ka is None else R.ka, flags='', nums=None)   # M:r5_word_empty_with_the_reason
        if w is None:
            raise ValueError('%s: no rule holds and none is else' % fam['name'])
    M['memo'][key] = w
    return w


def who_tag(fire):
    return ('MARKET', '') if fire is None else (fire['coin'], 'fid=' + fire['fid'])          # M:r52_fire_rows_keyed_by_coin_and_fid


def join(fl, tag):
    """rule 52: the flags of the rows read, then the fire row's own fid, by the l0b comma; rule 52b (edition 6): a fid= among the flags
    read that names the row's own fire is dropped (the row holds the one fid WORDS writes); one that names another fire, or any on a
    MARKET row, is refused with the row's flags (never dropped silently)"""
    xs = [x for x in (fl or '').split(',') if x]
    other = [x for x in xs if x.startswith('fid=') and x != tag]
    if other:
        raise Refused('rule 52b: a row of %s carries %s from a row it read (flags %s)' % (tag or 'MARKET', ','.join(other), fl))   # M:r52b_another_fire_refused
    fl = ','.join(x for x in xs if not x.startswith('fid='))                               # M:r52b_its_own_fid_dropped
    return ','.join(x for x in (fl, tag) if x)                                             # M:r52_fid_joined_by_the_l0b_comma


def rule_row(M, fam, i, mode, P, Pm, e=None, fire=None):
    """rule 12: one rule read alone: TRUE, FALSE, a clock, or empty with the reason where its own reading stops"""
    who, tag = who_tag(fire)
    if fam['undefined'] or (mode in ('fire', 'fire1') and fam['truth']):
        return (who, Pm, None, Pm, False, 'UNDEFINED' if fam['undefined'] else 'HINDSIGHT', tag)
    label, text, tree = fam['rules'][i]; R = Reading(M, fam, 'main', mode, P, Pm, e, fire)
    try:
        x = True if tree is None else R.ev(tree, {})
    except Empty as z:
        return (who, Pm, None, Pm if R.ka is None else R.ka, z.stale, z.reason, tag)         # M:r12_rule_row_empty_where_it_stops
    v = 'TRUE' if x is True else ('FALSE' if (x is False or x is None) else x)           # M:r12_rule_row_true_false_clock
    return (who, Pm, v, Pm if R.ka is None else R.ka, False, None, join(','.join(sorted(R.flags)), tag))


def family_rows(M, fam, mode, P, Pm, e=None, fire=None):
    """every row of one family at one moment: F, F.nums, F.nostate_off, F/<label> per rule and F.<variant>_off per variant"""
    F = fam['setting']; who, tag = who_tag(fire)
    w = word(M, fam, 'main', mode, P, Pm, e, fire); n = word(M, fam, 'nostate', mode, P, Pm, e, fire)
    row = lambda x: (who, Pm, x['value'], x['ka'], x['stale'], x['reason'], join(x['flags'], tag))
    out = {F: row(w), F + '.nostate_off': row(n),                                          # M:r5_nostate_beside
           F + '.nums': (who, Pm, w['nums'], w['ka'], w['stale'], w['reason'], tag)}       # M:r11_numbers_row
    for v in fam['variants']:
        out['%s.%s_off' % (F, v)] = row(word(M, fam, v, mode, P, Pm, e, fire))            # M:r59_each_variant_beside_switched_off
    for i, (label, text, tree) in enumerate(fam['rules']):
        out['%s/%s' % (fam['name'], label)] = rule_row(M, fam, i, mode, P, Pm, e, fire)
    return out


def codes_row(M, mode, P, Pm, e=None):
    """rule 29: the row CODES at a moment: codes() written as a list (rule 11); known_at the latest of the rows read, as_of the moment"""
    R = Reading(M, M['codes'], 'main', mode, P, Pm, e)
    try:
        v = R.codes()
    except Empty as z:
        return ('MARKET', Pm, None, Pm if R.ka is None else R.ka, z.stale, z.reason, '')      # M:r29_CODES_empty_where_the_reading_stops
    return ('MARKET', Pm, plain(v), Pm if R.ka is None else R.ka, False, None, ','.join(sorted(R.flags)))


def hindsight_rows(fam, e_us, fire=None):
    who, tag = who_tag(fire)
    rows = {fam['setting']: (who, e_us, None, e_us, False, 'HINDSIGHT', tag)}            # M:r13_at_a_fire_nothing_read
    rows[fam['setting'] + '.nums'] = rows[fam['setting'] + '.nostate_off'] = rows[fam['setting']]
    for v in fam['variants']:
        rows['%s.%s_off' % (fam['setting'], v)] = rows[fam['setting']]
    for label, text, tree in fam['rules']:
        rows['%s/%s' % (fam['name'], label)] = rows[fam['setting']]
    return rows


def r6(x):
    """an exact fraction written rounded once to 6 decimals, a half away from zero (TRUTH_PATH rule 11): the written form of a piece"""
    q, r = divmod(abs(x.numerator) * 1_000_000, x.denominator)
    q += 1 if r * 2 >= x.denominator else 0
    s = ('-' if x < 0 and q else '') + '%d.%06d' % divmod(q, 1_000_000)
    s = s.rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'


def d6(x):
    """rules 42 and 43: a value computed with 60 significant digits, rounded once to 6 decimals, a half away from zero"""
    return x.quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP) if x >= 0 else -(-x).quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)


def emp(who, P, ka, reason, stale=False):
    return (who, P, None, ka, stale, reason, '')


def quantile(vals, q):
    """rule 57: LEVELS rule 9 on the sorted values at the share q (a Fraction): x(j) + f (x(j+1) - x(j)), h = (n - 1) q, exact"""
    n = len(vals); h = (n - 1) * q; j = h.numerator // h.denominator; f = h - j
    return Fraction(vals[j]) + (f * (Fraction(vals[j + 1]) - Fraction(vals[j])) if f else 0)


def exact_cuts(sizes, min_count):
    """rule 39 (LEVELS rules 8 to 10 kept exact): (q1, q2, q3) of the sorted sizes, x(j) + f (x(j+1) - x(j)) with h = (n - 1) k / 4, as
    exact fractions, so that a value exactly at a cut falls in the lower fifth whatever the cut; FEW_VALUES under min_count"""
    n = len(sizes)
    if n < min_count or n == 0:
        return 'FEW_VALUES'                                                                # M:r39_min_count_100_FEW_VALUES
    out = []
    for k in (1, 2, 3):
        h = Fraction((n - 1) * k, 4); j = h.numerator // h.denominator; f = h - j
        out.append(Fraction(sizes[j]) + f * (Fraction(sizes[j + 1]) - Fraction(sizes[j])) if f else Fraction(sizes[j]))   # M:r39_exact_cuts
    return tuple(out)


def session_of(t_us, utc_fixed=False):
    """rule 47: the session of the fire's UTC minute (the owner's hours, 11:23Z): ASIA from Tokyo's open (00:00 UTC, no summer time), EUROPE
    from London's 08:00, US from New York's 09:30 to its 16:00, LATE after it; each range holds its start, not its end; each boundary on
    its exchange's own clock; '.utc_off' beside: the summer hours fixed in UTC"""
    u = t_us - t_us % MIN; dt = datetime.datetime.fromtimestamp(u // US, datetime.timezone.utc)   # M:r47_the_fire_minute
    y = dt.year

    def sunday(month, nth):
        d = datetime.date(y, month, 1); d += datetime.timedelta(days=(6 - d.weekday()) % 7)
        if nth > 0:
            return d + datetime.timedelta(weeks=nth - 1)
        last = datetime.date(y, month + 1, 1) - datetime.timedelta(days=1)
        return last - datetime.timedelta(days=(last.weekday() - 6) % 7)
    ts = lambda d, h: int(datetime.datetime(d.year, d.month, d.day, h, tzinfo=datetime.timezone.utc).timestamp()) * US
    uk = not utc_fixed and not (ts(sunday(3, -1), 1) <= u < ts(sunday(10, -1), 1))                # M:r47_uk_winter_from_last_sunday_october_0100
    us_ = not utc_fixed and not (ts(sunday(3, 2), 7) <= u < ts(sunday(11, 1), 6))                  # M:r47_us_winter_from_first_sunday_november_0600
    m = dt.hour * 60 + dt.minute
    eu0 = 8 * 60 if uk else 7 * 60; us0 = 14 * 60 + 30 if us_ else 13 * 60 + 30; us1 = 21 * 60 if us_ else 20 * 60   # M:r47_summer_0700_1330_2000
    return 'ASIA' if m < eu0 else 'EUROPE' if m < us0 else 'US' if m < us1 else 'LATE'          # M:r47_start_held_end_not


def period_of(D):
    """rule 48: edition 1 of the owner's PERIOD (11:30Z): LEARN 20 Jul to 19 Sep 2026, FORWARD from 20 Sep 2026; '' before 20 Jul"""
    return 'LEARN' if EDITION1_LEARN[0] <= D <= EDITION1_LEARN[1] else ('FORWARD' if D > EDITION1_LEARN[1] else '')   # M:r48_learn_forward


class Swings:
    """rules 37 and 38 (CARD_OUTCOME_V1 rules 1 to 10): the values v(k) = TRUTH_PATH S03 at e + k min, k = 1 to 240, exact; the gross
    g(k) = v(k) + fee; pay g > 0, heat g < 0, neither skipped (OPEN-2 A); the runs and the nine columns"""

    def __init__(self, P):
        self.v = [P.v(P.closes[k]) for k in range(0, 241)]                                     # M:r37_v_k_exact_at_whole_minutes
        g = [x + P.fee for x in self.v]                                                        # M:r37_gross_is_v_plus_fee
        runs, cur = [], None
        for k in range(1, 241):
            kind = 'pay' if g[k] > 0 else ('heat' if g[k] < 0 else None)                       # M:r37_pay_heat_neither
            if kind is None:
                continue                                                                       # M:r37_neither_is_skipped
            if cur is None or cur[0] != kind:
                cur = [kind, []]; runs.append(cur)                                             # M:r37_a_run_one_kind
            cur[1].append(k)
        self.runs = runs

    def col(self, sid):
        v, runs = self.v, self.runs
        pays = [r[1] for r in runs if r[0] == 'pay']; heats = [r[1] for r in runs if r[0] == 'heat']
        if sid == 'S01':
            return v[240], None                                                                # M:r38_S01_close240
        if sid == 'S02':
            return max(v[1:]), None                                                            # M:r38_S02_best_whole_minutes
        if sid == 'S03':
            return max(v[1:]) - v[240], None                                                   # M:r38_S03_giveback
        if sid == 'S04':
            return len(runs), None                                                             # M:r38_S04_runs
        if sid in ('S05', 'S06'):
            if not pays:
                return None, 'NO_PAY'                                                          # M:r38_no_pay
            best = max(v[k] for k in pays[0]); k1 = min(k for k in pays[0] if v[k] == best)
            return (best, None) if sid == 'S05' else (k1, None)                                # M:r38_S05_S06_first_pay
        if sid in ('S07', 'S08'):
            if not heats:
                return None, 'NO_HEAT'
            low = min(v[k] for r in heats for k in r); k1 = min(k for r in heats for k in r if v[k] == low)
            return (low, None) if sid == 'S07' else (k1, None)                                 # M:r38_S07_S08_deepest_heat
        if sid == 'S09':
            first = next((i for i, r in enumerate(runs) if r[0] == 'pay'), len(runs))          # M:r38_S09_no_pay_all_heats_open3_A
            hb = [k for r in runs[:first] if r[0] == 'heat' for k in r[1]]
            return (min(v[k] for k in hb), None) if hb else (None, 'NO_HEAT')                  # M:r38_S09_heat_before_first_pay
        raise KeyError(sid)


class Feed:
    """the inputs as rows (edition 4: each producer's day rows, the scales of each day, the fire rows, the planted columns) and edition 5's
    fire inputs and pieces: the fires and their sides, the TRUTH_PATH rows, the per-fire producers' rows, the populations of the 14 days
    before D; each piece computed once per fire and law (rules 31 to 45)"""

    def __init__(self, inputs, kw, need, lv):
        self.inp = inputs if inputs is not None else {}; self.kw = kw if inputs is None else None; self.need, self.lv = need, lv
        self.memo = {}

    def get(self, prod, d):
        days = self.inp.setdefault(prod, {})
        if d not in days:
            if self.kw is None:
                raise KeyError('the inputs hold no %s rows of %s' % (prod, d))
            self.build(prod, d)
        return days[d][0]

    def build(self, prod, d):
        if prod == 'A1':
            out, man = A1.day(d, **self.kw)                                                # M:p2_inputs_none_A1_day
            self.inp['A1'][d] = ({k: out[k] for k in ('S12', 'S13')}, man)
        elif prod == 'A4':
            p = L.shift(d, -1); a, b = self.get('A1', p), self.get('A1', d)
            ser = {'long': A4.Series(a['S12'] + b['S12']), 'short': A4.Series(a['S13'] + b['S13'])}
            man = ''.join(sorted(set(self.inp['A1'][p][1].splitlines(True)) | set(self.inp['A1'][d][1].splitlines(True))))
            out, man = A4.day(d, a1=(ser, man))                                            # M:p2_inputs_none_A4_day_on_A1_rows
            self.inp['A4'][d] = ({k: out[k] for k in ('S01', 'S03')}, man)
        elif prod in MODULES:
            out, man = EL.load(prod).day(d, **self.kw)          # M:p2_inputs_none_the_producer_day
            want = self.need.get(prod, set())
            self.inp[prod][d] = ({k: v for k, v in out.items() if k in want}, man)
        else:
            raise KeyError('the inputs hold no %s rows of %s (edition 5: a fire input is handed in)' % (prod, d))   # M:r46_fire_inputs_handed_in

    def row(self, prod, sid, P):
        if prod == 'WM':
            return self.wm(sid, P)                                                         # M:r42_the_market_pieces
        d = utc_day(P); r = self.get(prod, d)[sid][(P - RD.day_start_us(d)) // MIN]
        assert r[1] == P, 'input rows out of order'
        return r

    def fire_row(self, prod, sid):
        if prod == 'WM':
            return self.wm(sid, self.m_r)                                   # M:r42_a_market_piece_has_no_fire_second_form
        at = self.inp['at'][prod][0]
        return at[sid + '.fire_second_off'] if sid + '.fire_second_off' in at else at[sid]   # M:r18_windows_ending_at_e

    def scale(self, key, d):
        days = self.inp.setdefault('LEVELS', {})
        if d in days and key in days[d][0]:
            return days[d][0][key]
        if self.kw is None:
            raise KeyError('the inputs hold no scale %s of %s' % (key, d))
        sc, man = scales(self, d, key.split('.', 1)[0])                                   # M:p2_inputs_none_the_scale_read
        old = days.get(d, ({}, ''))
        days[d] = (dict(old[0], **sc), old[1] + man)
        return days[d][0][key]

    def col(self, name, P):
        return self.inp['COLS'][name][P]

    # ---- edition 5: the fires (rules 31 and 46) ----
    def fires(self, d):
        """the FIRES of day d: (has, [fire]) in time order (then the list's order); a fire dict(fid, coin, t, tt, raw, day, side, up,
        side_row, up_row); side and up are SIDE S01 and S02 of the fire (prod_SIDE_v1, by fid)"""
        k = ('fires', d)
        if k in self.memo:
            return self.memo[k]
        box = self.get('FIRES', d); sd = self.get('SIDE', d)
        s1 = {r[0]: r for r in sd['S01']}; s2 = {r[0]: r for r in sd['S02']}
        out = []
        for i, f in enumerate(box['fires']):
            g = dict(f, day=d, i=i, side_row=s1[f['fid']], up_row=s2[f['fid']])               # M:r31_side_and_up_from_SIDE_by_fid
            g['side'] = g['side_row'][2]; g['up'] = g['up_row'][2]
            out.append(g)
        out.sort(key=lambda g: (g['t'], g['i']))                                           # M:r31_fires_in_time_order
        self.memo[k] = (bool(box['has']), out)
        return self.memo[k]

    def fire_at(self, e_us, coin, fid=None):
        has, fs = self.fires(utc_day(e_us))
        hit = [f for f in fs if f['fid'] == fid] if fid else [f for f in fs if f['coin'] == coin and f['t'] == e_us]
        return hit[0] if hit else None                                                     # M:r52_the_fire_named_or_at_e

    def span(self, a_us, b_us, R):
        """the fires with t in (a, b] over every day the span touches; a day with no engine file stops the reading NO_FILE (rule 34)"""
        out = []; d = utc_day(a_us + 1)
        while d <= utc_day(b_us):
            has, fs = self.fires(d)
            if not has:
                R.saw(RD.day_start_us(d)); raise Empty('NO_FILE')                          # M:r34_a_day_without_its_list_NO_FILE
            out += [f for f in fs if a_us < f['t'] <= b_us]
            d = L.shift(d, 1)
        return out

    def path(self, g):
        r = self.get('TP', g['day'])['S03'][g['fid']]                                       # M:r33_the_fade_path_TRUTH_PATH_S03
        return r

    def entry(self, g):
        return self.get('TP', g['day'])['S01'][g['fid']]                                   # M:r33_the_entry_TRUTH_PATH_S01

    def top(self, coin, u):
        return self.get('CL', utc_day(u)).get(coin, {}).get(u)                             # M:r33b_the_top_C13_S05_of_its_coin_at_m0

    def left(self, R, ka, reason, stale):
        """rule 33b: a fade left out, counted, its reason the first one's, known at the row that left it out"""
        R.saw(ka); R.left = getattr(R, 'left', 0) + 1; R.why = getattr(R, 'why', None) or (reason, stale)   # M:r33b_left_out_and_counted
        return None

    def value_at(self, g, t, R):
        """rule 33 (edition 8): the fade value of fire g at t, read at m0 (t's last full minute end). Closed (e + 14,400 s <= t): its close
        at 240 (TRUTH_PATH S03), known at e + 14,400 s; an empty path left out, known at the path row's own known_at (e + 14,400 s, never e).
        Open: its path is never read; entered at or after m0: its entry, -0.09, known at e; entered before m0: from the top of book in force
        at m0 (C13 S05 of its coin at m0) against its entry (TRUTH_PATH S01): side x (mid - entry) / entry x 100 - 0.09, known at the later of
        the C13 row's known_at and e; an empty entry, side or top (or no C13 row: NO_FILE) leaves it out (rule 33b), known at that row's
        known_at (a missing row at m0)"""
        if g['t'] + BOOK_US <= t:                                                          # M:r33a_closed_once_e_plus_14400_at_or_before_t
            r = self.path(g)
            if r[2] is None:
                return self.left(R, r[3], r[5], r[4])                                      # M:r33b_an_empty_path_known_at_its_own_known_at
            R.saw(g['t'] + 240 * MIN, r[6])                                                # M:r33a_the_close_known_at_e_plus_240_min
            P = r[2]
            return P.v(P.closes[240])                                                      # M:r33a_the_close_at_240
        m0 = t - (t - RD.day_start_us(utc_day(t))) % MIN                                   # M:r33_m0_the_last_full_minute_end_of_t
        en = self.entry(g)
        if en[2] is None:
            return self.left(R, en[3], en[5], en[4])                                       # M:r33b_an_empty_entry_left_out
        if g['t'] >= m0:
            R.saw(en[3], en[6])
            return -FEE                                                                    # M:r33c_entered_at_or_after_m0_its_entry
        sg = SIGN.get(g['side'])
        if sg is None:
            sr = g['side_row']
            return self.left(R, sr[3], sr[5], sr[4])                                       # M:r33b_an_empty_side_left_out
        tp = self.top(g['coin'], m0)
        tp = tp if tp is None else as_number(tp)                                           # M:r28_the_top_read_as_a_number
        if tp is None:
            return self.left(R, m0, 'NO_FILE', False)                                      # M:r33b_no_C13_row_at_m0_NO_FILE
        if tp[2] is None:
            return self.left(R, tp[3], tp[5], tp[4])                                       # M:r33b_an_empty_top_left_out
        R.saw(en[3], en[6]); R.saw(tp[3], tp[6])                                           # M:r33b_known_at_the_later_of_the_C13_row_and_e
        mid, ent = Fraction(as_number(tp)[2]), Fraction(en[2])
        return sg * (mid - ent) / ent * 100 - FEE                                          # M:r33b_side_mid_against_the_entry_less_the_fee

    def book(self, f, sid, law, R):
        """rules 34 to 36 and 44: the BOOK columns of fire f at its t (WB S01 to S23), the fire never in its own book"""
        t = f['t']
        if sid in ('S01', 'S02'):
            gs = [g for g in self.span(t - BOOK_US, t, R) if g['fid'] != f['fid'] and g['t'] < t]   # M:r34_entered_before_the_fire_open_at_t
            if sid == 'S01':
                return len(gs)                                                             # M:r34_ff_open_n
            vals = self.valued(gs, t, R)
            return Fraction(sum(1 for x in vals if x > 0), len(vals))                      # M:r34_share_above_0_of_the_valued
        if sid == 'S03':
            return self.streak(f, law, R)
        if sid in ('S16', 'S17'):
            w = '1d' if sid == 'S16' else '7d'
            lo, sh = self.result(f, 'LONG', w, law, R), self.result(f, 'SHORT', w, law, R)
            if lo[0] == 0 or sh[0] == 0:
                raise Empty('NO_FADE')                                                     # M:r36_gap_empty_when_a_side_has_none
            return self.mean(lo, R) - self.mean(sh, R)                                     # M:r36_gap_long_mean_less_short_mean
        n = int(sid[1:])
        if 4 <= n <= 15:
            side = 'LONG' if n <= 9 else 'SHORT'; w = ('4h', '1d', '7d')[((n - 4) % 6) // 2]
            res = self.result(f, side, w, law, R)
            return res[0] if n % 2 == 0 else self.mean(res, R)                             # M:r36_res_n_and_mean
        side = 'LONG' if n <= 20 else 'SHORT'; which = (n - 18) % 3
        gs = [g for g in self.span(t - BOOK_US, t, R) if g['fid'] != f['fid'] and g['side'] == side]   # M:r35_side_fires_open_at_t
        if which == 0:
            return len(gs)                                                                 # M:r35_open_S_n
        vals = self.valued(gs, t, R)
        return sum(vals) / len(vals) if which == 1 else Fraction(sum(1 for x in vals if x > 0), len(vals))   # M:r35_mean_and_green_share_of_the_valued

    def result(self, f, side, w, law, R):
        """rule 36 (O8 A): the side fires entered in (t - W, t], each at its BOOK value at t (open its current value, closed its close at
        240), the fire never in its own book; '.closed_off' beside (O8 B): closed fades only"""
        t = f['t']; gs = [g for g in self.span(t - RES_W[w], t, R) if g['fid'] != f['fid'] and g['side'] == side]   # M:r36_entered_in_t_less_W_to_t
        if law == 'closed':
            gs = [g for g in gs if g['t'] + BOOK_US <= t]                                 # M:r36_closed_variant
        return (len(gs), gs, t)

    def mean(self, res, R):
        n, gs, t = res
        vals = self.valued(gs, t, R)
        return sum(vals) / len(vals)                                                       # M:r36_mean_exact_of_the_valued

    def valued(self, gs, t, R):
        """rule 33b: the values at t of the fires gs; a fire whose path is empty is left out and counted (the flag PATH_LEFT_OUT:<n>, as
        QC rule 3 and LEVELS rule 5 leave out an empty value); no fire: NO_FADE; every fire without a value: the first one's reason"""
        if not gs:
            raise Empty('NO_FADE')                                                         # M:r33b_no_fire_NO_FADE
        R.left, R.why = 0, None
        vals = [x for x in (self.value_at(g, t, R) for g in gs) if x is not None]
        if R.left:
            R.saw(t, 'PATH_LEFT_OUT:%d' % R.left)                                          # M:r33b_the_count_left_out_flagged
        if not vals:
            raise Empty(R.why[0], R.why[1])                                                # M:r33b_none_valued_the_first_reason
        return vals

    def streak(self, f, law, R):
        """rule 44 (O5 A): every coin's fades closed by t, in the order they closed (then the fid): the count of the latest ones in a row
        whose result (the close at 240) is below 0; '.touch_off' beside (O5 B): failed = the path reached -1.5 within its 240 minutes.
        The walk goes back day by day from D to D-7: a day it reaches with no engine file stops it NO_FILE; reaching the start of D-7
        without a fade that did not fail gives NOT_FILLED"""
        t = f['t']; n = 0; d = f['day']
        for back in range(0, 8):
            has, fs = self.fires(d)
            if not has:
                R.saw(RD.day_start_us(d)); raise Empty('NO_FILE')                          # M:r44_a_day_reached_without_its_list
            gs = [g for g in fs if g['fid'] != f['fid'] and g['t'] + BOOK_US <= t]         # M:r44_closed_by_t
            gs.sort(key=lambda g: (g['t'], g['fid']))                                      # M:r44_in_the_order_they_closed
            for g in reversed(gs):
                if law == 'touch':
                    r = self.path(g)
                    if r[2] is None:
                        R.saw(r[3]); continue                                              # M:r44_a_fade_without_a_path_left_out_known_at_e_plus_W
                    R.saw(g['t'] + BOOK_US, r[6]); failed = r[2].v(r[2].lo_q[-1]) <= Fraction(-3, 2)   # M:r44_touch_variant_reached_minus_1_5
                else:
                    x = self.value_at(g, t, R)
                    if x is None:
                        continue                                                           # M:r44_a_fade_without_a_path_left_out
                    failed = x < 0                                                         # M:r44_failed_result_below_0
                if not failed:
                    return n                                                               # M:r44_the_run_ends_at_a_fade_that_did_not_fail
                n += 1
            d = L.shift(d, -1)
        R.saw(RD.day_start_us(L.shift(f['day'], -7))); raise Empty('NOT_FILLED')          # M:r44_walk_reached_D_minus_7

    def swings(self, f, sid, R):
        r = self.path(f)
        if r[2] is None:
            R.saw(r[3]); raise Empty(r[5], r[4])                                            # M:r37_an_empty_path_empties_every_column
        k = ('swings', f['fid'])
        if k not in self.memo:
            self.memo[k] = Swings(r[2])
        v, why = self.memo[k].col(sid)
        R.saw(f['t'] + BOOK_US, r[6])                                                      # M:r38_known_at_e_plus_240_min
        if v is None:
            raise Empty(why)
        return v

    def wf(self, f, sid, law, R):
        """rules 47 to 49: the facts of the fire: session, period, trigger_type, l1.regime_v2, filled, g_r60_sig, flow.ret_60s"""
        R.saw(f['t'])
        if sid == 'S01':
            return session_of(f['t'], law == 'utc')                                        # M:r47_session
        if sid == 'S02':
            return period_of(f['day'])                                                     # M:r48_period
        if sid == 'S03':
            return f['tt']                                                                 # M:r49_trigger_type_as_written
        if sid in ('S04', 'S07'):
            key = 'ret_60s' if sid == 'S07' else {'flow': 'flow_regime', 'l15': 'l15_state'}.get(law, 'regime_v2')   # M:r49_trend_l1_regime_v2_flow_l15_beside
            x = (f.get('raw') or {}).get(key)
            if x is None:
                raise Empty('NO_FIELD')                                                    # M:r49_no_such_block_NO_FIELD
            return Decimal(repr(x)) if sid == 'S07' else str(x)
        if sid == 'S05':
            return '0' if L.shift(f['day'], -L.WIN) < L.FIRST_DAY else '1'                 # M:r48_filled_LEVELS_rule_2
        if sid == 'S06':
            raise Empty('NOT_DEFINED')                                                     # M:r49_g_r60_sig_not_defined
        raise KeyError(sid)

    # ---- edition 5: a piece or a per-fire producer row of fire f (rules 32, 46) ----
    PIECE_LAWS = {'WB': ('closed', 'touch'), 'WF': ('utc', 'flow', 'l15'), 'WS': ()}

    def fire_col(self, prod, sid, f, law='main'):
        """the row (coin, t, value or None, known_at, stale, reason, flags) of fire f for a per-fire name (rule 46): a piece computed
        here once per fire and law, or the per-fire producer's row by fid ('.present_off' rows for the law present)"""
        if prod == 'SIDE':
            return f['side_row'] if sid == 'S01' else f['up_row']                          # M:r31_side_up_rows_of_SIDE
        if prod in ('Y3', 'Y2', 'C1F', 'LV7', 'TN'):
            rows = self.get(prod, f['day']); key = sid + '.present_off' if (law == 'present' and prod == 'Y3') else sid   # M:r45_present_variant_rows
            r = rows[key].get(f['fid'])
            return r if r is not None else emp(f['coin'], f['t'], f['t'], 'NO_FIRE')       # M:r46_no_row_for_the_fire_NO_FIRE
        plaw = law if law in self.PIECE_LAWS.get(prod, ()) else 'main'
        k = ('piece', prod, sid, f['fid'], plaw)
        if k not in self.memo:
            C = _Col()
            try:
                if prod == 'WB':
                    v = self.book(f, sid, plaw, C)
                elif prod == 'WS':
                    v = self.swings(f, sid, C)
                else:
                    v = self.wf(f, sid, plaw, C)
                self.memo[k] = (v, None, False, C.ka, ','.join(sorted(C.flags)))
            except Empty as z:
                self.memo[k] = (None, z.reason, z.stale, C.ka, '')                          # M:r32_a_piece_empty_with_its_reason
        v, rs, st, ka, fl = self.memo[k]
        return (f['coin'], f['t'], v, f['t'] if ka is None else ka, st, rs, fl)

    # ---- edition 5: the market pieces at a minute end (rules 42 and 43) ----
    def wm(self, sid, P, law='main'):
        k = ('wm', sid, P, law if sid == 'S04' else 'main')
        if k in self.memo:
            return self.memo[k]
        C = _Col()
        try:
            if sid in MKT_N:
                acc = Decimal(1)
                for j in range(MKT_N[sid]):                                                # M:r42_the_value_at_u_and_every_15_min_before
                    r = as_number(self.row('C1', 'S16', P - j * 15 * MIN)); C.saw(r[3], r[6])
                    if r[2] is None:
                        raise Empty(r[5], r[4])                                            # M:r42_empty_when_any_is_empty
                    acc = CTX.multiply(acc, CTX.add(Decimal(1), CTX.divide(r[2], Decimal(100))))   # M:r42_product_of_1_plus_S16_over_100
                v = d6(CTX.multiply(CTX.subtract(acc, Decimal(1)), Decimal(100)))          # M:r42_less_1_times_100_six_decimals
            else:
                x = as_number(self.row('C7', 'S06', P)); C.saw(x[3], x[6])
                if x[2] is None:
                    raise Empty(x[5], x[4])                                                # M:r43_the_minute_value_empty
                med = self.norm(P, law, C)
                if med == 0:
                    raise Empty('BAD_INPUT')                                               # M:r43_a_norm_of_0_is_no_number
                v = d6(CTX.divide(x[2], med))                                              # M:r43_C7_S06_over_its_7_day_median
            self.memo[k] = ('MARKET', P, v, P if C.ka is None else C.ka, False, None, ','.join(sorted(C.flags)))
        except Empty as z:
            self.memo[k] = ('MARKET', P, None, P if C.ka is None else C.ka, z.stale, z.reason, '')
        return self.memo[k]

    def norm(self, P, law, C):
        """rule 43 (O7 A): the median of C7 S06 over the 10,080 minute ends of the 7 days before D (known at D's 00:00); '.firenorm_off'
        beside (O7 B): over the 10,080 minute ends before P; empty FEW_VALUES when fewer than 5,040 hold a value"""
        D = utc_day(P); d0 = RD.day_start_us(D)
        key = ('norm', D) if law != 'firenorm' else ('norm', P)
        if key not in self.memo:
            ends = [d0 - j * MIN for j in range(1, MOVE_N + 1)] if law != 'firenorm' else [P - j * MIN for j in range(1, MOVE_N + 1)]   # M:r43_the_10080_minute_ends
            rows = [as_number(self.row('C7', 'S06', u)) for u in ends]
            vals = sorted(r[2] for r in rows if r[2] is not None); ka = max(r[3] for r in rows)
            if len(vals) < MOVE_MIN:
                self.memo[key] = ('FEW_VALUES', None, ka)                                  # M:r43_fewer_than_5040_FEW_VALUES
            else:
                n = len(vals); m = vals[n // 2] if n % 2 else CTX.divide(CTX.add(vals[n // 2 - 1], vals[n // 2]), Decimal(2))   # M:r43_the_median
                self.memo[key] = (None, m, ka)
        rs, m, ka = self.memo[key]
        C.saw(ka)
        if rs:
            raise Empty(rs)
        return m

    # ---- edition 5: the populations of the 14 days before D (rules 39 to 41) and the percent levels (rules 55 to 58) ----
    def pop_days(self, D):
        return [L.shift(D, -k) for k in range(POP_DAYS, 0, -1)]                            # M:r39_the_14_days_before_D

    def pop_cuts(self, col, side, D, law):
        """rule 39 (CARD_QC_V1 rules 1 to 8, Q the same on the OUTCOME columns, O3 A): the cuts of column col among the fires of side
        (None: every fire) of the 14 days before D, LEVELS rules 7 to 9, min_count 100; '.learn_off' beside (O3 B): the learning fires
        only (PERIOD LEARN); NOT_FILLED when D-14 is before the record (LEVELS rule 2)"""
        k = ('pop', col, side, D, law == 'learn')
        if k not in self.memo:
            d0 = RD.day_start_us(D); cka = d0
            if L.shift(D, -POP_DAYS) < L.FIRST_DAY:
                self.memo[k] = ('NOT_FILLED', d0)                                          # M:r39_not_filled_before_the_record
            else:
                sizes = []
                for d in self.pop_days(D):
                    pop = self.get('POP', d)
                    for fr in pop['fires']:
                        if (side is not None and fr['side'] != side) or (law == 'learn' and fr['period'] != 'LEARN'):
                            continue                                                       # M:r39_same_side_fires M:r40_learning_fires_variant
                        r = pop['cols'][col].get(fr['fid'])
                        if r is not None and r[2] is not None:
                            sizes.append(abs(r[2])); cka = max(cka, r[3])                  # M:r39_an_empty_value_left_out M:r39_cuts_known_when_their_last_value_is
                self.memo[k] = (exact_cuts(sorted(sizes), POP_MIN_FIRES), cka)            # M:r39_LEVELS_cuts_min_count_100
        return self.memo[k]

    def level(self, fl, D, law):
        """rules 55 to 58: the level of a percent floor (a PERCENT dial, or a RESTORED dial's rule under '.pct_off') on D: the rule
        (TOP n: the 1 - n share of the values; ABS-TOP n: of the sizes; BOTTOM n: the n share of the values; LEVELS rule 9's interpolation)
        on the 14 days before D: the minute ends of its measure (min_count 2,016) or the fires (both sides, min_count 100); known at D's
        00:00; empty FEW_VALUES or NOT_FILLED"""
        k = ('level', fl['name'], D)
        d0 = RD.day_start_us(D)
        if k not in self.memo:
            how, p = fl['pct'][0], Fraction(int(fl['pct'][1]), 100)
            if L.shift(D, -POP_DAYS) < L.FIRST_DAY:
                self.memo[k] = emp('MARKET', d0, d0, 'NOT_FILLED')                         # M:r55_not_filled_before_the_record
            else:
                prod, sid = fl['pop']; vals = []; ka = d0
                for d in self.pop_days(D):
                    if fl['base'] == 'minutes':
                        vals += [r[2] for r in (as_number(x) for x in self.get(prod, d)[sid]) if r[2] is not None]   # M:r55_the_minute_ends_of_the_measure
                    else:
                        pop = self.get('POP', d); col = pop['cols'][prod + '.' + sid]
                        got = [col[fr['fid']] for fr in pop['fires'] if fr['fid'] in col and col[fr['fid']][2] is not None]   # M:r55_every_fire_both_sides
                        vals += [r[2] for r in got]; ka = max([ka] + [r[3] for r in got])
                need = POP_MIN_MINUTES if fl['base'] == 'minutes' else POP_MIN_FIRES
                if len(vals) < need:
                    self.memo[k] = emp('MARKET', d0, d0, 'FEW_VALUES')                     # M:r55_too_few_FEW_VALUES
                else:
                    if how == 'ABS-TOP':
                        lv = quantile(sorted(abs(x) for x in vals), 1 - p)                 # M:r57_abs_top_the_sizes
                    elif how == 'TOP':
                        lv = quantile(sorted(vals), 1 - p)                                 # M:r57_top_the_values
                    else:
                        lv = quantile(sorted(vals), p)                                     # M:r57_bottom_the_values
                    self.memo[k] = ('MARKET', d0, lv, ka, False, None, '')                 # M:r58_known_at_00_00_of_D_or_its_last_value
        return self.memo[k]


class _Col:
    """the known_at and flags of the rows a piece read (rule 20)"""

    def __init__(self):
        self.ka, self.flags = None, set()

    def saw(self, ka, flags=''):
        self.ka = ka if self.ka is None or ka > self.ka else self.ka
        self.flags.update(x for x in (flags or '').split(',') if x)


class _Src:
    """a LEVELS source over the feed's day rows of one producer (summary(d), as LEVELS's sources give it); who: the who of each setting"""

    def __init__(self, feed, prod, sids):
        self.feed, self.prod, self.sids, self.who = feed, prod, sids, {}

    def summary(self, d):
        rows = self.feed.get(self.prod, d); out = {}
        for sid in self.sids:
            out[sid] = L.summarize([as_number(r) for r in rows[sid]])                     # M:r28_the_scale_reads_numbers
            self.who.update({sid: w for w in out[sid]})
        return out, self.feed.inp[self.prod][d][1]

    def has_fires(self, s):
        return False                                                                       # M:r24_no_fires_source_here


def scales(feed, d, prod, first_day=L.FIRST_DAY):
    """the scales of day d of producer prod's settings through LEVELS edition 2's own functions (levels_of, lv_for) on each setting's
    LEVELS row (rule 24): {'<P>.<S>': (cuts, few_off cuts, min_count_off cuts, counts, known_at)}"""
    rows = feed.lv.get(prod, {}); sids = sorted(rows); src = _Src(feed, prod, sids)
    lv, filled, lines = L.levels_of(d, src, None, [rows[s] for s in sids], first_day, (L.WIN,))   # M:r24_the_14_days_before
    out = {'%s.%s' % (prod, s): L.lv_for(lv, filled, rows[s], src.who.get(s, 'MARKET'), ('w', L.WIN)) for s in sids}
    return out, L._manifest([lines])


TN_SETTINGS = os.path.join(REG, 'SETTINGS_TRUTH_NET_V1.tsv')
TN_PLANS = [(s['setting'], s['old_names']) for s in read_tsv(TN_SETTINGS)]               # M:r30_the_80_plans_named_as_their_settings
POP_COLS = ('WB.S02', 'WB.S16', 'WB.S17') + tuple('WS.S%02d' % k for k in range(1, 10)) + ('WD.S01', 'WD.S01.sum', 'Y3.S24', 'Y3.S25', 'Y2.S10', 'C1F.S25')


def machine(tables, dials, planted, inputs, kw, families=None, measures_path=None):        # M:r22_no_clock_no_randomness_no_file_written
    fams = load(tables, dials, planted, measures_path)                                     # M:r21_changed_rule_or_floor_refused
    need, lv = {}, {}
    for f in fams:
        for n, (p, s) in f['meas'].items():
            need.setdefault(p, set()).add(s)
            if n in f['lrows'] and not f['lrows'][n].get('ready'):
                lv.setdefault(p, {})[s] = f['lrows'][n]
    cd = next((f['codes'] for f in fams), None)
    if cd is not None:
        for n, (p, s) in cd['meas'].items():                                               # M:r29_the_CODES_names_read_as_inputs
            need.setdefault(p, set()).add(s)
            if n in cd['lrows']:
                lv.setdefault(p, {})[s] = cd['lrows'][n]
    order = [f for f in fams if families is None or f['name'] in families]                # M:r25_the_families_computed
    return dict(fams={f['name']: f for f in fams}, order=order, feed=Feed(inputs, kw, need, lv), memo={}, tables=tables or {},
                dials=dials or {}, measures=measures_path or MEASURES, codes=cd,
                codes_on=cd is not None and (families is None or 'CODES' in families))   # M:r25_CODES_computed_when_named


def manifest(M):
    lines = set()
    for prod, days in M['feed'].inp.items():
        if prod != 'COLS':
            for k, (rows, man) in days.items():
                lines |= {l for l in man.splitlines() if l.strip()}
    for t in sorted({f.get('table') for f in M['order'] if f['name'] != 'PLANTED'} | {'E1_LABELS_V2.tsv', 'E1_WHY_LABELS_V1.tsv'}):
        for p in (dict(TABLES, **M['tables'])[t], dict(DIALS_OF, **M['dials'])[t]):
            lines.add('%s@%s' % (os.path.basename(p), ST.sha16(p)))                       # M:p2_source_tables_and_dials
    lines.add('%s@%s' % (os.path.basename(M['measures']), ST.sha16(M['measures'])))     # M:p2_source_the_measures_table
    if any(f['name'] == 'BESTPLAN' for f in M['order']):
        lines.add('%s@%s' % (os.path.basename(TN_SETTINGS), ST.sha16(TN_SETTINGS)))       # M:r30_source_the_plans_settings
    return ''.join(l + '\n' for l in sorted(lines))


def _kw(store, packs, forensics, workers, expected):
    return dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)


def fire_part(M, D, out):
    """rule 52: every fire family at every fire of D: a word at P = m0, as of the fire's t; a truth label as of e + 240 min"""
    fams = [f for f in M['order'] if f['scope'] == 'fire']
    if not fams:
        return
    d0 = RD.day_start_us(D); has, fs = M['feed'].fires(D)
    for f in fs:
        m0 = f['t'] - (f['t'] - d0) % MIN                                                  # M:r52_m0_the_last_full_minute
        for fam in fams:
            if fam['truth']:
                rows = family_rows(M, fam, 'firetruth', m0, f['t'] + LAST_CLOCK_US, f['t'], f)   # M:r52_truth_label_at_e_plus_240
            else:
                rows = family_rows(M, fam, 'fire1', m0, f['t'], f['t'], f)                 # M:r52_word_at_the_fire_t
            for n, r in rows.items():
                out.setdefault(n, []).append(r)


def day(D, inputs=None, planted=None, tables=None, dials=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None,
        families=None, measures=None):
    """every market family at the 1,440 minute ends of D and every fire family at every fire of D: ({name: [row]}, manifest text)"""
    M = machine(tables, dials, planted, inputs, _kw(store, packs, forensics, workers, expected), families, measures)
    d0 = RD.day_start_us(D); out = {}
    mk = [f for f in M['order'] if f['scope'] != 'fire']
    for k in range(1440):                                                                  # M:r17_day_1440_minute_ends
        P = d0 + k * MIN
        for fam in mk:
            if fam['truth']:
                rows = family_rows(M, fam, 'truth', P, P + LAST_CLOCK_US, P)               # M:r17_truth_label_fire_at_m_seen_at_m_plus_240
            else:
                rows = family_rows(M, fam, 'minute', P, P)                                 # M:r17_word_at_m
            for n, r in rows.items():
                out.setdefault(n, []).append(r)
        if M['codes_on']:
            out.setdefault(M['codes']['setting'], []).append(codes_row(M, 'minute', P, P))   # M:r29_CODES_at_each_minute_end
    fire_part(M, D, out)
    return out, manifest(M)


def at(e_us, coin=None, inputs=None, planted=None, tables=None, dials=None, store=None, packs=None, forensics=PT.FOR, workers=1,
       expected=None, families=None, measures=None, fid=None):
    """the read at the moment e: ({name: row}, manifest): the market's words whatever coin is named (edition 4), and the fire families of
    the fire named by fid, else the coin's fire at e exactly (rule 52): the same function as day(); a truth label empty HINDSIGHT"""
    kw = _kw(store, packs, forensics, workers, expected); M = machine(tables, dials, planted, inputs, kw, families, measures)
    D = utc_day(e_us); d0 = RD.day_start_us(D); m_r = e_us - (e_us - d0) % MIN           # M:r18_last_full_minute
    f = M['feed']; f.m_r = m_r
    mk = [x for x in M['order'] if x['scope'] != 'fire']
    if 'at' not in f.inp and inputs is None:
        prods = {p for fam in mk if not fam['truth'] for p, s in fam['meas'].values()}
        prods |= {p for p, s in M['codes']['meas'].values()} if M['codes_on'] else set()   # M:r29_CODES_producers_at_a_fire
        f.inp['at'] = {}
        if prods & {'A1', 'A4'}:
            p = L.shift(D, -1); a, b = f.get('A1', p), f.get('A1', D)
            ser = {'long': A4.Series(a['S12'] + b['S12']), 'short': A4.Series(a['S13'] + b['S13'])}
            f.inp['at'].update({'A1': A1.at(e_us, coin=None, **kw), 'A4': A4.at(e_us, coin=None, a1=(ser, ''), **kw)})   # M:p2_inputs_none_at_rows
        for p in sorted(prods - {'A1', 'A4'} - set(PIECES)):
            f.inp['at'][p] = EL.load(p).at(e_us, coin=None, **kw)  # M:p2_inputs_none_the_producer_at
    out = {}
    for fam in mk:
        if fam['truth']:
            out.update(hindsight_rows(fam, e_us)); continue                               # M:r13_truth_label_empty_HINDSIGHT
        out.update(family_rows(M, fam, 'minute', m_r, m_r))                               # M:r18_same_rows_as_day
        w = word(M, fam, 'main', 'fire', m_r, e_us, e_us)
        out[fam['setting'] + '.fire_second_off'] = ('MARKET', e_us, w['value'], w['ka'], w['stale'], w['reason'], w['flags'])   # M:r18_fire_second_beside
    if M['codes_on']:
        out[M['codes']['setting']] = codes_row(M, 'minute', m_r, m_r)                       # M:r29_CODES_at_the_last_full_minute
        out[M['codes']['setting'] + '.fire_second_off'] = codes_row(M, 'fire', m_r, e_us, e_us)   # M:r29_CODES_fire_second_beside
    fams = [x for x in M['order'] if x['scope'] == 'fire']
    if fams:
        fr = f.fire_at(e_us, coin, fid)
        for fam in fams:
            if fr is None:
                out[fam['setting']] = (coin or 'MARKET', e_us, None, e_us, False, 'NO_FIRE', '')   # M:r52_no_fire_at_e
            elif fam['truth']:
                out.update(hindsight_rows(fam, fr['t'], fr))                              # M:r52_a_fire_truth_label_HINDSIGHT
            else:
                out.update(family_rows(M, fam, 'fire1', fr['t'] - (fr['t'] - d0) % MIN, fr['t'], fr['t'], fr))   # M:r52_the_same_function_as_day
    return out, manifest(M)


def truth(e0_us, P_us=None, inputs=None, planted=None, tables=None, dials=None, store=None, packs=None, forensics=PT.FOR, workers=1,
          expected=None, families=None, measures=None):
    """every market truth label of the fire e0 evaluated at P (m0 + 240 min when not given): ({name: row}, manifest)"""
    M = machine(tables, dials, planted, inputs, _kw(store, packs, forensics, workers, expected), families, measures)
    D = utc_day(e0_us); d0 = RD.day_start_us(D); m0 = e0_us - (e0_us - d0) % MIN          # M:r14_m0_the_last_full_minute
    P = m0 + LAST_CLOCK_US if P_us is None else P_us
    if P < e0_us:
        raise ValueError('truth(): the moment is before the fire')                        # M:r19_P_before_e0_refused
    out = {}
    for fam in M['order']:
        if fam['truth'] and fam['scope'] != 'fire':
            out.update(family_rows(M, fam, 'truth', m0, P, e0_us))
    return out, manifest(M)


def columns(D, inputs, planted=None, tables=None, dials=None, measures=None):
    """rule 41: the per-fire values of the population columns of D (what the QC, Q, drift and percent cuts of the 14 days after D read),
    through the same functions as day(): ({'fires': [dict(fid, side, period)], 'cols': {column: {fid: row}}}, manifest)"""
    M = machine(tables, dials, planted, inputs, None, None, measures); F = M['feed']; d0 = RD.day_start_us(D)
    has, fs = F.fires(D); cols = {c: {} for c in POP_COLS}; pb = M['fams'].get('PATH-BTC')
    for f in fs:
        m0 = f['t'] - (f['t'] - d0) % MIN
        for c in POP_COLS:
            prod, sid = c.split('.', 1)
            if prod in ('Y3', 'Y2', 'C1F') and prod not in F.inp:
                continue                                                                   # M:r41_a_column_whose_producer_is_not_given
            if prod == 'WD':
                R = Reading(M, pb, 'main', 'firetruth', m0, f['t'] + LAST_CLOCK_US, f['t'], f)
                try:
                    cols[c][f['fid']] = R.drift_row(240, 'BTC direction', 'sum' if sid.endswith('.sum') else 'main')   # M:r41_drift_and_its_sum
                except Empty as z:
                    cols[c][f['fid']] = (f['coin'], f['t'], None, f['t'] if R.ka is None else R.ka, z.stale, z.reason, '')
            else:
                cols[c][f['fid']] = F.fire_col(prod, sid, f)                              # M:r41_the_same_pieces_as_day
    box = dict(fires=[dict(fid=f['fid'], side=f['side'], period=period_of(D)) for f in fs], cols={c: v for c, v in cols.items() if v or c[:2] in ('WB', 'WS', 'WD')})
    return box, manifest(M)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (CARD_WORDS part 2) through A1's stamper; source = the manifest of the inputs, tables and dials"""
    src = [('SOURCE_WORDS_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in (fl or '').split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]

