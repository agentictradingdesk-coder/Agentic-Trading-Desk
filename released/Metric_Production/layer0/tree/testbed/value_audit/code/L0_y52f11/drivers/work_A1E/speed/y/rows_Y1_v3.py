"""rows_Y1_v3.py (A1E for the JUDGE, 7 Oct 2026, PAPER F258; SPEED spE, FOR A1E 11:41:44Z: Y1, Y2, PREP_Y1V2_D). DRAFT. = work_CLK/drivers/
rows_Y1_v2.py (a786c04b3763c730: Y1's day rows of D and its fires, computed once, saved as OUT/Y1.pkl = (rows, manifest) and OUT/FIRES.pkl =
(engine fires, positions, manifest)) with THE Y1 CACHE: the two pickles of a day are also kept in CACHE/rows_Y1v2_<D>_<key> (key = sha16 of
the in-force Y1 edition, the fire list, book_ticker and quotes readers and the week's roster, each by its sha16; KEY.json beside with the
pickles' sha16), and a later run for the same day and key copies them from there (byte for byte, the sha16 checked) instead of running
Y1's day() again: PREP_Y1V2_DM1 of D finds the pickles PREP_Y1V2_D made the day before (21 Jul r7's DM1 pickles of 20 Jul are the bytes of
20 Jul r5/r6's D pickles, ba99dd45ea032ef4 and b76337bc0e72e7c0). Every file opened 'x' (nothing written over); a stale key is a new name.
  rows_Y1_v3.py <D> <OUT> <PACKS> <CACHE>"""
import datetime, hashlib, json, os, pickle, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def save(out, name, obj):
    with open(os.path.join(out, name), 'xb') as f:
        pickle.dump(obj, f, protocol=4)


def copy(src, dst):
    with open(src, 'rb') as f:
        b = f.read()
    with open(dst, 'xb') as f:
        f.write(b)


if __name__ == '__main__':
    sys.path.insert(0, CODE)
    import paths_v1 as PT, prod_reader_fire_list_v1 as RF, edition_loader_v1 as EL
    Y1 = EL.load('Y1')                                                                         # the newest passed Y1 (the one loader)
    D, OUT, PK, CACHE = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]; os.makedirs(OUT); t0 = time.time()
    x = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])); mon = (x - datetime.timedelta(days=x.weekday())).strftime('%Y%m%d')
    ros = os.path.join(PT.FOR, 'knowledge', 'roster', 'ROSTER_%s.csv' % mon)
    K = {os.path.basename(p): sha16(p) for p in (Y1.__file__, RF.__file__, Y1.RB.__file__, Y1.RQ.__file__, ros) if os.path.exists(p)}
    k16 = hashlib.sha256(json.dumps(K, sort_keys=True).encode()).hexdigest()[:16]
    cd = os.path.join(CACHE, 'rows_Y1v2_%s_%s' % (D, k16)); kj = os.path.join(cd, 'KEY.json'); hit = False
    if os.path.exists(kj):
        meta = json.load(open(kj))
        if meta['key'] == K and all(sha16(os.path.join(cd, n)) == meta['pickles'][n] for n in ('Y1.pkl', 'FIRES.pkl')):
            for n in ('Y1.pkl', 'FIRES.pkl'):
                copy(os.path.join(cd, n), os.path.join(OUT, n))
            hit = True
            print('Y1v2 %s: FROM THE CACHE %s (made %s): key %s' % (D, cd, meta.get('made_utc'), json.dumps(K, sort_keys=True)), flush=True)
        else:
            print('Y1v2 %s: the cache %s does not check (key or sha16): computed again' % (D, cd), flush=True)
    if not hit:
        out, man = Y1.day(D, packs=PK); ty = time.time() - t0
        rd = RF.FireListReader(for_root=PT.FOR, packs=os.path.join(PK, 'fire_list_v1'))
        F = Y1.fires(rd, D); FP = Y1.positions(rd, D); fman = Y1.manifest(dict(rd.sources))
        save(OUT, 'Y1.pkl', (out, man)); save(OUT, 'FIRES.pkl', (F, FP, fman))
        h = hashlib.sha256((repr(sorted(out.items())) + man).encode()).hexdigest()[:16]
        ne = len(out.get('S16', [])); npp = len(out.get('S16.positions_off', []))
        print('Y1v2 %s: %d names, %d rows, engine fires %d (rows of S16 %d), positions %d (rows of S16.positions_off %d), day() %.1f s; rows hash %s' % (
            D, len(out), sum(len(v) for v in out.values()), len(F), ne, len(FP), npp, ty, h), flush=True)
        if not os.path.exists(cd):
            os.makedirs(cd)
            for n in ('Y1.pkl', 'FIRES.pkl'):
                copy(os.path.join(OUT, n), os.path.join(cd, n))
            with open(kj, 'x') as f:
                json.dump(dict(day=D, key=K, pickles={n: sha16(os.path.join(cd, n)) for n in ('Y1.pkl', 'FIRES.pkl')},
                               made_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), made_by=os.path.basename(__file__)), f, sort_keys=True, indent=1)
            print('CACHE %s: kept (key %s)' % (cd, k16), flush=True)
    for n in ('Y1.pkl', 'FIRES.pkl'):
        p = os.path.join(OUT, n); print('PICKLE %s %d bytes sha16 %s' % (n, os.path.getsize(p), sha16(p)), flush=True)
    print('PEAK RSS %.0f MB; ALL DONE %.1f s' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, time.time() - t0), flush=True)
