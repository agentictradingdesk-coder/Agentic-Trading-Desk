"""ll_l1_inputs.py (Live/live_layer V1.4, LIVE4_LL 6 Nov 2026; ARCHITECTURE.md V1.4 3.1 V4-R1, 5.1; layer L1): THE INPUT KINDS of the
live layer and the start's refusal of any OUTSIDE input (18:28Z: history only to load the state).
Every path the settings name has a kind (KINDS): LIVE (the recorder), RELEASE (this release home: code, tree/, settings/data/, history/),
OWN (this tool's day store, state, spill, export, bands cache). A path is OUTSIDE when
  - it is, or is under, a folder of the settings' outside_roots (the research stores, the dev trees, the work folders: machine paths live
    in the settings only);
  - its last part is 'lab_days' (the BUILT store's name, the seal's own rule: never a live input);
  - an OWN bands root is not the settings' out_root;
  - the settings name outside_roots (the rendered service's always do: bin/render_v1.py refuses an empty OUTSIDE_ROOTS) and a RELEASE key
    resolves outside this home, or a LIVE or OWN key resolves inside it (planted test worlds name no outside_roots: the rules above hold).
The env names the copies read when no settings value is given (ENV_CHECKED) are judged the same way; a name whose kind is None is refused
whenever it is set (no live reader may use it). check() raises ValueError('SETTINGS ERROR OUTSIDE ...') naming every OUTSIDE input: the
start is refused (rc 2), never run on an outside read. classify() gives the rows (key, path, kind, verdict) for the start line and tests.
V1.4.1 (LIVE4_LL 6 Nov 2026; REVIEW_V1_4_R1 A1, A10): ONE RULE, THE LIVE KIT'S (lk_l1_settings, vendored, pinned: ll_l2_pins.load_kit).
STRICT is the default (check(..., strict=True); the entry and render never pass strict=False; planted test worlds opt out by name):
  - outside_roots (the deny list), live_roots (the recorder) and own_roots (this tool's stores) must each be given, else NO_*_ROOTS;
  - every path is classified by the kit's classify() over {OUTSIDE: outside_roots, RELEASE: [this home], LIVE: live_roots, OWN:
    own_roots} (the longest root that holds it wins; roots are folders) and must be of its own kind: an OWN or LIVE store that is in
    no allowed root (another research store, a work folder) is refused even when no deny root names it (the ALLOW list, R1 A1b);
  - a path that is not absolute is refused (the kit admit's RELATIVE_PATH rule); the 'lab_days' name rule and bands_root = out_root stay;
  - a1_roster_switch.dir has its kind (RELEASE), as every other settings path (R1 A1a).
strict=False (planted worlds, tests only): V1.4's rules (an outside root, lab_days, bands_root, an env name with no live reader).
SEED DAYS (LIVE4 judge 23:4xZ: never in the release): when this home holds history/SEED_DAYS_MANIFEST.tsv and the bands are on, a strict
start needs seed_days (an OWN store) and that store must match the manifest file by file (ll_l0_base.check_store: MISSING, CHANGED,
EXTRA named; checked once per process and store); else SEED_DAYS refusals. This is the one place that opens files (the store's).
Otherwise nothing here opens a file: paths are compared by os.path.realpath only."""
import os
from ll_l0_base import check_store
from ll_l1_paths import load_kit

LIVE, RELEASE, OWN, OUTSIDE = 'LIVE', 'RELEASE', 'OWN', 'OUTSIDE'
KINDS = {'feed_root': LIVE, 'roster_csv': RELEASE, 'a1_roster_dir': RELEASE, 'bands_seed': RELEASE, 'feed_code': RELEASE,
         'out_root': OWN, 'state_dir': OWN, 'spill_dir': OWN, 'export_dir': OWN, 'a1_roster_switch.dir': RELEASE,
         'seed_days': OWN}                                                             # V1.4.1: the seed DAYS store (LIVE4 judge 23:4xZ)   # V1.4.1: the switch's folder
ENGINE_KINDS = {'c22': RELEASE, 'alarms': RELEASE, 'a1_roster': RELEASE, 'lab3': RELEASE, 'bands_seed': RELEASE,
                'bands_cache': OWN, 'bands_root': OWN, 'bands_seed_days': OWN}
ENV_CHECKED = {'LIVELAYER_LAB_DAYS': None, 'LAB3_PCT_ROOT': None, 'LAB3_PCTX_ROOT': None, 'LAB3_ROOT': None,
               'LIVELAYER_A1_ROSTER_DIR': RELEASE, 'LIVELAYER_REAL_ROOT': OWN, 'LIVELAYER_FEED_ROOT': LIVE,
               'LIVELAYER_C22': RELEASE, 'LIVELAYER_SCOUT_ALARMS': RELEASE, 'LIVELAYER_LAB3': RELEASE, 'LIVELAYER_FEED_CODE': RELEASE,
               'LIVELAYER_E_PX2': RELEASE, 'LIVELAYER_PRODUCERS': RELEASE, 'LIVELAYER_NAUTILUS': RELEASE, 'LIVELAYER_PRICE_MAKER': RELEASE,
               'LIVELAYER_CARDS': RELEASE, 'LIVELAYER_ALARMS': RELEASE, 'LIVELAYER_ENGINE': RELEASE}
ROOT_KEYS = (('outside_roots', 'NO_OUTSIDE_ROOTS'), ('live_roots', 'NO_LIVE_ROOTS'), ('own_roots', 'NO_OWN_ROOTS'))
BUILT_NAME = 'lab_days'
SEED_MANIFEST = os.path.join('history', 'SEED_DAYS_MANIFEST.tsv')
_STORE_OK = {}


def release_home():
    """this release home: the folder above code/"""
    return os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


def _folder(r):
    """a root as the kit reads it: a folder (trailing '/'), real path"""
    return os.path.realpath(r).rstrip('/') + '/'


def roots(s, home):
    """{kind: [folder roots]} for the kit's classify(): the settings' three lists and this home as RELEASE"""
    return {OUTSIDE: [_folder(r) for r in (s.get('outside_roots') or ()) if r], RELEASE: [_folder(home)],
            LIVE: [_folder(r) for r in (s.get('live_roots') or ()) if r], OWN: [_folder(r) for r in (s.get('own_roots') or ()) if r]}


def verdict(path, kind, home, outside_roots=(), by_kind=None):
    """'' when path is of its kind, else the reason it is refused (by_kind: strict, the kit's classify over the four root lists)"""
    LK = load_kit('lk_l1_settings')
    if kind is None:
        return 'set, but no live reader may use it'
    if not str(path).startswith('/'):
        return ''                                                         # named by the kit's admit (RELATIVE_PATH) in check()
    if os.path.basename(os.path.realpath(path).rstrip('/')) == BUILT_NAME:
        return 'the BUILT store (lab_days)'
    if by_kind is not None:
        got = LK.classify(path, by_kind)
        if got == kind:
            return ''
        if got == OUTSIDE:
            return 'under an outside root'
        if kind == RELEASE:
            return 'a RELEASE input outside this release home (%s)' % got
        if got == RELEASE:
            return 'a %s input inside the release home' % kind
        return 'a %s input in no allowed %s root (%s; the allow list: %s)' % (kind, kind, got, 'live_roots' if kind == LIVE else 'own_roots')
    if outside_roots and LK.under(LK.norm(path), [_folder(r) for r in outside_roots]):
        return 'under an outside root'
    return ''


def classify(s, home=None, environ=None, strict=True):
    """[(key, path, kind, why)] of every path the loaded settings s (ll_l1_settings.load_settings) and the env name; why '' = fine"""
    home = home or release_home(); env = os.environ if environ is None else environ
    outs = [r for r in (s.get('outside_roots') or ()) if r]
    bk = roots(s, home) if strict else None
    out = []
    vals = {k: s.get(k) for k in KINDS if '.' not in k}
    sw = s.get('a1_roster_switch')
    if isinstance(sw, dict) and sw.get('dir'):
        vals['a1_roster_switch.dir'] = sw['dir']
    for k, kind in sorted(KINDS.items()):
        if vals.get(k):
            out.append((k, vals[k], kind, verdict(vals[k], kind, home, outs, bk)))
    eng = s.get('engine') or {}
    for k, kind in sorted(ENGINE_KINDS.items()):
        v = eng.get(k)
        if isinstance(v, str) and v:
            why = verdict(v, kind, home, outs, bk)
            if k == 'bands_root' and not why and s.get('out_root') and os.path.realpath(v) != os.path.realpath(s['out_root']):
                why = 'the bands root is not out_root (the own day store)'
            out.append(('engine.' + k, v, kind, why))
    for k, v in sorted((s.get('env') or {}).items()):
        out.append(('env.' + k, v, RELEASE, verdict(v, RELEASE, home, outs, bk)))
    for k, kind in sorted(ENV_CHECKED.items()):
        v = env.get(k)
        if v:
            out.append(('ENV ' + k, v, kind or 'NONE', verdict(v, kind, home, outs, bk)))
    return out


def check(s, home=None, environ=None, strict=True, stores=True):
    """the start's guard: raises ValueError naming every refused input; returns the rows when all are fine. strict (the default, the
    entry and render): the three root lists must be given and every path must be of its kind by the kit's classify (V1.4.1)"""
    LK = load_kit('lk_l1_settings')
    bad = []
    if strict:
        bad += ['%s (%s is empty: a start without it is refused, REVIEW_V1_4_R1 A1)' % (code, k) for k, code in ROOT_KEYS if not [r for r in (s.get(k) or ()) if r]]
    rows = classify(s, home, environ, strict)
    bad += LK.admit({k: str(p) for k, p, kind, why in rows}, {k: (LIVE, '') for k, p, kind, why in rows}, [])   # the kit's RELATIVE_PATH rule
    bad += ['%s=%s (%s)' % (k, p, why) for k, p, kind, why in rows if why]
    bad += seed_days_refusals(s, home or release_home(), strict) if stores else []   # render names the path's kind only; the start checks the store
    if bad:
        raise ValueError('SETTINGS ERROR OUTSIDE input refused (V1.4.1, ll_l1_inputs on the live kit): %s' % '; '.join(bad))
    return rows


def seed_days_refusals(s, home, strict=True):
    """V1.4.1: the seed DAYS store against the release manifest -> refusal lines ([] = fine or not asked)"""
    man = os.path.join(home, SEED_MANIFEST)
    store = s.get('seed_days') or (s.get('engine') or {}).get('bands_seed_days')
    bands = bool((s.get('engine') or {}).get('bands'))
    if not os.path.isfile(man):
        return []
    if not store:
        return ['NO_SEED_DAYS (bands on, this release holds %s, seed_days not given)' % SEED_MANIFEST] if (strict and bands) else []
    key = (os.path.realpath(store), os.path.getmtime(man))
    if key not in _STORE_OK:
        _STORE_OK[key] = check_store(store, man, skip=('SEED_DAYS_MANIFEST.tsv',))
    return ['SEED_DAYS %s does not match %s: %s' % (store, SEED_MANIFEST, '; '.join(_STORE_OK[key]))] if _STORE_OK[key] else []
