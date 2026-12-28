#!/usr/bin/env python3
"""tools/plant_aim.py -- D2 THE AIM (CLEAN3_CATCH_PLAN_V1 s1; class C2 WRONG-TARGET CHECK). Flag F8909. PAPER (F258).
Reads the two registers and the stores; writes nothing canonical; receipts go where the caller says.

THE CLASS IT CATCHES: a check aimed at the wrong object, so it cannot fail informatively -- F8 passing on
a crash (F8844), a LIVE store checked against the WALK bridge (F8901), a checker compared to itself
(clean3_accept.py:46), a verdict that PASSES on nothing (g5_curve_rederive.py:70), an era chosen by
`else 'LIVE'` (ERA_DATA_LAW_V1 E5).

THE CONTRACT every check in the tree declares through:
    TARGET = declare(era=..., stores={key: (register_key_or_literal_template, edition_pointer_or_None)},
                     grain=..., name=...)
    R = resolve(TARGET, day)          # -> the resolved paths + what was read, or raises Refuse BY NAME
    run_check(cmd)                    # rc != 0 OR empty stdout -> CANNOT-CHECK-named, never PASS
    verdict(n, n_bad)                 # n == 0 -> EMPTY-PASS refusal, never PASS
    self_compare_guard(a, b)          # same file (sha-equal) -> SELF-COMPARE refusal unless self_test

THE REFUSALS, BY NAME (each is a Refuse whose .name is the word; str() is 'REFUSE <NAME>: detail'):
    ERA-UNDECLARED            the era is not in knowledge/PERIOD_REGISTER_V1.json (E1/E5: never a guess)
    WALK-DECLARED-NOT-BUILT   WALK is declared NAMED-EMPTY (CLEAN3_RULINGS_V1 E1 (2)) and cannot be read
    DAY-NOT-IN-ERA            the day is not in the era's declared day set
    STORE-UNDECLARED          the store key is in neither the register nor store_address.PENDING_HOMES
    NO-ARM<store,era>         the register declares the store but binds no root for this era (F2467)
    STORE-ABSENT              the resolved path does not exist (a broken symlink counts as absent)
    LITERAL-WHERE-REGISTERED  a literal path template names a store the register declares
    EDITION-POINTER-ABSENT / EDITION-HOME-ABSENT   the edition pointer is missing, or names a home that does not
                              exist (a pointer home that differs from the register arm is REPORTED, not refused:
                              the store-edition law is D3 THE POINTER's)
    CROSS-ERA                 a resolved store belongs to another era: by ERA_DATA_LAW_V1 s2:73 (the tape
                              law: LIVE's tape is KPATH, the bridge is WALK's), by its banner's era word,
                              or by its day-of-record; two stores of different eras is the same refusal
    GRAIN-UNDECLARED          the declaration names no grain
    CANNOT-CHECK-named        run_check: rc != 0 or empty stdout
    EMPTY-PASS                verdict: n == 0
    SELF-COMPARE              self_compare_guard: both operands are the same bytes

USAGE
  python3 tools/plant_aim.py resolve --era E --day D --grain G --store KEY[=POINTER] [--store ...] [--self-test] [--receipt P]
  python3 tools/plant_aim.py run [--receipt P] -- <cmd...>          # rc 0 only when the child rc 0 AND wrote stdout
  python3 tools/plant_aim.py verdict N N_BAD                         # prints the word; rc 0 PASS / 1 FAIL / 3 refusal
  python3 tools/plant_aim.py selfcmp A B [--self-test]
  python3 tools/plant_aim.py selftest [--out DIR]                    # the five bite proofs + the pass proof, receipted
rc: 0 resolved/PASS · 1 FAIL · 2 a named refusal · 3 CANNOT-CHECK.
"""
import os, sys, json, re, hashlib, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('U2_FORENSICS_ROOT') or os.path.dirname(HERE)   # UI2 home copy: the old tree's data root from the settings
if HERE not in sys.path:
    sys.path.insert(0, HERE)
FLAG = 'F8909'
HOMES_REL = os.path.join('tools', 'STORE_ERA_HOMES_V1.json')
PERIODS_REL = os.path.join('knowledge', 'PERIOD_REGISTER_V1.json')
ERA_WORDS = ('LIVE', 'DEC', 'WK1', 'WK2', 'JAN', 'MAR', 'HISTORY', 'WALK')
GRAINS_KNOWN = ('bar', 'minute', 'fire', 'position', 'day', 'seat-fire', 'byte', 'coin-bar', 'row', 'cell', 'seat-day')

# ERA_DATA_LAW_V1 s2:73 -- "the 1m tape | LIVE: KPATH transcribed by dq_cache from ../longmine/reg_klines_1m.jsonl |
# WALK: the download bridge (KLINES_1M_BRIDGE -> prep34_20260810/out) ... no check may cross them".
# The register binds KLINES_1M_BRIDGE to a LIVE root (prep34_20260810/out) for the walk's PREP; a LIVE-era CHECK that
# reads it is the F8901 cross-era read. This table is the law's arm in code; a row here is quoted, never inferred.
TAPE_LAW = {
    # OWNER RULING 20260908 (through the judge's audit AUDIT_LAYER0_20260908.md): on LIVE the 1-minute tape WITH VOLUME is
    # KLINES_1M_BRIDGE bridged from the archive zips (Expansion/volat_archive/live_klines_1m, tools/klmonth_bridge.py) -- the
    # tape the day-builders have read since July (the state builder reads qv/tbq from it); KPATH from ../longmine stays the
    # PRICE reference (no volume on any row). KLINES_1M_BRIDGE is therefore no longer forbidden on LIVE; WALK's wall is unchanged.
    'LIVE': {'tape': 'KPATH', 'source': '../longmine/reg_klines_1m.jsonl',
             'tape_volume': 'KLINES_1M_BRIDGE', 'source_volume': 'volat_archive/live_klines_1m (archive zips, bridged by tools/klmonth_bridge.py)',
             'forbidden': {},
             'cite': 'knowledge/architecture/ERA_DATA_LAW_V1.md:73 + s2b (owner ruling 20260908)'},
    'WALK': {'tape': 'KLINES_1M_BRIDGE', 'source': 'prep34_20260810/out',
             'forbidden': {'KPATH': 'LIVE', 'ENGINE_FLOW_PANEL': 'LIVE', 'EXIT_DECISIONS': 'LIVE', 'META_LABELS': 'LIVE'},
             'cite': 'knowledge/architecture/ERA_DATA_LAW_V1.md:73 + s1 (WALK admits nothing from the engine)'},
}


class Refuse(Exception):
    def __init__(self, name, detail):
        self.name, self.detail = name, detail
        super().__init__('REFUSE %s: %s' % (name, detail))


def sha16(p):
    return sha256_file(p)[:16]


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def _rel(p):
    try:
        return os.path.relpath(p, ROOT)
    except ValueError:
        return p


_CACHE = {}


def load_periods(root=ROOT):
    k = ('P', root)
    if k not in _CACHE:
        p = os.path.join(root, PERIODS_REL)
        if not os.path.exists(p):
            raise Refuse('ERA-UNDECLARED', '%s does not exist; no era can be declared without it' % PERIODS_REL)
        d = json.load(open(p))
        _CACHE[k] = (d.get('eras') or d.get('periods') or {}, d)
    return _CACHE[k]


def load_homes(root=ROOT):
    k = ('H', root)
    if k not in _CACHE:
        p = os.path.join(root, HOMES_REL)
        if not os.path.exists(p):
            raise Refuse('STORE-UNDECLARED', '%s does not exist; no store can be resolved without it' % HOMES_REL)
        d = json.load(open(p))
        if d.get('schema') != 'STORE_ERA_HOMES_V1' or not isinstance(d.get('stores'), dict):
            raise Refuse('STORE-UNDECLARED', '%s carries no STORE_ERA_HOMES_V1 stores mapping' % HOMES_REL)
        stores = dict(d['stores'])
        try:
            import store_address as SA                       # F7162: register-undeclared stores ONLY
            for s, blk in (getattr(SA, 'PENDING_HOMES', {}) or {}).items():
                stores.setdefault(s, blk)
        except Exception:                                    # noqa: BLE001 -- the resolver is optional here
            pass
        _CACHE[k] = (stores, d)
    return _CACHE[k]


# ----------------------------------------------------------------------------------------- declare
def declare(era, stores, grain, name=None, edition=None, self_test=False):
    """The TARGET block. Validates SHAPE only (no I/O): resolve() does the reading. stores = {key: spec}
    where spec is (register_key_or_literal_template, edition_pointer_or_None) or a bare string."""
    if not era or not isinstance(era, str):
        raise Refuse('ERA-UNDECLARED', 'declare() was given no era (E5: an unnamed era is a refusal, never LIVE)')
    if not grain or not isinstance(grain, str):
        raise Refuse('GRAIN-UNDECLARED', 'declare() was given no grain; name the unit the check counts (%s)' % ', '.join(GRAINS_KNOWN))
    if not isinstance(stores, dict) or not stores:
        raise Refuse('STORE-UNDECLARED', 'declare() was given no stores; a check that reads nothing checks nothing')
    norm = {}
    for key, spec in stores.items():
        if isinstance(spec, str):
            spec = (spec, None)
        if not (isinstance(spec, (tuple, list)) and len(spec) == 2 and isinstance(spec[0], str) and spec[0]):
            raise Refuse('STORE-UNDECLARED', 'store %r: spec must be (register_key_or_literal_template, edition_pointer_or_None), got %r' % (key, spec))
        norm[key] = (spec[0], spec[1])
    return {'flag': FLAG, 'name': name or '(unnamed check)', 'era': era, 'grain': grain, 'edition': edition,
            'stores': norm, 'self_test': bool(self_test), 'declared_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}


# ----------------------------------------------------------------------------------------- era / day
def era_days(era, root=ROOT):
    """-> the era's day list. ERA-UNDECLARED / WALK-DECLARED-NOT-BUILT by name."""
    eras, _ = load_periods(root)
    blk = eras.get(era)
    if blk is None:
        if era == 'WALK':
            raise Refuse('ERA-UNDECLARED', 'era WALK is not declared in %s (declared: %s). CLEAN3_RULINGS_V1 E1 (2) declares it '
                         'NAMED-EMPTY through the generator; until then every WALK read is this refusal, never LIVE (ERA_DATA_LAW_V1 E1/E5)'
                         % (PERIODS_REL, ', '.join(sorted(eras))))
        raise Refuse('ERA-UNDECLARED', 'era %r is not declared in %s (declared: %s); never a guess (E5)' % (era, PERIODS_REL, ', '.join(sorted(eras))))
    days = blk.get('days') if isinstance(blk, dict) else blk
    if not days:
        if era == 'WALK':
            raise Refuse('WALK-DECLARED-NOT-BUILT', 'era WALK is declared NAMED-EMPTY in %s (no day set, no store homes; CLEAN3_RULINGS_V1 E1 (2)-(3)): '
                         'the walk era is not built in CLEAN 3 and cannot be read' % PERIODS_REL)
        raise Refuse('ERA-UNDECLARED', 'era %r is declared in %s with NO day set' % (era, PERIODS_REL))
    return list(days)


def era_of_day(day, root=ROOT):
    """-> the sorted era labels whose day set holds the day (aliases collapse to the same extent)."""
    eras, _ = load_periods(root)
    return sorted(e for e, b in eras.items() if isinstance(b, dict) and day in (b.get('days') or []))


# ----------------------------------------------------------------------------------------- the store's own era
def read_store_era(path, root=ROOT):
    """What the STORE says about its era: (era_word_or_None, day_of_record_or_None, how). Reads the banner
    (a leading '# ' line of a csv), a sidecar json (<path>.generation.json / <stem>.json with an 'era' key), a json
    top-level 'era', or an npz 'era'/'day' key. Says what it read; an absent word is reported, never guessed."""
    how, word, dor = [], None, None
    try:
        if os.path.isdir(path):
            return None, None, 'dir: no banner read'
        low = path.lower()
        if low.endswith(('.csv', '.txt', '.tsv')):
            with open(path, 'r', errors='replace') as f:
                l1 = f.readline().rstrip('\n'); l2 = f.readline().rstrip('\n'); l3 = f.readline().rstrip('\n')
            if l1.startswith('#'):
                ws = sorted(set(re.findall(r'(?<![A-Za-z0-9_])(%s)(?![A-Za-z0-9_])' % '|'.join(ERA_WORDS), l1)))
                how.append('banner: %s' % (('era word(s) %s' % ','.join(ws)) if ws else 'no era word'))
                if len(ws) == 1:
                    word = ws[0]
                elif len(ws) > 1:
                    how.append('banner AMBIGUOUS (%d words) -> treated as no word' % len(ws))
                header, row1 = l2, l3
            else:
                how.append('banner: none (first line is the header)')
                header, row1 = l1, l2
            if header and row1:
                cols = header.split(',')
                if 'day' in cols:
                    v = row1.split(',')[cols.index('day')].strip().strip('"')
                    if re.match(r'^\d{8}$', v):
                        dor = v; how.append('day-of-record (first row, col day): %s' % v)
        elif low.endswith('.npz'):
            import numpy as np
            z = np.load(path, allow_pickle=True)
            if 'era' in z.files:
                word = str(z['era'].reshape(-1)[0]); how.append('npz key era: %s' % word)
            else:
                how.append('npz: no era key')
            if 'day' in z.files:
                v = str(z['day'].reshape(-1)[0]); how.append('npz key day: %s' % v)
                if re.match(r'^\d{8}$', v):
                    dor = v
        elif low.endswith('.json'):
            d = json.load(open(path))
            if isinstance(d, dict):
                if isinstance(d.get('era'), str):
                    word = d['era']; how.append('json era: %s' % word)
                else:
                    how.append('json: no era key')
                if isinstance(d.get('day'), str) and re.match(r'^\d{8}$', d['day']):
                    dor = d['day']; how.append('json day: %s' % dor)
        else:
            how.append('no banner convention for %s' % os.path.splitext(path)[1])
        if word is None:
            for sc in (path + '.generation.json', os.path.splitext(path)[0] + '.generation.json', os.path.splitext(path)[0] + '.json'):
                if sc != path and os.path.exists(sc):
                    try:
                        d = json.load(open(sc))
                    except Exception:                        # noqa: BLE001
                        continue
                    if isinstance(d, dict) and isinstance(d.get('era'), str):
                        word = d['era']; how.append('sidecar %s era: %s' % (os.path.basename(sc), word)); break
                    how.append('sidecar %s: no era key' % os.path.basename(sc))
                    break
    except Exception as e:                                   # noqa: BLE001
        how.append('UNREAD(%s: %s)' % (type(e).__name__, str(e)[:80]))
    if word == 'WK2':
        word = 'DEC'                                         # PERIOD_REGISTER aliases: WK2 -> DEC
    return word, dor, '; '.join(how) or 'nothing read'


# ----------------------------------------------------------------------------------------- resolve
def _literal_basename(tpl):
    return os.path.basename(tpl.replace('{day}', '%s').replace('<day>', '%s'))


def _path_for(blk, era, root, day, base_root):
    kind = blk.get('kind')
    arm = (blk.get('eras') or {}).get(era) or {}
    bn = arm.get('basename') or blk.get('basename') or ''
    if kind == 'per_day_file':
        return os.path.join(base_root, bn % day)
    if kind == 'era_day_dir_file':
        dd = arm.get('day_dir') or blk.get('day_dir') or '%s'
        return os.path.join(base_root, dd % day, bn % day)
    if kind == 'era_month_dir':
        return os.path.join(base_root, bn % day[:6])
    return os.path.join(base_root, bn) if bn else base_root  # pooled_file / era_flat_file / flat_dir_or_file / era_dir


def _pointer_home(pointer, root):
    pp = pointer if os.path.isabs(pointer) else os.path.join(root, pointer)
    if not os.path.exists(pp):
        raise Refuse('EDITION-POINTER-ABSENT', 'edition pointer %s does not exist; no home may be named by path in its place' % _rel(pp))
    try:
        ed = json.load(open(pp))
    except Exception as e:                                   # noqa: BLE001
        raise Refuse('EDITION-POINTER-ABSENT', 'edition pointer %s unreadable (%s)' % (_rel(pp), type(e).__name__))
    home = ed.get('home') if isinstance(ed, dict) else None
    if not home:
        raise Refuse('EDITION-HOME-ABSENT', 'edition pointer %s names no home' % _rel(pp))
    hp = os.path.join(root, home)
    if not os.path.isdir(hp):
        raise Refuse('EDITION-HOME-ABSENT', 'edition pointer %s names home %r which does not exist' % (_rel(pp), home))
    return hp, ed, pp


def _is_literal(spec):
    return ('/' in spec) or ('%s' in spec) or ('{day}' in spec) or spec.endswith(('.csv', '.npz', '.json', '.jsonl', '.parquet'))


def resolve(target, day, root=ROOT, self_test=None):
    """Resolve every declared store for the day. Returns the receipt dict; raises Refuse BY NAME otherwise."""
    if self_test is None:
        self_test = bool(target.get('self_test'))
    era, grain = target['era'], target['grain']
    if not grain:
        raise Refuse('GRAIN-UNDECLARED', 'the declaration names no grain')
    days = era_days(era, root)
    if day not in days:
        raise Refuse('DAY-NOT-IN-ERA', 'day %s is not in era %s (%d days %s..%s); a day is never resolved at an era it does not belong to (F2467)'
                     % (day, era, len(days), days[0], days[-1]))
    stores, _ = load_homes(root)
    reg_basenames = {}
    for s, blk in stores.items():
        bn = blk.get('basename')
        if bn:
            reg_basenames.setdefault(bn, []).append(s)
    law = TAPE_LAW.get(era, {})
    out = {'flag': FLAG, 'name': target['name'], 'era': era, 'day': day, 'grain': grain, 'era_days_n': len(days),
           'era_home': PERIODS_REL, 'store_home': HOMES_REL, 'self_test': self_test, 'stores': {},
           'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    eras_seen = {}
    for key, (spec, pointer) in target['stores'].items():
        rec = {'spec': spec, 'pointer': pointer}
        if _is_literal(spec):
            bn = _literal_basename(spec)
            hit = reg_basenames.get(bn)
            if hit:
                raise Refuse('LITERAL-WHERE-REGISTERED', 'store %r uses literal path %r but %s declares that basename as store %s; '
                             'address it by register key (F2467: no consumer addresses a registered store without resolving the era first)'
                             % (key, spec, HOMES_REL, ','.join(hit)))
            for s in law.get('forbidden', {}):
                sb = (stores.get(s) or {}).get('basename') or ''
                if sb and bn == sb:
                    raise Refuse('CROSS-ERA', 'store %r literal %r is %s, the %s-era tape; a %s check may not read it (%s)'
                                 % (key, spec, s, law['forbidden'][s], era, law['cite']))
            tpl = spec.replace('{day}', '%s').replace('<day>', '%s')
            if pointer:
                hp, ed, pp = _pointer_home(pointer, root)
                lb = _literal_basename(tpl)
                p = os.path.join(hp, lb % day if '%s' in lb else lb)
                rec.update(edition_home=_rel(hp), pointer_path=_rel(pp), how="literal basename under the edition pointer's home")
            else:
                p = tpl % day if '%s' in tpl else tpl
                p = p if os.path.isabs(p) else os.path.join(root, p)
                rec['how'] = 'literal (its basename is in none of the %d stores %s declares)' % (len(stores), HOMES_REL)
        else:
            blk = stores.get(spec)
            if blk is None:
                raise Refuse('STORE-UNDECLARED', 'store %r (key %r) is not declared in %s nor pending in store_address.PENDING_HOMES' % (spec, key, HOMES_REL))
            if spec in law.get('forbidden', {}):
                raise Refuse('CROSS-ERA', 'store %s is the %s-era tape and was declared for a %s-era check: WRONG-ERA %s %s != %s (E3); %s. '
                             'The %s tape is %s (source %s)' % (spec, law['forbidden'][spec], era, spec, law['forbidden'][spec], era,
                                                                law['cite'], era, law.get('tape'), law.get('source')))
            arm = (blk.get('eras') or {}).get(era)
            bound = sorted(e for e, a in (blk.get('eras') or {}).items() if a.get('root'))
            if pointer:
                hp, ed, pp = _pointer_home(pointer, root)
                same = bool(arm and arm.get('root') and os.path.normpath(os.path.join(root, arm['root'])) == os.path.normpath(hp))
                p = _path_for(blk, era, root, day, hp)
                rec.update(edition_home=_rel(hp), pointer_path=_rel(pp), edition=ed.get('edition') or ed.get('built_utc'),
                           register_root=(arm or {}).get('root'), kind=blk.get('kind'),
                           edition_vs_register='SAME-HOME' if same else 'EDITION-HOME-DIFFERS-FROM-REGISTER-ARM (named by pointer; the store-edition law is D3 THE POINTER\'s)',
                           how="register basename under the edition pointer's home")
            else:
                if arm is None or not arm.get('root'):
                    raise Refuse('NO-ARM<%s,%s>' % (spec, era), 'store %s has no root for era %s in %s (bound: %s). %s' %
                                 (spec, era, HOMES_REL, ', '.join(bound) or 'none',
                                  (arm or {}).get('unbound_reason', 'the register declares no arm at all')[:240]))
                p = _path_for(blk, era, root, day, os.path.join(root, arm['root']))
                rec.update(register_root=arm['root'], kind=blk.get('kind'), how='register %s arm %s' % (HOMES_REL, era))
        rec['path'] = _rel(p)
        if not os.path.exists(p):
            extra = ''
            q = p
            while q and q != os.path.dirname(q):
                if os.path.islink(q) and not os.path.exists(q):
                    extra = ' (broken symlink at %s -> %s)' % (_rel(q), os.readlink(q)); break
                q = os.path.dirname(q)
            raise Refuse('STORE-ABSENT', 'store %r resolved to %s which does not exist%s' % (key, _rel(p), extra))
        if os.path.isfile(p):
            rec['sha16'] = sha16(p)
            rec['bytes'] = os.path.getsize(p)
        word, dor, how = read_store_era(p, root)
        rec['banner_era'] = word
        rec['day_of_record'] = dor
        rec['era_read'] = how
        if word and word != era:
            raise Refuse('CROSS-ERA', 'store %r at %s: WRONG-ERA %s != %s -- its banner names era %s (read: %s); the check is declared %s (E3)'
                         % (key, _rel(p), word, era, word, how, era))
        if dor and dor != day:
            dor_eras = era_of_day(dor, root)
            if dor_eras and era not in dor_eras:
                raise Refuse('CROSS-ERA', 'store %r at %s: WRONG-ERA %s != %s -- its day-of-record %s belongs to era %s (read: %s); the check is declared %s'
                             % (key, _rel(p), '/'.join(dor_eras), era, dor, '/'.join(dor_eras), how, era))
            rec['day_of_record_note'] = 'file day %s != resolved day %s (same era)' % (dor, day)
        if word:
            eras_seen.setdefault(word, []).append(key)
        out['stores'][key] = rec
    if len(eras_seen) > 1:
        raise Refuse('CROSS-ERA', 'the declared stores resolve to files of different eras by banner: %s'
                     % '; '.join('%s -> %s' % (w, ','.join(k)) for w, k in sorted(eras_seen.items())))
    out['banner_eras_read'] = {w: k for w, k in eras_seen.items()}
    out['tape_law'] = {'era': era, 'tape': law.get('tape'), 'source': law.get('source'), 'cite': law.get('cite')} if law else None
    return out


def address(store, era, day, root=ROOT, pointer=None):
    """(register key, era, day) -> the ABSOLUTE path the register (or an edition pointer) names, with NO existence check --
    for censuses that must report an absent store as a named row rather than refuse the run. Refuses ERA-UNDECLARED /
    DAY-NOT-IN-ERA / STORE-UNDECLARED / NO-ARM / CROSS-ERA(tape law) / EDITION-* by name, exactly as resolve() does."""
    days = era_days(era, root)
    if day not in days:
        raise Refuse('DAY-NOT-IN-ERA', 'day %s is not in era %s (%d days %s..%s)' % (day, era, len(days), days[0], days[-1]))
    stores, _ = load_homes(root)
    blk = stores.get(store)
    if blk is None:
        raise Refuse('STORE-UNDECLARED', 'store %r is not declared in %s' % (store, HOMES_REL))
    law = TAPE_LAW.get(era, {})
    if store in law.get('forbidden', {}):
        raise Refuse('CROSS-ERA', 'store %s is the %s-era tape; a %s check may not read it (%s)' % (store, law['forbidden'][store], era, law['cite']))
    if pointer:
        hp, _ed, _pp = _pointer_home(pointer, root)
        return _path_for(blk, era, root, day, hp)
    arm = (blk.get('eras') or {}).get(era)
    if arm is None or not arm.get('root'):
        raise Refuse('NO-ARM<%s,%s>' % (store, era), 'store %s has no root for era %s in %s: %s'
                     % (store, era, HOMES_REL, (arm or {}).get('unbound_reason', 'no arm declared')[:200]))
    return _path_for(blk, era, root, day, os.path.join(root, arm['root']))


# ----------------------------------------------------------------------------------------- run_check / verdict / guard
def run_check(cmd, cwd=None, timeout=None, env=None, name=None, stdin=None):
    """Wrap a subprocess. rc != 0 OR empty stdout -> CANNOT-CHECK-named. It NEVER returns PASS: the caller reads the
    child's stdout itself and calls verdict() on what it counted. Returns {ran, rc, stdout, stderr, word, ok}."""
    name = name or (cmd[0] if isinstance(cmd, (list, tuple)) else str(cmd))[:80]
    rec = {'cmd': list(cmd) if isinstance(cmd, (list, tuple)) else str(cmd), 'name': name, 'ran': False, 'rc': None,
           'stdout': '', 'stderr': '', 'ok': False, 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd or ROOT,
                           env=env, input=stdin, shell=isinstance(cmd, str))
    except subprocess.TimeoutExpired:
        rec['word'] = 'CANNOT-CHECK-named(TIMEOUT %ss: %s)' % (timeout, name)
        return rec
    except (OSError, ValueError) as e:
        rec['word'] = 'CANNOT-CHECK-named(SPAWN-FAILED %s: %s)' % (type(e).__name__, str(e)[:120])
        return rec
    rec.update(ran=True, rc=r.returncode, stdout=r.stdout, stderr=r.stderr)
    tail = (r.stderr.strip().splitlines() or [''])[-1][:160]
    if r.returncode != 0:
        rec['word'] = 'CANNOT-CHECK-named(RC-%d %s: %s; a non-zero return code is never a pass -- CLEAN3_RULINGS_V1 R-B7)' % (r.returncode, name, tail or 'no stderr')
    elif not r.stdout.strip():
        rec['word'] = 'CANNOT-CHECK-named(EMPTY-STDOUT %s: rc 0 with nothing written is the F8844 shape, never a pass)' % name
    else:
        rec['ok'] = True
        rec['word'] = 'RAN(rc 0, %d bytes stdout) -- not a verdict; count what it printed and call verdict(n, n_bad)' % len(r.stdout)
    return rec


def verdict(n, n_bad, what='rows'):
    """-> 'PASS(n of n ...)' only when n > 0 and n_bad == 0. n == 0 is EMPTY-PASS, a refusal word, never PASS."""
    try:
        n, n_bad = int(n), int(n_bad)
    except (TypeError, ValueError):
        return 'CANNOT-CHECK-named(VERDICT-UNCOUNTED: n=%r n_bad=%r)' % (n, n_bad)
    if n <= 0:
        return 'CANNOT-CHECK-named(EMPTY-PASS: n=0 %s compared; a check that compared nothing passes nothing)' % what
    if n_bad < 0 or n_bad > n:
        return 'CANNOT-CHECK-named(VERDICT-MISCOUNTED: n_bad=%d of n=%d)' % (n_bad, n)
    if n_bad:
        return 'FAIL-named(%d of %d %s)' % (n_bad, n, what)
    return 'PASS(%d of %d %s)' % (n, n, what)


def verdict_rc(word):
    w = str(word)
    return 0 if w.startswith('PASS') else (1 if w.startswith('FAIL') else (2 if w.startswith('REFUSE') else 3))


def self_compare_guard(a_path, b_path, self_test=False):
    """Refuse when the two operands of a comparison are the same file (same path, samefile, or sha-equal) unless the
    caller DECLARED --self-test. clean3_accept.py:46 `DEF_CLEAN2 = DEF_CLEAN3` is the defect this names."""
    a = os.path.abspath(a_path); b = os.path.abspath(b_path)
    same, why = False, ''
    if a == b:
        same, why = True, 'same path'
    elif os.path.exists(a) and os.path.exists(b):
        try:
            if os.path.samefile(a, b):
                same, why = True, 'os.path.samefile'
        except OSError:
            pass
        if not same and os.path.isfile(a) and os.path.isfile(b) and sha256_file(a) == sha256_file(b):
            same, why = True, 'sha256-equal (%s)' % sha16(a)
    if same and not self_test:
        raise Refuse('SELF-COMPARE', 'operands %s and %s are the same bytes (%s): a comparison of a file with itself cannot fail '
                     '(clean3_accept.py:46 shape); pass self_test=True / --self-test to DECLARE a self-test' % (_rel(a), _rel(b), why))
    return {'a': _rel(a), 'b': _rel(b), 'same': same, 'why': why, 'self_test': bool(self_test)}


# ----------------------------------------------------------------------------------------- CLI
def _write(p, d):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    with open(p, 'w') as f:
        json.dump(d, f, indent=1, sort_keys=True, default=str)


def _cli_resolve(argv):
    import argparse
    ap = argparse.ArgumentParser(prog='plant_aim.py resolve')
    ap.add_argument('--era', required=True); ap.add_argument('--day', required=True); ap.add_argument('--grain', required=True)
    ap.add_argument('--store', action='append', default=[], help='KEY[=POINTER] (register key or literal template); repeatable')
    ap.add_argument('--name', default='cli'); ap.add_argument('--self-test', action='store_true'); ap.add_argument('--receipt')
    a = ap.parse_args(argv)
    stores = {}
    for s in a.store:
        k, _, ptr = s.partition('=')
        stores[k] = (k, ptr or None)
    try:
        T = declare(era=a.era, stores=stores, grain=a.grain, name=a.name, self_test=a.self_test)
        R = resolve(T, a.day)
    except Refuse as e:
        rec = {'flag': FLAG, 'era': a.era, 'day': a.day, 'grain': a.grain, 'stores': list(stores), 'refusal': e.name, 'detail': e.detail, 'rc': 2}
        if a.receipt:
            _write(a.receipt, rec)
        print(str(e)); return 2
    if a.receipt:
        _write(a.receipt, dict(R, rc=0))
    print(json.dumps(R, indent=1, sort_keys=True, default=str)); return 0


def _cli_run(argv):
    receipt = None
    if argv[:1] == ['--receipt']:
        receipt, argv = argv[1], argv[2:]
    if argv[:1] == ['--']:
        argv = argv[1:]
    if not argv:
        print('CANNOT-CHECK-named(NO-COMMAND)'); return 3
    rec = run_check(argv)
    if receipt:
        _write(receipt, rec)
    print(rec['word'])
    return 0 if rec['ok'] else 3


def _cli_selftest(argv):
    """The bite proofs (each must REFUSE) and the pass proofs, receipted. rc 0 only when every bite bit and every pass passed."""
    out = os.path.join(ROOT, 'clean3_20260902', 'out', 'd2')
    if argv[:1] == ['--out']:
        out = argv[1]
    rows = []

    def rec(n, name, want, fn):
        try:
            r = fn(); got = 'NO-REFUSAL'; detail = json.dumps(r, default=str)[:600]
        except Refuse as e:
            got, detail = e.name, e.detail
        hit = (want == 'PASS' and got == 'NO-REFUSAL') or (want != 'PASS' and got.startswith(want))
        rows.append({'n': n, 'name': name, 'want': want, 'got': got, 'detail': detail,
                     'result': ('PASS' if want == 'PASS' else 'BIT') if hit else 'DID-NOT-BITE'})

    rec('1a', 'era DEC for a LIVE-only store (RIDEPACK: register LIVE arm only) on a DEC day', 'NO-ARM<RIDEPACK,DEC>',
        lambda: resolve(declare('DEC', {'rp': ('RIDEPACK', None)}, 'position', 'bite-1a'), '20251208'))
    rec('1b', 'era LIVE for a check that resolves KLINES_1M_BRIDGE (faithful.py:726, the F8901 cross-era read)', 'CROSS-ERA',
        lambda: resolve(declare('LIVE', {'klines': ('KLINES_1M_BRIDGE', None)}, 'bar', 'bite-1b'), '20260820'))
    rec('1c', 'era WALK (not in the period register today; NAMED-EMPTY once E1 lands) for KPATH', 'ERA-UNDECLARED',
        lambda: resolve(declare('WALK', {'k': ('KPATH', None)}, 'bar', 'bite-1c'), '20260820'))
    rec('1d', 'era LIVE, a day outside LIVE (20251208)', 'DAY-NOT-IN-ERA',
        lambda: resolve(declare('LIVE', {'k': ('KPATH', None)}, 'bar', 'bite-1d'), '20251208'))
    rec('1e', 'a literal where the register has the store (prodcopy2_20260808/_cache/KPATH_%s.npz, g5_curve_rederive.py:17)', 'LITERAL-WHERE-REGISTERED',
        lambda: resolve(declare('LIVE', {'k': ('prodcopy2_20260808/_cache/KPATH_%s.npz', None)}, 'bar', 'bite-1e'), '20260820'))
    rec('1f', 'a registered store whose file is absent (FLEET on 20260720, a LIVE warmup day with no FLEET file)', 'STORE-ABSENT',
        lambda: resolve(declare('LIVE', {'f': ('FLEET', None)}, 'seat-fire', 'bite-1f'), '20260720'))
    rec('1g', 'era LIVE reading a DEC-day file (metalab1 META_LABELS_20251208.csv under an unregistered literal name): day-of-record', 'CROSS-ERA',
        lambda: resolve(declare('LIVE', {'m': ('metalab1_20260815/out/stores/ML_%s.csv'.replace('ML_%s', 'META_LABELS_20251208'), None)}, 'fire', 'bite-1g'), '20260820'))
    r2 = run_check([sys.executable, '-c', 'import sys; sys.exit(1)'], name='F8844-shape rc1 empty stdout')
    rows.append({'n': '2', 'name': 'run_check: exit 1, empty stdout (F8844 shape)', 'want': 'CANNOT-CHECK-named', 'got': r2['word'],
                 'detail': 'rc=%s stdout=%r' % (r2['rc'], r2['stdout']), 'result': 'BIT' if r2['word'].startswith('CANNOT-CHECK-named') and not r2['ok'] else 'DID-NOT-BITE'})
    r3 = run_check([sys.executable, '-c', 'print("STOP by design"); import sys; sys.exit(2)'], name='era_wall rc2 shape')
    rows.append({'n': '3', 'name': 'run_check: exit 2 with stdout (era_wall STOP; faithful.py:1448-1453 read it as PASS)', 'want': 'CANNOT-CHECK-named', 'got': r3['word'],
                 'detail': 'rc=%s stdout=%r' % (r3['rc'], r3['stdout'].strip()), 'result': 'BIT' if r3['word'].startswith('CANNOT-CHECK-named') and not r3['ok'] else 'DID-NOT-BITE'})
    r3b = run_check([sys.executable, '-c', 'pass'], name='rc0 empty stdout')
    rows.append({'n': '3b', 'name': 'run_check: exit 0 with EMPTY stdout', 'want': 'CANNOT-CHECK-named', 'got': r3b['word'],
                 'detail': 'rc=%s' % r3b['rc'], 'result': 'BIT' if r3b['word'].startswith('CANNOT-CHECK-named') else 'DID-NOT-BITE'})
    v4 = verdict(0, 0)
    rows.append({'n': '4', 'name': 'verdict(0, 0)', 'want': 'CANNOT-CHECK-named(EMPTY-PASS', 'got': v4, 'detail': '',
                 'result': 'BIT' if v4.startswith('CANNOT-CHECK-named(EMPTY-PASS') else 'DID-NOT-BITE'})
    fleet = os.path.join(ROOT, 'modelreg1_20260820', 'out', 'scores', 'FLEET_20260820.csv')
    rec('5', 'self_compare_guard on the same file (clean3_accept.py:46 default: --clean2 IS --clean3)', 'SELF-COMPARE',
        lambda: self_compare_guard(fleet, fleet))
    twin = os.path.join(out, '_twin_FLEET_20260820.csv')
    os.makedirs(out, exist_ok=True)
    with open(fleet, 'rb') as f, open(twin, 'wb') as g:
        g.write(f.read())
    rec('5b', 'self_compare_guard on a sha-equal copy under another path', 'SELF-COMPARE', lambda: self_compare_guard(fleet, twin))
    try:
        os.remove(twin)
    except OSError:
        pass
    rec('P1', 'PASS: era LIVE, FLEET at modelreg1_20260820/out/scores, day 20260820 (the take spelling) + EDECIDE literal (unregistered)', 'PASS',
        lambda: resolve(declare('LIVE', {'fleet': ('FLEET', None), 'edecide': ('modelreg1_20260820/out/scores/EDECIDE_%s.csv', None)}, 'seat-fire', 'pass-P1'), '20260820'))
    rec('P2', 'PASS: era LIVE, KPATH (the LIVE tape by law) + EXIT_DECISIONS + META_LABELS, day 20260820', 'PASS',
        lambda: resolve(declare('LIVE', {'tape': ('KPATH', None), 'book': ('EXIT_DECISIONS', None), 'fires': ('META_LABELS', None)}, 'bar', 'pass-P2'), '20260820'))
    rec('P3', 'PASS: self_compare_guard with --self-test declared', 'PASS', lambda: self_compare_guard(fleet, fleet, self_test=True))
    vp = verdict(945, 0, 'takes')
    rows.append({'n': 'P4', 'name': 'verdict(945, 0)', 'want': 'PASS', 'got': vp, 'detail': '', 'result': 'PASS' if vp.startswith('PASS') else 'DID-NOT-BITE'})
    vf = verdict(945, 3, 'takes')
    rows.append({'n': 'P5', 'name': 'verdict(945, 3) is FAIL-named', 'want': 'FAIL', 'got': vf, 'detail': '', 'result': 'PASS' if vf.startswith('FAIL-named') else 'DID-NOT-BITE'})
    r6 = run_check([sys.executable, '-c', 'print("n=3 n_bad=0")'], name='rc0 with stdout')
    rows.append({'n': 'P6', 'name': 'run_check: exit 0 with stdout is RAN, never PASS', 'want': 'RAN', 'got': r6['word'], 'detail': '',
                 'result': 'PASS' if (r6['ok'] and r6['word'].startswith('RAN')) else 'DID-NOT-BITE'})
    ok = all(r['result'] in ('BIT', 'PASS') for r in rows)
    rcpt = {'flag': FLAG, 'tool': 'tools/plant_aim.py', 'tool_sha16': sha16(os.path.abspath(__file__)),
            'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'rows': rows, 'all_bit': ok, 'rc': 0 if ok else 3}
    _write(os.path.join(out, 'AIM_SELFTEST.json'), rcpt)
    for r in rows:
        print('%-3s %-13s want=%-30s got=%s' % (r['n'], r['result'], r['want'], str(r['got'])[:100]))
    print('AIM SELFTEST %s -> %s' % ('ALL BIT/PASS' if ok else 'DID-NOT-BITE', _rel(os.path.join(out, 'AIM_SELFTEST.json'))))
    return 0 if ok else 3


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__); return 0
    sub, rest = argv[0], argv[1:]
    if sub == 'resolve':
        return _cli_resolve(rest)
    if sub == 'run':
        return _cli_run(rest)
    if sub == 'verdict':
        w = verdict(rest[0], rest[1], rest[2] if len(rest) > 2 else 'rows') if len(rest) >= 2 else 'CANNOT-CHECK-named(VERDICT-UNCOUNTED)'
        print(w); return verdict_rc(w)
    if sub == 'selfcmp':
        st = '--self-test' in rest
        ps = [x for x in rest if x != '--self-test']
        try:
            print(json.dumps(self_compare_guard(ps[0], ps[1], self_test=st))); return 0
        except Refuse as e:
            print(str(e)); return 2
    if sub == 'selftest':
        return _cli_selftest(rest)
    print('REFUSE UNKNOWN-SUBCOMMAND: %r' % sub); return 2


if __name__ == '__main__':
    sys.exit(main())
