#!/usr/bin/env python3
"""check_data_contracts_v3.py (UI2 V2.31, UI seat, 1 Nov 2026; v1 and v2 in team/UI/proposals/data_contracts_v1; the contracts of
UI2's stores are in team/UI2/contracts/, run by `bash ui2.sh contracts <settings>`). V3 = v2 + wait_for: a day the store cannot have before its upstream day is complete (QUANT's
market day needs LAYERS' BUILT_<D>.ok) is a WARN naming the upstream while that marker is missing, not a FAIL.
v2 header: (UI seat, 1 Nov 2026; on: one contract per store the UI reads
checked by machine, so the UI never silently fails to find data). V2 = v1 + the owners' reviews of 1 Nov (hb: LAYERS 08:57:22Z, LIVE4
08:59:13Z, STRATEGY for QUANT 09:07:19Z): freshness in hours after the day ends and no missing day in a window (v1's "newest at most 2
days old" let a missing day pass); a day marker kept outside the store (LAYERS' BUILT_<D>.ok); a count and fields compared with the
receipt (coins, status); files that must stay byte-equal between two places (the live layer's classes the UI copies); the report names
contract_version (v1 read 'version').

WHAT: reads each contract (contracts/<store>.json) and checks the store's newest files against it. It reads only; it writes nothing but
its own report. Every check prints one line: PASS, WARN (the contract names a thing the page can live without; the page hides that part)
or FAIL (the page cannot show what it should). The last line is the verdict: CONTRACTS OK or CONTRACTS FAIL (n), and the counts.

WHERE THE STORES ARE: a contract names its UI2 setting (U2_INTEL_DAYS, ...); the path comes from UI2's one settings file
(--settings team/UI2/settings/ui2_settings.json), or from --root <store>=<path> (tests, another machine). Never from the contract.

THE CHECKS (each optional in a contract; the keys of the JSON):
  days       {pattern "day=<D>", ignore ["aside"], due_hours, late "WARN"|"FAIL", no_gaps_days, check_last}: day D is due at D+1
             00:00 UTC + due_hours; the newest due day missing is `late` (FAIL by default); an older due day missing within the last
             no_gaps_days days FAILs (a gap); the newest check_last days present are checked, each one on its own lines.
  wait_for   (inside days) {root, file "BUILT_<D>.ok"}: a missing due day whose upstream file is not there either is a WARN (held
             upstream), never a FAIL; the same for an older missing day.
  marker     {root, file "BUILT_<D>.ok", late}: a file per checked day in another place (a named root, see --root), e.g. the producer's
             "day complete" marker; missing = `late` (WARN by default).
  day_files  ["INTEL_<D>.json", ...]: every checked day holds these files.
  receipt    {file, status_in [...], equals {key: value}, sha16_key, sha16_of}: the receipt parses, its status is allowed, its fields
             equal, and its sha16 of the data file is the file's (first 16 hex of sha256).
  json       [{file, equals {path: value or "<D>"}, require [path], expect [path], count_receipt [[path, receipt key]],
             equals_receipt [[path, receipt key]]}]: per checked day; count_receipt: the number of entries at path equals the receipt's. A path is dotted: "market.RET";
             "coins.*.derived.PATH" = every coin. A required path that is missing FAILs; an expected one WARNs. A value may be null or a
             word: presence is the contract, the value is the producer's.
  parts      {format_file, format_equals {key: value}, index "index.json", index_require [key], must_have [part], ignore [text]}: a
             lab-format day (a folder whose name holds an ignore text, e.g. a part set aside by a redo, is not a part):
             FORMAT.json at the root says the format; every part folder of a checked day has its index (written last by the producer);
             the parts the UI reads are there.
  jsonl_tail [{glob, require [path], utc_key, max_age_s}]: the newest file by name; its last line parses; required paths; its utc age.
  json_now   [{file, require [path], max_age_s}]: a state file written whole by a running process: parses, required paths, age.
  files      [{glob, min_count, max_age_s}]: files that must exist (and be fresh) when the UI reads a format it cannot check (pickles).
  same_files [{a, b, files [name], known_pairs {name: [sha16 a, sha16 b]}}]: each file under root a and under root b (named roots)
             has the same bytes, or the exact pair of sha16 the contract records as a known, reviewed difference.
  tsv        [{file, header [column], unique column, max_age_s}]: a tab file: its header is exactly these columns in this order, every row
             has as many cells, the unique column holds no value twice, and its age.
  active     false: the store is not live yet (e.g. a service not shipped): one PASS line says so and nothing else is checked.
NAMED ROOTS: a contract's "roots" {name: {setting, default}} adds places beyond the store (a setting relative to UI2's home is
read from that home); --root <store>.<name>=<path> sets one.

USE: python3 -B check_data_contracts_v3.py <contract.json or a folder of them> [--settings <ui2_settings.json>] [--root store=path ...]
     [--now <epoch s>] [--json <report.json>]          exit 0 = no FAIL; 1 = a FAIL; 2 = a contract or a setting is wrong
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import sys
import time


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def walk(obj, path):
    """the missing points of a dotted path in obj: [] when it is there everywhere; '*' = every key of a dict, every item of a list"""
    parts = path.split('.')
    miss = []

    def go(o, i, where):
        if i == len(parts):
            return
        k = parts[i]
        if k == '*':
            items = o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else None
            if items is None:
                miss.append(where or '(top)')
                return
            for kk, vv in items:
                go(vv, i + 1, '%s.%s' % (where, kk) if where else str(kk))
            return
        if isinstance(o, dict) and k in o:
            go(o[k], i + 1, '%s.%s' % (where, k) if where else k)
        else:
            miss.append('%s.%s' % (where, k) if where else k)
    go(obj, 0, '')
    return miss


def get(obj, path):
    for k in path.split('.'):
        if not isinstance(obj, dict) or k not in obj:
            return None
        obj = obj[k]
    return obj


class Report:
    def __init__(self):
        self.lines, self.n = [], {'PASS': 0, 'WARN': 0, 'FAIL': 0}

    def add(self, word, store, what, why=''):
        self.n[word] += 1
        self.lines.append({'word': word, 'store': store, 'check': what, 'why': why})
        print('%-4s %-16s %s%s' % (word, store, what, (': ' + why) if why else ''))


def day_of(name, pattern):
    pre, _, post = pattern.partition('<D>')
    if not (name.startswith(pre) and name.endswith(post)):
        return None
    d = name[len(pre):len(name) - len(post)] if post else name[len(pre):]
    return d if len(d) == 8 and d.isdigit() else None


def check(c, root, now, R, roots=None):
    roots = roots or {}
    s = c['store']
    if c.get('active') is False:
        R.add('PASS', s, 'not active yet', c.get('active_note', ''))
        return
    if not root or not os.path.isdir(root):
        R.add('FAIL', s, 'root', 'the store folder %r does not exist (setting %s)' % (root, c.get('setting')))
        return
    days = []
    if 'days' in c:
        D = c['days']
        ign = D.get('ignore', [])
        names = [n for n in os.listdir(root) if not any(x in n for x in ign)]
        days = sorted(d for d in (day_of(n, D.get('pattern', 'day=<D>')) for n in names) if d)
        if not days:
            R.add('FAIL', s, 'days', 'no day folder matches %s in %s' % (D.get('pattern', 'day=<D>'), root))
            return
        due = due_days(now, D.get('due_hours', 0), D.get('no_gaps_days', 1))
        have = set(days)
        miss = [d for d in due if d not in have]
        wf = D.get('wait_for')

        def held(d):                                           # its upstream day is not complete either: the store cannot have it yet
            if not wf:
                return None
            ur = roots.get('%s.%s' % (s, wf['root']))
            up = os.path.join(ur or '', wf['file'].replace('<D>', d))
            return None if (ur and os.path.isfile(up)) else (wf['file'].replace('<D>', d) + (' not in %s' % ur if ur else ' (root %s.%s not set)' % (s, wf['root'])))
        if due and due[-1] in miss:
            h = held(due[-1])
            R.add('WARN' if h else D.get('late', 'FAIL'), s, 'day %s' % due[-1],
                  ('held upstream: %s' % h) if h else 'missing: due at %s UTC + %s h' % (due[-1], D.get('due_hours', 0)))
        else:
            R.add('PASS', s, 'newest due day %s present' % (due[-1] if due else '-'))
        gaps = [d for d in miss if d != due[-1]]
        hg = [d for d in gaps if held(d)]
        gaps = [d for d in gaps if d not in hg]
        if hg:
            R.add('WARN', s, 'older days held upstream', ', '.join('%s (%s)' % (d, held(d)) for d in hg))
        R.add('FAIL' if gaps else 'PASS', s, 'no missing day in the last %d due days' % len(due), 'missing %s' % gaps if gaps else '')
        days = days[-int(D.get('check_last', 1)):]
    rcpt = {}
    for d in days:
        folder = os.path.join(root, c['days'].get('pattern', 'day=<D>').replace('<D>', d))
        mk = c.get('marker')
        if mk:
            mr = roots.get('%s.%s' % (s, mk['root']))
            mp = os.path.join(mr or '', mk['file'].replace('<D>', d))
            ok = bool(mr) and os.path.isfile(mp)
            R.add('PASS' if ok else mk.get('late', 'WARN'), s, '%s marker %s' % (d, mk['file'].replace('<D>', d)),
                  '' if ok else ('no root %s.%s' % (s, mk['root']) if not mr else 'missing in %s' % mr))
        for f in c.get('day_files', []):
            p = os.path.join(folder, f.replace('<D>', d))
            R.add('PASS' if os.path.isfile(p) else 'FAIL', s, '%s %s' % (d, f.replace('<D>', d)), '' if os.path.isfile(p) else 'missing')
        rc = c.get('receipt')
        if rc:
            p = os.path.join(folder, rc['file'].replace('<D>', d))
            try:
                r = json.load(open(p))
            except (OSError, ValueError) as ex:
                R.add('FAIL', s, '%s receipt' % d, 'unreadable: %s' % ex)
                r = None
            if isinstance(r, dict):
                rcpt[d] = r
                bad = []
                if rc.get('status_in') and r.get('status') not in rc['status_in']:
                    bad.append('status %r not in %s' % (r.get('status'), rc['status_in']))
                for k, v in (rc.get('equals') or {}).items():
                    v = v.replace('<D>', d) if isinstance(v, str) else v
                    if str(get(r, k)) != str(v):
                        bad.append('%s = %r, not %r' % (k, get(r, k), v))
                if rc.get('sha16_key'):
                    df = os.path.join(folder, rc['sha16_of'].replace('<D>', d))
                    if os.path.isfile(df) and get(r, rc['sha16_key']) != sha16(df):
                        bad.append('%s %r is not the file\'s %s' % (rc['sha16_key'], get(r, rc['sha16_key']), sha16(df)))
                R.add('FAIL' if bad else 'PASS', s, '%s receipt' % d, '; '.join(bad))
        for j in c.get('json', []):
            p = os.path.join(folder, j['file'].replace('<D>', d))
            try:
                o = json.load(open(p))
            except (OSError, ValueError) as ex:
                R.add('FAIL', s, '%s %s' % (d, os.path.basename(p)), 'unreadable: %s' % ex)
                continue
            json_checks(o, j, s, '%s %s' % (d, os.path.basename(p)), R, d)
            rr = rcpt.get(d, {})
            bad = []
            for path, key in j.get('count_receipt', []):
                v = get(o, path)
                n = len(v) if isinstance(v, (dict, list)) else None
                if n is None or str(n) != str(rr.get(key)):
                    bad.append('%s holds %s, the receipt says %s %r' % (path, n, key, rr.get(key)))
            for path, key in j.get('equals_receipt', []):
                if str(get(o, path)) != str(rr.get(key)):
                    bad.append('%s = %r, the receipt %s = %r' % (path, get(o, path), key, rr.get(key)))
            if j.get('count_receipt') or j.get('equals_receipt'):
                R.add('FAIL' if bad else 'PASS', s, '%s %s against its receipt' % (d, os.path.basename(p)), '; '.join(bad))
        pt = c.get('parts')
        if pt:
            subs = [n for n in os.listdir(folder) if not n.startswith('.') and os.path.isdir(os.path.join(folder, n))
                    and not any(x in n for x in pt.get('ignore', []))]
            noix = [n for n in subs if not os.path.isfile(os.path.join(folder, n, pt.get('index', 'index.json')))]
            R.add('FAIL' if noix or not subs else 'PASS', s, '%s parts (%d) each with %s' % (d, len(subs), pt.get('index', 'index.json')),
                  ('no part' if not subs else 'without it: %s' % noix[:5]) if noix or not subs else '')
            miss = [m for m in pt.get('must_have', []) if m not in subs]
            if pt.get('must_have'):
                R.add('FAIL' if miss else 'PASS', s, '%s parts the UI reads %s' % (d, pt['must_have']), 'missing %s' % miss if miss else '')
            if pt.get('index_require') and subs:
                bad = []
                for n in sorted(subs):
                    ip = os.path.join(folder, n, pt.get('index', 'index.json'))
                    try:
                        ix = json.load(open(ip))
                    except (OSError, ValueError):
                        bad.append('%s unreadable' % n)
                        continue
                    lack = [k for k in pt['index_require'] if k not in ix]
                    if lack:
                        bad.append('%s lacks %s' % (n, lack))
                R.add('FAIL' if bad else 'PASS', s, '%s every index holds %s' % (d, pt['index_require']), '; '.join(bad[:5]))
    pt = c.get('parts')
    if pt and pt.get('format_file'):
        p = os.path.join(root, pt['format_file'])
        try:
            fm = json.load(open(p))
            bad = ['%s = %r, not %r' % (k, fm.get(k), v) for k, v in (pt.get('format_equals') or {}).items() if fm.get(k) != v]
            R.add('FAIL' if bad else 'PASS', s, pt['format_file'], '; '.join(bad))
        except (OSError, ValueError) as ex:
            R.add('FAIL', s, pt['format_file'], 'unreadable: %s' % ex)
    for j in c.get('jsonl_tail', []):
        fs = sorted(glob.glob(os.path.join(root, j['glob'])))
        if not fs:
            R.add('FAIL', s, j['glob'], 'no file')
            continue
        try:
            last = [l for l in open(fs[-1]).read().splitlines() if l.strip()][-1]
            o = json.loads(last)
        except (OSError, ValueError, IndexError) as ex:
            R.add('FAIL', s, os.path.basename(fs[-1]), 'last line unreadable: %s' % ex)
            continue
        json_checks(o, j, s, '%s last line' % os.path.basename(fs[-1]), R, None)
        if j.get('utc_key') and j.get('max_age_s'):
            try:
                t = datetime.datetime.strptime(str(get(o, j['utc_key'])), '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc).timestamp()
                age = now - t
                R.add('PASS' if age <= j['max_age_s'] else 'FAIL', s, '%s age %.0f s' % (os.path.basename(fs[-1]), age),
                      '' if age <= j['max_age_s'] else 'older than %s s' % j['max_age_s'])
            except ValueError:
                R.add('FAIL', s, '%s %s' % (os.path.basename(fs[-1]), j['utc_key']), 'not a UTC time')
    for j in c.get('json_now', []):
        p = os.path.join(root, j['file'])
        try:
            o = json.load(open(p))
        except (OSError, ValueError) as ex:
            R.add('FAIL', s, j['file'], 'unreadable: %s' % ex)
            continue
        json_checks(o, j, s, j['file'], R, None)
        if j.get('max_age_s'):
            age = now - os.path.getmtime(p)
            R.add('PASS' if age <= j['max_age_s'] else 'FAIL', s, '%s age %.0f s' % (j['file'], age), '' if age <= j['max_age_s'] else 'older than %s s' % j['max_age_s'])
    for j in c.get('files', []):
        fs = [p for p in glob.glob(os.path.join(root, j['glob'])) if not p.endswith('.tmp')]
        bad = []
        if len(fs) < j.get('min_count', 1):
            bad.append('%d files, the contract needs %d' % (len(fs), j.get('min_count', 1)))
        if fs and j.get('max_age_s'):
            age = now - max(os.path.getmtime(p) for p in fs)
            if age > j['max_age_s']:
                bad.append('newest %.0f s old, the contract allows %s' % (age, j['max_age_s']))
        R.add('FAIL' if bad else 'PASS', s, j['glob'], '; '.join(bad))
    for j in c.get('tsv', []):
        p = os.path.join(root, j['file'])
        try:
            rows = [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8') if l.strip()]
        except OSError as ex:
            R.add('FAIL', s, j['file'], 'unreadable: %s' % ex)
            continue
        bad = []
        head = rows[0] if rows else []
        if head != list(j['header']):
            bad.append('header %s, not the contract\'s %d columns (first difference at %s)' % (
                len(head), len(j['header']), next((i for i, (a, b) in enumerate(zip(head, j['header'])) if a != b), min(len(head), len(j['header'])))))
        torn = [i + 1 for i, r in enumerate(rows[1:], 1) if len(r) != len(head)]
        if torn:
            bad.append('%d row(s) with another number of cells, e.g. line %d' % (len(torn), torn[0]))
        if j.get('unique') and j['unique'] in head:
            k = head.index(j['unique'])
            vals = [r[k] for r in rows[1:] if len(r) > k]
            dup = len(vals) - len(set(vals))
            if dup:
                bad.append('%d repeated %s' % (dup, j['unique']))
        if j.get('max_age_s') and os.path.isfile(p) and now - os.path.getmtime(p) > j['max_age_s']:
            bad.append('older than %s s' % j['max_age_s'])
        R.add('FAIL' if bad else 'PASS', s, '%s (%d rows)' % (j['file'], max(0, len(rows) - 1)), '; '.join(bad))
    for j in c.get('same_files', []):
        ra, rb = roots.get('%s.%s' % (s, j['a'])), roots.get('%s.%s' % (s, j['b']))
        if not ra or not rb:
            R.add('FAIL', s, 'same files %s vs %s' % (j['a'], j['b']), 'a named root is not set')
            continue
        for f in j['files']:
            pa, pb = os.path.join(ra, f), os.path.join(rb, f)
            if not (os.path.isfile(pa) and os.path.isfile(pb)):
                R.add('FAIL', s, 'same file %s' % f, 'missing in %s' % (j['a'] if not os.path.isfile(pa) else j['b']))
                continue
            ha, hb = sha16(pa), sha16(pb)
            known = (j.get('known_pairs') or {}).get(f)
            ok = ha == hb or (known is not None and [ha, hb] == list(known))
            R.add('PASS' if ok else 'FAIL', s, 'same file %s' % f, '' if ok else '%s %s vs %s %s (not a recorded pair)' % (j['a'], ha, j['b'], hb))


def due_days(now, hours, n):
    """the last n calendar days (oldest first) whose end + hours is at or before now"""
    t = now - hours * 3600.0
    last = datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date() - datetime.timedelta(days=1)
    return [(last - datetime.timedelta(days=i)).strftime('%Y%m%d') for i in range(max(1, n) - 1, -1, -1)]


def json_checks(o, j, s, label, R, d):
    bad = []
    for k, v in (j.get('equals') or {}).items():
        v = v.replace('<D>', d) if isinstance(v, str) and d else v
        if str(get(o, k)) != str(v):
            bad.append('%s = %r, not %r' % (k, get(o, k), v))
    if j.get('equals'):
        R.add('FAIL' if bad else 'PASS', s, '%s equals %s' % (label, sorted(j['equals'])), '; '.join(bad))
    for word, key in (('FAIL', 'require'), ('WARN', 'expect')):
        if not j.get(key):
            continue
        miss = {}
        for p in j[key]:
            m = walk(o, p)
            if m:
                miss[p] = m
        n = len(j[key])
        if miss:
            R.add(word, s, '%s %s %d of %d paths' % (label, 'requires' if key == 'require' else 'expects', n - len(miss), n),
                  '; '.join('%s missing at %d place(s), e.g. %s' % (p, len(m), m[0]) for p, m in sorted(miss.items())[:6]))
        else:
            R.add('PASS', s, '%s %s all %d paths' % (label, 'requires' if key == 'require' else 'expects', n))


def roots_from(args, contracts):
    roots = {}
    for c in contracts:                               # a store's default place, when no UI setting names it yet (a new store)
        if c.get('root_default'):
            roots[c['store']] = c['root_default']
    for c in contracts:                               # a named root's default: an owner's install path that does not move (a "current" link)
        for name, r in (c.get('roots') or {}).items():
            if r.get('default'):
                roots['%s.%s' % (c['store'], name)] = r['default']
    if args.settings:
        S = json.load(open(args.settings)).get('paths', {})
        home = os.path.dirname(os.path.dirname(os.path.abspath(args.settings)))     # UI2's code paths are relative to its home
        at = lambda v: v if os.path.isabs(v) else os.path.join(home, v)
        for c in contracts:
            if c.get('setting') in S:
                roots[c['store']] = at(S[c['setting']])
            for name, r in (c.get('roots') or {}).items():
                if r.get('setting') in S:
                    roots['%s.%s' % (c['store'], name)] = at(S[r['setting']])
    for r in args.root or []:
        k, _, v = r.partition('=')
        roots[k] = v
    return roots


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('contracts')
    ap.add_argument('--settings')
    ap.add_argument('--root', action='append')
    ap.add_argument('--now', type=float)
    ap.add_argument('--json')
    a = ap.parse_args(argv)
    fs = sorted(glob.glob(os.path.join(a.contracts, '*.json'))) if os.path.isdir(a.contracts) else [a.contracts]
    try:
        contracts = [json.load(open(f)) for f in fs]
    except ValueError as ex:
        print('REFUSED: a contract is not JSON: %s' % ex)
        return 2
    for c, f in zip(contracts, fs):
        if not c.get('store') or not c.get('owner'):
            print('REFUSED: %s names no store or no owner' % f)
            return 2
    roots = roots_from(a, contracts)
    now = a.now or time.time()
    R = Report()
    for c in contracts:
        check(c, roots.get(c['store']), now, R, roots)
    if a.json:
        json.dump({'utc': datetime.datetime.fromtimestamp(now, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                   'contracts': [(c['store'], c.get('owner'), c.get('contract_version')) for c in contracts], 'counts': R.n, 'lines': R.lines},
                  open(a.json, 'w'), indent=1)
    print('CONTRACTS %s: %d contracts, PASS %d, WARN %d, FAIL %d' % ('OK' if not R.n['FAIL'] else 'FAIL (%d)' % R.n['FAIL'], len(contracts),
                                                                     R.n['PASS'], R.n['WARN'], R.n['FAIL']))
    return 1 if R.n['FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main())
