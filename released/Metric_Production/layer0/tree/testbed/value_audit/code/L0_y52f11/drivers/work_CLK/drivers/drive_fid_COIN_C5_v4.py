# drive_fid_COIN_C5_v4.py (CLK for the JUDGE, 6 Oct 2026 22:5xZ, board cf; FOR CLK 21:44:51Z (a), FOR ALL 21:41:50Z, ARC 21:48:46Z: COIN_C5 and its
# driver to CLK) = work_FID/drive_fid_COIN_C5_v2.py f1b1989dd8047b95 with ONLY: the edition prod_COIN_C5_v4 (2f0362c4fa52023c: Y1 through the
# loader, pid=<pid> on every position row) in place of prod_COIN_C5_v3; the prover's digest(), shown() and num() written here word for word
# (prove_COIN_C5_v2.py lines 109 to 117 and 237 to 243) in place of importing it (it imports prod_COIN_C5_v2, which imports prod_Y1_v2: the guard);
# its fid form check with pid=<pid> after the flags of every P: row (rule 22). ROWS: the folders rows_Y1v2_<d> made by the prep
# work_CLK/drivers/rows_Y1_v2.py (Y1 through the loader; names kept). PAPER F258.
# drive_fid_COIN_C5_v2.py: v1 with edition 2's shift read through edition 3's E0 (jobs 6619 and 6620 stopped at A.shift)
# drive_fid_COIN_C5_v1.py (FID, the JUDGE lane, 5 Oct 2026): P2B's drive_l0b_COIN_C5_v1.py with edition 3 (prod_COIN_C5_v3: the fire id form,
# rule 21), its rows written through l0b(out, fires) (checked equal to the conversion but the fid; the keys with the fid unique) and a root
# (argv 4, '-' the l0b root). Nothing else changed. P2B's docstring follows.
"""drive_l0b_COIN_C5_v1.py (the JUDGE lane P2B, 5 Oct 2026, PAPER F258): the l0b day file of COIN_C5 edition 3 (prod_COIN_C5_v2.py,
CARD_COIN_C5_V3) for day D, run as its T5 did (job 5992: prove_COIN_C5_v2.py --t3 on the pickles of rows_Y1v2_v1.py): Y1 edition 2's
rows and fires of D-1 and D from <ROWS>/rows_Y1v2_<d>/ (read only), out, man = A.day(D, inputs), timed; day() again, the same hash
(T5 on the day); the hash the prover's way (prove_COIN_C5_v2.digest) against the recorded T5 (argv[2], '-' when none: NO_T5); every
row against oracle_COIN_C5_v2.real_rows (T3 on the day; a difference stops before writing). CONVERSION (no value changed): a row is
(who, as_of_us, value, known_at_us, stale, empty_reason, flags), who E:<fid> (the value) or P:<pid> ('<S>.positions_off'); the driver
maps who to the fire's coin from the same fires, as_of_us checked equal to that fire's t (else stop before writing). Two fires of one
coin at one microsecond (two windows) give two rows with the same (name, coin, as_of_us): both kept in the producer's list order (the
writer's sort is stable), their rows may differ (the later reads the earlier as its own fire, rule 3); the keys are printed.
  python3 drive_l0b_COIN_C5_v1.py <D> <recorded T5 sha16 or -> <ROWS>"""
import os, pickle, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'



class _PV:
    """prove_COIN_C5_v2.py's digest(), shown() and num(), word for word"""
    @staticmethod
    def num(v):
        from decimal import Decimal
        if isinstance(v, Decimal):
            s = format(v.normalize(), 'f')
            return '0' if s in ('-0', '') else s
        return str(v)

    @staticmethod
    def shown(row):
        return 'EMPTY:%s' % row[5] if row[2] is None else _PV.num(row[2])

    @staticmethod
    def digest(out, man):
        import hashlib
        h = hashlib.sha256(man.encode())
        for n in sorted(out):
            h.update(n.encode())
            for r in out[n]:
                h.update(repr(r).encode())
        return h.hexdigest()[:16]


def main():
    D, T5_REC, ROWS, ROOT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]; T5_REC = None if T5_REC == '-' else T5_REC; ROOT = None if ROOT == '-' else ROOT
    sys.path.insert(0, CODE)
    import csv
    import prod_COIN_C5_v4 as A, oracle_COIN_C5_v2 as O
    PV = _PV()
    from l0b_write_v1 import write_day_file, sha16
    print('edition %s@%s, prover %s@%s, reading %s@%s; rows %s' % (os.path.basename(A.__file__), sha16(A.__file__), 'prove_COIN_C5_v2 (its 3 functions, here)',
          '-', os.path.basename(O.__file__), sha16(O.__file__), ROWS), flush=True)
    Dp = A.shift(D, -1); t0 = time.time()

    def load(d, n):
        p = os.path.join(ROWS, 'rows_Y1v2_%s' % d, n); print('PICKLE %s sha16 %s' % (p, sha16(p)), flush=True)
        with open(p, 'rb') as f:
            return pickle.load(f)
    Yr = {d: load(d, 'Y1.pkl') for d in (Dp, D)}; Fr = {}
    for d in (Dp, D):
        F, FP, fm = load(d, 'FIRES.pkl'); Fr[d] = (list(F) + list(FP), fm)
    inputs = {'Y1': Yr, 'FIRES': Fr}; ti = time.time() - t0
    t1 = time.time(); out, man = A.day(D, inputs=inputs); s = time.time() - t1
    h = PV.digest(out, man); o2, m2 = A.day(D, inputs=inputs); h2 = PV.digest(o2, m2); del o2
    rows = sum(len(v) for v in out.values())
    print('DAY COIN_C5 %s: %d engine fires, %d positions, %d rows, %d names, day() %.2f s (inputs %.1f s); day() twice: %s and %s: %s' % (D,
          len(out['S01']), len(out['S01.positions_off']), rows, len(out), s, ti, h, h2, 'SAME' if h == h2 else 'DIFFERENT'), flush=True)
    if h != h2:
        raise SystemExit('STOP: day() twice differs')
    print('T5 COIN_C5 %s: computed %s, recorded %s: %s' % (D, h, T5_REC, 'NO_T5' if not T5_REC else ('EQUAL' if h == T5_REC else 'DIFFERENT')), flush=True)
    settings = [r for r in csv.DictReader((l for l in open(A.SETTINGS) if not l.startswith('#')), delimiter='\t')]
    R = O.real_rows(D, {d: Yr[d][0] for d in Yr}, {d: Fr[d][0] for d in Fr}, settings); nd = 0
    for name in sorted(set(R) | set(out)):
        prod = {r[0]: r for r in out.get(name, [])}; want = R.get(name, {})
        nd += sum(1 for who, v in want.items() if who not in prod or PV.shown(prod[who]) != v or prod[who][3] != prod[who][1]) + (len(prod) != len(want))
    print('T3 COIN_C5 %s: every row of %d names against oracle_COIN_C5_v2.real_rows: %d differences: %s' % (D, len(set(R) | set(out)), nd, 'PASS' if nd == 0 else 'FAIL'), flush=True)
    if nd:
        raise SystemExit('STOP: %d differences against the reading' % nd)
    fmap = {}
    for f in Fr[D][0]:
        if f[0] in fmap:
            raise SystemExit('STOP: the who %s twice' % f[0])
        fmap[f[0]] = (f[1], int(f[2]))
    conv = {}; bad = 0
    for name, rr in out.items():
        cr = []
        for r in rr:
            m = fmap.get(r[0])
            if m is None or r[1] != m[1] or len(r) != 7:
                bad += 1; continue
            cr.append((m[0],) + tuple(r[1:]))
        conv[name] = cr
    if bad:
        raise SystemExit('STOP: %d rows whose who is not a fire of D or whose as_of_us is not its t' % bad)
    keys = {}
    for name, rr in conv.items():
        for r in rr:
            keys.setdefault((name, r[0], r[1]), []).append(r)
    dk = {k: v for k, v in keys.items() if len(v) > 1}; nd2 = sum(1 for v in dk.values() if any(x != v[0] for x in v[1:]))
    print('CONVERSION COIN_C5 %s: %d fires of D mapped (who to its coin, as_of_us its t); %d (name, coin, as_of_us) keys held by 2 rows or more (fires at %s), %d of them with rows that differ: both kept in the list order' % (
          D, len(fmap), len(dk), sorted(set((k[1], k[2]) for k in dk)), nd2), flush=True)
    w = A.l0b(out, Fr[D][0])
    same = all(len(w[n]) == len(conv[n]) and all(a[:6] == b[:6] and a[6] == ((((b[6] + ',') if b[6] else '') + ('fid=' if x[0].startswith('E:') else 'pid=') + x[0][2:]) if x[0][:2] in ('E:', 'P:') else b[6]) for a, b, x in zip(w[n], conv[n], out[n])) for n in out)
    k2 = {}
    for n, rr in w.items():
        for r in rr:
            kk = (n, r[0], r[1], r[6].split('fid=')[-1] if 'fid=' in r[6] else None); k2[kk] = k2.get(kk, 0) + 1
    print('FID FORM COIN_C5 %s: edition 3\'s l0b() rows are the conversion with fid=<fid> after the flags of every E: row (P: rows unchanged): %s; (name, coin, as_of_us, fid) repeated %d times' % (D, 'YES' if same else 'NO', sum(v - 1 for v in k2.values())), flush=True)
    if not same or any(v > 1 for v in k2.values()):
        raise SystemExit('STOP: the fid form')
    info = write_day_file(D, 'COIN_C5', os.path.join(CODE, 'prod_COIN_C5_v4.py'), w, seconds=round(s, 2), t5_hash=h, t5_recorded=T5_REC, root=ROOT)
    print(info, flush=True)
    print('PEAK RSS %.0f MB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20), flush=True)


if __name__ == '__main__':
    main()
