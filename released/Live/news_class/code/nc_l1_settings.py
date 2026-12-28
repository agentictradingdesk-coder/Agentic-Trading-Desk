"""nc_l1_settings.py (Live/news_class V1.2, LIVE4 31 Oct 2026; layer L1): the classifier's settings. Every rule word, number and site list
comes from RULES_NEWS_V2.tsv (owner LIVE5) and the coin phrases from COINS_NEWS_V1.tsv, both pinned by sha16 on every row; no rule lives
in the code's text. load_settings, class_name and _rx are V1.1's (news_class.py), moved verbatim; default_settings is V1.1's
_default_settings; Settings names its fields (D3)."""
import csv
import re

from nc_l0_base import COINS_DEFAULT, RULES_DEFAULT, sha16_bytes


def _rx(alts):
    """a case-blind pattern of '|' alternatives, each from a word start"""
    if not alts:
        return re.compile(r'(?!x)x')
    return re.compile(r'(?i)(?<![A-Za-z0-9])(?:' + '|'.join('(?:%s)' % a for a in alts) + ')')


class Settings:
    """the frozen inputs: load_settings fills every field (V1.1: an empty class filled by setattr; V1.2 names the fields and their types,
    ARCHITECTURE.md D3); _ticker and _fastrx are the caches the classifier fills while it runs"""
    rules_path: str
    coins_path: str
    rules_sha: str
    coins_sha: str
    kv: dict[str, str]
    batch_delay_s: int
    publisher_lag_s: int
    fresh_s: int
    memory_s: int
    story_fast_s: int
    story_slow_s: int
    coverage_days: int
    p2_per_hour: int
    p2_per_coin_6h: int
    more_hours: int
    more_max: int
    ticker_min_len: int
    alert_before_s: int
    expiry_hour_utc: int
    cme_time_london: str
    story_overlap: float
    stop_words: set[str]
    policy_sites: list[str]
    reg_originators: list[str]
    trade_originators: list[str]
    futures_sources: list[str]
    futures_cms: list[str]
    spot_sources: list[str]
    venue_kinds: list[str]
    quote_suffixes: list[str]
    multiplier_prefixes: list[str]
    ticker_stop: list[str]
    macro_high: list[str]
    macro_medium: list[str]
    futures_rx: re.Pattern[str]
    stream_rx: list[tuple[str, re.Pattern[str]]]
    kind_order: list[str]
    kind_rx: list[tuple[str, re.Pattern[str]]]
    delisting_venue_rx: re.Pattern[str]
    venue_catalog_kind: dict[str, str]
    shock_rx: re.Pattern[str]
    coins: list[tuple[str, str, str]]
    phrase_rx: dict[str, list[tuple[re.Pattern[str], str]]]
    pair_rx: re.Pattern[str]
    paren_rx: re.Pattern[str]
    _ticker: dict[str, re.Pattern[str]]
    _fastrx: dict[frozenset[str], tuple[re.Pattern[str] | None, re.Pattern[str] | None]]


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


_DEF = None


def default_settings():
    global _DEF
    if _DEF is None:
        _DEF = load_settings()
    return _DEF
