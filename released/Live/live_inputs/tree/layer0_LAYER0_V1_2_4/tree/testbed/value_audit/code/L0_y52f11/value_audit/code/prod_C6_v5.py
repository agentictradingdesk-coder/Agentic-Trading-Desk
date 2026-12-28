#!/usr/bin/env python3
"""prod_C6_v5.py (CLK for the JUDGE, 7 Oct 2026 14:2xZ; FOR CLK 14:05:59Z: each new edition goes in with its readers). EDITION 5 =
edition 4 (work_CLK/speed/c6/prod_C6_v4.py 5a1774d9b7116f73, never installed) with ONE line more: V1, V2, C7 = V3.V1, V3.V2, V3.C7, the
names edition 3 gives its readers. fill_LV5_v10.py (PREP_LVF_C4C6, row in force) loads C6's newest edition and reads M.V1 (at_many_C6,
lines 296 to 297; plain_at, lines 446 to 447): edition 4 has no V1 and would stop it. No rule, row or value changes. EDITION 4 FOLLOWS.
prod_C6_v4.py (CLK for the JUDGE, 7 Oct 2026 13:5xZ, DRAFT; FOR CLK 12:31:06Z and 13:23:53Z SPEED C6: less memory and CPU, the output
byte-identical). PAPER F258. EDITION 4 = edition 3 (prod_C6_v3.py, installed, imported as it is) with ONE change, where C7's rows come
from (card registers/CARD_C6_V4.md rule 10: C7's rows taken as an argument). Edition 3's driver let C6 compute C7 again inside the C6 job
(prod_C6_v2 calls prod_C7_v1.day(D, workers=8) when no inputs are given: C7's whole pool beside C6's, pool 8834 16.2 GB). Edition 4 reads
C7's BUILT PART of the day (layer 0B), as prod_C8_v4 reads C13's:
  a  a part is used only when its banner names producer C7 and an edition of C7 with a row in registers/PRODUCER_EDITIONS.tsv (name and
     sha16), and the sha256 of its whole text equals the text_sha16 of the manifest part beside it (parts/C7.manifest.tsv); else PartError.
  b  the rows of the names C6 reads (S04 and S07, dial_15m and dial_2h, and their .quotes_off) are restored as C7 gave them: coin str,
     as_of_us int, value Decimal (the writer wrote str of the Decimal; rule 10 takes Fraction of it), known_at_us int, stale bool ('1' is
     True), empty_reason str or None, flags the writer's string.
  c  no part (or part_C7 None): C7 computed as edition 3 does.
  d  the manifest: edition 3's own, then one line for the part read ('C7.tsv.gz <day> file <sha16> text <sha16> edition <file>@<sha16>');
     the rows do not depend on it.
  run_day(D, part_C7=None, packs_new=None, workers=8) -> (out, man, facts): a to d, then edition 3's day(D, packs_new, workers,
     inputs={'C7': {D: rows}, 'manifest': the part line}).
  day(), at(), stamp_rows(): edition 3's. No clock, no randomness, no file written: the same inputs give the same rows."""
import gzip, hashlib, os, sys, time
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_C6_v3 as V3
import edition_loader_v1 as EL
day, at, stamp_rows = V3.day, V3.at, V3.stamp_rows
V1, V2, C7 = V3.V1, V3.V2, V3.C7                                                       # edition 5: edition 3's names for its readers (fill_LV5_v10: M.V1)
PRODUCER = [os.path.abspath(__file__)] + V3.PRODUCER if hasattr(V3, 'PRODUCER') else [os.path.abspath(__file__)]
NAMES = ('S04', 'S07', 'S04.quotes_off', 'S07.quotes_off')                                  # rule 10: dial_15m, dial_2h and their quotes
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']


class PartError(Exception):
    """a: a part that is not C7's, or whose text is not the one its manifest part names"""


REFUSED = tuple(getattr(V3, 'REFUSED', ())) + (PartError,)


def editions7():
    """the editions of C7 with a row: {(file, sha16)}"""
    return {(r.get('edition'), r.get('edition_sha16')) for r in EL.rows() if r.get('producer') == 'C7'}


def restore(f):
    """one line's 8 fields -> (name, row), every field as C7 gave it (b)"""
    name, coin, a, v, k, s, e, fl = f
    return name, (coin, int(a), None if v == '' else Decimal(v), int(k) if k != '' else None, s == '1', e if e != '' else None, fl)


def read_part(path, D):
    """({name: [row]} of NAMES in the file's order, the manifest line) of C7's part of the day D (a, b)"""
    data = open(path, 'rb').read(); fsha = hashlib.sha256(data).hexdigest()[:16]
    text = gzip.decompress(data); del data; tsha = hashlib.sha256(text).hexdigest()[:16]
    mp = os.path.join(os.path.dirname(path), 'parts', 'C7.manifest.tsv')
    if not os.path.exists(mp):
        raise PartError('no manifest part beside %s' % path)
    ls = [l.rstrip('\n').split('\t') for l in open(mp) if l.strip()]; m = dict(zip(ls[0], ls[-1]))
    lines = text.decode('utf-8').split('\n'); del text
    ban = lines[0].split('; '); ed = ban[2].split(' ') if len(ban) > 2 else []
    if len(ed) != 4 or ed[0] != 'producer' or ed[1] != 'C7' or (ed[2], ed[3]) not in editions7() or len(ban) < 4 or ban[3] != 'day %s' % D:
        raise PartError('%s is not a C7 part of %s: %s' % (path, D, lines[0]))
    if tsha != m.get('text_sha16') or lines[1].split('\t') != HEADER:
        raise PartError('%s text %s, its manifest part %s' % (path, tsha, m.get('text_sha16')))
    out = {n: [] for n in NAMES}
    for l in lines[2:]:
        if not l:
            continue
        n = l[:l.index('\t')]
        if n in out:
            name, r = restore(l.split('\t'))
            out[name].append(r)
    return out, 'C7.tsv.gz %s file %s text %s edition %s@%s\n' % (D, fsha, tsha, ed[2], ed[3])


def run_day(D, part_C7=None, packs_new=None, workers=8):
    """a to d: (out, man, facts): edition 3's day(D) on C7's rows read from the part of D (computed when there is none)"""
    t0 = time.time()
    if part_C7 and os.path.exists(part_C7):
        rows, line = read_part(part_C7, D)
        inputs = {'C7': {D: rows}, 'manifest': line}; n7 = sum(len(v) for v in rows.values())
    else:
        inputs = None; n7 = 0
    t1 = time.time(); out, man = V3.day(D, packs_new=packs_new, workers=workers, inputs=inputs); t2 = time.time()
    return out, man, dict(read_s=round(t1 - t0, 1), day_s=round(t2 - t1, 1), c7_rows_read=n7, c7_computed=inputs is None)
