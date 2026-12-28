#!/usr/bin/env python3
"""prod_D5_v6.py EDITION 6 (ARC for the JUDGE, 7 Oct 2026, PAPER F258; FOR ARC 14:00:37Z, the BANNER SCAN: D2 v2 installed, row 147,
while D-1's D2 part of 19 Jul r6 names prod_D2_v1.py, which edition 5 refused: its list named the loader's edition only) = prod_D5_v5.py
05d4c0c8ed014b3d with ONE change: rule 14a's editions of D2 and D3 are the loader's and every edition of that producer with a row in
registers/PRODUCER_EDITIONS.tsv (class _Editions, CLK's, prod_COIN_C1_v5.py 4d5813bbdd5a735e, copied); every other line unchanged. Edition 5:
prod_D5_v5.py (E1R for the JUDGE, 7 Oct 2026, board spR; FOR E1R 12:31:06Z (2), SPEED). PAPER F258. EDITION 5 = prod_D5_v4.py
29fe9ba33e368cc8 (every rule; D2 and D3 through the loader) with ONLY rule 14 of prod_D5_v3.py (DB2, 6 Oct 2026, its text below unchanged
but for its imports): D2's and D3's rows of D-1 and D come from their built parts (14a banner and text sha16, 14b exact types, 14c order,
14d a missing part computed as edition 1 did, 14e the manifest names the parts, 14f a part used only when built on the roster read now),
the parts' editions those the loader names now (EDITIONS below); run_day(D, part_D2_0, part_D2_1, part_D3_0, part_D3_1, packs, workers).
Edition 4 computed D2 and D3 of D-1 and D inside the member (21 Jul r7: 119.7 s, cpu 222 s, peak 17,985 MB). EDITION 4'S TEXT FOLLOWS.
prod_D5_v4.py (ARC for the JUDGE, 6 Oct 2026). PAPER F258. EDITION 4 = edition 1 (prod_D5_v1.py 6c761f169848bf00, the edition
registers/L0B_EDITIONS_E1_DRAFT_V6.tsv 8f267774acb30256 names; editions 2 and 3 are DB2's OPT editions with no INSTALL PASS line, DB2
21:08:57Z) with ONLY its producer imports through the one loader (code/edition_loader_v1.py: the newest row of
registers/PRODUCER_EDITIONS.tsv, sha16 checked; FOR ARC 20:08:44Z (2) and (3), FOR ARC 21:01:05Z; registers/EDITION_IMPORTS_AUDIT_V1.tsv
7e465c01420c04a8, D5 rows): D2 and D3 are the editions in force, never prod_D2_v1 or prod_D3_v2 by name. Every rule, value, setting and
name unchanged. EDITION 1 FOLLOWS.
prod_D5_v1.py (the JUDGE lane, Q4 agent, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF D5 liquidity_latch, written from its
card registers/CARD_D5_V1.md (13 rules) and its settings registers/SETTINGS_D5_V1.tsv (1 setting), nothing else: the market's liquidity
latch, set when D2's spread_z (S05) or D3's depth_thin_z (S17) is 3 or more, released when both have stayed under 1 for 30 min, stepped
through the minute ends from 00:00 of D-1 to e; beside, switched off, the same latch on their quotes-beside rows ('S01.quotes_off'). It
reads no stream: it takes D2's and D3's rows as arguments (the JUDGE's ruling), or calls prod_D2_v1 and prod_D3_v2 for them, and stamps
through prod_stamper_v2.py. No clock, no randomness, no file written: the same inputs give the same rows.
  day(D, inputs=None)      S01 and S01.quotes_off at the 1,440 minute ends of D; inputs = {'S05': rows, 'S17': rows, 'S05.quotes_off':
                           rows, 'S17.quotes_off': rows[, 'manifest': text]}: the rows of every minute end of D-1 and D
  at(e_us, inputs=None)    the read at e: those rows up to e, and the rows at e when e is not a minute end
Both return ({name: [row]} or {name: row}, the source manifest); a row is ('MARKET', as_of_us, 1, 0 or None, known_at_us, stale,
empty_reason, ''), an input row the same with its value as text. stamp_rows() gives the 8 stamps. Every rule is one line marked
'# M:r<n>_<name>'."""
import csv, datetime, hashlib, os, sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import prod_stamper_v2 as ST
import edition_loader_v1 as EL
A2 = EL.load('D2')                                                                         # edition 4: D2 through the loader
A3 = EL.load('D3')                                                                         # edition 4: D3 through the loader
US = 1_000_000; MIN = 60 * US; DAY = 86_400 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_D5_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
SET_AT = Fraction(3)                                                                       # M:r3_set_at_3_or_more
CALM_UNDER = Fraction(1)                                                                   # M:r4_calm_under_1
HOLD = 30 * MIN                                                                            # M:r5_calm_for_30_min
STALE_S = 30                                                                               # M:r10_max_staleness_30s
NAMES = {'': ('S05', 'S17'), '.quotes_off': ('S05.quotes_off', 'S17.quotes_off')}          # M:r11_quotes_beside
PRODUCER = list(dict.fromkeys([os.path.abspath(__file__)] + A2.PRODUCER + A3.PRODUCER + [SETTINGS]))       # D5, D2, D3, their readers and stamper


def d0_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def prev(D):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) - datetime.timedelta(days=1)).strftime('%Y%m%d')


def step(state, u, a, b):
    """one step of the latch at u (rules 3 to 9): state = [set, start of the calm run or None, latest known_at]; a, b the rows of S05 and
    S17 at u -> (value, known_at, stale, empty_reason)"""
    x = None if a[2] is None else Fraction(a[2]); y = None if b[2] is None else Fraction(b[2])
    for r, v in ((a, x), (b, y)):
        if v is not None and (state[2] is None or r[3] > state[2]):
            state[2] = r[3]                                                                # M:r8_known_at_latest_value_read
    calm = x is not None and y is not None and x < CALM_UNDER and y < CALM_UNDER          # M:r4_calm_both_values_under_1
    state[1] = (u if state[1] is None else state[1]) if calm else None                    # M:r6_a_mid_value_or_empty_breaks_the_calm
    if state[0] and calm and u - state[1] >= HOLD:
        state[0] = False                                                                   # M:r5_release_after_30_min_calm
    if not state[0] and ((x is not None and x >= SET_AT) or (y is not None and y >= SET_AT)):
        state[0] = True                                                                    # M:r3_set_by_either_input
    if state[0]:
        return 1, state[2], False, None                                                    # M:r7_one_when_set
    if x is not None and y is not None:
        return 0, state[2], False, None                                                    # M:r7_zero_when_released_and_both_read
    r = a if x is None else b                                                              # M:r7_reason_of_s05_first
    return None, u, r[4], r[5]                                                             # M:r9_stale_of_the_reason_row M:r8_known_at_e_when_empty


def run(rows, steps):
    """rules 2 to 11 over the steps in time order: {suffix: {u: (value, known_at, stale, empty_reason)}}"""
    out = {}
    for suf, (n5, n17) in NAMES.items():
        a = {r[1]: r for r in rows[n5]}; b = {r[1]: r for r in rows[n17]}
        st = [False, None, None]                                                           # M:r2_released_before_the_first_step
        out[suf] = {u: step(st, u, a[u], b[u]) for u in steps}
    return out


def fetch(D, e_us, store, packs, forensics, workers, expected):
    """rule 1: the rows of S05 and S17 and their quotes beside at the minute ends of D-1 and D from D2 and D3, and at e for a fire"""
    kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
    rows = {n: [] for ns in NAMES.values() for n in ns}; man = []
    for A, ns in ((A2, ('S05', 'S05.quotes_off')), (A3, ('S17', 'S17.quotes_off'))):
        for d in (prev(D), D):
            out, m = A.day(d, **kw); man.append(m)                                         # M:r1_inputs_from_d2_and_d3_days
            for n in ns:
                rows[n] += out[n]
        if e_us is not None and e_us % MIN:
            out, m = A.at(e_us, **kw); man.append(m)                                       # M:r1_inputs_at_a_fire
            for n in ns:
                rows[n].append(out[n])
    return rows, ''.join(sorted(set(l for m in man for l in m.splitlines(True))))


def day(D, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """S01 and S01.quotes_off at the 1,440 minute ends of D (rule 12): ({name: [row]}, manifest text)"""
    rows, man = fetch(D, None, store, packs, forensics, workers, expected) if inputs is None else (inputs, inputs.get('manifest', ''))
    d0 = d0_us(D); res = run(rows, [d0 - DAY + k * MIN for k in range(2880)])            # M:r2_steps_from_00_00_of_d_minus_1
    return {'S01' + suf: [('MARKET', u) + res[suf][u] + ('',) for u in range(d0, d0 + DAY, MIN)] for suf in NAMES}, man


def at(e_us, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at e (rule 12: every setting reads at e): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d'); d0 = d0_us(D)
    rows, man = fetch(D, e_us, store, packs, forensics, workers, expected) if inputs is None else (inputs, inputs.get('manifest', ''))
    steps = [u for u in range(d0 - DAY, d0 + DAY, MIN) if u <= e_us] + ([e_us] if e_us % MIN else [])   # M:r2_steps_to_e_then_e
    res = run(rows, steps)
    return {'S01' + suf: ('MARKET', e_us) + res[suf][e_us] + ('',) for suf in NAMES}, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_D5_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]


# ---- rule 14 (prod_D5_v3.py of DB2, 6 Oct 2026, its text unchanged but for its imports of edition 1, EDITIONS and its NAMES named NAMES14:
# ---- edition 1's NAMES (the suffixes '' and '.quotes_off') stays day()'s) ----
import gzip, time
P = 'D5'
NAMES14 = {'D2': ('S05', 'S05.quotes_off'), 'D3': ('S17', 'S17.quotes_off')}                     # M:r14b_the_names_d5_reads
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


EDITIONS = {'D2': _Editions('D2', (os.path.basename(A2.__file__),)), 'D3': _Editions('D3', (os.path.basename(A3.__file__),))}   # M:r14a_editions_of_d2_and_d3 (edition 6: and every edition with a register row)
MODULE = {'D2': A2, 'D3': A3}
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']


class PartError(Exception):
    """rule 14a: a part that is not the producer's of the day, or whose text is not the one its manifest part names"""


REFUSED = (PartError,)


def restore(f):
    """one line's 8 fields -> (name, row), every field as D2 or D3 gave it (rule 14b)"""
    name, coin, a, v, k, s, e, fl = f
    return name, (coin, int(a), None if v == '' else v, int(k) if k != '' else None, s == '1', e if e != '' else None, fl)   # M:r14b_exact_types


def read_part(path, Q, D):
    """({name: [row]} of NAMES14[Q] in the file's order, the manifest line) of Q's part of the day D (rules 14a to 14c), read as a stream"""
    import io
    mp = os.path.join(os.path.dirname(path), 'parts', Q + '.manifest.tsv')
    if not os.path.exists(mp):
        raise PartError('no manifest part beside %s' % path)
    h, v = [l.rstrip('\n').split('\t') for l in open(mp)][:2]; m = dict(zip(h, v))
    data = open(path, 'rb').read(); fsha = hashlib.sha256(data).hexdigest()[:16]
    want = tuple((n + '\t').encode() for n in NAMES14[Q]); out = {n: [] for n in NAMES14[Q]}
    th = hashlib.sha256(); first = []; buf = b''; coins = set()
    with gzip.GzipFile(fileobj=io.BytesIO(data)) as g:
        while True:
            c = g.read(1 << 22)
            if not c:
                break
            th.update(c); ls = (buf + c).split(b'\n'); buf = ls.pop()
            if len(first) < 2:
                first += ls[:2 - len(first)]
            for l in ls:
                if l.startswith(want):
                    name, r = restore(l.decode('utf-8').split('\t'))
                    out[name].append(r)                                                    # M:r14c_every_row_in_order
                elif l.startswith(b'S01\t'):
                    coins.add(l.split(b'\t', 2)[1].decode('utf-8'))                       # M:r14f_the_coins_of_its_S01_rows
    del data
    if buf:
        first += [buf][:2 - len(first)]
        if buf.startswith(want):
            name, r = restore(buf.decode('utf-8').split('\t')); out[name].append(r)
    tsha = th.hexdigest()[:16]
    ban = first[0].decode('utf-8').split('; ') if first else []; ed = ban[2].split(' ') if len(ban) > 2 else []
    if len(ed) != 4 or ed[0] != 'producer' or ed[1] != Q or ed[2] not in EDITIONS[Q] or len(ban) < 4 or ban[3] != 'day %s' % D:
        raise PartError('%s is not a %s part of %s: %r' % (path, Q, D, first[:1]))                # M:r14a_banner
    if tsha != m.get('text_sha16') or len(first) < 2 or first[1].decode('utf-8').split('\t') != HEADER:
        raise PartError('%s text %s, its manifest part %s' % (path, tsha, m.get('text_sha16')))     # M:r14a_text_hash
    return out, '%s.tsv.gz %s file %s text %s edition %s@%s\n' % (Q, D, fsha, tsha, ed[2], ed[3]), coins   # M:r14e_part_line


def run_day(D, part_D2_0=None, part_D2_1=None, part_D3_0=None, part_D3_1=None, packs=None, workers=8):
    """rules 14a to 14e: (out, man, facts): edition 1's day(D) on D2's and D3's rows of D-1 and D read from their parts"""
    t0 = time.time(); Dp = prev(D)
    rows = {n: [] for ns in NAMES14.values() for n in ns}; lines = []; computed = []; read = []; other = []
    for Q, parts in (('D2', ((Dp, part_D2_1), (D, part_D2_0))), ('D3', ((Dp, part_D3_1), (D, part_D3_0)))):   # edition 1's order
        for d, p in parts:
            ok = False
            if p and os.path.exists(p):
                got, line, coins = read_part(p, Q, d); ro = MODULE[Q].roster(d, PT.FOR)
                want = set(c for c, s in ro[2]) if ro else set()
                ok = coins == want                                                         # M:r14f_built_on_the_roster_read_now
                if ok:
                    lines.append(line); read.append('%s %s' % (Q, d))
                else:
                    other.append('%s %s: the part has %d coins, the roster %s %d (%d not in the part, %d not on the roster)' % (
                        Q, d, len(coins), ro[0] if ro else None, len(want), len(want - coins), len(coins - want)))
            if not ok:
                o, mt = MODULE[Q].day(d, store=None, packs=packs, forensics=PT.FOR, workers=workers, expected=None)   # M:r14d_computed_as_edition_1
                got = {n: o[n] for n in NAMES14[Q]}; lines.append(mt); computed.append('%s %s' % (Q, d))
            for n in NAMES14[Q]:
                rows[n] += got[n]
    man = ''.join(sorted(set(l for t in lines for l in t.splitlines(True))))                  # M:r14e_manifest
    inputs = dict(rows); inputs['manifest'] = man
    t1 = time.time(); out, manp = day(D, inputs=inputs); t2 = time.time()
    return out, manp, dict(read_s=round(t1 - t0, 1), day_s=round(t2 - t1, 1), parts_read=read, computed=computed, other_roster=other,
                           rows_in={n: len(v) for n, v in rows.items()})


def digest(out, man=''):
    """the rows digest of edition 4's driver (prove_D5_v3.digest's lines, copied: importing the prover would load prod_D5_v1)"""
    h = hashlib.sha256()
    for name in sorted(out):
        for r in out[name]:
            h.update(repr((name,) + tuple(r)).encode())
    return h.hexdigest()[:16]
