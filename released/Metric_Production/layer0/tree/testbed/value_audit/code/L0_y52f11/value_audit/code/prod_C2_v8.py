#!/usr/bin/env python3
# prod_C2_v8.py EDITION 8 (ARCH, 11 Oct 2026, PAPER F258: the speed edition) = prod_C2_v7.py 416a7ceb83d2d1fd with ONE change: its core  # C2V8_LINEAR
# imported from prod_C2_v8c.py (prod_C2_v5.py with compute() linear in the coins, the same answers); nothing else.  # C2V8_LINEAR
# prod_C2_v7.py EDITION 7 (CLK for the JUDGE, 7 Oct 2026 14:1xZ, PAPER F258; the speed edition prod_C1_v5 would be refused by the editions list):
# = prod_C2_v6.py 3c627b044115e4aa with ONE change: the editions of C1 whose parts are read are the ones named and every edition of C1
# with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions); nothing else.
"""prod_C2_v6.py (LYD for the JUDGE, 6 Oct 2026, board gL: IMPORT-ONLY EDITION 6 = prod_C2_v4.py 18e2fee1567bcc6a (in force) with its imports changed (prod_C2_v5, the import-only core, for prod_C2_v3) and ONE line more: rule 16a also takes a C1 part of prod_C1_v4.py (the in-force C1, row 10), whose rows of the names C2 reads are edition 3's (CARD_C1_V10 rule 18: every minute end is a step of every clock and its row is edition 3's; S10, S12, S13, S15, S18 step 60 s in SETTINGS_C1_V3.tsv); without it the rebuild's C1 part would be refused. Edition 4: prod_C2_v4.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C2 relative_return, EDITION 4: edition 3 (prod_C2_v3.py
da1607c49d784855: its day(), at(), stamp_rows() and every rule line, IMPORTED UNCHANGED) with ONE change, where C1's rows come from
(card registers/CARD_C2_V6.md, rule 16). Edition 3's driver (work_DB2/drivers_v1/drive_l0b_C2_v3_day.py d9f4d536d9e14bb4) computed C1
inside the C2 job (C1.day(D, workers=8), prod_C1_v2: 250 s of C1's day() on 20 Jul and 14 to 20 GB) before 48 s of C2's own compute.
Edition 4 reads C1's BUILT PART of D (layer 0B, prod_C1_v1, v2 or v3: the names C2 reads keep v1's rules in every one):
  r16a a part is used only when its banner names producer C1 and an edition in EDITIONS_C1 and the sha256 of its whole text equals the
       text_sha16 of the manifest part beside it; else PartError (REFUSED).
  r16b the rows of the names C2 reads (S10, S12, S13, S15, S18 and each one's .quotes_off) restored exactly: value Decimal (C1's values are
       Decimals rounded once: rule 8 of C1), as_of and known_at int, stale True for '1', the empty reason or None, the flags string.
  r16c no part of D: C1 computed as edition 3's driver did (C1.day(D, workers), on the packs: VOLAT_PACKS).
  r16d the manifest: the part's line ('C1.tsv.gz <D> file <sha16> text <sha16> edition <file>@<sha16>'); the rows do not depend on it.
  run_day(D, part_C1=None, workers=8) -> (out, man, facts); digest(out, man='') is edition 3's driver T5 (h45: the rows only).
The same inputs give the same rows: no clock, no randomness, no file written."""
import gzip, hashlib, os, sys, time
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_C2_v8c as V1  # C2V8_IMPORT
from prod_C2_v8c import day, at, stamp_rows, C1  # C2V8_IMPORT
PRODUCER = [os.path.abspath(__file__)] + list(getattr(V1, 'PRODUCER', []))
P = 'C2'
C1_NAMES = tuple(s + t for s in ('S10', 'S12', 'S13', 'S15', 'S18') for t in ('', '.quotes_off'))   # M:r16b_the_names_c2_reads
class _Editions:
    """edition 7 (CLK, 7 Oct 2026): the editions of a producer whose parts are read: the ones named, and every edition of that producer
    with a row in registers/PRODUCER_EDITIONS.tsv (an edition installed passed its T5: its parts are the same rows), so a speed edition of
    the producer read (prod_C1_v5) is not refused"""

    def __init__(self, P, named):
        self.P, self.named = P, tuple(named)

    def __contains__(self, e):
        if e in self.named:
            return True
        import edition_loader_v1 as EL
        return any(r.get('producer') == self.P and r.get('edition') == e for r in EL.rows())

    def __iter__(self):
        return iter(self.named)


EDITIONS_C1 = _Editions('C1', ('prod_C1_v1.py', 'prod_C1_v2.py', 'prod_C1_v3.py', 'prod_C1_v4.py'))                    # M:r16a_editions_of_c1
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


REFUSED = tuple(getattr(V1, 'REFUSED', ())) + (PartError,)


def digest(out, man=''):
    """edition 3's driver T5 (h45): sha256 of repr(sorted((name, [tuple(str(x) for x in row) ...]))), the rows only, [:16]"""
    return hashlib.sha256(repr(sorted((k, [tuple(str(x) for x in r) for r in v]) for k, v in out.items())).encode()).hexdigest()[:16]


def run_day(D, part_C1=None, workers=8):
    """rules 16a to 16d: (out, man, facts): edition 3's day(D, c1=(rows, manifest)) on C1's rows read from its part"""
    t0 = time.time()
    if part_C1 and os.path.exists(part_C1):
        r, l = read_part(part_C1, D, 'C1', C1_NAMES, EDITIONS_C1); c1 = (r, l + '\n')
    else:
        c1 = C1.day(D, workers=workers)                                               # M:r16c_computed_as_edition_3
    t1 = time.time(); out, man = day(D, c1=c1); t2 = time.time()
    return out, man, dict(read_s=round(t1 - t0, 1), day_s=round(t2 - t1, 1), part_C1=bool(part_C1 and os.path.exists(part_C1)),
                          rows_C1=sum(len(v) for v in c1[0].values()))
