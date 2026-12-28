"""nc_l4_store.py (Live/news_class V1.2, LIVE4 31 Oct 2026; layer L4): the classifier's files, each written whole (tmp, fsync,
os.replace): class.csv, MANIFEST.json, the history day, the gold tables. write_table is V1.1's write_class_csv body with the columns and
the delimiter as arguments (V1.1 gold_draw_v1._write was the same body with a tab); write_class_csv, history_day are V1.1's
(news_class.py) verbatim; write_manifest writes the same json through nc_l0_base.write_whole with code_sha16 (D2)."""
import csv
import os

from nc_l0_base import CLASS_COLUMNS, DAY_US, US, code_sha16, day_start, sha16_file, utc_day, write_whole
from nc_l1_settings import class_name
from nc_l3_classify import run, sort_rows


def write_table(path, cols, rows, delimiter=','):
    """a table written whole: tmp, fsync, os.replace (a failed write leaves the final path as it was)"""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=delimiter, lineterminator='\n')
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
    return path


def write_class_csv(rows, path):
    """class.csv written whole: tmp, fsync, os.replace (a failed write leaves the final path as it was)"""
    return write_table(path, CLASS_COLUMNS, rows)


def history_day(D, items_for_day, settings, roster_for_day, out_root):
    """day D: the items of the files of D-1 and D; those known in [D - 6 h, D) warm the memory; the rows known in [D, D + 1) are written
    to out_root/sealed/day=D/<class name>/class.csv with MANIFEST.json"""
    d0 = day_start(D); prev = utc_day(d0 - DAY_US)
    its = list(items_for_day(prev)) + list(items_for_day(D))
    seen = set(); uniq = []
    for it in its:
        if it['item_id'] not in seen:
            seen.add(it['item_id']); uniq.append(it)
    tail = [x for x in uniq if d0 - settings.memory_s * US <= int(x['known_at_us']) < d0]
    day = [x for x in uniq if d0 <= int(x['known_at_us']) < d0 + DAY_US]
    rows = sort_rows(run(day, settings, roster_for_day, tail=tail))
    d = os.path.join(out_root, 'sealed', 'day=%d' % D, class_name(settings))
    p = write_class_csv(rows, os.path.join(d, 'class.csv'))
    write_manifest(d, D, settings, rows)
    return p


def write_manifest(d, D, S, rows):
    m = dict(day=D, class_name=class_name(S), rules_sha=S.rules_sha, coins_sha=S.coins_sha, rows=len(rows),
             class_csv_sha16=sha16_file(os.path.join(d, 'class.csv')), code_sha16=code_sha16())
    write_whole(os.path.join(d, 'MANIFEST.json'), m)
