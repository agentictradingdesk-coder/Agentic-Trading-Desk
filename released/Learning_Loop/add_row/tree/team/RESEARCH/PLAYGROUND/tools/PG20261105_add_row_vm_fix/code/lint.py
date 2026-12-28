"""lint: check every seat's learning files and build LESSONS_INDEX_V1.tsv (read only, except the index, written whole).

Usage: python3 lint.py <team_root> [--seats LEAD,QUANT] [--index <path>]
Seats are found by scanning <team_root> for LESSONS_*_V*.tsv; the seat is the folder holding it. --seats only narrows the
CHECKS printed; the index is always built from every seat found, so it is never partial.
Exit code 1 when any problem is found in the checked seats, so a landing can refuse on it.
"""
import argparse, csv, datetime, glob, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import (REPEAT_TAG, LESSON_COLS, RESULT_COLS, AGENT_KEYS, HANDOVER_KEYS, STATUSES, VERDICTS, STAMP, now_utc, read_tsv)



def _real_time(stamp):
    """a stamp must be a real calendar time (2026-02-31 is refused; OUTSIDE D07-03)"""
    import datetime
    try:
        datetime.datetime.strptime(stamp, '%Y-%m-%dT%H:%M:%SZ')
        return True
    except ValueError:
        return False

def seat_dirs(root):
    found = {}
    for p in glob.glob(os.path.join(root, '**', 'LESSONS_*_V*.tsv'), recursive=True):
        if '.pre_' in p or '-workspace' in p or '/evals/' in p or os.path.basename(p).startswith('LESSONS_INDEX'):
            continue
        d = os.path.dirname(p)
        found.setdefault(os.path.basename(d), d)
    return found


def tsvs(d, kind):
    return sorted(p for p in glob.glob(os.path.join(d, f'{kind}_*_V*.tsv')) if '.pre_' not in p and '_INDEX_' not in p)


def check_rows(seat, path, cols, problems, base, now):
    head, rows = read_tsv(path)
    name = os.path.basename(path)
    if head != cols:
        problems.append((seat, f'{name}: header {head} != {cols}'))
        return []
    out, seen = [], set()
    for i, r in enumerate(rows, 2):
        if len(r) != len(cols):
            problems.append((seat, f'{name} line {i}: {len(r)} fields, want {len(cols)}'))
            continue
        rec = dict(zip(cols, r))
        if rec['id'] in seen:
            problems.append((seat, f'{name} line {i}: duplicate id {rec["id"]}'))
        seen.add(rec['id'])
        stamp = rec.get('date_utc') or rec.get('utc')
        if not STAMP.match(stamp) or not _real_time(stamp):
            problems.append((seat, f'{name} line {i}: stamp {stamp!r} is not a real YYYY-MM-DDTHH:MM:SSZ time'))
        elif stamp > now:
            problems.append((seat, f'{name} line {i}: stamp {stamp} is after the clock ({now}): typed by hand'))
        if 'status' in rec and rec['status'] not in STATUSES:
            problems.append((seat, f'{name} line {i}: status {rec["status"]!r}'))
        if rec.get('status') == 'CLOSED' and not rec['check_id']:
            problems.append((seat, f'{name} line {i}: CLOSED without check_id'))
        if 'verdict' in rec and rec['verdict'] not in VERDICTS:
            problems.append((seat, f'{name} line {i}: verdict {rec["verdict"]!r}'))
        ev = rec.get('evidence', '').split(';')[0].strip()
        if (ev.startswith('team/') or ev.startswith('hb/')) and base:
            if not os.path.exists(os.path.join(base, ev)) and not os.path.exists(os.path.join(base, ev.split(' ')[0])):
                problems.append((seat, f'{name} line {i}: evidence path not found: {ev}'))
        out.append(rec)
    return out


def check_agent(seat, d, problems, now):
    aj = os.path.join(d, 'agent.json')
    if not os.path.exists(aj):
        problems.append((seat, 'MISSING agent.json'))
        return
    try:
        j = json.load(open(aj))
    except ValueError as e:
        problems.append((seat, f'agent.json does not parse: {e}'))
        return
    miss = [k for k in AGENT_KEYS if k not in j]
    if miss:
        problems.append((seat, f'agent.json lacks {miss}'))
    ho = j.get('handover', {})
    if isinstance(ho, dict) and [k for k in HANDOVER_KEYS if k not in ho]:
        problems.append((seat, 'agent.json handover lacks ' + str([k for k in HANDOVER_KEYS if k not in ho])))
    st = str(j.get('updated_utc', ''))
    if STAMP.match(st) and st > now:
        problems.append((seat, f'agent.json updated_utc {st} is after the clock ({now}): typed by hand'))
    if os.path.getsize(aj) > 4096:
        problems.append((seat, 'agent.json over 4 KB'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--seats', default='')
    ap.add_argument('--index', default='')
    ap.add_argument('--allow-shrink', action='store_true')
    a = ap.parse_args()
    now = now_utc()
    root = os.path.abspath(a.root)
    base = os.path.dirname(root) if os.path.basename(root) == 'team' else ''
    seats = seat_dirs(root)
    want = set(s for s in a.seats.split(',') if s) or set(seats)
    problems, lessons, checked = [], [], []
    for seat, d in sorted(seats.items()):
        p = [] if seat in want else None
        if p is not None:
            if not tsvs(d, 'TRIED'):  # a process folder keeps TRIED rows instead of a seat's agent.json and RESULTS
                check_agent(seat, d, p, now)
                if not tsvs(d, 'RESULTS'):
                    p.append((seat, f'MISSING RESULTS_{seat}_V1.tsv'))
            for f in tsvs(d, 'RESULTS'):
                check_rows(seat, f, RESULT_COLS, p, base, now)
        sink = p if p is not None else []
        for f in tsvs(d, 'LESSONS'):
            lessons += check_rows(seat, f, LESSON_COLS, sink, base, now)
        if p is not None:
            problems += p
            checked.append(seat)
    for s in sorted(want - set(seats)):
        problems.append((s, 'no LESSONS file found under root'))
    out = a.index or os.path.join(root, 'LESSONS_INDEX_V1.tsv')
    if os.path.exists(out) and not a.allow_shrink:
        head, old = read_tsv(out)
        old_seats = {r[2] for r in old if len(r) > 2}
        new_seats = {r['seat'] for r in lessons}
        lost = sorted(old_seats - new_seats)
        if lost or len(lessons) < len(old):
            print(f'REFUSED\tindex would shrink ({len(old)} -> {len(lessons)} rows; seats lost {lost}); run on the whole team/ folder, '
                  f'or write elsewhere with --index, or pass --allow-shrink with a reason on your board')
            sys.exit(2)
        shutil.copy2(out, out + '.prev')
    with open(out + '.tmp', 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(LESSON_COLS)
        for r in lessons:
            w.writerow([r[c] for c in LESSON_COLS])
    os.replace(out + '.tmp', out)
    for s, m in problems:
        print(f'PROBLEM\t{s}\t{m}')
    open_ = [r for r in lessons if r['status'] == 'OPEN']
    for r in open_:
        print(f'OPEN\t{r["seat"]}\t{r["id"]}\t{r["rule_now"]}')

    def cost(r):
        try:
            return float(r['cost_hours'])
        except ValueError:
            return 0.0
    for r in sorted(lessons, key=cost, reverse=True)[:5]:
        print(f'COSTLY\t{r["seat"]}\t{r["id"]}\t{r["cost_hours"]} h\t{r["rule_now"]}')
    weeks = {}
    for r in lessons:
        reps = [t for t in r['tags'].split(',') if t.strip().startswith(REPEAT_TAG)]
        if reps and STAMP.match(r['date_utc']):
            y, w, _ = datetime.date.fromisoformat(r['date_utc'][:10]).isocalendar()
            weeks.setdefault(f'{y}-W{w:02d}', []).append(f'{r["seat"]}:{r["id"]}<-{reps[0].strip()[len(REPEAT_TAG):]}')
    for wk in sorted(weeks):
        print(f'REPEATS\t{wk}\t{len(weeks[wk])}\t' + ' '.join(weeks[wk]))
    print(f'SUMMARY\tseats found {len(seats)}\tchecked {len(checked)}\tlessons {len(lessons)}\topen {len(open_)}\tproblems {len(problems)}\tindex {out}')
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
