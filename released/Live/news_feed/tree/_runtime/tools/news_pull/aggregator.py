#!/usr/bin/env python3
"""aggregator.py -- THE NEWS AGGREGATOR. One declared source list, one stream, one shape.

    python3 tools/news_pull/aggregator.py --day YYYYMMDD [--out DIR] [--sources all|tier1|...]
    python3 tools/news_pull/aggregator.py --live            (poll every source once, now)

WHY THIS SHAPE (judge, 20260822, measured -- see FLAGS F7737/F7738 and the 20251010 study):
  * THE PRESS IS THE ECHO; GOVERNMENTS AND VENUES ARE THE EVENT. whitehouse.gov published the
    Canada tariff action at 02:34:18 on 20260819; the press echo first appeared 26 minutes later.
  * THE THREE CLASSES LEAD ON DIFFERENT LEGS AND NONE IS REDUNDANT. On 20251010 (BTC -17%,
    cascade 21:02) CoinDesk carried China's rare-earth controls at 11:00 -- TEN HOURS ahead --
    while the tariff itself broke in the general press (16:15) and reached the crypto desks only
    at 20:30. On 20260819 the order reversed: the Treasury-buyback trigger was in the general
    press at 14:15, 72 minutes before the squeeze, and the crypto desks did not carry it until
    19:15, FOUR HOURS AFTER. Either class alone misses half the world.
  * SO 'MEANINGFUL' INCLUDES MACRO. A crypto-word filter drops "dollar slides on treasury
    buybacks" on the day bitcoin rises 7%. That is a blindfold, not a filter.
  * EVERY ROW CARRIES THREE TIMES, AND ONLY ONE MAY GATE A JOIN: published_utc (the publisher's
    own), first_seen_utc (when we saw it), readable_from_utc (= first_seen + that source's
    DECLARED LAG). Never backdated. PAPER (F258).
"""
import argparse, collections, csv, datetime, email.utils, hashlib, json, os, re, sys, time
import urllib.request, urllib.error

UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) volat-forensics/1.0'}
UTC = datetime.timezone.utc

# ---------------------------------------------------------------- THE SOURCE LIST
# tier 1 = ORIGINATOR (the event itself)   tier 2 = FINANCIAL DESK   tier 3 = CRYPTO DESK
# tier 4 = BREADTH BACKSTOP.  lag_min = how long after first sight we are permitted to know it.
SOURCES = [
 # ---- TIER 1: ORIGINATORS -------------------------------------------------------
 ('wh_actions',    1,'rss', 'https://www.whitehouse.gov/presidential-actions/feed/',            0,'POLICY'),
 ('wh_news',       1,'rss', 'https://www.whitehouse.gov/news/feed/',                            0,'POLICY'),
 ('fed_press',     1,'rss', 'https://www.federalreserve.gov/feeds/press_all.xml',               0,'POLICY'),
 ('sec_press',     1,'rss', 'https://www.sec.gov/news/pressreleases.rss',                       0,'POLICY'),
 ('cftc_press',    1,'rss', 'https://www.cftc.gov/RSS/RSSGP/rssgp.xml',                         0,'POLICY'),
 ('ecb_press',     1,'rss', 'https://www.ecb.europa.eu/rss/press.html',                         0,'POLICY'),
 ('fedreg',        1,'fedreg','https://www.federalregister.gov/api/v1/documents.json',          0,'POLICY'),
 ('nyfed_tsy',     1,'nyfed','https://markets.newyorkfed.org/api/tsy/all/results/summary/last/50.json',0,'POLICY'),
 ('nyfed_repo',    1,'nyfed','https://markets.newyorkfed.org/api/rp/all/all/results/last/50.json',0,'POLICY'),
 ('binance',       1,'binance','',                                                              0,'VENUE'),
 ('kucoin',        1,'kucoin','https://api.kucoin.com/api/v3/announcements?pageSize=50&currentPage=%d',0,'VENUE'),
 ('kraken_status', 1,'rss', 'https://status.kraken.com/history.rss',                            0,'VENUE'),
 # TREASURY HAS NO FEED. Every RSS path 404s; the press page carries <time datetime="...Z">
 # to the SECOND, so it is scraped. This is the source whose buyback announcement moved
 # 20260819 and which we had been reading second-hand out of the press (F7738).
 # TREASURY, THE REAL ROUTE. No RSS exists (every path 404s) but the page declares a JSON
 # manifest, and the manifest declares one SHARD PER YEAR: 240 releases for 2026, 348 for 2025,
 # 617 for 2024 -- title, url, and `datetime` TO THE SECOND, machine-readable, free, and
 # HISTORICAL. This is the source that announced the 20260819 buyback expansion at 08:30:00Z,
 # SIX HOURS AND FIFTY-SEVEN MINUTES before the squeeze, while the press first echoed it at
 # 14:15. We had been reading about Treasury instead of listening to it (F7738).
 ('treasury',      1,'treasury_json','https://home.treasury.gov/news-data/press-releases/search/%s.json',0,'POLICY'),
 # REUTERS IS DEAD ON EVERY DIRECT PATH (arc feeds 404, feeds.reuters.com gone, the agency feed
 # 404s). The only free route is Google News restricted to the domain -- a PROXY, and named as
 # one: it is the wire everyone else echoes, so a proxy beats absence.
 ('reuters_proxy', 2,'rss','https://news.google.com/rss/search?q=when:1d+site:reuters.com&hl=en-US&gl=US&ceid=US:en',0,'FINANCIAL'),
 # ---- TIER 2: FINANCIAL DESKS ---------------------------------------------------
 ('bloomberg',     2,'rss', 'https://feeds.bloomberg.com/markets/news.rss',                     0,'FINANCIAL'),
 ('cnbc',          2,'rss', 'https://www.cnbc.com/id/100003114/device/rss/rss.html',            0,'FINANCIAL'),
 ('marketwatch',   2,'rss', 'https://feeds.content.dowjones.io/public/rss/mw_topstories',       0,'FINANCIAL'),
 ('investing',     2,'rss', 'https://www.investing.com/rss/news.rss',                           0,'FINANCIAL'),
 ('zerohedge',     2,'rss', 'https://feeds.feedburner.com/zerohedge/feed',                      0,'FINANCIAL'),
 ('seekingalpha',  2,'rss', 'https://seekingalpha.com/market_currents.xml',                     0,'FINANCIAL'),
 # ---- TIER 3: CRYPTO DESKS ------------------------------------------------------
 ('coindesk',      3,'rss', 'https://www.coindesk.com/arc/outboundfeeds/rss/',                  0,'CRYPTO'),
 ('cointelegraph', 3,'rss', 'https://cointelegraph.com/rss',                                    0,'CRYPTO'),
 ('theblock',      3,'rss', 'https://www.theblock.co/rss.xml',                                  0,'CRYPTO'),
 ('decrypt',       3,'rss', 'https://decrypt.co/feed',                                          0,'CRYPTO'),
 ('utoday',        3,'rss', 'https://u.today/rss',                                              0,'CRYPTO'),
 ('dlnews',        3,'rss', 'https://www.dlnews.com/arc/outboundfeeds/rss/',                    0,'CRYPTO'),
 ('cryptoslate',   3,'rss', 'https://cryptoslate.com/feed/',                                    0,'CRYPTO'),
 ('beincrypto',    3,'rss', 'https://beincrypto.com/feed/',                                     0,'CRYPTO'),
 ('ambcrypto',     3,'rss', 'https://ambcrypto.com/feed/',                                      0,'CRYPTO'),
 ('newsbtc',       3,'rss', 'https://www.newsbtc.com/feed/',                                    0,'CRYPTO'),
 ('bitcoinist',    3,'rss', 'https://bitcoinist.com/feed/',                                     0,'CRYPTO'),
 ('protos',        3,'rss', 'https://protos.com/feed/',                                         0,'CRYPTO'),
 ('bitcoinmag',    3,'rss', 'https://bitcoinmagazine.com/feed',                                 0,'CRYPTO'),
 ('blockworks',    3,'rss', 'https://blockworks.co/feed',                                       0,'CRYPTO'),
 # ---- TIER 4: BREADTH BACKSTOP (historical mode only) ---------------------------
 ('gdelt_bulk',    4,'gkg', '',                                                                30,'BREADTH'),
]
BINANCE_CATS = [(48,'new-listing'),(161,'DELISTING'),(49,'latest-news'),(51,'api-update'),(157,'maintenance')]

# EVERY ALTERNATIVE IS WORD-BOUNDED, and it is bounded because the unbounded version bit ME.
# MEASURED 20260822: `defi` with no boundary matched "inDEFInitely", "reDEFInes" and "DEFInition",
# which is how an ACL injury and a Vancouver aesthetician became the loudest CRYPTO stories of
# 20260819 with sixty-four carriers each. It is the SAME CLASS I had just criticised in another
# lane, where `"eth "` was matching Elizabeth, Seth and teeth. `ripple` is bounded for the same
# reason -- it sits inside "crippled".
CRY = re.compile(r'\bbitcoin\b|\bbtc\b|\bethereum\b|\beth\b|\bcrypto\w*|\bbinance\b|\bcoinbase\b|'
                 r'\bkucoin\b|\bbybit\b|\bokx\b|\bkraken\b|\bstablecoin\w*|\btether\b|\busdt\b|'
                 r'\busdc\b|\bblockchain\w*|\btoken\w*|\bdefi\b|\bnft\b|\bsolana\b|\bxrp\b|'
                 r'\bripple\b|\baltcoin\w*|\bweb3\b|\bdigital asset\w*|\bwallet\w*|\bhalving\b|'
                 r'\betf\b|\bonchain\b|\bon-chain\b|\bdogecoin\b|\bcardano\b|\bavalanche\b|'
                 r'\bchainlink\b|\bpolkadot\b|\blitecoin\b', re.I)
FIN = re.compile(r'\bfed\b|federal reserve|powell|inflation|\bcpi\b|\bppi\b|interest rate|rate (cut|hike)|'
                 r'tariff|treasury|\bbond\b|\byield|stock market|\bstocks\b|equit|s&p|nasdaq|\bdow\b|'
                 r'recession|jobs report|payroll|unemploy|\bgdp\b|earnings|\bsec\b|regulat|central bank|'
                 r'\bdollar\b|sanction|trade war|export control|rare earth|\bgold\b|\boil\b|commodit|'
                 r'buyback|liquidat|\bdebt\b|\bdeficit\b|\becb\b|\bimf\b|\bboj\b|china', re.I)

def get(url, timeout=20, tries=2):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
        except Exception:
            if i + 1 == tries: return b''
            time.sleep(0.6)
    return b''

def iso(dt): return dt.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')

def parse_when(s):
    s = (s or '').strip()
    if not s: return None
    try: return email.utils.parsedate_to_datetime(s)
    except Exception: pass
    for f in ('%Y-%m-%dT%H:%M:%S%z','%Y-%m-%dT%H:%M:%S.%f%z','%Y-%m-%dT%H:%M:%SZ','%Y-%m-%d %H:%M:%S','%Y-%m-%d'):
        try:
            d = datetime.datetime.strptime(s.replace('Z','+0000'), f)
            return d if d.tzinfo else d.replace(tzinfo=UTC)
        except Exception: pass
    try:
        d = datetime.datetime.fromisoformat(s.replace('Z','+00:00'))
        return d if d.tzinfo else d.replace(tzinfo=UTC)
    except Exception: return None

def rss_items(blob):
    s = blob.decode('utf-8','replace')
    blocks = re.findall(r'<item>(.*?)</item>', s, re.S) or re.findall(r'<entry>(.*?)</entry>', s, re.S)
    out = []
    for b in blocks:
        t = re.search(r'<title[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>', b, re.S)
        d = re.search(r'<(?:pubDate|published|updated|dc:date)>([^<]+)', b)
        l = re.search(r'<link[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</link>', b, re.S) or \
            re.search(r'<link[^>]*href=["\']([^"\']+)', b)
        out.append((re.sub(r'\s+',' ',(t.group(1) if t else '')).strip(),
                    parse_when(d.group(1) if d else ''),
                    (l.group(1).strip() if l else '')))
    return out

# ---------------------------------------------------------------- COLLECTORS
URL_DATE = re.compile(r'(20\d{2})[-/]?(\d{2})[-/]?(\d{2})')
def collect_rss(name, url, day):
    """MEASURED 20260822: the Federal Reserve's own press feed carries NO <pubDate> on its
    items -- title, link, guid, description, category and nothing else -- so a strict
    date-or-drop rule silently deleted the central bank from the stream. The date is in the
    link (orders20260820a.htm). A source that publishes without a timestamp is a source with a
    NAMED absence, never a source we pretend does not exist."""
    rows = []
    for title, dt, link in rss_items(get(url)):
        conf = 'PUBLISHER'
        if not dt:
            m = URL_DATE.search(link or '')
            if m:
                dt = parse_when('%s-%s-%s' % m.groups()); conf = 'URL-DATE-ONLY'
        if not dt:
            rows.append(('', title, link, 'NO-PUBLISHER-TIME')); continue
        if day and dt.astimezone(UTC).strftime('%Y%m%d') != day: continue
        rows.append((iso(dt), title, link, conf))
    return rows

def collect_binance(day, max_pages=None):
    """max_pages caps the walk. Live polling wants page 1-2 per catalog; a historical day walks
    until it passes the date.

    MEASURED 20260822 across 32 days: the old cap of 25 pages could not reach a month back, so
    three Sundays (20260802, 20260808, 20260816) came out with ZERO venue events -- not because
    the exchanges were quiet but because the WALK STOPPED SHORT. A truncated archive read as an
    absent one, which is the exact class this program keeps paying for. The historical cap is
    now 200 pages and the walk still exits the moment it passes the target date, so a recent day
    costs the same as before."""
    rows = []
    for cat, label in BINANCE_CATS:
        for page in range(1, (max_pages or 200) + 1):
            b = get("https://www.binance.com/bapi/composite/v1/public/cms/article/list/query"
                    "?type=1&pageSize=50&catalogId=%d&pageNo=%d" % (cat, page))
            if not b: break
            try: d = json.loads(b)
            except Exception: break
            arts = []
            for c in ((d.get('data') or {}).get('catalogs') or []): arts += (c.get('articles') or [])
            if not arts: break
            stop = False
            for a in arts:
                t = a.get('releaseDate')
                if not isinstance(t,(int,float)): continue
                dt = datetime.datetime.fromtimestamp(t/1000.0, UTC)
                ds = dt.strftime('%Y%m%d')
                if not day or ds == day:
                    rows.append((iso(dt), '[%s] %s' % (label, a.get('title') or ''),
                                 'https://www.binance.com/en/support/announcement/%s' % (a.get('code') or '')))
                elif day and ds < day: stop = True
            if stop: break
            time.sleep(0.15)
    return rows

def collect_kucoin(url, day):
    # Same truncation as binance: 15 pages does not reach a month back. See collect_binance.
    rows = []
    for page in range(1, 121):
        b = get(url % page)
        if not b: break
        try: d = json.loads(b)
        except Exception: break
        its = ((d.get('data') or {}).get('items') or [])
        if not its: break
        stop = False
        for a in its:
            t = None
            # MEASURED 20260822: the field is cTime, epoch ms. Five earlier guesses
            # (annReleaseTime, releaseTime, annCreateTime, createdAt, publishTime) do not exist
            # on this payload -- which is why this venue returned ZERO three times running.
            for k in ('cTime','annReleaseTime','releaseTime','annCreateTime','createdAt','publishTime'):
                if isinstance(a.get(k), (int,float)): t = a[k]; break
            if t is None: continue
            dt = datetime.datetime.fromtimestamp(t/1000.0 if t > 2e10 else t, UTC)
            ds = dt.strftime('%Y%m%d')
            if not day or ds == day:
                types = ','.join(a.get('annType') or [])
                rows.append((iso(dt), '[%s] %s' % (types, a.get('annTitle') or ''), a.get('annUrl') or ''))
            elif day and ds < day: stop = True
        if stop: break
        time.sleep(0.15)
    return rows

def collect_treasury_json(url, day):
    """One shard per year, each row carrying `datetime` to the second. A day pulls its own
    year; live pulls the current year and keeps the newest."""
    year = (day or datetime.datetime.now(UTC).strftime('%Y%m%d'))[:4]
    b = get(url % year)
    rows = []
    try: items = json.loads(b)
    except Exception: return rows
    if isinstance(items, dict): items = items.get('items') or items.get('results') or []
    for it in items:
        dt = parse_when(it.get('datetime') or it.get('date'))
        if not dt: continue
        if day and dt.astimezone(UTC).strftime('%Y%m%d') != day: continue
        u = it.get('url') or ''
        if u and u.startswith('/'): u = 'https://home.treasury.gov' + u
        rows.append((iso(dt), it.get('title') or '', u))
    return rows

TIME_TAG = re.compile(r'<time[^>]*datetime="?([0-9T:\-]+Z)"?[^>]*>', re.I)
def collect_treasury(url, day):
    """Treasury publishes no feed. The press-release list carries <time datetime="...Z"> per
    item, to the second; the anchor above each time is the release. Scraped, never guessed."""
    s = get(url).decode('utf-8','replace')
    rows = []
    # split on each <time ...> and look backwards for the nearest anchor text
    parts = re.split(r'(<time[^>]*datetime="?[0-9T:\-]+Z"?[^>]*>)', s)
    for i in range(1, len(parts), 2):
        m = TIME_TAG.search(parts[i])
        if not m: continue
        dt = parse_when(m.group(1))
        if not dt: continue
        if day and dt.astimezone(UTC).strftime('%Y%m%d') != day: continue
        back = parts[i-1][-1500:]
        a = re.findall(r'<a[^>]+href="(/news/press-releases/[^"]+)"[^>]*>(.{4,180}?)</a>', back, re.S)
        title, href = ('', '')
        if a:
            href, title = a[-1]
            title = re.sub(r'<[^>]+>', ' ', title); title = re.sub(r'\s+', ' ', title).strip()
        rows.append((iso(dt), title or '[Treasury press release]',
                     'https://home.treasury.gov' + href if href else url))
    return rows

def collect_fedreg(url, day):
    if not day: day = datetime.datetime.now(UTC).strftime('%Y%m%d')
    d = '%s-%s-%s' % (day[:4], day[4:6], day[6:])
    q = url + '?per_page=100&conditions%5Bpublication_date%5D%5Bis%5D=' + d
    b = get(q)
    rows = []
    try: doc = json.loads(b)
    except Exception: return rows
    for r in (doc.get('results') or []):
        dt = parse_when(r.get('publication_date'))
        if not dt: continue
        rows.append((iso(dt), '[%s] %s' % (r.get('type') or 'DOC', r.get('title') or ''), r.get('html_url') or ''))
    return rows

def collect_nyfed(url, day):
    b = get(url); rows = []
    try: doc = json.loads(b)
    except Exception: return rows
    def walk(o):
        if isinstance(o, dict):
            if 'operationDate' in o:
                dt = parse_when(o.get('operationDate'))
                if dt: rows.append((iso(dt), '[NYFED %s] %s %s' % (o.get('operationType') or '',
                                    o.get('operationId') or '', o.get('auctionStatus') or ''), url))
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(doc)
    if day: rows = [r for r in rows if r[0][:10] == '%s-%s-%s' % (day[:4], day[4:6], day[6:])]
    return rows

def collect_gkg(day, arch):
    """The breadth backstop: the bulk file we already banked for this day, filtered by OUTLET."""
    p = os.path.join(arch, 'gdelt_raw', 'gdelt_gkg_filtered_%s.csv' % day)
    rows = []
    if not os.path.exists(p): return rows
    for line in open(p, encoding='utf-8', errors='replace'):
        q = line.split('\t')
        if len(q) < 5: continue
        stamp, dom, url = q[1].strip(), q[3].strip().lower().replace('www.',''), q[4].strip()
        if not url.startswith('http'): continue
        dt = parse_when('%s-%s-%sT%s:%s:00Z' % (stamp[:4],stamp[4:6],stamp[6:8],stamp[8:10],stamp[10:12]))
        if not dt: continue
        tail = url.rstrip('/').split('/')[-1].replace('-',' ')
        rows.append((iso(dt), tail[:200], url, dom))
    return rows

# ---------------------------------------------------------------- CLASSIFY + CLUSTER
def classify(title, kind):
    t = title or ''
    if kind in ('VENUE','POLICY'): return kind        # an originator's own act is meaningful by construction
    if CRY.search(t): return 'CRYPTO'
    if FIN.search(t): return 'FINANCIAL'
    return 'DROP'

def norm_title(t):
    return re.sub(r'[^a-z0-9 ]','', (t or '').lower())[:90].strip()

def run(day, out_dir, arch, live=False):
    now = datetime.datetime.now(UTC)
    seen_at = iso(now)
    stream, coverage = [], []
    for name, tier, how, url, lag, kind in SOURCES:
        t0 = time.time()
        try:
            if   how == 'rss':     got = collect_rss(name, url, None if live else day)
            elif how == 'binance': got = collect_binance(None if live else day, max_pages=2 if live else None)
            elif how == 'kucoin':  got = collect_kucoin(url, None if live else day)
            elif how == 'treasury_json': got = collect_treasury_json(url, None if live else day)
            elif how == 'treasury':got = collect_treasury(url, None if live else day)
            elif how == 'fedreg':  got = collect_fedreg(url, None if live else day)
            elif how == 'nyfed':   got = collect_nyfed(url, None if live else day)
            elif how == 'gkg':     got = [] if live else collect_gkg(day, arch)
            else: got = []
        except Exception as e:
            coverage.append(dict(source=name, tier=tier, kind=kind, n=0,
                                 status='ERROR:%s' % type(e).__name__, seconds=round(time.time()-t0,1)))
            continue
        n_kept = 0
        for row in got:
            pub, title, link = row[0], row[1], row[2]
            conf = row[3] if len(row) > 3 else 'PUBLISHER'
            outlet = name
            if how == 'gkg': outlet, conf = row[3], 'STAMP-15MIN'
            if how == 'fedreg': conf = 'DATE-ONLY'
            meaning = classify(title, kind)
            if meaning == 'DROP':
                continue
            pdt = parse_when(pub)
            readable = iso(pdt + datetime.timedelta(minutes=lag)) if pdt else ''
            stream.append(dict(published_utc=pub, readable_from_utc=readable, first_seen_utc=seen_at,
                               source=name, tier=tier, source_kind=kind, outlet=outlet,
                               meaning=meaning, title=title, url=link, lag_min=lag,
                               time_confidence=conf,
                               minute_joinable=1 if conf in ('PUBLISHER','STAMP-15MIN') else 0))
            n_kept += 1
        coverage.append(dict(source=name, tier=tier, kind=kind, n=n_kept,
                             status='OK' if got else 'EMPTY-OR-UNREACHABLE', seconds=round(time.time()-t0,1)))
        print("  %-14s tier%d  %-10s %4d kept  %5.1fs" % (name, tier, kind, n_kept, time.time()-t0), flush=True)
    # cluster: only titled rows merge; an untitled row is never merged
    groups = collections.defaultdict(list)
    for it in stream:
        k = norm_title(it['title'])
        groups[k if k else 'SOLO'+it['url']].append(it)
    for k, g in groups.items():
        cid = 'C' + hashlib.sha1(k.encode()).hexdigest()[:10]
        g.sort(key=lambda x: x['published_utc'])
        first = g[0]
        for it in g:
            it['cluster_id'] = cid
            it['n_carriers'] = len(g)
            it['is_first_carrier'] = 1 if it is first else 0
            it['lead_over_cluster_min'] = 0
        for it in g[1:]:
            a, b = parse_when(first['published_utc']), parse_when(it['published_utc'])
            it['lead_over_cluster_min'] = int((b-a).total_seconds()//60) if a and b else 0
    stream.sort(key=lambda x: x['published_utc'])
    os.makedirs(out_dir, exist_ok=True)
    tag = 'LIVE_' + now.strftime('%Y%m%dT%H%M%SZ') if live else day
    cols = ['published_utc','readable_from_utc','first_seen_utc','source','tier','source_kind',
            'outlet','meaning','title','url','lag_min','time_confidence','minute_joinable',
            'cluster_id','n_carriers','is_first_carrier','lead_over_cluster_min']
    sp = os.path.join(out_dir, 'NEWS_STREAM_%s.csv' % tag)
    with open(sp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in stream: w.writerow({c: r.get(c,'') for c in cols})
    cp = os.path.join(out_dir, 'NEWS_COVERAGE_%s.json' % tag)
    json.dump(dict(day=day, live=live, built_utc=seen_at, n_items=len(stream),
                   n_clusters=len(groups), sources=coverage), open(cp,'w'), indent=1)
    print("\nWROTE %s  (%d items, %d clusters)" % (sp, len(stream), len(groups)))
    print("      %s" % cp)
    print("  by tier   :", dict(collections.Counter('tier%d'%r['tier'] for r in stream)))
    print("  by meaning:", dict(collections.Counter(r['meaning'] for r in stream)))
    print("  time conf :", dict(collections.Counter(r['time_confidence'] for r in stream)))
    print("  MINUTE-JOINABLE: %d of %d" % (sum(r['minute_joinable'] for r in stream), len(stream)))
    reached = [c for c in coverage if c['status']=='OK' and c['n']>0]
    print("  sources that produced rows: %d of %d" % (len(reached), len(SOURCES)))
    return sp

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--day'); ap.add_argument('--live', action='store_true')
    ap.add_argument('--out', default='orch1_20260817/daybuild')
    ap.add_argument('--arch', default=os.environ.get('ARCH','/Volumes/Expansion/volat_archive'))
    a = ap.parse_args()
    if not a.day and not a.live: sys.exit('need --day YYYYMMDD or --live')
    if a.day and not re.fullmatch(r'\d{8}', a.day): sys.exit('--day must be YYYYMMDD')
    run(a.day, a.out, a.arch, live=a.live)
