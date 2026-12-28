"""news_class.py (BUILD1, 23 Oct 2026; PAPER). TOOL 2, THE NEWS CLASSIFIER: ONE implementation for live and history (ARCH_NEWS_CLASS_V2
d3be7588ce35fae3, the design; the names and shapes of TEST1's INTERFACE_NEWS_CLASS_V1 9045de25; the tests tests/test_news_class_v1.py
a3f9144f, written before this code). Every rule word, number and site list is read from RULES_NEWS_V2.tsv (owner LIVE5) and the coin
phrases from COINS_NEWS_V1.tsv, both pinned by sha16 on every row; no rule lives in this file's text.
  classify(item, memory, roster, roster_sha) -> rows    one item (NEWS_ITEM_V1 dict) at its known_at; memory = the last 6 h of items
  run(items, settings, roster_for_day, tail=())          THE DRIVER: (known_at, item_id) order; tail items only warm the memory
  history_day(D, items_for_day, settings, roster_for_day, out_root) -> class.csv path (D-1's last 6 h as the tail)
  minute_values(rows, D, coins, settings, calendar_items, live) -> {code: {coin: [(value, reason)] x 1440}} (NEWS.COIN, NEWS_CODES_V1)
  budget(rows, now_us, settings), calendar_json(...), date_in_text(text), expiry_events(first, last), catalog_codes()
READINGS of this build (sent to LIVE5 with the draft rule file): a story = the items of the last 6 h about the same coin key whose title
word sets overlap (Jaccard >= story_overlap); the story row is written when the distinct sources reach 3; its level: security of our coin
within 60 min P1 R4, a POLITICAL or TRADFI shock within 60 min P1 R6b, POLITICAL or TRADFI within 60 min P2 R9, else P2 R8. A P1 rule
needs a fresh item (published within fresh_s before known_at), first_poll_after_start 0, and not a single-site GDELT row (trust C):
otherwise the next rules are tried (a guarded P1 falls to its P2 rule). A political-file GDELT row without a shock word stays at P3 or
below. 'phrase' quality counts as a strong name (as 'unique') for R1 to R8; 'generic' only for R10.
Times are integer microseconds UTC. Files whole (tmp, fsync, os.replace). No clock, no randomness, no network."""
import bisect, calendar as _cal, collections, csv, datetime as dt, hashlib, json, os, re

US = 1_000_000
MIN_US = 60 * US
DAY_US = 86_400 * US
HOME = os.path.dirname(os.path.abspath(__file__))
RULES_DEFAULT = os.path.join(HOME, 'RULES_NEWS_V2.tsv')
COINS_DEFAULT = os.path.join(HOME, 'COINS_NEWS_V1.tsv')
LABEL_KNOWN_AFTER_S = 3600

KINDS = ['delisting', 'listing', 'contract', 'maintenance', 'unlock', 'security', 'regulation', 'trade_policy', 'macro', 'partnership',
         'market', 'other']
KIND_GROUP = {'security': 1, 'listing': 2, 'delisting': 2, 'contract': 3, 'regulation': 4, 'trade_policy': 4, 'macro': 5}
CLASS_COLUMNS = ['item_id', 'row', 'coin', 'stream', 'kind', 'level', 'rule', 'match', 'quality', 'cluster_id', 'n_sources', 'spread_min',
                 'source', 'source_kind', 'family', 'trust', 'published_utc', 'known_at_utc', 'time_rule', 'first_poll_after_start', 'title',
                 'url', 'rules_sha', 'roster_sha']
INT_COLS = ('row', 'kind', 'n_sources', 'published_utc', 'known_at_utc', 'first_poll_after_start')
LIVE_FIELDS = ('cluster_id', 'coin', 'stream', 'kind', 'level', 'rule', 'title', 'url', 'source', 'trust', 'known_at_utc', 'n_sources',
               'spread_min')
NO_TITLE = 'NO_TITLE'
MARKET = 'MARKET'
_FAM = {'GDELT': 'G', 'FEED': 'F'}


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def _rx(alts):
    """a case-blind pattern of '|' alternatives, each from a word start"""
    if not alts:
        return re.compile(r'(?!x)x')
    return re.compile(r'(?i)(?<![A-Za-z0-9])(?:' + '|'.join('(?:%s)' % a for a in alts) + ')')


class Settings:
    pass


def load_settings(rules_path=None, coins_path=None):
    """the frozen inputs: every number, word list and site list from the rules file; the coin phrases from the coin file"""
    rp = rules_path or RULES_DEFAULT; cp = coins_path or COINS_DEFAULT
    rb = open(rp, 'rb').read(); cb = open(cp, 'rb').read()
    kv = {}
    for ln in rb.decode('utf-8').splitlines():
        if not ln.strip() or ln.startswith('#'):
            continue
        p = ln.split('\t')
        if len(p) >= 2:
            kv[p[0]] = p[-1]
    S = Settings(); S.rules_path, S.coins_path, S.rules_sha, S.coins_sha, S.kv = rp, cp, sha16_bytes(rb), sha16_bytes(cb), kv
    num = lambda k: float(kv[k]) if '.' in kv[k] else int(kv[k])
    lst = lambda k: [x for x in kv.get(k, '').split('|') if x]
    for k in ('batch_delay_s', 'publisher_lag_s', 'fresh_s', 'memory_s', 'story_fast_s', 'story_slow_s', 'coverage_days', 'p2_per_hour',
              'p2_per_coin_6h', 'more_hours', 'more_max', 'ticker_min_len', 'alert_before_s', 'expiry_hour_utc'):
        setattr(S, k, num(k))
    S.cme_time_london = kv['cme_time_london']                              # RULES_REVIEW_V1 C4: London time, zoneinfo
    S.story_overlap = float(kv['story_overlap'])
    if S.batch_delay_s < 900:
        raise ValueError('batch_delay_s %s: never under 900 s (ARCH_NEWS_CLASS_V2 section 3, Z2 rule)' % S.batch_delay_s)
    S.stop_words = set(lst('stop_words'))
    for k in ('policy_sites', 'reg_originators', 'trade_originators', 'futures_sources', 'futures_cms', 'spot_sources', 'venue_kinds',
              'quote_suffixes', 'multiplier_prefixes', 'ticker_stop', 'macro_high', 'macro_medium'):
        setattr(S, k, lst(k))
    S.futures_rx = _rx(lst('futures_words'))
    S.stream_rx = [(st, _rx(lst('stream_' + st.lower()))) for st in ('CRYPTO', 'POLITICAL', 'TRADFI')]
    S.kind_order = lst('kind_order')
    S.kind_rx = [(k, _rx(lst('kind_' + k))) for k in S.kind_order]
    S.delisting_venue_rx = _rx(lst('kind_delisting_venue'))
    S.venue_catalog_kind = dict(x.split(':', 1) for x in lst('venue_catalog_kind'))   # LIVE5 11:19:27Z: a venue's own catalogue first                 # C2: only from a venue or list_diff source
    S.shock_rx = _rx(lst('shock_words'))
    S.coins = []
    for r in csv.DictReader((l for l in cb.decode('utf-8').splitlines() if not l.startswith('#')), delimiter='\t'):
        S.coins.append((r['coin'], r['phrase'], r['quality']))
    S.phrase_rx = {}
    for c, ph, q in S.coins:
        S.phrase_rx.setdefault(c, []).append((re.compile(r'(?i)(?<![A-Za-z0-9])' + re.escape(ph) + r'(?![A-Za-z0-9])'), q))
    qs = '|'.join(sorted(S.quote_suffixes, key=len, reverse=True)); mp = '|'.join(sorted(S.multiplier_prefixes, key=len, reverse=True))
    S.pair_rx = re.compile(r'(?<![A-Za-z0-9])(?:%s)?([A-Z0-9]{1,12}?)-?(?:%s)(?![A-Za-z0-9])' % (mp, qs))
    S.paren_rx = re.compile(r'\(\$?([A-Z0-9]{1,12})\)')
    S._ticker = {}
    return S


def class_name(S):
    """a new rules or coin file is a new class name (written beside the old)"""
    return 'class_r%s_c%s' % (S.rules_sha[:8], S.coins_sha[:8])


# ---------------------------------------------------------------- times
def utc_day(t_us):
    return int(dt.datetime.fromtimestamp(t_us // US, dt.timezone.utc).strftime('%Y%m%d'))


def day_start(D):
    return _cal.timegm(dt.datetime.strptime(str(D), '%Y%m%d').timetuple()) * US


# ---------------------------------------------------------------- step 1: the coins
def _strip_symbol(S, s):
    s = s.strip().upper().lstrip('$')
    for m in sorted(S.multiplier_prefixes, key=len, reverse=True):
        if s.startswith(m) and len(s) > len(m):
            s = s[len(m):]; break
    for q in sorted(S.quote_suffixes, key=len, reverse=True):
        if s.endswith(q) and len(s) > len(q):
            s = s[:-len(q)].rstrip('-_/'); break
        if s.endswith('-' + q):
            s = s[:-len(q) - 1]; break
    return s


def _ticker_rx(S, c):
    r = S._ticker.get(c)
    if r is None:
        r = S._ticker[c] = re.compile(r'(?<![A-Za-z0-9])\$?' + re.escape(c) + r'(?![A-Za-z0-9])')
    return r


FAST = {'on': True}                                                       # NEWS_SPEED_FIX_V1 item 4 (tests turn it off for the equality check)


def _fast_rx(S, ros):
    """per roster: ONE ticker alternation (case-sensitive, the same bounds as _ticker_rx) and ONE phrase alternation (case-blind, the same
    bounds as phrase_rx): a title matching neither, with no symbol field, no '(XYZ)' and no pair, can only give coins_of() == []"""
    key = frozenset(ros); got = getattr(S, '_fastrx', {}).get(key)
    if got is None:
        tk = sorted((c for c in ros if len(c) >= S.ticker_min_len and c not in S.ticker_stop), key=len, reverse=True)
        ph = sorted({ph for c in ros for c2, ph, q in S.coins if c2 == c}, key=len, reverse=True)
        t_rx = re.compile(r'(?<![A-Za-z0-9])\$?(?:' + '|'.join(re.escape(c) for c in tk) + r')(?![A-Za-z0-9])') if tk else None
        p_rx = re.compile(r'(?i)(?<![A-Za-z0-9])(?:' + '|'.join(re.escape(x) for x in ph) + r')(?![A-Za-z0-9])') if ph else None
        if not hasattr(S, '_fastrx'):
            S._fastrx = {}
        got = S._fastrx[key] = (t_rx, p_rx)
    return got


def coins_of(S, title, symbols, roster):
    """[(coin, match, quality)] in title order: the symbol fields, '(XPL)', 'XPLUSDT', bare tickers (upper case, long enough, not a
    stop word), then the coin phrases (case-blind, word-bounded); the longer span wins where two overlap.
    FAST PATH (item 4): a title with nothing any of those rules could match returns [] at once (one combined test, same result)"""
    ros = set(roster); spans = []; found = {}
    if FAST['on'] and not (symbols or '').strip():
        t0 = title or ''; t_rx, p_rx = _fast_rx(S, ros)
        if not (S.paren_rx.search(t0) or S.pair_rx.search(t0) or (t_rx and t_rx.search(t0)) or (p_rx and p_rx.search(t0))):
            return []
    for s in (symbols or '').split():
        c = _strip_symbol(S, s)
        if c in ros and c not in found:
            found[c] = ('symbol', '', -1)
    t = title or ''
    for m in S.paren_rx.finditer(t):
        c = _strip_symbol(S, m.group(1))
        if c in ros:
            spans.append((m.start(), m.end(), c, 'symbol', ''))
    for m in S.pair_rx.finditer(t):
        c = _strip_symbol(S, m.group(0))
        if c in ros:
            spans.append((m.start(), m.end(), c, 'symbol', ''))
    for c in ros:
        if len(c) >= S.ticker_min_len and c not in S.ticker_stop:
            for m in _ticker_rx(S, c).finditer(t):
                spans.append((m.start(), m.end(), c, 'symbol', ''))
        for rx, q in S.phrase_rx.get(c, ()):
            for m in rx.finditer(t):
                spans.append((m.start(), m.end(), c, 'phrase', q))
    keep = []
    for sp in sorted(spans, key=lambda x: (-(x[1] - x[0]), x[0], x[2])):
        if any(not (sp[1] <= k[0] or sp[0] >= k[1]) for k in keep):
            continue
        keep.append(sp)
    rank = {'symbol': 3, 'unique': 2, 'phrase': 2, 'generic': 1}
    for st, en, c, m, q in sorted(keep, key=lambda x: x[0]):
        old = found.get(c)
        new = (m, q, st)
        if old is None:
            found[c] = new
        elif rank[m if m == 'symbol' else q] > rank[old[0] if old[0] == 'symbol' else old[1]]:
            found[c] = (new[0], new[1], old[2] if old[2] >= 0 else st)
    return [(c, m, q) for c, (m, q, st) in sorted(found.items(), key=lambda kv: (kv[1][2], kv[0]))]


# ---------------------------------------------------------------- steps 2 and 3
def stream_of(S, title):
    for st, rx in S.stream_rx:
        if rx.search(title):
            return st
    return 'OTHER'


def kind_of(S, title, venue=False):
    for k, rx in S.kind_rx:
        if rx.search(title) or (venue and k == 'delisting' and S.delisting_venue_rx.search(title)):
            return k
    return 'other'


MUTANT = {'no_catalog': False}
_LABEL_RX = re.compile(r'^\[([^\]]*)\]')


def kind_of_item(S, item):
    """a venue item's kind: its own catalogue label (body_hint, or a '[label]' title prefix on the live path) when venue_catalog_kind
    names it; else the word rules (kind_of)"""
    t = item.get('title') or ''
    venue = item.get('source_kind') in S.venue_kinds
    if venue and not MUTANT['no_catalog']:
        m = _LABEL_RX.match(t)
        k = S.venue_catalog_kind.get(item.get('body_hint') or (m.group(1) if m else ''))
        if k:
            return k
    return kind_of(S, '' if t == NO_TITLE else t, venue=venue)


def words_of(S, title):
    return frozenset(w for w in re.findall(r'[a-z0-9]+', (title or '').lower()) if w not in S.stop_words)


# ---------------------------------------------------------------- memory (the last 6 h)
class Memory:
    def __init__(self, settings):
        self.S = settings; self.items = collections.deque()      # (known_at, item_id, source, key coins, words)

    def add(self, known, iid, source, keys, words):
        self.items.append((known, iid, source, keys, words)); self.prune(known)

    def prune(self, now):
        lim = now - self.S.memory_s * US
        while self.items and self.items[0][0] < lim:
            self.items.popleft()

    def story(self, now, key, words):
        """the items of the last memory_s about this coin key whose titles overlap these words (Jaccard)"""
        lim = now - self.S.memory_s * US; out = []
        if not words:
            return out
        for k, iid, src, keys, w in self.items:
            if k < lim or key not in keys or not w:
                continue
            if len(w & words) / float(len(w | words)) >= self.S.story_overlap:
                out.append((k, iid, src))
        return out

    def size(self):
        return len(self.items)


# ---------------------------------------------------------------- step 4: the level
def _is_futures_venue(S, item, title):
    src = item['source']
    return src in S.futures_sources or (src in S.futures_cms and bool(S.futures_rx.search(title)))


def _is_spot_venue(S, item, title):
    src = item['source']
    return src in S.spot_sources or (src in S.futures_cms and not S.futures_rx.search(title))


def _level(S, item, coin, match, quality, stream, kind, title):
    """(level, rule) of an item row, first matching rule wins; P1 rules only when the P1 guards hold"""
    fam = item['family']
    if fam == 'CALENDAR':
        return ('P1', 'R6') if item.get('impact') == 'P1' else ('P2', 'R9')
    ours = coin not in ('MARKET', 'OTHER')
    strong = ours and (match == 'symbol' or quality in ('unique', 'phrase'))
    venue = item.get('source_kind') in S.venue_kinds
    pub, known = int(item['published_us']), int(item['known_at_us'])
    fresh = 0 <= known - pub <= S.fresh_s * US
    p1_ok = fresh and int(item.get('first_poll_after_start') or 0) == 0 and not (fam == 'GDELT' and item.get('trust') == 'C')
    shock = bool(S.shock_rx.search(title))
    if fam == 'GDELT' and item.get('gdelt_file') == 'political' and not shock:
        return ('P3', 'R10') if stream != 'OTHER' or ours else ('P0', 'R11')
    src = item['source']
    if p1_ok:
        if strong and kind == 'delisting' and venue and _is_futures_venue(S, item, title):
            return 'P1', 'R1'
        if strong and kind == 'contract' and venue and _is_futures_venue(S, item, title):
            return 'P1', 'R2'
        if strong and kind == 'listing' and venue and _is_spot_venue(S, item, title):
            return 'P1', 'R3'
        if strong and kind == 'security' and item.get('trust') == 'A':
            return 'P1', 'R4'
        if coin == 'MARKET' and kind == 'regulation' and src in S.reg_originators:
            return 'P1', 'R5'
        if coin == 'MARKET' and kind == 'trade_policy' and src in S.trade_originators:
            return 'P1', 'R5b'
        if coin == 'MARKET' and stream in ('POLITICAL', 'TRADFI') and shock and item.get('trust') == 'A':
            return 'P1', 'R6b'
    if strong and venue:
        return 'P2', 'R7'
    if strong:
        return 'P2', 'R8'
    if ours or (coin == 'MARKET' and stream != 'OTHER'):
        return 'P3', 'R10'
    return 'P0', 'R11'


def _story_level(S, item, stream, kind, title, span_us, strong):
    age = int(item['known_at_us']) - int(item['published_us'])
    if int(item.get('first_poll_after_start') or 0) or not (0 <= age <= S.fresh_s * US):
        return 'P2', 'R8'
    if item['family'] == 'GDELT' and item.get('gdelt_file') == 'political' and not S.shock_rx.search(title):
        return 'P3', 'R10'
    fast = span_us <= S.story_fast_s * US
    if stream == 'COIN' and kind == 'security' and fast and strong:
        return 'P1', 'R4'
    if stream in ('POLITICAL', 'TRADFI') and fast and S.shock_rx.search(title):
        return 'P1', 'R6b'
    if stream in ('POLITICAL', 'TRADFI') and fast:
        return 'P2', 'R9'
    return 'P2', 'R8'


# ---------------------------------------------------------------- one item
def _title(item):
    t = item.get('title') or ''
    return '' if t == NO_TITLE else t


def classify(item, memory, roster, roster_sha):
    """the rows of one item at its known_at (section 4): one row per coin of ours (or one MARKET or OTHER row), plus one story row per
    coin key when its story reaches 3 different sources with this item"""
    S = memory.S
    t = _title(item); known = int(item['known_at_us'])
    if item['family'] == 'CALENDAR':
        cs = [(item.get('coin') or 'MARKET', 'none', '')]; stream = item.get('stream') or 'TRADFI'
        kind = 'macro' if stream == 'TRADFI' else kind_of(S, t)
    else:
        cs = coins_of(S, t, item.get('symbols', ''), roster)
        stream = 'COIN' if cs else stream_of(S, t)
        kind = kind_of_item(S, item)
        if not cs:
            cs = [('MARKET' if stream != 'OTHER' else 'OTHER', 'none', '')]
    words = words_of(S, t)
    base = dict(item_id=item['item_id'], stream=stream, kind=KINDS.index(kind), source=item['source'], source_kind=item.get('source_kind', ''),
                family=item['family'], trust=item.get('trust', ''), published_utc=int(item['published_us']), known_at_utc=known,
                time_rule=item.get('time_rule', ''), first_poll_after_start=int(item.get('first_poll_after_start') or 0),
                title=item.get('title') or '', url=item.get('url') or '', rules_sha=S.rules_sha, roster_sha=roster_sha)
    rows = []; stories = []
    for i, (c, m, q) in enumerate(cs):
        lv, rule = _level(S, item, c, m, q, stream, kind, t)
        st = memory.story(known, c, words) if c != 'OTHER' else []
        members = st + [(known, item['item_id'], item['source'])]
        first = min(members)
        srcs_before = {s for _, _, s in st}
        n = len(srcs_before | {item['source']})
        rows.append(dict(base, row=i, coin=c, level=lv, rule=rule, match=m, quality=q, cluster_id=first[1], n_sources=n, spread_min=''))
        if n == 3 and len(srcs_before) == 2 and item['source'] not in srcs_before and item['family'] != 'CALENDAR':
            strong = m == 'symbol' or q in ('unique', 'phrase')
            slv, srule = _story_level(S, item, stream, kind, t, known - first[0], strong)
            stories.append(dict(base, coin=c, level=slv, rule=srule, match=m, quality=q, cluster_id=first[1], n_sources=3,
                                spread_min=(known - first[0]) / 60.0 / US))
    for j, s in enumerate(stories):
        s['row'] = len(rows) + j
    if item['family'] != 'CALENDAR':
        memory.add(known, item['item_id'], item['source'], frozenset(c for c, _, _ in cs if c != 'OTHER'), words)
    return rows + stories


# ---------------------------------------------------------------- the driver
def run(items, settings, roster_for_day, tail=()):
    """THE DRIVER (one code path, live and history): tail items warm the memory only; items classified in (known_at, item_id) order"""
    mem = Memory(settings); out = []
    key = lambda x: (int(x['known_at_us']), x['item_id'])
    for it in sorted(tail, key=key):
        D = utc_day(int(it['known_at_us'])); ro, rs = roster_for_day(D)
        classify(it, mem, ro, rs)
    for it in sorted(items, key=key):
        D = utc_day(int(it['known_at_us'])); ro, rs = roster_for_day(D)
        out.extend(classify(it, mem, ro, rs))
    return out


def _sorted(rows):
    return sorted(rows, key=lambda r: (r['known_at_utc'], r['item_id'], r['row']))


def write_class_csv(rows, path):
    """class.csv written whole: tmp, fsync, os.replace (a failed write leaves the final path as it was)"""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(CLASS_COLUMNS)
        for r in rows:
            w.writerow([r[c] for c in CLASS_COLUMNS])
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
    return path


def read_class_csv(path):
    out = []
    with open(path, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            for c in INT_COLS:
                r[c] = int(r[c])
            r['spread_min'] = '' if r['spread_min'] == '' else float(r['spread_min'])
            out.append(r)
    return out


def history_day(D, items_for_day, settings, roster_for_day, out_root):
    """day D: the items of the files of D-1 and D; those known in [D - 6 h, D) warm the memory; the rows known in [D, D + 1) are written
    to out_root/sealed/day=D/<class name>/class.csv with MANIFEST.json"""
    d0 = day_start(D); prev = utc_day(d0 - DAY_US)
    its = list(items_for_day(prev)) + list(items_for_day(D))
    seen = set(); uniq = []
    for it in its:
        if it['item_id'] not in seen:
            seen.add(it['item_id']); uniq.append(it)
    tail = [x for x in uniq if d0 - settings.memory_s * US <= int(x['known_at_us']) < d0]
    day = [x for x in uniq if d0 <= int(x['known_at_us']) < d0 + DAY_US]
    rows = _sorted(run(day, settings, roster_for_day, tail=tail))
    d = os.path.join(out_root, 'sealed', 'day=%d' % D, class_name(settings))
    p = write_class_csv(rows, os.path.join(d, 'class.csv'))
    write_manifest(d, D, settings, rows)
    return p


def write_manifest(d, D, S, rows):
    m = dict(day=D, class_name=class_name(S), rules_sha=S.rules_sha, coins_sha=S.coins_sha, rows=len(rows),
             class_csv_sha16=sha16_bytes(open(os.path.join(d, 'class.csv'), 'rb').read()),
             code_sha16=sha16_bytes(open(os.path.abspath(__file__), 'rb').read()))
    tmp = os.path.join(d, 'MANIFEST.json.tmp')
    with open(tmp, 'w') as f:
        json.dump(m, f, sort_keys=True); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, os.path.join(d, 'MANIFEST.json'))


# ---------------------------------------------------------------- the research values (NEWS.COIN)
_CODES = None


def catalog_codes():
    """the codes of NEWS_CODES_V1 (LAB1): G (GDELT) and F (feed) never pooled, C schedules, GL/FL labels"""
    meanings = [('01', 'P1 rows in the last 15 min', 'count'), ('02', 'P2 rows in the last 15 min', 'count'),
                ('03', 'P1 to P3 rows in the last 60 min', 'count'),
                ('04', 'seconds since the last P1 row (absent with its reason when none in 24 h)', 'seconds'),
                ('05', 'seconds since the last P2 or higher row (absent when none in 24 h)', 'seconds'),
                ('06', 'most sources in one story known by the minute end, last 60 min', 'count'),
                ('07', 'rows in the last 60 min, kind group security', 'count'), ('08', 'rows in the last 60 min, kind group venue listing or delisting', 'count'),
                ('09', 'rows in the last 60 min, kind group venue contract', 'count'), ('10', 'rows in the last 60 min, kind group regulation or trade_policy', 'count'),
                ('11', 'rows in the last 60 min, kind group macro', 'count'), ('12', 'rows in the last 60 min, kind group other', 'count'),
                ('13', 'COVERAGE: rows matched to this coin by symbol or unique name, last 30 days (0 = no coverage, not no news)', 'count')]
    out = []
    for fam, words in (('G', 'GDELT items only'), ('F', 'live feed items only')):
        for n, m, u in meanings:
            out.append(dict(code='NEWS.%s%s' % (fam, n), value='%s [%s]' % (m, words), unit=u, clock_s=60, scope='coin+market', role='input', family=fam))
    out += [dict(code='NEWS.C01', value='seconds to the next P1 scheduled release (MARKET; absent beyond 24 h)', unit='seconds', clock_s=60, scope='market', role='input', family='schedule'),
            dict(code='NEWS.C02', value='seconds since the last P1 scheduled release (MARKET; absent beyond 24 h)', unit='seconds', clock_s=60, scope='market', role='input', family='schedule'),
            dict(code='NEWS.C03', value='seconds to the next crypto calendar event of this coin (absent beyond 7 days)', unit='seconds', clock_s=60, scope='coin+market', role='input', family='schedule')]
    for fam, w in (('G', 'GDELT'), ('F', 'live feed')):
        out.append(dict(code='NEWS.%sL01' % fam, value='LABEL, research only, never an input: kind group of the nearest P1 or P2 story about this coin or MARKET PUBLISHED within 30 min of the minute (0 = none); known 60 min after the minute [%s]' % w,
                        unit='kind_code', clock_s=60, scope='coin+market', role='label', family=fam))
        out.append(dict(code='NEWS.%sL02' % fam, value="LABEL: signed seconds from the minute to that story's published time [%s]" % w,
                        unit='seconds', clock_s=60, scope='coin+market', role='label', family=fam))
    return out


def _kgroup(kind):
    return KIND_GROUP.get(KINDS[kind] if isinstance(kind, int) else kind, 6)


def minute_values(rows, D, coins, settings, calendar_items=(), live=False):
    """{code: {coin: [(value, reason)] x 1440}}; entry k = the value as known at D 00:00 + 60 k s: rows with known_at <= t (an item known
    at 12:00:30 is in the 12:01 value); a value None is absent with its reason"""
    S = settings; d0 = day_start(D); T = [d0 + k * MIN_US for k in range(1440)]
    by = collections.defaultdict(list)
    for r in rows:
        f = _FAM.get(r['family'])
        if f:
            by[(f, r['coin'])].append(r)
    out = {c['code']: {} for c in catalog_codes() if not (live and c['role'] == 'label')}
    W15, W60, W24, W30d = 15 * MIN_US, 60 * MIN_US, DAY_US, S.coverage_days * DAY_US
    for f in ('G', 'F'):
        for coin in coins:
            rs = sorted(by.get((f, coin), []), key=lambda r: (r['known_at_utc'], r['item_id'], r['row']))
            ks = [r['known_at_utc'] for r in rs]
            lv = [r['level'] for r in rs]
            res = {n: [] for n in range(1, 14)}
            for t in T:
                hi = bisect.bisect_right(ks, t)
                lo15 = bisect.bisect_right(ks, t - W15); lo60 = bisect.bisect_right(ks, t - W60); lo24 = bisect.bisect_right(ks, t - W24)
                lo30 = bisect.bisect_right(ks, t - W30d)
                res[1].append((sum(1 for i in range(lo15, hi) if lv[i] == 'P1'), ''))
                res[2].append((sum(1 for i in range(lo15, hi) if lv[i] == 'P2'), ''))
                res[3].append((sum(1 for i in range(lo60, hi) if lv[i] in ('P1', 'P2', 'P3')), ''))
                p1 = [ks[i] for i in range(lo24, hi) if lv[i] == 'P1']
                res[4].append(((t - p1[-1]) // US, '') if p1 else (None, 'NONE_IN_24H'))
                p2 = [ks[i] for i in range(lo24, hi) if lv[i] in ('P1', 'P2')]
                res[5].append(((t - p2[-1]) // US, '') if p2 else (None, 'NONE_IN_24H'))
                res[6].append((max([int(rs[i]['n_sources']) for i in range(lo60, hi)] or [0]), ''))
                g = collections.Counter(_kgroup(rs[i]['kind']) for i in range(lo60, hi) if lv[i] in ('P1', 'P2', 'P3'))
                for n, grp in zip(range(7, 13), range(1, 7)):
                    res[n].append((g.get(grp, 0), ''))
                res[13].append((sum(1 for i in range(lo30, hi) if rs[i]['match'] == 'symbol' or (rs[i]['match'] == 'phrase' and rs[i]['quality'] == 'unique')), ''))
            for n in range(1, 14):
                out['NEWS.%s%02d' % (f, n)][coin] = res[n]
            if not live:
                l1, l2 = _labels(by.get((f, coin), []) + (by.get((f, 'MARKET'), []) if coin != 'MARKET' else []), T)
                out['NEWS.%sL01' % f][coin] = l1; out['NEWS.%sL02' % f][coin] = l2
    rel = sorted((int(x['release_us']), int(x.get('known_since_us') or 0), x) for x in calendar_items if x.get('row_type', 'release') == 'release')
    for coin in coins:
        c1, c2, c3 = [], [], []
        for t in T:
            if coin == 'MARKET':
                nxt = [r for r, ks, x in rel if x.get('impact') == 'P1' and x.get('stream', 'TRADFI') == 'TRADFI' and ks <= t and t < r <= t + DAY_US]
                prv = [r for r, ks, x in rel if x.get('impact') == 'P1' and x.get('stream', 'TRADFI') == 'TRADFI' and ks <= t and t - DAY_US <= r <= t]
                c1.append(((nxt[0] - t) // US, '') if nxt else (None, 'NONE_IN_24H'))
                c2.append(((t - prv[-1]) // US, '') if prv else (None, 'NONE_IN_24H'))
            else:
                c1.append((None, 'MARKET_SCOPE')); c2.append((None, 'MARKET_SCOPE'))
            ev = [r for r, ks, x in rel if x.get('stream') == 'CRYPTO' and (x.get('coin') or 'MARKET') == coin and ks <= t and t < r <= t + 7 * DAY_US]
            c3.append(((ev[0] - t) // US, '') if ev else (None, 'NONE_IN_7D'))
        out['NEWS.C01'][coin] = c1; out['NEWS.C02'][coin] = c2; out['NEWS.C03'][coin] = c3
    return out


def _labels(rs, T):
    """GL01/GL02 (or FL): the nearest P1 or P2 row PUBLISHED within 30 min of the minute, using rows known by the minute + 60 min"""
    cand = sorted((int(r['published_utc']), int(r['known_at_utc']), r['item_id'], r['kind']) for r in rs if r['level'] in ('P1', 'P2'))
    l1, l2 = [], []
    for t in T:
        best = None
        for p, k, iid, kind in cand:
            if abs(p - t) <= 30 * MIN_US and k <= t + LABEL_KNOWN_AFTER_S * US:
                key = (abs(p - t), p, iid)
                if best is None or key < best[0]:
                    best = (key, p, kind)
        if best is None:
            l1.append((0, '')); l2.append((None, 'NO_STORY'))
        else:
            l1.append((_kgroup(best[2]), '')); l2.append(((best[1] - t) // US, ''))
    return l1, l2


# ---------------------------------------------------------------- the attention budget (section 4c)
_TRUST = {'A': 0, 'B': 1, 'C': 2}


def _line(r):
    return {k: r[k] for k in LIVE_FIELDS} | {'level': r['level']}


def budget(rows, now_us, settings):
    """the live tab: P1 always, P2 within p2_per_hour lines a clock hour and p2_per_coin_6h per coin in 6 h (most sources, then trust,
    then earliest stay), one line per story (cluster), newest first; the rest of P2 and P3 to 'more' (last more_hours, at most more_max)"""
    S = settings; lo = now_us - S.more_hours * 3600 * US
    rs = [r for r in rows if lo < int(r['known_at_utc']) <= now_us and r['level'] in ('P1', 'P2', 'P3')]
    best = {}
    for r in sorted(rs, key=lambda r: ({'P1': 0, 'P2': 1, 'P3': 2}[r['level']], -int(r['n_sources']), int(r['known_at_utc']), r['item_id'])):
        key = (r['cluster_id'], r['coin'])
        if key not in best:
            best[key] = r
    lines = list(best.values())
    live = [r for r in lines if r['level'] == 'P1']; more = [r for r in lines if r['level'] == 'P3']
    hour = collections.Counter(); per = collections.defaultdict(list)
    for r in sorted((r for r in lines if r['level'] == 'P2'), key=lambda r: (-int(r['n_sources']), _TRUST.get(r['trust'], 3), int(r['known_at_utc']), r['item_id'])):
        k = int(r['known_at_utc']); h = k // (3600 * US)
        if hour[h] < S.p2_per_hour and sum(1 for x in per[r['coin']] if abs(x - k) < 6 * 3600 * US) < S.p2_per_coin_6h:
            live.append(r); hour[h] += 1; per[r['coin']].append(k)
        else:
            more.append(r)
    order = lambda xs: sorted(xs, key=lambda r: (-int(r['known_at_utc']), r['item_id'], r['coin']))
    return {'live': [_line(r) for r in order(live)], 'more': [_line(r) for r in order(more)][:S.more_max]}


# ---------------------------------------------------------------- the calendars (section 4b)
_MONTHS = {m.lower(): i for i, m in enumerate(_cal.month_name) if m}
_MONTHS.update({m.lower(): i for i, m in enumerate(_cal.month_abbr) if m})
_RX_ISO = re.compile(r'(\d{4})-(\d{2})-(\d{2})\D{1,10}?(\d{1,2}):(\d{2})\s*(am|pm)?\s*\(?UTC', re.I)
_RX_MDY = re.compile(r'([A-Za-z]{3,9})\.? (\d{1,2}), (\d{4}),? (?:at )?(\d{1,2}):(\d{2})\s*(am|pm)?\s*\(?UTC', re.I)
_RX_TMDY = re.compile(r'(\d{1,2}):(\d{2})\s*(am|pm)?\s*\(?UTC\)? on ([A-Za-z]{3,9})\.? (\d{1,2}), (\d{4})', re.I)


def _hm(h, m, ap):
    h = int(h); m = int(m)
    if ap:
        ap = ap.lower()
        if ap == 'pm' and h < 12:
            h += 12
        if ap == 'am' and h == 12:
            h = 0
    return h, m


def date_in_text(text):
    """the release time of a dated event written in a venue text ('on 2026-10-30 at 08:00 (UTC)', 'on Oct 30, 2026, 8:00AM UTC', 'at
    8:00 am UTC on October 30, 2026'), or None"""
    t = text or ''
    m = _RX_ISO.search(t)
    if m:
        h, mi = _hm(m.group(4), m.group(5), m.group(6))
        return _cal.timegm((int(m.group(1)), int(m.group(2)), int(m.group(3)), h, mi, 0)) * US
    m = _RX_MDY.search(t)
    if m and m.group(1).lower() in _MONTHS:
        h, mi = _hm(m.group(4), m.group(5), m.group(6))
        return _cal.timegm((int(m.group(3)), _MONTHS[m.group(1).lower()], int(m.group(2)), h, mi, 0)) * US
    m = _RX_TMDY.search(t)
    if m and m.group(4).lower() in _MONTHS:
        h, mi = _hm(m.group(1), m.group(2), m.group(3))
        return _cal.timegm((int(m.group(6)), _MONTHS[m.group(4).lower()], int(m.group(5)), h, mi, 0)) * US
    return None


def _last_friday(y, m):
    last = _cal.monthrange(y, m)[1]
    d = dt.date(y, m, last)
    while d.weekday() != 4:
        d -= dt.timedelta(days=1)
    return d


def expiry_events(first_day, last_day, settings=None):
    """the fixed crypto calendar rules: Deribit options expiry, the last Friday of each month at expiry_hour_utc (quarterly in March,
    June, September and December, monthly otherwise), and the CME bitcoin futures monthly expiry the same Friday at cme_time_london (16:00 London: 15:00 UTC in summer, 16:00 UTC in winter)"""
    S = settings or _default_settings()
    a = dt.datetime.strptime(str(first_day), '%Y%m%d').date(); b = dt.datetime.strptime(str(last_day), '%Y%m%d').date()
    out = []; y, m = a.year, a.month
    while (y, m) <= (b.year, b.month):
        f = _last_friday(y, m)
        if a <= f <= b:
            q = m in (3, 6, 9, 12)
            for name, hour, src in (('Deribit %s options expiry' % ('quarterly' if q else 'monthly'), S.expiry_hour_utc, 'deribit'),
                                    ('CME bitcoin futures monthly expiry', None, 'cme')):
                if hour is None:
                    from zoneinfo import ZoneInfo
                    hh, mm = (int(x) for x in S.cme_time_london.split(':'))
                    t = int(dt.datetime(f.year, f.month, f.day, hh, mm, tzinfo=ZoneInfo('Europe/London')).timestamp()) * US
                else:
                    t = _cal.timegm((f.year, f.month, f.day, hour, 0, 0)) * US
                out.append(dict(item_id=sha16_bytes(('%s|%d' % (name, t)).encode()), event_id=sha16_bytes(('%s|%d' % (name, t)).encode()),
                                name=name, title=name, stream='CRYPTO', coin='MARKET', impact='P2', status='scheduled', known_since_us=0,
                                release_us=t, row_type='release', source=src, source_kind='calendar', trust='A', published_us=t, known_at_us=t,
                                first_poll_after_start=0, url='', symbols='', body_hint='', family='CALENDAR', time_rule='SCHEDULE', gdelt_file=''))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


_DEF = None


def _default_settings():
    global _DEF
    if _DEF is None:
        _DEF = load_settings()
    return _DEF


def calendar_json(rows, calendar_items, now_us):
    """{macro, crypto}: the events of the last 7 days and the next 30 days, one row per event (its release)"""
    out = {'macro': [], 'crypto': []}; seen = set()
    for x in sorted(calendar_items, key=lambda x: (int(x['release_us']), x.get('event_id', ''))):
        if x.get('row_type', 'release') != 'release':
            continue
        r = int(x['release_us'])
        if not (now_us - 7 * DAY_US <= r <= now_us + 30 * DAY_US):
            continue
        eid = x.get('event_id') or x['item_id']
        if eid in seen:
            continue
        seen.add(eid)
        row = dict(event_id=eid, time_utc=r, name=x.get('name', x.get('title', '')), stream=x.get('stream', 'TRADFI'), coin=x.get('coin', 'MARKET'),
                   impact=x.get('impact', 'P2'), source=x.get('source', ''), trust=x.get('trust', ''), status=x.get('status', 'scheduled'),
                   known_since_utc=int(x.get('known_since_us') or 0))
        out['macro' if row['stream'] == 'TRADFI' else 'crypto'].append(row)
    return out
