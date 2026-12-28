#!/usr/bin/env python3
"""prod_reader_news_v3.py (LAYERS, 23 Oct 2026; BUILD1 08:28:51Z: the news classifier reads THREE GDELT day files) = prod_reader_news_v2.py 64f086552c2c179c
with ONE change: gdelt(D, kind) for kind = filtered (the crypto-keyword pull, v1/v2's file, the default), macro or political: the file
gdelt_gkg_<kind>_<D>.csv of the same gdelt_raw folder, the same 27-field GKG rows and rules; packs in <PACKS>/news_v3/gdelt_<kind>; the stamps'
manifest (SOURCE_MANIFEST.csv) is the pull's, the same for every kind. A missing kind-day is NO_FILE (has False), never another kind's file.
url, title, themes, has_theme, silences take the same kind. v2 follows.
prod_reader_news_v2.py (LAYERS, 23 Oct 2026; LIVE5 and BUILD1 for the news classifier, LAB1 08:14:40Z: one reader per store, LAYERS writes v2 when
v1 lacks title and link) = prod_reader_news_v1.py 3686aeac (the year home L0_y52f11) with ONLY: (1) each GDELT row also keeps url (GKG 2.1 field 5,
V2.1DOCUMENTIDENTIFIER, exact text), title (the text between <PAGE_TITLE> and </PAGE_TITLE> in field 27, V2EXTRASXML, exact as written, entities not
decoded) and has_title (False = NO_TITLE: no PAGE_TITLE tag, or an empty one); the site is v1's src (field 4); (2) packs in <PACKS>/news_v2 (v1's
packs untouched; the key carries this module's sha16 anyway); (3) packs and manifests written whole (tmp + os.replace, TOOL_DESIGN V3 5a);
(4) url(D, i), title(D, i). Every other byte of v1's rules is the same. v1 follows.
prod_reader_news_v1.py (the JUDGE lane R4, 4 Oct 2026; owner ruling 3 Oct: one reader per stream). PAPER F258.
THE NEWS READER: the GDELT rows of a UTC day and the macro calendar, each read ONCE from the raw files into a pack that every producer
then loads in milliseconds. What a row is: registers/SOURCE_SPEC_news_V1.md. The store's per-minute clocks (newsstore1_20260807/out
GDELT_CLOCK_<D>.csv, MACRO_CLOCK_<D>.csv) are NOT read: they carry the old code's levels (a 30 minute lag, a 96 stamp burst window, the
pre30/pre5/post15/post60 windows, the V1 calendar), and old values and old code are never a source of a level or a definition (OPEN-N2).
  gdelt(D)    the rows of gdelt_gkg_filtered_<D>.csv (PULL/gdelt_raw; PULL = VA/volat_archive/pulled_20260807, the store's pull_root; its
              links read on the drive): GKG 2.1 rows, 27 tab-separated fields, no header (Q-G1), of the 96 fifteen-minute files of D,
              only the lines that hold one of the pull's 14 keywords (tools/news_pull/gdelt_raw.py:10-11, :76-78): NOT all of GDELT.
              t = the 15 minute batch of the row (the GKGRECORDID prefix, Q-G2; OPEN-N4), date = V2.1DATE (Q-G3); tone = the first value
              of V1.5TONE as written (exact text, tone_txt) and as float64 (tone); the V1THEMES codes of each row (themes(), has_theme());
              the 96 stamps of D with the pull's manifest (SOURCE_MANIFEST.csv: status, kept) beside the rows counted in the file.
              arr = -1: the file holds no arrival (the pull fetched the files after the fact); the producer applies its declared lag.
  calendar()  every row of knowledge/MACROCAL_<V>.csv (V2 by default, OPEN-N1): t = utc_ts (checked against date + time_utc), kind
              (event_type, FUNDING_* kinds kept), name, confidence, region, fetched (the day named in source_method, else -1).
              prints(t0_us, t1_us) gives the rows in [t0, t1).
A bad row is kept and marked (why: one bit per rule, BAD), never dropped; dup = a row whose key was seen before (GDELT: GKGRECORDID;
calendar: utc_ts, event_type, event_name). No file (or only a .part) is NO_FILE (has False); an empty file is an empty pack.
THE PACK is named by a key, the sha16 of this module's sha16 and every source's (name, bytes, sha16): a changed source or module gives a
new pack beside the old one (nothing is written over); its manifest beside it; ChecksumError when a pack's bytes differ from its manifest
or a source differs from an expected sha16. silences(D): the gaps between the stamps that hold rows longer than the normal gap (NORMAL_GAP_S
= 900 s, one stamp: every stamp of the 4 measured days held rows). It never decides a value: the producers do.
  python3 prod_reader_news_v1.py gdelt <YYYYMMDD> | calendar"""
import calendar as _cal, csv, datetime as dt, hashlib, io, json, os, re, zipfile
from decimal import Decimal, InvalidOperation
import numpy as np
import sys as _sys
_sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'testbed', 'value_audit', 'code', 'L0_y52f11', 'value_audit', 'code'))   # v2: paths_v1 of the year home
import paths_v1 as PT

US = 1_000_000
THIS = os.path.abspath(__file__)
GKG_FIELDS = 27
STAMP_S = 900
NORMAL_GAP_S = 900
CAL_COLS = ['utc_ts', 'date', 'time_utc', 'event_type', 'event_name', 'region', 'source_method', 'confidence', 'notes', 'local_tz',
            'local_time', 'utc_offset_hours']
STATUS = ['OK', 'MISSING', 'BADZIP', 'ABSENT', 'OTHER']
GKINDS = ('filtered', 'macro', 'political')   # v3
TITLE_RE = re.compile(r'<PAGE_TITLE>(.*?)</PAGE_TITLE>', re.S)   # v2
BAD = dict(FIELDS=1, STAMP=2, DAY=4, ID=8, TONE=16, DATE=32, TS=64, KIND=128)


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


def d0_us(D):
    return _cal.timegm(dt.datetime.strptime(D, '%Y%m%d').timetuple()) * US


def utc_day(us):
    try:
        return dt.datetime.fromtimestamp(us // US, dt.timezone.utc).strftime('%Y%m%d')
    except (OverflowError, OSError, ValueError):
        return None


def stamp_us(s):
    """YYYYMMDDHHMMSS -> microseconds; None when it is not a valid time"""
    if not isinstance(s, str) or not re.fullmatch(r'\d{14}', s):
        return None
    try:
        return _cal.timegm(dt.datetime.strptime(s, '%Y%m%d%H%M%S').timetuple()) * US
    except ValueError:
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
    q = real(p)
    if q is None or q.endswith('.part') or not os.path.isfile(q):
        return None
    return q


def dec(s):
    if s is None or isinstance(s, bool):
        return None
    try:
        d = Decimal(str(s).strip())
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() else None


def write_pack(path, arrays, meta):
    """an .npz that is byte for byte the same for the same content (fixed member dates, sorted members), opened with 'x'"""
    if os.path.exists(path):
        raise FileExistsError(path)                                                     # v2: never over a pack (as v1's 'x')
    tmp = path + '.tmp_%d' % os.getpid()
    with open(tmp, 'xb') as fh:
        with zipfile.ZipFile(fh, 'w', zipfile.ZIP_DEFLATED) as z:
            for name in sorted(arrays) + ['meta']:
                a = np.array(json.dumps(meta, sort_keys=True)) if name == 'meta' else np.asarray(arrays[name])
                b = io.BytesIO(); np.lib.format.write_array(b, a, allow_pickle=False)
                zi = zipfile.ZipInfo(name + '.npy', date_time=(1980, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o600 << 16
                z.writestr(zi, b.getvalue())
        fh.flush(); os.fsync(fh.fileno())
    os.replace(tmp, path)                                                               # v2: whole or not at all (V3 5a)


def _codes(vals):
    voc = sorted(set(vals)); ix = {v: i for i, v in enumerate(voc)}
    return np.array([ix[v] for v in vals], dtype=np.int32), voc


def _u(vals, w):
    return np.array(vals, dtype='<U%d' % w) if vals else np.zeros(0, dtype='<U%d' % w)


def read_manifest(p, D):
    """the pull's manifest lines of the stamps of D: stamp -> [lines]; a stamp fetched twice has two lines (the last one stands)"""
    m = {}
    if p:
        with open(p, encoding='utf-8', errors='replace') as fh:
            for ln in fh:
                f = ln.rstrip('\r\n').split(',')
                if f and f[0].startswith(D):
                    m.setdefault(f[0], []).append(f)
    return m


def parse_gdelt(D, files):
    (p, lab), (mp, mlab) = files
    R = []
    if p is not None:
        with open(p, 'rb') as fh:
            for ln, raw in enumerate(fh, 1):
                f = raw.rstrip(b'\r\n').split(b'\t')
                why = 0 if len(f) == GKG_FIELDS else BAD['FIELDS']
                g = lambda i: f[i].decode('utf-8', 'replace') if len(f) > i else ''
                rid, date = g(0), g(1)
                b = rid.split('-')[0] if '-' in rid else ''
                t = stamp_us(b)                                                   # M:time_is_batch (Q-G2, OPEN-N4)
                if t is None:
                    why |= BAD['STAMP'] | BAD['ID']
                elif utc_day(t) != D:
                    why |= BAD['DAY']
                if stamp_us(date) is None or date != b:
                    why |= BAD['ID']
                tone = g(15).split(',')[0]
                if dec(tone) is None:
                    why |= BAD['TONE']
                ex = g(26); m_ = TITLE_RE.search(ex)                                   # v2: the page title inside V2EXTRASXML (field 27)
                R.append(dict(why=why, t=t, rid=rid, date=date, tone=tone, src=g(3), th=[x for x in g(7).split(';') if x], ln=ln,
                              url=g(4), title=m_.group(1) if m_ else ''))
    dup = np.zeros(len(R), dtype=bool); seen = set()
    for i, x in enumerate(R):
        if x['rid']:
            dup[i] = x['rid'] in seen; seen.add(x['rid'])
    why = np.array([x['why'] for x in R], dtype=np.int32)
    A = dict(t=np.array([x['t'] if x['t'] is not None else -1 for x in R], dtype=np.int64),
             date=np.array([stamp_us(x['date']) or -1 for x in R], dtype=np.int64), arr=np.full(len(R), -1, dtype=np.int64),
             why=why, bad=why != 0, dup=dup, line=np.array([x['ln'] for x in R], dtype=np.int32),
             id=_u([x['rid'] for x in R], 40), tone_txt=_u([x['tone'] for x in R], 32),
             tone=np.array([float(dec(x['tone'])) if dec(x['tone']) is not None else float('nan') for x in R], dtype=np.float64),
             url=_u([x['url'] for x in R], max([len(x['url']) for x in R] + [1])), title=_u([x['title'] for x in R], max([len(x['title']) for x in R] + [1])),
             has_title=np.array([bool(x['title']) for x in R], dtype=bool))   # v2
    A['src'], srcs = _codes([x['src'] for x in R])
    voc = sorted({c for x in R for c in x['th']}); ix = {c: i for i, c in enumerate(voc)}
    off = np.zeros(len(R) + 1, dtype=np.int64)
    if R:
        off[1:] = np.cumsum([len(x['th']) for x in R])
    A['th_idx'] = np.array([ix[c] for x in R for c in x['th']], dtype=np.int32); A['th_off'] = off
    man = read_manifest(mp, D); st = [D + '%02d%02d00' % (h, m) for h in range(24) for m in (0, 15, 30, 45)]
    rows = {}
    for x in R:
        if x['t'] is not None:
            rows[x['t']] = rows.get(x['t'], 0) + 1
    A['s_t'] = np.array([stamp_us(s) for s in st], dtype=np.int64)
    A['s_rows'] = np.array([rows.get(stamp_us(s), 0) for s in st], dtype=np.int32)
    last = [man.get(s, [None])[-1] for s in st]
    A['s_status'] = np.array([STATUS.index(l[1]) if l and len(l) > 1 and l[1] in STATUS else (3 if l is None else 4) for l in last], dtype=np.int8)
    A['s_kept'] = np.array([int(l[3]) if l and len(l) > 3 and l[3].isdigit() else -1 for l in last], dtype=np.int32)
    A['s_lines'] = np.array([len(man.get(s, [])) for s in st], dtype=np.int16)
    meta = dict(rows=len(R), themes=voc, srcs=srcs, status=STATUS, stamps_not_in_day=sorted({x['rid'].split('-')[0] for x in R if x['t'] is not None and utc_day(x['t']) != D}),
                kept_differs=[s for s, l, n in zip(st, last, A['s_rows']) if l and len(l) > 3 and l[1] == 'OK' and l[3].isdigit() and int(l[3]) != int(n)])
    return A, meta


def parse_calendar(files):
    p, lab = files[0]; R = []; hdr = None
    if p is not None:
        with open(p, encoding='utf-8', newline='') as fh:
            rd = csv.reader(fh)
            for f in rd:
                if hdr is None:
                    hdr = f
                    if hdr != CAL_COLS:
                        raise ValueError('%s: not the MACROCAL columns' % lab)
                    continue
                why = 0 if len(f) == len(CAL_COLS) else BAD['FIELDS']
                r = dict(zip(CAL_COLS, f)); dt_us = None
                try:
                    dt_us = _cal.timegm(dt.datetime.strptime(r.get('date', '') + r.get('time_utc', ''), '%Y%m%d%H:%M:%S').timetuple()) * US
                except ValueError:
                    why |= BAD['DATE']
                ts = r.get('utc_ts', '').strip(); t = int(ts) * US if re.fullmatch(r'-?\d+', ts) else None
                if t is None or (dt_us is not None and t != dt_us):
                    why |= BAD['TS']
                if not r.get('event_type', '').strip():
                    why |= BAD['KIND']
                m = re.search(r'fetched (\d{8})', r.get('source_method', ''))
                R.append(dict(r=r, why=why, t=t if t is not None else (dt_us if dt_us is not None else -1), fetched=int(m.group(1)) if m else -1, ln=rd.line_num))
    dup = np.zeros(len(R), dtype=bool); seen = set()
    for i, x in enumerate(R):
        k = (x['r'].get('utc_ts'), x['r'].get('event_type'), x['r'].get('event_name'))
        dup[i] = k in seen; seen.add(k)
    why = np.array([x['why'] for x in R], dtype=np.int32)
    A = dict(t=np.array([x['t'] for x in R], dtype=np.int64), why=why, bad=why != 0, dup=dup,
             fetched=np.array([x['fetched'] for x in R], dtype=np.int32), line=np.array([x['ln'] for x in R], dtype=np.int32),
             name=_u([x['r'].get('event_name', '') for x in R], 120))
    meta = dict(rows=len(R), header=hdr is not None)
    for f, m in (('event_type', 'kinds'), ('confidence', 'confs'), ('region', 'regions')):
        A[f], meta[m] = _codes([x['r'].get(f, '') for x in R])
    return A, meta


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


class NewsReader:
    def __init__(self, for_root=None, pull=None, packs=None, calendar='V2', expected=None):
        self.FOR = for_root or PT.FOR
        self.pull = pull or os.path.join(os.path.dirname(os.path.abspath(self.FOR)), 'volat_archive', 'pulled_20260807')
        self.packs = packs or os.path.join(PT.PACKS, 'news_v3'); self.cal = calendar   # v3 (v2: news_v2, v1: news_v1)
        self.expected = expected or {}; self.sources = {}; self._pk = {}

    def files(self, kind, D=None, gk='filtered'):
        if kind == 'gdelt':
            if gk not in GKINDS:
                raise ValueError('the GDELT kind is one of %s, not %r' % (', '.join(GKINDS), gk))   # v3
            g = os.path.join(self.pull, 'gdelt_raw'); n = 'gdelt_gkg_%s_%s.csv' % (gk, D)
            return [(present(os.path.join(g, n)), n),
                    (present(os.path.join(g, 'SOURCE_MANIFEST.csv')), 'SOURCE_MANIFEST.csv')]
        if kind == 'calendar':
            n = 'MACROCAL_%s.csv' % self.cal
            return [(present(os.path.join(self.FOR, 'knowledge', n)), n)]
        raise ValueError('kind is gdelt or calendar')

    def _pack(self, kind, D, parse, gk='filtered'):
        k = (kind, D, self.cal, gk)
        if k in self._pk:
            return self._pk[k]
        fl = self.files(kind, D, gk) if kind == 'gdelt' else self.files(kind, D)
        srcs = [[lab, os.path.getsize(p), sha16_cached(p)] for p, lab in fl if p]
        for n, b, h in srcs:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))                       # M:checksum
        key = hashlib.sha256(json.dumps([MODULE_SHA16, kind, gk, D, srcs]).encode()).hexdigest()[:16]
        out = os.path.join(self.packs, kind + ('_' + gk if kind == 'gdelt' else ''), '%s_%s.npz' % (D or self.cal, key)); man = out[:-4] + '.manifest.json'   # v3: by kind
        if not os.path.exists(out):
            A, meta = parse()
            meta.update(kind=kind, gdelt_kind=gk if kind == 'gdelt' else None, day=D, module=os.path.basename(THIS), module_sha16=MODULE_SHA16, sources=srcs, has=fl[0][0] is not None,
                        complete=all(p for p, _ in fl), files=[lab for _, lab in fl])
            os.makedirs(os.path.dirname(out), exist_ok=True)
            write_pack(out, A, meta)
            mt = man + '.tmp_%d' % os.getpid()
            with open(mt, 'x') as fh:
                json.dump(dict(pack=os.path.basename(out), pack_sha16=sha16_file(out), sources=srcs, module_sha16=MODULE_SHA16, kind=kind,
                               day=D), fh, sort_keys=True)
                fh.flush(); os.fsync(fh.fileno())
            os.replace(mt, man)                                                         # v2: whole or not at all
        d = load_pack(out, man)
        for p, lab in fl:
            if p:
                self.sources[p] = sha16_cached(p)
        self._pk[k] = d
        return d

    def gdelt(self, D, kind='filtered'):
        """the GDELT rows of D of one kind (filtered, macro, political; see the module text); meta has the theme and source vocabularies"""
        fl = self.files('gdelt', D, kind)
        return self._pack('gdelt', D, lambda: parse_gdelt(D, fl), kind)

    def calendar(self):
        """every row of the calendar file (MACROCAL_<V>.csv)"""
        fl = self.files('calendar')
        return self._pack('calendar', None, lambda: parse_calendar(fl))

    def url(self, D, i, kind='filtered'):
        """v2: the row's link (GKG field 5), exact text"""
        return str(self.gdelt(D, kind)['url'][i])

    def title(self, D, i, kind='filtered'):
        """v2: the row's page title (PAGE_TITLE in field 27), exact text; '' = NO_TITLE (has_title False)"""
        return str(self.gdelt(D, kind)['title'][i])

    def has(self, D, kind='filtered'):
        return self.gdelt(D, kind)['meta']['has']

    def prints(self, t0_us, t1_us, kinds=None):
        """the indexes of the calendar rows with t0 <= t < t1 (bad rows too: their why says what is wrong), of the kinds named or all"""
        c = self.calendar(); ok = (c['t'] >= t0_us) & (c['t'] < t1_us)
        if kinds is not None:
            voc = c['meta']['kinds']; ok &= np.isin(c['event_type'], [voc.index(k) for k in kinds if k in voc])
        return np.nonzero(ok)[0]

    def themes(self, D, i, kind='filtered'):
        d = self.gdelt(D, kind); o = d['th_off']; voc = d['meta']['themes']
        return [voc[j] for j in d['th_idx'][o[i]:o[i + 1]]]

    def has_theme(self, D, code, kind='filtered'):
        """a bool per row: its V1THEMES holds the theme code"""
        d = self.gdelt(D, kind); voc = d['meta']['themes']; n = len(d['t'])
        if code not in voc or n == 0:
            return np.zeros(n, dtype=bool)
        hit = d['th_idx'] == voc.index(code)
        row = np.repeat(np.arange(n), np.diff(d['th_off']))
        out = np.zeros(n, dtype=bool); out[row[hit]] = True
        return out

    def silences(self, D, over_s=None, kind='filtered'):
        """[(from_us, to_us)]: the gaps between the stamps of D that hold rows (OK in the manifest or not) longer than over_s (default one
        stamp, NORMAL_GAP_S); 00:00 and 24:00 are the edges, so a NO_FILE or empty day is one silence"""
        over_s = NORMAL_GAP_S if over_s is None else over_s
        d = self.gdelt(D, kind); a = d0_us(D); b = a + 86400 * US
        t = d['s_t'][d['s_rows'] > 0]
        e = np.concatenate([[a - STAMP_S * US], t, [b]]).astype(np.int64); g = np.diff(e)
        return [(int(e[j]) + STAMP_S * US, int(e[j + 1])) for j in np.nonzero(g > over_s * US)[0]]


if __name__ == '__main__':
    import sys, time
    t0 = time.time(); R = NewsReader()
    if sys.argv[1] == 'calendar':
        c = R.calendar(); m = c['meta']
        print('calendar', R.cal, 'has', m['has'], 'rows', m['rows'], 'bad', int(c['bad'].sum()), 'dup', int(c['dup'].sum()), '%.2f s' % (time.time() - t0))
    else:
        D = sys.argv[2]; d = R.gdelt(D); m = d['meta']
        print('gdelt', D, 'has', m['has'], 'rows', m['rows'], 'bad', int(d['bad'].sum()), 'dup', int(d['dup'].sum()), 'stamps with rows',
              int((d['s_rows'] > 0).sum()), 'silences', len(R.silences(D)), '%.2f s' % (time.time() - t0))
