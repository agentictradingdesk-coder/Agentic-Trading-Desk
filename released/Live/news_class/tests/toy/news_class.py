"""TOY reference of news_class (TEST1, 23 Oct 2026). Its only job: prove that every test passes on a correct build and fails on each
planted mutant (env NEWS_MUTANT). It is NOT the build and never runs on real data: BUILD1 builds team/RESEARCH/tools/news_class/
from ARCH_NEWS_CLASS_V2, not from this file. Standard Python only. Interface: tests/INTERFACE_NEWS_CLASS_V1.md."""
import bisect, calendar, datetime as dt, hashlib, json, os, re

US = 1_000_000
HOME = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('NEWS_MUTANT', '')
KINDS = ['other', 'delisting', 'listing', 'contract', 'maintenance', 'unlock', 'security', 'regulation', 'trade_policy', 'macro',
         'partnership', 'market']
KIND_ORDER = ['delisting', 'listing', 'contract', 'maintenance', 'unlock', 'security', 'regulation', 'trade_policy', 'macro',
              'partnership', 'market']
KIND_GROUP = {'security': 1, 'listing': 2, 'delisting': 2, 'contract': 3, 'regulation': 4, 'trade_policy': 4, 'macro': 5}
CLASS_COLUMNS = ['item_id', 'row', 'coin', 'stream', 'kind', 'level', 'rule', 'match', 'quality', 'cluster_id', 'n_sources',
                 'spread_min', 'source', 'source_kind', 'family', 'trust', 'published_utc', 'known_at_utc', 'time_rule',
                 'first_poll_after_start', 'title', 'url', 'rules_sha', 'roster_sha']
INT_COLS = ('row', 'kind', 'n_sources', 'published_utc', 'known_at_utc', 'first_poll_after_start')
LABEL_KNOWN_AFTER_S = 3600
LEVELS = ('P0', 'P1', 'P2', 'P3')


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(p):
    with open(p, 'rb') as f:
        return sha16_bytes(f.read())


def day_of(us):
    return int(dt.datetime.fromtimestamp(us // US, dt.timezone.utc).strftime('%Y%m%d'))


def d0_us(D):
    return calendar.timegm(dt.datetime.strptime(str(D), '%Y%m%d').timetuple()) * US


def prev_day(D):
    return int((dt.datetime.strptime(str(D), '%Y%m%d') - dt.timedelta(days=1)).strftime('%Y%m%d'))


class Settings:
    def __init__(self, rules_path, coins_path):
        self.rules_path, self.coins_path = rules_path, coins_path
        self.rules_sha, self.coins_sha = sha16_file(rules_path), sha16_file(coins_path)
        kv = {}
        for ln in open(rules_path, encoding='utf-8'):
            if ln.startswith('#') or ln.startswith('key\t') or not ln.strip():
                continue
            k, v = ln.rstrip('\n').split('\t', 1)
            kv[k] = v
        self.kv = kv
        num = lambda k: int(kv[k])
        self.batch_delay_s = 0 if M == 'batch_no_delay' else num('batch_delay_s')
        if self.batch_delay_s < 900 and M != 'batch_no_delay':
            raise ValueError('batch_delay_s under 900 s')
        self.publisher_lag_s, self.fresh_s = num('publisher_lag_s'), num('fresh_s')
        self.story_s = num('story_window_s') * (2 if M == 'long_memory' else 1)
        self.fast_s, self.overlap = num('fast_window_s'), float(kv['overlap'])
        self.p2_per_hour, self.p2_per_coin_6h = num('p2_per_hour'), num('p2_per_coin_6h')
        self.more_max, self.more_hours = num('more_max'), num('more_hours')
        self.lists = {k: [w for w in v.split('|') if w] for k, v in kv.items()}
        self.coins = []
        for ln in open(coins_path, encoding='utf-8'):
            if ln.startswith('#') or ln.startswith('coin\t') or not ln.strip():
                continue
            c, ph, q = ln.rstrip('\n').split('\t')
            self.coins.append((c, ph, q))
        self._re = {}

    def words(self, key):
        return self.lists.get(key, [])

    def rx(self, key):
        if key not in self._re:
            ws = sorted(self.words(key), key=len, reverse=True)
            self._re[key] = re.compile(r'(?<![a-z0-9])(' + '|'.join(re.escape(w.lower()) for w in ws) + r')(?![a-z0-9])') if ws else None
        return self._re[key]

    def hit(self, key, text):
        r = self.rx(key)
        return bool(r and r.search(text.lower()))


def load_settings(rules_path=None, coins_path=None):
    return Settings(rules_path or os.path.join(HOME, 'RULES_TOY_V1.tsv'), coins_path or os.path.join(HOME, 'COINS_TOY_V1.tsv'))


def class_name(settings):
    return 'class_%s_%s' % (settings.rules_sha, settings.coins_sha)


# ---------- step 1: coins ----------
def _sym_coin(sym, roster):
    s = sym.upper().strip('()')
    for suf in ('USDT', 'USDC', 'USD', '-USD', '-PERP', 'PERP'):
        if s.endswith(suf) and len(s) > len(suf):
            s = s[:-len(suf)].rstrip('-')
            break
    if s.startswith('1000') and len(s) > 4:
        s = s[4:]
    return s if s in roster else None


def match_coins(item, settings, roster):
    out = {}
    syms = item.get('symbols', '').split()
    for s in syms:
        c = _sym_coin(s, roster)
        if c:
            out.setdefault(c, ('symbol', 'unique'))
    title = '' if item.get('title') == 'NO_TITLE' else item.get('title', '')
    if item.get('source_kind') != 'list_diff':
        for m in re.finditer(r'(?<![A-Za-z0-9])([A-Z0-9]{2,16}(?:USDT|USDC))(?![A-Za-z0-9])', title):
            c = _sym_coin(m.group(1), roster)
            if c:
                out.setdefault(c, ('symbol', 'unique'))
        for m in re.finditer(r'\(([A-Z0-9]{1,12})\)', title):
            c = _sym_coin(m.group(1), roster)
            if c:
                out.setdefault(c, ('symbol', 'unique'))
        low = title.lower()
        spans = []
        for c, ph, q in settings.coins:
            if c not in roster:
                continue
            pat = re.escape(ph.lower())
            rx = (pat if M == 'no_word_bound' else r'(?<![a-z0-9])' + pat + r'(?![a-z0-9])')
            flags = 0
            if q == 'generic' and len(ph) <= 2 and M != 'no_word_bound':     # a short generic name must be written alone, as a word in caps
                rx = r'(?<![A-Za-z0-9&])' + re.escape(ph.upper()) + r'(?![A-Za-z0-9&])'
                for mm in re.finditer(rx, title):
                    spans.append((mm.start(), mm.end(), c, q))
                continue
            for mm in re.finditer(rx, low, flags):
                spans.append((mm.start(), mm.end(), c, q))
        spans.sort(key=lambda s: (-(s[1] - s[0]), s[0]) if M != 'shortest_span' else ((s[1] - s[0]), s[0]))
        taken = []
        for a, b, c, q in spans:
            if any(a < y and x < b for x, y in taken):
                continue
            taken.append((a, b))
            if c not in out:
                out[c] = ('phrase', 'unique' if (q == 'unique' or M == 'drop_generic_guard') else q)
    return sorted(out.items())


def text_stream(settings, text):
    for s, k in (('CRYPTO', 'words_crypto'), ('POLITICAL', 'words_political'), ('TRADFI', 'words_tradfi')):
        if settings.hit(k, text):
            return s
    return 'OTHER'


def kind_of(item, settings, text):
    if item.get('source_kind') == 'list_diff':
        m = re.match(r'\S+\s+\S+\s+(\w+):\s*(.*?)\s*->\s*(.*)$', text)
        if m:
            f, old, new = m.group(1).lower(), m.group(2).lower(), m.group(3).lower()
            if f in ('isdelisted', 'status') and (new in ('true', 'settling', 'break', 'delisted', 'close') or 'settl' in new):
                return 'delisting'
            if old in ('none', '', 'absent'):
                return 'listing'
            if f in ('maxleverage', 'onlyisolated', 'fundingintervalhours', 'adjustedfundingratecap', 'adjustedfundingratefloor', 'cap'):
                return 'contract'
    for k in KIND_ORDER:
        if settings.hit('kind_' + k, text):
            return k
    return 'other'


def _site(src):
    return src.lower()


# ---------- the memory: the last 6 h ----------
class Memory:
    def __init__(self, settings):
        self.s = settings
        self.items = []        # (known_at_us, item_id, item, words, coins)

    def add(self, item, words, coins):
        self.items.append((item['known_at_us'], item['item_id'], item, words, coins))

    def evict(self, now_us):
        lo = now_us - self.s.story_s * US
        self.items = [x for x in self.items if x[0] > lo]

    def size(self):
        return len(self.items)

    def window(self, now_us, s):
        lo = now_us - s * US
        return [x for x in self.items if lo < x[0] <= now_us]


def title_words(settings, title):
    t = '' if title == 'NO_TITLE' else title
    stop = set(settings.words('stop_words'))
    return frozenset(w for w in re.findall(r'[a-z0-9%]+', t.lower()) if w not in stop)


def overlap(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def _fresh(item, settings):
    if M == 'drop_freshness':
        return True
    return item['published_us'] >= item['known_at_us'] - settings.fresh_s * US


def _p1_allowed(item, settings):
    if item.get('first_poll_after_start') and M != 'drop_first_poll':
        return False
    if not _fresh(item, settings):
        return False
    if item.get('family') == 'GDELT' and item.get('trust') == 'C' and M != 'drop_gdelt_cap':
        return False
    return True


def _venue(item, settings):
    return item.get('source', '') in settings.words('venue_sources')


def _level_item(item, settings, coin, ours, match, quality, stream, kind, text):
    """first matching rule wins; P1 rules need _p1_allowed"""
    src = _site(item.get('source', ''))
    p1 = _p1_allowed(item, settings)
    named = bool(re.search(r'(?i)binance futures|hyperliquid', text)) and settings.hit('futures_words', text + ' perp')
    fut = src in ('binance_futures', 'hyperliquid') or (src == 'binance_cms' and settings.hit('futures_words', text)) or named
    shock = settings.hit('shock_words', text)
    rules = []
    if item.get('family') == 'CALENDAR':
        if item.get('impact') == 'P1':
            rules.append(('R6', 'P1'))
        elif item.get('row_type') == 'release':
            rules.append(('R9', 'P2'))
        return rules[0] if rules else ('R11', 'P0')
    r1 = ('R1', 'P1') if (ours and kind == 'delisting' and fut) else None
    r7 = ('R7', 'P2') if (ours and _venue(item, settings)) else None
    if M == 'swap_rules' and r7:
        rules.append(r7)
    if r1:
        rules.append(r1)
    if ours and kind == 'contract' and fut:
        rules.append(('R2', 'P1'))
    if ours and kind == 'listing' and src in settings.words('venues_spot'):
        rules.append(('R3', 'P1'))
    if ours and kind == 'security' and item.get('trust') == 'A' and quality == 'unique':
        rules.append(('R4', 'P1'))
    if kind == 'regulation' and src in settings.words('policy_crypto') and stream in ('CRYPTO', 'COIN'):
        rules.append(('R5', 'P1'))
    if kind == 'trade_policy' and coin == 'MARKET' and src in settings.words('policy_trade'):
        rules.append(('R5b', 'P1'))
    if stream in ('POLITICAL', 'TRADFI') and shock and item.get('trust') == 'A':
        rules.append(('R6b', 'P1'))
    if r7:
        rules.append(r7)
    if ours and quality == 'unique':
        rules.append(('R8', 'P2'))
    if ours:
        rules.append(('R10', 'P3'))
    if stream in ('CRYPTO', 'POLITICAL', 'TRADFI', 'COIN'):
        rules.append(('R10', 'P3'))
    rules.append(('R11', 'P0'))
    for r, lv in rules:
        if lv == 'P1' and not p1:
            continue
        if not _fresh(item, settings) and M != 'drop_freshness' and r != 'R11':
            return ('R11', 'P0')
        return (r, lv)
    return ('R11', 'P0')


def _guard_political(items_in_story, settings, text, lv, rule):
    """rows of the political file only go above P3 on the shock or trade words"""
    if M == 'drop_political_guard':
        return lv, rule
    if all(it.get('gdelt_file') == 'political' for it in items_in_story) and lv in ('P1', 'P2'):
        if not (settings.hit('shock_words', text) or settings.hit('kind_trade_policy', text)):
            return 'P3', 'R10'
    return lv, rule


def _row(item, i, coin, stream, kind, level, rule, match, quality, cid, ns, spread, roster_sha, settings):
    return dict(item_id=item['item_id'], row=i, coin=coin, stream=stream, kind=KINDS.index(kind), level=level, rule=rule, match=match,
                quality=quality, cluster_id=cid, n_sources=ns, spread_min=spread, source=item.get('source', ''),
                source_kind=item.get('source_kind', ''), family=item.get('family', ''), trust=item.get('trust', ''),
                published_utc=int(item['published_us']), known_at_utc=int(item['known_at_us']), time_rule=item.get('time_rule', ''),
                first_poll_after_start=int(item.get('first_poll_after_start', 0)), title=item.get('title', ''), url=item.get('url', ''),
                rules_sha=settings.rules_sha, roster_sha=roster_sha)


def classify(item, memory, roster, roster_sha):
    s = memory.s
    now = item['known_at_us']
    text = '' if item.get('title') == 'NO_TITLE' else item.get('title', '')
    words = title_words(s, item.get('title', ''))
    cm = match_coins(item, s, roster)
    tstream = text_stream(s, text)
    kind = kind_of(item, s, text)
    if item.get('family') == 'CALENDAR':
        cm = [] if item.get('coin', 'MARKET') == 'MARKET' else [(item['coin'], ('symbol', 'unique'))]
        tstream = item.get('stream', 'TRADFI')
        kind = 'macro' if tstream == 'TRADFI' else kind
    if M == 'gdelt_stream_shift' and item.get('family') == 'GDELT' and not cm:
        tstream = 'OTHER'
    targets = [(c, mq[0], mq[1], 'COIN') for c, mq in cm] or [('MARKET' if tstream != 'OTHER' else 'OTHER', 'none', '', tstream)]
    if item.get('family') == 'CALENDAR' and not cm:
        targets = [('MARKET', 'none', '', tstream)]
    memory.evict(now)
    rows, extra = [], []
    win = memory.window(now, s.story_s) if M != 'lookahead' else memory.items
    for c, match, quality, stream in targets:
        same = [x for x in win if c in x[4] and overlap(words, x[3]) >= s.overlap] if item.get('family') != 'CALENDAR' else []
        members = sorted(same, key=lambda x: (x[0], x[1]))
        cid = members[0][1] if members else item['item_id']
        src_all = {x[2].get('source') for x in members}
        ns_before = len(src_all) if M != 'cluster_ignore_source' else len(members)
        ns = len(src_all | {item.get('source')}) if M != 'cluster_ignore_source' else len(members) + 1
        fast = [x for x in members if x[0] > now - s.fast_s * US]
        fs_before = len({x[2].get('source') for x in fast})
        fs = len({x[2].get('source') for x in fast} | {item.get('source')})
        ours = c not in ('MARKET', 'OTHER')
        rule, lv = _level_item(item, s, c, ours, match, quality, stream, kind, text)
        lv, rule = _guard_political([item], s, text, lv, rule)
        rows.append((c, stream, kind, lv, rule, match, quality, cid, ns, ''))
        # the story row, at the moment the story reaches 3 sources (6 h) or 3 sources within 60 min
        hit6 = ns_before < 3 <= ns
        hit60 = fs_before < 3 <= fs
        if (hit6 or hit60) and M != 'no_story_row' and members:
            first = members[0]
            base = first[2]
            btext = '' if base.get('title') == 'NO_TITLE' else base.get('title', '')
            alltext = ' | '.join([btext, text] + [x[2].get('title', '') for x in members])
            bstream = stream if ours else (text_stream(s, btext) if text_stream(s, btext) != 'OTHER' else tstream)
            bkind = kind_of(base, s, btext)
            p1 = not item.get('first_poll_after_start') or M == 'drop_first_poll'
            r, l = 'R8', 'P2'
            if hit60 and p1 and ours and bkind == 'security' and quality == 'unique':
                r, l = 'R4', 'P1'
            elif hit60 and p1 and bstream in ('POLITICAL', 'TRADFI') and s.hit('shock_words', alltext):
                r, l = 'R6b', 'P1'
            l, r = _guard_political([item] + [x[2] for x in members], s, alltext, l, r)
            fx = fast if hit60 else members
            t0 = min(x[0] for x in fx) if M != 'spread_from_second' else sorted(x[0] for x in fx)[min(1, len(fx) - 1)]
            spread = round((now - t0) / (60 * US), 3)
            extra.append((c, bstream, bkind, l, r, match, quality, cid, ns if hit6 else fs, spread))
    memory.add(item, words, {c for c, *_ in targets})
    out = [_row(item, i, *r, roster_sha, s) for i, r in enumerate(rows + extra)]
    return out


def _sorted(items):
    if M == 'arrival_order':
        return list(items)
    return sorted(items, key=lambda x: (x['known_at_us'], x['item_id']))


def run(items, settings, roster_for_day, tail=()):
    mem = Memory(settings)
    if M == 'lookahead':
        for it in list(tail) + list(items):
            mem.add(it, title_words(settings, it.get('title', '')), {c for c, _ in match_coins(it, settings, roster_for_day(day_of(it['known_at_us']))[0])} | {'MARKET', 'OTHER'})
    for it in _sorted(tail):
        coins, rsha = roster_for_day(day_of(it['known_at_us']) if M != 'roster_today' else 99999999)
        classify(it, mem, coins, rsha)
    out = []
    for it in _sorted(items):
        coins, rsha = roster_for_day(day_of(it['known_at_us']) if M != 'roster_today' else 99999999)
        out.extend(classify(it, mem, coins, rsha))
    return out


def _cell(v):
    return '' if v is None else str(v)


def write_class_csv(rows, path):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    target = path if M == 'write_in_place' else path + '.tmp'
    with open(target, 'w', encoding='utf-8', newline='') as f:
        f.write('\t'.join(CLASS_COLUMNS) + '\n')
        for r in rows:
            f.write('\t'.join(_cell(r[c]).replace('\t', ' ').replace('\n', ' ') for c in CLASS_COLUMNS) + '\n')
        f.flush()
        os.fsync(f.fileno())
    if target != path:
        os.replace(target, path)


def read_class_csv(path):
    out = []
    with open(path, encoding='utf-8') as f:
        hdr = f.readline().rstrip('\n').split('\t')
        for ln in f:
            r = dict(zip(hdr, ln.rstrip('\n').split('\t')))
            for c in INT_COLS:
                r[c] = int(r[c])
            r['spread_min'] = float(r['spread_min']) if r['spread_min'] != '' else ''
            out.append(r)
    return out


def _row_key(r):
    return (r['known_at_utc'], r['item_id'], r['row'])


def history_day(D, items_for_day, settings, roster_for_day, out_root):
    a, b = d0_us(D), d0_us(D) + 86400 * US
    prev = list(items_for_day(prev_day(D))) + list(items_for_day(D))
    tail = [] if M == 'no_tail' else [it for it in prev if a - 6 * 3600 * US <= it['known_at_us'] < a]
    keyday = (lambda it: it['published_us']) if M == 'midnight_by_batch' else (lambda it: it['known_at_us'])
    todo = [it for it in prev if a <= keyday(it) < b]
    rows = sorted(run(todo, settings, roster_for_day, tail=tail), key=_row_key)
    d = os.path.join(out_root, 'sealed', 'day=%d' % D, class_name(settings))
    p = os.path.join(d, 'class.csv')
    write_class_csv(rows, p)
    man = dict(day=D, rows=len(rows), class_csv=sha16_file(p), rules_sha=settings.rules_sha, coins_sha=settings.coins_sha,
               roster_sha=sorted({r['roster_sha'] for r in rows}))
    tmp = os.path.join(d, 'MANIFEST.json.tmp')
    with open(tmp, 'w') as f:
        json.dump(man, f, sort_keys=True)
    os.replace(tmp, os.path.join(d, 'MANIFEST.json'))
    return p


# ---------- research values, one per minute ----------
def _codes():
    out = []
    for fam, src in (('G', 'GDELT items only'), ('F', 'live feed items only')):
        for i, (v, u) in enumerate([('P1 rows in the last 15 min', 'count'), ('P2 rows in the last 15 min', 'count'),
                                    ('P1 to P3 rows in the last 60 min', 'count'),
                                    ('seconds since the last P1 row (absent with its reason when none in 24 h)', 'seconds'),
                                    ('seconds since the last P2 or higher row (absent when none in 24 h)', 'seconds'),
                                    ('most sources in one story known by the minute end, last 60 min', 'count'),
                                    ('rows in the last 60 min, kind group security', 'count'),
                                    ('rows in the last 60 min, kind group venue listing or delisting', 'count'),
                                    ('rows in the last 60 min, kind group venue contract', 'count'),
                                    ('rows in the last 60 min, kind group regulation or trade_policy', 'count'),
                                    ('rows in the last 60 min, kind group macro', 'count'),
                                    ('rows in the last 60 min, kind group other', 'count'),
                                    ('COVERAGE: rows matched to this coin by symbol or unique name, last 30 days (0 = no coverage, not no news)', 'count')], 1):
            out.append(dict(code='NEWS.%s%02d' % (fam, i), unit=u, clock_s='60', scope='coin+market', role='input', family=fam))
    out += [dict(code='NEWS.C01', unit='seconds', clock_s='60', scope='market', role='input', family='schedule'),
            dict(code='NEWS.C02', unit='seconds', clock_s='60', scope='market', role='input', family='schedule'),
            dict(code='NEWS.C03', unit='seconds', clock_s='60', scope='coin+market', role='input', family='schedule')]
    for fam in ('G', 'F'):
        out += [dict(code='NEWS.%sL01' % fam, unit='kind_code', clock_s='60', scope='coin+market', role='label', family=fam),
                dict(code='NEWS.%sL02' % fam, unit='seconds', clock_s='60', scope='coin+market', role='label', family=fam)]
    if M == 'catalog_drop_code':
        out = [c for c in out if c['code'] != 'NEWS.F13']
    return out


def catalog_codes():
    return _codes()


def minute_values(rows, D, coins, settings, calendar_items=(), live=False):
    a = d0_us(D)
    T = [a + 60 * US * k for k in range(1440)]
    if M == 'minute_start':
        T = [t + 60 * US for t in T]
    out = {}
    for fam, family in (('G', 'GDELT'), ('F', 'FEED')):
        fr = [r for r in rows if r['family'] == family or (M == 'pool_families' and r['family'] in ('GDELT', 'FEED'))]
        for c in coins:
            cr = sorted((r for r in fr if r['coin'] == c), key=lambda r: r['known_at_utc'])
            ks = [r['known_at_utc'] for r in cr]

            def win(t, w):
                return cr[bisect.bisect_right(ks, t - w * US):bisect.bisect_right(ks, t)]

            vals = {k: [] for k in range(1, 14)}
            for t in T:
                w15, w60 = win(t, 900), win(t, 3600)
                vals[1].append((sum(r['level'] == 'P1' for r in w15), ''))
                vals[2].append((sum(r['level'] == 'P2' for r in w15), ''))
                vals[3].append((sum(r['level'] in ('P1', 'P2', 'P3') for r in w60), ''))
                w24 = win(t, 86400)
                p1 = [r['known_at_utc'] for r in w24 if r['level'] == 'P1']
                vals[4].append(((t - max(p1)) // US, '') if p1 else (None, 'NONE_IN_24H'))
                p2 = [r['known_at_utc'] for r in w24 if r['level'] in ('P1', 'P2')]
                vals[5].append(((t - max(p2)) // US, '') if p2 else (None, 'NONE_IN_24H'))
                vals[6].append((max([r['n_sources'] for r in w60] or [0]), ''))
                for j, g in enumerate((1, 2, 3, 4, 5, 6)):
                    vals[7 + j].append((sum(KIND_GROUP.get(KINDS[r['kind']], 6) == g for r in w60), ''))
                cov = win(t, 30 * 86400)
                vals[13].append((sum(r['match'] == 'symbol' or (r['match'] == 'phrase' and (r['quality'] == 'unique' or M == 'coverage_generic')) for r in cov), ''))
            for k in range(1, 14):
                out.setdefault('NEWS.%s%02d' % (fam, k), {})[c] = vals[k]
            if not live or M == 'label_live':
                l1, l2 = [], []
                cand = sorted((r for r in fr if r['coin'] in (c, 'MARKET') and r['level'] in ('P1', 'P2')), key=lambda r: r['published_utc'])
                for t in T:
                    lim = t + LABEL_KNOWN_AFTER_S * US if M != 'label_no_wait' else 1 << 62
                    best = None
                    for r in cand:
                        if r['known_at_utc'] > lim or abs(r['published_utc'] - t) > 1800 * US:
                            continue
                        k = (abs(r['published_utc'] - t), r['published_utc'], r['cluster_id'])
                        if best is None or k < best[0]:
                            best = (k, r)
                    if best:
                        l1.append((KIND_GROUP.get(KINDS[best[1]['kind']], 6), ''))
                        l2.append(((best[1]['published_utc'] - t) // US, ''))
                    else:
                        l1.append((0, ''))
                        l2.append((None, 'NO_STORY'))
                out.setdefault('NEWS.%sL01' % fam, {})[c] = l1
                out.setdefault('NEWS.%sL02' % fam, {})[c] = l2
    rel = sorted((x for x in calendar_items if x.get('row_type') == 'release' and x.get('impact') == 'P1' and x.get('stream', 'TRADFI') == 'TRADFI'),
                 key=lambda x: x['release_us'])
    c1, c2 = [], []
    for t in T:
        nx = [x['release_us'] for x in rel if t < x['release_us'] <= t + 86400 * US and x.get('known_since_us', 0) <= t]
        ls = [x['release_us'] for x in rel if t - 86400 * US <= x['release_us'] <= t]
        c1.append(((min(nx) - t) // US, '') if nx else (None, 'NONE_IN_24H'))
        c2.append(((t - max(ls)) // US, '') if ls else (None, 'NONE_IN_24H'))
    out['NEWS.C01'] = {'MARKET': c1}
    out['NEWS.C02'] = {'MARKET': c2}
    cry = [x for x in calendar_items if x.get('stream') == 'CRYPTO' and x.get('row_type', 'release') == 'release']
    out['NEWS.C03'] = {}
    for c in coins:
        ev = sorted(x['release_us'] for x in cry if x.get('coin') == c)
        col = []
        for t in T:
            nx = [e for e in ev if t < e <= t + 7 * 86400 * US]
            col.append(((min(nx) - t) // US, '') if nx else (None, 'NONE_IN_7D'))
        out['NEWS.C03'][c] = col
    return out


# ---------- the attention budget (the live tab) ----------
_TR = {'A': 0, 'B': 1, 'C': 2}


def budget(rows, now_us, settings):
    lo = now_us - settings.more_hours * 3600 * US
    rs = [r for r in rows if lo < r['known_at_utc'] <= now_us and r['level'] in ('P1', 'P2', 'P3')]
    best = {}
    for r in rs:
        k = (r['cluster_id'], r['coin'])
        lv = LEVELS.index(r['level'])
        if k not in best or (lv, -r['n_sources'], r['known_at_utc']) < (LEVELS.index(best[k]['level']), -best[k]['n_sources'], best[k]['known_at_utc']):
            best[k] = r
    lines = list(best.values())
    live, more = [], []
    p2 = sorted((r for r in lines if r['level'] == 'P2'), key=lambda r: (-r['n_sources'], _TR.get(r['trust'], 3), r['known_at_utc'], r['cluster_id']))
    for r in lines:
        if r['level'] == 'P1':
            (live if M != 'p1_budget' else p2).append(r)
    if M == 'p1_budget':
        p2.sort(key=lambda r: (-r['n_sources'], _TR.get(r['trust'], 3), r['known_at_utc'], r['cluster_id']))
    taken = []
    for r in p2:
        hr = r['known_at_utc'] // (3600 * US)
        n_hour = sum(1 for x in taken if x['known_at_utc'] // (3600 * US) == hr)
        n_coin = sum(1 for x in taken if x['coin'] == r['coin'] and r['coin'] not in ('MARKET', 'OTHER')
                     and abs(x['known_at_utc'] - r['known_at_utc']) < settings.p2_per_coin_6h and False) if M == 'no_coin_cap' else \
            sum(1 for x in taken if x['coin'] == r['coin'] and r['coin'] not in ('MARKET', 'OTHER') and abs(x['known_at_utc'] - r['known_at_utc']) < 6 * 3600 * US)
        if n_hour < settings.p2_per_hour and n_coin < settings.p2_per_coin_6h:
            taken.append(r)
        else:
            more.append(r)
    live += taken
    more += [r for r in lines if r['level'] == 'P3']
    f = lambda r: {k: r[k] for k in ('cluster_id', 'coin', 'stream', 'kind', 'level', 'rule', 'title', 'url', 'source', 'trust',
                                     'n_sources', 'spread_min')} | {'known_at_utc': r['known_at_utc']}
    key = lambda r: (-r['known_at_utc'], r['cluster_id'], r['coin'])
    return {'live': [f(r) for r in sorted(live, key=key)], 'more': [f(r) for r in sorted(more, key=key)][:settings.more_max]}


# ---------- calendars ----------
_MON = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
_MON.update({m.lower(): i for i, m in enumerate(calendar.month_abbr) if m})


def _us(y, mo, d, h, mi):
    return calendar.timegm((y, mo, d, h, mi, 0)) * US


def date_in_text(text):
    t = text
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})\D{1,8}?(\d{1,2}):(\d{2})\s*\(?UTC', t)
    if m:
        y, mo, d, h, mi = map(int, m.groups())
        return _us(y, mo, d, 0 if M == 'date_ignore_time' else h, 0 if M == 'date_ignore_time' else mi)
    m = re.search(r'([A-Za-z]{3,9})\.? (\d{1,2}), (\d{4}),? (\d{1,2}):(\d{2}) ?([AaPp][Mm])? ?\(?UTC', t)
    if m and m.group(1).lower() in _MON:
        h = int(m.group(4)) % 12 + (12 if (m.group(6) or '').lower() == 'pm' else 0) if m.group(6) else int(m.group(4))
        return _us(int(m.group(3)), _MON[m.group(1).lower()], int(m.group(2)), 0 if M == 'date_ignore_time' else h, 0 if M == 'date_ignore_time' else int(m.group(5)))
    m = re.search(r'(\d{1,2}):(\d{2}) ?([AaPp][Mm])? ?\(?UTC\)? on ([A-Za-z]{3,9})\.? (\d{1,2}), (\d{4})', t)
    if m and m.group(4).lower() in _MON:
        h = int(m.group(1)) % 12 + (12 if (m.group(3) or '').lower() == 'pm' else 0) if m.group(3) else int(m.group(1))
        return _us(int(m.group(6)), _MON[m.group(4).lower()], int(m.group(5)), 0 if M == 'date_ignore_time' else h, 0 if M == 'date_ignore_time' else int(m.group(2)))
    return None


def _last_friday(y, mo):
    last = calendar.monthrange(y, mo)[1]
    d = dt.date(y, mo, last)
    if M == 'expiry_first_friday':
        d = dt.date(y, mo, 1)
        while d.weekday() != 4:
            d += dt.timedelta(days=1)
        return d
    while d.weekday() != 4:
        d -= dt.timedelta(days=1)
    return d


def expiry_events(first_day, last_day):
    a = dt.datetime.strptime(str(first_day), '%Y%m%d').date()
    b = dt.datetime.strptime(str(last_day), '%Y%m%d').date()
    out = []
    y, mo = a.year, a.month
    while (y, mo) <= (b.year, b.month):
        f = _last_friday(y, mo)
        if a <= f <= b:
            q = mo in (3, 6, 9, 12)
            for name, h, kind in (('Deribit options expiry (%s)' % ('QUARTERLY' if q else 'MONTHLY'), 8, 'DERIBIT'),
                                  ('CME bitcoin futures and options monthly expiry', 15, 'CME')):
                r = _us(f.year, f.month, f.day, h, 0)
                out.append(dict(event_id='%s_%s' % (kind, f.strftime('%Y%m%d')), name=name, stream='CRYPTO', coin='MARKET', impact='P2',
                                status='scheduled', known_since_us=0, release_us=r, row_type='release', family='CALENDAR',
                                item_id=sha16_bytes(('%s_%s' % (kind, f)).encode()), published_us=r, known_at_us=r, source='rules',
                                source_kind='calendar', trust='A', time_rule='SCHEDULE', title=name, url='', symbols='', body_hint='',
                                first_poll_after_start=0, gdelt_file=''))
        y, mo = (y + 1, 1) if mo == 12 else (y, mo + 1)
    return out


def calendar_json(rows, calendar_items, now_us):
    lo, hi = now_us - 7 * 86400 * US, now_us + 30 * 86400 * US
    keep = lambda x: lo <= x['release_us'] <= hi and x.get('row_type', 'release') == 'release'
    f = lambda x: {k: x.get(k) for k in ('event_id', 'name', 'stream', 'coin', 'impact', 'source', 'trust', 'status')} | \
        {'time_utc': x['release_us'], 'known_since_utc': x.get('known_since_us', 0)}
    items = sorted((x for x in calendar_items if keep(x)), key=lambda x: (x['release_us'], x['event_id']))
    return {'macro': [f(x) for x in items if x.get('stream') == 'TRADFI'], 'crypto': [f(x) for x in items if x.get('stream') == 'CRYPTO']}
