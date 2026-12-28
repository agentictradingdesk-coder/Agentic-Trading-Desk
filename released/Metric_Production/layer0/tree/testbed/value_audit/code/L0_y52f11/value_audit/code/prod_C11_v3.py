#!/usr/bin/env python3
"""prod_C11_v3.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 3 = prod_C11_v1.py fb99dca5e0bc155e with ONLY its producer import through code/edition_loader_v1.py, C13 = EL.load('C13'); no rule, line or name changed). Edition 1: prod_C11_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C11 level_distance, written from its card
registers/CARD_C11_V1.md (12 rules, OPEN O1 to O4 as applied) and its settings registers/SETTINGS_C11_V1.tsv (8 settings), nothing else.
Built on C13 minute_price (prod_C13_v1.py): it takes C13's rows of D-1 and D as arguments and reads no file of its own. Per roster coin,
one pass over the day's minutes keeping the running high, low, true range sum and the first crossings of the prior day's high and low;
at each minute end e: the distances of the close to the day high and low (pct and ATR), to the nearer one (signed), to the prior day's
high and low, and the side of the prior day's extreme crossed later. Exact (Fraction), each quotient rounded once to 12 decimal places,
half up, a tie away from zero. No clock, no randomness, no file written.
  day(D, inputs=None)          every setting at the 1,440 minute ends of D; inputs = {'C13': {D-1: C13 day rows, D: C13 day rows}};
                               when None C11 calls prod_C13_v1.day for D-1 and D itself
  at(e_us, coin, inputs=None)  the read at a moment e: every setting at the last full minute; beside ('<setting>.fire_second_off')
                               the day through the last minute end strictly before e with C13's 60 s ending at e as its newest minute
A row is (coin, as_of_us, value or None, known_at_us, stale, empty_reason, flags); value an int (S08) or a Decimal. stamp_rows() gives
the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL; C13 = EL.load('C13')  # edition 3: C13 through the loader (code/edition_loader_v1.py)
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C11_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
SIDS = [s['setting'] for s in SET]
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED'}; STALE_S = 60; DEC = 12
REFUSED = C13.REFUSED                                                                 # M:r12_checksum
PRODUCER = [os.path.abspath(__file__)] + C13.PRODUCER + [SETTINGS]


def q12(x):
    n, d = abs(x.numerator) * 10 ** DEC, x.denominator; q, r = divmod(n, d)
    if 2 * r >= d:
        q += 1                                                                        # M:r9_half_up_away_from_zero
    return Decimal(-q if x < 0 else q).scaleb(-DEC)


def index(*outs):
    """C13 rows (one or more days) -> {(coin, as_of): (close, high, low, known_at, flags) or (None, reason, stale)}"""
    ix = {}
    for out in outs:
        hi = {(r[0], r[1]): r for r in out.get('S02', [])}; lo = {(r[0], r[1]): r for r in out.get('S03', [])}
        for r in out.get('S01', []):
            k = (r[0], r[1])
            ix[k] = (None, r[5], bool(r[4])) if r[5] is not None else (r[2], hi[k][2], lo[k][2], r[3], [x for x in (r[6] or '').split(',') if x])
    return ix


def prior(rows):
    """the prior day's minutes read (rule 7): (its high, its low, its last close) or None"""
    v = [x for x in rows if x[0] is not None]                                         # M:r1_prior_day_minutes_read
    if not v:
        return None                                                                   # M:r7_no_prior_day
    return max(Fraction(x[1]) for x in v), min(Fraction(x[2]) for x in v), Fraction(v[-1][0])   # M:r7_prior_high_low


class Day:
    """one coin's day so far (rules 1 to 8), stepped minute by minute"""

    def __init__(self, pr):
        self.pr = pr; self.pc = pr[2] if pr else None                                  # M:r5_first_previous_close
        self.hi = self.lo = None; self.trs = Fraction(0); self.n = 0; self.ka = None; self.up = self.dn = None

    def step(self, x):
        cl, h, l = Fraction(x[0]), Fraction(x[1]), Fraction(x[2])
        self.hi = h if self.hi is None or h > self.hi else self.hi                    # M:r3_day_high
        self.lo = l if self.lo is None or l < self.lo else self.lo                    # M:r3_day_low
        self.trs += (max(h, self.pc) - min(l, self.pc)) if self.pc is not None else h - l   # M:r5_true_range
        self.pc = cl; self.n += 1; self.ka = x[3] if self.ka is None else max(self.ka, x[3])
        if self.pr:
            if self.up is None and h > self.pr[0]:
                self.up = self.n                                                      # M:r8_first_cross_up
            if self.dn is None and l < self.pr[1]:
                self.dn = self.n                                                      # M:r8_first_cross_down

    def rows(self, c, P, x):
        """the 8 rows at P for the coin's row x at P (already stepped)"""
        cl = Fraction(x[0]); fl = ','.join(sorted(x[4])); out = {}
        V = lambda v: (c, P, v, self.ka, False, None, fl)                             # M:r10_flags_known_at
        E = lambda rs: (c, P, None, P, False, rs, '')
        a, b = 100 * (self.hi - cl) / cl, 100 * (cl - self.lo) / cl                   # M:r4_pct_distances
        out['S01'], out['S02'] = V(q12(a)), V(q12(b))
        atr = self.trs / self.n                                                       # M:r5_atr_mean
        out['S03'] = V(q12((self.hi - cl) / atr)) if atr else E('NO_RANGE')           # M:r5_no_range
        out['S04'] = V(q12((cl - self.lo) / atr)) if atr else E('NO_RANGE')
        out['S05'] = V(q12(a) if a <= b else q12(-b))                                 # M:r6_nearer_signed
        if not self.pr:
            for s in ('S06', 'S07', 'S08'):
                out[s] = E('NO_PRIOR_DAY')
            return out
        out['S06'] = V(q12(100 * (self.pr[0] - cl) / cl)); out['S07'] = V(q12(100 * (cl - self.pr[1]) / cl))   # M:r7_prior_distances
        if self.up is None and self.dn is None:
            side = 0
        elif self.dn is None or (self.up is not None and self.up > self.dn):
            side = 1                                                                  # M:r8_up_later
        elif self.up is None or self.dn > self.up:
            side = -1
        else:
            side = 0                                                                  # M:r8_both_in_one_minute
        out['S08'] = V(side)
        return out


def empty_rows(c, P, x):
    return {s: (c, P, None, P, bool(x[2]), x[1], '') for s in SIDS}                    # M:r2_c13_reason_passes


def coin_day(c, ix, prior_ends, ends):
    """every setting of a coin at each minute end of ends (the day D), stepping its Day"""
    dy = Day(prior([ix.get((c, t), (None, 'NO_ROW', False)) for t in prior_ends])); out = []
    for P in ends:
        x = ix.get((c, P), (None, 'NO_ROW', False))
        if x[0] is None:
            out.append(empty_rows(c, P, x)); continue                                 # M:r1_skipped_minute
        dy.step(x); out.append(dy.rows(c, P, x))
    return out


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """every setting at the 1,440 minute ends of D (rule 12): ({name: [row]}, manifest text)"""
    Dp = C13.shift(D, -1); d0 = C13.day_start_us(D); ends = [d0 + k * MIN for k in range(1440)]; pends = [t - 1440 * MIN for t in ends]
    ro = C13.roster(D, forensics); coins = [c for c, s in ro[2]] if ro else []      # M:r12_roster
    if inputs is None:
        a, m1 = C13.day(Dp, store, packs, forensics, workers, expected); b, m2 = C13.day(D, store, packs, forensics, workers, expected)
        inputs = {'C13': {Dp: a, D: b}, 'manifest': m1 + m2}
    ix = index(*inputs['C13'].values()); out = {s: [] for s in SIDS}
    for c in coins:
        for rows in coin_day(c, ix, pends, ends):
            for s in SIDS:
                out[s].append(rows[s])
    return out, inputs.get('manifest', '')


def c13_points(coin, sym, pts, store=None, packs=None, expected=None):
    """C13's close, high and low of a coin at moments, each read by C13's own Coin on the moment's day"""
    out, src, by = {}, {}, {}
    for P in pts:
        by.setdefault(datetime.datetime.fromtimestamp(P // US, datetime.timezone.utc).strftime('%Y%m%d'), []).append(P)
    for d, ps in sorted(by.items()):
        cc = C13.Coin(coin, sym, d, store, packs, expected); src.update(cc.rt.sources); src.update(cc.rl.sources)
        for P in ps:
            r = cc.trades_at(P)
            out[(coin, P)] = (None, r[0], r[0] in C13.STALE_REASONS) if r[0] is not None else (r[1], r[2], r[3], r[5], ['%s:%s' % (f, coin) for f in r[6]])
    return out, src


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """the read at the moment e (rule 11): the coin named at the last full minute, the fire minute beside"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = C13.day_start_us(D); m_r = e_us - (e_us - d0) % MIN; before = m_r - MIN if m_r == e_us else m_r   # M:r11_strictly_before
    ro = C13.roster(D, forensics)
    if ro is None or coin not in [c for c, s in ro[2]]:
        return ({s: (coin, m_r, None, m_r, False, 'NO_ROSTER', '') for s in SIDS} if ro is None else {}), ''
    sym = dict(ro[2])[coin]; ends = [d0 + k * MIN for k in range(1440) if d0 + k * MIN <= m_r]; pends = [d0 - 1440 * MIN + k * MIN for k in range(1440)]
    if inputs is None:
        ix, files = c13_points(coin, sym, pends + ends + [e_us], store, packs, expected)
        man = ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in sorted(files.items())) + '%s@%s\n' % (os.path.basename(ro[0]), ro[1])
    else:
        ix, man = inputs['C13pts'], inputs.get('manifest', '')
    out = dict(coin_day(coin, ix, pends, ends)[-1])
    dy = Day(prior([ix.get((coin, t), (None, 'NO_ROW', False)) for t in pends]))
    for P in [t for t in ends if t <= before]:
        x = ix.get((coin, P), (None, 'NO_ROW', False))
        if x[0] is not None:
            dy.step(x)
    x = ix[(coin, e_us)]
    if x[0] is None:
        fr = empty_rows(coin, e_us, x)
    else:
        dy.step(x); fr = dy.rows(coin, e_us, x)                                       # M:r11_fire_minute_newest
    out.update({s + '.fire_second_off': r for s, r in fr.items()})
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest (C13's files), by name and sha16"""
    src = [('SOURCE_C11_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
