"""ll_l1_settings.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 6.1, layer L1): THE SHADOW'S SETTINGS, moved
verbatim from livelayer_v1_shadow_v18.py (V1.1 lines 126-130 and 183-211): DEFAULTS (every key the settings json may hold; an unknown
key is refused), ENV_REQUIRED and ENV_ALLOWED (LAB1 MUST 16:13:03Z: the env block's folders, set in this process before anything reads
them and passed to the seal child), load_settings(cfg) and roster(csv path). The entry (livelayer_v1_shadow_v18.py, D1) imports
load_settings and roster from here; their names stay readable on the entry module too (SH.load_settings, SH.roster).
REFUSES (ValueError, 'SETTINGS ERROR ...'): an unknown key; feed_root, roster_csv or state_dir missing; an env key unknown or missing; an
env value that is not a folder. DEFAULTS' out_root is the Mac's live root (a machine path, PATH_ALLOW.tsv; the rendered settings always
name it)."""
import csv, os

DEFAULTS: dict = dict(feed_root=None, roster_csv=None, out_root='${HOME_DIR}/volat_store/lab_days_live', state_dir=None, spill_dir=None,
                export_dir=None, poll_s=0.25, ckpt_s=60, max_gap_s=120, seal_at_s=300, status_s=60, run_s=None, w_default_us=250_000, feed_code=None,
                a1_roster_dir=None, batch_s=0.1, match_wait_s=10.0, python=None, seal_nice=10, engine={}, env={}, ram_alarm_mb=2048, a1_roster_switch=None, w_floor_us=0, w_cap_us=0, ckpt_fork=True, planned_max_gap_s=7200,
                bands_seed=None, outside_roots=[],   # V1.4: the band seed (RELEASE history/) and the folders no input may be under (ll_l1_inputs)
                live_roots=[], own_roots=[], seed_days=None)   # V1.4.1: seed_days = the OWN store of the seed DAYS (manifest in history/)         # V1.4.1 (R1 A1b): the ALLOW lists: the recorder's folders (LIVE) and this tool's stores (OWN)
ENV_REQUIRED = ('LIVELAYER_C22', 'LIVELAYER_SCOUT_ALARMS', 'LIVELAYER_LAB3', 'LIVELAYER_FEED_CODE')   # LAB1 MUST 16:13:03Z
ENV_ALLOWED = ENV_REQUIRED + ('LIVELAYER_E_PX2',)


def load_settings(cfg):
    bad = sorted(set(cfg) - set(DEFAULTS))
    if bad:
        raise ValueError('SETTINGS ERROR unknown keys %s' % bad)
    s = dict(DEFAULTS); s.update(cfg)
    for k in ('feed_root', 'roster_csv', 'state_dir'):
        if not s[k]:
            raise ValueError('SETTINGS ERROR %s missing' % k)
    env = dict(s['env'] or {})
    bad = sorted(set(env) - set(ENV_ALLOWED))
    miss = [k for k in ENV_REQUIRED if not env.get(k)]
    if bad or miss:
        raise ValueError('SETTINGS ERROR env: unknown %s, missing %s (LAB1 MUST 16:13:03Z: %s)' % (bad, miss, ', '.join(ENV_REQUIRED)))
    nodir = [k for k, v in sorted(env.items()) if not os.path.isdir(v)]
    if nodir:
        raise ValueError('SETTINGS ERROR env: not a folder %s' % ['%s=%s' % (k, env[k]) for k in nodir])
    os.environ.update(env)                                        # read later by the alarms, the PRICE rule, lab3, the feed; the child inherits
    if not s['feed_code']:
        s['feed_code'] = env['LIVELAYER_FEED_CODE']
    return s


def roster(path):
    """{coin: (usdt symbol, usdc symbol or None)} from a ROSTER csv (lines starting # skipped; columns coin, binance_symbol)"""
    out = {}
    for r in csv.DictReader(l for l in open(path) if not l.startswith('#')):
        sym = r.get('binance_symbol') or r['coin'] + 'USDT'
        out[r['coin']] = (sym, sym[:-4] + 'USDC' if sym.endswith('USDT') else None)
    return out
