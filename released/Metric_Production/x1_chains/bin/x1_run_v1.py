#!/usr/bin/env python3
"""x1_run_v1.py (Metric_Production / x1_chains V1.0, LAYERS 30 Oct 2026): runs the X1 chains of ONE day in this process tree, without
the runner, with the SAME commands and arguments as the jobs chains_v10 files (its job bodies), taken from the tool's own copy of
chains_v10 (its CHAINS, COMBO, groups, seed3, TARDIS, AGG). Called by x1_chains.sh run, after x1_env.sh (the settings) is sourced.
  LIGHT chain (LIQX, RETX): addon_day_v3 --from D --to D --producers <file> --x1 $CH --tmp $CH/tmp_<tag> --raw $CH/raw --tardis T
      --rosters $X1T_ROSTERS --workers 1 --arrow-threads 4 --chunk 1 --lab-days LD --lab-out LD --lab3-code tree/team/LAB3/code (cwd $CH)
  SPLIT chain (COMBO3, POSX1, FLOWX): seed3 (COMBO3, POSX1; cp -n: kept when there), --stage plan --parts 13, --stage a --day D --part K
      for every part of PLAN.json not done (PAR at once), --stage b --b-max-days 0; FLOWX's b loops through flowx_accept_v1 on rc 3
      (LAB1 rule (a)), as file_b's job does; a day accepted once in the run and failing again stops the loop (another failure, named).
      POSX1 runs before FLOWX (LAB1 22:30:29Z).
  python3 -B x1_run_v1.py <D> <chains, comma> <run folder> <PAR> <tardis root>   exit 0 every chain rc 0 and its parts written; 3 else"""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

TREE = os.environ['X1T_TREE']
sys.path.insert(0, os.path.join(TREE, 'team', 'LAYERS', 'scripts', 'producers_v6'))
import chains_v10 as C  # noqa: E402  (the tool's copy: FX = the tree, the stores from the settings)

AD = os.path.join(TREE, 'team', 'LAYERS', 'scripts', 'producers_v6', 'addon_day_v3.py')
FA = os.path.join(TREE, 'team', 'LAYERS', 'scripts', 'flowx_v1', 'flowx_accept_v1.py')
L3 = os.path.join(TREE, 'team', 'LAB3', 'code')
ORDER = ('COMBO3', 'LIQX', 'RETX', 'POSX1', 'FLOWX')


def sha16(p):
    import hashlib
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def run(cmd, log, cwd, env):
    with open(log, 'a') as f:
        f.write('[%s] RUN %s\n' % (time.strftime('%H:%M:%SZ', time.gmtime()), ' '.join(cmd))); f.flush()
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=cwd, env=env).returncode
        f.write('[%s] rc %d\n' % (time.strftime('%H:%M:%SZ', time.gmtime()), r))
    return r


def chain(P, D, O, par, tardis, say):
    gs = C.groups(P); CH = C.ch(P); py = os.environ['PY']
    for d in ('tmp', 'tmp_split'):
        os.makedirs(os.path.join(CH, d), exist_ok=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', OMP_NUM_THREADS='1', TMPDIR=os.path.join(CH, 'tmp'))
    if P == 'FLOWX':
        env['VOLAT_AGGTRADES'] = os.environ['X1T_AGGTRADES']             # C.AGG: FLOWX only, as chains_v10's jobs
    for g in gs:
        f, want = C.CHAINS[g][1], C.CHAINS[g][2]
        if sha16(f) != want:
            say('%s: PRODUCER FILE CHANGED %s %s (want %s): stop' % (P, g, sha16(f), want)); return 9
    log = os.path.join(O, '%s.log' % P)
    if P not in C.COMBO and P in C.CHAINS and P not in ('FLOWX',):         # LIGHT: one addon_day call over the day (chains_v10 body())
        cmd = [py, '-B', AD, '--from', D, '--to', D, '--producers', C.CHAINS[P][1], '--x1', CH, '--tmp', os.path.join(CH, 'tmp_run_%s' % os.path.basename(O)),
               '--raw', os.path.join(CH, 'raw'), '--tardis', tardis, '--rosters', os.environ['X1T_ROSTERS'], '--workers', '1', '--arrow-threads', '4',
               '--chunk', '1', '--lab-days', C.LD, '--lab-out', C.LD, '--lab3-code', L3]
        return run(cmd, log, CH, env)
    A = ['--producers', ','.join(C.CHAINS[g][1] for g in gs), '--x1', CH, '--tmp', os.path.join(CH, 'tmp_split'), '--raw', os.path.join(CH, 'raw'),
         '--tardis', tardis, '--rosters', os.environ['X1T_ROSTERS'], '--workers', '1', '--arrow-threads', '4', '--chunk', '1',
         '--lab-days', C.LD, '--lab-out', C.LD, '--lab3-code', L3]
    if P in C.SEEDED:                                                     # the plan job's seed3 (cp -n)
        r = run(['/bin/bash', '-c', 'set -u; CH=%s\n%s' % (CH, C.seed3(P))], log, CH, env)
        if r:
            say('%s seed3 rc %d' % (P, r)); return r
    r = run([py, '-B', AD, '--stage', 'plan', '--parts', '13', '--from', D, '--to', D] + A, log, CH, env)
    if r:
        say('%s plan rc %d' % (P, r)); return r
    pl = os.path.join(CH, 'tmp_split', 'day=%s' % D, 'PLAN.json')
    ks = [K for K in sorted(json.load(open(pl))['parts'], key=int) if not os.path.isfile(os.path.join(CH, 'tmp_split', 'day=%s' % D, 'parts', K, 'PART.json'))]

    def one(K):
        return K, run([py, '-B', AD, '--stage', 'a', '--day', D, '--part', K, '--from', D, '--to', D] + A, os.path.join(O, '%s_a%s.log' % (P, K)), CH, env)
    with ThreadPoolExecutor(max_workers=par) as ex:
        bad = [(K, r) for K, r in ex.map(one, ks) if r]
    say('%s plan + %d a parts (%d at once): %s' % (P, len(ks), par, 'all rc 0' if not bad else 'FAILED %s' % bad))
    if bad:
        return 3
    accepted = set()
    for p in range(60 if P == 'FLOWX' else 1):
        r = run([py, '-B', AD, '--stage', 'b', '--b-max-days', '0', '--from', D, '--to', D] + A, log, CH, env)
        if P != 'FLOWX' or r != 3:
            break
        fj = os.path.join(CH, 'tmp_split', 'FAILED.json')
        try:
            fd = json.load(open(fj)).get('FLOWX', '')
        except (OSError, ValueError):
            fd = ''
        if not fd:
            say('FLOWX b rc 3, FAILED.json names no FLOWX day: stop'); break
        if str(fd) in accepted:
            say('FLOWX b rc 3 again on %s, accepted earlier in this run: another failure, stop (FAILED.json kept)' % fd); break
        ra = run([py, '-B', FA, 'accept', '--x1', CH, '--tmp', os.path.join(CH, 'tmp_split'), '--day', str(fd)], log, CH, env)
        if ra:
            say('FLOWX_HELD %s (accept rc %d)' % (fd, ra)); break
        os.rename(fj, fj + '.aside_LAYERS_accepted_%s_%s' % (fd, time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())))
        accepted.add(str(fd))
        say('FLOWX_ACCEPTED %s pass %d' % (fd, p + 1))
    if r == 4:
        say('%s b rc 4 (parts not all done)' % P); return 3
    return r


def main(a):
    if len(a) != 5:
        print(__doc__.split('\n\n')[0]); return 2
    D, chains, O, par, tardis = a
    par = int(par)
    want = [c for c in chains.split(',') if c]
    bad = [c for c in want if c not in ORDER]
    if bad:
        print('REFUSED: unknown chain %s (known %s)' % (bad, ','.join(ORDER))); return 2
    def say(s):
        print(s, flush=True)
        open(os.path.join(O, 'RESULT.txt'), 'a').write(s + '\n')
    rc = 0
    for P in [c for c in ORDER if c in want]:
        t0 = time.time(); r = chain(P, D, O, par, tardis, say)
        parts = ['X1.%s %s' % (g, 'built' if os.path.isfile(os.path.join(C.LD, 'day=%s' % D, 'X1.%s' % g, 'index.json')) else 'NOT BUILT') for g in C.groups(P)]
        say('CHAIN %s rc %d in %.0f s | %s' % (P, r, time.time() - t0, ', '.join(parts)))
        if r or any('NOT BUILT' in x for x in parts):
            rc = 3
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
