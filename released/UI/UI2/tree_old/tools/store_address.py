#!/usr/bin/env python3
"""store_address.py -- THE ONE STORE ADDRESS RESOLVER (SEAT_CANON_V1 §15: one canonical tool
per thing). ATIERDEC1 20260808, F2673. **CANONICAL-CANDIDATE (§2b) -- PROMOTION OWED.**

ITS THING, and only its thing: given a STORE NAME and a DAY (or an ERA), return WHERE THAT
STORE LIVES FOR THAT ERA. Nothing else in the program is allowed to know that mapping.

WHY IT EXISTS (F2349 / F2467). Every producer in the tree hand-writes its upstreams' addresses
as DATED-LANE LITERALS -- `rawbook1_20260807/out/RAWBOOK_%s.json`, `klbridge1_20260805/out/
klines_1m_202508`. A literal is ONE ERA's address compiled into code that must serve every era,
so a December run reads week one's store, finds seven August files, and reports December absent.
The defect is not the literal. The defect is that a consumer was ABLE to address a store without
resolving the era first. Here it cannot: every address goes through an ERA, and an era with no
declared binding for that store is a NAMED STOP.

THE TWO HOMES IT READS, AND NOTHING ELSE
  1. WHICH DAYS ARE WHICH ERA -- `knowledge/PERIOD_REGISTER_V1.json` (PERIODREG1), read through
     `tools/period_resolve.py::load_eras()` so the precedence rule has ONE implementation.
  2. WHERE A STORE LIVES PER ERA -- `tools/STORE_ERA_HOMES_V1.json`, EMITTED by
     `atierdec1_20260808/work/store_homes_gen.py` (§15: generated, never hand-edited).

NO FALLBACK, ANYWHERE. There is no default era, no default root, and no "if DEC is missing try
WK1". An unbound (store, era) raises STOP_STORE_ERA_UNBOUND naming the store, the era and the
register that failed to declare it. That refusal is the whole point of the module: the F2467 law
says an unresolved era is a NAMED STOP and NEVER another era's path.

NO TIMESTAMPS, NO RANDOMNESS, NO NETWORK, NO WRITES. Import has zero side effects.

CLEAN3 L0 (20260903, F8915; CLEAN3_RULINGS_V1 E1 (1)+(2); ERA_DATA_LAW_V1 E1/E5). STAGED, NOT LANDED.
  (a) THE FALLTHROUGH IS GONE. undeclared_era_dir() used to end
        `return default_dir if era == 'LIVE' else os.path.join(default_dir, era)`  (this file :296)
      -- a store the register never declared resolved to its LIVE default without a register, and
      ANY era string, declared or not, resolved to <default_dir>/<era>. Both are the silent default
      E5 bans. Now: the era must be DECLARED in the period register and the store must be DECLARED
      in STORE_ERA_HOMES_V1; anything else is a NAMED STOP (STOP_STORE_UNDECLARED / STOP_ERA_UNDECLARED).
  (b) A DECLARED-NOT-BUILT ERA REFUSES BY ITS OWN NAME. The period register's generator emits WALK as
      a NAMED-EMPTY period (`status: "DECLARED-NOT-BUILT"`, `days: []`, no store homes). Every read
      addressed at such an era -- explicit --era, $ERA, an era-first store_dir(), era_from_argv --
      stops with STOP_ERA_DECLARED_NOT_BUILT naming the era and the ruling, never LIVE's path.
      Membership by the day alone is unchanged: a named-empty period claims no day.
  (c) THE TAPE LAW IS ENFORCED AT THE ADDRESS (E3). ERA_DATA_LAW_V1 s2:73: LIVE's 1m tape is KPATH
      (transcribed from ../longmine/reg_klines_1m.jsonl); the WALK tape is KLINES_1M_BRIDGE; "no
      check may cross them". The register still binds KLINES_1M_BRIDGE to a LIVE root (the walk's
      prep address, R-D2-3 owed), so a LIVE reader could address the WALK tape through this resolver
      and F8901 happens again. The law has ONE home in code -- tools/plant_aim.py TAPE_LAW (D2 THE AIM,
      F8909) -- and this resolver reads THAT table: an (era, store) pair the table forbids is
      STOP_CROSS_ERA here. Nothing is retyped; if plant_aim is absent the resolver refuses to guess
      (STOP_HOMES_MISSING), it does not fall open.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import period_resolve as PR                     # §15: the era home + root search have ONE impl

HOMES_REL = os.path.join('tools', 'STORE_ERA_HOMES_V1.json')

STOPS = {
    'STOP_HOMES_MISSING':      'the store-era-home register could not be read',
    'STOP_STORE_UNDECLARED':   'the register declares no such store',
    'STOP_STORE_ERA_UNBOUND':  'the register declares the store but binds no root for this era',
    'STOP_DAY_ERA_UNRESOLVABLE': 'the day belongs to no era declared in the period register',
    'STOP_ERA_UNDECLARED':     'the era is not declared in the period register',
    'STOP_KIND_MISMATCH':      'the store was addressed at the wrong grain',
    'STOP_ERA_REQUIRED':       'the era is REQUIRED and nothing on the command line, in the '
                               'environment or in a day argument could supply it',
    'STOP_ERA_DECLARED_NOT_BUILT': 'the era is DECLARED in the period register as NAMED-EMPTY '
                                   '(no day set, no store homes) and is NOT BUILT; a read of it '
                                   'is refused by name, never served from another era',
    'STOP_CROSS_ERA':          'the store is another era\'s tape by the tape law (ERA_DATA_LAW_V1 '
                               's2:73, E3) and may not be addressed for this era',
}

DECLARED_NOT_BUILT = 'DECLARED-NOT-BUILT'     # the period register's own status word (generator)


def _era_status(eras, era):
    """The register's status word for a declared era, or None. A period block that carries
    `status: DECLARED-NOT-BUILT` (CLEAN3_RULINGS_V1 E1 (2): WALK, named-empty) is addressable by
    name and by nothing else."""
    blk = eras.get(era)
    return blk.get('status') if isinstance(blk, dict) else None


def refuse_if_not_built(era, eras, home, what):
    if _era_status(eras, era) == DECLARED_NOT_BUILT:
        stop('STOP_ERA_DECLARED_NOT_BUILT',
             '%s-DECLARED-NOT-BUILT: %s addressed era %r, which %s declares NAMED-EMPTY (status '
             '%s, no day set, no store homes; CLEAN3_RULINGS_V1 E1 (2)-(3)). The %s era is not '
             'built in CLEAN 3; nothing is resolved for it and nothing falls back to LIVE (E5).'
             % (era, what, era, home, DECLARED_NOT_BUILT, era))


def stop(code, detail):
    """The only refusal shape here. Mirrors period_resolve.stop -- never a bare assert."""
    if code not in STOPS:
        raise SystemExit('STOP STOP_UNKNOWN_CODE: %r is not in store_address.STOPS' % (code,))
    raise SystemExit('STOP %s: %s -- %s' % (code, STOPS[code], detail))


def root_of(start=None):
    return PR.forensics_root(start or os.getcwd())


_CACHE = {}


def load_homes(root):
    """Read the generated register. Cached per root; the file is never written from here."""
    if root in _CACHE:
        return _CACHE[root]
    p = os.path.join(root, HOMES_REL)
    if not os.path.exists(p):
        stop('STOP_HOMES_MISSING',
             '%s does not exist. It is EMITTED by atierdec1_20260808/work/store_homes_gen.py '
             '(SEAT_CANON_V1 §15); regenerate it -- there is no built-in default table.' % HOMES_REL)
    try:
        d = json.load(open(p))
    except Exception as e:
        stop('STOP_HOMES_MISSING', '%s unreadable: %s' % (HOMES_REL, e))
    if d.get('schema') != 'STORE_ERA_HOMES_V1' or not isinstance(d.get('stores'), dict):
        stop('STOP_HOMES_MISSING', '%s carries no STORE_ERA_HOMES_V1 stores mapping' % HOMES_REL)
    _CACHE[root] = d
    return d


def era_of_day(day, root=None, era=None):
    """day -> era LABEL, from the period register. A day in no era is a NAMED STOP.

    F7871 / WALKOPS W-1a (ruled option (ii), AMENDMENT_A1_WALKOPS_20260826.md 2fba881ec53fb48b):
    A DAY MAY BELONG TO MORE THAN ONE DECLARED PERIOD. The walk era (owner D1: 224 days
    20251208..20260719) OVERLAPS the DEC/JAN/MAR backtest weeks on 21 days, and until this knob
    existed those 21 days could not be addressed at all -- every day-addressed consumer STOPPED.

    THE PRECEDENCE IS THE ONE THIS MODULE ALREADY DECLARES for a per-day tool (era_from_argv):
      1. AN EXPLICIT era -- it WINS, but only WHEN THE DAY IS ITS MEMBER. A day that is NOT a
         member of the named era is a NAMED STOP, never another era's path (F2467).
      2. $ERA in the environment -- the operator lever the walk sets for its children, under the
         SAME membership test. An $ERA the day does not belong to (or an undeclared one) is
         IGNORED, not a refusal: that run is simply not about this day's era.
      3. THE DAY ALONE -- UNCHANGED, multi-claim included: a single claimer resolves; several
         claimers with different day sets STOP by name. Never 'the smallest set wins' -- a WALK
         run of 20251210 that silently resolved to DEC would WRITE INTO DEC's homes, which is the
         F7872 class one directory deeper.
    WITH NO era ARGUMENT AND NO $ERA THIS FUNCTION IS BYTE-IDENTICAL TO ITS OLD SELF: gate (a) of
    walkops1_20260826/out/gates/GATE_RESOLVER_KNOB_DECLARED.md re-resolved 4,777 addresses on the
    register of the day and found zero differences.
    """
    root = root or root_of()
    eras, home = PR.load_eras(root)

    def _days_of(label):
        blk = eras.get(label)
        dl = blk.get('days') if isinstance(blk, dict) else blk
        return dl if isinstance(dl, list) else None

    if era:                                          # 1. explicit, and it must own the day
        dl = _days_of(era)
        if dl is None:
            stop('STOP_ERA_UNDECLARED',
                 'era %r was named for day %s but %s declares no such era (declared: %s).'
                 % (era, day, home, ', '.join(sorted(eras))))
        refuse_if_not_built(era, eras, home, 'day %s' % day)      # CLEAN3 L0 (b)
        if day in dl:
            return era
        stop('STOP_DAY_ERA_UNRESOLVABLE',
             'day %s was addressed at era %r, which declares %d day(s) %s..%s and NOT this one. '
             'A day is never resolved at an era it does not belong to (F2467).'
             % (day, era, len(dl), (dl or ['-'])[0], (dl or ['-'])[-1]))
    _env = os.environ.get('ERA')                     # 2. the operator lever, same membership test
    if _env:
        # CLEAN3 L0 (b): an $ERA that names a DECLARED-NOT-BUILT era is a REFUSAL, not 'ignored' --
        # ignoring it would resolve the day by itself (step 3) and a WALK run would read LIVE's
        # homes in silence, the F8898 class exactly. An undeclared or non-member $ERA is still
        # ignored as before (that run is not about this day's era).
        refuse_if_not_built(_env, eras, home, '$ERA for day %s' % day)
        dl = _days_of(_env)
        if dl is not None and day in dl:
            return _env

    hits = []                                        # 3. the day alone -- unchanged
    for name, blk in sorted(eras.items()):
        dl = blk.get('days') if isinstance(blk, dict) else blk
        if isinstance(dl, list) and day in dl:
            hits.append(name)
    if not hits:
        stop('STOP_DAY_ERA_UNRESOLVABLE',
             'day %s is in none of the eras declared by %s (declared: %s). It is NOT resolved to '
             'any other era\'s path (F2467).' % (day, home, ', '.join(sorted(eras))))
    if len(hits) > 1:
        # aliases (DEC/WK2) are the same extent under two names -- identical day sets are lawful
        sets = {tuple(sorted(eras[h].get('days') or [])) for h in hits}
        if len(sets) > 1:
            stop('STOP_DAY_ERA_UNRESOLVABLE',
                 'day %s is claimed by %s with DIFFERENT day sets in %s -- name the era '
                 '(--era/era=, or $ERA) and it resolves; unnamed, it is never guessed (F7871).'
                 % (day, hits, home))
    return hits[0]


# ----------------------------------------------------------------------------- F7162 / F7163
# ONE PENDING BINDING -- TRAJ_DELTA -- AND THE REASON IT SITS HERE INSTEAD OF IN THE REGISTER.
#
# The canonical home of a store address is tools/STORE_ERA_HOMES_V1.json, EMITTED by
# atierdec1_20260808/work/store_homes_gen.py (SEAT_CANON_V1 s15), whose own law reads: "A hand
# edit is a DEFECT even if correct: fix the table or the source and regenerate." TRAJDELTA1's
# owner-blessed write budget (F7162/F7163) covers THIS resolver and the new lane -- not the
# generator, not its emitted register, not the register's .sha256 sidecar. Hand-editing the JSON
# would therefore have been the exact act the register forbids. The binding is declared here
# instead, in the open, with these bounds:
#
#   * CONSULTED ONLY FOR A STORE THE REGISTER DOES NOT DECLARE AT ALL. It cannot shadow, widen
#     or soften any of the 273 declared stores -- "NO FALLBACK, ANYWHERE" is untouched for every
#     one of them. If the register later declares TRAJ_DELTA, the register wins by construction
#     and this block is dead code that should be deleted in that same sitting.
#   * SAME SHAPE AND SAME LAW AS A GENERATED BLOCK: kind / basename / per-era arms; the eras it
#     cannot rule carry a null root and a NAMED unbound_reason, so an unbound era stays a NAMED
#     STOP and never another era's path (F2467). No wildcard, no "try LIVE".
#   * declared_stores() LISTS IT, so no census, sweep or era gate is blind to a store that is on
#     disk -- the F6467/F6516 lesson the register itself cites.
#
# OWED, NAMED SO IT CANNOT BE QUIETLY KEPT: add this arm to store_homes_gen.py's table and
# regenerate STORE_ERA_HOMES_V1.json + .sha256. Until then TRAJ_DELTA resolves, and the fact
# that its address is not yet in the generated register is visible on this page.
PENDING_HOMES = {
    'TRAJ_DELTA': {
        'kind': 'per_day_file',
        'basename': 'TRAJ_DELTA_%s.csv',
        'pending': 'DECLARED IN THE RESOLVER, NOT YET IN STORE_ERA_HOMES_V1.json -- regenerate '
                   'via atierdec1_20260808/work/store_homes_gen.py and delete this arm.',
        'eras': {
            'LIVE': {
                'root': 'trajdelta1_20260819/out/stores',
                'authority': 'BOUND by TRAJDELTA1 20260819 (spec F7162, owner ruling F7163): the '
                             'TRAJ_DELTA_V1 additive delta store -- 40 as-of lookback fields '
                             '(BOOK_SHAPE 18, PARTICIPANTS 18, FLOW 2, POSITIONING 2) cut from '
                             'the raw flow_panel capture at fire_ts_used minus lag, one row per '
                             'era trade, 22/22 LIVE days, 1153/1153 trades. Registered AT BIRTH '
                             'so the era gate, targets.py and regression see it from its first '
                             'day (F6467/F6516). kind, basename and root MEASURED FROM DISK at '
                             'filing (all 22 days present, non-empty, gate-tied).',
            },
            'DEC': {
                'root': None,
                'unbound_reason': 'LIVE-ERA PRODUCER, NO DEC EMISSION: this family is cut by '
                                  'trajdelta1_20260819/code/td_cut.py from the LIVE era raw '
                                  'flow_panel capture and the LIVE entry-wave stores; NO DEC-era '
                                  'file of this family exists on disk (probed at filing '
                                  '20260819). A backtest-era home here is an OWNER RULING, never '
                                  'a generator inference (F2467). The absence is DECLARED, not a '
                                  'hole.',
            },
            'WK1': {
                'root': None,
                'unbound_reason': 'LIVE-ERA PRODUCER, NO WK1 EMISSION: same as DEC -- the cutter '
                                  'reads the LIVE era capture shelf only; NO WK1-era file of '
                                  'this family exists on disk (probed at filing 20260819). A '
                                  'backtest-era home here is an OWNER RULING, never a generator '
                                  'inference (F2467). The absence is DECLARED, not a hole.',
            },
            'JAN': {
                'root': None,
                'unbound_reason': "PER_ERA_STORE_UNRULED: TRAJ_DELTA has genuinely per-era homes "
                                  "-- it is cut per era from that era's own raw capture. No "
                                  "wildcard rule can derive a home for era 'JAN'; a new-era "
                                  "binding here is an OWNER ruling, never a generator inference. "
                                  "Every consumer STOPS-NAMED on this null (F2467).",
            },
            'MAR': {
                'root': None,
                'unbound_reason': "PER_ERA_STORE_UNRULED: TRAJ_DELTA has genuinely per-era homes "
                                  "-- it is cut per era from that era's own raw capture. No "
                                  "wildcard rule can derive a home for era 'MAR'; a new-era "
                                  "binding here is an OWNER ruling, never a generator inference. "
                                  "Every consumer STOPS-NAMED on this null (F2467).",
            },
        },
    },
}


def _refuse_cross_era(store, era):
    """E3 at the address. The tape law's one home in code is tools/plant_aim.py TAPE_LAW
    (`'forbidden': {store: owning_era}` per era, each row citing ERA_DATA_LAW_V1.md:73)."""
    try:
        import plant_aim as _AIM                       # sibling in tools/; the law is read, not retyped
    except Exception as e:                             # noqa: BLE001
        stop('STOP_HOMES_MISSING', 'tools/plant_aim.py (the tape law\'s home, TAPE_LAW) could not '
                                   'be imported: %s. The resolver does not guess the law.' % e)
    law = (getattr(_AIM, 'TAPE_LAW', None) or {}).get(era) or {}
    owner = (law.get('forbidden') or {}).get(store)
    if owner:
        stop('STOP_CROSS_ERA',
             'WRONG-ERA %s %s != %s: store %r is the %s-era tape and was addressed for era %r; %s. '
             'The %s tape is %s (source %s).' % (store, owner, era, store, owner, era,
                                                 law.get('cite'), era, law.get('tape'), law.get('source')))


def _store_block(store, root):
    homes = load_homes(root)
    blk = homes['stores'].get(store)
    if blk is None:
        blk = PENDING_HOMES.get(store)     # F7162: register-undeclared stores ONLY (see above)
    if blk is None:
        stop('STOP_STORE_UNDECLARED',
             'store %r is not declared in %s (nor pending in store_address.PENDING_HOMES). '
             'Declared: %s' %
             (store, HOMES_REL, ', '.join(sorted(set(homes['stores']) | set(PENDING_HOMES)))))
    return blk


def _root_for(store, era, root):
    blk = _store_block(store, root)
    _peras, _phome = PR.load_eras(root)
    if era not in _peras:                              # CLEAN3 L0 (a): the era itself must be declared
        stop('STOP_ERA_UNDECLARED',
             'store %r was addressed at era %r, which %s does not declare (declared: %s). An '
             'undeclared era is a NAMED STOP, never <root>/<era> and never LIVE (E5).'
             % (store, era, _phome, ', '.join(sorted(_peras))))
    refuse_if_not_built(era, _peras, _phome, 'store %r' % store)   # CLEAN3 L0 (b): WALK
    _refuse_cross_era(store, era)                                   # CLEAN3 L0 (c): the tape law
    eras = blk.get('eras') or {}
    if era not in eras:
        stop('STOP_STORE_ERA_UNBOUND',
             'store %r has NO binding for era %r in %s (bound eras: %s). An unbound era is a '
             'NAMED STOP and never another era\'s root (F2467).'
             % (store, era, HOMES_REL, ', '.join(sorted(eras)) or 'none'))
    ent = eras[era]
    r = ent.get('root')
    if not r:
        stop('STOP_STORE_ERA_UNBOUND',
             'store %r era %r is declared UNBOUND in %s: %s'
             % (store, era, HOMES_REL, ent.get('unbound_reason') or 'no reason recorded'))
    return blk, os.path.join(root, r)


def declared_unbound_reason(store, era, root=None):
    """F7420 -- DOES THE REGISTER REFUSE THIS STORE TO THIS ERA, AND IN WHAT WORDS?

    Returns the register's own unbound_reason, or None when the store is bound (or not declared
    at all). A declared refusal is a RULING, not a hole: the caller NAMED-DEFERS and counts it
    (F7100/F2467/F7227), and it never invents a home. One home for this question so that four
    tools cannot answer it four ways.
    """
    root = root or root_of()
    try:
        arm = (load_homes(root)['stores'].get(store, {}) or {}).get('eras', {}).get(era, {})
    except Exception:                                                    # noqa: BLE001
        return None
    if arm and arm.get('root') is None:
        return str(arm.get('unbound_reason') or 'declared unbound, no reason on the arm')
    return None


def undeclared_era_dir(store, era, default_dir, root=None):
    """F7410 -- THE ONE RULE for a store whose REGISTER BINDING IS OWED, in one home.

    Four consumers each carried their own copy of this rule and two answers came out of them:
    three era-scoped the undeclared home, exitmin dropped the era segment and read flat, so a
    store the producer had written to <dir>/DEC/ was reported ABSENT (the L25 two-lists disease
    at address grain, F7374 era-home class). The rule now lives HERE and nowhere else.

    REGISTER FIRST: the moment the binding lands in STORE_ERA_HOMES_V1, every caller follows the
    register with no further edit. CLEAN3 L0 (20260903, F8915; CLEAN3_RULINGS_V1 E1 (1); E5): THE
    FALLBACK IS DELETED. It read `return default_dir if era == 'LIVE' else os.path.join(default_dir,
    era)` -- a store the register never declared got its LIVE literal home with no register behind
    it, and ANY era string, declared or not, got <default_dir>/<era>. Both are the silent default
    E5 bans. Now an undeclared store is STOP_STORE_UNDECLARED (register it through
    atierdec1_20260808/work/store_homes_gen.py and regenerate), an undeclared era is
    STOP_ERA_UNDECLARED, and a DECLARED-NOT-BUILT era is STOP_ERA_DECLARED_NOT_BUILT. `default_dir`
    is kept in the signature so no caller's call site changes; it is REPORTED in the refusal and
    never returned.
    """
    root = root or root_of()
    _peras, _phome = PR.load_eras(root)
    if era not in _peras:
        stop('STOP_ERA_UNDECLARED',
             'store %r was addressed at era %r, which %s does not declare (declared: %s); the '
             'caller\'s default_dir %r is NOT used (E5: no <dir>/<era> for an undeclared era).'
             % (store, era, _phome, ', '.join(sorted(_peras)), default_dir))
    refuse_if_not_built(era, _peras, _phome, 'store %r (default_dir %r not used)' % (store, default_dir))
    if store in load_homes(root)['stores']:
        return store_dir(store, era, root)
    stop('STOP_STORE_UNDECLARED',
         'store %r is not declared in %s and the caller\'s default_dir %r is NOT used for era %r '
         '(CLEAN3 L0 / E5: the LIVE-flat fallthrough at the old :296 is deleted). Register the '
         'store -- add its arm to atierdec1_20260808/work/store_homes_gen.py BINDINGS and '
         'regenerate -- or declare it lane-local and stop addressing it through the resolver.'
         % (store, HOMES_REL, default_dir, era))


def store_path(store, day, root=None, era=None):
    """(store, day[, era]) -> ABSOLUTE path of that store's per-day file. F7871: the optional era
    is the one the caller was RUN for; unset, the day's own era as before."""
    root = root or root_of()
    era = era_of_day(day, root, era=era)
    blk, base = _root_for(store, era, root)
    # 20260914 (BOARD.md:738, the RECORD-era ruling): THE ARM'S KIND WINS, then the block's. A
    # store can be lane-flat on LIVE and day-nested on the layer-0 record of another era; the
    # block's kind is the shape of its other eras and must not move when a new era arrives. The
    # arm already carries basename (F4264) and day_dir (F5392); kind is the third of the same
    # kind of fact, and without it a day-nested arm could only be expressed by moving LIVE.
    _arm_k = (blk.get('eras') or {}).get(era) or {}
    _kind = (_arm_k.get('kind') if isinstance(_arm_k, dict) else None) or blk.get('kind')
    if _kind == 'era_day_dir_file':
        # FIXWAVE2 R8 (F5193, on F5117): THE NESTED-DAY GRAIN, now expressible.
        #     <root> / <day_dir % day> / <basename % day>
        # Some stores put the DAY as a DIRECTORY between the era root and the basename --
        # exitbook/DEC/<day>/EXITBOOK_<day>.parquet, and the fold's own page at
        # <lane>/out/BUILD4_<day>/READY_<day>.md. The register could say root and basename and
        # nothing in between, so probing the declared grain reported ABSENT on a store built for
        # every day, and in build mode ABSENT means LAUNCH: F5117 caught a relaunch over seven
        # finished December partitions before it happened. day_dir defaults to the bare day.
        _arm = (blk.get('eras') or {}).get(era) or {}
        _bn = (_arm.get('basename') if isinstance(_arm, dict) else None) or blk['basename']
        _dd = (_arm.get('day_dir') if isinstance(_arm, dict) else None) or blk.get('day_dir') or '%s'
        # 20260914: the day is the DIRECTORY, so the basename need not carry it too
        # (the record's RECEIPT.json / BUILD_OF_RECORD.json). A basename with no %s is used as is.
        return os.path.join(base, _dd % day, _bn % day if '%s' in _bn else _bn)
    if _kind != 'per_day_file':
        stop('STOP_KIND_MISMATCH',
             'store %r is kind=%r on era %r; use store_dir()/month_dir(), not store_path()'
             % (store, _kind, era))
    _arm = (blk.get('eras') or {}).get(era) or {}
    _bn = (_arm.get('basename') if isinstance(_arm, dict) else None) or blk['basename']
    return os.path.join(base, _bn % day)   # F4264: an era arm may carry its own basename


def store_dir(store, day_or_era, root=None, era=None):
    """(store, day|era[, era]) -> ABSOLUTE directory that holds the store for that era. F7871:
    an explicit era decides a day that several periods claim; an era first argument is unchanged."""
    root = root or root_of()
    era = day_or_era if _is_era(day_or_era, root) else era_of_day(day_or_era, root, era=era)
    _, base = _root_for(store, era, root)
    return base


def month_dir(store, day, root=None, era=None):
    """(store, day[, era]) -> ABSOLUTE month-sharded directory for the era, e.g. the 1m bridge."""
    root = root or root_of()
    era = era_of_day(day, root, era=era)
    blk, base = _root_for(store, era, root)
    if blk.get('kind') != 'era_month_dir':
        stop('STOP_KIND_MISMATCH', 'store %r is kind=%r; month_dir() needs era_month_dir'
             % (store, blk.get('kind')))
    return os.path.join(base, blk['basename'] % day[:6])


def _is_era(s, root):
    eras, _ = PR.load_eras(root)
    return s in eras


def declared_stores(root=None):
    """Every store this resolver can address -- the generated register plus any PENDING arm, so
    a store that is on disk is never invisible to a sweep or an era gate (F6467/F6516)."""
    return sorted(set(load_homes(root or root_of())['stores']) | set(PENDING_HOMES))


def bound_eras(store, root=None):
    root = root or root_of()
    return sorted(k for k, v in (_store_block(store, root).get('eras') or {}).items()
                  if v.get('root'))


# ----------------------------------------------------------------- F7180 R4 (b) / WALKFIX2
# THE ERA A PER-DAY TOOL IS RUN FOR, AND NEVER A SILENT DEFAULT.
#
# Thirteen tools/ rows of the entrylayer TABLE resolved their era as `--era E ... else 'LIVE'`.
# tools/entry_steps.py runs an argv lane as `<runner> <day>` and passes NO --era at all
# (entry_steps.py:658, subprocess.run([PY, r_, day])), so on a DECEMBER walk every one of them
# read LIVE homes, wrote LIVE pages and reported success. That is the F2467 disease exactly: a
# consumer ABLE to address a store without resolving the era first.
#
# The ruling is REQUIRED-OR-REFUSE, and this is its ONE implementation (SEAT_CANON_V1 s15).
# The precedence is the precedence those tools already had, so nothing explicit moves:
#
#   1. --era E / --era=E on the command line   -- explicit, wins (unchanged)
#   2. $ERA in the environment                 -- the operator lever (unchanged)
#   3. THE DAY THE RUNNER WAS GIVEN -> era_of_day() against the period register. NEW, and it
#      is the whole fix: a day already carries its era, so a per-day tool never needs a default.
#   4. NOTHING LEFT -> a NAMED REFUSAL (STOP_ERA_REQUIRED). Never LIVE.
#
# A LIVE-DAY INVOCATION IS UNCHANGED BY CONSTRUCTION: for a LIVE day step 3 returns the string
# 'LIVE', which is exactly what the deleted default returned, so every path built from it is
# the same path. What changes is only the case the default was WRONG for.
#
# It returns the era AS WRITTEN for steps 1 and 2 (a caller that canonicalises aliases or
# validates against the register keeps doing its own, unchanged) and a REGISTER LABEL for 3.
def era_from_argv(tool, argv=None, env=None, root=None):
    """(tool name for the refusal, argv without argv[0]) -> era. See the block above."""
    import re
    argv = list(sys.argv[1:] if argv is None else argv)
    env = os.environ if env is None else env
    era = None
    for i, a in enumerate(argv):                       # 1: explicit --era wins, last one set
        if a == '--era' and i + 1 < len(argv):
            era = argv[i + 1]
        elif a.startswith('--era='):
            era = a.split('=', 1)[1]
    era = era or env.get('ERA') or None                # 2: the environment lever
    if era:
        # CLEAN3 L0 (b): a DECLARED-NOT-BUILT era on the command line or in $ERA refuses HERE, so
        # a per-day tool run for WALK never reaches a store call (and never a LIVE literal it
        # might carry) with an era the register declares empty.
        _peras, _phome = PR.load_eras(root or root_of())
        refuse_if_not_built(era, _peras, _phome, '%s (%s)' % (tool, 'argv --era' if era != env.get('ERA') else '$ERA'))
        return era
    days = sorted({a for a in argv if re.match(r'^\d{8}$', a)})   # 3: the day argument
    if len(days) == 1:
        return era_of_day(days[0], root or root_of())
    stop('STOP_ERA_REQUIRED',
         '%s was given no --era, no ERA in the environment, and %s in its arguments (%r). '
         'A tool that cannot resolve its era REFUSES BY NAME; it does not fall back to LIVE '
         '(F2467/F7180 R4 (b)). Pass --era <ERA> or the day the work is for.'
         % (tool, 'no single YYYYMMDD day' if not days else 'several days %s' % days, argv))


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description='resolve a store address for a day or an era')
    ap.add_argument('--store', required=True)
    ap.add_argument('--day')
    ap.add_argument('--era')
    ap.add_argument('--kind', default='auto', choices=('auto', 'file', 'dir', 'month'))
    a = ap.parse_args(argv)
    root = root_of()
    if a.kind == 'month':
        print(month_dir(a.store, a.day, root, era=a.era)); return 0
    if a.kind == 'dir' or (a.kind == 'auto' and a.era and not a.day):
        print(store_dir(a.store, a.era or a.day, root, era=a.era)); return 0
    print(store_path(a.store, a.day, root, era=a.era)); return 0


if __name__ == '__main__':
    raise SystemExit(main())
