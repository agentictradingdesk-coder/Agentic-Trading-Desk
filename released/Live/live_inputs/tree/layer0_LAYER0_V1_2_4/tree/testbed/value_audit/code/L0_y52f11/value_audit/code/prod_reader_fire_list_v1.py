#!/usr/bin/env python3
"""prod_reader_fire_list_v1.py (the JUDGE lane R4, 4 Oct 2026; owner ruling 3 Oct: one reader per stream). PAPER F258.
THE FIRE LIST READER. Three lists of a UTC day D, each read ONCE from its files into a pack that every producer then loads in
milliseconds. What a row is: registers/SOURCE_SPEC_fire_list_V1.md.
  'positions'  the record's positions (the card layer): the cards of rows_<D>.jsonl and rows_<D+1>.jsonl (FOR/struct1_20260902/work,
               written by struct1_20260902/code/s0_extract.py:49-59 from the engine's ledger layer2_reversal_<day>) whose fd is D.
               A position = one (coin, int second of t, trade_dir); the SL3_2h card represents it, else the first exit_sys in sorted
               order (the record's IDENTITY rule, produce_day.py:43-60). Every card is kept; a card's arr is its resolved_t (the
               ledger row is written when the position resolves: burst_shadow.py:11664-11670, :11736-11737).
  'engine'     the engine's own triggers of a record day: every row of layer2_fires_<D>.jsonl, else .jsonl.gz (VA/db/data_storage, its
               links read on the drive), trigger_type kept (CUSUM, CUSUM_W30, CUSUM_W40 and the V2 types); arr = t.
  'replay'     the replayed CUSUM triggers of 29 Sep 2025 to 20 Sep 2026 (no card layer yet): FIRES_<D>.tsv as named by the chain's
               index RECEIPTS.tsv (INDEX_REL) and checked against its fires_sha16 (ChecksumError); written by
               daybuilds/replay/code/replay_fires_v3.py:261-268; arr = t.
Which list a producer reads is the owner's OPEN choice (the spec, OPEN-1): the reader gives the three and never decides a value.
A bad row is kept and marked (why: one bit per rule, BAD), never dropped; dup = a row whose key was seen before (positions: coin, t,
trade_dir, exit_sys; engine and replay: fid). Times are integer microseconds, exact (the files write t with at most 2 decimals);
the cards' percent fields are exact integers at their file's decimal scale (meta['scale']); px, k and the CUSUM fields are the float64
the writer printed (json.dumps or repr round-trip exactly).
THE PACK: one file per (kind, day) named by a key, the sha16 of this module's sha16 and every source's (name, bytes, sha16): a changed
source or module gives a new key and a new pack beside the old one (nothing is written over); its manifest (pack sha16, sources,
module) beside it; ChecksumError when a pack's bytes differ from its manifest, or a source differs from an expected sha16.
No file of the day (or only a .part) is NO_FILE (has False); a file with no rows is an empty pack, not a missing one.
silences(kind, D): the gaps of the whole list (every coin) longer than the list's normal gap from the facts (NORMAL_GAP_S); a coin's
gaps only with an explicit over_s (a coin's fires are hours apart on normal days: no normal level).
  python3 prod_reader_fire_list_v1.py <positions|engine|replay> <YYYYMMDD>"""
import calendar, csv, datetime as dt, gzip, hashlib, io, json, os, zipfile
from decimal import Decimal, InvalidOperation
import numpy as np
import paths_v1 as PT

US = 1_000_000
THIS = os.path.abspath(__file__)
KINDS = ('positions', 'engine', 'replay')
NORMAL_GAP_S = {'positions': None, 'engine': 739, 'replay': 900}    # F6 of the spec: the longest whole-list gap on the days without an outage, whole seconds up
INDEX_REL = 'judge1_20260906/work/_replayprep_lane/vm_tests/finish_chain_20250929_20260920/RECEIPTS.tsv'
SIDES = {'LONG': 1, 'SHORT': -1}
STREAMS = {'base': 0, 'w30': 1, 'w40': 2}
CARD_NUM = ('net_pct', 'gross_pct', 'peak_pct', 'mae_pct')
REP_FLOAT = ('k', 'px', 'Sp', 'Sn', 'sigma_gate', 'h_gate', 'h_ign_gate', 'last_move_pct')
BAD = dict(NOT_JSON=1, T=2, COIN=4, TDIR=8, FDIR=16, EXIT=32, RES=64, FD=128, NUM=256, FAR=512, DIR=1024, MODE=2048, TTYPE=4096,
           DAY=8192, FID=16384, FIELDS=32768, STREAM=65536)


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = sha16_file(THIS)
_SHA = {}


class ChecksumError(Exception):
    pass


def sha16_cached(p):
    st = os.stat(p); k = (p, st.st_size, st.st_mtime_ns)
    if k not in _SHA:
        _SHA[k] = sha16_file(p)
    return _SHA[k]


def next_day(D):
    return (dt.datetime.strptime(D, '%Y%m%d') + dt.timedelta(days=1)).strftime('%Y%m%d')


def prev_day(D):
    return (dt.datetime.strptime(D, '%Y%m%d') - dt.timedelta(days=1)).strftime('%Y%m%d')


def d0_us(D):
    return calendar.timegm(dt.datetime.strptime(D, '%Y%m%d').timetuple()) * US


def utc_day(us):
    try:
        return dt.datetime.fromtimestamp(us // US, dt.timezone.utc).strftime('%Y%m%d')
    except (OverflowError, OSError, ValueError):
        return None


def real(p):
    """a link to the drive (/Volumes/Expansion) is read where the drive is mounted (the Cowork VM: ~/mnt/Expansion); a path holding
    _feed_ssd is never read (None)"""
    q = p
    for _ in range(8):
        if not os.path.islink(q):
            break
        t = os.readlink(q)
        q = t if os.path.isabs(t) else os.path.normpath(os.path.join(os.path.dirname(q), t))
        if q.startswith('/Volumes/Expansion') and not os.path.isdir('/Volumes/Expansion'):
            q = os.path.join(os.path.expanduser('~'), 'mnt', 'Expansion') + q[len('/Volumes/Expansion'):]
    return None if '_feed_ssd' in q else q


def present(p):
    """the real path of a whole file, or None: missing, a .part (an unfinished copy, never read) or a _feed_ssd path"""
    q = real(p)
    if q is None or q.endswith('.part') or not os.path.isfile(q):
        return None
    return q


def dec(s):
    """a number as the file wrote it -> Decimal; None when it is not a finite number"""
    if s is None or isinstance(s, bool):
        return None
    try:
        d = Decimal(str(s).strip())
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() else None


def to_us(s):
    """seconds as written -> exact integer microseconds; None when not a number or not exact at 10^-6"""
    d = dec(s)
    if d is None:
        return None
    u = d * US
    return int(u) if u == u.to_integral_value() else None


def to_float(s):
    d = dec(s)
    return float(d) if d is not None else float('nan')


def write_pack(path, arrays, meta):
    """an .npz that is byte for byte the same for the same content (fixed member dates, sorted members), opened with 'x'"""
    with open(path, 'xb') as fh:
        with zipfile.ZipFile(fh, 'w', zipfile.ZIP_DEFLATED) as z:
            for name in sorted(arrays) + ['meta']:
                a = np.array(json.dumps(meta, sort_keys=True)) if name == 'meta' else np.asarray(arrays[name])
                b = io.BytesIO(); np.lib.format.write_array(b, a, allow_pickle=False)
                zi = zipfile.ZipInfo(name + '.npy', date_time=(1980, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o600 << 16
                z.writestr(zi, b.getvalue())


def _codes(vals):
    """strings -> (int16 codes, the sorted vocabulary)"""
    voc = sorted(set(vals))
    ix = {v: i for i, v in enumerate(voc)}
    return np.array([ix[v] for v in vals], dtype=np.int16), voc


def _blob(lines):
    off = np.zeros(len(lines) + 1, dtype=np.int64)
    if lines:
        off[1:] = np.cumsum([len(x) for x in lines])
    return np.frombuffer(b''.join(lines), dtype=np.uint8).copy(), off


def _scale_ints(strs, name):
    """decimal strings of one field -> exact integers at the field's largest number of decimals (None stays -1, marked by the caller)"""
    ds = [dec(s) for s in strs]
    k = max([-d.as_tuple().exponent for d in ds if d is not None and d.as_tuple().exponent < 0] or [0])
    out = np.array([int(d.scaleb(k)) if d is not None else -1 for d in ds], dtype=np.int64)
    if any(d is not None and d.scaleb(k) != d.scaleb(k).to_integral_value() for d in ds):
        raise ValueError('%s: a decimal that is not exact at 10^-%d' % (name, k))
    return out, k


def parse_positions(D, files):
    """the cards whose fd is D from rows_D (file 0) and rows_D+1 (file 1); a row whose fd cannot be read, or whose fd no pack of this
    file reads (FAR), stays in the pack of its own file's day; then the positions (the IDENTITY rule)"""
    C = []
    for fi, (p, fday) in enumerate(files):
        if p is None:
            continue
        with open(p, 'rb') as fh:
            for ln, raw in enumerate(fh, 1):
                why = 0
                try:
                    r = json.loads(raw.decode('utf-8'), parse_float=str, parse_int=str)
                    if not isinstance(r, dict):
                        raise ValueError
                except Exception:
                    r = {}; why |= BAD['NOT_JSON']
                fd = r.get('fd'); fdv = fd if isinstance(fd, str) and len(fd) == 8 and fd.isdigit() else None
                home = fdv
                if fdv is None:
                    why |= BAD['FD']; home = fday
                elif fdv not in (fday, prev_day(fday)):
                    why |= BAD['FAR']; home = fday
                if home != D:
                    continue
                t = to_us(r.get('t'))
                if t is None:
                    why |= BAD['T']
                elif fdv is not None and utc_day(t) != fdv:
                    why |= BAD['FD']
                coin = r.get('coin') if isinstance(r.get('coin'), str) and r.get('coin') else ''
                why |= 0 if coin else BAD['COIN']
                td = SIDES.get(r.get('trade_dir'), 0); fdr = SIDES.get(r.get('fire_dir'), 0)
                why |= (0 if td else BAD['TDIR']) | (0 if fdr else BAD['FDIR'])
                ex = r.get('exit_sys') if isinstance(r.get('exit_sys'), str) and r.get('exit_sys') else ''
                why |= 0 if ex else BAD['EXIT']
                res = to_us(r.get('resolved_t'))
                if res is None or (t is not None and res < t):
                    why |= BAD['RES']
                if any(dec(r.get(f)) is None for f in CARD_NUM) or dec(r.get('hold_s')) is None:
                    why |= BAD['NUM']
                C.append(dict(r=r, raw=raw.rstrip(b'\r\n'), why=why, t=t, res=res, coin=coin, td=td, fdr=fdr, ex=ex, fdv=fdv, fi=fi, ln=ln))
    return _positions_arrays(D, C, files)


def _positions_arrays(D, C, files):
    n = len(C); dup = np.zeros(n, dtype=bool); seen = set()
    for i, c in enumerate(C):
        if c['t'] is not None and c['coin'] and c['td'] and c['ex']:
            k = (c['coin'], c['t'], c['td'], c['ex']); dup[i] = k in seen; seen.add(k)
    groups = {}
    for i, c in enumerate(C):                                                   # M:identity_rule (produce_day.py:43-60)
        if c['t'] is None or not c['coin'] or not c['td'] or c['fdv'] != D:
            continue
        groups.setdefault((c['coin'], c['t'] // US, 'LONG' if c['td'] > 0 else 'SHORT'), []).append(i)
    order = sorted(groups, key=lambda k: (k[1], k[0], k[2]))
    coin, coins = _codes([c['coin'] for c in C])
    cix = {v: i for i, v in enumerate(coins)}
    pos = np.full(n, -1, dtype=np.int32); P = {k: [] for k in ('p_t', 'p_sec', 'p_coin', 'p_tdir', 'p_rep', 'p_n', 'p_bad', 'p_dup')}; pid = []
    why = np.array([c['why'] for c in C], dtype=np.int32)
    for j, k in enumerate(order):
        idx = groups[k]; rep = sorted(idx, key=lambda i: (C[i]['ex'] != 'SL3_2h', C[i]['ex']))[0]   # M:sl3_2h_represents
        pos[idx] = j
        for a, v in (('p_t', C[rep]['t']), ('p_sec', k[1]), ('p_coin', cix[k[0]]), ('p_tdir', SIDES[k[2]]), ('p_rep', rep), ('p_n', len(idx)),
                     ('p_bad', bool((why[idx] != 0).any())), ('p_dup', bool(dup[idx].any()))):
            P[a].append(v)
        pid.append('%s|%d|%s' % k)
    A = dict(t=np.array([c['t'] if c['t'] is not None else -1 for c in C], dtype=np.int64),
             arr=np.array([c['res'] if c['res'] is not None else -1 for c in C], dtype=np.int64),
             coin=coin, tdir=np.array([c['td'] for c in C], dtype=np.int8), fdir=np.array([c['fdr'] for c in C], dtype=np.int8),
             k=np.array([to_float(c['r'].get('k')) for c in C], dtype=np.float64), why=why, bad=why != 0, dup=dup, pos=pos,
             file=np.array([c['fi'] for c in C], dtype=np.int8), line=np.array([c['ln'] for c in C], dtype=np.int32))
    meta = dict(coins=coins, scale={}, rows=n, positions=len(order))
    for f in ('mode', 'exit_sys', 'outcome', 'archetype'):
        A[f], meta[f + 's'] = _codes([str(c['r'].get(f) or '') for c in C])
    for f in CARD_NUM + ('hold_s',):
        A[f], meta['scale'][f] = _scale_ints([c['r'].get(f) for c in C], f)
        if meta['scale'][f] > 9:
            raise ValueError('%s: %d decimals, more than an int64 holds for a percent' % (f, meta['scale'][f]))
    A['raw'], A['raw_off'] = _blob([c['raw'] for c in C])
    A.update({k: np.array(v, dtype=np.int64 if k in ('p_t', 'p_sec') else np.int32 if k in ('p_rep', 'p_n') else
                          np.int16 if k == 'p_coin' else np.int8 if k == 'p_tdir' else bool) for k, v in P.items()})
    A['p_pid'] = np.array(pid, dtype='<U40') if pid else np.zeros(0, dtype='<U40')
    return A, meta


def _str(r, k):
    v = r.get(k)
    return v if isinstance(v, str) and v else ''


def parse_engine(D, files):
    """every row of the engine's fire log of D; a row stamped another UTC day is marked DAY"""
    p, lab = files[0]; R = []
    if p is not None:
        op = gzip.open if p.endswith('.gz') else open
        with op(p, 'rb') as fh:
            for ln, raw in enumerate(fh, 1):
                why = 0
                try:
                    r = json.loads(raw.decode('utf-8'), parse_float=str, parse_int=str)
                    if not isinstance(r, dict):
                        raise ValueError
                except Exception:
                    r = {}; why |= BAD['NOT_JSON']
                t = to_us(r.get('t'))
                if t is None:
                    why |= BAD['T']
                elif utc_day(t) != D:
                    why |= BAD['DAY']
                dr = SIDES.get(r.get('dir'), 0)
                why |= (0 if _str(r, 'coin') else BAD['COIN']) | (0 if dr else BAD['DIR']) | (0 if _str(r, 'mode') else BAD['MODE'])
                why |= (0 if _str(r, 'trigger_type') else BAD['TTYPE']) | (0 if _str(r, 'fid') else BAD['FID'])
                R.append(dict(r=r, raw=raw.rstrip(b'\r\n'), why=why, t=t, dr=dr, ln=ln))
    dup = np.zeros(len(R), dtype=bool); seen = set()
    for i, x in enumerate(R):
        f = _str(x['r'], 'fid')
        if f:
            dup[i] = f in seen; seen.add(f)
    why = np.array([x['why'] for x in R], dtype=np.int32)
    A = dict(t=np.array([x['t'] if x['t'] is not None else -1 for x in R], dtype=np.int64),
             dir=np.array([x['dr'] for x in R], dtype=np.int8), why=why, bad=why != 0, dup=dup,
             k=np.array([to_float(x['r'].get('k')) for x in R], dtype=np.float64),
             px=np.array([to_float(x['r'].get('px')) for x in R], dtype=np.float64),
             line=np.array([x['ln'] for x in R], dtype=np.int32),
             fid=np.array([_str(x['r'], 'fid') for x in R], dtype='<U48') if R else np.zeros(0, dtype='<U48'))
    A['arr'] = A['t'].copy()                                                    # M:arrival_is_fire_time (no write stamp in the file)
    meta = dict(rows=len(R))
    for f, m in (('coin', 'coins'), ('mode', 'modes'), ('trigger_type', 'trigger_types')):
        A[f], meta[m] = _codes([_str(x['r'], f) for x in R])
    A['raw'], A['raw_off'] = _blob([x['raw'] for x in R])
    return A, meta


REP_COLS = ['stream', 'trigger_type', 'coin', 't', 't_full', 'utc', 'dir', 'mode', 'k', 'px', 'Sp', 'Sn', 'sigma_gate', 'h_gate', 'h_ign_gate',
            'last_move_pct', 'n', 'fid', 'stale_resume']                     # replay_fires_v3.py:262


def parse_replay(D, files):
    """every row of FIRES_<D>.tsv; t is t_full (the full float the writer printed with repr)"""
    p, lab = files[0]; R = []; hdr = None
    if p is not None:
        with open(p, 'r', encoding='utf-8', newline='') as fh:
            for ln, line in enumerate(fh, 1):
                f = line.rstrip('\r\n').split('\t')
                if ln == 1:
                    hdr = f
                    if hdr != REP_COLS:
                        raise ValueError('%s: not the FIRES columns of replay_fires_v3.py:262' % lab)
                    continue
                why = 0 if len(f) == len(hdr) else BAD['FIELDS']
                r = dict(zip(hdr, f)); t = to_us(r.get('t_full'))
                if t is None:
                    why |= BAD['T']
                elif utc_day(t) != D:
                    why |= BAD['DAY']
                dr = SIDES.get(r.get('dir'), 0); st = STREAMS.get(r.get('stream'), -1)
                why |= (0 if _str(r, 'coin') else BAD['COIN']) | (0 if dr else BAD['DIR']) | (0 if _str(r, 'mode') else BAD['MODE'])
                why |= (0 if _str(r, 'trigger_type') else BAD['TTYPE']) | (0 if _str(r, 'fid') else BAD['FID']) | (0 if st >= 0 else BAD['STREAM'])
                nv = dec(r.get('n'))
                if any(dec(r.get(c)) is None for c in REP_FLOAT) or nv is None or nv != nv.to_integral_value():
                    why |= BAD['NUM']
                R.append(dict(r=r, why=why, t=t, dr=dr, st=st, n=int(nv) if nv is not None and nv == nv.to_integral_value() else -1, ln=ln))
    dup = np.zeros(len(R), dtype=bool); seen = set()
    for i, x in enumerate(R):
        f = _str(x['r'], 'fid')
        if f:
            dup[i] = f in seen; seen.add(f)
    why = np.array([x['why'] for x in R], dtype=np.int32)
    A = dict(t=np.array([x['t'] if x['t'] is not None else -1 for x in R], dtype=np.int64),
             dir=np.array([x['dr'] for x in R], dtype=np.int8), stream=np.array([x['st'] for x in R], dtype=np.int8),
             n=np.array([x['n'] for x in R], dtype=np.int64), why=why, bad=why != 0, dup=dup,
             stale=np.array([x['r'].get('stale_resume') == 'STALE-RESUME' for x in R], dtype=bool),
             line=np.array([x['ln'] for x in R], dtype=np.int32),
             fid=np.array([_str(x['r'], 'fid') for x in R], dtype='<U48') if R else np.zeros(0, dtype='<U48'))
    for c in REP_FLOAT:
        A[c] = np.array([to_float(x['r'].get(c)) for x in R], dtype=np.float64)
    A['arr'] = A['t'].copy()                                                    # M:arrival_is_fire_time
    meta = dict(rows=len(R), header=hdr is not None, streams=sorted(STREAMS, key=STREAMS.get))
    for f, m in (('coin', 'coins'), ('mode', 'modes'), ('trigger_type', 'trigger_types')):
        A[f], meta[m] = _codes([_str(x['r'], f) for x in R])
    return A, meta


PARSE = dict(positions=parse_positions, engine=parse_engine, replay=parse_replay)


class FireListReader:
    def __init__(self, for_root=None, packs=None, index=None, expected=None):
        self.FOR = for_root or PT.FOR; self.VA = os.path.dirname(os.path.abspath(self.FOR))
        self.packs = packs or os.path.join(PT.PACKS, 'fire_list_v1')
        self.index = index or os.path.join(self.FOR, INDEX_REL)
        self.expected = expected or {}; self.sources = {}; self._pk = {}; self._ix = None

    def index_rows(self):
        """the chain's index: day -> its row (job, fires_file under FOR, fires_sha16); two rows for one day is a stop"""
        if self._ix is None:
            self._ix = {}; p = present(self.index)
            if p:
                for r in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'):
                    if r['day'] in self._ix:
                        raise ChecksumError('the index names %s twice' % r['day'])
                    self._ix[r['day']] = r
        return self._ix

    def files(self, kind, D):
        """[(real path or None, label)]: the files the pack of (kind, D) is read from"""
        if kind == 'positions':
            return [(present(os.path.join(self.FOR, 'struct1_20260902', 'work', 'rows_%s.jsonl' % f)), f) for f in (D, next_day(D))]
        if kind == 'engine':
            ds = os.path.join(self.VA, 'db', 'data_storage')
            for n in ('layer2_fires_%s.jsonl' % D, 'layer2_fires_%s.jsonl.gz' % D):
                q = present(os.path.join(ds, n))
                if q:
                    return [(q, n)]
            return [(None, 'layer2_fires_%s.jsonl' % D)]
        if kind == 'replay':
            r = self.index_rows().get(D)
            return [(present(os.path.join(self.FOR, r['fires_file'])) if r else None, r['fires_file'] if r else 'FIRES_%s.tsv' % D)]
        raise ValueError('kind is one of %s' % (KINDS,))

    def pack(self, kind, D):
        """the rows of one list on day D: {arrays, meta}; built once per (sources, module), checked against its manifest at every load"""
        if (kind, D) in self._pk:
            return self._pk[(kind, D)]
        fl = self.files(kind, D)
        srcs = [[lab, os.path.getsize(p), sha16_cached(p)] for p, lab in fl if p]
        if kind == 'replay' and srcs:
            want = self.index_rows()[D]['fires_sha16']
            if srcs[0][2] != want:
                raise ChecksumError('%s is %s, the index says %s' % (srcs[0][0], srcs[0][2], want))          # M:checksum_index
            ip = present(self.index); srcs.append([os.path.basename(self.index), os.path.getsize(ip), sha16_cached(ip)])
        for n, b, h in srcs:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))                       # M:checksum
        key = hashlib.sha256(json.dumps([MODULE_SHA16, kind, D, srcs]).encode()).hexdigest()[:16]
        out = os.path.join(self.packs, kind, '%s_%s.npz' % (D, key)); man = out[:-4] + '.manifest.json'
        if not os.path.exists(out):
            A, meta = PARSE[kind](D, fl)
            meta.update(kind=kind, day=D, module=os.path.basename(THIS), module_sha16=MODULE_SHA16, sources=srcs,
                        has=any(p for p, _ in fl), complete=all(p for p, _ in fl), files=[lab for _, lab in fl])
            os.makedirs(os.path.dirname(out), exist_ok=True)
            write_pack(out, A, meta)
            with open(man, 'x') as fh:
                json.dump(dict(pack=os.path.basename(out), pack_sha16=sha16_file(out), sources=srcs, module_sha16=MODULE_SHA16,
                               kind=kind, day=D), fh, sort_keys=True)
        d = load_pack(out, man)
        for p, lab in fl:
            if p:
                self.sources[p] = sha16_cached(p)
        self._pk[(kind, D)] = d
        return d

    def has(self, kind, D):
        return self.pack(kind, D)['meta']['has']

    def names(self, kind, D, field='coin'):
        """the codes of a field as their names (coin, mode, trigger_type; positions also exit_sys, outcome, archetype)"""
        d = self.pack(kind, D); voc = d['meta'][field + 's']
        return np.array([voc[i] for i in d[field]], dtype='<U48') if len(d[field]) else np.zeros(0, dtype='<U48')

    def raw_row(self, kind, D, i):
        """the i-th row as the file wrote it (positions, engine): every field, the reader's columns aside"""
        d = self.pack(kind, D); o = d['raw_off']
        return json.loads(bytes(d['raw'][o[i]:o[i + 1]]).decode('utf-8'))

    def known(self, kind, D, now_us):
        """the rows received by now_us (a card when it resolved; a trigger at its t)"""
        d = self.pack(kind, D)
        return (d['arr'] >= 0) & (d['arr'] <= now_us)

    def silences(self, kind, D, coin=None, over_s=None):
        """[(from_us, to_us)]: the gaps between the rows with a valid t (the whole list, or one coin) longer than over_s; the day's 00:00
        and 24:00 are the edges. over_s defaults to the list's normal gap (NORMAL_GAP_S) for the whole list; a coin needs over_s."""
        if over_s is None:
            if coin is not None or NORMAL_GAP_S[kind] is None:
                raise ValueError('no normal gap for %s%s: give over_s' % (kind, ' of one coin' if coin else ''))
            over_s = NORMAL_GAP_S[kind]
        d = self.pack(kind, D); ok = d['t'] >= 0
        if coin is not None:
            cs = d['meta']['coins']; ok &= d['coin'] == (cs.index(coin) if coin in cs else -1)
        a = d0_us(D); b = a + 86400 * US
        t = np.sort(d['t'][ok]); t = t[(t >= a) & (t < b)]
        e = np.concatenate([[a], t, [b]]).astype(np.int64); g = np.diff(e)
        return [(int(e[j]), int(e[j + 1])) for j in np.nonzero(g > over_s * US)[0]]


def load_pack(out, man):
    if not os.path.exists(man):
        raise ChecksumError('%s has no manifest (being written, or broken: quarantine it with mv -n)' % out)
    m = json.load(open(man))
    h = sha16_file(out)
    if h != m.get('pack_sha16'):
        raise ChecksumError('%s is %s, its manifest says %s' % (os.path.basename(out), h, m.get('pack_sha16')))   # M:pack_checksum
    z = np.load(out, allow_pickle=False)
    d = {k: z[k] for k in z.files if k != 'meta'}; d['meta'] = json.loads(str(z['meta']))
    return d


if __name__ == '__main__':
    import sys, time
    t0 = time.time(); R = FireListReader(); kind, D = sys.argv[1], sys.argv[2]; d = R.pack(kind, D); m = d['meta']
    sil = R.silences(kind, D) if NORMAL_GAP_S[kind] else []
    print(kind, D, 'has', m['has'], 'complete', m['complete'], 'rows', m['rows'], 'bad', int(d['bad'].sum()), 'dup', int(d['dup'].sum()),
          'positions', m.get('positions', '-'), 'silences', ['%s to %s' % (dt.datetime.fromtimestamp(a // US, dt.timezone.utc).strftime('%H:%M:%S'),
          dt.datetime.fromtimestamp(b // US, dt.timezone.utc).strftime('%H:%M:%S')) for a, b in sil], '%.2f s' % (time.time() - t0))
