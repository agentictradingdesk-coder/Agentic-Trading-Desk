#!/usr/bin/env python3
"""prod_Z1_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Z1 macro_calendar, written from its card
registers/CARD_Z1_V1.md (17 rules) and its settings registers/SETTINGS_Z1_V1.tsv (13 settings), nothing else. It reads the macro calendar
knowledge/MACROCAL_V2.csv only through prod_reader_news_v1.py (NewsReader(calendar='V2').calendar()) and stamps through prod_stamper_v2.py.
No clock, no randomness; the only files written are the reader's own packs (in the packs folder the caller names).
  day(D)                    every setting for the market at the 1,440 minute ends of D (00:00 to 23:59), with V-NOOTHER
                            ('<S>.noother_off': OTHER_MACRO not a print) and V-OWNDAY ('<S>.ownday_off': NOT_COVERED only for u's own day)
  at(e_us, coin, side)      the read at a moment e: every setting at the last full minute end (the minute end at or before e), with
                            V-FIRE ('<S>.fire_second_off': the value at e), V-PREV ('<S>.prev_minute_off': at that minute end less 60 s),
                            V-NOOTHER and V-OWNDAY beside; coin and side are accepted and not used (a calendar has no coin)
Both return ({name: [row]} or {name: row}, the source manifest). A row is (MARKET, as_of_us, value or None, known_at_us, stale,
empty_reason, flags): a value is an int (minutes, counts, 0 or 1) or a word; known_at = as_of and stale is False (rule 16).
stamp_rows() turns rows into the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number).
  python3 -c "import prod_Z1_v1 as Z; out, man = Z.day('20260917'); print(sum(len(v) for v in out.values()))"   (from code/)"""
import bisect, csv, datetime, hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_news_v1 as RD
import prod_stamper_v2 as ST
US = RD.US; MIN = 60 * US; DAYUS = 86400 * US; HOUR = 3600 * US
CAP = 2880 * MIN                                                                             # M:r3_cap_2880_minutes
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_Z1_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), RD.THIS, os.path.abspath(ST.__file__), SETTINGS]
CAPPED = {(False, False): 'NONE', (True, False): 'NEXT', (False, True): 'LAST', (True, True): 'BOTH'}   # M:r5_cap_word


class Calendar:
    """the calendar read once through the reader: the prints of rule 1 (all, and without OTHER_MACRO), their repeated rows, the covered days"""

    def __init__(self, rd):
        c = rd.calendar()                                                                     # M:r17_checksum_stops_the_run
        self.has = bool(c['meta']['has'])                                                     # M:r12_no_file
        K, C = c['meta']['kinds'], c['meta']['confs']
        self.t, self.k, self.dups, hours = {}, {}, {}, {}
        for v in ('all', 'noother'):
            self.t[v], self.k[v], self.dups[v] = [], {}, []
        for i in range(len(c['t'])):
            t, kind, conf = int(c['t'][i]), K[c['event_type'][i]], C[c['confidence'][i]]
            if c['bad'][i]:
                continue                                                                      # M:r13_bad_row_never_a_print_no_flag
            if kind == 'FUNDING_RESET_1H':
                hours.setdefault(t // DAYUS, set()).add(t % DAYUS)                            # M:r10_hourly_rows
            if kind.startswith('FUNDING_') or conf == 'REFUSED':
                continue                                                                      # M:r1_not_funding_not_refused
            for v in ('all', 'noother'):
                if v == 'noother' and kind == 'OTHER_MACRO':
                    continue                                                                  # M:r15_noother_variant
                if c['dup'][i]:
                    self.dups[v].append((t, kind)); continue                                  # M:r1_repeated_row_counts_once
                self.k[v].setdefault(t, set()).add(kind); self.t[v].append(t)                 # M:r1_print_at_its_t
        for v in ('all', 'noother'):
            self.t[v].sort(); self.dups[v].sort()
        self.u = {v: sorted(set(self.t[v])) for v in ('all', 'noother')}
        self.cov = {d for d, hs in hours.items() if all(h * HOUR in hs for h in range(24))}  # M:r10_covered_24_whole_hours

    def nxt(self, v, u):
        T = self.u[v]; i = bisect.bisect_right(T, u)
        return T[i] if i < len(T) and T[i] <= u + CAP else None                               # M:r3_next_in_u_to_u_plus_cap

    def lst(self, v, u):
        T = self.u[v]; i = bisect.bisect_right(T, u)
        return T[i - 1] if i > 0 and T[i - 1] >= u - CAP else None                           # M:r4_last_in_u_less_cap_to_u

    def kinds(self, v, t):
        return '_AND_'.join(sorted(self.k[v][t]))                                             # M:r3_kinds_alphabetical_and

    def rows_in(self, v, a, b, open_a):
        T = self.t[v]
        return bisect.bisect_right(T, b) - (bisect.bisect_right(T, a) if open_a else bisect.bisect_left(T, a))

    def dup_flags(self, v, spans):
        D = self.dups[v]; ts = [x[0] for x in D]; out = set()
        for a, b, open_a in spans:
            lo = bisect.bisect_right(ts, a) if open_a else bisect.bisect_left(ts, a)
            out |= {'DUPLICATE_ROW:' + D[j][1] for j in range(lo, bisect.bisect_right(ts, b))}   # M:r13_duplicate_row_in_span
        return ','.join(sorted(out))


def value(C, s, u, v='all', ownday=False):
    """the setting s (a SETTINGS row) at the moment u (microseconds): (value, known_at, stale, empty_reason, flags), rules 3 to 13 and 16"""
    if not C.has:
        return None, u, False, 'NO_FILE', ''                                                   # M:r12_no_file_not_stale
    g = s['given']
    if g == 'not_covered':
        return (0 if u // DAYUS in C.cov else 1), u, False, None, ''                          # M:r10_s07_own_day_only
    tn, tl = C.nxt(v, u), C.lst(v, u)
    spans = []
    if g in ('to_next', 'next_kind', 'capped'):
        spans.append((u, tn if tn is not None else u + CAP, True))                           # M:r11_span_next_u_to_tn_or_cap
    if g in ('since_last', 'last_kind', 'capped'):
        spans.append((tl if tl is not None else u - CAP, u, False))                          # M:r11_span_last_tl_or_cap_to_u
    if g in ('window', 'event_type', 'n_active', 'flag'):
        back, ahead = int(s['back_s']) * US, int(s['ahead_s']) * US
        spans.append((u - back, u + ahead, back == 0))                                        # M:r11_span_back_ahead
    first = lambda a, open_a: u // DAYUS if open_a else a // DAYUS                             # M:r11_open_span_starts_on_u_day
    days = {u // DAYUS} if ownday else {d for a, b, o in spans for d in range(first(a, o), b // DAYUS + 1)}   # M:r11_every_day_touched M:r15_ownday_variant
    if any(d not in C.cov for d in days):
        return None, u, False, 'NOT_COVERED', ''                                               # M:r11_not_covered
    fl = C.dup_flags(v, spans)
    if g == 'to_next':
        val = -(-(tn - u) // MIN) if tn is not None else 2880                                  # M:r3_minutes_rounded_up_or_2880
    elif g == 'next_kind':
        val = C.kinds(v, tn) if tn is not None else 'NONE'                                     # M:r3_next_kinds_or_none
    elif g == 'since_last':
        val = (u - tl) // MIN if tl is not None else 2880                                      # M:r4_minutes_rounded_down_or_2880
    elif g == 'last_kind':
        val = C.kinds(v, tl) if tl is not None else 'NONE'                                     # M:r4_last_kinds_or_none
    elif g == 'capped':
        val = CAPPED[(tn is None, tl is None)]                                                 # M:r5_none_next_last_both
    elif g in ('window', 'event_type'):
        cn = tn is not None and tn - u <= 30 * MIN                                             # M:r6_next_candidate_30_min
        cl = tl is not None and u - tl <= 60 * MIN                                             # M:r6_last_candidate_60_min
        if cn and (not cl or tn - u <= u - tl):                                                # M:r6_nearer_names_it_next_on_a_tie
            word, t0 = ('PRE_FIVE' if tn - u <= 5 * MIN else 'PRE_THIRTY'), tn                 # M:r6_pre_five_pre_thirty
        elif cl:
            word, t0 = ('POST_FIFTEEN' if u - tl <= 15 * MIN else 'POST_SIXTY'), tl            # M:r6_post_fifteen_post_sixty
        else:
            word, t0 = 'NONE', None                                                            # M:r6_none
        val = word if g == 'window' else (C.kinds(v, t0) if t0 is not None else 'NONE')       # M:r7_event_type_kinds_of_naming_print
    elif g == 'n_active':
        val = C.rows_in(v, u, u + 30 * MIN, True) + C.rows_in(v, u - 60 * MIN, u, False)      # M:r8_rows_in_both_windows
    elif g == 'flag':
        back, ahead = int(s['back_s']) * US, int(s['ahead_s']) * US
        n = C.rows_in(v, u, u + ahead, True) if ahead > 0 else C.rows_in(v, u - back, u, False)   # M:r9_flag_own_window
        val = 1 if n else 0
    else:
        raise ValueError('setting %s: given %s' % (s['setting'], g))
    return val, u, False, None, fl                                                             # M:r16_known_at_as_of_never_stale


def row(as_of, r):
    val, ka, stale, reason, fl = r
    if reason is not None:
        return ('MARKET', as_of, None, as_of, stale, reason, '')                               # M:r13_empty_value_no_flag
    return ('MARKET', as_of, val, ka, stale, None, fl)


def reader(forensics, packs, expected):
    return RD.NewsReader(for_root=forensics, packs=packs, calendar='V2', expected=expected)   # M:r17_expected_sha16


def manifest(rd):
    return ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in sorted(rd.sources.items()))


def day(D, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """every setting at the 1,440 minute ends of D, V-NOOTHER and V-OWNDAY beside: ({name: [row]}, manifest)"""
    rd = reader(forensics, packs, expected); C = Calendar(rd); d0 = RD.d0_us(D); out = {}
    points = [d0 + k * MIN for k in range(1440)]                                               # M:c_day_1440_minute_ends
    for s in SET:
        sid = s['setting']
        out[sid] = [row(P, value(C, s, P)) for P in points]
        out[sid + '.noother_off'] = [row(P, value(C, s, P, v='noother')) for P in points]      # M:r15_v_noother
        out[sid + '.ownday_off'] = [row(P, value(C, s, P, ownday=True)) for P in points]       # M:r15_v_ownday
    return out, manifest(rd)


def at(e_us, coin=None, side=None, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """the read at the moment e: ({name: row}, manifest)"""
    rd = reader(forensics, packs, expected); C = Calendar(rd); mr = e_us - e_us % MIN; out = {}   # M:r14_last_full_minute_end
    for s in SET:
        sid = s['setting']
        out[sid] = row(mr, value(C, s, mr))                                                    # M:r14_value_at_the_minute_end
        out[sid + '.noother_off'] = row(mr, value(C, s, mr, v='noother'))
        out[sid + '.ownday_off'] = row(mr, value(C, s, mr, ownday=True))
        out[sid + '.fire_second_off'] = row(e_us, value(C, s, e_us))                           # M:r14_v_fire_at_e
        out[sid + '.prev_minute_off'] = row(mr - MIN, value(C, s, mr - MIN))                   # M:r14_v_prev_minute_end_before
    return out, manifest(rd)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest by name and sha16; max_staleness 0 s (rule 16)"""
    src = [('SOURCE_Z1_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, 0, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
