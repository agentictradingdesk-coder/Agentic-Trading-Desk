#!/usr/bin/env python3
"""u2_readers/legacy.py -- UI2's reader of the old tree's registers (UI2 V2.11; refactor R3, 31 Oct 2026; ARCHITECTURE_UI2_V3 layer L2).

the OLD TREE'S REGISTERS (setting U2_FORENSICS_ROOT: the frozen copy volat_store/ui2/legacy_v1, LEGACY_DATA_V1.tsv):
the store addresses and eras (path, era_of), the walked days, the absence word (word_for_missing, with the old tree's notyet),
the declared folds, and the chain badge of the page header (chain_badge, chain_mixture, vintage: u2_server).

Every function here was moved WHOLE from code/u2_read.py (V2.10, RELEASE_UI2_V2_10 5c01af84e2399852); no line of a body changed.
READ-ONLY. PAPER F258."""
import glob
import json
import os
import sys
from u2_readers.common import _iso, absent, wrap


HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # code/: u2_read.py's folder (the one line changed in R3, so the defaults below stay)


FOR = os.environ.get('U2_FORENSICS_ROOT') or os.path.dirname(os.path.dirname(HERE))   # .../forensics (a setting since 28 Oct 2026: team/UI2/settings)


FORC = os.environ.get('U2_OLD_CODE_ROOT') or FOR   # UI2 TOOL V2: the old tree's CODE (tools/*.py) from this home's copy (tree_old/); its DATA stays under FOR
sys.path.insert(0, os.path.join(FORC, 'tools'))
import notyet                                          # noqa: E402  (read-only import; tree_old/tools/notyet.py)


FOLDS = ('first', 'last', 'max', 'min', 'sum', 'count')


# THE STORE REGISTRY. relpaths from the forensics root; %s = day (YYYYMMDD).
STORES = {
    'day_summary':   'daysummary1_20260813/out/stores/DAY_SUMMARY_%s.json',
    'entryjoin':     'entryjoin1_20260813/out/stores/ENTRYJOIN_%s.csv',
    'entryjoin_meta': 'entryjoin1_20260813/out/stores/ENTRYJOIN_CELLS_META_%s.json',
    'coverage':      'entryfull1_20260814/out/stores/COVERAGE_%s.json',   # weld fix F6860: real producer's home
    'prewalk':       'out/prewalk_day/PREWALK_%s.json',
    'td_moves':      'topdown1_20260815/out/stores/TD_MOVES_%s.csv',
    'ml_checklist':  'metalab1_20260815/out/stores/ML_CHECKLIST_%s.json',
    'entry_grade':   'entrygrade1_20260814/out/stores/ENTRY_GRADE_%s.csv',
    'grid_singles':  'gridcells1_20260815/out/stores/GRID_SINGLES_%s.csv',
    'exitmin_cells': 'exitmin1_20260814/out/stores/EXITMIN_CELLS_%s.csv',
    'exit_class':    'exitcells1_20260814/out/stores/EXIT_CLASS_%s.csv',
    'pregrid':       'pregrid1_20260814/out/stores/PREGRID_%s.npz',
    'alarm_bridge':  'prewalkfin1_20260813/out/stores/ALARM_TO_BOOK_%s.csv',
    'firescore':     'firescore1_20260813/out/stores/FIRESCORE_%s.csv',
    'stop_register': 'out/prewalk_day/STOP_REGISTER.jsonl',
    'chain_freeze':  'out/prewalk_day/CHAIN_FREEZE_LIVE.json',
    'capture_health': 'out/prewalk_day/CAPTURE_HEALTH_%s.json',   # F6855 receipts (JUDGE ruling on F6880)
    'chain_neutral': 'out/prewalk_day/CHAIN_NEUTRAL.json',         # F6894 equivalence ledger
    'costladder':    'canon1_20260812/out/stores/A13_M0_COSTLADDER_%s.csv',   # N5
    'strat_walkfwd': 'strat1_20260817/out/GAUNTLET_T4_WAY1_WALKFWD_V1.csv',    # S1 (F6864)
    'strat_cells':   'strat1_20260817/out/GAUNTLET_T4_WAY1_CELLS_V1.csv',      # S2 survival gauntlet (F6864 family)
    'period_register': 'knowledge/PERIOD_REGISTER_V1.json',                    # UIP0A: the era declaration (one home)
    'debt_register': 'orch1_20260817/CANONICAL_DEBT_REGISTER_V1.md',           # UIP0A: gate panels quote it verbatim
    'grid_regime':   'gridcells1_20260815/out/stores/GRID_REGIME_SPLIT.csv',
    'combo_pooled':  'dialledger1_20260814/out/stores/COMBO_BOARD_V1_POOLED.csv',
    'exitmin_pooled': 'exitmin1_20260814/out/stores/EXITMIN_PAIRS_POOLED.csv',
    'baseline':      'knowledge/METRIC_BASELINE_V1.json',
    'cell_rank':     'out/cell_rank/CELL_RANK.csv',      # canonical entry ranking (F6784)
    'entry_rank':    'out/entry_rank/ENTRY_RANK_%s.csv',
    # weld adds (REGISTRY-ADD from lanes U2DAY/U2CELL, 20260817):
    'entrysweep':    'entrysweep1_20260813/out/stores/ENTRYSWEEP_%s.csv',
    'entryjoin_cells': 'entryjoin1_20260813/out/stores/ENTRYJOIN_CELLS_%s.csv',
    'entrypack':     'entrypack1_20260813/out/stores/ENTRYPACK_%s.csv',
    'coin_class':    'coinshape1_20260813/out/stores/COIN_CLASS_EDGE_%s.csv',
    'ridestate':     'ridestate1_20260813/out/stores/RIDESTATE_EXT_%s.npz',
    # UIP1 fixed-home adds (SHOWCASE_SPEC_V1 VIEW 2/3; fixed-home receipts + registers class):
    'singles':       'out/cell_universe/SINGLES.csv',            # axis catalogue (paged only)
    'pairs_census':  'out/cell_universe/PAIRS_CENSUS.json',      # universe census tiles
    'universe_meta': 'out/cell_universe/UNIVERSE.meta.json',     # universe state tile
    'cell_ledger_page': 'knowledge/CELL_LEDGER_LATEST.md',       # headline counters (markdown)
    'flags_register': 'FLAGS.md',                                # ruling reads (verbatim quotes)
    # UIP2 (owner order F7214: the MODELS page; sources named by the order + the register):
    'model_register': 'knowledge/MODEL_REGISTER_V1.md',          # GENERATED register (mr_emit.py)
    'model_receipt':  'modelreg1_20260820/out/REGISTER_RECEIPT.json',
    # UIM3 (DAYLENS M3, owner order 20260821; design DESIGN_DAYLENS_V1.md sha16
    # ff990bce755a35b8). Fixed-home lane receipts, named by the design's section 4.
    'x5_replay':     'strat1_20260817/out/grading_g1/X5_REPLAY.csv',
    'x5_ranking':    'strat1_20260817/out/grading_g1/X5_RANKING.csv',
    'cond_episodes': 'cond1_20260820/out/COND_EPISODES.csv',
    'cond_calendar': 'cond1_20260820/out/COND_CALENDAR.json',
    'cond_check':    'cond1_20260820/out/CONDUCTOR_P35_CHECK.json',
}


# ══════════════════════════════════════════════════════════════════════════════════════
# THE ERA HOME LAW -- UI_NUMBERS_INTERFACE_WALK_V1.md, sha16 1ed259a3cc3df843 (20260824).
#
#   "A walk day resolves era first (period register; day -> DEC), then every store through
#    tools/store_address (register-first). NEVER the LIVE literal with a DEC day in it."
#
# The 46-store map above is a LIVE map and was read with a DEC day in it, which is how
# `costladder` and `entry_rank` came back ABSENT on 20251208 while both files sat on disk
# at their era homes. THE MAP IS NOT DELETED -- the LIVE literal is still exactly right for
# a LIVE day, and by construction `undeclared_era_dir` returns it unchanged there, so no
# live read moves. What changes is that a DEC day never reaches it.
#
# ORDER, and it is the resolver's order, not this file's:
#   1. the REGISTER, through spath()      -- the moment a binding lands, this follows it
#   2. an era home NAMED BY THE CONTRACT  -- for stores whose binding is still owed
#   3. tools/store_address.undeclared_era_dir -- the ONE rule for <dir>/<ERA> (F7410)
# ══════════════════════════════════════════════════════════════════════════════════════
STORE_REG = {                      # UI key -> the register's OWN store name, where bound
    'costladder': 'A13_M0_COSTLADDER',
    'entry_rank': 'ENTRY_RANK',
    'ml_features': 'ML_FEATURES',
}


# Stores the register does not bind yet, whose DEC home the WALK contract names outright.
# LIVE is deliberately absent from every row: a missing LIVE row means "keep the map".
ERA_HOMES = {
    'v12_decisions': {'DEC': 'cond1_20260820/out/canon_dec'},
    'v12_dayface':   {'DEC': 'cond1_20260820/out/canon_dec'},
    # 'v13_decisions' IS GONE FROM THIS REGISTER (UIM81, F8814). It named a v1.3 home by
    # path -- for the DEC era -- and the edition pointer is now the ONLY way to a v1.3 home
    # on ANY era: `tools/canon_v13_edition.resolve()` names one home and verifies a per-day
    # receipt inside it, which is the same question this entry was answering and a checked
    # answer to it. Nothing read this entry after `cond_v13_day` stopped branching on era;
    # leaving it would have left a second, unchecked answer to "where is the v1.3 store"
    # sitting in the register -- which is the hazard the guard exists for.
    'cube':          {'DEC': 'cond1_20260820/out/work/cube_DEC'},
    'kpath':         {'DEC': 'dayq1_20260806/_cache/DEC'},
}


_ERA_CACHE = {}


_ERA_OF_STOP = {}                  # day -> the register's STOP sentence (era_of answered LIVE)


_ERA_STOP = {}


def era_of(day):
    """DAY -> ERA LABEL, from the period register, through the ONE implementation
    (tools/period_resolve via store_address.era_of_day). A day the register does not place
    is 'LIVE' here: this reader never invents an era, and never moves a live read on the
    strength of a guess."""
    if not day or not str(day).isdigit():
        return 'LIVE'
    day = str(day)
    if day in _ERA_CACHE:
        return _ERA_CACHE[day]
    era = 'LIVE'
    try:
        import store_address as SA
        era = SA.era_of_day(day, FOR) or 'LIVE'
    except SystemExit as e:
        # THE REGISTER STOPS (STOP_DAY_ERA_UNRESOLVABLE) on a day two eras claim -- LIVE and TARDIS
        # claim 20260720 to 20260907 since the TARDIS ruling (BOARD 738) -- and on a day no era holds.
        # A STOP is a SystemExit, `except Exception` let it through, and the face died in transport:
        # the home, cockpit, coverage, era and models pages answered NOTHING on every request (measured
        # 1 Oct, BOARD 4924). These faces read LIVE stores by construction, so the answer is LIVE, as
        # before 14 Sep; the STOP's own sentence is kept in _ERA_OF_STOP for a face to print. The
        # record (TARDIS) is read by its own block (rec_*), never through era_of. (UI lane, 20261001.)
        _ERA_OF_STOP[day] = str(e).strip()
        era = 'LIVE'
    except Exception:
        era = 'LIVE'
    _ERA_CACHE[day] = era
    return era


def path(name, day=None):
    """(store key, day) -> (abspath, relpath) AT THE DAY'S OWN ERA HOME."""
    rel = STORES[name]
    era = era_of(day)
    # 1 · REGISTER FIRST. A bound store's home is the register's business, both eras.
    reg = STORE_REG.get(name)
    if reg:
        ap, arel, refusal = spath(reg, day) if day else (None, None, True)
        if refusal is None and ap:
            return ap, arel
    if '%s' in rel:
        rel = rel % day
    # 2 · a DEC home the WALK contract names outright, while the binding is owed
    home = (ERA_HOMES.get(name) or {}).get(era)
    if home:
        rel = os.path.join(home, os.path.basename(rel))
        return os.path.join(FOR, rel), rel
    # 3 · the ONE undeclared-home rule (F7410). LIVE returns the flat home unchanged.
    if era != 'LIVE':
        try:
            import store_address as SA
            d = SA.undeclared_era_dir(reg or name.upper(), era,
                                      os.path.dirname(rel), FOR)
            # a DECLARED store comes back as an ABSOLUTE home; an undeclared one comes back
            # as the relative dir it was given. Both are made relative here, because `rel`
            # is what every face PRINTS as its provenance and an absolute path there is a
            # machine detail, not a source.
            rel = os.path.join(d, os.path.basename(rel))
            if os.path.isabs(rel):
                rel = os.path.relpath(rel, FOR)
        except SystemExit as e:
            # THE REGISTER DECLARES THIS STORE AND BINDS NO ROOT FOR THIS ERA. That is a
            # DECLARED ABSENCE, not a missing file and not an error: the resolver's own
            # sentence is the word the face must print (WALK contract §3/§4). It is kept
            # here rather than raised, so a page that reads twenty stores does not die on
            # the first one that is lawfully absent.
            _ERA_STOP[(name, era)] = str(e).strip()
        except Exception:
            pass
    return os.path.join(FOR, rel), rel


def days():
    """The walked days, GLOBBED FROM DISK every call -- never a written count (JUDGE's
    correction: the count moved from 8 to 9 inside one day; the run is moving)."""
    pat = os.path.join(FOR, STORES['day_summary'] % '????????')
    return sorted(os.path.basename(p)[12:20] for p in glob.glob(pat))


def word_for_missing(name, day=None):
    """ABSENT vs NOT_YET, decided by the one boundary: a day inside the landed set that
    lacks this store is ABSENT (a hole); a day/pool the era has not reached is NOT_YET."""
    # ── ONE ANSWER PER RENDER, NOT ONE PER ABSENCE (UIM79). ──
    # `notyet.filling()` walks the era's own files. It was called once for EVERY absent cell
    # on the page -- 49 times in one Models payload, 3.8 of its 10 seconds -- and it cannot
    # change inside a single render: the era does not advance while a page is being built.
    # So it is asked once per process and reused. This is a CACHE OF A READ, not a cached
    # verdict: `days()` is still consulted per call, because that is the half that varies
    # by day. Measured before/after in REPORT_UIM79 §6.
    filling = getattr(word_for_missing, '_filling', None)
    if filling is None:
        try:
            filling = notyet.filling()
        except Exception:
            filling = False
        word_for_missing._filling = filling
    if day is not None and day in days():
        return 'ABSENT'
    return 'NOT_YET' if filling else 'ABSENT'


def jread(name, day=None):
    p, rel = path(name, day)
    if not os.path.isfile(p):
        return absent(word_for_missing(name, day), 'store file not on disk', rel), rel
    try:
        return json.load(open(p)), rel
    except ValueError:
        return absent('BREAK', 'store file present but unreadable', rel), rel


def fold(rows, col, op, rel, what):
    """THE R1 FOLD. op in FOLDS only. Returns the folded value WEARING its fold sentence
    ('<op> of <col> over <n> rows of <what>') and read_from. Grades/ranks/rates refuse."""
    assert op in FOLDS, 'fold op %r is not presentation (JUDGE R1); stores only' % op
    label = '%s of %s over %d rows of %s' % (op, col, len(rows), what)
    if op == 'count':
        return wrap(len(rows), rel, label)
    vals = []
    for r in rows:
        raw = r.get(col) if isinstance(r, dict) else None
        try:
            vals.append(float(raw))
        except (TypeError, ValueError):
            pass
    if not vals:
        return absent('ABSENT' if rows else word_for_missing(''), 'no numeric %s in rows' % col, rel)
    v = {'first': vals[0], 'last': vals[-1], 'max': max(vals),
         'min': min(vals), 'sum': sum(vals)}[op]
    return wrap(round(v, 6), rel, label)


def chain_class():
    """THE EQUIVALENCE CLOSURE (JUDGE amendment on F6894): every chain version linked
    to the CURRENT freeze by measured-equivalence steps in CHAIN_NEUTRAL.json. A receipt
    stamped inside the class is LINKED, not broken; outside the class is BREAK."""
    fz, _ = jread('chain_freeze')
    cur = str(fz.get('chain_version', '')) if isinstance(fz, dict) else ''
    nl, rel = jread('chain_neutral')
    cls = {cur}
    if isinstance(nl, dict):
        steps = nl.get('steps') or []
        moved = True
        while moved:                       # transitive closure over from<->to hops
            moved = False
            for st in steps:
                a, b = str(st.get('from', '')), str(st.get('to', ''))
                if (a in cls) != (b in cls):
                    cls.add(a); cls.add(b); moved = True
    return cur, cls, rel


def chain_badge():
    """A3 + the F6894 amendment: freeze file + the equivalence closure."""
    fz, rel = jread('chain_freeze')
    if 'word' in fz:
        return {'state': 'BREAK', 'why': 'freeze file unreadable', 'read_from': rel}
    cur, cls, nrel = chain_class()
    return {'state': 'FROZEN', 'producers': fz.get('n_producers'),
            'sha': str(fz.get('chain_version', ''))[:16], 'era': fz.get('era'),
            'linked_versions': sorted(c[:12] for c in cls if c and c != cur),
            'linked_note': ('%d earlier version(s) linked by measured proof' %
                            max(0, len([c for c in cls if c]) - 1)),
            'read_from': rel, 'neutral_read_from': nrel}


def chain_mixture():
    """THE HONEST FRAME ON EVERY FACE (owner order, 20260818 handover amendment): the era's
    built days were made by DIFFERENT chain versions until the second pass rebuilds them, so
    any POOLED figure on screen (equity, rankings, forward test) is computed over a mixture.
    This counts DISTINCT chain_version.version stamps across the LIVE era's own day receipts
    (PREWALK_<day>.json), scoped to the declared era from tools/notyet -- counted from the
    receipts every call, never a written constant. A count over receipt rows is presentation
    (R1 count fold class, same as days()/era_declared()); no number is minted."""
    rel = 'out/prewalk_day/PREWALK_<day>.json'
    try:
        landed, declared = notyet.era_filling()
    except Exception:
        return absent('BREAK', 'era boundary unreadable (tools/notyet)', rel)
    vers, n_rec = {}, 0
    for d in sorted(declared):
        p = os.path.join(FOR, 'out', 'prewalk_day', 'PREWALK_%s.json' % d)
        if not os.path.isfile(p):
            continue
        try:
            j = json.load(open(p))
        except ValueError:
            continue
        n_rec += 1
        cv = j.get('chain_version')
        v = cv.get('version') if isinstance(cv, dict) else cv
        vers[str(v or '(unstamped)')] = vers.get(str(v or '(unstamped)'), 0) + 1
    note = ('%d built-day receipt(s) in the LIVE era carry %d different chain version(s): '
            'every pooled figure on these faces is computed over that mixture until the '
            'second pass rebuilds the days on one version. The receipts\' own words: "a day '
            'is comparable to another day only if the same code built both."'
            % (n_rec, len(vers)))
    return {'versions': len(vers), 'receipts': n_rec, 'note': note, 'read_from': rel}


def spath(store, day):
    """G1: (store, day) -> (abspath, rel, None) resolved through tools/store_address
    against tools/STORE_ERA_HOMES_V1.json + the period register -- never a dated-lane
    literal here. An unbound (store, era) returns (None, None, refusal): the resolver's
    own STOP sentence wearing BREAK, naming the register (F2467)."""
    try:
        import store_address as SA          # tools/ already on sys.path (read-only import)
        p = SA.store_path(store, day, FOR)
        return p, os.path.relpath(p, FOR), None
    except SystemExit as e:
        return None, None, absent('BREAK', str(e).strip(), 'tools/STORE_ERA_HOMES_V1.json')
    except Exception as e:
        return None, None, absent('BREAK', 'store_address failed: %r' % (e,),
                                  'tools/store_address.py')


def receipts_index():
    """Every PREWALK receipt on disk: day, verdict verbatim, chain version stamp, n steps,
    mtime. Enumeration and counts only (the carve-out); nothing summed."""
    rows = []
    for p in sorted(glob.glob(os.path.join(FOR, 'out', 'prewalk_day',
                                           'PREWALK_????????.json'))):
        day = os.path.basename(p)[8:16]
        try:
            j = json.load(open(p))
        except ValueError:
            rows.append({'day': day, 'verdict': 'BREAK: receipt unreadable',
                         'version': '', 'n_steps': None,
                         'mtime_utc': _iso(os.path.getmtime(p))})
            continue
        cv = j.get('chain_version')
        v = cv.get('version') if isinstance(cv, dict) else cv
        rows.append({'day': day, 'era': j.get('era'), 'verdict': str(j.get('verdict', '')),
                     'version': str(v or '')[:12], 'n_steps': len(j.get('steps') or []),
                     'mtime_utc': _iso(os.path.getmtime(p))})
    return rows, 'out/prewalk_day/PREWALK_<day>.json'


def vintage():
    """G5 / ER-3 INTERIM: the data-vintage banner block, LIVE-READ from the receipts and the
    period register at every render -- never a constant, never cached (the recorded failure:
    a face read "1 built days / 1 chain versions" mid-refill as if it were the era). Until
    ER-3 lands this counts FILES on disk under the carve-out and says so; REBUILD IN
    PROGRESS renders whenever receipts on disk number fewer than periods.LIVE.n_days."""
    per, prel = jread('period_register')
    rows, rrel = receipts_index()
    out = {'insample_label': 'IN-SAMPLE', 'read_from': rrel, 'register_read_from': prel}
    decl_days = []
    if isinstance(per, dict) and 'word' not in per:
        live = (per.get('periods') or {}).get('LIVE') or {}
        out['era'] = live.get('label') or 'LIVE'
        out['authority'] = live.get('authority')
        out['reconciled'] = live.get('reconciled')
        out['declared'] = live.get('n_days')
        decl_days = list(live.get('days') or [])
    else:
        out['era'] = 'LIVE'
        out['authority'] = 'period register unreadable'
        out['reconciled'] = None
        out['declared'] = None
    day_set = set(decl_days)
    live_rows = [r for r in rows if r['day'] in day_set] if day_set else list(rows)
    have = {r['day'] for r in live_rows}
    out['receipts'] = len(live_rows)
    out['built'] = len([r for r in live_rows if r['verdict'].startswith('CHAIN COMPLETE')])
    out['stopped'] = len([r for r in live_rows if r['verdict'].startswith('STOPPED')])
    out['missing_days'] = [d for d in decl_days if d not in have]
    vers = {}
    for r in live_rows:
        vers.setdefault(r['version'] or '(unstamped)', []).append(r['day'])
    out['versions'] = [{'version': v, 'n_days': len(ds)} for v, ds in sorted(vers.items())]
    out['n_versions'] = len(vers)
    fz, frel = jread('chain_freeze')
    out['frozen'] = (str(fz.get('chain_version', ''))[:12]
                     if isinstance(fz, dict) and 'word' not in fz else None)
    out['freeze_read_from'] = frel
    out['rebuild_in_progress'] = bool(out['declared']) and out['receipts'] < out['declared']
    mts = [os.path.getmtime(p) for p in glob.glob(
        os.path.join(FOR, 'out', 'prewalk_day', 'PREWALK_????????.json'))]
    out['counted_at'] = _iso(max(mts)) if mts else None
    out['counted_note'] = ('counted from receipts on disk at %s (ER-3 not landed; '
                           'live read, never cached)' % (out['counted_at'],))
    # THE HONEST LABEL (F7110 ruling, read live from the register): when every receipt
    # stamp AND the freeze sit inside the ruled lineage, the era is ONE EXPERIMENT under
    # the F7097 baseline -- the version count still prints (it reads the receipts
    # correctly) but the label is the baseline's, not a mixture warning. Any stamp
    # OUTSIDE the ruled lineage and the mixture warning returns by construction.
    ruled = ruling_f7110()
    lineage = ruled.get('lineage_prefixes') or []
    stamps = [v['version'] for v in out['versions'] if v['version'] != '(unstamped)']
    in_lineage = bool(stamps) and all(
        any(ln.startswith(s[:12]) or s.startswith(ln) for ln in lineage) for s in stamps)
    frozen_in = bool(out['frozen']) and any(
        ln.startswith(str(out['frozen'])[:12]) for ln in lineage)
    if lineage and in_lineage and frozen_in:
        out['experiment_word'] = 'ONE EXPERIMENT'
        out['experiment_cite'] = ('F7097 baseline; F7110 lineage; F7095 sweep -- '
                                  'read live from %s' % ruled.get('read_from', 'FLAGS.md'))
        out['sentence'] = ('%d chain version(s) on the receipts, all inside the ruled '
                           'freeze lineage (F7110): the two build stamps are '
                           'value-equivalent by construction and by the F7095 sweep, so '
                           'the era is ONE EXPERIMENT under the F7097 baseline. The count '
                           'reads the receipts correctly; the label is the baseline\'s.'
                           % out['n_versions'])
    else:
        out['sentence'] = ('This figure pools days built by %d different chain versions. '
                           'Days on different chains are not one experiment and this '
                           'number decides nothing until the stamps reconcile.'
                           % out['n_versions'])
    return out


def tread_block(name, start_prefix, stop_prefixes):
    """Verbatim text-block reader for gate panels quoting a register: lines from the first
    line starting with start_prefix up to the next line starting with any stop prefix.
    VERBATIM -- gate panels never reword a debt."""
    p, rel = path(name)
    if not os.path.isfile(p):
        return absent('ABSENT', 'register not on disk', rel), rel
    out, on = [], False
    for ln in open(p, encoding='utf-8'):
        if not on:
            if ln.startswith(start_prefix):
                on = True
                out.append(ln.rstrip('\n'))
            continue
        if ln.startswith(tuple(stop_prefixes)) and not ln.startswith(start_prefix):
            break
        out.append(ln.rstrip('\n'))
    if not out:
        return absent('ABSENT', 'block %r not found in the register' % start_prefix, rel), rel
    return out, rel


def ruling_f7110():
    """The freeze-lineage ruling, read VERBATIM from the register (FLAGS.md row F7110) at
    every render -- never a constant in this file. Returns the block's lines + every
    12-hex chain-version prefix the ruling links, or an absence. The topbar cites this row
    beside the F7097 baseline when (and only when) every receipt stamp on disk sits inside
    the ruled lineage."""
    blk, rel = tread_block('flags_register', '## F7110', ('## F',))
    if isinstance(blk, dict):
        return blk
    import re as _re
    text = '\n'.join(blk)
    shas = _re.findall(r'\b([0-9a-f]{12})\b', text)
    seen, lineage = set(), []
    for s in shas:
        if s not in seen:
            seen.add(s)
            lineage.append(s)
    return {'lines': blk, 'lineage_prefixes': lineage, 'read_from': rel}
