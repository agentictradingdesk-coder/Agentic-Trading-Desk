"""checks_run: prove each lesson's check FIRES on a planted copy of the mistake.

Every seat may keep CHECKS_<SEAT>_V1.tsv beside its LESSONS file, header exactly:
  check_id	lesson_id	plant_cmd	owner
plant_cmd is a shell command, run from team/, that feeds the check a planted mistake; the check FIRES when the command exits
non-zero (it refused or failed, as it should). A check that exits 0 on its plant is SILENT: it would let the mistake through.

Usage: python3 checks_run.py <path to team/> [--timeout 120]
Prints FIRED / SILENT / ERROR per check, and lists CLOSED lessons whose check_id has no planted test (UNPROVEN).
Exit code 1 when any check is SILENT or ERROR.
"""
import argparse, glob, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import CHECK_COLS, LESSON_COLS, read_tsv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--timeout', type=int, default=120)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    checks, closed = {}, []
    for p in glob.glob(os.path.join(root, '**', 'CHECKS_*_V*.tsv'), recursive=True):
        if '.pre_' in p:
            continue
        head, body = read_tsv(p)
        if head != CHECK_COLS:
            print(f'ERROR\t{p}\theader {head} != {CHECK_COLS}')
            continue
        for r in body:
            if len(r) == len(CHECK_COLS):
                checks[r[0]] = dict(zip(CHECK_COLS, r))
    for p in glob.glob(os.path.join(root, '**', 'LESSONS_*_V*.tsv'), recursive=True):
        if '.pre_' in p or '_INDEX_' in p:
            continue
        head, body = read_tsv(p)
        if head == LESSON_COLS:
            closed += [dict(zip(head, r)) for r in body if len(r) == len(head) and r[LESSON_COLS.index('status')] == 'CLOSED']
    bad = 0
    for cid, c in sorted(checks.items()):
        try:
            r = subprocess.run(c['plant_cmd'], shell=True, cwd=root, capture_output=True, text=True, timeout=a.timeout)
            state = 'FIRED' if r.returncode != 0 else 'SILENT'
        except subprocess.TimeoutExpired:
            state = 'ERROR'
        bad += state != 'FIRED'
        print(f'{state}\t{cid}\t{c["lesson_id"]}\t{c["owner"]}')
    unproven = [l for l in closed if l['check_id'] not in checks]
    for l in unproven:
        print(f'UNPROVEN\t{l["seat"]}\t{l["id"]}\tcheck {l["check_id"]!r} has no planted test')
    print(f'SUMMARY\tchecks {len(checks)}\tnot firing {bad}\tclosed lessons {len(closed)}\tunproven {len(unproven)}')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
