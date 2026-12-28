#!/usr/bin/env python3
"""addon_raw_v1.py (EDGE1, edition 1, 18 Oct 2026; MX6 part 1; DRAFT for EDGE2's review; machinery: the owner's go for runs).
THE ADD-ON'S RAW DATA FLOW (the owner 21:4x Berlin: 'moving 3 days of data to the WDBLACK drive ... we use it and then ... delete ... all in
parallel'). The year's raw roll (team/LAYERS/scripts/raw_v1/raw_roll_year_v5.py 93700ef3d84a9ae4) is reused, never edited: its names()
(the exact file names of a day from the rosters, the onboard guard, the bad raw list), symbols(), copy_locked() (one writer at a time by
its RAWROLL.lock, '.part' then rename, the source's mtime) and why_kept() (edition 3's rule B6: a copy leaves by deletion only when its
original is there with the same size and mtime and is not the copy's own inode). The add-on needs D's files only (its CARRY replaces D-1's
raw: ADDON_ARCHITECTURE_V4 section 4), so its window is (stream, D) for the streams its producers name, in its OWN root (never the year's):
  prepare(D, streams, tardis, root, rosters) -> dict(files, bytes, copied, kept, absent, seconds): every named file of D copied into
      <root>/<venue>/ (one already there of the same size is kept; another size STOPS, as the year's roll)
  release(D, streams, tardis, root, rosters) -> dict(deleted, moved, bytes): each copy of D leaves: deleted under rule B6, else MOVED to
      <root>_out/<D>/<venue>/ and named (a sole copy is never deleted); a file another prepared day still names is kept
  STREAM_VENUE maps the readers' streams to the archive: book_ticker, trades, book_snapshot_25, liquidations, derivative_ticker
      (binance-futures) and hl_derivative_ticker (hyperliquid derivative_ticker). aggTrades, Binance metrics and DVOL are not in the
      Tardis archive: they are read from the Expansion by exact path (aggTrades split once per coin-month by its reader)."""
import importlib.util, os, time

RAW_ROLL = os.environ.get('ADDON_RAW_ROLL', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/scripts/raw_v1/raw_roll_year_v5.py')
RAW_ROLL_SHA16 = '93700ef3d84a9ae4'
STREAM_VENUE = {'book_ticker': ('binance-futures', 'book_ticker'), 'trades': ('binance-futures', 'trades'),
                'book_snapshot_25': ('binance-futures', 'book_snapshot_25'), 'liquidations': ('binance-futures', 'liquidations'),
                'derivative_ticker': ('binance-futures', 'derivative_ticker'), 'hl_derivative_ticker': ('hyperliquid', 'derivative_ticker')}


class Stop(Exception):
    pass


_RR = None


def rr(path=None, want=RAW_ROLL_SHA16):
    """the year's raw roll module, loaded once by its path; its sha16 checked (an edited roll STOPS)"""
    global _RR
    if _RR is None:
        import hashlib
        p = path or RAW_ROLL
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
        if want and h != want:
            raise Stop('%s is %s, not the pinned raw roll %s' % (p, h, want))
        sp = importlib.util.spec_from_file_location('_raw_roll_for_addon', p)
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        _RR = m
    return _RR


def groups_of(D, streams):
    out = set()
    for s in streams:
        if s in STREAM_VENUE:
            v, st = STREAM_VENUE[s]
            out.add((v, st, D))
    return sorted(out)


def named(D, streams, rosters, coins=None, symbols=None):
    """the exact files of D for the streams; symbols (the Binance symbols of the run's coins, from the roster: SHIB is 1000SHIBUSDT)
    keeps only theirs (edit 2, RUN2 J16135: a filter on coins by name dropped SHIB, PEPE, BONK, whose symbols start 1000); coins alone
    (tests) keeps a symbol whose base, with a leading 1000 taken off, is a coin"""
    R = rr()
    gs = groups_of(D, streams)
    if not gs:
        return []
    syms = R.symbols(D, rosters, gs)
    if symbols:
        want = set(symbols)
        syms = {k: v for k, v in syms.items() if k in want}
    elif coins:
        syms = {k: v for k, v in syms.items() if k[:-4] in coins or (k.startswith('1000') and k[4:-4] in coins)}
    return list(R.names(gs, syms))


def prepare(D, streams, tardis, root, rosters, coins=None, symbols=None):
    R = rr()
    t0 = time.time()
    R.guards(tardis, root)                                  # the year's guards: the archive mounted, the two roots apart
    out = dict(files=0, bytes=0, copied=0, kept=0, absent=[], seconds=0.0)
    for v, name, g, kind in named(D, streams, rosters, coins, symbols):
        src = os.path.join(tardis, v, name)
        try:
            st = os.stat(src)
        except FileNotFoundError:
            if kind == 'coin':
                out['absent'].append('%s/%s' % (v, name))
            continue
        dst = os.path.join(root, v, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst):
            if os.path.getsize(dst) != st.st_size:
                raise Stop('%s is there with another size than its original: the roll stops' % dst)
            out['kept'] += 1
        else:
            R.copy_locked(src, dst, st, root)
            out['copied'] += 1
        out['files'] += 1; out['bytes'] += st.st_size
    out['seconds'] = round(time.time() - t0, 3)
    return out


def release(D, streams, tardis, root, rosters, still_needed=frozenset(), coins=None, symbols=None):
    """D's copies leave the WDBLACK: deleted under rule B6 (the original there, same size and mtime, not the same inode), else moved"""
    R = rr()
    R.guards(tardis, root)                                  # EDGE2 ONECMD O3: the archive mounted, the two roots apart, as prepare
    out = dict(deleted=0, moved=[], bytes=0)
    for v, name, g, kind in named(D, streams, rosters, coins, symbols):
        if (v, name) in still_needed:
            continue
        dst = os.path.join(root, v, name)
        if not os.path.isfile(dst) or os.path.islink(dst):
            continue
        st = os.lstat(dst)
        why = R.why_kept(tardis, v, name, st)
        if why is None:
            os.unlink(dst)                                 # rule B6 (the owner's yes, ARCH B6): a copy whose original is there
            out['deleted'] += 1; out['bytes'] += st.st_size
        else:
            mv = os.path.join(root + '_out', D, v)
            os.makedirs(mv, exist_ok=True)
            tgt = os.path.join(mv, name)
            if os.path.exists(tgt):
                raise Stop('%s exists: never moved over' % tgt)
            os.rename(dst, tgt)
            out['moved'].append('%s/%s: %s' % (v, name, why))
    return out
