"""equality_scenario_v1.py (news_feed V1.2, LIVE4 31 Oct 2026): ONE scripted run of the feed's engine on planted inputs, for the change
and refactor gate (ARCHITECTURE.md section 12.4): run it once with the old edition's code and once with the new one, each into its own
root, then compare the two roots file by file (equality_gate_v1.py). Everything the engine reads is planted and seeded, so two runs of the
same code are byte-identical and two editions are EQUAL only if they behave the same:
  - the real source list (SOURCES_NEWS_V1.tsv, 48 sources of all 4 kinds, their poll seconds, big flags and silence bars), jitter 0.2;
  - a clock from 2026-10-29 21:00:00Z in 37 s steps over 2.3 days (two midnights), the gate file flipping RUN/PAUSE every 2 h 10 min;
  - per source a seeded page: new items appear, old ones stay (repeats), some have no link, no time, a time older than 14 days, tracking
    parameters, a trailing slash, a long summary, an odd time confidence, a torn row; failed polls raise with .code 429, 500, 404 or none;
  - list sources change symbols and fields (added, removed, changed, None);
  - a restart (a new engine on the same root) at 2026-10-30 13:00:00Z; the NTP reader answers or raises;
  - then seal(day) for both full days (code_sha and sources_sha given as fixed words), the reader's follow() and day() and the catalog
    written as files of the root.
usage: python3 -B equality_scenario_v1.py <code folder of news_feed.py> <new empty root> [--seed 31] [--hours 55]"""
import datetime as dt
import json
import os
import random
import sys

IMPL, ROOT = sys.argv[1], sys.argv[2]
SEED = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 31
HOURS = float(sys.argv[sys.argv.index('--hours') + 1]) if '--hours' in sys.argv else 55.0
sys.path.insert(0, IMPL)
import news_feed as NF          # noqa: E402
import news_feed_read as RD     # noqa: E402

US = 1_000_000
T0 = int(dt.datetime(2026, 10, 29, 21, 0, 0, tzinfo=dt.timezone.utc).timestamp()) * US
STEP = 37 * US
RESTART_AT = int(dt.datetime(2026, 10, 30, 13, 0, 0, tzinfo=dt.timezone.utc).timestamp()) * US
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(os.path.dirname(HERE), 'code', 'SOURCES_NEWS_V1.tsv')   # the real list (sha16 0389aaabf369947d in V1.1 and V1.2)


class Failed(Exception):
    def __init__(self, msg, code=None):
        super().__init__(msg)
        if code is not None:
            self.code = code


def iso(t_us):
    return dt.datetime.fromtimestamp(t_us // US, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


class Planted:
    """the pages of every source, seeded per source name (the order of calls between sources cannot change a page)"""

    def __init__(self, sources):
        self.rng = {s['name']: random.Random('%d:%s' % (SEED, s['name'])) for s in sources}
        self.kind = {s['name']: s['kind'] for s in sources}
        self.items = {s['name']: [] for s in sources}
        self.lists = {s['name']: {} for s in sources}
        self.calls = {s['name']: 0 for s in sources}

    def collector(self, n):
        def f(now):
            r = self.rng[n]; self.calls[n] += 1
            x = r.random()
            if x < 0.04:
                raise Failed('HTTP Error 429: Too Many Requests', 429)
            if x < 0.07:
                raise Failed('HTTP Error 500', 500)
            if x < 0.09:
                raise Failed('HTTP Error 404: Not Found', 404)
            if x < 0.11:
                raise Failed('timed out')
            if self.kind[n] == 'list_diff':
                return self._list(n, r)
            return self._page(n, r, now)
        return f

    def _list(self, n, r):
        L = self.lists[n]
        if not L:
            for i in range(r.randint(3, 9)):
                L['SYM%03d' % i] = {'status': 'TRADING', 'lev': r.choice([10, 20, 50]), 'flag': r.choice([True, False, None])}
        for _ in range(r.choice([0, 0, 0, 1, 2])):
            k = r.random()
            syms = sorted(L)
            if k < 0.3:
                L['SYM%03d' % r.randint(0, 40)] = {'status': 'PENDING', 'lev': 5, 'flag': None}
            elif k < 0.5 and syms:
                del L[r.choice(syms)]
            elif syms:
                s = r.choice(syms); fld = r.choice(['status', 'lev', 'flag', 'new_field'])
                L[s] = dict(L[s]); L[s][fld] = r.choice(['TRADING', 'BREAK', 'SETTLING', 3, 25, None, True])
        return json.loads(json.dumps(L))

    def _page(self, n, r, now):
        its = self.items[n]
        for _ in range(r.choice([0, 0, 0, 0, 1, 1, 2, 3])):
            k = len(its)
            title = '%s item %d %s' % (n, k, r.choice(['listing', 'Delisting  notice', 'rate\tcut', 'hack', 'ETF']))
            link = r.choice(['https://Example.COM/%s/%d/' % (n, k), 'https://example.com/%s/%d?utm_source=x&id=%d' % (n, k, k),
                             'https://example.com/%s/%d?ref=y' % (n, k), '', 'http://www.Other.org/a/%d' % k])
            pub = r.choice([iso(now - r.randint(0, 3600) * US), iso(now - r.randint(15, 30) * 86400 * US), '', (iso(now)[:10]),
                            iso(now - 600 * US).replace('Z', '+00:00'), 'not a time'])
            conf = r.choice(['PUBLISHER', 'DATE_ONLY', 'NONE', 'URL-DATE-ONLY', None])
            summ = r.choice(['', 'short summary', 'x' * 450, 'two\nlines\tand tab'])
            its.append(dict(published=pub, title=title, link=link, time_conf=conf, symbols=r.choice(['', 'BTCUSDT', 'ETH SOL']), summary=summ))
        if r.random() < 0.03:
            its.append(dict(published='', title='', link='', time_conf='NONE', symbols='', summary='torn'))
        return json.loads(json.dumps(its[-20:]))


def main():
    os.makedirs(ROOT)
    sources = NF.load_sources(SOURCES)
    gate = os.path.join(ROOT, '_gate', 'BACKFILL_GATE.txt'); os.makedirs(os.path.dirname(gate))
    pages = Planted(sources)
    cols = {s['name']: pages.collector(s['name']) for s in sources}
    t = {'now': T0}
    clock = lambda: t['now']
    ntp_calls = {'n': 0}

    def ntp():
        ntp_calls['n'] += 1
        if ntp_calls['n'] % 3 == 0:
            raise OSError('no answer')
        return round(1.25 * ntp_calls['n'], 1)

    def make():
        return NF.Feed(os.path.join(ROOT, 'feed'), [dict(s) for s in sources], cols, gate, clock, jitter=0.2, ntp=ntp)
    f = make(); restarted = False; passes = 0; new = 0
    end = T0 + int(HOURS * 3600 * US)
    while t['now'] < end:
        with open(gate, 'w') as g:
            g.write(('PAUSE' if ((t['now'] - T0) // (130 * 60 * US)) % 2 else 'RUN') + '\n')
        if not restarted and t['now'] >= RESTART_AT:
            f = make(); restarted = True
        new += f.tick(); passes += 1
        t['now'] += STEP
    feed = os.path.join(ROOT, 'feed')
    sealed = []
    for D in (20261030, 20261031):
        try:
            sealed.append(os.path.relpath(NF.seal(feed, D, 'CODE', 'SOURCES'), ROOT))
        except NF.SealError as e:
            sealed.append('SealError: %s' % e)
    with open(os.path.join(ROOT, '_reads.json'), 'w') as g:
        json.dump({'follow': RD.follow(feed, 0, log=lambda s: None), 'day_20261030': RD.day(feed, 20261030), 'sealed': sealed,
                   'passes': passes, 'new': new, 'calls': pages.calls}, g, sort_keys=True, indent=0)
    with open(os.path.join(ROOT, '_catalog.tsv'), 'w') as g:
        g.write(NF.catalog_text())
    print('SCENARIO %s passes %d new rows %d sealed %s' % (IMPL, passes, new, sealed))


main()
