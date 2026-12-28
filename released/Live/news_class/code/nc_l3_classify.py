"""nc_l3_classify.py (Live/news_class V1.2, LIVE4 31 Oct 2026; layer L3): THE CLASSIFIER (ARCH_NEWS_CLASS_V2 section 4), one
implementation for live and history: coins_of (step 1), stream_of and kind_of (steps 2 and 3), the 6 h memory and its stories, the
level (step 4), classify (one item) and run (the driver, (known_at, item_id) order). Every function is V1.1's (news_class.py), moved
verbatim; sort_rows is V1.1's _sorted. No input, no output, no clock: rows in, rows out. FAST and MUTANT are the tests' switches."""
import collections
import re

from nc_l0_base import KINDS, NO_TITLE, US, utc_day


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


def sort_rows(rows):
    return sorted(rows, key=lambda r: (r['known_at_utc'], r['item_id'], r['row']))
