#!/usr/bin/env python3
"""history_run_v1.py (LIVE5, 23 Oct 2026, PAPER; ARCH_NEWS_CLASS_V2 sections 2, 5, 10 step 6). THE HISTORY RUN of the news classifier:
for each day D of [first, last], the items of D-1 and D (GDELT through LAYERS' one reader prod_reader_news_v3, the three kinds; the macro
calendar MACROCAL_<V> through the same reader) go through news_class.history_day (the live code path: one implementation), written to
<out>/sealed/day=D/<class name>/class.csv + MANIFEST.json. Generated once: a day whose class.csv and MANIFEST.json exist is skipped.
Rosters: the weekly ROSTER_<monday>.csv in force on D; a day before the first roster uses the first roster (named in the receipt).
Workers: contiguous day chunks, each its own process and reader; a reader keeps only the packs of D-1 and D (memory bounded).
No network; files whole (news_class writes them). Run under /usr/sbin/taskpolicy -b + nice 10.
usage: history_run_v1.py --first YYYYMMDD --last YYYYMMDD --out DIR --packs DIR --for-root DIR --rosters DIR [--calendar V3] [--workers 3]
V1.2 (LIVE4 31 Oct 2026; layer L5): days, chunk_job and main are V1.1's text; rosters and calendar_rows are nc_l2_inputs's, the
classifier's names come from the layer modules (V1.1: news_class.*); tool_sha16 is nc_l0_base.code_sha16 (D2)."""
import argparse, datetime as dt, json, multiprocessing as mp, os, sys, time

import adapters_v1 as AD
from nc_l0_base import DAY_US, READER_HOME, code_sha16, day_start, utc_day, write_whole
from nc_l1_settings import class_name, load_settings
from nc_l2_inputs import calendar_rows, roster_in_force, rosters
from nc_l4_store import history_day


def days(first, last):
    d = dt.datetime.strptime(str(first), '%Y%m%d').date(); e = dt.datetime.strptime(str(last), '%Y%m%d').date(); out = []
    while d <= e:
        out.append(int(d.strftime('%Y%m%d'))); d += dt.timedelta(days=1)
    return out


def chunk_job(args):
    ds, a = args
    sys.path.insert(0, READER_HOME)
    import prod_reader_news_v3 as R
    S = load_settings(); ros = rosters(a['rosters'])
    reader = R.NewsReader(for_root=a['for_root'], packs=a['packs'], calendar=a['calendar'])
    cal, cal_src = calendar_rows(reader); cal_items = AD.macro_items(cal, S)

    def roster_for_day(D):
        return ros[roster_in_force(ros, D)]                                              # V1.4: one definition (nc_l2_inputs)

    def items_for_day(D):
        d0 = day_start(D)
        g = AD.gdelt_items(reader, str(D), S)                        # the reader takes the day as text
        m = [x for x in cal_items if d0 <= int(x['known_at_us']) < d0 + DAY_US]
        return g + m

    done = []
    for D in ds:
        hm = time.gmtime().tm_hour * 100 + time.gmtime().tm_min
        if hm >= 2320 or hm < 15:                                     # LAB1: never inside 23:30 to 00:15Z; resume later
            done.append((D, 'STOPPED_QUIET_WINDOW', 0, 0.0)); continue
        d = os.path.join(a['out'], 'sealed', 'day=%d' % D, class_name(S))
        if os.path.exists(os.path.join(d, 'class.csv')) and os.path.exists(os.path.join(d, 'MANIFEST.json')):
            done.append((D, 'UP TO DATE', 0, 0.0)); continue
        t0 = time.time()
        for k in list(reader._pk):                                    # keep only the packs of D-1 and D
            if k[0] == 'gdelt' and k[1] not in (str(D), str(utc_day(day_start(D) - DAY_US))):
                del reader._pk[k]
        p = history_day(D, items_for_day, S, roster_for_day, a['out'])
        n = sum(1 for _ in open(p)) - 1
        done.append((D, 'MADE', n, round(time.time() - t0, 1)))
        print('%d MADE rows %d in %.1f s' % (D, n, time.time() - t0), flush=True)
    return done, cal_src, class_name(S), S.rules_sha, S.coins_sha


def main():
    ap = argparse.ArgumentParser()
    for k in ('--first', '--last', '--out', '--packs', '--for-root', '--rosters'):
        ap.add_argument(k, required=True)
    ap.add_argument('--calendar', default='V3'); ap.add_argument('--workers', type=int, default=3)
    o = ap.parse_args()
    os.environ['TMPDIR'] = os.environ.get('TMPDIR') or '${DATA_DRIVE}/judge_scratch/work_LIVE5/tmp'
    if o.workers > 4:
        sys.exit('at most 4 workers (8 cores across the seat, TOOL_DESIGN_V3 section 7)')
    a = dict(out=o.out, packs=o.packs, for_root=o.for_root, rosters=o.rosters, calendar=o.calendar)
    ds = days(o.first, o.last); n = max(1, min(o.workers, len(ds))); size = -(-len(ds) // n)
    chunks = [(ds[i:i + size], a) for i in range(0, len(ds), size)]
    t0 = time.time()
    with mp.get_context('spawn').Pool(len(chunks)) as pool:
        res = pool.map(chunk_job, chunks)
    rows = [r for x in res for r in x[0]]
    rec = dict(tool='history_run_v1.py', tool_sha16=code_sha16(),
               first=o.first, last=o.last, class_name=res[0][2], rules_sha=res[0][3], coins_sha=res[0][4], calendar=o.calendar,
               calendar_sources=res[0][1], workers=len(chunks), days=len(rows), made=sum(1 for r in rows if r[1] == 'MADE'),
               stopped=sum(1 for r in rows if r[1] == 'STOPPED_QUIET_WINDOW'), rows=sum(r[2] for r in rows), seconds=round(time.time() - t0, 1),
               first_roster_used_before=min(rosters(o.rosters)), per_day=rows)
    os.makedirs(os.path.join(o.out, 'receipts'), exist_ok=True)
    p = os.path.join(o.out, 'receipts', 'HISTORY_RUN_%s_%s_%s.json' % (o.first, o.last, res[0][2]))
    write_whole(p, json.dumps(rec, indent=1))
    print('END days %d made %d rows %d seconds %.0f receipt %s' % (rec['days'], rec['made'], rec['rows'], rec['seconds'], p))


if __name__ == '__main__':
    main()
