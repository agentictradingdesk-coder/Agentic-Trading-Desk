"""render_v1.py (Live/live_layer V1.0, LIVE4 30 Oct 2026; TEST, NOT REVIEWED): writes this machine's files for the live layer's shadow
service from the settings, all pointing at this home. Called by `live_layer.sh render` (values as S_<KEY>, the home as LL_HOME).
Nothing is installed, loaded or started: the files are written to the run folder only.
  python3 -B bin/render_v1.py <run folder>
Writes into <run folder>:
  settings_shadow.json   the shadow's settings: the home's copy tree/team/LIVELAYER/launchd/settings_shadow_v8.json (the one installed
                         on 30 Oct) with every path replaced: data paths from the settings, code folders (engine.c22 and the 'env'
                         block the shadow requires) from this home; every other key unchanged
  launchd/com.volat.livelayer_shadow.plist   the service as it runs on 30 Oct (installed_20261030/), with this home's script (V1.2:
                         code/livelayer_v1_shadow_v21.py, WorkingDirectory code/), this
                         machine's python, LOG_DIR, and the environment the patched copies read (LIVELAYER_LAB_DAYS, LIVELAYER_REAL_ROOT,
                         LAB3_PCT_ROOT / LAB3_PCTX_ROOT / LAB3_ROOT when set)
  START.txt              the command line, for a hand start or a review
V1.4 (LIVE4_LL 6 Nov 2026): the rosters and the band seed are RELEASE files of this home (settings/data/coin_roster/ROSTER_*.csv, the one
file; settings/data/a1_roster/; history/PCT24_SEED_*.arrow, the one file); the settings carry outside_roots (OUTSIDE_ROOTS, colon
separated, required); the plist exports no LIVELAYER_LAB_DAYS and no LAB3_*_ROOT (removed from the installed plist's variables too); the
rendered settings and the plist's variables must pass ll_l1_inputs.check (the start's own guard), else REFUSED.
Exit 0 written; 2 refused (a value missing, a file exists, the template changed shape, an OUTSIDE input)."""
import json, os, plistlib, shlex, sys

KEYS = ('S_PYTHON', 'S_FEED_ROOT', 'S_OUT_ROOT', 'S_STATE_DIR', 'S_SPILL_DIR', 'S_BANDS_CACHE', 'S_LOG_DIR', 'S_OUTSIDE_ROOTS', 'S_LIVE_ROOTS', 'S_OWN_ROOTS', 'S_SEED_DAYS', 'LL_HOME')   # V1.4.1: the allow lists
OPTIONAL = ()
DROP_ENV = ('LIVELAYER_LAB_DAYS', 'LAB3_PCT_ROOT', 'LAB3_PCTX_ROOT', 'LAB3_ROOT', 'LIVELAYER_TEST_WORLD')   # V1.4.1: never a test world      # V1.4: the research stores, never a live input


def one(folder, pre, ext):
    """V1.4: the one release file of a kind in this home, or None"""
    got = sorted(n for n in os.listdir(folder) if n.startswith(pre) and n.endswith(ext)) if os.path.isdir(folder) else []
    return os.path.join(folder, got[0]) if len(got) == 1 else None


def write_new(p, data):
    if os.path.exists(p):
        raise SystemExit('REFUSED: %s exists' % p)
    with open(p, 'xb') as f:
        f.write(data)


def main(a):
    if len(a) != 1:
        print(__doc__); return 2
    out = os.path.abspath(a[0]); v = {k: os.environ.get(k, '') for k in KEYS + OPTIONAL}
    miss = [k for k in KEYS if not v[k]]
    if miss:
        print('REFUSED: values missing: %s' % ','.join(miss)); return 2
    if not os.path.isdir(out):
        print('REFUSED: no run folder %s' % out); return 2
    H = v['LL_HOME']; T = os.path.join(H, 'tree', 'team'); code = os.path.join(H, 'code')        # V1.2: the entry and its folder are code/
    tpl = os.path.join(T, 'LIVELAYER', 'launchd', 'settings_shadow_v8.json')
    s = json.load(open(tpl))
    need = {'feed_root', 'roster_csv', 'a1_roster_dir', 'out_root', 'state_dir', 'spill_dir', 'python', 'engine', 'env'}
    if need - set(s) or {'c22', 'bands_cache'} - set(s['engine']):
        print('REFUSED: %s changed shape (missing %s)' % (tpl, sorted(need - set(s)))); return 2
    rcsv = one(os.path.join(H, 'settings', 'data', 'coin_roster'), 'ROSTER_', '.csv'); a1d = os.path.join(H, 'settings', 'data', 'a1_roster')
    seed = one(os.path.join(H, 'history'), 'PCT24_SEED_', '.arrow')
    if rcsv is None or seed is None or not os.path.isdir(a1d):
        print('REFUSED: the release tables are not one each: coin roster %s, A1 rosters %s, band seed %s' % (rcsv, os.path.isdir(a1d), seed)); return 2
    s.update(feed_root=v['S_FEED_ROOT'], roster_csv=rcsv, export_dir=os.environ.get('S_EXPORT_DIR') or None, a1_roster_dir=a1d, out_root=v['S_OUT_ROOT'],
             state_dir=v['S_STATE_DIR'], spill_dir=v['S_SPILL_DIR'], python=v['S_PYTHON'], bands_seed=seed,
             outside_roots=[x for x in v['S_OUTSIDE_ROOTS'].split(':') if x], live_roots=[x for x in v['S_LIVE_ROOTS'].split(':') if x],
             own_roots=[x for x in v['S_OWN_ROOTS'].split(':') if x], seed_days=v['S_SEED_DAYS'])   # V1.4.1: the OWN seed DAYS store
    c22 = os.path.join(T, 'BED', 'scripts', 'cusum', 'frozen_c22_7e2a11d33f0ed7f4')
    s['engine']['c22'] = c22; s['engine']['bands_cache'] = v['S_BANDS_CACHE']
    env = {'LIVELAYER_C22': c22, 'LIVELAYER_SCOUT_ALARMS': os.path.join(T, 'RESEARCH', 'tools', 'alarms'),
           'LIVELAYER_LAB3': os.path.join(T, 'LAB3', 'code'), 'LIVELAYER_FEED_CODE': os.path.join(T, 'FEED', 'code'),
           'LIVELAYER_E_PX2': os.path.join(T, 'PRICES', 'code', 'e_px2')}
    unknown = set(s['env']) - set(env)
    if unknown:
        print('REFUSED: the template names env keys this render does not know: %s' % sorted(unknown)); return 2
    s['env'] = {k: env[k] for k in s['env']}
    js = os.path.join(out, 'settings_shadow.json')
    write_new(js, (json.dumps(s, indent=2) + '\n').encode())
    penv = {'OMP_NUM_THREADS': '1', 'PYTHONDONTWRITEBYTECODE': '1', 'LIVELAYER_REAL_ROOT': v['S_OUT_ROOT']}
    # V1.1 (LIVE4 30 Oct 18:3xZ): start from the plist AS INSTALLED (installed_20261030/) so every key it holds is kept (ProcessType
    # Interactive, RunAtLoad, ThrottleInterval 10, KeepAlive; V1.0 dropped the first three); paths and the variables above are this home's
    base = plistlib.load(open(os.path.join(T, 'LIVELAYER', 'launchd', 'installed_20261030', 'com.volat.livelayer_shadow.plist'), 'rb'))
    pl = dict(base); pl.update(Label='com.volat.livelayer_shadow', WorkingDirectory=code,
              ProgramArguments=[v['S_PYTHON'], '-B', os.path.join(code, 'livelayer_v1_shadow_v21.py'), '--settings', js],
              StandardOutPath=os.path.join(v['S_LOG_DIR'], 'shadow.out.log'), StandardErrorPath=os.path.join(v['S_LOG_DIR'], 'shadow.err.log'),
              EnvironmentVariables=dict({k: x for k, x in base.get('EnvironmentVariables', {}).items() if k not in DROP_ENV}, **penv))
    sys.path.insert(0, code)                                            # V1.4: the start's own guard on what was rendered
    import ll_l1_inputs as INP
    try:
        INP.check(dict(s, engine=dict(s['engine'], bands_root=s['out_root'])), home=H, environ=pl['EnvironmentVariables'], stores=False)   # V1.4.1: the seed store is checked by the start
    except ValueError as x:
        print('REFUSED: %s' % x); os.replace(js, js + '.refused'); return 2
    os.makedirs(os.path.join(out, 'launchd'), exist_ok=True)
    write_new(os.path.join(out, 'launchd', pl['Label'] + '.plist'), plistlib.dumps(pl))
    write_new(os.path.join(out, 'START.txt'), ('live layer shadow from home %s (rendered, not installed)\n\n%s (LaunchAgent)\n  cd %s && %s\n' % (
        H, pl['Label'], shlex.quote(code), ' '.join(shlex.quote(x) for x in pl['ProgramArguments']))).encode())
    print('RENDERED settings_shadow.json and 1 plist into %s' % out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
