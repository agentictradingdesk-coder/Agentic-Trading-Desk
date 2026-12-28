"""L-T1 THE CODE TIE (V3 716edd7f s7 L-T1, s2 'CODE TIE', s5; [L 2, S 3, Q 3], [Q2 S]). V2: BUILT = the producers' own code on the
planted rows (PRICE bins_3s_v2 c835e40a; A1 prod_A1_v3 98349a4f day(), expect_v1), reference fires = SCOUT's code on those arrays;
values compared at lab_days' types (LAB1 12:29:40Z), never by repr. WHAT IT PROVES: the live engine, replayed on
the SAME rows the build read (adapter (a)), gives byte-equal values and the same fires as the cards' own code: one definition.
PLANTED: coins X and Y, 20 Oct 18:00Z to 21 Oct 06:00Z (12 h: A01's 6 h ring fills), trades with price runs (C0), liquidation bursts
(A01, A02 both settings). BUILT = the producers' code on all rows; REFERENCE FIRES = the cards' code on the built values: A01/A02 by SCOUT's
a01_onset_v2 / a02_climax_v3 when LIVELAYER_SCOUT_ALARMS is set (else TEST2's oracle Alarms, proven equal to them by test_oracle_v1),
C0 by c22 driver.run (LIVELAYER_C22). The replay feeds rows by key time in 60 s chunks.
PASS: every value of 21 Oct equal by bytes AND every fire of 21 Oct equal on (alarm, setting, coin, side, as_of), per alarm and setting.
MUTANTS: value_ulp (one A1 value off by 1 ulp), a02_tag_swap (A02's tags swapped), c0_grid_start (C0's sweep grid from the start time,
not the midnight).
REAL (V5, 22 Oct 15:40Z, LAB1 ruling 15:30:27Z (a): reads D+1's first cells of the live root (they answer D 23:59:55); without D+1: NOT_READY, never PASS; prints the live part sha16s by BUILD1's seal_v4 definition) (V4, 22 Oct 15:20Z: also prints each root's o = t_k - as_of in the first, last and all columns, and whether D+1 is in the root) (V3, 22 Oct 14:40Z: names the cells only one root holds or that differ: count, as_of times, first 3) (V2, LAB1 13:28:13Z ruling (1)): python3 test_LT1_code_tie.py --real <lab_days> <replay root> <ref dir> 20261021 <lab3 code> [warm|cold]
  PRICE bins by bytes; A1 joined on (code, coin, as_of) on value, empty_reason, stale; fires from ALARM_LIVE (Days.rows) vs tests/ref."""
import collections, datetime, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import lt_common_v2 as LC, planted_v2 as P, oracle_v2 as O, expect_v1 as X

T0 = P.D20 + (18 * 3600 + 1) * P.US; T1 = P.D21 + 6 * 3600 * P.US
SCOUT = os.environ.get('LIVELAYER_SCOUT_ALARMS', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/RESEARCH/tools/alarms')


def case():
    out = {}
    for i, c in enumerate(('X', 'Y')):
        tr = P.trades(c, T0, T1, 21 + i, rate=2.0, runs=((P.D21 + (1 + i) * 3600 * P.US, 150, 0.012), (P.D21 + (3 + i) * 3600 * P.US, 120, -0.011)),
                      id0=1 + i * 10 ** 7)
        b = [(P.D21 + (h * 3600 + 300 * i) * P.US, 'SELL' if (h + i) % 2 else 'BUY', P.burst(40000 + 7000 * h, quiet_steps=10, tail=[0, 0, 300]))
             for h in (1, 2, 4)]
        b.append((P.D21 + (5 * 3600 + 100) * P.US, 'SELL', P.burst(90000, grow=(0.1, 0.3, 0.6, 1.0, 1.0, 0.8), quiet_steps=4, tail=[0, 0, 0, 0, 0, 0, 0, 0])))
        lq = P.liqs(c, T0, T1, 31 + i, bursts=b)
        out[c] = (tr, lq)
    return out


def replay(e, rows_by_stream, t0, t1, chunk_us=60 * P.US):
    """adapter (a): the rows the build read, fed by key time in chunks, every row visible (watermark = the chunk's end)"""
    key = {'trade': 't_ex_us', 'liq': 't_recv_us'}
    srt = {s: sorted(v, key=lambda r: r[key[s]]) for s, v in rows_by_stream.items()}; ptr = {s: 0 for s in srt}
    now = t0
    while now <= t1:
        for s, rr in srt.items():
            i = j = ptr[s]
            while j < len(rr) and rr[j][key[s]] < now:
                j += 1
            e.feed(s, rr[i:j], now); ptr[s] = j
        e.advance(now); now += chunk_us
    return e


def built_and_ref(data):
    """BUILT values and REFERENCE fires from the producers' and the cards' own code"""
    trs = [r for c in data for r in data[c][0]]; lqs = [r for c in data for r in data[c][1]]
    px = X.price_bins(trs); arr, ex = X.a1_arrays(lqs, trs, list(data), T0, T1); ref = set()
    for c in data:
        k0, xl, xs = arr[c]
        for a, tag, side, k, ka in X.ref_fires(k0, xl, xs):
            ref.add((a, tag, c, side, k * O.A1_US))
        if LC.c22_ok():
            sys.path.insert(0, LC.C22); from cusum import driver as DRV, signed as SG
            cl = [px[key] for key in sorted(k for k in px if k[0] == c)]
            t0m = (T0 // O.DAY_US) * O.DAY_US / 1e6
            for t, side, *_ in DRV.run([x[0] / 1e6 for x in cl], [x[1] for x in cl], SG.VARIANT, dict(SG.ALARM), t0=t0m, t1=T1 / 1e6):
                ref.add(('C0', 'ALARM', c, 1 if side == 'LONG' else -1, int(round(t * 1e6))))
    return px, ex, {f for f in ref if f[4] >= P.D21}, True


def check(make, label):
    data = case()
    e = make(dict(coins=['X', 'Y'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}, c22=LC.C22 if LC.c22_ok() else None, c0_mode='tl'))
    replay(e, {'trade': [r for c in data for r in data[c][0]], 'liq': [r for c in data for r in data[c][1]]}, T0, T1 + 60 * P.US)
    px, ex, ref, scout = built_and_ref(data)
    n = eq = 0
    for v in e.values():
        if not (P.D21 <= v['as_of_us'] < T1):
            continue
        n += 1
        if v['code'] == 'PRICE':
            eq += X.same_price(v['v'], px.get((v['coin'], v['k'])))
        else:
            w = ex[(v['code'], v['coin'], v['k'])]; eq += X.same(v['v'], w[0]) and v.get('reason') == w[1]
    got = {(f['alarm'], f['setting'], f['coin'], f['side'], f['as_of_us']) for f in e.fires() if P.D21 <= f['as_of_us'] < T1}
    per = {}
    for a in sorted({x[:2] for x in ref | got}):
        r = {x for x in ref if x[:2] == a}; g = {x for x in got if x[:2] == a}; per['%s %s' % a] = (len(r & g), len(r), len(g))
    fires_ok = got == ref and all(k in per for k in ('A01 card', 'A02 main_G2_Q30', 'A02 card_G3_Q15')) and (not LC.c22_ok() or 'C0 ALARM' in per)
    txt = 'values equal %d of %d; fires %s (ref by %s%s)' % (eq, n, ', '.join('%s %d/%d/%d' % (k, *v) for k, v in per.items()),
                                                             'SCOUT code' if scout else 'oracle', ', c22' if LC.c22_ok() else ', NO c22: C0 not tested')
    return eq == n and n > 10000 and fires_ok, txt


def real(argv):
    """the CODE TIE on a real day (V2, LAB1 ruling (1) 13:28:13Z, K1.1, Q2): built lab_days vs the engine's REPLAY root (sealed by lab3.write),
    both read through lab3.days purpose 'check'.
      PRICE: every BIN field by bytes (a bin has no known_at).
      A1:    each root's cells mapped to the step they answer (as_of = t_k - o); built and live JOINED on (code, coin, as_of) and compared
             on value (float, empty = NaN), empty_reason and stale (the reason text with its ';STALE'), never by a point-in-time read
             (live known_at = compute time, Q2); a coin the BUILT part does not list is named ABSENT_IN_BUILD, never a pass.
      FIRES: the live ALARM_LIVE part's FIRE.<alarm>.<setting>.side rows (Days.rows: as_of, value = side) vs the reference files of
             tests/ref (A01/A02 rows of the day; C0 the WARM list by default, ruling (1) 11:40:41Z), on (alarm, setting, coin, side, as_of).
    """
    built, live, refdir, day, lab3 = argv[:5]; c0tag = argv[5] if len(argv) > 5 else 'warm'
    if not os.path.isdir(os.path.join(live, 'day=%s' % day)):
        print('L-T1 REAL NOT_READY: no replay day %s in %s' % (day, live)); return False
    sys.path.insert(0, lab3); from lab3 import days as LD, bins as LB
    B = LD.Days(built, 'check'); L = LD.Days(live, 'check'); coins = list(B.index(day, 'PRICE')['coins'])
    d0 = int(datetime.datetime.strptime(day, '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * 1_000_000
    bad = []; n = 0
    ob, ab = LB.read_bins(B, day, coins); ol, al = LB.read_bins(L, day, coins)
    for f in LB.FIELDS:
        n += 1
        if ob.tobytes() != ol.tobytes() or ab[f].tobytes() != al[f].tobytes():
            bad.append('PRICE.%s' % f)

    osum = {}

    d1s = (datetime.datetime.strptime(day, '%Y%m%d') + datetime.timedelta(days=1)).strftime('%Y%m%d'); d1 = d0 + 86400 * 1_000_000
    next_live = os.path.isdir(os.path.join(live, 'day=%s' % d1s))

    def part_sha16(dirpath):
        """BUILD1's definition (15:32:24Z, seal_v4.part_sha16), written here independently: sha256 over the part's value files in
        sorted os.walk order, each as relative path + NUL + its content sha256 (bytes), index.json left out; first 16 hex"""
        import hashlib
        h = hashlib.sha256()
        for dp, dn, fs in sorted(os.walk(dirpath)):
            for f in sorted(fs):
                if f == 'index.json':
                    continue
                p = os.path.join(dp, f)
                h.update(os.path.relpath(p, dirpath).encode() + b'\0'); h.update(hashlib.sha256(open(p, 'rb').read()).digest())
        return h.hexdigest()[:16]
    dd = os.path.join(live, 'day=%s' % day)
    print('  L-T1 REAL live part sha16s (BUILD1 seal_v4 definition) %s: %s' % (day, ', '.join(
        '%s %s' % (p, part_sha16(os.path.join(dd, p))) for p in sorted(os.listdir(dd)) if os.path.isdir(os.path.join(dd, p)))))

    def cells(R, code, dy=None):
        dy = dy or day; dz = int(datetime.datetime.strptime(dy, '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * 1_000_000
        v = R.read(code, 'v', [dy], coins)[0]; e = R.read(code, 'e', [dy], coins)[0]; o = R.read(code, 'o', [dy], coins)[0]
        rs = R.reasons(code, dy); out = {}
        if dy != day:                                              # D+1: only its cells that answer a step of D (LAB1 15:30:27Z (a))
            for i, c in enumerate(coins):
                m = {}
                for kk in range(v.shape[1]):
                    if int(o[i, kk]) < 0:
                        continue
                    as_of = dz + kk * 5_000_000 - int(o[i, kk])
                    if as_of >= dz:
                        break
                    m[as_of] = (float(v[i, kk]), rs[int(e[i, kk])] if int(e[i, kk]) < len(rs) else '?')
                out[c] = m
            return out
        osum[(R.root, code)] = (collections.Counter(int(x) for x in o[:, 0] if int(x) >= 0).most_common(2),
                                collections.Counter(int(x) for x in o[:, -1] if int(x) >= 0).most_common(2),
                                collections.Counter(int(x) for x in o.ravel() if int(x) >= 0).most_common(2))
        for i, c in enumerate(coins):
            if all(int(x) == 255 for x in e[i]):
                out[c] = None; continue
            m = {}
            for kk in range(v.shape[1]):
                if int(o[i, kk]) < 0:
                    continue
                as_of = dz + kk * 5_000_000 - int(o[i, kk]); why = rs[int(e[i, kk])] if int(e[i, kk]) < len(rs) else '?'
                m[as_of] = (float(v[i, kk]), why)
            out[c] = m
        return out
    absent = []; joined = eq = only_b = only_l = 0; sb = []; sl = []; sd = []
    for code in ('A1.S01', 'A1.S02'):
        cb, cl = cells(B, code), cells(L, code)
        if next_live:
            for c, m in cells(L, code, d1s).items():
                if cl.get(c) is not None:
                    cl[c].update(m)
        for c in coins:
            if cb[c] is None:
                absent.append('%s %s' % (code, c)); continue
            lm = cl.get(c) or {}
            for a_, (bv, bw) in cb[c].items():
                if a_ < d0:
                    continue
                if a_ not in lm:
                    only_b += 1; sb.append((a_, code, c)); continue
                lv, lw = lm[a_]; joined += 1; same = ((bv != bv and lv != lv) or bv == lv) and bw == lw
                eq += same
                if not same:
                    sd.append((a_, code, c, bv, bw, lv, lw))
            for a_ in lm:
                if a_ >= d0 and a_ not in cb[c]:
                    only_l += 1; sl.append((a_, code, c))
    n += 1
    if joined == 0 or eq != joined or only_b or only_l:
        bad.append('A1 joined %d equal %d only_built %d only_live %d' % (joined, eq, only_b, only_l))

    def load(p):
        L_ = open(p).read().splitlines(); h = L_[0].split('\t'); return [dict(zip(h, l.split('\t'))) for l in L_[1:] if l]
    ref = set()
    for r in load(os.path.join(refdir, 'REF_FIRES_A01_A02_20261021_20251104.tsv')):
        if r['day'] == day:
            ref.add((r['alarm'], r['setting'], r['coin'], int(r['side']), int(r['t_known']) * 1_000_000))
    for r in load(os.path.join(refdir, 'REF_FIRES_C0_%s.tsv' % day)):
        if r['setting'].startswith('ALARM_%s' % c0tag):
            ref.add(('C0', 'ALARM', r['coin'], int(r['side']), int(r['t_us'])))
    got = set(); pt = 'ALARM_LIVE'
    for code in [k for k in L.index(day, pt)['readings'] if k.startswith('FIRE.') and k.endswith('.side')]:
        _, alarm, setting = code.split('.')[:3]
        setting = 'ALARM' if alarm == 'C0' else setting
        for c, col in L.rows(code, day, coins).items():
            if col is None:
                continue
            for a_, bits in zip(col['as_of_us'], col['value_bits']):
                side = int(np.array([bits], '<u8').view('<f8')[0])
                got.add((alarm, setting, c, side, int(a_)))
    ok = not bad and got == ref
    last = d1 - 5_000_000
    not_ready = (not ok and not next_live and only_l == 0 and only_b > 0 and all(x[0] == last for x in sb) and eq == joined
                 and not [b for b in bad if not b.startswith('A1 joined')] and got == ref)
    if not_ready:
        print('L-T1 REAL NOT_READY %s: the %d cells of the last step %s are answered in D+1 column 0 (live o = 5 s, Q2); day=%s is not in %s: '
              'the replay must seal it (LAB1 15:30:27Z (a)); all else equal: PRICE %d of %d, A1 %d of %d, fires %d of %d' % (
              day, only_b, '23:59:55', d1s, live, len(LB.FIELDS), len(LB.FIELDS), eq, joined, len(ref & got), len(ref)))
        return False
    for (root, code), (f, l, a) in sorted(osum.items()):
        print('  L-T1 REAL o (t_k - as_of, us) %s %s: first column %s, last column %s, all %s; next day in root: %s' % (
            os.path.basename(root.rstrip('/')), code, f, l, a, os.path.isdir(os.path.join(root, 'day=%s' % (
                datetime.datetime.strptime(day, '%Y%m%d') + datetime.timedelta(days=1)).strftime('%Y%m%d')))))
    hms = lambda t: datetime.datetime.fromtimestamp(t / 1e6, datetime.timezone.utc).strftime('%d %H:%M:%S')
    for name, xs in (('ONLY_BUILT', sb), ('ONLY_LIVE', sl), ('DIFFERENT', sd)):
        if xs:
            ts = collections.Counter(hms(x[0]) for x in xs)
            print('  L-T1 REAL %s %d cells at %d as_of times, most: %s; first: %s' % (name, len(xs), len(ts), ts.most_common(3),
                  [(hms(x[0]),) + tuple(x[1:]) for x in sorted(xs)[:3]]))
    print('L-T1 REAL %s %s: PRICE fields equal %d of %d; A1 joined on as_of %d, equal %d, only built %d, only live %d; ABSENT_IN_BUILD %d %s; '
          'fires ref %d live %d equal %d only_ref %d only_live %d %s' % ('PASS' if ok else 'FAIL', day, len(LB.FIELDS) - sum(x.startswith('PRICE') for x in bad),
          len(LB.FIELDS), joined, eq, only_b, only_l, len(absent), absent[:4], len(ref), len(got), len(ref & got), len(ref - got), len(got - ref), bad[:3]))
    return ok


if __name__ == '__main__':
    if '--real' in sys.argv:
        sys.exit(0 if real(sys.argv[sys.argv.index('--real') + 1:]) else 1)
    ok = LC.run('L-T1', check, ['value_ulp', 'a02_tag_swap', 'c0_grid_start'])
    sys.exit(0 if ok else 1)
