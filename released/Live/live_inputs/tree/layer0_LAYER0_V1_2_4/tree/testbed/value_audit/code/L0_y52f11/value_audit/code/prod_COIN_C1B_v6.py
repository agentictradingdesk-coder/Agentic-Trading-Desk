#!/usr/bin/env python3
# prod_COIN_C1B_v6.py EDITION 6 (E1R for the JUDGE, 7 Oct 2026, PAPER F258; FOR E1R 14:05:59Z (1): COIN_C1 v5 installed, row 145, its parts refused
# by edition 5's list): = prod_COIN_C1B_v5.py 2666441c6c483e68 with ONE change, rule 15a's editions (EDS): the ones named and every edition of
# that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions, CLK's text in prod_COIN_C3_v5.py 82285b19dda34151 lines 33
# to 49: an installed edition passed its T5, its parts are the same rows); nothing else.
# prod_COIN_C1B_v5.py EDITION 5 (E1R for the JUDGE, 7 Oct 2026, PAPER F258; board spR, SPEED): = prod_COIN_C1B_v3.py dfb8b9d9514749c3 (its every
# line below, from its second line on) with ONLY: (rule 19, A6's) in coin_job, after each day dd of a coin's chain, its readers' cached packs of
# the days before dd are dropped (dd reads dd-1 and dd only); and, appended, prod_COIN_C1B_v4.py 8abba6c5c6b2de0c's rule 15 (the parts of E2,
# COIN_C1 and A6; its text unchanged but for its imports of edition 3, its REFUSED (edition 3's plus PartError) and A6's editions: the
# loader's A6 (prod_A6_v3.py since row 96) and prod_A6_v1.py, whose rows are the same rows, T5 job 9005). run_day(D, part_C1, part_A6,
# packs, workers, e2_0 .. e2_14). Edition 3's and 4's texts follow.
# prod_COIN_C1B_v3.py EDITION 3 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition =
# prod_COIN_C1B_v1.py 401928b97b5b5688 with exactly these changes: A6 and COIN_C1 are loaded through code/edition_loader_v1.py (each producer's newest row) instead of import prod_A6_v1 and prod_COIN_C1_v1. Every rule line, value and stamp unchanged (proof: the fast path, day() byte-equal to
# the edition in force on 20 and 21 Jul plus T5).
"""prod_COIN_C1B_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C1B m1_dial, the ladder in dial
units, written from its card registers/CARD_COIN_C1B_V1.md (14 rules) and its settings registers/SETTINGS_COIN_C1B_V1.tsv (16 settings),
nothing else: per roster coin, A6's ladder (the open interest placed at the liquidation level of four leverage bands) read in windows of
the coin's own dial: the units of the LONG bins within x dials below the minute's price and of the SHORT bins within x dials above it,
x = 0.5, 1, 2, 3, one dial being COIN_C1's S01 (c1_dial_2h, percent), in dollars (units x p) and as a share of the open interest.
BUILT ON A6 AND COIN_C1. A6's rows hold window sums, not bins, so A6's chain is stepped here through A6's own functions, imported
unchanged (prod_A6_v1: trade_minutes, print_minutes, Side, step_read, coin_value; its readers), from 00:00 of D - 14, on E2's S02 rows;
A6's rows of D, when passed, must equal the chain's A6 coin settings at every minute end (rule 11, else REFUSED). The dial is COIN_C1's
S01 rows of D, passed as arguments or computed. No clock, no randomness, no file written: the same inputs give the same rows.
  day(D, inputs=None, ...)      every setting at each of the 1,440 minute ends of D, per roster coin (S01 to S16); inputs = {'E2': {day:
                                {'S02': rows}} for D - 14 to D, 'COIN_C1': {D: {'S01': rows, ...}}, 'A6': {D: {name: rows}} (optional)};
                                what inputs lacks is computed (E2.day(), COIN_C1.day()); coins= a list limits the coins (a test)
  at(e_us, coin, inputs=None)   every setting at the last full minute end at or before e (rule 10), the same function
Both return ({name: [row]} or {name: row}, the source manifest text); a row is (coin, as_of_us, value or None, known_at_us, stale,
empty_reason, flags); dollars int, shares Decimal (4 decimals). Every rule is one line marked '# M:r<n>_<name>'. A changed file stops
the run (the readers raise; REFUSED); a difference from A6's rows raises GateError (REFUSED)."""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL                                                              # E1R edition 3: every other producer through the one loader
A6 = EL.load('A6')                                                                           # E1R edition 3: was import prod_A6_v1 as A6
C1 = EL.load('COIN_C1')                                                                      # E1R edition 3: was import prod_COIN_C1_v1 as C1
import prod_stamper_v2 as ST
US, MIN = A6.US, A6.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_COIN_C1B_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
XS = tuple(dict.fromkeys(s['dial_x'] for s in SET))                                      # M:r4_windows_0.5_1_2_3_dials
STALE_S = A6.STALE_S                                                                     # M:stamp_max_staleness_E2_61s
PRODUCER = list(dict.fromkeys([os.path.abspath(__file__), SETTINGS] + list(A6.PRODUCER) + list(C1.PRODUCER)))


class GateError(Exception):
    """rule 11: the chain stepped here is not the one whose rows were passed as A6's"""


REFUSED = tuple(dict.fromkeys(tuple(A6.CHECKSUM) + tuple(C1.C13.REFUSED) + (GateError,)))   # M:r12_changed_file_refused M:r11_gate_refused


def dial_windows(S, p, d):
    """rules 4 and 5: {(side, x): units} of the ladder S at the price p for the dial d (Decimal, percent)"""
    bp = A6.bin_of(p); w = {}
    for x in XS:
        q = float(Decimal(x) * d / 100)                                                  # M:r4_q_exact_then_one_double
        lo = float('-inf') if 1 - q <= 0 else A6.bin_of(p * (1 - q))                     # M:r5_cap_every_long_bin_below
        w[('long', x)] = S['L'].window(lo, bp - 1)                                        # M:r4_long_edge_bin_in_own_bin_out
        w[('short', x)] = S['S'].window(bp + 1, A6.bin_of(p * (1 + q)))                   # M:r4_short_own_bin_out_edge_bin_in
    return w


def coin_job(job):
    """rule 1: one coin's chain, A6's coin_job step for step (A6's functions), from 00:00 of the first day to upto; at each minute end of
    D the dial windows are read after A6's step (rules 2 to 5): {P: minute dict (A6's keys and 'wd')}"""
    coin, sym, D, days, s02, store, packs, expected, upto, dial = job
    pk = lambda sub: os.path.join(packs, sub) if packs else None
    TR = A6.RT.TradesReader(coin, store=store or A6.RT.STORE, symbol=sym, packs=pk('trades_v1'), expected=expected)
    LQ = A6.RL.LiqReader(coin, store=store or A6.RL.STORE, symbol=sym, packs=pk('reader_v7'), expected=expected)
    S = None; out = {}
    for dd in days:
        d0 = A6.d0_us(dd); tm = A6.trade_minutes(TR, dd); pm = A6.print_minutes(LQ, dd)
        for k in range(1440):
            P = d0 + k * MIN
            if P > upto:
                break
            row = s02.get(P); r = dict(reason=None, stale=False, dup=False, ka=P)
            g, bad, pdup, pka = pm.get(k, ([], False, False, -1))
            if row is None or row[2] is None:
                rs = row[5] if row is not None else 'NO_ROSTER'
                r.update(reason=rs, stale=(row is not None and bool(row[4])))             # M:r7a_oi_empty_no_step
            else:
                if tm['n'][k]:
                    p, lo, hi, tka = float(tm['p'][k]), float(tm['lo'][k]), float(tm['hi'][k]), int(tm['ka'][k])
                elif tm['ca'][k] >= 0:
                    p = lo = hi = float(tm['cp'][k]); tka = int(tm['ca'][k])
                else:
                    p = None
                if p is None:
                    r['reason'] = 'NO_PRICE'                                              # M:r7a_no_price
                else:
                    oi = float(row[2])
                    if S is None:
                        S = {'L': A6.Side(oi, -1), 'S': A6.Side(oi, 1)}                   # M:r1_cold_start_A6
                    r.update(A6.step_read(S, oi, p, lo, hi, g)); r.update(p=p, oi=oi, dup=bool(row[6]) or pdup,
                                                                          ka=max(x for x in (row[3], tka, pka) if x is not None and x >= 0))   # M:r1_A6_step M:r2_p_oi_bins
                    if dd == D and dial.get(P) is not None and dial[P][0] is not None:
                        r['wd'] = dial_windows(S, p, dial[P][0])                           # M:r3_dial_of_the_minute_end
                    if bad:
                        r['reason'] = 'BAD_INPUT'                                         # M:r7a_bad_print
            if dd == D:
                out[P] = r
        for rd in (TR, LQ):                                                               # M:r19_passed_days_leave_the_caches (edition 5)
            for k in [k for k in rd._pk if k < dd]:
                del rd._pk[k]
    return coin, out, dict(list(TR.sources.items()) + list(LQ.sources.items()))


def dial_table(rows):
    """COIN_C1's S01 rows -> {coin: {P: (value Decimal or None, known_at, stale, reason, flags)}}"""
    T = {}
    for c, P, v, ka, st, rs, fl in rows:
        T.setdefault(c, {})[P] = (None if v is None else Decimal(v), ka, bool(st), rs, [x for x in (fl or '').split(',') if x])
    return T


def _run(D, upto, store, hl_store, packs, forensics, workers, expected, inputs, warmup, coins):
    inputs = dict(inputs or {}); days = [A6.shift(D, -k) for k in range(warmup, -1, -1)]  # M:r1_chain_from_D_less_14
    E2rows = dict(inputs.get('E2') or {}); files = {}
    for dd in days:
        if dd not in E2rows:
            out, man = A6.E2P.day(dd, store=store, hl_store=hl_store, packs=packs, forensics=forensics, workers=workers, expected=expected)
            E2rows[dd] = {'S02': out.get('S02', [])}; files.update({l.split('@')[0]: l.split('@')[1] for l in man.splitlines() if '@' in l})
    if (inputs.get('COIN_C1') or {}).get(D) is None:
        c1o, c1m = C1.day(D, store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)   # M:r3_COIN_C1_called_without_inputs
        inputs['COIN_C1'] = {D: c1o}; files.update({l.split('@')[0]: l.split('@')[1] for l in c1m.splitlines() if '@' in l})
    dial = dial_table(inputs['COIN_C1'][D].get('S01', []))
    ro = A6.E2P.roster(D, forensics)                                                      # M:r13_roster
    s02 = {}
    for dd in days:
        for row in E2rows[dd]['S02']:
            s02.setdefault(row[0], {})[row[1]] = row
    sel = [(c, s) for c, s in (ro[2] if ro else []) if coins is None or c in coins]       # M:r14_coins_named_for_a_test
    jobs = [(c, s, D, days, s02.get(c, {}), store, packs, expected, upto, dial.get(c, {})) for c, s in sel]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    for c, o, f in got:
        files.update({os.path.basename(k): v for k, v in f.items()})
    if ro:
        files[os.path.basename(ro[0])] = ro[1]
    return ro, got, files, dial


def value_row(s, c, P, r, d):
    """rules 6 to 9: the row of setting s for coin c at P from A6's minute dict r and the dial row d"""
    if r['reason']:
        return (c, P, None, P, bool(r['stale']), r['reason'], '')                         # M:r7a_ladder_reason_first
    if d is None or d[0] is None:
        return (c, P, None, P, bool(d[2]) if d is not None else False, 'NO_DIAL', '')     # M:r7b_no_dial_stale_from_the_dial
    u = r['wd'][(s['side'], s['dial_x'])]
    if s['unit'] == 'usd':
        v = A6.usd(u * r['p'])                                                            # M:r6_dollars_whole_half_up
    elif r['oi'] == 0:
        return (c, P, None, P, False, 'ZERO_BASE', '')                                    # M:r7c_share_zero_base
    else:
        v = A6.dq(u / r['oi'], 4)                                                         # M:r6_share_4_decimals_half_up
    fl = sorted(set((['DUPLICATE_ROW:%s' % c] if r['dup'] else []) + list(d[4])))          # M:r9_flags_union
    return (c, P, v, max(r['ka'], d[1]), False, None, ','.join(fl))                       # M:r8_known_at_the_later


def gate(got, P, a6rows):
    """rule 11: the chain's A6 coin settings (S01 to S24) at P equal A6's rows passed (value, known_at, stale, reason, flags)"""
    for s in A6.COIN_SET:
        mine = {}
        for c, o, f in got:
            r = o[P]; v, rs, fl = A6.coin_value(s, r)
            mine[c] = (c, P, v, P if v is None else r['ka'], bool(r['stale']) if v is None and rs == r['reason'] else False, rs,
                       (fl % c) if (fl and v is not None) else '')                        # A6's rows_at, its coin part
        for c, row in mine.items():
            theirs = a6rows.get((s['setting'], c, P))
            if theirs is None or tuple(theirs) != row:
                raise GateError('A6 %s %s %d: passed %r, the chain gives %r' % (s['setting'], c, P, theirs, row))   # M:r11_gate_equal_or_refused


def a6_index(a6out):
    return {(name, r[0], r[1]): r for name, rows in (a6out or {}).items() for r in rows}


def manifest(files):
    return ''.join('%s@%s\n' % (k, v) for k, v in sorted(files.items()))


def day(D, inputs=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, warmup=A6.WARMUP, coins=None):
    """every setting at the 1,440 minute ends of D (rule 14): ({name: [row]}, manifest text)"""
    d0 = A6.d0_us(D); ro, got, files, dial = _run(D, d0 + 1439 * MIN, store, hl_store, packs, forensics, workers, expected, inputs, warmup, coins)
    a6 = a6_index(((inputs or {}).get('A6') or {}).get(D)); out = {s['setting']: [] for s in SET}
    for k in range(1440):
        P = d0 + k * MIN
        if ro is None:
            for s in SET:
                out[s['setting']].append(('MARKET', P, None, P, False, 'NO_ROSTER', ''))  # M:r13_no_roster
            continue
        if a6:
            gate(got, P, a6)
        for s in SET:
            for c, o, f in got:
                out[s['setting']].append(value_row(s, c, P, o[P], dial.get(c, {}).get(P)))
    return out, manifest(files)


def at(e_us, coin, inputs=None, store=None, hl_store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, warmup=A6.WARMUP):
    """every setting at the last full minute end at or before e (rule 10): ({name: row}, manifest text)"""
    D = A6.day_of_us(e_us); d0 = A6.d0_us(D); m_r = e_us - (e_us - d0) % MIN             # M:r10_last_full_minute
    ro, got, files, dial = _run(D, m_r, store, hl_store, packs, forensics, workers, expected, inputs, warmup, [coin])
    if ro is None:
        return {s['setting']: (coin, m_r, None, m_r, False, 'NO_ROSTER', '') for s in SET}, manifest(files)
    a6 = a6_index(((inputs or {}).get('A6') or {}).get(D))
    if a6:
        gate(got, m_r, a6)
    out = {}
    for c, o, f in got:
        for s in SET:
            out[s['setting']] = value_row(s, c, m_r, o[m_r], dial.get(c, {}).get(m_r))
    return out, manifest(files)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row through the stamper; source = the day's manifest, by name and sha16; max_staleness E2's 61.0 s"""
    src = [('SOURCE_COIN_C1B_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]


# ---- rule 15 (prod_COIN_C1B_v4.py, its text unchanged but for the lines marked edition 5) ----
# """prod_COIN_C1B_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C1B m1_dial, EDITION 2: edition 1
# (prod_COIN_C1B_v1.py 401928b97b5b5688: its day(), at(), stamp_rows() and every rule line, IMPORTED UNCHANGED) with ONE change, where its
# inputs come from (card registers/CARD_COIN_C1B_V3.md, rule 15). Edition 1's driver (work_B20/drive_l0b_COIN_C1B_day.py) computed inside
# the job E2 of D-14 to D (15 days), C13 of D-1 and D, COIN_C1 of D on them and A6 of D (22 to 31 GB, about 261 s, for 40 to 52 s of
# COIN_C1B's own chain). Edition 2 reads their BUILT PARTS; A6's chain from D-14 is still stepped here (rule 1: A6's rows hold sums, not
# its bins), on the trades of the packs, as edition 1 does:
#   r15a a part is used only when its banner names its producer (E2, COIN_C1, A6) and an edition named here, and the sha256 of its whole
#        text equals the text_sha16 of the manifest part beside it; else PartError (REFUSED).
#   r15b the rows restored exactly: E2's S02 (value Decimal), COIN_C1's S01 (value Decimal), A6's S01 to S24 (value an int when written
#        as a whole number, else Decimal: A6 gives whole dollars as int and shares as Decimal); as_of and known_at int, stale True for '1',
#        the empty reason or None, the flags string.
#   r15c E2: each day of D-14 to D from that day's part; a day without one computed as edition 1's driver did (E2P.day(day, packs)).
#   r15d COIN_C1 of D from its part; without one computed as edition 1's driver did (C13 of D-1 and D, then COIN_C1). A6 of D (rule 11's
#        gate) from its part; without one A6.day(D, packs, e2) as edition 1's driver did.
#   r15e the inputs passed as edition 1's driver passed them (inputs = {'E2': ..., 'COIN_C1': {D: rows}, 'A6': {D: rows}}), so day() adds
#        no file of theirs to its manifest: the manifest is edition 1's (the chain's trades files and the roster).
#   run_day(D, part_C1=None, part_A6=None, packs=None, workers=8, e2_0=None, ..., e2_14=None) -> (out, man, facts).
# The same inputs give the same rows: no clock, no randomness, no file written."""
import gzip, re, time                                                               # edition 5: edition 3 is this file
P = 'COIN_C1B'
class _Editions:
    """edition 5 (CLK, 7 Oct 2026): the editions of a producer whose parts are read: the ones named, and every edition of that producer
    with a row in registers/PRODUCER_EDITIONS.tsv (an edition installed passed its T5: its parts are the same rows), so a speed edition of
    the producer read (prod_C13_v3, row 94) is not refused"""

    def __init__(self, P, named):
        self.P, self.named = P, tuple(named)

    def __contains__(self, e):
        if e in self.named:
            return True
        import edition_loader_v1 as EL
        return any(r.get('producer') == self.P and r.get('edition') == e for r in EL.rows())

    def __iter__(self):
        return iter(self.named)



EDS = {'E2': _Editions('E2', ('prod_E2_v1.py',)), 'COIN_C1': _Editions('COIN_C1', ('prod_COIN_C1_v1.py', 'prod_COIN_C1_v2.py', 'prod_COIN_C1_v4.py')),
       'A6': _Editions('A6', tuple(dict.fromkeys((os.path.basename(A6.__file__), 'prod_A6_v1.py'))))}   # M:r15a_editions (edition 6: named, or with a register row)
A6_NAMES = tuple('S%02d' % k for k in range(1, 25))                                   # M:r15b_rule_11_reads_S01_to_S24
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']
WHOLE = re.compile(r'^-?[0-9]+$')


class PartError(Exception):
    """rule 15a: a part that is not the named producer's, or whose text is not the one its manifest part names"""


REFUSED = REFUSED + (PartError,)                                                   # edition 5: edition 3's REFUSED is above


def val(v, Q):
    if v == '':
        return None
    return int(v) if (Q == 'A6' and WHOLE.match(v)) else Decimal(v)                    # M:r15b_exact_types


def read_part(path, D, Q, names):
    """({name: [row]} of names in the file's order, the manifest line) of Q's built part of the day D (rules 15a, 15b)"""
    data = open(path, 'rb').read(); fsha = hashlib.sha256(data).hexdigest()[:16]
    text = gzip.decompress(data); del data; tsha = hashlib.sha256(text).hexdigest()[:16]
    mp = os.path.join(os.path.dirname(path), 'parts', Q + '.manifest.tsv')
    if not os.path.exists(mp):
        raise PartError('no manifest part beside %s' % path)
    h, v = [l.rstrip('\n').split('\t') for l in open(mp)][:2]; m = dict(zip(h, v))
    lines = text.decode('utf-8').split('\n'); del text
    ban = lines[0].split('; '); ed = ban[2].split(' ') if len(ban) > 2 else []
    if len(ed) != 4 or ed[0] != 'producer' or ed[1] != Q or ed[2] not in EDS[Q] or ban[3] != 'day %s' % D:
        raise PartError('%s is not a %s part of %s: %s' % (path, Q, D, lines[0]))      # M:r15a_banner
    if tsha != m.get('text_sha16') or lines[1].split('\t') != HEADER:
        raise PartError('%s text %s, its manifest part %s' % (path, tsha, m.get('text_sha16')))   # M:r15a_text_hash
    out = {n: [] for n in names}
    for l in lines[2:]:
        if not l:
            continue
        n = l[:l.index('\t')]
        if n not in out:
            continue
        name, coin, a, v, k, s, e, fl = l.split('\t')
        out[name].append((coin, int(a), val(v, Q), int(k) if k != '' else None, s == '1', e if e != '' else None, fl))
    return out, '%s.tsv.gz %s file %s text %s edition %s@%s' % (Q, D, fsha, tsha, ed[2], ed[3])


def run_day(D, part_C1=None, part_A6=None, packs=None, workers=8, **e2parts):
    """rules 15a to 15e: (out, man, facts): edition 1's day(D, inputs=..., packs, workers) on the parts of E2, COIN_C1 and A6"""
    t0 = time.time(); days = [A6.shift(D, -k) for k in range(A6.WARMUP, -1, -1)]; e2 = {}; read = []; made = []
    for k in range(A6.WARMUP, -1, -1):
        dd = A6.shift(D, -k); p = e2parts.get('e2_%d' % k)
        if p and os.path.exists(p):
            r, l = read_part(p, dd, 'E2', ('S02',)); e2[dd] = {'S02': r['S02']}; read.append(l)   # M:r15c_e2_from_its_part
        else:
            o, m = A6.E2P.day(dd, packs=packs, workers=workers); e2[dd] = {'S02': o.get('S02', [])}; made.append('E2 ' + dd); del o   # M:r15c_e2_computed
    if part_C1 and os.path.exists(part_C1):
        c1o, l = read_part(part_C1, D, 'COIN_C1', ('S01',)); read.append(l)
    else:
        Dp = A6.shift(D, -1); C13 = C1.C13                                             # M:r15d_coin_c1_computed
        c13 = {Dp: C13.day(Dp, workers=workers), D: C13.day(D, workers=workers)}
        c1o, c1m = C1.day(D, inputs={'C13': c13}, workers=workers); del c13; made.append('COIN_C1 ' + D)
    if part_A6 and os.path.exists(part_A6):
        a6o, l = read_part(part_A6, D, 'A6', A6_NAMES); read.append(l)
    else:
        a6o, a6m = A6.day(D, packs=packs, workers=workers, e2=e2); made.append('A6 ' + D)   # M:r15d_a6_computed
    t1 = time.time()
    out, man = day(D, inputs={'E2': e2, 'COIN_C1': {D: c1o}, 'A6': {D: a6o}}, packs=packs, workers=workers)   # M:r15e_as_edition_1_driver
    t2 = time.time()
    return out, man, dict(read_s=round(t1 - t0, 1), day_s=round(t2 - t1, 1), parts_read=len(read), computed=made,
                          parts=[x.split(' file ')[0] for x in read])
