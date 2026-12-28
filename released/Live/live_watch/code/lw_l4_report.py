"""lw_l4_report.py (Live/live_watch V1.1, layer L4): THE WRITERS. Disk stays small every hour (review R1 A8; nothing is ever deleted):
  OUT/latest/REPORT.txt, FINDINGS.tsv, RAW.txt   the last run, replaced file by file (tmp, then os.replace)
  OUT/HISTORY_<YYYYMM>.tsv                       one line per run, appended (utc, verdict, counts, the run's non-GREEN key sha16)
  OUT/changes/live_watch_<stamp>/                the report, findings and RAW of a run whose non-GREEN set differs from the last run's
  STATE                                          the pids, runs and last exits of this run and the non-GREEN key sha16
Every file is written whole (tmp, then os.replace); a changes/ folder is new each time (to the second, _2 when it exists)."""
import hashlib
import json
import os
import time

from lw_l3_rules import exit_code, iso

FIELDS = ('level', 'check', 'subject', 'cls', 'path', 'source', 'detail')
VERDICT = {0: 'GREEN', 1: 'AMBER', 2: 'RED'}


def write_whole(path, text):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def line(f):
    """one finding as one report line: LEVEL check subject: detail [path] (source)"""
    tail = ''
    if f['path']:
        tail += ' %s' % f['path']
    if f['source']:
        tail += ' (%s)' % f['source']
    return '%-5s %s %s: %s%s' % (f['level'], f['check'], f['subject'], f['detail'], tail)


def counts(findings):
    return dict((k, len([f for f in findings if f['level'] == k])) for k in ('RED', 'AMBER', 'NOTE', 'GREEN'))


def report_text(findings, now_s, header):
    """the verdict line first, then the RED lines, the AMBER lines, the NOTE lines, the GREEN lines (each group in check order)"""
    rc, n = exit_code(findings), counts(findings)
    out = ['LIVE_WATCH %s %s (exit %d): RED %d, AMBER %d, NOTE %d, GREEN %d | %s' % (
        iso(now_s), VERDICT[rc], rc, n['RED'], n['AMBER'], n['NOTE'], n['GREEN'], header)]
    for lv in ('RED', 'AMBER', 'NOTE', 'GREEN'):
        out += [line(f) for f in findings if f['level'] == lv]
    return '\n'.join(out) + '\n'


def findings_tsv(findings):
    rows = ['\t'.join(FIELDS)]
    for f in findings:
        rows.append('\t'.join(str(f[k]).replace('\t', ' ').replace('\n', ' ') for k in FIELDS))
    return '\n'.join(rows) + '\n'


def sha16(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def new_folder(root, now_s):
    base = os.path.join(root, 'live_watch_' + time.strftime('%Y%m%dT%H%M%SZ', time.gmtime(now_s)))
    p, k = base, 1
    while os.path.exists(p):
        k += 1
        p = '%s_%d' % (base, k)
    os.makedirs(p)
    return p


def write_run(out, findings, now_s, header, raw_text, key, prev_key):
    """-> (report text, the latest folder, the changes folder or None)"""
    text = report_text(findings, now_s, header)
    files = {'REPORT.txt': text, 'FINDINGS.tsv': findings_tsv(findings), 'RAW.txt': raw_text}
    latest = os.path.join(out, 'latest')
    os.makedirs(latest, exist_ok=True)
    for n in sorted(files):
        write_whole(os.path.join(latest, n), files[n])
    kept = None
    if prev_key is None or sha16(key) != prev_key:
        kept = new_folder(os.path.join(out, 'changes'), now_s)
        for n in sorted(files):
            write_whole(os.path.join(kept, n), files[n])
    n = counts(findings)
    with open(os.path.join(out, 'HISTORY_%s.tsv' % time.strftime('%Y%m', time.gmtime(now_s))), 'a', encoding='utf-8') as f:
        f.write('%s\t%s\tRED %d\tAMBER %d\tNOTE %d\tGREEN %d\t%s\t%s\n' % (iso(now_s), VERDICT[exit_code(findings)], n['RED'],
                n['AMBER'], n['NOTE'], n['GREEN'], sha16(key), kept or ''))
    return text, latest, kept


def read_state(path):
    """the previous run's state {services: {label: {pid, runs, last_exit}}, key} or None (no state yet, or one that does not read)"""
    try:
        with open(path, encoding='utf-8') as f:
            st = json.load(f)
        return {'services': dict(st['services']), 'key': st.get('key')}
    except (OSError, ValueError, KeyError, TypeError):
        return None


def write_state(path, services, now_s, key):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    write_whole(path, json.dumps({'utc': iso(now_s), 'services': services, 'key': sha16(key)}, sort_keys=True, indent=1) + '\n')
