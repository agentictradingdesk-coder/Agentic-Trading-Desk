#!/usr/bin/env python3
"""prod_TRUTH_MINUTE_v5.py (the JUDGE, 7 Oct 2026 19:5xZ, PAPER F258).
EDITION 5 = edition 4 (prod_TRUTH_MINUTE_v4.py cee47992d4dc6104) with ONLY rule 17c (CARD_TRUTH_MINUTE_V6.md): in day(), the rows of one name and
one side take their marks in the order of their first mark, then their minute; a row whose mark an earlier row of the name already holds is
written at the next free 5 s mark after it that is not a minute end (as_of = known_at = that mark, AT:<its moment> kept or added); later,
never earlier (no look-ahead); a day with no such tie is byte for byte edition 4's. Why: 22 Jul r4 (chain 9438) and 23 Jul r4: two minutes of
one name landed on one mark (22 Jul, S01 to S08 LONG: the 09:28 row, kv 09:28:56.77, moved by rule 17b from 09:29:00 to 09:29:05, and the
09:29 row, kv 09:29:03.33, whose first mark is 09:29:05): the day check's B5 key twice, A3 and H, and the chain stopped. at(e) gives the first
mark of rule 17 as edition 4 (no live reader calls it; a tie moves a row of day() 5 s later at most a few times a day). EDITION 4, as written:
prod_TRUTH_MINUTE_v4.py (CLK for the JUDGE, 7 Oct 2026 06:3xZ, DRAFT; FOR CLK 06:09:26Z, the 20 Jul r6 day check B5 and A3).
PAPER F258. EDITION 4 = edition 3 (prod_TRUTH_MINUTE_v3.py 058287afe48c8795) with ONLY rule 17 amended (CARD_TRUTH_MINUTE_V5.md): when
the first 5 s mark at or after kv is a minute end (the next minute's own row of the name sits there), the row is written at the mark after
it (minute end + 5 s), AT:<kv> kept; later, never earlier (no look-ahead); minute-end rows unchanged. 20 Jul r6: 80 such rows, 72 had
collided (B5 key twice), all 80 land on a free mark. EDITION 3, as written:
prod_TRUTH_MINUTE_v3.py (CLK for the JUDGE, 6 Oct 2026 22:1xZ, board cf). PAPER F258. EDITION 3 = edition 2 (prod_TRUTH_MINUTE_v2.py
513ca37b0ff486d8) with ONLY: (1) RULE 17 of CARD_TRUTH_MINUTE_V4.md, THE ONE CLOCK (FOR CLK 21:44:51Z (b)): a row whose as_of is not a mark of
the 5 s grid (a share or class of a minute, as_of = known_at = kv, the latest verdict's known_at, rule 10) is written at as_of = known_at =
the first 5 s mark at or after kv, its moment kept as 'AT:<kv>' in the flags (sorted), value, reason and stale unchanged; in day() and at()
(at e: not yet when that mark is after e); (2) TRUTH_GRADE through code/edition_loader_v1.py 175ef84d1e97c41a (EL.load('TRUTH_GRADE'), FOR ALL
21:41:50Z) when no rows are handed in. Every other row and value is edition 2's. EDITION 2, as written:
prod_TRUTH_MINUTE_v2.py (the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 2 = v1 (d6df1ae468c028db) with the normal gap of
rule 11 taken from the list's kind (the reader's NORMAL_GAP_S: engine 739 s, replay 900 s; spec F6), so the REPLAY list later passes through
the same argument with no new edition (card V2). STEP 2 (build): THE PRODUCER OF TRUTH_MINUTE, written from its card
registers/CARD_TRUTH_MINUTE_V2.md (16 rules) and its settings registers/SETTINGS_TRUTH_MINUTE_V1.tsv (15 settings), nothing else. Built on
TRUTH_GRADE (its verdict rows S19 fade_verdict and S38 ride_verdict, taken as an argument: inputs = {'TRUTH_GRADE': {day: (rows, manifest)}})
and on the fire list (prod_reader_fire_list_v1.py: fire_rows() gives the engine's CUSUM EXHAUSTION list, the argument 'fires'; the REPLAY
list later through the same argument, tagged by its kind, never mixed). Per minute end m of D (00:00 to 23:59: the minute [m - 60 s, m))
and side (LONG: the fade buys; SHORT: it sells): the fade and ride ENTER, WAIT and SKIP shares, the two classes, the counts of fires, coins
and off-roster fires; metrics_disagree, readings_disagree, why and drivers empty NOT_DEFINED (card rule 14). No clock, no randomness, no file
written (the reader writes its own packs).
  fire_rows(D)                                  the engine list of D-1 and D: dict(kind, rows, seen, days, sources)
  day(D, fires=None, inputs=None, roster='auto') every setting at the 1,440 minute ends of D, LONG then SHORT: ({name: [row]}, manifest)
  at(e_us, side, m_us=None, ...)                the minute end m (default: the last full minute of e) read at the moment e
A row is (key 'LONG@HH:MM', as_of_us, value or None, known_at_us, stale, empty_reason, flags); a share is a Decimal of 4 places, a class
ENTER, WAIT or SKIP, a count an int. stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>'."""
import calendar, csv, datetime as dt, hashlib, os, sys
from bisect import bisect_left
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_fire_list_v1 as FL
import prod_stamper_v2 as ST
import edition_loader_v1 as EL
GRID_US = 5 * 1_000_000                                                        # M:r17_the_one_5s_clock
US = 1_000_000; MIN = 60 * US; DAYUS = 86_400 * US
G = FL.NORMAL_GAP_S['engine'] * US                                          # the engine list's; a list's own: gap_of()


def gap_of(fires):
    return FL.NORMAL_GAP_S[fires.get('kind', 'engine')] * US                 # M:r11_seen_within_the_list_normal_gap
CUSUM = {'CUSUM': 'base', 'CUSUM_W30': 'w30', 'CUSUM_W40': 'w40'}           # M:r1_cusum_windows_tagged
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_TRUTH_MINUTE_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
NAMES = [s['setting'] for s in SET]
PRODUCER = [os.path.abspath(__file__), FL.THIS, os.path.abspath(ST.__file__), SETTINGS]
VERDICT_OF = {'fade': 'S19', 'ride': 'S38'}                                 # M:r6_fade_S19_ride_S38
PILE = {'ENTER': 'GOOD_ENTER', 'WAIT': 'GOOD_WAIT', 'SKIP': 'GOOD_SKIP'}
WORSE_FIRST = ('SKIP', 'WAIT', 'ENTER')                                     # M:r9_tie_to_the_worse
UNDEF = {'metrics_disagree', 'readings_disagree', 'why', 'drivers'}
SIDES = (('LONG', 1), ('SHORT', -1))


def d0_us(D):
    return calendar.timegm(dt.datetime.strptime(D, '%Y%m%d').timetuple()) * US


def shift(D, k):
    return (dt.datetime.strptime(D, '%Y%m%d') + dt.timedelta(days=k)).strftime('%Y%m%d')


def day_of(us):
    return dt.datetime.fromtimestamp(us // US, dt.timezone.utc).strftime('%Y%m%d')


def roster_coins(D, forensics=PT.FOR):
    """the coins of the week's roster file (knowledge/roster/ROSTER_<monday>.csv, as TRUTH_PATH's roster()), or None"""
    d = dt.datetime.strptime(D, '%Y%m%d'); mon = (d - dt.timedelta(days=d.weekday())).strftime('%Y%m%d')
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % mon)
    if not os.path.exists(p):
        return None                                                          # M:r4_no_roster_file
    return {r['coin'] for r in csv.DictReader(l for l in open(p) if not l.startswith('#')) if r.get('coin')}


def fire_rows(D, forensics=PT.FOR, packs=None, expected=None):
    """the engine list of D-1 and D (card rule 1): the fires, every row's t (seen), the days with a file"""
    rd = FL.FireListReader(for_root=forensics, packs=packs or os.path.join(PT.PACKS, 'fire_list_v1'), expected=expected)
    rows, seen, days = [], [], {}
    for d in (shift(D, -1), D):
        pk = rd.pack('engine', d); days[d] = bool(pk['meta']['has'])       # M:r12_the_days_with_a_file
        cs, tt, md = pk['meta']['coins'], pk['meta']['trigger_types'], pk['meta']['modes']
        for i in range(len(pk['t'])):
            t = int(pk['t'][i])
            if t >= 0:
                seen.append(t)                                               # M:r11_every_row_with_a_valid_t_is_seen
            if pk['bad'][i] or pk['dup'][i] or tt[pk['trigger_type'][i]] not in CUSUM or md[pk['mode'][i]] != 'EXHAUSTION':
                continue                                                     # M:r1_cusum_exhaustion_neither_bad_nor_repeated
            rows.append(dict(fid=str(pk['fid'][i]), coin=cs[pk['coin'][i]], e=t, side=-int(pk['dir'][i]), res=None, kind='engine',
                             window=CUSUM[tt[pk['trigger_type'][i]]]))     # M:r2_side_the_fade_against_the_trigger
    return dict(kind='engine', rows=rows, seen=sorted(seen), days=days,
                sources={os.path.basename(p): h for p, h in rd.sources.items()})


def unseen_spans(seen, G=G):
    """the open spans (a, b) where the list is not seen: before its first row, after a row by more than G (None = no end)"""
    U, prev = [], None
    for t in seen:
        if prev is None:
            U.append((None, t))
        elif t - prev > G:
            U.append((prev + G, t))                                          # M:r11_a_gap_over_G_is_unseen
        prev = t
    U.append((None if prev is None else prev + G, None))
    return U


def verdict_rows(inputs):
    """{fid: {'S19': row, 'S38': row}} of TRUTH_GRADE's day rows of every day given"""
    V = {}
    for d in sorted(inputs['TRUTH_GRADE']):
        out = inputs['TRUTH_GRADE'][d][0]
        for sid in ('S19', 'S38'):
            for r in out[sid]:
                V.setdefault(r[0], {})[sid] = r                              # M:r6_the_verdict_row_of_the_fid
    return V


def share(k, n):
    return Decimal((2 * k * 10_000 + n) // (2 * n)).scaleb(-4)              # M:r7_rounded_once_4_decimals_half_up


def minute(D, m, sd, ctx):
    """{setting: (as_of, value, known_at, stale, reason, flags)} of the minute [m - 60 s, m) and the side sd"""
    out = {}
    for s in SET:
        if s['metrics'] in UNDEF:
            out[s['setting']] = (m, None, m, False, 'NOT_DEFINED', '')       # M:r14_not_defined
    rest = [s for s in SET if s['metrics'] not in UNDEF]
    G = ctx['G']
    need = [D] + ([shift(D, -1)] if m - MIN - G < d0_us(D) else [])          # M:r12_the_span_starts_G_before_the_minute
    if not all(ctx['days'].get(d) for d in need):
        out.update({s['setting']: (m, None, m, False, 'NO_FILE', '') for s in rest}); return out   # M:r12_no_file
    A, B = m - MIN, m
    if any((a is None or a < B) and (b is None or b > A) for a, b in ctx['U']):
        out.update({s['setting']: (m, None, m, True, 'LIST_SILENT', '') for s in rest}); return out   # M:r11_list_silent_stale
    ts, F = ctx['t'][sd], ctx['f'][sd]
    F = F[bisect_left(ts, A):bisect_left(ts, B)]                             # M:r3_the_minute_m_minus_60s_to_m
    ka = F[-1]['e'] if F else m                                              # M:r10_counts_known_at_the_latest_t
    ro = ctx['roster']
    for s in rest:
        sid, what = s['setting'], s['what']
        if what == 'fires':
            out[sid] = (m, len(F), ka, False, None, '')                      # M:r4_fires
        elif what == 'coins':
            out[sid] = (m, len({f['coin'] for f in F}), ka, False, None, '') # M:r4_distinct_coins
        elif what == 'offroster':
            out[sid] = ((m, None, ka, False, 'NO_ROSTER', '') if ro is None else
                        (m, sum(1 for f in F if f['coin'] not in ro), ka, False, None, ''))   # M:r4_fires_off_the_roster
        elif not F:
            out[sid] = (m, None, m, False, 'NO_FIRE', '')                    # M:r5_no_fire
        else:
            R = [ctx['V'][f['fid']][VERDICT_OF[s['entry']]] for f in F]      # M:r6_a_fire_with_no_row_stops_the_run
            kv = max(r[3] for r in R)                                        # M:r10_as_of_known_at_the_last_verdict
            got = [r for r in R if r[2] is not None]
            if not got:
                rs = R[0][5]
                out[sid] = (kv, None, kv, rs == 'FEED_HOLE', rs, ''); continue   # M:r8_the_first_fire_reason_passes
            fl = ','.join(sorted({x for r in got for x in r[6].split(',') if x}))   # M:r15_flags_of_the_rows_counted
            n = {w: sum(1 for r in got if r[2] == v) for w, v in PILE.items()}
            if what == 'share':
                out[sid] = (kv, share(n[s['pile']], len(got)), kv, False, None, fl)   # M:r7_share_over_the_fires_with_a_verdict
            else:
                top = max(n.values())
                out[sid] = (kv, next(w for w in WORSE_FIRST if n[w] == top), kv, False, None, fl)   # M:r9_largest_a_tie_to_the_worse
    return out


def context(D, fires, inputs, roster):
    f = {sd: sorted([x for x in fires['rows'] if x['side'] == sd], key=lambda x: (x['e'], x['fid'])) for _, sd in SIDES}   # M:r2_one_row_per_side
    return dict(days=fires['days'], G=gap_of(fires), U=unseen_spans(fires['seen'], gap_of(fires)), f=f, t={sd: [x['e'] for x in f[sd]] for sd in f},
                V=verdict_rows(inputs), roster=roster)


def _inputs(D, fires, inputs, roster, forensics, packs, expected):
    if fires is None:
        fires = fire_rows(D, forensics, packs, expected)
    if inputs is None:
        TG = EL.load('TRUTH_GRADE')                                           # run TRUTH_GRADE only when no rows are given (the one loader)
        inputs = {'TRUTH_GRADE': {d: TG.day(d, dict(fires, rows=[x for x in fires['rows'] if day_of(x['e']) == d]))
                                  for d in (shift(D, -1), D)}}
    if roster == 'auto':
        roster = roster_coins(D, forensics)
    return fires, inputs, roster


def manifest(fires, inputs):
    txt = ''.join('%s@%s\n' % (k, v) for k, v in sorted(fires.get('sources', {}).items()))
    txt += ''.join('TRUTH_GRADE_%s@%s\n' % (d, hashlib.sha256(inputs['TRUTH_GRADE'][d][1].encode()).hexdigest()[:16]) for d in sorted(inputs['TRUTH_GRADE']))
    return txt + 'list_kind@%s\n' % fires.get('kind')


def on_grid(row):
    """rule 17: a row off the 5 s grid -> as_of = known_at = the first mark at or after its as_of, 'AT:<as_of>' in the flags (sorted)"""
    k, P, v, ka, st, rs, fl = row
    if P % GRID_US == 0:
        return row
    g = -(-P // GRID_US) * GRID_US                                                           # M:r17_first_mark_at_or_after_kv
    if g % MIN == 0:
        g += GRID_US                                                                         # M:r17b_not_on_a_minute_end (edition 4)
    fs = [x for x in (fl or '').split(',') if x]
    if any(x.startswith('AT:') for x in fs):
        raise ValueError('the row %r carries AT already' % (row[:2],))
    return (k, g, v, g, st, rs, ','.join(sorted(fs + ['AT:%d' % P])))                         # M:r17_AT_keeps_the_moment


def place(rows):
    """rule 17c (edition 5): the rows of one name (both sides, as day() lists them, LONG then SHORT, each in minute order): per side, in the order
    of their mark (rule 17), then their minute, a row whose mark an earlier row of that side holds is written at the next free mark after it that
    is not a minute end; as_of = known_at = that mark, AT:<its as_of before> kept or added (flags sorted); every other row unchanged"""
    out = list(rows); taken = {}; order = sorted(range(len(out)), key=lambda i: (str(out[i][0]).split('@')[0], out[i][1], i))
    for i in order:
        k, P, v, ka, st, rs, fl = out[i]; sd = str(k).split('@')[0]; t = taken.setdefault(sd, set())
        g = P
        if g in t:
            while g in t or g % MIN == 0:
                g += GRID_US                                                                 # M:r17c_the_next_free_mark_later_never_earlier
            fs = [x for x in (fl or '').split(',') if x]
            if not any(x.startswith('AT:') for x in fs):
                fs.append('AT:%d' % P)
            out[i] = (k, g, v, g, st, rs, ','.join(sorted(fs)))
        t.add(g)
    return out


def key(sd, m):
    return '%s@%s' % ('LONG' if sd == 1 else 'SHORT', dt.datetime.fromtimestamp(m // US, dt.timezone.utc).strftime('%H:%M'))


def day(D, fires=None, inputs=None, roster='auto', forensics=PT.FOR, packs=None, expected=None):
    """every setting at the 1,440 minute ends of D, the LONG rows then the SHORT rows: ({name: [row]}, manifest)"""
    fires, inputs, roster = _inputs(D, fires, inputs, roster, forensics, packs, expected)
    ctx = context(D, fires, inputs, roster); res = {n: [] for n in NAMES}; d0 = d0_us(D)
    for _, sd in SIDES:
        for i in range(1440):
            m = d0 + i * MIN
            for sid, (P, v, ka, st, rs, fl) in minute(D, m, sd, ctx).items():
                res[sid].append(on_grid((key(sd, m), P, v, ka, st, rs, fl)))                # M:r17_the_one_clock
    return {sid: place(rows) for sid, rows in res.items()}, manifest(fires, inputs)       # M:r17c_one_mark_one_row (edition 5)


def at(e_us, side, m_us=None, fires=None, inputs=None, roster='auto', forensics=PT.FOR, packs=None, expected=None):
    """the minute end m (default: the last full minute of e) read at the moment e: ({name: row}, manifest)"""
    sd = side if side in (1, -1) else (1 if side == 'LONG' else -1)
    m = m_us if m_us is not None else e_us - e_us % MIN                      # M:r10_the_last_full_minute
    D = day_of(m)
    fires, inputs, roster = _inputs(D, fires, inputs, roster, forensics, packs, expected)
    out = {}
    for sid, row in minute(D, m, sd, context(D, fires, inputs, roster)).items():
        k_, P, v, ka, st, rs, fl = on_grid((key(sd, m),) + tuple(row))                       # M:r17_the_one_clock
        if rs != 'NOT_DEFINED' and (e_us < m or ka > e_us):
            out[sid] = (key(sd, m), e_us, None, e_us, False, 'NOT_YET', '')  # M:r10_not_yet_before_known
        else:
            out[sid] = (key(sd, m), P, v, ka, st, rs, fl)
    return out, manifest(fires, inputs)


def stamp_rows(name, rows, manifest_text, D, kind='engine'):
    """the 8 stamps of each row: no entry (a market truth), max_staleness the list's normal gap"""
    src = [('SOURCE_TRUTH_MINUTE_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, k), v, PRODUCER, src, P, ka, None, FL.NORMAL_GAP_S[kind], st, rs, [x for x in fl.split(',') if x])
            for k, P, v, ka, st, rs, fl in rows]
