#!/usr/bin/env python3
"""prod_Y1_v5.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE, FOR A1E 11:41:44Z: PREP_Y1V2_D peaks 9.6 to 12.5 GB). DRAFT. EDITION 5 =
prod_Y1_v4.py (cefddf0d25996312) with ONE change, of memory only: Book reads its three days one at a time and lets each day's pack go
(rd.forget) as soon as its good stamps and mids are taken, and frees the day parts before the sort (edition 4 kept the three full packs of
the coin until the end). Every value, row, manifest and call unchanged. Edition 4's docstring follows.
prod_Y1_v4.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 4 = prod_Y1_v3.py (e2fe1e85adf05f39) on THE FIRE ID FORM, from
registers/CARD_Y1_V7.md rule 26: every row of day() carries its fire's id in its flags, fid=<fid> on an engine fire's rows (E:<fid>, every
setting and its .quotes_off) and pid=<pid> on a position's rows beside (P:<pid>, .positions_off), an empty row too; the rows stay keyed by who;
at() unchanged. No value changes. Edition 3's docstring follows.
prod_Y1_v3.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 3 = prod_Y1_v2.py (3f786fafa094e138) on the owner's ruling 5 of 5 Oct 2026 08:50Z (OWNER_RULINGS_20261005_RULED_V1.md 8efd890e7bcba100; DEFINITIONS_OWED_20261005.md bf5c67a0c8af4b52),
from registers/CARD_Y1_V5.md and SETTINGS_Y1_V2.tsv (28 settings): S24 is OUTCOMES.ref_exit_minute alone (rule 16: the UTC minute of the day of
the card's resolved_t, positions only, NO_CARD on an engine trigger; the 16 other metrics of edition 2's S24 dropped); S25 the move at 240
minutes (rule 23, the sample k = 240 only), S26 the -1.5 touch and S28 the +1.5 reach (rule 24, the generic touch and reach rules with the
settings' levels), S27 the ride's best move, the largest minus move (rule 25): the inputs of Y2 edition 3. Nothing else changed.
Edition 2's docstring follows.
prod_Y1_v2.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 2 = prod_Y1_v1.py (the JUDGE lane F) on the owner's fire-list ruling (5 Oct
2026, 04:40 UTC), from registers/CARD_Y1_V3.md: the fires are the engine's CUSUM, CUSUM_W30 and CUSUM_W40 rows of mode EXHAUSTION, neither bad
nor repeated (E:<fid>, the window tagged by the fid), our side the fade, against the trigger's dir (rules 1, 2); the replay is never read; the
positions (the engine's booked cards) sit beside, switched off: every setting on every position, named '<S>.positions_off' (P:<pid>, the card's
fields filled); V-QUOTES ('<S>.quotes_off') beside the engine's fires as before. Edition 1's docstring follows (its R:<fid> rows are now E:<fid>).
prod_Y1_v1.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF Y1 fire_outcome, written from its card
registers/CARD_Y1_V1.md (21 rules) and its settings registers/SETTINGS_Y1_V1.tsv (24 settings), nothing else. It reads the fire list only
through prod_reader_fire_list_v1.py (the positions and the replayed triggers, each fire tagged P or R), the top of the book only through
prod_reader_book_ticker_v2.py (quotes beside, switched off, through prod_reader_quotes_v2.py), the week's roster (A1's form), and stamps
through prod_stamper_v2.py. No clock, no randomness; the only files written are the readers' own packs (in the packs folder named).
  day(D)                  every setting at every fire of D: every position whose representing card is good (P:<pid>) and every replayed
                          EXHAUSTION trigger neither bad nor repeated (R:<fid>); beside, switched off, V-QUOTES ('<S>.quotes_off')
  at(e_us, coin, side)    every setting for a fire of the coin on the side ('LONG' or 'SHORT') at the moment e (no card: S16 to S21 NO_CARD)
day() returns ({name: [row]}, the source manifest); at() returns ({name: row}, the manifest). A row is (who, as_of_us, value or None,
known_at_us, stale, empty_reason, flags): who is P:<pid>, R:<fid> or the coin (at); as_of = known_at = the end of what the value reads
(card rule 18). A move is exact and rounded once, half up, by integer arithmetic. stamp_rows() gives the 8 stamps. Every rule is one line
marked '# M:r<n>_<name>' (n = the card's rule number).
  python3 -c "import prod_Y1_v1 as Y; out, man = Y.day('20260917'); print(sum(len(v) for v in out.values()))"   (from code/)"""
import bisect, csv, datetime, hashlib, os, sys
from decimal import Decimal, ROUND_HALF_UP
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_fire_list_v1 as RF
import prod_reader_book_ticker_v2 as RB
import prod_reader_quotes_v2 as RQ
import prod_stamper_v2 as ST
US = RF.US; MIN = 60 * US; DAYUS = 86400 * US
FRESH = 30 * US                                                                              # M:r4_known_when_30_s_old_or_less
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_Y1_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), RF.THIS, RB.THIS, RQ.THIS, os.path.abspath(ST.__file__), SETTINGS]


def fmt(d):
    """a Decimal as written, trailing zeros dropped, never in exponent form"""
    s = format(d.normalize(), 'f')
    return Decimal('0' if s in ('-0', '') else s)


def q(num, den, places):
    """num / den rounded once to the places, half up (a tie away from 0), by integer arithmetic"""
    sg = -1 if (num < 0) != (den < 0) and num != 0 else 1
    a, b = abs(num) * 10 ** places, abs(den); n, r = divmod(a, b)
    if 2 * r >= b:
        n += 1
    return Decimal(sg * n).scaleb(-places)


def monday(D):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:]))
    return (d - datetime.timedelta(days=d.weekday())).strftime('%Y%m%d')


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def symbols(D, forensics):
    """the roster's binance_symbol of each coin (rule 3)"""
    p = os.path.join(forensics, 'knowledge', 'roster', 'ROSTER_%s.csv' % monday(D))
    if not os.path.exists(p):
        return {}, None
    rows = list(csv.DictReader(l for l in open(p) if not l.startswith('#')))
    return {r['coin']: r.get('binance_symbol') or r['coin'] + 'USDT' for r in rows}, (p, ST.sha16(p))


class Book:
    """one coin's top of the book of D-1, D and D+1 from one reader (book_ticker or quotes): the good rows in time and file order"""

    def __init__(self, R, coin, sym, D, store, expected, packs):
        self.rd = rd = R(coin, store=store, expected=expected, symbol=sym, packs=packs)
        self.days, T, M = set(), [], []
        for k in (-1, 0, 1):
            d = shift(D, k); pk = rd.pack(d)                                                   # M:r20_checksum_stops_the_run
            if pk['meta']['status'] == 'NO_FILE':
                continue                                                                       # M:r17_no_book_file
            self.days.add(RB.d0_us(d) // DAYUS)
            pp = int(pk['meta']['pp']); good = ~pk['bad']                                      # M:r4_good_rows_only
            T.append(pk['t'][good]); M.append((pk['bid_px'][good].astype(np.int64) + pk['ask_px'][good].astype(np.int64), pp))
            rd.forget(d); del pk, good                                                      # v5: one day's pack in memory at a time
        P = max([pp for _, pp in M], default=0)
        self.scale = 2 * 10 ** P                                                               # M:r4_mid_bid_plus_ask_over_2
        t = np.concatenate(T) if T else np.zeros(0, dtype=np.int64)
        m = np.concatenate([a * np.int64(10 ** (P - pp)) for a, pp in M]) if M else np.zeros(0, dtype=np.int64)
        del T, M                                                                               # v5: the day parts freed before the sort
        o = np.argsort(t, kind='stable'); self.t, self.m = t[o], m[o]                          # M:r4_file_order_inside_a_stamp
        for k in (-1, 0, 1):
            rd.forget(shift(D, k))

    def top(self, u):
        """(the stamp, 2 x mid x 10^P) of the last good row stamped at or before u, or None"""
        i = int(np.searchsorted(self.t, u, 'right')) - 1                                       # M:r4_stamped_at_or_before_u
        return None if i < 0 else (int(self.t[i]), int(self.m[i]))


def outcome(s, t0, side, card, B):
    """setting s for a fire at t0 (microseconds), our side +1 / -1, its card (or None), the book B: (value, as_of, stale, reason)"""
    g = s['given']; H = int(s['horizon_min']) if s['horizon_min'] else 0; end = t0 + H * MIN
    if g == 'entry_min':
        return (t0 % DAYUS) // MIN, t0, False, None                                            # M:r13_utc_minute_of_the_day
    if g.startswith('card_'):
        if card is None:
            return None, t0, False, 'NO_CARD'                                                  # M:r14_no_card
        v = {'card_net': card['net'], 'card_trail': 1 if card['outcome'] == 'TRAIL_EXIT' else 0,          # M:r14_trail_exit
             'card_hold': (Decimal(card['hold_s']) / 60).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),   # M:r14_hold_minutes_2_places
             'card_outcome': card['outcome'], 'card_mae': card['mae'], 'card_peak': card['peak'],
             'card_exit_min': (card['res'] % DAYUS) // MIN}[g]                                  # M:r16_exit_minute_of_resolved_t_rounded_down
        return v, card['res'], False, None                                                     # M:r18_card_known_at_resolved_t
    if any(d not in B.days for d in range((t0 - FRESH) // DAYUS, end // DAYUS + 1)):
        return None, end, False, 'NO_FILE'                                                     # M:r17_span_t0_less_30_to_end
    e = B.top(t0)
    if e is None or e[0] < t0 - FRESH:
        return None, end, True, 'NO_TOP'                                                       # M:r5_no_entry_top
    M0 = e[1]
    if g == 'entry_px':
        return fmt(Decimal(M0) / B.scale), t0, False, None                                     # M:r15_p0_exact
    if g == 'entry_t':
        return fmt(Decimal(e[0] - (t0 - t0 % DAYUS)) / US), t0, False, None                    # M:r15_entry_row_stamp_after_00_00_of_t0_day
    ks = [H] if g in ('in_profit', 'move_at') else range(1, H + 1)                                          # M:r7_samples_1_to_H
    d = {}
    for k in ks:
        x = B.top(t0 + k * MIN)                                                                # M:r6_sample_t0_plus_k_minutes
        d[k] = None if x is None or x[0] < t0 + k * MIN - FRESH else side * (x[1] - M0)        # M:r6_move_numerator_our_side
    if g == 'n_fin':
        return sum(1 for k in ks if d[k] is not None), end, False, None                        # M:r10_n_known_samples
    if g == 'first_profit':
        for k in ks:
            if d[k] is None:
                return None, end, True, 'NO_TOP'                                               # M:r11_hole_before_first_profit
            if d[k] > 0:
                return k, end, False, None                                                     # M:r11_first_k_above_0
        return None, end, False, 'NOT_REACHED'                                                 # M:r11_not_reached
    if any(d[k] is None for k in ks):
        return None, end, True, 'NO_TOP'                                                       # M:r7_seen_through_the_span
    pc = lambda n: q(100 * n, M0, 4)                                                           # move = 100 x n / M0, 4 places
    if g == 'in_profit':
        return (1 if d[H] > 0 else 0), end, False, None                                        # M:r8_in_profit_above_0
    if g == 'move_at':
        return pc(d[H]), end, False, None                                                      # M:r23_move_at_240_4_places_half_up
    if g == 'peak':
        return pc(max(d.values())), end, False, None                                           # M:r9_peak
    if g == 'ride_peak':
        return pc(-min(d.values())), end, False, None                                          # M:r25_ride_best_the_largest_minus_move
    if g == 'mae':
        return pc(max(0, -min(d.values()))), end, False, None                                  # M:r9_mae_size
    if g == 'drawdown':
        top_ = max(d.values()); k0 = min(k for k in ks if d[k] == top_)                        # M:r9_first_k_of_the_peak
        return pc(top_ - min(d[k] for k in ks if k >= k0)), end, False, None                   # M:r9_drop_to_the_lowest_after
    if g == 'share_profit':
        return q(sum(1 for k in ks if d[k] > 0), H, 4), end, False, None                       # M:r10_share_4_places
    th = Decimal(s['threshold'])
    hit = lambda k: Decimal(100 * d[k]) - th * M0                                              # 100 x n - th x M0: the move less th, times M0
    if g == 'reach':
        return (1 if any(hit(k) >= 0 for k in ks) else 0), end, False, None                    # M:r12_reach_at_or_above
    if g == 'never_below':
        return (1 if all(hit(k) >= 0 for k in ks) else 0), end, False, None                    # M:r12_never_below
    if g == 'touch':
        return (1 if any(hit(k) <= 0 for k in ks) else 0), end, False, None                    # M:r12_touch_at_or_below
    raise ValueError('setting %s: given %s' % (s['setting'], g))


CUSUM = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')                                                  # M:r1_the_three_cusum_windows


def positions(rd, D):
    """beside, switched off: [(who, coin, t0_us, side, card)] of the positions, in file order (edition 1's rules 1 and 2)"""
    out = []
    pk = rd.pack('positions', D)
    if pk['meta']['has']:
        coins, outs, sc = pk['meta']['coins'], pk['meta']['outcomes'], pk['meta']['scale']
        num = lambda f, i: fmt(Decimal(int(pk[f][i])).scaleb(-sc[f]))                          # a card's number as written
        for j in range(len(pk['p_pid'])):
            i = int(pk['p_rep'][j])
            if pk['bad'][i]:
                continue                                                                       # M:r1_representing_card_good
            card = dict(net=num('net_pct', i), mae=num('mae_pct', i), peak=num('peak_pct', i), hold_s=int(num('hold_s', i)),
                        outcome=outs[pk['outcome'][i]], res=int(pk['arr'][i]))
            out.append(('P:' + str(pk['p_pid'][j]), coins[pk['p_coin'][j]], int(pk['p_t'][j]), int(pk['p_tdir'][j]), card))   # M:r2_card_t_trade_dir
    return out


def fires(rd, D):
    """rules 1 and 2: [(who, coin, t0_us, side, None)] of the engine's CUSUM EXHAUSTION triggers, in file order; the replay never read"""
    out = []
    rp = rd.pack('engine', D)
    if rp['meta']['has']:
        coins, modes, tts = rp['meta']['coins'], rp['meta']['modes'], rp['meta']['trigger_types']
        for i in range(len(rp['t'])):
            if rp['bad'][i] or rp['dup'][i] or tts[rp['trigger_type'][i]] not in CUSUM or modes[rp['mode'][i]] != 'EXHAUSTION':
                continue                                                                       # M:r1_engine_cusum_exhaustion_neither_bad_nor_repeated
            out.append(('E:' + str(rp['fid'][i]), coins[rp['coin'][i]], int(rp['t'][i]), -int(rp['dir'][i]), None))   # M:r2_fade_against_the_trigger
    return out


def row(who, r):
    v, as_of, stale, reason = r
    if reason is not None:
        return (who, as_of, None, as_of, stale, reason, '')                                    # M:r18_empty_known_at_as_of
    return (who, as_of, v, as_of, False, None, '')                                             # M:r18_known_at_equals_as_of


def idrow(r):
    """rule 26, THE FIRE ID FORM: the fire's id in the flags: fid=<fid> for an engine fire (E:<fid>), pid=<pid> for a position (P:<pid>)"""
    who = str(r[0])
    if who.startswith('E:'):
        w = 'fid=' + who[2:]                                                                   # M:r26_fid_of_an_engine_fire
    elif who.startswith('P:'):
        w = 'pid=' + who[2:]                                                                   # M:r26_pid_of_a_position
    else:
        raise ValueError('a day row keyed %r is neither an engine fire nor a position' % who)
    fl = sorted(set([x for x in (r[6] or '').split(',') if x] + [w]))                          # M:r26_comma_joined_sorted_empty_too
    return tuple(r[:6]) + (','.join(fl),)


def books(coin, D, forensics, store, expected, packs):
    sym = symbols(D, forensics)[0].get(coin, coin + 'USDT')                                    # M:r3_roster_symbol_else_coin_usdt
    pb = os.path.join(packs, 'book_ticker_v2') if packs else None; pq = os.path.join(packs, 'quotes_v2') if packs else None
    return Book(RB.BookTickerReader, coin, sym, D, store, expected, pb), Book(RQ.QuotesReader, coin, sym, D, store, expected, pq)   # M:r19_quotes_beside


def manifest(sources):
    return ''.join('%s@%s\n' % (os.path.basename(p), h) for p, h in sorted(sources.items()))


def day(D, forensics=PT.FOR, store=PT.STORE, packs=None, expected=None, workers=1):
    """every setting at every fire of D, V-QUOTES beside: ({name: [row]}, manifest)"""
    rd = RF.FireListReader(for_root=forensics, packs=os.path.join(packs, 'fire_list_v1') if packs else None, expected=expected)   # M:r20_expected_sha16
    F = fires(rd, D); FP = positions(rd, D); out = {s['setting']: [] for s in SET}; out.update({s['setting'] + '.quotes_off': [] for s in SET})
    out.update({s['setting'] + '.positions_off': [] for s in SET}); resp = {}
    src = dict(rd.sources); res = {}
    for coin in sorted({f[1] for f in F} | {f[1] for f in FP}):
        Bb, Bq = books(coin, D, forensics, store, expected, packs); src.update(Bb.rd.sources); src.update(Bq.rd.sources)
        for k, (who, c, t0, side, card) in enumerate(F):
            if c == coin:
                res[k] = {s['setting']: (outcome(s, t0, side, card, Bb), outcome(s, t0, side, card, Bq)) for s in SET}
        for k, (who, c, t0, side, card) in enumerate(FP):
            if c == coin:
                resp[k] = {s['setting']: outcome(s, t0, side, card, Bb) for s in SET}           # M:v_positions_beside_switched_off
    for k, (who, c, t0, side, card) in enumerate(F):                                           # M:c_day_one_row_per_fire_in_list_order
        for s in SET:
            a, b = res[k][s['setting']]
            out[s['setting']].append(idrow(row(who, a))); out[s['setting'] + '.quotes_off'].append(idrow(row(who, b)))   # M:r26_every_engine_row
    for k, (who, c, t0, side, card) in enumerate(FP):
        for s in SET:
            out[s['setting'] + '.positions_off'].append(idrow(row(who, resp[k][s['setting']])))   # M:r26_every_position_row
    ro = symbols(D, forensics)[1]
    if ro:
        src[ro[0]] = ro[1]
    return out, manifest(src)


def at(e_us, coin, side, forensics=PT.FOR, store=PT.STORE, packs=None, expected=None, workers=1):
    """every setting for a fire of the coin on the side at e (rule 21): ({name: row}, manifest)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    Bb, Bq = books(coin, D, forensics, store, expected, packs); sd = 1 if side == 'LONG' else -1; out = {}
    for s in SET:
        out[s['setting']] = row(coin, outcome(s, e_us, sd, None, Bb))                          # M:r21_at_no_card
        out[s['setting'] + '.quotes_off'] = row(coin, outcome(s, e_us, sd, None, Bq))
    src = dict(Bb.rd.sources); src.update(Bq.rd.sources)
    return out, manifest(src)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest by name and sha16; max_staleness 30 s"""
    src = [('SOURCE_Y1v4_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, 30, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
