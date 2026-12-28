#!/usr/bin/env python3
"""prod_A4_v3.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 3 = edition 2 (prod_A4_v2.py 9dc12f30db93a01e) with ONLY its import of A1
through code/edition_loader_v1.py 175ef84d1e97c41a (FOR ALL 21:41:50Z, FOR A1E 21:42:06Z, board gE): A1 = EL.load('A1'), the newest row of registers/PRODUCER_EDITIONS.tsv, never prod_A1_v2
by name. Every rule, value, setting and name unchanged. EDITION 2 FOLLOWS.
prod_A4_v2.py (A1E for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 2 = edition 1 (prod_A4_v1.py b48b0173966666a4) with ONLY its A1
computed through A1's edition in force, prod_A1_v2.py c9f813ba60f4ac20 (CARD_A1_V4.md rule 16, the stale stamp; registers/A1_EDITION_USE_V1.md
8cb0638a01931ed5, board PLAN_v54 item 2f): the one line 'import prod_A1_v2 as A1'; every rule, value, setting and name unchanged. EDITION 1:
prod_A4_v1.py (the A4 lane for the JUDGE, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF A4 liq_wave, written from its card
registers/CARD_A4_V3.md (15 rules) and its settings registers/SETTINGS_A4_V2.tsv (6 settings), nothing else. Built on A1: it reads A1's
market minutes (S12 long, S13 short: value, reason, flags, known_at, stale) through prod_A1_v1.day() for D-1 and D, each day once, and at a
fire A1's market long dollars of the 60 s ending at e, e - 60 s, ..., e - 840 s through prod_A1_v1.at(); it reads no file itself and stamps
through A1's stamper (prod_stamper_v2.py). No clock, no randomness, no file written: the same inputs give the same rows.
  day(D)          every setting at each of the 1,440 minute ends of D, for the market, with '<setting>.coverage' beside
  at(e_us, coin)  the read at a moment e: every setting at the last full minute (the rows of day()), with '<setting>.coverage' and, for
                  S01, S02, S03 and S06, '<setting>.fire_second_off' (the windows ending at e, e - 60 s, ...), switched off
Both return ({name: [row]} or {name: row}, the source manifest); a row is (MARKET, as_of_us, value or None, known_at_us, stale,
empty_reason, flags); stamp_rows() turns rows into the 8 stamps. A caller reading many fires of a day passes a1=a1_days(D) to at() so that A1's
days are read once. Every rule is one line marked '# M:r<n>_<name>' (the card's rule numbers).
  python3 -c "import prod_A4_v1 as A; out, man = A.day('20260917', workers=4); print(sum(len(v) for v in out.values()))"   (from code/)"""
import csv, datetime, hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
A1 = EL.load('A1')                                                                         # edition 3: A1 through the one loader (its newest passed edition)
RD, ST, US, MIN = A1.RD, A1.ST, A1.US, A1.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_A4_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
A1_SIDE = {'long': 'S12', 'short': 'S13'}                                                   # M:r1_a1_market_minute_of_the_side
FLOOR = 100000                                                                             # M:r2_floor_100000
MEM = 14                                                                                   # M:r9_memory_14_minutes
FIRE_SET = ('S01', 'S02', 'S03', 'S06')                                                    # M:r13_fire_second_settings
STALE_S = 60                                                                               # M:max_staleness_60s_A1
PRODUCER = [os.path.abspath(__file__), SETTINGS] + list(A1.PRODUCER)


def is_wave(v):
    return v is not None and v >= FLOOR                                                    # M:r2_wave_minute M:r3_empty_minute_no_wave


def window_lo(i, W):
    return i - (W - 1)                                                                     # M:r5_window_m_less_14_to_m


def chained(p, j):
    return p is not None and p >= j - MEM                                                  # M:r9_wave_minute_within_14_before


def state(n):
    return 'NO_FUEL' if n == 0 else ('FLUSH' if n <= 3 else 'CASCADE')                     # M:r7_bands_0_1to3_4plus


class Series:
    """one side's A1 market minutes in time order (2,880 for D-1 and D, or the 15 fire-second windows), read once; value() gives a setting"""

    def __init__(self, rows):
        self.rows = rows; n = len(rows)
        self.wave = [is_wave(r[2]) for r in rows]
        self.cw, self.cv = [0], [0]
        for i in range(n):
            self.cw.append(self.cw[-1] + self.wave[i]); self.cv.append(self.cv[-1] + (rows[i][2] is not None))
        self.last, lw = [], None
        for i in range(n):
            lw = i if self.wave[i] else lw; self.last.append(lw)
        self.w0 = [None] * n
        for j in range(n):
            if self.wave[j]:
                p = self.last[j - 1] if j > 0 else None
                if chained(p, j):
                    self.w0[j] = self.w0[p]                                                # M:r9_the_wave_goes_on
                elif j - MEM < 0:
                    self.w0[j] = 'NO_HISTORY'                                              # M:r9_no_history_before_the_first_minute_read
                else:
                    self.w0[j] = j                                                         # M:r9_a_beginning
        self.fpos = {}
        for i, r in enumerate(rows):
            for f in ((r[6] or '').split(',') if r[2] is not None else []):
                if f:
                    self.fpos.setdefault(f, []).append(i)
        ka = [r[3] for r in rows]; self.tab = [ka]; k = 1
        while (1 << k) <= n:
            pr, h = self.tab[-1], 1 << (k - 1)
            self.tab.append([max(pr[i], pr[i + h]) for i in range(n - (1 << k) + 1)]); k += 1

    def ka_max(self, lo, hi):
        j = (hi - lo + 1).bit_length() - 1
        return max(self.tab[j][lo], self.tab[j][hi - (1 << j) + 1])

    def flags(self, lo, hi):
        import bisect
        return ','.join(sorted(f for f, pos in self.fpos.items() if bisect.bisect_left(pos, lo) < len(pos) and pos[bisect.bisect_left(pos, lo)] <= hi))

    def value(self, s, i, P):
        """(the value row, the coverage row) of setting s at index i, as of P: rules 3 to 12"""
        W, me = int(s['window_min']), s['measure']
        lo = window_lo(i, W)
        n = self.cw[i + 1] - self.cw[lo]                                                   # M:r6_count_of_wave_minutes
        L = self.last[i] if self.last[i] is not None and self.last[i] >= lo else None
        span, age, nohist = lo, None, False
        if me == 'age' and L is not None:
            b = self.w0[L]
            if b == 'NO_HISTORY':
                nohist = True
            else:
                age, span = i - b, b - MEM                                                 # M:r9_age M:r10_span_of_the_age
        cov = ('MARKET', P, None, P, False, 'NO_HISTORY', '') if nohist else ('MARKET', P, self.cv[i + 1] - self.cv[span], P, False, None, '')   # M:r10_coverage
        r = self.rows[i]
        if r[2] is None:
            return ('MARKET', P, None, P, bool(r[4]), r[5], ''), cov                      # M:r4_now_empty_A1_reason M:r11_stale_of_A1 M:r12_empty_no_flag
        if me == 'count':
            v = n
        elif me == 'state':
            v = state(n)
        elif me == 'minutes since':
            v = (i - L) if L is not None else None                                         # M:r8_minutes_since_the_last
        elif me == 'age':
            v = None if (L is None or nohist) else age
        else:
            raise ValueError('unknown measure %r' % me)
        if v is None:
            return ('MARKET', P, None, P, False, 'NO_HISTORY' if nohist else 'NO_WAVE', ''), cov   # M:r8_r9_no_wave M:r9_no_history
        return ('MARKET', P, v, self.ka_max(span, i), False, None, self.flags(span, i)), cov     # M:r11_known_at_latest_of_span M:r12_flags_of_span


def a1_days(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """A1's market minutes of D-1 and D, each day read once through prod_A1_v1.day(): ({side: Series}, manifest text)"""
    rows, lines = {sd: [] for sd in A1_SIDE}, set()
    for d in (RD.shift(D, -1), D):                                                         # M:r1_days_D_1_and_D
        out, man = A1.day(d, store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r14_changed_file_stops
        for sd, sid in A1_SIDE.items():
            rows[sd] += out[sid]
        lines |= set(man.splitlines(True)); del out
    return {sd: Series(rows[sd]) for sd in A1_SIDE}, ''.join(sorted(lines))


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, a1=None):
    """every setting at the 1,440 minute ends of D, with its coverage: ({name: [row]}, manifest text)"""
    ser, man = a1 or a1_days(D, store, packs, forensics, workers, expected)
    d0 = RD.day_start_us(D); out = {}
    for s in SET:
        sid, sr = s['setting'], ser[s['side']]
        for k in range(1440):
            P = d0 + k * MIN
            assert sr.rows[1440 + k][1] == P, 'A1 minutes out of order'
            v, c = sr.value(s, 1440 + k, P)
            out.setdefault(sid, []).append(v); out.setdefault(sid + '.coverage', []).append(c)
    return out, man


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, a1=None):
    """the read at the moment e (rule 13): ({name: row}, manifest text); the market's rows whatever coin is named (rule 15)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = RD.day_start_us(D); m_r = e_us - (e_us - d0) % MIN                               # M:r13_last_full_minute
    ser, man = a1 or a1_days(D, store, packs, forensics, workers, expected)
    out = {}
    for s in SET:
        v, c = ser[s['side']].value(s, 1440 + (m_r - d0) // MIN, m_r)
        out[s['setting']], out[s['setting'] + '.coverage'] = v, c
    fr, lines = [], set(man.splitlines(True))
    for k in range(MEM, -1, -1):
        g, mf = A1.at(e_us - k * MIN, coin=None, store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
        fr.append(g['S12.fire_second_off']); lines |= set(mf.splitlines(True))           # M:r13_windows_ending_at_e_less_60k
    fs = Series(fr)
    for s in SET:
        if s['setting'] in FIRE_SET:
            assert s['side'] == 'long'
            out[s['setting'] + '.fire_second_off'] = fs.value(s, MEM, e_us)[0]            # M:r13_fire_second_variant
    return out, ''.join(sorted(lines))


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (CARD_A4 part 2) through the stamper; source = A1's manifest of D-1 and D, by name and sha16"""
    src = [('SOURCE_A4_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
