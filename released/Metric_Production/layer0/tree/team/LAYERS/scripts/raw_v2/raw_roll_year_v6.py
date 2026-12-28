#!/usr/bin/env python3
"""raw_roll_year_v6.py EDITION 6b (LAYERS, 6 Nov 2026): a coin's
file of a day is named only when the roster of that day's week holds the coin (a week with no roster file keeps the union, as before).
Before 6b the coins were the union of every roster the window touches, for every day of the window, so a coin dropped on Monday was
still asked for on the days after (20261105 stopped at RAWCHECK on OPUSDT and 1000BONKUSDT of 3 to 5 Nov). Units: selftest_v6b.
Nothing else changed. The text of edition 6 follows.
raw_roll_year_v6.py (LAYERS, 22 Oct 2026; THE ) = raw_roll_year_v5.py 93700ef3d84a9ae4 (team/LAYERS/scripts/raw_v1) with ONE change: the windows are
STREAM_WINDOWS_V2.tsv cb8e2b6a beside this file (V1 with held_ahead 0: no day reads D+1, so day D builds as soon as D is over).
BAD_RAW_V1.tsv beside this file is V1's, the same bytes. v5's docstring follows.
raw_roll_year_v5.py (LAYERS, 17 Oct 2026, PAPER F258): EDITION 5 = raw_roll_year_v4.py 5d4402ec145be86d + THE BAD RAW LIST (EDGE1 RULING
23:28:53Z (b), the year's 24 Jun RAWCHECK FAIL: tardis/hyperliquid/derivative_ticker_FIL_2026-06-24.csv.gz has zero bytes at its head
in the Tardis archive itself), nothing else:
  (M) BAD_RAW_V1.tsv beside this file (sha16 pinned below: BAD_SHA16): one row per bad source file (name = <venue>/<file>, size, sha16
      of its bytes, why, who). A listed file is NOT NAMED: names() leaves it out, so the roll never copies it, the check never asks
      for it (a coin file listed is not an absent coin file) and the one command's preparation (names(), copy_locked) never copies
      it: to the build it is missing, so its values read NO_FILE by the cards. The roll checks each listed file of its window
      against the list (its size and sha16 at its exact path; another size or sha16 STOPS: the list is stale), counts them in the
      RAWROLL line (BAD RAW n: names), and a copy of one already in the year root leaves the window MOVED to <root>_out/<D>/ and
      named 'a listed bad raw file' (never deleted). The check FAILS on a listed file found in the MANIFEST.
EDITION 4's TEXT: raw_roll_year_v4.py (LAYERS, 14 Oct 2026, PAPER F258): EDITION 4 = raw_roll_year_v3.py 06fc0e256e5aa949 + CUT 13 of the one command
(FAILURES_V7 rows 140 and 141; job 12187: the preparation of 15 and 16 Sep died in 7 s on one '.part' name, two copies of one file at once;
15 Sep's roll then deleted 17 Sep's window, 17.11 GB the preparation had just copied), nothing else:
  (K) roll <D> --keep-to <YYYYMMDD>: the leave step KEEPS every file named in the window of any day D+1..keep-to (the days the one command
      prepares ahead); only a file no day D..keep-to reads leaves (deleted or moved as edition 3). The MANIFEST stays D's window only.
      keep-to at most 7 days after D; without it, edition 3 exactly.
  (L) ONE WRITER AT A TIME: the roll holds an exclusive lock (fcntl.flock) on <root>/RAWROLL.lock from its first copy to its manifest;
      copy_locked() (the one command's preparation copies) takes the same lock for each file; a '.part' name carries the process AND the
      thread (two threads of one process never share one).
EDITION 3's TEXT: raw_roll_year_v3.py (LAYERS, 11 Oct 2026, PAPER F258): EDITION 3 = raw_roll_year_v2.py (0d355be6bc57a167) with ARCH's (B6) of
14:21:33Z, THE OWNER'S YES ON THE YEAR'S RAW COPIES (ARCH's question, verbatim: 'So: may the daily raw step delete its WDBLACK copy of a
Tardis file once no later day reads it? The original on the Expansion is never touched.'; his answer, verbatim: 'Yes, delete the copies
(Recommended)'), nothing else:
  (B6) a file of <root>/<venue> leaving D's window is DELETED only when its original <tardis>/<venue>/<the same name> is there (os.stat
       by its exact path, never listed), a file of the same size and the same mtime as the copy, and not the copy's own inode; then the
       copy is unlinked and counted (files, bytes) in the RAWROLL line. Any other leaving entry (no original, another size or mtime, a
       name not of the Tardis form, a link, a '.part', not a file, the original's own inode) is MOVED to <root>_out/<D>/<venue>/ as in
       edition 2 and NAMED in the RAWROLL line with why: a sole copy is never deleted. Only these copies: the year's packs, layer results
       and Binance files keep the never delete rule.
  GUARDS (so a wrong call deletes nothing): the roll STOPS before any copy, move or delete when <tardis>/binance-futures is not a folder
       (os.stat by its exact path: the drive not mounted), when the year root and the Tardis root are one folder or one is inside the
       other, or when <root>/<venue> and <tardis>/<venue> are one folder (os.path.samefile).
EDITION 2's TEXT: raw_roll_year_v2.py (LAYERS, 11 Oct 2026, PAPER F258): EDITION 2 = raw_roll_year_v1.py (2016187e5e9f7722) with ARCH's review of
14:08:50Z (B1 to B3), nothing else:
  (B1) check names EVERY coin file of the window absent from the year root (roster x stream x day: the binance-futures <stream>_<symbol>
       files) and FAILS on any from --first-day on and from the coin's onboard date on; a known gap passes only when a pinned gaps file
       names it (--gaps <file>@<sha16>: one '<venue>/<name>' a line, '#' comments), each named KNOWN GAP; check reads --rosters now;
  (B2) THE ONBOARD GUARD: no file of a coin is named for a day before its roster onboard_date (every roster row's YYYY-MM-DD; a row
       without one STOPS): symbols are reused (LITUSDT is Litentry's until Lighter's 23 Dec 2025), counted BEFORE ONBOARD;
  (B3) the RAWROLL line gives the bytes moved out.
EDITION 1's TEXT: raw_roll_year_v1.py (LAYERS, 11 Oct 2026, PAPER F258; ARCH 13:50:16Z (1): "THE RAW ROLL IS YOURS ... BY EXACT PATHS"): THE YEAR'S
ROLLING RAW WINDOW, day by day, step (0) of run_day_v7 --year. prep_raw_copy_v5's rules (LYD, 136ff772a8edd54f: the windows table
STREAM_WINDOWS_V1, a copy with the source's mtime, MANIFEST_<D>.tsv, the files leaving the window moved to <root>_out/<D>/<venue>/,
never deleted), with ONE difference: the source is NEVER LISTED. Every file is named from the window and the coins:
  the coins     the union of the year roster's coins (binance_symbol) of every week the window of D touches (ROSTER_<monday>.csv in
                --rosters), D's own week required;
  the names     binance-futures/<stream>_<symbol>_<YYYY-MM-DD>.csv.gz for each stream of the window; binance-futures/liquidations_<base>
                USDC_<day> (the USDC contract, where the archive holds one); hyperliquid/derivative_ticker_<hl name>_<day> (the HL reader's
                hl_name: the coin, a Binance 1000x contract k<coin>), each looked for by its exact path (os.stat), never searched;
  the window    (venue, stream, day) for day in D-back..D+ahead of STREAM_WINDOWS_V1.tsv (sha16 ea543dc7ae9a2e14, beside this file).
roll <D>: every named file present in the source and absent in <root>/<venue> is copied (a '.part' then a rename; never over a file),
with the source's mtime; one there of the same size is kept (its mtime set to the source's when it differs); one of another size
STOPS; every file of <root>/<venue> not of the window (or of no named coin) is moved to <root>_out/<D>/<venue>/ (the year's own root
is listed, never the source); MANIFEST_<D>.tsv (venue, name, bytes, source_mtime_ns: prep_raw_copy_v5's form) of the window's files.
check <D>: every MANIFEST row's file there with its size, its mtime and a gzip head; every group (venue, stream, day) of the window holds
a file, but a day before --first-day, which is NAMED 'BEFORE THE FIRST DAY' (Tardis serves from 10 Sep 2025: job 11121); a coin's file
absent from the source is NAMED in both steps (never silent), a USDC or Hyperliquid file absent is only counted (not every coin has one).
Exit 0 done or PASS; 2 STOP or FAIL (said why); 1 a wrong call.
  python3 raw_roll_year_v4.py roll  <D> --tardis <root> --root <year raw root> --rosters <dir> --first-day <YYYYMMDD> [--keep-to <YYYYMMDD>]
  python3 raw_roll_year_v4.py check <D> --root <year raw root> --rosters <dir> --first-day <YYYYMMDD> [--gaps <file>@<sha16>]
  python3 raw_roll_year_v4.py --selftest"""
import contextlib, csv, datetime, fcntl, gzip, hashlib, os, re, shutil, stat, sys, threading

STREAMS = ('book_snapshot_25', 'book_ticker', 'quotes', 'trades', 'liquidations', 'derivative_ticker')
VENUES = ('binance-futures', 'hyperliquid')
HEAD = 'venue\tname\tbytes\tsource_mtime_ns\n'
WINDOWS_SHA16 = 'cb8e2b6ac31e7f9e'   # v6: STREAM_WINDOWS_V2 (held_ahead 0); v5: V1 ea543dc7ae9a2e14
BAD_SHA16 = 'b9d378be0ce0a26e'                                                                  # edition 5 (M): BAD_RAW_V1.tsv
_BAD = None
TARDIS_NAME = re.compile(r'^(?:%s)_[A-Za-z0-9]+_[0-9]{4}-[0-9]{2}-[0-9]{2}\.csv\.gz$' % '|'.join(STREAMS))   # edition 3: <stream>_<symbol>_<YYYY-MM-DD>.csv.gz


class Stop(Exception):
    pass


BADC = []                                                                                   # edition 5 (M): the listed files of the last roll


def day(D, k=0):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def dash(d):
    return '%s-%s-%s' % (d[:4], d[4:6], d[6:])


def monday(d):
    x = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:]))
    return (x - datetime.timedelta(days=x.weekday())).strftime('%Y%m%d')


def windows(p=None):
    p = p or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'STREAM_WINDOWS_V2.tsv')   # v6
    b = open(p, 'rb').read()
    if hashlib.sha256(b).hexdigest()[:16] != WINDOWS_SHA16 and not os.environ.get('RRY_WINDOWS_TEST'):
        raise Stop('%s is not STREAM_WINDOWS_V2 %s' % (p, WINDOWS_SHA16))
    out = {}
    for line in b.decode().splitlines():
        x = line.split('\t')
        if line.startswith('#') or x[0] == 'venue' or len(x) < 4:
            continue
        if x[0] not in VENUES or x[1] not in STREAMS or not x[2].isdigit() or not x[3].isdigit():
            raise Stop('%s: not a window row: %s' % (p, line[:80]))
        out[(x[0], x[1])] = (int(x[2]), int(x[3]))
    return out


def bad_list(p=None):
    """edition 5 (M): {(venue, file): (size, sha16)} of BAD_RAW_V1.tsv beside this file (pinned); in the units (RRY_WINDOWS_TEST) a file
    named by RRY_BAD_TEST, else none"""
    if p is None and os.environ.get('RRY_WINDOWS_TEST'):
        p = os.environ.get('RRY_BAD_TEST')
        if not p:
            return {}
    p = p or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'BAD_RAW_V1.tsv')
    if not os.path.isfile(p):
        raise Stop('no bad raw list %s' % p)
    b = open(p, 'rb').read()
    if hashlib.sha256(b).hexdigest()[:16] != BAD_SHA16 and not os.environ.get('RRY_WINDOWS_TEST'):
        raise Stop('%s is not BAD_RAW_V1 %s' % (p, BAD_SHA16))
    out = {}
    for line in b.decode().splitlines():
        x = line.split('\t')
        if line.startswith('#') or x[0] == 'name' or not line.strip():
            continue
        v, _, f = x[0].partition('/')
        if v not in VENUES or not f or len(x) < 3 or not x[1].isdigit() or len(x[2]) != 16:
            raise Stop('%s: not a bad raw row: %s' % (p, line[:80]))
        out[(v, f)] = (int(x[1]), x[2])
    return out


def bad():
    global _BAD
    if _BAD is None:
        _BAD = bad_list()
    return _BAD


_badset = bad                                                                               # edition 5 (M): check() has a list named bad


def groups(D, win):
    """every (venue, stream, day) of D's window"""
    return sorted({(v, s, day(D, -k)) for (v, s), (b, a) in win.items() for k in range(-a, b + 1)})


def roster(rosters, wk):
    """[(binance symbol, onboard YYYYMMDD)] of the week's roster, or None (edition 2: the onboard date, B2)"""
    p = os.path.join(rosters, 'ROSTER_%s.csv' % wk)
    if not os.path.isfile(p):
        return None
    out = []
    for r in csv.DictReader(l for l in open(p) if not l.startswith('#')):
        ob = (r.get('onboard_date') or '').strip()
        if len(ob) != 10 or ob[4] != '-' or ob[7] != '-' or not (ob[:4] + ob[5:7] + ob[8:]).isdigit():
            raise Stop('%s: the row of %s has no onboard_date YYYY-MM-DD (%r)' % (p, r.get('coin'), ob))
        out.append((r.get('binance_symbol') or r['coin'] + 'USDT', ob.replace('-', '')))
    return out


def symbols(D, rosters, gs):
    """{binance symbol: onboard YYYYMMDD}: the union of the rosters of every week the window touches; D's own week must exist; a symbol
    whose weeks disagree on its onboard date STOPS"""
    if roster(rosters, monday(D)) is None:
        raise Stop('no ROSTER_%s.csv in %s (the week of %s)' % (monday(D), rosters, D))
    out, weeks = {}, {}
    for wk in sorted({monday(g[2]) for g in gs}):
        r = roster(rosters, wk)
        if r is not None:
            weeks[wk] = set(sym for sym, ob in r)                                           # edition 6b: who the week's roster holds
        for sym, ob in r or []:
            if out.get(sym, ob) != ob:
                raise Stop('%s has two onboard dates in the rosters (%s and %s)' % (sym, out[sym], ob))
            out[sym] = ob
    bad = [s for s in out if not s.endswith('USDT') or '/' in s or s.startswith('.')]
    if bad:
        raise Stop('symbols not of the form <base>USDT: %s' % bad)
    return _Syms(sorted(out.items()), weeks=weeks)


class _Syms(dict):
    """edition 6b: symbols()'s {symbol: onboard} with .weeks = {monday: the symbols its roster holds} (weeks with a roster file only)"""
    def __init__(self, items, weeks=None):
        super().__init__(items); self.weeks = weeks or {}


def hl_name(sym):
    b = sym[:-4]
    return 'k' + b[4:] if b.startswith('1000') else b                                        # prod_reader_hl_derivative_ticker_v3 hl_name


def names(gs, syms, before=None, badc=None):
    """[(venue, name, group, kind)]: kind 'coin' (named when absent), 'usdc' or 'hl' (counted when absent); edition 2: no file of a day
    before the symbol's onboard date (counted in before[0]); edition 5 (M): a listed bad raw file is not named (appended to badc)"""
    out = _Named([] if badc is None else badc)
    weeks = getattr(syms, 'weeks', {})
    for v, s, d in gs:
        held = weeks.get(monday(d))                                                         # edition 6b: None = no roster of that week
        for sym, ob in syms.items():
            if held is not None and sym not in held:
                continue                                                                    # edition 6b: the day's week roster dropped it
            if d < ob:
                if before is not None:
                    before[0] += 1
                continue
            if v == 'binance-futures':
                out.append((v, '%s_%s_%s.csv.gz' % (s, sym, dash(d)), (v, s, d), 'coin'))
                if s == 'liquidations':
                    out.append((v, 'liquidations_%sUSDC_%s.csv.gz' % (sym[:-4], dash(d)), (v, s, d), 'usdc'))
            else:
                out.append((v, '%s_%s_%s.csv.gz' % (s, hl_name(sym), dash(d)), (v, s, d), 'hl'))
    return out


class _Named(list):
    """edition 5 (M): names()'s list, a listed bad raw file left out and noted"""
    def __init__(self, badc):
        super().__init__(); self.badc = badc

    def append(self, x):
        if (x[0], x[1]) in bad():
            self.badc.append(x)
        else:
            super().append(x)


def copy_one(src, out, st):
    if os.path.lexists(out):
        if not os.path.isfile(out) or os.path.islink(out) or os.path.getsize(out) != st.st_size:
            raise Stop('%s is there and is not the %d-byte file' % (out, st.st_size))
        if os.stat(out).st_mtime_ns != st.st_mtime_ns:
            os.utime(out, ns=(os.stat(out).st_atime_ns, st.st_mtime_ns))
        return 0
    part = out + '.part%d_%d' % (os.getpid(), threading.get_ident() % 1000000)                   # edition 4 (L): the process and the thread
    with open(src, 'rb') as fi, open(part, 'xb') as fo:
        shutil.copyfileobj(fi, fo, 8 << 20)
    if os.path.getsize(part) != st.st_size:
        raise Stop('%s copied with another size (%s left)' % (out, part))
    if os.path.lexists(out):
        raise Stop('%s appeared during the copy (%s left)' % (out, part))
    os.utime(part, ns=(os.stat(part).st_atime_ns, st.st_mtime_ns)); os.rename(part, out)
    if os.stat(out).st_mtime_ns != st.st_mtime_ns:
        raise Stop('%s has another mtime after the copy' % out)
    return 1


@contextlib.contextmanager
def rawlock(root):
    """edition 4 (L): the year raw root's one writer: an exclusive flock on <root>/RAWROLL.lock (the roll, and each preparation copy)"""
    os.makedirs(root, exist_ok=True)
    f = open(os.path.join(root, 'RAWROLL.lock'), 'a')
    try:
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        yield f
    finally:
        try:
            fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        finally:
            f.close()


def copy_locked(src, out, st, root):
    """edition 4 (L): copy_one under the roll's lock (the one command's preparation of the days ahead)"""
    with rawlock(root):
        return copy_one(src, out, st)


def ahead_names(D, keep_to, rosters, win):
    """edition 4 (K): {(venue, name)} of the windows of D+1..keep_to (keep_to at most 7 days after D; none before D+1)"""
    if not keep_to:
        return set()
    if not (len(keep_to) == 8 and keep_to.isdigit()) or keep_to > day(D, 7):
        raise Stop('--keep-to %s: a day YYYYMMDD at most 7 days after %s' % (keep_to, D))
    out, k = set(), 1
    while day(D, k) <= keep_to:
        Dk = day(D, k); gk = groups(Dk, win)
        out |= set((v, n) for v, n, g, kind in names(gk, symbols(Dk, rosters, gk)))
        k += 1
    return out


def manifest_text(rows):
    return HEAD + ''.join('%s\t%s\t%d\t%d\n' % r for r in sorted(rows, key=lambda r: (VENUES.index(r[0]), r[1])))


def write_manifest(root, D, rows):
    man = os.path.join(root, 'MANIFEST_%s.tsv' % D); t = manifest_text(rows)
    if os.path.exists(man):
        old = open(man).read()
        if old == t:
            return man, 'SAME'
        ol, nl = old.splitlines(), t.splitlines()                                                # edition 5 (M): the same rows but
        extra = [l for l in ol[1:] if l not in nl[1:]]                                           # listed bad raw rows: the old kept,
        if ol[:1] == nl[:1] and all(l in ol[1:] for l in nl[1:]) and extra and all(tuple(l.split('\t')[:2]) in bad() for l in extra):
            keep = man[:-4] + '_pre_badraw_%s.tsv' % datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
            os.rename(man, keep)                                                                 # renamed, never deleted
            with open(man, 'x') as f:
                f.write(t)
            return man, 'REWRITTEN (%d listed bad raw rows left out; the old one kept as %s)' % (len(extra), keep)
        alt = man[:-4] + '_%s.tsv' % datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        with open(alt, 'x') as f:
            f.write(t)
        raise Stop('%s is there with other rows; the new rows are in %s' % (man, alt))
    with open(man, 'x') as f:
        f.write(t)
    return man, 'NEW'


def guards(tardis, root):
    """edition 3: STOP before anything when the Tardis store is not there or the two roots are one (a wrong call deletes nothing)"""
    rt, rr = os.path.realpath(tardis), os.path.realpath(root)
    if rt == rr or rr.startswith(rt.rstrip(os.sep) + os.sep) or rt.startswith(rr.rstrip(os.sep) + os.sep):
        raise Stop('the year root %s and the Tardis root %s are one folder or one is inside the other' % (root, tardis))
    try:
        sb = os.stat(os.path.join(tardis, 'binance-futures'))                                  # by its exact path: never listed
    except FileNotFoundError:
        sb = None
    if sb is None or not stat.S_ISDIR(sb.st_mode):
        raise Stop('%s is not a folder (the drive not mounted?): nothing copied, moved or deleted' % os.path.join(tardis, 'binance-futures'))


def why_kept(tardis, v, name, st):
    """edition 3 (B6): None when the copy (its lstat st) may be deleted: its original <tardis>/<v>/<name> is there (os.stat by its exact
    path), a file of the same size and the same mtime, and not the copy's own inode; else why the copy is kept (moved out)"""
    if (v, name) in bad():
        return 'a listed bad raw file (BAD_RAW_V1 %s)' % BAD_SHA16                       # edition 5 (M): moved out, never deleted
    if stat.S_ISLNK(st.st_mode):
        return 'a link'
    if not stat.S_ISREG(st.st_mode):
        return 'not a file'
    if '.part' in name:
        return 'a .part'
    if not TARDIS_NAME.match(name):
        return 'not of the Tardis form'
    try:
        so = os.stat(os.path.join(tardis, v, name))                                             # by its exact path: the source is never listed
    except FileNotFoundError:
        return 'no original'
    if not stat.S_ISREG(so.st_mode):
        return 'the original is not a file'
    if (so.st_dev, so.st_ino) == (st.st_dev, st.st_ino):
        return 'the original\'s own inode'
    if so.st_size != st.st_size:
        return 'the original has another size (%d, the copy %d)' % (so.st_size, st.st_size)
    if so.st_mtime_ns != st.st_mtime_ns:
        return 'the original has another mtime'
    return None


def leave(D, tardis, root, wanted, ahead=frozenset()):
    """edition 3 (B6): every entry of <root>/<venue> not of D's window: deleted when why_kept() says None, else moved to
    <root>_out/<D>/<venue>/ and named with why (edition 2 moved every leaving file and left links and '.part' files in place);
    edition 4 (K): an entry of a window of the days ahead (ahead) is kept and counted"""
    out = os.path.join(root.rstrip('/') + '_out', D); dl = dlb = mv = mvb = ka = 0; named = []
    for v in VENUES:
        for e in sorted(os.scandir(os.path.join(root, v)), key=lambda x: x.name):        # the year's own root, never the source
            if (v, e.name) in wanted:
                continue
            if (v, e.name) in ahead:                                                     # edition 4 (K): a day ahead reads it
                ka += 1
                continue
            st = e.stat(follow_symlinks=False); why = why_kept(tardis, v, e.name, st)
            if why is None:
                os.unlink(e.path); dl += 1; dlb += st.st_size
                continue
            od = os.path.join(out, v); os.makedirs(od, exist_ok=True); q = os.path.join(od, e.name)
            if os.path.lexists(q):
                raise Stop('%s is there already' % q)
            os.rename(e.path, q); mv += 1; mvb += st.st_size; named.append((v, e.name, why))
    return dict(out=out, deleted=dl, deleted_bytes=dlb, moved=mv, moved_bytes=mvb, named=named, kept_ahead=ka)


def roll(D, tardis, root, rosters, first, win=None, keep_to=None):
    win = win or windows(); gs = groups(D, win); syms = symbols(D, rosters, gs); bo = [0]; bc = []; want = names(gs, syms, bo, bc)
    wanted = set((v, n) for v, n, g, k in want)
    for v, nm, g, k in bc:                                                                      # edition 5 (M): the list is checked
        sz, sh = bad()[(v, nm)]
        try:
            st = os.stat(os.path.join(tardis, v, nm))
        except FileNotFoundError:
            continue
        if st.st_size != sz or hashlib.sha256(open(os.path.join(tardis, v, nm), 'rb').read()).hexdigest()[:16] != sh:
            raise Stop('%s/%s is listed bad (%d bytes, %s) but the source is another file: the list is stale' % (v, nm, sz, sh))
    BADC[:] = ['%s/%s' % (v, nm) for v, nm, g, k in bc]
    ahead = ahead_names(D, keep_to, rosters, win)                                               # edition 4 (K)
    guards(tardis, root)                                                                        # edition 3: before any copy, move or delete
    with rawlock(root):                                                                         # edition 4 (L): one writer at a time
        return _roll(D, tardis, root, first, gs, syms, bo, want, wanted, ahead, keep_to)


def _roll(D, tardis, root, first, gs, syms, bo, want, wanted, ahead, keep_to):
    rows, n, nb, kept, miss, opt = [], 0, 0, 0, [], 0
    for v in VENUES:
        os.makedirs(os.path.join(root, v), exist_ok=True)
        tv = os.path.join(tardis, v)
        if os.path.isdir(tv) and os.path.samefile(tv, os.path.join(root, v)):
            raise Stop('%s and %s are one folder: nothing copied, moved or deleted' % (os.path.join(root, v), tv))
    for v, nm, g, kind in want:
        src = os.path.join(tardis, v, nm)
        try:
            st = os.stat(src)                                                                   # by its exact path: the source is never listed
        except FileNotFoundError:
            if kind == 'coin' and g[2] >= first:
                miss.append('%s/%s' % (v, nm))
            elif kind != 'coin':
                opt += 1
            continue
        c = copy_one(src, os.path.join(root, v, nm), st)
        n += c; nb += c * st.st_size; kept += 1 - c
        rows.append((v, nm, st.st_size, st.st_mtime_ns))
    lv = leave(D, tardis, root, wanted, ahead)
    man, how = write_manifest(root, D, rows)
    print('RAWROLL %s in %s: %d symbols, %d groups, %d files named (%d BEFORE ONBOARD not named): %d copied (%d bytes), %d already there; '
          'LEAVING THE WINDOW: %d copies deleted (%d bytes; each with its original of the same size and mtime), %d moved out to %s (%d bytes)%s; '
          'KEPT FOR THE DAYS AHEAD (to %s): %d; '
          '%s %s; coin files the source lacks from %s: %d%s; USDC or Hyperliquid files the source lacks: %d' % (
              D, root, len(syms), len(gs), len(want), bo[0], n, nb, kept, lv['deleted'], lv['deleted_bytes'], lv['moved'], lv['out'], lv['moved_bytes'],
              (' (' + '; '.join('%s/%s: %s' % x for x in lv['named']) + ')') if lv['named'] else '', keep_to or '-', lv['kept_ahead'], man, how, first, len(miss),
              (' (' + ' '.join(miss[:40]) + (' ...' if len(miss) > 40 else '') + ')') if miss else '', opt)
          + '; BAD RAW (listed, BAD_RAW_V1 %s, not named): %d%s' % (BAD_SHA16, len(BADC), (' (' + ' '.join(BADC) + ')') if BADC else ''), flush=True)
    return rows, miss, lv


def read_gaps(spec):
    """edition 2 (B1): {'<venue>/<name>'} of a pinned gaps file '<file>@<sha16>'"""
    if not spec:
        return set()
    f, sep, want = spec.rpartition('@')
    if not sep or not os.path.isfile(f) or hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16] != want:
        raise Stop('--gaps %s: want <file>@<its sha16>' % spec)
    return set(l.split('\t')[0].strip() for l in open(f) if l.strip() and not l.startswith('#'))


def check(D, root, rosters, first, win=None, gaps=None):
    win = win or windows(); gs = groups(D, win); syms = symbols(D, rosters, gs); known = read_gaps(gaps)
    man = os.path.join(root, 'MANIFEST_%s.tsv' % D)
    if not os.path.isfile(man):
        print('RAWCHECK %s FAIL: no %s' % (D, man), flush=True); return 2
    lines = open(man).read().splitlines()
    if not lines or lines[0] + '\n' != HEAD:
        print('RAWCHECK %s FAIL: %s has another header' % (D, man), flush=True); return 2
    bad_ = _badset(); bad, have, nb = [], set(), 0                                          # edition 5 (M): the list
    gk = dict(((v, s, d), 1) for v, s, d in gs)
    for l in lines[1:]:
        v, nm, b, mt = l.split('\t'); b, mt = int(b), int(mt); p = os.path.join(root, v, nm)
        if (v, nm) in bad_:
            bad.append('a listed bad raw file in the MANIFEST ' + p); continue                # edition 5 (M)
        if not os.path.isfile(p) or os.path.islink(p):
            bad.append('missing ' + p); continue
        if os.path.getsize(p) != b:
            bad.append('size %s' % p); continue
        if os.stat(p).st_mtime_ns != mt:
            bad.append('mtime %s' % p); continue
        with open(p, 'rb') as f:
            if f.read(2) != b'\x1f\x8b':
                bad.append('not gzip ' + p); continue
        s = next((x for x in STREAMS if nm.startswith(x + '_')), None); g = (v, s, nm[-17:-7].replace('-', ''))
        if g not in gk:
            bad.append('not of the window ' + p); continue
        have.add(g); nb += b
    before = [g for g in gs if g not in have and g[2] < first]
    empty = [g for g in gs if g not in have and g[2] >= first]
    if empty:
        bad.append('groups with no file: %s' % ' '.join('%s/%s/%s' % g for g in empty))
    listed = set('%s/%s' % (l.split('\t')[0], l.split('\t')[1]) for l in lines[1:])         # edition 2 (B1): every coin file, by name
    bo = [0]; want = [(v, nm) for v, nm, g, k in names(gs, syms, bo) if k == 'coin' and g[2] >= first]
    gone = ['%s/%s' % x for x in want if '%s/%s' % x not in listed]
    kg = [x for x in gone if x in known]; lost = [x for x in gone if x not in known]
    if lost:
        bad.append('%d coin files of the window absent (from %s and their onboard dates): %s' % (len(lost), first, ' '.join(lost[:30]) + (' ...' if len(lost) > 30 else '')))
    if bad:
        print('RAWCHECK %s FAIL (%d): %s' % (D, len(bad), '; '.join(bad[:20])), flush=True); return 2
    bl = sorted('%s/%s' % x for x in bad_ if any(g[0] == x[0] and dash(g[2]) in x[1] for g in gs))
    print('RAWCHECK %s PASS: %d files, %d bytes, as %s lists; %d groups; %d coin files named, every one there%s; BEFORE ONBOARD %d; '
          'BEFORE THE FIRST DAY (%s): %s; BAD RAW (listed, not named): %d%s' % (D, len(lines) - 1, nb, man, len(gs), len(want), (' but %d KNOWN GAPS (%s)' % (len(kg), ' '.join(kg))) if kg else '',
                                             bo[0], first, ' '.join('%s/%s/%s' % g for g in before) or 'none', len(bl), (' (' + ' '.join(bl) + ')') if bl else ''), flush=True)
    return 0


PLANTS = (('the original\'s check removed (a Tardis-form copy deleted with no original, or one of another size or mtime)',
           (("        return 'no original'\n", "        return None                                                             # PLANTED\n"),
            ("        return 'the original has another size (%d, the copy %d)' % (so.st_size, st.st_size)\n", "        return None                                                             # PLANTED\n"),
            ("        return 'the original has another mtime'\n", "        return None                                                             # PLANTED\n"))),
          ('every check removed (why_kept() says None at once)',
           (("    if stat.S_ISLNK(st.st_mode):\n        return 'a link'\n", "    return None                                                                 # PLANTED\n"),)))


def selftest():
    import contextlib, io, subprocess, tempfile
    ok = []

    def add(x):
        ok.append(x); print('%s %s' % ('PASS' if x[1] else 'FAIL', x[0]), flush=True)
    with tempfile.TemporaryDirectory() as t:
        os.environ['RRY_WINDOWS_TEST'] = '1'
        wp = os.path.join(t, 'W.tsv')
        open(wp, 'w').write('venue\tstream\theld_back\theld_ahead\n' + ''.join('binance-futures\t%s\t2\t1\n' % s for s in STREAMS if s not in ('trades', 'liquidations', 'derivative_ticker'))
                            + 'binance-futures\ttrades\t3\t0\nbinance-futures\tliquidations\t3\t0\nbinance-futures\tderivative_ticker\t4\t1\nhyperliquid\tderivative_ticker\t4\t0\n')
        win = windows(wp)
        ta = os.path.join(t, 'tardis'); root = os.path.join(t, 'year52', 'build_raw'); ro = os.path.join(t, 'roster')
        for v in VENUES:
            os.makedirs(os.path.join(ta, v))
        os.makedirs(ro)
        hdr = '# a planted roster\nrank,coin,binance_symbol,cg_id,name,market_cap_usd,cap_stamp,vol_rank_prev_week,onboard_date\n'
        open(os.path.join(ro, 'ROSTER_20250908.csv'), 'w').write(hdr + '1,BTC,BTCUSDT,b,B,1,s,1,2019-09-08\n2,PEPE,1000PEPEUSDT,p,P,1,s,2,2023-05-05\n')
        open(os.path.join(ro, 'ROSTER_20250915.csv'), 'w').write(hdr + '1,BTC,BTCUSDT,b,B,1,s,1,2019-09-08\n2,PEPE,1000PEPEUSDT,p,P,1,s,2,2023-05-05\n3,ASTER,ASTERUSDT,a,A,1,s,3,2025-09-19\n')
        k = 0
        for d in [day('20250910', i) for i in range(0, 12)]:
            for s in STREAMS:
                for sym in ('BTCUSDT', '1000PEPEUSDT', 'OTHERUSDT') + (('ASTERUSDT',) if d >= '20250916' else ()):    # 16 to 18 Sep: another coin's ASTERUSDT (a reused symbol)
                    if (s, sym, d) == ('quotes', '1000PEPEUSDT', '20250912'):
                        continue                                                               # a coin's file the archive lacks
                    k += 1; p = os.path.join(ta, 'binance-futures', '%s_%s_%s.csv.gz' % (s, sym, dash(d)))
                    open(p, 'wb').write(gzip.compress(('%s %s %s\n' % (s, sym, d) * (k % 5 + 1)).encode(), mtime=0)); os.utime(p, ns=(10 ** 18, 10 ** 18 + k))
            p = os.path.join(ta, 'binance-futures', 'liquidations_BTCUSDC_%s.csv.gz' % dash(d)); open(p, 'wb').write(gzip.compress(b'usdc', mtime=0))
            for hn in ('BTC', 'kPEPE'):
                p = os.path.join(ta, 'hyperliquid', 'derivative_ticker_%s_%s.csv.gz' % (hn, dash(d))); open(p, 'wb').write(gzip.compress(hn.encode(), mtime=0))
        for v in VENUES:                                                                        # the source can not be listed: a listing STOPS the unit
            os.chmod(os.path.join(ta, v), stat.S_IXUSR | stat.S_IWUSR)

        def listable():
            try:
                os.listdir(os.path.join(ta, 'binance-futures')); return True
            except PermissionError:
                return False
        F = '20250910'
        rows, miss, lv = roll('20250910', ta, root, ro, F, win)
        have = sorted(os.listdir(os.path.join(root, 'binance-futures')))
        add(('roll 10 Sep with the source NOT LISTABLE (%s): only the roster\'s coins (no OTHERUSDT), the window\'s days, the USDC '
             'liquidations, HL files under hl_name (kPEPE)' % ('so planted' if not listable() else 'root: listable, the planting is weaker'),
             not any('OTHER' in x for x in have) and 'liquidations_BTCUSDC_2025-09-10.csv.gz' in have and 'book_ticker_1000PEPEUSDT_2025-09-11.csv.gz' in have
             and os.path.exists(os.path.join(root, 'hyperliquid', 'derivative_ticker_kPEPE_2025-09-10.csv.gz'))
             and not any(x.endswith('2025-09-12.csv.gz') for x in have)))
        add(('check 10 Sep: PASS, the days before the first day named BEFORE THE FIRST DAY', check('20250910', root, ro, F, win) == 0))
        r12, miss12, lv12 = roll('20250912', ta, root, ro, F, win)
        out = os.path.join(t, 'year52', 'build_raw_out', '20250912')
        add(('roll 12 Sep: the archive\'s missing PEPE quotes of 12 Sep NAMED; nothing left the window yet (10 Sep is D-2 of 12 Sep): nothing deleted, nothing moved',
             miss12 == ['binance-futures/quotes_1000PEPEUSDT_2025-09-12.csv.gz'] and not os.path.exists(out) and lv12['deleted'] == 0 and lv12['moved'] == 0))
        add(('edition 2 (B1): check 12 Sep FAILS on the one coin file absent (every group has a file: edition 1 passed it)', check('20250912', root, ro, F, win) == 2))
        gp = os.path.join(t, 'GAPS.tsv'); open(gp, 'w').write('# known gaps\nbinance-futures/quotes_1000PEPEUSDT_2025-09-12.csv.gz\tplanted\n')
        gsha = hashlib.sha256(open(gp, 'rb').read()).hexdigest()[:16]
        add(('edition 2 (B1): with a pinned gaps file naming it, check 12 Sep PASSES (KNOWN GAP); a wrong pin STOPS', check('20250912', root, ro, F, win, gp + '@' + gsha) == 0
             and _stops(lambda: check('20250912', root, ro, F, win, gp + '@' + '0' * 16))))
        # EDITION 3 (B6): what leaves the window at the roll of 14 Sep: 17 copies of the Tardis form (book_snapshot_25, book_ticker and quotes
        # of 10 and 11 Sep, trades and liquidations of 10 Sep, BTC's USDC liquidations of 10 Sep); planted: 4 of their originals changed or
        # gone, and 4 entries not of the Tardis form
        BF, TF = os.path.join(root, 'binance-futures'), os.path.join(ta, 'binance-futures')
        o14 = os.path.join(t, 'year52', 'build_raw_out', '20250914', 'binance-futures')
        n_none, n_size, n_mtime, n_ino = ('book_ticker_1000PEPEUSDT_2025-09-11.csv.gz', 'quotes_BTCUSDT_2025-09-11.csv.gz',
                                          'book_snapshot_25_BTCUSDT_2025-09-10.csv.gz', 'book_ticker_BTCUSDT_2025-09-10.csv.gz')
        os.rename(os.path.join(TF, n_none), os.path.join(TF, n_none + '.aside'))                       # its original gone
        open(os.path.join(TF, n_size), 'ab').write(b'x')                                                 # its original of another size
        so = os.stat(os.path.join(TF, n_mtime)); os.utime(os.path.join(TF, n_mtime), ns=(so.st_atime_ns, so.st_mtime_ns + 1))   # another mtime
        os.unlink(os.path.join(BF, n_ino)); os.link(os.path.join(TF, n_ino), os.path.join(BF, n_ino))   # the copy IS the original's inode
        open(os.path.join(BF, 'notes.txt'), 'w').write('n')
        os.symlink(os.path.join(TF, 'trades_BTCUSDT_2025-09-10.csv.gz'), os.path.join(BF, 'link_trades.csv.gz'))
        open(os.path.join(BF, 'trades_BTCUSDT_2025-09-09.csv.gz.part77'), 'w').write('p')
        os.makedirs(os.path.join(BF, 'subdir'))
        dels = ('book_ticker_BTCUSDT_2025-09-11.csv.gz', 'trades_BTCUSDT_2025-09-10.csv.gz', 'liquidations_BTCUSDC_2025-09-10.csv.gz', 'quotes_1000PEPEUSDT_2025-09-11.csv.gz')
        orig = dict((nm, (os.stat(os.path.join(TF, nm)).st_size, os.stat(os.path.join(TF, nm)).st_mtime_ns)) for nm in dels + (n_ino,))
        cb = sum(os.stat(os.path.join(BF, nm)).st_size for nm in dels)
        nl14 = listable(); buf = io.StringIO(); err = ''
        try:
            with contextlib.redirect_stdout(buf):
                r14, m14, lv14 = roll('20250914', ta, root, ro, F, win)
        except Exception as e:                                                                   # a planted copy may fail here: its units FAIL, never a crash
            lv14 = dict(out='', deleted=-1, deleted_bytes=-1, moved=-1, moved_bytes=-1, named=[]); err = repr(e)
        line = buf.getvalue(); sys.stdout.write(line)
        named = dict((nm, why) for v, nm, why in lv14['named'])
        add(('edition 3 (B6): roll 14 Sep with the source NOT LISTABLE (%s): the copies leaving the window whose originals are there with the same '
             'size and mtime DELETED, 13 of the 17 (%d; %s): 4 of them checked by name (in neither the year root nor its out folder), each original '
             'still there, unchanged; trades of 11 Sep kept (3 days)' % ('so planted' if not nl14 else 'root: listable', lv14['deleted'], err or 'no error'),
             not err and lv14['deleted'] == 13 and lv14['deleted_bytes'] >= cb
             and all(not os.path.lexists(os.path.join(BF, nm)) and not os.path.lexists(os.path.join(o14, nm)) for nm in dels)
             and all((os.stat(os.path.join(TF, nm)).st_size, os.stat(os.path.join(TF, nm)).st_mtime_ns) == orig[nm] for nm in dels)
             and os.path.isfile(os.path.join(BF, 'trades_BTCUSDT_2025-09-11.csv.gz'))))
        add(('edition 3 (B6): its original absent: the copy MOVED to build_raw_out/20250914 and NAMED (no original)',
             named.get(n_none) == 'no original' and os.path.isfile(os.path.join(o14, n_none)) and not os.path.lexists(os.path.join(BF, n_none))))
        add(('edition 3 (B6): its original of another size: MOVED and NAMED; of another mtime: MOVED and NAMED',
             (named.get(n_size) or '').startswith('the original has another size') and os.path.isfile(os.path.join(o14, n_size))
             and named.get(n_mtime) == 'the original has another mtime' and os.path.isfile(os.path.join(o14, n_mtime))))
        add(('edition 3 (B6): a copy that is the original\'s own inode (a hard link): MOVED and NAMED, never unlinked; its original still there',
             named.get(n_ino) == 'the original\'s own inode' and os.path.isfile(os.path.join(o14, n_ino)) and os.path.isfile(os.path.join(TF, n_ino))
             and os.stat(os.path.join(TF, n_ino)).st_size == orig[n_ino][0]))
        add(('edition 3 (B6): a name not of the Tardis form, a link, a .part and a folder: each MOVED and NAMED with why (the link moved as a link)',
             named.get('notes.txt') == 'not of the Tardis form' and named.get('link_trades.csv.gz') == 'a link' and os.path.islink(os.path.join(o14, 'link_trades.csv.gz'))
             and named.get('trades_BTCUSDT_2025-09-09.csv.gz.part77') == 'a .part' and named.get('subdir') == 'not a file' and os.path.isdir(os.path.join(o14, 'subdir'))
             and os.path.isfile(os.path.join(TF, 'trades_BTCUSDT_2025-09-10.csv.gz'))))
        add(('edition 3 (B6): the RAWROLL line counts the deletes and names every moved entry with why (8 moved)',
             'LEAVING THE WINDOW: 13 copies deleted' in line and lv14['moved'] == 8 and all(('binance-futures/%s: %s' % (nm, why)) in line for nm, why in named.items())))
        if os.environ.get('RRY_PLANTED'):                                                       # a planted copy runs only up to here
            print('UNITS raw_roll_year_v4 (PLANTED COPY): %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
            for v in VENUES:
                os.chmod(os.path.join(ta, v), stat.S_IRWXU)
            return 0 if all(v for _, v in ok) else 1
        os.rename(os.path.join(TF, n_none + '.aside'), os.path.join(TF, n_none))
        st0 = sorted(os.listdir(BF)); r2, m2, l2 = roll('20250914', ta, root, ro, F, win)
        add(('roll 14 Sep again: nothing copied, nothing deleted, nothing moved, the MANIFEST SAME', sorted(os.listdir(BF)) == st0 and l2['deleted'] == 0 and l2['moved'] == 0))
        # EDITION 3: THE GUARDS (a wrong call deletes nothing)
        add(('edition 3 GUARD: the year root given as the Tardis root STOPS before anything', _stops(lambda: roll('20250914', ta, ta, ro, F, win))
             and os.path.isfile(os.path.join(TF, 'trades_BTCUSDT_2025-09-11.csv.gz'))))
        add(('edition 3 GUARD: a year root inside the Tardis root STOPS before anything (no folder made there)',
             _stops(lambda: roll('20250914', ta, os.path.join(TF, 'yr'), ro, F, win)) and not os.path.lexists(os.path.join(TF, 'yr'))))
        st1 = sorted(os.listdir(BF))
        add(('edition 3 GUARD: the Tardis store not there (the drive not mounted) STOPS: nothing copied, moved or deleted',
             _stops(lambda: roll('20250919', os.path.join(t, 'nowhere'), root, ro, F, win)) and sorted(os.listdir(BF)) == st1))
        r2b = os.path.join(t, 'year52b', 'build_raw'); os.makedirs(r2b); os.symlink(TF, os.path.join(r2b, 'binance-futures'))
        add(('edition 3 GUARD: <root>/binance-futures a link to the Tardis folder (one folder) STOPS: every original still there',
             _stops(lambda: roll('20250919', ta, r2b, ro, F, win)) and all(os.path.isfile(os.path.join(TF, nm)) for nm in dels)))
        r19, m19, l19 = roll('20250919', ta, root, ro, F, win)
        h19 = os.listdir(BF)
        add(('edition 2 (B2): roll 19 Sep (the week of 15 Sep adds ASTER, onboard 19 Sep): ASTER\'s files from 19 Sep; the source\'s '
             'ASTERUSDT of 16 to 18 Sep (another coin\'s, planted) NOT copied and not named missing (BEFORE ONBOARD); what left the window deleted (%d), '
             'nothing moved' % l19['deleted'],
             'trades_ASTERUSDT_2025-09-19.csv.gz' in h19 and not any('ASTERUSDT_2025-09-1' + x in y for x in '678' for y in h19) and not any('ASTERUSDT' in x for x in m19)
             and l19['deleted'] > 0 and l19['moved'] == 0))
        p = os.path.join(BF, 'trades_BTCUSDT_2025-09-19.csv.gz'); os.utime(p, ns=(1, 1))
        add(('check 19 Sep: a file\'s mtime changed: FAIL', check('20250919', root, ro, F, win) == 2))
        os.utime(p, ns=(10 ** 18, [r for r in r19 if r[1] == os.path.basename(p)][0][3]))
        add(('check 19 Sep with the mtime put back: PASS', check('20250919', root, ro, F, win) == 0))
        cp = os.path.join(BF, 'book_ticker_BTCUSDT_2025-09-19.csv.gz'); x = open(cp, 'rb').read(); os.rename(cp, cp + '.aside')
        add(('check 19 Sep with a MANIFEST file moved aside: FAIL', check('20250919', root, ro, F, win) == 2))
        os.rename(cp + '.aside', cp)
        add(('check 10 Sep with a wrong first day (1 Sep): the absent 8 and 9 Sep groups FAIL (never absent by silence)',
             check('20250910', root, ro, '20250901', win) == 2))
        open(os.path.join(ro, 'ROSTER_20250929.csv'), 'w').write(hdr + '1,BTC,BTCUSDT,b,B,1,s,1,\n')
        add(('edition 2 (B2): a roster row without an onboard date STOPS', _stops(lambda: roll('20250929', ta, root, ro, F, win))))
        os.rename(os.path.join(ro, 'ROSTER_20250929.csv'), os.path.join(t, 'ROSTER_20250929.csv.aside'))
        try:
            roll('20250922', ta, root, ro, F, win); add(('no roster of D\'s week STOPS', False))
        except Stop as e:
            add(('no roster of D\'s week STOPS', 'ROSTER_20250922' in str(e)))
        os.chmod(TF, stat.S_IRWXU)
        q = os.path.join(BF, 'trades_BTCUSDT_2025-09-19.csv.gz'); os.chmod(q, 0o644); open(q, 'ab').write(b'x')
        try:
            roll('20250919', ta, root, ro, F, win); add(('a file there of another size STOPS (never written over)', False))
        except Stop as e:
            add(('a file there of another size STOPS (never written over)', 'is there and is not' in str(e)))
        # EDITION 4 (K): the days ahead keep their files; (L) one writer at a time
        def ahead_copy(Dn, rt):                                                                  # as the one command's preparation copies Dn's window
            gn = groups(Dn, win); c = 0
            for v, nm, g, kind in names(gn, symbols(Dn, ro, gn)):
                try:
                    st = os.stat(os.path.join(ta, v, nm))
                except FileNotFoundError:
                    continue
                c += copy_locked(os.path.join(ta, v, nm), os.path.join(rt, v, nm), st, rt)
            return c
        A18 = 'book_ticker_BTCUSDT_2025-09-18.csv.gz'                                           # 17 Sep's D+1: in no window of 16 Sep
        k4, k3 = os.path.join(t, 'y4', 'build_raw'), os.path.join(t, 'y3', 'build_raw')
        with contextlib.redirect_stdout(io.StringIO()):
            for rt in (k4, k3):
                roll('20250915', ta, rt, ro, F, win)
        c4 = ahead_copy('20250917', k4); c3 = ahead_copy('20250917', k3)
        buf4 = io.StringIO()
        with contextlib.redirect_stdout(buf4):
            r4, m4, l4 = roll('20250916', ta, k4, ro, F, win, keep_to='20250917')
        with contextlib.redirect_stdout(io.StringIO()):
            r3, m3, l3 = roll('20250916', ta, k3, ro, F, win)
        add(('edition 4 (K): roll 16 Sep with --keep-to 17 Sep after the preparation of 17 Sep copied its window (%d files): 17 Sep\'s files KEPT '
             '(%d counted, 18 Sep\'s book ticker there), nothing deleted that 17 Sep reads; the same roll without --keep-to (edition 3) deletes them (%d)' % (c4, l4['kept_ahead'], l3['deleted']),
             c4 > 0 and c4 == c3 and os.path.isfile(os.path.join(k4, 'binance-futures', A18)) and not os.path.lexists(os.path.join(k3, 'binance-futures', A18))
             and l4['kept_ahead'] > 0 and l3['deleted'] > l4['deleted'] and 'KEPT FOR THE DAYS AHEAD (to 20250917): %d' % l4['kept_ahead'] in buf4.getvalue()
             and sorted(x[1] for x in r4) == sorted(x[1] for x in r3)))
        add(('edition 4 (K): --keep-to more than 7 days ahead, or not a day, STOPS before anything',
             _stops(lambda: roll('20250916', ta, k4, ro, F, win, keep_to='20250924')) and _stops(lambda: roll('20250916', ta, k4, ro, F, win, keep_to='2025917'))))
        import time as _t4
        ev, got = threading.Event(), []
        def holder():
            with rawlock(k4):
                ev.set(); _t4.sleep(1.5); got.append(('released', _t4.time()))
        th = threading.Thread(target=holder); th.start(); ev.wait()
        n19 = 'trades_BTCUSDT_2025-09-20.csv.gz'; s19 = os.stat(os.path.join(TF, n19))
        t0 = _t4.time(); copy_locked(os.path.join(TF, n19), os.path.join(k4, 'binance-futures', n19), s19, k4); t1 = _t4.time(); th.join()
        add(('edition 4 (L): a preparation copy waits while the roll holds the lock (%.1f s), then copies' % (t1 - t0),
             t1 - t0 >= 1.2 and got and t1 >= got[0][1] - 0.05 and os.path.isfile(os.path.join(k4, 'binance-futures', n19))))
        n21 = 'trades_BTCUSDT_2025-09-21.csv.gz'; s21 = os.stat(os.path.join(TF, n21)); res, errs = [], []
        def two():
            try:
                res.append(copy_locked(os.path.join(TF, n21), os.path.join(k4, 'binance-futures', n21), s21, k4))
            except Exception as e:
                errs.append(repr(e))
        ths = [threading.Thread(target=two) for _ in range(4)]
        [x.start() for x in ths]; [x.join() for x in ths]
        add(('edition 4 (L): four threads of one process copy one file at once: no error, one copy (%s), no .part left' % res,
             not errs and sorted(res) == [0, 0, 0, 1] and not any('.part' in x for x in os.listdir(os.path.join(k4, 'binance-futures')))))
        os.environ.pop('RRY_WINDOWS_TEST', None)
        for v in VENUES:
            os.chmod(os.path.join(ta, v), stat.S_IRWXU)
        src = open(os.path.abspath(__file__)).read()
        for i, (what, edits) in enumerate(PLANTS):                                              # edition 3 (B6): planted copies must FAIL a unit
            pl = os.path.join(t, 'planted%d' % i); os.makedirs(pl); s2 = src; applied = True
            for a, b in edits:
                applied = applied and s2.count(a) == 1; s2 = s2.replace(a, b)
            open(os.path.join(pl, os.path.basename(__file__)), 'w').write(s2)
            r = subprocess.run([sys.executable, '-B', os.path.join(pl, os.path.basename(__file__)), '--selftest'], capture_output=True, text=True,
                               env=dict(os.environ, RRY_PLANTED='1'), timeout=600)
            nf = sum(1 for l in r.stdout.splitlines() if l.startswith('FAIL edition 3 (B6)'))
            add(('edition 3 (B6): a planted copy, %s: %d units FAIL (rc %d)' % (what, nf, r.returncode), applied and r.returncode == 1 and nf >= 2))
    selftest_v5(add)
    selftest_v6b(add)
    print('UNITS raw_roll_year_v5: %d PASS / %d FAIL' % (sum(1 for _, v in ok if v), sum(1 for _, v in ok if not v)))
    return 0 if all(v for _, v in ok) else 1



def selftest_v6b(add):
    """edition 6b (LAYERS 6 Nov 2026), the test first: a coin the owner dropped (in the roster of the week of 27 Oct, not in the
    roster of the week of 3 Nov: on OP and BONK, "Drop them then. Stop recording them.") is named only on the days
    the weeks whose roster holds it; on the days of a week whose roster drops it no file is named, so the check passes without them
    (20261105 stopped at RAWCHECK on OPUSDT and 1000BONKUSDT of 3 to 5 Nov: the window's union of rosters named them)"""
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        os.environ['RRY_WINDOWS_TEST'] = '1'
        wp = os.path.join(t, 'W.tsv')
        open(wp, 'w').write('venue\tstream\theld_back\theld_ahead\n' + ''.join('binance-futures\t%s\t6\t0\n' % s for s in STREAMS))
        win = windows(wp)
        ta = os.path.join(t, 'tardis'); root = os.path.join(t, 'year', 'build_raw'); ro = os.path.join(t, 'roster')
        for v in VENUES:
            os.makedirs(os.path.join(ta, v))
        os.makedirs(ro)
        hdr = '# planted\nrank,coin,binance_symbol,cg_id,name,market_cap_usd,cap_stamp,vol_rank_prev_week,onboard_date\n'
        open(os.path.join(ro, 'ROSTER_20261026.csv'), 'w').write(hdr + '1,BTC,BTCUSDT,b,B,1,s,1,2019-09-08\n2,OP,OPUSDT,o,O,1,s,2,2022-06-01\n')
        open(os.path.join(ro, 'ROSTER_20261102.csv'), 'w').write(hdr + '1,BTC,BTCUSDT,b,B,1,s,1,2019-09-08\n')
        D = '20261105'; gs = groups(D, win)
        nm = [(n, g[2]) for v, n, g, k in names(gs, symbols(D, ro, gs)) if k == 'coin']
        op = sorted(set(d for n, d in nm if '_OPUSDT_' in n))
        add(('edition 6b: OP named only on the days of the week whose roster holds it (30 Oct to 1 Nov), never 2 to 5 Nov: %s' % ' '.join(op),
             op == ['20261030', '20261031', '20261101'] and all(any('_BTCUSDT_' in n and d == x for n, d in nm) for x in [day(D, -k) for k in range(7)])))
        for d in [day(D, -k) for k in range(7)]:
            for s in STREAMS:
                for sym in ('BTCUSDT',) + (('OPUSDT',) if d < '20261102' else ()):
                    p = os.path.join(ta, 'binance-futures', '%s_%s_%s.csv.gz' % (s, sym, dash(d)))
                    open(p, 'wb').write(gzip.compress(('%s %s\n' % (sym, d)).encode(), mtime=0))
        rows, miss, lv = roll(D, ta, root, ro, '20250910', win)
        add(('edition 6b: roll 5 Nov names no OP file of 2 to 5 Nov missing (%d missing)' % len(miss), miss == []))
        add(('edition 6b: check 5 Nov PASSES with no gaps file (OP of 2 to 5 Nov not asked for)', check(D, root, ro, '20250910', win) == 0))
        os.unlink(os.path.join(root, 'binance-futures', 'trades_OPUSDT_2026-10-31.csv.gz'))
        add(('edition 6b: a file of a day whose roster holds OP still FAILS the check when it is missing', check(D, root, ro, '20250910', win) == 2))


def selftest_v5(add):
    """edition 5 (M), the tests first (EDGE1 23:28:53Z): a listed bad file passes as missing, an unlisted bad file still FAILS, a good file is
    untouched; a copy of a listed file already in the root leaves MOVED; a listed file whose source changed STOPS; a listed coin file is
    not an absent coin file"""
    import io, tempfile, contextlib
    global _BAD
    with tempfile.TemporaryDirectory() as t:
        os.environ['RRY_WINDOWS_TEST'] = '1'
        wp = os.path.join(t, 'W.tsv')
        open(wp, 'w').write('venue\tstream\theld_back\theld_ahead\n' + ''.join('binance-futures\t%s\t0\t0\n' % s for s in STREAMS)
                            + 'hyperliquid\tderivative_ticker\t1\t0\n')
        win = windows(wp)
        ta = os.path.join(t, 'tardis'); root = os.path.join(t, 'y', 'build_raw'); ro = os.path.join(t, 'roster')
        for v in VENUES:
            os.makedirs(os.path.join(ta, v))
        os.makedirs(ro)
        open(os.path.join(ro, 'ROSTER_20260622.csv'), 'w').write('rank,coin,binance_symbol,onboard_date\n1,BTC,BTCUSDT,2019-09-08\n2,FIL,FILUSDT,2019-09-08\n')
        D = '20260624'
        for d in ('20260623', '20260624'):
            for s in STREAMS:
                for sym in ('BTCUSDT', 'FILUSDT'):
                    p = os.path.join(ta, 'binance-futures', '%s_%s_%s.csv.gz' % (s, sym, dash(d)))
                    open(p, 'wb').write(gzip.compress(('%s %s\n' % (s, sym)).encode(), mtime=0))
            for hn in ('BTC', 'FIL'):
                open(os.path.join(ta, 'hyperliquid', 'derivative_ticker_%s_%s.csv.gz' % (hn, dash(d))), 'wb').write(gzip.compress(b'hl', mtime=0))
        zero = os.path.join(ta, 'hyperliquid', 'derivative_ticker_FIL_2026-06-24.csv.gz'); open(zero, 'wb').write(b'\0' * 64 + b'x' * 64)
        zb = open(zero, 'rb').read()
        lst = os.path.join(t, 'BAD.tsv')
        open(lst, 'w').write('name\tsize\tsha16\twhy\twho\nhyperliquid/derivative_ticker_FIL_2026-06-24.csv.gz\t%d\t%s\tzero head\tunits\n'
                             % (len(zb), hashlib.sha256(zb).hexdigest()[:16]))

        def run(f):
            o = io.StringIO()
            with contextlib.redirect_stdout(o):
                try:
                    r = f()
                except Stop as e:
                    print('STOP: %s' % e); r = 'stop'
            return r, o.getvalue()
        os.environ.pop('RRY_BAD_TEST', None); _BAD = None
        _, o1 = run(lambda: roll(D, ta, root, ro, '20260601', win=win))
        r1, c1 = run(lambda: check(D, root, ro, '20260601', win=win))
        add(('edition 5 (M): an UNLISTED bad file (FIL hyperliquid 24 Jun, zero head) is copied and the check FAILS on it (not gzip)',
             r1 == 2 and 'not gzip' in c1 and 'derivative_ticker_FIL_2026-06-24' in c1 and 'BAD RAW (listed, BAD_RAW_V1 %s, not named): 0' % BAD_SHA16 in o1))
        os.environ['RRY_BAD_TEST'] = lst; _BAD = None
        _, o2 = run(lambda: roll(D, ta, root, ro, '20260601', win=win))
        r2, c2 = run(lambda: check(D, root, ro, '20260601', win=win))
        out = os.path.join(root + '_out', D, 'hyperliquid', 'derivative_ticker_FIL_2026-06-24.csv.gz')
        man = open(os.path.join(root, 'MANIFEST_%s.tsv' % D)).read()
        add(('edition 5 (M): the same file LISTED: the roll does not name it, its copy already in the root leaves MOVED (not deleted) and named, '
             'the check PASSES with it missing and says so',
             r2 == 0 and 'BAD RAW (listed, not named): 1 (hyperliquid/derivative_ticker_FIL_2026-06-24.csv.gz)' in c2
             and 'derivative_ticker_FIL_2026-06-24' not in man and os.path.isfile(out) and open(out, 'rb').read() == zb
             and 'a listed bad raw file' in o2 and 'BAD RAW (listed, BAD_RAW_V1 %s, not named): 1 (hyperliquid/derivative_ticker_FIL_2026-06-24.csv.gz)' % BAD_SHA16 in o2
             and not os.path.exists(os.path.join(root, 'hyperliquid', 'derivative_ticker_FIL_2026-06-24.csv.gz'))))
        good = os.path.join(root, 'hyperliquid', 'derivative_ticker_BTC_2026-06-24.csv.gz')
        add(('edition 5 (M): a good file beside it is untouched (copied, in the MANIFEST, the bytes of its source)',
             os.path.isfile(good) and open(good, 'rb').read() == open(os.path.join(ta, 'hyperliquid', 'derivative_ticker_BTC_2026-06-24.csv.gz'), 'rb').read()
             and 'derivative_ticker_BTC_2026-06-24' in man and 'derivative_ticker_FIL_2026-06-23' in man))
        cz = os.path.join(ta, 'binance-futures', 'quotes_FILUSDT_2026-06-24.csv.gz'); cb = open(cz, 'rb').read(); open(cz, 'wb').write(b'\0' * 32)
        open(lst, 'a').write('binance-futures/quotes_FILUSDT_2026-06-24.csv.gz\t32\t%s\tzero\tunits\n' % hashlib.sha256(b'\0' * 32).hexdigest()[:16]); _BAD = None
        os.remove(os.path.join(root, 'binance-futures', 'quotes_FILUSDT_2026-06-24.csv.gz'))
        _, o3 = run(lambda: roll(D, ta, root, ro, '20260601', win=win))
        r3, c3 = run(lambda: check(D, root, ro, '20260601', win=win))
        add(('edition 5 (M): a LISTED coin file (binance quotes FILUSDT 24 Jun) is not an absent coin file: the check PASSES, the group keeps its BTC file',
             r3 == 0 and 'quotes_FILUSDT_2026-06-24' in c3 and 'BAD RAW (listed, not named): 2' in c3))
        open(zero, 'wb').write(b'\0' * 65 + b'x' * 63); _BAD = None
        r4, o4 = run(lambda: roll(D, ta, root, ro, '20260601', win=win))
        add(('edition 5 (M): a listed file whose source is now other bytes STOPS the roll (the list is stale)', r4 == 'stop' and 'the list is stale' in o4))
        open(zero, 'wb').write(zb); open(cz, 'wb').write(cb); _BAD = None
        os.environ['RRY_BAD_TEST'] = lst + '.none'
        r5, o5 = run(lambda: bad_list())
        add(('edition 5 (M): a missing list file in the units is an error, not an empty list', r5 == 'stop' or 'Traceback' in o5 or r5 is None))
        os.environ.pop('RRY_BAD_TEST', None); _BAD = None


def _stops(f):
    try:
        f(); return False
    except Stop:
        return True


def main(a):
    if a[:1] == ['--selftest']:
        return selftest()
    if len(a) < 2 or a[0] not in ('roll', 'check'):
        print(__doc__); return 1
    g = lambda k: a[a.index(k) + 1] if k in a else None
    D, first = a[1], g('--first-day')
    if not (len(D) == 8 and D.isdigit()) or not first or not (len(first) == 8 and first.isdigit()) or not g('--root') or not g('--rosters'):
        print(__doc__); return 1
    try:
        if a[0] == 'roll':
            if not g('--tardis'):
                print(__doc__); return 1
            roll(D, g('--tardis'), g('--root'), g('--rosters'), first, keep_to=g('--keep-to'))   # edition 4 (K)
            return 0
        return check(D, g('--root'), g('--rosters'), first, gaps=g('--gaps'))
    except Stop as e:
        print('STOP: %s' % e, flush=True); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
