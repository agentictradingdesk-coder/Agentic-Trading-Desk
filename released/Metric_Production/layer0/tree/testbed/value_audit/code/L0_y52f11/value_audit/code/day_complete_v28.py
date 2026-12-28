#!/usr/bin/env python3
"""day_complete_v28.py (HCK2 for the JUDGE, 7 Oct 2026; PAPER F258) = code/day_complete_v27.py (2ed8e5048c9e5425), imported whole and checked
by its sha16 (another file stops the run), plus ONLY (the JUDGE, FOR HCK2 11:43:15Z: 'cut its wall: the parts read once for every check, the
CLOCK cache kept; the same verdicts on 20 and 21 Jul r7 as the proof'): ONE READ OF EACH PART. v17's scan of a part (scan_file, copied below
line for line, with three marked hooks) also makes, in the same pass over the same lines:
  (a) v22's CLOCK count of the part (clock_part, line for line), written to v22's own cache file <cache>/<F>/CLOCK_<P>_<file sha16>_<v22 sha16>.pkl,
      which v22's clock_task then reads ('from the cache'): the CLOCK cache kept, filled by the scan;
  (b) LAH's census of the part (lah_lookahead_v2 census_day for the one producer, its 13 counters per name; for TRUTH_PATH its points and
      v19's tp_check), written to <cache>/<F>/LAH28_<P>_<size>_<mtime ns>_<this file's sha16>.pkl, which v19's lah_task then reads.
  A line LAH's text reading could read otherwise (a byte past ASCII, a carriage return) or a row either would stop on: no file for that part,
  and the check reads the part itself as before; so does every check when the scan came from v17's cache. The IDENTITY scans
  (d2d_rows_v1 on 7 parts) still read their parts. Every rule, row and verdict is v27's. Run it with --workers 4 (the live share).
USE: every mode of v27; --selftest (v27's, then F: the fold against v17 scan_file, v22 clock_part and v19 lah_task on planted parts);
--fold-selftest (F alone). d2: the CLOCK count of a plain as_of inline (on_clock's own test), no max() calls. d3: a row of 8 fields is counted at the end of the
scan's own row, from the scan's own fields (its as_of and known_at numbers, its flags), no second split and no second int(); any other row
the d2 way. d4: --only (v17's run_day_only) hands the cache over too, so parts scanned as they land leave all three results.
d5: v17's scan loop made lean (no tuple of the row's key and no slice of the row before, bm_set and _num inline), its output equal
(the F selftest; a job compares every part of 20 and 21 Jul r7).
"""
import sys, os, re, gzip, pickle, time, hashlib, collections, importlib.util, tempfile


def _sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def _first(cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]


HERE = os.path.dirname(os.path.abspath(__file__))
CODE = HERE if os.path.isfile(os.path.join(HERE, 'day_complete_v27.py')) else _first(
    ('${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code',
     os.path.expanduser('~/mnt/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code')))
V27_FILE, V27_SHA16 = os.path.join(CODE, 'day_complete_v27.py'), '3a60e6a47c71cf02'


def _load(name, path, want):
    s = _sha16(path)
    if s != want:
        raise SystemExit('STOP %s: sha16 %s, %s expected' % (path, s, want))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


V27 = _load('day_complete_v27', V27_FILE, V27_SHA16)          # v27 loads v26 ... v17, each by sha16
V26, V25, V24, V23, V22, V21, V20, V17 = V27.V26, V27.V25, V27.V24, V27.V23, V27.V22, V27.V21, V27.V20, V27.V17
V19 = V20.V19; LAH = V19.LAH
ME28 = _sha16(os.path.abspath(__file__))
ME22 = V22._sha16(os.path.abspath(V22.__file__))           # the key v22's clock_days gives its cache files
OC = (b'0', b'5')                                            # d2: v22 on_clock's two digits
INF2 = (float('inf'), float('-inf'))                         # d5
ENV = 'DC28_CACHE'                                           # the scan cache, handed to the pool's workers
TPW = (LAH.MKT.get('TRUTH_PATH', ()), LAH.COIN_OF.get('TRUTH_PATH', 'MARKET'), LAH.BYFID.get('TRUTH_PATH', ()))
for _n in ('d0_us', 'sha16_bytes', 'HEADER', 'lines_of', 'G', 'TP_W', 'PATH_STEP', 'MIN_US', 'bm_set', '_num', '_or'):
    globals()[_n] = getattr(V17, _n)                         # the names v17's scan_file reads, v17's own


# ---------------------------------------------------------------- the fold: CLOCK's count and LAH's census in the scan's pass
def _fold_init(path):
    """(CK, LC, LS, LTP, LD1, w): CLOCK counts, LAH counters, LAH's Store for TRUTH_PATH, is TRUTH_PATH, LAH's D1, where to write; all off
    when no cache was handed over"""
    cache = os.environ.get(ENV)
    if not cache:
        return None, None, None, False, 0, None
    P = os.path.basename(path)[:-len('.tsv.gz')]; F = os.path.basename(os.path.dirname(path)); st = os.stat(path)
    w = {'cache': cache, 'F': F, 'P': P, 'stat': (st.st_size, st.st_mtime_ns)}
    try:
        D1 = LAH.d0(V17.next_day(F[:8]))                    # as v19's lah_task: LAH.NEXT[D] = next_day(D), D = F[:8]
    except Exception:
        return {}, None, None, False, 0, w
    tp = P == 'TRUTH_PATH'
    return {}, {}, (LAH.Store() if tp else None), tp, D1, w


def _ck_add(CK, name, coin, a, fl):
    """v22 clock_part's count of one row"""
    x = CK.get(name)
    if x is None:
        x = CK[name] = [0, 0, 0, 0, 0, 0, set(), None]
    x[0] += 1
    if b'AT:' in fl:
        x[5] += 1
    if V22.on_clock(a):
        x[1] += 1
    elif b'fid=' in fl:
        x[2] += 1
    elif b'pid=' in fl:
        x[3] += 1
    else:
        x[4] += 1; x[6].add(coin.decode('utf-8', 'replace'))
        if x[7] is None:
            x[7] = int(a)


def _fold_head(CK, LC, line):
    """the banner and the header line: clock_part's rules on them; LAH reads them as text (readline)"""
    if CK is not None:
        try:
            if line[:1] != b'#':
                f = line.split(b'\t', 3)
                if len(f) >= 4 and f[2] != b'as_of_us':
                    _ck_add(CK, f[0], f[1], f[2], line.rsplit(b'\t', 1)[-1])
        except Exception:
            CK = None
    if LC is not None and (b'\r' in line or not line.isascii()):
        LC = None
    return CK, LC


def _fold_row(CK, LC, LS, LTP, LD1, line, t):
    """one row after the header: clock_part's count (its split(b'\t', 3) fields are t's first three, its flags t's last); LAH census_day's
    counters (its row padded to 8 fields, fields 0 to 7), and for TRUTH_PATH its collect branch, in census_day's order"""
    if CK is not None:
        try:
            if line[:1] != b'#' and len(t) >= 4 and t[2] != b'as_of_us':
                a, fl = t[2], t[-1]
                if len(a) >= 7 and a.isdigit():                       # d2: v22 on_clock on a plain number of 7 digits or more, inline
                    x = CK.get(t[0])
                    if x is None:
                        x = CK[t[0]] = [0, 0, 0, 0, 0, 0, set(), None]
                    x[0] += 1
                    if b'AT:' in fl:
                        x[5] += 1
                    if a[-6:] == b'000000' and a[-7:-6] in OC:
                        x[1] += 1
                    elif b'fid=' in fl:
                        x[2] += 1
                    elif b'pid=' in fl:
                        x[3] += 1
                    else:
                        x[4] += 1; x[6].add(t[1].decode('utf-8', 'replace'))
                        if x[7] is None:
                            x[7] = int(a)
                else:
                    _ck_add(CK, t[0], t[1], a, fl)
        except Exception:
            CK = None
    if LC is not None:
        try:
            if b'\r' in line or not line.isascii():
                raise ValueError('LAH reads this line as text otherwise')
            x = t if len(t) >= 8 else t + [b''] * (8 - len(t))
            name, a, v, k, fl = x[0], x[2], x[3], x[4], x[7]
            A = int(a); K = int(k) if k else None
            c = LC.get(name)
            if c is None:
                c = LC[name] = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
            c[0] += 1
            if v == b'':
                c[10] += 1
            if K is None:
                c[12] += 1
            elif K > A:
                c[1] += 1
                if K - A > c[2]:
                    c[2] = K - A
            elif K < A:
                c[3] += 1
                if A - K > c[4]:
                    c[4] = A - K
            else:
                c[11] += 1
            if b'fid=' in fl:
                c[5] += 1
                if K is not None and K < A:
                    c[6] += 1
                    if A - K > c[7]:
                        c[7] = A - K
            if A >= LD1:
                c[8] += 1
                if K is not None and K < LD1:
                    c[9] += 1
            if LTP:
                sn, sc, sfl = name.decode(), x[1].decode(), fl.decode(); want, wcoin, bf = TPW
                if sn in want and sc == wcoin:
                    LS.mk[('TRUTH_PATH', sn, sc, int(a))] = (int(k), v == b'')
                elif bf and sn in bf and 'fid=' in sfl:
                    LS.fid[('TRUTH_PATH', sn, LAH.fid_of(sfl))] = (int(a), int(k), v == b'')
                elif 'fid=' in sfl:
                    fd = LAH.fid_of(sfl); base = sn.split('.')[0]
                    if base == 'S01' and 'STEP:ENTRY' in sfl:
                        LS.entry[fd] = int(a)
                    elif base in ('S02', 'S03', 'S04', 'S05'):
                        K2 = int(k); LS.tpk[(fd, sn)].add(K2)
                        if sn == 'S03':
                            LS.tpmax[fd] = max(LS.tpmax.get(fd, 0), K2)
        except Exception:
            LC = None
    return CK, LC


def _fold_tp(LS, x):
    """census_day's collect branch for TRUTH_PATH, one row of 8 fields"""
    name, a, v, k, fl = x[0], x[2], x[3], x[4], x[7]
    sn, sc, sfl = name.decode(), x[1].decode(), fl.decode(); want, wcoin, bf = TPW
    if sn in want and sc == wcoin:
        LS.mk[('TRUTH_PATH', sn, sc, int(a))] = (int(k), v == b'')
    elif bf and sn in bf and 'fid=' in sfl:
        LS.fid[('TRUTH_PATH', sn, LAH.fid_of(sfl))] = (int(a), int(k), v == b'')
    elif 'fid=' in sfl:
        fd = LAH.fid_of(sfl); base = sn.split('.')[0]
        if base == 'S01' and 'STEP:ENTRY' in sfl:
            LS.entry[fd] = int(a)
        elif base in ('S02', 'S03', 'S04', 'S05'):
            K2 = int(k); LS.tpk[(fd, sn)].add(K2)
            if sn == 'S03':
                LS.tpmax[fd] = max(LS.tpmax.get(fd, 0), K2)


def _put(p, obj):
    try:
        with open(p, 'xb') as fh:
            pickle.dump(obj, fh, protocol=4)
    except FileExistsError:
        pass


def _fold_end(w, CK, LC, LS, LTP, M):
    """the two results into their cache files (a file already there is kept)"""
    if not w:
        return
    d = os.path.join(w['cache'], w['F']); os.makedirs(d, exist_ok=True)
    if CK is not None:
        _put(os.path.join(d, 'CLOCK_%s_%s_%s.pkl' % (w['P'], M['file_sha16'], ME22)), dict((k.decode('utf-8', 'replace'), v) for k, v in CK.items()))
    if LC is not None:
        tp = None
        if LTP:                                                  # v19's lah_task on TRUTH_PATH, line for line
            ok, bad, noentry = LAH.tp_check(LS)
            noent = collections.Counter(name for (fd, name) in LS.tpk if LS.entry.get(fd) is None)
            tp = (ok, dict(collections.Counter(b[1] for b in bad)), dict(noent), [tuple(str(x) for x in b) for b in bad[:12]])
        _put(os.path.join(d, 'LAH28_%s_%d_%d_%s.pkl' % (w['P'], w['stat'][0], w['stat'][1], ME28)),
             {'names': dict((k.decode('utf-8'), v) for k, v in LC.items()), 'tp': tp})


# ---------------------------------------------------------------- v17's scan_file, with the hooks marked v28, its loop made lean (d5): the same output
def scan_file(path, D, split=False, tp=False):
    """{meta, faults, examples, groups{(name, coin): stats}} of one l0b part file; split (v11 (a), the shapes): a row with a fid goes to
    its group's fire group; tp (v12 (1), TRUTH_PATH): a path point known after its as_of is held until e of its fid is read (notes)"""
    raw = open(path, 'rb').read(); th = hashlib.sha256(); d0 = d0_us(D)
    M = {'file_sha16': sha16_bytes(raw), 'bytes': len(raw), 'rows': 0, 'banner': '', 'header_ok': False, 'unsorted': 0, 'bad_fields': 0}
    F = collections.Counter(); EX = collections.defaultdict(list); groups = {}
    cur = None; g = None; la2 = None; nrows = 0; first = True; hdr = True; run = set()    # d5: la2 the as_of of the row before (v17's last[2])
    CK, LC, LS, LTP, LD1, LW = _fold_init(path)                    # v28: CLOCK's count and LAH's census, in this one pass
    pend = {}; entry = collections.defaultdict(set)        # v12 (1): the held path points by (fid, known_at - W); e of each fid

    def fault(kind, t):
        F[kind] += 1
        if len(EX[kind]) < 5:
            EX[kind].append('\t'.join(x.decode('utf-8', 'replace') for x in t))

    for ls in lines_of(raw, th):
        for line in ls:
            if first or hdr:                                              # v28: the banner and the header line
                CK, LC = _fold_head(CK, LC, line)
            if first:
                M['banner'] = line.decode('utf-8', 'replace'); first = False; continue
            if hdr:
                M['header_ok'] = line.split(b'\t') == HEADER; hdr = False; continue
            t = line.split(b'\t')
            if len(t) != 8 and (CK is not None or LC is not None):        # v28 d3: a row of another width, the general way
                CK, LC = _fold_row(CK, LC, LS, LTP, LD1, line, t)
            if len(t) != 8:
                M['bad_fields'] += 1; fault('B5_fields_not_8', t[:8]); continue
            name, coin, a, v, k, s, r, fl = t
            nrows += 1                                                  # d5: into M['rows'] at the end
            key = (name, coin); lkey = cur; same = key == cur           # d5: v17's sk against last[:3], as (key, as_of) against the row before
            if not same:
                if cur is not None:
                    groups.setdefault(cur, []).append(g.done())
                cur = key; g = G()
            try:
                ai = int(a)
            except ValueError:
                fault('B1_as_of_not_whole', t); ai = None
            a2 = ai if ai is not None else -1
            if (a2 < la2) if same else (lkey is not None and key < lkey):
                M['unsorted'] += 1; fault('B5_not_sorted', t)
            fid = None
            if b'fid=' in fl:
                for tok in fl.split(b','):
                    if tok.startswith(b'fid='):
                        fid = tok[4:]
            if fid is None and b'pid=' in fl:                      # v7: a position row's id
                for tok in fl.split(b','):
                    if tok.startswith(b'pid='):
                        fid = b'P:' + tok[4:]
            gg = g
            if split and fid is not None:                               # v11 (a): a shape's fire row, apart from its minute rows
                if g.fire is None:
                    g.fire = G()
                gg = g.fire
            step = None                                                 # v12 (2): the row's STEP, when its flags hold one
            if b'STEP:' in fl:
                for tok in fl.split(b','):
                    if tok.startswith(b'STEP:'):
                        step = tok[5:]
            if tp and name == b'S01' and step == b'ENTRY' and ai is not None:     # v12 (1): e of the fid, its ENTRY row
                entry[fid].add(ai)
            kid = (fid, step)                                           # v12 (2): the key holds the STEP when the row has one
            if same and a2 == la2:                                      # d5: v17's sk == last[:3]
                if kid in run:
                    gg.dup += 1; fault('B5_key_twice', t)
                run.add(kid)
            else:
                run = {kid}
            la2 = a2
            gg.n += 1
            try:
                ki = int(k)
                if ai is not None and ki > ai:
                    w = TP_W.get(name) if tp and step is not None and PATH_STEP.fullmatch(step) else None
                    if w is not None and ki - w * 10 ** 6 <= ai:        # v12 (1): a path point, e <= as_of < known_at: held until e is read
                        pk = (fid, ki - w * 10 ** 6)
                        if pk in pend:
                            pend[pk][0] += 1
                        else:
                            pend[pk] = [1, '\t'.join(x.decode('utf-8', 'replace') for x in t)]
                    else:
                        fault('B1_known_after_as_of', t)
            except ValueError:
                fault('B1_known_not_whole', t)
            if s not in (b'0', b'1'):
                fault('B2_stale_not_0_1', t)
            if (v == b'') != (r != b''):
                fault('B3_value_reason_disagree', t)
            q = None
            if ai is not None:
                q, rem = divmod(ai - d0, MIN_US)
                if rem or not 0 <= q < 1440:
                    q = None
            if q is None:
                if len(gg.off) < 200000:
                    gg.off.append(ai)
            else:
                qb = q >> 3; qm = 1 << (q & 7)                          # d5: v17's bm_set, inline
                gg.ng += 1; gg.p[qb] |= qm
                if len(gg.kseen) < 5:
                    gg.kseen.add(q)
                if v == b'':
                    gg.e[qb] |= qm
                if s == b'1':
                    gg.s[qb] |= qm
                if fl:
                    gg.f[qb] |= qm
                if q >= 1425 or q <= 15:
                    gg.mid.append((q, v, r, s))
            if fid is not None:
                gg.fids.append((ai, fid))
            if v == b'':
                gg.reasons[r] += 1
            else:
                try:                                                    # d5: v17's _num, inline
                    x = float(v)
                except ValueError:
                    x = None
                if x is None:
                    gg.words[v] += 1
                elif x != x or x in INF2:
                    gg.nonfinite += 1; fault('B3_value_not_finite', t)
                else:
                    gg.vals.append(x)
            if CK is not None:                                                # v28 d3: this row's CLOCK count, from the scan's own fields
                try:
                    if ai is not None and len(a) >= 7 and a.isdigit() and name[:1] != b'#':
                        cx = CK.get(name)
                        if cx is None:
                            cx = CK[name] = [0, 0, 0, 0, 0, 0, set(), None]
                        cx[0] += 1
                        if b'AT:' in fl:
                            cx[5] += 1
                        if ai % 5000000 == 0:                                       # on_clock on a plain number of 7 digits or more
                            cx[1] += 1
                        elif b'fid=' in fl:
                            cx[2] += 1
                        elif b'pid=' in fl:
                            cx[3] += 1
                        else:
                            cx[4] += 1; cx[6].add(coin.decode('utf-8', 'replace'))
                            if cx[7] is None:
                                cx[7] = ai
                    else:
                        CK = _fold_row(CK, None, None, False, 0, line, t)[0]
                except Exception:
                    CK = None
            if LC is not None:                                                # v28 d3: this row's LAH census, from the scan's own fields
                try:
                    if ai is None or b'\r' in line or not line.isascii():
                        raise ValueError('LAH reads this row otherwise or stops on it')
                    LK = None if k == b'' else (ki if k.isdigit() else int(k))
                    lc = LC.get(name)
                    if lc is None:
                        lc = LC[name] = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
                    lc[0] += 1
                    if v == b'':
                        lc[10] += 1
                    if LK is None:
                        lc[12] += 1
                    elif LK > ai:
                        lc[1] += 1
                        if LK - ai > lc[2]:
                            lc[2] = LK - ai
                    elif LK < ai:
                        lc[3] += 1
                        if ai - LK > lc[4]:
                            lc[4] = ai - LK
                    else:
                        lc[11] += 1
                    if b'fid=' in fl:
                        lc[5] += 1
                        if LK is not None and LK < ai:
                            lc[6] += 1
                            if ai - LK > lc[7]:
                                lc[7] = ai - LK
                    if ai >= LD1:
                        lc[8] += 1
                        if LK is not None and LK < LD1:
                            lc[9] += 1
                    if LTP:
                        _fold_tp(LS, t)
                except Exception:
                    LC = None
    if cur is not None:
        groups.setdefault(cur, []).append(g.done())
    merged = {}
    for key, gs in groups.items():
        if len(gs) == 1:
            merged[key] = gs[0]
        else:                                     # an unsorted file: the group's rows came in pieces (B5 named them)
            m = dict(gs[0]); m['n'] = sum(x['n'] for x in gs); m['ng'] = sum(x['ng'] for x in gs); m['med'] = None; m['pieces'] = len(gs)
            for c in 'pesf':
                bs = [x[c] for x in gs if x[c]]
                m[c] = bytes(_or(bs)) if bs else b''
            merged[key] = m
    M['rows'] = nrows                                                  # d5
    M['text_sha16'] = th.hexdigest()[:16]
    N = collections.Counter(); NX = collections.defaultdict(list)    # v12 (1): each held path point against e of its fid (S01, STEP:ENTRY)
    for (fd, e_), (n, ex) in pend.items():
        if entry.get(fd) == {e_}:
            N['B1_HINDSIGHT_POINT'] += n
            if len(NX['B1_HINDSIGHT_POINT']) < 5:
                NX['B1_HINDSIGHT_POINT'].append(ex)
        else:
            F['B1_known_after_as_of'] += n
            if len(EX['B1_known_after_as_of']) < 5:
                EX['B1_known_after_as_of'].append(ex)
    _fold_end(LW, CK, LC, LS, LTP, M)                                  # v28: into the cache
    return {'meta': M, 'faults': dict(F), 'examples': {k: v for k, v in EX.items()}, 'groups': merged, 'notes': dict(N), 'note_examples': dict(NX)}


# ---------------------------------------------------------------- the day's context: catalogue, roster, fires, editions, settings, cards


_SCAN17 = V17.scan_file
V17.scan_file = scan_file          # v17's work() calls scan_file by name: so in this process and in every worker of its pool
_RUN_DAY = V17.run_day


def run_day(F, root, cache, workers, code_dir, fr, cat, named=()):
    """v17's run_day, the scan cache handed to the workers first"""
    os.environ[ENV] = os.path.abspath(cache)
    print('V28 ONE READ %s: the scan of each part also makes its CLOCK count and its LAH census (cache %s)' % (F, os.path.abspath(cache)), flush=True)
    return _RUN_DAY(F, root, cache, workers, code_dir, fr, cat, named)


V17.run_day = run_day
_RUN_DAY_ONLY = V17.run_day_only


def run_day_only(F, root, cache, workers, code_dir, fr, cat, only, named):
    """d4: v17's run_day_only (--only, some parts), the scan cache handed over as in run_day: a part scanned early leaves its CLOCK count
    and its LAH census beside its scan for the full check"""
    os.environ[ENV] = os.path.abspath(cache)
    return _RUN_DAY_ONLY(F, root, cache, workers, code_dir, fr, cat, only, named)


V17.run_day_only = run_day_only
_LAH_TASK = V19.lah_task


def lah_task(job):
    """v19's lah_task: the census the scan made, when its file is there for this part as it is now; else v19's own"""
    root, D, F, P = job; t0 = time.time(); cache = os.environ.get(ENV)
    if cache:
        try:
            st = os.stat(os.path.join(root, F, P + '.tsv.gz'))
            pk = os.path.join(cache, F, 'LAH28_%s_%d_%d_%s.pkl' % (P, st.st_size, st.st_mtime_ns, ME28))
            if os.path.isfile(pk):
                with open(pk, 'rb') as fh:
                    r = pickle.load(fh)
                return {'kind': 'L', 'D': D, 'P': P, 'err': '', 'names': r['names'], 'tp': r['tp'], 'seconds': round(time.time() - t0, 1)}
        except Exception:
            pass
    return _LAH_TASK(job)


V19.lah_task = lah_task
V20.__file__ = os.path.abspath(__file__)      # the registers, report and board name the file that runs: this one


def fold_selftest():
    """F: planted parts; the scan equal to v17's, the CLOCK file equal to v22's clock_part, the census equal to v19's lah_task; a part with a
    carriage return gets no census file and the same census"""
    L = []; ok = True; D = '20260720'; F = D + '_rT'; old = os.environ.get(ENV)
    base = tempfile.mkdtemp(prefix='v28fold_'); root = os.path.join(base, 'root'); dayd = os.path.join(root, F); os.makedirs(dayd)
    cache = os.path.join(base, 'cache'); os.makedirs(cache)
    d0 = V17.d0_us(D); M = 60 * 10 ** 6; S5 = 5 * 10 ** 6; H = 3600 * 10 ** 6; n1 = d0 + 86400 * 10 ** 6; e = d0 + 10 * M
    head = '# era TARDIS; l0b builder r7; producer %s prod_%s_v1.py abc; day %s\nname\tcoin\tas_of_us\tvalue\tknown_at_us\tstale\tempty_reason\tflags\n'

    def part(P, rows, extra=b''):
        p = os.path.join(dayd, P + '.tsv.gz')
        with gzip.open(p, 'xb') as fh:
            fh.write((head % (P, P, D)).encode() + ''.join('\t'.join(str(x) for x in r) + '\n' for r in rows).encode() + extra)
        return p
    X1 = [('S01', 'BTC', d0 + M, '1.5', d0 + M, 0, '', ''), ('S01', 'BTC', d0 + M + 3 * 10 ** 6, '2', d0 + M + 4 * 10 ** 6, 0, '', ''),
          ('S01', 'ETH', d0 + 2 * M, '', d0 + M, 1, 'NO_DATA', 'AT:x'), ('S02', 'BTC', d0 + S5, '3', d0 + S5, 0, '', 'fid=f9'),
          ('S02', 'BTC', d0 + 7 * 10 ** 6, '3', d0 + 6 * 10 ** 6, 0, '', 'fid=f9,STEP:M1'), ('S03', 'MARKET', d0 + 11 * 10 ** 6, '4', d0 + 11 * 10 ** 6, 0, '', 'pid=p1'),
          ('S03', 'MARKET', n1, '5', n1 - 1, 0, '', ''), ('S04', 'SOL', d0 + 2 * M, '6', '', 0, '', '')]
    TP = [('S01', 'BTC', e, '1', e, 0, '', 'fid=f1,STEP:ENTRY'), ('S01', 'ETH', e, '1', e, 0, '', 'fid=f2,STEP:ENTRY'),
          ('S02', 'BTC', e + M, '1', e + H, 0, '', 'fid=f1,STEP:M1'), ('S02', 'SOL', e + M, '1', e + H, 0, '', 'fid=f3,STEP:M1'),
          ('S03', 'BTC', e + M, '2', e + 4 * H, 0, '', 'fid=f1,STEP:M1'), ('S03', 'ETH', e + M, '2', e + 3 * H, 0, '', 'fid=f2,STEP:M1')]
    X3 = [('#S0', 'BTC', 0, '1', '-5', 0, '', 'xfid=1'), ('S01', 'BTC', 5000000, '1', ' 7', 0, '', ''), ('S01', 'BTC', d0 + 3 * 10 ** 6, '', '', 0, 'R', 'pid=q')]
    X4 = [('S01', 'BTC', 'abc', '1', '5', 0, '', 'fid=z'), ('S02', 'BTC', d0, '1', d0, 0, '', '')]
    X5 = [('S02', 'BTC', d0 + M, '1', d0 + M, 0, '', ''), ('S01', 'BTC', d0 + M, '1', d0 + M, 0, '', ''), ('S01', 'BTC', d0 + M, '2', d0 + M, 0, '', ''),
          ('S01', 'BTC', d0, '1', d0, 0, '', 'fid=a'), ('S01', 'ETH', d0, 'inf', d0, 2, '', ''), ('S02', 'BTC', d0 + 2 * M, 'x', d0 + 2 * M, 0, '', ''), ('S01', 'BTC', 'q', '1', d0, 0, '', 'fid=b')]
    parts = [('X5', part('X5', X5), False), ('X1', part('X1', X1), True), ('TRUTH_PATH', part('TRUTH_PATH', TP), True), ('X3', part('X3', X3), True), ('X4', part('X4', X4), False),
             ('X2', part('X2', X1[:3], b'S09\tBTC\t%d\t1\t%d\t0\t\tx\r\n' % (d0 + M, d0 + M)), False)]
    os.environ[ENV] = cache
    try:
        for P, p, want in parts:
            a = scan_file(p, D, tp=P == 'TRUTH_PATH'); b = _SCAN17(p, D, tp=P == 'TRUTH_PATH')
            with open(os.path.join(cache, F, 'CLOCK_%s_%s_%s.pkl' % (P, a['meta']['file_sha16'], ME22)), 'rb') as fh:
                cnt = pickle.load(fh)
            has = any(n.startswith('LAH28_%s_' % P) for n in os.listdir(os.path.join(cache, F)))
            mine = lah_task((root, D, F, P)); orig = _LAH_TASK((root, D, F, P))
            r = (a == b, cnt == V22.clock_part(p), mine['names'] == orig['names'] and mine['tp'] == orig['tp'] and mine['err'] == orig['err'] and (orig['err'] == '' or not want), has == want)
            good = all(r); ok = ok and good
            L.append('F %s %s: scan equal to v17 %s, CLOCK file equal to clock_part %s, census equal to lah_task %s, census file %s (%s); names %d, tp %s' % (
                'PASS' if good else 'FAIL', P, r[0], r[1], r[2], has, 'wanted' if want else 'not wanted', len(orig['names']), orig['tp']))
    finally:
        if old is None:
            os.environ.pop(ENV, None)
        else:
            os.environ[ENV] = old
    L.append('F SELFTEST %s: %d parts (d5)' % ('PASS' if ok else 'FAIL', len(parts))); print('\n'.join(L)); return ok


def main():
    if '--selftest' in sys.argv:
        a = V27.main() == 0; b = fold_selftest()
        print('V28 SELFTEST %s (v27 %s, v28 F %s)' % tuple(('PASS' if x else 'FAIL') for x in (a and b, a, b)))
        return 0 if a and b else 1
    if '--fold-selftest' in sys.argv:
        return 0 if fold_selftest() else 1
    return V27.main()


if __name__ == '__main__':
    sys.exit(main())
