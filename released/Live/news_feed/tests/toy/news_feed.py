"""TOY reference of news_feed (TEST1, 23 Oct 2026): only to prove the tests (control passes, each NEWS_MUTANT fails a test). It is not
the build and never touches the network. Interface: tests/INTERFACE_NEWS_FEED_V1.md."""
import datetime as dt, glob, hashlib, json, os, re, urllib.parse

US = 1_000_000
M = os.environ.get('NEWS_MUTANT', '')
HOME = os.path.dirname(os.path.abspath(__file__))
ITEM_COLUMNS = ['item_id', 'source', 'source_kind', 'trust', 'published_utc', 'published_conf', 'known_at_utc', 'first_poll_after_start',
                'title', 'url', 'symbols', 'body_hint']
SEEN_DAYS = 14
TRACK = re.compile(r'^(utm_.*|ref|fbclid)$', re.I)


class SealError(Exception):
    pass


def sha16(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]


def day_of(us):
    return int(dt.datetime.fromtimestamp(us // US, dt.timezone.utc).strftime('%Y%m%d'))


def fold(s):
    return ' '.join((s or '').split())


def canonical_link(url):
    if not url:
        return ''
    p = urllib.parse.urlsplit(url.strip())
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True) if M == 'keep_tracking' or not TRACK.match(k)]
    path = p.path.rstrip('/') if M != 'keep_slash' else p.path
    return urllib.parse.urlunsplit((p.scheme.lower(), p.netloc.lower(), path, urllib.parse.urlencode(q), ''))


def item_id(source, link, title, published):
    if link:
        return sha16(source + canonical_link(link))
    return sha16(source + fold(title).lower() + (published or ''))


def load_sources(path=None):
    path = path or os.path.join(HOME, 'SOURCES_NEWS_V1.tsv')
    out, hdr = [], None
    for ln in open(path, encoding='utf-8'):
        if ln.startswith('#') or not ln.strip():
            continue
        f = ln.rstrip('\n').split('\t')
        if hdr is None:
            hdr = f
            continue
        r = dict(zip(hdr, f))
        r['poll_s'], r['big'], r['silence_s'] = int(r['poll_s']), int(r['big']), int(r['silence_s'])
        out.append(r)
    return out


def _whole(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if M == 'write_in_place':
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        return
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def _iso_us(s):
    if not s:
        return None
    s = s.strip().replace('Z', '+00:00')
    try:
        t = dt.datetime.fromisoformat(s)
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    return int(t.timestamp()) * US


def _hms(us):
    return dt.datetime.fromtimestamp(us // US, dt.timezone.utc).strftime('%H%M%S')


def _seg_rows(p):
    rows = []
    with open(p, encoding='utf-8') as f:
        for ln in f:
            r = json.loads(ln)
            if set(r) != set(ITEM_COLUMNS):
                raise ValueError('columns')
            rows.append(r)
    return rows


class Feed:
    def __init__(self, root, sources, collectors, gate_path, clock):
        self.root, self.sources, self.col, self.gate, self.clock = root, sources, collectors, gate_path, clock
        self.seen = set()
        self.polled = {}
        self.first_done = set()
        self.health = {s['name']: dict(status='GREEN', reasons=[], last_poll_utc=None, last_new_utc=None, errors=0, fails=0,
                                       polls_skipped_gate=0, old=0) for s in sources}
        self.t_start = clock()
        lo = day_of(self.t_start - SEEN_DAYS * 86400 * US)
        if M != 'no_readback':
            for p in glob.glob(os.path.join(root, 'live', 'day=*', 'seg_*.jsonl')) + glob.glob(os.path.join(root, 'sealed', 'day=*', 'items.csv')):
                d = int(re.search(r'day=(\d{8})', p).group(1))
                if d < lo:
                    continue
                try:
                    if p.endswith('.jsonl'):
                        self.seen |= {r['item_id'] for r in _seg_rows(p)}
                    else:
                        with open(p, encoding='utf-8') as f:
                            f.readline()
                            self.seen |= {ln.split('\t', 1)[0] for ln in f if ln.strip()}
                except (ValueError, KeyError):
                    pass

    def _gate_pause(self):
        if M == 'ignore_gate':
            return False
        try:
            return open(self.gate, encoding='utf-8').readline().strip().upper().startswith('PAUSE')
        except OSError:
            return True

    def tick(self):
        new_rows = []
        now = self.clock()
        for s in self.sources:
            n = s['name']
            h = self.health[n]
            if n in self.polled and now - self.polled[n] < s['poll_s'] * US:
                continue
            if s['big'] and self._gate_pause():
                h['polls_skipped_gate'] += 1
                self.polled[n] = now
                continue
            self.polled[n] = now
            h['last_poll_utc'] = now
            try:
                got = self.col[n](now)
            except Exception as e:
                h['errors'] += 1
                h['fails'] += 1
                self._status(s, now, 'ERROR:%s' % type(e).__name__)
                continue
            known = self.clock() if M != 'backdate' else None
            first = n not in self.first_done
            rows = self._list_rows(s, got, known) if s['kind'] == 'list_diff' else self._ann_rows(s, got, known, first)
            self.first_done.add(n)
            h['fails'] = 0
            fresh = []
            for r in rows:
                if r['item_id'] in self.seen and M != 'no_dedupe':
                    continue
                self.seen.add(r['item_id'])
                fresh.append(r)
            if fresh:
                h['last_new_utc'] = known if known is not None else now
            new_rows += fresh
            self._status(s, now, None)
        if new_rows:
            by = {}
            for r in new_rows:
                by.setdefault(day_of(int(r['known_at_utc'])), []).append(r)
            for D, rs in sorted(by.items()):
                p = os.path.join(self.root, 'live', 'day=%d' % D, 'seg_%s.jsonl' % _hms(now))
                k = 0
                while os.path.exists(p):
                    k += 1
                    p = os.path.join(self.root, 'live', 'day=%d' % D, 'seg_%s_%d.jsonl' % (_hms(now), k))
                _whole(p, ''.join(json.dumps(r, sort_keys=True) + '\n' for r in rs))
        self._write_health(now)
        return len(new_rows)

    def _ann_rows(self, s, got, known, first):
        out = []
        for g in got:
            title, link = fold(g.get('title', '')), g.get('link', '') or ''
            if not title and not link:
                continue
            pub = _iso_us(g.get('published', ''))
            k = known if known is not None else (pub or self.clock())
            if pub is not None and k - pub > SEEN_DAYS * 86400 * US and M != 'write_old':
                self.health[s['name']]['old'] += 1
                continue
            iid = item_id(s['name'], link, title, g.get('published', ''))
            out.append(dict(item_id=iid, source=s['name'], source_kind=s['kind'], trust=s['trust'],
                            published_utc='' if pub is None else str(pub), published_conf=g.get('time_conf', 'NONE') if pub is not None else 'NONE',
                            known_at_utc=str(k), first_poll_after_start=('1' if first and M != 'first_poll_zero' else '0'),
                            title=title, url=link, symbols=g.get('symbols', '') or '', body_hint=(g.get('summary', '') or '')[:300]))
        return out

    def _list_rows(self, s, got, known):
        st = os.path.join(self.root, 'state', 'lists', '%s.json' % s['name'])
        old = json.load(open(st)) if os.path.exists(st) else None
        _whole(st, json.dumps(got, sort_keys=True))
        if old is None and M != 'list_first_rows':
            return []
        old = old or {}
        out = []
        k = known if known is not None else self.clock()
        for sym in sorted(set(old) | set(got)):
            a, b = old.get(sym), got.get(sym)
            ch = []
            if a is None:
                ch.append(('listed', 'none', 'yes'))
            elif b is None:
                ch.append(('listed', 'yes', 'none'))
            else:
                for f in sorted(set(a) | set(b)):
                    if a.get(f) != b.get(f):
                        ch.append((f, a.get(f), b.get(f)))
            for f, x, y in ch:
                t = '%s %s %s: %s -> %s' % (s['name'], sym, f, x, y)
                out.append(dict(item_id=sha16(s['name'] + t + str(k)), source=s['name'], source_kind='list_diff', trust='A',
                                published_utc=str(k), published_conf='PUBLISHER', known_at_utc=str(k), first_poll_after_start='0',
                                title=t, url='', symbols=sym, body_hint=''))
        return out

    def _status(self, s, now, err):
        h = self.health[s['name']]
        rs = []
        if err:
            rs.append(err)
        lim = 1 if s['kind'] == 'list_diff' else (3 if M != 'red_after_5' else 5)
        if h['fails'] >= lim:
            h['status'] = 'RED'
        elif h['fails'] >= 1:
            h['status'] = 'AMBER'
        else:
            h['status'] = 'GREEN'
        last = h['last_new_utc'] or self.t_start
        if s['kind'] != 'list_diff' and now - last > s['silence_s'] * US and M != 'no_silence':
            h['status'] = 'RED'
            rs.append('SILENT')
        h['reasons'] = rs if h['status'] != 'GREEN' else []

    def _write_health(self, now):
        src = {n: {k: v for k, v in h.items() if k != 'fails'} for n, h in self.health.items()}
        _whole(os.path.join(self.root, 'health', 'now.json'), json.dumps(dict(written_utc=now, clock_offset_ms=None, sources=src), sort_keys=True))
        _whole(os.path.join(self.root, 'health', 'day=%d' % day_of(now), 'health_%s.json' % _hms(now)[:2]),
               json.dumps(dict(written_utc=now, sources=src), sort_keys=True))

    def stop(self):
        pass


def seal(root, D, code_sha=''):
    segs = sorted(glob.glob(os.path.join(root, 'live', 'day=%d' % D, 'seg_*.jsonl')))
    rows = []
    for p in segs:
        try:
            rows += _seg_rows(p)
        except (ValueError, KeyError) as e:
            if M == 'seal_no_check':
                continue
            raise SealError('segment %s does not load whole: %s' % (p, e))
    rows.sort(key=lambda r: (int(r['known_at_utc']), r['item_id']))
    d = os.path.join(root, 'sealed', 'day=%d' % D)
    os.makedirs(d, exist_ok=True)
    text = '\t'.join(ITEM_COLUMNS) + '\n' + ''.join('\t'.join(str(r[c]).replace('\t', ' ') for c in ITEM_COLUMNS) + '\n' for r in rows)
    tmp = os.path.join(d, 'items.csv.tmp')
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(text)
    back = []
    with open(tmp, encoding='utf-8') as f:
        f.readline()
        back = [ln.rstrip('\n').split('\t')[0] for ln in f]
    again = []
    for p in segs:
        try:
            again += _seg_rows(p)
        except (ValueError, KeyError):
            pass
    if M != 'seal_no_check' and sorted(back) != sorted(r['item_id'] for r in again):
        os.rename(tmp, tmp + '.refused')
        raise SealError('segments changed while sealing')
    os.replace(tmp, os.path.join(d, 'items.csv'))
    _whole(os.path.join(d, 'MANIFEST.json'), json.dumps(dict(day=D, rows=len(rows), items_csv=sha16(text), code=code_sha), sort_keys=True))
    return os.path.join(d, 'items.csv')


def catalog():
    out = [dict(file='items.csv', column=c, unit='', meaning=c) for c in ITEM_COLUMNS]
    out += [dict(file='seg_<HHMMSS>.jsonl', column=c, unit='', meaning=c) for c in ITEM_COLUMNS]
    return out
