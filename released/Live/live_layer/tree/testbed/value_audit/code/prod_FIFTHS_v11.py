#!/usr/bin/env python3
"""prod_FIFTHS_v11.py (BED for the JUDGE, 8 Oct 2026; the JUDGE 17:12:16Z (2) item 4: a FIFTHS edition that names the none-value file in its code, not an env switch; first written under the name prod_FIFTHS_v10.py 5fc1ff86b96290be, which CLK's draft holds, work_CLK/speed/fif/prod_FIFTHS_v10.py 86f7527b95fe0787, never installed; only this head differs from that file). PAPER F258. EDITION 11 = edition 9 (prod_FIFTHS_v9.py b4c61906c4fe1017) with ONLY the file rule 6e reads: registers/FIFTHS_NONE_VALUE_V2.tsv (= V1 e70a207fe0cdad2a with one row added, E1 S06 owner * 0.0001: E1 edition 3, prod_E1_v3.py 853f31ca8f4257ef, makes S06 the median of the roster coins' S01, Binance's rate per 8 h, default 0.0001, F07 as S01) in place of V1; FIFTHS_NONEVAL still names another file in a test. Every other rule, value, setting and name unchanged. EDITION 9 FOLLOWS.
prod_FIFTHS_v9.py (CLK for the JUDGE, 7 Oct 2026 07:1xZ, DRAFT; FOR CLK 06:46:57Z; work_JUDGE/review/FIFTHS_SENSE_REPORT_20260720_V2.md).
PAPER F258. EDITION 9 = edition 8 (prod_FIFTHS_v8.py, every rule kept unless named here), card CARD_FIFTHS_V9 (draft), settings
SETTINGS_FIFTHS_V9.tsv (draft: F06, F07, F08 added). WHAT CHANGED:
  rule 6e    a none value by owner (FOR CLK 08:42:46Z, the owner 10:42 Berlin item 11): a name of registers/FIFTHS_NONE_VALUE_V1.tsv (with
             its variants) takes the none value of its owner's row there, else of the row of owner '*' (E1 S01 and S09: Binance's default
             funding rate, 0.0001; 0.00005 for S09 on the 4 h coins), and the setting of SETTINGS_FIFTHS_V9 with that none value (F07, F08).
  rule 12c   each sign its own fifths (the A2 ruling; report part 1): through code/fifths_rule_v2.py (cuts_signed, grade_signed); a signed
             (metric, owner) (values below and above 0 in its 14 days) gets '|c1-' to '|c4-' and '|c1+' to '|c4+' beside the pooled '|c1' to
             '|c4' in its 14-day window; a side with fewer sizes than min_count (or one size) uses the pooled cuts, flag POOLED_FALLBACK; an
             unsigned one writes them empty NOT_SIGNED; D's values of a signed metric are graded on their side's cuts.
  rule 7b    the base reads every step of the metric's own clock (report part 2): a past row enters a window when its as_of is a mark of the
             name's clock_needed (METRIC_CLOCK_FIFTHS_V2: STEP_5S every 5 s, STEP_30S every 30 s, else the minute ends), not the minute ends only.
  rule 6d    no none value for the names of registers/FIFTHS_NONE_V1.tsv (report part 3): setting F06, 0 is a size.
  rule 5b    fifths NO (F04) for the names of registers/FIFTHS_NO_V1.tsv (report part 5: never graded on 20 Jul), whatever the list says.
  rule 19b   SLOW (report part 4): the 14-day window writes '|lag1' (the lag-1 autocorrelation of the name's minute-end values over the 14
             days, consecutive minutes only) and '|slow' (yes when lag1 is 0.9 or more): the daily check C5 applies to fast metrics only.
EDITION 8'S TEXT FOLLOWS (unchanged).
prod_FIFTHS_v8.py (the JUDGE lane FIF, 6 Oct 2026 16:3xZ, draft 2). PAPER F258. EDITION 8 = edition 7 (prod_FIFTHS_v7.py
0cbc006e8556b8d4, every rule kept unless named here) with the owner's words of 6 Oct 2026 (13:2xZ to 13:3xZ: 'They are not fifths. They
are fourths + 0 which makes no sense because then each bucket is a 25% not a 20%'; 11:3xZ: 'the fifths should always be correct ... We
should classify each type of fifth'), the JUDGE's scope of 13:07:39Z (true fifths, zero apart, a rule per type, the rule once) and the
JUDGE's 12:08:28Z and 15:55:15Z lines (minute ends only), from registers/CARD_FIFTHS_V8.md and registers/SETTINGS_FIFTHS_V7.tsv. WHAT
CHANGED (the card's part 3):
  rule 6     every YES number has a none value: the record's when it gives one (6a LEVELS, 6b E1 measures: the market funding rate's
             1.25e-05), else 0 (6c). F02 (no none class) is retired; edition 7's lists (O15 sums, OPEN K and OPEN L shares) are inside 6c.
  rule 7b    a row of a past day enters a window only when its as_of is a whole UTC minute; D's own rows are graded at any as_of.
  rules 9 to 12b, 16 (through the shared rule code/fifths_rule_v1.py, rule 22; LEVELS calls it in its next edition): the none value
             is grade 0 ('none'), never a bucket; the sizes |v| of the other numbers; a run of equal sizes gets the grade where the middle
             of its share falls, ceil(5 (b + e/2) / n); cut k the biggest size of grade k, empty EMPTY_GRADE when grade k holds no size;
             a value's grade: the first cut that is a number and at or above |v|, 5 above every cut, the minus kept.
  rule 13    the rows of a window: '|none', '|c1' to '|c4', '|n', '|n_none' (was n_zero), '|n_empty', '|min_count';
             '|min_count_off|c1' to '|c4' (q1 to q3 are retired: a reader of edition 7's quarters finds no row and stops, never misreads).
  rules 19 to 21  the 14-day window also gives the type rows of each (metric, owner): '|n_neg', '|n_same', '|distinct', '|top',
             '|g1' to '|g5' (empty with the cuts' reason when there are no cuts), '|type' (NO_VALUES, NEVER_CHANGES, FEW_DISTINCT,
             MOSTLY_ZERO, CONTINUOUS: the first that holds), '|signed'.
  types D    prints the types of the 660 metrics (one row per metric: its commonest type over its owners, the measured numbers, its
             rule) and writes the row per (metric, owner) to the path given: python3 prod_FIFTHS_v8.py types <D> <detail path> [root]
  metrics()  writes registers/FIFTHS_METRICS_V7.tsv.
EDITION 7'S TEXT FOLLOWS (unchanged).
prod_FIFTHS_v7.py (the JUDGE lane FIF, 6 Oct 2026 10:5xZ). PAPER F258. EDITION 7 = edition 6 (prod_FIFTHS_v6.py 61be65f40255219a,
every rule kept) with the owner's ruling 6 of 6 Oct 2026, morning, OPEN L (judge1_20260906/work/_judge_scratch/
OWNER_RULINGS_20261006_MORNING_V1.md eba975b8541b1a16: "FIFTHS zero class for A5's forced shares (OPEN L, a next FIFTHS edition)"),
from registers/CARD_FIFTHS_V7.md and registers/SETTINGS_FIFTHS_V6.tsv. WHAT CHANGED (the card's part 3):
  rule 6c  OPEN L: the settings' column shares gains A5 S01 to S06, the forced shares (a coin's or the market's liquidation dollars over
           its taker dollars, 0 exactly when the liquidation dollars are 0): none 0, fifth 1, the four other fifths the quarters of the
           non-zero values. No code rule changed: the listed shares are read from the settings (edition 5's lines
           M:r6c_the_shares_listed and M:r6c_a_listed_share_none_0); one marked line names the new settings (M:r6c_open_l_settings_v6).
  metrics() writes registers/FIFTHS_METRICS_V6.tsv (none_rule 6c_share: an OPEN K or OPEN L share).
EDITION 6'S TEXT FOLLOWS (unchanged).
prod_FIFTHS_v6.py (the JUDGE lane FIF, 5 Oct 2026 22:5xZ). PAPER F258. EDITION 6 = edition 5 (prod_FIFTHS_v5.py e484e85af393bbcb,
every rule kept) with the JUDGE's ruling of 22:02:52Z, the roster rule (hb/JUDGE.txt 'FOR FIF:', the owner's overnight leave), from
registers/CARD_FIFTHS_V6.md (settings registers/SETTINGS_FIFTHS_V5.tsv, unchanged). Editions 5 and 6 together are what the JUDGE calls
'edition 5' (OPEN K and the roster rule): edition 5's files were installed with OPEN K before the roster rule was read, and a file is never
written over. WHAT CHANGED (the card's part 3):
  rule 4c  a window is filled for a coin owner only when that day's file holds a row of the name for that coin on every one of its k days
           (any value or empty): a coin with no row on one or more days of the window (the roster changed: a coin not recorded before D-1,
           or left out on a day) gets no cut, its rows of that window empty NOT_FILLED, never a cut from a short base; MARKET keeps rule 4b
           only ('MARKET is never short this way').
EDITION 5'S TEXT FOLLOWS (unchanged).
prod_FIFTHS_v5.py (the JUDGE lane FIF, 5 Oct 2026 22:1xZ). PAPER F258. EDITION 5 = edition 4 (prod_FIFTHS_v4.py c2eaf099f2594264,
every rule kept) with the JUDGE's ruling of 21:41:37Z on FIF's OPEN K (hb/JUDGE.txt 'FOR FIF:', the owner's overnight leave, by the
owner's own O15 definition: class 1 = 0 when nothing happened, the four others the quarters of the non-zero values), from
registers/CARD_FIFTHS_V5.md and registers/SETTINGS_FIFTHS_V5.tsv. WHAT CHANGED (the card's part 3):
  rule 6c  OPEN K: the none value is 0 also for a name the settings' column shares lists (a share that is 0 when its dollars are 0,
           24 names: A6 S02 to S16 even, A6's MARKET medians of the shares S27 to S48, COIN_C1B S05 to S08 and S13 to S16, each with its
           numerator, an O15 sum, in the card's part 1): F01, fifth 1 at 0, the four other fifths the quarters of the non-zero values;
           only where no record rules the none value (rules 6a and 6b come first).
  metrics() writes registers/FIFTHS_METRICS_V5.tsv: none_rule 6c_share for the OPEN K shares.
EDITION 4'S TEXT FOLLOWS (unchanged).
prod_FIFTHS_v4.py (the JUDGE lane FIF, 5 Oct 2026 21:1xZ). PAPER F258. EDITION 4 = edition 3 (prod_FIFTHS_v3.py c664460eaad91988,
every rule kept) with the owner's two rulings of 20:3xZ (judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_FIFTHS_V1.md
9b0f6d031e163d9f), from registers/CARD_FIFTHS_V4.md and registers/SETTINGS_FIFTHS_V4.tsv, and the list of record
registers/METRIC_CLOCK_FIFTHS_V2.tsv (f0d591017d6df718, the JUDGE 18:28Z: E1 S09 and S09.in_force_at_settle_off fifths YES, S10 NO).
WHAT CHANGED (the card's part 3):
  rule 6c  O15 (OPEN A answered B): the none value is 0 for a name of kind count, as before, and for a name the settings' column sums
           lists (a sum that is 0 when nothing happened, 78 names): F01, fifth 1 at 0, the four other fifths the quarters of the
           non-zero values; only where no record rules the none value (rules 6a and 6b come first).
  rule 11b O16: the floor of a MARKET row of a name the settings' column fires lists (a MARKET name valued only at fire minutes: Y3 S18,
           S19) is min_count_fires 100 (LEVELS's fires base), not min_count_market 2,016; its windows beside take the same floor; no
           min_count_off beside (a MARKET row has none).
  metrics() writes registers/FIFTHS_METRICS_V4.tsv: none_rule 6c_sum for the O15 sums, and the column market_floor.
EDITION 3'S TEXT FOLLOWS (unchanged).
prod_FIFTHS_v3.py (the JUDGE lane FIF, 5 Oct 2026 17:2xZ). PAPER F258. EDITION 3 = edition 2 (prod_FIFTHS_v2.py b36ffe8537eb2500,
every rule kept unless named here) widened by the owner's 1j (17:10Z; judge1_20260906/work/_judge_scratch/OWNER_RULINGS_20261005_CLOCK_V1.md
4746a192316f94e1) to the list of record, registers/METRIC_CLOCK_FIFTHS_V1.tsv (CLK, b2fe2847661005db), from registers/CARD_FIFTHS_V3.md
and registers/SETTINGS_FIFTHS_V3.tsv (5 classes F01 to F05). WHAT CHANGED (the card's part 3):
  rule 1   the producers read: every producer with at least one name of fifths YES in the list (33 on 20 Jul: 28 basic and COIN_C1,
           COIN_C1B, COIN_C2, COIN_C3, Y3); a producer with no YES name (the shapes, C13, D5, Z1 to Z3 ...) is never read.
  rule 4b  a window is filled for (P, name) when each of its k days is built for P AND that day's file holds the name (a row of it, any
           owner, any value): a name missing from a day of the window (an edition without it) is NOT_FILLED, never cut from a short base.
  rule 5   the class from the list: fifths NO: F04, no row at all, never read (listed with the list's reason in
           registers/FIFTHS_METRICS_V3.tsv: python3 prod_FIFTHS_v3.py metrics); a name of D the list does not hold: F05, its rows empty
           NOT_LISTED, never cut; fifths YES: F01, F02 or F03 by its none value (rule 6).
  rule 6   the row the none value is read from: the catalogue's row of (P, name), else the list's own (its kind and unit; the base the
           part of the name before its first '.' when the list holds it; no scale group, no old names).
EDITION 2'S CALLS AND ROWS (unchanged):
  day(D, windows=..., workers=1, classes=False, cache=None, root=None, ..., listing=None)
      ({name: [row]}, manifest): per metric M = '<P>.<name>' of fifths YES (or NOT_LISTED) and owner of D's own file, at D 00:00, for each
      window (14 the value; '|w<k>_off' beside): '|none', '|q1', '|q2', '|q3', '|n', '|n_zero', '|n_empty', '|min_count'; for a coin
      '|min_count_off|q1' to '|q3' and '|min_count_off|min_count' (2,016, the 14 days). classes=True adds '<M>' at every row of D: its
      fifth of the 14 days.
  at(e_us, coin, ...)   ({name: row}, manifest): the cut rows of the day of e for the coin and MARKET, and '<M>' the fifth of each
      metric's row at or before e (rule 18), the same functions.
  metrics()             the class of every name of the list (registers/FIFTHS_METRICS_V3.tsv): python3 prod_FIFTHS_v3.py metrics
A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags). stamp_rows() gives the 8 stamps. Every rule is
one line marked '# M:r<n>_<name>' (the card's rule numbers). No clock, no randomness; a cache (cache=dir) keeps each day's summary keyed by the
file's sha16 and this producer's files and never changes a value: the same inputs give the same rows."""
import csv, datetime, gzip, hashlib, io, os, pickle, re, sys
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import fifths_rule_v2 as FR                                                                 # M:r22_the_rule_once (edition 9: v2, rule 12c)
import prod_stamper_v2 as ST
REG = os.path.abspath(os.path.join(HERE, '..', 'registers'))
SETTINGS = os.path.join(REG, 'SETTINGS_FIFTHS_V9.tsv')                                    # M:r6e_settings_v9 (F07, F08) M:r6d_settings_v8 (F06)                                    # M:r6_settings_v7 (F02 retired: every YES number has a none value)
CATALOGUE = os.path.join(REG, 'L0B_METRIC_CATALOGUE_V2.tsv')
LVSET = os.path.join(REG, 'SETTINGS_LEVELS_V5.tsv')
E1M = os.path.abspath(os.path.join(HERE, '..', '..', 'e1_market_weather', 'E1_MEASURES_V2.tsv'))
LISTING = os.path.join(REG, 'METRIC_CLOCK_FIFTHS_V2.tsv')
NONELIST = os.environ.get('FIFTHS_NONE') or os.path.join(REG, 'FIFTHS_NONE_V1.tsv')                 # M:r6d_the_none_list
NOLIST = os.environ.get('FIFTHS_NO') or os.path.join(REG, 'FIFTHS_NO_V1.tsv')                         # M:r5b_the_no_list
NONEVAL = os.environ.get('FIFTHS_NONEVAL') or os.path.join(REG, 'FIFTHS_NONE_VALUE_V2.tsv')        # M:r6e_the_none_value_by_owner (edition 10: V2)
STEP = {'STEP_5S': 5, 'STEP_30S': 30}                                                         # M:r7b_own_clock_steps (else 60)
SLOW_R = 0.9                                                                                   # M:r19b_slow_at_0_9
ROOTS = tuple(p for p in os.environ.get('PCTT_L0B_ROOTS', '').split(':') if p)  # pct tool copy: the l0b root from the settings (L0B_ROOT)
US = 1000000; DAY_US = 86400 * US
WIN = 14                                                                                     # M:r2_the_value_14_days
WOFF = (7, 30, 60, 90, 200)                                                                  # M:r2_windows_beside
FIELDS = ('none', 'c1', 'c2', 'c3', 'c4', 'n', 'n_none', 'n_empty', 'min_count')           # M:r13_the_rows
CUTF = ('c1', 'c2', 'c3', 'c4')                                                             # M:r13_four_cuts
TFIELDS = ('n_neg', 'n_same', 'distinct', 'top', 'g1', 'g2', 'g3', 'g4', 'g5', 'type', 'signed')
SFIELDS = ('c1-', 'c2-', 'c3-', 'c4-', 'c1+', 'c2+', 'c3+', 'c4+', 'lag1', 'slow')                 # M:r12c_the_side_rows M:r19b_slow_rows   # M:r19_the_type_rows_14_days
GF = ('g1', 'g2', 'g3', 'g4', 'g5')
STALE_S = 60
FMT = 'fifths_summary_6'                                                                     # edition 9: own clock, sides, lag1                                                                     # rule 7b changes the summary
_RULES = {}


def tsv(p):
    return [r for r in csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t')]


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:8])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_start(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:8]), tzinfo=datetime.timezone.utc).timestamp()) * US


def day_of(us):
    return datetime.datetime.fromtimestamp(us // US, datetime.timezone.utc).strftime('%Y%m%d')


def root_dir(root=None):
    if root:
        return root
    for r in ROOTS:
        if os.path.isdir(r):
            return r
    raise SystemExit('no l0b root')


class Rules:
    """the classes of card rules 5, 6 and 11b from the list of record, the catalogue, SETTINGS_LEVELS_V5, E1_MEASURES_V2 and SETTINGS_FIFTHS_V6"""

    def __init__(self, settings=None, catalogue=None, lvset=None, e1=None, listing=None, nonelist=None, nolist=None, noneval=None):
        self.paths = [settings or SETTINGS, catalogue or CATALOGUE, lvset or LVSET, e1 or E1M, listing or LISTING, nonelist or NONELIST, nolist or NOLIST, noneval or NONEVAL]
        self.nv = {}
        for r in tsv(self.paths[7]):
            self.nv.setdefault((r['producer'], r['name']), {})[r['owner']] = r['none_value']   # M:r6e_the_none_value_by_owner
        self.nonel = {(r['producer'], r['name']) for r in tsv(self.paths[5])}                  # M:r6d_the_none_list
        self.nol = {(r['producer'], r['name']) for r in tsv(self.paths[6])}                    # M:r5b_the_no_list
        self.S = {s['setting']: s for s in tsv(self.paths[0])}
        self.fires = {tuple(x.split('.', 1)) for s in self.S.values() for x in (s.get('fires') or '').split(';') if x}   # M:r11b_the_fire_names_listed (O16)
        self.cat = {(r['producer'], r['name']): r for r in tsv(self.paths[1])}
        self.lv = {(r['producer'], r['input']): r['none_value'] for r in tsv(self.paths[2])}
        self.keys = {}
        for e in tsv(self.paths[3]):
            if e['unit'] == 'word':
                continue                                                                     # M:r6b_not_words
            for k in {e['short'], e['stem'], e['source'].split(':')[-1]}:
                if k:
                    self.keys.setdefault(k, set()).add(e['none_value'])
        self.lst = {(r['producer'], r['name']): r for r in tsv(self.paths[4])}               # M:r5_the_list_of_record
        self.step = {k: STEP.get(r.get('clock_needed', ''), 60) * US for k, r in self.lst.items()}   # M:r7b_own_clock
        self.prods = sorted({P for (P, n), r in self.lst.items() if r['fifths'] == 'YES'})  # M:r1_producers_with_a_yes_name
        self.by_none = {s['none_value']: sid for sid, s in self.S.items() if s['fifth'] == 'yes'}
        self.memo = {}; self.how = {}
        self.key = hashlib.sha256(';'.join(sha16(p) for p in self.paths).encode()).hexdigest()[:16]

    def row(self, P, name):
        """the row rule 6 reads: the catalogue's own, else the list's (its kind and unit; its base the part before the first '.')"""
        r = self.cat.get((P, name))
        if r is not None:
            return r                                                                         # M:r6_the_catalogue_row
        l = self.lst[(P, name)]; b = name.split('.')[0]
        vof = b if b != name and (P, b) in self.lst else ''
        return dict(producer=P, name=name, kind=l['kind'], unit=l['unit'], scale_group='', old_names='', variant_of=vof)   # M:r6_the_list_row

    def none_of_row(self, P, r):
        b = r['variant_of'] or r['name']
        if (P, r['name'].split('.')[0]) in self.nonel or (P, b.split('.')[0]) in self.nonel:
            return '', '6d'                                                                  # M:r6d_no_none_value
        e = self.nv.get((P, r['name'].split('.')[0])) or self.nv.get((P, b.split('.')[0]))
        if e is not None and '*' in e:
            return e['*'], '6e'                                                              # M:r6e_the_none_value_of_owner_star
        base = r if b == r['name'] else (self.cat.get((P, b)) or (self.row(P, b) if (P, b) in self.lst else None) or r)
        same = base is r or (base['kind'], base['unit'], base['scale_group']) == (r['kind'], r['unit'], r['scale_group'])
        if same and self.lv.get((P, base['name']), '') != '':
            return self.lv[(P, base['name'])], '6a'                                         # M:r6a_levels_none (when it gives a value)
        if same:
            got = set()
            for t in re.split(r'[\s;,|]+', base['old_names']):
                for k in (t, t.split('.')[-1]):
                    got |= self.keys.get(k, set())
            got.discard('')
            if len(got) == 1:
                return got.pop(), '6b'                                                       # M:r6b_e1_measures_none (when it gives a value)
        return '0', '6c'                                                                     # M:r6c_none_0 (the owner 13:3xZ: zero apart)

    def classify(self, P, name):
        """(setting id, the setting row, none value Decimal or None)"""
        k = (P, name)
        if k not in self.memo:
            l = self.lst.get(k)
            if l is not None and (P, name.split('.')[0]) in self.nol:
                sid = 'F04'                                                                  # M:r5b_no_list (edition 9)
            elif l is None:
                sid = 'F05'                                                                  # M:r5_not_listed
            elif l['fifths'] == 'NO':
                sid = 'F04'                                                                  # M:r5_listed_no
            elif l['fifths'] == 'YES':
                nv, self.how[k] = self.none_of_row(P, self.row(P, name))
                if nv not in self.by_none:
                    raise ValueError('no setting has the none value %r (%s %s)' % (nv, P, name))
                sid = self.by_none[nv]                                                       # M:r5_yes_class_by_none_value
            else:
                raise ValueError('the list says %r for %s %s' % (l['fifths'], P, name))
            s = self.S[sid]
            self.memo[k] = (sid, s, Decimal(s['none_value']) if s['fifth'] == 'yes' and s['none_value'] != '' else None)
        return self.memo[k]

    def by_owner(self, P, name):
        """rule 6e: True when the none value of (P, name) depends on the owner"""
        return (P, name.split('.')[0]) in self.nv

    def classify_for(self, P, name, who):
        """classify() for one owner: rule 6e's owner row when the name is fifths YES on 6e and the owner has its own row"""
        c = self.classify(P, name)
        e = self.nv.get((P, name.split('.')[0]))
        if e is None or who not in e or self.how.get((P, name)) != '6e':
            return c
        k = (P, name, who)
        if k not in self.memo:
            nv = e[who]
            if nv not in self.by_none:
                raise ValueError('no setting has the none value %r (%s %s %s)' % (nv, P, name, who))
            sid = self.by_none[nv]; s = self.S[sid]
            self.memo[k] = (sid, s, Decimal(s['none_value']))                               # M:r6e_the_owner_row
        return self.memo[k]


def rules_of(paths):
    """one Rules per process for the same files (a file is never written over)"""
    k = tuple(paths)
    if k not in _RULES:
        _RULES[k] = Rules(*paths)
    return _RULES[k]


class Refused(Exception):
    """a file whose sha16 is not the one its manifest names (card rule 14)"""


class L0B:
    """the built days of one l0b root: folders by rule 3, manifests by rule 4, files checked by rule 14"""

    def __init__(self, root=None):
        self.root = root_dir(root); self.read = {}
        self.names = set(os.listdir(self.root)); self.mf = {}

    def folder(self, d, P):
        best = None
        for f in self.names:
            m = re.match(r'^%s(?:_r(\d+))?$' % d, f)
            if m and os.path.isfile(os.path.join(self.root, f, 'parts', P + '.manifest.tsv')):
                n = int(m.group(1) or 1)
                best = (n, f) if best is None or n > best[0] else best                       # M:r3_the_highest_r
        return best[1] if best else None

    def manifest(self, d, P):
        if (d, P) in self.mf:
            return self.mf[(d, P)]
        f = self.folder(d, P)
        if f is None:
            self.mf[(d, P)] = None
            return None                                                                      # M:r4a_not_built
        with open(os.path.join(self.root, f, 'parts', P + '.manifest.tsv')) as fh:
            h = fh.readline().rstrip('\n').split('\t'); v = fh.readline().rstrip('\n').split('\t')
        m = dict(zip(h, v)); m['folder'] = f; m['path'] = os.path.join(self.root, f, P + '.tsv.gz')
        self.mf[(d, P)] = m
        return m

    def lines(self, m):
        """the data lines of a manifest's file, after its sha16 check; the banner's edition sha16"""
        with open(m['path'], 'rb') as fh:
            b = fh.read()
        got = hashlib.sha256(b).hexdigest()[:16]
        if got != m['file_sha16']:
            raise Refused('%s has sha16 %s, its manifest names %s' % (m['path'], got, m['file_sha16']))   # M:r14_changed_file_refused
        self.read[m['path']] = got
        f = io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(b)), encoding='utf-8', newline='\n')
        ban = f.readline().rstrip('\n'); f.readline()
        ed = ban.split('; producer ')[1].split(' ')[2] if '; producer ' in ban else ''
        return ed, (line.rstrip('\n') for line in f)


def _num(v):
    """a finite number's float, or None (rule 7)"""
    try:
        x = float(v)
    except ValueError:
        return None
    return x if x == x and x not in (float('inf'), float('-inf')) else None


def summarize(lines, P, rules, d, keep=None):
    """one day's file of P: {(name, owner): [sizes (np sorted), n0, n_none, n_empty, ka, late, rows, n_neg, n_same]}; n0 the zeros that
    are not the none value (the funding rate's, sizes); late = [(known_at, size or 'Z' or 'N' (the none value), negative 0 or 1,
    unchanged 0 or 1)] for the values known after the day's end (rule 8 decides at each D); unchanged: the value equals the row just
    before it of the same name and owner (the file's order: name, owner, as_of), an empty row breaks it (rule 19); negative: a size of
    a value below 0 (rule 21); a name of fifths NO is not kept (rule 5)"""
    out = {}; end = day_start(shift(d, 1)); memo = {}
    for line in lines:
        if not line:
            continue
        name, who, aso, v, ka, st, rs, fl = line.split('\t')
        mk = (name, who) if rules.by_owner(P, name) else name
        c = memo.get(mk)
        if c is None:
            c = memo[mk] = rules.classify_for(P, name, who)                                  # M:r6e_by_owner
        if c[1]['written'] != 'yes':
            continue                                                                         # M:r5_listed_no_never_read
        if keep is not None:
            keep.setdefault((name, who), []).append((int(aso), v, ka, st, rs, fl))
        o = out.get((name, who))
        if o is None:
            o = out[(name, who)] = [[], 0, 0, 0, None, [], 0, 0, 0, None, [], [0, 0.0, 0.0, 0.0, 0.0, 0.0], None, []]
        o[6] += 1
        if c[1]['fifth'] != 'yes':
            continue
        ia = int(aso); xm = _num(v) if v != '' else None
        if ia % 60000000 == 0:
            pm = o[12]
            if xm is not None and pm is not None and pm[0] == ia - 60000000:
                a = o[11]; a[0] += 1; a[1] += pm[1]; a[2] += xm; a[3] += pm[1] * pm[1]; a[4] += xm * xm; a[5] += pm[1] * xm   # M:r19b_lag1_pairs
            o[12] = (ia, xm) if xm is not None else None
        if ia % rules.step.get((P, name), 60 * US):
            continue                                                                         # M:r7b_own_clock (edition 9: every step of the name's clock)
        x = xm
        if x is None or ka == '':
            o[3] += 1; o[9] = None; continue                                                 # M:r7_empty_left_out M:r19_an_empty_breaks_unchanged
        k = int(ka); none = c[2]
        z = 'N' if none is not None and x == float(none) else ('Z' if x == 0 else abs(x))   # M:r9_none_class M:r10_sizes
        g = 1 if (z != 'N' and x < 0) else 0                                                 # M:r21_a_negative_size
        s = 1 if (o[9] is not None and x == o[9]) else 0                                     # M:r19_unchanged
        o[9] = x
        if k >= end:
            o[5].append((k, z, g, s)); continue
        if z == 'N':
            o[2] += 1
        elif z == 'Z':
            o[1] += 1
        else:
            o[0].append(z)
            (o[10] if g else o[13]).append(z)                                                # M:r12c_the_sizes_by_sign
        o[7] += g; o[8] += s
        o[4] = k if o[4] is None or k > o[4] else o[4]
    for key in list(out):
        o = out[key]
        out[key] = [np.sort(np.array(o[0], dtype=np.float64))] + o[1:9] + [np.sort(np.array(o[10], dtype=np.float64)), o[11], np.sort(np.array(o[13], dtype=np.float64))]
    return out


def summary(src, d, P, rules, cache=None, key='', keep=None):
    """the summary of (d, P), from the cache when it holds the same file under the same key; None when d is not built for P"""
    m = src.manifest(d, P)
    if m is None:
        return None
    path = None
    if cache:
        path = os.path.join(cache, d, '%s__%s__%s.pkl' % (P, m['file_sha16'], key))
        if os.path.isfile(path) and keep is None:
            with open(path, 'rb') as fh:
                got = pickle.load(fh)
            if got['file'] == m['file_sha16'] and got['key'] == key:
                src.read[m['path']] = m['file_sha16']
                return got
    ed, lines = src.lines(m)
    got = dict(day=d, producer=P, file=m['file_sha16'], key=key, edition=ed, folder=m['folder'], rows=summarize(lines, P, rules, d, keep))
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        try:
            lk = open(path + '.lock', 'x'); lk.close()
        except FileExistsError:
            return got
        with open(path + '.part', 'xb') as fh:
            pickle.dump(got, fh, protocol=4)
        if not os.path.exists(path):
            os.rename(path + '.part', path)
    return got


def _windows(windows):
    return sorted(set(windows or (WIN,) + WOFF) | {WIN})


def _key(rules):
    return hashlib.sha256(('%s;%s;%s' % (sha16(os.path.abspath(__file__)), rules.key, FMT)).encode()).hexdigest()[:16]


def record(sums, days, who_key, D0, mc, mco):
    """the scale of one (M, owner) over a filled window's day summaries: (cuts, min_count_off cuts or None, (n, n_none, n_empty), ka,
    editions, (n_neg, n_same, distinct, top, type, signed))"""
    arrs, n0, nN, ne, ka, eds, ng, ns, negs, poss, acc = [], 0, 0, 0, None, set(), 0, 0, [], [], [0, 0.0, 0.0, 0.0, 0.0, 0.0]
    for d in days:
        sm = sums[d]; eds.add(sm['edition']); p = sm['rows'].get(who_key)
        if p is None:
            continue
        arrs.append(p[0]); n0 += p[1]; nN += p[2]; ne += p[3]; ng += p[7]; ns += p[8]; negs.append(p[9]); poss.append(p[11])
        acc = [acc[i] + p[10][i] for i in range(6)]
        ka = p[4] if ka is None or (p[4] is not None and p[4] > ka) else ka
        late = []
        for k, z, g, s in p[5]:
            if k <= D0:                                                                      # M:r8_known_by_D_00_00
                if z == 'N':
                    nN += 1
                elif z == 'Z':
                    n0 += 1
                else:
                    late.append(z)
                    (negs if g else poss).append(np.array([z], dtype=np.float64))
                ng += g; ns += s
                ka = k if ka is None or k > ka else ka
        if late:
            arrs.append(np.array(late, dtype=np.float64))
    if n0:
        arrs.append(np.zeros(n0, dtype=np.float64))                                          # M:r10_a_zero_not_the_none_value_is_a_size
    a = np.sort(np.concatenate(arrs)) if arrs else np.zeros(0)
    sg = 2 if 0 < ng < len(a) else 1
    q = FR.cuts(a, mc, nN, sg)                                                               # M:r11_too_few M:r12_one_value M:r12b_the_cuts
    qo = FR.cuts(a, mco, nN, sg) if mco else None                                            # M:r11_min_count_off
    t = (ng, ns) + FR.runs(a) + FR.counts(a) + FR.type_of(a, nN, ng, ns)                    # M:r19_the_counts M:r20_the_type M:r21_signed
    neg = np.sort(np.concatenate(negs)) if negs else np.zeros(0)
    cs = None
    if sg == 2 and not isinstance(q, str):
        pos = np.sort(np.concatenate(poss)) if poss else np.zeros(0)
        _, mi, pl = FR.cuts_signed(neg, pos, mc, nN)
        cs = (q, mi if mi[1] is None else (q, FR.FALLBACK), pl if pl[1] is None else (q, FR.FALLBACK))   # M:r12c_sides_fall_back_to_this_pooled
    n_, sx, sy, sxx, syy, sxy = acc; lag1 = None
    if n_ >= 2:
        vx, vy = n_ * sxx - sx * sx, n_ * syy - sy * sy
        lag1 = round((n_ * sxy - sx * sy) / (vx * vy) ** 0.5, 4) if vx > 0 and vy > 0 else None                # M:r19b_lag1
    return q, qo, (len(a), nN, ne), ka, eds, t, cs, lag1


def _rows8(pre, who, d0, rec, s, none, mc, filled, typed=False):
    """the rows of one window (rule 13); typed: the 14-day window's type rows too (rules 19 to 21)"""
    out = {}; tf = (TFIELDS + SFIELDS) if typed else ()
    if s['fifth'] != 'yes':
        for f in FIELDS + tf:
            out[pre + '|' + f] = (who, d0, None, d0, False, s['reason'], '')                 # M:r5_never_cut
        return out
    nrow = (who, d0, FR.num(none), d0, False, None, '') if none is not None else (who, d0, None, d0, False, 'NO_NONE_CLASS', '')
    if not filled:
        out[pre + '|none'] = nrow
        for f in CUTF + ('n', 'n_none', 'n_empty') + tf:
            out[pre + '|' + f] = (who, d0, None, d0, False, 'NOT_FILLED', '')                # M:r4_not_filled
        out[pre + '|min_count'] = (who, d0, mc, d0, False, None, '')
        return out
    q, qo, cnt, ka, eds, t, cs, lag1 = rec
    t = t + _sides(cs, q) + (lag1, None if lag1 is None else ('yes' if lag1 >= SLOW_R else 'no'))
    cka = ka if ka is not None else d0; fl = 'EDITIONS_MIXED' if len(eds) > 1 else ''       # M:r13_known_at M:r13_editions_mixed
    out[pre + '|none'] = (who, d0, nrow[2], cka, False, nrow[5], fl)
    for i, f in enumerate(CUTF):
        out[pre + '|' + f] = (who, d0, None, cka, False, q, fl) if isinstance(q, str) else (
            (who, d0, q[i], cka, False, None, fl) if q[i] is not None else (who, d0, None, cka, False, FR.EMPTY, fl))   # M:r12b_empty_grade_row
    for i, f in enumerate(('n', 'n_none', 'n_empty')):
        out[pre + '|' + f] = (who, d0, cnt[i], cka, False, None, fl)
    out[pre + '|min_count'] = (who, d0, mc, cka, False, None, fl)
    for i, f in enumerate(tf):
        if f in SFIELDS[:8]:
            v, why, sfl = t[i]
            out[pre + '|' + f] = (who, d0, v, cka, False, why, _flags(fl, sfl))           # M:r12c_the_side_rows
            continue
        if f in ('lag1', 'slow') and t[i] is None:
            out[pre + '|' + f] = (who, d0, None, cka, False, 'NO_PAIRS', fl)                  # M:r19b_no_pairs
            continue
        if f in GF and isinstance(q, str):
            out[pre + '|' + f] = (who, d0, None, cka, False, q, fl)                          # M:r19_no_cuts_no_counts
        else:
            out[pre + '|' + f] = (who, d0, t[i], cka, False, None, fl)                       # M:r19_the_type_rows
    return out


def _sides(cs, q):
    """the 8 side rows' (value, reason, flag): minus c1..c4 then plus c1..c4 (rule 12c)"""
    if cs is None:
        why = q if isinstance(q, str) else 'NOT_SIGNED'
        return tuple((None, why, '') for _ in range(8))
    out = []
    for c, fb in (cs[1], cs[2]):
        for i in range(4):
            out.append((c[i], None, fb or '') if c[i] is not None else (None, FR.EMPTY, fb or ''))
    return tuple(out)


def _flags(*parts):
    got = set()
    for p in parts:
        got |= {x for x in (p or '').split(',') if x}
    return ','.join(sorted(got))


def fifth_row(who, aso, v, ka, st, rs, fl, rec14, none, s, d0, filled):
    """the fifth of one row of D (rule 16): (who, as_of, class or None, known_at, stale, reason, flags)"""
    k = int(ka) if ka != '' else aso
    if s['fifth'] != 'yes':
        return (who, aso, None, k, st == '1', s['reason'], '')                               # M:r5_never_cut
    if not filled:
        q, cka, cfl = 'NOT_FILLED', d0, ''
    else:
        q, cka, cfl = rec14[0], (rec14[3] if rec14[3] is not None else d0), ('EDITIONS_MIXED' if len(rec14[4]) > 1 else '')
    k2 = max(k, cka)
    if v == '':
        return (who, aso, None, k2, st == '1', rs or 'NOT_A_NUMBER', '')                     # M:r16_empty_its_reason
    if _num(v) is None:
        return (who, aso, None, k2, st == '1', 'NOT_A_NUMBER', '')                           # M:r16_not_a_number
    cs = rec14[6] if filled else None
    c, why = FR.grade_signed(Decimal(repr(float(v))), cs, none) if cs else FR.grade(Decimal(repr(float(v))), q, none)   # M:r16_the_grade M:r12c_a_signed_value_on_its_side
    if c is None:
        return (who, aso, None, k2, st == '1', why, '')                                      # M:r16_no_scale_empty
    return (who, aso, c, k2, st == '1', None, _flags(fl, cfl))                               # M:r16_flags_pass


def _core(a):
    """one producer of D: ({name: [row]}, {file: sha16}) (rules 1 to 18)"""
    D, P, windows, classes, cache, root, paths, owners, at_us = a
    rules = rules_of(paths); src = L0B(root); key = _key(rules); d0 = day_start(D); windows = _windows(windows)
    keep = {} if (classes or at_us is not None) else None
    sD = summary(src, D, P, rules, cache, key, keep)                                        # M:r14_D_read_first
    if sD is None:
        return {}, src.read
    built = {k: all(src.manifest(shift(D, -j), P) is not None for j in range(1, k + 1)) for k in windows}   # M:r4a_each_window_by_itself
    kread = max([k for k in windows if built[k]], default=0)
    sums = {}
    for j in range(1, kread + 1):
        d = shift(D, -j); sums[d] = summary(src, d, P, rules, cache, key)                   # M:r2_D-k_to_D-1
    has = {d: {nm for (nm, w) in sm['rows']} for d, sm in sums.items()}
    back = [shift(D, -j) for j in range(1, kread + 1)]; fmemo = {}
    out = {}
    for (name, who) in sorted(sD['rows']):
        if owners is not None and who not in owners:
            continue
        if '|' in name:
            raise ValueError('a metric name holding |: %s %s' % (P, name))                    # M:r13_no_bar_in_a_name
        sid, s, none = rules.classify_for(P, name, who)                                     # M:r6e_by_owner
        yes = s['fifth'] == 'yes'
        filled = fmemo.get(name)
        if filled is None:
            filled = fmemo[name] = {k: built[k] and all(name in has[d] for d in back[:k]) for k in windows}   # M:r4b_the_name_in_every_day
        if who != 'MARKET':
            filled = {k: filled[k] and all((name, who) in sums[d]['rows'] for d in back[:k]) for k in windows}   # M:r4c_the_coin_in_every_day (the JUDGE 22:02:52Z)
        mc = int(s['min_count_market'] if who == 'MARKET' else s['min_count']) if yes else None   # M:r11_coin_100_market_2016
        if yes and who == 'MARKET' and (P, name) in rules.fires:
            mc = int(s['min_count_fires'])                                                   # M:r11b_fires_market_100 (O16)
        mco = int(s['min_count_off']) if (yes and who != 'MARKET') else None
        recs = {}
        for k in windows:
            pre = '%s.%s' % (P, name) + ('' if k == WIN else '|w%d_off' % k)                 # M:r17_a_variant_changes_one_thing
            days = [shift(D, -j) for j in range(1, k + 1)]
            rec = record(sums, days, (name, who), d0, mc, mco if k == WIN else None) if (filled[k] and yes) else None   # M:r15_cuts_once
            recs[k] = rec
            for nm, row in _rows8(pre, who, d0, rec, s, none, mc, filled[k], k == WIN).items():
                out.setdefault(nm, []).append(row)
        if who != 'MARKET':
            pre = '%s.%s|min_count_off' % (P, name); rec = recs[WIN]
            if not yes:
                rows = {pre + '|' + f: (who, d0, None, d0, False, s['reason'], '') for f in CUTF + ('min_count',)}
            elif not filled[WIN]:
                rows = {pre + '|' + f: (who, d0, None, d0, False, 'NOT_FILLED', '') for f in CUTF}
                rows[pre + '|min_count'] = (who, d0, mco, d0, False, None, '')
            else:
                qo, cka = rec[1], (rec[3] if rec[3] is not None else d0); fl = 'EDITIONS_MIXED' if len(rec[4]) > 1 else ''
                rows = {pre + '|' + f: ((who, d0, None, cka, False, qo, fl) if isinstance(qo, str) else (
                        (who, d0, qo[i], cka, False, None, fl) if qo[i] is not None else (who, d0, None, cka, False, FR.EMPTY, fl)))
                        for i, f in enumerate(CUTF)}                                         # M:r12b_empty_grade_row (min_count_off)
                rows[pre + '|min_count'] = (who, d0, mco, cka, False, None, fl)
            for nm, row in rows.items():
                out.setdefault(nm, []).append(row)
        if keep is not None:
            rws = keep.get((name, who), [])
            if at_us is not None:
                rws = [r for r in rws if r[0] <= at_us][-1:]                                  # M:r18_the_row_at_or_before_e
            for aso, v, ka, st, rs, fl in rws:
                out.setdefault('%s.%s' % (P, name), []).append(fifth_row(who, aso, v, ka, st, rs, fl, recs[WIN], none, s, d0, filled[WIN]))
    return out, src.read


def _summ(a):
    d, P, cache, root, paths = a
    rules = rules_of(paths); src = L0B(root)
    sm = summary(src, d, P, rules, cache, _key(rules))
    return (d, P, None if sm is None else len(sm['rows']))


def _manifest(read, paths):
    lines = ['l0b %s@%s' % (os.path.relpath(p, os.path.dirname(os.path.dirname(os.path.dirname(p)))), h) for p, h in read.items()]
    lines += ['rules %s@%s' % (os.path.basename(p), sha16(p)) for p in paths]
    return ''.join(l + '\n' for l in sorted(set(lines)))


def day(D, windows=None, workers=1, classes=False, cache=None, root=None, producers=None, settings=None, catalogue=None, lvset=None, e1=None,
        listing=None):
    """every metric of D: ({name: [row]}, manifest) (card part 2)"""
    rules = Rules(settings, catalogue, lvset, e1, listing); paths = rules.paths
    prods = [p for p in rules.prods if producers is None or p in producers]
    tasks = [(D, P, windows, classes, cache, root, paths, None, None) for P in prods]
    if workers > 1:
        import multiprocessing as mp
        with mp.get_context('spawn').Pool(workers) as pool:
            if cache:
                kmax = max(_windows(windows)); src = L0B(root)
                need = [(shift(D, -j), P, cache, root, paths) for P in prods for j in range(0, kmax + 1) if src.manifest(shift(D, -j), P) is not None]
                pool.map(_summ, need, chunksize=1)
            res = pool.map(_core, tasks, chunksize=1)
    else:
        res = [_core(t) for t in tasks]
    out, read = {}, {}
    for o, r in res:
        for k, v in o.items():
            out.setdefault(k, []).extend(v)
        read.update(r)
    return out, _manifest(read, paths)


def at(e_us, coin, windows=None, cache=None, root=None, producers=None, settings=None, catalogue=None, lvset=None, e1=None, listing=None):
    """the cut rows of the day of e for the coin and MARKET and the fifth of each metric at e: ({name: [rows]}, manifest)"""
    D = day_of(e_us); rules = Rules(settings, catalogue, lvset, e1, listing); out, read = {}, {}
    for P in [p for p in rules.prods if producers is None or p in producers]:
        o, r = _core((D, P, windows, True, cache, root, rules.paths, {coin, 'MARKET'}, e_us))
        for k, v in o.items():
            out.setdefault(k, []).extend(v)
        read.update(r)
    return out, _manifest(read, rules.paths)


def producer_files(rules=None):
    rules = rules or Rules()
    return [os.path.abspath(__file__), os.path.abspath(FR.__file__), os.path.abspath(ST.__file__)] + rules.paths


def stamp_rows(name, rows, manifest_text, D, rules=None):
    """the 8 stamps of each row through the stamper (card part 2); source = the manifest of the files read, by its sha16"""
    src = [('SOURCE_FIFTHS_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    pf = producer_files(rules)
    return [ST.stamp('%s:%s' % (name, who), v, pf, src, P, ka, None, STALE_S, st, rs, [x for x in (fl or '').split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]


MCOLS = ['producer', 'name', 'kind', 'unit', 'scope', 'fifths', 'setting', 'written', 'none_value', 'none_rule', 'market_floor', 'in_catalogue',
         'reason', 'list_why']


def metrics(rules=None):
    """the class of every name of the list (card rules 5 and 6): [dict of MCOLS]"""
    rules = rules or Rules(); out = []
    for (P, name), l in sorted(rules.lst.items()):
        sid, s, none = rules.classify(P, name)
        out.append(dict(producer=P, name=name, kind=l['kind'], unit=l['unit'], scope=l['scope'], fifths=l['fifths'], setting=sid,
                        written=s['written'], none_value=s['none_value'] if s['fifth'] == 'yes' else '', none_rule=rules.how.get((P, name), '5'),
                        market_floor=(s['min_count_fires'] if (P, name) in rules.fires else s['min_count_market']) if s['fifth'] == 'yes' else '',
                        in_catalogue='yes' if (P, name) in rules.cat else 'no', reason=s['reason'],
                        list_why=' '.join(l['fifths_why'].split())))
    return out


TCOLS = ['metric', 'producer', 'name', 'scope', 'unit', 'kind', 'none_value', 'none_rule', 'type', 'signed', 'owners', 'measured',
         'NEVER_CHANGES', 'FEW_DISTINCT', 'MOSTLY_ZERO', 'CONTINUOUS', 'NO_VALUES', 'NOT_FILLED', 'signed_owners', 'cut', 'cut_FEW_VALUES',
         'cut_ONE_VALUE', 'empty', 'none_share_med', 'neg_share_med', 'same_share_med', 'distinct_med', 'top_share_med', 'rule', 'differs']
DCOLS = ['metric', 'owner', 'type', 'signed', 'n', 'n_none', 'n_empty', 'n_neg', 'n_same', 'distinct', 'top', 'c1', 'c2', 'c3', 'c4', 'empty']
RULE = {'CONTINUOUS': 'none apart (grade 0); grades 1 to 5 where the middle of each size\'s share of the 14 days falls: the plain fifths, 20 percent each',
        'MOSTLY_ZERO': 'none apart (grade 0), at least half of the valued minutes; grades 1 to 5 how big when not none: the fifths of the sizes',
        'FEW_DISTINCT': 'none apart (grade 0); one grade per size, where the middle of its share falls; a grade with no size has no cut (EMPTY_GRADE)',
        'NEVER_CHANGES': 'no fifth: only the none value (FEW_VALUES) or one number (ONE_VALUE)',
        'NO_VALUES': 'no fifth: no base (no number in the 14 days)',
        'NOT_MEASURED': 'no owner with a measured base'}


def _med(xs):
    xs = sorted(xs)
    return '' if not xs else str(round(float(xs[(len(xs) - 1) // 2] + xs[len(xs) // 2]) / 2, 4))


def types(D, detail=None, root=None, cache=None, workers=1):
    """the types draft of D's 14-day window (rules 19 to 21): [dict of TCOLS]; writes the (metric, owner) rows to detail (a new file)"""
    out, man = day(D, windows=(WIN,), workers=workers, cache=cache, root=root)
    rules = Rules(); per = {}
    for nm, rows in out.items():
        if '|' not in nm:
            continue
        M, f = nm.split('|', 1)
        if f in FIELDS or f in TFIELDS:
            for r in rows:
                per.setdefault(M, {}).setdefault(r[0], {})[f] = (r[2], r[5])
    res, det = [], []
    for M in sorted(per):
        P, name = M.split('.', 1); l = rules.lst.get((P, name), {}); sid, s, none = rules.classify(P, name)
        if s['fifth'] != 'yes':
            continue
        cnt = {t: 0 for t in FR.TYPES + ('NO_VALUES', 'NOT_FILLED')}; sh = {k: [] for k in ('none', 'neg', 'same', 'distinct', 'top')}
        cuts = {'cut': 0, 'FEW_VALUES': 0, 'ONE_VALUE': 0}; nempty = 0; signed = 0; owners = per[M]
        for who in sorted(owners):
            o = owners[who]; ty = o['type']
            g = {f: o[f][0] for f in FIELDS + TFIELDS}
            c = [o[f][0] if o[f][0] is not None else (o[f][1] or '') for f in CUTF]
            has = all(o[f][1] in (None, FR.EMPTY) for f in CUTF)
            tl = ['c%d' % (i + 1) for i, f in enumerate(CUTF) if o[f][1] == FR.EMPTY] if has else []   # M:r23_c2_the_empty_cuts
            det.append(dict(metric=M, owner=who, type=ty[0] if ty[0] is not None else ty[1], signed=g['signed'] or '',
                            **{f: '' if g[f] is None else str(g[f]) for f in ('n', 'n_none', 'n_empty', 'n_neg', 'n_same', 'distinct', 'top')},
                            c1=str(c[0]), c2=str(c[1]), c3=str(c[2]), c4=str(c[3]), empty=';'.join(tl)))
            if ty[0] is None:
                cnt['NOT_FILLED'] += 1; continue
            cnt[ty[0]] += 1; signed += g['signed'] == 'yes'
            if has:
                cuts['cut'] += 1; nempty += bool(tl)
            elif o['c1'][1] in cuts:
                cuts[o['c1'][1]] += 1
            rows_ = g['n'] + g['n_none']
            if ty[0] != 'NO_VALUES' and rows_:
                sh['none'].append(g['n_none'] / rows_); sh['neg'].append(g['n_neg'] / rows_); sh['same'].append(g['n_same'] / rows_)
                sh['distinct'].append(g['distinct'])
                if g['n']:
                    sh['top'].append(g['top'] / g['n'])
        meas = {t: cnt[t] for t in FR.TYPES}
        mt = max(FR.TYPES, key=lambda t: (meas[t], -FR.TYPES.index(t))) if sum(meas.values()) else 'NOT_MEASURED'   # M:r20e_the_metric_type
        diff = sorted(w for w in owners if owners[w]['type'][0] in FR.TYPES and owners[w]['type'][0] != mt)
        res.append(dict(metric=M, producer=P, name=name, scope=l.get('scope', ''), unit=l.get('unit', ''), kind=l.get('kind', ''),
                        none_value=s['none_value'], none_rule=rules.how.get((P, name), ''), type=mt, signed='yes' if signed else 'no',
                        owners=str(len(owners)), measured=str(sum(meas.values())), signed_owners=str(signed), empty=str(nempty),
                        cut=str(cuts['cut']), cut_FEW_VALUES=str(cuts['FEW_VALUES']), cut_ONE_VALUE=str(cuts['ONE_VALUE']),
                        none_share_med=_med(sh['none']), neg_share_med=_med(sh['neg']), same_share_med=_med(sh['same']),
                        distinct_med=_med(sh['distinct']), top_share_med=_med(sh['top']),
                        rule=RULE[mt] + ('; the sign kept: -5 to -1 below 0' if signed else ''),
                        differs=('%d: ' % len(diff) + ','.join(diff[:8]) + (' ...' if len(diff) > 8 else '')) if diff else '',
                        **{t: str(cnt[t]) for t in cnt}))
    if detail:
        with open(detail, 'x') as fh:
            fh.write('# FIFTHS types per (metric, owner), the 14 days before %s, by prod_FIFTHS_v8.py types (prod_FIFTHS_v8.py@%s). PAPER F258.\n'
                     % (D, sha16(os.path.abspath(__file__))))
            fh.write('\t'.join(DCOLS) + '\n')
            for r in det:
                fh.write('\t'.join(r[k] for k in DCOLS) + '\n')
    return res


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'metrics':
        R = Rules(); rows = metrics(R)
        print('# FIFTHS_METRICS_V7.tsv (the JUDGE lane FIF, 6 Oct 2026, by edition 8: every YES number has a none value, the record\'s or 0; F02 retired): the class of every name of the list of record by card rules 5, 6 and 11b '
              '(none_rule 6a LEVELS, 6b E1 measures, 6c 0; market_floor: the floor of its MARKET rows, 100 by O16), '
              'written by prod_FIFTHS_v8.py metrics (prod_FIFTHS_v8.py@%s; %s). PAPER F258.' % (sha16(os.path.abspath(__file__)),
              '; '.join('%s@%s' % (os.path.basename(p), sha16(p)) for p in R.paths)))
        print('\t'.join(MCOLS))
        for r in rows:
            print('\t'.join(r[k] for k in MCOLS))
    elif len(sys.argv) > 2 and sys.argv[1] == 'types':
        res = types(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, sys.argv[4] if len(sys.argv) > 4 else None,
                    os.environ.get('FIF_CACHE') or None, int(os.environ.get('FIF_WORKERS', '1')))
        print('# FIFTHS_TYPES_DRAFT (the JUDGE lane FIF): the type of every fifths-YES metric from the 14 days before %s, by prod_FIFTHS_v8.py types '
              '(prod_FIFTHS_v8.py@%s; fifths_rule_v1.py@%s). PAPER F258.' % (sys.argv[2], sha16(os.path.abspath(__file__)), sha16(os.path.abspath(FR.__file__))))
        print('\t'.join(TCOLS))
        for r in res:
            print('\t'.join(r[k] for k in TCOLS))
    else:
        print(__doc__)
