"""feed_v16_refill (team/FEED, TEST build of FEED_SCOPE_ARCH_V1_6 d033fe8e s6 raw trade row, 3.4 FINAL_INPUTS trade_holes; 26 Oct 2026).

THE RAW TRADE REFILL (the next-day half of the REFILL lane). Holes come from the signed marks file (GAP rows of stream trade:
symbol, from_id, to_id). For each (symbol, day) the Binance daily file
  https://data.binance.vision/data/futures/um/daily/trades/<SYM>/<SYM>-trades-<YYYY-MM-DD>.zip  (+ .CHECKSUM, sha256)
is fetched once, its sha256 checked against the CHECKSUM, and read as a stream (never whole in memory); only rows whose id lies in an
open hole are kept. A hole seen in the first hour of a day may hold trades of the day before, so that file is read too.
Every kept row: the trade block's columns (exact decimals), E null and X null (the daily file has neither), src vision_refill,
no receive time of ours, feed_known_ns = the time the file was checked. Rows go to hour=<HH>.refill parts by trade time (the writer is
injected: pyarrow on the Mac). Ids still missing after the files are read are UNFILLABLE vision_missing; a file not published by the
deadline is vision_late (feed_v16_final applies the deadline). A refill never rewrites a sealed file. Nothing here runs before sign-off."""
import bisect, csv, hashlib, io, os, time, urllib.request, zipfile

VISION = 'https://data.binance.vision/data/futures/um/daily/trades/%s/%s-trades-%s.zip'
FIRST_HOUR_NS = 3600 * 10**9


def dec(text):
    """the exchange decimal text -> (mantissa, exponent), same rule as the signed feed_v2_blocks.dec (tests tie them on the Mac)."""
    s = text.strip(); neg = s.startswith('-')
    if neg or s.startswith('+'): s = s[1:]
    if not s or s.count('.') > 1 or not s.replace('.', '').isdigit(): raise ValueError('not a plain decimal: %r' % text)
    whole, _, frac = s.partition('.'); m = int((whole or '0') + frac)
    return (-m if neg else m), -len(frac)


def trade_holes(marks_paths):
    """GAP rows of stream trade from the marks files -> {symbol: [(from_id, to_id, seen_ns)]} sorted, overlaps kept as given."""
    out = {}
    for p in marks_paths:
        try: lines = open(p).read().split('\n')
        except OSError: continue
        for l in lines[1:]:
            f = l.split('\t')
            if len(f) < 6 or f[1] != 'GAP' or f[2] != 'trade': continue
            out.setdefault(f[3], []).append((int(f[4]), int(f[5]), int(f[0])))
    for v in out.values(): v.sort()
    return out


def days_for(holes_of_symbol, day_start_ns):
    """the daily files to read for one symbol: the marks day, plus the day before when a hole was seen in the first hour."""
    days = {time.strftime('%Y-%m-%d', time.gmtime(day_start_ns // 10**9))}
    if any(seen - day_start_ns < FIRST_HOUR_NS for _, _, seen in holes_of_symbol):
        days.add(time.strftime('%Y-%m-%d', time.gmtime(day_start_ns // 10**9 - 86400)))
    return sorted(days)


class Ranges(object):
    """sorted non-overlapping id ranges with fast membership; tracks which ids were found."""
    def __init__(self, holes):
        merged = []
        for a, b, _ in sorted(holes):
            if merged and a <= merged[-1][1] + 1: merged[-1][1] = max(merged[-1][1], b)
            else: merged.append([a, b])
        self.r = merged; self.starts = [a for a, _ in merged]; self.found = set()

    def __contains__(self, i):
        k = bisect.bisect_right(self.starts, i) - 1
        return k >= 0 and i <= self.r[k][1]

    def missing(self):
        """the ids not found, as (from, to) runs."""
        out = []
        for a, b in self.r:
            start = None
            for i in range(a, b + 2):
                gone = i <= b and i not in self.found
                if gone and start is None: start = i
                elif not gone and start is not None: out.append((start, i - 1)); start = None
        return out


def fetch(symbol, day, cache_dir, opener=urllib.request.urlopen):
    """-> local path of the checked zip, or None when not published (HTTP 404). Raises on a checksum mismatch."""
    url = VISION % (symbol, symbol, day); p = os.path.join(cache_dir, os.path.basename(url))
    try:
        want = opener(url + '.CHECKSUM').read().decode().split()[0]
    except Exception as e:
        if getattr(e, 'code', None) == 404: return None
        raise
    if not os.path.exists(p):
        tmp = p + '.part'
        with opener(url) as r, open(tmp, 'wb') as f:
            while True:
                b = r.read(1 << 20)
                if not b: break
                f.write(b)
        os.replace(tmp, p)
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    if h.hexdigest() != want: raise IOError('vision checksum mismatch: %s' % p)
    return p


def rows_from_zip(path, symbol, ranges, known_ns):
    """stream the CSV inside the zip; yield trade rows whose id is in ranges (marks them found)."""
    with zipfile.ZipFile(path) as z:
        name = z.namelist()[0]
        with z.open(name) as raw:
            for f in csv.reader(io.TextIOWrapper(raw, 'ascii')):
                if not f or not f[0].isdigit(): continue                       # header line
                i = int(f[0])
                if i not in ranges: continue
                ranges.found.add(i)
                pm, pe = dec(f[1]); qm, qe = dec(f[2])
                yield {'symbol': symbol, 't': i, 'p_m': pm, 'p_e': pe, 'q_m': qm, 'q_e': qe, 'T': int(f[4]), 'E': None,
                       'm': f[5].strip().lower() == 'true', 'X': None, 'src': 'vision_refill', 'recv_wall_ns': None,
                       'feed_known_ns': known_ns}


def refill_day(holes_by_symbol, day_start_ns, cache_dir, write_part, opener=urllib.request.urlopen, clock_ns=time.time_ns):
    """one marks day, all symbols. write_part(hour_label, rows) REPLACES hour=<HH>.refill for that hour with all rows found so far, so a
    retry never doubles a row. -> {'rows', 'files', 'open': [(sym, from, to)] while a file is not published yet (retry; the deadline
    makes them vision_late), 'unfillable': [(sym, from, to, 'vision_missing')] once every file was read}."""
    by_hour = {}; files = []; open_ = []; unf = []
    for sym in sorted(holes_by_symbol):
        holes = holes_by_symbol[sym]; ranges = Ranges(holes); late = False
        for day in days_for(holes, day_start_ns):
            p = fetch(sym, day, cache_dir, opener)
            if p is None: late = True; continue
            known = clock_ns(); files.append(os.path.basename(p))
            for r in rows_from_zip(p, sym, ranges, known):
                by_hour.setdefault(time.strftime('%Y%m%d%H', time.gmtime(r['T'] // 1000)), []).append(r)
        for a, b in ranges.missing():
            (open_.append((sym, a, b)) if late else unf.append((sym, a, b, 'vision_missing')))
    n = 0
    for hh in sorted(by_hour):
        rows = sorted(by_hour[hh], key=lambda r: (r['symbol'], r['t'])); write_part(hh, rows); n += len(rows)
    return {'rows': n, 'files': files, 'open': open_, 'unfillable': unf}
