#!/usr/bin/env python3
# prod_C11_v5.py EDITION 5 (CLK for the JUDGE, 7 Oct 2026 14:0xZ, PAPER F258; FOR CLK 13:48:05Z: C13 v3 installed, row 94, its parts refused by the
# editions list): = prod_C11_v4.py 6a0cfad4d674faf1 with ONE change: the editions of C13 whose parts are read (and of COIN_C1 for COIN_C3) are the
# ones named and every edition of that producer with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions); nothing else.
"""prod_C11_v4.py (LYD for the JUDGE, 6 Oct 2026, board gL: IMPORT-ONLY EDITION 4 = prod_C11_v2.py 2f6862733cabf8bc (in force) with ONLY its imports changed: prod_C11_v3 (= edition 1 with C13 through code/edition_loader_v1.py) for prod_C11_v1, prove_C11_v2 for prove_C11_v1; nothing else). Edition 2: prod_C11_v2.py (DB2 for the JUDGE, board 4g, 5 Oct 2026). PAPER F258. C11, EDITION 2: edition 1 (prod_C11_v1.py fb99dca5e0bc155e: its
day(), at(), stamp_rows() and every rule line, IMPORTED UNCHANGED) with ONE change, where C13's rows come from (card
registers/CARD_C11_V2.md, rule 13). Edition 1's driver computed C13 again inside the C11 job (C13.day(D, workers=8), then C13's
trade rows of D-1 at its 1,440 minute ends through prove_C11_v1.c13_prev): 22.2 GB (the member peak, 9.9 GB the job) and about 70 s for 1.8 s of C11's own compute. Edition 2 reads C13's BUILT PARTS (layer 0B, written by
l0b_write_v1.py from prod_C13_v2.py, whose code is prod_C13_v1.py's), the same way as prod_C10_v2.py (e6faa060e5a51ad0, jobs 6842, 6843):
  a  a part is used only when its banner names producer C13 and an edition in EDITIONS13 and the sha256 of its whole text equals the
     text_sha16 of the manifest part beside it (parts/C13.manifest.tsv); else PartError (REFUSED).
  b  the rows of the names C11's index() reads (S01, S02, S03) are restored exactly as C13 gave them: coin str, as_of_us int, value
     Decimal (the writer wrote str of the Decimal; S04 an int, 0 or 1), known_at_us int, stale bool ('1' is True), empty_reason str or
     None, flags the writer's string (C13 gives one string, sorted, comma joined).
  c  D: every such row of D's part; D-1: the rows of D-1's part at its 1,440 minute ends of every coin of D's roster.
  d  a coin of D's roster with not exactly 1440 such rows per name in D-1's part, or another symbol in D-1's roster, or no D-1 part:
     its D-1 rows computed as edition 1's driver did (prove_C11_v1.c13_prev on the packs: argument packs, and VOLAT_PACKS).
  e  the manifest: one line per part read ('C13.tsv.gz <day> file <sha16> text <sha16> edition <file>@<sha16>'), then the files d
     read ('<name>@<sha16>'); day()'s rows do not depend on it.
  run_day(D, part_D, part_Dm1=None, packs=None, workers=8) -> (out, man, facts): a to e, then edition 1's
     day(D, workers=workers, inputs={'C13': {D: rows, D-1: rows}, 'manifest': man}).
The same inputs give the same rows: no clock, no randomness, no file written."""
import gzip, hashlib, os, sys, time
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_C11_v3 as V1
from prod_C11_v3 import day, at, stamp_rows, C13
MIN = C13.MIN
PRODUCER = [os.path.abspath(__file__)] + list(V1.PRODUCER)
P = 'C11'
NAMES = ('S01', 'S02', 'S03')                                                         # M:r13b_the_names_index_reads
INT_NAMES = ('S04',)                                                                  # M:r13b_S04_an_int
PREV_K = 1440                                                                         # M:r13c_d_minus_1_minute_ends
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


EDITIONS13 = _Editions('C13', ('prod_C13_v1.py', 'prod_C13_v2.py'))                                     # M:r13a_editions_of_c13
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']
PROVER = 'prove_C11_v2'


class PartError(Exception):
    """rule 13a: a part that is not C13's, or whose text is not the one its manifest part names"""


REFUSED = tuple(getattr(V1, 'REFUSED', ())) + (PartError,)


def restore(f):
    """one line's 8 fields -> (name, row), every field as C13 gave it (rule 13b)"""
    name, coin, a, v, k, s, e, fl = f
    val = None if v == '' else (int(v) if name in INT_NAMES else Decimal(v))
    return name, (coin, int(a), val, int(k) if k != '' else None, s == '1', e if e != '' else None, fl)   # M:r13b_exact_types


def read_part(path, D, keep=None):
    """({name: [row]} of NAMES in the file's order, the manifest line) of C13's part of the day D (rules 13a, 13b)"""
    data = open(path, 'rb').read(); fsha = hashlib.sha256(data).hexdigest()[:16]
    text = gzip.decompress(data); del data; tsha = hashlib.sha256(text).hexdigest()[:16]
    mp = os.path.join(os.path.dirname(path), 'parts', 'C13.manifest.tsv')
    if not os.path.exists(mp):
        raise PartError('no manifest part beside %s' % path)
    h, v = [l.rstrip('\n').split('\t') for l in open(mp)][:2]; m = dict(zip(h, v))
    lines = text.decode('utf-8').split('\n'); del text
    ban = lines[0].split('; '); ed = ban[2].split(' ') if len(ban) > 2 else []
    if len(ed) != 4 or ed[0] != 'producer' or ed[1] != 'C13' or ed[2] not in EDITIONS13 or ban[3] != 'day %s' % D:
        raise PartError('%s is not a C13 part of %s: %s' % (path, D, lines[0]))     # M:r13a_banner
    if tsha != m.get('text_sha16') or lines[1].split('\t') != HEADER:
        raise PartError('%s text %s, its manifest part %s' % (path, tsha, m.get('text_sha16')))   # M:r13a_text_hash
    out = {n: [] for n in NAMES}
    for l in lines[2:]:
        if not l:
            continue
        n = l[:l.index('\t')]
        if n not in out:
            continue
        name, r = restore(l.split('\t'))
        if keep is None or keep(r[0], r[1]):
            out[name].append(r)
    return out, 'C13.tsv.gz %s file %s text %s edition %s@%s\n' % (D, fsha, tsha, ed[2], ed[3])   # M:r13e_part_line


def run_day(D, part_D, part_Dm1=None, packs=None, workers=8):
    """rules 13a to 13e: (out, man, facts): edition 1's day(D) on C13's rows read from the parts of D and D-1"""
    t0 = time.time(); Dp = C13.shift(D, -1); d0 = C13.day_start_us(D)
    ro = C13.roster(D); coins = ro[2] if ro else []
    rD, lD = read_part(part_D, D)                                                     # M:r13c_every_row_of_D
    ends = set(d0 - k * MIN for k in range(PREV_K, 0, -1)); want = set(c for c, s in coins)
    if part_Dm1 and os.path.exists(part_Dm1):
        rP, lP = read_part(part_Dm1, Dp, lambda c, a: c in want and a in ends)      # M:r13c_window_of_D_minus_1
    else:
        rP, lP = {n: [] for n in NAMES}, ''
    roP = C13.roster(Dp); symP = dict(roP[2]) if roP else {}
    cnt = {}
    for n in NAMES:
        for r in rP[n]:
            cnt[(n, r[0])] = cnt.get((n, r[0]), 0) + 1
    miss = [(c, s) for c, s in coins if symP.get(c) != s or any(cnt.get((n, c), 0) != PREV_K for n in NAMES)]   # M:r13d_when_computed
    files = {}
    if miss:
        mc = set(c for c, s in miss)
        rP = {n: [r for r in rP[n] if r[0] not in mc] for n in NAMES}
        import prove_C11_v2 as PV
        jobs = [(c, s, D, packs) for c, s in miss]
        if workers > 1 and len(jobs) > 1:
            from multiprocessing import Pool
            with Pool(min(workers, len(jobs))) as p:
                got = p.map(PV.c13_prev, jobs, chunksize=1)
        else:
            got = [PV.c13_prev(j) for j in jobs]
        for c, rows, src in got:                                                      # M:r13d_computed_as_edition_1
            files.update(src)
            for n in NAMES:
                x = rows[n]
                rP[n].extend([x] if isinstance(x, tuple) else x)
    man = lD + lP + ''.join('%s@%s\n' % (os.path.basename(q), h) for q, h in sorted(files.items()))   # M:r13e_manifest
    inputs = {'C13': {Dp: rP, D: rD}, 'manifest': man}
    t1 = time.time(); out, manp = day(D, workers=workers, inputs=inputs); t2 = time.time()
    return out, manp, dict(read_s=round(t1 - t0, 1), day_s=round(t2 - t1, 1), coins=len(coins), computed_coins=len(miss),
                           rows_D=sum(len(v) for v in rD.values()), rows_Dm1=sum(len(v) for v in rP.values()))
