"""run_vision_aggrefill_v1 (team/FEED/vision_refill_v1, LIVE4, 27 Oct 2026): the next-day AGGTRADE refill, twin of run_vision_refill_v1.

Why: on 27 Oct the Mac restart stopped recorder pid 763 before its live REST refill ran; 166 aggTrade gaps (381,627 ids) stayed open and
no live process re-opens a dead process's gaps. Holes = aggTrade GAP rows of one marks file MINUS the ids already closed live (FILLED or
PARTIAL rows of the same symbol: those ids came by rest_fill). Rows come from the Binance daily aggTrades file
  https://data.binance.vision/data/futures/um/daily/aggTrades/<SYM>/<SYM>-aggTrades-<YYYY-MM-DD>.zip (+ .CHECKSUM, sha256)
(columns agg_trade_id, price, quantity, first_trade_id, last_trade_id, transact_time, is_buyer_maker), only ids inside a hole, written as
<out>/day=<D>/aggTrade/hour=<HH>.refill.parquet (the sealed aggTrade columns + feed_known_ns; E null, no receive time, src vision_refill).
Same rules as the trade runner: the signed library's Ranges and days_for, the recorder gate before every file, E-notation exact, .part
then rename, never inside _feed_ssd or sealed/, REFILL_REPORT_AGG_<day>.json. rc 0 / 3 (file not published) / 2 (refused) / 1.
V1.2 (LIVE4 31 Oct 2026; layer L5): run and main are V1.1's text; the helpers it took from the trade runner (V1.1: V.*) and its own
readers moved by layer; its parquet writer is fr_l4_store.parquet_writer with the aggTrade columns; the report's code adds code_sha16."""
import argparse, os, sys, time, urllib.request

from fr_l0_base import AGG_COLS, CODE_DIR, GATE_LIB, REFILL_LIB, REFILL_PIN, VISION_AGG, code_sha16, day_start_ns, sha16
from fr_l0_base import AGG_COLS as COLS                        # V1.1 name (the tests read the aggTrade schema as COLS)
from fr_l2_inputs import agg_holes, fetch_agg, gated_opener, load, rows_from_zip_agg
from fr_l3_rules import check_out, dec_plain, pick
from fr_l4_store import parquet_writer, write_report

__all__ = ['COLS', 'VISION_AGG', 'agg_holes', 'main', 'run']


def run(marks, day, cache, out, seen_from=None, seen_to=None, opener=None, gate_wait=None, clock_ns=time.time_ns, log=print):
    out = check_out(out); start = day_start_ns(day)
    R = load(REFILL_LIB, REFILL_PIN); dec = lambda t: dec_plain(R.dec, t)
    if gate_wait is None: gate_wait = load(GATE_LIB).gate_wait
    if opener is None: opener = lambda u: urllib.request.urlopen(u, timeout=300)
    op = gated_opener(gate_wait, opener, log)
    os.makedirs(cache, exist_ok=True); os.makedirs(out, exist_ok=True)
    holes = pick(agg_holes(marks), seen_from, seen_to)
    n_ids = sum(b - a + 1 for hs in holes.values() for a, b, _ in hs)
    log('AGG HOLES %s: %d symbols, %d gaps, %d ids' % (day, len(holes), sum(map(len, holes.values())), n_ids))
    by_hour, files, open_, unf, parts = {}, [], [], [], {}; t0 = clock_ns()
    for sym in sorted(holes):
        hs = holes[sym]; ranges = R.Ranges(hs); late = False
        for dd in R.days_for(hs, start):
            p = fetch_agg(sym, dd, cache, op)
            if p is None: late = True; continue
            known = clock_ns(); files.append(os.path.basename(p))
            for r in rows_from_zip_agg(p, sym, ranges, known, dec):
                by_hour.setdefault(time.strftime('%Y%m%d%H', time.gmtime(r['T'] // 1000)), []).append(r)
        for a, b in ranges.missing(): (open_.append((sym, a, b)) if late else unf.append((sym, a, b, 'vision_missing')))
    w = parquet_writer(out, parts, AGG_COLS, 'aggTrade'); n = 0
    for hh in sorted(by_hour):
        rows = sorted(by_hour[hh], key=lambda r: (r['symbol'], r['a'])); w(hh, rows); n += len(rows)
    rep = {'day': day, 'stream': 'aggTrade', 'marks': marks, 'marks_sha16': sha16(marks), 'seen_from_ns': seen_from, 'seen_to_ns': seen_to,
           'symbols': len(holes), 'gaps': sum(map(len, holes.values())), 'ids': n_ids, 'rows': n, 'files': files, 'open': open_,
           'unfillable': unf, 'open_ids': sum(b - a + 1 for _, a, b in open_), 'unfillable_ids': sum(b - a + 1 for _, a, b, _ in unf),
           'parts': [[os.path.relpath(p, out), sha16(p), k] for p, k in sorted(parts.items())],
           'code': {'run_vision_aggrefill_v1.py': sha16(os.path.abspath(__file__)), 'run_vision_refill_v1.py': sha16(os.path.join(CODE_DIR, 'run_vision_refill_v1.py')),
                    'feed_v16_refill.py': REFILL_PIN, 'code_sha16': code_sha16()}, 'started_ns': t0, 'ended_ns': clock_ns()}
    rp = os.path.join(out, 'REFILL_REPORT_AGG_%s.json' % day)
    write_report(rp, rep)
    log('AGG REFILL %s: rows %d of %d ids, parts %d, open %d ids, unfillable %d ids, report %s %s'
        % (day, n, n_ids, len(parts), rep['open_ids'], rep['unfillable_ids'], rp, sha16(rp)))
    return rep


def main(argv):
    ap = argparse.ArgumentParser()
    for k in ('--marks', '--day', '--cache', '--out'): ap.add_argument(k, required=True)
    ap.add_argument('--seen-from-ns', type=int); ap.add_argument('--seen-to-ns', type=int)
    a = ap.parse_args(argv)
    try: rep = run(a.marks, a.day, a.cache, a.out, a.seen_from_ns, a.seen_to_ns, log=lambda s: print(s, flush=True))
    except ValueError as e: print('REFUSED %s' % e, flush=True); return 2
    return 3 if rep['open'] else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
