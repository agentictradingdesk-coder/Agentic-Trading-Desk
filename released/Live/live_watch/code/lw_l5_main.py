"""lw_l5_main.py (Live/live_watch V1.1, layer L5): THE ENTRY. One read-only run. For every live service (running or not): its launchd
arguments, working directory, stdout and stderr paths and plist environment; when it runs also its process command line, its process
environment (path values only) and its open files; and every settings file (.json, .env) its arguments or command line name. Each path
is judged as written and as real (independence). Then each tool's newest output (freshness), the stale rows of the live exports
(band values are the only values allowed stale), the live layer's band table day, and each service's pid, runs and last
exit against the previous run (restarts). Writes OUT/latest/, OUT/HISTORY_<YYYYMM>.tsv, OUT/changes/ when the non-GREEN set changed,
and the STATE file; prints the report.
Exit: 0 GREEN, 1 AMBER, 2 RED (or refused: the first line then says REFUSED), 3 the watch itself failed.
USE: python3 -B code/lw_l5_main.py --settings <file> [--now <YYYY-MM-DDTHH:MM:SSZ>] [--out <folder>] [--state <file>]
     python3 -B code/lw_l5_main.py --settings <file> --from-dir <RAW folder or RAW.txt> --out <folder> --state <file> [--now ...]
     (a replay must name its own --out and --state: it never writes the live ones)"""
import argparse
import os
import sys
import time
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lw_l1_settings as L1  # noqa: E402
import lw_l2_readers as L2  # noqa: E402
import lw_l3_rules as L3  # noqa: E402
import lw_l4_report as L4  # noqa: E402

VERSION = 'V1.1.3'


def service_facts(src, s, svc, label, lst, prev_services, findings, state):
    """restart, then independence of one loaded label, running or not"""
    info = L2.parse_print(src.launchctl_print(svc.domain, label))
    lst = lst if svc.domain == 'gui' else {}
    pid = int(info['pid']) if info.get('pid', '').isdigit() else (lst.get(label, (None, ''))[0])
    runs = int(info['runs']) if info.get('runs', '').isdigit() else None
    ex = info.get('last exit code', lst.get(label, (None, ''))[1])
    cur = {'pid': pid, 'runs': runs, 'last_exit': ex}
    findings.append(L3.restart(label, svc.kind, cur, (prev_services or {}).get(label)))
    state[label] = cur
    args = info.get('arguments', [])
    cmd = src.command(pid) if pid else ''
    opened = L2.parse_lsof(src.lsof(pid)) if pid else []
    if pid and not opened:
        findings.append(L3.finding('AMBER', 'independence', label, 'lsof gave no open file for pid %d' % pid, 'NO_LSOF'))
    cwd = L2.lsof_cwd(opened) or info.get('working directory') or '/'
    raws = [('cmdline', p, cwd) for p in L2.cmdline_paths(cmd)]
    raws += [('launchd arguments', p, cwd) for p in L2.cmdline_paths(args)]
    raws += [('launchd %s' % k, info[k], '/') for k in ('working directory', 'stdout path', 'stderr path', 'program') if info.get(k)]
    said = []
    env = [('launchd env', k, v) for k, v in info.get('environment', [])]
    env += [('process env', k, v) for k, v in (src.environ(pid, cmd) if pid else [])]
    for where, k, v in env:
        if L3.env_noted(label, k, s.env_note):
            said.append('%s=%s (%s, ENV_NOTE)' % (k, v, where))
        else:
            raws += [('%s %s' % (where, k), p, cwd) for p in L2.cmdline_paths(v)]
    raws += [('lsof %s' % fd, n, '/') for fd, n in opened]
    facts = [(src_, raw, L2.path_forms(raw, base, s.firmlink)) for src_, raw, base in raws]
    named = []
    for src_, raw, forms in facts:
        if src_ in ('cmdline', 'launchd arguments'):
            named += [p for _, p in forms]
    for sf in sorted(set(L2.settings_files(named))):
        denied = {}
        for key, p in L2.settings_paths(sf):
            if key == '(unreadable)':
                findings.append(L3.finding('AMBER', 'independence', label, 'settings file not readable: %s' % p, 'SETTINGS_UNREADABLE', sf))
            elif L3.deny_key(svc.tool, key, s.deny_keys):        # V1.1.3: the tool's deny list, not a read: said, not judged
                k = key.split('[')[0]
                denied[k] = denied.get(k, 0) + 1
            else:
                facts.append(('settings %s %s' % (os.path.basename(sf), key), p,
                              L2.path_forms(p, os.path.dirname(sf), s.firmlink)))
        said += ['deny list %s %s: %d paths the tool refuses (DENY_KEYS, not reads)' % (os.path.basename(sf), k, denied[k])
                 for k in sorted(denied)]
    written = [forms[0][1] for src_, raw, forms in facts if src_ in ('cmdline', 'launchd arguments')]
    release = L3.tool_release(written, svc.tool, s.live_area, s.release_re, lambda n: L2.is_release(s.live_area, svc.tool, n))
    findings.extend(L3.independence(label, svc.tool, release, facts, s, said))
    note = L3.release_note(label, svc.tool, release, L2.current_release(s.live_area, svc.tool))
    if note:
        findings.append(note)
    if not pid:
        findings.append(L3.finding('NOTE', 'independence', label, 'not running now: its plist and settings are judged, its open '
                                   'files and process environment are not', 'NOT_MEASURED'))


def fresh_facts(s, now_s, findings):
    days = L3.days_back(now_s)
    for fr in s.fresh:
        if fr.kind == 'tsv_dir':
            r = L2.newest_known_at(fr.path, days)
            if r.get('newest_us') is not None:
                findings.append(L3.freshness(fr.name, r['newest_us'] / 1e6, now_s, fr.amber_s, fr.red_s, 'newest row known_at',
                                             r['file'], r.get('note', '')))
            else:                                       # no data row (an hourly file holding its header only): the file's time
                findings.append(L3.freshness(fr.name, r.get('mtime'), now_s, fr.amber_s, fr.red_s, 'newest export file mtime',
                                             r.get('file') or fr.path, r.get('note', '')))
        elif fr.kind == 'tick_dir':
            r = L2.newest_tick(fr.path, days)
            findings.append(L3.freshness(fr.name, L3.iso_s(r['tick']) if r.get('tick') else None, now_s, fr.amber_s, fr.red_s,
                                         'newest TICK line', r.get('file') or fr.path, r.get('note', '')))
        elif fr.kind == 'sealed_dir':
            r = L2.newest_sealed(fr.path, days)
            findings.append(L3.freshness(fr.name, L3.sealed_end_s(r['hour']) if r['hour'] else None, now_s, fr.amber_s, fr.red_s,
                                         ('end of the newest sealed hour %s' % r['hour']) if r['hour'] else 'sealed hour',
                                         r.get('file') or fr.path, r.get('note', '')))
        else:
            r = L2.file_mtime(fr.path)
            findings.append(L3.freshness(fr.name, r['mtime'], now_s, fr.amber_s, fr.red_s, 'file mtime', fr.path, r['note']))
    for name, folder in s.stale:
        c = L2.stale_counts(folder, days, int((now_s - s.stale_window_s) * 1e6))
        fs = L3.stale_rule(name, c['codes'], s.stale_window_s, s.band_codes, folder, c['empty'])
        if c['note']:
            for f in fs:
                f['detail'] += '; ' + c['note']
        findings.extend(fs)


def run(args):
    s = L1.load(args.settings)
    if args.from_dir and not (args.out and args.state):
        raise L1.SettingsError('--from-dir needs its own --out and --state (a replay never writes the live STATE)')
    now_s = L3.iso_s(args.now) if args.now else time.time()
    t0 = time.monotonic()
    deadline = t0 + s.run_budget_s
    src = L2.DirSource(args.from_dir) if args.from_dir else L2.LiveSource(s.cmd_timeout_s, s.daemon_dir, deadline)
    out, state_path = args.out or s.out, args.state or s.state
    prev = L4.read_state(state_path)
    findings, state = [], {}
    if prev is None and os.path.exists(state_path):
        findings.append(L3.finding('AMBER', 'restart', 'state', 'the previous state file does not read: restarts not compared',
                                   'STATE_UNREADABLE', state_path))
    rows = L2.parse_list(src.launchctl_list())
    gui, lst = [lab for _, _, lab in rows], dict((lab, (pid, st)) for pid, st, lab in rows)
    sysl = src.system_labels()
    left = []
    for svc in s.services:
        cands = [lab for lab in (gui if svc.domain == 'gui' else sysl) if svc.matches(lab)]
        if svc.domain == 'system':
            cands = [lab for lab in cands if L2.parse_print(src.launchctl_print('system', lab))]
        miss = L3.loaded(svc.pattern, svc.tool, cands)
        if miss:
            findings.append(miss)
        for lab in sorted(cands):
            if time.monotonic() > deadline:
                left.append(lab)
                continue
            service_facts(src, s, svc, lab, lst, prev and prev['services'], findings, state)
    un = L3.unwatched(gui + sysl, s.watch_prefix, s.services)
    if un:
        findings.append(un)
    fresh_facts(s, now_s, findings)
    findings.extend(L3.band_rule(L2.last_status(s.band_log), s.band_re, now_s, s.band_due_h, s.band_status_max_s))
    if left or time.monotonic() > deadline:
        findings.append(L3.watch_slow(s.run_budget_s, left))
    header = 'live_watch %s, settings %s, %s, %.2f s' % (VERSION, s.path, ('from ' + args.from_dir) if args.from_dir else 'live',
                                                       time.monotonic() - t0)
    key = L3.nongreen_key(findings)
    text, latest, kept = L4.write_run(out, findings, now_s, header, L2.bundle_text(getattr(src, 'raw', {})), key,
                                      prev and prev.get('key'))
    L4.write_state(state_path, state, now_s, key)
    sys.stdout.write(text)
    sys.stdout.write('REPORT %s\n' % os.path.join(latest, 'REPORT.txt'))
    if kept:
        sys.stdout.write('KEPT %s (the non-GREEN set changed)\n' % kept)
    return L3.exit_code(findings)


def main(argv):
    ap = argparse.ArgumentParser(description='live_watch: one read-only run')
    ap.add_argument('--settings', required=True)
    ap.add_argument('--from-dir', dest='from_dir', default='')
    ap.add_argument('--now', default='')
    ap.add_argument('--out', default='')
    ap.add_argument('--state', default='')
    args = ap.parse_args(argv)
    try:
        return run(args)
    except L1.SettingsError as e:
        print('LIVE_WATCH REFUSED (exit 2): %s' % e)
        return 2
    except Exception:                                   # the watch itself failed: never a silent GREEN
        print('LIVE_WATCH FAILED (exit 3):\n' + traceback.format_exc())
        return 3


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
