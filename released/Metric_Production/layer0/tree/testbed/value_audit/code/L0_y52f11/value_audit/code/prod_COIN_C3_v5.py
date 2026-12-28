#!/usr/bin/env python3
# prod_COIN_C3_v5.py EDITION 5 (CLK for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR CLK 13:48:05Z: C13 v3 installed, row 94, its parts refused by the
# editions list): = prod_COIN_C3_v4.py d5f716f789cc2d54 with ONE change: the editions of C13 whose parts are read (and of COIN_C1 for COIN_C3) are the
# ones named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions); nothing else.
# prod_COIN_C3_v4.py EDITION 4 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition =
# prod_COIN_C3_v2.py 3601aec2613d9751 with exactly these changes: its core is edition 3 (prod_COIN_C3_v3.py, own lower edition) instead of edition 1, and rule 18a also takes a COIN_C1 part written by prod_COIN_C1_v4.py (COIN_C1's import-only edition, same rows). Every rule line, value and stamp unchanged (proof: the fast path, day() byte-equal to
# the edition in force on 20 and 21 Jul plus T5).
"""prod_COIN_C3_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. COIN_C3 coin_strength, EDITION 2: edition 1
(prod_COIN_C3_v1.py ede3cb7cc06efe43: its day(), at(), stamp_rows() and every rule line, IMPORTED UNCHANGED) with ONE change, where its
inputs come from (card registers/CARD_COIN_C3_V3.md, rule 18). Edition 1's driver (work_B20/drive_l0b_COIN_C3_day.py) computed C13 TWICE
(D and D-1, prod_C13_v1) and COIN_C1 on them inside the job: 16.9 GB and about 137 s for 7.7 s of COIN_C3's own compute. Edition 2 reads
the BUILT PARTS (layer 0B): C13's of D and D-1 (prod_C13_v2.py, whose code is prod_C13_v1.py's) and COIN_C1's of D:
  r18a a part is used only when its banner names its producer (C13 or COIN_C1) and an edition of that producer named here, and the sha256
       of its whole text equals the text_sha16 of the manifest part beside it; else PartError (REFUSED).
  r18b the rows of the names edition 1 reads, restored exactly (C13: S05, S05.quotes_off; COIN_C1: S01, S01.quotes_off): value Decimal,
       as_of and known_at int, stale True for '1', the empty reason or None, the flags string.
  r18c C13's rows of each day in C13.day()'s own order (the coins in the order of that day's roster, each coin's rows by as_of): edition 1
       takes its coins from the order of D's S05 rows.
  r18d no part of a C13 day: that day's rows computed as edition 1 did (C13.day(day, workers), packs: VOLAT_PACKS); no COIN_C1 part of D:
       COIN_C1 edition 1's day(D) on those C13 rows, as edition 1's driver did.
  r18e the manifest: the lines of the parts read (and of anything r18d computed), as edition 1 joins its inputs'.
  run_day(D, part_D, part_Dm1=None, part_C1=None, workers=8) -> (out, man, facts): r18a to r18e, then edition 1's day(D, inputs=...).
The same inputs give the same rows: no clock, no randomness, no file written."""
import gzip, hashlib, os, sys, time
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_COIN_C3_v3 as V1
from prod_COIN_C3_v3 import day, at, stamp_rows, C13, C1, shift
PRODUCER = [os.path.abspath(__file__)] + list(V1.PRODUCER)
P = 'COIN_C3'
C13_NAMES = ('S05', 'S05.quotes_off')                                                 # M:r18b_the_C13_names_edition_1_reads
C1_NAMES = ('S01', 'S01.quotes_off')                                                  # M:r18b_the_COIN_C1_names_edition_1_reads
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


EDITIONS13 = _Editions('C13', ('prod_C13_v1.py', 'prod_C13_v2.py'))                                     # M:r18a_editions_of_c13
EDITIONS_C1 = _Editions('COIN_C1', ('prod_COIN_C1_v1.py', 'prod_COIN_C1_v2.py', 'prod_COIN_C1_v4.py'))                            # M:r18a_editions_of_coin_c1
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']


class PartError(Exception):
    """rule 18a: a part that is not the named producer's, or whose text is not the one its manifest part names"""


def read_part(path, D, P, names, editions):
    """({name: [row]} of names in the file's order, the manifest line) of P's built part of the day D (rules 18a, 18b): every value a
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
        raise PartError('%s is not a %s part of %s: %s' % (path, P, D, lines[0]))     # M:r18a_banner
    if tsha != m.get('text_sha16') or lines[1].split('\t') != HEADER:
        raise PartError('%s text %s, its manifest part %s' % (path, tsha, m.get('text_sha16')))   # M:r18a_text_hash
    out = {n: [] for n in names}
    for l in lines[2:]:
        if not l:
            continue
        n = l[:l.index('\t')]
        if n not in out:
            continue
        name, coin, a, v, k, s, e, fl = l.split('\t')
        out[name].append((coin, int(a), Decimal(v) if v != '' else None, int(k) if k != '' else None, s == '1',
                          e if e != '' else None, fl))                                 # M:r18b_exact_types
    return out, '%s.tsv.gz %s file %s text %s edition %s@%s' % (P, D, fsha, tsha, ed[2], ed[3])   # M:r18e_part_line


def ordered(rows, D):
    """C13.day(D)'s own order: the coins in the order of D's roster (ro[2]), each coin's rows by as_of (rule 18c)"""
    ro = C13.roster(D); ix = {c: i for i, (c, s) in enumerate(ro[2] if ro else [])}
    if any(r[0] not in ix for v in rows.values() for r in v):
        raise PartError('a coin of the part is not on the roster of %s' % D)
    return {n: sorted(v, key=lambda r: (ix[r[0]], r[1])) for n, v in rows.items()}   # M:r18c_roster_order


def c13_of(D, part, workers):
    """(rows, manifest line) of C13's S05 and S05.quotes_off of D: from its part when there is one, else C13.day(D) (rule 18d)"""
    if part and os.path.exists(part):
        r, l = read_part(part, D, 'C13', C13_NAMES, EDITIONS13)
        return ordered(r, D), l
    o, m = C13.day(D, workers=workers)                                                 # M:r18d_computed_as_edition_1
    return {n: o[n] for n in C13_NAMES}, m


REFUSED = tuple(getattr(V1, 'REFUSED', ())) + (PartError,)


def run_day(D, part_D, part_Dm1=None, part_C1=None, workers=8):
    """rules 18a to 18e: (out, man, facts): edition 1's day(D) on C13's rows of D and D-1 and COIN_C1's of D read from their parts"""
    t0 = time.time(); Dp = shift(D, -1)
    rD, lD = c13_of(D, part_D, workers); rP, lP = c13_of(Dp, part_Dm1, workers)
    c13 = {D: (rD, lD), Dp: (rP, lP)}
    if part_C1 and os.path.exists(part_C1):
        o1, l1 = read_part(part_C1, D, 'COIN_C1', C1_NAMES, EDITIONS_C1)
    else:
        o1, l1 = C1.day(D, inputs={'C13': c13}, workers=workers)                     # M:r18d_coin_c1_computed_as_edition_1
    t1 = time.time(); out, man = day(D, inputs={'C13': c13, 'COIN_C1': {D: (o1, l1)}}, workers=workers); t2 = time.time()
    return out, man, dict(read_s=round(t1 - t0, 1), day_s=round(t2 - t1, 1), part_D=bool(part_D and os.path.exists(part_D)),
                          part_Dm1=bool(part_Dm1 and os.path.exists(part_Dm1)), part_C1=bool(part_C1 and os.path.exists(part_C1)),
                          rows_D=sum(len(v) for v in rD.values()), rows_Dm1=sum(len(v) for v in rP.values()))
