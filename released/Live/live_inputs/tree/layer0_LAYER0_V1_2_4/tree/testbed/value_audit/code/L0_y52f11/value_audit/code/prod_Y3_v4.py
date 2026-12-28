#!/usr/bin/env python3
"""prod_Y3_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y3_v3.py (54eabd0b7ae2d4eb) on the owner's WORDS ruling of
5 Oct 2026 11:56Z (OWNER_RULINGS_20261005_WORDS_V1.md 8f355683a386ff06, step 4 group 1), from registers/CARD_Y3_V7.md and SETTINGS_Y3_V3.tsv:
five new fire settings over the FIRES in the window before the fire's t, the fire itself never counted (O1 A): S22 and S23 REFIRE (the
fire's coin's fires in the 3,600 s and the 2,700 s before), S24 CROWD (the distinct coins with a fire in the 1,800 s before), S25 and S26
PACE (every coin's fires in the 1,800 s and the 3,600 s before) (rules 20 to 22); beside, switched off, '<S>.present_off' (V-PRESENT, O1 B:
the window [e - W, e], the fires at e counted, rule 23); and THE FIRE ID FORM (rule 24): every fire row of day() carries 'fid=<fid>' in its
flags, an empty row too; day()'s fire rows stay keyed by the fid (who), as edition 3. Nothing else changed. Edition 3's docstring follows.
prod_Y3_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y3_v2.py (82787e0d8a5d16d7) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52 rows 70 and 71, both D: the number leaves its producer), from registers/CARD_Y3_V5.md and SETTINGS_Y3_V2.tsv: S22 and S23
(EF.ef_mv__hawkes_bins_30m, _60m; edition 2 rule 12) are dropped: 21 settings, S01 to S11 at every fire, S12 to S21 at every minute end; nothing
else changed. Edition 2's docstring follows (its S22, S23 are gone).
prod_Y3_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_Y3_v1.py (d1e270383a43160d) on the owner's fire-list ruling
(5 Oct 2026, 04:40 UTC), from registers/CARD_Y3_V3.md: the fires are the engine's CUSUM, CUSUM_W30 and CUSUM_W40 rows of mode EXHAUSTION
(rule 1; the window tagged by the fid, the row's key); the IGNITION and V2 rows keep the list seen and are no fires; G = 739 s (rule 13); the
replay is never read and the '.engine_off' variants are gone (rule 17); V-FIRE stays. Rows, calls and stamps as edition 1, whose docstring follows.
prod_Y3_v1.py (the JUDGE lane F, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y3 other_fires, written from its card
registers/CARD_Y3_V1.md (19 rules) and its settings registers/SETTINGS_Y3_V1.tsv (23 settings), nothing else. It reads the fire list only
through prod_reader_fire_list_v1.py (the replayed triggers; the engine's CUSUM, CUSUM_W30 and CUSUM_W40 rows beside, switched off), and the
week's roster file (A1's form), and stamps through prod_stamper_v2.py. No clock, no randomness; the only files written are the reader's own
packs (in the packs folder the caller names): the same inputs give the same rows.
  day(D)                  the fire settings (S01 to S11, S22, S23) at every fire of D (each row of the replay list of D with a valid t,
                          neither bad nor repeated), the row keyed by the fire's fid, as_of its t; the minute settings (S12 to S21) for
                          the market at each of the 1,440 minute ends of D (00:00 to 23:59: the minute just ended); beside, switched off,
                          every setting on the engine's three CUSUM types, named '<S>.engine_off' (V-ENGINE)
  at(e_us, coin, side)    the read at a moment e for the fire (coin, side 'up' or 'down'): a fire setting over the window ending at e; a
                          minute setting gives the last full minute (the minute end at or before e), with the fire's minute so far beside
                          for S12 to S16, S20, S21 ('<S>.fire_second_off', V-FIRE) and the engine beside ('<S>.engine_off')
day() returns ({name: [row]}, the source manifest); at() returns ({name: row}, the manifest). A row is (who, as_of_us, value or None,
known_at_us, stale, empty_reason, flags): who is the fire's fid (day, fire settings), the coin (at, fire settings) or MARKET (minute
settings); a value is an int (counts, ranks, bins, 0 or 1), a Decimal (seconds, exact; the shares, 4 places, half up) or a word (S15).
stamp_rows() turns rows into the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number).
Card gaps settled here (none changes a planted answer): an engine variant is read at the same fire as its value (the replay's fire); a
roster with no coin but BTC leaves S18 and S19 empty NO_ROSTER (a share over 0 coins); 'workers' is accepted and not used (one process).
  python3 -c "import prod_Y3_v1 as Y; out, man = Y.day('20260917'); print(sum(len(v) for v in out.values()))"   (from code/)"""
import bisect, csv, datetime, hashlib, os, sys
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_fire_list_v1 as RD
import prod_stamper_v2 as ST
US = RD.US; MIN = 60 * US; DAYUS = 86400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_Y3_V3.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
FIRE_SET = [s for s in SET if s['scope'] == 'fire']
MIN_SET = [s for s in SET if s['scope'] == 'minute']
PRESENT = {s['setting'] for s in FIRE_SET if 'V-PRESENT' in s['note']}                        # M:r23_v_present_settings_s22_to_s26
CUSUM = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')                                                  # M:r1_engine_three_cusum_types
SIDE = {'up': 1, 'down': -1}                                                                 # M:r1_side_is_dir_up_long_down_short
STALE_S = {'replay': RD.NORMAL_GAP_S['replay'], 'engine': RD.NORMAL_GAP_S['engine']}         # M:stamp_max_staleness_normal_gap
PRODUCER = [os.path.abspath(__file__), RD.THIS, os.path.abspath(ST.__file__), SETTINGS]
SHARE = Decimal('0.0001')


def secs(us):
    """microseconds -> exact seconds"""
    return Decimal(us) / Decimal(US)


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def roster(D, forensics=PT.FOR):
    """(path, sha16, the roster's coins less BTC) of the week of D, or None"""
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return None                                                                           # M:r10_no_roster_file
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return p, ST.sha16(p), sorted({r['coin'] for r in rows if r.get('coin')} - {'BTC'})     # M:r10_roster_less_btc


class FireList:
    """one list of D-1 and D read through the reader ('replay', or 'engine' beside): the fires (rule 1), every row that keeps the list seen
    (rule 13), the bad and the repeated rows (rule 15)"""

    def __init__(self, rd, kind, D):
        self.kind, self.D = kind, D
        self.G = RD.NORMAL_GAP_S[kind] * US                                                   # M:r13_normal_gap_900_739
        self.n = RD.d0_us(D) // DAYUS
        self.has = {}; T = []; F = []; bad, dup = [], []; self.bad_nt = []
        for k, day in ((self.n - 1, RD.prev_day(D)), (self.n, D)):
            pk = rd.pack(kind, day)                                                            # M:r18_checksum_stops_the_run
            self.has[k] = bool(pk['meta']['has'])                                              # M:r14_no_file
            coins, modes, tts = pk['meta']['coins'], pk['meta']['modes'], pk['meta']['trigger_types']
            for i in range(len(pk['t'])):
                c = coins[pk['coin'][i]] or '?'; t = int(pk['t'][i]); b = bool(pk['bad'][i])
                if t < 0:
                    self.bad_nt.append((k, c)); continue                                       # M:r15_bad_row_no_time_flags_its_day
                T.append(t)                                                                    # M:r13_any_row_with_a_time_keeps_seen
                if b:
                    bad.append((t, c))                                                         # M:r15_bad_row_flag
                if pk['dup'][i]:
                    dup.append((t, c))                                                         # M:r15_repeat_flag
                if b or pk['dup'][i]:
                    continue                                                                   # M:r15_bad_never_counted_repeat_once
                if kind == 'engine' and tts[pk['trigger_type'][i]] not in CUSUM:
                    continue                                                                   # M:r1_engine_cusum_rows_only
                if modes[pk['mode'][i]] != 'EXHAUSTION':
                    continue                                                                   # M:r1_exhaustion_rows_only
                F.append((t, c, int(pk['dir'][i]), modes[pk['mode'][i]] == 'EXHAUSTION', str(pk['fid'][i])))   # M:r1_fade_is_exhaustion
        F.sort(key=lambda x: x[0])
        self.ft = [x[0] for x in F]; self.fc = [x[1] for x in F]; self.fs = [x[2] for x in F]
        self.fx = [x[3] for x in F]; self.fid = [x[4] for x in F]
        self.coin_t = {}
        for t, c in zip(self.ft, self.fc):
            self.coin_t.setdefault(c, []).append(t)
        bad.sort(); dup.sort()
        self.bad_t, self.bad_c = [x[0] for x in bad], [x[1] for x in bad]
        self.dup_t, self.dup_c = [x[0] for x in dup], [x[1] for x in dup]
        T.sort(); G = self.G
        self.un = ([(None, T[0])] + [(T[i] + G, T[i + 1]) for i in range(len(T) - 1) if T[i + 1] - T[i] > G] + [(T[-1] + G, None)]
                   if T else [(None, None)])                                                    # M:r13_unseen_after_a_gap_over_G

    def nofile(self, a, b):
        """rule 14: a day of the span read, [a - G, b], with no file"""
        return any(not self.has.get(k, False) for k in {(a - self.G) // DAYUS, b // DAYUS})   # M:r14_span_read_starts_G_before

    def seen(self, a, b):
        """rule 13: a row stamped in [u - G, u] at every moment u of [a, b] (an unseen stretch is open: (x, y))"""
        return not any((x is None or x < b) and (y is None or y > a) for x, y in self.un)     # M:r13_seen_at_every_moment

    def window(self, a, b, incl=False):
        """the indexes of the fires stamped in [a, b) (with incl: [a, b])"""
        return range(bisect.bisect_left(self.ft, a), bisect.bisect_right(self.ft, b) if incl else bisect.bisect_left(self.ft, b))   # M:r2_r3_known_at_t_window_left_closed

    def flags(self, a, b):
        """rule 15: BAD_INPUT and DUPLICATE_ROW of the rows whose t the span [a, b] holds; a bad row with no time: the days [a, b] touches"""
        out = {'BAD_INPUT:' + c for c in self.bad_c[bisect.bisect_left(self.bad_t, a):bisect.bisect_right(self.bad_t, b)]}   # M:r15_bad_input_flag
        out |= {'BAD_INPUT:' + c for k, c in self.bad_nt if k in (a // DAYUS, b // DAYUS)}     # M:r15_no_time_touches_day
        out |= {'DUPLICATE_ROW:' + c for c in self.dup_c[bisect.bisect_left(self.dup_t, a):bisect.bisect_right(self.dup_t, b)]}   # M:r15_duplicate_row_flag
        return ','.join(sorted(out))


def fire_value(L, s, e, coin, side, present=False):
    """a fire setting s of list L at the moment e for the fire (coin, side +1 up / -1 down): (value, known_at, stale, reason, flags);
    present: the window [a, e], the fires at e counted (V-PRESENT, rule 23)"""
    W, k = s['window'], s['counted']
    if W == 'day':
        a = e - e % DAYUS                                                                      # M:r7_from_00_00_of_e_day
    elif W == 'minute_so_far':
        a = e - e % MIN                                                                        # M:r8_from_the_start_of_e_minute
    else:
        a = e - int(W) * US                                                                    # M:r3_window_e_less_W
    if L.nofile(a, e):
        return None, e, False, 'NO_FILE', ''                                                   # M:r14_no_file_not_stale
    if not L.seen(a, e):
        return None, e, True, 'LIST_SILENT', ''                                                # M:r13_list_silent_stale
    fl = L.flags(a, e)                                                                         # M:r13_span_a_to_e
    if k == 'ordinal':
        ts = L.coin_t.get(coin, [])
        i, j = bisect.bisect_left(ts, a), bisect.bisect_left(ts, e)
        return 1 + j - i, (ts[j - 1] if j > i else e), False, None, fl                        # M:r7_one_plus_own_coin_fires_today
    idx = L.window(a, e, present)                                                              # M:r3_e_left_out_r23_present_incl
    if s['side'] == 'same':
        idx = [i for i in idx if L.fs[i] == side]                                              # M:r4_the_fire_side
    elif s['side'] == 'other':
        idx = [i for i in idx if L.fs[i] != side]                                              # M:r4_the_other_side
    if k == 'fires':
        v = len(idx)                                                                           # M:r4_r22_count_fires
    elif k == 'own_fires':
        idx = [i for i in idx if L.fc[i] == coin]; v = len(idx)                                # M:r20_refire_the_fire_coin_any_side
    elif k == 'coins_all':
        v = len({L.fc[i] for i in idx})                                                        # M:r21_crowd_distinct_coins_own_too
    elif k == 'coins':
        idx = [i for i in idx if L.fc[i] != coin]; v = len({L.fc[i] for i in idx})            # M:r5_other_coins_with_a_fire
    elif k == 'fades':
        idx = [i for i in idx if L.fx[i]]; v = len(idx)                                        # M:r6_fades_any_coin_own_too
    elif k == 'rank':
        v = 1 + len(idx)                                                                       # M:r8_rank_shared_at_one_second
    elif k == 'before':
        v = len(idx)                                                                           # M:r8_fires_before
    elif k == 'secs_since_first':
        v = secs(e - L.ft[idx[0]]) if len(idx) else 0                                          # M:r8_secs_since_first_0_when_none
    elif k == 'is_leader':
        v = 0 if len(idx) else 1                                                               # M:r8_leader_when_none
    else:
        raise ValueError('setting %s: counted %s' % (s['setting'], k))
    return v, (L.ft[idx[-1]] if len(idx) else e), False, None, fl                             # M:r19_known_at_latest_t_counted


def minute_value(L, s, me, ro, e=None):
    """a minute setting s of list L at the minute end me (with e: the fire's minute so far, [the start of e's minute, e]):
    (value, known_at, stale, reason, flags); ro = the roster's coins less BTC, or None"""
    W, k = s['window'], s['counted']
    if k == 'roster_n':
        return (None, me, False, 'NO_ROSTER', '') if ro is None else (len(ro), me, False, None, '')   # M:r10_s17_reads_no_fire
    if e is not None:
        a, b, as_of, incl = e - e % MIN, e, e, True                                            # M:r16_v_fire_minute_so_far_e_included
    elif W == 'minute':
        a, b, as_of, incl = me - MIN, me, me, False                                            # M:r9_the_minute_m_less_60_to_m
    else:
        a, b, as_of, incl = me - MIN - int(W) * US, me, me, False                              # M:r11_span_m_less_60_less_W
    if L.nofile(a, b):
        return None, as_of, False, 'NO_FILE', ''                                               # M:r14_no_file_not_stale
    if not L.seen(a, b):
        return None, as_of, True, 'LIST_SILENT', ''                                            # M:r13_list_silent_stale
    fl = L.flags(a, b)
    if k == 'share':
        if not ro:
            return None, as_of, False, 'NO_ROSTER', ''                                         # M:r10_no_roster
        first = L.window(a, a + MIN)                                                           # M:r11_the_minute_m_less_60_less_W
        if not len(first):
            return None, as_of, False, 'NO_FIRE', ''                                           # M:r11_no_fire_in_that_minute
        t0 = L.ft[first[0]]; rs = set(ro)
        idx = [i for i in L.window(t0, t0 + int(W) * US) if L.fc[i] in rs]                    # M:r11_roster_coins_in_t_first_plus_W
        v = (Decimal(len({L.fc[i] for i in idx})) / Decimal(len(ro))).quantize(SHARE, rounding=ROUND_HALF_UP)   # M:r11_share_4_places_half_up
        return v, (L.ft[idx[-1]] if idx else as_of), False, None, fl
    idx = L.window(a, b, incl)
    if s['side'] in SIDE:
        idx = [i for i in idx if L.fs[i] == SIDE[s['side']]]                                   # M:r9_s20_up_s21_down
    if k == 'fires':
        v = len(idx)                                                                           # M:r9_fires
    elif k == 'coins':
        v = len({L.fc[i] for i in idx})                                                        # M:r9_distinct_coins
    else:
        if not len(idx):
            return None, as_of, False, 'NO_FIRE', ''                                           # M:r9_no_fire_empty
        t0 = L.ft[idx[0]]
        if k == 'span':
            v = secs(L.ft[idx[-1]] - t0)                                                       # M:r9_span_last_less_first
        else:
            idx = [i for i in idx if L.ft[i] == t0]
            if k == 'leader':
                v = '_AND_'.join(sorted({L.fc[i] for i in idx}))                               # M:r9_leader_ties_alphabetical_and
            elif k == 'leader_t':
                v = secs(t0 - a)                                                               # M:r9_leader_t_after_minute_start
            else:
                raise ValueError('setting %s: counted %s' % (s['setting'], k))
    return v, (L.ft[idx[-1]] if len(idx) else as_of), False, None, fl                         # M:r19_known_at_latest_t_counted


def lists(D, forensics, packs, expected):
    rd = RD.FireListReader(for_root=forensics, packs=packs, expected=expected)                 # M:r18_expected_sha16
    return rd, {'E': FireList(rd, 'engine', D)}                                                # M:r1_engine_value_r17_replay_never_read


def fid_row(r, fid):
    """rule 24, THE FIRE ID FORM: 'fid=<fid>' joined to the row's flags by ',' (the words sorted), on an empty row too"""
    fl = sorted(set([x for x in r[6].split(',') if x] + ['fid=' + str(fid)]))                   # M:r24_fid_in_the_flags
    return r[:6] + (','.join(fl),)                                                             # M:r24_comma_joined_sorted


def row(who, as_of, r):
    v, ka, stale, reason, fl = r
    if reason is not None:
        return (who, as_of, None, as_of, stale, reason, '')                                    # M:r15_empty_value_no_flag
    return (who, as_of, v, ka, False, None, fl)


def manifest(rd, ro):
    lines = ['%s@%s' % (os.path.basename(p), h) for p, h in rd.sources.items()]
    # M:r17_the_replay_index_never_read (edition 1 hashed it into the manifest)
    if ro:
        lines.append('%s@%s' % (os.path.basename(ro[0]), ro[1]))
    return ''.join(x + '\n' for x in sorted(set(lines)))


def day(D, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """the fire settings at every fire of D and the minute settings at the 1,440 minute ends of D, the engine beside: ({name: [row]}, manifest)"""
    rd, L = lists(D, forensics, packs, expected); ro = roster(D, forensics); rs = ro[2] if ro else None
    R = L['E']; d0 = RD.d0_us(D); out = {}
    fires = [i for i in range(len(R.ft)) if d0 <= R.ft[i] < d0 + DAYUS]                        # M:c_day_every_fire_of_D
    for s in FIRE_SET:
        sid = s['setting']; o = out.setdefault(sid, [])
        pv = out.setdefault(sid + '.present_off', []) if sid in PRESENT else None
        for i in fires:
            e, c, sd, fid = R.ft[i], R.fc[i], R.fs[i], R.fid[i]
            o.append(fid_row(row(fid, e, fire_value(R, s, e, c, sd)), fid))                    # M:c_day_fire_row_keyed_by_fid_r24_fid_flag
            if pv is not None:
                pv.append(fid_row(row(fid, e, fire_value(R, s, e, c, sd, present=True)), fid))   # M:r23_v_present_beside_day
    points = [d0 + k * MIN for k in range(1440)]                                               # M:c_day_1440_minute_ends
    for s in MIN_SET:
        sid = s['setting']
        out[sid] = [row('MARKET', me, minute_value(R, s, me, rs)) for me in points]
    return out, manifest(rd, ro)


def at(e_us, coin, side, forensics=PT.FOR, packs=None, expected=None, workers=1):
    """the read at the moment e for the fire (coin, side 'up' or 'down'): ({name: row}, manifest)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    rd, L = lists(D, forensics, packs, expected); ro = roster(D, forensics); rs = ro[2] if ro else None
    R = L['E']; sd = SIDE[side]; me = e_us - e_us % MIN; out = {}                  # M:r16_last_full_minute_at_or_before_e
    for s in FIRE_SET:
        sid = s['setting']
        out[sid] = row(coin, e_us, fire_value(R, s, e_us, coin, sd))                           # M:r16_fire_setting_window_ends_at_e
        if sid in PRESENT:
            out[sid + '.present_off'] = row(coin, e_us, fire_value(R, s, e_us, coin, sd, present=True))   # M:r23_v_present_beside_at
    for s in MIN_SET:
        sid = s['setting']
        out[sid] = row('MARKET', me, minute_value(R, s, me, rs))                               # M:r16_minute_setting_last_full_minute
        if s['window'] == 'minute':
            out[sid + '.fire_second_off'] = row('MARKET', e_us, minute_value(R, s, me, rs, e=e_us))   # M:r16_v_fire_beside
    return out, manifest(rd, ro)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16; a fire setting's row is at its fire
    (age_at_entry 0) unless the caller names the entry"""
    src = [('SOURCE_Y3v4_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    ms = STALE_S['engine']                                                                    # M:stamp_max_staleness_739
    fire = name.split('.')[0] in {s['setting'] for s in FIRE_SET}                            # V-PRESENT rows are fire rows
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us if entry_us is not None else (P if fire else None), ms, st, rs,
                     [x for x in fl.split(',') if x]) for who, P, v, ka, st, rs, fl in rows]
