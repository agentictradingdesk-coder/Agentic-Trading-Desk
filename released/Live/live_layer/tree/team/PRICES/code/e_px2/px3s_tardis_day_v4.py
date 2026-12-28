"""PX3S v2 FROM TARDIS, ONE DAY, A PART OF THE ROSTER v4 (BED, 19 Oct 2026; tests test_px3s_tardis_day_v4.py first; EDGE2 deputy
13:15:26Z, TREE 12:52:00Z: the 5-minute law stands, so one day = N part jobs) = v3 8366af6b with ONE change: an optional 6th argument
PART 'k/N' (default '1/1'). '1/1' runs v3's code path unchanged (its receipt DAY_<D>.tsv, its run<k> files, its exits). With N > 1:
  the part's coins = the k-th of N contiguous slices of the roster in its order (slice size ceil(coins / N));
  its receipt receipts/parts/DAY_<D>_P<k>of<N>.tsv (run<r> for a second run of an INCOMPLETE part), v3's columns and last line;
  a part whose COMPLETE receipt exists, or a day whose DAY_<D>.tsv says COMPLETE: refused, exit 5, nothing touched;
  when every part of the day has a COMPLETE receipt, the part that sees it writes receipts/DAY_<D>.tsv (mode x, one writer wins):
  every coin row in roster order and the line 'COMPLETE <D> run=parts<N> <counts>' -- the day file the lab chain reads (TREE a878ef6c).
  A bad PART (not k/N with 1 <= k <= N): exit 2. The 6 Jul 2026 stop was never in this code (the job template's; the owner 09:41Z).
v3's text:
PX3S v2 FROM TARDIS, ONE DAY, EVERY ROSTER COIN v3 (BED, 16 Oct 2026; tests test_px3s_tardis_day_v3.py first) = v2 c6559ab9 with
ONE change: the builder is px3s_tardis_v3 (an amount-0 row DROPPED and COUNTED, never refused; jobs 13374, 13375, 13389: ZEC
trades_ZECUSDT_2025-10-15.csv.gz line 1520386). A coin with dropped rows stays CHECKED; its why names them:
'dropped <k> amount-0 row(s): <file> line <n> at <exchange time> id <id>, ...' (the first 5; every one in stdout as ZERO_AMOUNT lines; EDGE1 18:33:18Z YES). The receipt's columns are v2's (no new column).
v2's text:
PX3S v2 FROM TARDIS, ONE DAY, EVERY ROSTER COIN v2 (BED, 16 Oct 2026; tests test_px3s_tardis_day_v2.py first) = v1 16ddce60 with
TWO changes (job 13335, 10 Sep 2025: LIT's file of a day before its listing exists and is EMPTY; v1 called it REFUSED):
(1) an EMPTY file (no header, no row): before the coin's onboard_date NOT_LISTED, else EMPTY (a gap: INCOMPLETE).
(2) a second run of an INCOMPLETE day writes DAY_<D>_run<k>.tsv (k = 2, 3, ...): a coin's file built before is read back by the lab's
    reader and kept as it is (EXISTING, its sha16; never rewritten); a file that arrived since is built. A COMPLETE day: refused (exit 5).
v1's text:
PX3S v2 FROM TARDIS, ONE DAY, EVERY ROSTER COIN v1 (BED, 16 Oct 2026; EDGE1 15:04:18Z 'the per-day build scripts, one job per day,
from 10 Sep 2025 forward in date order, each day checked'; EDGE1 14:59:14Z D3: Tardis-made prices for every day, root
${HOME_DIR}/volat_store/prices_tardis; tests test_px3s_tardis_day_v1.py written first, red first).
For day D and each coin of the roster (ROSTER_20260112 f959720f: coin, binance_symbol, onboard_date), in the roster's order:
  file D present and D+1 present -> px3s_tardis_v2.build_day (bins_3s_v2 unchanged) -> read back by the lab's own reader
       lab/prices.read_px3s2 (every rule of the lab: header, finite, close > 0, hi and lo, bin ends rising on the 3 s grid, last trade in
       its bin, bin ends in (D, D+1]) -> CHECKED (or BADFILE, named)
  file D present, D+1 absent -> NOT_READY (D's late arrivals unknown; nothing written)
  file D absent: onboard_date after D -> NOT_LISTED; its name in the puller's no-such lists -> NOSUCH; else ABSENT (a gap)
  a bad row -> REFUSED, named (file and line); the other coins go on
Files by EXACT NAME only (never a listing). The receipt <out>/receipts/DAY_<D>.tsv is written LAST (mode x): one row a coin (coin, symbol,
status, rows, trades, out_of_order, repeated, conflicting, from_prev, from_next, gz sha16, text sha16, why) and the line COMPLETE (every
coin CHECKED, EXISTING, NOT_LISTED or NOSUCH) or INCOMPLETE. A day already receipted: refused, exit 5, nothing touched.
exit 0 COMPLETE; 3 INCOMPLETE (ABSENT or NOT_READY); 4 a REFUSED or BADFILE coin; 5 the day was done before.
THE GUARD is the job's (asked for D-1, D, D+1 before this runs).
python3 -B px3s_tardis_day_v4.py <tardis root (holds binance-futures/ and the no-such lists)> <out root> <roster.csv> <YYYYMMDD> <lab code dir> [k/N]"""
import csv
import datetime
import gzip
import hashlib
import os
import sys

import px3s_tardis_v3 as T2                                                # v3: amount-0 rows dropped, counted

T2.T1.FILE = 'trades_{symbol}_{date}.csv.gz'                            # ARCH 14:41:26Z: trades_<SYMBOL>_<YYYY-MM-DD>.csv.gz
COLS = ('coin', 'symbol', 'status', 'rows', 'trades', 'out_of_order', 'repeated', 'conflicting', 'from_prev', 'from_next', 'gz_sha16',
        'text_sha16', 'why')


def roster_rows(path):
    return [r for r in csv.DictReader(l for l in open(path) if not l.startswith('#')) if r.get('coin') and r.get('binance_symbol')]


def nosuch(root):
    s = set()
    for f in ('_nosuch_pull.txt', '_nosuch.txt'):
        p = os.path.join(root, f)
        if os.path.exists(p):
            s |= {l.strip() for l in open(p) if l.strip()}
    return s


def _empty(path):
    with gzip.open(path, 'rb') as f:
        return f.read(1) == b''


def _iso(t_us):
    """exchange time in us -> 2025-10-15T10:30:28.285000Z"""
    return datetime.datetime.fromtimestamp(t_us // 1_000_000, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S') + '.%06dZ' % (t_us % 1_000_000)


def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def main(root, out, roster, D, lab, part='1/1'):
    try:
        k, N = (int(x) for x in part.split('/'))
        assert 1 <= k <= N
    except Exception:
        print('BAD PART %r (want k/N, 1 <= k <= N)' % part); return 2
    sys.path.insert(0, lab)
    from lab import prices as LP                                          # the lab's own reader, as the lab reads the day
    rec_dir, px_dir = os.path.join(out, 'receipts'), os.path.join(out, 'px3s2')
    day_rec = os.path.join(rec_dir, 'DAY_%s.tsv' % D)
    if N > 1 and os.path.exists(day_rec) and open(day_rec).read().rstrip('\n').split('\n')[-1].startswith('COMPLETE'):
        print('DAY %s is COMPLETE (%s): refused, nothing touched' % (D, day_rec)); return 5
    base = day_rec if N == 1 else os.path.join(rec_dir, 'parts', 'DAY_%s_P%dof%d.tsv' % (D, k, N))
    run, rec = 1, base
    while os.path.exists(rec):
        last = open(rec).read().rstrip('\n').split('\n')[-1]
        if last.startswith('COMPLETE'):
            print('DAY %s part %s is COMPLETE (%s): refused, nothing touched' % (D, part, rec)); return 5
        run += 1; rec = base[:-4] + '_run%d.tsv' % run
    os.makedirs(os.path.dirname(rec), exist_ok=True); os.makedirs(px_dir, exist_ok=True)
    src = os.path.join(root, 'binance-futures')
    rows_all = roster_rows(roster)
    T2.use_roster({r['coin']: r['binance_symbol'] for r in rows_all})
    size = -(-len(rows_all) // N)
    rows_r = rows_all[(k - 1) * size:k * size]
    nos = nosuch(root)
    day_iso = '%s-%s-%s' % (D[:4], D[4:6], D[6:])
    lines, worst = [], 0
    for r in rows_r:
        c = r['coin']; row = dict(coin=c, symbol=r['binance_symbol'], status='', why='')
        name = T2.file_name(c, D)
        try:
            if not os.path.exists(os.path.join(src, name)):
                if (r.get('onboard_date') or '') > day_iso:
                    row['status'] = 'NOT_LISTED'
                elif 'binance-futures/' + name in nos:
                    row['status'] = 'NOSUCH'
                else:
                    row['status'] = 'ABSENT'; row['why'] = name
            elif os.path.exists(os.path.join(px_dir, 'PX3S2_%s_%s.tsv.gz' % (c, D))):
                path = os.path.join(px_dir, 'PX3S2_%s_%s.tsv.gz' % (c, D))      # built by an earlier run: read back, kept as it is
                raw = open(path, 'rb').read()
                row['gz_sha16'] = sha16(raw); row['text_sha16'] = sha16(gzip.decompress(raw))
                try:
                    row['rows'] = len(LP.read_px3s2(path, D)['te']); row['status'] = 'EXISTING'
                except Exception as e:
                    row['status'] = 'BADFILE'; row['why'] = str(e)[:200]
            elif _empty(os.path.join(src, name)):
                row['status'] = 'NOT_LISTED' if (r.get('onboard_date') or '') > day_iso else 'EMPTY'
                row['why'] = 'an empty file: ' + name
            else:
                b = T2.build_day(src, c, D, px_dir)
                row.update({k: b.get(k, '') for k in ('out_of_order', 'repeated', 'conflicting', 'from_prev', 'from_next')})
                if b['status'] == 'NOT_READY':
                    row['status'] = 'NOT_READY'; row['why'] = b['why']
                else:
                    raw = open(b['path'], 'rb').read()
                    row['gz_sha16'] = sha16(raw); row['text_sha16'] = sha16(gzip.decompress(raw))
                    row['rows'] = b['n_rows']; row['trades'] = b['n_trades']
                    for f_, n_, t_, i_ in b.get('zero_lines', []):            # every dropped row named in the job's day.out
                        print('ZERO_AMOUNT\t%s\t%s\tline %d\t%s\tid %d' % (c, f_, n_, _iso(t_), i_), flush=True)
                    if b.get('zero_amount'):
                        row['why'] = 'dropped %d amount-0 row(s): %s' % (b['zero_amount'], ', '.join(
                            '%s line %d at %s id %d' % (f_, n_, _iso(t_), i_) for f_, n_, t_, i_ in b['zero_lines'][:5]))
                    try:
                        LP.read_px3s2(b['path'], D)
                        row['status'] = 'CHECKED' if b['status'] == 'BUILT' else b['status']
                    except Exception as e:                                # the lab's BadFile, named
                        row['status'] = 'BADFILE'; row['why'] = str(e)[:200]
        except (T2.BadRow, FileExistsError) as e:
            row['status'] = 'REFUSED'; row['why'] = str(e)[:200]
        T2._CACHE.clear()                                                 # a coin's 3 files are read once: hold none after it
        s = row['status']
        worst = max(worst, 4 if s in ('REFUSED', 'BADFILE', 'HILO_FAIL') else (3 if s in ('ABSENT', 'NOT_READY', 'EMPTY') else 0))
        lines.append('\t'.join(str(row.get(k, '')) for k in COLS))
        print('\t'.join('%s=%s' % (k, row.get(k, '')) for k in COLS), flush=True)
    done = 'COMPLETE' if worst == 0 else 'INCOMPLETE'
    counts = {}
    for l in lines:
        counts[l.split('\t')[2]] = counts.get(l.split('\t')[2], 0) + 1
    with open(rec, 'x') as f:
        f.write('\t'.join(COLS) + '\n' + ''.join(l + '\n' for l in lines))    # v4: a part with no coin has no blank line
        f.write('%s\t%s\trun=%d\t%s\n' % (done, D, run, ' '.join('%s=%d' % kv for kv in sorted(counts.items()))))
    print('%s %s part %s run %d %s' % (done, D, part, run, counts))
    if N > 1 and done == 'COMPLETE':
        join_day(rec_dir, D, N, [r['coin'] for r in rows_all])
    return worst


def part_complete(rec_dir, D, j, N):
    """the newest receipt of part j: its rows if it says COMPLETE, else None"""
    base = os.path.join(rec_dir, 'parts', 'DAY_%s_P%dof%d.tsv' % (D, j, N)); r, best = 1, None
    p = base
    while os.path.exists(p):
        best = p; r += 1; p = base[:-4] + '_run%d.tsv' % r
    if best is None:
        return None
    ls = open(best).read().rstrip('\n').split('\n')
    return ls[1:-1] if ls[-1].startswith('COMPLETE') else None


def join_day(rec_dir, D, N, order):
    """every part COMPLETE -> receipts/DAY_<D>.tsv in roster order, mode x (one writer wins)"""
    rows = {}
    for j in range(1, N + 1):
        got = part_complete(rec_dir, D, j, N)
        if got is None:
            print('DAY %s: part %d of %d not COMPLETE yet, no day file' % (D, j, N)); return False
        for l in got:
            rows[l.split('\t')[0]] = l
    lines = [rows[c] for c in order if c in rows]
    counts = {}
    for l in lines:
        counts[l.split('\t')[2]] = counts.get(l.split('\t')[2], 0) + 1
    try:
        with open(os.path.join(rec_dir, 'DAY_%s.tsv' % D), 'x') as f:
            f.write('\t'.join(COLS) + '\n' + ''.join(l + '\n' for l in lines))
            f.write('COMPLETE\t%s\trun=parts%d\t%s\n' % (D, N, ' '.join('%s=%d' % kv for kv in sorted(counts.items()))))
    except FileExistsError:
        print('DAY %s: day file written by another part' % D); return False
    print('DAY %s COMPLETE from %d parts: %d coins' % (D, N, len(lines))); return True


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:7]))
