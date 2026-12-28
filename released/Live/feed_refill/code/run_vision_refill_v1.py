"""run_vision_refill_v1 (team/FEED/vision_refill_v1, LIVE4, 27 Oct 2026).

THE RUNNER OF THE NEXT-DAY RAW TRADE REFILL. The signed library feed_v16_refill (15699ac599a971e2, release_v17_2) does the work:
trade holes from the marks file, the Binance daily trade files (sha256 checked), only rows whose id is in a hole. This file only:
  1. reads one marks file (read only) and picks its trade GAP rows (optional window on the time the gap was seen);
  2. waits on the recorder gate (team/FEED/stops/RECORDER_STATE.txt) before every daily file, so downloads never load the live Mac;
  3. writes each hour's rows as <out>/day=<YYYYMMDD>/trade/hour=<HH>.refill.parquet (the sealed trade columns + feed_known_ns,
     zstd, written to .part then renamed; a rerun replaces the part, never doubles a row);
  4. writes REFILL_REPORT_<day>.json (holes, rows, files, open, unfillable, parts with sha16, code pins).
It never writes inside the live feed tree (_feed_ssd) or sealed/: moving parts into sealed/ is a separate reviewed step.
rc: 0 all holes read (filled or vision_missing), 3 some daily file not published yet (rerun later), 2 bad arguments, 1 error.
Run: python3 -B run_vision_refill_v1.py --marks <marks_YYYY-MM-DD.tsv> --day YYYYMMDD --cache <dir> --out <dir> [--seen-from-ns N --seen-to-ns N]
V1.2 (LIVE4 31 Oct 2026; layer L5): run and main are V1.1's text; the helpers moved by layer (fr_l0_base, fr_l2_inputs, fr_l3_rules,
fr_l4_store); the library and the gate are the copies in tree/; the report's code adds code_sha16 (the whole code/, D2)."""
import argparse, os, sys, time, urllib.request

from fr_l0_base import GATE_LIB, REFILL_LIB, REFILL_PIN, code_sha16, day_start_ns, sha16
from fr_l0_base import TRADE_COLS as COLS                      # V1.1 name (the tests read the trade schema as COLS)
from fr_l2_inputs import gated_opener, load
from fr_l3_rules import check_out, dec_plain, pick
from fr_l4_store import parquet_writer, write_report

__all__ = ['COLS', 'REFILL_PIN', 'day_start_ns', 'dec_plain', 'main', 'run']


def run(marks, day, cache, out, seen_from=None, seen_to=None, opener=None, gate_wait=None, writer=None, clock_ns=time.time_ns, log=print):
    out = check_out(out); start = day_start_ns(day)
    R = load(REFILL_LIB, REFILL_PIN); signed_dec = R.dec; setattr(R, 'dec', lambda text: dec_plain(signed_dec, text))   # V1.2: setattr (typed)
    if gate_wait is None: gate_wait = load(GATE_LIB).gate_wait
    if opener is None: opener = lambda u: urllib.request.urlopen(u, timeout=300)
    os.makedirs(cache, exist_ok=True); os.makedirs(out, exist_ok=True)
    holes = pick(R.trade_holes([marks]), seen_from, seen_to)
    n_ids = sum(b - a + 1 for hs in holes.values() for a, b, _ in hs)
    log('HOLES %s: %d symbols, %d gaps, %d ids (marks %s %s)' % (day, len(holes), sum(map(len, holes.values())), n_ids, marks, sha16(marks)))
    parts = {}; t0 = clock_ns()
    res = R.refill_day(holes, start, cache, writer(out, parts) if writer else parquet_writer(out, parts),
                       opener=gated_opener(gate_wait, opener, log), clock_ns=clock_ns)
    rep = {'day': day, 'marks': marks, 'marks_sha16': sha16(marks), 'seen_from_ns': seen_from, 'seen_to_ns': seen_to,
           'symbols': len(holes), 'gaps': sum(map(len, holes.values())), 'ids': n_ids, 'rows': res['rows'],
           'files': res['files'], 'open': res['open'], 'unfillable': res['unfillable'],
           'open_ids': sum(b - a + 1 for _, a, b in res['open']), 'unfillable_ids': sum(b - a + 1 for _, a, b, _ in res['unfillable']),
           'parts': [[os.path.relpath(p, out), sha16(p), n] for p, n in sorted(parts.items())],
           'code': {'run_vision_refill_v1.py': sha16(os.path.abspath(__file__)), 'feed_v16_refill.py': REFILL_PIN, 'code_sha16': code_sha16()},
           'started_ns': t0, 'ended_ns': clock_ns()}
    rp = os.path.join(out, 'REFILL_REPORT_%s.json' % day)
    write_report(rp, rep)
    log('REFILL %s: rows %d of %d ids, parts %d, open %d gaps (%d ids, file not published), unfillable %d gaps (%d ids), report %s %s'
        % (day, rep['rows'], n_ids, len(parts), len(res['open']), rep['open_ids'], len(res['unfillable']), rep['unfillable_ids'], rp, sha16(rp)))
    return rep


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--marks', required=True); ap.add_argument('--day', required=True)
    ap.add_argument('--cache', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--seen-from-ns', type=int); ap.add_argument('--seen-to-ns', type=int)
    a = ap.parse_args(argv)
    try:
        rep = run(a.marks, a.day, a.cache, a.out, a.seen_from_ns, a.seen_to_ns, log=lambda s: print(s, flush=True))
    except ValueError as e:
        print('REFUSED %s' % e, flush=True); return 2
    return 3 if rep['open'] else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
