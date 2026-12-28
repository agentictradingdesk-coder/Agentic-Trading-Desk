# drive_fid_COIN_C10_v6.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; FOR ARC 14:00:37Z, the BANNER SCAN: COIN_C1 v5 installed, row 145) = EDITION 6 =
# drive_fid_COIN_C10_v5.py (029644e9af641d8b) with ONE change: the editions of COIN_C1 whose part of D is read are v1, v2, v4 and every edition of
# COIN_C1 with a row in registers/PRODUCER_EDITIONS.tsv (class _Editions, CLK's, prod_COIN_C1_v5.py 4d5813bbdd5a735e, copied). Edition 5 follows.
# drive_fid_COIN_C10_v5.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; board spX, FOR ARC 12:52:20Z 'the lean Top'): EDITION 5 =
# drive_fid_COIN_C10_v4.py (4b1bc1d1c8eded2e) with ONE change: it runs the producer edition 7 (prod_COIN_C10_v7.py ba23ebfa92de3168, the lean Top,
# checked by its sha16) in place of edition 6. Edition 4 follows.
# drive_fid_COIN_C10_v4.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; board spX, FOR ARC 11:41:44Z): EDITION 4 of
# work_ARC/im_ed/drivers/drive_fid_COIN_C10_v3.py (fdfd3d18d22fd835) with ONE change: COIN_C1's rows of D (S01 and S01.quotes_off, the only names
# dials() reads) come from its BUILT PART at the l0b root of argv 7 ({ROOT}, as HEALTH 7 and TRUTH_COPIES 9 read theirs), restored exactly as
# COIN_C3 edition 4 reads that part (rule 18a: banner and whole text sha16 against the manifest part; 18b: Decimal values), never C13 of D
# and D-1 and COIN_C1 of D computed again inside this job. The producer prod_COIN_C10_v6 and every other step unchanged.
#   python3 drive_fid_COIN_C10_v4.py <recorded T5 sha16 or -> <workers> prod_COIN_C10_v6.py <prover> <D> <write root or -> <l0b read root>
# drive_fid_COIN_C10_v3.py (ARC for the JUDGE, 6 Oct 2026, board im; FOR ARC 20:08:44Z (2) (3), 21:01:05Z (2), FOR ALL 21:41:50Z) =
# work_FID/drive_fid_COIN_C10_v2.py ec53695bcf61b9bd with ONLY: the edition imported by name, prod_COIN_C10_v6.py (v3 on its core v5: Y3, C13,
# COIN_C1 through code/edition_loader_v1.py), argv 3 checked to name it; C13 and COIN_C1 of the job through the same loader (never
# prod_C13_v1 or prod_COIN_C1_v1 by name); the digest computed here by the same lines as prove_COIN_C10_v2.digest, argv 4 only printed (the
# import guard cannot name an edition or a prover loaded from argv, and that prover pins old editions). Every step kept. EDITION 2 FOLLOWS.
# drive_fid_COIN_C10_v2.py: v1 with edition 2's Y3 and followers read through edition 3's E0 (edition 3 exposes day, at, l0b, SET; job 6617/6618 withdrawn: A.Y3)
# drive_fid_COIN_C10_v1.py (FID, the JUDGE lane, 5 Oct 2026): P2B's drive_l0b_COIN_C10_day_v1.py with edition 3 (prod_COIN_C10_v3: the fire id
# form, rule 16) given as argv 3, its rows written through l0b(out, pk, 'engine') (checked equal to the conversion but the fid; the keys with the
# fid unique) and a root (argv 6, '-' the l0b root). Nothing else changed. P2B's docstring follows.
"""drive_l0b_COIN_C10_day_v1.py (the JUDGE lane P2B, 5 Oct 2026): AB1's driver work_AB1/drive_l0b_COIN_C10.py (696d130ba2c64d4f) with the day
D an argument (argv[5]) and the recorded T5 '-' when the day has none (NO_T5: then day() runs twice and the two hashes must be the same,
else it stops before writing). Nothing else changed. AB1's docstring: AB1 driver for the JUDGE, l0b day 20260917, producer COIN_C10 (the engine-list edition prod_COIN_C10_v2.py that the agent FL
proves, its card CARD_COIN_C10_V3 or later), PAPER F258. Runs as its T5 did (prove_COIN_C10_v2.py --t3 20260917, t3()): C13.day(D)
and C13.day(D-1), COIN_C1.day(D, inputs={'C13': ...}) and C13.roster(D), all inside this job; then out, man = A.day(D, 'engine',
inputs={'COIN_C1': {D: c1}, 'ROSTER': ro}, workers=W) (the fire list and Y3 edition 2's FireList built inside, through the reader),
timed; the hash the prover's way (prove_COIN_C10_v2.digest(out, man)) against the recorded T5 given as argv[1]; written through
l0b_write_v1.write_day_file. CONVERSION (no value changed): a row of COIN_C10 is (fid, as_of_us, value, known_at_us, stale,
empty_reason, flags), one per follower fire of the engine's CUSUM EXHAUSTION list; the driver maps fid to the follower fire's coin
from the producer's own followers(pack, 'engine') on the same reader and keeps as_of_us = the row's own, checked equal to that fire's
t for every row (else stop before writing). Two fires of one coin at the same microsecond (17 Sep: FIL CUSUM_W30 and CUSUM_W40 at
1789659455.83) give rows with the same (name, coin, as_of_us): both kept, checked identical in every field (else stop before
writing); the writer counts them as duplicates.
  python3 drive_l0b_COIN_C10_day_v1.py <recorded T5 sha16 or -> <workers> <edition file> <prover file> <D>"""
import hashlib, os, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
P = 'COIN_C10'
C1_NAMES = ('S01', 'S01.quotes_off')                                                   # edition 4: the COIN_C1 names dials() reads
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


EDITIONS_C1 = _Editions('COIN_C1', ('prod_COIN_C1_v1.py', 'prod_COIN_C1_v2.py', 'prod_COIN_C1_v4.py'))   # edition 6: and every edition with a register row
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']


def read_c1(root, D):
    """edition 4: COIN_C1's built part of D at the l0b root ({ROOT}): its banner names COIN_C1 and one of its editions and the day, the sha16
    of its whole text equals its manifest part's text_sha16 (else STOP); the rows of S01 and S01.quotes_off restored exactly as COIN_C3
    edition 4 reads them (rule 18b): value Decimal or None, as_of_us and known_at_us int, stale True for '1', the empty reason or None, the
    flags string: ({name: [row]}, the manifest line)"""
    import gzip
    from decimal import Decimal
    path = os.path.join(root, D, 'COIN_C1.tsv.gz'); mp = os.path.join(root, D, 'parts', 'COIN_C1.manifest.tsv')
    if not os.path.exists(path) or not os.path.exists(mp):
        raise SystemExit('STOP: no built COIN_C1 part (or its manifest) of %s under %s' % (D, root))
    data = open(path, 'rb').read(); fsha = hashlib.sha256(data).hexdigest()[:16]
    text = gzip.decompress(data); del data; tsha = hashlib.sha256(text).hexdigest()[:16]
    h, v = [l.rstrip('\n').split('\t') for l in open(mp)][:2]; m = dict(zip(h, v))
    lines = text.decode('utf-8').split('\n'); del text
    ban = lines[0].split('; '); ed = ban[2].split(' ') if len(ban) > 2 else []
    if len(ed) != 4 or ed[0] != 'producer' or ed[1] != 'COIN_C1' or ed[2] not in EDITIONS_C1 or ban[3] != 'day %s' % D:
        raise SystemExit('STOP: %s is not a COIN_C1 part of %s: %s' % (path, D, lines[0]))
    if tsha != m.get('text_sha16') or lines[1].split('\t') != HEADER:
        raise SystemExit('STOP: %s text %s, its manifest part %s' % (path, tsha, m.get('text_sha16')))
    out = {n: [] for n in C1_NAMES}
    for l in lines[2:]:
        if not l:
            continue
        n = l[:l.index('\t')]
        if n not in out:
            continue
        name, coin, a, v, k, s, e, fl = l.split('\t')
        out[name].append((coin, int(a), Decimal(v) if v != '' else None, int(k) if k != '' else None, s == '1', e if e != '' else None, fl))
    return out, 'COIN_C1.tsv.gz %s file %s text %s edition %s@%s\n' % (D, fsha, tsha, ed[2], ed[3])


def digest(out, man):
    """prove_COIN_C10_v2.digest, the same lines"""
    h = hashlib.sha256(man.encode())
    for n in sorted(out):
        h.update(n.encode())
        for r in out[n]:
            h.update(repr(r).encode())
    return h.hexdigest()[:16]


def main():
    global D
    T5_REC, W, EDN, PVN, D, ROOT = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]; T5_REC = None if T5_REC == '-' else T5_REC; ROOT = None if ROOT == '-' else ROOT
    RROOT = sys.argv[7]                                                                  # edition 4: the l0b root the parts are read from ({ROOT})
    sys.path.insert(0, CODE)
    if EDN != 'prod_COIN_C10_v7.py':
        raise SystemExit('STOP: argv 3 is %s; this driver edition runs prod_COIN_C10_v7.py' % EDN)
    import prod_COIN_C10_v7 as A
    _s7 = hashlib.sha256(open(A.__file__, 'rb').read()).hexdigest()[:16]
    if _s7 != 'ba23ebfa92de3168':
        raise SystemExit('STOP: %s is %s, not the proven prod_COIN_C10_v7.py ba23ebfa92de3168' % (A.__file__, _s7))
    PV = sys.modules[__name__]                                                             # digest() here, prove_COIN_C10_v2's lines
    import edition_loader_v1 as EL, prod_reader_fire_list_v1 as RD
    C13, C1 = EL.load('C13'), EL.load('COIN_C1')
    from l0b_write_v1 import write_day_file, sha16
    ED = os.path.join(CODE, EDN)
    print('edition %s@%s, prover %s@%s, leader %s@%s; VOLAT_PACKS %s; workers %d' % (EDN, sha16(A.__file__), PVN, sha16(PV.__file__),
          os.path.basename(A.E0.Y3.__file__), sha16(A.E0.Y3.__file__), os.environ.get('VOLAT_PACKS'), W), flush=True)
    t0 = time.time()
    c1 = read_c1(RROOT, D)                                                                # edition 4: COIN_C1's built part, never C13 and COIN_C1 computed again
    ro = C13.roster(D); ti = time.time() - t0
    print('INPUTS COIN_C10 %s: COIN_C1 of %s from its built part (%s), %d and %d rows, and the roster in %.1f s' % (D, D, c1[1].strip(), len(c1[0]['S01']), len(c1[0]['S01.quotes_off']), ti), flush=True)
    inputs = {'COIN_C1': {D: c1}, 'ROSTER': ro}
    t1 = time.time(); out, man = A.day(D, 'engine', inputs=inputs, workers=W); s = time.time() - t1
    h = PV.digest(out, man)
    if T5_REC is None:
        o2, m2 = A.day(D, 'engine', inputs=inputs, workers=W); h2 = PV.digest(o2, m2); del o2
        print('T5 %s %s on the day: day() twice: %s and %s: %s' % (P, D, h, h2, 'SAME' if h == h2 else 'DIFFERENT'), flush=True)
        if h != h2:
            raise SystemExit('STOP: day() twice differs')
    rows = sum(len(v) for v in out.values()); nf = len(out.get('S01', []))
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20; mc = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20
    print('DAY %s %s engine: %d fires, %d rows, %d names, day() %.1f s (inputs before it %.1f s, workers %d); peak RSS parent %.0f MB, largest worker %.0f MB' % (P, D, nf, rows, len(out), s, ti, W, mb, mc), flush=True)
    del inputs, c1
    print('T5 %s %s: computed %s, recorded %s: %s' % (P, D, h, T5_REC, 'NO_T5' if T5_REC is None else ('EQUAL' if h == T5_REC else 'DIFFERENT')), flush=True)
    pk = RD.FireListReader().pack('engine', D); F = A.E0.followers(pk, 'engine')
    fmap = {f[0]: (f[1], f[2]) for f in F}
    if len(fmap) != len(F):
        raise SystemExit('STOP: %d followers but %d fids' % (len(F), len(fmap)))
    conv = {}; bad = 0
    for name, rr in out.items():
        cr = []
        for r in rr:
            m = fmap.get(r[0])
            if m is None or r[1] != m[1] or len(r) != 7:
                bad += 1
                continue
            cr.append((m[0],) + tuple(r[1:]))
        conv[name] = cr
    if bad:
        raise SystemExit('STOP: %d rows whose fid is not a follower of the pack or whose as_of_us is not its t' % bad)
    keys = {}
    for name, rr in conv.items():
        for r in rr:
            keys.setdefault((name, r[0], r[1]), []).append(r)
    dk = {k: v for k, v in keys.items() if len(v) > 1}
    nd = sum(1 for v in dk.values() if any(x != v[0] for x in v[1:]))
    sh = sorted(set((k[1], k[2]) for k in dk))
    print('CONVERSION %s: %d follower fires of the pack, every row mapped (fid to its coin, as_of_us its t); %d (name, coin, as_of_us) keys held by 2 fires or more (fires at %s), %d of them with rows that differ' % (P, len(F), len(dk), sh, nd), flush=True)
    if nd:
        raise SystemExit('STOP: %d keys with differing rows: the l0b form cannot hold them' % nd)
    w = A.l0b(out, pk, 'engine')
    same = all(len(w[n]) == len(conv[n]) and all(a[:6] == b[:6] and a[6] == ((b[6] + ',') if b[6] else '') + 'fid=' + x[0] for a, b, x in zip(w[n], conv[n], out[n])) for n in out)
    k2 = {}
    for n, rr in w.items():
        for r in rr:
            kk = (n, r[0], r[1], r[6].split('fid=')[-1]); k2[kk] = k2.get(kk, 0) + 1
    print('FID FORM %s %s: edition 3\'s l0b() rows are the conversion with fid=<fid> after the flags: %s; (name, coin, as_of_us, fid) repeated %d times' % (P, D, 'YES' if same else 'NO', sum(v - 1 for v in k2.values())), flush=True)
    if not same or any(v > 1 for v in k2.values()):
        raise SystemExit('STOP: the fid form')
    info = write_day_file(D, P, ED, w, seconds=round(s, 1), t5_hash=h, t5_recorded=T5_REC, root=ROOT)
    print(info, flush=True)


if __name__ == '__main__':
    main()
