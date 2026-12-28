#!/usr/bin/env python3
"""prod_COIN_C5_v4.py (CLK for the JUDGE, 6 Oct 2026 22:0xZ, board cf). PAPER F258. EDITION 4 = edition 3 (prod_COIN_C5_v3.py 749a9a927cc05f7d:
edition 2 prod_COIN_C5_v2.py 2044fcbeac4acde3 wrapped whole, plus l0b(), the fire id form) written out whole, with ONLY: (1) Y1 through
code/edition_loader_v1.py 175ef84d1e97c41a, Y1 = EL.load('Y1') (FOR CLK 21:44:51Z (a); FOR ALL 21:41:50Z: edition 2 imported prod_Y1_v2);
(2) RULE 22 of CARD_COIN_C5_V5.md: l0b() writes 'pid=<pid>' after the flags of every row of a position (who P:<pid>, '<S>.positions_off'), as
Y1 writes it on its own position rows (a position is no fire, ruling 1: never a fid); every engine fire's row keeps its 'fid=<fid>' (rule 21).
Every value, reason, stale, known_at and as_of is edition 3's. EDITION 2, as written:
prod_COIN_C5_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = prod_COIN_C5_v1.py (413ce284788e36be) on the owner's
fire-list ruling (5 Oct 2026, 04:40 UTC; OWNER_RULINGS_20261005_RULED_V1 ruling 1 A), from registers/CARD_COIN_C5_V3.md: built on Y1
edition 2 (prod_Y1_v2.py: the engine's CUSUM EXHAUSTION triggers E:<fid> the value, the positions P:<pid> beside as '<S>.positions_off');
the fires are Y1 edition 2's (fires(): the engine list, then positions(): the positions); the replay is never read. Changed lines only:
rule 1 (the two lists), rule 8 (the minute rule beside on the value's S04 and S05, the only settings it can change there), rule 16
(the engine list has no card: NO_CARD), rule 18 (at(e) on the engine list by default), rule 20 (the positions beside, switched off,
'<S>.positions_off', the value's rules). Edition 1's docstring follows (its lists P and R are now E and P).
prod_COIN_C5_v1.py (the JUDGE lane, agent CO2b, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C5 coin_history,
written from its card registers/CARD_COIN_C5_V1.md (19 rules, O1 to O7 as applied) and its settings registers/SETTINGS_COIN_C5_V1.tsv
(18 settings), nothing else. For one fire of one coin, at the fire's second t: the coin's own last fire of the same list (over 00:00 of D-1
to t) and what was known of it at t (its card net, reached_06, stop_touched_3pct, whether it was ever graded), the coin's own fire counts
today and in 4 hours, and its own book (open, resolved, the resolved net and win share). Built on Y1 fire_outcome (prod_Y1_v1.day: S12,
S14, S16, S22 by fire) and the fires of the list by Y1's own rule (prod_Y1_v1.fires on prod_reader_fire_list_v1.FireListReader). It reads
no file itself and stamps through prod_stamper_v2.py. No clock, no randomness, no file written: the same inputs give the same rows.
  day(D, inputs=None, ...)              one row per fire of D (both lists, Y1's order, Y1's who), as_of the fire's t0, every setting, with
                                        '<S>.minute_rule_off' (S03 to S07, S14 to S17) beside, switched off
  at(e_us, coin, lst='P', inputs=None)  every setting for a fire of the coin on the list (P positions, R replayed) at the moment e
inputs = {'Y1': {d: (rows, manifest)}, 'FIRES': {d: (fires, manifest)}} for d = D-1 and D (a bare value is taken with an empty manifest);
an input not given is computed by calling its producer; a day missing from a given input: every value empty NO_INPUT.
Both return ({name: [row]} or {name: row}, the source manifest); a row is (who or coin, as_of_us, value or None, known_at_us, stale,
empty_reason, flags), known_at = as_of. stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>'.
  python3 -c "import prod_COIN_C5_v1 as P; out, man = P.day('20260917'); print(sum(len(v) for v in out.values()))" (from code/)"""
import bisect, csv, datetime, hashlib, os, sys
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL
Y1 = EL.load('Y1')                                                                         # edition 4: the newest passed Y1 (the one loader)
import l0b_fire_form_v1 as FF
import prod_reader_fire_list_v1 as RF
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US; DAYUS = 86_400 * US
H4 = 14_400 * US                                                                         # M:r15_four_hours_14400s
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_COIN_C5_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
GRADE = {'S12': 'reach', 'S14': 'stop', 'S16': 'net', 'S22': 'entry'}                    # M:r9_r10_r13_Y1_settings_read
MINUTE_ME = ('last_reach', 'last_stop')                                                  # M:r8_minute_rule_beside_S04_S05
WORDS = {'last_known_w': {1: 'KNOWN', 0: 'UNKNOWN'}, 'last_truncated_w': {1: 'TRUNCATED', 0: 'WHOLE'}, 'last_ungraded_w': {1: 'UNGRADED', 0: 'GRADED'}}   # M:r14_the_words
STALE_S = 0                                                                              # M:r17_max_staleness_0
PRODUCER = list(dict.fromkeys([os.path.abspath(__file__), SETTINGS, FF.THIS] + list(Y1.PRODUCER)))


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_start_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def day_of(u):
    return datetime.datetime.fromtimestamp(u // US, datetime.timezone.utc).strftime('%Y%m%d')


def unpack(x):
    return x if isinstance(x, tuple) else (x, '')


def manifest(*texts):
    lines = sorted({l for t in texts for l in (t or '').splitlines() if l.strip()})
    return ''.join(l + '\n' for l in lines)


def fires_day(d, forensics=PT.FOR, packs=None, expected=None):
    """the fires of d by Y1 edition 2's own rules (fires: the engine list E; positions: P, beside) on the fire list reader: ([(who, coin, t0, side, card)], manifest)"""
    rd = RF.FireListReader(for_root=forensics, packs=os.path.join(packs, 'fire_list_v1') if packs else None, expected=expected)
    F = Y1.fires(rd, d) + Y1.positions(rd, d)                                            # M:r1_engine_value_then_positions_beside
    return F, Y1.manifest(dict(rd.sources))


def gather(D, inputs, kw):
    """the fires and Y1's rows of D-1 and D (rule 2): ({'Y1': {d: rows}, 'FIRES': {d: fires}}, manifest, a day missing)"""
    days = (shift(D, -1), D); inputs = dict(inputs or {}); I, mans, missing = {}, [], False
    for name, call in (('Y1', lambda d: Y1.day(d, forensics=kw['forensics'], store=kw['store'], packs=kw['packs'], expected=kw['expected'], workers=kw['workers'])),
                       ('FIRES', lambda d: fires_day(d, kw['forensics'], kw['packs'], kw['expected']))):
        I[name] = {}
        for d in days:
            if name in inputs:
                if d not in inputs[name]:
                    missing = True; continue                                             # M:r2_a_day_not_handed_in
                rows, m = unpack(inputs[name][d])
            else:
                rows, m = call(d)
            I[name][d] = rows; mans.append(m)
    return I, manifest(*mans), missing


class Book:
    """the fires of D-1 and D with their Y1 grades, by (coin, list) in time order then Y1's order (rules 1, 3, 5)"""

    def __init__(self, D, I):
        self.D, self.lo = D, day_start_us(shift(D, -1))                                    # M:r3_window_from_00_00_of_D_1
        self.by, self.fires = {}, []
        for di, d in enumerate((shift(D, -1), D)):
            ix = {s: {r[0]: r for r in I['Y1'][d].get(s, []) + I['Y1'][d].get(s + '.positions_off', [])} for s in GRADE}   # M:r1_Y1_value_and_positions_rows
            for k, (who, coin, t0, side, card) in enumerate(I['FIRES'][d]):
                g = dict(who=who, coin=coin, t=int(t0), side='LONG' if side > 0 else 'SHORT', lst=who.split(':')[0], key=(int(t0), di, k), day=d)   # M:r7_side_word
                for s, nm in GRADE.items():
                    r = ix[s].get(who)
                    g[nm] = (None, 'NO_INPUT', g['t']) if r is None else (r[2], r[5], int(r[3]))   # (value, reason, written)
                self.fires.append(g)
                self.by.setdefault((coin, g['lst']), []).append(g)
        for v in self.by.values():
            v.sort(key=lambda g: g['key'])
        self.ts = {k: [g['key'] for g in v] for k, v in self.by.items()}

    def own(self, coin, lst, t, f=None):
        """rule 3 (f, a fire of D: its earlier fires of the same second too) and rule 4 (a moment: t_g < t)"""
        v = self.by.get((coin, lst), []); ks = self.ts.get((coin, lst), [])
        hi = bisect.bisect_left(ks, f['key']) if f is not None else bisect.bisect_left(ks, (t, -1, -1))   # M:r3_t_g_below_t_or_earlier_in_order
        lo = bisect.bisect_left(ks, (self.lo, -1, -1))
        return v[lo:hi]


def is_known(w, t, minute):
    return (w // MIN <= t // MIN) if minute else (w <= t)                                  # M:r8_known_at_or_before_t M:r8_minute_rule_variant


def setting(me, own, t, lst, minute=False):
    """(value or None, reason or None) of one setting from the own fires at t (rules 5 to 16)"""
    if me in ('since', 'last_side', 'last_net', 'last_reach', 'last_stop', 'last_known', 'last_known_w', 'last_truncated',
              'last_truncated_w', 'last_ungraded', 'last_ungraded_w'):
        if not own:
            return None, 'FIRST_TODAY'                                                     # M:r5_no_own_fire
        last = own[-1]                                                                     # M:r5_latest_t_then_latest_in_order
        if me == 'since':
            return Decimal(t - last['t']) / Decimal(US), None                              # M:r6_seconds_exact
        if me == 'last_side':
            return last['side'], None
        if me in ('last_truncated', 'last_truncated_w'):
            return (0, None) if me == 'last_truncated' else (WORDS[me][0], None)            # M:r12_never_cut
        if me in ('last_ungraded', 'last_ungraded_w'):
            u = 1 if last['entry'][0] is None else 0                                       # M:r13_no_entry_mid
            return (u, None) if me == 'last_ungraded' else (WORDS[me][u], None)
        v, rs, w = last[{'last_reach': 'reach', 'last_stop': 'stop'}.get(me, 'net')]
        if not is_known(w, t, minute):
            out = (None, 'NOT_KNOWN')                                                      # M:r9_not_known
        else:
            out = (None, rs) if v is None else (v, None)                                   # M:r9_Y1_value_or_its_reason
        if me in ('last_net', 'last_reach', 'last_stop'):
            return out
        k = 1 if out[0] is not None else (0 if out[1] == 'NOT_KNOWN' else None)             # M:r11_known_1_or_0
        if k is None:
            return None, out[1]
        return (k, None) if me == 'last_known' else (WORDS[me][k], None)
    if me == 'today_n':
        d0 = day_start_us(day_of(t))
        return sum(1 for g in own if g['t'] >= d0), None                                   # M:r15_today
    if me == 'h4_n':
        return sum(1 for g in own if g['t'] >= t - H4), None                               # M:r15_four_hours_edge_counted
    if me == 'ungraded_n':
        return sum(1 for g in own if g['entry'][0] is None), None                          # M:r15_ungraded_count
    if lst != 'P':
        return None, 'NO_CARD'                                                             # M:r16_engine_list_no_card_no_book
    res = [g for g in own if g['net'][0] is not None and is_known(g['net'][2], t, minute)]  # M:r16_resolved
    if me == 'open_n':
        return sum(1 for g in own if g['net'][0] is not None and not is_known(g['net'][2], t, minute)), None   # M:r16_open
    if me == 'res_n':
        return len(res), None
    if me == 'res_net':
        return sum((Decimal(str(g['net'][0])) for g in res), Decimal(0)), None            # M:r16_exact_sum_0_when_none
    if not res:
        return None, 'NONE_RESOLVED'                                                       # M:r16_no_resolved_share
    wins, n = sum(1 for g in res if Decimal(str(g['net'][0])) > 0), len(res)               # M:r16_win_above_0
    q, r = divmod(wins * 10_000, n)
    return Decimal(q + (1 if 2 * r >= n else 0)).scaleb(-4), None                          # M:r16_4_decimals_half_up


def rows_at(who, t, own, lst, missing):
    """{name: row} of every setting for one fire (or moment) at t (rules 2, 17, 20): the engine list under the setting's name (and the
    minute rule beside), a position under '<setting>.positions_off'"""
    out = {}
    for s in SET:
        sid, me = s['setting'], s['measure']
        if lst == 'P':
            names = ((sid + '.positions_off', False),)                                     # M:r20_positions_beside_switched_off
        else:
            names = ((sid, False),) + (((sid + '.minute_rule_off', True),) if me in MINUTE_ME else ())
        for name, minute in names:
            v, rs = (None, 'NO_INPUT') if missing else setting(me, own, t, lst, minute)    # M:r2_no_input_every_value
            out[name] = (who, t, v, t, False, rs, '') if v is None else (who, t, v, t, False, None, '')   # M:r17_known_at_as_of_t_no_flag
    return out


def _kw(forensics, store, packs, expected, workers):
    return dict(forensics=forensics, store=store, packs=packs, expected=expected, workers=workers)


def day(D, inputs=None, forensics=PT.FOR, store=PT.STORE, packs=None, expected=None, workers=1):
    """one row per fire of D, every setting and the variant beside: ({name: [row]}, manifest text)"""
    I, man, missing = gather(D, inputs, _kw(forensics, store, packs, expected, workers))
    out = {s['setting']: [] for s in SET}
    out.update({s['setting'] + '.minute_rule_off': [] for s in SET if s['measure'] in MINUTE_ME})
    out.update({s['setting'] + '.positions_off': [] for s in SET})
    if D not in I['FIRES'] or (shift(D, -1) not in I['FIRES']) or missing:
        fires = [f for f in (I['FIRES'].get(D) or [])]
        for who, coin, t0, side, card in fires:
            for name, row in rows_at(who, int(t0), [], who.split(':')[0], True).items():
                out[name].append(row)
        return out, man
    B = Book(D, I)
    for f in B.fires:
        if f['day'] != D:
            continue
        for name, row in rows_at(f['who'], f['t'], B.own(f['coin'], f['lst'], f['t'], f), f['lst'], False).items():   # M:r18_one_row_per_fire_of_D
            out[name].append(row)
    return out, man


def at(e_us, coin, lst='E', inputs=None, forensics=PT.FOR, store=PT.STORE, packs=None, expected=None, workers=1):
    """every setting for a fire of the coin on the list at the moment e (rules 4, 18; lst E the engine list, the value, or P the positions
    beside, their names '<S>.positions_off'): ({name: row}, manifest text)"""
    D = day_of(e_us)
    I, man, missing = gather(D, inputs, _kw(forensics, store, packs, expected, workers))
    if missing:
        return rows_at(coin, e_us, [], lst, True), man
    B = Book(D, I)
    return rows_at(coin, e_us, B.own(coin, lst, e_us), lst, False), man                     # M:r4_own_before_e


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row (CARD_COIN_C5 part 2) through the stamper; source = the inputs' manifests, by name and sha16"""
    src = [('SOURCE_COIN_C5_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]


def l0b(out, fires):
    """{name: [(who, as_of_us, ...)]} -> the writer's form (coin, as_of_us, value, known_at_us, stale, empty_reason, flags): an engine
    fire's row (E:<fid>) with 'fid=<fid>' after its flags (rule 21, edition 3's), a position's row (P:<pid>) with 'pid=<pid>' (rule 22);
    fires = the fires of D [(who, coin, t, ...)]; as_of checked equal to the fire's t"""
    m = {}
    for f in fires:
        if f[0] in m:
            raise ValueError('the who %s twice' % (f[0],))
        m[f[0]] = (f[1], int(f[2]))
    for n, rows in out.items():
        for r in rows:
            if r[0] not in m or r[1] != m[r[0]][1]:
                raise ValueError('%s: the row %r is not at its fire' % (n, tuple(r[:2])))
    w = FF.by_who(out, {x: (c, x[2:] if x.startswith('E:') else None) for x, (c, t) in m.items()})   # M:r21_fid_after_the_flags_engine_fires_only
    for n, rows in out.items():
        for k, r in enumerate(rows):
            if str(r[0]).startswith('P:'):
                a = w[n][k]; fl = a[6] or ''
                if 'pid=' in fl or 'fid=' in fl:
                    raise ValueError('%s: the position row %r carries an id already' % (n, tuple(r[:2])))
                w[n][k] = tuple(a[:6]) + ((fl + ',' if fl else '') + 'pid=' + str(r[0])[2:],)          # M:r22_pid_after_the_flags_of_a_position
    return w
