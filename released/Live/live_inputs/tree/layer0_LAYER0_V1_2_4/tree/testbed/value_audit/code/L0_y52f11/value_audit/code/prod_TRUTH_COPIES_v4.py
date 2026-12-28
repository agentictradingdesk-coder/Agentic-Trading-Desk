#!/usr/bin/env python3
"""prod_TRUTH_COPIES_v4.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 4, THE CORE = edition 2 (prod_TRUTH_COPIES_v2.py
ef622f6a0e24fdf5) with ONLY its producer imports through the one loader (code/edition_loader_v1.py: the newest row of
registers/PRODUCER_EDITIONS.tsv, sha16 checked; FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z; registers/EDITION_IMPORTS_AUDIT_V1.tsv
7e465c01420c04a8, TRUTH_COPIES rows): C13, COIN_C1, COIN_C2, COIN_C3, COIN_C10, COIN_C1B and COIN_C5 (read only when an input is not
given; the build gives them all) are the editions in force, never their edition 1 or 2 by name. Every rule, value, setting and name
unchanged. It is not built by itself: edition 5 (prod_TRUTH_COPIES_v5.py) wraps it whole, as edition 3 wraps edition 2. EDITION 2 FOLLOWS.
prod_TRUTH_COPIES_v2.py (the JUDGE lane P2B, 5 Oct 2026). PAPER F258. EDITION 2 = prod_TRUTH_COPIES_v1.py (5d51f6620435d997) from
registers/CARD_TRUTH_COPIES_V5.md and registers/SETTINGS_TRUTH_COPIES_V2.tsv: (1) OPEN-3 ruled B by the JUDGE (a tie at the first t is broken
by the fid order, the same as TRUTH_MINUTE rule 8; rule 5); (2) COIN_C10 edition 2 (prod_COIN_C10_v2, the engine EXHAUSTION list) copied
by the fid as before; (3) COIN_C5 edition 3 (prod_COIN_C5_v2, the engine list the value) copied by its row E:<fid> (rule 7; rule 10: copied
when its rows are passed); (4) with inputs None the producer computes COIN_C1B and COIN_C5 too (rule 10). Edition 1's docstring follows.
prod_TRUTH_COPIES_v1.py (the JUDGE lane, agent TC, 5 Oct 2026). STEP 2 (build): THE PRODUCER OF TRUTH_COPIES, the 71
metrics cf.<metric>_f (class truth, family 'coin column at the fire (a copy)'), written from its card registers/CARD_TRUTH_COPIES_V2.md
(13 rules, OPEN-1 to OPEN-5 as applied) and its settings registers/SETTINGS_TRUTH_COPIES_V1.tsv, nothing else. For each minute of D that
holds a fire, the coin columns of the minute's first fire of a roster coin, each the copied COIN producer's own value for that coin at
that fire (its at(e): the last full minute for COIN_C1, C1B, C2, C3; the fire's own row by fid for COIN_C10), unchanged.
THE FIRES are an argument: the reader's pack of D (prod_reader_fire_list_v1.py), the engine's list today (the owner, 5 Oct 2026, 04:40
and 05:27 UTC), the replay's later (inputs LIST 'REPLAY'): rows of mode EXHAUSTION and trigger_type CUSUM, CUSUM_W30, CUSUM_W40, neither
bad nor repeated.
  day(D, inputs=None, ...)        one row per minute of D holding a roster fire, as_of the fire's t, every setting, with
                                  '<S>.any_coin_off' (V-ANY: the first fire of any coin; OFF_ROSTER when off the roster) beside
  at(e_us, coin=None, inputs=None) the copy at the first roster fire of the minute holding e, at or before e (coin is not used: the
                                  minute's first fire names the coin); else empty NO_FIRE; no fire file: NO_FILE
  first_fires(D, pack, roster, any_coin=False)  {minute start: (t_us, file index, fid, coin, trigger_type, dir)}
inputs = {'FIRES': pack, 'LIST': 'ENGINE', 'ROSTER': prod_C13_v1.roster(D), 'COIN_C1': {D: (rows, manifest)}, 'COIN_C2': ...,
'COIN_C3': ..., 'COIN_C10': {D: prod_COIN_C10_v1.day(D, 'engine')}, 'COIN_C1B': only once its tests passed}; an input not given is
computed by its producer when inputs is None (COIN_C1B never). A row is (coin, as_of_us, value or None, known_at_us, stale,
empty_reason, flags). stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>'. No clock, no randomness, no file
written: the same inputs give the same rows.
  python3 -c "import prod_TRUTH_COPIES_v1 as P; out, man = P.day('20260917', inputs=I); print(sum(len(v) for v in out.values()))" """
import csv, datetime, hashlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_reader_fire_list_v1 as RF
import prod_stamper_v2 as ST
import edition_loader_v1 as EL                                                           # edition 4: every producer through the loader
US = 1_000_000; MIN = 60 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_TRUTH_COPIES_V2.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
NAMES = [s['setting'] for s in SET]
CUSUM = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')                                             # M:r2_every_cusum_window
BY_MINUTE = ('COIN_C1', 'COIN_C1B', 'COIN_C2', 'COIN_C3')                                # M:r7_minute_end_producers
BY_FID = ('COIN_C10', 'COIN_C5')                                                        # M:r7_fire_producers_by_fid
FID_KEY = {'COIN_C10': '', 'COIN_C5': 'E:'}                                              # M:r7_C5_row_of_E_fid
NEVER = ('EF',)                                                                          # M:r10_EF_no_producer
MAX_STALE_S = 60                                                                         # M:stamp_max_staleness_60s
PRODUCER = [os.path.abspath(__file__), RF.THIS, SETTINGS]


def day_start_us(D):
    return int(datetime.datetime.strptime(D, '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def day_of(u):
    return datetime.datetime.fromtimestamp(u // US, datetime.timezone.utc).strftime('%Y%m%d')


def shift(D, k):
    return (datetime.datetime.strptime(D, '%Y%m%d') + datetime.timedelta(days=k)).strftime('%Y%m%d')


def fires(pk):
    """rules 1 and 2: [(t_us, file index, fid, coin, trigger_type, dir)] of the pack, by t then the fid (rule 5, OPEN-3 B)"""
    m = pk['meta']; out = []
    if not m.get('has'):
        return out
    for i in range(len(pk['t'])):
        if m['modes'][int(pk['mode'][i])] != 'EXHAUSTION':
            continue                                                                     # M:r2_exhaustion_only
        tt = m['trigger_types'][int(pk['trigger_type'][i])]
        if tt not in CUSUM:
            continue                                                                     # M:r2_cusum_types_only
        if pk['bad'][i] or pk['dup'][i]:
            continue                                                                     # M:r2_neither_bad_nor_repeated
        out.append((int(pk['t'][i]), i, str(pk['fid'][i]), m['coins'][int(pk['coin'][i])], tt, int(pk['dir'][i])))
    return sorted(out, key=lambda f: (f[0], f[2]))                                       # M:r5_smallest_t_then_fid_order


def first_fires(D, pk, roster, any_coin=False):
    """rules 3 to 5: {minute start M: fire} of D, the minute's first fire of a roster coin (any coin with any_coin)"""
    on = {c for c, sym in roster[2]} if roster else set()
    d0 = day_start_us(D); out = {}
    for f in fires(pk):
        if not any_coin and f[3] not in on:
            continue                                                                     # M:r5_roster_coin_only
        M = f[0] - (f[0] - d0) % MIN                                                     # M:r3_clock_minute_holding_t
        if M not in out:
            out[M] = f
    return out


def index(I, D):
    """rule 12: D's rows of each copied producer, {producer: {setting: {(coin, as_of) or fid: row}}}"""
    X = {}
    for p in BY_MINUTE + BY_FID:
        if I.get(p) and D in I[p]:
            rows = I[p][D][0]
            X[p] = {nm: ({r[0]: r for r in rs} if p in BY_FID else {(r[0], r[1]): r for r in rs}) for nm, rs in rows.items()}
    return X


def copy(f, s, X, d0):
    """rules 7 to 10: the row of setting s at the fire f"""
    t, i, fid, coin = f[:4]; src, sid = s['input'], s['input_setting']
    if src in NEVER or src not in X:
        return (coin, t, None, t, False, 'NO_INPUT', '')                                 # M:r10_no_input
    tab = X[src].get(sid, {})
    if src in BY_MINUTE:
        r = tab.get((coin, t - (t - d0) % MIN))                                          # M:r7_row_at_m_r_last_full_minute
    else:
        r = tab.get(FID_KEY[src] + fid)                                                  # M:r7_row_of_the_fid
    if r is None:
        return (coin, t, None, t, False, 'NO_ROW', '')                                   # M:r9_no_row
    return (coin, t, r[2], r[3], r[4], r[5], r[6])                                       # M:r8_copy_unchanged_known_at_copied


def gather(D, inputs, kw):
    """the inputs (rule 1, rule 13): given ones are used as they are; with inputs None every one is computed by its producer"""
    I = dict(inputs or {}); man = []
    if 'FIRES' not in I:
        rd = RF.FireListReader(for_root=kw['forensics'], packs=os.path.join(kw['packs'], 'fire_list_v1') if kw['packs'] else None,
                               expected=kw['expected'])
        I['FIRES'] = rd.pack('engine', D)                                                # M:r1_engine_list_by_the_reader
        man += ['%s@%s' % (os.path.basename(p), h) for p, h in rd.sources.items()]
    if 'ROSTER' not in I:
        C13 = EL.load('C13')
        I['ROSTER'] = C13.roster(D, kw['forensics'])                                     # M:r4_week_roster
    if inputs is None:
        C13, C1, C2, C3, C10 = EL.load('C13'), EL.load('COIN_C1'), EL.load('COIN_C2'), EL.load('COIN_C3'), EL.load('COIN_C10')
        C1B, C5 = EL.load('COIN_C1B'), EL.load('COIN_C5')
        pk = dict(store=kw['store'], packs=kw['packs'], forensics=kw['forensics'], workers=kw['workers'], expected=kw['expected'])
        c13 = {shift(D, -1): C13.day(shift(D, -1), **pk), D: C13.day(D, **pk)}
        I['COIN_C1'] = {D: C1.day(D, inputs={'C13': c13}, workers=kw['workers'])}
        I['COIN_C3'] = {D: C3.day(D, inputs={'C13': c13, 'COIN_C1': I['COIN_C1']}, workers=kw['workers'])}
        I['COIN_C10'] = {D: C10.day(D, 'engine', inputs={'COIN_C1': I['COIN_C1'], 'ROSTER': I['ROSTER']}, **pk)}
        I['COIN_C2'] = {D: C2.day(D, **pk)}
        I['COIN_C1B'] = {D: C1B.day(D, inputs={'COIN_C1': {D: I['COIN_C1'][D][0]}}, workers=kw['workers'])}   # M:r10_C1B_computed_when_inputs_none
        I['COIN_C5'] = {D: C5.day(D, **pk)}                                               # M:r10_C5_computed_when_inputs_none
    ro = I['ROSTER']
    man += (['%s@%s' % (os.path.basename(ro[0]), ro[1])] if ro else []) + ['LIST %s' % I.get('LIST', 'ENGINE')]
    for p in BY_MINUTE + BY_FID:
        if I.get(p) and D in I[p]:
            man += [x for x in (I[p][D][1] or '').splitlines() if x]
    return I, ''.join(x + '\n' for x in sorted(set(man)))


def _kw(store, packs, forensics, workers, expected):
    return dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)


def day(D, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """one row per minute of D holding a roster fire (rules 5, 6), every setting and V-ANY beside: ({name: [row]}, manifest)"""
    I, man = gather(D, inputs, _kw(store, packs, forensics, workers, expected)); X = index(I, D); d0 = day_start_us(D)
    out = {n + t: [] for n in NAMES for t in ('', '.any_coin_off')}
    F = first_fires(D, I['FIRES'], I['ROSTER']); FA = first_fires(D, I['FIRES'], I['ROSTER'], any_coin=True)
    on = {c for c, sym in I['ROSTER'][2]} if I['ROSTER'] else set()
    for M in sorted(F):
        for s in SET:
            out[s['setting']].append(copy(F[M], s, X, d0))                              # M:r6_one_row_per_fire_minute
    for M in sorted(FA):
        f = FA[M]
        for s in SET:
            out[s['setting'] + '.any_coin_off'].append(copy(f, s, X, d0) if f[3] in on else (f[3], f[0], None, f[0], False, 'OFF_ROSTER', ''))   # M:r5_any_coin_beside
    return out, man


def at(e_us, coin=None, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the copy at the first roster fire of the minute holding e, at or before e (rule 6): ({name: row}, manifest)"""
    D = day_of(e_us); I, man = gather(D, inputs, _kw(store, packs, forensics, workers, expected)); d0 = day_start_us(D)
    names = [n + t for n in NAMES for t in ('', '.any_coin_off')]
    if not I['FIRES']['meta'].get('has'):
        return {n: ('MINUTE', e_us, None, e_us, False, 'NO_FILE', '') for n in names}, man   # M:r11_no_fire_file
    X = index(I, D); Me = e_us - (e_us - d0) % MIN; on = {c for c, sym in I['ROSTER'][2]} if I['ROSTER'] else set(); out = {}
    for tag, any_coin in (('', False), ('.any_coin_off', True)):
        f = first_fires(D, I['FIRES'], I['ROSTER'], any_coin=any_coin).get(Me)
        for s in SET:
            if f is None or f[0] > e_us:
                out[s['setting'] + tag] = ('MINUTE', e_us, None, e_us, False, 'NO_FIRE', '')   # M:r6_no_fire_at_or_before_e
            elif f[3] not in on:
                out[s['setting'] + tag] = (f[3], f[0], None, f[0], False, 'OFF_ROSTER', '')
            else:
                out[s['setting'] + tag] = copy(f, s, X, d0)
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_TRUTH_COPIES_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, MAX_STALE_S, st, rs, [x for x in (fl or '').split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
