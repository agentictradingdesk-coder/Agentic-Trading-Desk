#!/usr/bin/env python3
"""prove_Y1_v8.py (WIN, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 8 = prove_Y1_v7.py (its sha16 in CARD_Y1_V6) for prod_Y1_v4
(CARD_Y1_V7 rule 26, THE FIRE ID FORM): THE FIRE ID CHECK on every case read through day() (every engine fire row of every setting and its
.quotes_off carries exactly one word fid=<its key less E:>, the keys the plant's engine EXHAUSTION fires of D in the planter's form; every
position row exactly one pid=<its key less P:>); three breaks more: FIDDROP, PIDDROP and FIDEMPTY (rule 26); T3 adds the FID line: the
keys of every setting against the raw engine file's CUSUM EXHAUSTION rows of D, read apart from the reader. Edition 7 follows.
prove_Y1_v7.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 7 = prove_Y1_v6.py (ca035b09118cc3b2) with one fault fixed, found by
runner jobs 5989 and 5990: in t3() the loop name who (a fire's key) hid the function who() that edition 5 added, so the T3 line raised
TypeError after every comparison was made (edition 5's T3 never ran: FL ran T3 under edition 4); the loop name is now wk. Nothing else changed.
prove_Y1_v6.py (P2A, the JUDGE lane, 5 Oct 2026). PAPER F258. EDITION 6 = prove_Y1_v5.py for prod_Y1_v3 and oracle_Y1_v5 (CARD_Y1_V5:
28 settings, the owner's ruling 5); the break FIRST on edition 3's sample line; four breaks more: EXITMIN (rule 16: the minute rounded up),
MOVEAT (rule 23: S25 reads every sample), RIDE (rule 25: the largest move in place of the largest minus move), LEVEL (rules 12, 24: every
level moved by 0.01 percent of itself). Edition 5's docstring follows.
prove_Y1_v5.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 5 = prove_Y1_v4.py (937fef61a59eb5a0) with its PASS lines naming
the module that runs: edition 4 printed prod_Y1_v1 in the T1 and BREAK lines by mistake (it ran prod_Y1_v2); edition 5 prints the
producer module and its sha16 (prod_Y1_v2 3f786fafa094e138, or its broken copy) in the T1, BREAK and T3 lines. Nothing else changed.
Edition 4's docstring follows.
prove_Y1_v4.py (the JUDGE lane FL, 5 Oct 2026). PAPER F258. EDITION 4 = prove_Y1_v3.py on the owner's fire-list ruling (5 Oct 2026, 04:40 UTC):
the producer prod_Y1_v2 (the engine's CUSUM EXHAUSTION triggers E:<fid>; the positions beside, '<S>.positions_off'), the planter plant_Y_v4,
the reading oracle_Y1_v4 (T3: the positions and the engine's raw layer2_fires); a case on P:<COIN> is read from '<S>.positions_off'; two
breaks more: MODE (rule 1: IGNITION rows counted) and REPLAY (rule 1: the replay read as the list). Edition 3's docstring follows.
prove_Y1_v3.py (the JUDGE lane F, 5 Oct 2026). PAPER F258. EDITION 3 = edition 2 (e29d012ace76ca6f) planting with plant_Y_v3 and reading
oracle_Y1_v3 (the item resolved:<id>:<s> of CARD_Y1_V2 E41). EDITION 2 = edition 1 (d4e8e3e5fdc95c99) reading oracle_Y1_v2 (a card's moment is
its resolved_t, the fault edition 1 of the reading had on 17 Sep). STEP 3 (test) OF Y1 fire_outcome; a copy of prove_Z1_v1.py (the producer, the
plant edition 2, the fire's pick by its list and coin, the variant, the breaks and the real day changed).
T1 (--root): every case of the newest registers/EDGES_Y1_V<n>.tsv planted as real files (plant_Y_v2.py: the positions rows, the replay
index and FIRES files, the book_ticker and quotes files, the roster; a new folder per case under --root, outside every connected folder;
every case planted first) and run through prod_Y1_v1.py: day(D) and the row of the case's fire (P:<COIN> the position of the coin, R:<COIN>
its replayed trigger), or at() for X:<COIN>:<side>; rows=<n> counts the rows of that list and coin. A changed file must stop it (REFUSED).
For every setting the case is about, the producer's value, stated stamps (known_at in seconds from m, stale) and stated variants
(V-QUOTES '.quotes_off') must equal the hand answers (which edges_check_v14.py matched with oracle_Y1_v1.py).
BREAKS (--break NAME): FRESH (rule 4: a top 31 s old is known), SIDE (rule 2: the replayed trigger traded with its dir), PROFIT (rule 8: a
move of 0 is a profit), HOLD (rule 14: the hold rounded down), FIRST (rule 6: the samples from k = 0).
T3, T4, T5 (--t3 D): day(D) at every fire; the fires of 4 coins (the 2 with the most positions, then the 2 others with the most replayed
EXHAUSTION triggers, ties by name) against the independent reading (oracle_Y1_v1.real() and RealBook on the raw files, read apart from the
readers): every setting and V-QUOTES, value, as_of = known_at, stale; every difference printed; then every row through stamp_rows() (T4)
and day() a second time, the same hash (T5); the time of each day() run.
  python3 prove_Y1_v1.py --root <plants> [--workers 4] [--case E7] [--break FRESH]
  python3 prove_Y1_v1.py --t3 20260917 --packs <folder>"""
import argparse, glob, hashlib, os, re, sys, time, types
from decimal import Decimal
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_Y_v4 as PL
import prod_Y1_v4 as Y
import prod_reader_fire_list_v1 as RF
import prod_reader_book_ticker_v2 as RB
import prod_reader_quotes_v2 as RQ
REG = os.path.join(HERE, '..', 'registers')
REFUSE = (RF.ChecksumError, RB.ChecksumError, RQ.ChecksumError)
VAR = {'V-QUOTES': '.quotes_off'}
BREAKS = {'FRESH': [('FRESH = 30 * US', 'FRESH = 31 * US')],
          'SIDE': [("-int(rp['dir'][i]), None))", "int(rp['dir'][i]), None))")],
          'PROFIT': [('(1 if d[H] > 0 else 0)', '(1 if d[H] >= 0 else 0)')],
          'HOLD': [(".quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)", ".quantize(Decimal('0.01'), rounding='ROUND_DOWN')")],
          'MODE': [("modes[rp['mode'][i]] != 'EXHAUSTION'", "modes[rp['mode'][i]] not in ('EXHAUSTION', 'IGNITION')")],
          'REPLAY': [("rp = rd.pack('engine', D)", "rp = rd.pack('replay', D)")],
          'FIRST': [("ks = [H] if g in ('in_profit', 'move_at') else range(1, H + 1)", "ks = [H] if g in ('in_profit', 'move_at') else range(0, H)")],
          'EXITMIN': [("'card_exit_min': (card['res'] % DAYUS) // MIN}[g]", "'card_exit_min': (card['res'] % DAYUS + MIN - 1) // MIN}[g]")],
          'MOVEAT': [("ks = [H] if g in ('in_profit', 'move_at') else range(1, H + 1)", "ks = [H] if g in ('in_profit',) else range(1, H + 1)")],
          'RIDE': [("return pc(-min(d.values())), end, False, None", "return pc(max(d.values())), end, False, None")],
          'LEVEL': [("th = Decimal(s['threshold'])", "th = Decimal(s['threshold']) * Decimal('1.0001')")],
          'FIDDROP': [("w = 'fid=' + who[2:]", "w = ''")],
          'PIDDROP': [("w = 'pid=' + who[2:]", "w = ''")],
          'FIDEMPTY': [("fl = sorted(set([x for x in (r[6] or '').split(',') if x] + [w]))", "fl = sorted(set([x for x in (r[6] or '').split(',') if x] + ([] if r[2] is None else [w])))")]}


def broken(name):
    src = open(Y.__file__).read()
    for old, new in BREAKS[name]:
        if src.count(old) < 1:
            raise SystemExit('BREAK %s: the line %r is not in the producer' % (name, old))
        src = src.replace(old, new)
    mod = types.ModuleType('prod_Y1_broken_' + name); mod.__file__ = Y.__file__
    exec(compile(src, Y.__file__, 'exec'), mod.__dict__)
    return mod


def pairs(cell):
    out = {}
    for x in [y.strip() for y in (cell or '').split(';') if y.strip()]:
        k, _, v = x.partition('='); out[k.strip()] = v.strip()
    return out


def sub(cell):
    out = {}
    for x in [y.strip() for y in (cell or '').split(';') if y.strip()]:
        sid, _, rest = x.partition(':')
        for kv in (rest.split(',') if not rest.startswith('V-') else [rest]):
            k, _, v = kv.partition('='); out[(sid.strip(), k.strip())] = v.strip()
    return out


def shown(row):
    return 'EMPTY:%s' % row[5] if row[2] is None else str(row[2])


def plant_fids(case, pl):
    """the fids of the plant's engine EXHAUSTION fires of D, in the planter's form (plant_Y_v4._eng_line), one per fire"""
    Q = PL.parse(case['plant'])
    if Q['lists'].get(('E', 'D'), '') in ('none', 'empty'):
        return []
    a = Decimal(RF.d0_us(pl['D'])) / Decimal(RF.US); out = set()
    for f in Q['fires']:
        t = Decimal(pl['m']) / Decimal(RF.US) + f['t']
        if f['L'] == 'E' and f['mode'] == 'EXH' and a <= t < a + 86400:
            out.add('%s_%d%s' % (f['coin'], int(t), '' if f['stream'] == 'base' else '_' + f['stream']))
    return sorted(out)


def ids(r):
    return [x for x in (r[6] or '').split(',') if x.startswith('fid=') or x.startswith('pid=')]


def fid_check(cid, case, pl, out, P):
    """rule 26 on the rows of day(): each engine row keyed E:<fid> with one word fid=<fid>, the plant's fires; each position row one pid="""
    want = ['E:' + f for f in plant_fids(case, pl)]; F = []
    for s in P.SET:
        for n in (s['setting'], s['setting'] + '.quotes_off'):
            rows = out.get(n, []); keys = sorted(str(r[0]) for r in rows)
            if keys != want:
                F.append('%s FID %s: the rows are keyed %s, the plant has the fires %s' % (cid, n, keys, want))
            F += ['%s FID %s: the row of %s carries %s' % (cid, n, r[0], ids(r) or 'no id') for r in rows if ids(r) != ['fid=' + str(r[0])[2:]]]
        n = s['setting'] + '.positions_off'
        F += ['%s PID %s: the row of %s carries %s' % (cid, n, r[0], ids(r) or 'no id') for r in out.get(n, []) if ids(r) != ['pid=' + str(r[0])[2:]]]
    return F


def one(job, P=None):
    """one case through the producer P (prod_Y1_v2, or a broken copy): its differences from the hand answers"""
    P = P or Y; case, pl = job; cid = case['case']; F = []
    S = [s['setting'] for s in P.SET]
    tg = S if case['targets'].strip() == 'ALL' else [t.strip() for t in case['targets'].split(';') if t.strip()]
    ans, st, va = pairs(case['answers']), sub(case['stamps']), sub(case['variants'])
    m, D = pl['m'], pl['D']; c = case['coin'].strip().split(':')
    kw = dict(forensics=pl['forensics'], store=pl['store'], packs=pl['packs'], expected=pl['expected'])
    try:
        if c[0] == 'X':
            got, man = P.at(pl['fire'], c[1], c[2], **kw)
            pick = lambda name: got.get(name); count = lambda name: 1
        else:
            out, man = P.day(D, **kw); pre = 'P:%s|' % c[1] if c[0] == 'P' else 'E:%s_' % c[1]; sfx = '.positions_off' if c[0] == 'P' else ''
            pick = lambda name: next((r for r in out.get(name + sfx, []) if r[0].startswith(pre)), None)
            count = lambda name: sum(1 for r in out.get(name + sfx, []) if r[0].startswith(pre))
            F += fid_check(cid, case, pl, out, P)                                    # rule 26 on every case read through day()
    except REFUSE:
        return cid, ['%s %s: the answer is %s, the producer REFUSED' % (cid, t, ans.get(t)) for t in tg if ans.get(t) != 'REFUSED']
    except Exception as x:
        return cid, ['%s: the producer crashed: %s: %s' % (cid, type(x).__name__, x)]
    for t in tg:
        a = ans.get(t, '')
        if a.startswith('rows='):
            n = count(t)
            if str(n) != a[5:]:
                F.append('%s %s: %s, the producer wrote %d rows' % (cid, t, a, n))
            continue
        row = pick(t); g = shown(row) if row else 'NO ROW'
        if g != a:
            F.append('%s %s: the answer is %s, the producer gives %s' % (cid, t, a, g))
        if row:
            for (sid, k), v in st.items():
                if sid != t:
                    continue
                h = ('%g' % ((row[3] - m) / 1e6)) if k == 'known_at' else str(bool(row[4])).lower()
                if h != v.lower() and not (k == 'known_at' and float(h) == float(v)):
                    F.append('%s %s: %s is %s, the producer gives %s' % (cid, t, k, v, h))
        for (sid, k), v in va.items():
            if sid == t:
                vr = pick(t + VAR[k])
                if vr is None or shown(vr) != v:
                    F.append('%s %s: the variant %s is %s, the producer gives %s' % (cid, t, k, v, shown(vr) if vr else 'NO ROW'))
    return cid, F


def t1(a):
    t0 = time.time()
    f = max(glob.glob(os.path.join(REG, 'EDGES_Y1_V*.tsv')), key=lambda p: int(re.search(r'_V(\d+)\.tsv$', p).group(1)))
    cases = [c for c in PL.cases(f) if not a.case or c['case'] in a.case.split(',')]
    os.makedirs(a.root, exist_ok=False)
    plants = [PL.plant(c, a.root, cache=os.path.join(a.root, '_cache')) for c in cases]
    t1_ = time.time()
    if a.brk:
        mod = broken(a.brk); res = [one(j, mod) for j in zip(cases, plants)]
    elif a.workers > 1:
        with Pool(a.workers) as p:
            res = p.map(one, list(zip(cases, plants)), chunksize=1)
    else:
        res = [one(j) for j in zip(cases, plants)]
    bad = [x for cid, F in res for x in F]
    for x in bad:
        print(x)
    tag = 'BREAK %s' % a.brk if a.brk else 'T1 Y1'
    print('%s: %d cases planted (%.1f s) and run through %s%s from %s: %s (%.1f s)' % (tag, len(cases), t1_ - t0, who(),
          ' (broken: %s)' % a.brk if a.brk else '', os.path.basename(f), 'PASS' if not bad else 'FAIL (%d)' % len(bad), time.time() - t0))
    return bad


def who():
    """the producer module that runs and its sha16"""
    return '%s (%s)' % (Y.__name__, hashlib.sha256(open(Y.__file__, 'rb').read()).hexdigest()[:16])


def digest(out, man):
    h = hashlib.sha256(man.encode())
    for name in sorted(out):
        h.update(repr((name, out[name])).encode())
    return h.hexdigest()[:16]


def t3(a):
    """T3, T4, T5 on the real day a.t3"""
    import oracle_Y1_v5 as O
    import paths_v1 as PT
    import prod_stamper_v2 as ST
    D = a.t3; kw = dict(packs=a.packs); d0 = RF.d0_us(D)
    t0 = time.time(); out, man = Y.day(D, **kw); td1 = time.time() - t0
    nR = len(out['S01']); nP = len(out['S01.positions_off']); nf = nR + nP
    print('day(%s): %d names, %d rows, %d engine CUSUM EXHAUSTION fires, %d positions beside, %.2f s; %d sources' % (D, len(out), sum(len(v) for v in out.values()), nR, nP, td1, man.count('\n')))
    pc, rc = {}, {}
    for r in out['S01.positions_off']:
        c = r[0][2:].split('|')[0]; pc[c] = pc.get(c, 0) + 1
    for r in out['S01']:
        c = r[0][2:].split('_')[0]; rc[c] = rc.get(c, 0) + 1
    top = lambda d, skip: [c for c, n in sorted(d.items(), key=lambda x: (-x[1], x[0])) if c not in skip]
    coins = top(pc, [])[:2]; coins += top(rc, coins)[:2]
    t0 = time.time(); F = O.real(D, PT.FOR, set(coins)); S = {s['setting']: s for s in Y.SET}
    rows = {name: {r[0]: r for r in out[name]} for name in out}
    diff, per, n = [], {}, 0
    for c in coins:
        bb = O.RealBook(PT.STORE, 'book_ticker', Y.symbols(D, PT.FOR)[0].get(c, c + 'USDT'), D)
        bq = O.RealBook(PT.STORE, 'quotes', Y.symbols(D, PT.FOR)[0].get(c, c + 'USDT'), D)
        for tag, name, coin, t0s, side, card in [f for f in F if f[2] == c]:
            wk = tag + ':' + name
            for s in Y.SET:
                for nm, bk in (((s['setting'] + '.positions_off', bb),) if tag == 'P' else ((s['setting'], bb), (s['setting'] + '.quotes_off', bq))):
                    o = O.outcome(s, t0s, side, card, bk); r = rows[nm].get(wk); n += 1
                    mine = (shown(r), Decimal(r[1] - d0) / Decimal(10**6), bool(r[4])) if r else ('NO ROW',)
                    if mine != (o['value'], o['known_at'], bool(o['stale'])):
                        per[nm] = per.get(nm, 0) + 1
                        if per[nm] <= 3:
                            diff.append('%s %s: producer %s, reading %s' % (nm, wk, mine, (o['value'], o['known_at'], o['stale'])))
    nfo = sum(1 for r in out['S01.positions_off'] if r[0][2:].split('|')[0] in coins) + sum(1 for r in out['S01'] if r[0][2:].split('_')[0] in coins)
    for x in diff:
        print(x)
    print('T3 Y1 %s: producer %s; the coins %s: %d fires of the reading, %d of the producer; %d values (28 settings, V-QUOTES beside each engine fire) against oracle_Y1_v5 on the raw files (%.1f s): %s' % (
        D, who(), ','.join(coins), len(F), nfo, n, time.time() - t0, 'ALL EQUAL' if not per and len(F) == nfo else 'DIFFER %s' % per))
    ne = {}
    for name, rs in out.items():
        for r in rs:
            if r[2] is None:
                ne[r[5]] = ne.get(r[5], 0) + 1
    print('empty by reason (all fires, book and quotes):', ne)
    raw = raw_fids(D, PT.FOR); fbad = []
    for s in Y.SET:
        for nm in (s['setting'], s['setting'] + '.quotes_off'):
            if sorted(str(r[0])[2:] for r in out[nm]) != raw:
                fbad.append('%s: the keys are not the raw file\'s fids' % nm)
            fbad += ['%s %s: %s' % (nm, r[0], ids(r)) for r in out[nm] if ids(r) != ['fid=' + str(r[0])[2:]]]
        nm = s['setting'] + '.positions_off'
        fbad += ['%s %s: %s' % (nm, r[0], ids(r)) for r in out[nm] if ids(r) != ['pid=' + str(r[0])[2:]]]
    for x in fbad[:10]:
        print(x)
    print('FID Y1 %s: %d engine fires in the raw file of D; every engine row of the 28 settings and their V-QUOTES keyed by them with one fid=, every position row with one pid=: %s' % (
        D, len(raw), 'PASS' if not fbad else 'FAIL (%d)' % len(fbad)))
    t0 = time.time(); ns, bad = 0, 0
    for name, rs in out.items():
        for x in Y.stamp_rows(name, rs, man, D):
            ns += 1
            bad += not (x['producer'] and x['source'] and x['as_of'] and x['known_at'] == x['as_of'] and x['max_staleness'] == 30
                        and (x['value'] is None) == (x['empty_reason'] is not None) and (not x['stale'] or x['empty_reason'] == 'NO_TOP'))
    ref = 0
    for b in (dict(value=1, empty_reason='NO_FILE', known=0), dict(value=1, empty_reason=None, known=2)):
        try:
            ST.stamp('x', b['value'], Y.PRODUCER, [], 1, b['known'], None, 30, False, b['empty_reason'])
        except ValueError:
            ref += 1
    print('T4 Y1 %s: %d values stamped, %d stamps wrong; the stamper refused %d of 2 planted faults (%.1f s): %s' % (D, ns, bad, ref, time.time() - t0, 'PASS' if bad == 0 and ref == 2 else 'FAIL'))
    h1 = digest(out, man); t0 = time.time(); out2, man2 = Y.day(D, **kw); td2 = time.time() - t0; h2 = digest(out2, man2)
    print('T5 Y1 %s: day() twice: %s and %s (%.2f s and %.2f s): %s' % (D, h1, h2, td1, td2, 'SAME' if h1 == h2 else 'DIFFERENT'))
    return bool(per) or len(F) != nfo or h1 != h2 or bad or ref != 2 or bool(fbad)


def raw_fids(D, for_root):
    """the fids of the engine's CUSUM EXHAUSTION rows of D with a valid t of D, coin, dir, mode and fid, each once, read apart from the reader"""
    import gzip, json
    ds = os.path.join(os.path.dirname(os.path.abspath(for_root)), 'db', 'data_storage'); p = None
    for nme in ('layer2_fires_%s.jsonl' % D, 'layer2_fires_%s.jsonl.gz' % D):
        q = os.path.join(ds, nme)
        for _ in range(8):
            if not os.path.islink(q):
                break
            t = os.readlink(q); q = t if os.path.isabs(t) else os.path.normpath(os.path.join(os.path.dirname(q), t))
            if q.startswith('/Volumes/Expansion') and not os.path.isdir('/Volumes/Expansion'):
                q = os.path.expanduser('~/mnt/Expansion') + q[len('/Volumes/Expansion'):]
        if os.path.isfile(q):
            p = q; break
    out, seen = [], set(); d0 = RF.d0_us(D)
    for line in ((gzip.open(p, 'rt') if p.endswith('.gz') else open(p)) if p else []):
        try:
            r = json.loads(line, parse_float=Decimal)
            t = int(Decimal(str(r['t'])) * 1000000)
        except Exception:
            continue
        f = r.get('fid')
        if not (r.get('coin') and f and r.get('dir') in ('LONG', 'SHORT') and r.get('mode') and r.get('trigger_type')) or f in seen:
            seen.add(f); continue
        seen.add(f)
        if r['mode'] == 'EXHAUSTION' and r['trigger_type'] in ('CUSUM', 'CUSUM_W30', 'CUSUM_W40') and d0 <= t < d0 + 86400 * 1000000:
            out.append(str(f))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--case')
    ap.add_argument('--break', dest='brk', choices=sorted(BREAKS)); ap.add_argument('--t3'); ap.add_argument('--packs')
    a = ap.parse_args()
    if a.t3:
        sys.exit(1 if t3(a) else 0)
    if not a.root:
        ap.error('--root or --t3')
    bad = t1(a)
    if a.brk:
        print('BREAK %s: %s' % (a.brk, 'CAUGHT (%d failures)' % len(bad) if bad else 'NOT CAUGHT'))
    sys.exit(1 if bool(bad) != bool(a.brk) else 0)


if __name__ == '__main__':
    main()
