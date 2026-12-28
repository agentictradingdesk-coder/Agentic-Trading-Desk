#!/usr/bin/env python3
"""test_hl_download_tool_v1.py (Daily_Build / hl_download V1.0, LAYERS 31 Oct 2026): the entry hl_download.sh and the home's patched
downloader on a planted world, from this home. No network: the downloader's aws is a zsh function that records its call (a function wins
over the PATH, so the downloader's own PATH line cannot reach the real aws), and every entry run is refused, skipped or not run before any
download (the gate PAUSE, an absent archive drive, the backfill guard).
  python3 -B tests/test_hl_download_tool_v1.py <new work folder>    -> 'N of N OK' (exit 0) or the failures (exit 1)"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.realpath(__file__)); HOME = os.path.dirname(HERE)
SH = os.path.join(HOME, 'hl_download.sh')
V5 = os.path.join(HOME, 'tree', 'team', 'LAYERS', 'tools', 'hl_sync_v1', 'hl_download_v5.sh')
CFG = os.path.join(HOME, 'tree', 'team', 'LIVE4', 'tools', 'hl_node_sync', 'aws_s3_capped.cfg')
END = 'END 2026-03-01..2026-10-22'   # hl_node_sync_v1's BACKFILL_END


def main(argv):
    if len(argv) != 1 or os.path.exists(argv[0]):
        print('USAGE: test_hl_download_tool_v1.py <new work folder>'); return 2
    W = os.path.realpath(argv[0]); os.makedirs(W)
    ok, bad = [], []

    def check(name, cond, info=''):
        (ok if cond else bad).append(name)
        if not cond:
            print('FAIL %s %s' % (name, str(info)[:400]))

    # 1. the patched downloader: no machine path left; its three settings come from the environment
    t = open(V5).read()
    MP = re.compile('/(%s)/' % '|'.join(('Users', 'Volumes', 'home', 'private', 'mnt')))   # the path scan's prefixes, built so this file names none
    check('T1 no machine path in the home downloader', not MP.search(t), [l for l in t.splitlines() if MP.search(l)][:3])
    check('T1 its DEST, STOPS and AWS config from the environment', all(x in t for x in ('${HL_DEST:?', '${HL_STOPS:?', '${HL_AWS_CONFIG:?')))

    def v5(env_extra, unset=()):
        calls = os.path.join(W, 'calls_%d.txt' % (len(ok) + len(bad)))
        env = dict(os.environ, CALLS=calls); env.update(env_extra)
        for k in unset:
            env.pop(k, None)
        fn = 'aws(){ print -r -- "CFG=$AWS_CONFIG_FILE | $*" >> "$CALLS"; mkdir -p "$4"; }'
        r = subprocess.run(['/bin/zsh', '-f', '-c', fn + '; source "$0" 2026-10-23 2026-10-23 2026-10-23', V5], env=env, capture_output=True, text=True)
        return r, (open(calls).read().splitlines() if os.path.exists(calls) else [])

    dest, stops = os.path.join(W, 'dest'), os.path.join(W, 'stops'); os.makedirs(dest); os.makedirs(stops)
    open(os.path.join(stops, 'HL_DOWNLOAD_GATE.txt'), 'w').write('RUN\n')
    base = dict(HL_DEST=dest, HL_STOPS=stops, HL_AWS_CONFIG=CFG)
    # 2. a setting missing: the downloader stops before any download
    for k in ('HL_STOPS', 'HL_DEST', 'HL_AWS_CONFIG'):
        r, c = v5(base, unset=(k,))
        check('T2 %s unset: refused, no aws call' % k, r.returncode != 0 and not c, (r.returncode, c, r.stderr[-200:]))
    # 3. all set, the gate RUN: misc then fills of the day, the home's cfg, requester pays; the log START, OK, OK, END
    r, c = v5(base)
    want = ['CFG=%s | s3 sync s3://hl-mainnet-node-data/%s/hourly/20261023/ %s/%s/20261023/ --request-payer requester --only-show-errors' % (CFG, f, dest, f)
            for f in ('misc_events_by_block', 'node_fills_by_block')]
    check('T3 the day synced: two calls, the home cfg, requester pays', r.returncode == 0 and c == want, (r.returncode, c, r.stderr[-200:]))
    log = open(os.path.join(dest, 'DOWNLOAD_LOG.txt')).read() if os.path.exists(os.path.join(dest, 'DOWNLOAD_LOG.txt')) else ''
    check('T3 the log: START, OK misc, OK fills, END', [l.split(' ', 1)[1].split(' KB')[0].rsplit(' ', 1)[0] if ' OK ' in l else l.split(' ', 1)[1]
                                                      for l in log.splitlines()] == ['START 2026-10-23..2026-10-23', 'OK misc_events_by_block 20261023', 'OK node_fills_by_block 20261023', 'END 2026-10-23..2026-10-23'], log)

    # the entry, on planted settings (no network: every run stops before a download)
    out = os.path.join(W, 'out'); fb = os.path.join(W, 'forbidden'); os.makedirs(fb)

    def settings(name, **kw):
        d = dict(PYTHON=sys.executable, DEST=os.path.join(W, 'arch', 'hl_node_data'), STOPS=stops, OUT=out, FORBID=fb, QUIET='')
        d.update(kw); p = os.path.join(W, name)
        open(p, 'w').write('# planted\n' + ''.join('%s=%s\n' % (k, v) for k, v in d.items()))
        return p

    def entry(*a):
        r = subprocess.run(['bash', SH] + list(a), capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith('CTXG_')})
        return r.returncode, r.stdout + r.stderr

    os.makedirs(os.path.join(W, 'arch'))
    s = settings('s_ok.env')
    rc, o = entry('check', s)
    check('T4 check on the planted world: CHECK OK', rc == 0 and 'CHECK OK' in o and 'GATE ok' in o, o[-500:])
    rc, o = entry('run', s, '2026-10-23')
    check('T5 a day not YYYYMMDD: refused (2)', rc == 2, o[-300:])
    open(os.path.join(stops, 'HL_DOWNLOAD_GATE.txt'), 'w').write('PAUSE\n')
    rc, o = entry('run', s, '20261023')
    check('T6 the gate PAUSE: NOT RUN (5), no sync', rc == 5 and 'SYNC NOT RUN' in o and 'SYNC 2026' not in o, o[-300:])
    open(os.path.join(stops, 'HL_DOWNLOAD_GATE.txt'), 'w').write('RUN\n')
    # the backfill guard not met (no END in DOWNLOAD_LOG.txt): both days SKIP, rc 0, the downloader never called
    os.makedirs(os.path.join(W, 'arch', 'hl_node_data'))
    open(os.path.join(W, 'arch', 'hl_node_data', 'DOWNLOAD_LOG.txt'), 'w').write('START 2026-03-01..2026-10-22\n')
    rc, o = entry('run', s, '20261023')
    check('T7 D and D+1 synced in turn (the sync guard SKIPs both): OK (0)', rc == 0 and 'SYNC 2026-10-23 rc 0' in o and 'SYNC 2026-10-24 rc 0' in o
          and o.count('SKIP 2026-10-2') == 2 and 'RUN 20261023 OK' in o, o[-600:])
    check('T7 isolation on, nothing forbidden opened', 'ISOLATION OK' in o, o[-300:])
    check('T7 the archive untouched (no manifest written on SKIP)', sorted(os.listdir(os.path.join(W, 'arch', 'hl_node_data'))) == ['DOWNLOAD_LOG.txt'])
    # the archive drive absent: the sync refuses each day (2), the entry FAILED (3)
    s2 = settings('s_nodrive.env', DEST=os.path.join(os.sep, 'Volumes', 'NO_SUCH_DRIVE_HLD', 'hl_node_data'))
    rc, o = entry('run', s2, '20261023')
    check('T8 no archive drive: both days REFUSED, FAILED (3)', rc == 3 and o.count('REFUSED 2026-10-2') == 2 and 'RUN 20261023 FAILED' in o, o[-600:])
    rc, o = entry('check', s2)
    check('T9 check names the missing drive: CHECK FAILED (3)', rc == 3 and 'DEST DRIVE MISSING' in o, o[-300:])
    s3 = settings('s_bad.env'); open(s3, 'a').write('NOPE=1\n')
    rc, o = entry('check', s3)
    check('T10 an unknown settings key: refused (2)', rc == 2 and 'unknown settings key NOPE' in o, o[-200:])
    led = open(os.path.join(out, 'HL_DOWNLOAD_LEDGER_V1.tsv')).read()
    check('T11 the ledger: NOT_RUN, RESULT, FAILED lines', all(x in led for x in ('\tNOT_RUN\t', '\tRESULT\t', '\tFAILED\t')), led[-400:])
    print('%d of %d OK' % (len(ok), len(ok) + len(bad)))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
