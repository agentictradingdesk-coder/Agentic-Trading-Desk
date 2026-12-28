#!/usr/bin/env python3
# prod_COIN_C1_v5.py EDITION 5 (CLK for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR CLK 13:48:05Z: C13 v3 installed, row 94, its parts refused by the
# editions list): = prod_COIN_C1_v4.py 5fa4f8e00977a7b8 with ONE change: the editions of C13 whose parts are read (and of COIN_C1 for COIN_C3) are the
# ones named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions); nothing else.
# prod_COIN_C1_v4.py EDITION 4 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition =
# prod_COIN_C1_v2.py b23a4dc5fcb64638 with exactly these changes: its core is edition 3 (prod_COIN_C1_v3.py, own lower edition) instead of edition 1, and points is passed on beside day, at, stamp_rows, C13, shift (COIN_C3's core reads C1.points through the loader). Every rule line, value and stamp unchanged (proof: the fast path, day() byte-equal to
# the edition in force on 20 and 21 Jul plus T5).
"""prod_COIN_C1_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C1 coin_dial, EDITION 2: edition 1 (prod_COIN_C1_v1.py
2b552f127b0c4f3c: its day(), at(), stamp_rows() and every rule line, IMPORTED UNCHANGED) with ONE change, where C13's rows come from
(card registers/CARD_COIN_C1_V3.md, rule 16). Edition 1's driver (work_B20/drive_l0b_COIN_C1_day.py) computed C13 TWICE inside the job
(C13.day(D, workers=8) and C13.day(D-1, workers=8), prod_C13_v1): 16.9 GB and about 123 s for 5.5 s of COIN_C1's own compute. Edition 2
reads C13's BUILT PARTS of D and D-1 (layer 0B, written by l0b_write_v1.py from prod_C13_v2.py, whose code is prod_C13_v1.py's):
  r16a a part is used only when its banner names producer C13 and an edition in EDITIONS13 and the sha256 of its whole text equals the
       text_sha16 of the manifest part beside it; else PartError (REFUSED).
  r16b the rows of the names edition 1 reads (S05, S05.quotes_off) restored exactly: value Decimal, as_of and known_at int, stale True
       for '1', the empty reason or None, the flags string.
  r16c each day's rows in C13.day()'s own order (the coins in the order of that day's roster, each coin's rows by as_of): edition 1
       takes its coins from the order of D's S05 rows.
  r16d no part of D-1 (or of D): that day's rows computed as edition 1 did (C13.day(day, workers), on the packs: VOLAT_PACKS).
  r16e the manifest: the lines of the parts read (and the manifest of a day computed by r16d), as edition 1 joins its inputs'.
  run_day(D, part_D, part_Dm1=None, workers=8) -> (out, man, facts): r16a to r16e, then edition 1's day(D, inputs=..., workers=workers).
The same inputs give the same rows: no clock, no randomness, no file written."""
import gzip, hashlib, os, sys, time
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_COIN_C1_v3 as V1
from prod_COIN_C1_v3 import day, at, stamp_rows, C13, shift, points
PRODUCER = [os.path.abspath(__file__)] + list(V1.PRODUCER)
P = 'COIN_C1'
C13_NAMES = ('S05', 'S05.quotes_off')                                                 # M:r16b_the_names_edition_1_reads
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


EDITIONS13 = _Editions('C13', ('prod_C13_v1.py', 'prod_C13_v2.py'))                                     # M:r16a_editions_of_c13
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']


class PartError(Exception):
    """rule 16a: a part that is not the named producer's, or whose text is not the one its manifest part names"""


def read_part(path, D, P, names, editions):
    """({name: [row]} of names in the file's order, the manifest line) of P's built part of the day D (rules 16a, 16b): every value a
    Decimal (C13's S05 and S05.quotes_off: the mid of the top of book; COIN_C1's S01 and S01.quotes_off: r6, 6 decimals), as_of_us and
    known_at_us int, stale True for '1', the empty reason or None, the flags string as the producer gave it"""
    data = open(path, 'rb').read(); fsha = hashlib.sha256(data).hexdigest()[:16]
    text = gzip.decompress(data); del data; tsha = hashlib.sha256(text).hexdigest()[:16]
    mp = os.path.join(os.path.dirname(path), 'parts', P + '.manifest.tsv')
    if not os.path.exists(mp):
        raise PartError('no manifest part beside %s' % path)
    h, v = [l.rstrip('\n').split('\t') for l in open(mp)][:2]; m = dict(zip(h, v))
    lines = text.decode('utf-8').split('\n'); del text
    ban = lines[0].split('; '); ed = ban[2].split(' ') if len(ban) > 2 else []
    if len(ed) != 4 or ed[0] != 'producer' or ed[1] != P or ed[2] not in editions or ban[3] != 'day %s' % D:
        raise PartError('%s is not a %s part of %s: %s' % (path, P, D, lines[0]))     # M:r16a_banner
    if tsha != m.get('text_sha16') or lines[1].split('\t') != HEADER:
        raise PartError('%s text %s, its manifest part %s' % (path, tsha, m.get('text_sha16')))   # M:r16a_text_hash
    out = {n: [] for n in names}
    for l in lines[2:]:
        if not l:
            continue
        n = l[:l.index('\t')]
        if n not in out:
            continue
        name, coin, a, v, k, s, e, fl = l.split('\t')
        out[name].append((coin, int(a), Decimal(v) if v != '' else None, int(k) if k != '' else None, s == '1',
                          e if e != '' else None, fl))                                 # M:r16b_exact_types
    return out, '%s.tsv.gz %s file %s text %s edition %s@%s' % (P, D, fsha, tsha, ed[2], ed[3])   # M:r16e_part_line


def ordered(rows, D):
    """C13.day(D)'s own order: the coins in the order of D's roster (ro[2]), each coin's rows by as_of (rule 16c)"""
    ro = C13.roster(D); ix = {c: i for i, (c, s) in enumerate(ro[2] if ro else [])}
    if any(r[0] not in ix for v in rows.values() for r in v):
        raise PartError('a coin of the part is not on the roster of %s' % D)
    return {n: sorted(v, key=lambda r: (ix[r[0]], r[1])) for n, v in rows.items()}   # M:r16c_roster_order


def c13_of(D, part, workers):
    """(rows, manifest line) of C13's S05 and S05.quotes_off of D: from its part when there is one, else C13.day(D) (rule 16d)"""
    if part and os.path.exists(part):
        r, l = read_part(part, D, 'C13', C13_NAMES, EDITIONS13)
        return ordered(r, D), l
    o, m = C13.day(D, workers=workers)                                                 # M:r16d_computed_as_edition_1
    return {n: o[n] for n in C13_NAMES}, m


REFUSED = tuple(getattr(V1, 'REFUSED', ())) + (PartError,)


def run_day(D, part_D, part_Dm1=None, workers=8):
    """rules 16a to 16e: (out, man, facts): edition 1's day(D) on C13's rows of D and D-1 read from their parts"""
    t0 = time.time(); Dp = shift(D, -1)
    rD, lD = c13_of(D, part_D, workers); rP, lP = c13_of(Dp, part_Dm1, workers)
    t1 = time.time(); out, man = day(D, inputs={'C13': {D: (rD, lD), Dp: (rP, lP)}}, workers=workers); t2 = time.time()
    return out, man, dict(read_s=round(t1 - t0, 1), day_s=round(t2 - t1, 1), part_D=bool(part_D and os.path.exists(part_D)),
                          part_Dm1=bool(part_Dm1 and os.path.exists(part_Dm1)), rows_D=sum(len(v) for v in rD.values()),
                          rows_Dm1=sum(len(v) for v in rP.values()))
