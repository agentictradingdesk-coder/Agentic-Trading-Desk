"""addon_contract_v1.py (EDGE1, EDITION 8, 18 Oct 2026; editions 1 6fe95d01f164365f, 2 f4ff7cdd45d8004c, 3 e855bb88f6a1848f, 4 d795d19a244d1231,
5 c49d864ecba9adae, 6 6800829f4a033b9f, 7 33e2152bd1dda1a3 kept; DRAFT in EDGE1's sandbox for EDGE2's review; placed in layer 0 only by the JUDGE).
EDITION 8 = the lead's ruling of 21:5xZ (PB5, TIMEX T4): NEEDS may hold addon_today = {GROUP: [names]}: in phase_b only, inp['x1_today'][GROUP]
  holds D's grid of those names (x1_grid's format), read after that group's D is written in the same pass (the day job runs it first and
  refuses the dependent group's D when it failed); None on the first-carry day (nothing is written there).
EDITION 7 = the lead's ruling of 21:2xZ: with NEEDS chunk = True the day job joins the chunks' partials BY KEY NAME: 'coin.<COIN>.*' is
  that coin's own (from the one chunk holding it), 'all.*' is the same array in every chunk (kept once), every other key is [chunk coins x
  ...] joined along axis 0 (a shape rule alone cannot tell a coin row from a day-wide array when a chunk holds one coin).
EDITION 6 = the lead's ruling of 21:1xZ (RUN1 jobs 16087, 16089): NEEDS may hold chunk = True (the producer's phase_a may be called per chunk
  of coins, inp['coins'] = the chunk; its test shows per-coin calls joined equal one call); without it the day job calls phase_a once with
  every coin. Partials are numpy arrays only (check_carry's rule).
EDITION 5 = the lead's rulings of 20:3xZ: the optional module functions stats(D, coins, partials, names) -> {label: array} (D's own
  statistics, written by the day job after phase_b to X1/stats/<GROUP>/<D>.npz), fit(D, coins, inp) (runs just before phase_b; phase_a
  never reads a fit or stats) and raw_checks(D, coins, partials, carry_in, inp) -> dict(header, rows, refuse) (RAWCHECK_X1_<D>_<G>.tsv);
  NEEDS may hold stats = {GROUP: ndays}; check_raw_checks checks the dict.
EDITION 4 = REVIEW_LEAD_EDGE2_CONTRACT_V1 edit (e5f44a989b0b434d) F1 to F3: a <coin> flag bit set on the MARKET row of a coin+market name
  is refused; an only:<SYMBOL> name whose symbol is not in D's coins is refused; an empty part in a '|' flag value is refused.
EDITION 3 = the lead's rulings of 20:2xZ: SCOPE has four values (PB3 Q1, PB2 Q4, PB4 1): 'coin' [len(coins) x points], 'market' [1 x points]
  written as MARKET, 'coin+market' [len(coins) + 1 x points] with MARKET the LAST row, 'only:<SYMBOL>' [1 x points] written as that coin
  (VOLX S07 to S10 'only:BTCUSDT'); a '<coin>' flag on a market or only: name is refused (EDGE2 E1); a str flag value may hold several
  values joined by '|', rendered as one word per value (DUPLICATE_ROW:CPI,DUPLICATE_ROW:PPI: PB5, EDGE2 E2); the optional fit(D, coins,
  inp) -> {label: array} for fitted parameters (PB2 Q2, PB3 Q4: the day job calls it, writes X1/fit/<GROUP>/<D>.parquet, passes inp['fit']).
EDITION 2 = REVIEW_LEAD_EDGE2_CONTRACT_V1 (344238286de0f60b) taken whole, the lead's rulings:
  C1 flags with a value: flag_words keep the card's text ('COVERAGE=<n>', 'DUPLICATE_ROW:<kind>', 'BAD_ROW:<coin>'); the bit says the flag
     is on; flag_args[word] holds the value per row (an integer array for '<n>', >= 0 where the bit is set; a str array for any other
     '<...>', non-empty where the bit is set); '<coin>' needs no array (the writer has the row's coin). The writer renders a row's flags as
     prod_stamper_v2's stamp() does: the rendered words sorted and joined by ',' (','.join(sorted(set(flags)))).
  C2 market-wide names: NAMES[Snn]['scope'] = 'coin' | 'market'; a market name's arrays are [1 x points], written with coin 'MARKET'.
  C3 word values: the word goes in value_txt (a numpy str array, dtype U), value stays NaN; a card that says int codes (PRODUCER_CALX_V1
     line 42) follows this at its next edition (CALX is moved to another day by the owner).
  C4 the first CARRY: the day job runs phase_a AND phase_b on D-1 with carry_in None and keeps only carry_out (D-1's names are not written).
  C5 label (str) and max_staleness_s (a number or None) required; C6 no duplicate reasons or flag words; C7 known_at before 2019-09-01
  (Binance futures' first month) is an unset array; C8 no duplicate coins, decimals an int and not a bool; C9 verify_cards hashes every
  card file against CARDS, check_needs checks NEEDS, check_carry checks carry_out; C10 the names message names the missing and the extra.
THE PRODUCER CONTRACT of the add-on (PRODUCER_BUILD_WORKPACKAGE_V1 section 3; ADDON_ARCHITECTURE_V4 sections 2 to 4 and 10), as code, so
builders, testers and the writer (addon_write_v1) check one thing in one place (WORKING_SESSION_V12 rule 32).

A producer module prod_<GROUP>_v1.py exposes:
  GROUP = '<GROUP>'; EDITION = 1
  CARDS = {'<ID>': ('team/RAWCHECK/notes/BUILD/<GROUP>/<ID>_V1.yaml', '<sha16 of the edition built>'), ...}   (the producer card too)
  NAMES = {'Snn': dict(label='snake_label', scope='coin'|'market', grid='5s'|'minute', kind='float'|'whole'|'word', decimals=None|0..15,
                        reasons=['NO_DATA', ...], flag_words=['SKIPPED_BAD_ROW', 'COVERAGE=<n>', ...], phase='A'|'B',
                        max_staleness_s=60 | None)}
  NEEDS = dict(readers={'book_ticker': ['t', 'arr', ...]}, year={'C13': ['S05']}, addon={}, files={}, window_days=0, carry=True)
  phase_a(D, coins, inp) -> partials          point-local work for the points after 00:00 of D up to 24:00 (no D-1 needed); days in parallel
  phase_b(D, coins, partials, carry_in, inp) -> (names, carry_out)
                                              the 00:00 points from carry_in (and a row of D's file stamped and received at exactly
                                              00:00:00.000000), every window that reaches into D-1, the final arrays; carry_in None =
                                              no CARRY (the card's own empty reason or flag)
  names = {'Snn': dict(value, empty, stale, known_at, flags[, flag_args][, value_txt])}, arrays [rows x points(grid)], rows = len(coins)
          for scope coin, 1 for scope market:
      value     float64, NaN exactly where empty > 0 (kind whole: integral floats; kind word: NaN, the word in value_txt)
      empty     int8, 0 = valued, k = reasons[k - 1]
      stale     int8, 0 or 1 (on empty rows as prod_stamper_v2's stamp() sets it; the writer's test compares, not this check)
      known_at  int64 microseconds, <= as_of (= the point u) on EVERY row, empty rows included; before 2019-09-01 = unset, refused
      flags     uint16 bit mask, bit k - 1 = flag_words[k - 1] (several flags on one row allowed), 0 = none
      flag_args {flag word with a value: array} (C1)
      value_txt (kind word only) numpy str array, '' where empty
  carry_out = dict of str -> numpy arrays of numbers or str (saved by the day job as X1/carry/<GROUP>/<D>.npz without pickle; its sha16 in
  D's manifest)
check_output(names, NAMES, D, coins) returns a list of problems (empty = the contract holds). The writer refuses on any problem.
"""
import datetime as _dt
import hashlib
import os
import re

import numpy as np

US = 1_000_000
STEP_US = {'5s': 5 * US, 'minute': 60 * US}
POINTS = {'5s': 17_280, 'minute': 1_440}
KINDS = ('float', 'whole', 'word')
SCOPES = ('coin', 'market', 'coin+market')
FIELDS = ('value', 'empty', 'stale', 'known_at', 'flags')
KNOWN_AT_FLOOR_US = 1567296000 * US          # 2019-09-01 00:00 UTC (C7)
FLAG_RE = re.compile(r'^([A-Z][A-Z0-9_]*)(?:([=:])<([a-z_]+)>)?$')


def day0_us(D):
    """00:00:00 UTC of D (YYYYMMDD) in microseconds"""
    d = _dt.datetime.strptime(str(D), '%Y%m%d').replace(tzinfo=_dt.timezone.utc)
    return int(d.timestamp()) * US


def grid(D, g):
    """the written points of D: 00:00:00, then every step to 23:59:55 (5s) or 23:59 (minute); as_of = u"""
    return day0_us(D) + np.arange(POINTS[g], dtype=np.int64) * STEP_US[g]


def grid_a(D, g):
    """the points phase A computes: the written points less 00:00, plus 24:00 (= D+1's 00:00, into the CARRY)"""
    return grid(D, g) + STEP_US[g]


def flag_parts(word):
    """'COVERAGE=<n>' -> ('COVERAGE', '=', 'n'); 'SKIPPED_BAD_ROW' -> ('SKIPPED_BAD_ROW', None, None); None when not a flag word"""
    m = FLAG_RE.match(word) if isinstance(word, str) else None
    return (m.group(1), m.group(2), m.group(3)) if m else None


def scope_ok(sc):
    return sc in SCOPES or (isinstance(sc, str) and sc.startswith('only:') and re.match(r'^[A-Z0-9]+$', sc[5:] or '-') is not None)


def scope_rows(sc, coins):
    """the row labels a name of scope sc is written with"""
    if sc == 'coin':
        return list(coins)
    if sc == 'market':
        return ['MARKET']
    if sc == 'coin+market':
        return list(coins) + ['MARKET']
    return [sc[5:]]


def needs_arg(word):
    p = flag_parts(word)
    return bool(p and p[1] and p[2] != 'coin')


def render_flags(bits, flag_words, args, coin):
    """one row's flags text as the writer writes it: each set word rendered (WORD, WORD=<value>, WORD:<value>), sorted, joined by ','"""
    out = []
    for k, w in enumerate(flag_words):
        if int(bits) >> k & 1:
            base, sep, a = flag_parts(w)
            if not sep:
                out.append(base)
            elif a == 'coin':
                out.append('%s%s%s' % (base, sep, coin))
            else:
                for one in str(args[w]).split('|'):          # several values of one word: one rendered word each (edition 3)
                    out.append('%s%s%s' % (base, sep, one))
    return ','.join(sorted(set(out)))


def check_spec(NAMES):
    p = []
    for s, sp in NAMES.items():
        if not (len(s) == 3 and s[0] == 'S' and s[1:].isdigit()):
            p.append('%s: a name is S01 to S99' % s)
        if not isinstance(sp.get('label'), str) or not sp.get('label'):
            p.append('%s: label (str) required' % s)
        if 'max_staleness_s' not in sp or not (sp['max_staleness_s'] is None or (isinstance(sp['max_staleness_s'], (int, float))
                                                                               and not isinstance(sp['max_staleness_s'], bool))):
            p.append('%s: max_staleness_s (a number or None) required' % s)
        if not scope_ok(sp.get('scope')):
            p.append('%s: scope is coin, market, coin+market or only:<SYMBOL>' % s)
        elif sp.get('scope') not in ('coin', 'coin+market') and any((flag_parts(x) or (0, 0, 0))[2] == 'coin' for x in (sp.get('flag_words') or [])):
            p.append('%s: a <coin> flag on a %s name (cards use <coin> on coin rows only)' % (s, sp.get('scope')))
        if sp.get('grid') not in STEP_US:
            p.append('%s: grid is 5s or minute' % s)
        if sp.get('kind') not in KINDS:
            p.append('%s: kind is float, whole or word' % s)
        d = sp.get('decimals')
        if d is not None and not (isinstance(d, int) and not isinstance(d, bool) and 0 <= d <= 15):
            p.append('%s: decimals None or an int 0 to 15' % s)
        r = sp.get('reasons')
        if not isinstance(r, (list, tuple)) or any((not isinstance(x, str)) or not re.match(r'^[A-Z][A-Z0-9_]*$', x) for x in r):
            p.append('%s: reasons is a list of UPPER words' % s)
        elif len(set(r)) != len(r):
            p.append('%s: a reason listed twice' % s)
        elif len(r) > 127:
            p.append('%s: more than 127 reasons' % s)
        f = sp.get('flag_words')
        if not isinstance(f, (list, tuple)) or any(flag_parts(x) is None for x in f):
            p.append('%s: flag_words is a list of UPPER words, each optionally =<x> or :<x>' % s)
        elif len(set(f)) != len(f):
            p.append('%s: a flag word listed twice' % s)
        elif len(f) > 16:
            p.append('%s: more than 16 flag words' % s)
        if sp.get('phase') not in ('A', 'B'):
            p.append('%s: phase is A (point-local) or B (windowed into D-1)' % s)
    return p


def check_output(names, NAMES, D, coins):
    """every rule of the contract on a producer's output for day D; returns the problems (empty list = PASS)"""
    p = check_spec(NAMES)
    coins = list(coins)
    if len(set(coins)) != len(coins):
        p.append('a coin listed twice in coins')
    if 'MARKET' in coins:
        p.append('MARKET is a scope (scope market), never a coin of the coin axis')
    miss, extra = sorted(set(NAMES) - set(names)), sorted(set(names) - set(NAMES))
    if miss or extra:
        p.append('names: missing %s, not declared %s' % (miss, extra))
    nc = len(coins)
    for s in sorted(set(names) & set(NAMES)):
        sp, o = NAMES[s], names[s]
        g = sp.get('grid')
        if g not in STEP_US or not scope_ok(sp.get('scope')):
            continue
        if sp['scope'].startswith('only:') and sp['scope'][5:] not in coins:
            p.append('%s: %s but %s is not in D\'s coins' % (s, sp['scope'], sp['scope'][5:])); continue
        u = grid(D, g)
        rlab = scope_rows(sp['scope'], coins)
        rows = len(rlab)
        shape = (rows, len(u))
        missf = [f for f in FIELDS if f not in o]
        if missf:
            p.append('%s: missing %s' % (s, missf)); continue
        want = dict(value=np.float64, empty=np.int8, stale=np.int8, known_at=np.int64, flags=np.uint16)
        bad_shape = False
        for f in FIELDS:
            a = o[f]
            if not isinstance(a, np.ndarray) or a.shape != shape:
                p.append('%s.%s: shape %s, want %s (scope %s)' % (s, f, getattr(a, 'shape', None), shape, sp['scope'])); bad_shape = True
            elif a.dtype != want[f]:
                p.append('%s.%s: dtype %s, want %s' % (s, f, a.dtype, np.dtype(want[f])))
        if bad_shape:
            continue
        v, e, st, ka, fl = (o[f] for f in FIELDS)
        nr = len(sp.get('reasons') or [])
        if (e < 0).any() or (e > nr).any():
            p.append('%s: empty codes outside 0 to %d' % (s, nr))
        if not np.isin(st, (0, 1)).all():
            p.append('%s: stale not 0 or 1' % s)
        fw = list(sp.get('flag_words') or [])
        nf = len(fw)
        if nf < 16 and (fl >> np.uint16(nf)).any():
            p.append('%s: flag bits beyond the %d flag words' % (s, nf))
        fa = o.get('flag_args', {}) or {}
        for w in fa:
            if w not in fw or not needs_arg(w):
                p.append('%s: flag_args[%s] is not a declared flag word with a value' % (s, w))
        for k, w in enumerate(fw):
            if not needs_arg(w):
                continue
            on = ((fl >> np.uint16(k)) & np.uint16(1)).astype(bool)
            a = fa.get(w)
            if a is None:
                if on.any():
                    p.append('%s: flag %s set on %d rows without flag_args' % (s, w, int(on.sum())))
                continue
            if not isinstance(a, np.ndarray) or a.shape != shape:
                p.append('%s: flag_args[%s] shape %s, want %s' % (s, w, getattr(a, 'shape', None), shape)); continue
            if flag_parts(w)[2] == 'n':
                if a.dtype.kind not in 'iu':
                    p.append('%s: flag_args[%s] holds integers' % (s, w))
                elif (a[on] < 0).any():
                    p.append('%s: flag_args[%s] below 0 where the flag is set' % (s, w))
            else:
                if a.dtype.kind != 'U':
                    p.append('%s: flag_args[%s] is a str array (dtype U)' % (s, w))
                elif (a[on] == '').any():
                    p.append('%s: flag_args[%s] empty where the flag is set' % (s, w))
                elif on.any() and any('' in x.split('|') for x in np.unique(a[on])):
                    p.append('%s: flag_args[%s] has an empty part in a \'|\' value' % (s, w))
        if sp['scope'] == 'coin+market':
            for k, w in enumerate(fw):
                if (flag_parts(w) or (0, 0, 0))[2] == 'coin' and ((fl[-1] >> np.uint16(k)) & np.uint16(1)).any():
                    p.append('%s: the <coin> flag %s is set on the MARKET row' % (s, w))
        if (ka < KNOWN_AT_FLOOR_US).any():
            p.append('%s: %d known_at before 2019-09-01 (unset; every row, empty rows too, has its known_at)' % (s, int((ka < KNOWN_AT_FLOOR_US).sum())))
        late = ka > u[None, :]
        if late.any():
            i, j = np.argwhere(late)[0]
            p.append('%s: known_at > as_of on %d rows (first row %s point %d)' % (s, int(late.sum()), rlab[i], j))
        kind = sp.get('kind')
        if kind == 'word':
            t = o.get('value_txt')
            if not isinstance(t, np.ndarray) or t.shape != shape or t.dtype.kind != 'U':
                p.append('%s: kind word needs value_txt, a str array (dtype U) of shape %s' % (s, shape))
            else:
                emp_txt = (t == '')
                if (emp_txt != (e > 0)).any():
                    p.append('%s: value_txt empty exactly where empty > 0 (%d rows differ)' % (s, int((emp_txt != (e > 0)).sum())))
            if not np.isnan(v).all():
                p.append('%s: kind word keeps value NaN (C3: the word is in value_txt)' % s)
        else:
            nanv = np.isnan(v)
            if (nanv != (e > 0)).any():
                p.append('%s: value NaN exactly where empty > 0 (%d rows differ)' % (s, int((nanv != (e > 0)).sum())))
            if np.isinf(v).any():
                p.append('%s: %d infinite values' % (s, int(np.isinf(v).sum())))
            if kind == 'whole':
                ok = ~nanv
                if (v[ok] != np.round(v[ok])).any():
                    p.append('%s: kind whole holds non-integral values' % s)
    return p


def check_needs(NEEDS):
    p = []
    if not isinstance(NEEDS, dict):
        return ['NEEDS is a dict']
    for k in ('readers', 'year', 'addon', 'files', 'window_days', 'carry'):
        if k not in NEEDS:
            p.append('NEEDS lacks %s' % k)
    for k in ('readers', 'year', 'addon', 'addon_today'):
        v = NEEDS.get(k, {})
        if not isinstance(v, dict) or any(not isinstance(a, str) or not isinstance(b, (list, tuple)) or any(not isinstance(x, str) for x in b)
                                          for a, b in v.items()):
            p.append('NEEDS[%s] is {str: [str, ...]}' % k)
    if not isinstance(NEEDS.get('files', {}), dict):
        p.append('NEEDS[files] is {key: path}')
    wd = NEEDS.get('window_days', 0)
    if not (isinstance(wd, int) and not isinstance(wd, bool) and wd >= 0):
        p.append('NEEDS[window_days] is an int >= 0')
    if not isinstance(NEEDS.get('carry', False), bool):
        p.append('NEEDS[carry] is True or False')
    if not isinstance(NEEDS.get('chunk', False), bool):
        p.append('NEEDS[chunk] is True or False')
    st = NEEDS.get('stats', {})
    if not isinstance(st, dict) or any(not isinstance(k, str) or not isinstance(v, int) or isinstance(v, bool) or v < 1 for k, v in st.items()):
        p.append('NEEDS[stats] is {GROUP: ndays >= 1}')
    extra = set(NEEDS) - {'readers', 'year', 'addon', 'files', 'window_days', 'carry', 'stats', 'chunk', 'addon_today'}
    if extra:
        p.append('NEEDS has unknown keys %s' % sorted(extra))
    return p


def check_raw_checks(rc):
    """raw_checks' result: dict(header=[str], rows=[[...] each as long as header], refuse=bool)"""
    if not isinstance(rc, dict) or set(rc) != {'header', 'rows', 'refuse'}:
        return ['raw_checks returns dict(header, rows, refuse)']
    p = []
    if not isinstance(rc['header'], (list, tuple)) or not all(isinstance(x, str) and x for x in rc['header']):
        p.append('raw_checks header is a list of column names')
    elif any(len(r) != len(rc['header']) for r in rc['rows']):
        p.append('raw_checks: a row not as long as the header')
    if not isinstance(rc['refuse'], bool):
        p.append('raw_checks refuse is True or False')
    return p


def check_carry(carry_out):
    """a dict of str -> numpy arrays of numbers, bools or str (np.savez and np.load(allow_pickle=False) round trip)"""
    if not isinstance(carry_out, dict):
        return ['carry_out is a dict']
    p = []
    for k, a in carry_out.items():
        if not isinstance(k, str) or not k:
            p.append('carry_out key %r is not a str' % (k,))
        if not isinstance(a, np.ndarray):
            p.append('carry_out[%s] is not a numpy array' % k)
        elif a.dtype.kind not in 'biufU':
            p.append('carry_out[%s] dtype %s (numbers, bools or str only: no object arrays)' % (k, a.dtype))
    return p


def sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def verify_cards(mod, root):
    """every CARDS entry hashed against its file under root (the repo forensics): a builder on an older edition is caught at once"""
    p = []
    for cid, (path, want) in getattr(mod, 'CARDS', {}).items():
        f = os.path.join(root, path)
        if not os.path.isfile(f):
            p.append('CARDS[%s]: %s not found' % (cid, path)); continue
        got = sha16(f)
        if got != want:
            p.append('CARDS[%s]: %s is %s now, the module was built on %s' % (cid, path, got, want))
    return p


def check_module(mod):
    """the module's own declarations: GROUP, EDITION, CARDS with sha16s, NAMES, NEEDS, phase_a, phase_b"""
    p = []
    for k in ('GROUP', 'EDITION', 'CARDS', 'NAMES', 'NEEDS', 'phase_a', 'phase_b'):
        if not hasattr(mod, k):
            p.append('module lacks %s' % k)
    if hasattr(mod, 'CARDS'):
        for cid, v in mod.CARDS.items():
            if not (isinstance(v, tuple) and len(v) == 2 and isinstance(v[1], str) and re.match(r'^[0-9a-f]{16}$', v[1])):
                p.append('CARDS[%s] is (path, sha16)' % cid)
    if hasattr(mod, 'NAMES'):
        p += check_spec(mod.NAMES)
    if hasattr(mod, 'NEEDS'):
        p += check_needs(mod.NEEDS)
    for fn, sig in (('fit', 'fit(D, coins, inp)'), ('stats', 'stats(D, coins, partials, names)'), ('raw_checks', 'raw_checks(D, coins, partials, carry_in, inp)')):
        if hasattr(mod, fn) and not callable(getattr(mod, fn)):
            p.append('%s is %s' % (fn, sig))
    return p
