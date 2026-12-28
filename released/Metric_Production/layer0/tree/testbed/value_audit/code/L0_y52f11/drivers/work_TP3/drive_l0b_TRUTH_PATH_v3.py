#!/usr/bin/env python3
# drive_l0b_TRUTH_PATH_v3.py (TP3, the JUDGE lane, 6 Oct 2026, board item p1, option A). PAPER F258. EDITION 3 of TRUTH_PATH's l0b driver =
# FID's drive_fid_TRUTH_PATH_v1.py (22e2e885e517912e, its text below) with producer edition 3 (code/prod_TRUTH_PATH_v3.py, registers/
# CARD_TRUTH_PATH_V4.md rule 14): the rows written are edition 3's l0b(): every path point at as_of_us = known_at_us = e + W, its own moment
# in AT:<us> right after its STEP; ENTRY, FILLED and an empty PATH as before. Changed, nothing else: (1) EDITION and the l0b() written:
# edition 3's; (2) THE A FORM check before the write: edition 3's rows = edition 2's l0b() rows with each path point's as_of_us moved to its
# known_at_us and AT:<edition 2's as_of_us> after its STEP, every other row the same (edition 2's rows are still checked against TP1's
# expand() first, as before); (3) readouts() reads a point's moment from AT and checks as_of = known_at = e + W on every point, in memory and
# in the file read back; (4) RULED_FIRES adds 20260721 100 (registers/RULED_FIRES_V2.tsv 38f741a3a12a2d28: the count DB2's
# drive_db2_ruled_v1.py sets) and PREV_T5 holds the T5 digests of the edition 2 builds (the parts' manifests: 17 Sep 4f6094264f374dc1,
# 20 Jul b3a0e087d71daeed, 21 Jul 04f67715a7632e11): day() is unchanged, so a different digest stops the job before any write; (5) WORKERS 2
# (the way of working, 6 Oct 2026: 2 workers unless the JUDGE says more; FID's T3 jobs used 1.6 to 1.9 cores of their 8). The packs, the run
# id, the root and the T5 against the recorded hash (17 Sep) as FID's: a missing pack is built in this folder's packs_<run>_<kind>.
# Usage (inside a runner job, from code/): python3 drive_l0b_TRUTH_PATH_v3.py <YYYYMMDD> <job id> <root or ->
# drive_fid_TRUTH_PATH_v1.py (FID, the JUDGE lane, 5 Oct 2026): TP1's drive_l0b_TRUTH_PATH_v2.py (e73fb6c79042e0c6) with edition 2
# (prod_TRUTH_PATH_v2: the fire id form, rule 17): the written rows by its l0b() in place of expand() (checked equal to expand()'s but the
# fid after the flags), the packs of this job's own run (TP1's read only before them), a run id and a root. Nothing else changed.
# drive_l0b_TRUTH_PATH_v2.py (TP1, the JUDGE lane, 5 Oct 2026). PAPER F258. Package P6, ruling 16 of 5 Oct 2026 (OWNER_RULINGS_20261005_RULED_V1
# 8efd890e7bcba100): TRUTH_PATH IN THE BUILT DAYS, one row per path point, in the l0b file form. One l0b day <D> of TRUTH_PATH
# (prod_TRUTH_PATH_v1.py c470cd10d20d1e55, card CARD_TRUTH_PATH_V1 95ca19edd6927cf4), written only through l0b_write_v1.write_day_file.
# 1. THE T5 CALL, exactly as its T5 ran it (job 5056: prove_TRUTH_PATH_v2.py --t3 --t5 --list engine --workers 8): fires =
#    TP.fire_rows('engine', D); out = TP.day(D, fires, packs=<the T5's folders>, workers=8); hashed the prover's way, PV.digest(out)
#    (every name, every row, a Path by its exact integers). Recorded: 20260917 4f6094264f374dc1 (EQUAL or DIFFERENT); 20260720 none (NO_T5).
# 2. THE FIRES (ruling 1 of 5 Oct): the engine's CUSUM EXHAUSTION triggers, neither bad nor repeated (17 Sep 213, 20 Jul 115: a count
#    that differs stops the job). The same call on those fires alone; its digest must equal the digest of the T5 rows of those fires.
# 3. THE ROWS (ruling 16), from step 2's rows, one l0b row per point, the fires in the list's order:
#    name          the producer's name (S01 .. S06, S01.quotes_off .. S05.quotes_off)
#    coin          the fire's coin (bare symbol, as the producer's fire rows give it)
#    as_of_us      (edition 3, CARD_TRUTH_PATH_V4 rule 14) a path point at its known_at, e + W, its own moment in AT:<us>: M<k> e + k x 60 s
#                  (k = 0 to W), H<j> e + hi_t[j], L<j> e + lo_t[j] (H0 and L0 at e); S01 e; S06 the producer's as_of (e for a trigger); an empty path e + W
#    value         a path point: its value in points net of fee, the card's written form (rule 11: 6 decimals, half away from zero, no
#                  trailing zeros), r6(P.v(q)); S01 the Decimal entry price (USDT, exact); S06 1; '' when empty
#    known_at_us   the producer's known_at of the setting, on every point of it: e + W for a path (hindsight: the path stands only once
#                  [e, e + W] is read whole, card rules 9 and 14), e for S01, the producer's for S06
#    stale, empty_reason  the producer's, of the setting (a valued path: 0 and ''; an empty one: one row, its reason)
#    flags         'FIRE:<fid>,STEP:<step>' (edition 3: ',AT:<us>' on a path point) then ',<the producer's flags>' when it gave any (BAD_INPUT:<COIN>, OFF_ROSTER:<COIN>, sorted),
#                  step one of M<k>, H<j>, L<j> (a path point), ENTRY (S01), FILLED (S06), PATH (an empty path: no point)
# 4. CHECKS before the write (a fault stops the job, nothing written): per valued path, W + 1 minute points at e + 60k s; the close
#    M<W> = readout('m'); the last H = readout('max') at e + readout('tmax'); the last L = readout('min') at e + readout('tmin');
#    H0 = L0 = M0 at e; new highs strictly later and strictly higher (exact), new lows strictly later and strictly lower; the ride
#    mirror on every minute point (S04 = -S02 - 2 fee, S05 = -S03 - 2 fee, exact; quotes alike); the expanded rows twice (from step 1's
#    selection and from step 2) the same text hash. AFTER the write: the file read back gives every path's read-outs again.
# Packs: the fire list in work_TP1/packs_fire_list (new, the WDBLACK); book_ticker and quotes from the shared packs_l0b, the T5's folders
#    (prove_TRUTH_PATH_v2.PACKS), then work_TP1/packs_BT, packs_QU last (a missing pack is built there only: the WDBLACK).
# EDITION 2 (09:2xZ): job 5979 with edition 1 stopped before any write: the call on the 213 fires alone hashed 47267b244a9417f9, the T5
#    rows of those fires e51681599d84b118. The digest hashes the exact integers, whose price scale is the largest of the days a coin job
#    reads (SOL: 2 decimals on 17 Sep, 3 on 18 Sep; job 5051 'two price scales [2, 3]'), and the days read follow the coin's fires in the
#    list. So edition 2 writes the T5 call's own rows of the EXHAUSTION fires (the proven call, EQUAL), and checks the call on those fires
#    alone against them in the WRITTEN form (every row through the writer's _row: the same text), every Path whose integers differ
#    named and shown to be the same values at another scale (10^k), anything else a fault that stops the job.
# Usage (inside a runner job, from code/): python3 drive_fid_TRUTH_PATH_v1.py <YYYYMMDD> <job id> <root or ->
import gzip, hashlib, os, sys, time
CODE = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code'
if not os.path.isdir(CODE):
    CODE = os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')
WORK = '${DATA_DRIVE}/judge_scratch/work_TP3'   # L0_v1: the data stays on the WDBLACK (this was the file's own folder)
SHARED = '${DATA_DRIVE}/judge_scratch/packs_l0b'
sys.path.insert(0, CODE)
P_NAME = 'TRUTH_PATH'; EDITION = CODE + '/prod_TRUTH_PATH_v3.py'; WORKERS = 2
TP1 = os.path.join(os.path.dirname(WORK), 'work_TP1')
REC = {'20260917': '4f6094264f374dc1'}
RULED_FIRES = {'20260917': 213, '20260720': 115, '20260721': 100}
PREV_T5 = {'20260917': '4f6094264f374dc1', '20260720': 'b3a0e087d71daeed', '20260721': '04f67715a7632e11'}
CUSUM = ('CUSUM', 'CUSUM_W30', 'CUSUM_W40')


def exh_fids(D, packs):
    """the fids of D's engine rows of a CUSUM type and mode EXHAUSTION, neither bad nor repeated (ruling 1)"""
    import paths_v1 as PT
    import prod_reader_fire_list_v1 as FL
    pk = FL.FireListReader(for_root=PT.FOR, packs=packs).pack('engine', D)
    tt, md = pk['meta']['trigger_types'], pk['meta']['modes']
    return set(str(pk['fid'][i]) for i in range(len(pk['t']))
               if not pk['bad'][i] and not pk['dup'][i] and tt[pk['trigger_type'][i]] in CUSUM and md[pk['mode'][i]] == 'EXHAUSTION')


def fl(fid, step, pf):
    return 'FIRE:%s,STEP:%s%s' % (fid, step, (',' + pf) if pf else '')


def expand(TP, out, fires):
    """step 3: {name: [l0b row]} from the producer's rows (one per fire, in the list's order)"""
    res = {}
    for n in sorted(out):
        rows = out[n]
        if len(rows) != len(fires):
            raise SystemExit('ROWS %s: %d rows for %d fires' % (n, len(rows), len(fires)))
        o = res[n] = []; base = n.split('.')[0]
        for F, r in zip(fires, rows):
            if len(r) != 7 or str(r[0]) != str(F['fid']):
                raise SystemExit('KEY %s: row %r is not of fire %s' % (n, r[:2], F['fid']))
            fid, as_of, v, ka, st, rs, pf = r; c = F['coin']; pf = pf or ''
            if v is None:
                o.append((c, as_of, None, ka, st, rs, fl(fid, 'ENTRY' if base == 'S01' else ('FILLED' if base == 'S06' else 'PATH'), pf)))
            elif isinstance(v, TP.Path):
                e = v.e
                if e != F['e'] or as_of != e + v.W * TP.MIN or ka != as_of or st or rs:
                    raise SystemExit('STAMP %s %s: %r' % (n, fid, (as_of, ka, st, rs)))
                for k in range(v.W + 1):
                    o.append((c, e + k * TP.MIN, TP.r6(v.v(v.closes[k])), ka, False, None, fl(fid, 'M%d' % k, pf)))
                for j in range(len(v.hi_t)):
                    o.append((c, e + int(v.hi_t[j]), TP.r6(v.v(v.hi_q[j])), ka, False, None, fl(fid, 'H%d' % j, pf)))
                for j in range(len(v.lo_t)):
                    o.append((c, e + int(v.lo_t[j]), TP.r6(v.v(v.lo_q[j])), ka, False, None, fl(fid, 'L%d' % j, pf)))
            else:
                if rs:
                    raise SystemExit('VALUE AND REASON %s %s' % (n, fid))
                o.append((c, as_of, v, ka, st, None, fl(fid, 'ENTRY' if base == 'S01' else 'FILLED', pf)))
    return res


def check_paths(TP, out, fires):
    """step 4 on the Path objects: (paths, mirrors, faults): new highs strictly later and higher, new lows strictly later and lower
    (exact integers), both from the entry at 0, inside the window; W + 1 minute values; the ride the fade's mirror (exact)"""
    import numpy as np
    faults = []; npth = nm = 0
    for n in sorted(out):
        for F, r in zip(fires, out[n]):
            P = r[2]
            if not isinstance(P, TP.Path):
                continue
            npth += 1
            ht, lt = np.asarray(P.hi_t, np.int64), np.asarray(P.lo_t, np.int64)
            hv, lv = np.asarray(P.hi_q, np.int64) * P.sign, np.asarray(P.lo_q, np.int64) * P.sign
            ok = (len(P.closes) == P.W + 1 and len(ht) >= 1 and len(lt) >= 1 and ht[0] == 0 and lt[0] == 0
                  and int(P.hi_q[0]) == P.q0 == int(P.lo_q[0]) == int(P.closes[0])
                  and bool(np.all(np.diff(ht) > 0)) and bool(np.all(np.diff(lt) > 0))
                  and bool(np.all(np.diff(hv) > 0)) and bool(np.all(np.diff(lv) < 0))
                  and int(ht[-1]) <= P.W * TP.MIN and int(lt[-1]) <= P.W * TP.MIN
                  and P.v(P.hi_q[-1]) >= max(P.v(q) for q in P.closes) and P.v(P.lo_q[-1]) <= min(P.v(q) for q in P.closes))
            if not ok:
                faults.append('PATH %s %s' % (n, F['fid']))
    for a, b in (('S02', 'S04'), ('S03', 'S05')):
        for sfx in ('', '.quotes_off'):
            for F, ra, rb in zip(fires, out[a + sfx], out[b + sfx]):
                Pa, Pb = ra[2], rb[2]
                if isinstance(Pa, TP.Path) != isinstance(Pb, TP.Path) or (Pa is None and (ra[5], ra[4]) != (rb[5], rb[4])):
                    faults.append('MIRROR %s%s %s: the fade and the ride disagree on empty' % (a, sfx, F['fid'])); continue
                if not isinstance(Pa, TP.Path):
                    continue
                nm += 1
                if Pa.sign != -Pb.sign or Pa.q0 != Pb.q0 or list(Pa.closes) != list(Pb.closes) or any(Pb.v(q) != -Pa.v(q) - 2 * Pa.fee for q in Pa.closes):
                    faults.append('MIRROR %s%s %s' % (a, sfx, F['fid']))
    return npth, nm, faults


def wanted(TP, out, fires):
    """per (name, fid) of a valued path: e, W and the producer's read-outs (close, max, tmax, min, tmin) and the record counts"""
    w = {}
    for n in out:
        for F, r in zip(fires, out[n]):
            P = r[2]
            if isinstance(P, TP.Path):
                w[(n, str(F['fid']))] = (P.e, P.W, P.readout('m'), P.readout('max'), P.readout('tmax'), P.readout('min'),
                                        P.readout('tmin'), len(P.hi_t), len(P.lo_t), r[3])
    return w


def readouts(TP, items, want):
    """the read-outs again from l0b rows only (name, coin, as_of_us, value, known_at_us, flags), edition 3's form (CARD_TRUTH_PATH_V4 rule
    14): (rows, paths seen, faults). Per path: every point at as_of_us = known_at_us = e + W with AT:<us> right after its STEP; the minute
    steps M0..MW once each with AT e + 60k s, in order; H0.. and L0.. in order; the close M<W>, the last H (max, AT e + tmax) and the last
    L (min, AT e + tmin) equal to the producer's read-outs; a row with no path holds no point and no AT"""
    got = {}; n = 0; faults = []
    for name, coin, as_of, value, ka, flags in items:
        n += 1
        fs = flags.split(',')
        if len(fs) < 2 or not fs[0].startswith('FIRE:') or not fs[1].startswith('STEP:'):
            faults.append('FLAGS %s %s %r' % (name, coin, flags)); continue
        k = (name, fs[0][5:]); w = want.get(k); step = fs[1][5:]
        at = int(fs[2][3:]) if len(fs) > 2 and fs[2].startswith('AT:') else None
        if w is None:
            if step[:1] in ('M', 'H', 'L') or at is not None:
                faults.append('POINT OF NO PATH %s %s' % k)
            continue
        e, W = w[0], w[1]; a = int(as_of); s, j = step[0], int(step[1:])
        g = got.setdefault(k, {'M': -1, 'H': -1, 'L': -1, 'close': None, 'hi': None, 'lo': None, 'bad': 0})
        if int(ka) != w[9] or a != int(ka) or a != e + W * TP.MIN or at is None:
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


def a_form(r2, r3):
    """edition 3's l0b rows against edition 2's (CARD_TRUTH_PATH_V4 rule 14): (as the rule says, points moved, rows compared, the first
    difference)"""
    if sorted(r2) != sorted(r3):
        return False, 0, 0, 'names %s against %s' % (sorted(r3), sorted(r2))
    mv = n = 0
    for name in sorted(r2):
        if len(r2[name]) != len(r3[name]):
            return False, mv, n, '%s: %d rows against %d' % (name, len(r3[name]), len(r2[name]))
        for a, b in zip(r2[name], r3[name]):
            n += 1; f = a[6].split(','); st = f[1][5:] if len(f) > 1 and f[1].startswith('STEP:') else ''
            if st[:1] in ('M', 'H', 'L') and st[1:].isdigit():
                want = (a[0], a[3], a[2], a[3], a[4], a[5], ','.join(f[:2] + ['AT:%d' % a[1]] + f[2:])); mv += 1
            else:
                want = tuple(a)
            if tuple(b) != want:
                return False, mv, n, '%s: %r against %r' % (name, tuple(b), want)
    return True, mv, n, ''


def file_items(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        f.readline(); f.readline()
        for line in f:
            t = line.rstrip('\n').split('\t')
            yield t[0], t[1], t[2], t[3], t[4], t[7]



def scale_only(TP, a, b):
    """True when two Paths are one path at two price scales: the same e, W, sign, fee and moments, every integer of one 10^k times
    the other's (k > 0): the same exact values in points"""
    if not (isinstance(a, TP.Path) and isinstance(b, TP.Path)) or (a.e, a.W, a.sign, a.fee) != (b.e, b.W, b.sign, b.fee):
        return False
    if [int(x) for x in a.hi_t] != [int(x) for x in b.hi_t] or [int(x) for x in a.lo_t] != [int(x) for x in b.lo_t]:
        return False
    big, small = (a, b) if a.q0 >= b.q0 else (b, a)
    if small.q0 <= 0 or big.q0 % small.q0:
        return False
    f = big.q0 // small.q0
    if f == 1 or f != 10 ** (len(str(f)) - 1):
        return False
    return all([int(x) for x in p] == [int(y) * f for y in q] for p, q in ((big.closes, small.closes), (big.hi_q, small.hi_q), (big.lo_q, small.lo_q)))


def text_hash(_row, res):
    h = hashlib.sha256(); n = 0
    for name in sorted(res):
        for r in res[name]:
            h.update(('\t'.join(_row(name, r)) + '\n').encode('utf-8')); n += 1
    return h.hexdigest()[:16], n


def main():
    D, RUN, ROOT = sys.argv[1], sys.argv[2], sys.argv[3]; ROOT = None if ROOT == '-' else ROOT; rec = REC.get(D)
    import prod_TRUTH_PATH_v1 as TP, prove_TRUTH_PATH_v2 as PV, prod_TRUTH_PATH_v2 as TP2, prod_TRUTH_PATH_v3 as TP3
    from l0b_write_v1 import write_day_file, _row
    flp = os.path.join(WORK, 'packs_%s_fire_list' % RUN)
    pk = {k: [os.path.join(SHARED, d)] + list(PV.PACKS[k]) + [os.path.join(TP1, 'packs_%s' % k), os.path.join(WORK, 'packs_%s_%s' % (RUN, k))] for k, d in (('BT', 'book_ticker_v2'), ('QU', 'quotes_v2'))}
    print('PACKS fire list %s; BT %s; QU %s' % (flp, pk['BT'], pk['QU']), flush=True)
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
    exh = exh_fids(D, flp); fx = dict(fires, rows=[F for F in fires['rows'] if F['fid'] in exh])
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
                if scale_only(TP, va, vb):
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
    old = expand(TP, sel, fx['rows'])
    same = sorted(old) == sorted(res) and all(len(old[n]) == len(res[n]) and all(a[:6] == b[:6] and a[6] == b[6] + ',fid=' + b[6].split(',')[0][5:] for a, b in zip(res[n], old[n])) for n in old)
    print('FID FORM %s: edition 2\'s l0b() rows are TP1\'s expand() rows with fid=<the FIRE tag\'s fid> after the flags: %s' % (D, 'YES' if same else 'NO'), flush=True)
    del old
    if not same:
        sys.exit('STOP: the fid form')
    r3 = TP3.l0b(sel, fx['rows']); ok3, mv3, n3, why3 = a_form(res, r3)
    print('A FORM %s: edition 3\'s l0b() rows are edition 2\'s with each path point at its known_at_us and AT:<its own as_of_us> after its STEP, every other row the same: %s (%d points moved of %d rows)%s' % (D, 'YES' if ok3 else 'NO', mv3, n3, ('; first difference ' + why3) if why3 else ''), flush=True)
    if not ok3:
        sys.exit('STOP: the A form; nothing written')
    res = r3; res2 = TP3.l0b(ox, fx['rows']); r3 = None
    ta, na = text_hash(_row, res); tb, nb = text_hash(_row, res2)
    print('WRITTEN FORM %s: the T5 rows give %d rows %s, the call on the fires alone %d rows %s: %s' % (D, na, ta, nb, tb, 'THE SAME TEXT' if (ta, na) == (tb, nb) else 'DIFFERENT'), flush=True)
    del res2
    if other or (ta, na) != (tb, nb):
        sys.exit('STOP: the two calls differ beyond the price scale, or in the written form; nothing written')
    ox = None
    reasons = {}
    for n in sel:
        for r in sel[n]:
            reasons[(n, r[5] or 'VALUE')] = reasons.get((n, r[5] or 'VALUE'), 0) + 1
    print('SETTINGS', sorted(reasons.items()), flush=True)
    t0 = time.time(); npth, nm, faults = check_paths(TP, sel, fx['rows'])
    print('CHECK PATHS %s: %d valued paths, %d fade and ride pairs, %d faults (%.1f s)' % (D, npth, nm, len(faults), time.time() - t0), flush=True)
    nrow = sum(len(v) for v in res.values())
    print('ROWS %s: %d l0b rows from %d producer rows; per name %s' % (D, nrow, sum(len(v) for v in sel.values()),
          ', '.join('%s %d' % (n, len(res[n])) for n in sorted(res))), flush=True)
    want = wanted(TP, sel, fx['rows'])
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
    t0 = time.time(); n2, p2, f2 = readouts(TP, file_items(info['file']), want)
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
