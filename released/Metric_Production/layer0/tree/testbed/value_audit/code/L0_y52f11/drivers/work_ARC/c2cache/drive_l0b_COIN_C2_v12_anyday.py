# drive_l0b_COIN_C2_v12_anyday.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258): EDITION 12 = drive_l0b_COIN_C2_v11_anyday.py (1a90de1221586af5)
# with ONE change: the warm of D (edition 11) can never fail D's member: any stop or error inside it is printed ('WARM ... NOT MADE: <why>')
# and the member ends rc 0 with D's part already written; the next day's miss guard stops that day if the entry is still missing. (Test pool
# 9344: D's part written, body = r7's, then rc 1 with no message: a SystemExit inside the warm, whose text the builder does not print.)
# Edition 11 follows.
# drive_l0b_COIN_C2_v11_anyday.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; FOR ALL 17:19:31Z, the chain): EDITION 11 =
# drive_l0b_COIN_C2_v10_anyday.py (47c8a9e91302daf9, the miss guard) with ONE change: after D's part is written, the LEVELS v4 cache entries
# of D ITSELF (A1day_D and A1sum2_D under the store's key) are made while the store holds D-2..D (the guard checks it), so D+1's window
# (D-14..D) finds D's entry: no build ever computes A1 for a day whose raw left the copy. Rows of D unchanged (the warm runs after the
# write and adds only cache entries). Edition 10 follows.
# drive_l0b_COIN_C2_v10_anyday.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; FOR ALL 17:06:39Z (d), the miss guard): EDITION 10 =
# drive_l0b_COIN_C2_v9_anyday.py (adf5c39c14d377c9) with ONE change: LEVELS v4's A1 source (prod_LEVELS_v4.A1Source, its cache of A1's day
# under input_key(store, forensics)) may compute a day of its window only when the store holds that day's input: on a cache miss for A1day_<d>
# the driver STOPS, nothing written, unless the store holds trades files of d-2, d-1 and d (A1's day d reads trades of d-2 to d; r9 wrote 30
# entries from build/20260720/raw, a copy of D-2..D only: A1sum2_20260705 with no input file, A1day_20260719 without the 37 trades of 17 Jul,
# and r11's COIN_C2 read them: FEW_VALUES). Rows unchanged whenever the window is cached or the store holds it. Edition 9 follows.
# drive_l0b_COIN_C2_v9_anyday.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; board spX): EDITION 9 = drive_l0b_COIN_C2_v8_anyday.py (66f118fa3fc8a85b)
# with ONE change: a part is read when its banner names the edition in force OR, when the edition in force is one of a set of editions that
# write the same text (C13: prod_C13_v2 391178e37f7f9c76 and its speed edition prod_C13_v3 50cb8805e367d376, CLK, row 94, T5 byte-identical),
# any edition of that set: D-1's part was built before the speed edition was installed (20 Jul r8 reads 19 Jul r6's C13 v2 part). An
# edition in force outside its set accepts its own parts only. Edition 8 follows.
# drive_l0b_COIN_C2_v8_anyday.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; board spX, FOR ARC 12:31:06Z (2): cpu at most 250 s): EDITION 8 =
# drive_l0b_COIN_C2_v7_anyday.py (b5bef8d0e0d37e31) with ONE change: with argv 6 (the l0b root, {ROOT}) the inputs of D-1 and D, A1's S08 S09, E2's
# S02 and C13's close (S01: D whole, D-1 at its 00:00), are read from their BUILT PARTS (the build's root, then the newest version of
# the day, then the sealed day), restored exactly and in the computed order (probe job 8954), never A1, E2 and C13 computed again inside
# this job; LEVELS v4's cut is still computed by levels_day on those A1 rows, its A1 values from the cache (edition 6). Edition 7 follows.
#   python3 drive_l0b_COIN_C2_v8_anyday.py <D> <recorded T5 or -> <OUT or -> [<levels cache dir> [<workers> [<l0b root or ->]]]
# drive_l0b_COIN_C2_v7_anyday.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; board spX): EDITION 7 = drive_l0b_COIN_C2_v6_anyday.py (2a61a6641d3cab60)
# with ONE change: an optional argv 5, the workers (default 8, as before; the rows do not depend on them). Edition 6 follows.
#   python3 drive_l0b_COIN_C2_v7_anyday.py <D> <recorded T5 or -> <OUT or -> [<levels cache dir> [<workers>]]
# drive_l0b_COIN_C2_v6_anyday.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; board spA/spX, FOR ARC 11:41:44Z): EDITION 6 of
# work_ARC/im_ed/drivers/drive_l0b_COIN_C2_v5_anyday.py (45b155ba1ad47971) with TWO changes, the rows unchanged: (1) LEVELS v4's Source gets a
# WRITABLE cache (argv 4, default ${DATA_DRIVE}/judge_scratch/cache_l0b/levels_v4_inputs: LEVELS v4's own A1Source cache, files
# <name>_<input_key>.pkl.gz, the key of A1's files, the store, the forensics folder and the cache format; written once where missing,
# tmp then rename) in place of cache=None: the build runs with VOLAT_FOR = work_BLD/root_phase1, key bc56f33ce65f8129, so the read-only
# cache levels_v2/cache (key 6e7850f0cab0586e) never matched and A1's values of the 15 days before D were recomputed in every build;
# (2) OUT '-' writes no pickle (TRUTH_COPIES edition 9 of its card reads the built part). Edition 5 follows.
# drive_l0b_COIN_C2_v5_anyday.py (ARC, 6 Oct 2026, board im, FOR ARC 23:06:02Z (A)) = drive_l0b_COIN_C2_v4_anyday.py faf0caa677aa969b with ONLY the edition prod_COIN_C2_v5.py (LEVELS pinned to edition 4 as ruled). EDITION 4 FOLLOWS.
# drive_l0b_COIN_C2_v4_anyday.py (ARC for the JUDGE, 6 Oct 2026, board im; FOR ARC 20:08:44Z (2) (3), 21:01:05Z (2)) = work_A1E/drive_l0b_COIN_C2_v3_anyday.py
# 447b2bcba7a9d015 with ONLY: the edition prod_COIN_C2_v4.py; A1 and E2 of D-1 and D through code/edition_loader_v1.py (the editions in force,
# never prod_A1_v2 or prod_E2_v1 by name); the digest computed here by the same lines as prove_COIN_C2_v3.digest (that prover imports
# prod_COIN_C2_v3, whose pins the import guard stops). Every step kept. EDITION 3 FOLLOWS.
# A1E (6 Oct 2026, board 2f): ${DATA_DRIVE}/judge_scratch/work_DB2/drivers_v2/drive_l0b_COIN_C2_v2_anyday.py 23813464f8a01564 with ONLY the names changed: the edition prod_COIN_C2_v2 -> prod_COIN_C2_v3, the A1 it runs itself prod_A1_v1 -> prod_A1_v2 (A1's edition in force: this driver holds the A1 call of the build), its digest from prove_COIN_C2_v2 -> prove_COIN_C2_v3 (the same digest). PAPER F258.
# DB2 (5 Oct 2026, 15:0xZ): ${DATA_DRIVE}/judge_scratch/work_CC2/drive_l0b_COIN_C2_v2.py ce3d42a208aaaeb8 for ANY day: argument 2 may be '-' (no recorded T5: NO_T5, the day written; the pickle checked against the computed hash); nothing else changed. PAPER F258.
"""drive_l0b_COIN_C2_v2.py (CC2 for the JUDGE, 5 Oct 2026, PAPER F258): edition 2 of AB1's driver (work_AB1/drive_l0b_COIN_C2.py
010b009cb8ced20c, every step kept) for COIN_C2 EDITION 2 (prod_COIN_C2_v2.py 8ddfb95274f4afee, CARD_COIN_C2_V3: rule 3 on LEVELS
edition 4, ruling 9), the l0b day file of D. Runs as its T5 did (prove_COIN_C2_v2.py --t3 D --workers 8, t3()): the inputs of D-1 and D
computed inside this job: A1.day(d, workers=8) S08 and S09 with its manifest, E2.day(d, workers=8) S02 with its manifest, C13's close
through A.c13_day (D whole, D-1 at its 00:00), LEVELS v4's cut rows through A.levels_day(d, A1's rows, workers=8, cache=None,
ro_cache=${DATA_DRIVE}/judge_scratch/levels_v2/cache: read only, the cache LEVELS v4's l0b build read; LEVELS edition 1's cache is never
read); then out, man = A.day(D, inputs=inputs, workers=8), timed; the hash the prover's way (prove_COIN_C2_v2.digest(out, man)) against
the recorded T5 (argv[2]): DIFFERENT stops before anything is written. Then written through l0b_write_v1.write_day_file, and (out, man)
pickled to OUT/COIN_C2.pkl (a new folder, opened 'xb'; the rows TRUTH_COPIES copies). Rows are already (coin, as_of_us, value,
known_at_us, stale, empty_reason, flags), one per coin per minute end: no conversion.
  python3 drive_l0b_COIN_C2_v2.py <D> <recorded T5 sha16> <OUT>"""
import os, pickle, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
P = 'COIN_C2'; ED = CODE + '/prod_COIN_C2_v5.py'; W = 8; LR = '${DATA_DRIVE}/volat_year_20250910/cache/levels_v2'
LC = '${DATA_DRIVE}/volat_year_20250910/cache/levels_v4_inputs'                        # edition 6: LEVELS v4's cache of A1's values, written where missing


def digest(out, man):
    """prove_COIN_C2_v3.digest, the same lines"""
    import hashlib
    h = hashlib.sha256(man.encode())
    for n in sorted(out):
        h.update(n.encode())
        for r in out[n]:
            h.update(repr(r).encode())
    return h.hexdigest()[:16]


L0B = '${DATA_DRIVE}/volat_year_20250910/l0b'
HEADER = ['name', 'coin', 'as_of_us', 'value', 'known_at_us', 'stale', 'empty_reason', 'flags']
ACCEPT = {'A1': {'prod_A1_v3.py': '98349a4fa1c99f12'}, 'E2': {'prod_E2_v1.py': 'b4a4448d6add1351'},
          'C13': {'prod_C13_v2.py': '391178e37f7f9c76', 'prod_C13_v3.py': '50cb8805e367d376'}}   # edition 9: editions whose parts are the same text


def part_file(P, d, rroot):
    """edition 8: P's built part of day d: the build's l0b root first, then the newest version folder of d holding it, then the sealed day
    (day_build_v45.part_path's order); a part counts only with its manifest part beside it"""
    import glob, re
    cands = [os.path.join(rroot, d, P + '.tsv.gz')]
    vers = sorted([p for p in glob.glob(L0B + '/%s_r*' % d) if re.search(r'_r\d+$', p)], key=lambda p: -int(p.rsplit('_r', 1)[1]))
    cands += [os.path.join(v, P + '.tsv.gz') for v in vers] + [os.path.join(L0B, d, P + '.tsv.gz')]
    for c in cands:
        if os.path.exists(c) and os.path.exists(os.path.join(os.path.dirname(c), 'parts', P + '.manifest.tsv')):
            return c
    raise SystemExit('STOP: no built %s part of %s (%s)' % (P, d, cands[0]))


def read_part(P, d, rroot, names, mod, conv, roster, at=None):
    """edition 8: ({name: [row]}, the manifest line) of P's built part of d, the names given, restored exactly (probe job 8954 on 20 and 21
    Jul: A1 S08 S09 int, E2 S02 and C13 S01 Decimal, the multiset of rows equal to the computed ones): its banner names P, the edition in
    force (mod's file and sha16) and d, its whole text's sha16 is the manifest part's text_sha16 (else STOP); the rows in the computed order
    (the coins in the order of d's roster, each coin's rows by as_of); at: only the rows at that moment"""
    import gzip, hashlib
    path = part_file(P, d, rroot); mp = os.path.join(os.path.dirname(path), 'parts', P + '.manifest.tsv')
    data = open(path, 'rb').read(); fsha = hashlib.sha256(data).hexdigest()[:16]; text = gzip.decompress(data); del data
    tsha = hashlib.sha256(text).hexdigest()[:16]; h, v = [l.rstrip('\n').split('\t') for l in open(mp)][:2]; m = dict(zip(h, v))
    lines = text.decode('utf-8').split('\n'); del text
    ban = lines[0].split('; '); ed = ban[2].split(' ') if len(ban) > 2 else []
    esha = hashlib.sha256(open(mod.__file__, 'rb').read()).hexdigest()[:16]; ok = {os.path.basename(mod.__file__): esha}
    if ACCEPT.get(P, {}).get(os.path.basename(mod.__file__)) == esha:
        ok.update(ACCEPT[P])                                                                  # edition 9: the in-force edition is one of a set of byte-identical editions
    if len(ed) != 4 or ed[1] != P or ok.get(ed[2]) != ed[3] or ban[3] != 'day %s' % d:
        raise SystemExit('STOP: %s is not the in-force %s part of %s: %s' % (path, P, d, lines[0]))
    if tsha != m.get('text_sha16') or lines[1].split('\t') != HEADER:
        raise SystemExit('STOP: %s text %s, its manifest part %s' % (path, tsha, m.get('text_sha16')))
    out = {n: [] for n in names}
    for l in lines[2:]:
        if not l:
            continue
        n = l[:l.index('\t')]
        if n not in out:
            continue
        name, coin, a, val, k, s, e, fl = l.split('\t')
        a = int(a)
        if at is not None and a != at:
            continue
        out[name].append((coin, a, conv(val) if val != '' else None, int(k) if k != '' else None, s == '1', e if e != '' else None, fl))
    ix = {c: i for i, (c, s_) in enumerate(roster[2] if roster else [])}
    if any(r[0] not in ix for x in out.values() for r in x):
        raise SystemExit('STOP: a coin of %s %s is not on the roster of %s' % (P, d, d))
    out = {n: sorted(x, key=lambda r: (ix[r[0]], r[1])) for n, x in out.items()}
    return out, '%s.tsv.gz %s file %s text %s edition %s@%s\n' % (P, d, fsha, tsha, ed[2], ed[3])


def a1_value(v):
    t = v[1:] if v[:1] == '-' else v
    from decimal import Decimal
    return int(v) if t.isdigit() else Decimal(v)


def main():
    D, T5_REC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; T5_REC = None if T5_REC == '-' else T5_REC   # DB2: '-' = no recorded T5 (NO_T5)
    lc = sys.argv[4] if len(sys.argv) > 4 else LC; OUT = None if OUT == '-' else OUT                     # edition 6: the cache; '-' = no pickle
    global W
    W = int(sys.argv[5]) if len(sys.argv) > 5 else W                                     # edition 7: the workers (default 8)
    RROOT = sys.argv[6] if len(sys.argv) > 6 and sys.argv[6] != '-' else None              # edition 8: the l0b root ({ROOT}) the parts are read from
    sys.path.insert(0, CODE)
    import prod_COIN_C2_v5 as A
    import edition_loader_v1 as EL
    A1 = EL.load('A1')
    E2 = EL.load('E2')
    PV = sys.modules[__name__]                                                             # digest() here, prove_COIN_C2_v3's lines
    from l0b_write_v1 import write_day_file, sha16
    print('edition %s@%s, prover %s@%s, LEVELS %s@%s; VOLAT_PACKS %s; LEVELS v4 cache read only %s' % (os.path.basename(A.__file__), sha16(A.__file__),
          os.path.basename(PV.__file__), sha16(PV.__file__), os.path.basename(A.LV.__file__), sha16(A.LV.__file__), os.environ.get('VOLAT_PACKS'), LR), flush=True)
    if OUT:
        os.makedirs(OUT)
    Dp = A.shift(D, -1); T = {}; t0 = time.time()
    if RROOT:                                                                             # edition 8: the inputs of D-1 and D from their built parts
        from decimal import Decimal
        ros = {d: A.C13.roster(d) for d in (Dp, D)}
        a1 = {d: read_part('A1', d, RROOT, ('S08', 'S09'), A1, a1_value, ros[d]) for d in (Dp, D)}
        T['A1'] = time.time() - t0; t0 = time.time()
        e2 = {d: read_part('E2', d, RROOT, ('S02',), E2, Decimal, ros[d]) for d in (Dp, D)}
        T['E2'] = time.time() - t0; t0 = time.time()
        c13 = {D: read_part('C13', D, RROOT, ('S01',), A.C13, Decimal, ros[D]), Dp: read_part('C13', Dp, RROOT, ('S01',), A.C13, Decimal, ros[Dp], at=A.day_start_us(Dp))}
        T['C13'] = time.time() - t0; t0 = time.time()
        print('PARTS COIN_C2 %s: %s' % (D, ' | '.join(x[1].strip() for p in (a1, e2, c13) for x in p.values())), flush=True)
    else:
        a1 = {}
        for d in (Dp, D):
            o, m = A1.day(d, workers=W); a1[d] = ({k: o[k] for k in ('S08', 'S09')}, m); del o
        T['A1'] = time.time() - t0; t0 = time.time(); e2 = {}
        for d in (Dp, D):
            o, m = E2.day(d, workers=W); e2[d] = ({'S02': o['S02']}, m); del o
        T['E2'] = time.time() - t0; t0 = time.time()
        c13 = {D: A.c13_day(D, workers=W), Dp: A.c13_day(Dp, [A.day_start_us(Dp)], workers=W)}
        T['C13'] = time.time() - t0; t0 = time.time()
    _S = A.LV.A1Source; _day0 = _S.day; _have = {}                                        # edition 10: the miss guard

    def _store_days(st):
        if st not in _have:
            ds = set()
            try:
                with os.scandir(st) as it:
                    for e in it:
                        if e.name.startswith('trades_') and e.name.endswith('.csv.gz'):
                            ds.add(e.name[-17:-7])
            except OSError:
                pass
            _have[st] = ds
        return _have[st]

    def _guarded_day(self, d):
        if self.last[0] != d and not (self._path('A1day_%s' % d) and os.path.exists(self._path('A1day_%s' % d))):
            import datetime
            st = self.kw['store'] or A.LV.RD.STORE
            need = [(datetime.datetime.strptime(d, '%Y%m%d') - datetime.timedelta(days=k)).strftime('%Y-%m-%d') for k in (2, 1, 0)]
            miss = [x for x in need if x not in _store_days(st)]
            if miss:
                raise SystemExit('STOP: LEVELS v4 cache miss A1day_%s under key %s and the store %s holds no trades file of %s: an entry made now would be wrong (FOR ALL 17:06:39Z (d)); nothing written' % (d, self.key, st, ', '.join(miss)))
            print('LEVELS v4 cache miss A1day_%s under key %s: the store %s holds %s, computed' % (d, self.key, st, ', '.join(need)), flush=True)
        return _day0(self, d)
    _S.day = _guarded_day
    lvr = {d: A.levels_day(d, a1[d][0], workers=W, cache=lc, ro_cache=LR) for d in (Dp, D)}
    print('LEVELS v4 cache %s (key %s), read only %s' % (lc, A.LV.input_key(None, A.LV.PT.FOR), LR), flush=True)
    T['LEVELS'] = time.time() - t0
    print('INPUTS COIN_C2 %s: %s' % (D, ', '.join('%s %.1f s' % kv for kv in T.items())), flush=True)
    inputs = {'A1': a1, 'E2': e2, 'C13': c13, 'LEVELS': lvr}
    t1 = time.time(); out, man = A.day(D, inputs=inputs, workers=W); s = time.time() - t1
    del inputs, a1, e2, c13, lvr
    rows = sum(len(v) for v in out.values()); coins = len(set(r[0] for v in out.values() for r in v))
    h = PV.digest(out, man)
    mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20; mc = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20
    print('DAY %s %s: %d rows, %d names, %d coins, day() %.1f s on the input rows (inputs before it %.1f s, workers %d); peak RSS parent %.0f MB, largest worker %.0f MB' % (P, D, rows, len(out), coins, s, sum(T.values()), W, mb, mc), flush=True)
    print('T5 %s %s: computed %s, recorded %s: %s' % (P, D, h, T5_REC, 'EQUAL' if h == T5_REC else 'DIFFERENT'), flush=True)
    if T5_REC and h != T5_REC:
        raise SystemExit('STOP: the hash differs from the recorded T5; nothing written')
    info = write_day_file(D, P, ED, out, seconds=round(s, 1), t5_hash=h, t5_recorded=T5_REC)
    print(info, flush=True)
    t9 = time.time()
    try:                                                                                   # edition 12: the warm never fails D
        _ws = A.LV.Source(None, A.sub(None, 'reader_v6'), A.LV.PT.FOR, W, None, lc, LR, None)   # edition 11: the warm of D
        _ok = os.path.exists(_ws._path('A1sum2_%s' % D)) and os.path.exists(_ws._path('A1day_%s' % D))
        _ws.summary(D)
        print('WARM LEVELS v4 cache %s %s (key %s): A1day %s, A1sum2 %s (%.1f s)' % (P, D, _ws.key, 'present' if _ok else 'made', 'present' if _ok else 'made', time.time() - t9), flush=True)
    except BaseException as _e:
        import traceback
        print('WARM LEVELS v4 cache %s %s NOT MADE (%.1f s): %s: %s' % (P, D, time.time() - t9, type(_e).__name__, str(_e)[:500]), flush=True)
        traceback.print_exc(limit=6, file=sys.stdout); sys.stdout.flush()
    if not OUT:
        return
    p = os.path.join(OUT, 'COIN_C2.pkl')
    with open(p, 'xb') as f:
        pickle.dump((out, man), f, protocol=4)
    with open(p, 'rb') as f:
        hp = PV.digest(*pickle.load(f))
    print('PICKLE %s sha16 %s: its rows by prove_COIN_C2_v2.digest %s: %s' % (p, sha16(p), hp, 'EQUAL to the T5' if hp == (T5_REC or h) else 'DIFFERENT'), flush=True)
    if hp != (T5_REC or h):
        raise SystemExit('STOP: the pickle read back differs')


if __name__ == '__main__':
    main()
