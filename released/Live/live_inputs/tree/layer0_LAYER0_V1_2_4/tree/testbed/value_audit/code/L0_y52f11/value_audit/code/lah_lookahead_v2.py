#!/usr/bin/env python3
"""lah_lookahead_v2.py (WRD7 for the JUDGE lane, 6 Oct 2026, board 15r; the JUDGE's line FOR WRD7 07:26:43Z, Q3: "ONE tool ... = work_LAH/
lah_lookahead_v1.py 8b261e787f00ce06 + --root and --days + the BOOK check ... v1's output form kept"). PAPER F258. EDITION 2 = edition 1 with:
 (1) --root <l0b root> (default ${DATA_DRIVE}/volat_l0b) and --days <D>:<folder>,... (default 20260720:20260720_r2,20260721:20260721_r4),
     so a test root (a folder of links to a final day's parts beside a new WORDS part) is read as the final folders are; NEXT[D] is D+1;
 (2) THE BOOK CHECK (LOOKAHEAD_CENSUS_20260720_21_V1.md part 3.2, typed in the shell there, a program here): the pieces WB S01 to S23 of
     WORDS's BOOK families are resolved like every other input (they were UNRES in edition 1): each piece's newest input time N is the
     latest known_at of the rows it read, rebuilt from the FIRES, SIDE and TRUTH_PATH keeps of D-8 to D (work_WRD/keeps FS_<d>, TP_<d>)
     and the C13 S05 rows of the day's folder, by the reads of the WORDS edition that wrote the part (its banner): up to prod_WORDS_v6
     ('path'): every fade, open or closed, from its TRUTH_PATH S03 path, known at e + 14,400 s; from prod_WORDS_v7 ('top', CARD_WORDS_V8
     rule 33): a closed fade from its path (e + 14,400 s); an open one from its entry (TRUTH_PATH S01, known at e), or, entered before
     m0, its side row and its coin's C13 S05 row at m0 (the later of that row's known_at and e), in rule 33b's order, the first empty one
     ending the reads; a count of fires at t (rule 20b); a window that left a fade out at t (PATH_LEFT_OUT); a day without its engine list
     at that day's 00:00 (rule 34); STREAK's walk (rule 44) over the closed fades it reads, each at e + 14,400 s, to its first fade that
     did not fail, or D-7's 00:00. Every other line of edition 1 is unchanged: a BOOK row whose known_at is before N is LOOK-AHEAD (W1,
     exact, from its numbers) or UNDECIDED (W3, bound, from its rule texts), in the same files. Usage: lah_lookahead_v2.py --producer <P>
     --out <new folder> [--root <l0b root>] [--days <D>:<folder>,...]
Edition 1, as written: lah_lookahead_v1.py (LAH for the JUDGE lane, 6 Oct 2026, PAPER F258, board item 15b). READ ONLY: reads the final
folders 20260720_r2 and 20260721_r4, the WORDS keeps and the WORDS tables; writes only NEW files under --out ('x').
THE RULE (OWNER_RULINGS_20261006_MORNING_V1.md eba975b8541b1a16 item 4): every value's known_at (K) is at or after the
time of the newest input it used (N). The time of an input row is its own known_at; the moment a value is read at (its
as_of A: a minute end, a fire, a truth label's end) is not an input.
PART C, the census, every row of the 58 producers of both days: per producer and name the rows, K > A, K < A, the fire
rows (flags fid=) with K < A, the rows whose A is on D+1; TRUTH_PATH points against e + W (e its ENTRY row, W 3,600 s
for S02 and S04, 14,400 s for S03 and S05: CARD_TRUTH_PATH_V3 rule 14); K == A for TRUTH_NET, TRUTH_GRADE and Y1.
PART W, WORDS (CARD_WORDS_V7 d22c56c4c56873bb, prod_WORDS_v6 8f13667fee772831), every row of both days:
 W1 a family word and its .nums row: N = the latest known_at of the input rows its numbers name (rule 11), looked up in
    the sealed rows of D, of D+1 for a clock after 24:00 (20 Jul: the 21 Jul folder; 21 Jul: the keeps of 22 Jul), the
    keeps for SIDE and C1F; a piece made inside WORDS (WB) and a floor (d:) are counted, not looked up.
 W2 a truth label's rule rows: N from the rule text (E1_LABELS_V2), the lab word at m0 and the row's value.
 W3 every other row: N_up = every input its rule text (or its family) can read at the moment; CLEAN when K >= N_up.
 A row with K < N is LOOK-AHEAD, written with the input that gave N. Usage: lah_lookahead_v1.py --out <new folder>"""
import argparse, datetime, gzip, os, pickle, re, sys, time, traceback
from fractions import Fraction
from collections import defaultdict

US = 1_000_000; MIN = 60 * US; H4 = 240 * MIN
L0B = '${DATA_DRIVE}/volat_l0b'
SD = '${DATA_DRIVE}/judge_scratch'
KEEP = SD + '/work_WRD/keeps'
A1K = (SD + '/work_WD1/keep20', SD + '/words2_keep', SD + '/words_job5016/keep')
C1K = (KEEP + '/c1btc', SD + '/work_WD1/keep20', SD + '/words2_keep')
C4K = (SD + '/work_WD1/keep20', SD + '/words2_keep')
A1KEY = 'ade1589b93b0a6d5'
VA = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit'
E1D = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/e1_market_weather'
SETTINGS = VA + '/registers/SETTINGS_WORDS_V6.tsv'
TABLES = {'E1_LABELS_V2.tsv': E1D + '/E1_LABELS_V2.tsv', 'E1_WHY_LABELS_V1.tsv': E1D + '/E1_WHY_LABELS_V1.tsv',
          'WORDS_NEWS_V1.tsv': VA + '/registers/WORDS_NEWS_LABELS_V1.tsv'}
DAYS = (('20260720', '20260720_r2'), ('20260721', '20260721_r4'))
NEXT = {'20260720': '20260721', '20260721': '20260722'}
CODE = VA + '/code'                                    # v2: the TRUTH_PATH keeps unpickle through prod_TRUTH_PATH_v1
RES_W = {'4h': 14400 * US, '1d': 86400 * US, '7d': 604800 * US}   # CARD_WORDS_V7 rule 36
BOOK_FAMS = ('OURBOOK', 'STREAK', 'LONGRESULT-4H', 'LONGRESULT-1D', 'LONGRESULT-7D', 'SHORTRESULT-4H', 'SHORTRESULT-1D',
             'SHORTRESULT-7D', 'SIDEPAY-1D', 'SIDEPAY-7D', 'SIDETURN', 'LONGBOOK', 'SHORTBOOK')
GROUP = {'BTC direction': ('btc_15m', 'btc_30m', 'btc_1h', 'btc_3h', 'btc_6h', 'btc_day')}   # CARD_WORDS_V7 L617 to L627
MKT = {'A1': ('S12', 'S13'), 'A4': ('S01', 'S03'), 'C7': ('S02', 'S04', 'S06'), 'Z1': ('S12',), 'Z2': ('S04', 'S05'),
       'C2': ('S08', 'S09'), 'C5': ('S05', 'S06'), 'D5': ('S01',), 'C1': ('S16', 'S17', 'S18', 'S19', 'S20', 'S21'),
       'C4': ('S09',)}
COIN_OF = {'C1': 'BTC', 'C4': 'BTC'}                    # every other market input is a MARKET row
BYFID = {'Y3': tuple(s + v for s in ('S22', 'S23', 'S24', 'S25', 'S26') for v in ('', '.present_off')),
         'Y2': ('S10',), 'TRUTH_NET': tuple('S%02d' % k for k in range(1, 81)), 'LEVELS': ('E1.disp_15m', 'E1.depth')}
OUTCOME = ('TRUTH_NET', 'TRUTH_GRADE', 'Y1')
TRUTH_MKT = ('PATH-FUEL', 'PATH-BTCTURN')
TRUTH_FIRE = ('EXIT', 'SHAPE', 'SEQUENCE', 'BESTPLAN', 'PATH-BTC')
LOG = []


def note(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s); print(s, flush=True)


def d0(d):
    import datetime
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


def fid_of(fl):
    i = fl.find('fid=')
    if i < 0:
        return None
    j = fl.find(',', i)
    return fl[i + 4:] if j < 0 else fl[i + 4:j]


def emp(v):
    return v is None or v == ''


def read_tsv(p):
    rows, head = [], None
    with open(p) as f:
        for line in f:
            if line.startswith('#'):
                continue
            x = line.rstrip('\n').split('\t')
            if head is None:
                head = x; continue
            rows.append(dict(zip(head, x)))
    return rows


def settings():
    """the families of SETTINGS_WORDS_V6: scope, inputs (meas -> (P, S)), variants, rule rows; the rule texts of the tables"""
    fam, rules, vtext = {}, {}, defaultdict(dict)
    for r in read_tsv(SETTINGS):
        k = r['kind']
        if k in ('family', 'codes'):
            meas, stat = {}, {}
            for it in (r.get('inputs') or '').split():
                m, _, spec = it.partition('=')
                a, _, b = spec.partition('|')
                P, _, S = a.partition('.'); meas[m] = (P, S)
                if b:
                    P2, _, S2 = b.partition('.'); stat[m] = (P2, S2)
            fam[r['setting']] = dict(scope=r.get('scope') or 'market', meas=meas, stat=stat,
                                     variants=[v for v in (r.get('variants') or '').split(';') if v], truth=r.get('truth', ''))
        elif k == 'rule':
            rules[r['setting']] = (r['table'], r['family'], r['label'], r.get('ruled') or '')
        for vt in [x for x in (r.get('vtexts') or '').split(';;') if x]:
            v, _, t = vt.partition('|'); vtext[r['setting']][v] = t
    texts = {}
    for t, p in TABLES.items():
        for r in read_tsv(p):
            texts[(t, r.get('family'), r.get('label'))] = r.get('rule', '')
    out = {}
    for s, (t, tf, lab, ruled) in rules.items():
        out[s] = ruled or texts.get((t, tf, lab))
    return fam, out, vtext


NAMES_RE = re.compile(r"\b(f|raw|v|s|qc|q)\('([^']+)'\)")
FC_RE = re.compile(r"\bfc\(c, *'([^']+)'\)")
G_RE = re.compile(r"\bg\('([^']+)'\)")
LAB_RE = re.compile(r"\blab\('([^']+)'\)")
DRIFT_RE = re.compile(r"\bdrift\((\d+), *'([^']+)'\)")
NEWLOW_RE = re.compile(r"\bown_newlow\((\d+), *(\d+)\)")
BARE_RE = re.compile(r"(?<!')\b(up|side)\b(?!')")


def text_reads(text):
    """the reads a rule text can make: [(fn, name, extra)]"""
    if not text or text.strip() == 'else':
        return []
    out = [(fn, n, None) for fn, n in NAMES_RE.findall(text)]
    out += [('fc', n, 'clocks') for n in FC_RE.findall(text)]
    out += [('g', n, None) for n in G_RE.findall(text)]
    out += [('lab', n, None) for n in LAB_RE.findall(text)]
    out += [('drift', n, int(c)) for c, n in DRIFT_RE.findall(text)]
    out += [('close', None, int(n)) for c, n in NEWLOW_RE.findall(text)]
    if 'best_plan()' in text:
        out.append(('best_plan', None, None))
    out += [('v', n, None) for n in sorted(set(BARE_RE.findall(text)))]
    if 'codes()' in text:
        out.append(('codes', None, None))
    return out


def keep_rows(D):
    """the WORDS keeps of day D: A1 S12 S13 and C1 S16 to S21 and C4 S09 (as the build read them), FIRES and SIDE, C1F, Y3"""
    kp = {}
    p = find(A1K, 'A1mkt_%s_%s.pkl.gz' % (D, A1KEY))
    if p:
        rows, _ = load(p)
        for s in ('S12', 'S13'):
            for r in rows[s]:
                kp[('A1', s, 'MARKET', r[1])] = (r[3], emp(r[2]))
    p = find(C1K, 'C1btc_%s.pkl.gz' % D)
    if p:
        rows, _ = load(p)
        for s in MKT['C1']:
            for r in rows[s]:
                kp[('C1', s, 'BTC', r[1])] = (r[3], emp(r[2]))
    p = find(C4K, 'C4btc_%s.pkl.gz' % D)
    if p:
        rows, _ = load(p)
        for r in rows['S09']:
            kp[('C4', 'S09', 'BTC', r[1])] = (r[3], emp(r[2]))
    return kp


def fire_keeps(D):
    """fid -> (coin, t); SIDE and C1F rows by (S, fid) -> (K, empty); Y3 keep rows by (S, fid) -> (A, K, empty)"""
    box = load(os.path.join(KEEP, 'FS_%s.pkl.gz' % D))
    fires = {f['fid']: (f['coin'], f['t']) for f in box['fires']}
    side = {}
    srows = box['side'][0] if isinstance(box['side'], tuple) else box['side']
    for s in ('S01', 'S02'):
        for r in srows[s]:
            side[(s, r[0])] = (r[3], emp(r[2]))
    c1f = {}
    b, _ = load(os.path.join(KEEP, 'c1f', 'C1F_%s.pkl.gz' % D))
    for s in ('S25', 'S25.engine_off'):
        for k, r in b[s].items():
            c1f[(s, k)] = (r[3], emp(r[2]))
    y3k = {}
    p = os.path.join(KEEP, 'y3', 'Y3_%s.pkl.gz' % D)
    if os.path.exists(p):
        out, _ = load(p)
        for s in BYFID['Y3']:
            for r in out.get(s, []):
                y3k[(s, r[0])] = (r[1], r[3], emp(r[2]))
    return fires, side, c1f, y3k


def day_of(u):
    """v2: the UTC day of a moment in us"""
    return datetime.datetime.fromtimestamp(u // US, datetime.timezone.utc).strftime('%Y%m%d')


def shift(d, k):
    return (datetime.date(int(d[:4]), int(d[4:6]), int(d[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


class NoFile(Exception):
    """v2: a day of a BOOK window without its engine list (CARD_WORDS_V7 rule 34)"""
    def __init__(self, d):
        super().__init__(d); self.d = d


def book_keeps(D):
    """v2, THE BOOK CHECK's rows: for each day d of D-8 to D, the engine list's file (has) and its fires in time order then the list's
    order, (fid, coin, t, side, the SIDE row's known_at), from the FIRES and SIDE keeps; the TRUTH_PATH S01 and S03 rows by fid from the
    TP keeps (work_WRD/keeps, as the WORDS build read them)"""
    if CODE not in sys.path:
        sys.path.insert(0, CODE)
    out = {}
    for k in range(8, -1, -1):
        d = shift(D, -k); box = load(os.path.join(KEEP, 'FS_%s.pkl.gz' % d))
        srows = box['side'][0] if isinstance(box['side'], tuple) else box['side']
        s1 = {r[0]: r for r in srows['S01']}
        order = sorted((f['t'], i, f['fid'], f['coin']) for i, f in enumerate(box['fires']))
        fires = [(fid, coin, t, s1[fid][2], s1[fid][3]) for t, i, fid, coin in order]
        tp = {}; q = os.path.join(KEEP, 'TP_%s.pkl.gz' % d)
        if os.path.exists(q):
            x = load(q); fids = [f['fid'] for f in x['fires']]
            tp = {fid: (r1, r3) for fid, r1, r3 in zip(fids, x['rows']['S01'], x['rows']['S03'])}
        out[d] = dict(has=bool(box['has']), fires=fires, tp=tp)
    return out


def book_model(folder):
    """v2: the reads of the WORDS edition that wrote the part (its banner): 'top' from prod_WORDS_v7 on (CARD_WORDS_V8 rule 33), else
    'path' (every fade from its TRUTH_PATH path)"""
    with gzip.open(os.path.join(L0B, folder, 'WORDS.tsv.gz'), 'rt') as f:
        banner = f.readline().strip()
    m = re.search(r'prod_WORDS_v(\d+)\.py (\w+)', banner)
    return ('top' if m and int(m.group(1)) >= 7 else 'path'), (m.group(0) if m else banner[:120])


class Store:
    """the input rows collected for PART W, over both days: market rows, C13 closes, fire rows by fid, TRUTH_PATH points"""
    def __init__(self):
        self.mk = {}; self.fid = {}; self.entry = {}; self.tpk = defaultdict(set); self.tpmax = {}


WORDS_INPUTS = ('A1', 'A4', 'C1', 'C4', 'C7', 'Z1', 'Z2', 'C2', 'C5', 'D5', 'C13', 'Y3', 'Y2', 'TRUTH_NET', 'LEVELS', 'TRUTH_PATH')


def census_day(D, folder, S, prods, counted, collect):
    """every row of each producer of prods in the folder: counters per name for a producer in counted; the inputs of PART W
    (or TRUTH_PATH's points) into S when collect"""
    D1 = d0(NEXT[D]); out = {}; wrows = []; t0 = time.time()
    for P in prods:
        p = os.path.join(L0B, folder, P + '.tsv.gz'); C = {}; n = 0; cnt = P in counted
        want = MKT.get(P, ()); wcoin = COIN_OF.get(P, 'MARKET'); bf = BYFID.get(P, ())
        with gzip.open(p, 'rt') as f:
            f.readline(); f.readline()
            for line in f:
                x = line.rstrip('\n').split('\t')
                if len(x) < 8:
                    x += [''] * (8 - len(x))
                name, coin, a, v, k, st, rs, fl = x[:8]; n += 1
                if cnt:
                    A = int(a); K = int(k) if k else None
                    c = C.get(name)
                    if c is None:
                        c = C[name] = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
                    c[0] += 1
                    if v == '':
                        c[10] += 1
                    if K is None:
                        c[12] += 1
                    elif K > A:
                        c[1] += 1; c[2] = max(c[2], K - A)
                    elif K < A:
                        c[3] += 1; c[4] = max(c[4], A - K)
                    else:
                        c[11] += 1
                    if 'fid=' in fl:
                        c[5] += 1
                        if K is not None and K < A:
                            c[6] += 1; c[7] = max(c[7], A - K)
                    if A >= D1:
                        c[8] += 1
                        if K is not None and K < D1:
                            c[9] += 1
                if not collect:
                    continue
                if P == 'WORDS':
                    wrows.append((name, coin, int(a), v, int(k), rs, fl))
                elif name in want and coin == wcoin:
                    S.mk[(P, name, coin, int(a))] = (int(k), v == '')
                elif P == 'C13' and name == 'S05':
                    S.mk[(P, name, coin, int(a))] = (int(k), v == '')
                elif bf and name in bf and 'fid=' in fl:
                    S.fid[(P, name, fid_of(fl))] = (int(a), int(k), v == '')
                elif P == 'TRUTH_PATH' and 'fid=' in fl:
                    fd = fid_of(fl); base = name.split('.')[0]
                    if base == 'S01' and 'STEP:ENTRY' in fl:
                        S.entry[fd] = int(a)
                    elif base in ('S02', 'S03', 'S04', 'S05'):
                        K = int(k); S.tpk[(fd, name)].add(K)
                        if name == 'S03':
                            S.tpmax[fd] = max(S.tpmax.get(fd, 0), K)
        if cnt:
            out[P] = C
        note('read %s %s: %d rows, %d names counted, %.1f s' % (folder, P, n, len(C), time.time() - t0))
    return out, wrows


def tp_check(S):
    """TRUTH_PATH points: K - e must be 3,600 s (S02, S04) or 14,400 s (S03, S05), e the fire's ENTRY row"""
    bad, ok, noentry = [], 0, 0
    for (fd, name), ks in S.tpk.items():
        e = S.entry.get(fd)
        if e is None:
            noentry += 1; continue
        W = 3600 * US if name.split('.')[0] in ('S02', 'S04') else 14400 * US
        for K in ks:
            if K is not None and K - e == W:
                ok += 1
            else:
                bad.append((fd, name, K, e))
    return ok, bad, noentry


TOK = re.compile(r'(?:^| )(f|raw|d|lab|g|v|s|qc|q|fc|drift|close|codes|best_plan)(?=[:=])')


def tokens(s):
    """the numbers of a word (rule 11) as (fn, clock, name, value)"""
    if not s:
        return []
    st = [m.start(1) for m in TOK.finditer(s)]; out = []
    for i, a in enumerate(st):
        tok = s[a:(st[i + 1] if i + 1 < len(st) else len(s))].strip()
        if tok.startswith('codes=') or tok.startswith('best_plan='):
            fn, _, val = tok.partition('='); out.append((fn, None, None, val)); continue
        fn, _, rest = tok.partition(':'); head, _, val = rest.partition('=')
        if fn in ('fc', 'drift'):
            c, _, nm = head.partition(':'); out.append((fn, int(c), nm, val))
        elif fn == 'close':
            out.append((fn, int(head), None, val))
        else:
            out.append((fn, None, head, val))
    return out


class Ctx:
    """the lookups of one day: the Store, the keeps, the WORDS rows of the day"""
    def __init__(self, D, S, fam, k22, fires, side, c1f, wk):
        self.D, self.S, self.fam, self.k22, self.fires, self.side, self.c1f, self.wk = D, S, fam, k22, fires, side, c1f, wk
        self.bk, self.model, self.wbm = None, 'path', {}                    # v2: the BOOK check's rows and the edition's reads

    # ---- v2: THE BOOK CHECK (the pieces WB S01 to S23 of WORDS's BOOK families) ----
    def span(self, a, b):
        """the fires with t in (a, b] of every day the span touches; a day without its engine list: NoFile (rule 34)"""
        out = []; d = day_of(a + 1)
        while d <= day_of(b):
            box = self.bk[d]
            if not box['has']:
                raise NoFile(d)
            out += [g for g in box['fires'] if a < g[2] <= b]
            d = shift(d, 1)
        return out

    def fade(self, g, t, m0):
        """(time, left out, label): the newest input of one fade read at t (m0 its last full minute end), by the edition's reads"""
        fid, coin, e, side, sk = g
        r1, r3 = self.bk[day_of(e)]['tp'][fid]
        if e + H4 <= t or self.model == 'path':
            return (r3[3], r3[2] is None, 'TRUTH_PATH.S03 %s %s' % (fid, 'closed' if e + H4 <= t else 'OPEN: its path, known at e + W'))
        if r1[2] is None:
            return (r1[3], True, 'TRUTH_PATH.S01 %s (empty)' % fid)
        if e >= m0:
            return (r1[3], False, 'TRUTH_PATH.S01 %s (entered at or after m0)' % fid)
        if side not in ('LONG', 'SHORT'):
            return (sk, True, 'SIDE.S01 %s (empty)' % fid)
        c = self.S.mk.get(('C13', 'S05', coin, m0))
        if c is None:
            return (m0, True, 'C13.S05 %s@%d (no row)' % (coin, m0 // US))
        if c[1]:
            return (c[0], True, 'C13.S05 %s@%d (empty)' % (coin, m0 // US))
        return (max(r1[3], c[0]), False, ('C13.S05 %s@%d' % (coin, m0 // US)) if c[0] >= r1[3] else 'TRUTH_PATH.S01 %s' % fid)

    def window(self, gs, t, m0, lab0):
        """rule 33b: the fades of a window read at t: their newest input; a fade left out puts the window at t; no fade: NO_FADE at t"""
        if not gs:
            return ('%s NO_FADE (no row read)' % lab0, t)
        best, left = None, False
        for g in gs:
            k, lo, lb = self.fade(g, t, m0); left = left or lo
            if best is None or k > best[1]:
                best = (lb, k)
        if left and t > best[1]:
            best = ('%s PATH_LEFT_OUT at t' % lab0, t)
        return best

    def streak(self, fid, t, law):
        """rule 44: back from t day by day to D-7, every coin's fades closed by t in their closing order then the fid: each read at its
        path's known_at (e + 14,400 s), a fade without a path skipped (known then), the walk ending at the first fade that did not fail
        (main: the close at 240 below 0; touch: the path's lowest at -1.5 or under); a day without its list, or reaching D-7: its 00:00"""
        lab0 = 'WB.S03 %s' % fid; d = day_of(t); best = [None]

        def up(lb, k):
            if best[0] is None or k > best[0][1]:
                best[0] = (lb, k)
        for back in range(0, 8):
            dd = shift(d, -back); box = self.bk[dd]
            if not box['has']:
                up('%s NO_FILE: no engine list of %s' % (lab0, dd), d0(dd)); return best[0]
            gs = sorted([g for g in box['fires'] if g[0] != fid and g[2] + H4 <= t], key=lambda g: (g[2], g[0]))
            for g in reversed(gs):
                r1, r3 = box['tp'][g[0]]
                up('TRUTH_PATH.S03 %s (closed%s)' % (g[0], ', empty' if r3[2] is None else ''), r3[3])
                if r3[2] is None:
                    continue
                P = r3[2]
                failed = (P.v(P.lo_q[-1]) <= Fraction(-3, 2)) if law == 'touch' else (P.v(P.closes[240]) < 0)
                if not failed:
                    return best[0]
        up('%s NOT_FILLED: the walk reached D-7' % lab0, d0(shift(d, -7)))
        return best[0]

    def wb(self, Sx, law, fid, t):
        """(label, N) of the piece WB Sx of fire fid at t (CARD_WORDS_V7 rules 34 to 36 and 44; V8 rule 33 for the 'top' reads)"""
        law = law if law in ('closed', 'touch') else 'main'; key = (Sx, law, fid, t)
        if key in self.wbm:
            return self.wbm[key]
        n = int(Sx[1:]); m0 = t - t % MIN; lab0 = 'WB.%s %s' % (Sx, fid)
        try:
            if n == 3:
                r = self.streak(fid, t, law)
            elif n in (1, 2):
                gs = [g for g in self.span(t - H4, t) if g[0] != fid and g[2] < t]
                r = (lab0 + ' a count, at t', t) if n == 1 else self.window(gs, t, m0, lab0)
            elif 4 <= n <= 15:
                side = 'LONG' if n <= 9 else 'SHORT'; w = ('4h', '1d', '7d')[((n - 4) % 6) // 2]
                gs = [g for g in self.span(t - RES_W[w], t) if g[0] != fid and g[3] == side]
                if law == 'closed':
                    gs = [g for g in gs if g[2] + H4 <= t]
                r = (lab0 + ' a count, at t', t) if n % 2 == 0 else self.window(gs, t, m0, lab0)
            elif n in (16, 17):
                w = '1d' if n == 16 else '7d'; sp = self.span(t - RES_W[w], t)
                gl = [g for g in sp if g[0] != fid and g[3] == 'LONG' and (law != 'closed' or g[2] + H4 <= t)]
                gh = [g for g in sp if g[0] != fid and g[3] == 'SHORT' and (law != 'closed' or g[2] + H4 <= t)]
                if not gl or not gh:
                    r = (lab0 + ' NO_FADE (no row read)', t)
                else:
                    a, b = self.window(gl, t, m0, lab0), self.window(gh, t, m0, lab0); r = a if a[1] >= b[1] else b
            else:
                side = 'LONG' if n <= 20 else 'SHORT'
                gs = [g for g in self.span(t - H4, t) if g[0] != fid and g[3] == side]
                r = (lab0 + ' a count, at t', t) if (n - 18) % 3 == 0 else self.window(gs, t, m0, lab0)
        except NoFile as z:
            r = ('%s NO_FILE: no engine list of %s' % (lab0, z.d), d0(z.d))
        self.wbm[key] = r
        return r


    def mk(self, P, Sx, u):
        coin = COIN_OF.get(P, 'MARKET'); key = (P, Sx, coin, u)
        r = self.S.mk.get(key)
        src = 'sealed'
        if r is None and key in self.k22:
            r = self.k22[key]; src = 'keep22'
        if r is None:
            return ('UNRES', '%s.%s@%d no row' % (P, Sx, u // US))
        return ('%s.%s@%d%s%s' % (P, Sx, u // US, '' if src == 'sealed' else ' ' + src, ' (empty)' if r[1] else ''), r[0])

    def meas(self, F, m, u, fid, t, law='main'):
        if m not in F['meas']:
            return [('UNRES', 'name %s not mapped' % m)]
        P, Sx = F['meas'][m]
        if P in MKT:
            out = [self.mk(P, Sx, u)]
            if m in F['stat']:
                out.append(self.mk(F['stat'][m][0], F['stat'][m][1], u))
            return out
        if P == 'WM':
            return [self.mk('C1', 'S16', u) if Sx in ('S01', 'S02', 'S03') else self.mk('C7', 'S06', u)]
        if P == 'WF':
            return [('WF facts@t', t)]
        if P in ('Y3', 'Y2', 'TN', 'LV7'):
            PP = {'TN': 'TRUTH_NET', 'LV7': 'LEVELS'}.get(P, P)
            sx = Sx + '.present_off' if (law == 'present' and P == 'Y3') else Sx
            r = self.S.fid.get((PP, sx, fid))
            return [('UNRES', '%s.%s %s no row' % (PP, sx, fid))] if r is None else \
                   [('%s.%s %s%s' % (PP, sx, fid, ' (empty)' if r[2] else ''), r[1])]
        if P == 'SIDE':
            r = self.side.get((Sx, fid))
            return [('UNRES', 'SIDE %s none' % fid)] if r is None else [('SIDE.%s %s keep' % (Sx, fid), r[0])]
        if P == 'C1F':
            r = self.c1f.get((Sx, fid))
            return [('UNRES', 'C1F %s none' % fid)] if r is None else [('C1F.%s %s keep' % (Sx, fid), r[0])]
        if P == 'WS':
            k = self.S.tpmax.get(fid)
            return [('UNRES', 'TP S03 %s none' % fid)] if k is None else [('TRUTH_PATH.S03 %s last point' % fid, k)]
        if P == 'WB' and self.bk is not None:
            return [self.wb(Sx, law, fid, t)]                                 # v2: THE BOOK CHECK
        return [('UNRES', 'piece %s.%s' % (P, Sx))]

    def lab(self, F2, u, coin, t, fid):
        G = self.fam.get(F2)
        if G is None:
            return ('UNRES', 'lab %s unknown' % F2)
        key = (F2, 'MARKET', u, None) if G['scope'] != 'fire' else (F2, coin, t, fid)
        r = self.wk.get(key)
        return ('UNRES', 'lab %s no row' % F2) if r is None else ('WORDS.%s@%d' % (F2, key[2] // US), r[1])

    def resolve(self, F, toks, u, m0, coin, t, fid, law='main'):
        """[(label, K)] for the reads named; unresolved as ('UNRES', why); floors counted apart"""
        out, floors = [], 0
        for fn, c, nm, val in toks:
            if fn in ('f', 'raw', 'v', 's', 'qc', 'q'):
                out += self.meas(F, nm, u, fid, t, law)
            elif fn == 'fc':
                if nm not in F['meas']:
                    out.append(('UNRES', 'fc %s not mapped' % nm)); continue
                P, Sx = F['meas'][nm]; out.append(self.mk(P, Sx, m0 + c * MIN))
            elif fn == 'lab':
                out.append(self.lab(nm, u, coin, t, fid))
            elif fn == 'g':
                for mb in GROUP.get(nm, ()):
                    out += self.meas(F, mb, u, fid, t, law)
            elif fn == 'drift':
                for mb in GROUP.get(nm, ()):
                    P, Sx = F['meas'][mb]; out += [self.mk(P, Sx, m0), self.mk(P, Sx, m0 + c * MIN)]
            elif fn == 'close':
                r = self.S.mk.get(('C13', 'S05', coin, m0 - c * MIN))
                out.append(('UNRES', 'close %d none' % c) if r is None else ('C13.S05 %s@%d' % (coin, (m0 - c * MIN) // US), r[0]))
            elif fn == 'codes':
                G = self.fam['CODES']
                for mb in G['meas']:
                    out += self.meas(G, mb, u, fid, t, law)
            elif fn == 'best_plan':
                for k in range(1, 81):
                    r = self.S.fid.get(('TRUTH_NET', 'S%02d' % k, fid))
                    if r is not None:
                        out.append(('TRUTH_NET.S%02d %s' % (k, fid), r[1]))
            elif fn == 'd':
                floors += 1
        return out, floors


def kmax(pairs):
    best, lab, unres = None, '', []
    for lb, k in pairs:
        if lb == 'UNRES':
            unres.append(k); continue
        if k is not None and (best is None or k > best):
            best, lab = k, lb
    return best, lab, unres


def as_toks(reads, cend=240):
    """a rule text's reads as tokens; fc at every clock 15 to cend"""
    out = []
    for fn, nm, ex in reads:
        if fn == 'fc':
            out += [('fc', c, nm, '') for c in range(15, cend + 1, 15)]
        elif fn == 'drift':
            out.append(('drift', ex, nm, ''))
        elif fn == 'close':
            out += [('close', j, None, '') for j in range(0, ex + 1)]
        else:
            out.append((fn, None, nm, ''))
    return out


def truth_rule(text, A, v, cx, F):
    """(N_lo, N_up, label, unres) of a market truth label's rule row (rules 13 to 17; E1_LABELS_V2 PATH-FUEL, PATH-BTCTURN)"""
    m0 = A - H4
    if not text or text.strip() == 'else':
        return None, None, 'no read', []
    ml = re.search(r"if lab\('([^']+)'\) == '([^']+)' else None", text)
    lab = cx.lab(ml.group(1), m0, None, None, None); lk = lab[1]
    if lab[0] == 'UNRES':
        return None, None, 'lab', [lk]
    lv = cx.wk.get((ml.group(1), 'MARKET', m0, None))[0]
    if lv != ml.group(2):
        return lk, lk, lab[0] + ' (lab only)', []
    names = FC_RE.findall(text); listy = ('max([' in text) or ('min([' in text)
    cend = int(v) if v.isdigit() else 240
    allr = [lab]; last = [lab]
    for c in range(15, cend + 1, 15):
        for i, nm in enumerate(names):
            P, Sx = F['meas'][nm]; r = cx.mk(P, Sx, m0 + c * MIN); allr.append(r)
            if c == cend and (listy or v.isdigit() or i == 0):
                last.append(r)
    nup, lup, u1 = kmax(allr); nlo, llo, u2 = kmax(last)
    return nlo, nup, lup, u1 + u2


def word_N(cx, F, fam_name, coin, A, fid, u, m0, t, nums):
    """the exact N of a family word from its numbers (W1)"""
    toks = tokens(nums)
    pairs, floors = cx.resolve(F, toks, u, m0, coin, t, fid)
    n, lab, unres = kmax(pairs)
    return n, lab, unres, len(toks), floors


def bound_N(cx, F, fam_name, texts_of, coin, A, fid, u, m0, t, law='main', cend=240):
    """N_up over every read the family's rule texts can make at the moment (W3)"""
    toks = []
    for tx in texts_of:
        toks += as_toks(text_reads(tx), cend)
    pairs, floors = cx.resolve(F, toks, u, m0, coin, t, fid, law)
    if law == 'present':
        pairs += cx.resolve(F, toks, u, m0, coin, t, fid, 'main')[0]
    return kmax(pairs)


_TR = {}


def reads_of(tx):
    if tx not in _TR:
        _TR[tx] = text_reads(tx)
    return _TR[tx]


def fam_texts(fam_name, texts, vtext):
    out = [tx for s, tx in texts.items() if s.split('/')[0] == fam_name and tx]
    for s, d in vtext.items():
        if s.split('/')[0] == fam_name:
            out += list(d.values())
    return out


def new_stat():
    return dict(rows=0, next=0, k_after=0, k_eq=0, k_before=0, exact_clean=0, exact_la=0, bound_clean=0, undecided=0,
                noinput=0, unres_only=0, err=0, partial=0, la_gap=0, la_in='', und_gap=0, und_in='', fire_before_t=0,
                fire_gap=0, n_next=0, truth_t_off=0)


def classify(D, wrows, cx, fam, texts, vtext):
    """every WORDS row of D: (stats per name, LOOK-AHEAD rows, UNDECIDED rows)"""
    D1 = d0(NEXT[D]); nums = {}; ftx = {}
    for (name, coin, A, v, K, rs, fl) in wrows:
        if name.endswith('.nums'):
            nums[(name[:-5], coin, A, fid_of(fl))] = v
    st = {}; la = []; und = []; errs = 0
    for (name, coin, A, v, K, rs, fl) in wrows:
        fn = re.split(r'[./]', name, 1)[0]
        c = st.get(name)
        if c is None:
            c = st[name] = new_stat()
        c['rows'] += 1; c['next'] += A >= D1
        c['k_after'] += K > A; c['k_eq'] += K == A; c['k_before'] += K < A
        try:
            F = fam[fn]; fid = fid_of(fl) if F['scope'] == 'fire' else None
            if fid is not None:
                fcoin, t = cx.fires[fid]; m0 = t - t % MIN; u = m0
                if fn in TRUTH_FIRE and A != t + H4:
                    c['truth_t_off'] += 1
                if K < t:
                    c['fire_before_t'] += 1; c['fire_gap'] = max(c['fire_gap'], (t - K) / US)
            elif fn in TRUTH_MKT:
                t, m0, fcoin = None, A - H4, coin; u = m0
            else:
                t, m0, u, fcoin = None, A, A, coin
            kind = 'word' if name == fn else 'nums' if name == fn + '.nums' else 'nostate' if name == fn + '.nostate_off' \
                else 'rule' if '/' in name else 'variant'
            law = name.rsplit('.', 1)[1][:-4] if kind == 'variant' else 'main'
            main_v = cx.wk.get((fn, coin, A, fid), ('', 0))[0]
            nlo = nup = None; lab = ''; unres = []; mode = 'bound'
            if fn == 'CODES':
                pairs, _ = cx.resolve(F, [('codes', None, None, '')], u, m0, fcoin, t, fid)
                nup, lab, unres = kmax(pairs); nlo = nup; mode = 'exact'
            elif kind in ('word', 'nums') or (kind == 'nostate' and main_v == v and v != ''):
                ns = nums.get((fn, coin, A, fid), '')
                if ns:
                    n, lab, unres, nt, fl_ = word_N(cx, F, fn, fcoin, A, fid, u, m0, t, ns); nlo = nup = n; mode = 'exact'
                elif main_v != '':
                    mode = 'noinput'
            elif kind == 'rule' and fn in TRUTH_MKT:
                tx = texts.get(name)
                nlo, nup, lab, unres = truth_rule(tx, A, v, cx, F)
                if v == '' and nup is not None:
                    nlo = cx.lab(re.search(r"lab\('([^']+)'\)", tx).group(1), m0, None, None, None)[1]
                mode = 'noinput' if (nup is None and not unres) else 'truth'
            elif kind == 'rule' and (not texts.get(name) or texts.get(name).strip() == 'else'):
                mode = 'noinput'
            if mode == 'bound':
                if kind == 'rule':
                    txs = [texts.get(name)]
                else:
                    if fn not in ftx:
                        ftx[fn] = fam_texts(fn, texts, vtext)
                    txs = ftx[fn]
                toks = []
                for tx in txs:
                    if tx:
                        toks += as_toks(reads_of(tx))
                pairs, _ = cx.resolve(F, toks, u, m0, fcoin, t, fid, law)
                if law == 'present':
                    pairs += cx.resolve(F, toks, u, m0, fcoin, t, fid, 'main')[0]
                nup, lab, unres = kmax(pairs); nlo = None
            if unres:
                c['partial'] += 1
            if nup is not None and nup >= D1:
                c['n_next'] += 1
            if mode == 'noinput':
                c['noinput'] += 1
            elif nup is None and nlo is None:
                c['unres_only' if unres else 'noinput'] += 1
            elif mode in ('exact', 'truth') and nlo is not None and K < nlo:
                c['exact_la'] += 1; g = (nlo - K) / US
                if g > c['la_gap']:
                    c['la_gap'], c['la_in'] = g, lab
                la.append((D, name, coin, A, K, nlo, lab, g, fl))
            elif K >= (nup if nup is not None else nlo):
                c['exact_clean' if mode in ('exact', 'truth') else 'bound_clean'] += 1
            else:
                c['undecided'] += 1; g = ((nup if nup is not None else nlo) - K) / US
                if g > c['und_gap']:
                    c['und_gap'], c['und_in'] = g, lab
                und.append((D, name, coin, A, K, nup, lab, g, fl))
        except Exception as z:
            c['err'] += 1; errs += 1
            if errs <= 20:
                note('ERR %s %s %s %s: %r %s' % (D, name, coin, A, z, ' | '.join(traceback.format_exc().splitlines()[-3:])))
    return st, la, und


def wtsv(path, header, rows):
    with open(path, 'x') as f:
        f.write('\t'.join(header) + '\n')
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')


CEN_H = ('day', 'producer', 'name', 'rows', 'k_after_asof', 'max_after_s', 'k_before_asof', 'max_before_s', 'fire_rows',
         'fire_k_before_asof', 'fire_max_before_s', 'asof_on_next_day', 'of_them_k_before_next_day', 'empty', 'k_equal_asof',
         'no_known_at')
W_KEYS = ('rows', 'next', 'k_after', 'k_eq', 'k_before', 'exact_clean', 'exact_la', 'bound_clean', 'undecided', 'noinput',
          'unres_only', 'err', 'partial', 'la_gap', 'la_in', 'und_gap', 'und_in', 'fire_before_t', 'fire_gap', 'n_next',
          'truth_t_off')


def main():
    global L0B, DAYS, NEXT
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--producer', required=True)
    ap.add_argument('--root', default=L0B); ap.add_argument('--days', default=','.join('%s:%s' % x for x in DAYS))
    a = ap.parse_args(); P = a.producer; os.mkdir(a.out); t0 = time.time()
    L0B = a.root; DAYS = tuple(tuple(x.split(':', 1)) for x in a.days.split(',') if x)               # v2: --root and --days
    NEXT = {D: shift(D, 1) for D, _ in DAYS}
    note('lah_lookahead_v2 --producer %s --out %s --root %s --days %s' % (P, a.out, L0B, a.days))
    S = Store(); cen = {}; wr = {}
    prods = ('WORDS',) + WORDS_INPUTS if P == 'WORDS' else (P,)
    for D, folder in DAYS:
        cen[D], wr[D] = census_day(D, folder, S, prods, {P}, P in ('WORDS', 'TRUTH_PATH'))
    rows = []
    for D, folder in DAYS:
        for nm in sorted(cen[D].get(P, {})):
            c = cen[D][P][nm]
            rows.append((folder, P, nm, c[0], c[1], c[2] / US, c[3], c[4] / US, c[5], c[6], c[7] / US, c[8], c[9], c[10], c[11],
                         c[12]))
    wtsv(os.path.join(a.out, 'CENSUS_ROWS_%s.tsv' % P), CEN_H, rows)
    if P == 'TRUTH_PATH':
        ok, bad, noentry = tp_check(S)
        note('TRUTH_PATH points (both days): %d (fire, name, known_at) at e + W; %d not; %d groups without an ENTRY row'
             % (ok, len(bad), noentry))
        wtsv(os.path.join(a.out, 'TRUTH_PATH_NOT_E_PLUS_W.tsv'), ('fid', 'name', 'known_at_us', 'entry_us'), bad)
    if P == 'WORDS':
        fam, texts, vtext = settings()
        note('settings: %d families, %d rule rows, %d without a text' % (len(fam), len(texts), sum(1 for v in texts.values() if not v)))
        kv = defaultdict(lambda: [0, 0, 0, 0])
        for D, _ in DAYS:
            for key, (K, e) in keep_rows(D).items():
                s = S.mk.get(key); g = kv[(D, key[0], key[1])]; g[0] += 1
                if s is None:
                    g[3] += 1
                elif s[0] != K:
                    g[1] += 1
                elif s[1] != e:
                    g[2] += 1
        k22 = keep_rows('20260722')
        note('keeps of 22 Jul (D+1 of 21 Jul): %d rows' % len(k22))
        yv = []
        for D, folder in DAYS:
            fires, side, c1f, y3k = fire_keeps(D)
            same = diff = miss = 0
            for (s, fd), (A, K, e) in y3k.items():
                r = S.fid.get(('Y3', s, fd))
                if r is None:
                    miss += 1
                elif (r[0], r[1], r[2]) == (A, K, e):
                    same += 1
                else:
                    diff += 1
            yv.append((D, 'Y3', 'S22-S26 and present_off', same + diff + miss, diff, 0, miss))
            wk = {}
            for (name, coin, A, v, K, rs, fl) in wr[D]:
                wk[(name, coin, A, fid_of(fl))] = (v, K)
            cx = Ctx(D, S, fam, k22 if D == '20260721' else {}, fires, side, c1f, wk)
            cx.bk = book_keeps(D); cx.model, ban = book_model(folder)                          # v2: THE BOOK CHECK
            note('BOOK CHECK %s: the reads of %s (%s); FIRES, SIDE and TRUTH_PATH keeps of %s to %s' % (folder, ban, cx.model, shift(D, -8), D))
            st, la, und = classify(D, wr[D], cx, fam, texts, vtext)
            wtsv(os.path.join(a.out, 'WORDS_NAMES_%s.tsv' % D), ('day', 'name') + W_KEYS,
                 [(folder, nm) + tuple(st[nm][k] for k in W_KEYS) for nm in sorted(st)])
            wtsv(os.path.join(a.out, 'WORDS_LOOKAHEAD_ROWS_%s.tsv' % D), ('day', 'name', 'coin', 'as_of_us', 'known_at_us',
                 'newest_input_known_at_us', 'newest_input', 'gap_s', 'flags'), la)
            wtsv(os.path.join(a.out, 'WORDS_UNDECIDED_ROWS_%s.tsv' % D), ('day', 'name', 'coin', 'as_of_us', 'known_at_us',
                 'bound_us', 'bound_input', 'gap_s', 'flags'), und)
            tot = defaultdict(int)
            for nm in st:
                for k in ('rows', 'exact_clean', 'exact_la', 'bound_clean', 'undecided', 'noinput', 'unres_only', 'err',
                          'partial', 'next', 'n_next', 'fire_before_t', 'truth_t_off', 'k_after'):
                    tot[k] += st[nm][k]
            note('WORDS %s: %s' % (folder, ' '.join('%s=%d' % kv_ for kv_ in sorted(tot.items()))))
            bt = defaultdict(int)
            for nm in st:
                if re.split(r'[./]', nm, 1)[0] in BOOK_FAMS:
                    for k in ('rows', 'exact_clean', 'exact_la', 'bound_clean', 'undecided', 'noinput', 'unres_only', 'err', 'partial'):
                        bt[k] += st[nm][k]
            note('BOOK CHECK %s (%s reads): %s' % (folder, cx.model, ' '.join('%s=%d' % kv_ for kv_ in sorted(bt.items()))))
        wtsv(os.path.join(a.out, 'KEEP_VS_SEALED.tsv'), ('day', 'producer', 'setting', 'keep_rows', 'known_at_differs',
             'emptiness_differs', 'no_sealed_row'), [k + tuple(v) for k, v in sorted(kv.items())] + yv)
    note('done in %.1f s' % (time.time() - t0))
    with open(os.path.join(a.out, 'LOG.txt'), 'x') as f:
        f.write('\n'.join(LOG) + '\n')


if __name__ == '__main__':
    main()
