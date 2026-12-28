#!/usr/bin/env python3
"""inputs_WORDS_v8.py (ARC for the JUDGE, 6 Oct 2026, board im; FOR ARC 20:08:44Z (2) (3), 21:01:05Z (2)). EDITION 8 = inputs_WORDS_v6.py
70b92078ae2e06b2 with ONLY the LEVELS edition whose A1 source key names the A1 keeps loaded through code/edition_loader_v1.py (the edition in
force), never prod_LEVELS_v1 by name. (inputs_WORDS_v7.py is WRD7's, beside CLK's drivers: not this.) EDITION 6 FOLLOWS.
inputs_WORDS_v6.py (WRD7 for the JUDGE lane, 6 Oct 2026, board 15r; the JUDGE's line FOR WRD7 07:26:43Z, Q1). PAPER F258. EDITION 6 =
inputs_WORDS_v5.py (f09e2adc69e7d1bc) with ONE change: CL (C13 S05, the top of book at each minute end of every coin) is handed in for
D AND EACH OF THE 14 DAYS BEFORE D (closes(d) of each day: the l0b file of C13 of d, with the last 10 minute ends of d-1), so that
WORDS edition 7 (prod_WORDS_v7.py, CARD_WORDS_V8.md rules 33 and 60) values the open fades of D and of its population days from the
top of book at their fire; nothing else changed. Edition 5, as written: inputs_WORDS_v5.py (WRD for the JUDGE lane, 5 Oct 2026). PAPER F258. THE INPUTS OF WORDS EDITION 5 (prod_WORDS_v5.py, CARD_WORDS_V6.md
part 2) FOR A REAL DAY D, as the day builder hands them (STEP2 skill 5: each input producer's rows of the days it needs, as arguments;
nothing is computed here that the card gives the machine): build(D) -> inputs. Nothing is written.
  edition 4's: A1's market rows S12, S13 of D-15 to D+1 (the keeps of the 17 Sep and 20 Jul builds of edition 4: A1mkt_<d>_<key>), A4.day()
    on them (S01, S03) for D-14 to D+1, C1's BTC rows S16 to S21 (C1btc_<d>, C1's own BTC job) for D-28 to D+1, C4's BTC rows S09 (C4btc_<d>)
    for D-14 to D, C7's rows S02, S04, S06 of D-14 to D (the l0b file of the day when built, else keeps/c7/C7_<d>.pkl.gz);
  the l0b files of the input producers, read back exactly (an integer, a decimal, a word): C2 S08 S09, C5 S05 S06, D5 S01, Z2 S04 S05 of D-14
    to D and Z1 S12 of D (a day whose file is not built: every minute end empty NO_FILE), C13 S05 of D-1 and D (CL: the coin's mid at a
    minute end), Y2 S10, TRUTH_NET S01 to S80 of D by fid (their fid=<fid> flag), LEVELS edition 7 E1.disp_15m and E1.depth of D by fid
    (work_LV5/FIRES_LEVELS_<D>.tsv: the fire of each (coin, t), a same-second pair in the map's order);
  the keeps: FS_<d> (FIRES, SIDE) and TP_<d> (TRUTH_PATH S01, S03 by fid) of D-21 to D+1 as kept, y3/Y3_<d> (prod_Y3_v4.day) of D-14 to D,
    c1f/C1F_<D> (C1 edition 3 S25 at the fires of D);
  the scales: LEVELS edition 2's functions through the machine's own scales() on the rows above, for D and D+1 (and C1's for each day of
    the populations and the day after it);
  POP: for each day d of the 14 before D, columns(d) of the producer with d's own inputs (the same functions as day(), rule 41): Y3 of d,
    no Y2 or C1F rows on those days (their populations are not built: DAY's qc and the percent level of alarm_burst_ret are FEW_VALUES).
A day an input does not reach is never filled: its rows are empty NO_FILE, and a day of FIRES without its keep stops the build."""
import datetime, gzip, os, pickle, sys, time
from decimal import Decimal, InvalidOperation
CODE = os.environ.get('WRD_CODE', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code')
SD = os.environ.get('WRD_SD', '${DATA_DRIVE}/judge_scratch')
L0B = os.environ.get('WRD_L0B', '${DATA_DRIVE}/volat_l0b')
KEEP = SD + '/work_WRD/keeps'
A1K = (SD + '/work_WD1/keep20', SD + '/words2_keep', SD + '/words_job5016/keep')
C1K = (KEEP + '/c1btc', SD + '/work_WD1/keep20', SD + '/words2_keep')
C4K = (SD + '/work_WD1/keep20', SD + '/words2_keep')
US = 1_000_000; MIN = 60 * US
B6 = ('S16', 'S17', 'S18', 'S19', 'S20', 'S21')
LOG = []


def note(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s); print(s, flush=True)


def shift(d, k):
    x = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])) + datetime.timedelta(days=k)
    return x.strftime('%Y%m%d')


def d0_us(d):
    return int(datetime.datetime(int(d[:4]), int(d[4:6]), int(d[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def load(p):
    with gzip.open(p, 'rb') as f:
        return pickle.load(f)


def find(dirs, name):
    for k in dirs:
        p = os.path.join(k, name)
        if os.path.exists(p):
            return p
    return None


def num(s):
    """an l0b value read back: '' None; an integer; a decimal (a float's repr or a decimal as written); else the word"""
    if s == '':
        return None
    t = s[1:] if s[:1] == '-' else s
    if t.isdigit():
        return int(s)
    try:
        return Decimal(s)
    except InvalidOperation:
        return s


def l0b_rows(d, P, names):
    """{name: [(coin, as_of, value, known_at, stale, reason, flags)]} of the l0b file of P on day d (only the names given), or None when
    the file is not built; the banner kept"""
    p = os.path.join(L0B, d, P + '.tsv.gz')
    if not os.path.exists(p):
        return None, None
    out = {n: [] for n in names}
    with gzip.open(p, 'rt') as f:
        banner = f.readline().rstrip('\n'); f.readline()
        for line in f:
            n, _, rest = line.partition('\t')
            if n not in out:
                continue
            c, a, v, k, st, rs, fl = rest.rstrip('\n').split('\t')
            out[n].append((c, int(a), num(v), int(k) if k else None, st == '1', rs or None, fl))
    return out, banner


def empty_day(d, sids, reason='NO_FILE'):
    z = d0_us(d)
    return {s: [('MARKET', z + k * MIN, None, z + k * MIN, False, reason, '') for k in range(1440)] for s in sids}


def market(d, P, sids):
    """the MARKET rows of the settings sids of P on day d from its l0b file, 1,440 each in time order (else every minute end empty NO_FILE)"""
    rows, banner = l0b_rows(d, P, sids)
    if rows is None:
        return empty_day(d, sids), 'NO_L0B %s %s' % (P, d)
    z = d0_us(d); out = {}
    for s in sids:
        rs = sorted((r for r in rows[s] if r[0] == 'MARKET'), key=lambda r: r[1])
        if len(rs) != 1440 or any(r[1] != z + k * MIN for k, r in enumerate(rs)):
            raise SystemExit('STOP: %s %s %s holds %d MARKET rows, not the 1,440 minute ends' % (P, d, s, len(rs)))
        out[s] = rs
    return out, '%s@%s' % (P, d) + ' ' + banner


def a1_days(D):
    import edition_loader_v1 as EL
    LV1 = EL.load('LEVELS')                                                                 # edition 8: LEVELS through the loader
    key = LV1.A1Source(workers=8).key; out = {}
    for k in range(-15, 2):
        d = shift(D, k); p = find(A1K, 'A1mkt_%s_%s.pkl.gz' % (d, key))
        if p is None:
            raise SystemExit('STOP: no keep holds A1mkt_%s_%s' % (d, key))
        out[d] = load(p)
    return out, key


def c1_days(D, first, last):
    out = {}
    for k in range(first, last + 1):
        d = shift(D, k); p = find(C1K, 'C1btc_%s.pkl.gz' % d)
        if p is None:
            note('C1btc %s: no keep (every minute end empty NO_FILE)' % d); out[d] = (empty_day(d, B6), ''); continue
        rows, man = load(p); out[d] = ({s: rows[s] for s in B6}, man)
    return out


def c4_days(D):
    out = {}
    for k in range(-14, 1):
        d = shift(D, k); p = find(C4K, 'C4btc_%s.pkl.gz' % d)
        if p is None:
            note('C4btc %s: no keep (empty NO_FILE)' % d); out[d] = (empty_day(d, ('S09',)), ''); continue
        rows, man = load(p); out[d] = ({'S09': rows['S09']}, man)
    return out


def c7_days(D):
    out = {}
    for k in range(-14, 1):
        d = shift(D, k); rows, ban = l0b_rows(d, 'C7', ('S02', 'S04', 'S06'))
        if rows is not None:
            out[d] = market(d, 'C7', ('S02', 'S04', 'S06')); continue
        p = os.path.join(KEEP, 'c7', 'C7_%s.pkl.gz' % d)
        if os.path.exists(p):
            o, man = load(p); out[d] = ({s: o[s] for s in ('S02', 'S04', 'S06')}, man); continue
        note('C7 %s: neither an l0b file nor a keep (empty NO_FILE)' % d); out[d] = (empty_day(d, ('S02', 'S04', 'S06')), '')
    return out


def basic_days(D, P, sids, first, last):
    out = {}
    for k in range(first, last + 1):
        d = shift(D, k); r, man = market(d, P, sids)
        if man.startswith('NO_L0B'):
            note('%s %s: no l0b file (empty NO_FILE)' % (P, d)); man = ''
        out[d] = (r, man)
    return out


def a4_days(D, A1d, W):
    out = {}
    for k in range(-14, 2):
        d = shift(D, k); p = shift(d, -1)
        ser = {'long': W.A4.Series(A1d[p][0]['S12'] + A1d[d][0]['S12']), 'short': W.A4.Series(A1d[p][0]['S13'] + A1d[d][0]['S13'])}
        man = ''.join(sorted(set(A1d[p][1].splitlines(True)) | set(A1d[d][1].splitlines(True))))
        o, m = W.A4.day(d, a1=(ser, man)); out[d] = ({'S01': o['S01'], 'S03': o['S03']}, m)
    return out


def strip_fid(fl):
    return ','.join(x for x in (fl or '').split(',') if x and not x.startswith('fid='))


def by_fid(d, P, sids):
    """the fire rows of P on day d by fid (the fid=<fid> of the flags is the key; the row keeps its other flags)"""
    rows, banner = l0b_rows(d, P, sids)
    if rows is None:
        raise SystemExit('STOP: no l0b file %s of %s' % (P, d))
    out = {s: {} for s in sids}
    for s in sids:
        for r in rows[s]:
            fid = next((x[4:] for x in (r[6] or '').split(',') if x.startswith('fid=')), None)
            if fid is None:
                raise SystemExit('STOP: a %s %s row of %s without fid=' % (P, s, d))
            if fid in out[s]:
                raise SystemExit('STOP: two %s %s rows of the fire %s' % (P, s, fid))
            out[s][fid] = r[:6] + (strip_fid(r[6]),)
    return out, '%s@%s %s' % (P, d, banner)


def lv7(D):
    """LEVELS edition 7's fires-base fifths E1.disp_15m and E1.depth of D by fid: work_LV5/FIRES_LEVELS_<D>.tsv maps (coin, t) to the
    fid; a same-second pair (two fids at one coin and t) takes its rows in the map's order (the pair's rows are equal, CLK measured)"""
    import csv
    mp = list(csv.DictReader(open(os.path.join(SD, 'work_LV5', 'FIRES_LEVELS_%s.tsv' % D)), delimiter='\t'))
    want = {}
    for r in mp:
        want.setdefault((r['coin'], int(r['t_us'])), []).append(r['fid'])
    rows, banner = l0b_rows(D, 'LEVELS', ('E1.disp_15m', 'E1.depth'))
    out = {}
    for s in ('E1.disp_15m', 'E1.depth'):
        got = {}; used = {}
        for r in rows[s]:
            k = (r[0], r[1]); fids = want.get(k)
            if not fids:
                raise SystemExit('STOP: LEVELS %s row %s of %s has no fire in the map' % (s, k, D))
            i = used.get(k, 0); used[k] = i + 1
            got[fids[i]] = r
        out[s] = got
    return out, 'LEVELS@%s %s; FIRES_LEVELS_%s.tsv' % (D, banner, D)


def closes(D):
    """CL: each coin's C13 S05 (the mid of the top of book in force at the minute end) of D, with the last 10 minute ends of D-1"""
    out = {}; man = []
    for d in (shift(D, -1), D):
        rows, banner = l0b_rows(d, 'C13', ('S05',))
        if rows is None:
            note('C13 %s: no l0b file (the closes of that day are not given)' % d); continue
        man.append('C13@%s %s' % (d, banner)); lo = d0_us(D) - 10 * MIN
        for r in rows['S05']:
            if d == D or r[1] >= lo:
                out.setdefault(r[0], {})[r[1]] = r
    return out, '\n'.join(man)


def fs_tp(D, first):
    """FIRES, SIDE and TP of D+first to D"""
    F, S, T = {}, {}, {}
    for k in range(first, 1):
        d = shift(D, k); p = os.path.join(KEEP, 'FS_%s.pkl.gz' % d)
        if not os.path.exists(p):
            raise SystemExit('STOP: no FIRES and SIDE keep of %s' % d)
        box = load(p); F[d] = (dict(has=box['has'], fires=box['fires']), 'FS_%s.pkl.gz' % d); S[d] = box['side']
        q = os.path.join(KEEP, 'TP_%s.pkl.gz' % d)
        if os.path.exists(q):
            tp = load(q); fids = [f['fid'] for f in tp['fires']]
            assert len(fids) == len(tp['rows']['S01']) == len(tp['rows']['S03'])
            T[d] = ({s: dict(zip(fids, tp['rows'][s])) for s in ('S01', 'S03')}, tp['man'])
            extra = set(fids) ^ {f['fid'] for f in box['fires']}
            if extra:
                raise SystemExit('STOP: the TRUTH_PATH keep and the FIRES of %s differ by %d fires' % (d, len(extra)))
        elif not box['fires']:
            T[d] = ({'S01': {}, 'S03': {}}, '')
        else:
            note('TP %s: no keep for %d fires (a reading that reaches them stops the build)' % (d, len(box['fires'])))
    return F, S, T


Y3S = ('S22', 'S23', 'S24', 'S25', 'S26')


def y3_day(d):
    p = os.path.join(KEEP, 'y3', 'Y3_%s.pkl.gz' % d)
    if not os.path.exists(p):
        raise SystemExit('STOP: no Y3 keep of %s' % d)
    out, man = load(p); box = {}
    for s in Y3S:
        for name in (s, s + '.present_off'):
            box[name] = {r[0]: r[:6] + (strip_fid(r[6]),) for r in out[name]}
    return (box, man)


def build(D, W, pop=True):
    """the inputs of WORDS edition 5 for D (module docstring); W the producer module"""
    t0 = time.time(); D1 = shift(D, 1)
    A1d, key = a1_days(D)
    inp = {'A1': A1d, 'A4': a4_days(D, A1d, W), 'C1': c1_days(D, -28, 1), 'C4': c4_days(D), 'C7': c7_days(D), 'LEVELS': {}}
    inp['C2'] = basic_days(D, 'C2', ('S08', 'S09'), -14, 0); inp['C5'] = basic_days(D, 'C5', ('S05', 'S06'), -14, 0)
    inp['D5'] = basic_days(D, 'D5', ('S01',), -14, 0); inp['Z2'] = basic_days(D, 'Z2', ('S04', 'S05'), -14, 0)
    inp['Z1'] = basic_days(D, 'Z1', ('S12',), 0, 0)
    note('market inputs read (A1 key %s): %.1f s' % (key, time.time() - t0))
    F, S, T = fs_tp(D, -21); inp['FIRES'], inp['SIDE'], inp['TP'] = F, S, T
    inp['Y3'] = {D: y3_day(D)}
    inp['Y2'] = {D: by_fid(D, 'Y2', ('S10',))}
    inp['TN'] = {D: by_fid(D, 'TRUTH_NET', tuple('S%02d' % k for k in range(1, 81)))}
    inp['LV7'] = {D: lv7(D)}
    p = os.path.join(KEEP, 'c1f', 'C1F_%s.pkl.gz' % D)
    if not os.path.exists(p):
        raise SystemExit('STOP: no C1F keep of %s' % D)
    inp['C1F'] = {D: load(p)}
    inp['CL'] = {shift(D, -k): closes(shift(D, -k)) for k in range(14, -1, -1)}       # edition 6: CL of D-14 to D (CARD_WORDS_V8 rule 60)
    note('fire inputs read: %d fires of D, %.1f s' % (len(F[D][0]['fires']), time.time() - t0))
    M = W.machine(None, None, None, inp, None)
    for d in (D, D1):
        sc, man = {}, ''
        for prod in sorted(M['feed'].lv):
            if d == D1 and prod not in ('A1', 'A4', 'C1'):
                continue
            s_, m_ = W.scales(M['feed'], d, prod); sc.update(s_); man += m_
        inp['LEVELS'][d] = (sc, man)
    note('scales of D and D+1: %d and %d records, %.1f s' % (len(inp['LEVELS'][D][0]), len(inp['LEVELS'][D1][0]), time.time() - t0))
    if pop:
        inp['POP'] = {}
        for k in range(14, 0, -1):
            d = shift(D, -k); t1 = time.time()
            for dd in (d, shift(d, 1)):
                if dd not in inp['LEVELS'] or 'C1.S16' not in inp['LEVELS'][dd][0]:
                    s_, m_ = W.scales(M['feed'], dd, 'C1'); old = inp['LEVELS'].get(dd, ({}, ''))
                    inp['LEVELS'][dd] = (dict(old[0], **s_), old[1] + m_)
            sub = dict(inp, Y3={d: y3_day(d)}, Y2={d: ({'S10': {}}, '')}, C1F={d: ({'S25': {}, 'S25.engine_off': {}}, '')})
            box, man = W.columns(d, sub)
            inp['POP'][d] = (box, man)
            n = {c: sum(1 for r in v.values() if r[2] is not None) for c, v in box['cols'].items()}
            note('POP %s: %d fires; valued %s; %.1f s' % (d, len(box['fires']), ' '.join('%s=%d' % kv for kv in sorted(n.items())), time.time() - t1))
    note('inputs of %s built in %.1f s' % (D, time.time() - t0))
    return inp
