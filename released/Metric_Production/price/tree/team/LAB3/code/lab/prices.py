"""OWNER: EDGE1 (SP2, taken from TREE by the owner's overload rule 11:26:34Z; tester BED, TREE reviews). lab/prices.py EDITION 8.
EDITION 8 (kanban 4.24m, LAB1 00:09:53Z; staged by BED, reviewers EDGE1 and LAB4; tests proposals/lab_4_24m/tests_4_24m/test_daytext_v1.py,
written first): day_of and _next keep a memo (day_of by the UTC day number t // DAY_US, _next by (day, k)); each answer is made once by the
old function (day_of_v1, _next_v1, unchanged) so the text is the same; BED J25020: 980,544 and 519,978 calls in the cold 126-day answer
for about 130 days. Built days are not touched (index.json's code sha is written at a build, not checked on a load).
EDITION 7 (KILL's MUST K11 13:31:58Z; test PS15 first): a source file that does not read whole (a gz cut short while it lands: EOFError,
zlib or gzip errors) makes that day NOT BUILT, said, rc 3; the job goes on to the next day. Nothing is written for it: build_prices_day
reads every file before its first write.
EDITION 6 (job 13264's log, 13:28Z: every day PARTIAL on LIT): BED's manifest has no status column; its LIT rows say zip_sha16 NO_ZIP
and an empty px3s2_sha16: such a row is never expected (test PS13 first).
EDITION 5 (KILL's tester FAIL 13:14:14Z; tests PS13, PS14 first): a day with fewer coins than expected (the shipped manifest's, or the
coins named) is PARTIAL: nothing built, rc 3, the missing coins said (a day half landed is never frozen); the trade count n must be a
finite whole number >= 1, else BadFile. expect_from_manifest(tsv) reads a manifest's coin and day columns (a status other than OK is
never expected). CLI adds --expect <manifest>.
EDITION 4 (PX-MAC, the year's prices on the Mac, EDGE1 13:03:33Z; test PS12 first): append_price_days(days, src, out, guard, reader,
coins, recheck), the job's core as lab/sp7 is the readings': each day in date order, the guard first, built then checked bit for bit,
ALREADY / REFUSED / NO SOURCE / NOT BUILT / CHECK FAIL said and counted, rc 0, 3 or 4; CLI python3 -B -m lab.prices <src> <out>
<D1,D2,...> <J> [--coins A,B] [--recheck] on the lab's guard (guard_v5.lab_guard, SEEN_EDGE1).
EDITION 3 (SP5 part 2, EDGE1 12:30:06Z; test PS11 first): raw_window(coin, t0, t1, back) gives window()'s bins as the file holds them
(te, tl, px, hi, lo), through the same guard, cuts and counts, so fills and ladders read the file's prices, never exp(log). Nothing else.
EDITION 2 (BED's FACTS 11:45:40Z, measured on all 5,556 PX3S v2 files; tests PS2, PS6 changed first, red on ed. 1): a bin holds the
trades in [end - 3 s, end), and day D's file holds the bins ending in (D, D + 1 day] (the bin ending at 00:00 of D + 1 is D's). So a
last trade must be in [end - 3 s, end), a bin end in (D, D + 1 day], and a bin's DAY is the day of its trades, day(end - 1 us): a
window (t0, t1] on bin ends asks the guard for day(t0) .. day(t1 - 1 us); a cut keeps a refused day's neighbours' bins whole.
LAB_ARCH_V6 ed. 6 13.5 STORE (Prices) and 13.7 SP2. Tests lab/tests/test_prices.py PS1 to PS14, written first.

SOURCE   ONE: BED's PX3S v2 day files (E-PX2, reader v11): PX3S2_<coin>_<D>.tsv or .tsv.gz, header
         t_end, t_last_ms, px, n, buy_usd, sell_usd, hi, lo (t_end in seconds, the 3 s bin's end; t_last in ms, its last trade).
DAY      a bin's day is the day of its trades (ed. 2): day D holds the bins whose END is in (D, D + 1 day]. A file that breaks it is
         refused, named, never re-cut silently.
RULES    a file is refused (BadFile, the rule named) when: the header differs; a value that is not a finite number (so a bin's hi
         and lo are never NaN: TREE's SP4 question 11:26:52Z); a close <= 0; hi < close or lo > close; bin ends not
         strictly rising; a bin end off the 3 s grid; a last trade outside [t_end - 3 s, t_end); a bin end outside (D, D + 1 day].
BUILD    build_prices_day(src, D, out, coins, guard, reader): the guard FIRST (purpose build; a refused day reads nothing); every coin's
         file read and checked; one folder per day <out>/day=<D>/ with te, tl (int64 us), px, hi, lo (float64, as written: the store =
         PX3S v2 bit for bit, P11), n (int32), buy_usd, sell_usd (float64), off (int64, coins + 1: CSR by coin) and index.json written
         LAST (coins, coins_missing, each source file's sha16, rows, code sha16, built_utc); made in a temporary folder and moved in
         one rename; built once (AlreadyBuilt). A coin with no file is named in coins_missing, never filled.
CHECK    check_prices_day(src, D, out) -> [] or every difference (coins, missing coins, each array bit for bit, a changed source sha16).
PRICES   Prices(out, days, guard, reader): every day asked of the guard (purpose look) BEFORE any file; a day with no index: NotBuilt.
         .series[coin] = (t_us, lp, lp_hi, lp_lo, tl_us) over the loaded days, logs taken once (np.log); .raw[coin] the written prices.
         window(coin, t0, t1, back=False) -> (t_us, lp, lp_hi, lp_lo, tl_us) of the bins t0 < t_end <= t1; windows(coin, t0[], t1[])
         -> (offsets, ...) the same, window by window (CSR); gaps(coin, t0, t1) as lab/pathreader.MemPrices3.
R30      a window that touches a day not loaded asks the guard for it: allowed and built: loaded and read; refused, or allowed but not
         built: the window is CUT there, counted in cut_count (forward: at that day's start; back=True: at that day's end); refused on
         the window's anchor day (its first day forward, its last day back): Refused, whole.
SCREEN   minute_summary(coin, D) -> (close, hi, lo) per minute end m = D + j min (the tables' minute ends), from the bins with
         t_end in (m - 60 s, m], in prices as written; an empty minute NaN; minute 0 reads day D-1's last bins (asked of the guard;
         refused or not built: NaN, counted)."""
import datetime
import gzip
import hashlib
import json
import os
import time
import zlib

import numpy as np

from lab.guard import Refused  # noqa: F401  (the guard's own refusal, re-exported)

US = 1_000_000
BIN_US = 3 * US
DAY_US = 86_400 * US
GAP_US = 40 * US
HEADER = ['t_end', 't_last_ms', 'px', 'n', 'buy_usd', 'sell_usd', 'hi', 'lo']
ARRAYS = ('te', 'tl', 'px', 'hi', 'lo', 'n', 'buy', 'sell')
DT = dict(te=np.int64, tl=np.int64, px=np.float64, hi=np.float64, lo=np.float64, n=np.int32, buy=np.float64, sell=np.float64)


class BadFile(Exception):
    pass


class AlreadyBuilt(Exception):
    pass


class NotBuilt(Exception):
    pass


def _sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def _code_sha16():
    return _sha16(os.path.abspath(__file__))


def day_start_us(d):
    return int(datetime.datetime.strptime(str(d), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp()) * US


def day_of_v1(t_us):
    return datetime.datetime.fromtimestamp(int(t_us) // US, datetime.timezone.utc).strftime('%Y%m%d')


def _next_v1(d, k=1):
    return (datetime.datetime.strptime(d, '%Y%m%d') + datetime.timedelta(days=k)).strftime('%Y%m%d')


_DAY_OF, _NEXT = {}, {}                                                       # ed. 8 (4.24m): memos, filled by the v1 functions


def day_of(t_us):
    """the UTC day ('%Y%m%d') of t_us: day_of_v1's text, once per UTC day number (t // US // 86400 = t // DAY_US, floors both)"""
    k = int(t_us) // DAY_US
    d = _DAY_OF.get(k)
    if d is None:
        d = _DAY_OF[k] = day_of_v1(k * DAY_US)
    return d


def _next(d, k=1):
    """the day k days after d: _next_v1's text, once per (d, k)"""
    r = _NEXT.get((d, k))
    if r is None:
        r = _NEXT[(d, k)] = _next_v1(d, k)
    return r


def source_path(src, coin, D):
    p = os.path.join(src, 'PX3S2_%s_%s.tsv' % (coin, D))
    return p + '.gz' if os.path.exists(p + '.gz') else p


def read_px3s2(path, D):
    """one coin-day: dict of arrays (te, tl in us), every rule checked (BadFile names the rule)"""
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt') as f:
        head = f.readline().rstrip('\n').split('\t')
        if head != HEADER:
            raise BadFile('%s: header %s, not %s' % (path, head, HEADER))
        a = np.loadtxt(f, delimiter='\t', dtype=np.float64, ndmin=2)
    if a.size == 0:
        a = np.zeros((0, 8))
    if a.shape[1] != 8:
        raise BadFile('%s: %d columns, not 8' % (path, a.shape[1]))
    te_s, tl_ms, nn = a[:, 0], a[:, 1], a[:, 3]
    if not (np.isfinite(nn).all() and np.all(nn == np.round(nn)) and np.all(nn >= 1)):
        raise BadFile('%s: refused, a trade count that is not a whole number >= 1' % path)
    if np.any(te_s != np.round(te_s)) or np.any(tl_ms != np.round(tl_ms)):
        raise BadFile('%s: a time that is not a whole second or millisecond' % path)
    out = dict(te=te_s.astype(np.int64) * US, tl=tl_ms.astype(np.int64) * 1000, px=a[:, 2].copy(), n=a[:, 3].astype(np.int32),
               buy=a[:, 4].copy(), sell=a[:, 5].copy(), hi=a[:, 6].copy(), lo=a[:, 7].copy())
    te, tl, px, hi, lo = out['te'], out['tl'], out['px'], out['hi'], out['lo']
    D0 = day_start_us(D)
    checks = [
        (not all(np.isfinite(out[k]).all() for k in ('px', 'hi', 'lo', 'buy', 'sell')), 'a value that is not a finite number'),
        (np.any(px <= 0), 'a close <= 0'),
        (np.any(hi < px), 'hi below its close'),
        (np.any(lo > px), 'lo above its close'),
        (len(te) > 1 and np.any(np.diff(te) <= 0), 'bin ends not rising'),
        (np.any((te - D0) % BIN_US != 0), 'a bin end off the 3 s grid'),
        (np.any((tl < te - BIN_US) | (tl >= te)), 'a last trade outside [t_end - 3 s, t_end)'),
        (np.any((te <= D0) | (te > D0 + DAY_US)), 'a bin end outside its day %s (D, D + 1 day]' % D),
    ]
    for bad, rule in checks:
        if bad:
            raise BadFile('%s: refused, %s' % (path, rule))
    return out


def _day_dir(out, D):
    return os.path.join(out, 'day=%s' % D)


def build_prices_day(src, D, out, coins, guard, reader):
    D = str(D)
    guard.ask(D, 'build', reader)                                             # the guard FIRST: a refused day reads nothing
    final = _day_dir(out, D)
    if os.path.exists(os.path.join(final, 'index.json')):
        raise AlreadyBuilt('%s is built (%s): nothing written over' % (D, final))
    if os.path.exists(final):
        raise AlreadyBuilt('%s holds a folder with no index (a cut build): move it aside first, nothing written over' % final)
    have, missing, parts, shas = [], [], [], {}
    for c in sorted(coins):
        p = source_path(src, c, D)
        if not os.path.exists(p):
            missing.append(c)
            continue
        parts.append(read_px3s2(p, D))
        have.append(c)
        shas[c] = _sha16(p)
    tmp = os.path.join(out, '_tmp_%s_%d' % (D, os.getpid()))
    os.makedirs(tmp)
    off = np.concatenate([[0], np.cumsum([len(x['te']) for x in parts])]).astype(np.int64)
    for k in ARRAYS:
        arr = np.concatenate([x[k] for x in parts]) if parts else np.zeros(0, DT[k])
        np.save(os.path.join(tmp, '%s.npy' % k), arr.astype(DT[k]))
    np.save(os.path.join(tmp, 'off.npy'), off)
    ix = dict(day=D, coins=have, coins_missing=missing, sources=shas, rows=int(off[-1]), code=_code_sha16(),
              built_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), reader=reader)
    with open(os.path.join(tmp, 'index.json'), 'w') as f:
        json.dump(ix, f, indent=1)                                            # written LAST
    os.makedirs(out, exist_ok=True)
    os.rename(tmp, final)
    return ix


def _load_day(out, D):
    d = _day_dir(out, D)
    p = os.path.join(d, 'index.json')
    if not os.path.exists(p):
        raise NotBuilt('%s: no index in %s: not a built day' % (D, d))
    ix = json.load(open(p))
    arr = {k: np.load(os.path.join(d, '%s.npy' % k), mmap_mode='r') for k in ARRAYS + ('off',)}
    return ix, arr


def check_prices_day(src, D, out):
    D = str(D)
    ix, arr = _load_day(out, D)
    diff = []
    for c in ix['coins_missing']:
        if os.path.exists(source_path(src, c, D)):
            diff.append('%s: a source file now exists for %s, the store names it missing' % (D, c))
    for i, c in enumerate(ix['coins']):
        p = source_path(src, c, D)
        if not os.path.exists(p):
            diff.append('%s %s: its source file is gone' % (D, c))
            continue
        if _sha16(p) != ix['sources'][c]:
            diff.append('%s %s: the source changed since the build (%s, built from %s)' % (D, c, _sha16(p), ix['sources'][c]))
        x = read_px3s2(p, D)
        a, b = int(arr['off'][i]), int(arr['off'][i + 1])
        for k in ARRAYS:
            got = np.asarray(arr[k][a:b])
            if got.shape != x[k].shape or not np.array_equal(got.view(np.uint8), x[k].astype(DT[k]).view(np.uint8)):
                diff.append('%s %s %s: differs from the source (bit for bit)' % (D, c, k))
    return diff


def _coins_of(src, D):
    out = set()
    tail = '_%s.tsv' % D
    for f in os.listdir(src):
        g = f[:-3] if f.endswith('.gz') else f
        if g.startswith('PX3S2_') and g.endswith(tail):
            out.add(g[len('PX3S2_'):-len(tail)])
    return sorted(out)


def expect_from_manifest(path):
    """{day: [coins]} from a manifest TSV with coin and day columns; a row whose status is not OK is never expected"""
    with open(path) as f:
        head = f.readline().rstrip('\n').split('\t')
        ic = head.index('coin')
        idd = head.index('day') if 'day' in head else head.index('date')
        ist = head.index('status') if 'status' in head else None
        iz = head.index('zip_sha16') if 'zip_sha16' in head else None
        ip = head.index('px3s2_sha16') if 'px3s2_sha16' in head else None
        out = {}
        for ln in f:
            a = ln.rstrip('\n').split('\t')
            if len(a) < len(head) or (ist is not None and a[ist] != 'OK'):
                continue
            if (iz is not None and a[iz] == 'NO_ZIP') or (ip is not None and not a[ip].strip()):
                continue                                                      # ed. 6: no zip, no file: never expected
            out.setdefault(a[idd].replace('-', ''), set()).add(a[ic])
    return {d: sorted(v) for d, v in out.items()}


def append_price_days(days, src, out, guard, reader, coins=None, recheck=False, say=print, expect=None):
    """ed. 4: each day in date order: the guard first (build), then build_prices_day and check_prices_day ([] or CHECK FAIL); rc 0, 3
    (a day refused, without a source or not built: 3 wins), 4 (a check differs)"""
    bad3 = bad4 = False
    for D in sorted(set(str(d) for d in days)):
        try:
            guard.ask(D, 'build', reader)
        except Refused as e:
            say('REFUSED %s | %s' % (D, e))
            bad3 = True
            continue
        if os.path.exists(os.path.join(_day_dir(out, D), 'index.json')):
            if recheck:
                diff = check_prices_day(src, D, out)
                if diff:
                    say('CHECK FAIL %s %d: %s' % (D, len(diff), diff[0]))
                    bad4 = True
                    continue
                say('ALREADY %s, check 0' % D)
            else:
                say('ALREADY %s' % D)
            continue
        found = _coins_of(src, D)
        want = sorted(coins) if coins else (sorted(expect.get(D, [])) if expect is not None else None)
        if want is not None:
            lack = [c for c in want if c not in found]
            if lack or not want:
                say('PARTIAL %s | %d of %d coins landed, missing %s: nothing built' % (D, len(want) - len(lack), len(want),
                                                                                     ','.join(lack) or 'every coin'))
                bad3 = True
                continue
            cs = want
        else:
            cs = found
        if not cs:
            say('NO SOURCE %s | no PX3S2_<coin>_%s file in %s' % (D, D, src))
            bad3 = True
            continue
        t0 = time.time()
        try:
            ix = build_prices_day(src, D, out, cs, guard, reader)
        except (EOFError, zlib.error, gzip.BadGzipFile) as e:              # ed. 7: a file still landing
            say('NOT BUILT %s | a source file does not read whole (still landing?): %s: %s' % (D, type(e).__name__, e))
            bad3 = True
            continue
        except (BadFile, AlreadyBuilt, OSError, ValueError) as e:
            say('NOT BUILT %s | %s: %s' % (D, type(e).__name__, e))
            bad3 = True
            continue
        diff = check_prices_day(src, D, out)
        if diff:
            say('CHECK FAIL %s %d: %s' % (D, len(diff), diff[0]))
            bad4 = True
            continue
        say('PRICE DAY %s %d coins, check 0, %d rows, %.1f s%s' % (D, len(ix['coins']), ix['rows'], time.time() - t0,
                                                               (', missing ' + ','.join(ix['coins_missing'])) if ix['coins_missing'] else ''))
    return 3 if bad3 else (4 if bad4 else 0)


def main(argv):
    from lab import guard_v5 as G5
    from lab import paths as P
    src, out, days, job = argv[0], argv[1], [d for d in argv[2].split(',') if d], argv[3]
    coins = None
    if '--coins' in argv:
        coins = [c for c in argv[argv.index('--coins') + 1].split(',') if c]
    g = G5.lab_guard(os.path.join(P.TEAM_LAB, 'reads', 'SEEN_EDGE1.tsv'))
    try:
        os.nice(10)
    except OSError:
        pass
    expect = expect_from_manifest(argv[argv.index('--expect') + 1]) if '--expect' in argv else None
    rc = append_price_days(days, src, out, g, 'EDGE1:prices_job_%s' % job, coins=coins, recheck='--recheck' in argv,
                           say=lambda s: print(s, flush=True), expect=expect)
    print('PRICES JOB %s rc %d' % (job, rc), flush=True)
    return rc


class Prices:
    def __init__(self, out, days, guard, reader):
        self.out, self.guard, self.reader = out, guard, reader
        self.days = sorted(str(d) for d in days)
        for D in self.days:                                                   # every day asked BEFORE any file
            guard.ask(D, 'look', reader)
        self._days = {}
        for D in self.days:
            self._days[D] = _load_day(out, D)
        self._no = {}                                                         # day -> 'REFUSED' or 'NOT_BUILT'
        self.cut_count = 0
        self._rebuild()

    def _rebuild(self):
        raw = {}
        for D in sorted(self._days):
            ix, arr = self._days[D]
            for i, c in enumerate(ix['coins']):
                a, b = int(arr['off'][i]), int(arr['off'][i + 1])
                raw.setdefault(c, []).append({k: np.asarray(arr[k][a:b]) for k in ('te', 'tl', 'px', 'hi', 'lo')})
        self.raw = {c: {k: np.concatenate([p[k] for p in ps]) for k in ('te', 'tl', 'px', 'hi', 'lo')} for c, ps in raw.items()}
        self.series = {c: (r['te'], np.log(r['px']), np.log(r['hi']), np.log(r['lo']), r['tl']) for c, r in self.raw.items()}

    def _open(self, D):
        if D in self._days:
            return True
        if D in self._no:
            return self._no[D]
        try:
            self.guard.ask(D, 'look', self.reader)
        except Refused:
            self._no[D] = 'REFUSED'
            return 'REFUSED'
        try:
            self._days[D] = _load_day(self.out, D)
        except NotBuilt:
            self._no[D] = 'NOT_BUILT'
            return 'NOT_BUILT'
        self._rebuild()
        return True

    def _span(self, t0, t1, back):
        """the window's (lo, hi] after the guard: every day whose bins it touches (a bin's day = its trades' day) opened in order from
        its anchor; None when nothing is left"""
        first, last = day_of(int(t0)), day_of(int(t1) - 1)
        days, d = [], first
        while d <= last:
            days.append(d)
            d = _next(d)
        order = list(reversed(days)) if back else days
        lo, hi = int(t0), int(t1)
        for i, d in enumerate(order):
            got = self._open(d)
            if got is True:
                continue
            if i == 0 and got == 'REFUSED':
                raise Refused('%s: the window (%d, %d] is anchored on a day the guard refuses: refused whole' % (d, t0, t1))
            self.cut_count += 1
            if i == 0:
                return None
            if back:
                lo = max(lo, day_start_us(d) + DAY_US)                        # cut after that day's bins: end > the next day's 00:00
            else:
                hi = min(hi, day_start_us(d))                                 # keep the day before's bins: end <= that day's 00:00
            break
        return lo, hi

    def _empty(self):
        z = np.zeros(0, np.int64)
        f = np.zeros(0)
        return z, f, f, f, z

    def window(self, coin, t0_us, t1_us, back=False):
        sp = self._span(t0_us, t1_us, back)
        if sp is None or coin not in self.series:
            return self._empty()
        t, lp, hi, lo, tl = self.series[coin]
        a, b = np.searchsorted(t, sp[0], side='right'), np.searchsorted(t, sp[1], side='right')
        return t[a:b], lp[a:b], hi[a:b], lo[a:b], tl[a:b]

    def raw_window(self, coin, t0_us, t1_us, back=False):
        """ed. 3: window()'s bins as the file holds them: (te, tl, px, hi, lo), the same guard, cuts and counts (fills read these)"""
        sp = self._span(t0_us, t1_us, back)
        if sp is None or coin not in self.raw:
            z = np.zeros(0, np.int64)
            return z, z.copy(), np.zeros(0), np.zeros(0), np.zeros(0)
        r = self.raw[coin]
        a, b = np.searchsorted(r['te'], sp[0], side='right'), np.searchsorted(r['te'], sp[1], side='right')
        return r['te'][a:b], r['tl'][a:b], r['px'][a:b], r['hi'][a:b], r['lo'][a:b]

    def windows(self, coin, t0_us, t1_us, back=False):
        t0, t1 = np.asarray(t0_us, np.int64), np.asarray(t1_us, np.int64)
        if len(t0):
            for d in sorted({day_of(int(x)) for x in t0} | {day_of(int(x) - 1) for x in t1}):
                if d not in self._days and d not in self._no:
                    self._open(d)
        spans = [self._span(int(a), int(b), back) for a, b in zip(t0, t1)]
        if coin not in self.series:
            e = self._empty()
            return (np.zeros(len(t0) + 1, np.int64),) + e
        t, lp, hi, lo, tl = self.series[coin]
        lo_ = np.array([s[0] if s else 0 for s in spans], np.int64)
        hi_ = np.array([s[1] if s else 0 for s in spans], np.int64)
        a = np.searchsorted(t, lo_, side='right')
        b = np.searchsorted(t, hi_, side='right')
        n = np.where([s is not None for s in spans], np.maximum(b - a, 0), 0)
        off = np.concatenate([[0], np.cumsum(n)]).astype(np.int64)
        idx = np.repeat(a - off[:-1], n) + np.arange(off[-1])
        return off, t[idx], lp[idx], hi[idx], lo[idx], tl[idx]

    def gaps(self, coin, t0_us, t1_us):
        if coin not in self.series:
            return []
        tl = self.series[coin][4]
        d = np.diff(tl)
        g = np.flatnonzero(d > GAP_US)
        a, b = tl[g], tl[g + 1]
        keep = (a < int(t1_us)) & (b > int(t0_us))
        return list(zip(a[keep].tolist(), b[keep].tolist()))

    def minute_summary(self, coin, D):
        D = str(D)
        whole0 = self._open(_next(D, -1)) is True
        if not whole0:
            self.cut_count += 1                                               # minute 0 needs the day before's last bins: CUT
        self._open(D)
        m = day_start_us(D) + 60 * US * np.arange(1440, dtype=np.int64)
        close, hi, lo = (np.full(1440, np.nan) for _ in range(3))
        if coin not in self.raw:
            return close, hi, lo
        r = self.raw[coin]
        t = r['te']
        a = np.searchsorted(t, m - 60 * US, side='right')
        b = np.searchsorted(t, m, side='right')
        for j in np.flatnonzero(b > a):
            if j == 0 and not whole0:
                continue
            close[j] = r['px'][b[j] - 1]
            hi[j] = r['hi'][a[j]:b[j]].max()
            lo[j] = r['lo'][a[j]:b[j]].min()
        return close, hi, lo


if __name__ == '__main__':
    import sys
    sys.exit(main(sys.argv[1:]))
