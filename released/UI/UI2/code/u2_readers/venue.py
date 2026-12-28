#!/usr/bin/env python3
"""u2_readers/venue.py -- UI2's reader of the venue archive (UI2 V2.11; refactor R3, 31 Oct 2026; ARCHITECTURE_UI2_V3 layer L2).

THE VENUE CANDLES: the 1-minute klines of the venue archive (ARCHIVE_CANDIDATES, setting VOLAT_ARCHIVE first), a SECOND tape
drawn behind the Day chart only when asked (candles=1; u2_lab3day).

Every function here was moved WHOLE from code/u2_read.py (V2.10, RELEASE_UI2_V2_10 5c01af84e2399852); no line of a body changed.
READ-ONLY. PAPER F258."""
import csv
import io
import os
import zipfile
from u2_readers.common import absent, wrap
from u2_readers.legacy import fold, word_for_missing


ARCHIVE_CANDIDATES = (os.environ.get('VOLAT_ARCHIVE'),
                      os.path.expanduser('~/mnt/Expansion/volat_archive'),
                      '/Volumes/Expansion/volat_archive',
                      '/Volumes/Seagate Backup Plus Drive/volat_archive')


def archive_root():
    for c in ARCHIVE_CANDIDATES:
        if c and os.path.isdir(c):
            return c
    return None


def klines(coin, day):
    """One coin, one day, 1440 1m bars from the venue tape. Unplugged drive = ABSENT in
    plain words (amendment A4), never an exception."""
    root = archive_root()
    if not root:
        return absent('ABSENT', 'the kline archive drive (Expansion) is not reachable '
                                'from this machine -- plug it in and reload', 'live_klines_1m/')
    rel = 'live_klines_1m/%sUSDT-1m-%s-%s-%s.zip' % (coin, day[:4], day[4:6], day[6:])
    zp = os.path.join(root, rel)
    if not os.path.exists(zp):
        return absent(word_for_missing(None, day), 'no tape for %s on %s' % (coin, day), rel)
    z = zipfile.ZipFile(zp)
    rd = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0])))
    next(rd)
    bars = [{'m': i, 'o': float(r[1]), 'h': float(r[2]), 'l': float(r[3]),
             'c': float(r[4]), 'v': float(r[5])} for i, r in enumerate(rd)]
    return {'coin': coin, 'day': day, 'bars': bars, 'read_from': rel}


def venue_candles(day, coin, mids=None):
    """One coin's 1-minute OHLC from the venue archive, plus the two-tape disagreement
    census against the store of record's minute series (pass its mids to get it)."""
    k = klines(coin, day)
    if isinstance(k, dict) and 'word' in k:
        return k                                        # ABSENT: drive unplugged, or no tape
    if not isinstance(k, dict) or 'bars' not in k:
        return absent('BREAK', 'the archive reader returned no bars for %s on %s'
                      % (coin, day), 'live_klines_1m/')
    rel = k['read_from']
    # 'v' is the payload law's wrapper key and the archive calls volume 'v'; it travels as
    # 'vol' so every bar does not read as a malformed wrapped value (the UIM3 collision).
    bars = [{'m': b['m'], 'o': b['o'], 'h': b['h'], 'l': b['l'], 'c': b['c'], 'vol': b['v']}
            for b in k['bars']]
    out = {
        'coin': wrap(k['coin'], rel),
        'day': wrap(k['day'], rel),
        'bars': wrap(bars, rel),
        'read_from': rel,
        'n_bars': fold(bars, 'm', 'count', rel, 'the venue archive zip for this coin/day'),
        'source_word': 'VENUE ARCHIVE',
        'not_a_declared_store': (
            'This is a DISPLAY store, not a declared one. It is read through the archive '
            'reader (owner amendment A4) and is addressed by path, not through the '
            'resolver. No row was added to the store-homes register for it -- that is the '
            'judge\'s through the F6923 generator. The design\'s OHLC wiring step (section '
            '4) is NOT closed by this sitting and stays owed.'),
        'two_tapes': (
            'two sources, two tapes -- the line is the store of record; the bars are the '
            'venue archive'),
        # AMENDED 20260821 (candles of 1m, 5m, 15m and
        # 1h). THE SENTENCE THIS REPLACED PROMISED SOMETHING THE FACE NO LONGER DOES,
        # and a store that describes itself wrongly is the F6329 defect in words. What
        # this store ships is unchanged -- one row per minute, as-is. What the FACE may
        # now do with those rows is stated here so the promise and the picture agree.
        'grain_rule': (
            'THIS STORE SHIPS ONE ROW PER MINUTE, PLACED AS-IS -- that has not changed. '
            'At the face, a coarser grain (5m/15m/1h/4h) may group those rows into one '
            'body, and the four numbers it prints are SELECTED, never computed: open = '
            'FIRST stored open, high = MAX stored high, low = MIN stored low, close = '
            'LAST stored close. All four are in the counting carve-out\'s permitted fold '
            'list (first|last|max|min|sum|count, F7058 R6) and every value drawn is a '
            'value on disk -- nothing is averaged, divided, interpolated or filled, so no '
            'number is minted. TWO GUARDS RIDE WITH IT, because the old refusal was right '
            'that a fat candle must not hide a dark minute: a bucket holding NO stored row '
            'is not drawn at any grain, and a bucket holding only some of its minutes is '
            'drawn dashed and declares its own row count. Grain 1 is the identity.'),
        'grain_law_note': (
            'THE SEAT IS CROSSING A LANDED RULING ON THE OWNER\'S WORD AND SAYS SO HERE. '
            'The superseded sentence read: "Nothing here groups minutes into a fatter '
            'candle: that would be re-bucketing, which the counting carve-out bans (F7058 '
            'R6)." The owner ordered the grains on 20260821. The judge owes this a row: '
            'either R6\'s ban on re-bucketing does not reach a fold built only from '
            'first/max/min/last over stored rows, or it does and the owner has overruled '
            'it. Until that row lands, the face draws the grains and this store says '
            'exactly what they are.'),
    }
    if mids is None:
        out['disagreement'] = absent(
            'NOT_YET', 'no minute series was handed to this reader, so the two tapes were '
                       'not compared on this call', rel)
        return out

    # ── THE TWO-TAPE DISAGREEMENT CENSUS. Counting and set membership only.
    bar_minutes = set(b['m'] for b in bars)
    dark = [i for i, v in enumerate(mids) if v is None]
    lit = [i for i, v in enumerate(mids) if v is not None]
    bar_where_line_dark = sorted(m for m in dark if m in bar_minutes)
    line_lit_no_bar = sorted(m for m in lit if m not in bar_minutes)
    rows_dark = [{'m': m} for m in dark]
    rows_bwd = [{'m': m} for m in bar_where_line_dark]
    rows_lnb = [{'m': m} for m in line_lit_no_bar]
    out['disagreement'] = {
        'read_from': rel,
        'n_line_dark': fold(rows_dark, 'm', 'count', rel,
                            'the store of record\'s minute series'),
        'n_bar_where_line_dark': fold(rows_bwd, 'm', 'count', rel,
                                      'the minutes the line calls DARK'),
        'n_line_lit_no_bar': fold(rows_lnb, 'm', 'count', rel,
                                  'the minutes the line carries a row for'),
        'bar_where_line_dark': wrap(bar_where_line_dark, rel),
        'line_lit_no_bar': wrap(line_lit_no_bar, rel),
        'sentence': (
            'The two tapes are compared, never merged. A minute the line calls DARK where '
            'the venue HAS a bar is DRAWN and the disagreement is worn as a word: the bar '
            'is real in its own store and the line\'s gap is real in its own store, and '
            'neither is evidence about the other. A minute the line carries where the '
            'venue has no bar leaves the bar row absent -- never interpolated.'),
    }
    if bar_where_line_dark:
        # NOT 'word'/'why': those are the absence grammar and DISAGREE is not an absence.
        # Both tapes HAVE data here -- they simply do not agree about this minute.
        out['disagreement']['mark'] = 'DISAGREE'
        out['disagreement']['mark_why'] = (
            '%d minute(s) are DARK on the store of record and carry a bar in the venue '
            'archive: %s. Both are drawn; neither is filled in from the other.'
            % (len(bar_where_line_dark),
               ', '.join('m%d' % m for m in bar_where_line_dark[:12])
               + (' …' if len(bar_where_line_dark) > 12 else '')))
    return out
