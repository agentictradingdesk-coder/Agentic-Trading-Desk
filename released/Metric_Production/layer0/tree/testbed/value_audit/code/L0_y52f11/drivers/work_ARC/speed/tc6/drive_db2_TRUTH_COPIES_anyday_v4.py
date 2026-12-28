# drive_db2_TRUTH_COPIES_anyday_v4.py (ARC for the JUDGE, 7 Oct 2026, PAPER F258; board spA, FOR ARC 11:41:29Z): EDITION 4 of
# work_ARC/im_ed/drivers/drive_db2_TRUTH_COPIES_anyday_v3.py (51e706643d870067) with ONE change: the copied producers' rows of D are read
# from the version's BUILT PARTS (<l0b root>/<D>/<P>.tsv.gz of COIN_C1, COIN_C1B, COIN_C2, COIN_C3, COIN_C5, COIN_C10; the root the builder
# passes as {ROOT}, as HEALTH 7 does), never from the three preps that rebuilt them (PREP_TCC1B, PREP_TCC1C3, PREP_TC4: they leave the
# register). Only the rows a fire of D asks for are kept: (setting, coin, minute start) of the minute producers, (setting, fid) of the fid
# producers (the fid word of the part's flags; COIN_C5 keyed 'E:'+fid, rule 7). A part row goes back to the day row TC.day() copies:
# value = its text ('' = None; the writer writes a text verbatim, so the copied text is the text written), known_at an integer, stale '1',
# empty_reason ('' = None), flags (the fid producers: the part's flags without the trailing fid word, which l0b_fire_form_v1.join put after
# them). The roster: C13's roster(D) through the loader, as TC.gather() computes it (and as rows_TCin_v2 pickled it). Every other step is
# edition 3's: the fire list by the reader, TC.day() twice (the same hash, else stop), the fid form check, write_day_file.
#   python3 drive_db2_TRUTH_COPIES_anyday_v4.py <D> <recorded T5 sha16 or -> <l0b read root ({ROOT})> <write root or ->
import gzip, hashlib, os, pickle, resource, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'


def part_rows(root, D, P, need, by_fid, fid_key, sha16):
    """{setting: [day row]} of P's built part of D, the rows in need only; a row asked twice: stop"""
    path = os.path.join(root, D, P + '.tsv.gz')
    if not os.path.exists(path):
        raise SystemExit('STOP: no built part %s' % path)
    names = {k[0] for k in need}; out = {n: [] for n in names}; seen = set(); n_all = 0; t0 = time.time()
    with gzip.open(path, 'rt') as f:
        banner = f.readline().rstrip('\n'); header = f.readline().rstrip('\n')
        if not banner.startswith('# era TARDIS; l0b builder ') or header != 'name\tcoin\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags':
            raise SystemExit('STOP: bad head %s' % path)
        for l in f:
            n_all += 1
            nm = l[:l.find('\t')]
            if nm not in names:
                continue
            r = l.rstrip('\n').split('\t')
            if by_fid:
                fl = [w for w in r[7].split(',') if w.startswith('fid=')]
                if len(fl) != 1:
                    continue                                       # a row of no engine fire (COIN_C5's other lists): never copied
                fid = fl[0][4:]; k = (nm, fid)
            else:
                k = (nm, r[1], int(r[2]))
            if k not in need:
                continue
            if k in seen:
                raise SystemExit('STOP: %s %r twice in %s' % (P, k, path))
            seen.add(k)
            value = None if r[3] == '' else r[3]; known = int(r[4]) if r[4] else None; stale = r[5] == '1'; reason = r[6] or None
            if by_fid:
                tail = 'fid=' + fid
                if r[7] == tail:
                    flags = ''
                elif r[7].endswith(',' + tail):
                    flags = r[7][:-len(tail) - 1]
                else:
                    raise SystemExit('STOP: %s flags %r: the fid word is not last' % (P, r[7]))
                out[nm].append((fid_key + fid, int(r[2]), value, known, stale, reason, flags))
            else:
                out[nm].append((r[1], int(r[2]), value, known, stale, reason, r[7]))
    print('PART %s %s sha16 %s: %d rows read, %d kept of %d asked (%.1f s) | %s' % (P, path, sha16(path), n_all, len(seen), len(need), time.time() - t0, banner), flush=True)
    return out


def main():
    D, T5_REC, RROOT, ROOT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]; ROOT = None if ROOT == '-' else ROOT
    T5_REC = None if T5_REC == '-' else T5_REC
    sys.path.insert(0, CODE)
    import prod_reader_fire_list_v1 as RF, prod_TRUTH_COPIES_v5 as TC, edition_loader_v1 as EL, paths_v1 as PT
    from l0b_write_v1 import write_day_file, sha16
    E0 = TC.E0
    if not os.path.isdir(os.path.join(RROOT, D)):
        raise SystemExit('STOP: no day folder %s under the l0b root %s' % (D, RROOT))
    print('edition %s@%s; reader %s@%s; VOLAT_PACKS %s; l0b read root %s' % (os.path.basename(TC.__file__), sha16(TC.__file__), os.path.basename(RF.__file__),
          sha16(RF.__file__), os.environ.get('VOLAT_PACKS'), RROOT), flush=True)
    t0 = time.time()
    rd = RF.FireListReader(); I = {'FIRES': rd.pack('engine', D), 'LIST': 'ENGINE'}
    C13 = EL.load('C13'); I['ROSTER'] = C13.roster(D, PT.FOR)
    print('ROSTER %s %s %d coins (%s@%s)' % (I['ROSTER'][0], I['ROSTER'][1], len(I['ROSTER'][2]), os.path.basename(C13.__file__), sha16(C13.__file__)), flush=True)
    F = E0.first_fires(D, I['FIRES'], I['ROSTER']); FA = E0.first_fires(D, I['FIRES'], I['ROSTER'], any_coin=True)
    on = {c for c, sym in I['ROSTER'][2]} if I['ROSTER'] else set(); d0 = E0.day_start_us(D)
    need = {p: set() for p in E0.BY_MINUTE + E0.BY_FID}
    for fl, anyc in ((F, False), (FA, True)):
        for M, f in fl.items():
            if anyc and f[3] not in on:
                continue
            t, fid, coin = f[0], f[2], f[3]
            for s in E0.SET:
                src, sid = s['input'], s['input_setting']
                if src in E0.BY_MINUTE:
                    need[src].add((sid, coin, t - (t - d0) % E0.MIN))
                elif src in E0.BY_FID:
                    need[src].add((sid, fid))
    for p in E0.BY_MINUTE + E0.BY_FID:
        I[p] = {D: (part_rows(RROOT, D, p, need[p], p in E0.BY_FID, E0.FID_KEY.get(p, ''), sha16), 'PART %s@%s\n' % (p, sha16(os.path.join(RROOT, D, p + '.tsv.gz'))))}
    ti = time.time() - t0
    t1 = time.time(); out, man = TC.day(D, inputs=I); s = time.time() - t1
    o2, m2 = TC.day(D, inputs=I)
    h = hashlib.sha256(repr(sorted(out.items())).encode()).hexdigest()[:16]; h2 = hashlib.sha256(repr(sorted(o2.items())).encode()).hexdigest()[:16]
    w = TC.l0b(D, out, I)
    same = all(len(w[n]) == len(out[n]) and all(a[:6] == b[:6] and a[6].startswith(((b[6] or '') + ',') if b[6] else 'fid=') for a, b in zip(w[n], out[n])) for n in out)
    k2 = {}
    for n, rr in w.items():
        for r in rr:
            kk = (n, r[0], r[1], r[6].split('fid=')[-1]); k2[kk] = k2.get(kk, 0) + 1
    print('FID FORM TRUTH_COPIES %s: edition 3\'s l0b() rows are day()\'s with fid=<the fire\'s fid> after the flags: %s; (name, coin, as_of_us, fid) repeated %d times' % (D, 'YES' if same else 'NO', sum(v - 1 for v in k2.values())), flush=True)
    if not same or any(v > 1 for v in k2.values()):
        raise SystemExit('STOP: the fid form')
    del o2, I
    if h != h2 or man != m2:
        raise SystemExit('STOP: day() twice differs: %s and %s' % (h, h2))
    rows = sum(len(v) for v in out.values()); coins = len(set(r[0] for v in out.values() for r in v))
    print('DAY TRUTH_COPIES %s: %d rows, %d names, %d coins, %d fire minutes, day() %.2f s on the inputs passed (reading the parts %.1f s); twice the same %s (the hash of rows holding value texts)' % (
          D, rows, len(out), coins, len(out.get('S01', [])), s, ti, h), flush=True)
    print('T5 TRUTH_COPIES %s: computed %s, recorded %s: %s' % (D, h, T5_REC, 'NO_T5' if T5_REC is None else ('EQUAL' if h == T5_REC else 'DIFFERENT')), flush=True)
    info = write_day_file(D, 'TRUTH_COPIES', os.path.join(CODE, 'prod_TRUTH_COPIES_v5.py'), w, seconds=round(s, 2), t5_hash=h, t5_recorded=T5_REC, root=ROOT)
    print(info, flush=True)
    print('PEAK RSS %.0f MB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20), flush=True)


if __name__ == '__main__':
    main()
