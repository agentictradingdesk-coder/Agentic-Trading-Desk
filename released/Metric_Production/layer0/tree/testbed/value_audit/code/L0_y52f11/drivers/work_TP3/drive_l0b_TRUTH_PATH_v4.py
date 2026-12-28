#!/usr/bin/env python3
# drive_l0b_TRUTH_PATH_v4.py (TP3, the JUDGE lane, 6 Oct 2026, board item p1, option A on the one clock). PAPER F258. EDITION 4 of
# TRUTH_PATH's l0b driver = edition 3 (work_TP3/drive_l0b_TRUTH_PATH_v3.py d41da3335e97c4fb, imported whole and checked by its sha16:
# exh_fids, expand, check_paths, wanted, a_form, file_items, scale_only, text_hash, REC, RULED_FIRES, PREV_T5, the packs and the run id)
# with producer edition 4 (code/prod_TRUTH_PATH_v4.py, registers/CARD_TRUTH_PATH_V5.md rule 14): the rows written are edition 4's l0b():
# every row at as_of_us = known_at_us = the first 5 s mark at or after the moment it is known, its own moment in AT:<us> right after its
# STEP. Changed, nothing else: (1) EDITION and the l0b() written: edition 4's; (2) after edition 3's A FORM check (edition 3's rows =
# edition 2's with each point at its known_at and AT), THE GRID FORM check before the write: edition 4's rows = edition 3's with as_of_us =
# known_at_us = the mark at or after edition 3's as_of_us (computed here apart from the producer) and AT:<that as_of_us> right after the
# STEP of ENTRY, FILLED and PATH, every other column the same; (3) readouts() of edition 4's form: a path's points at the mark of e + W,
# AT e + 60k s on M<k>; a row with no path point (ENTRY, FILLED, PATH) on a mark, known then, its AT at most 4.999999 s before it; (4) THE
# CLOCK line: every row's as_of_us on the grid, known_at_us = as_of_us, 0 <= as_of_us - AT < 5 s for every row with no path point.
# day() is unchanged, so the T5 digests stand (17 Sep 4f6094264f374dc1, 20 Jul b3a0e087d71daeed, 21 Jul 04f67715a7632e11); a different
# digest stops the job before any write. WORKERS 2.
# Usage (inside a runner job, from code/): python3 drive_l0b_TRUTH_PATH_v4.py <YYYYMMDD> <job id> <root or ->
import hashlib, os, sys, time
WORK = '${DATA_DRIVE}/judge_scratch/work_TP3'; sys.path.insert(0, os.path.join(os.environ['L0_HOME'], 'drivers', 'work_TP3'))   # L0_v3: data on the WDBLACK, code from the home (L0_HOME)
import drive_l0b_TRUTH_PATH_v3 as D3
CODE, SHARED, TP1, REC, RULED_FIRES, PREV_T5 = D3.CODE, D3.SHARED, D3.TP1, D3.REC, D3.RULED_FIRES, D3.PREV_T5
P_NAME = 'TRUTH_PATH'; EDITION = CODE + '/prod_TRUTH_PATH_v4.py'; WORKERS = 2
US = 1_000_000; TICK = 5 * US; OWN = ('ENTRY', 'FILLED', 'PATH')
WRAPS = (('drive_l0b_TRUTH_PATH_v3.py', D3.__file__, '4a69afb4dbfeb872'), ('prod_TRUTH_PATH_v4.py', EDITION, '9544f3f6109adf50'))
for _n, _p, _s in WRAPS:
    if hashlib.sha256(open(_p, 'rb').read()).hexdigest()[:16] != _s:
        raise SystemExit('STOP: %s is not the proven %s' % (_n, _s))


def mark(t):
    """the first 5 s mark at or after t, apart from the producer's grid()"""
    t = int(t)
    return t + (-t) % TICK


def grid_form(r3, r4):
    """edition 4's l0b rows against edition 3's (CARD_TRUTH_PATH_V5 rule 14): (as the rule says, rows given AT, rows compared, first
    difference)"""
    if sorted(r3) != sorted(r4):
        return False, 0, 0, 'names %s against %s' % (sorted(r4), sorted(r3))
    na = n = 0
    for name in sorted(r3):
        if len(r3[name]) != len(r4[name]):
            return False, na, n, '%s: %d rows against %d' % (name, len(r4[name]), len(r3[name]))
        for a, b in zip(r3[name], r4[name]):
            n += 1; f = a[6].split(','); st = f[1][5:] if len(f) > 1 and f[1].startswith('STEP:') else ''; g = mark(a[1])
            if a[3] != a[1]:
                return False, na, n, '%s: edition 3 row %r known at %r' % (name, tuple(a), a[3])
            if st in OWN:
                f = f[:2] + ['AT:%d' % a[1]] + f[2:]; na += 1
            want = (a[0], g, a[2], g, a[4], a[5], ','.join(f))
            if tuple(b) != want:
                return False, na, n, '%s: %r against %r' % (name, tuple(b), want)
    return True, na, n, ''


def readouts(TP, items, want):
    """the read-outs again from l0b rows only (name, coin, as_of_us, value, known_at_us, flags), edition 4's form (CARD_TRUTH_PATH_V5 rule
    14): (rows, paths seen, faults). Per path: every point at as_of_us = known_at_us = the mark of e + W, AT:<us> right after its STEP;
    the minute steps M0..MW once each with AT e + 60k s, in order; H0.. and L0.. in order; the close M<W>, the last H (max, AT e + tmax)
    and the last L (min, AT e + tmin) equal to the producer's read-outs. A row with no path point (ENTRY, FILLED, PATH): on a mark, known
    then, its AT at most 4.999999 s before it"""
    got = {}; n = 0; faults = []
    for name, coin, as_of, value, ka, flags in items:
        n += 1
        fs = flags.split(',')
        if len(fs) < 3 or not fs[0].startswith('FIRE:') or not fs[1].startswith('STEP:') or not fs[2].startswith('AT:'):
            faults.append('FLAGS %s %s %r' % (name, coin, flags)); continue
        k = (name, fs[0][5:]); w = want.get(k); step = fs[1][5:]; at = int(fs[2][3:]); a = int(as_of)
        if w is None:
            if step not in OWN or a % TICK or int(ka) != a or not (0 <= a - at < TICK):
                faults.append('ROW OF NO PATH %s %s %s: as_of %s known_at %s AT %s' % (k + (step, as_of, ka, at)))
            continue
        e, W = w[0], w[1]; s, j = step[0], int(step[1:])
        g = got.setdefault(k, {'M': -1, 'H': -1, 'L': -1, 'close': None, 'hi': None, 'lo': None, 'bad': 0})
        if int(ka) != mark(w[9]) or a != int(ka) or a != mark(e + W * TP.MIN):
            g['bad'] += 1; continue
        if j != g[s] + 1:
            g['bad'] += 1
        g[s] = j
        if s == 'M':
            if at != e + j * TP.MIN:
                g['bad'] += 1
            if j == W:
                g['close'] = value
        elif s == 'H':
            g['hi'] = (value, TP.secs(at - e))
        else:
            g['lo'] = (value, TP.secs(at - e))
    for k, w in want.items():
        g = got.get(k)
        if not g or g['bad'] or g['M'] != w[1] or g['close'] != w[2] or g['hi'] != (w[3], w[4]) or g['lo'] != (w[5], w[6]) \
                or g['H'] != w[7] - 1 or g['L'] != w[8] - 1:
            faults.append('READOUT %s %s: %r against %r' % (k[0], k[1], g, w))
    return n, len(got), faults


def clock(res):
    """THE CLOCK line: (rows, off the grid, known_at not as_of, without AT, ENTRY/FILLED/PATH rows whose as_of is not their AT's mark)"""
    n = off = kn = noat = far = 0
    for name in res:
        for r in res[name]:
            n += 1; f = r[6].split(','); off += int(r[1]) % TICK != 0; kn += r[3] != r[1]
            at = int(f[2][3:]) if len(f) > 2 and f[2].startswith('AT:') else None; noat += at is None
            if at is not None and f[1][5:] in OWN:
                far += int(r[1]) != mark(at)
    return n, off, kn, noat, far


def main():
    D, RUN, ROOT = sys.argv[1], sys.argv[2], sys.argv[3]; ROOT = None if ROOT == '-' else ROOT; rec = REC.get(D)
    import prod_TRUTH_PATH_v1 as TP, prove_TRUTH_PATH_v2 as PV, prod_TRUTH_PATH_v2 as TP2, prod_TRUTH_PATH_v3 as TP3, prod_TRUTH_PATH_v4 as TP4
    from l0b_write_v1 import write_day_file, _row
    flp = os.path.join(WORK, 'packs_%s_fire_list' % RUN)
    pk = {k: [os.path.join(SHARED, d)] + list(PV.PACKS[k]) + [os.path.join(TP1, 'packs_%s' % k), os.path.join(WORK, 'packs_%s_%s' % (RUN, k))] for k, d in (('BT', 'book_ticker_v2'), ('QU', 'quotes_v2'))}
    print('PACKS fire list %s; BT %s; QU %s; producer %s %s' % (flp, pk['BT'], pk['QU'], os.path.basename(TP4.__file__), WRAPS[1][2]), flush=True)
    t0 = time.time(); fires = TP.fire_rows('engine', D, packs=flp)
    out, man = TP.day(D, fires, packs=pk, workers=WORKERS); s1 = time.time() - t0; h = PV.digest(out)
    print('T5 RUN TRUTH_PATH %s engine list: %d fires, %d rows, %d names in %.1f s' % (D, len(fires['rows']), sum(len(v) for v in out.values()), len(out), s1), flush=True)
    print('T5 TRUTH_PATH %s: computed %s recorded %s: %s' % (D, h, rec, 'NO_T5' if not rec else ('EQUAL' if h == rec else 'DIFFERENT')), flush=True)
    if rec and h != rec:
        sys.exit('STOP: the T5 call is DIFFERENT from its recorded hash; nothing written')
    p2 = PREV_T5.get(D)
    print('T5 AGAINST THE EDITION 2 BUILD %s: computed %s, edition 2 built %s: %s' % (D, h, p2, 'NONE' if not p2 else ('EQUAL' if h == p2 else 'DIFFERENT')), flush=True)
    if p2 and h != p2:
        sys.exit('STOP: day() differs from the edition 2 build; nothing written')
    exh = D3.exh_fids(D, flp); fx = dict(fires, rows=[F for F in fires['rows'] if F['fid'] in exh])
    print('FIRES %s: %d EXHAUSTION fids in the engine pack, %d of them in the T5 list, ruled %s' % (D, len(exh), len(fx['rows']), RULED_FIRES.get(D)), flush=True)
    if len(exh) != RULED_FIRES.get(D) or len(fx['rows']) != len(exh):
        sys.exit('STOP: the EXHAUSTION fires are not the ruled count, or a fid is missing from the T5 list; nothing written')
    ix = {F['fid']: i for i, F in enumerate(fires['rows'])}
    sel = {n: [out[n][ix[F['fid']]] for F in fx['rows']] for n in out}; hs = PV.digest(sel)
    t0 = time.time(); ox, mx = TP.day(D, fx, packs=pk, workers=WORKERS); s2 = round(time.time() - t0, 1); hx = PV.digest(ox)
    print('EXHAUSTION %s: the call on the %d fires alone %d rows, %d names in %.1f s; its digest %s, the T5 rows of those fires %s: %s' % (
        D, len(fx['rows']), sum(len(v) for v in ox.values()), len(ox), s2, hx, hs, 'EQUAL' if hx == hs else 'DIFFERENT (the exact integers)'), flush=True)
    nd = nsc = 0; coins = {}; other = []
    for n in sorted(sel):
        for F, a, b in zip(fx['rows'], sel[n], ox[n]):
            if tuple(a[:2]) + tuple(a[3:]) != tuple(b[:2]) + tuple(b[3:]):
                other.append('STAMPS %s %s: %r against %r' % (n, F['fid'], a[:2] + a[3:], b[:2] + b[3:])); continue
            va, vb = a[2], b[2]
            if isinstance(va, TP.Path) or isinstance(vb, TP.Path):
                if isinstance(va, TP.Path) and isinstance(vb, TP.Path) and va.blob() == vb.blob():
                    continue
                nd += 1
                if D3.scale_only(TP, va, vb):
                    nsc += 1; coins[F['coin']] = coins.get(F['coin'], 0) + 1
                else:
                    other.append('PATH %s %s: not one path at two scales' % (n, F['fid']))
            elif repr(va) != repr(vb):
                other.append('VALUE %s %s: %r against %r' % (n, F['fid'], va, vb))
    print('INTEGERS %s: %d Paths differ between the two calls, %d of them one path at two price scales (coins %s), %d other differences' % (
        D, nd, nsc, sorted(coins.items()), len(other)), flush=True)
    for x in other[:20]:
        print(x)
    res = TP2.l0b(sel, fx['rows'])
    old = D3.expand(TP, sel, fx['rows'])
    same = sorted(old) == sorted(res) and all(len(old[n]) == len(res[n]) and all(a[:6] == b[:6] and a[6] == b[6] + ',fid=' + b[6].split(',')[0][5:] for a, b in zip(res[n], old[n])) for n in old)
    print('FID FORM %s: edition 2\'s l0b() rows are TP1\'s expand() rows with fid=<the FIRE tag\'s fid> after the flags: %s' % (D, 'YES' if same else 'NO'), flush=True)
    del old
    if not same:
        sys.exit('STOP: the fid form')
    r3 = TP3.l0b(sel, fx['rows']); ok3, mv3, n3, why3 = D3.a_form(res, r3)
    print('A FORM %s: edition 3\'s l0b() rows are edition 2\'s with each path point at its known_at_us and AT:<its own as_of_us> after its STEP, every other row the same: %s (%d points moved of %d rows)%s' % (D, 'YES' if ok3 else 'NO', mv3, n3, ('; first difference ' + why3) if why3 else ''), flush=True)
    if not ok3:
        sys.exit('STOP: the A form; nothing written')
    r4 = TP4.l0b(sel, fx['rows']); ok4, na4, n4, why4 = grid_form(r3, r4)
    print('GRID FORM %s: edition 4\'s l0b() rows are edition 3\'s with as_of_us = known_at_us = the first 5 s mark at or after it and AT:<it> after the STEP of ENTRY, FILLED and PATH, every other column the same: %s (%d rows given AT of %d rows)%s' % (D, 'YES' if ok4 else 'NO', na4, n4, ('; first difference ' + why4) if why4 else ''), flush=True)
    if not ok4:
        sys.exit('STOP: the grid form; nothing written')
    res = r4; r3 = None; res2 = TP4.l0b(ox, fx['rows'])
    ta, na = D3.text_hash(_row, res); tb, nb = D3.text_hash(_row, res2)
    print('WRITTEN FORM %s: the T5 rows give %d rows %s, the call on the fires alone %d rows %s: %s' % (D, na, ta, nb, tb, 'THE SAME TEXT' if (ta, na) == (tb, nb) else 'DIFFERENT'), flush=True)
    del res2
    if other or (ta, na) != (tb, nb):
        sys.exit('STOP: the two calls differ beyond the price scale, or in the written form; nothing written')
    ox = None
    cn, coff, ckn, cnoat, cfar = clock(res)
    print('CLOCK %s: %d rows; off the 5 s grid %d; known_at not as_of %d; without AT %d; ENTRY, FILLED or PATH not at the mark of its AT %d: %s' % (
        D, cn, coff, ckn, cnoat, cfar, 'ONE CLOCK' if not (coff or ckn or cnoat or cfar) else 'FAULT'), flush=True)
    if coff or ckn or cnoat or cfar:
        sys.exit('STOP: the clock; nothing written')
    reasons = {}
    for n in sel:
        for r in sel[n]:
            reasons[(n, r[5] or 'VALUE')] = reasons.get((n, r[5] or 'VALUE'), 0) + 1
    print('SETTINGS', sorted(reasons.items()), flush=True)
    t0 = time.time(); npth, nm, faults = D3.check_paths(TP, sel, fx['rows'])
    print('CHECK PATHS %s: %d valued paths, %d fade and ride pairs, %d faults (%.1f s)' % (D, npth, nm, len(faults), time.time() - t0), flush=True)
    nrow = sum(len(v) for v in res.values())
    print('ROWS %s: %d l0b rows from %d producer rows; per name %s' % (D, nrow, sum(len(v) for v in sel.values()),
          ', '.join('%s %d' % (n, len(res[n])) for n in sorted(res))), flush=True)
    want = D3.wanted(TP, sel, fx['rows'])
    t0 = time.time()
    n1, p1, f1 = readouts(TP, ((n, t[0], t[1], t[2], t[3], t[6]) for n in res for t in res[n]), want)
    print('CHECK ROWS %s (in memory): %d rows, %d of %d paths read out again, %d faults (%.1f s)' % (D, n1, p1, len(want), len(f1), time.time() - t0), flush=True)
    faults += f1
    th = hashlib.sha256()
    for n in sorted(res):
        for t in res[n]:
            th.update(repr((n,) + tuple(t)).encode())
    print('ROWS HASH %s: %s' % (D, th.hexdigest()[:16]), flush=True)
    if faults:
        for x in faults[:30]:
            print(x)
        sys.exit('STOP: %d faults in the checks; nothing written' % len(faults))
    fm = os.path.join(WORK, 'FIDMAP_TRUTH_PATH_%s_%s.tsv' % (D, RUN))
    with open(fm, 'x') as f:
        f.write('fid\tcoin\te_us\tside\n' + ''.join('%s\t%s\t%s\t%s\n' % (F['fid'], F['coin'], F['e'], F['side']) for F in fx['rows']))
    info = write_day_file(D, P_NAME, EDITION, res, seconds=s2, t5_hash=h, t5_recorded=rec, root=ROOT)
    print(info, flush=True)
    t0 = time.time(); n2, p2, f2 = readouts(TP, D3.file_items(info['file']), want)
    ok = not f2 and n2 == info['rows'] == nrow and p2 == len(want)
    print('READBACK %s: %d rows in the file (writer %d, expanded %d), %d of %d paths read out again, %d faults (%.1f s): %s' % (
        D, n2, info['rows'], nrow, p2, len(want), len(f2), time.time() - t0, 'PASS' if ok else 'FAIL'), flush=True)
    for x in f2[:30]:
        print(x)
    print('VERDICT %s %s %s rows %d file_sha16 %s text_sha16 %s' % (D, P_NAME, info['verdict'], info['rows'], info['file_sha16'], info['text_sha16']), flush=True)
    if not ok:
        sys.exit(3)


if __name__ == '__main__':
    main()
