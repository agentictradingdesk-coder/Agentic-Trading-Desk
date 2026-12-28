#!/usr/bin/env python3
"""words_rules_l05_v3.py (L05 for the JUDGE, 8 Oct 2026; registers/ARCH_LAYER05_V5.md C6 THE RULES MODULE; the JUDGE 14:46:52Z (18) N10
'ONE DEFINITION, TWO MOMENTS', 15:12:58Z (B) the fifth, 15:44:55Z (1) THE PERCENT FLOORS and (2) THE TWO TEXTS, 15:47:47Z, 15:54:29Z (b)
to (d), 16:01:31Z (1) THE MIRROR, 16:05:01Z, 16:09:16Z (1) TREND-LEG; LAYERS 15:50:39Z). PAPER F258.
v3 = v2 48877150f1151dba with: (1) THE RULED TEXTS (the owner's mirror ruling, the JUDGE 16:01:31Z (1)): registers/WORDS_RULED_TEXTS_V1.tsv
(sha16 pinned; family, label, the table's text, the ruled text, the ruling) is read and each of its rows of a family written here
replaces that row's text of E1_LABELS_V2.tsv (WORDS rule 56: a ruled text read instead), the table's text first checked equal to the
register's (else refused): BOOKS THICK-BOOKS, ALTS ALTS-LAGGING, FLOW FORCED, POSITIONING CROWDED-SHORTS; its BTC and EXTREME rows are
for LAYERS' layer 0 WORDS edition (both read the one register); (2) FLOW and POSITIONING are WRITTEN (their texts ruled): FLOW reads
taker (B1 S12) and whale_net (B1 S15) on D's LEVELS rows E1.taker and E1.whale_net, and g('BTC direction') (btc_15m to btc_day = C1
S16 to S21 of BTC, D's FIFTHS rows of BTC); POSITIONING reads funding_z (E1 S07, LEVELS E1.funding_z) and is empty with its input's
reason while E1 S07 is empty (until E1's fix); taker_low and taker_high are D's c1 and c4 (unsigned), whale_low and whale_high LEVELS'
quantile of the population after the EQUAL check (signed); (3) rule P's word is named TREND-LEG (the JUDGE 16:09:16Z (1): TREND-LEG,
TREND-LEG.nostate_off, TREND-LEG.nums, TREND-LEG/<label>, at both moments; layer 0's fire family TREND is another quantity); (4)
text_reading(): one rule text read alone by the same dialect and evaluator, for the register's planted cases and BED's check.
v2 = v1 0f7d579e7619453e with: (1) THE PERCENT FLOORS, in the module, A as ruled: a percent dial that is one of D's cuts is read from
D's scale (TOP 20 = c4, BOTTOM 20 = c1 of an unsigned measure; ABS-TOP 20 = c4 of the sizes); any other (hot_dial_2h and hot_heat TOP 10;
whale_net's signed TOP and BOTTOM 20) by LEVELS' own quantile (prod_WORDS_v12.quantile, LEVELS rule 9, unchanged) on the SAME population
D's scale was cut from, handed in by the caller, after the module recomputes its cuts with FIFTHS' and LEVELS' own cut function
(fifths_rule_v2.cuts) and finds them EQUAL to D's sealed scale (else the floor is empty SCALE_MISMATCH and so is the word); the floors,
their sources and the population's sha16 are returned for the WORDS part's manifest (both callers show the same numbers); never the
dials file's numbers (WORDS rule 55); (2) FLOW and POSITIONING are NOT written (NOT_RULED: their texts go to the owner); (3) TREND, rule P
(the JUDGE 14:30:16Z, BTC's leg 15:12:58Z (D)), defined here once as its card's rule: TREND-UP when C10's m6x050 leg_dir (S15) is 1 and
its leg_rel_size (S24) is 1 or more, TREND-DOWN when -1 and 1 or more, else CHOP; its age C10 S16 given beside in words() (no row name of
its own: the age is C10 S16's own row at the moment); E1_LABELS_V2.tsv's own TREND rows (the engine's trend word of the alarm,
s('g_trend')) are never read; (4) a FIFTHS scale is signed when its own row '<key>|signed' says yes (v1 read the NOT_SIGNED rows of an
unsigned setting as cuts: a fault, found here); (5) THE ROWS BOTH MOMENTS WRITE, by one code (15:54:29Z (b), (d)): family_rows() gives
per family F the names prod_WORDS_v12.family_rows gives: F; F.nostate_off (WORDS' rule 5 no-state law through the same evaluator: a
missing value fails every comparison instead of stopping the reading; NOT_YET, HINDSIGHT and UNDEFINED still stop); F.nums; F/<label>
per rule in the table order; rule_rows() gives the F/<label> rows alone, each rule read alone (WORDS' rule 12, as
prod_WORDS_v12.rule_row: TRUE, FALSE, a clock, or empty with the reason where its own reading stops); every row in layer 0's form
(who, as_of = the moment, value, known_at, stale, reason, flags), who and the fid by WORDS' rule 52 (MARKET at a minute end; the fire's
coin and 'fid=<fid>' at a fire; a row read that names another fire refused, rule 52b); FLOW and POSITIONING give F, F.nostate_off and
F.nums empty NOT_RULED and no F/<label> row until their texts are ruled; no variant but nostate is written here; (6) a family where no
rule holds and none is else is a defect of the table: refused when loaded, and if ever met at a moment a STOP (ValueError) naming F, P
and e, never a silent empty (15:54:29Z (c)).
The words written (v3): STRETCH, BOOKS, MOVING, REGIME, ALTS, HEAT, FLOW, POSITIONING, TREND-LEG. Each rule once: a table word's text is
its row of E1_LABELS_V2.tsv (sha16) or, where the register rules it, the ruled text; TREND-LEG's the text below; checked and read by
WORDS' own dialect and evaluator (prod_WORDS_v12: rules 2, 3, 5, 6, 12, 52 and 56, unchanged).
  f('m')  LEVELS rule 10's grade (fifths_rule_v2.grade; a signed FIFTHS setting grade_signed) of the value against D's scale;
  raw, v  the value row handed in; d('x') a RULED dial's number (E1_LABEL_DIALS_V2.json, sha16) or a percent floor of D (floors_of_day);
  g('BTC direction')  the grades of the group's members (E1_MEASURES_V2's group in its order; rule 3: an empty member dropped):
          btc_15m to btc_day, BTC's C1 S16 to S21 against D's FIFTHS rows of BTC (the caller hands BTC's rows).
  M = load()
  floors = floors_of_day(M, scales, pops)     -> {dial: (number or None, reason or None, source)}
  words(M, values, scales, floors, families=FAMILIES, P=None, e=None, law='main') -> {family: dict(value, reason, stale, ka, flags, nums[, age])}
  rule_rows(M, values, scales, floors, F, P=None, e=None, fire=None)   -> {'F/<label>': row}
  family_rows(M, values, scales, floors, F, P=None, e=None, fire=None) -> {'F': row, 'F.nostate_off': row, 'F.nums': row, 'F/<label>': row}
      values {measure: (who, as_of_us, value, known_at_us, stale, reason, flags)}  the input's own row at the moment (MAP's setting)
      scales {measure: scale_of(kind, key, rows, none)}   D's scale rows of MAP's key ('LEVELS' or 'FIFTHS'), read against SEAL_<D>
      pops   {measure: [values]}  the population D's scale was cut from (a fires base: the values at the fires of the 14 days before D;
             a minute base: the minute ends of the 14 days before D known by D 00:00, empties left out), only for a computed floor
      P the minute end (at a fire: its last full minute), e the fire's cut (None at a minute end); fire None, or dict(coin=, fid=)
  text_reading(M, text, values, scales, floors, P=None, e=None, law='main') -> ('TRUE' or 'FALSE' or a clock, None) or (None, reason)
No reader of its own, no clock, no file written."""
import hashlib, json, os, sys
from decimal import Decimal
US = 1000000


def _mac(p):
    if os.path.isdir('${DATA_DRIVE}'):
        return p
    return p.replace('${HOME_DIR}/dev', os.path.expanduser('~/mnt/dev'))


CODE = os.environ.get('L05_CODE') or _mac('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')
E1 = os.environ.get('L05_E1') or _mac('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/e1_market_weather')
sys.path.insert(0, CODE)
import numpy as np
import prod_WORDS_v12 as W                                                                  # the dialect, the evaluator, quantile: unchanged
import fifths_rule_v2 as FR                                                                 # LEVELS rule 10's grade and the cut function
PINS = {'prod_WORDS_v12.py': 'bded1eb02fa432ee', 'fifths_rule_v2.py': '1057542b1307362f'}
TABLE, TABLE_SHA16 = 'E1_LABELS_V2.tsv', '2429fcc9288e2118'
DIALS, DIALS_SHA16 = 'E1_LABEL_DIALS_V2.json', 'e869d81d911e965b'
MEASURES, MEASURES_SHA16 = 'E1_MEASURES_V2.tsv', '187b040cbbb3e0e9'
FAMILIES = ('STRETCH', 'BOOKS', 'MOVING', 'REGIME', 'ALTS', 'HEAT', 'FLOW', 'POSITIONING', 'TREND-LEG')
NOT_RULED = ()                                                                              # v3: FLOW and POSITIONING ruled (16:01:31Z)
TREND = 'TREND-LEG'                                                                         # v3: rule P's word (the JUDGE 16:09:16Z (1))
REG = os.environ.get('L05_REG') or os.path.join(os.path.dirname(CODE), 'registers')
RULED, RULED_SHA16 = 'WORDS_RULED_TEXTS_V1.tsv', 'bf2b568394cba7a9'                         # v3: read instead (WORDS rule 56)
TREND_RULES = [('TREND-UP', "v('leg_dir') == 1 and v('leg_rel_size') >= 1"), ('TREND-DOWN', "v('leg_dir') == -1 and v('leg_rel_size') >= 1"),
               ('CHOP', 'else')]
MAP = {'pos_6h': ('C6.S05', 'LEVELS', 'E1.pos_6h'), 'depth_thin_z': ('D3.S17', 'LEVELS', 'E1.depth_thin_z'),
       'disp_15m': ('C5.S02', 'LEVELS', 'E1.disp_15m'), 'alt_excess_1h': ('C2.S08', 'FIFTHS', 'C2.S08'),
       'dial_2h': ('C7.S07', 'FIFTHS', 'C7.S07'), 'heat': ('C6.S07', 'FIFTHS', 'C6.S07'),
       'move_range_1h_x7d': ('C7.S06 over its median of D-7 to D-1', None, None),
       'leg_dir': ('C10.S15 of BTC', None, None), 'leg_rel_size': ('C10.S24 of BTC', None, None), 'leg_age_min': ('C10.S16 of BTC', None, None),
       'taker': ('B1.S12', 'LEVELS', 'E1.taker'), 'whale_net': ('B1.S15', 'LEVELS', 'E1.whale_net'), 'funding_z': ('E1.S07', 'LEVELS', 'E1.funding_z'),
       'btc_15m': ('C1.S16 of BTC', 'FIFTHS', 'C1.S16'), 'btc_30m': ('C1.S17 of BTC', 'FIFTHS', 'C1.S17'), 'btc_1h': ('C1.S18 of BTC', 'FIFTHS', 'C1.S18'),
       'btc_3h': ('C1.S19 of BTC', 'FIFTHS', 'C1.S19'), 'btc_6h': ('C1.S20 of BTC', 'FIFTHS', 'C1.S20'), 'btc_day': ('C1.S21 of BTC', 'FIFTHS', 'C1.S21')}
from fractions import Fraction


def _sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def load():
    """the families written (FAMILIES): a table word's rule rows of E1_LABELS_V2.tsv in the table's order, a row the register
    WORDS_RULED_TEXTS_V1 rules read as its ruled text (v3; the table's text checked equal to the register's), TREND-LEG's TREND_RULES, each
    checked by WORDS' dialect; the dials: RULED (the number), PERCENT ((how, n, measure)); each measure's signed, none and min_count from
    E1_MEASURES_V2.tsv. Refuses (W.Refused) a pinned file not its sha16"""
    for f, s in PINS.items():
        if _sha16(os.path.join(CODE, f)) != s:
            raise W.Refused('%s is not %s' % (f, s))
    for f, s in ((TABLE, TABLE_SHA16), (DIALS, DIALS_SHA16), (MEASURES, MEASURES_SHA16)):
        if _sha16(os.path.join(E1, f)) != s:
            raise W.Refused('%s is not %s' % (f, s))
    rows = [r for r in W.read_tsv(os.path.join(E1, TABLE)) if r['family'] in FAMILIES]
    if _sha16(os.path.join(REG, RULED)) != RULED_SHA16:
        raise W.Refused('%s is not %s' % (RULED, RULED_SHA16))
    ruled = {(r['family'], r['label']): r for r in W.read_tsv(os.path.join(REG, RULED))}
    for r in rows:
        x = ruled.get((r['family'], r['label']))
        if x is not None:
            if x['table_text'] != r['rule']:
                raise W.Refused('%s/%s: the table text is not the ruled register\'s table text' % (r['family'], r['label']))
            r['rule'] = x['ruled_text']                                                       # v3: WORDS rule 56, read instead
    dd = json.load(open(os.path.join(E1, DIALS))); dd = dd.get('dials', dd)
    dials, pct = {}, {}
    for k, v in dd.items():
        if not isinstance(v, dict) or 'value' not in v:
            continue
        tg = str(v.get('target', ''))
        if tg.startswith('RULED'):
            if Decimal(tg.split()[1]) != Decimal(str(v['value'])):
                raise W.Refused('%s: the RULED target %s is not its value %s' % (k, tg, v['value']))
            dials[k] = Decimal(tg.split()[1])
        else:
            dials[k] = 'PCT'; how, n = tg.split()[0], int(tg.split()[1].rstrip('%')); pct[k] = (how, n, v.get('measure'))
    meas = {r['short']: r for r in W.read_tsv(os.path.join(E1, MEASURES))}
    signed = {m: meas[m]['signed'] == 'yes' for m in MAP if m in meas}
    fams, used = {}, set()
    for F in FAMILIES:
        fam = dict(name=F, meas={m: tuple(MAP[m][0].split(' ')[0].split('.', 1)) for m in MAP}, lrows={m: {} for m in MAP if MAP[m][1]},
                   dials=dials, groups=W.table_groups(meas), names=set(), codes=None, scope='market', cols=False, why={}, floors={})
        rr = TREND_RULES if F == TREND else [(r['label'], r['rule']) for r in rows if r['family'] == F]
        if not rr or rr[-1][1].strip() != 'else':
            raise W.Refused('%s: no rules or no else last' % F)
        res = [W.dialect(t, fam, set(), set()) for l, t in rr]
        fam['rules'] = [(l, t, tree) for (l, t), (u, h, tree) in zip(rr, res)]
        fam['undefined'] = any(u for u, h, tree in res) or any(h for u, h, tree in res)
        fams[F] = fam
        used |= {k for l, t in rr for k in pct if "d('%s')" % k in t}
    return dict(fams=fams, dials=dials, pct=pct, pct_used=sorted(used), signed=signed, meas=meas, memo={}, ruled=ruled)


def scale_of(kind, key, rows, none=None):
    """D's scale of one setting from its part's rows by their exact names: (kind, cuts or reason, none, known_at, info); LEVELS reads
    '<key>.c1' to '.c4' ('cuts'); FIFTHS '<key>|c1' to '|c4', its own '|none', '|min_count', '|n' and '|signed' rows, and when signed
    'yes' its '|c1+' to '|c4+' and '|c1-' to '|c4-' ('signed': (pooled, (minus, None), (plus, None)))"""
    def four(names):
        got = [rows.get(n) for n in names]
        if any(r is None for r in got):
            return None, None
        ka = max(int(r[3]) for r in got); vals = [r[2] for r in got]
        if all(v in (None, '') for v in vals):
            return got[0][5] or 'NOT_FILLED', ka
        return tuple(None if v in (None, '') else Decimal(str(v)) for v in vals), ka
    one = lambda n: rows.get(key + n, (None, None, None))[2]
    if kind == 'LEVELS':
        c, ka = four([key + q for q in ('.c1', '.c2', '.c3', '.c4')])
        return ('cuts', c if c is not None else 'NOT_FILLED', none, ka or 0, dict(min_count=100, n=one('.n')))
    pooled, ka = four([key + q for q in ('|c1', '|c2', '|c3', '|c4')])
    nn = one('|none'); none = Decimal(str(nn)) if nn not in (None, '') else none
    info = dict(min_count=int(one('|min_count')) if one('|min_count') not in (None, '') else 2016, n=one('|n'), signed=one('|signed'))
    if pooled is None:
        return ('cuts', 'NOT_FILLED', none, 0, info)
    if one('|signed') != 'yes' or isinstance(pooled, str):
        return ('cuts', pooled, none, ka, info)
    plus, ka1 = four([key + q for q in ('|c1+', '|c2+', '|c3+', '|c4+')])
    minus, ka2 = four([key + q for q in ('|c1-', '|c2-', '|c3-', '|c4-')])
    if plus is None or minus is None:
        return ('cuts', pooled, none, ka, info)
    return ('signed', (pooled, (minus, None), (plus, None)), none, max(ka, ka1 or 0, ka2 or 0), info)


def _equal(vals, sc):
    """the population gives D's scale: its cuts recomputed by fifths_rule_v2.cuts (FIFTHS and LEVELS' own cut function) EQUAL to D's"""
    kind, cuts, none, cka, info = sc
    pooled = cuts[0] if kind == 'signed' else cuts
    nonnone = [v for v in vals if not FR.is_none(v, none)]
    a = np.sort(np.array([abs(float(v)) for v in nonnone], dtype=np.float64))
    ng = sum(1 for v in nonnone if v < 0); sg = 2 if 0 < ng < len(a) else 1
    q = FR.cuts(a, info.get('min_count') or 100, len(vals) - len(nonnone), sg)
    mine = q if isinstance(q, str) else tuple(None if x is None else Decimal(str(x)) for x in q)
    return mine == pooled, 'recomputed %s, D %s' % (mine, pooled)


def floors_of_day(M, scales, pops=None):
    """the percent floors of D the written words read (the JUDGE 15:44:55Z (1)): {dial: (number or None, reason or None, source)}"""
    out = {}
    for name in M['pct_used']:
        how, p, meas = M['pct'][name]
        sc = scales.get(meas)
        if sc is None:
            out[name] = (None, 'NO_SCALE', '-'); continue
        kind, cuts, none, cka, info = sc
        if isinstance(cuts, str):
            out[name] = (None, cuts, 'the scale'); continue
        pooled = cuts[0] if kind == 'signed' else cuts
        if p == 20 and (how == 'ABS-TOP' or (how in ('TOP', 'BOTTOM') and not M['signed'].get(meas))):
            c = pooled[0] if how == 'BOTTOM' else pooled[3]
            out[name] = (c, None if c is not None else FR.EMPTY, '%s of D\'s %s scale' % ('c1' if how == 'BOTTOM' else 'c4', meas)); continue
        vals = (pops or {}).get(meas)
        if not vals:
            out[name] = (None, 'NO_POPULATION', '-'); continue
        ok, why = _equal(vals, sc)
        if not ok:
            out[name] = (None, 'SCALE_MISMATCH', why); continue
        xs = sorted(abs(x) for x in vals) if how == 'ABS-TOP' else sorted(vals)
        lv = W.quantile(xs, 1 - Fraction(p, 100) if how in ('TOP', 'ABS-TOP') else Fraction(p, 100))       # LEVELS rule 9 (WORDS rule 57)
        sh = hashlib.sha256('\n'.join(str(x) for x in sorted(vals)).encode()).hexdigest()[:16]
        out[name] = (lv, None, '%s %d of the population of %d values, sha16 %s, its cuts EQUAL to D\'s' % (how, p, len(vals), sh))
    return out


class _Reading(W.Reading):
    """WORDS' own reading (rules 3 to 6, unchanged) whose rows come from the table handed in, not from WORDS' feed; law 'main' (rule 5:
    an empty input stops the reading) or 'nostate' (rule 5's no-state law: W.Reading.stop gives MISSING, every comparison with it fails)"""

    def __init__(self, M, fam, values, scales, floors, P, Pm, e, law='main'):
        W.Reading.__init__(self, M, fam, law, 'fire' if e is not None else 'minute', P, Pm, e, None)
        self.V, self.S, self.FL = values, scales, floors

    def value_row(self, meas, P, fire, text=False):
        r = self.V.get(meas)
        if r is None:
            return (None, P, None, self.Pm, False, 'NO_INPUT', '')
        return r if text else W.as_number(r)

    def fifth_row(self, meas, P, fire=False, qc=False):
        r = self.value_row(meas, P, fire); sc = self.S.get(meas)
        if sc is None:
            return (r[0], r[1], None, r[3], r[4], 'NO_SCALE', '')
        kind, cuts, none, cka, info = sc; k2 = max(int(r[3]), int(cka))
        if r[2] is None:
            return (r[0], r[1], None, k2, r[4], r[5], '')
        g, why = (FR.grade_signed if kind == 'signed' else FR.grade)(r[2], cuts, none)       # rule 10, the one class function
        if g is None:
            return (r[0], r[1], None, k2, r[4], why, '')
        return (r[0], r[1], g, k2, r[4], None, r[6])

    def d(self, name):
        v = self.fam['dials'][name]
        if v == 'PCT':
            x = self.FL.get(name)
            if x is None or x[0] is None:
                return self.stop(x[1] if x else 'NO_FLOOR')
            self.num('d:' + name, x[0])
            return x[0]
        self.num('d:' + name, v)
        return v


def words(M, values, scales, floors, families=FAMILIES, P=None, e=None, law='main'):
    """the words at the moment (module docstring) under the law 'main' or 'nostate'; a NOT_RULED family is not given (none in v3);
    TREND-LEG carries its age; a family where no rule holds (no else) is a STOP naming F, P and e (the JUDGE 15:54:29Z (c))"""
    if law not in ('main', 'nostate'):
        raise W.Refused('law %r: only main and nostate are written here' % (law,))
    Pm = e if e is not None else P
    out = {}
    for F in families:
        if F in NOT_RULED:
            out[F] = dict(value=None, reason='NOT_RULED', stale=False, ka=Pm, flags='', nums=None); continue
        fam = M['fams'][F]
        if fam['undefined']:
            out[F] = dict(value=None, reason='UNDEFINED', stale=False, ka=Pm, flags='', nums=None); continue
        R = _Reading(M, fam, values, scales, floors or {}, P, Pm, e, law); w = None
        try:
            for label, text, tree in fam['rules']:
                x = True if tree is None else R.ev(tree, {})
                if W.holds(x):
                    w = dict(value=label, reason=None, stale=False, ka=Pm if R.ka is None else R.ka, flags=','.join(sorted(R.flags)),
                             nums=' '.join(R.nums)); break
        except W.Empty as z:
            w = dict(value=None, reason=z.reason, stale=z.stale, ka=Pm if R.ka is None else R.ka, flags='', nums=None)
        if w is None:
            raise ValueError('%s at P %s (e %s): no rule holds and none is else: a defect of the table, a STOP' % (F, P, e))
        if F == TREND:
            a = values.get('leg_age_min')
            w['age'] = None if a is None else W.as_number(a)[2]
        out[F] = w
    return out


def _row(who, Pm, x, tag):
    return (who, Pm, x['value'], x['ka'], x['stale'], x['reason'], W.join(x['flags'], tag))           # WORDS rule 52 (52b: another fid refused)


def rule_rows(M, values, scales, floors, F, P=None, e=None, fire=None):
    """WORDS' rule 12, as prod_WORDS_v12.rule_row: each rule of F read alone under the law 'main', in the table order:
    {'F/<label>': (who, as_of = the moment, value, known_at, stale, reason, flags)}, the value 'TRUE', 'FALSE', a clock, or empty with the
    reason where its own reading stops; a NOT_RULED family has no label row; fire None at a minute end (MARKET), else dict(coin=, fid=)"""
    Pm = e if e is not None else P
    who, tag = W.who_tag(fire)
    if F in NOT_RULED:
        return {}
    fam = M['fams'][F]; out = {}
    for label, text, tree in fam['rules']:
        name = '%s/%s' % (F, label)
        if fam['undefined']:
            out[name] = (who, Pm, None, Pm, False, 'UNDEFINED', tag); continue
        R = _Reading(M, fam, values, scales, floors or {}, P, Pm, e)
        try:
            x = True if tree is None else R.ev(tree, {})
        except W.Empty as z:
            out[name] = (who, Pm, None, Pm if R.ka is None else R.ka, z.stale, z.reason, tag); continue
        v = 'TRUE' if x is True else ('FALSE' if (x is False or x is None) else x)
        out[name] = (who, Pm, v, Pm if R.ka is None else R.ka, False, None, W.join(','.join(sorted(R.flags)), tag))
    return out


def family_rows(M, values, scales, floors, F, P=None, e=None, fire=None):
    """every row of one family at one moment, the names prod_WORDS_v12.family_rows gives (no variant but nostate): F, F.nostate_off,
    F.nums, then F/<label> per rule (rule_rows); a NOT_RULED family: F, F.nostate_off and F.nums empty NOT_RULED, no label row"""
    Pm = e if e is not None else P
    who, tag = W.who_tag(fire)
    w = words(M, values, scales, floors, (F,), P, e)[F]
    n = words(M, values, scales, floors, (F,), P, e, law='nostate')[F]
    out = {F: _row(who, Pm, w, tag), F + '.nostate_off': _row(who, Pm, n, tag),
           F + '.nums': (who, Pm, w['nums'], w['ka'], w['stale'], w['reason'], tag)}
    out.update(rule_rows(M, values, scales, floors, F, P, e, fire))
    return out


def text_reading(M, text, values, scales, floors, P=None, e=None, law='main'):
    """v3: one rule text read alone over the module's measures, groups and dials (WORDS' dialect and evaluator, the same _Reading):
    ('TRUE', None), ('FALSE', None), a clock, or (None, the reason where its reading stops); for the register's planted cases and BED's
    check of every ruled text (a text naming what the module does not hold is refused)"""
    Pm = e if e is not None else P
    fam = dict(M['fams'][FAMILIES[0]], name='TEXT')
    u, h, tree = W.dialect(text, fam, set(), set())
    if u or h:
        raise W.Refused('not a text of the module: %s' % text)
    R = _Reading(M, fam, values, scales, floors or {}, P, Pm, e, law)
    try:
        x = True if tree is None else R.ev(tree, {})
    except W.Empty as z:
        return None, z.reason
    return ('TRUE' if x is True else ('FALSE' if (x is False or x is None) else x)), None
