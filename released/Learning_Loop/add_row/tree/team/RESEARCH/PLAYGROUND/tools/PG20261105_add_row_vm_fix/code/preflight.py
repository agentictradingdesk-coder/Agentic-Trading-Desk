"""preflight: print the always-on checklist and the lessons that match this task's tags, highest cost first.

Usage: python3 preflight.py <team_root> --seat LEAD --tags window,coverage,freeze
Reads LESSONS_INDEX_V1.tsv under the root if present (all seats; run lint first to refresh it), else every LESSONS file found. Read only.
"""
import argparse, glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import ALWAYS_ON, LESSON_COLS, read_tsv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--seat', required=True)
    ap.add_argument('--scan', action='store_true', help='no index: walk the root for LESSONS files; never on a large folder')
    ap.add_argument('--tags', default='')
    ap.add_argument('--process', default='', help='path of the process folder: adds its lessons, prints its START_HERE path')
    a = ap.parse_args()
    idx = os.path.join(a.root, 'LESSONS_INDEX_V1.tsv')
    if not os.path.exists(idx) and not a.scan:
        print(f'NO INDEX at {idx}: team lessons not read. Point the root at the team folder, or pass --scan on a small folder only.')
    paths = [idx] if os.path.exists(idx) else [] if not a.scan else [p for p in glob.glob(os.path.join(a.root, '**', 'LESSONS_*_V*.tsv'), recursive=True) if '.pre_' not in p]
    rows = []
    for p in paths:
        head, body = read_tsv(p)
        if head == LESSON_COLS:
            rows += [dict(zip(head, r)) for r in body if len(r) == len(head)]
    if a.process:
        for p in glob.glob(os.path.join(a.process, 'LESSONS_*_V*.tsv')):
            head, body = read_tsv(p)
            if head == LESSON_COLS and '.pre_' not in p:
                rows += [dict(zip(head, r)) for r in body if len(r) == len(head)]
    want = {t.strip().lower() for t in a.tags.split(',') if t.strip()}
    hits = [r for r in rows if r['status'] != 'RETIRED' and (not want or want & {t.strip().lower() for t in r['tags'].split(',')})]

    def cost(r):
        try:
            return float(r['cost_hours'])
        except ValueError:
            return 0.0
    hits.sort(key=cost, reverse=True)
    print('ALWAYS-ON CHECKLIST')
    for i, line in enumerate(ALWAYS_ON, 1):
        print(f'  {i:2d}. {line}')
    if a.process:
        print(f'PROCESS PAGE: {os.path.join(a.process, "START_HERE.md")}')
    print(f'LESSONS MATCHING {sorted(want) or "all"}: {len(hits)} of {len(rows)}')
    for r in hits:
        print(f'  [{r["status"]}] {r["seat"]} {r["id"]} ({r["cost_hours"]} h): {r["rule_now"]}  check: {r["check_id"] or "NONE YET"}')


if __name__ == '__main__':
    main()
