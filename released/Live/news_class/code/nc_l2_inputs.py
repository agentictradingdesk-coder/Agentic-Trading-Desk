"""nc_l2_inputs.py (Live/news_class V1.2, LIVE4 31 Oct 2026; layer L2): the readers of the classifier's file inputs. rosters and
calendar_rows are V1.1's history_run_v1.py functions, read_class_csv is V1.1's news_class.py function (all verbatim);
sealed_class_files and class_rows_text are the reading half of V1.1's gold_draw_v1.items (its other half is nc_l3_gold.gold_items)."""
import csv
import hashlib
import json
import os
import re

from nc_l0_base import INT_COLS, US


def rosters(folder):
    out = {}
    for f in sorted(os.listdir(folder)):
        m = re.fullmatch(r'ROSTER_(\d{8})\.csv', f)
        if not m:
            continue
        p = os.path.join(folder, f); b = open(p, 'rb').read(); cs = []
        for ln in b.decode('utf-8').splitlines():
            q = ln.split(',')
            if len(q) > 4 and q[0].isdigit() and q[1] not in cs:
                cs.append(q[1])
        out[int(m.group(1))] = (cs, hashlib.sha256(b).hexdigest()[:16])
    return out


def roster_in_force(ros, D):
    """V1.4: the day (YYYYMMDD int) of the roster in force on day D: the newest roster dated on or before D, else the first one. So a week
    with no list keeps last week's list. ros = rosters(folder). One definition for the service, the history run and now.json's roster_day
    (V1.1 wrote it three times: news_class_run_v1.main twice, history_run_v1.chunk_job once)."""
    k = [d for d in ros if d <= D]
    return max(k) if k else min(ros)


def calendar_rows(reader):
    c = reader.calendar(); m = c['meta']
    m = json.loads(str(m.item())) if not isinstance(m, dict) else m
    kinds = m['kinds']; rows = []
    for i in range(len(c['t'])):
        if bool(c['bad'][i]) or bool(c['dup'][i]):
            continue
        rows.append(dict(utc_ts=str(int(c['t'][i]) // US), event_type=kinds[int(c['event_type'][i])], event_name=str(c['name'][i]),
                         known_since_us=''))
    return rows, m['sources']


def read_class_csv(path):
    out = []
    with open(path, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            for c in INT_COLS:
                r[c] = int(r[c])
            r['spread_min'] = '' if r['spread_min'] == '' else float(r['spread_min'])
            out.append(r)
    return out


def sealed_class_files(out_root, cls, first, last):
    """[(day, class.csv path)] of the sealed days in [first, last] that hold this class, in folder order (V1.1 gold_draw_v1.items)"""
    out = []
    sealed = os.path.join(out_root, 'sealed')
    for n in sorted(os.listdir(sealed)):
        if not n.startswith('day='):
            continue
        D = int(n[4:])
        if not first <= D <= last:
            continue
        p = os.path.join(sealed, n, cls, 'class.csv')
        if not os.path.exists(p):
            continue
        out.append((D, p))
    return out


def class_rows_text(p):
    """the rows of one class.csv as texts, one at a time (V1.1 gold_draw_v1.items read them so)"""
    with open(p, encoding='utf-8') as f:
        yield from csv.DictReader(f)
